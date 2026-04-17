"""
Tests for app/core/visa.py — white-list only visa & immigration engine.

Regression targets (SPEC §3.5):
  - "Shore Pass" / "岸上许可" must NEVER appear in any output
  - "肯定可以过境免签" or any unconditional positive visa claim must never appear
  - Visa conclusions MUST come from whitelist, not LLM free-play

DOH TWOV regression (SPEC §3.3):
  - CN passport + ≤96h + onward ticket → twov_eligible
  - CN passport + >96h → conditions fail → unknown
  - CN passport + no onward ticket → conditions fail → unknown
  - All twov_eligible results must include conditions list
  - All twov_eligible results must include disclaimer

Unknown-fallback regression (SPEC §3.2 step 2c):
  - No nationality → unknown
  - Unknown airport → unknown
  - Unknown nationality at known airport → unknown
"""

import pytest

from app.core.visa import check_immigration, check_visa
from app.models import ImmigrationDecision, VisaCheck, VisaVerdict


# ── Helpers ───────────────────────────────────────────────────────────────────

_FORBIDDEN_STRINGS = [
    "Shore Pass",
    "岸上许可",
    "肯定可以过境免签",
    "一定可以",
    "保证免签",
]


def _assert_no_forbidden_content(result: VisaCheck) -> None:
    """Assert that no forbidden strings appear anywhere in the VisaCheck output."""
    texts = [
        result.verdict.value,
        result.summary,
        result.disclaimer,
        *(result.conditions or []),
    ]
    full_text = " ".join(texts)
    for forbidden in _FORBIDDEN_STRINGS:
        assert forbidden not in full_text, (
            f"Forbidden string {forbidden!r} found in visa output: {full_text!r}"
        )


# ── Shore Pass regression (SPEC §3.5) ────────────────────────────────────────

class TestShorePassRegression:
    """Shore Pass is a cruise concept — must never appear in aviation transit output."""

    def test_no_shore_pass_doh_cn_eligible(self):
        result = check_visa("DOH", "CN", transit_duration_hours=48.0)
        _assert_no_forbidden_content(result)

    def test_no_shore_pass_doh_cn_unknown(self):
        result = check_visa("DOH", "CN", transit_duration_hours=200.0)
        _assert_no_forbidden_content(result)

    def test_no_shore_pass_unknown_airport(self):
        result = check_visa("NRT", "CN", transit_duration_hours=10.0)
        _assert_no_forbidden_content(result)

    def test_no_shore_pass_no_nationality(self):
        result = check_visa("DOH", nationality=None)
        _assert_no_forbidden_content(result)

    def test_no_absolute_positive_claim_in_twov(self):
        """Even when TWOV is eligible, output must not contain absolute positives."""
        result = check_visa("DOH", "CN", transit_duration_hours=48.0)
        if result.verdict == VisaVerdict.TWOV_ELIGIBLE:
            _assert_no_forbidden_content(result)


# ── DOH TWOV conditions regression (SPEC §3.3) ───────────────────────────────

class TestDohTwovRegression:
    def test_doh_cn_96h_eligible(self):
        """Chinese passport + ≤96h + onward ticket → TWOV eligible."""
        result = check_visa("DOH", "CN", transit_duration_hours=72.0, has_onward_ticket=True)
        assert result.verdict == VisaVerdict.TWOV_ELIGIBLE
        assert result.confidence == "high"
        assert result.conditions is not None and len(result.conditions) > 0

    def test_doh_cn_exactly_96h_eligible(self):
        result = check_visa("DOH", "CN", transit_duration_hours=96.0, has_onward_ticket=True)
        assert result.verdict == VisaVerdict.TWOV_ELIGIBLE

    def test_doh_cn_over_96h_fails_conditions(self):
        """Transit > 96h → conditions not met → must return unknown, not twov_eligible."""
        result = check_visa("DOH", "CN", transit_duration_hours=120.0)
        assert result.verdict == VisaVerdict.UNKNOWN
        assert result.confidence == "low"

    def test_doh_cn_no_onward_ticket(self):
        """No onward ticket → required condition fails → unknown."""
        result = check_visa("DOH", "CN", transit_duration_hours=24.0, has_onward_ticket=False)
        assert result.verdict == VisaVerdict.UNKNOWN

    def test_doh_cn_twov_always_has_disclaimer(self):
        """All outputs must include a disclaimer."""
        result = check_visa("DOH", "CN", transit_duration_hours=48.0)
        assert result.disclaimer
        assert len(result.disclaimer) > 10

    def test_doh_cn_twov_has_conditions_list(self):
        result = check_visa("DOH", "CN", transit_duration_hours=48.0)
        if result.verdict == VisaVerdict.TWOV_ELIGIBLE:
            assert result.conditions is not None
            assert len(result.conditions) >= 1  # at least one condition listed

    def test_doh_cn_source_type_rule(self):
        from app.models import SourceType
        result = check_visa("DOH", "CN", transit_duration_hours=48.0)
        if result.verdict == VisaVerdict.TWOV_ELIGIBLE:
            assert result.source_type == SourceType.RULE
            assert result.source_url is not None

    def test_doh_cn_no_transit_duration_provided(self):
        """When duration is None, max_hours check is skipped → eligible if other conditions met."""
        result = check_visa("DOH", "CN", transit_duration_hours=None, has_onward_ticket=True)
        assert result.verdict == VisaVerdict.TWOV_ELIGIBLE

    def test_doh_unknown_nationality(self):
        """Non-whitelisted nationality → unknown, not twov_eligible."""
        result = check_visa("DOH", "US", transit_duration_hours=48.0)
        assert result.verdict == VisaVerdict.UNKNOWN

    def test_doh_empty_nationality(self):
        result = check_visa("DOH", "", transit_duration_hours=48.0)
        assert result.verdict == VisaVerdict.UNKNOWN

    def test_doh_none_nationality(self):
        result = check_visa("DOH", None, transit_duration_hours=48.0)
        assert result.verdict == VisaVerdict.UNKNOWN
        assert result.confidence == "low"


# ── Unknown fallback (SPEC §3.2 step 2c) ─────────────────────────────────────

class TestUnknownFallback:
    def test_unknown_airport_returns_unknown(self):
        result = check_visa("XXX", "CN", transit_duration_hours=24.0)
        assert result.verdict == VisaVerdict.UNKNOWN
        assert result.confidence == "low"

    def test_nrt_cn_not_in_whitelist_returns_unknown(self):
        """NRT is not in the visa whitelist → unknown."""
        result = check_visa("NRT", "CN", transit_duration_hours=5.0)
        assert result.verdict == VisaVerdict.UNKNOWN

    def test_unknown_verdict_has_disclaimer(self):
        result = check_visa("XXX", "CN")
        assert result.disclaimer
        assert len(result.disclaimer) > 10

    def test_unknown_verdict_never_asserts_twov(self):
        result = check_visa("NRT", "CN", transit_duration_hours=5.0)
        assert result.verdict != VisaVerdict.TWOV_ELIGIBLE
        assert result.verdict != VisaVerdict.NOT_REQUIRED
        _assert_no_forbidden_content(result)


# ── Immigration check (SPEC §3.4) ────────────────────────────────────────────

class TestImmigrationCheck:
    def test_nrt_requires_immigration(self):
        result = check_immigration("NRT")
        assert result.required is True

    def test_hnd_requires_immigration(self):
        result = check_immigration("HND")
        assert result.required is True

    def test_hkg_no_immigration(self):
        result = check_immigration("HKG")
        assert result.required is False

    def test_sin_no_immigration(self):
        result = check_immigration("SIN")
        assert result.required is False

    def test_icn_no_immigration(self):
        result = check_immigration("ICN")
        assert result.required is False

    def test_doh_no_immigration(self):
        result = check_immigration("DOH")
        assert result.required is False

    def test_unknown_airport_returns_none_required(self):
        result = check_immigration("XXX")
        assert result.required is None

    def test_doh_separate_ticket_makes_uncertain(self):
        """Separate ticket at DOH (normally no immigration) → uncertain."""
        result = check_immigration("DOH", separate_ticket=True)
        assert result.required is None  # uncertain, not definitively required

    def test_nrt_separate_ticket_still_required(self):
        """NRT always requires immigration even without separate ticket."""
        result = check_immigration("NRT", separate_ticket=True)
        assert result.required is True

    def test_immigration_result_has_reason(self):
        for iata in ("NRT", "HKG", "DOH", "SIN"):
            result = check_immigration(iata)
            assert result.reason, f"Missing reason for {iata}"

    def test_immigration_source_type_rule(self):
        from app.models import SourceType
        result = check_immigration("DOH")
        assert result.source_type == SourceType.RULE
