"""
Aviationstack flight status fetcher.

Three-layer protection against quota exhaustion (100 calls/month free tier):
  1. AVIATIONSTACK_USE_FIXTURE=1 (default on) → reads tests/fixtures/ golden JSON
  2. Disk cache with 10-min TTL → same flight+date only calls once
  3. MAX_CALLS_PER_DAY=20 hard limit → QuotaExceededError + cache fallback
     (Free tier budget: 100/month ÷ ~30 days ≈ 3/day; we allow 20/day to
     absorb bursts from testers sharing the same invite code, with the
     cache layer absorbing repeat hits. See SECURITY.md for threat model.)

FlightStatus model must handle:
  - scheduled: many nulls, gate may be range "3-6"
  - active: gate "C18", delay present, live object with lat/lon/alt/speed
  - landed: actual times filled, live=null

DOH quirk: departure.terminal is always null (single-terminal airport).
Use gate prefix letter to determine concourse instead.
"""

import json
import logging
import os
import sys
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Optional

import httpx
from dotenv import load_dotenv

load_dotenv()

from app.fetchers.cache import _get_cache, cached
from app.models import AlternativeFlight, AviationstackResponse, FlightStatus, SourceType

logger = logging.getLogger(__name__)

# ── Configuration ────────────────────────────────────────────────────────────

FIXTURE_DIR = Path(__file__).parent.parent.parent / "tests" / "fixtures" / "aviationstack"
# Free tier requires HTTP; paid tier supports HTTPS. See SECURITY.md and .env.example.
_USE_HTTPS = os.getenv("AVIATIONSTACK_HTTPS", "0") == "1"
BASE_URL = f"{'https' if _USE_HTTPS else 'http'}://api.aviationstack.com/v1/flights"
MAX_CALLS_PER_DAY: int = int(os.getenv("AVIATIONSTACK_MAX_CALLS_PER_DAY", "20"))
_DAILY_KEY_PREFIX = "aviationstack:daily_calls:"

# One-shot flag so we only print the demo-mode notice once per process.
_DEMO_NOTICE_PRINTED = False


def _is_fixture_mode() -> bool:
    """Decide whether this process should serve fixture data instead of hitting the real API.

    Rules (in order of precedence):
      1. AVIATIONSTACK_USE_FIXTURE=1 (or any truthy "1") → fixture mode.
      2. Otherwise, if no real API key is present → fixture mode (defensive zero-config default).
      3. Otherwise → live API mode.

    Prints a one-time friendly notice to stderr when falling back to fixture due to missing key.
    """
    global _DEMO_NOTICE_PRINTED
    if os.getenv("AVIATIONSTACK_USE_FIXTURE", "1") == "1":
        return True
    api_key = os.getenv("AVIATIONSTACK_API_KEY", "").strip()
    if not api_key:
        if not _DEMO_NOTICE_PRINTED:
            print(
                "[flyai-transit] 演示模式（fixture）：未检测到 AVIATIONSTACK_API_KEY。\n"
                "[flyai-transit] 输出数据为内置样例。如需实时数据，请用 --unlock <邀请码>。",
                file=sys.stderr,
            )
            _DEMO_NOTICE_PRINTED = True
        return True
    return False


class QuotaExceededError(Exception):
    """Raised when daily Aviationstack call limit is reached and no cache is available."""


# ── Quota counter ─────────────────────────────────────────────────────────────

def _quota_key() -> str:
    return f"{_DAILY_KEY_PREFIX}{date.today().isoformat()}"


def _get_daily_calls() -> int:
    return _get_cache().get(_quota_key(), default=0)


def _increment_daily_calls() -> int:
    key = _quota_key()
    current: int = _get_cache().get(key, default=0)
    new_val = current + 1
    _get_cache().set(key, new_val, expire=86400)
    return new_val


# ── Fixture helpers ───────────────────────────────────────────────────────────

def _load_fixture_raw(path: Path) -> dict:
    """Load a fixture JSON file, stripping the non-standard _meta field."""
    data = json.loads(path.read_text())
    data.pop("_meta", None)
    return data


def _find_fixture_for_flight(flight_iata: str) -> Optional[AviationstackResponse]:
    """Return the first fixture file that matches the given flight IATA code."""
    pattern = f"{flight_iata.lower()}_*.json"
    matches = sorted(FIXTURE_DIR.glob(pattern))
    if not matches:
        logger.warning("No fixture found for %r in %s", flight_iata, FIXTURE_DIR)
        return None
    raw = _load_fixture_raw(matches[0])
    return AviationstackResponse.model_validate(raw)


def _scan_fixtures_for_departures(
    airport_iata: str,
    destination_iata: str,
) -> list[FlightStatus]:
    """Scan all fixture files for flights from *airport_iata* to *destination_iata*."""
    results: list[FlightStatus] = []
    for path in sorted(FIXTURE_DIR.glob("*.json")):
        try:
            raw = _load_fixture_raw(path)
            resp = AviationstackResponse.model_validate(raw)
            for flight in resp.data:
                dep = (flight.departure.iata or "").upper()
                arr = (flight.arrival.iata or "").upper()
                if dep == airport_iata.upper() and arr == destination_iata.upper():
                    results.append(flight)
        except Exception as exc:
            logger.warning("Skipping fixture %s (JSON parse error): %s", path.name, exc)
    return results


# ── Internal API call ─────────────────────────────────────────────────────────

async def _api_get(
    params: dict,
    client: Optional[httpx.AsyncClient] = None,
) -> dict:
    """GET /v1/flights with the given query params."""
    api_key = os.getenv("AVIATIONSTACK_API_KEY", "")
    full_params = {"access_key": api_key, **params}

    own_client = client is None
    if own_client:
        client = httpx.AsyncClient(timeout=10.0)
    try:
        resp = await client.get(BASE_URL, params=full_params)
        resp.raise_for_status()
        return resp.json()
    finally:
        if own_client:
            await client.aclose()


# ── Public API ────────────────────────────────────────────────────────────────

async def fetch_flight_status(
    flight_iata: str,
    flight_date: Optional[str] = None,
    *,
    client: Optional[httpx.AsyncClient] = None,
) -> FlightStatus:
    """Fetch real-time flight status from Aviationstack.

    Degradation chain: fixture → cache → API → stale-cache → QuotaExceededError.

    Args:
        flight_iata: IATA flight code (e.g. "QR123").
        flight_date: Date in YYYY-MM-DD format. Defaults to today.
        client: Optional httpx client injected by tests (keyword-only).

    Returns:
        FlightStatus parsed from API or fixture.

    Raises:
        QuotaExceededError: If daily call limit exceeded and no cache hit.
        ValueError: If no flight data found.
    """
    # Layer 1: Fixture bypass (always fresh from file, no caching)
    if _is_fixture_mode():
        resp = _find_fixture_for_flight(flight_iata)
        if resp and resp.data:
            logger.info("FIXTURE mode: returning %s from file", flight_iata)
            return resp.data[0]
        raise ValueError(f"No fixture found for flight {flight_iata!r}")

    # Layers 2+3: Cache-wrapped API call with quota guard
    return await _fetch_status_cached(flight_iata, flight_date, client=client)


@cached(ttl=600, grace_ttl=3600)
async def _fetch_status_cached(
    flight_iata: str,
    flight_date: Optional[str],
    *,
    client: Optional[httpx.AsyncClient] = None,
) -> FlightStatus:
    """Quota-protected, cache-wrapped call to Aviationstack /flights."""
    if _get_daily_calls() >= MAX_CALLS_PER_DAY:
        raise QuotaExceededError(
            f"Daily Aviationstack call limit ({MAX_CALLS_PER_DAY}) reached"
        )

    params: dict = {"flight_iata": flight_iata}
    # flight_date is a paid-tier parameter on Aviationstack free plan; omit it

    _increment_daily_calls()

    try:
        data = await _api_get(params, client)
    except httpx.HTTPStatusError as exc:
        if exc.response.status_code == 429:
            raise QuotaExceededError("Aviationstack rate-limited (HTTP 429)") from exc
        raise

    resp = AviationstackResponse.model_validate(data)
    if not resp.data:
        raise ValueError(f"No flight data returned for {flight_iata!r}")
    return resp.data[0]


async def fetch_departures(
    airport_iata: str,
    limit: int = 10,
    *,
    client: Optional[httpx.AsyncClient] = None,
) -> AviationstackResponse:
    """Fetch the departure board for an airport.

    Args:
        airport_iata: IATA airport code (e.g. "DOH").
        limit: Max results to return.
        client: Optional httpx client injected by tests.

    Returns:
        Full Aviationstack response with pagination.
    """
    if _is_fixture_mode():
        # Return scheduled fixture as representative departure board
        matches = sorted(FIXTURE_DIR.glob("*.json"))
        for path in matches:
            raw = _load_fixture_raw(path)
            resp = AviationstackResponse.model_validate(raw)
            if any((f.departure.iata or "").upper() == airport_iata.upper() for f in resp.data):
                return resp
        raise ValueError(f"No departure fixture found for airport {airport_iata!r}")

    return await _fetch_departures_cached(airport_iata, limit, client=client)


@cached(ttl=600, grace_ttl=3600)
async def _fetch_departures_cached(
    airport_iata: str,
    limit: int,
    *,
    client: Optional[httpx.AsyncClient] = None,
) -> AviationstackResponse:
    if _get_daily_calls() >= MAX_CALLS_PER_DAY:
        raise QuotaExceededError(
            f"Daily Aviationstack call limit ({MAX_CALLS_PER_DAY}) reached"
        )

    _increment_daily_calls()

    try:
        data = await _api_get({"dep_iata": airport_iata, "limit": limit}, client)
    except httpx.HTTPStatusError as exc:
        if exc.response.status_code == 429:
            raise QuotaExceededError("Aviationstack rate-limited (HTTP 429)") from exc
        raise

    return AviationstackResponse.model_validate(data)


async def fetch_alternative_flights(
    airport_iata: str,
    destination_iata: str,
    flight_date: Optional[str] = None,
    *,
    orig_airline_iata: Optional[str] = None,
    client: Optional[httpx.AsyncClient] = None,
) -> list[AlternativeFlight]:
    """Fetch alternative flights from transit airport to destination.

    Used for Mode B delay emergency to suggest rebooking options.
    Prioritises same-airline flights first (easier rebooking for linked tickets).

    Args:
        airport_iata: Departure airport IATA (transit hub, e.g. "DOH").
        destination_iata: Destination airport IATA (e.g. "DEL").
        flight_date: Date in YYYY-MM-DD format. Defaults to today.
        orig_airline_iata: Original airline IATA for same-airline priority.
        client: Optional httpx client injected by tests.

    Returns:
        List of AlternativeFlight sorted: same-airline first, then by departure time.
    """
    # Layer 1: Fixture bypass
    if _is_fixture_mode():
        statuses = _scan_fixtures_for_departures(airport_iata, destination_iata)
        flights = [_to_alternative_flight(s, orig_airline_iata or "") for s in statuses]
        return _sort_alternatives(flights)

    return await _fetch_alternatives_cached(
        airport_iata,
        destination_iata,
        flight_date,
        orig_airline_iata=orig_airline_iata or "",
        client=client,
    )


@cached(ttl=600, grace_ttl=3600)
async def _fetch_alternatives_cached(
    airport_iata: str,
    destination_iata: str,
    flight_date: Optional[str],
    *,
    orig_airline_iata: str = "",
    client: Optional[httpx.AsyncClient] = None,
) -> list[AlternativeFlight]:
    if _get_daily_calls() >= MAX_CALLS_PER_DAY:
        raise QuotaExceededError(
            f"Daily Aviationstack call limit ({MAX_CALLS_PER_DAY}) reached"
        )

    params: dict = {"dep_iata": airport_iata, "arr_iata": destination_iata}
    if flight_date:
        params["flight_date"] = flight_date

    _increment_daily_calls()

    try:
        data = await _api_get(params, client)
    except httpx.HTTPStatusError as exc:
        if exc.response.status_code == 429:
            raise QuotaExceededError("Aviationstack rate-limited (HTTP 429)") from exc
        raise

    resp = AviationstackResponse.model_validate(data)
    flights = [_to_alternative_flight(s, orig_airline_iata) for s in resp.data]
    return _sort_alternatives(flights)


# ── Helpers ───────────────────────────────────────────────────────────────────

def _to_alternative_flight(
    status: FlightStatus,
    orig_airline_iata: str,
) -> AlternativeFlight:
    """Convert a FlightStatus into an AlternativeFlight summary."""
    same_airline = bool(
        orig_airline_iata
        and status.airline.iata
        and status.airline.iata.upper() == orig_airline_iata.upper()
    )
    rebooking_note = "联程票可免费改签" if same_airline else "需联系原航司或自费购买"
    return AlternativeFlight(
        flight_iata=status.flight.iata or "",
        airline_name=status.airline.name,
        scheduled_departure=status.departure.scheduled,
        scheduled_arrival=status.arrival.scheduled,
        arrival_iata=status.arrival.iata,
        gate=status.departure.gate,
        same_airline=same_airline,
        rebooking_note=rebooking_note,
        source_type=SourceType.RULE,
        source_url=BASE_URL,
        fetched_at=datetime.now(UTC),
    )


def _sort_alternatives(flights: list[AlternativeFlight]) -> list[AlternativeFlight]:
    """Sort: same-airline first, then by scheduled departure ascending."""
    return sorted(
        flights,
        key=lambda f: (
            0 if f.same_airline else 1,
            f.scheduled_departure.isoformat() if f.scheduled_departure else "9999",
        ),
    )
