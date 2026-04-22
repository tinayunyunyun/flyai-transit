"""
CLI command implementations for flyai-transit.

Each command calls the core modules directly (no HTTP round-trip needed for CLI),
outputs JSON to stdout, and writes errors / info to stderr.

Environment variables:
  AVIATIONSTACK_USE_FIXTURE=1   Use fixture data (default, no real API calls)
  AVIATIONSTACK_API_KEY         Real Aviationstack key — promotes to live mode
  FLYAI_UNLOCK_CODE             Alternative to --unlock; invite code for live data
  FLYAI_TRANSIT_API_URL         Backend URL (used only if --api mode is added later)
"""

import asyncio
import json
import os
import signal
import subprocess
import sys
import time
import webbrowser
from datetime import date as _date, datetime as _datetime
from pathlib import Path
from typing import Optional

import click
import httpx

from cli.flyai_transit.secrets import InvalidInviteCodeError, unlock_api_key


def _today() -> str:
    return _date.today().isoformat()


def _out(data: dict) -> None:
    """Write JSON to stdout."""
    click.echo(json.dumps(data, ensure_ascii=False, default=str))


def _err(msg: str) -> None:
    """Write error message to stderr."""
    click.echo(msg, err=True)


def _apply_unlock(unlock_code: Optional[str]) -> None:
    """Promote this process to live-API mode if ``unlock_code`` decrypts secrets.enc.

    - Success: mutate os.environ so downstream fetchers hit the real API.
    - Failure: print clear stderr message and LEAVE env untouched so we fall back to fixture.
    - None: do nothing (caller stays in whatever mode env dictates; usually fixture).
    """
    if not unlock_code:
        return
    try:
        api_key = unlock_api_key(unlock_code)
    except InvalidInviteCodeError as exc:
        _err(f"[flyai-transit] 解锁失败：{exc}")
        _err("[flyai-transit] 自动回退到演示模式（fixture），继续出方案。")
        return
    except FileNotFoundError:
        _err("[flyai-transit] 解锁失败：未找到 secrets.enc（开发态安装可能未打包该文件）。")
        _err("[flyai-transit] 自动回退到演示模式（fixture），继续出方案。")
        return
    os.environ["AVIATIONSTACK_API_KEY"] = api_key
    os.environ["AVIATIONSTACK_USE_FIXTURE"] = "0"
    _err("[flyai-transit] 已解锁实时数据模式（Aviationstack live API）。")


# ── plan command ──────────────────────────────────────────────────────────────

@click.command("plan")
@click.option("--in", "inbound", required=True, help="Inbound flight IATA code (e.g. QR123)")
@click.option("--out", "outbound", required=True, help="Outbound flight IATA code (e.g. QR570)")
@click.option("--via", "via_airport", required=True, help="Transit airport IATA code (e.g. DOH)")
@click.option("--date", "flight_date", default=None, help="Flight date YYYY-MM-DD (default: today)")
@click.option("--final-dest", "final_destination_iata", default="",
              help="Final destination airport IATA (e.g. LHR)")
@click.option("--nationality", default="CN", show_default=True,
              help="Nationality ISO code for visa check (default: 中国护照 CN)")
@click.option("--has-baggage/--no-baggage", "has_baggage", default=True, show_default=True,
              help="Whether carrying checked bags")
@click.option("--baggage-tag-dest", default=None, help="Final destination on baggage tag")
@click.option("--same-pnr/--separate-ticket", "same_pnr", default=True, show_default=True,
              help="Whether flights are on the same booking/PNR (default: same PNR)")
@click.option("--codeshare/--no-codeshare", default=False, show_default=True,
              help="Whether connection is codeshare")
@click.option("--unlock", "unlock_code", default=None, envvar="FLYAI_UNLOCK_CODE",
              help="邀请码 / invite code → unlock live Aviationstack data (env: FLYAI_UNLOCK_CODE)")
@click.option("--verbose", is_flag=True, default=False, help="Include debug info in output")
def plan_cmd(
    inbound: str,
    outbound: str,
    via_airport: str,
    flight_date: Optional[str],
    final_destination_iata: str,
    nationality: str,
    has_baggage: bool,
    baggage_tag_dest: Optional[str],
    same_pnr: bool,
    codeshare: bool,
    unlock_code: Optional[str],
    verbose: bool,
) -> None:
    """Generate a transit plan (Mode A).

    Outputs JSON to stdout. Errors go to stderr.

    Example:
        flyai-transit plan --in QR123 --out QR570 --via DOH --date 2026-04-15
        flyai-transit plan --in QR871 --out QR015 --via DOH --final-dest LHR --unlock FLYAI1
    """
    _apply_unlock(unlock_code)

    # Prompt for final-dest only in interactive terminals (skipped in scripts/tests)
    if not final_destination_iata and sys.stdin.isatty():
        final_destination_iata = click.prompt(
            "最终目的地 IATA (如 LHR, 回车可跳过)",
            default="",
            show_default=False,
        )

    from app.core.compose import compose_transit_plan
    from app.models import PlanRequest

    req = PlanRequest(
        inbound_flight=inbound.upper(),
        outbound_flight=outbound.upper(),
        transit_airport=via_airport.upper(),
        flight_date=flight_date or _today(),
        nationality=nationality,
        final_destination_iata=final_destination_iata.upper() if final_destination_iata else None,
        has_checked_baggage=has_baggage,
        baggage_tag_destination=baggage_tag_dest,
        separate_ticket=not same_pnr,
        is_codeshare=codeshare,
    )

    try:
        plan = asyncio.run(compose_transit_plan(req))
    except Exception as exc:
        _err(f"ERROR: {exc}")
        sys.exit(1)

    # Build compact CLI output (key fields + share_url)
    output: dict = {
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
                "source_type": s.source_type.value,
            }
            for s in plan.steps
        ],
        "cards": [c.card_type for c in plan.cards if c.visible],
        "concourse_mapping": (
            plan.concourse_mapping.model_dump() if plan.concourse_mapping else None
        ),
        "request_meta": plan.request_meta,
    }

    if verbose:
        output["_debug"] = {
            "inbound_flight": plan.inbound_flight.model_dump(mode="json"),
            "outbound_flight": plan.outbound_flight.model_dump(mode="json"),
            "transit_airport": plan.transit_airport.model_dump(mode="json"),
            "concourse_mapping": plan.concourse_mapping.model_dump() if plan.concourse_mapping else None,
            "queues": [q.model_dump(mode="json") for q in plan.queues],
        }

    _out(output)


# ── delay command ─────────────────────────────────────────────────────────────

@click.command("delay")
@click.option("--in", "inbound", required=True, help="Inbound flight IATA code")
@click.option("--out", "outbound", required=True, help="Outbound flight IATA code")
@click.option("--via", "via_airport", required=True, help="Transit airport IATA code")
@click.option("--delay", "delay_minutes", required=True, type=int,
              help="Current delay in minutes")
@click.option("--date", "flight_date", default=None, help="Flight date YYYY-MM-DD")
@click.option("--nationality", default=None, help="Nationality ISO code")
@click.option("--unlock", "unlock_code", default=None, envvar="FLYAI_UNLOCK_CODE",
              help="邀请码 / invite code → unlock live Aviationstack data")
def delay_cmd(
    inbound: str,
    outbound: str,
    via_airport: str,
    delay_minutes: int,
    flight_date: Optional[str],
    nationality: Optional[str],
    unlock_code: Optional[str],
) -> None:
    """Generate a delay emergency plan (Mode B).

    Outputs JSON to stdout. Errors go to stderr.

    Example:
        flyai-transit delay --in QR123 --out QR570 --via DOH --delay 45
    """
    _apply_unlock(unlock_code)

    from app.core.compose import compose_delay_plan
    from app.models import DelayRequest

    req = DelayRequest(
        inbound_flight=inbound.upper(),
        outbound_flight=outbound.upper(),
        transit_airport=via_airport.upper(),
        delay_minutes=delay_minutes,
        flight_date=flight_date or _today(),
        nationality=nationality,
    )

    try:
        plan = asyncio.run(compose_delay_plan(req))
    except Exception as exc:
        _err(f"ERROR: {exc}")
        sys.exit(1)

    output: dict = {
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
                "source_type": s.source_type.value,
            }
            for s in (plan.rush_steps or [])
        ],
        "alternative_flights": [
            {
                "flight_iata": f.flight_iata,
                "airline_name": f.airline_name,
                "scheduled_departure": f.scheduled_departure.isoformat() if f.scheduled_departure else None,
                "same_airline": f.same_airline,
                "rebooking_note": f.rebooking_note,
                "source_type": f.source_type.value,
            }
            for f in (plan.alternative_flights or [])
        ],
        "live_position": (
            {
                "latitude": plan.live_position.latitude,
                "longitude": plan.live_position.longitude,
                "altitude": plan.live_position.altitude,
                "speed_horizontal": plan.live_position.speed_horizontal,
            }
            if plan.live_position else None
        ),
    }

    _out(output)


# ── baggage command ───────────────────────────────────────────────────────────

@click.command("baggage")
@click.option("--in", "inbound", required=True, help="Inbound flight IATA code")
@click.option("--out", "outbound", required=True, help="Outbound flight IATA code")
@click.option("--via", "via_airport", required=True, help="Transit airport IATA code")
@click.option("--tag-dest", default=None, help="Final destination on baggage tag (IATA)")
@click.option("--separate-ticket/--same-ticket", default=False,
              help="Whether on separate bookings")
@click.option("--codeshare/--no-codeshare", default=False, help="Whether codeshare")
@click.option("--unlock", "unlock_code", default=None, envvar="FLYAI_UNLOCK_CODE",
              help="邀请码 / invite code → unlock live Aviationstack data")
def baggage_cmd(
    inbound: str,
    outbound: str,
    via_airport: str,
    tag_dest: Optional[str],
    separate_ticket: bool,
    codeshare: bool,
    unlock_code: Optional[str],
) -> None:
    """Standalone baggage re-check judgment.

    Outputs JSON to stdout. Errors go to stderr.

    Example:
        flyai-transit baggage --in QR123 --out LH456 --via DOH --tag-dest LHR
    """
    _apply_unlock(unlock_code)

    from app.core.baggage import judge_baggage

    inbound_airline = inbound[:2].upper() if len(inbound) >= 2 else "??"
    outbound_airline = outbound[:2].upper() if len(outbound) >= 2 else "??"

    try:
        decision = judge_baggage(
            transit_airport_iata=via_airport.upper(),
            inbound_airline=inbound_airline,
            outbound_airline=outbound_airline,
            baggage_tag_destination=tag_dest,
            separate_ticket=separate_ticket,
            is_codeshare=codeshare,
        )
    except Exception as exc:
        _err(f"ERROR: {exc}")
        sys.exit(1)

    output = {
        "verdict": decision.verdict.value,
        "reason": decision.reason,
        "judgment_level": decision.judgment_level,
        "how_to_confirm": decision.how_to_confirm,
        "source_type": decision.source_type.value,
        "source_url": decision.source_url,
        "fetched_at": decision.fetched_at.isoformat() if decision.fetched_at else None,
    }

    _out(output)


# ── preview command ───────────────────────────────────────────────────────────

def _find_web_share() -> Path:
    """Locate the web/share directory.

    Resolution order:
      1. FLYAI_TRANSIT_WEB_SHARE env var (explicit override, e.g. for CI or custom installs).
      2. cwd/web/share  — works when the user runs from the repo root.
      3. Source-tree path relative to this file — works for editable / dev installs.

    None of the above paths is guaranteed to exist in a pipx wheel install.
    If none is found, _err() a clear message and sys.exit(1).
    """
    # 1. Explicit env override
    env_path = os.getenv("FLYAI_TRANSIT_WEB_SHARE")
    if env_path:
        return Path(env_path)
    # 2. cwd-relative (repo root usage)
    cwd_candidate = Path.cwd() / "web" / "share"
    if (cwd_candidate / "package.json").exists():
        return cwd_candidate
    # 3. Source-tree fallback (editable install)
    src_candidate = Path(__file__).resolve().parent.parent.parent / "web" / "share"
    if (src_candidate / "package.json").exists():
        return src_candidate
    # None found — give a clear error
    _err(
        "ERROR: web/share 前端目录未找到。\n"
        "  • 如从仓库运行：cd 到仓库根目录后再执行 flyai-transit preview。\n"
        "  • 如从 pipx 安装：暂不支持 preview 子命令（需要 Next.js 源码）。\n"
        "  • 手动指定路径：export FLYAI_TRANSIT_WEB_SHARE=/path/to/web/share"
    )
    sys.exit(1)


def _wait_for_port(url: str, timeout: float = 30.0, interval: float = 0.5) -> bool:
    """Poll ``url`` until it returns any response, or timeout expires."""
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        try:
            httpx.get(url, timeout=1.0)
            return True
        except Exception:
            time.sleep(interval)
    return False


@click.command("preview")
@click.option("--plan-id", "plan_id", default="sha-lhr-via-doh-demo", show_default=True,
              help="Plan ID to open in the share page (MOCK_IDS-registered or backend-known)")
@click.option("--api-port", default=8000, show_default=True, type=int, help="uvicorn port")
@click.option("--web-port", default=3847, show_default=True, type=int, help="next dev port")
@click.option("--no-browser", is_flag=True, default=False, help="skip opening browser")
def preview_cmd(plan_id: str, api_port: int, web_port: int, no_browser: bool) -> None:
    """Spin up FastAPI + Next.js dev server and open the share page in your browser.

    Ctrl+C shuts both processes down cleanly.

    Example:
        flyai-transit preview --plan-id sha-lhr-via-doh-demo
    """
    web_share = _find_web_share()  # exits with clear error if not found
    root = web_share.parent.parent
    if not (web_share / "node_modules").exists():
        _err("[flyai-transit] web/share/node_modules 不存在，先跑 `cd web/share && npm install`。")
        sys.exit(1)

    # Set up per-run log files in ~/.cache/flyai-transit/
    log_dir = Path.home() / ".cache" / "flyai-transit"
    log_dir.mkdir(parents=True, exist_ok=True)
    ts = _datetime.now().strftime("%Y%m%d-%H%M%S")
    api_log = log_dir / f"preview-api-{ts}.log"
    web_log = log_dir / f"preview-web-{ts}.log"

    # Which python runs uvicorn? Prefer the venv one if we're already inside it.
    python_exe = sys.executable

    api_cmd = [
        python_exe, "-m", "uvicorn",
        "app.api:app",
        "--host", "127.0.0.1",
        "--port", str(api_port),
        "--log-level", "warning",
    ]
    web_cmd = ["npx", "next", "dev", "-p", str(web_port)]

    _err(f"[flyai-transit] 启动 FastAPI on :{api_port} (log → {api_log}) ...")
    api_proc = subprocess.Popen(
        api_cmd, cwd=root,
        stdout=open(api_log, "w"), stderr=subprocess.STDOUT,  # noqa: SIM115
    )
    _err(f"[flyai-transit] 启动 Next.js dev on :{web_port} (log → {web_log}) ...")
    web_proc = subprocess.Popen(
        web_cmd, cwd=web_share,
        stdout=open(web_log, "w"), stderr=subprocess.STDOUT,  # noqa: SIM115
    )

    def _shutdown(*_args: object) -> None:
        _err("\n[flyai-transit] 收到中断信号，正在关闭两个进程 ...")
        for proc, name in [(web_proc, "next"), (api_proc, "uvicorn")]:
            if proc.poll() is None:
                try:
                    proc.terminate()
                    proc.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    _err(f"[flyai-transit] {name} 未响应 terminate，发送 kill")
                    proc.kill()
        _err("[flyai-transit] 已退出。")
        sys.exit(0)

    signal.signal(signal.SIGINT, _shutdown)
    signal.signal(signal.SIGTERM, _shutdown)

    try:
        # Wait until backend answers /openapi.json (proof it's up)
        if not _wait_for_port(f"http://127.0.0.1:{api_port}/openapi.json", timeout=15):
            _err(f"[flyai-transit] FastAPI 启动超时（15s），请查日志：{api_log}")
            _shutdown()
        # Wait until frontend answers any request
        if not _wait_for_port(f"http://127.0.0.1:{web_port}/", timeout=45):
            _err(f"[flyai-transit] Next.js 启动超时（45s，首次编译较慢属正常），请查日志：{web_log}")
            _shutdown()

        url = f"http://127.0.0.1:{web_port}/plan/{plan_id}"
        _err(f"[flyai-transit] 就绪 → {url}")
        if not no_browser:
            webbrowser.open(url)

        # Idle until one of the subprocesses exits or user hits Ctrl+C.
        while api_proc.poll() is None and web_proc.poll() is None:
            time.sleep(1)
        _err("[flyai-transit] 有子进程已退出，一并关闭。")
    finally:
        _shutdown()
