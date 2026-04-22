"""
S4 · Exception narrowness regression guard.

Asserts that every bare `except Exception:` in app/core/compose.py is paired
with a logger.warning call — i.e., no silent swallows remain.
"""

import ast
import re
from pathlib import Path

COMPOSE_PATH = Path(__file__).parent.parent / "app" / "core" / "compose.py"


def _parse_except_exception_blocks(src: str) -> list[tuple[int, str]]:
    """Return (lineno, block_text) for every `except Exception` handler in src."""
    tree = ast.parse(src)
    results = []
    lines = src.splitlines()
    for node in ast.walk(tree):
        if not isinstance(node, ast.ExceptHandler):
            continue
        # Match `except Exception` or `except Exception as exc`
        if node.type is None:
            continue
        exc_type = node.type
        if isinstance(exc_type, ast.Name) and exc_type.id == "Exception":
            pass
        elif isinstance(exc_type, ast.Tuple):
            # Tuple of exceptions — check if any is bare Exception alone (not tuple)
            continue
        else:
            continue
        # Collect the handler body lines
        start = node.body[0].lineno - 1
        end = (node.body[-1].end_lineno or node.body[-1].lineno)
        block = "\n".join(lines[start:end])
        results.append((node.lineno, block))
    return results


class TestExceptionNarrowness:
    def test_all_except_exception_have_logger_warning(self):
        """Every `except Exception` in compose.py must call logger.warning."""
        src = COMPOSE_PATH.read_text(encoding="utf-8")
        blocks = _parse_except_exception_blocks(src)
        missing = []
        for lineno, block in blocks:
            if "logger.warning" not in block:
                missing.append((lineno, block[:120]))
        assert not missing, (
            "compose.py has bare `except Exception` without logger.warning:\n"
            + "\n".join(f"  line {n}: {b!r}" for n, b in missing)
        )

    def test_no_new_bare_except_exception_without_log(self):
        """Grep-based check: no `except Exception` line in compose.py is followed
        immediately by a non-logging statement (i.e., the next non-blank line
        must contain 'logger.')."""
        src = COMPOSE_PATH.read_text(encoding="utf-8")
        lines = src.splitlines()
        violations = []
        for i, line in enumerate(lines):
            if re.search(r"except\s+Exception", line):
                # Find the body of the handler — look ahead for the first real statement
                for j in range(i + 1, min(i + 5, len(lines))):
                    stripped = lines[j].strip()
                    if stripped and not stripped.startswith("#"):
                        if "logger." not in stripped:
                            violations.append((i + 1, line.strip()))
                        break
        assert not violations, (
            "compose.py has `except Exception` not immediately followed by logger.* call:\n"
            + "\n".join(f"  line {n}: {l}" for n, l in violations)
        )
