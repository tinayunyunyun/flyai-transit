"""Regression guard for F5 — share_url base URL is env-configurable.

Before the fix, `compose.py` hardcoded `https://transit.fly.ai/plan/...`.
The domain `transit.fly.ai` was never registered, so every shipped plan
linked to a dead URL (and, worse, a potential phishing target if anyone
grabbed the domain later).

After F5:
  - Default base is `http://127.0.0.1:3847` (matches `flyai-transit preview`,
    so cold-install users can click the link and see their own plan).
  - Override via `FLYAI_SHARE_BASE_URL` env (for deployed share pages, e.g.
    `https://flyai.vercel.app`).
  - Trailing slash is stripped — the code joins `{base}/plan/{id}` and we
    don't want `//`.

These tests use the minimal public API of `_share_base_url()` to exercise
env-driven behaviour without spinning up the whole compose pipeline.
"""

from __future__ import annotations

import os

from app.core import compose as compose_module


def _clear_share_env() -> None:
    os.environ.pop("FLYAI_SHARE_BASE_URL", None)


def test_default_base_url_is_local_preview(monkeypatch) -> None:
    monkeypatch.delenv("FLYAI_SHARE_BASE_URL", raising=False)
    base = compose_module._share_base_url()
    assert base == "http://127.0.0.1:3847"


def test_default_share_url_does_not_contain_dead_domain(monkeypatch) -> None:
    """Hard invariant: `transit.fly.ai` must NEVER appear in default output
    (that domain is unregistered). If this fails, the hardcoded string
    resurfaced somewhere."""
    monkeypatch.delenv("FLYAI_SHARE_BASE_URL", raising=False)
    base = compose_module._share_base_url()
    assert "transit.fly.ai" not in base


def test_base_url_can_be_overridden_via_env(monkeypatch) -> None:
    monkeypatch.setenv("FLYAI_SHARE_BASE_URL", "https://x.example")
    assert compose_module._share_base_url() == "https://x.example"


def test_base_url_strips_trailing_slash(monkeypatch) -> None:
    monkeypatch.setenv("FLYAI_SHARE_BASE_URL", "https://x.example/")
    assert compose_module._share_base_url() == "https://x.example"


def test_base_url_strips_multiple_trailing_slashes(monkeypatch) -> None:
    """rstrip('/') removes *all* trailing slashes — paranoid users who
    write `https://x.example///` shouldn't get a URL with `//plan/`."""
    monkeypatch.setenv("FLYAI_SHARE_BASE_URL", "https://x.example///")
    assert compose_module._share_base_url() == "https://x.example"


def test_end_to_end_share_url_uses_override(monkeypatch) -> None:
    """Drive one real `compose_transit_plan()` call and assert that the
    override flows through to the emitted `share_url` field. Uses the
    fixture QR871/QR015 pair so no real API call is made."""
    import asyncio

    from app.models import PlanRequest

    monkeypatch.setenv("FLYAI_SHARE_BASE_URL", "https://example.test")
    monkeypatch.setenv("AVIATIONSTACK_USE_FIXTURE", "1")

    req = PlanRequest(
        inbound_flight="QR871",
        outbound_flight="QR015",
        transit_airport="DOH",
        final_destination_iata="LHR",
        nationality="CN",
    )
    plan = asyncio.run(compose_module.compose_transit_plan(req))
    assert plan.share_url.startswith("https://example.test/plan/")
    assert "transit.fly.ai" not in plan.share_url
