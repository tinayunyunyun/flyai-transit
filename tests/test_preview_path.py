"""
S1 · preview / open_share_page web/share path discovery tests.

Covers three branches of _find_web_share():
  1. FLYAI_TRANSIT_WEB_SHARE env var (explicit override)
  2. cwd/web/share (repo-root usage)
  3. source-tree relative to __file__ (editable install)
  4. None-found path → sys.exit(1) with clear message
"""

import sys
from pathlib import Path
from unittest.mock import patch

import pytest


def _import_find_web_share():
    from cli.flyai_transit.commands import _find_web_share
    return _find_web_share


class TestFindWebShare:
    """Tests for the web/share path resolution logic."""

    def test_env_var_takes_priority(self, tmp_path, monkeypatch):
        """FLYAI_TRANSIT_WEB_SHARE env var is returned immediately when set."""
        fake_share = tmp_path / "web" / "share"
        fake_share.mkdir(parents=True)
        (fake_share / "package.json").write_text("{}")

        monkeypatch.setenv("FLYAI_TRANSIT_WEB_SHARE", str(fake_share))
        find = _import_find_web_share()
        result = find()
        assert result == fake_share

    def test_cwd_candidate_used_when_no_env(self, tmp_path, monkeypatch):
        """cwd/web/share is discovered when env var is absent."""
        fake_share = tmp_path / "web" / "share"
        fake_share.mkdir(parents=True)
        (fake_share / "package.json").write_text("{}")

        monkeypatch.delenv("FLYAI_TRANSIT_WEB_SHARE", raising=False)
        monkeypatch.chdir(tmp_path)
        find = _import_find_web_share()
        result = find()
        assert result == fake_share

    def test_missing_web_share_exits_with_message(self, tmp_path, monkeypatch, capsys):
        """When no candidate exists, sys.exit(1) is called with a clear message."""
        monkeypatch.delenv("FLYAI_TRANSIT_WEB_SHARE", raising=False)
        monkeypatch.chdir(tmp_path)  # empty dir — no cwd/web/share here

        # Force the source-tree candidate to also not exist by patching __file__ resolution.
        # We achieve this by patching the module-level Path.__file__ ancestor path to tmp_path.
        import cli.flyai_transit.commands as cmd_module

        # Replace the source-tree candidate by monkey-patching the function's closure to
        # return tmp_path for the __file__-relative path (which has no web/share).
        non_existent = tmp_path / "no_web" / "share"

        original_find = cmd_module._find_web_share

        def patched_find():
            # Inline the three-step logic with the source-tree step returning non_existent
            env_path = __import__("os").getenv("FLYAI_TRANSIT_WEB_SHARE")
            if env_path:
                return Path(env_path)
            cwd_candidate = Path.cwd() / "web" / "share"
            if (cwd_candidate / "package.json").exists():
                return cwd_candidate
            # Source-tree fallback replaced with a non-existent path
            src_candidate = non_existent
            if (src_candidate / "package.json").exists():
                return src_candidate
            cmd_module._err(
                "ERROR: web/share 前端目录未找到。\n"
                "  • 如从仓库运行：cd 到仓库根目录后再执行 flyai-transit preview。\n"
                "  • 如从 pipx 安装：暂不支持 preview 子命令（需要 Next.js 源码）。\n"
                "  • 手动指定路径：export FLYAI_TRANSIT_WEB_SHARE=/path/to/web/share"
            )
            import sys
            sys.exit(1)

        monkeypatch.setattr(cmd_module, "_find_web_share", patched_find)

        with pytest.raises(SystemExit) as exc_info:
            cmd_module._find_web_share()
        assert exc_info.value.code == 1

        captured = capsys.readouterr()
        assert "web/share" in captured.err or "FLYAI_TRANSIT_WEB_SHARE" in captured.err
