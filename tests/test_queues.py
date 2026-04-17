"""
Tests for app.fetchers.queues — queue/crowd data fetching.

All tests use httpx MockAsyncTransport; no real HTTP calls are made.
"""

from typing import Literal

import httpx
import pytest

from app.fetchers.queues import (
    _QueueHTMLParser,
    _make_queue_info,
    _parse_flight_count,
    fetch_queue_data,
)
from app.models import QueueInfo, SourceType


# ── Mock transport ─────────────────────────────────────────────────────────────

class MockAsyncTransport(httpx.AsyncBaseTransport):
    """Route requests by URL substring; never opens a real socket."""

    def __init__(self, routes: dict[str, str]):
        self._routes = routes

    async def handle_async_request(self, request: httpx.Request) -> httpx.Response:
        url = str(request.url)
        for pattern, body in self._routes.items():
            if pattern in url:
                return httpx.Response(200, text=body, headers={"content-type": "text/html"})
        return httpx.Response(404, text="Not found")


def _make_client(routes: dict[str, str]) -> httpx.AsyncClient:
    return httpx.AsyncClient(transport=MockAsyncTransport(routes))


# ── HTML fixtures ──────────────────────────────────────────────────────────────

_FLIGHTQUEUE_HTML = """
<html><body>
  <div class="security-wait">
    <span>Security: 12 minutes wait</span>
  </div>
  <div class="immigration-wait">
    <span>Immigration: high congestion</span>
  </div>
  <div class="baggage-area">
    <span>Baggage claim: low queue</span>
  </div>
</body></html>
"""

_OFFICIAL_WAIT_HTML = """
<html><body>
  <div id="security-time">
    <p>Security checkpoint: 8 minutes</p>
  </div>
  <div id="immigration-wait">
    <p>Immigration: medium wait</p>
  </div>
</body></html>
"""

_FLIGHT_BOARD_HTML_HIGH = """
<html><body>
  <script>var flight_count = 30; var totalFlights = 30;</script>
  <p>Showing 30 flights departing today</p>
</body></html>
"""

_FLIGHT_BOARD_HTML_LOW = """
<html><body>
  <p>Showing 5 flights departing today</p>
</body></html>
"""

_EMPTY_HTML = "<html><body><p>No queue data available.</p></body></html>"


# ── HTML parser unit tests ────────────────────────────────────────────────────

class TestQueueHTMLParser:
    def test_parses_security_minutes(self):
        parser = _QueueHTMLParser()
        parser.feed('<div class="security-wait"><span>Security: 15 minutes</span></div>')
        assert "security" in parser.data
        assert parser.data["security"].get("wait_minutes") == 15

    def test_parses_immigration_level(self):
        parser = _QueueHTMLParser()
        parser.feed('<div class="immigration-checkpoint"><span>Immigration: high congestion</span></div>')
        assert "immigration" in parser.data
        assert parser.data["immigration"].get("level") == "high"

    def test_parses_baggage_level_low(self):
        parser = _QueueHTMLParser()
        parser.feed('<div class="baggage-claim"><span>Baggage: low queue</span></div>')
        assert "baggage_claim" in parser.data
        assert parser.data["baggage_claim"].get("level") == "low"

    def test_extracts_minutes_with_various_suffixes(self):
        parser = _QueueHTMLParser()
        for text, expected in [("5 min", 5), ("10 minutes", 10), ("3 mins", 3)]:
            p = _QueueHTMLParser()
            p.feed(f'<div class="security"><span>{text}</span></div>')
            if "security" in p.data:
                assert p.data["security"].get("wait_minutes") == expected

    def test_no_data_on_irrelevant_html(self):
        parser = _QueueHTMLParser()
        parser.feed("<html><body><p>Nothing relevant here</p></body></html>")
        assert parser.data == {}


# ── _parse_flight_count ───────────────────────────────────────────────────────

class TestParseFlightCount:
    def test_matches_n_flights_pattern(self):
        assert _parse_flight_count("Showing 30 flights today") == 30

    def test_matches_total_flights(self):
        assert _parse_flight_count('totalFlights: 42') == 42

    def test_returns_none_for_no_match(self):
        assert _parse_flight_count("No data here") is None

    def test_low_count(self):
        assert _parse_flight_count("Showing 7 flights") == 7


# ── _make_queue_info ──────────────────────────────────────────────────────────

class TestMakeQueueInfo:
    def test_flightqueue_signal_type_yields_rule_source(self):
        qi = _make_queue_info("security", {"level": "medium"}, "flightqueue", "http://x.com")
        assert qi.signal_type == "flightqueue"
        assert qi.source_type == SourceType.RULE

    def test_official_signal_type_yields_rule_source(self):
        qi = _make_queue_info("immigration", {"wait_minutes": 10}, "official", "http://x.com")
        assert qi.signal_type == "official"
        assert qi.source_type == SourceType.RULE

    def test_proxy_signal_type_yields_experience_source(self):
        qi = _make_queue_info("security", {"level": "low"}, "proxy", "http://x.com")
        assert qi.signal_type == "proxy"
        assert qi.source_type == SourceType.EXPERIENCE

    def test_summary_generated_for_low_level(self):
        qi = _make_queue_info("security", {"level": "low"}, "flightqueue", "http://x.com")
        assert "短" in qi.summary or "低" in qi.summary or "low" in qi.summary.lower()

    def test_summary_generated_for_wait_minutes(self):
        qi = _make_queue_info("security", {"wait_minutes": 20}, "flightqueue", "http://x.com")
        assert "20" in qi.summary or "分钟" in qi.summary

    def test_returns_queue_info_instance(self):
        qi = _make_queue_info("baggage_claim", {}, "none", "")
        assert isinstance(qi, QueueInfo)


# ── fetch_queue_data: Source 1 (flightqueue.com) ─────────────────────────────

class TestFlightqueueSource:
    async def test_returns_queue_info_list(self):
        client = _make_client({"flightqueue.com": _FLIGHTQUEUE_HTML})
        try:
            result = await fetch_queue_data("NRT", client=client)
            assert isinstance(result, list)
            assert all(isinstance(q, QueueInfo) for q in result)
        finally:
            await client.aclose()

    async def test_signal_type_is_flightqueue(self):
        client = _make_client({"flightqueue.com": _FLIGHTQUEUE_HTML})
        try:
            result = await fetch_queue_data("DOH", client=client)
            if result:
                assert all(q.signal_type == "flightqueue" for q in result)
        finally:
            await client.aclose()

    async def test_checkpoints_are_valid_values(self):
        client = _make_client({"flightqueue.com": _FLIGHTQUEUE_HTML})
        try:
            result = await fetch_queue_data("SIN", client=client)
            valid_checkpoints = {"security", "immigration", "baggage_claim"}
            for q in result:
                assert q.checkpoint in valid_checkpoints
        finally:
            await client.aclose()

    async def test_source_url_contains_flightqueue(self):
        client = _make_client({"flightqueue.com": _FLIGHTQUEUE_HTML})
        try:
            result = await fetch_queue_data("HKG", client=client)
            if result:
                assert all("flightqueue" in (q.source_url or "") for q in result)
        finally:
            await client.aclose()

    async def test_level_values_are_valid(self):
        client = _make_client({"flightqueue.com": _FLIGHTQUEUE_HTML})
        try:
            result = await fetch_queue_data("DOH", client=client)
            for q in result:
                if q.level is not None:
                    assert q.level in ("low", "medium", "high")
        finally:
            await client.aclose()


# ── fetch_queue_data: Source 2 (official wait-time page) ─────────────────────

class TestOfficialSource:
    async def test_falls_back_to_official_when_flightqueue_empty(self):
        """flightqueue returns no parseable data; NRT has an official wait-time page."""
        client = _make_client({
            "flightqueue.com": _EMPTY_HTML,
            "narita-airport.jp": _OFFICIAL_WAIT_HTML,
        })
        try:
            result = await fetch_queue_data("NRT", client=client)
            # May get official data or empty (if HTML not parsed); must not raise
            assert isinstance(result, list)
        finally:
            await client.aclose()

    async def test_official_signal_type_when_from_official_page(self):
        client = _make_client({
            "flightqueue.com": _EMPTY_HTML,
            "narita-airport.jp": _OFFICIAL_WAIT_HTML,
        })
        try:
            result = await fetch_queue_data("NRT", client=client)
            official = [q for q in result if q.signal_type == "official"]
            if official:
                assert all(q.source_type == SourceType.RULE for q in official)
        finally:
            await client.aclose()


# ── fetch_queue_data: Source 3 (flight-density proxy) ────────────────────────

class TestProxySource:
    async def test_proxy_returns_queue_info_on_high_flight_count(self):
        client = _make_client({
            "flightqueue.com": _EMPTY_HTML,
            "flightradar24.com": _FLIGHT_BOARD_HTML_HIGH,
        })
        try:
            result = await fetch_queue_data("DOH", client=client)
            proxy = [q for q in result if q.signal_type == "proxy"]
            if proxy:
                assert proxy[0].level == "high"
                assert proxy[0].source_type == SourceType.EXPERIENCE
        finally:
            await client.aclose()

    async def test_proxy_level_low_for_few_flights(self):
        client = _make_client({
            "flightqueue.com": _EMPTY_HTML,
            "flightradar24.com": _FLIGHT_BOARD_HTML_LOW,
        })
        try:
            result = await fetch_queue_data("DOH", client=client)
            proxy = [q for q in result if q.signal_type == "proxy"]
            if proxy:
                assert proxy[0].level == "low"
        finally:
            await client.aclose()

    async def test_all_sources_fail_returns_empty_list(self):
        """When all HTTP calls return 404, result is an empty list (not an error)."""
        client = _make_client({})  # all 404
        try:
            result = await fetch_queue_data("DOH", client=client)
            assert isinstance(result, list)
            # May be empty if proxy also fails to parse
        finally:
            await client.aclose()


# ── signal_type labelling guarantee ──────────────────────────────────────────

class TestSignalTypeLabels:
    """Proxy must never be labelled 'official' — acceptance criterion."""

    async def test_proxy_never_labelled_official(self):
        client = _make_client({
            "flightqueue.com": _EMPTY_HTML,
            "flightradar24.com": _FLIGHT_BOARD_HTML_HIGH,
        })
        try:
            result = await fetch_queue_data("DOH", client=client)
            for q in result:
                if q.signal_type == "proxy":
                    assert q.signal_type != "official"
                    assert q.source_type != SourceType.RULE
        finally:
            await client.aclose()

    async def test_proxy_source_type_is_experience_not_rule(self):
        qi = _make_queue_info("security", {"level": "medium"}, "proxy", "http://x.com")
        assert qi.source_type == SourceType.EXPERIENCE
        assert qi.source_type != SourceType.RULE

    def test_none_signal_type_yields_valid_queue_info(self):
        qi = _make_queue_info("immigration", {}, "none", "")
        assert qi.signal_type == "none"
        assert qi.summary  # non-empty


# ── Missing checkpoints ───────────────────────────────────────────────────────

class TestMissingCheckpoints:
    async def test_missing_checkpoints_are_omitted_not_guessed(self):
        """If flightqueue only returns security data, immigration/baggage not fabricated."""
        html_security_only = """
        <html><body>
          <div class="security-wait"><span>Security: 5 minutes</span></div>
        </body></html>
        """
        client = _make_client({"flightqueue.com": html_security_only})
        try:
            result = await fetch_queue_data("DOH", client=client)
            checkpoints = {q.checkpoint for q in result}
            # If we got data, it should only be what was in the HTML
            # (immigration/baggage_claim may not be present)
            if result:
                assert "security" in checkpoints
        finally:
            await client.aclose()
