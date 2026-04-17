"""
flyai-transit CLI entry point.

Commands:
  flyai-transit plan     — Generate transit plan (Mode A)
  flyai-transit delay    — Generate delay emergency plan (Mode B)
  flyai-transit baggage  — Standalone baggage check
  flyai-transit preview  — Launch FastAPI + Next.js and open the share page

See docs/CLI.md for full parameter reference.

Usage:
  pip install -e .
  # or
  pipx install flyai-transit

  # Zero-config demo mode (fixture data):
  flyai-transit plan --in QR871 --out QR015 --via DOH

  # Unlock live data via invite code:
  flyai-transit plan --in QR871 --out QR015 --via DOH --unlock FLYAI1
"""

import click

from cli.flyai_transit.commands import baggage_cmd, delay_cmd, plan_cmd, preview_cmd


@click.group()
@click.version_option(version="0.2.0a0", prog_name="flyai-transit")
def cli() -> None:
    """flyai-transit — 国际中转智能转机助手

    Generate transit plans, delay emergency plans, and baggage re-check judgments
    for international layovers. All output is JSON on stdout.

    Default mode: fixture (zero-config demo). Pass --unlock <invite-code> to
    promote to live Aviationstack data.
    """


cli.add_command(plan_cmd, name="plan")
cli.add_command(delay_cmd, name="delay")
cli.add_command(baggage_cmd, name="baggage")
cli.add_command(preview_cmd, name="preview")


def main() -> None:
    """CLI entry point (registered in pyproject.toml scripts)."""
    cli()


if __name__ == "__main__":
    main()
