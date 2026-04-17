"""
Tests for app/core/mct.py — MCT quantification.

Covers:
  - DOH concourse walk time: same concourse, same side, C-connector, cross-side
  - DOH unknown gates → conservative 12 min fallback
  - Non-DOH airport → 10 min default walk
  - Queue time accumulation
  - actual_need = walk + queue + 30 boarding buffer
  - Time pressure WITH MCT: tight (<MCT×1.0), normal (MCT×1.0~2.0), relaxed (>MCT×2.0)
  - Time pressure WITHOUT MCT: tight (<60), normal (60-120), relaxed (>120)
  - MCTResult fields are populated correctly
"""

import pytest

from app.core.mct import (
    BOARDING_BUFFER_MINUTES,
    _estimate_doh_walk_minutes,
    _estimate_walk_minutes,
    calculate_mct,
)
from app.models import Airport, Flight, MCTResult, QueueInfo, SourceType, TimePressure


# ── Fixtures ──────────────────────────────────────────────────────────────────

def make_airport(iata: str = "DOH", mct: int | None = 45) -> Airport:
    return Airport(
        iata=iata,
        name="Test Airport",
        mct_international_minutes=mct,
        source_type=SourceType.RULE,
    )


def make_flight(
    airline_iata: str = "QR",
    departure_iata: str = "PVG",
    arrival_iata: str = "DOH",
    arrival_gate: str | None = None,
    departure_gate: str | None = None,
) -> Flight:
    return Flight(
        flight_iata=f"{airline_iata}123",
        airline_iata=airline_iata,
        departure_iata=departure_iata,
        arrival_iata=arrival_iata,
        arrival_gate=arrival_gate,
        departure_gate=departure_gate,
        source_type=SourceType.RULE,
    )


def make_queue(checkpoint: str, wait_minutes: int | None) -> QueueInfo:
    return QueueInfo(
        checkpoint=checkpoint,
        wait_minutes=wait_minutes,
        signal_type="none",
        summary="test",
        source_type=SourceType.UNKNOWN,
    )


# ── DOH Walk Time Estimation ──────────────────────────────────────────────────

class TestDohWalkTime:
    def test_same_concourse(self):
        assert _estimate_doh_walk_minutes("C18", "C22") == 3

    def test_same_concourse_single_letter(self):
        assert _estimate_doh_walk_minutes("B1", "B9") == 3

    def test_same_side_south_ab(self):
        # A ↔ B, same south side
        assert _estimate_doh_walk_minutes("A5", "B9") == 5

    def test_same_side_north_de(self):
        # D ↔ E, same north side
        assert _estimate_doh_walk_minutes("D22", "E14") == 5

    def test_c_connector_to_south(self):
        # C ↔ A (C is central)
        assert _estimate_doh_walk_minutes("C18", "A5") == 5

    def test_c_connector_to_north(self):
        # C ↔ D
        assert _estimate_doh_walk_minutes("D10", "C5") == 5

    def test_cross_side_a_to_d(self):
        # A/B side ↔ D/E side → 12 min
        assert _estimate_doh_walk_minutes("A5", "D22") == 12

    def test_cross_side_b_to_e(self):
        assert _estimate_doh_walk_minutes("B9", "E14") == 12

    def test_cross_side_a_to_e(self):
        assert _estimate_doh_walk_minutes("A1", "E1") == 12

    def test_unknown_inbound_gate(self):
        # Unknown gate → conservative 12 min
        assert _estimate_doh_walk_minutes(None, "C18") == 12

    def test_unknown_outbound_gate(self):
        assert _estimate_doh_walk_minutes("C18", None) == 12

    def test_both_unknown(self):
        assert _estimate_doh_walk_minutes(None, None) == 12

    def test_range_gate_treated_as_unknown(self):
        # "3-6" has no concourse prefix → parsed as None → 12 min fallback
        assert _estimate_doh_walk_minutes("3-6", "C18") == 12

    def test_invalid_prefix_treated_as_unknown(self):
        # "Z10" is not a valid DOH concourse
        assert _estimate_doh_walk_minutes("Z10", "C18") == 12


class TestNonDohWalkTime:
    def test_non_doh_default(self):
        # Non-DOH airports use 10 min generic fallback
        assert _estimate_walk_minutes("NRT", "T1", "T2") == 10

    def test_non_doh_no_gates(self):
        assert _estimate_walk_minutes("SIN", None, None) == 10


# ── calculate_mct() ───────────────────────────────────────────────────────────

class TestCalculateMct:
    def test_boarding_buffer_constant(self):
        assert BOARDING_BUFFER_MINUTES == 30

    def test_actual_need_walk_plus_queue_plus_buffer(self):
        airport = make_airport("DOH", mct=90)
        inbound = make_flight(arrival_gate="C18")
        outbound = make_flight(departure_gate="C22")
        queues = [make_queue("security", 15)]
        # walk=3 (same C), queue=15, buffer=30 → actual_need=48
        result = calculate_mct(airport, inbound, outbound, transit_duration_minutes=200, queues=queues)
        assert result.actual_need_minutes == 3 + 15 + 30

    def test_queue_with_none_wait_ignored(self):
        airport = make_airport("DOH", mct=90)
        inbound = make_flight(arrival_gate="C18")
        outbound = make_flight(departure_gate="C22")
        queues = [make_queue("security", None), make_queue("immigration", 10)]
        result = calculate_mct(airport, inbound, outbound, 120, queues=queues)
        # walk=3, queue=10 (skip None), buffer=30 → 43
        assert result.actual_need_minutes == 3 + 10 + 30

    def test_buffer_equals_duration_minus_need(self):
        airport = make_airport("DOH", mct=90)
        inbound = make_flight(arrival_gate="A5")
        outbound = make_flight(departure_gate="D22")
        # walk=12 (cross-side), queue=0, buffer=30 → actual_need=42
        result = calculate_mct(airport, inbound, outbound, transit_duration_minutes=100)
        assert result.buffer_minutes == 100 - 42

    # Time pressure WITH MCT (DOH MCT = 90)

    def test_time_pressure_tight_with_mct(self):
        # buffer < MCT×1.0 = 90 → tight
        airport = make_airport("DOH", mct=90)
        inbound = make_flight(arrival_gate="C18")
        outbound = make_flight(departure_gate="C22")
        # walk=3, buffer=30 → actual_need=33; transit=80 → buffer=47 < 90 → tight
        result = calculate_mct(airport, inbound, outbound, transit_duration_minutes=80)
        assert result.time_pressure == TimePressure.TIGHT

    def test_time_pressure_normal_with_mct(self):
        # MCT×1.0 ≤ buffer ≤ MCT×2.0 (90 ≤ buffer ≤ 180) → normal
        airport = make_airport("DOH", mct=90)
        inbound = make_flight(arrival_gate="C18")
        outbound = make_flight(departure_gate="C22")
        # actual_need = 3+30=33; transit=163 → buffer=130; 90 ≤ 130 ≤ 180 → normal
        result = calculate_mct(airport, inbound, outbound, transit_duration_minutes=163)
        assert result.time_pressure == TimePressure.NORMAL

    def test_time_pressure_normal_at_mct_boundary(self):
        # buffer == MCT×1.0 exactly → normal (>= threshold)
        airport = make_airport("DOH", mct=90)
        inbound = make_flight(arrival_gate="C18")
        outbound = make_flight(departure_gate="C22")
        # actual_need=33; transit = 33+90 = 123 → buffer=90 = MCT×1.0 → normal
        result = calculate_mct(airport, inbound, outbound, transit_duration_minutes=123)
        assert result.time_pressure == TimePressure.NORMAL

    def test_time_pressure_relaxed_with_mct(self):
        # buffer > MCT×2.0 = 180 → relaxed
        airport = make_airport("DOH", mct=90)
        inbound = make_flight(arrival_gate="C18")
        outbound = make_flight(departure_gate="C22")
        # actual_need=33; transit=220 → buffer=187 > 180 → relaxed
        result = calculate_mct(airport, inbound, outbound, transit_duration_minutes=220)
        assert result.time_pressure == TimePressure.RELAXED

    # Time pressure WITHOUT MCT (60/120 conservative fixed values)

    def test_time_pressure_tight_no_mct(self):
        airport = make_airport("DOH", mct=None)
        inbound = make_flight(arrival_gate="C18")
        outbound = make_flight(departure_gate="C22")
        # actual_need=33; transit=70 → buffer=37 < 60 → tight
        result = calculate_mct(airport, inbound, outbound, transit_duration_minutes=70)
        assert result.time_pressure == TimePressure.TIGHT
        assert result.mct_minutes is None

    def test_time_pressure_normal_no_mct(self):
        airport = make_airport("DOH", mct=None)
        inbound = make_flight(arrival_gate="C18")
        outbound = make_flight(departure_gate="C22")
        # actual_need=33; transit=103 → buffer=70; 60 ≤ 70 ≤ 120 → normal
        result = calculate_mct(airport, inbound, outbound, transit_duration_minutes=103)
        assert result.time_pressure == TimePressure.NORMAL

    def test_time_pressure_relaxed_no_mct(self):
        airport = make_airport("DOH", mct=None)
        inbound = make_flight(arrival_gate="C18")
        outbound = make_flight(departure_gate="C22")
        # actual_need=33; transit=165 → buffer=132 > 120 → relaxed
        result = calculate_mct(airport, inbound, outbound, transit_duration_minutes=165)
        assert result.time_pressure == TimePressure.RELAXED

    def test_time_pressure_normal_at_no_mct_lower_boundary(self):
        airport = make_airport("DOH", mct=None)
        inbound = make_flight(arrival_gate="C18")
        outbound = make_flight(departure_gate="C22")
        # actual_need=33; transit=93 → buffer=60 = threshold → normal (>= 60)
        result = calculate_mct(airport, inbound, outbound, transit_duration_minutes=93)
        assert result.time_pressure == TimePressure.NORMAL

    # Source type

    def test_source_type_rule_when_mct_known(self):
        airport = make_airport("DOH", mct=90)
        inbound = make_flight(arrival_gate="C18")
        outbound = make_flight(departure_gate="C22")
        result = calculate_mct(airport, inbound, outbound, 180)
        assert result.source_type == SourceType.RULE

    def test_source_type_unknown_when_no_mct(self):
        airport = make_airport("DOH", mct=None)
        inbound = make_flight(arrival_gate="C18")
        outbound = make_flight(departure_gate="C22")
        result = calculate_mct(airport, inbound, outbound, 180)
        assert result.source_type == SourceType.UNKNOWN

    def test_doh_source_url_set(self):
        airport = make_airport("DOH", mct=90)
        inbound = make_flight(arrival_gate="C18")
        outbound = make_flight(departure_gate="C22")
        result = calculate_mct(airport, inbound, outbound, 180)
        assert result.source_url is not None
        assert "doha" in result.source_url.lower()

    def test_non_doh_source_url_none(self):
        airport = make_airport("NRT", mct=60)
        inbound = make_flight(departure_iata="PVG", arrival_iata="NRT")
        outbound = make_flight(departure_iata="NRT", arrival_iata="LHR")
        result = calculate_mct(airport, inbound, outbound, 120)
        assert result.source_url is None

    # MCTResult fields

    def test_mct_result_fields(self):
        airport = make_airport("DOH", mct=90)
        inbound = make_flight(arrival_gate="A5")
        outbound = make_flight(departure_gate="D22")
        result = calculate_mct(airport, inbound, outbound, transit_duration_minutes=150)
        assert isinstance(result, MCTResult)
        assert result.mct_minutes == 90
        assert result.transit_duration_minutes == 150
        assert result.actual_need_minutes == 12 + 30  # cross-side + boarding
        assert result.buffer_minutes == 150 - 42

    def test_no_queues_param(self):
        airport = make_airport("DOH", mct=90)
        inbound = make_flight(arrival_gate="C18")
        outbound = make_flight(departure_gate="C22")
        # Should not raise even with default None queues
        result = calculate_mct(airport, inbound, outbound, 120)
        assert result.actual_need_minutes == 3 + 30  # walk + boarding only
