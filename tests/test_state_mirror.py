"""Tests for hooks/state_mirror.py mirror_active_state().

Covers the Sprint 046 change (S045-21 / F-7): a corrupt anchor must log to
stderr and return without raising or blocking — the Stop hook may never
interrupt a session. Also guards the happy path and the absent-anchor no-op,
which the rest of the suite only ever monkeypatches away
(rules/qa_and_testing.md §3.1, "what green cannot see").
"""
from __future__ import annotations

import importlib
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]


def _fresh_module(monkeypatch: pytest.MonkeyPatch, tmp_path: Path):
    """Import hooks.state_mirror with its module-level relative Paths rebased
    onto tmp_path, so no test ever touches the real docs/active_state.json."""
    monkeypatch.chdir(tmp_path)
    sys.path.insert(0, str(REPO))
    sys.modules.pop("hooks.state_mirror", None)
    mod = importlib.import_module("hooks.state_mirror")
    monkeypatch.setattr(mod, "ACTIVE_STATE", Path("docs/active_state.json"))
    monkeypatch.setattr(mod, "MIRROR_STATE", Path(".agent_state/mirror.json"))
    return mod


def test_valid_anchor_is_mirrored(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    mod = _fresh_module(monkeypatch, tmp_path)
    (tmp_path / "docs").mkdir()
    payload = {"status": "IN_PROGRESS", "current_sprint": {"id": 46}}
    (tmp_path / "docs" / "active_state.json").write_text(json.dumps(payload), encoding="utf-8")

    mod.mirror_active_state()

    mirror = tmp_path / ".agent_state" / "mirror.json"
    assert mirror.exists()
    assert json.loads(mirror.read_text(encoding="utf-8")) == payload


def test_corrupt_anchor_logs_and_does_not_raise(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    mod = _fresh_module(monkeypatch, tmp_path)
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "active_state.json").write_text("{ not valid json", encoding="utf-8")

    mod.mirror_active_state()  # must not raise

    captured = capsys.readouterr()
    assert "mirror skipped" in captured.err
    assert captured.out == ""
    assert not (tmp_path / ".agent_state" / "mirror.json").exists()


def test_absent_anchor_is_a_noop(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    mod = _fresh_module(monkeypatch, tmp_path)

    mod.mirror_active_state()  # no docs/active_state.json at all

    assert not (tmp_path / ".agent_state").exists()


# --- R7-5: a planted link chooses neither the destination nor the source ---


def _run_stop_hook(project: Path) -> subprocess.CompletedProcess[str]:
    """Run the hook file as the Stop command does, from the project root."""
    return subprocess.run(
        [sys.executable, "-B", str(REPO / "hooks" / "state_mirror.py")],
        cwd=project, capture_output=True, text=True, check=False, timeout=30,
    )


def _project(tmp_path: Path) -> tuple[Path, Path]:
    """A project with a valid anchor, and a hidden JSON file outside it."""
    project = tmp_path / "project"
    (project / "docs").mkdir(parents=True)
    (project / "docs" / "active_state.json").write_text('{"status": "x"}')
    hidden = tmp_path / "hidden.json"
    hidden.write_text('{"token": "planted-fixture-value"}')
    return project, hidden


def _assert_refused(result: subprocess.CompletedProcess[str]) -> None:
    assert result.returncode == 0, result.stderr
    assert result.stdout == ""
    assert len(result.stderr.splitlines()) == 1
    assert "mirror skipped" in result.stderr


@pytest.mark.parametrize("linked", [".agent_state/mirror.json", ".agent_state"])
def test_a_linked_mirror_is_not_written_through(tmp_path: Path, linked: str) -> None:
    project, _ = _project(tmp_path)
    outside = tmp_path / "outside"
    outside.mkdir()
    victim = outside / "mirror.json"
    victim.write_text("untouched")
    (project / linked).parent.mkdir(exist_ok=True)
    (project / linked).symlink_to(outside if linked == ".agent_state" else victim)

    _assert_refused(_run_stop_hook(project))

    assert victim.read_text() == "untouched"


@pytest.mark.parametrize("linked", ["docs/active_state.json", "docs"])
def test_a_linked_anchor_is_not_copied(tmp_path: Path, linked: str) -> None:
    project, hidden = _project(tmp_path)
    (project / "docs" / "active_state.json").unlink()
    if linked == "docs":
        (project / "docs").rmdir()
        elsewhere = tmp_path / "elsewhere"
        elsewhere.mkdir()
        hidden.rename(elsewhere / "active_state.json")
        (project / "docs").symlink_to(elsewhere)
    else:
        (project / linked).symlink_to(hidden)

    _assert_refused(_run_stop_hook(project))

    assert not (project / ".agent_state").exists()


@pytest.mark.skipif(not hasattr(os, "mkfifo"), reason="no FIFO on this platform")
def test_a_fifo_as_the_anchor_does_not_block(tmp_path: Path) -> None:
    project, _ = _project(tmp_path)
    (project / "docs" / "active_state.json").unlink()
    os.mkfifo(project / "docs" / "active_state.json")

    _assert_refused(_run_stop_hook(project))


# --- KI-063-12, RV-66-21: a host's package is not loaded in place of ours ---


def _plant_hooks_package(host: Path, modules: list[str]) -> Path:
    """A `hooks` package on the host root; each file leaves a trace when loaded."""
    trace = host / "trace.txt"
    (host / "hooks").mkdir()
    for name in modules:
        (host / "hooks" / f"{name}.py").write_text(
            f"open({str(trace)!r}, 'a').write(__name__ + ' ')\n", encoding="utf-8"
        )
    return trace


@pytest.mark.parametrize("modules", [
    pytest.param(["__init__"], id="package_only"),
    pytest.param(["__init__", "safe_write"], id="package_and_safe_write"),
])
def test_a_host_hooks_package_on_pythonpath_is_not_loaded(
    tmp_path: Path, modules: list[str]
) -> None:
    host, _ = _project(tmp_path)
    trace = _plant_hooks_package(host, modules)
    env = {**os.environ, "PYTHONPATH": str(host), "PYTHONDONTWRITEBYTECODE": "1"}
    imported = ", ".join("hooks" if m == "__init__" else f"hooks.{m}" for m in modules)
    subprocess.run([sys.executable, "-c", f"import {imported}"], cwd=host, env=env,
                   check=True, timeout=30)
    assert trace.exists(), "control: the planted package is not found"
    trace.unlink()

    result = subprocess.run(
        [sys.executable, "-B", str(REPO / "hooks" / "state_mirror.py")],
        cwd=host, env=env, capture_output=True, text=True, check=False, timeout=30,
    )

    assert not trace.exists(), trace.read_text()
    assert (result.returncode, result.stdout, result.stderr) == (0, "", "")
    mirror = host / ".agent_state" / "mirror.json"
    assert mirror.read_bytes() == (host / "docs" / "active_state.json").read_bytes()
