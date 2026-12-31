"""Tests for scripts/_current_sprint.py: only an absent anchor or sprint block skips."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

from _current_sprint import (
    CurrentSprintError,
    current_sprint_dir,
    project_root,
)


def _repo(tmp_path: Path, anchor: str | None, sprint_dir: str | None = "059-core-x") -> Path:
    """Build a fixture repository with an optional anchor text and sprint directory."""
    (tmp_path / ".git").mkdir()
    (tmp_path / "docs" / "sprints").mkdir(parents=True)
    if sprint_dir:
        (tmp_path / "docs" / "sprints" / sprint_dir).mkdir()
    if anchor is not None:
        (tmp_path / "docs" / "active_state.json").write_text(anchor, encoding="utf-8")
    return tmp_path


@pytest.mark.parametrize("sprint_id", [59, "059", "59"])
def test_integer_and_string_ids_resolve(tmp_path: Path, sprint_id: object) -> None:
    root = _repo(tmp_path, json.dumps({"current_sprint": {"id": sprint_id}}))
    assert current_sprint_dir(root) == root / "docs" / "sprints" / "059-core-x"


@pytest.mark.parametrize("anchor", [None, json.dumps({"status": "IN_PROGRESS"})])
def test_absent_anchor_or_sprint_block_skips(tmp_path: Path, anchor: str | None) -> None:
    assert current_sprint_dir(_repo(tmp_path, anchor)) is None


@pytest.mark.parametrize(
    "anchor",
    [
        '{"current_sprint": {"id": 59',
        "[]",
        json.dumps({"current_sprint": "059"}),
        json.dumps({"current_sprint": {}}),
        json.dumps({"current_sprint": {"id": True}}),
        json.dumps({"current_sprint": {"id": "not-a-sprint"}}),
        json.dumps({"current_sprint": {"id": "\u00b2"}}),  # R6-6: isdigit() accepts it, int() does not
    ],
)
def test_unusable_anchor_raises(tmp_path: Path, anchor: str) -> None:
    with pytest.raises(CurrentSprintError):
        current_sprint_dir(_repo(tmp_path, anchor))


def test_missing_sprint_directory_raises(tmp_path: Path) -> None:
    root = _repo(tmp_path, json.dumps({"current_sprint": {"id": 59}}), sprint_dir=None)
    with pytest.raises(CurrentSprintError):
        current_sprint_dir(root)


def test_more_than_one_directory_for_a_number_raises(tmp_path: Path) -> None:
    root = _repo(tmp_path, json.dumps({"current_sprint": {"id": 59}}), sprint_dir="059-aaa")
    (root / "docs" / "sprints" / "059-core-x").mkdir()
    with pytest.raises(CurrentSprintError, match=r"059.*059-aaa.*059-core-x"):
        current_sprint_dir(root)


def test_project_root_climbs_to_the_git_ancestor(tmp_path: Path) -> None:
    root = _repo(tmp_path, None)
    assert project_root(root / "docs" / "sprints") == root.resolve()


def test_project_root_without_git_is_the_start(tmp_path: Path) -> None:
    assert project_root(tmp_path) == tmp_path.resolve()


def _git(root: Path, *args: str) -> None:
    """Run git in ``root`` with maintenance off and a local identity (KI-060-13)."""
    env = {
        **os.environ,
        "GIT_CONFIG_COUNT": "2",
        "GIT_CONFIG_KEY_0": "maintenance.auto",
        "GIT_CONFIG_VALUE_0": "false",
        "GIT_CONFIG_KEY_1": "gc.auto",
        "GIT_CONFIG_VALUE_1": "0",
    }
    subprocess.run(["git", *args], cwd=root, env=env, check=True, capture_output=True)


def _git_repo(tmp_path: Path, branch: str, record: str | None) -> Path:
    """Real repository on ``branch`` holding a sprint-60 anchor and no sprint directory."""
    (tmp_path / "docs" / "hotfixes").mkdir(parents=True)
    (tmp_path / "docs" / "active_state.json").write_text(
        json.dumps({"current_sprint": {"id": 60}}), encoding="utf-8"
    )
    if record:
        (tmp_path / "docs" / "hotfixes" / record).write_text("record\n", encoding="utf-8")
    _git(tmp_path, "init", "-q")
    _git(tmp_path, "config", "user.name", "Test")
    _git(tmp_path, "config", "user.email", "test@example.invalid")
    _git(tmp_path, "add", ".")
    _git(tmp_path, "commit", "-q", "-m", "init")
    _git(tmp_path, "checkout", "-q", "-b", branch)
    return tmp_path


def test_hotfix_branch_with_record_skips_and_says_so(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = _git_repo(tmp_path, "hotfix/H009", "H-009-broker.md")
    assert current_sprint_dir(root) is None
    err = capsys.readouterr().err
    assert "hotfix/H009" in err and "H-009-broker.md" in err and "skipped" in err
    assert len(err.strip().splitlines()) == 1


def test_hotfix_branch_with_hyphen_and_record_skips(tmp_path: Path) -> None:
    root = _git_repo(tmp_path, "hotfix/H-010", "H-010-x.md")
    assert current_sprint_dir(root) is None


@pytest.mark.parametrize("branch", ["hotfix/H009", "ai-sprint/060"])
def test_branch_without_record_or_hotfix_form_raises(tmp_path: Path, branch: str) -> None:
    root = _git_repo(tmp_path, branch, None)
    with pytest.raises(CurrentSprintError):
        current_sprint_dir(root)


def test_detached_head_raises(tmp_path: Path) -> None:
    root = _git_repo(tmp_path, "hotfix/H009", "H-009-broker.md")
    _git(root, "checkout", "-q", "--detach")
    with pytest.raises(CurrentSprintError):
        current_sprint_dir(root)
