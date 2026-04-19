"""
flyai-transit integrations — generate and optionally write IDE/client MCP configs.

Supported targets
-----------------
  claude-desktop  ~/Library/Application Support/Claude/claude_desktop_config.json
  claude-code     .claude/settings.json or `claude mcp add` command
  cursor          ~/.cursor/mcp.json
  windsurf        ~/.codeium/windsurf/mcp_config.json
  cline           <VSCode globalStorage>/saoudrizwan.claude-dev/settings/cline_mcp_settings.json
  continue        ~/.continue/config.json
  zed             ~/.config/zed/settings.json
  codex           ~/.codex/config.toml
  gemini          ~/.gemini/settings.json
  aider           .aider.conf.yml  (current directory, requires community MCP plugin)
  roo-code        <VSCode globalStorage>/rooveterinaryinc.roo-cline/settings/mcp_settings.json
  raycast         Manual setup via MCP Bridge extension

Usage
-----
  flyai-transit integrations --target claude-desktop
  flyai-transit integrations --target cursor --write
  flyai-transit integrations --target all
"""

from __future__ import annotations

import json
import os
import shutil
import sys
import textwrap
from datetime import datetime
from pathlib import Path
from typing import Optional

import click

# ── Helpers ───────────────────────────────────────────────────────────────────

def _vscode_globalstorage_dir() -> Path:
    """Return platform-appropriate VSCode globalStorage root."""
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support" / "Code" / "User" / "globalStorage"
    if sys.platform == "win32":
        appdata = os.environ.get("APPDATA", "")
        return Path(appdata) / "Code" / "User" / "globalStorage"
    return Path.home() / ".config" / "Code" / "User" / "globalStorage"


def _cline_settings_path() -> Path:
    """Cline stores MCP config in its extension's globalStorage."""
    return (
        _vscode_globalstorage_dir()
        / "saoudrizwan.claude-dev" / "settings" / "cline_mcp_settings.json"
    )


def _roocode_settings_path() -> Path:
    """Roo Code stores MCP config in its extension's globalStorage."""
    return (
        _vscode_globalstorage_dir()
        / "rooveterinaryinc.roo-cline" / "settings" / "mcp_settings.json"
    )


_MCP_ENTRY: dict = {
    "command": "flyai-transit-mcp",
    "env": {"FLYAI_UNLOCK_CODE": ""},
}

# ── Target registry ───────────────────────────────────────────────────────────

TARGETS: dict[str, dict] = {
    "claude-desktop": {
        "path": Path.home() / "Library" / "Application Support" / "Claude" / "claude_desktop_config.json",
        "description": "Claude Desktop (macOS)",
        "format": "json_mcp_servers",
        "tier": 1,
    },
    "claude-code": {
        "path": None,
        "description": "Claude Code (CLI / IDE extension)",
        "format": "claude_code",
        "tier": 1,
    },
    "cursor": {
        "path": Path.home() / ".cursor" / "mcp.json",
        "description": "Cursor (global ~/.cursor/mcp.json)",
        "format": "json_mcp_servers",
        "tier": 1,
    },
    "windsurf": {
        "path": Path.home() / ".codeium" / "windsurf" / "mcp_config.json",
        "description": "Windsurf",
        "format": "json_mcp_servers",
        "tier": 1,
    },
    "cline": {
        "path": _cline_settings_path(),
        "description": "Cline (VSCode extension)",
        "format": "json_mcp_servers",
        "tier": 1,
    },
    "continue": {
        "path": Path.home() / ".continue" / "config.json",
        "description": "Continue.dev",
        "format": "json_continue",
        "tier": 1,
    },
    "zed": {
        "path": Path.home() / ".config" / "zed" / "settings.json",
        "description": "Zed editor",
        "format": "json_zed",
        "tier": 1,
    },
    "codex": {
        "path": Path.home() / ".codex" / "config.toml",
        "description": "Codex CLI (OpenAI)",
        "format": "toml_codex",
        "tier": 1,
    },
    "gemini": {
        "path": Path.home() / ".gemini" / "settings.json",
        "description": "Gemini CLI (Google)",
        "format": "json_mcp_servers",
        "tier": 1,
    },
    "aider": {
        "path": Path(".aider.conf.yml"),
        "description": "Aider (current directory)",
        "format": "yaml_aider",
        "tier": 1,
    },
    "roo-code": {
        "path": _roocode_settings_path(),
        "description": "Roo Code (VSCode extension, Cline fork)",
        "format": "json_mcp_servers",
        "tier": 1,
    },
    "raycast": {
        "path": None,
        "description": "Raycast AI (macOS) — manual setup",
        "format": "raycast",
        "tier": 1,
    },
}

# ── Snippet generators ────────────────────────────────────────────────────────

def _generate_snippet(target: str) -> str:
    """Return the ready-to-paste config snippet for a given target."""
    info = TARGETS[target]
    fmt = info["format"]

    if fmt == "json_mcp_servers":
        return json.dumps({"mcpServers": {"flyai-transit": _MCP_ENTRY}}, indent=2, ensure_ascii=False)

    if fmt == "claude_code":
        return textwrap.dedent("""\
            # Register via the Claude Code CLI:
            #   claude mcp add flyai-transit flyai-transit-mcp
            #
            # Or add to .claude/settings.json manually:
            {
              "mcpServers": {
                "flyai-transit": {
                  "command": "flyai-transit-mcp",
                  "env": { "FLYAI_UNLOCK_CODE": "" }
                }
              }
            }""")

    if fmt == "json_continue":
        return json.dumps(
            {"mcpServers": [{"name": "flyai-transit", "command": "flyai-transit-mcp",
                             "env": {"FLYAI_UNLOCK_CODE": ""}}]},
            indent=2, ensure_ascii=False,
        )

    if fmt == "json_zed":
        # Zed expects `command` as a string at the server level, with `args`
        # and `env` as siblings — NOT nested under command.path.
        return json.dumps(
            {"context_servers": {"flyai-transit": {
                "command": "flyai-transit-mcp",
                "args": [],
                "env": {"FLYAI_UNLOCK_CODE": ""},
            }}},
            indent=2, ensure_ascii=False,
        )

    if fmt == "toml_codex":
        return textwrap.dedent("""\
            [mcp_servers.flyai-transit]
            command = "flyai-transit-mcp"

            [mcp_servers.flyai-transit.env]
            FLYAI_UNLOCK_CODE = ""  # your invite code, or leave blank for demo mode""")

    if fmt == "yaml_aider":
        return textwrap.dedent("""\
            # .aider.conf.yml — add to your project root
            mcp-servers:
              flyai-transit:
                command: flyai-transit-mcp
                env:
                  FLYAI_UNLOCK_CODE: ""  # your invite code""")

    if fmt == "raycast":
        return textwrap.dedent("""\
            # Raycast AI — MCP Bridge extension
            # 1. Install "MCP Bridge" from Raycast Store
            # 2. In Raycast Preferences → Extensions → MCP Bridge, add:
            #      Name:    flyai-transit
            #      Command: flyai-transit-mcp
            #      Env:     FLYAI_UNLOCK_CODE=<your invite code>""")

    return f"# No snippet available for format: {fmt}"


# ── Write helpers ─────────────────────────────────────────────────────────────

def _backup(path: Path) -> Path:
    """Create a timestamped backup of path and return the backup path."""
    ts = datetime.now().strftime("%Y%m%dT%H%M%S")
    backup = path.with_suffix(f".bak.{ts}")
    shutil.copy2(path, backup)
    return backup


def _write_json(path: Path, data: dict) -> None:
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def _load_json(path: Path) -> dict:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {}


def _write_target(target: str) -> None:
    """Write (or merge) the config for target into its config file."""
    info = TARGETS[target]
    fmt = info["format"]
    path: Optional[Path] = info["path"]

    if target in ("claude-code", "raycast") or path is None:
        click.echo(_generate_snippet(target))
        if target == "claude-code":
            click.echo("\nTip: run `claude mcp add flyai-transit flyai-transit-mcp` for the fastest setup.", err=True)
        return

    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        backup = _backup(path)
        click.echo(f"  Backed up existing config: {backup}", err=True)

    if fmt == "json_mcp_servers":
        existing = _load_json(path)
        servers = dict(existing.get("mcpServers", {}))
        servers["flyai-transit"] = _MCP_ENTRY
        _write_json(path, {**existing, "mcpServers": servers})

    elif fmt == "json_vscode_cline":
        existing = _load_json(path)
        servers = dict(existing.get("cline.mcpServers", {}))
        servers["flyai-transit"] = _MCP_ENTRY
        _write_json(path, {**existing, "cline.mcpServers": servers})

    elif fmt == "json_vscode_roo":
        existing = _load_json(path)
        servers = dict(existing.get("roo-cline.mcpServers", {}))
        servers["flyai-transit"] = _MCP_ENTRY
        _write_json(path, {**existing, "roo-cline.mcpServers": servers})

    elif fmt == "json_continue":
        existing = _load_json(path)
        mcp_list = [s for s in existing.get("mcpServers", []) if s.get("name") != "flyai-transit"]
        mcp_list.append({"name": "flyai-transit", "command": "flyai-transit-mcp",
                         "env": {"FLYAI_UNLOCK_CODE": ""}})
        _write_json(path, {**existing, "mcpServers": mcp_list})

    elif fmt == "json_zed":
        existing = _load_json(path)
        ctx = dict(existing.get("context_servers", {}))
        ctx["flyai-transit"] = {
            "command": {"path": "flyai-transit-mcp", "args": [], "env": {"FLYAI_UNLOCK_CODE": ""}}
        }
        _write_json(path, {**existing, "context_servers": ctx})

    elif fmt == "toml_codex":
        snippet = _generate_snippet(target)
        if path.exists():
            content = path.read_text(encoding="utf-8")
            if "[mcp_servers.flyai-transit]" in content:
                click.echo(f"  [codex] flyai-transit already present in {path} — skipped.", err=True)
                return
            content += "\n" + snippet + "\n"
        else:
            content = snippet + "\n"
        path.write_text(content, encoding="utf-8")

    elif fmt == "yaml_aider":
        snippet = _generate_snippet(target)
        if path.exists():
            content = path.read_text(encoding="utf-8")
            if "flyai-transit" in content:
                click.echo(f"  [aider] flyai-transit already present in {path} — skipped.", err=True)
                return
            content += "\n" + snippet + "\n"
        else:
            content = snippet + "\n"
        path.write_text(content, encoding="utf-8")

    else:
        click.echo(_generate_snippet(target))
        return

    click.echo(f"  Written: {path}", err=True)


# ── Click command ─────────────────────────────────────────────────────────────

_ALL_TARGETS = sorted(TARGETS.keys())
_TARGET_CHOICES = click.Choice(_ALL_TARGETS + ["all"], case_sensitive=False)


@click.command("integrations")
@click.option(
    "--target", "-t",
    type=_TARGET_CHOICES,
    required=True,
    help="IDE / client to configure. Use 'all' to print/write all targets.",
)
@click.option(
    "--write", "-w",
    is_flag=True,
    default=False,
    help="Write directly to the config file (backs up first). Without this flag, just prints.",
)
def integrations_cmd(target: str, write: bool) -> None:
    """Generate or write MCP config snippets for AI IDEs and CLI clients.

    Without --write: prints the ready-to-paste config snippet to stdout.
    With --write:    backs up the existing file and merges in the new entry.

    \b
    Examples:
        flyai-transit integrations --target claude-desktop
        flyai-transit integrations --target cursor --write
        flyai-transit integrations --target all
    """
    targets = _ALL_TARGETS if target.lower() == "all" else [target.lower()]

    for t in targets:
        info = TARGETS[t]
        click.echo(f"\n── {info['description']} (Tier {info['tier']}) ──")
        if write:
            _write_target(t)
        else:
            click.echo(_generate_snippet(t))
            if info["path"]:
                click.echo(f"\n  # Target file: {info['path']}")
