"""
Tests for cli/flyai_transit — Click CLI commands.

All tests run with AVIATIONSTACK_USE_FIXTURE=1 via environment setup.
Uses Click's test runner (CliRunner) for isolated invocation.
Queue fetcher is mocked to avoid real HTTP calls.
"""

import json
import os
import pytest
from unittest.mock import AsyncMock, patch
from click.testing import CliRunner

os.environ.setdefault("AVIATIONSTACK_USE_FIXTURE", "1")

from cli.flyai_transit.__main__ import cli  # noqa: E402


@pytest.fixture(autouse=True)
def mock_queue_fetcher():
    """Prevent real HTTP calls to queue data sources in all CLI tests."""
    with patch("app.core.compose.fetch_queue_data", new=AsyncMock(return_value=[])):
        yield


@pytest.fixture
def runner() -> CliRunner:
    return CliRunner()


@pytest.fixture
def fixture_env() -> dict:
    return {"AVIATIONSTACK_USE_FIXTURE": "1"}


# ── flyai-transit plan ────────────────────────────────────────────────────────

def test_plan_basic(runner: CliRunner, fixture_env: dict) -> None:
    """plan command outputs valid JSON with required fields."""
    result = runner.invoke(cli, [
        "plan",
        "--in", "QR123",
        "--out", "QR456",
        "--via", "DOH",
    ], env=fixture_env, input="\n")
    assert result.exit_code == 0, f"exit={result.exit_code}\noutput={result.output}"

    data = json.loads(result.output)

    assert "plan_id" in data
    assert "share_url" in data
    assert "doh" in data["plan_id"].lower()
    assert data["share_url"].startswith("http")  # F5: base URL configurable via FLYAI_SHARE_BASE_URL
    assert "/plan/" in data["share_url"]

    # Six modules present in compact CLI output
    assert "mct" in data
    assert "immigration" in data
    assert "baggage_decision" in data
    assert "visa_check" in data
    assert "steps" in data
    assert "cards" in data


def test_plan_with_nationality(runner: CliRunner, fixture_env: dict) -> None:
    """plan --nationality CN returns visa check."""
    result = runner.invoke(cli, [
        "plan",
        "--in", "QR123",
        "--out", "QR456",
        "--via", "DOH",
        "--nationality", "CN",
    ], env=fixture_env, input="\n")
    assert result.exit_code == 0, result.output
    data = json.loads(result.output)
    assert data["visa_check"]["verdict"] in ("twov_eligible", "not_required", "required", "unknown")
    assert len(data["visa_check"]["disclaimer"]) > 0


def test_plan_time_pressure_field(runner: CliRunner, fixture_env: dict) -> None:
    """time_pressure must be a valid value."""
    result = runner.invoke(cli, [
        "plan", "--in", "QR123", "--out", "QR456", "--via", "DOH",
    ], env=fixture_env, input="\n")
    assert result.exit_code == 0
    data = json.loads(result.output)
    assert data["time_pressure"] in ("relaxed", "normal", "tight")


def test_plan_doh_no_immigration(runner: CliRunner, fixture_env: dict) -> None:
    """DOH international transit must not require immigration."""
    result = runner.invoke(cli, [
        "plan", "--in", "QR123", "--out", "QR456", "--via", "DOH",
    ], env=fixture_env, input="\n")
    assert result.exit_code == 0
    data = json.loads(result.output)
    assert data["immigration"]["required"] is False


def test_plan_verbose_mode(runner: CliRunner, fixture_env: dict) -> None:
    """--verbose includes _debug section in output."""
    result = runner.invoke(cli, [
        "plan", "--in", "QR123", "--out", "QR456", "--via", "DOH", "--verbose",
    ], env=fixture_env, input="\n")
    assert result.exit_code == 0
    data = json.loads(result.output)
    assert "_debug" in data
    assert "inbound_flight" in data["_debug"]
    assert "outbound_flight" in data["_debug"]


def test_plan_separate_ticket(runner: CliRunner, fixture_env: dict) -> None:
    """--separate-ticket triggers recheck_required for baggage."""
    result = runner.invoke(cli, [
        "plan", "--in", "QR123", "--out", "LH456", "--via", "DOH", "--separate-ticket",
    ], env=fixture_env, input="\n")
    assert result.exit_code == 0
    data = json.loads(result.output)
    assert data["baggage_decision"]["verdict"] == "recheck_required"


def test_plan_missing_required_args(runner: CliRunner, fixture_env: dict) -> None:
    """plan without --in should fail with non-zero exit."""
    result = runner.invoke(cli, ["plan", "--out", "QR456", "--via", "DOH"], env=fixture_env)
    assert result.exit_code != 0


# ── flyai-transit delay ───────────────────────────────────────────────────────

def test_delay_basic(runner: CliRunner, fixture_env: dict) -> None:
    """delay command outputs 4 required fields."""
    result = runner.invoke(cli, [
        "delay",
        "--in", "QR123",
        "--out", "QR456",
        "--via", "DOH",
        "--delay", "40",
    ], env=fixture_env)
    assert result.exit_code == 0, f"exit={result.exit_code}\n{result.output}"
    data = json.loads(result.output)

    assert "mct_minutes" in data
    assert "remaining_transit_minutes" in data
    assert "actual_need_minutes" in data
    assert "verdict" in data

    assert data["delay_minutes"] == 40
    assert data["verdict"] in ("can_make_it", "unlikely", "impossible")
    assert "delay" in data["plan_id"]
    assert data["share_url"].startswith("http")  # F5: base URL configurable via FLYAI_SHARE_BASE_URL
    assert "/plan/" in data["share_url"]


def test_delay_small_delay_makes_it(runner: CliRunner, fixture_env: dict) -> None:
    """Small 5-min delay with 180-min transit should be can_make_it."""
    result = runner.invoke(cli, [
        "delay", "--in", "QR123", "--out", "QR456", "--via", "DOH", "--delay", "5",
    ], env=fixture_env)
    assert result.exit_code == 0
    data = json.loads(result.output)
    assert data["verdict"] == "can_make_it"


def test_delay_huge_delay_impossible(runner: CliRunner, fixture_env: dict) -> None:
    """Massive delay should be impossible."""
    result = runner.invoke(cli, [
        "delay", "--in", "QR123", "--out", "QR456", "--via", "DOH", "--delay", "300",
    ], env=fixture_env)
    assert result.exit_code == 0
    data = json.loads(result.output)
    assert data["verdict"] == "impossible"


def test_delay_missing_delay_arg(runner: CliRunner, fixture_env: dict) -> None:
    """delay without --delay should fail."""
    result = runner.invoke(cli, [
        "delay", "--in", "QR123", "--out", "QR456", "--via", "DOH",
    ], env=fixture_env)
    assert result.exit_code != 0


# ── flyai-transit baggage ─────────────────────────────────────────────────────

def test_baggage_same_airline_through(runner: CliRunner, fixture_env: dict) -> None:
    """Same airline (QR+QR) on same ticket = likely_through."""
    result = runner.invoke(cli, [
        "baggage",
        "--in", "QR123",
        "--out", "QR456",
        "--via", "DOH",
    ], env=fixture_env)
    assert result.exit_code == 0, result.output
    data = json.loads(result.output)
    assert data["verdict"] == "likely_through"
    assert data["source_type"] == "rule"
    assert len(data["how_to_confirm"]) > 0


def test_baggage_separate_ticket_recheck(runner: CliRunner, fixture_env: dict) -> None:
    """Separate ticket (QR+LH) = recheck_required with source_type=rule."""
    result = runner.invoke(cli, [
        "baggage",
        "--in", "QR123",
        "--out", "LH456",
        "--via", "DOH",
        "--separate-ticket",
    ], env=fixture_env)
    assert result.exit_code == 0, result.output
    data = json.loads(result.output)
    assert data["verdict"] == "recheck_required"
    assert data["source_type"] == "rule"
    assert data["judgment_level"] in (1, 2, 3)


def test_baggage_with_tag_dest(runner: CliRunner, fixture_env: dict) -> None:
    """Tag dest matching DOH (transit) = recheck_required at level 1."""
    result = runner.invoke(cli, [
        "baggage",
        "--in", "QR123",
        "--out", "QR456",
        "--via", "DOH",
        "--tag-dest", "DOH",
    ], env=fixture_env)
    assert result.exit_code == 0
    data = json.loads(result.output)
    assert data["verdict"] == "recheck_required"
    assert data["judgment_level"] == 1


def test_baggage_missing_required(runner: CliRunner, fixture_env: dict) -> None:
    """baggage without --via should fail."""
    result = runner.invoke(cli, [
        "baggage", "--in", "QR123", "--out", "QR456",
    ], env=fixture_env)
    assert result.exit_code != 0


# ── CLI help ──────────────────────────────────────────────────────────────────

def test_help(runner: CliRunner) -> None:
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "flyai-transit" in result.output.lower() or "transit" in result.output.lower()


def test_plan_help(runner: CliRunner) -> None:
    result = runner.invoke(cli, ["plan", "--help"])
    assert result.exit_code == 0
    assert "--in" in result.output
    assert "--out" in result.output
    assert "--via" in result.output


def test_delay_help(runner: CliRunner) -> None:
    result = runner.invoke(cli, ["delay", "--help"])
    assert result.exit_code == 0
    assert "--delay" in result.output


def test_baggage_help(runner: CliRunner) -> None:
    result = runner.invoke(cli, ["baggage", "--help"])
    assert result.exit_code == 0
    assert "--tag-dest" in result.output
