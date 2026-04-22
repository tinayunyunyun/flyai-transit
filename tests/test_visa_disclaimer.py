"""Regression guard for F4 — default disclaimer must be carrier-agnostic.

Before the fix, `_DEFAULT_DISCLAIMER` hardcoded "卡塔尔航空" (Qatar
Airways). Since the same default is attached to every visa verdict
(DOH, FRA, CDG, JFK, LHR, ...), any plan routed via a non-Qatar carrier
leaked a wrong airline name into the user-facing disclaimer — a
trust-breaking hallucination.

After F4:
  - `_DEFAULT_DISCLAIMER` says "实际承运航司" (the actual operating carrier),
    which is generic and truthful across DOH/FRA/CDG/JFK/LHR transit.
  - No visa output (regardless of airport) may contain "卡塔尔航空" via
    the default disclaimer path. The only permissible place for that
    string is inside a specific whitelist entry's `notes`/`conditions`
    that explicitly discusses QR-operated flights (and those fields are
    scoped to the entry, not the default string).

If an assertion below fails, the most likely regression is someone
reverting `_DEFAULT_DISCLAIMER` or introducing a second hard-coded
carrier-specific default.
"""

from __future__ import annotations

from app.core.visa import _DEFAULT_DISCLAIMER, check_visa


FORBIDDEN_CARRIERS_IN_DEFAULT = [
    "卡塔尔航空",       # Qatar Airways — the original leak
    "Qatar Airways",    # English variant
    "国泰航空",         # Cathay Pacific — HKG transit must not blame it either
    "新加坡航空",       # Singapore Airlines
    "大韩航空",         # Korean Air
    "日本航空",         # JAL
    "全日空",           # ANA
]


def test_default_disclaimer_constant_is_carrier_agnostic() -> None:
    """The module-level constant itself must not name any carrier."""
    for forbidden in FORBIDDEN_CARRIERS_IN_DEFAULT:
        assert forbidden not in _DEFAULT_DISCLAIMER, (
            f"_DEFAULT_DISCLAIMER still mentions {forbidden!r}: {_DEFAULT_DISCLAIMER!r}"
        )
    assert "实际承运航司" in _DEFAULT_DISCLAIMER, (
        "Default disclaimer should direct users to the *actual operating carrier*"
    )


def test_doh_transit_disclaimer_no_qatar() -> None:
    """DOH transit case — the historical breakage point. Even though QR
    operates most DOH traffic, the default disclaimer must not brand it."""
    result = check_visa("DOH", "CN", transit_duration_hours=3.0)
    assert result.disclaimer is not None
    assert "卡塔尔航空" not in result.disclaimer


def test_fra_transit_disclaimer_no_qatar() -> None:
    """FRA 是 LH / LX 航线主场，不能因为默认文案就说"请以卡塔尔航空…"。"""
    result = check_visa("FRA", "CN", transit_duration_hours=5.0)
    assert result.disclaimer is not None
    assert "卡塔尔航空" not in result.disclaimer


def test_cdg_transit_disclaimer_no_qatar() -> None:
    """CDG 是 AF/KL 主场，同样不应出现 Qatar Airways。"""
    result = check_visa("CDG", "CN", transit_duration_hours=5.0)
    assert result.disclaimer is not None
    assert "卡塔尔航空" not in result.disclaimer


def test_jfk_transit_disclaimer_no_qatar() -> None:
    """JFK 转机场景（AA/DL/UA 主场），默认文案不应提 Qatar Airways。"""
    result = check_visa("JFK", "CN", transit_duration_hours=5.0)
    assert result.disclaimer is not None
    assert "卡塔尔航空" not in result.disclaimer


def test_unknown_airport_fallback_disclaimer_no_qatar() -> None:
    """当白名单未命中走 unknown 分支时，兜底 disclaimer 依然用默认值，
    绝不能因此就给用户一个和目的地无关的 Qatar Airways 引用。"""
    result = check_visa("XXX", "CN", transit_duration_hours=5.0)
    assert result.disclaimer is not None
    assert "卡塔尔航空" not in result.disclaimer


# ── S10: entry-level disclaimer override ─────────────────────────────────────

from unittest.mock import patch


def test_entry_disclaimer_overrides_default() -> None:
    """S10: 白名单条目有 disclaimer 字段时，输出 disclaimer 来自 entry 而非 _DEFAULT_DISCLAIMER。"""
    custom_disclaimer = "此规则仅适用于特定旅客，请以航站楼公告为准。"
    mock_whitelist = {
        "entries": {
            "TST": [
                {
                    "nationality": "CN",
                    "max_hours": None,
                    "conditions": ["持有效续程机票"],
                    "verdict": "not_required",
                    "confidence": "high",
                    "source_urls": ["https://example.com"],
                    "fetched_at": "2026-04-22T00:00:00Z",
                    "disclaimer": custom_disclaimer,
                }
            ]
        }
    }
    with patch("app.core.visa._load_whitelist", return_value=mock_whitelist):
        result = check_visa("TST", "CN", transit_duration_hours=2.0)

    assert result.disclaimer == custom_disclaimer, (
        f"Expected entry disclaimer, got: {result.disclaimer!r}"
    )
    assert result.disclaimer != _DEFAULT_DISCLAIMER


def test_missing_entry_disclaimer_falls_back_to_default() -> None:
    """S10: 条目无 disclaimer 字段时，回落到 _DEFAULT_DISCLAIMER。"""
    mock_whitelist = {
        "entries": {
            "TST": [
                {
                    "nationality": "CN",
                    "max_hours": None,
                    "conditions": ["持有效续程机票"],
                    "verdict": "not_required",
                    "confidence": "high",
                    "source_urls": ["https://example.com"],
                    "fetched_at": "2026-04-22T00:00:00Z",
                    # no "disclaimer" key
                }
            ]
        }
    }
    with patch("app.core.visa._load_whitelist", return_value=mock_whitelist):
        result = check_visa("TST", "CN", transit_duration_hours=2.0)

    assert result.disclaimer == _DEFAULT_DISCLAIMER
