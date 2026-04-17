"""
MCT (Minimum Connection Time) quantification.

Inputs:
  - transit_airport: Airport (with curated MCT data)
  - inbound_flight / outbound_flight: Flight (for gate info)
  - transit_duration_minutes: int (total layover time)
  - queues: list[QueueInfo] (real-time or proxy queue data)

Output:
  - MCTResult with mct_minutes, actual_need, buffer, time_pressure

Algorithm (see docs/SPEC.md §1 for full spec):
  1. Look up curated MCT from transit_airport.mct_international_minutes
  2. Estimate walk time: DOH uses gate prefix → concourse → matrix; others use 10 min default
  3. Sum all checkpoint queue wait times
  4. actual_need = walk + queue + 30 min boarding cutoff
  5. buffer = transit_duration - actual_need
  6. Time pressure: with MCT → buffer vs MCT×1.0/×2.0; no MCT → 60/120 conservative fixed values
"""

import logging
from typing import Optional

from app.models import Airport, Flight, MCTResult, QueueInfo, SourceType, TimePressure

logger = logging.getLogger(__name__)

# DOH concourse geography (SPEC §1.3)
_DOH_SOUTH = frozenset({"A", "B"})
_DOH_NORTH = frozenset({"D", "E"})
_DOH_VALID_CONCOURSES = frozenset({"A", "B", "C", "D", "E"})

# Fixed boarding cutoff buffer (SPEC §1.1)
BOARDING_BUFFER_MINUTES = 30

# Conservative fallback thresholds when MCT is unknown (SPEC §1.2)
_NO_MCT_RELAXED_THRESHOLD = 120
_NO_MCT_TIGHT_THRESHOLD = 60


def _get_doh_concourse(gate: Optional[str]) -> Optional[str]:
    """Return concourse letter (A-E) from a DOH gate string, or None if unparseable."""
    if not gate:
        return None
    first = gate.strip()[0].upper() if gate.strip() else None
    if first in _DOH_VALID_CONCOURSES:
        return first
    return None


def _estimate_doh_walk_minutes(
    inbound_arrival_gate: Optional[str],
    outbound_departure_gate: Optional[str],
) -> int:
    """Estimate DOH intra-airport walk time in minutes based on concourse pair.

    Source: SPEC §1.3, dohahamadairport.com/airport-guide/at-the-airport/transfers
    Walk matrix:
      Same concourse:      ~3 min
      Same side (A↔B or D↔E): ~5 min (3-6 min midpoint)
      C ↔ any:             ~5 min (2-8 min midpoint)
      Cross-side (A/B↔D/E): 12 min (SPEC §1.3 unified estimate)
    """
    in_c = _get_doh_concourse(inbound_arrival_gate)
    out_c = _get_doh_concourse(outbound_departure_gate)

    if in_c is None or out_c is None:
        logger.warning(
            "DOH concourse unknown (arrival_gate=%r, departure_gate=%r), "
            "using conservative 12 min cross-side estimate",
            inbound_arrival_gate,
            outbound_departure_gate,
        )
        return 12  # conservative: treat as worst-case cross-side

    if in_c == out_c:
        return 3  # same concourse — minimal walk

    if in_c == "C" or out_c == "C":
        return 5  # C is the central connector (2-8 min range, midpoint)

    # Both remaining possibilities: same-side or cross-side
    in_side = "south" if in_c in _DOH_SOUTH else "north"
    out_side = "south" if out_c in _DOH_SOUTH else "north"

    if in_side == out_side:
        return 5  # same side (A↔B or D↔E, 3-6 min range, midpoint)

    return 12  # cross-side A/B ↔ D/E (SPEC §1.3: unified 12 min estimate)


def _estimate_walk_minutes(
    transit_airport_iata: str,
    inbound_arrival_gate: Optional[str],
    outbound_departure_gate: Optional[str],
) -> int:
    """Estimate gate-to-gate walk time at the transit airport."""
    if transit_airport_iata.upper() == "DOH":
        return _estimate_doh_walk_minutes(inbound_arrival_gate, outbound_departure_gate)
    # Generic fallback for non-DOH airports
    return 10


def calculate_mct(
    transit_airport: Airport,
    inbound_flight: Flight,
    outbound_flight: Flight,
    transit_duration_minutes: int,
    queues: list[QueueInfo] | None = None,
) -> MCTResult:
    """Calculate MCT and time pressure for a transit connection.

    Args:
        transit_airport: Airport with curated MCT knowledge.
        inbound_flight: Arriving flight (arrival_gate used for walk estimate).
        outbound_flight: Departing flight (departure_gate used for walk estimate).
        transit_duration_minutes: Total layover in minutes.
        queues: Real-time or proxy queue estimates (optional).

    Returns:
        MCTResult with mct_minutes, actual_need_minutes, buffer_minutes, time_pressure.
    """
    mct_minutes: Optional[int] = transit_airport.mct_international_minutes

    walk_minutes = _estimate_walk_minutes(
        transit_airport.iata,
        inbound_flight.arrival_gate,
        outbound_flight.departure_gate,
    )

    queue_minutes: int = sum(
        q.wait_minutes for q in (queues or []) if q.wait_minutes is not None
    )

    actual_need_minutes = walk_minutes + queue_minutes + BOARDING_BUFFER_MINUTES
    buffer_minutes = transit_duration_minutes - actual_need_minutes

    # Time pressure: dynamic (MCT-based) or conservative fixed values
    if mct_minutes is not None:
        if buffer_minutes > mct_minutes * 2.0:
            time_pressure = TimePressure.RELAXED
        elif buffer_minutes >= mct_minutes * 1.0:
            time_pressure = TimePressure.NORMAL
        else:
            time_pressure = TimePressure.TIGHT
    else:
        if buffer_minutes > _NO_MCT_RELAXED_THRESHOLD:
            time_pressure = TimePressure.RELAXED
        elif buffer_minutes >= _NO_MCT_TIGHT_THRESHOLD:
            time_pressure = TimePressure.NORMAL
        else:
            time_pressure = TimePressure.TIGHT

    source_type = SourceType.RULE if mct_minutes is not None else SourceType.UNKNOWN
    source_url = (
        "https://dohahamadairport.com/airport-guide/at-the-airport/transfers"
        if transit_airport.iata.upper() == "DOH"
        else None
    )

    return MCTResult(
        mct_minutes=mct_minutes,
        actual_need_minutes=actual_need_minutes,
        transit_duration_minutes=transit_duration_minutes,
        buffer_minutes=buffer_minutes,
        time_pressure=time_pressure,
        source_type=source_type,
        source_url=source_url,
        fetched_at=None,
    )
