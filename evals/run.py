#!/usr/bin/env python3
"""
flyai-transit eval runner.

Usage:
    AVIATIONSTACK_USE_FIXTURE=1 python3 evals/run.py
    AVIATIONSTACK_USE_FIXTURE=1 python3 evals/run.py --scenario doh_basic

Runs each scenario in evals/scenarios/*.json:
  1. Calls flyai-transit CLI via subprocess
  2. Parses stdout JSON
  3. Checks each assertion
  4. Prints PASS / FAIL + summary

Exit code 0 = all PASS, 1 = any FAIL.
"""

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any, Optional

SCENARIOS_DIR = Path(__file__).parent / "scenarios"
CLI_CMD = [sys.executable, "-m", "cli.flyai_transit"]
_GREEN = "\033[32m"
_RED = "\033[31m"
_YELLOW = "\033[33m"
_RESET = "\033[0m"


# ── assertion evaluators ──────────────────────────────────────────────────────

def _get_path(data: dict, path: str) -> tuple[bool, Any]:
    """Resolve dot-separated path in nested dict. Returns (found, value)."""
    parts = path.split(".")
    current: Any = data
    for part in parts:
        if not isinstance(current, dict) or part not in current:
            return False, None
        current = current[part]
    return True, current


def _check_assertion(data: dict, assertion: dict) -> tuple[bool, str]:
    """Evaluate one assertion against the JSON output.

    Returns (passed, message).
    """
    path: str = assertion["path"]
    op: str = assertion["op"]
    expected = assertion.get("value")
    desc = assertion.get("description", "")

    found, value = _get_path(data, path)

    if op == "exists":
        ok = found and value is not None
        return ok, f"[{path}] exists={ok} (got {value!r})"

    if op == "key_exists":
        ok = found  # key must exist even if value is None/null
        return ok, f"[{path}] key_exists={ok}"

    if op == "equals":
        ok = found and value == expected
        return ok, f"[{path}] {value!r} == {expected!r} → {ok}"

    if op == "contains":
        ok = found and isinstance(value, str) and expected in value
        return ok, f"[{path}] {value!r} contains {expected!r} → {ok}"

    if op == "not_contains":
        ok = not found or not isinstance(value, str) or expected not in value
        return ok, f"[{path}] not contains {expected!r} → {ok}"

    if op == "in":
        ok = found and value in expected
        return ok, f"[{path}] {value!r} in {expected!r} → {ok}"

    if op == "non_empty_list":
        ok = found and isinstance(value, list) and len(value) > 0
        return ok, f"[{path}] non_empty_list={ok} (len={len(value) if isinstance(value, list) else 'N/A'})"

    if op == "non_empty_str":
        ok = found and isinstance(value, str) and len(value.strip()) > 0
        return ok, f"[{path}] non_empty_str={ok}"

    if op == "is_list_or_null":
        ok = not found or value is None or isinstance(value, list)
        return ok, f"[{path}] is_list_or_null={ok} (type={type(value).__name__})"

    if op == "gt":
        ok = found and value is not None and value > expected
        return ok, f"[{path}] {value!r} > {expected!r} → {ok}"

    if op == "lt_field":
        compare_to = assertion.get("compare_to", "")
        _, other = _get_path(data, compare_to)
        ok = found and other is not None and value is not None and value < other
        return ok, f"[{path}] {value!r} < [{compare_to}]={other!r} → {ok}"

    return False, f"Unknown op: {op!r}"


# ── scenario runner ───────────────────────────────────────────────────────────

def run_scenario(scenario_path: Path, env: dict) -> dict:
    """Run one scenario file. Returns result dict."""
    with open(scenario_path, encoding="utf-8") as f:
        scenario = json.load(f)

    name = scenario.get("_meta", {}).get("name", scenario_path.stem)
    command = scenario["command"]
    assertions = scenario["assertions"]

    full_cmd = CLI_CMD + command
    print(f"\n{'─'*60}")
    print(f"  Scenario: {name}")
    print(f"  Command:  flyai-transit {' '.join(command)}")
    print(f"{'─'*60}")

    # Run CLI
    result = subprocess.run(
        full_cmd,
        capture_output=True,
        text=True,
        env=env,
        cwd=str(Path(__file__).parent.parent),
    )

    if result.returncode != 0:
        print(f"{_RED}  ✗ CLI exited with code {result.returncode}{_RESET}")
        if result.stderr:
            print(f"  stderr: {result.stderr[:500]}")
        return {"name": name, "passed": 0, "failed": 1, "errors": [f"CLI exit {result.returncode}: {result.stderr[:200]}"]}

    # Parse JSON
    stdout = result.stdout.strip()
    try:
        data = json.loads(stdout)
    except json.JSONDecodeError as exc:
        print(f"{_RED}  ✗ Invalid JSON output: {exc}{_RESET}")
        print(f"  stdout[:200]: {stdout[:200]}")
        return {"name": name, "passed": 0, "failed": 1, "errors": [f"JSON parse error: {exc}"]}

    # Evaluate assertions
    passed = 0
    failed = 0
    errors = []

    for a in assertions:
        ok, msg = _check_assertion(data, a)
        status_char = f"{_GREEN}✓{_RESET}" if ok else f"{_RED}✗{_RESET}"
        print(f"  {status_char}  [{a['id']}] {a['description']}")
        if not ok:
            print(f"       detail: {msg}")
            failed += 1
            errors.append(f"{a['id']}: {msg}")
        else:
            passed += 1

    return {"name": name, "passed": passed, "failed": failed, "errors": errors}


# ── main ──────────────────────────────────────────────────────────────────────

def main() -> int:
    parser = argparse.ArgumentParser(description="flyai-transit eval runner")
    parser.add_argument("--scenario", help="Run only this scenario (stem name, e.g. doh_basic)")
    args = parser.parse_args()

    # Build env: inherit + force fixture mode
    env = os.environ.copy()
    env.setdefault("AVIATIONSTACK_USE_FIXTURE", "1")

    # Discover scenario files
    if args.scenario:
        scenario_files = [SCENARIOS_DIR / f"{args.scenario}.json"]
        if not scenario_files[0].exists():
            print(f"{_RED}Scenario not found: {scenario_files[0]}{_RESET}")
            return 1
    else:
        scenario_files = sorted(SCENARIOS_DIR.glob("*.json"))

    if not scenario_files:
        print(f"{_YELLOW}No scenario files found in {SCENARIOS_DIR}{_RESET}")
        return 0

    print(f"\n{_YELLOW}flyai-transit eval runner — {len(scenario_files)} scenario(s){_RESET}")

    total_passed = 0
    total_failed = 0
    scenario_results = []

    for path in scenario_files:
        r = run_scenario(path, env)
        total_passed += r["passed"]
        total_failed += r["failed"]
        scenario_results.append(r)

    # Summary
    print(f"\n{'═'*60}")
    print(f"  SUMMARY")
    print(f"{'═'*60}")
    for r in scenario_results:
        icon = f"{_GREEN}PASS{_RESET}" if r["failed"] == 0 else f"{_RED}FAIL{_RESET}"
        print(f"  {icon}  {r['name']}  ({r['passed']} passed, {r['failed']} failed)")

    print(f"\n  Total assertions: {total_passed + total_failed}")
    print(f"  Passed: {_GREEN}{total_passed}{_RESET}")
    print(f"  Failed: {_RED}{total_failed}{_RESET}")

    if total_failed == 0:
        print(f"\n{_GREEN}  ✓ All scenarios PASSED{_RESET}\n")
        return 0
    else:
        print(f"\n{_RED}  ✗ {total_failed} assertion(s) FAILED{_RESET}\n")
        return 1


if __name__ == "__main__":
    sys.exit(main())
