"""
Tests for app/core/delay.py — Mode B 延误应急逻辑。

Covers:
  - Verdict calculation: CAN_MAKE_IT / UNLIKELY / IMPOSSIBLE
  - Safety margin: remaining > actual_need+15 → CAN_MAKE_IT
  - alternative_flights population for UNLIKELY / IMPOSSIBLE
  - alternative_flights sorting: same_airline=True first
  - Fallback alternative created when none provided + verdict in UNLIKELY/IMPOSSIBLE
  - CAN_MAKE_IT → no alternative_flights in output
  - Four required quantitative fields: mct_minutes, remaining_transit_minutes,
    actual_need_minutes, verdict
  - rush_steps present for CAN_MAKE_IT / UNLIKELY
  - rebooking_info present for UNLIKELY / IMPOSSIBLE
  - live_position card appears only when flight_status == "active"
"""

from datetime import datetime, timezone

import pytest

from app.core.delay import assess_delay
from app.models import (
    Airport,
    AlternativeFlight,
    DelayPlan,
    DelayVerdict,
    Flight,
    LivePosition,
    MCTResult,
    SourceType,
    TimePressure,
)


# ── Fixtures ──────────────────────────────────────────────────────────────────

def make_airport(iata: str = "DOH") -> Airport:
    return Airport(
        iata=iata,
        name="Test Airport",
        mct_international_minutes=45,
        source_type=SourceType.RULE,
    )


def make_flight(
    iata: str = "QR123",
    airline_iata: str = "QR",
    airline_name: str = "Qatar Airways",
    departure_iata: str = "PVG",
    arrival_iata: str = "DOH",
    departure_gate: str | None = "C18",
    status: str | None = None,
) -> Flight:
    return Flight(
        flight_iata=iata,
        airline_iata=airline_iata,
        airline_name=airline_name,
        departure_iata=departure_iata,
        arrival_iata=arrival_iata,
        departure_gate=departure_gate,
        source_type=SourceType.RULE,
        status=status,
    )


def make_mct(actual_need: int = 45, mct_minutes: int | None = 45) -> MCTResult:
    return MCTResult(
        mct_minutes=mct_minutes,
        actual_need_minutes=actual_need,
        transit_duration_minutes=120,
        buffer_minutes=120 - actual_need,
        time_pressure=TimePressure.NORMAL,
        source_type=SourceType.RULE,
    )


def make_alternative(
    flight_iata: str = "QR456",
    same_airline: bool = True,
    departure: datetime | None = None,
) -> AlternativeFlight:
    return AlternativeFlight(
        flight_iata=flight_iata,
        airline_name="Qatar Airways",
        scheduled_departure=departure,
        same_airline=same_airline,
        rebooking_note="联程票可免费改签",
        source_type=SourceType.RULE,
    )


# ── Verdict calculation ───────────────────────────────────────────────────────

class TestVerdictCalculation:
    def test_can_make_it_when_enough_buffer(self):
        # remaining = 120-30=90; actual_need=45; 90 > 45+15=60 → CAN_MAKE_IT
        plan = assess_delay(
            transit_airport=make_airport(),
            inbound_flight=make_flight(),
            outbound_flight=make_flight("QR456", departure_iata="DOH", arrival_iata="LHR"),
            delay_minutes=30,
            original_transit_minutes=120,
            mct=make_mct(actual_need=45),
        )
        assert plan.verdict == DelayVerdict.CAN_MAKE_IT

    def test_unlikely_at_safety_margin_boundary(self):
        # remaining = 120-60=60; actual_need=45; actual_need < 60 ≤ 45+15 → UNLIKELY
        plan = assess_delay(
            transit_airport=make_airport(),
            inbound_flight=make_flight(),
            outbound_flight=make_flight("QR456", departure_iata="DOH", arrival_iata="LHR"),
            delay_minutes=60,
            original_transit_minutes=120,
            mct=make_mct(actual_need=45),
        )
        assert plan.verdict == DelayVerdict.UNLIKELY

    def test_unlikely_when_remaining_just_above_actual_need(self):
        # remaining = 120-70=50; actual_need=45; 45 < 50 ≤ 60 → UNLIKELY
        plan = assess_delay(
            transit_airport=make_airport(),
            inbound_flight=make_flight(),
            outbound_flight=make_flight("QR456", departure_iata="DOH", arrival_iata="LHR"),
            delay_minutes=70,
            original_transit_minutes=120,
            mct=make_mct(actual_need=45),
        )
        assert plan.verdict == DelayVerdict.UNLIKELY

    def test_impossible_when_remaining_equals_actual_need(self):
        # remaining == actual_need → IMPOSSIBLE (not > actual_need)
        plan = assess_delay(
            transit_airport=make_airport(),
            inbound_flight=make_flight(),
            outbound_flight=make_flight("QR456", departure_iata="DOH", arrival_iata="LHR"),
            delay_minutes=75,
            original_transit_minutes=120,
            mct=make_mct(actual_need=45),
        )
        assert plan.verdict == DelayVerdict.IMPOSSIBLE

    def test_impossible_when_remaining_less_than_actual_need(self):
        # remaining = 120-100=20; actual_need=45; 20 < 45 → IMPOSSIBLE
        plan = assess_delay(
            transit_airport=make_airport(),
            inbound_flight=make_flight(),
            outbound_flight=make_flight("QR456", departure_iata="DOH", arrival_iata="LHR"),
            delay_minutes=100,
            original_transit_minutes=120,
            mct=make_mct(actual_need=45),
        )
        assert plan.verdict == DelayVerdict.IMPOSSIBLE

    def test_impossible_when_delay_exceeds_original_transit(self):
        # remaining = 60-90=-30; actual_need=45 → IMPOSSIBLE
        plan = assess_delay(
            transit_airport=make_airport(),
            inbound_flight=make_flight(),
            outbound_flight=make_flight("QR456", departure_iata="DOH", arrival_iata="LHR"),
            delay_minutes=90,
            original_transit_minutes=60,
            mct=make_mct(actual_need=45),
        )
        assert plan.verdict == DelayVerdict.IMPOSSIBLE


# ── Quantitative fields (SPEC §4.4) ──────────────────────────────────────────

class TestQuantitativeFields:
    def test_four_required_fields_present(self):
        plan = assess_delay(
            transit_airport=make_airport(),
            inbound_flight=make_flight(),
            outbound_flight=make_flight("QR456", departure_iata="DOH", arrival_iata="LHR"),
            delay_minutes=30,
            original_transit_minutes=120,
            mct=make_mct(actual_need=45, mct_minutes=45),
        )
        assert plan.mct_minutes == 45
        assert plan.remaining_transit_minutes == 90
        assert plan.actual_need_minutes == 45
        assert plan.verdict is not None

    def test_remaining_transit_calculated_correctly(self):
        plan = assess_delay(
            transit_airport=make_airport(),
            inbound_flight=make_flight(),
            outbound_flight=make_flight("QR456", departure_iata="DOH", arrival_iata="LHR"),
            delay_minutes=50,
            original_transit_minutes=150,
            mct=make_mct(actual_need=45),
        )
        assert plan.remaining_transit_minutes == 100  # 150 - 50

    def test_mct_minutes_none_propagated(self):
        plan = assess_delay(
            transit_airport=make_airport(),
            inbound_flight=make_flight(),
            outbound_flight=make_flight("QR456", departure_iata="DOH", arrival_iata="LHR"),
            delay_minutes=30,
            original_transit_minutes=120,
            mct=make_mct(actual_need=45, mct_minutes=None),
        )
        assert plan.mct_minutes is None


# ── Alternative flights (SPEC §4.3) ──────────────────────────────────────────

class TestAlternativeFlights:
    def test_can_make_it_no_alternatives(self):
        plan = assess_delay(
            transit_airport=make_airport(),
            inbound_flight=make_flight(),
            outbound_flight=make_flight("QR456", departure_iata="DOH", arrival_iata="LHR"),
            delay_minutes=30,
            original_transit_minutes=120,
            mct=make_mct(actual_need=45),
        )
        # CAN_MAKE_IT → no alternative_flights needed
        assert plan.alternative_flights is None

    def test_unlikely_alternative_flights_not_empty(self):
        """UNLIKELY → alternative_flights must be non-empty (SPEC §4.4)."""
        plan = assess_delay(
            transit_airport=make_airport(),
            inbound_flight=make_flight(),
            outbound_flight=make_flight("QR456", departure_iata="DOH", arrival_iata="LHR"),
            delay_minutes=60,
            original_transit_minutes=120,
            mct=make_mct(actual_need=45),
            alternative_flights=None,  # no pre-fetched alternatives
        )
        assert plan.verdict == DelayVerdict.UNLIKELY
        assert plan.alternative_flights is not None
        assert len(plan.alternative_flights) > 0

    def test_impossible_alternative_flights_not_empty(self):
        """IMPOSSIBLE → alternative_flights must be non-empty (SPEC §4.4)."""
        plan = assess_delay(
            transit_airport=make_airport(),
            inbound_flight=make_flight(),
            outbound_flight=make_flight("QR456", departure_iata="DOH", arrival_iata="LHR"),
            delay_minutes=100,
            original_transit_minutes=120,
            mct=make_mct(actual_need=45),
            alternative_flights=None,
        )
        assert plan.verdict == DelayVerdict.IMPOSSIBLE
        assert plan.alternative_flights is not None
        assert len(plan.alternative_flights) > 0

    def test_same_airline_alternatives_sorted_first(self):
        """same_airline=True alternatives must appear before others."""
        now = datetime(2026, 4, 10, 12, 0, tzinfo=timezone.utc)
        alts = [
            make_alternative("XX100", same_airline=False, departure=datetime(2026, 4, 10, 10, 0, tzinfo=timezone.utc)),
            make_alternative("QR200", same_airline=True, departure=datetime(2026, 4, 10, 11, 0, tzinfo=timezone.utc)),
            make_alternative("XX200", same_airline=False, departure=datetime(2026, 4, 10, 12, 0, tzinfo=timezone.utc)),
        ]
        plan = assess_delay(
            transit_airport=make_airport(),
            inbound_flight=make_flight(),
            outbound_flight=make_flight("QR456", departure_iata="DOH", arrival_iata="LHR"),
            delay_minutes=80,
            original_transit_minutes=120,
            mct=make_mct(actual_need=45),
            alternative_flights=alts,
        )
        assert plan.verdict in (DelayVerdict.UNLIKELY, DelayVerdict.IMPOSSIBLE)
        assert plan.alternative_flights is not None
        first = plan.alternative_flights[0]
        assert first.same_airline is True, "same_airline=True should sort first"

    def test_same_departure_time_within_same_airline_group(self):
        """Within same_airline=True group, earlier departure comes first."""
        t1 = datetime(2026, 4, 10, 10, 0, tzinfo=timezone.utc)
        t2 = datetime(2026, 4, 10, 14, 0, tzinfo=timezone.utc)
        alts = [
            make_alternative("QR999", same_airline=True, departure=t2),
            make_alternative("QR111", same_airline=True, departure=t1),
        ]
        plan = assess_delay(
            transit_airport=make_airport(),
            inbound_flight=make_flight(),
            outbound_flight=make_flight("QR456", departure_iata="DOH", arrival_iata="LHR"),
            delay_minutes=80,
            original_transit_minutes=120,
            mct=make_mct(actual_need=45),
            alternative_flights=alts,
        )
        assert plan.alternative_flights[0].flight_iata == "QR111"

    def test_provided_alternatives_passed_through(self):
        """Pre-fetched alternatives must appear in the result."""
        alt = make_alternative("QR789")
        plan = assess_delay(
            transit_airport=make_airport(),
            inbound_flight=make_flight(),
            outbound_flight=make_flight("QR456", departure_iata="DOH", arrival_iata="LHR"),
            delay_minutes=80,
            original_transit_minutes=120,
            mct=make_mct(actual_need=45),
            alternative_flights=[alt],
        )
        assert plan.alternative_flights is not None
        iatas = [f.flight_iata for f in plan.alternative_flights]
        assert "QR789" in iatas


# ── rush_steps and rebooking_info ──────────────────────────────────────────────

class TestActionContent:
    def test_can_make_it_has_rush_steps(self):
        plan = assess_delay(
            transit_airport=make_airport(),
            inbound_flight=make_flight(),
            outbound_flight=make_flight("QR456", departure_iata="DOH", arrival_iata="LHR"),
            delay_minutes=30,
            original_transit_minutes=120,
            mct=make_mct(actual_need=45),
        )
        assert plan.rush_steps is not None
        assert len(plan.rush_steps) > 0

    def test_can_make_it_no_rebooking_info(self):
        plan = assess_delay(
            transit_airport=make_airport(),
            inbound_flight=make_flight(),
            outbound_flight=make_flight("QR456", departure_iata="DOH", arrival_iata="LHR"),
            delay_minutes=30,
            original_transit_minutes=120,
            mct=make_mct(actual_need=45),
        )
        assert plan.rebooking_info is None

    def test_unlikely_has_both_rush_and_rebooking(self):
        plan = assess_delay(
            transit_airport=make_airport(),
            inbound_flight=make_flight(),
            outbound_flight=make_flight("QR456", departure_iata="DOH", arrival_iata="LHR"),
            delay_minutes=60,
            original_transit_minutes=120,
            mct=make_mct(actual_need=45),
        )
        assert plan.rush_steps is not None
        assert plan.rebooking_info is not None

    def test_impossible_has_rebooking_no_rush(self):
        plan = assess_delay(
            transit_airport=make_airport(),
            inbound_flight=make_flight(),
            outbound_flight=make_flight("QR456", departure_iata="DOH", arrival_iata="LHR"),
            delay_minutes=100,
            original_transit_minutes=120,
            mct=make_mct(actual_need=45),
        )
        assert plan.rebooking_info is not None
        assert plan.rush_steps is None


# ── DelayPlan structure ────────────────────────────────────────────────────────

class TestDelayPlanStructure:
    def test_plan_has_cards(self):
        plan = assess_delay(
            transit_airport=make_airport(),
            inbound_flight=make_flight(),
            outbound_flight=make_flight("QR456", departure_iata="DOH", arrival_iata="LHR"),
            delay_minutes=30,
            original_transit_minutes=120,
            mct=make_mct(actual_need=45),
        )
        assert isinstance(plan.cards, list)
        assert len(plan.cards) >= 1

    def test_plan_has_valid_uuid(self):
        import uuid
        plan = assess_delay(
            transit_airport=make_airport(),
            inbound_flight=make_flight(),
            outbound_flight=make_flight("QR456", departure_iata="DOH", arrival_iata="LHR"),
            delay_minutes=30,
            original_transit_minutes=120,
            mct=make_mct(actual_need=45),
        )
        # Should not raise
        uuid.UUID(plan.plan_id)

    def test_live_position_card_when_active_flight(self):
        live = LivePosition(
            latitude=25.0,
            longitude=51.0,
            altitude=10000,
            speed_horizontal=800,
            direction=270,
        )
        inbound = make_flight(status="active")
        plan = assess_delay(
            transit_airport=make_airport(),
            inbound_flight=inbound,
            outbound_flight=make_flight("QR456", departure_iata="DOH", arrival_iata="LHR"),
            delay_minutes=30,
            original_transit_minutes=120,
            mct=make_mct(actual_need=45),
            live_position=live,
        )
        card_types = [c.card_type for c in plan.cards]
        assert "airport_map" in card_types

    def test_no_live_card_when_not_active(self):
        live = LivePosition(latitude=25.0, longitude=51.0)
        inbound = make_flight(status="landed")
        plan = assess_delay(
            transit_airport=make_airport(),
            inbound_flight=inbound,
            outbound_flight=make_flight("QR456", departure_iata="DOH", arrival_iata="LHR"),
            delay_minutes=30,
            original_transit_minutes=120,
            mct=make_mct(actual_need=45),
            live_position=live,
        )
        card_types = [c.card_type for c in plan.cards]
        assert "airport_map" not in card_types
