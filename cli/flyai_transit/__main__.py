"""
flyai-transit CLI entry point.

Commands:
  flyai-transit plan    — Generate transit plan (Mode A)
  flyai-transit delay   — Generate delay emergency plan (Mode B)
  flyai-transit baggage — Standalone baggage check

See docs/CLI.md for full parameter reference.

Usage:
  pip install -e .
  # or
  pipx install flyai-transit

  AVIATIONSTACK_USE_FIXTURE=1 flyai-transit plan --in QR123 --out QR570 --via DOH
"""

import click

from cli.flyai_transit.commands import baggage_cmd, delay_cmd, plan_cmd


@click.group()
@click.version_option(version="0.1.0", prog_name="flyai-transit")
def cli() -> None:
    """flyai-transit — 国际中转智能转机助手

    Generate transit plans, delay emergency plans, and baggage re-check judgments
    for international layovers. All output is JSON on stdout.

    Set AVIATIONSTACK_USE_FIXTURE=1 (default) to use fixture data during development.
    """


cli.add_command(plan_cmd, name="plan")
cli.add_command(delay_cmd, name="delay")
cli.add_command(baggage_cmd, name="baggage")


def main() -> None:
    """CLI entry point (registered in pyproject.toml scripts)."""
    cli()


if __name__ == "__main__":
    main()
