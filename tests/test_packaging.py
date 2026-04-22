"""Regression guard for F1 (hatchling packaging).

Hatchling's default package discovery doesn't find `app/` or `cli/flyai_transit/` —
without explicit `[tool.hatch.build.targets.wheel] packages` + `force-include`, a
`pipx install` of this project would leave every business command with
`ModuleNotFoundError: No module named 'app'` and the encrypted API-key blob
(`cli/flyai_transit/secrets.enc`) missing.

These tests only exercise what *must* be reachable after install. They do not
assert wheel internals — instead they lean on `importlib.resources` and
`importlib.metadata`, which read whatever the active installation actually
exposes (editable or pipx/wheel). If any of these break, the most likely
cause is a regression in the `pyproject.toml` hatchling configuration.
"""

from __future__ import annotations

import importlib
import importlib.metadata
import importlib.resources
import json


def test_app_core_compose_importable() -> None:
    """`app.core.compose` must import — it's the business entry point used by
    both the CLI and the MCP server."""
    mod = importlib.import_module("app.core.compose")
    assert hasattr(mod, "compose_transit_plan")


def test_app_knowledge_airport_registry_readable() -> None:
    """`app/knowledge/airport_registry.json` must ship with the wheel and be
    readable via `importlib.resources`."""
    resource = importlib.resources.files("app.knowledge").joinpath("airport_registry.json")
    assert resource.is_file()
    data = json.loads(resource.read_text(encoding="utf-8"))
    assert "DOH" in data
    assert "HKG" in data


def test_app_knowledge_visa_whitelist_readable() -> None:
    """F2 depends on `app/knowledge/visa_whitelist.json` being packaged —
    if this file doesn't ship, `check_visa()` silently loses all its rules."""
    resource = importlib.resources.files("app.knowledge").joinpath("visa_whitelist.json")
    assert resource.is_file()
    data = json.loads(resource.read_text(encoding="utf-8"))
    assert "entries" in data
    assert "DOH" in data["entries"]


def test_cli_flyai_transit_importable() -> None:
    """CLI package must be importable — that's how the `flyai-transit` and
    `flyai-transit-mcp` console scripts find their entry points."""
    for name in ("cli.flyai_transit.__main__", "cli.flyai_transit.commands", "cli.flyai_transit.mcp_server"):
        importlib.import_module(name)


def test_cli_secrets_enc_readable() -> None:
    """Encrypted API-key blob must ship with the wheel — otherwise
    `--unlock FLYAI1` will fail with FileNotFoundError on pipx installs."""
    resource = importlib.resources.files("cli.flyai_transit").joinpath("secrets.enc")
    assert resource.is_file()
    # Minimum length sanity check (real blob is ~200-500 bytes; a zero-byte
    # file would mean force-include dropped it).
    assert resource.read_bytes(), "secrets.enc exists but is empty"


def test_project_metadata_present() -> None:
    """`importlib.metadata` must see our distribution — confirms the
    distribution-name / script registration actually works post-install."""
    dist = importlib.metadata.distribution("flyai-transit")
    assert dist.metadata["Name"].lower() == "flyai-transit"
    scripts = {ep.name for ep in dist.entry_points if ep.group == "console_scripts"}
    assert {"flyai-transit", "flyai-transit-mcp"}.issubset(scripts)
