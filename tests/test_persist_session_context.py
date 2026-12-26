"""Tests for scripts/persist_session_context.py (Sprint 027 P1)."""

from __future__ import annotations

import importlib
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]


@pytest.fixture()
def persist(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.syspath_prepend(str(REPO))
    sys.modules.pop("persist_session_context", None)
    sys.modules.pop("scripts.persist_session_context", None)
    return importlib.import_module("scripts.persist_session_context")


def test_task_scope_path_from_anchor(persist) -> None:
    state = {"current_sprint": {"id": 27, "layer": "core", "app": "pipeline"}}
    path = persist.task_scope_path(state)
    assert path == Path("docs/sprints/027-core-pipeline/task_scope.md")


def test_main_mirrors_valid_anchor(
    persist, monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys
) -> None:
    monkeypatch.chdir(tmp_path)
    (tmp_path / "docs").mkdir()
    anchor = tmp_path / "docs" / "active_state.json"
    anchor.write_text(
        json.dumps(
            {
                "session_id": "test-sess",
                "status": "IN_PROGRESS",
                "current_sprint": {"id": 27, "layer": "core", "app": "pipeline"},
            }
        ),
        encoding="utf-8",
    )
    monkeypatch.setattr(persist, "ACTIVE_STATE", Path("docs/active_state.json"))
    mirrored: list[bool] = []

    def _mirror() -> bool:
        mirrored.append(True)
        (tmp_path / ".agent_state").mkdir(exist_ok=True)
        (tmp_path / ".agent_state" / "mirror.json").write_text(
            anchor.read_text(encoding="utf-8"), encoding="utf-8"
        )
        return True

    monkeypatch.setattr(persist, "mirror_active_state", _mirror)
    assert persist.main() == 0
    assert mirrored == [True]
    out = capsys.readouterr().out
    assert "test-sess" in out
    assert "027-core-pipeline/task_scope.md" in out


def test_main_rejects_invalid_json(
    persist, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.chdir(tmp_path)
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "active_state.json").write_text("{not-json", encoding="utf-8")
    monkeypatch.setattr(persist, "ACTIVE_STATE", Path("docs/active_state.json"))
    assert persist.main() == 2


# --- the anchor is never followed (QG9-2, V3) --------------------------------


def _run_hook(project: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-B", str(REPO / "scripts" / "persist_session_context.py")],
        cwd=project, capture_output=True, text=True, check=False, timeout=10,
    )


@pytest.mark.parametrize("shape", ["link", "hardlink", "fifo"])
def test_a_refused_anchor_is_neither_printed_nor_mirrored(tmp_path: Path, shape: str) -> None:
    project = tmp_path / "project"
    (project / "docs").mkdir(parents=True)
    anchor = project / "docs" / "active_state.json"
    hidden = tmp_path / "hidden.json"
    hidden.write_text('{"session_id": "planted-sid", "current_sprint": {"id": "planted-id"}}')
    if shape == "link":
        anchor.symlink_to(hidden)
    elif shape == "hardlink":
        anchor.hardlink_to(hidden)
    else:
        os.mkfifo(anchor)

    result = _run_hook(project)

    assert result.returncode == 1, result.stderr
    assert result.stdout == ""
    assert "Anchor refused" in result.stderr
    assert "planted" not in result.stderr
    assert not (project / ".agent_state").exists()


def test_a_refused_mirror_is_not_reported_as_mirrored(tmp_path: Path) -> None:
    project = tmp_path / "project"
    (project / "docs").mkdir(parents=True)
    (project / "docs" / "active_state.json").write_text('{"session_id": "own"}')
    (project / ".agent_state").symlink_to(tmp_path)

    result = _run_hook(project)

    assert result.returncode == 0, result.stderr
    assert "Mirrored anchor" not in result.stdout
    assert "NOT mirrored" in result.stdout
