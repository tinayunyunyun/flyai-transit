"""
CLI command implementations for flyai-transit.

Each command calls the core modules directly (no HTTP round-trip needed for CLI),
outputs JSON to stdout, and writes errors / info to stderr.

Environment variables:
  AVIATIONSTACK_USE_FIXTURE=1   Use fixture data (default, no real API calls)
  FLYAI_TRANSIT_API_URL         Backend URL (used only if --api mode is added later)
"""

import asyncio
import json
import sys
from datetime import date as _date
from typing import Optional

import click


def _today() -> str:
    return _date.today().isoformat()


def _out(data: dict) -> None:
    """Write JSON to stdout."""
    click.echo(json.dumps(data, ensure_ascii=False, default=str))


def _err(msg: str) -> None:
    """Write error message to stderr."""
    click.echo(msg, err=True)


# ── plan command ──────────────────────────────────────────────────────────────

@click.command("plan")
@click.option("--in", "inbound", required=True, help="Inbound flight IATA code (e.g. QR123)")
@click.option("--out", "outbound", required=True, help="Outbound flight IATA code (e.g. QR570)")
@click.option("--via", "via_airport", required=True, help="Transit airport IATA code (e.g. DOH)")
@click.option("--date", "flight_date", default=None, help="Flight date YYYY-MM-DD (default: today)")
@click.option("--nationality", default=None, help="Nationality ISO code for visa check (e.g. CN)")
@click.option("--has-baggage/--no-baggage", default=True, show_default=True,
              help="Whether carrying checked bags")
@click.option("--baggage-tag-dest", default=None, help="Final destination on baggage tag")
@click.option("--separate-ticket/--same-ticket", default=False, show_default=True,
              help="Whether on separate bookings")
@click.option("--codeshare/--no-codeshare", default=False, show_default=True,
              help="Whether connection is codeshare")
@click.option("--verbose", is_flag=True, default=False, help="Include debug info in output")
def plan_cmd(
    inbound: str,
    outbound: str,
    via_airport: str,
    flight_date: Optional[str],
    nationality: Optional[str],
    has_baggage: bool,
    baggage_tag_dest: Optional[str],
    separate_ticket: bool,
    codeshare: bool,
    verbose: bool,
) -> None:
    """Generate a transit plan (Mode A).

    Outputs JSON to stdout. Errors go to stderr.

    Example:
        flyai-transit plan --in QR123 --out QR570 --via DOH --date 2026-04-15
    """
    from app.core.compose import compose_transit_plan
    from app.models import PlanRequest

    req = PlanRequest(
        inbound_flight=inbound.upper(),
        outbound_flight=outbound.upper(),
        transit_airport=via_airport.upper(),
        flight_date=flight_date or _today(),
        nationality=nationality,
        has_checked_baggage=has_baggage,
        baggage_tag_destination=baggage_tag_dest,
        separate_ticket=separate_ticket,
        is_codeshare=codeshare,
    )

    try:
        plan = asyncio.run(compose_transit_plan(req))
    except Exception as exc:
        _err(f"ERROR: {exc}")
        sys.exit(1)

    # Build compact CLI output (key fields + share_url)
    output: dict = {
        "plan_id": plan.plan_id,
        "share_url": plan.share_url,
        "source_type": plan.source_type.value,
        "time_pressure": plan.time_pressure.value,
        "transit_duration_minutes": plan.transit_duration_minutes,
        "mct": {
            "mct_minutes": plan.mct.mct_minutes,
            "actual_need_minutes": plan.mct.actual_need_minutes,
            "buffer_minutes": plan.mct.buffer_minutes,
            "time_pressure": plan.mct.time_pressure.value,
            "source_type": plan.mct.source_type.value,
        },
        "immigration": {
            "required": plan.immigration.required,
            "reason": plan.immigration.reason,
            "source_type": plan.immigration.source_type.value,
        },
        "baggage_decision": {
            "verdict": plan.baggage_decision.verdict.value,
            "judgment_level": plan.baggage_decision.judgment_level,
            "reason": plan.baggage_decision.reason,
            "source_type": plan.baggage_decision.source_type.value,
        },
        "visa_check": {
            "verdict": plan.visa_check.verdict.value,
            "conditions": plan.visa_check.conditions,
            "disclaimer": plan.visa_check.disclaimer,
            "source_type": plan.visa_check.source_type.value,
        },
        "steps": [
            {
                "step_number": s.step_number,
                "title": s.title,
                "estimated_minutes": s.estimated_minutes,
                "source_type": s.source_type.value,
            }
            for s in plan.steps
        ],
        "cards": [c.card_type for c in plan.cards if c.visible],
        "concourse_mapping": (
            plan.concourse_mapping.model_dump() if plan.concourse_mapping else None
        ),
    }

    if verbose:
        output["_debug"] = {
            "inbound_flight": plan.inbound_flight.model_dump(mode="json"),
            "outbound_flight": plan.outbound_flight.model_dump(mode="json"),
            "transit_airport": plan.transit_airport.model_dump(mode="json"),
            "concourse_mapping": plan.concourse_mapping.model_dump() if plan.concourse_mapping else None,
            "queues": [q.model_dump(mode="json") for q in plan.queues],
        }

    _out(output)


# ── delay command ─────────────────────────────────────────────────────────────

@click.command("delay")
@click.option("--in", "inbound", required=True, help="Inbound flight IATA code")
@click.option("--out", "outbound", required=True, help="Outbound flight IATA code")
@click.option("--via", "via_airport", required=True, help="Transit airport IATA code")
@click.option("--delay", "delay_minutes", required=True, type=int,
              help="Current delay in minutes")
@click.option("--date", "flight_date", default=None, help="Flight date YYYY-MM-DD")
@click.option("--nationality", default=None, help="Nationality ISO code")
def delay_cmd(
    inbound: str,
    outbound: str,
    via_airport: str,
    delay_minutes: int,
    flight_date: Optional[str],
    nationality: Optional[str],
) -> None:
    """Generate a delay emergency plan (Mode B).

    Outputs JSON to stdout. Errors go to stderr.

    Example:
        flyai-transit delay --in QR123 --out QR570 --via DOH --delay 45
    """
    from app.core.compose import compose_delay_plan
    from app.models import DelayRequest

    req = DelayRequest(
        inbound_flight=inbound.upper(),
        outbound_flight=outbound.upper(),
        transit_airport=via_airport.upper(),
        delay_minutes=delay_minutes,
        flight_date=flight_date or _today(),
        nationality=nationality,
    )

    try:
        plan = asyncio.run(compose_delay_plan(req))
    except Exception as exc:
        _err(f"ERROR: {exc}")
        sys.exit(1)

    output: dict = {
        "plan_id": plan.plan_id,
        "share_url": plan.share_url,
        "source_type": plan.source_type.value,
        "verdict": plan.verdict.value,
        "delay_minutes": plan.delay_minutes,
        "original_transit_minutes": plan.original_transit_minutes,
        "remaining_transit_minutes": plan.remaining_transit_minutes,
        "mct_minutes": plan.mct_minutes,
        "actual_need_minutes": plan.actual_need_minutes,
        "rush_steps": [
            {
                "step_number": s.step_number,
                "title": s.title,
                "estimated_minutes": s.estimated_minutes,
                "source_type": s.source_type.value,
            }
            for s in (plan.rush_steps or [])
        ],
        "alternative_flights": [
            {
                "flight_iata": f.flight_iata,
                "airline_name": f.airline_name,
                "scheduled_departure": f.scheduled_departure.isoformat() if f.scheduled_departure else None,
                "same_airline": f.same_airline,
                "rebooking_note": f.rebooking_note,
                "source_type": f.source_type.value,
            }
            for f in (plan.alternative_flights or [])
        ],
        "live_position": (
            {
                "latitude": plan.live_position.latitude,
                "longitude": plan.live_position.longitude,
                "altitude": plan.live_position.altitude,
                "speed_horizontal": plan.live_position.speed_horizontal,
            }
            if plan.live_position else None
        ),
    }

    _out(output)


# ── baggage command ───────────────────────────────────────────────────────────

@click.command("baggage")
@click.option("--in", "inbound", required=True, help="Inbound flight IATA code")
@click.option("--out", "outbound", required=True, help="Outbound flight IATA code")
@click.option("--via", "via_airport", required=True, help="Transit airport IATA code")
@click.option("--tag-dest", default=None, help="Final destination on baggage tag (IATA)")
@click.option("--separate-ticket/--same-ticket", default=False,
              help="Whether on separate bookings")
@click.option("--codeshare/--no-codeshare", default=False, help="Whether codeshare")
def baggage_cmd(
    inbound: str,
    outbound: str,
    via_airport: str,
    tag_dest: Optional[str],
    separate_ticket: bool,
    codeshare: bool,
) -> None:
    """Standalone baggage re-check judgment.

    Outputs JSON to stdout. Errors go to stderr.

    Example:
        flyai-transit baggage --in QR123 --out LH456 --via DOH --tag-dest LHR
    """
    from app.core.baggage import judge_baggage

    inbound_airline = inbound[:2].upper() if len(inbound) >= 2 else "??"
    outbound_airline = outbound[:2].upper() if len(outbound) >= 2 else "??"

    try:
        decision = judge_baggage(
            transit_airport_iata=via_airport.upper(),
            inbound_airline=inbound_airline,
            outbound_airline=outbound_airline,
            baggage_tag_destination=tag_dest,
            separate_ticket=separate_ticket,
            is_codeshare=codeshare,
        )
    except Exception as exc:
        _err(f"ERROR: {exc}")
        sys.exit(1)

    output = {
        "verdict": decision.verdict.value,
        "reason": decision.reason,
        "judgment_level": decision.judgment_level,
        "how_to_confirm": decision.how_to_confirm,
        "source_type": decision.source_type.value,
        "source_url": decision.source_url,
        "fetched_at": decision.fetched_at.isoformat() if decision.fetched_at else None,
    }

    _out(output)
