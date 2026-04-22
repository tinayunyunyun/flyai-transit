"""
Tests for app/core/visa.py — white-list only visa & immigration engine.

Regression targets (SPEC §3.5):
  - "Shore Pass" / "岸上许可" must NEVER appear in any output
  - "肯定可以过境免签" or any unconditional positive visa claim must never appear
  - Visa conclusions MUST come from whitelist, not LLM free-play

DOH visa regression (F2, 2026-04-22):
  - 切换到 app/knowledge/visa_whitelist.json（精校版，含 airside/双边互免/QR96h 多条目）
  - CN 护照 + DOH → 命中第一条 airside 条目 → verdict=not_required（不再是 twov_eligible）
    理由：绝大多数旅客走 airside 中转，不需要任何签证；QR96h 是备选路径，优先级最低
  - airside 条目 max_hours=None → duration 不作限制（中卡 2018 年起双边互免 30 天覆盖更宽）

Unknown-fallback regression (SPEC §3.2 step 2c):
  - No nationality → unknown
  - Unknown airport (not in whitelist) → unknown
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


# ── DOH visa regression (F2 · knowledge/visa_whitelist.json) ──────────────────

class TestDohVisaRegression:
    def test_doh_cn_airside_not_required(self):
        """CN 护照 + DOH → airside 条目命中 → verdict=not_required。"""
        result = check_visa("DOH", "CN", transit_duration_hours=72.0, has_onward_ticket=True)
        assert result.verdict == VisaVerdict.NOT_REQUIRED
        assert result.confidence == "high"
        assert result.conditions is not None and len(result.conditions) > 0

    def test_doh_cn_short_transit_still_not_required(self):
        result = check_visa("DOH", "CN", transit_duration_hours=3.0, has_onward_ticket=True)
        assert result.verdict == VisaVerdict.NOT_REQUIRED

    def test_doh_cn_over_96h_still_not_required(self):
        """airside 条目 max_hours=None → duration 再长也不失败（中卡双边互免 30 天覆盖）。"""
        result = check_visa("DOH", "CN", transit_duration_hours=120.0)
        assert result.verdict == VisaVerdict.NOT_REQUIRED

    def test_doh_cn_no_onward_ticket(self):
        """No onward ticket → airside 条件第 2 项不满足 → unknown。"""
        result = check_visa("DOH", "CN", transit_duration_hours=24.0, has_onward_ticket=False)
        assert result.verdict == VisaVerdict.UNKNOWN

    def test_doh_cn_always_has_disclaimer(self):
        """All outputs must include a disclaimer."""
        result = check_visa("DOH", "CN", transit_duration_hours=48.0)
        assert result.disclaimer
        assert len(result.disclaimer) > 10

    def test_doh_cn_has_conditions_list(self):
        result = check_visa("DOH", "CN", transit_duration_hours=48.0)
        assert result.conditions is not None
        assert len(result.conditions) >= 1

    def test_doh_cn_source_type_rule(self):
        from app.models import SourceType
        result = check_visa("DOH", "CN", transit_duration_hours=48.0)
        assert result.source_type == SourceType.RULE
        assert result.source_url is not None

    def test_doh_cn_no_transit_duration_provided(self):
        """When duration is None, airside 仍命中 → not_required。"""
        result = check_visa("DOH", "CN", transit_duration_hours=None, has_onward_ticket=True)
        assert result.verdict == VisaVerdict.NOT_REQUIRED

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

    def test_fra_cn_not_in_whitelist_returns_unknown(self):
        """FRA 未在当前 whitelist（knowledge/visa_whitelist.json）→ unknown。"""
        result = check_visa("FRA", "CN", transit_duration_hours=5.0)
        assert result.verdict == VisaVerdict.UNKNOWN

    def test_unknown_verdict_has_disclaimer(self):
        result = check_visa("XXX", "CN")
        assert result.disclaimer
        assert len(result.disclaimer) > 10

    def test_unknown_verdict_never_asserts_positive(self):
        """未知机场的 verdict 必须是 unknown，绝不能跳到 twov / not_required。"""
        result = check_visa("LHR", "CN", transit_duration_hours=5.0)
        assert result.verdict not in (VisaVerdict.TWOV_ELIGIBLE, VisaVerdict.NOT_REQUIRED)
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
