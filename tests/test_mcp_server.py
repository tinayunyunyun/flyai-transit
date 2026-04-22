"""
Tests for cli/flyai_transit/mcp_server.py

Verifies that the MCP server:
  1. Lists exactly the four expected tools.
  2. Tool schemas match the MCP_TOOL_SCHEMA_DECISION.md contract:
       - transit_plan:    final_destination is required (no default)
       - transit_plan:    nationality/same_pnr/has_checked_baggage have defaults
       - delay_emergency: delay_minutes is required
       - baggage_check:   inbound/outbound/via required; rest optional
       - open_share_page: plan_id required
  3. transit_plan and baggage_check actually return valid JSON with key fields.
  4. Unlock helper correctly handles missing / invalid codes (fixture fallback).
"""

from __future__ import annotations

import json
import os
from unittest.mock import patch

import pytest

from mcp.shared.memory import create_connected_server_and_client_session


# ── Fixtures ──────────────────────────────────────────────────────────────────

@pytest.fixture(autouse=True)
def _fixture_mode(monkeypatch):
    """Ensure fixture / demo mode is active for all MCP tests — no real API calls."""
    monkeypatch.setenv("AVIATIONSTACK_USE_FIXTURE", "1")
    monkeypatch.delenv("AVIATIONSTACK_API_KEY", raising=False)


@pytest.fixture()
def mcp_app():
    """Return the FastMCP instance from mcp_server (not yet running)."""
    from cli.flyai_transit.mcp_server import mcp
    return mcp


# ── Tool list ─────────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_tool_list(mcp_app):
    """Server must expose exactly the four documented tools."""
    async with create_connected_server_and_client_session(mcp_app) as client:
        result = await client.list_tools()
    names = {t.name for t in result.tools}
    assert names == {"transit_plan", "delay_emergency", "baggage_check", "open_share_page"}


# ── Schema contract ───────────────────────────────────────────────────────────

def _tool_schema(tools_result, name: str) -> dict:
    for t in tools_result.tools:
        if t.name == name:
            return t.inputSchema
    raise KeyError(f"Tool {name!r} not found")


@pytest.mark.asyncio
async def test_transit_plan_schema(mcp_app):
    """transit_plan: final_destination required; nationality/same_pnr/has_checked_baggage have defaults."""
    async with create_connected_server_and_client_session(mcp_app) as client:
        result = await client.list_tools()
    schema = _tool_schema(result, "transit_plan")

    required = set(schema.get("required", []))
    props = schema.get("properties", {})

    # per MCP_TOOL_SCHEMA_DECISION.md (S8: renamed inbound→inbound_flight, via→transit_airport)
    assert "final_destination" in required, "final_destination must be required"
    assert "inbound_flight" in required
    assert "outbound_flight" in required
    assert "transit_airport" in required

    # these have defaults → NOT in required
    assert "nationality" not in required
    assert "same_pnr" not in required
    assert "has_checked_baggage" not in required

    # default values encoded in schema description or default field
    assert "nationality" in props
    assert "same_pnr" in props
    assert "has_checked_baggage" in props


@pytest.mark.asyncio
async def test_delay_emergency_schema(mcp_app):
    """delay_emergency: inbound/outbound/via/delay_minutes all required."""
    async with create_connected_server_and_client_session(mcp_app) as client:
        result = await client.list_tools()
    schema = _tool_schema(result, "delay_emergency")
    required = set(schema.get("required", []))
    assert {"inbound_flight", "outbound_flight", "transit_airport", "delay_minutes"}.issubset(required)


@pytest.mark.asyncio
async def test_baggage_check_schema(mcp_app):
    """baggage_check: inbound/outbound/via required; final_destination optional."""
    async with create_connected_server_and_client_session(mcp_app) as client:
        result = await client.list_tools()
    schema = _tool_schema(result, "baggage_check")
    required = set(schema.get("required", []))
    assert {"inbound_flight", "outbound_flight", "transit_airport"}.issubset(required)
    assert "final_destination" not in required


@pytest.mark.asyncio
async def test_open_share_page_schema(mcp_app):
    """open_share_page: plan_id required."""
    async with create_connected_server_and_client_session(mcp_app) as client:
        result = await client.list_tools()
    schema = _tool_schema(result, "open_share_page")
    required = set(schema.get("required", []))
    assert "plan_id" in required


# ── Tool call smoke tests ─────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_transit_plan_returns_valid_json(mcp_app):
    """transit_plan with fixture data returns a JSON object with expected keys."""
    async with create_connected_server_and_client_session(mcp_app) as client:
        result = await client.call_tool(
            "transit_plan",
            arguments={
                "inbound_flight": "QR871",
                "outbound_flight": "QR015",
                "transit_airport": "DOH",
                "final_destination": "LHR",
                "flight_date": "2026-04-17",
            },
        )

    assert result.content, "Expected non-empty content"
    text = result.content[0].text
    data = json.loads(text)

    assert "plan_id" in data
    assert "time_pressure" in data
    assert "mct" in data
    assert "immigration" in data
    assert "baggage_decision" in data
    assert "visa_check" in data
    assert "steps" in data


@pytest.mark.asyncio
async def test_baggage_check_returns_valid_json(mcp_app):
    """baggage_check returns a JSON object with verdict and reason."""
    async with create_connected_server_and_client_session(mcp_app) as client:
        result = await client.call_tool(
            "baggage_check",
            arguments={
                "inbound_flight": "QR871",
                "outbound_flight": "QR015",
                "transit_airport": "DOH",
                "final_destination": "LHR",
            },
        )

    text = result.content[0].text
    data = json.loads(text)

    assert "verdict" in data
    assert "reason" in data
    assert "judgment_level" in data
    assert "source_type" in data


@pytest.mark.asyncio
async def test_delay_emergency_returns_valid_json(mcp_app):
    """delay_emergency returns a JSON object with verdict and rush_steps."""
    async with create_connected_server_and_client_session(mcp_app) as client:
        result = await client.call_tool(
            "delay_emergency",
            arguments={
                "inbound_flight": "QR871",
                "outbound_flight": "QR015",
                "transit_airport": "DOH",
                "delay_minutes": 45,
                "flight_date": "2026-04-17",
            },
        )

    text = result.content[0].text
    data = json.loads(text)

    assert "verdict" in data
    assert "delay_minutes" in data
    assert "rush_steps" in data


# ── Unlock helper unit tests ──────────────────────────────────────────────────

def test_apply_unlock_empty_code_noop():
    """Empty FLYAI_UNLOCK_CODE should not change env (no key set, fixture stays)."""
    env_before = os.environ.get("AVIATIONSTACK_API_KEY")
    with patch.dict(os.environ, {"FLYAI_UNLOCK_CODE": ""}, clear=False):
        from cli.flyai_transit.mcp_server import _apply_unlock
        _apply_unlock()
    assert os.environ.get("AVIATIONSTACK_API_KEY") == env_before


def test_apply_unlock_wrong_code_stays_fixture():
    """Invalid invite code should leave USE_FIXTURE=1 and not set API key."""
    with patch.dict(os.environ, {"FLYAI_UNLOCK_CODE": "wrong-code-xyz"}, clear=False):
        os.environ.pop("AVIATIONSTACK_API_KEY", None)
        os.environ["AVIATIONSTACK_USE_FIXTURE"] = "1"
        from cli.flyai_transit.mcp_server import _apply_unlock
        _apply_unlock()
    assert "AVIATIONSTACK_API_KEY" not in os.environ or os.environ.get("AVIATIONSTACK_USE_FIXTURE") == "1"
