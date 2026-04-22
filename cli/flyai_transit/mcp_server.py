"""
FlyAI Transit — MCP Server

Exposes four tools via the MCP stdio transport so any MCP-capable AI client
(Claude Desktop, Cursor, Windsurf, Codex CLI, Gemini CLI, Aider, …) can call
the transit engine directly.

Tools
-----
  transit_plan      — Full airport-transit plan (Mode A)
  delay_emergency   — Delay recovery plan (Mode B)
  baggage_check     — Standalone baggage re-check judgment
  open_share_page   — Launch local preview and return shareable URL

Schema contract
---------------
  Follows docs/MCP_TOOL_SCHEMA_DECISION.md verbatim:
    final_destination  → required  (free API never returns future schedules)
    nationality        → default "CN"
    same_pnr           → default True
    has_checked_baggage → default True
    baggage_tag_destination → optional

Unlock
------
  Set FLYAI_UNLOCK_CODE env var (or pass --unlock on the CLI) to decrypt
  secrets.enc and use the live Aviationstack API.  Without it the server
  runs in fixture / demo mode.

Usage
-----
  # stdio (used by all MCP clients)
  flyai-transit-mcp

  # with invite code
  FLYAI_UNLOCK_CODE=<code> flyai-transit-mcp
"""

from __future__ import annotations

import json
import logging
import os
import sys
import webbrowser
from datetime import date as _date
from typing import Optional

from mcp.server.fastmcp import FastMCP

from cli.flyai_transit.secrets import InvalidInviteCodeError, unlock_api_key

logger = logging.getLogger(__name__)

# ── Unlock ────────────────────────────────────────────────────────────────────

def _apply_unlock() -> None:
    """Read FLYAI_UNLOCK_CODE from env and promote to live-API mode if valid."""
    code = os.environ.get("FLYAI_UNLOCK_CODE", "").strip()
    if not code:
        return
    try:
        api_key = unlock_api_key(code)
        os.environ["AVIATIONSTACK_API_KEY"] = api_key
        os.environ["AVIATIONSTACK_USE_FIXTURE"] = "0"
        logger.info("flyai-transit-mcp: live API mode unlocked")
    except InvalidInviteCodeError as exc:
        logger.warning("flyai-transit-mcp: unlock failed (%s) — using fixture mode", exc)
    except FileNotFoundError:
        logger.warning("flyai-transit-mcp: secrets.enc not found — using fixture mode")


# ── MCP server ────────────────────────────────────────────────────────────────

mcp = FastMCP(
    "flyai-transit",
    instructions=(
        "FlyAI Transit helps travelers plan international airport connections. "
        "Use transit_plan for the full connection plan, delay_emergency when a "
        "flight is delayed, baggage_check for a quick luggage re-check verdict, "
        "and open_share_page to generate a shareable visual summary. "
        "Always confirm final_destination with the user before calling transit_plan "
        "— the free flight API cannot infer it automatically."
    ),
)


def _today() -> str:
    return _date.today().isoformat()


# ── Tool 1: transit_plan ──────────────────────────────────────────────────────

@mcp.tool()
async def transit_plan(
    inbound_flight: str,
    outbound_flight: str,
    transit_airport: str,
    final_destination: str,
    nationality: str = "CN",
    same_pnr: bool = True,
    has_checked_baggage: bool = True,
    flight_date: Optional[str] = None,
    baggage_tag_destination: Optional[str] = None,
    is_codeshare: bool = False,
) -> str:
    """Generate a complete airport transit plan for an international layover.

    ⚠ final_destination is REQUIRED — the free Aviationstack tier does not
    return future flight schedules, so the destination MUST be confirmed by
    the user.  Ask: "What is your final destination airport? (e.g. LHR)"

    Args:
        inbound_flight: Inbound flight IATA code, e.g. "QR871" (SHA→DOH leg).
        outbound_flight: Outbound flight IATA code, e.g. "QR015" (DOH→LHR leg).
        transit_airport: Transit airport IATA code, e.g. "DOH".
        final_destination: Final destination airport IATA code, e.g. "LHR".
            REQUIRED — confirm with user before calling.
        nationality: Passport nationality ISO-2 code, default "CN" (Chinese).
            Confirm: "按中国护照判断，对吗？"
        same_pnr: True if both flights are on the same booking/PNR (default True).
            Mention to user — affects baggage through-check eligibility.
        has_checked_baggage: True if traveler has checked bags (default True).
        flight_date: Flight date YYYY-MM-DD (defaults to today).
        baggage_tag_destination: IATA on the physical baggage tag (post check-in only).
        is_codeshare: True if the connection is a codeshare flight.

    Returns:
        JSON string with the full TransitPlan including MCT, immigration,
        baggage verdict, visa check, transit steps, and share URL.
    """
    from app.core.compose import compose_transit_plan
    from app.models import PlanRequest

    req = PlanRequest(
        inbound_flight=inbound_flight.upper(),
        outbound_flight=outbound_flight.upper(),
        transit_airport=transit_airport.upper(),
        flight_date=flight_date or _today(),
        nationality=nationality.upper(),
        final_destination_iata=final_destination.upper() if final_destination else None,
        has_checked_baggage=has_checked_baggage,
        baggage_tag_destination=baggage_tag_destination,
        separate_ticket=not same_pnr,
        is_codeshare=is_codeshare,
    )

    plan = await compose_transit_plan(req)

    return json.dumps(
        {
            "plan_id": plan.plan_id,
            "share_url": plan.share_url,
            "source_type": plan.source_type.value,
            "time_pressure": plan.time_pressure.value,
            "transit_duration_minutes": plan.transit_duration_minutes,
            "mct": {
                "mct_minutes": plan.mct.mct_minutes,
                "actual_need_minutes": plan.mct.actual_need_minutes,
                "buffer_minutes": plan.mct.buffer_minutes,
                "time_pressure": plan.mct.time_pressure.value,
                "source_type": plan.mct.source_type.value,
            },
            "immigration": {
                "required": plan.immigration.required,
                "reason": plan.immigration.reason,
                "source_type": plan.immigration.source_type.value,
            },
            "baggage_decision": {
                "verdict": plan.baggage_decision.verdict.value,
                "judgment_level": plan.baggage_decision.judgment_level,
                "reason": plan.baggage_decision.reason,
                "source_type": plan.baggage_decision.source_type.value,
            },
            "visa_check": {
                "verdict": plan.visa_check.verdict.value,
                "conditions": plan.visa_check.conditions,
                "disclaimer": plan.visa_check.disclaimer,
                "source_type": plan.visa_check.source_type.value,
            },
            "steps": [
                {
                    "step_number": s.step_number,
                    "title": s.title,
                    "estimated_minutes": s.estimated_minutes,
                }
                for s in plan.steps
            ],
            "request_meta": plan.request_meta if hasattr(plan, "request_meta") else {},
        },
        ensure_ascii=False,
        default=str,
    )


# ── Tool 2: delay_emergency ───────────────────────────────────────────────────

@mcp.tool()
async def delay_emergency(
    inbound_flight: str,
    outbound_flight: str,
    transit_airport: str,
    delay_minutes: int,
    flight_date: Optional[str] = None,
    nationality: str = "CN",
) -> str:
    """Generate a delay recovery plan when the inbound flight is delayed.

    Args:
        inbound_flight: Inbound (delayed) flight IATA code, e.g. "QR871".
        outbound_flight: Outbound flight IATA code the traveler hopes to catch, e.g. "QR015".
        transit_airport: Transit airport IATA code, e.g. "DOH".
        delay_minutes: Current delay in minutes (e.g. 45).
        flight_date: Flight date YYYY-MM-DD (defaults to today).
        nationality: Passport nationality ISO-2, default "CN".

    Returns:
        JSON string with verdict (catchable/risky/missed), rush steps,
        remaining transit time, MCT, and alternative flights.
    """
    from app.core.compose import compose_delay_plan
    from app.models import DelayRequest

    req = DelayRequest(
        inbound_flight=inbound_flight.upper(),
        outbound_flight=outbound_flight.upper(),
        transit_airport=transit_airport.upper(),
        delay_minutes=delay_minutes,
        flight_date=flight_date or _today(),
        nationality=nationality.upper() if nationality else None,
    )

    plan = await compose_delay_plan(req)

    return json.dumps(
        {
            "plan_id": plan.plan_id,
            "share_url": plan.share_url,
            "source_type": plan.source_type.value,
            "verdict": plan.verdict.value,
            "delay_minutes": plan.delay_minutes,
            "original_transit_minutes": plan.original_transit_minutes,
            "remaining_transit_minutes": plan.remaining_transit_minutes,
            "mct_minutes": plan.mct_minutes,
            "actual_need_minutes": plan.actual_need_minutes,
            "rush_steps": [
                {
                    "step_number": s.step_number,
                    "title": s.title,
                    "estimated_minutes": s.estimated_minutes,
                }
                for s in (plan.rush_steps or [])
            ],
            "alternative_flights": [
                {
                    "flight_iata": f.flight_iata,
                    "airline_name": f.airline_name,
                    "scheduled_departure": (
                        f.scheduled_departure.isoformat() if f.scheduled_departure else None
                    ),
                    "same_airline": f.same_airline,
                    "rebooking_note": f.rebooking_note,
                }
                for f in (plan.alternative_flights or [])
            ],
        },
        ensure_ascii=False,
        default=str,
    )


# ── Tool 3: baggage_check ─────────────────────────────────────────────────────

@mcp.tool()
def baggage_check(
    inbound_flight: str,
    outbound_flight: str,
    transit_airport: str,
    final_destination: Optional[str] = None,
    same_pnr: bool = True,
    is_codeshare: bool = False,
    baggage_tag_destination: Optional[str] = None,
) -> str:
    """Quick standalone baggage re-check judgment.

    Determines whether the traveler must re-check their bags at the transit
    airport, or whether they flow through automatically.

    Args:
        inbound_flight: Inbound flight IATA code, e.g. "QR871".
        outbound_flight: Outbound flight IATA code, e.g. "QR015".
        transit_airport: Transit airport IATA code, e.g. "DOH".
        final_destination: Final destination IATA, e.g. "LHR" (helps with
            direct-tag check when baggage_tag_destination is unknown).
        same_pnr: True if both flights share a booking/PNR (default True).
        is_codeshare: True if the connection involves a codeshare.
        baggage_tag_destination: IATA code printed on the paper baggage tag
            (only available after airport check-in).

    Returns:
        JSON string with verdict (through_check / re_check_required / unclear),
        judgment_level (1-3), reason, and how_to_confirm.
    """
    from app.core.baggage import judge_baggage

    inbound_airline = inbound_flight[:2].upper() if len(inbound_flight) >= 2 else "??"
    outbound_airline = outbound_flight[:2].upper() if len(outbound_flight) >= 2 else "??"

    decision = judge_baggage(
        transit_airport_iata=transit_airport.upper(),
        inbound_airline=inbound_airline,
        outbound_airline=outbound_airline,
        baggage_tag_destination=baggage_tag_destination,
        final_destination_iata=final_destination.upper() if final_destination else None,
        separate_ticket=not same_pnr,
        is_codeshare=is_codeshare,
    )

    return json.dumps(
        {
            "verdict": decision.verdict.value,
            "reason": decision.reason,
            "judgment_level": decision.judgment_level,
            "how_to_confirm": decision.how_to_confirm,
            "source_type": decision.source_type.value,
        },
        ensure_ascii=False,
        default=str,
    )


# ── Tool 4: open_share_page ───────────────────────────────────────────────────

@mcp.tool()
def open_share_page(
    plan_id: str,
    api_port: int = 8000,
    web_port: int = 3847,
    open_browser: bool = True,
) -> str:
    """Launch the local FastAPI + Next.js preview and return the share URL.

    Starts both servers in the background if they aren't running yet, then
    returns the URL where the visual plan can be viewed.  Optionally opens
    the browser automatically.

    Note: The servers must be stopped manually (or via `flyai-transit preview`).
    This tool is best-effort — if the servers are already running on the
    specified ports the URL is returned immediately.

    Args:
        plan_id: The plan ID to display, e.g. "sha-lhr-via-doh-demo".
        api_port: FastAPI server port (default 8000).
        web_port: Next.js dev server port (default 3847).
        open_browser: Whether to open the URL in the system browser (default True).

    Returns:
        JSON with share_url and status message.
    """
    import subprocess
    import time
    from pathlib import Path

    import httpx

    def _server_up(url: str) -> bool:
        try:
            httpx.get(url, timeout=1.0)
            return True
        except (httpx.HTTPError, OSError):
            return False

    def _find_web_share_mcp() -> Path | None:
        """Locate web/share for the MCP context (best-effort, no sys.exit)."""
        env_path = os.getenv("FLYAI_TRANSIT_WEB_SHARE")
        if env_path:
            p = Path(env_path)
            if (p / "package.json").exists():
                return p
        cwd_candidate = Path.cwd() / "web" / "share"
        if (cwd_candidate / "package.json").exists():
            return cwd_candidate
        src_candidate = Path(__file__).resolve().parent.parent.parent / "web" / "share"
        if (src_candidate / "package.json").exists():
            return src_candidate
        return None

    web_share_found = _find_web_share_mcp()
    repo_root = web_share_found.parent.parent if web_share_found else Path.cwd()
    web_share = web_share_found or (repo_root / "web" / "share")

    api_url = f"http://127.0.0.1:{api_port}/openapi.json"
    web_url = f"http://127.0.0.1:{web_port}/"

    started: list[str] = []

    if not _server_up(api_url):
        python_exe = sys.executable
        subprocess.Popen(
            [python_exe, "-m", "uvicorn", "app.api:app",
             "--host", "127.0.0.1", "--port", str(api_port), "--log-level", "warning"],
            cwd=repo_root,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        started.append(f"FastAPI :{api_port}")

    if not _server_up(web_url) and web_share.exists():
        subprocess.Popen(
            ["npx", "next", "dev", "-p", str(web_port)],
            cwd=web_share,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        started.append(f"Next.js :{web_port}")

    # Brief wait for newly-started servers
    if started:
        deadline = time.monotonic() + 20
        while time.monotonic() < deadline:
            if _server_up(api_url):
                break
            time.sleep(0.5)

    share_url = f"http://127.0.0.1:{web_port}/plan/{plan_id}"
    if open_browser and web_share_found:
        webbrowser.open(share_url)

    result: dict = {
        "share_url": share_url,
        "started_servers": started,
        "status": "ready" if _server_up(api_url) else "starting",
    }
    if not web_share_found:
        result["warning"] = (
            "web/share 前端目录未找到；Next.js 未启动。"
            "在仓库根目录运行，或设置 FLYAI_TRANSIT_WEB_SHARE。"
        )
    return json.dumps(result, ensure_ascii=False)


# ── Entry point ───────────────────────────────────────────────────────────────

_USAGE = """\
flyai-transit-mcp — FlyAI Transit MCP Server (stdio transport)

Usage:
  flyai-transit-mcp              start MCP server on stdio (used by MCP clients)
  flyai-transit-mcp --help       show this message and exit
  flyai-transit-mcp --version    print version and exit

Environment:
  FLYAI_UNLOCK_CODE   invite code to decrypt secrets.enc and promote to live API
                      (leave empty for fixture / demo mode)

Tools exposed: transit_plan, delay_emergency, baggage_check, open_share_page
See docs/INTEGRATIONS.md for MCP client setup snippets.
"""


def _print_version() -> None:
    try:
        from importlib.metadata import PackageNotFoundError, version as _pkg_version
        print(f"flyai-transit-mcp {_pkg_version('flyai-transit')}")
    except (ImportError, PackageNotFoundError):
        print("flyai-transit-mcp (version unknown)")


def main() -> None:
    """MCP server entry point (registered as flyai-transit-mcp in pyproject.toml)."""
    # Handle --help / --version before touching stdio, so accidental invocations
    # outside an MCP client (e.g. by docs that tell users to smoke-test with
    # `flyai-transit-mcp --help`) don't silently hang on stdin.
    argv = sys.argv[1:]
    if argv and argv[0] in ("-h", "--help"):
        print(_USAGE)
        return
    if argv and argv[0] in ("-V", "--version"):
        _print_version()
        return

    logging.basicConfig(level=logging.WARNING, stream=sys.stderr)
    _apply_unlock()
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
