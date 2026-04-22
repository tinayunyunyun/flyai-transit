"""
Plan composition — assembles all modules into a TransitPlan or DelayPlan.

Orchestration flow:
  1. Fetch flight statuses (via fetchers/aviationstack)
  2. Load airport knowledge (via knowledge/)
  3. Run MCT, baggage, visa, immigration checks (via core/)
  4. Fetch queue data and airport maps (via fetchers/)
  5. For DOH: parse gate prefix → concourse mapping
  6. Generate transit steps
  7. Assemble CardSpec list for frontend
  8. Return TransitPlan (Mode A) or delegate to delay.py (Mode B)

parse_gate_prefix() is implemented here and ready for use.
"""

import json
import logging
import os
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Optional

from app.core.baggage import judge_baggage
from app.core.delay import assess_delay
from app.core.mct import calculate_mct
from app.core.visa import check_immigration, check_visa
from app.fetchers.aviationstack import fetch_alternative_flights, fetch_flight_status
from app.fetchers.queues import fetch_queue_data
from app.models import (
    Airport,
    CardSpec,
    ConcourseMapping,
    DelayPlan,
    DelayRequest,
    Flight,
    FlightStatus,
    LivePosition,
    PlanRequest,
    SourceType,
    TransitPlan,
    TransitStep,
)

logger = logging.getLogger(__name__)


def _share_base_url() -> str:
    """Base URL used to construct `share_url` values in composed plans.

    Default `http://127.0.0.1:3847` matches the local Next.js preview
    (see `flyai-transit preview`). Deployed installs can override via
    `FLYAI_SHARE_BASE_URL` (e.g. `https://flyai.vercel.app`).

    Resolved on every call so env changes at runtime (tests, subprocess
    launches) are honoured; it's a cheap string op so the overhead is
    negligible.
    """
    return os.getenv("FLYAI_SHARE_BASE_URL", "http://127.0.0.1:3847").rstrip("/")


class FlightCancelledException(Exception):
    """Raised when an inbound or outbound flight is cancelled."""

    def __init__(self, flight_label: str, flight_iata: str):
        self.flight_label = flight_label
        self.flight_iata = flight_iata
        super().__init__(f"{flight_label} flight {flight_iata} is cancelled")

_DOH_VALID_CONCOURSES = frozenset({"A", "B", "C", "D", "E"})
_REGISTRY_PATH = Path(__file__).parent.parent / "knowledge" / "airport_registry.json"
_ROUTE_LOOKUP_PATH = Path(__file__).parent.parent / "knowledge" / "route_lookup.json"
_PLAN_EXPIRES_HOURS = 24

# Hardcoded MCT data (minutes) for known airports
_MCT_TABLE: dict[str, int] = {
    "DOH": 60,
    "NRT": 60,
    "HND": 70,
    "HKG": 60,
    "SIN": 60,
    "ICN": 60,
    "DXB": 75,
    "AMS": 40,
    "FRA": 45,
    "CDG": 60,
    "LHR": 60,
    "IST": 60,
    "BKK": 60,
}

# Single-terminal airports
_SINGLE_TERMINAL: frozenset[str] = frozenset({"DOH", "IST", "AMS", "SIN"})

# Known concourses per airport
_CONCOURSES_TABLE: dict[str, list[str]] = {
    "DOH": ["A", "B", "C", "D", "E"],
}


def parse_gate_prefix(gate: Optional[str]) -> ConcourseMapping:
    """Parse an Aviationstack gate string into a ConcourseMapping.

    DOH concourse structure: 1 terminal, 5 concourses (A/B/C/D/E).
    Aviationstack returns departure.terminal=null for DOH — the concourse is
    encoded in the gate string prefix.

    Rules (SPEC §5.2):
      1. Starts with letter A-E  → concourse = letter, gate_number = numeric suffix
         "C18" → concourse="C", gate_number=18, is_range=False
         "B9"  → concourse="B", gate_number=9,  is_range=False
      2. Starts with digit AND contains "-" → range value, concourse unknown
         "3-6" → concourse=None, gate_number=None, is_range=True
      3. None or empty string → all unknown, is_range=False
      4. Starts with letter NOT in A-E → log warning, treat as unknown

    Args:
        gate: Raw gate string from Aviationstack API (may be None).

    Returns:
        ConcourseMapping with parsed concourse letter and gate number.
    """
    # Rule 3: None or empty
    if not gate or not gate.strip():
        return ConcourseMapping(
            gate=gate or "",
            concourse=None,
            gate_number=None,
            is_range=False,
        )

    gate_str = gate.strip()

    # Rule 2: numeric prefix with dash → range value
    if gate_str[0].isdigit() and "-" in gate_str:
        return ConcourseMapping(
            gate=gate,
            concourse=None,
            gate_number=None,
            is_range=True,
        )

    # Rule 1: A-E letter prefix
    first = gate_str[0].upper()
    if first in _DOH_VALID_CONCOURSES:
        numeric_part = gate_str[1:]
        gate_number: Optional[int] = None
        if numeric_part.isdigit():
            gate_number = int(numeric_part)
        elif numeric_part:
            # e.g. "C18A" — take leading digits
            leading = ""
            for ch in numeric_part:
                if ch.isdigit():
                    leading += ch
                else:
                    break
            gate_number = int(leading) if leading else None
        return ConcourseMapping(
            gate=gate,
            concourse=first,
            gate_number=gate_number,
            is_range=False,
        )

    # Rule 4: non-A-E alphabetic prefix
    if gate_str[0].isalpha():
        logger.warning(
            "Unexpected DOH gate prefix %r — expected A-E, treating as unknown",
            gate_str[0],
        )
        return ConcourseMapping(
            gate=gate,
            concourse=None,
            gate_number=None,
            is_range=False,
        )

    # Fallback: unrecognised format (e.g. purely numeric without dash)
    return ConcourseMapping(
        gate=gate,
        concourse=None,
        gate_number=None,
        is_range=False,
    )


def _load_route_lookup() -> dict:
    try:
        data = json.loads(_ROUTE_LOOKUP_PATH.read_text(encoding="utf-8"))
        data.pop("_meta", None)
        return data
    except (OSError, json.JSONDecodeError) as exc:
        logger.warning("Could not load route_lookup: %s", exc)
        return {}


def _route_fallback(flight_iata: str) -> tuple[Optional[str], Optional[str]]:
    """Return (origin_iata, dest_iata) from route_lookup, or (None, None)."""
    lookup = _load_route_lookup()
    entry = lookup.get(flight_iata.upper(), {})
    return entry.get("origin"), entry.get("dest")


def _load_registry() -> dict:
    try:
        return json.loads(_REGISTRY_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        logger.warning("Could not load airport registry: %s", exc)
        return {}


def _build_airport(iata: str) -> Airport:
    """Build Airport model from registry + hardcoded knowledge."""
    registry = _load_registry()
    # Strip _meta key
    registry.pop("_meta", None)
    info = registry.get(iata.upper(), {})
    iata_upper = iata.upper()

    source_url = info.get("official_transfer") or info.get("official_map")

    return Airport(
        iata=iata_upper,
        name=info.get("name", iata_upper),
        name_en=info.get("name_en"),
        has_single_terminal=iata_upper in _SINGLE_TERMINAL,
        concourses=_CONCOURSES_TABLE.get(iata_upper),
        mct_international_minutes=_MCT_TABLE.get(iata_upper),
        baggage_note=info.get("baggage_note"),
        source_type=SourceType.RULE,
        source_url=source_url,
        fetched_at=None,
    )


def _flight_from_status(
    status: FlightStatus,
    flight_iata: str,
    transit_airport_iata: str,
    role: str,  # "inbound" or "outbound"
) -> Flight:
    """Convert a FlightStatus to a domain Flight model.

    For inbound flights (arriving at transit airport):
      - arrival_iata is forced to transit_airport_iata
      - arrival_gate: if the fixture shows departure.iata == transit (fixture captured
        the flight departing transit), we use departure.gate as the DOH gate.

    For outbound flights (departing from transit airport):
      - departure_iata is forced to transit_airport_iata
      - departure_gate: standard departure.gate

    Args:
        status: Raw FlightStatus from Aviationstack / fixture.
        flight_iata: IATA code of this flight (e.g. "QR123").
        transit_airport_iata: The transit airport (e.g. "DOH").
        role: "inbound" or "outbound".
    """
    transit = transit_airport_iata.upper()

    live: Optional[LivePosition] = None
    if status.live:
        live = status.live

    airline_iata = (status.airline.iata or flight_iata[:2]).upper()
    airline_name = status.airline.name

    if role == "inbound":
        # The inbound flight arrives at transit_airport.
        # The fixture for QR123 has departure.iata=DOH (plane parked at DOH gate C18).
        # We treat departure.gate as the arrival_gate at DOH.
        dep_iata = status.departure.iata or "---"
        arr_iata = transit
        dep_gate = status.departure.gate if dep_iata != transit else None
        # If fixture shows departure from transit, that gate IS the DOH gate
        if status.departure.iata and status.departure.iata.upper() == transit:
            arr_gate = status.departure.gate  # C18 at DOH
            dep_iata = status.arrival.iata or "---"  # reverse: destination is origin
        else:
            arr_gate = status.arrival.gate
    else:  # outbound
        dep_iata = transit
        arr_iata = status.arrival.iata or "---"
        dep_gate = status.departure.gate
        arr_gate = status.arrival.gate

    return Flight(
        flight_iata=flight_iata.upper(),
        airline_iata=airline_iata,
        airline_name=airline_name,
        departure_iata=dep_iata,
        arrival_iata=arr_iata,
        departure_gate=dep_gate,
        arrival_gate=arr_gate,
        scheduled_departure=status.departure.scheduled,
        actual_departure=status.departure.actual,
        scheduled_arrival=status.arrival.scheduled,
        actual_arrival=status.arrival.actual,
        delay_minutes=status.departure.delay,
        status=status.flight_status,
        aircraft_type=status.aircraft.iata if status.aircraft else None,
        live=live,
        source_type=SourceType.RULE,
        source_url="https://aviationstack.com",
        fetched_at=datetime.now(UTC),
    )


def _placeholder_flight(
    flight_iata: str,
    transit_airport_iata: str,
    role: str,
) -> Flight:
    """Create a minimal Flight when no fixture/API data is available."""
    transit = transit_airport_iata.upper()
    airline_iata = flight_iata[:2].upper() if len(flight_iata) >= 2 else "??"
    if role == "inbound":
        return Flight(
            flight_iata=flight_iata.upper(),
            airline_iata=airline_iata,
            departure_iata="---",
            arrival_iata=transit,
            source_type=SourceType.UNKNOWN,
            source_url=None,
            fetched_at=None,
        )
    else:
        return Flight(
            flight_iata=flight_iata.upper(),
            airline_iata=airline_iata,
            departure_iata=transit,
            arrival_iata="---",
            source_type=SourceType.UNKNOWN,
            source_url=None,
            fetched_at=None,
        )


def _calculate_transit_duration(
    inbound: Flight,
    outbound: Flight,
    default_minutes: int = 180,
) -> int:
    """Calculate transit duration in minutes from scheduled flight times."""
    inbound_arr = inbound.actual_arrival or inbound.scheduled_arrival
    outbound_dep = outbound.scheduled_departure
    if inbound_arr and outbound_dep:
        delta = (outbound_dep - inbound_arr).total_seconds() / 60
        if 0 < delta < 24 * 60:
            return int(delta)
    return default_minutes


def _build_transit_steps(
    transit_airport_iata: str,
    inbound: Flight,
    outbound: Flight,
    immigration_required: Optional[bool],
) -> list[TransitStep]:
    """Generate ordered transit steps for the given airport."""
    airport = transit_airport_iata.upper()
    steps: list[TransitStep] = []
    step_num = 1

    # Step 1: Deplane and follow signs
    arrival_gate = inbound.arrival_gate or "（请查看登机牌）"
    inbound_concourse = None
    if airport == "DOH" and arrival_gate:
        mapping = parse_gate_prefix(arrival_gate)
        inbound_concourse = mapping.concourse

    concourse_desc = f"Concourse {inbound_concourse} " if inbound_concourse else ""
    steps.append(TransitStep(
        step_number=step_num,
        title="下机后跟随 Transfer / Connections 标识",
        description=(
            f"从 {concourse_desc}下机后，跟随头顶指示牌前往转机安检。"
            "DOH 为单航站楼，转机通道 airside 直连，不经过边检。"
        ),
        estimated_minutes=5,
        follow_signs="Transfer / Connections",
        common_mistake="不要误走 Arrivals / Immigration 方向，那是入境通道",
        needs=["护照", "后段登机牌"],
        image_key="arrivals",
        source_type=SourceType.RULE,
        source_url="https://dohahamadairport.com/airport-guide/at-the-airport/connections",
        fetched_at=None,
    ))
    step_num += 1

    # Step 2: Transfer security
    steps.append(TransitStep(
        step_number=step_num,
        title="通过转机安检",
        description=(
            "将液体（≤100ml/瓶，放入一个 1L 透明密封袋）、"
            "笔记本电脑单独取出放入安检筐。"
            "哈马德机场安检效率较高，正常情况 10-20 分钟。"
        ),
        estimated_minutes=15,
        needs=["护照", "后段登机牌"],
        common_mistake="忘记将液体取出会被要求重新安检",
        image_key="security",
        source_type=SourceType.EXPERIENCE,
        source_url=None,
        fetched_at=None,
    ))
    step_num += 1

    # Step 3: Navigate to departure gate
    dep_gate = outbound.departure_gate or "（请查屏幕）"
    out_concourse = None
    if airport == "DOH" and outbound.departure_gate:
        out_mapping = parse_gate_prefix(outbound.departure_gate)
        out_concourse = out_mapping.concourse

    if out_concourse and inbound_concourse:
        walk_desc = (
            f"从 Concourse {inbound_concourse} 前往 Concourse {out_concourse}，"
            "按指示牌步行，DOH 各 Concourse 之间步行一般 5-12 分钟。"
        )
    else:
        walk_desc = f"按指示牌前往 Gate {dep_gate}，注意查看出发屏幕确认最终登机口。"

    steps.append(TransitStep(
        step_number=step_num,
        title=f"前往出发 Gate {dep_gate}",
        description=walk_desc,
        estimated_minutes=10,
        follow_signs=f"Gate {dep_gate}" if dep_gate else "Departures",
        needs=["护照", "后段登机牌"],
        image_key="departures",
        source_type=SourceType.RULE,
        source_url=None,
        fetched_at=None,
    ))
    step_num += 1

    # Step 4: Board
    steps.append(TransitStep(
        step_number=step_num,
        title="登机",
        description=(
            f"前往 Gate {dep_gate}，国际航班通常登机口提前 30-40 分钟开放。"
            "请确保手机电量充足，备份电子登机牌截图。"
        ),
        estimated_minutes=0,
        needs=["护照", "登机牌"],
        image_key="gate",
        source_type=SourceType.RULE,
        source_url=None,
        fetched_at=None,
    ))

    return steps


def _build_cards(
    plan_type: str,  # "transit" or "delay"
    has_immigration: bool = False,
) -> list[CardSpec]:
    """Build CardSpec list for a transit or delay plan."""
    if plan_type == "transit":
        return [
            CardSpec(card_type="conclusion", title="一句话结论", visible=True, data={}),
            CardSpec(card_type="step_flow", title="分步转机指引", visible=True, data={}),
            CardSpec(card_type="airport_map", title="航站楼地图", visible=True, data={}),
            CardSpec(card_type="queue", title="排队情况", visible=True, data={}),
            CardSpec(card_type="time_budget", title="时间预算", visible=True, data={}),
            CardSpec(card_type="baggage", title="行李直挂判断", visible=True, data={}),
            CardSpec(card_type="offline_pack", title="离线信息包", visible=True, data={}),
        ]
    else:
        return [
            CardSpec(card_type="delay_emergency", title="延误应急", visible=True, data={}),
            CardSpec(card_type="time_budget", title="时间预算", visible=True, data={}),
        ]


async def compose_transit_plan(req: PlanRequest) -> TransitPlan:
    """Compose a full Mode A transit plan from a plan request.

    Orchestration:
      1. Build airport model from registry + knowledge
      2. Fetch inbound / outbound flight status (fixture or API)
      3. Calculate transit duration from scheduled times
      4. Run immigration / baggage / visa / MCT checks
      5. Fetch queue data
      6. Generate concourse mapping (DOH-specific)
      7. Generate transit steps
      8. Assemble cards
      9. Return TransitPlan

    Args:
        req: Validated plan request.

    Returns:
        Complete TransitPlan ready for API response and frontend rendering.
    """
    transit_airport = _build_airport(req.transit_airport)
    flight_date = req.flight_date

    # ── Fetch flight statuses (graceful fallback) ───────────────────────────
    inbound_status: Optional[FlightStatus] = None
    outbound_status: Optional[FlightStatus] = None

    try:
        inbound_status = await fetch_flight_status(req.inbound_flight, flight_date)
    except Exception as exc:
        logger.warning("Could not fetch inbound %s: %s", req.inbound_flight, exc)

    try:
        outbound_status = await fetch_flight_status(req.outbound_flight, flight_date)
    except Exception as exc:
        logger.warning("Could not fetch outbound %s: %s", req.outbound_flight, exc)

    # ── Flight cancellation check ─────────────────────────────────────────
    for label, status in [("inbound", inbound_status), ("outbound", outbound_status)]:
        if status and status.flight_status == "cancelled":
            raise FlightCancelledException(
                label, getattr(status.flight, "iata", None) or "unknown"
            )

    # ── Build Flight models ─────────────────────────────────────────────────
    if inbound_status:
        inbound_flight = _flight_from_status(
            inbound_status, req.inbound_flight, req.transit_airport, "inbound"
        )
    else:
        inbound_flight = _placeholder_flight(
            req.inbound_flight, req.transit_airport, "inbound"
        )

    if outbound_status:
        outbound_flight = _flight_from_status(
            outbound_status, req.outbound_flight, req.transit_airport, "outbound"
        )
    else:
        outbound_flight = _placeholder_flight(
            req.outbound_flight, req.transit_airport, "outbound"
        )

    # ── Route-lookup fallback for missing IATA codes ─────────────────────────
    # Inbound: fix departure_iata when API returned no origin
    if inbound_flight.departure_iata == "---":
        origin, _ = _route_fallback(req.inbound_flight)
        if origin:
            inbound_flight = inbound_flight.model_copy(update={"departure_iata": origin})

    # Outbound: fix arrival_iata; user-supplied final_destination_iata wins
    if outbound_flight.arrival_iata == "---":
        if req.final_destination_iata:
            outbound_flight = outbound_flight.model_copy(
                update={"arrival_iata": req.final_destination_iata.upper()}
            )
        else:
            _, dest = _route_fallback(req.outbound_flight)
            if dest:
                outbound_flight = outbound_flight.model_copy(update={"arrival_iata": dest})

    # ── Transit duration ─────────────────────────────────────────────────────
    transit_duration = _calculate_transit_duration(inbound_flight, outbound_flight)

    # ── Queue data (graceful fallback) ───────────────────────────────────────
    queue_data_ok = True
    try:
        queues = await fetch_queue_data(req.transit_airport)
    except Exception as exc:
        logger.warning("Could not fetch queue data for %s: %s", req.transit_airport, exc)
        queues = []
        queue_data_ok = False

    # ── Core module calls ───────────────────────────────────────────────────
    immigration = check_immigration(
        transit_airport_iata=req.transit_airport,
        separate_ticket=bool(req.separate_ticket),
    )

    baggage_decision = judge_baggage(
        transit_airport_iata=req.transit_airport,
        inbound_airline=inbound_flight.airline_iata,
        outbound_airline=outbound_flight.airline_iata,
        baggage_tag_destination=req.baggage_tag_destination,
        separate_ticket=req.separate_ticket,  # None → baggage.py Level 3 UNKNOWN
        is_codeshare=req.is_codeshare,
        is_interline=req.is_interline,
    )

    visa_check = check_visa(
        transit_airport_iata=req.transit_airport,
        nationality=req.nationality,
        transit_duration_hours=transit_duration / 60.0 if transit_duration else None,
    )

    mct_result = calculate_mct(
        transit_airport=transit_airport,
        inbound_flight=inbound_flight,
        outbound_flight=outbound_flight,
        transit_duration_minutes=transit_duration,
        queues=queues if queues else None,
    )

    # ── DOH concourse mapping ────────────────────────────────────────────────
    concourse_mapping: Optional[ConcourseMapping] = None
    transit_iata_upper = req.transit_airport.upper()
    if transit_iata_upper == "DOH":
        gate_to_map = inbound_flight.arrival_gate or outbound_flight.departure_gate
        if gate_to_map:
            concourse_mapping = parse_gate_prefix(gate_to_map)

    # ── Steps ────────────────────────────────────────────────────────────────
    steps = _build_transit_steps(
        req.transit_airport,
        inbound_flight,
        outbound_flight,
        immigration.required,
    )

    # ── Needs terminal change? ───────────────────────────────────────────────
    needs_terminal_change = False  # DOH is single-terminal

    # ── Plan ID and share URL ────────────────────────────────────────────────
    date_str = (flight_date or datetime.now(UTC).date().isoformat()).replace("-", "")
    plan_id = (
        f"{req.transit_airport.lower()}-{date_str}"
        f"-{req.inbound_flight.lower()}-{req.outbound_flight.lower()}"
    )
    share_url = f"{_share_base_url()}/plan/{plan_id}"

    # ── Offline info (DOH-specific) ──────────────────────────────────────────
    airline_hotline: Optional[str] = None
    airport_info_desk: Optional[str] = None
    free_wifi: Optional[str] = None
    if transit_iata_upper == "DOH":
        airline_hotline = "+974 4023 0000"
        airport_info_desk = "到达厅问讯台 / 转机安检旁服务台"
        free_wifi = "HIA Free WiFi（无限制，直接连接无需密码）"

    # ── Cards ─────────────────────────────────────────────────────────────────
    cards = _build_cards("transit")

    # ── Request meta (回显给前端显示"判断依据"条) ──────────────────────────────
    request_meta = {
        "nationality": req.nationality,
        "same_pnr": not bool(req.separate_ticket),
        "has_checked_baggage": req.has_checked_baggage if req.has_checked_baggage is not None else True,
        "final_destination_iata": req.final_destination_iata or outbound_flight.arrival_iata,
    }

    now = datetime.now(UTC)
    return TransitPlan(
        plan_id=plan_id,
        created_at=now,
        expires_at=now + timedelta(hours=_PLAN_EXPIRES_HOURS),
        transit_airport=transit_airport,
        inbound_flight=inbound_flight,
        outbound_flight=outbound_flight,
        transit_duration_minutes=transit_duration,
        immigration=immigration,
        baggage_decision=baggage_decision,
        visa_check=visa_check,
        needs_terminal_change=needs_terminal_change,
        time_pressure=mct_result.time_pressure,
        mct=mct_result,
        steps=steps,
        queues=queues,
        concourse_mapping=concourse_mapping,
        cards=cards,
        airline_hotline=airline_hotline,
        airport_info_desk=airport_info_desk,
        free_wifi=free_wifi,
        share_url=share_url,
        queue_data_available=queue_data_ok,
        request_meta=request_meta,
        source_type=SourceType.RULE,
        source_url=None,
        fetched_at=now,
    )


async def compose_delay_plan(req: DelayRequest) -> DelayPlan:
    """Compose a Mode B delay emergency plan from a delay request.

    Args:
        req: Validated delay request with delay_minutes.

    Returns:
        Complete DelayPlan with verdict and action steps.
    """
    transit_airport = _build_airport(req.transit_airport)
    flight_date = req.flight_date

    # ── Fetch flight statuses ───────────────────────────────────────────────
    inbound_status: Optional[FlightStatus] = None
    outbound_status: Optional[FlightStatus] = None

    try:
        inbound_status = await fetch_flight_status(req.inbound_flight, flight_date)
    except Exception as exc:
        logger.warning("Could not fetch inbound %s: %s", req.inbound_flight, exc)

    try:
        outbound_status = await fetch_flight_status(req.outbound_flight, flight_date)
    except Exception as exc:
        logger.warning("Could not fetch outbound %s: %s", req.outbound_flight, exc)

    # ── Flight cancellation check ─────────────────────────────────────────
    for label, status in [("inbound", inbound_status), ("outbound", outbound_status)]:
        if status and status.flight_status == "cancelled":
            raise FlightCancelledException(
                label, getattr(status.flight, "iata", None) or "unknown"
            )

    # ── Build Flight models ─────────────────────────────────────────────────
    if inbound_status:
        inbound_flight = _flight_from_status(
            inbound_status, req.inbound_flight, req.transit_airport, "inbound"
        )
    else:
        inbound_flight = _placeholder_flight(
            req.inbound_flight, req.transit_airport, "inbound"
        )

    if outbound_status:
        outbound_flight = _flight_from_status(
            outbound_status, req.outbound_flight, req.transit_airport, "outbound"
        )
    else:
        outbound_flight = _placeholder_flight(
            req.outbound_flight, req.transit_airport, "outbound"
        )

    # ── Transit duration ─────────────────────────────────────────────────────
    original_transit_minutes = _calculate_transit_duration(inbound_flight, outbound_flight)

    # Override delay_minutes from request (may differ from fixture data)
    inbound_flight_with_delay = inbound_flight.model_copy(
        update={"delay_minutes": req.delay_minutes}
    )

    # ── Queue data ───────────────────────────────────────────────────────────
    try:
        queues = await fetch_queue_data(req.transit_airport)
    except Exception as exc:
        logger.warning("Could not fetch queue data: %s", exc)
        queues = []

    # ── MCT ──────────────────────────────────────────────────────────────────
    mct_result = calculate_mct(
        transit_airport=transit_airport,
        inbound_flight=inbound_flight_with_delay,
        outbound_flight=outbound_flight,
        transit_duration_minutes=original_transit_minutes,
        queues=queues if queues else None,
    )

    # ── Alternative flights ──────────────────────────────────────────────────
    alternative_flights = []
    try:
        destination_iata = outbound_flight.arrival_iata
        if destination_iata and destination_iata != "---":
            alternative_flights = await fetch_alternative_flights(
                airport_iata=req.transit_airport,
                destination_iata=destination_iata,
                flight_date=flight_date,
                orig_airline_iata=outbound_flight.airline_iata,
            )
    except Exception as exc:
        logger.warning("Could not fetch alternative flights: %s", exc)

    # ── Live position ────────────────────────────────────────────────────────
    live_position: Optional[LivePosition] = None
    if inbound_status and inbound_status.live:
        live_position = inbound_status.live

    # ── Plan ID ──────────────────────────────────────────────────────────────
    date_str = (flight_date or datetime.now(UTC).date().isoformat()).replace("-", "")
    plan_id = (
        f"delay-{req.transit_airport.lower()}-{date_str}"
        f"-{req.inbound_flight.lower()}"
    )
    share_url = f"{_share_base_url()}/plan/{plan_id}"

    # ── Assess delay ─────────────────────────────────────────────────────────
    plan = assess_delay(
        transit_airport=transit_airport,
        inbound_flight=inbound_flight_with_delay,
        outbound_flight=outbound_flight,
        delay_minutes=req.delay_minutes,
        original_transit_minutes=original_transit_minutes,
        mct=mct_result,
        queues=queues if queues else None,
        live_position=live_position,
        alternative_flights=alternative_flights if alternative_flights else None,
    )

    # Inject plan_id and share_url (assess_delay generates a UUID plan_id)
    return plan.model_copy(update={"plan_id": plan_id, "share_url": share_url})
