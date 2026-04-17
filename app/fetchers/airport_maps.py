"""
Airport terminal map fetcher — migrated from v1.3 fetch_transit_context.py.

Three-layer architecture:
  Layer 1: ifly.com (global, 375+ airports, no API key)
  Layer 2: Official airport website maps (Tier 1 airports from registry)
  Layer 3: URL fallback (returns source_url with inline_available=False)

Output: list of map image URL dicts for the airport_map card.
"""

import json
import logging
from html.parser import HTMLParser
from pathlib import Path
from typing import Optional
from urllib.parse import urljoin

import httpx

logger = logging.getLogger(__name__)

_REGISTRY_PATH = Path(__file__).parent.parent / "knowledge" / "airport_registry.json"

# ifly.com slug mapping — verified during v1.3 research
_IFLY_SLUGS: dict[str, str] = {
    "NRT": "tokyo-narita-NRT",
    "HND": "tokyo-haneda-HND",
    "HKG": "hong-kong-international",
    "DXB": "dubai",
    "SIN": "singapore-changi",
    "ICN": "seoul-incheon-international",
    "BKK": "bangkok-suvarnabhumi",
    "DOH": "doha-hamad-international",
    "IST": "istanbul",
    "KUL": "kuala-lumpur-international",
    "LHR": "london-heathrow",
    "CDG": "paris-charles-de-gaulle",
    "FRA": "frankfurt",
    "AMS": "amsterdam-schiphol",
    "TPE": "taipei-taoyuan-international",
    "SYD": "sydney",
    "LAX": "los-angeles-international",
    "JFK": "new-york-jfk",
    "ORD": "chicago-ohare-international",
}
_IFLY_TEMPLATE = "https://www.ifly.com/airports/{slug}-airport/terminal-map"
_IFLY_FALLBACK = "https://www.ifly.com/airports/{code}/terminal-map"


def _load_registry() -> dict:
    try:
        return json.loads(_REGISTRY_PATH.read_text())
    except Exception as exc:
        logger.warning("Could not load airport registry: %s", exc)
        return {}


def ifly_url(airport_iata: str) -> str:
    """Return the ifly.com terminal-map URL for the given airport code."""
    code = airport_iata.upper()
    slug = _IFLY_SLUGS.get(code)
    if slug:
        return _IFLY_TEMPLATE.format(slug=slug)
    return _IFLY_FALLBACK.format(code=code)


class _TerminalMapParser(HTMLParser):
    """Extract terminal/floor map image URLs from an HTML page."""

    _MAP_KEYWORDS = ("terminal", "map", "floor", "level", "concourse")

    def __init__(self, base_url: str) -> None:
        super().__init__()
        self.base_url = base_url
        self.images: list[dict] = []

    def handle_starttag(self, tag: str, attrs: list) -> None:
        if tag != "img":
            return
        d = dict(attrs)
        src = d.get("src", "")
        alt = d.get("alt", "")
        title = d.get("title", "")
        combined = (src + alt + title).lower()
        if any(kw in combined for kw in self._MAP_KEYWORDS):
            self.images.append({"src": urljoin(self.base_url, src), "alt": alt})


async def _fetch_html(
    url: str,
    client: Optional[httpx.AsyncClient] = None,
) -> Optional[str]:
    """Fetch HTML from *url*; returns None on any failure."""
    own = client is None
    if own:
        client = httpx.AsyncClient(timeout=10.0, follow_redirects=True)
    try:
        resp = await client.get(url)
        resp.raise_for_status()
        return resp.text
    except Exception as exc:
        logger.debug("HTML fetch failed %s: %s", url, exc)
        return None
    finally:
        if own:
            await client.aclose()


async def _images_from_url(
    url: str,
    source_type: str,
    client: Optional[httpx.AsyncClient] = None,
) -> list[dict]:
    """Fetch *url* and return up to 5 terminal-map image dicts."""
    html = await _fetch_html(url, client)
    if not html:
        return []
    parser = _TerminalMapParser(base_url=url)
    parser.feed(html)
    return [
        {
            "title": img.get("alt") or "Terminal Map",
            "image_url": img["src"],
            "source_url": url,
            "source_type": source_type,
            "inline_available": True,
            "why_it_matters": "确认到达层和入境方向",
        }
        for img in parser.images[:5]
    ]


async def fetch_terminal_maps(
    airport_iata: str,
    inbound_terminal: Optional[str] = None,
    outbound_terminal: Optional[str] = None,
    *,
    client: Optional[httpx.AsyncClient] = None,
) -> list[dict]:
    """Fetch terminal map images for an airport.

    Returns a list of dicts with keys: title, image_url, source_url,
    source_type, inline_available, why_it_matters.

    Args:
        airport_iata: IATA airport code (e.g. "DOH", "NRT", "HKG").
        inbound_terminal: Arrival terminal (informational, not yet used to filter).
        outbound_terminal: Departure terminal (informational).
        client: Optional httpx client injected by tests (keyword-only).

    Returns:
        Non-empty list of map metadata dicts.  The last-resort entry has
        inline_available=False but always contains a valid source_url.
    """
    code = airport_iata.upper()
    registry = _load_registry()
    airport_config = registry.get(code, {})
    official_url: str = airport_config.get("official_map", "")

    # Layer 1: ifly.com
    images = await _images_from_url(
        ifly_url(code), source_type="third_party_aggregator", client=client
    )

    # Layer 2: Official airport map
    if not images and official_url:
        images = await _images_from_url(official_url, source_type="official", client=client)

    # Layer 3: URL-only fallback (no inline image available)
    if not images:
        fallback_url = official_url or ifly_url(code)
        images = [
            {
                "title": f"{code} Terminal Map",
                "image_url": "",
                "source_url": fallback_url,
                "source_type": "official" if official_url else "third_party_aggregator",
                "inline_available": False,
                "why_it_matters": "访问源网站查看航站楼地图",
            }
        ]

    return images
