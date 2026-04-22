"""Regression guard for F2 + S6 — visa whitelist source of truth.

Before the fix, `app/core/visa.py` loaded a stale 1-entry JSON
(`app/core/visa_whitelist.json`, only the 96h QR TWOV rule, no airside
or 2018 中卡 bilateral exemption). The precision-audited version lived
at `app/knowledge/visa_whitelist.json` but was never loaded at runtime.

After F2 / S6:
  - `_WHITELIST_PATH` points to `app/knowledge/visa_whitelist.json`
  - The stale `app/core/visa_whitelist.json` is deleted
  - First-hit lookup for CN + DOH returns the airside entry → not_required

If any assertion here fails, the most likely regression is someone
re-introducing the `app/core/visa_whitelist.json` path or copy of the
JSON back into `app/core/`.
"""

from __future__ import annotations

import json
from pathlib import Path

from app.core import visa as visa_module
from app.core.visa import check_visa
from app.models import SourceType, VisaVerdict


PROJECT_ROOT = Path(__file__).resolve().parent.parent


def test_whitelist_path_points_to_knowledge_dir() -> None:
    """Invariant: runtime whitelist must live under `app/knowledge/`."""
    path = visa_module._WHITELIST_PATH.resolve()
    assert path.parts[-3:] == ("app", "knowledge", "visa_whitelist.json"), (
        f"Expected app/knowledge/visa_whitelist.json, got {path}"
    )
    assert path.is_file(), f"Whitelist missing at {path}"


def test_stale_core_whitelist_is_removed() -> None:
    """`app/core/visa_whitelist.json` must stay deleted — having two copies
    risks silent divergence and is exactly the bug F2 fixes."""
    stale = PROJECT_ROOT / "app" / "core" / "visa_whitelist.json"
    assert not stale.exists(), (
        f"Stale whitelist reappeared at {stale}. "
        "Only `app/knowledge/visa_whitelist.json` is authoritative."
    )


def test_knowledge_whitelist_has_multiple_doh_entries() -> None:
    """The knowledge/ version must carry at least the airside + bilateral
    entries, not just the single QR 96h TWOV one."""
    path = visa_module._WHITELIST_PATH
    data = json.loads(path.read_text(encoding="utf-8"))
    doh_entries = data["entries"]["DOH"]
    assert len(doh_entries) >= 2, (
        f"Expected ≥2 DOH entries (airside + bilateral + QR96h), got {len(doh_entries)}"
    )
    verdicts = [e.get("verdict") for e in doh_entries if e.get("nationality") == "CN"]
    assert "not_required" in verdicts, (
        f"CN airside entry missing; only got verdicts {verdicts}"
    )


def test_cn_doh_returns_not_required() -> None:
    """F2 core behaviour: CN 护照 + DOH 命中 airside 条目 → not_required。"""
    result = check_visa("DOH", "CN", transit_duration_hours=3.0, has_onward_ticket=True)
    assert result.verdict == VisaVerdict.NOT_REQUIRED
    assert result.confidence == "high"
    assert result.source_type == SourceType.RULE


def test_cn_doh_source_url_is_official_domain() -> None:
    """Source URL must come from the first DOH+CN entry (airside),
    which cites dohahamadairport.com — not a generic fallback."""
    result = check_visa("DOH", "CN", transit_duration_hours=3.0, has_onward_ticket=True)
    assert result.source_url is not None
    assert "dohahamadairport.com" in result.source_url


def test_lookup_entry_returns_first_match_in_order() -> None:
    """Implementation-level invariant: `_lookup_entry` returns the first
    entry whose `nationality` matches. JSON order therefore encodes
    priority (airside first, bilateral second, QR TWOV last)."""
    path = visa_module._WHITELIST_PATH
    data = json.loads(path.read_text(encoding="utf-8"))
    first_cn_entry = next(
        e for e in data["entries"]["DOH"] if e.get("nationality") == "CN"
    )
    assert first_cn_entry["verdict"] == "not_required", (
        "First DOH+CN entry must be airside/not_required; "
        "if you reorder the JSON, visa.py's first-hit logic changes silently."
    )
