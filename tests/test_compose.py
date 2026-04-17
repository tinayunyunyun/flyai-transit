"""
Tests for app/core/compose.py — parse_gate_prefix() and plan stub functions.

Covers (SPEC §5.2):
  1. "C18" → concourse="C", gate_number=18, is_range=False
  2. "B9"  → concourse="B", gate_number=9,  is_range=False
  3. "3-6" → concourse=None, gate_number=None, is_range=True
  4. None  → concourse=None, gate_number=None, is_range=False
  5. ""    → concourse=None, gate_number=None, is_range=False
  6. Non-A-E prefix ("Z10") → unknown, warning logged
  7. All five valid concourses (A-E)
  8. compose_transit_plan() / compose_delay_plan() raise NotImplementedError (S6 stubs)
"""

import logging

import pytest

from app.core.compose import compose_delay_plan, compose_transit_plan, parse_gate_prefix
from app.models import ConcourseMapping, DelayRequest, PlanRequest


# ── parse_gate_prefix — Rule 1: A-E letter prefix ────────────────────────────

class TestGatePrefixLetterConcourse:
    def test_c18(self):
        result = parse_gate_prefix("C18")
        assert result.concourse == "C"
        assert result.gate_number == 18
        assert result.is_range is False
        assert result.gate == "C18"

    def test_b9(self):
        result = parse_gate_prefix("B9")
        assert result.concourse == "B"
        assert result.gate_number == 9
        assert result.is_range is False

    def test_a1(self):
        result = parse_gate_prefix("A1")
        assert result.concourse == "A"
        assert result.gate_number == 1

    def test_d22(self):
        result = parse_gate_prefix("D22")
        assert result.concourse == "D"
        assert result.gate_number == 22

    def test_e14(self):
        result = parse_gate_prefix("E14")
        assert result.concourse == "E"
        assert result.gate_number == 14

    def test_lowercase_input(self):
        """Lowercase letters should be normalised to uppercase."""
        result = parse_gate_prefix("c18")
        assert result.concourse == "C"
        assert result.gate_number == 18

    def test_mixed_case_input(self):
        result = parse_gate_prefix("B9")
        assert result.concourse == "B"

    def test_single_letter_gate(self):
        """Gate with only the concourse letter and no number."""
        result = parse_gate_prefix("A")
        assert result.concourse == "A"
        assert result.gate_number is None
        assert result.is_range is False

    def test_gate_with_leading_zero(self):
        result = parse_gate_prefix("C05")
        assert result.concourse == "C"
        assert result.gate_number == 5

    def test_all_valid_concourses(self):
        for letter in "ABCDE":
            r = parse_gate_prefix(f"{letter}10")
            assert r.concourse == letter, f"Expected concourse={letter!r}"
            assert r.gate_number == 10


# ── parse_gate_prefix — Rule 2: numeric range ─────────────────────────────────

class TestGatePrefixRange:
    def test_range_3_6(self):
        result = parse_gate_prefix("3-6")
        assert result.concourse is None
        assert result.gate_number is None
        assert result.is_range is True
        assert result.gate == "3-6"

    def test_range_1_4(self):
        result = parse_gate_prefix("1-4")
        assert result.is_range is True
        assert result.concourse is None

    def test_range_10_12(self):
        result = parse_gate_prefix("10-12")
        assert result.is_range is True

    def test_single_digit_not_a_range(self):
        """A bare "3" (no dash) is not a range."""
        result = parse_gate_prefix("3")
        assert result.is_range is False


# ── parse_gate_prefix — Rule 3: None / empty ─────────────────────────────────

class TestGatePrefixNullEmpty:
    def test_none_input(self):
        result = parse_gate_prefix(None)
        assert result.concourse is None
        assert result.gate_number is None
        assert result.is_range is False

    def test_empty_string(self):
        result = parse_gate_prefix("")
        assert result.concourse is None
        assert result.gate_number is None
        assert result.is_range is False

    def test_whitespace_only(self):
        result = parse_gate_prefix("   ")
        assert result.concourse is None
        assert result.is_range is False


# ── parse_gate_prefix — Rule 4: non-A-E letter prefix ────────────────────────

class TestGatePrefixUnknownLetter:
    def test_z_prefix_returns_unknown(self):
        result = parse_gate_prefix("Z10")
        assert result.concourse is None
        assert result.is_range is False

    def test_f_prefix_returns_unknown(self):
        result = parse_gate_prefix("F5")
        assert result.concourse is None

    def test_non_ae_prefix_logs_warning(self, caplog):
        with caplog.at_level(logging.WARNING, logger="app.core.compose"):
            parse_gate_prefix("Z10")
        assert any("Z" in rec.message or "unexpected" in rec.message.lower() for rec in caplog.records), \
            "Expected a warning log for unexpected gate prefix"

    def test_g_prefix_not_treated_as_range(self):
        result = parse_gate_prefix("G20")
        assert result.is_range is False


# ── parse_gate_prefix — ConcourseMapping model integrity ─────────────────────

class TestConcourseMapping:
    def test_returns_concourse_mapping_instance(self):
        assert isinstance(parse_gate_prefix("C18"), ConcourseMapping)

    def test_gate_field_preserved(self):
        """The raw gate string must be stored in result.gate."""
        raw = "B9"
        result = parse_gate_prefix(raw)
        assert result.gate == raw

    def test_none_gate_stored_as_empty_string(self):
        result = parse_gate_prefix(None)
        assert isinstance(result.gate, str)  # gate field is str, not Optional[str]


# ── compose functions are now implemented (S6 complete) ──────────────────────

class TestComposeStubs:
    """Previously tested NotImplementedError stubs; now tests real implementation."""

    @pytest.mark.asyncio
    async def test_compose_transit_plan_returns_plan(self):
        """compose_transit_plan returns a TransitPlan (S6 implementation)."""
        from unittest.mock import AsyncMock, patch
        from app.models import TransitPlan

        req = PlanRequest(
            inbound_flight="QR123",
            outbound_flight="QR456",
            transit_airport="DOH",
        )
        with patch("app.core.compose.fetch_queue_data", new=AsyncMock(return_value=[])):
            result = await compose_transit_plan(req)
        assert isinstance(result, TransitPlan)
        assert result.plan_id
        assert "doh" in result.plan_id.lower()

    @pytest.mark.asyncio
    async def test_compose_delay_plan_returns_plan(self):
        """compose_delay_plan returns a DelayPlan (S6 implementation)."""
        from unittest.mock import AsyncMock, patch
        from app.models import DelayPlan

        req = DelayRequest(
            inbound_flight="QR123",
            outbound_flight="QR456",
            transit_airport="DOH",
            delay_minutes=30,
        )
        with patch("app.core.compose.fetch_queue_data", new=AsyncMock(return_value=[])):
            result = await compose_delay_plan(req)
        assert isinstance(result, DelayPlan)
        assert result.plan_id
        assert "delay" in result.plan_id.lower()
