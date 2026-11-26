"""Tests for skills/python-quality-auditor/scripts/python_quality_auditor.py (S-03, KI-060-05)."""

from __future__ import annotations

import importlib.util
import subprocess
import sys
from pathlib import Path
from types import ModuleType

import pytest

SCRIPT = (
    Path(__file__).resolve().parents[1]
    / "skills"
    / "python-quality-auditor"
    / "scripts"
    / "python_quality_auditor.py"
)


def load_auditor() -> ModuleType:
    """Import the auditor script by path.

    Returns:
        The loaded module.
    """
    spec = importlib.util.spec_from_file_location("python_quality_auditor", SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_missing_tool_exits_nonzero(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A tool absent from the interpreter makes main return non-zero."""
    auditor = load_auditor()
    target = tmp_path / "sample.py"
    target.write_text("x = 1\n", encoding="utf-8")
    real_find_spec = importlib.util.find_spec
    monkeypatch.setattr(
        importlib.util,
        "find_spec",
        lambda name, *a, **k: None if name == "bandit" else real_find_spec(name, *a, **k),
    )
    assert auditor.main([str(target)]) != 0


def test_tool_findings_exit_nonzero(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A tool that exits non-zero makes main return non-zero."""
    auditor = load_auditor()
    monkeypatch.setattr(importlib.util, "find_spec", lambda *a, **k: object())
    monkeypatch.setattr(
        subprocess,
        "run",
        lambda *a, **k: subprocess.CompletedProcess(a[0], 1, "finding", ""),
    )
    assert auditor.main([str(tmp_path)]) != 0


def test_all_tools_clean_exits_zero_without_shell(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Clean tools give exit 0; each call is argv with sys.executable, no shell."""
    auditor = load_auditor()
    calls: list[tuple[list[str], dict[str, object]]] = []

    def fake_run(argv: list[str], **kwargs: object) -> subprocess.CompletedProcess[str]:
        calls.append((argv, kwargs))
        return subprocess.CompletedProcess(argv, 0, "", "")

    monkeypatch.setattr(importlib.util, "find_spec", lambda *a, **k: object())
    monkeypatch.setattr(subprocess, "run", fake_run)
    target = str(tmp_path / "a.py")
    assert auditor.main([target]) == 0
    assert len(calls) == 4
    for argv, kwargs in calls:
        assert argv[:2] == [sys.executable, "-m"]
        assert argv[-1] == target
        assert not kwargs.get("shell")
