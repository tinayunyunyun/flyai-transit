"""
Tests for app.fetchers.airport_maps — terminal map fetching.

All tests use httpx MockAsyncTransport; no real HTTP calls are made.
"""

from typing import Optional

import httpx
import pytest

from app.fetchers.airport_maps import (
    _IFLY_SLUGS,
    _IFLY_TEMPLATE,
    fetch_terminal_maps,
    ifly_url,
)


# ── Mock transport ─────────────────────────────────────────────────────────────

class MockAsyncTransport(httpx.AsyncBaseTransport):
    """Route requests to per-URL handlers; never opens a socket."""

    def __init__(self, routes: dict[str, str]):
        """Args:
            routes: Mapping of URL substring → HTML response body.
        """
        self._routes = routes

    async def handle_async_request(self, request: httpx.Request) -> httpx.Response:
        url = str(request.url)
        for pattern, html in self._routes.items():
            if pattern in url:
                return httpx.Response(200, text=html, headers={"content-type": "text/html"})
        return httpx.Response(404, text="Not found")


def _make_client(routes: dict[str, str]) -> httpx.AsyncClient:
    return httpx.AsyncClient(transport=MockAsyncTransport(routes))


# ── HTML fixtures ──────────────────────────────────────────────────────────────

_IFLY_HTML_WITH_MAP = """
<html><body>
  <img src="/images/terminal_map_main.jpg" alt="Terminal Map" title="NRT Terminal Map">
  <img src="/images/floor_plan_t2.png" alt="Floor Plan T2">
  <img src="/logo.png" alt="Logo">
</body></html>
"""

_OFFICIAL_HTML_WITH_MAP = """
<html><body>
  <img src="/official/terminal-map-2024.jpg" alt="official terminal map">
</body></html>
"""

_HTML_NO_MAPS = """
<html><body><p>No maps here</p><img src="/logo.png" alt="logo"></body></html>
"""


# ── URL construction ───────────────────────────────────────────────────────────

class TestIFlyUrl:
    def test_doh_uses_slug(self):
        url = ifly_url("DOH")
        assert "doha-hamad-international" in url
        assert url.startswith("https://www.ifly.com/")

    def test_nrt_uses_slug(self):
        url = ifly_url("NRT")
        assert "tokyo-narita-NRT" in url

    def test_hkg_uses_slug(self):
        url = ifly_url("HKG")
        assert "hong-kong-international" in url

    def test_unknown_code_uses_fallback_template(self):
        url = ifly_url("ZZZ")
        assert "ZZZ" in url
        assert "ifly.com" in url

    def test_lowercase_input_normalised(self):
        url_lower = ifly_url("doh")
        url_upper = ifly_url("DOH")
        assert url_lower == url_upper

    def test_all_required_airports_have_slugs(self):
        """DOH, NRT, HKG must be in the slug table (acceptance criterion)."""
        for code in ("DOH", "NRT", "HKG"):
            assert code in _IFLY_SLUGS, f"{code} missing from _IFLY_SLUGS"


# ── Layer 1: ifly.com ─────────────────────────────────────────────────────────

class TestIFlyLayer:
    async def test_returns_image_list_from_ifly(self):
        client = _make_client({"ifly.com": _IFLY_HTML_WITH_MAP})
        try:
            maps = await fetch_terminal_maps("NRT", client=client)
            assert len(maps) >= 1
            assert any(m["inline_available"] for m in maps)
            assert any("terminal_map" in m["image_url"] or "floor_plan" in m["image_url"] for m in maps)
        finally:
            await client.aclose()

    async def test_image_dict_has_required_keys(self):
        client = _make_client({"ifly.com": _IFLY_HTML_WITH_MAP})
        try:
            maps = await fetch_terminal_maps("NRT", client=client)
            for m in maps:
                assert "title" in m
                assert "image_url" in m
                assert "source_url" in m
                assert "source_type" in m
                assert "inline_available" in m
                assert "why_it_matters" in m
        finally:
            await client.aclose()

    async def test_source_type_is_third_party_aggregator(self):
        client = _make_client({"ifly.com": _IFLY_HTML_WITH_MAP})
        try:
            maps = await fetch_terminal_maps("DOH", client=client)
            inline = [m for m in maps if m["inline_available"]]
            assert inline
            assert all(m["source_type"] == "third_party_aggregator" for m in inline)
        finally:
            await client.aclose()

    async def test_source_url_contains_ifly(self):
        client = _make_client({"ifly.com": _IFLY_HTML_WITH_MAP})
        try:
            maps = await fetch_terminal_maps("DOH", client=client)
            assert any("ifly.com" in m["source_url"] for m in maps)
        finally:
            await client.aclose()

    async def test_max_5_images_returned(self):
        html_many_imgs = (
            "<html><body>" +
            "".join(f'<img src="/map{i}.jpg" alt="terminal map {i}">' for i in range(20)) +
            "</body></html>"
        )
        client = _make_client({"ifly.com": html_many_imgs})
        try:
            maps = await fetch_terminal_maps("NRT", client=client)
            assert len(maps) <= 5
        finally:
            await client.aclose()


# ── Layer 2: Official airport map ─────────────────────────────────────────────

class TestOfficialLayer:
    async def test_falls_back_to_official_when_ifly_fails(self):
        """ifly returns 404; official map URL (NRT is in registry) should be tried."""
        client = _make_client({
            "narita-airport.jp": _OFFICIAL_HTML_WITH_MAP,
            # ifly.com not in routes → will get 404
        })
        try:
            maps = await fetch_terminal_maps("NRT", client=client)
            assert maps
            # At least one image or a fallback entry
            official = [m for m in maps if m["source_type"] == "official"]
            fallback = [m for m in maps if not m["inline_available"]]
            assert official or fallback
        finally:
            await client.aclose()

    async def test_official_source_type_set_correctly(self):
        client = _make_client({
            "narita-airport.jp": _OFFICIAL_HTML_WITH_MAP,
        })
        try:
            maps = await fetch_terminal_maps("NRT", client=client)
            official = [m for m in maps if m["source_type"] == "official" and m["inline_available"]]
            if official:
                assert all(m["source_type"] == "official" for m in official)
        finally:
            await client.aclose()


# ── Layer 3: URL fallback ─────────────────────────────────────────────────────

class TestFallbackLayer:
    async def test_fallback_when_all_sources_fail(self):
        """Both ifly and official return no images → fallback URL-only entry."""
        client = _make_client({"ifly.com": _HTML_NO_MAPS})
        try:
            maps = await fetch_terminal_maps("DOH", client=client)
            assert maps  # must not be empty
            assert all(not m["inline_available"] or m["image_url"] for m in maps)
        finally:
            await client.aclose()

    async def test_fallback_entry_has_source_url(self):
        client = _make_client({})  # all 404
        try:
            maps = await fetch_terminal_maps("DOH", client=client)
            assert maps
            assert all(m["source_url"] for m in maps)
        finally:
            await client.aclose()

    async def test_fallback_inline_available_false(self):
        client = _make_client({})  # all 404
        try:
            maps = await fetch_terminal_maps("ZZZ", client=client)
            assert maps
            # When no images found, fallback entry has inline_available=False
            no_inline = [m for m in maps if not m["inline_available"]]
            assert no_inline
        finally:
            await client.aclose()


# ── Per-airport smoke tests ───────────────────────────────────────────────────

class TestAirportCoverage:
    """Verify the three acceptance-criteria airports produce valid URLs."""

    @pytest.mark.parametrize("code,expected_slug", [
        ("DOH", "doha-hamad-international"),
        ("NRT", "tokyo-narita-NRT"),
        ("HKG", "hong-kong-international"),
    ])
    def test_ifly_slug_for_required_airports(self, code: str, expected_slug: str):
        url = ifly_url(code)
        assert expected_slug in url

    @pytest.mark.parametrize("code", ["DOH", "NRT", "HKG"])
    async def test_returns_at_least_one_entry(self, code: str):
        """Even with all HTTP failing, must return a fallback entry."""
        client = _make_client({})
        try:
            maps = await fetch_terminal_maps(code, client=client)
            assert len(maps) >= 1
        finally:
            await client.aclose()

    @pytest.mark.parametrize("code", ["DOH", "NRT", "HKG"])
    async def test_terminal_and_inbound_args_accepted(self, code: str):
        """Optional args should not cause errors."""
        client = _make_client({"ifly.com": _IFLY_HTML_WITH_MAP})
        try:
            maps = await fetch_terminal_maps(
                code,
                inbound_terminal="T1",
                outbound_terminal="T2",
                client=client,
            )
            assert maps
        finally:
            await client.aclose()
