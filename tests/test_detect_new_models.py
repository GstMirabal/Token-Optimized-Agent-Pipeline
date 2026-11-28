"""Tests for scripts/detect_new_models.py catalogue parsing (`KI-057-3`)."""

from __future__ import annotations

import importlib
import json
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]


def _module():
    sys.path.insert(0, str(REPO / "scripts"))
    try:
        sys.modules.pop("detect_new_models", None)
        return importlib.import_module("detect_new_models")
    finally:
        sys.path.remove(str(REPO / "scripts"))


def test_plain_row_is_parsed(tmp_path: Path) -> None:
    path = tmp_path / "models.md"
    path.write_text(
        "| Name | Alias | Status |\n"
        "| Foo | `claude-foo-1` | Legacy, retires 2027-01-31 |\n",
        encoding="utf-8",
    )
    assert _module().parse_catalogue(path) == {
        "claude-foo-1": {"status": "Legacy", "retires": "2027-01-31"}
    }


def test_escaped_pipe_in_a_cell_does_not_shift_the_alias_column(tmp_path: Path) -> None:
    """An escaped pipe in the first cell keeps the alias in the second cell."""
    path = tmp_path / "models.md"
    path.write_text(
        "| Name | Alias | Status |\n"
        "| Foo \\| Bar | `claude-foo-1` | Active |\n",
        encoding="utf-8",
    )
    assert _module().parse_catalogue(path) == {
        "claude-foo-1": {"status": "Active", "retires": None}
    }


RECORDED = "2.1.233"


def _fake_run(stdout: str, returncode: int, raises):
    """A stand-in for `subprocess.run` that returns or raises as told."""
    def run(*_args, **_kwargs):
        if raises is not None:
            raise raises
        return subprocess.CompletedProcess(["claude"], returncode, stdout, "")
    return run


class _Env:
    """A nucleus-mode detector with no catalogue, a fake anchor and a fake `claude`."""

    def __init__(self, monkeypatch, tmp_path: Path) -> None:
        self.module = _module()
        self.root = tmp_path
        (tmp_path / "docs").mkdir()
        self.anchor = tmp_path / "docs" / "active_state.json"
        monkeypatch.setattr(self.module, "catalogue_path", lambda: None)
        monkeypatch.setattr(self.module, "is_nucleus", lambda: True, raising=False)
        monkeypatch.setattr(self.module, "project_root", lambda: tmp_path, raising=False)
        monkeypatch.setattr(self.module, "load_tiers", lambda: {
            "verified_at": "2026-11-27",
            "catalog_snapshot": {"cli_version": RECORDED, "aliases": {}},
        })
        monkeypatch.setattr(sys, "argv", ["detect_new_models.py", "--check"])
        self.monkeypatch = monkeypatch

    def claude(self, stdout: str = "", returncode: int = 0, raises=None) -> None:
        """Replace the `claude --version` call; the CLI is never run."""
        self.monkeypatch.setattr(subprocess, "run", _fake_run(stdout, returncode, raises))

    def tool(self, value: object) -> None:
        self.anchor.write_text(json.dumps({"session_tool": value}), encoding="utf-8")


def _env(monkeypatch, tmp_path: Path, version: str = "2.1.999 (Claude Code)") -> _Env:
    env = _Env(monkeypatch, tmp_path)
    env.tool("claude-code")
    env.claude(stdout=version)
    return env


def test_check_fails_closed_without_catalogue(monkeypatch, tmp_path, capsys) -> None:
    """`--check` under claude-code, no catalogue and another CLI version exits 2."""
    env = _env(monkeypatch, tmp_path)
    assert env.module.main() == 2
    assert "not measurable" in capsys.readouterr().err


def test_check_passes_when_snapshot_matches_cli(monkeypatch, tmp_path, capsys) -> None:
    env = _env(monkeypatch, tmp_path, f"{RECORDED} (Claude Code)")
    assert env.module.main() == 0
    out = capsys.readouterr().out
    assert "attestation" in out and "2026-11-27" in out and "not measured on disk" in out


def test_version_is_compared_as_a_whole_string(monkeypatch, tmp_path) -> None:
    env = _env(monkeypatch, tmp_path, "2.1.23 (Claude Code)")
    assert env.module.main() == 2


def test_claude_absent_exits_two(monkeypatch, tmp_path) -> None:
    env = _env(monkeypatch, tmp_path)
    env.claude(raises=FileNotFoundError("claude"))
    assert env.module.main() == 2


def test_claude_timeout_exits_two(monkeypatch, tmp_path) -> None:
    env = _env(monkeypatch, tmp_path)
    env.claude(raises=subprocess.TimeoutExpired("claude", 10))
    assert env.module.main() == 2


def test_claude_unexpected_error_exits_two(monkeypatch, tmp_path) -> None:
    env = _env(monkeypatch, tmp_path)
    env.claude(raises=ValueError("boom"))
    assert env.module.main() == 2


def test_claude_nonzero_exit_exits_two(monkeypatch, tmp_path) -> None:
    env = _env(monkeypatch, tmp_path)
    env.claude(stdout=f"{RECORDED} (Claude Code)", returncode=1)
    assert env.module.main() == 2


def test_claude_empty_output_exits_two(monkeypatch, tmp_path) -> None:
    env = _env(monkeypatch, tmp_path)
    env.claude(stdout="")
    assert env.module.main() == 2


def test_claude_code_without_check_exits_zero(monkeypatch, tmp_path) -> None:
    env = _env(monkeypatch, tmp_path)
    monkeypatch.setattr(sys, "argv", ["detect_new_models.py"])
    assert env.module.main() == 0


def test_other_session_tool_exits_zero(monkeypatch, tmp_path) -> None:
    env = _env(monkeypatch, tmp_path)
    env.tool("cursor")
    assert env.module.main() == 0


def test_no_anchor_exits_zero(monkeypatch, tmp_path) -> None:
    env = _env(monkeypatch, tmp_path)
    env.anchor.unlink()
    assert env.module.main() == 0


def test_truncated_anchor_exits_two(monkeypatch, tmp_path) -> None:
    env = _env(monkeypatch, tmp_path)
    env.anchor.write_text('{"session_tool": "claude-c', encoding="utf-8")
    assert env.module.main() == 2


def test_non_object_anchor_exits_two(monkeypatch, tmp_path) -> None:
    env = _env(monkeypatch, tmp_path)
    env.anchor.write_text("[1, 2]", encoding="utf-8")
    assert env.module.main() == 2


def test_object_without_session_tool_exits_zero(monkeypatch, tmp_path) -> None:
    env = _env(monkeypatch, tmp_path)
    env.anchor.write_text("{}", encoding="utf-8")
    assert env.module.main() == 0


def test_non_text_session_tool_exits_zero(monkeypatch, tmp_path) -> None:
    env = _env(monkeypatch, tmp_path)
    env.tool(7)
    assert env.module.main() == 0


def test_host_mode_exits_zero(monkeypatch, tmp_path) -> None:
    env = _env(monkeypatch, tmp_path)
    monkeypatch.setattr(env.module, "is_nucleus", lambda: False)
    assert env.module.main() == 0


def test_catalogue_on_disk_skips_the_version_comparison(monkeypatch, tmp_path, capsys) -> None:
    env = _env(monkeypatch, tmp_path)
    models = tmp_path / "models.md"
    models.write_text("| Name | Alias | Status |\n| Foo | `claude-foo-1` | Active |\n",
                      encoding="utf-8")
    monkeypatch.setattr(env.module, "catalogue_path", lambda: models)
    assert env.module.main() == 0
    out = capsys.readouterr()
    assert "absent from the snapshot: claude-foo-1" in out.out
    assert "not measurable" not in out.err
