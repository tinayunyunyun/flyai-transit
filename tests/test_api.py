"""
Tests for app/api.py — FastAPI endpoint integration tests.

All tests run with AVIATIONSTACK_USE_FIXTURE=1 (fixture mode, no real API calls).
Queue fetcher is mocked to avoid real HTTP calls in CI.
"""

import os
import pytest
from unittest.mock import AsyncMock, patch
from fastapi.testclient import TestClient

os.environ.setdefault("AVIATIONSTACK_USE_FIXTURE", "1")

from app.api import app  # noqa: E402


@pytest.fixture(autouse=True)
def mock_queue_fetcher():
    """Prevent real HTTP calls to queue data sources in all API tests."""
    with patch("app.core.compose.fetch_queue_data", new=AsyncMock(return_value=[])):
        yield


@pytest.fixture
def client() -> TestClient:
    return TestClient(app)


# ── Health check ──────────────────────────────────────────────────────────────

def test_health(client: TestClient) -> None:
    r = client.get("/health")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok"
    assert "version" in body


# ── POST /v1/plan ─────────────────────────────────────────────────────────────

def test_plan_basic(client: TestClient) -> None:
    """Basic plan request returns TransitPlan with all required fields."""
    r = client.post("/v1/plan", json={
        "inbound_flight": "QR123",
        "outbound_flight": "QR456",
        "transit_airport": "DOH",
    })
    assert r.status_code == 200, r.text
    body = r.json()

    # Top-level required fields
    assert "plan_id" in body
    assert "share_url" in body
    assert "doh" in body["plan_id"].lower()
    assert body["share_url"].startswith("http")  # F5: base URL configurable via FLYAI_SHARE_BASE_URL
    assert "/plan/" in body["share_url"]

    # Six modules
    assert "transit_airport" in body
    assert "inbound_flight" in body
    assert "outbound_flight" in body
    assert "immigration" in body
    assert "baggage_decision" in body
    assert "visa_check" in body
    assert "mct" in body
    assert "steps" in body
    assert "cards" in body

    # Transit airport is DOH
    assert body["transit_airport"]["iata"] == "DOH"
    assert body["transit_airport"]["has_single_terminal"] is True

    # DOH does not require immigration for international transfer
    assert body["immigration"]["required"] is False

    # Cards are non-empty
    assert len(body["cards"]) > 0

    # Steps are non-empty
    assert len(body["steps"]) > 0


def test_plan_with_nationality(client: TestClient) -> None:
    """Plan with CN nationality returns visa check result."""
    r = client.post("/v1/plan", json={
        "inbound_flight": "QR123",
        "outbound_flight": "QR456",
        "transit_airport": "DOH",
        "nationality": "CN",
    })
    assert r.status_code == 200, r.text
    body = r.json()

    visa = body["visa_check"]
    assert "verdict" in visa
    assert visa["verdict"] in ("twov_eligible", "not_required", "required", "unknown")
    assert "disclaimer" in visa
    assert len(visa["disclaimer"]) > 0


def test_plan_no_absolute_visa_claim(client: TestClient) -> None:
    """Visa check must not make absolute statements."""
    r = client.post("/v1/plan", json={
        "inbound_flight": "QR123",
        "outbound_flight": "QR456",
        "transit_airport": "DOH",
        "nationality": "CN",
    })
    assert r.status_code == 200
    visa_summary = r.json()["visa_check"]["summary"]
    assert "肯定可以" not in visa_summary
    assert "Shore Pass" not in visa_summary


def test_plan_mct_fields(client: TestClient) -> None:
    """MCT result must have required quantitative fields."""
    r = client.post("/v1/plan", json={
        "inbound_flight": "QR123",
        "outbound_flight": "QR456",
        "transit_airport": "DOH",
    })
    assert r.status_code == 200
    mct = r.json()["mct"]
    assert mct["actual_need_minutes"] > 0
    assert "buffer_minutes" in mct
    assert mct["time_pressure"] in ("relaxed", "normal", "tight")


def test_plan_separate_ticket_baggage(client: TestClient) -> None:
    """Separate ticket should trigger recheck_required for baggage."""
    r = client.post("/v1/plan", json={
        "inbound_flight": "QR123",
        "outbound_flight": "LH456",
        "transit_airport": "DOH",
        "separate_ticket": True,
    })
    assert r.status_code == 200
    baggage = r.json()["baggage_decision"]
    assert baggage["verdict"] == "recheck_required"
    assert baggage["source_type"] == "rule"


def test_plan_stored_and_retrievable(client: TestClient) -> None:
    """Plan stored via POST /v1/plan can be retrieved via GET /plan/{id}."""
    r = client.post("/v1/plan", json={
        "inbound_flight": "QR123",
        "outbound_flight": "QR456",
        "transit_airport": "DOH",
    })
    assert r.status_code == 200
    plan_id = r.json()["plan_id"]

    r2 = client.get(f"/plan/{plan_id}")
    assert r2.status_code == 200
    body2 = r2.json()
    assert body2["plan_id"] == plan_id


# ── POST /v1/delay ────────────────────────────────────────────────────────────

def test_delay_basic(client: TestClient) -> None:
    """Delay plan returns 4 required fields: mct_minutes, remaining, actual_need, verdict."""
    r = client.post("/v1/delay", json={
        "inbound_flight": "QR123",
        "outbound_flight": "QR456",
        "transit_airport": "DOH",
        "delay_minutes": 40,
    })
    assert r.status_code == 200, r.text
    body = r.json()

    # 4 required delay fields
    assert "mct_minutes" in body        # may be null
    assert "remaining_transit_minutes" in body
    assert "actual_need_minutes" in body
    assert "verdict" in body

    # Verify semantics
    assert body["delay_minutes"] == 40
    assert body["verdict"] in ("can_make_it", "unlikely", "impossible")
    assert body["remaining_transit_minutes"] < body["original_transit_minutes"]
    assert body["actual_need_minutes"] > 0

    # plan_id must contain 'delay'
    assert "delay" in body["plan_id"]
    assert body["share_url"].startswith("http")  # F5: base URL configurable via FLYAI_SHARE_BASE_URL
    assert "/plan/" in body["share_url"]


def test_delay_verdict_can_make_it(client: TestClient) -> None:
    """Small delay (5 min) should be can_make_it given long transit."""
    r = client.post("/v1/delay", json={
        "inbound_flight": "QR123",
        "outbound_flight": "QR456",
        "transit_airport": "DOH",
        "delay_minutes": 5,
    })
    assert r.status_code == 200
    # With short delay and default 180 min transit, should be can_make_it
    assert r.json()["verdict"] == "can_make_it"


def test_delay_verdict_impossible(client: TestClient) -> None:
    """Massive delay (300 min) should be impossible."""
    r = client.post("/v1/delay", json={
        "inbound_flight": "QR123",
        "outbound_flight": "QR456",
        "transit_airport": "DOH",
        "delay_minutes": 300,
    })
    assert r.status_code == 200
    assert r.json()["verdict"] == "impossible"


def test_delay_stored_and_retrievable(client: TestClient) -> None:
    """Delay plan stored via POST can be retrieved via GET."""
    r = client.post("/v1/delay", json={
        "inbound_flight": "QR123",
        "outbound_flight": "QR456",
        "transit_airport": "DOH",
        "delay_minutes": 40,
    })
    assert r.status_code == 200
    plan_id = r.json()["plan_id"]

    r2 = client.get(f"/plan/{plan_id}")
    assert r2.status_code == 200
    assert r2.json()["plan_id"] == plan_id


# ── GET /plan/{id} ────────────────────────────────────────────────────────────

def test_get_plan_not_found(client: TestClient) -> None:
    """GET /plan/{id} returns 404 for unknown IDs."""
    r = client.get("/plan/non-existent-plan-id-12345")
    assert r.status_code == 404
    assert "not found" in r.json()["detail"].lower()


# ── POST /v1/baggage ──────────────────────────────────────────────────────────

def test_baggage_same_airline(client: TestClient) -> None:
    """Same airline (QR+QR) on same ticket = likely_through."""
    r = client.post("/v1/baggage", json={
        "inbound_flight": "QR123",
        "outbound_flight": "QR456",
        "transit_airport": "DOH",
        "separate_ticket": False,
    })
    assert r.status_code == 200
    body = r.json()
    assert body["verdict"] == "likely_through"
    assert body["source_type"] == "rule"


def test_baggage_separate_ticket(client: TestClient) -> None:
    """Separate ticket (QR+LH) = recheck_required."""
    r = client.post("/v1/baggage", json={
        "inbound_flight": "QR123",
        "outbound_flight": "LH456",
        "transit_airport": "DOH",
        "separate_ticket": True,
    })
    assert r.status_code == 200
    body = r.json()
    assert body["verdict"] == "recheck_required"
    assert body["judgment_level"] in (1, 2, 3)
    assert len(body["how_to_confirm"]) > 0
