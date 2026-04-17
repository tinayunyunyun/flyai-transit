"""
Tests for app.models — verifies Pydantic schemas can deserialize golden fixtures.

Golden fixtures represent three Aviationstack flight status states:
  - qr570_scheduled.json: scheduled, gate range "3-6", many nulls
  - qr123_active.json: active, gate "C18", delay=20, live position complete
  - qr123_landed.json: landed, actual times, delay=19, live=null
"""

import json
from pathlib import Path

import pytest

from app.models import (
    AviationstackResponse,
    FlightStatus,
    LivePosition,
    FlightEndpoint,
)

FIXTURE_DIR = Path(__file__).parent / "fixtures" / "aviationstack"


def load_fixture(name: str) -> dict:
    """Load a golden fixture JSON file."""
    path = FIXTURE_DIR / name
    assert path.exists(), f"Fixture not found: {path}"
    with open(path) as f:
        return json.load(f)


# ── Full response deserialization ────────────────────────────────────────────


class TestAviationstackResponse:
    """Test that the full API response envelope can be parsed."""

    def test_scheduled_response(self):
        raw = load_fixture("qr570_scheduled.json")
        resp = AviationstackResponse.model_validate(raw)
        assert resp.pagination.count == 3
        assert resp.pagination.total == 1511
        assert len(resp.data) == 1

    def test_active_response(self):
        raw = load_fixture("qr123_active.json")
        resp = AviationstackResponse.model_validate(raw)
        assert resp.pagination.count == 1
        assert len(resp.data) == 1

    def test_landed_response(self):
        raw = load_fixture("qr123_landed.json")
        resp = AviationstackResponse.model_validate(raw)
        assert resp.pagination.count == 1
        assert len(resp.data) == 1


# ── FlightStatus individual parsing ─────────────────────────────────────────


class TestFlightStatusScheduled:
    """qr570_scheduled: scheduled state with heavy nulls."""

    @pytest.fixture
    def flight(self) -> FlightStatus:
        raw = load_fixture("qr570_scheduled.json")
        return FlightStatus.model_validate(raw["data"][0])

    def test_basic_fields(self, flight: FlightStatus):
        assert flight.flight_status == "scheduled"
        assert flight.flight_date == "2026-04-10"

    def test_departure(self, flight: FlightStatus):
        assert flight.departure.iata == "DOH"
        assert flight.departure.terminal is None  # DOH single-terminal
        assert flight.departure.gate == "3-6"  # Range value!
        assert flight.departure.delay is None
        assert flight.departure.actual is None

    def test_arrival(self, flight: FlightStatus):
        assert flight.arrival.iata == "DEL"
        assert flight.arrival.terminal == "3"
        assert flight.arrival.baggage is None

    def test_airline(self, flight: FlightStatus):
        assert flight.airline.iata == "QR"
        assert flight.airline.name == "Qatar Airways"

    def test_flight_info(self, flight: FlightStatus):
        assert flight.flight.iata == "QR570"
        assert flight.flight.number == "570"
        assert flight.flight.codeshared is None

    def test_aircraft_null(self, flight: FlightStatus):
        assert flight.aircraft is None

    def test_live_null(self, flight: FlightStatus):
        assert flight.live is None


class TestFlightStatusActive:
    """qr123_active: active state with complete data including live tracking."""

    @pytest.fixture
    def flight(self) -> FlightStatus:
        raw = load_fixture("qr123_active.json")
        return FlightStatus.model_validate(raw["data"][0])

    def test_basic_fields(self, flight: FlightStatus):
        assert flight.flight_status == "active"
        assert flight.flight_date == "2026-04-10"

    def test_departure_gate_exact(self, flight: FlightStatus):
        assert flight.departure.gate == "C18"
        assert flight.departure.terminal is None  # DOH quirk
        assert flight.departure.delay == 20

    def test_departure_times(self, flight: FlightStatus):
        assert flight.departure.scheduled is not None
        assert flight.departure.actual is not None
        assert flight.departure.actual_runway is not None

    def test_arrival(self, flight: FlightStatus):
        assert flight.arrival.iata == "MXP"
        assert flight.arrival.terminal == "1"
        assert flight.arrival.baggage is None

    def test_aircraft_present(self, flight: FlightStatus):
        assert flight.aircraft is not None
        assert flight.aircraft.registration == "A7-BHF"
        assert flight.aircraft.iata == "B789"
        assert flight.aircraft.icao24 == "06A2E9"

    def test_live_position_complete(self, flight: FlightStatus):
        """Free tier surprisingly includes full live tracking data."""
        assert flight.live is not None
        assert flight.live.latitude == pytest.approx(31.1145)
        assert flight.live.longitude == pytest.approx(30.1739)
        assert flight.live.altitude == 12192
        assert flight.live.direction == 303
        assert flight.live.speed_horizontal == pytest.approx(788.952)
        assert flight.live.is_ground is False

    def test_flight_info(self, flight: FlightStatus):
        assert flight.flight.iata == "QR123"


class TestFlightStatusLanded:
    """qr123_landed: landed state with complete actual times."""

    @pytest.fixture
    def flight(self) -> FlightStatus:
        raw = load_fixture("qr123_landed.json")
        return FlightStatus.model_validate(raw["data"][0])

    def test_basic_fields(self, flight: FlightStatus):
        assert flight.flight_status == "landed"
        assert flight.flight_date == "2026-04-09"

    def test_departure(self, flight: FlightStatus):
        assert flight.departure.gate == "B9"
        assert flight.departure.delay == 19
        assert flight.departure.actual is not None

    def test_arrival_complete(self, flight: FlightStatus):
        """Landed flights have complete actual arrival data."""
        assert flight.arrival.iata == "MXP"
        assert flight.arrival.delay == 19
        assert flight.arrival.actual is not None
        assert flight.arrival.estimated is not None
        assert flight.arrival.actual_runway is not None

    def test_aircraft_partial(self, flight: FlightStatus):
        """Landed flights may have partial aircraft data."""
        assert flight.aircraft is not None
        assert flight.aircraft.icao24 == "06A2F1"
        assert flight.aircraft.registration is None

    def test_live_null_after_landing(self, flight: FlightStatus):
        """Live position is null after the plane has landed."""
        assert flight.live is None


# ── Edge cases ───────────────────────────────────────────────────────────────


class TestEdgeCases:
    """Test model robustness with edge cases from the real API."""

    def test_gate_range_is_string(self):
        """Gate "3-6" is a valid string, not parsed as math."""
        ep = FlightEndpoint(gate="3-6")
        assert ep.gate == "3-6"
        assert isinstance(ep.gate, str)

    def test_gate_exact_with_prefix(self):
        """Gate "C18" preserves letter prefix for concourse mapping."""
        ep = FlightEndpoint(gate="C18")
        assert ep.gate == "C18"

    def test_all_null_endpoint(self):
        """Endpoint with all nulls is valid (worst-case API response)."""
        ep = FlightEndpoint()
        assert ep.airport is None
        assert ep.gate is None
        assert ep.delay is None

    def test_live_position_standalone(self):
        """LivePosition can be constructed standalone."""
        lp = LivePosition(
            latitude=31.1145,
            longitude=30.1739,
            altitude=12192,
            direction=303,
            speed_horizontal=788.952,
            is_ground=False,
        )
        assert lp.latitude == pytest.approx(31.1145)

    def test_fixture_meta_ignored(self):
        """The _meta field we added to fixtures is ignored by Pydantic."""
        raw = load_fixture("qr123_active.json")
        assert "_meta" in raw
        resp = AviationstackResponse.model_validate(raw)
        assert len(resp.data) == 1
