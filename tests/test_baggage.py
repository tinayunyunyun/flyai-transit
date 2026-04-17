"""
Tests for app/core/baggage.py — 三级行李重托运判断。

Covers:
  - Level 1: staff_confirmed_through=True → LIKELY_THROUGH, rule, level=1
  - Level 1: staff_confirmed_through=False → RECHECK_REQUIRED, rule, level=1
  - Level 1: baggage_tag → final destination match → LIKELY_THROUGH
  - Level 1: baggage_tag → transit match → RECHECK_REQUIRED
  - Level 2: separate_ticket=True → RECHECK_REQUIRED, rule
  - Level 2: same airline → LIKELY_THROUGH, rule
  - Level 2: is_codeshare=True → LIKELY_THROUGH, rule
  - Level 2: is_interline=True → LIKELY_THROUGH, rule
  - Level 2: separate_ticket=False → LIKELY_THROUGH, rule
  - Level 3: no info → UNKNOWN, experience
  - judgment_level 4 is invalid (Pydantic validation)
  - how_to_confirm always present
  - source_type: rule for levels 1 & 2, experience for level 3
"""

import pytest
from pydantic import ValidationError

from app.core.baggage import judge_baggage
from app.models import BaggageDecision, BaggageVerdict, SourceType


def test_level1_staff_confirmed_through():
    result = judge_baggage(
        transit_airport_iata="DOH",
        inbound_airline="QR",
        outbound_airline="CX",
        staff_confirmed_through=True,
    )
    assert result.verdict == BaggageVerdict.LIKELY_THROUGH
    assert result.judgment_level == 1
    assert result.source_type == SourceType.RULE
    assert result.how_to_confirm


def test_level1_staff_confirmed_recheck():
    result = judge_baggage(
        transit_airport_iata="DOH",
        inbound_airline="QR",
        outbound_airline="CX",
        staff_confirmed_through=False,
    )
    assert result.verdict == BaggageVerdict.RECHECK_REQUIRED
    assert result.judgment_level == 1
    assert result.source_type == SourceType.RULE


def test_level1_baggage_tag_matches_final_destination():
    result = judge_baggage(
        transit_airport_iata="DOH",
        inbound_airline="QR",
        outbound_airline="CX",
        baggage_tag_destination="LHR",
        final_destination_iata="LHR",
    )
    assert result.verdict == BaggageVerdict.LIKELY_THROUGH
    assert result.judgment_level == 1
    assert result.source_type == SourceType.RULE
    assert result.tag_destination == "LHR"


def test_level1_baggage_tag_matches_transit_airport():
    result = judge_baggage(
        transit_airport_iata="DOH",
        inbound_airline="QR",
        outbound_airline="CX",
        baggage_tag_destination="DOH",
        final_destination_iata="LHR",
    )
    assert result.verdict == BaggageVerdict.RECHECK_REQUIRED
    assert result.judgment_level == 1
    assert result.source_type == SourceType.RULE
    assert result.tag_destination == "DOH"


def test_level1_baggage_tag_case_insensitive():
    result = judge_baggage(
        transit_airport_iata="doh",
        inbound_airline="QR",
        outbound_airline="CX",
        baggage_tag_destination="lhr",
        final_destination_iata="LHR",
    )
    assert result.verdict == BaggageVerdict.LIKELY_THROUGH
    assert result.judgment_level == 1


def test_level1_baggage_tag_no_final_dest_falls_through_to_level2():
    """When final_destination_iata is None, tag comparison can't determine match → falls to level 2."""
    result = judge_baggage(
        transit_airport_iata="DOH",
        inbound_airline="QR",
        outbound_airline="CX",
        baggage_tag_destination="LHR",  # final_destination_iata not provided
        separate_ticket=False,
    )
    # Falls through tag comparison (no final_dest to compare), hits level 2
    assert result.judgment_level == 2
    assert result.source_type == SourceType.RULE


def test_level2_separate_ticket_recheck():
    result = judge_baggage(
        transit_airport_iata="DOH",
        inbound_airline="QR",
        outbound_airline="CX",
        separate_ticket=True,
    )
    assert result.verdict == BaggageVerdict.RECHECK_REQUIRED
    assert result.judgment_level == 2
    assert result.source_type == SourceType.RULE


def test_level2_same_airline_likely_through():
    result = judge_baggage(
        transit_airport_iata="DOH",
        inbound_airline="QR",
        outbound_airline="QR",
        separate_ticket=False,
    )
    assert result.verdict == BaggageVerdict.LIKELY_THROUGH
    assert result.judgment_level == 2
    assert result.source_type == SourceType.RULE


def test_level2_codeshare_likely_through():
    result = judge_baggage(
        transit_airport_iata="DOH",
        inbound_airline="QR",
        outbound_airline="CX",
        is_codeshare=True,
        separate_ticket=False,
    )
    assert result.verdict == BaggageVerdict.LIKELY_THROUGH
    assert result.judgment_level == 2
    assert result.source_type == SourceType.RULE


def test_level2_interline_likely_through():
    result = judge_baggage(
        transit_airport_iata="DOH",
        inbound_airline="QR",
        outbound_airline="CX",
        is_interline=True,
        separate_ticket=False,
    )
    assert result.verdict == BaggageVerdict.LIKELY_THROUGH
    assert result.judgment_level == 2
    assert result.source_type == SourceType.RULE


def test_level2_separate_ticket_false_same_booking():
    result = judge_baggage(
        transit_airport_iata="DOH",
        inbound_airline="QR",
        outbound_airline="CX",
        separate_ticket=False,
    )
    assert result.verdict == BaggageVerdict.LIKELY_THROUGH
    assert result.judgment_level == 2
    assert result.source_type == SourceType.RULE


def test_level3_no_info_fallback():
    result = judge_baggage(
        transit_airport_iata="DOH",
        inbound_airline="QR",
        outbound_airline="CX",
        # all optional params are None/default
    )
    assert result.verdict == BaggageVerdict.UNKNOWN
    assert result.judgment_level == 3
    assert result.source_type == SourceType.EXPERIENCE


def test_level3_how_to_confirm_always_present():
    result = judge_baggage(
        transit_airport_iata="DOH",
        inbound_airline="QR",
        outbound_airline="CX",
    )
    assert result.how_to_confirm
    assert len(result.how_to_confirm) > 10


def test_how_to_confirm_present_in_all_levels():
    """how_to_confirm guide must be included at every level."""
    for staff_confirmed in (True, False):
        r = judge_baggage("DOH", "QR", "CX", staff_confirmed_through=staff_confirmed)
        assert r.how_to_confirm, f"Missing how_to_confirm at level 1 (staff={staff_confirmed})"

    r2 = judge_baggage("DOH", "QR", "CX", separate_ticket=True)
    assert r2.how_to_confirm, "Missing how_to_confirm at level 2"

    r3 = judge_baggage("DOH", "QR", "CX")
    assert r3.how_to_confirm, "Missing how_to_confirm at level 3"


def test_judgment_level_only_accepts_1_2_3():
    """judgment_level is Literal[1, 2, 3]; 4 must raise ValidationError."""
    with pytest.raises(ValidationError):
        BaggageDecision(
            verdict=BaggageVerdict.UNKNOWN,
            reason="test",
            judgment_level=4,  # invalid
            how_to_confirm="test",
            source_type=SourceType.UNKNOWN,
        )


def test_judgment_level_0_invalid():
    with pytest.raises(ValidationError):
        BaggageDecision(
            verdict=BaggageVerdict.UNKNOWN,
            reason="test",
            judgment_level=0,
            how_to_confirm="test",
            source_type=SourceType.UNKNOWN,
        )


def test_staff_confirmed_takes_priority_over_tag():
    """Level 1 staff confirmation overrides baggage tag info."""
    result = judge_baggage(
        transit_airport_iata="DOH",
        inbound_airline="QR",
        outbound_airline="CX",
        baggage_tag_destination="DOH",  # would be RECHECK if tag evaluated first
        final_destination_iata="LHR",
        staff_confirmed_through=True,  # staff overrides
    )
    assert result.verdict == BaggageVerdict.LIKELY_THROUGH
    assert result.judgment_level == 1


def test_level1_takes_priority_over_level2():
    """Level 1 (staff) must win over level 2 (separate ticket)."""
    result = judge_baggage(
        transit_airport_iata="DOH",
        inbound_airline="QR",
        outbound_airline="CX",
        separate_ticket=True,  # level 2 → recheck
        staff_confirmed_through=True,  # level 1 → through
    )
    assert result.verdict == BaggageVerdict.LIKELY_THROUGH
    assert result.judgment_level == 1
