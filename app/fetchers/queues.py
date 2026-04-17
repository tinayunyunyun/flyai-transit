"""
Queue / crowd data fetcher — migrated from v1.3 fetch_transit_context.py.

Data sources (in priority order):
  1. flightqueue.com (8000+ airports, aggregated estimates)
  2. Official airport wait-time pages (from airport_registry.json)
  3. Flight density proxy (flightradar24 departure-board heuristic)

Each QueueInfo is tagged with signal_type so the UI shows the correct
data-source badge.

IMPORTANT: proxy estimates must NEVER be labelled as "official real-time".
"""

import json
import logging
import re
from datetime import UTC, datetime
from html.parser import HTMLParser
from pathlib import Path
from typing import Literal, Optional

import httpx

from app.models import QueueInfo, SourceType

logger = logging.getLogger(__name__)

_REGISTRY_PATH = Path(__file__).parent.parent / "knowledge" / "airport_registry.json"
_FLIGHTQUEUE_TEMPLATE = "https://flightqueue.com/airport/{code}"
_FLIGHTRADAR_TEMPLATE = "https://www.flightradar24.com/data/airports/{code_lower}"


def _load_registry() -> dict:
    try:
        return json.loads(_REGISTRY_PATH.read_text())
    except Exception as exc:
        logger.warning("Could not load airport registry: %s", exc)
        return {}


# ── HTML parser ───────────────────────────────────────────────────────────────

class _QueueHTMLParser(HTMLParser):
    """Parse flightqueue.com / official wait-time pages for checkpoint data."""

    _CHECKPOINTS: dict[str, list[str]] = {
        "security": ["security", "安检"],
        "immigration": ["immigration", "customs", "入境", "海关", "边检"],
        "baggage_claim": ["baggage", "luggage", "行李"],
    }

    def __init__(self) -> None:
        super().__init__()
        self.data: dict[str, dict] = {}
        self._current: Optional[str] = None
        self._buffer: list[str] = []

    def handle_starttag(self, tag: str, attrs: list) -> None:
        if tag not in ("div", "span", "p", "section", "td"):
            return
        d = dict(attrs)
        combined = (d.get("class", "") + " " + d.get("id", "")).lower()
        for checkpoint, keywords in self._CHECKPOINTS.items():
            if any(kw in combined for kw in keywords):
                self._current = checkpoint
                self._buffer = []
                return

    def handle_endtag(self, tag: str) -> None:
        if tag not in ("div", "span", "p", "section", "td"):
            return
        if self._current and self._buffer:
            text = " ".join(self._buffer).strip()
            entry: dict = {}
            mins = self._extract_minutes(text)
            level = self._extract_level(text)
            if mins is not None:
                entry["wait_minutes"] = mins
            if level:
                entry["level"] = level
            if entry:
                self.data[self._current] = entry
            self._current = None
            self._buffer = []

    def handle_data(self, data: str) -> None:
        if self._current is not None:
            self._buffer.append(data)

    @staticmethod
    def _extract_minutes(text: str) -> Optional[int]:
        m = re.search(r"(\d+)\s*(?:min(?:ute)?s?|分钟)", text, re.IGNORECASE)
        return int(m.group(1)) if m else None

    @staticmethod
    def _extract_level(text: str) -> Optional[Literal["low", "medium", "high"]]:
        t = text.lower()
        if any(w in t for w in ("low", "short", "快速", "低")):
            return "low"
        if any(w in t for w in ("high", "long", "slow", "繁忙", "高")):
            return "high"
        if any(w in t for w in ("medium", "moderate", "中等", "中")):
            return "medium"
        return None


# ── HTTP helper ───────────────────────────────────────────────────────────────

async def _fetch_html(
    url: str,
    client: Optional[httpx.AsyncClient] = None,
) -> Optional[str]:
    own = client is None
    if own:
        client = httpx.AsyncClient(timeout=10.0, follow_redirects=True)
    try:
        resp = await client.get(url)
        resp.raise_for_status()
        return resp.text
    except Exception as exc:
        logger.debug("Fetch failed %s: %s", url, exc)
        return None
    finally:
        if own:
            await client.aclose()


# ── QueueInfo factory ─────────────────────────────────────────────────────────

def _make_queue_info(
    checkpoint: str,
    section_data: dict,
    signal_type: Literal["official", "flightqueue", "proxy", "none"],
    source_url: str,
) -> QueueInfo:
    level = section_data.get("level")
    wait = section_data.get("wait_minutes")

    if level == "low":
        summary = "排队较短"
    elif level == "high":
        summary = "排队较长"
    elif level == "medium":
        summary = "中等排队"
    elif wait is not None:
        summary = f"预计等待约 {wait} 分钟"
    else:
        summary = "排队情况未知"

    src_type = (
        SourceType.RULE
        if signal_type in ("official", "flightqueue")
        else SourceType.EXPERIENCE
    )

    return QueueInfo(
        checkpoint=checkpoint,
        level=level,
        wait_minutes=wait,
        signal_type=signal_type,
        summary=summary,
        source_type=src_type,
        source_url=source_url,
        fetched_at=datetime.now(UTC),
    )


# ── Per-source fetchers ───────────────────────────────────────────────────────

async def _from_flightqueue(
    url: str,
    client: Optional[httpx.AsyncClient],
) -> list[QueueInfo]:
    html = await _fetch_html(url, client)
    if not html:
        return []
    parser = _QueueHTMLParser()
    parser.feed(html)
    if not parser.data:
        return []
    return [
        _make_queue_info(cp, data, "flightqueue", url)
        for cp, data in parser.data.items()
    ]


async def _from_official(
    url: str,
    client: Optional[httpx.AsyncClient],
) -> list[QueueInfo]:
    html = await _fetch_html(url, client)
    if not html:
        return []
    parser = _QueueHTMLParser()
    parser.feed(html)
    if not parser.data:
        return []
    return [
        _make_queue_info(cp, data, "official", url)
        for cp, data in parser.data.items()
    ]


def _parse_flight_count(html: str) -> Optional[int]:
    for pattern in (
        r'flight[_\s]?count["\s:]+(\d+)',
        r"(\d+)\s*flights?",
        r'total[_\s]?flights["\s:]+(\d+)',
    ):
        m = re.search(pattern, html, re.IGNORECASE)
        if m:
            try:
                return int(m.group(1))
            except ValueError:
                continue
    return None


async def _from_proxy(
    url: str,
    client: Optional[httpx.AsyncClient],
) -> list[QueueInfo]:
    """Estimate crowd level from flightradar24 departure-board density."""
    html = await _fetch_html(url, client)
    if not html:
        return []
    count = _parse_flight_count(html)
    if count is None:
        return []
    level: Literal["low", "medium", "high"] = (
        "low" if count < 10 else "high" if count >= 25 else "medium"
    )
    return [_make_queue_info("security", {"level": level}, "proxy", url)]


# ── Public API ────────────────────────────────────────────────────────────────

async def fetch_queue_data(
    airport_iata: str,
    terminal: Optional[str] = None,
    transit_datetime: Optional[str] = None,
    *,
    client: Optional[httpx.AsyncClient] = None,
) -> list[QueueInfo]:
    """Fetch real-time or estimated queue data for transit checkpoints.

    Returns QueueInfo for each checkpoint where data is available.
    Missing checkpoints are omitted — callers must not assume all three
    checkpoints are always present.

    Args:
        airport_iata: IATA airport code.
        terminal: Specific terminal to query (not yet used to modify URL).
        transit_datetime: ISO datetime for time-aware estimates (future use).
        client: Optional httpx client injected by tests (keyword-only).

    Returns:
        List of QueueInfo for available checkpoints, signal_type set correctly.
    """
    code = airport_iata.upper()
    registry = _load_registry()
    config = registry.get(code, {})

    # Source 1: flightqueue.com
    fq_url = (config.get("crowd") or {}).get("flightqueue") or _FLIGHTQUEUE_TEMPLATE.format(code=code)
    result = await _from_flightqueue(fq_url, client)
    if result:
        return result

    # Source 2: Official wait-time page
    official_url = config.get("wait_time_security") or config.get("wait_time_immigration")
    if official_url:
        result = await _from_official(official_url, client)
        if result:
            return result

    # Source 3: Flight-density proxy
    proxy_url = _FLIGHTRADAR_TEMPLATE.format(code_lower=code.lower())
    return await _from_proxy(proxy_url, client)
