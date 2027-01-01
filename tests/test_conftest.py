"""Tests for tests/conftest.py (KI-064-14, T4-2)."""

from __future__ import annotations

import importlib.util
import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
REMOVED = [
    "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_COMMON_DIR", "GIT_CONFIG", "GIT_DIR", "GIT_INDEX_FILE",
    "GIT_NAMESPACE", "GIT_OBJECT_DIRECTORY", "GIT_PREFIX", "GIT_SHALLOW_FILE", "GIT_WORK_TREE",
]
# Variables of one repository that name no place to write in.
KEPT = {
    "GIT_CONFIG_COUNT", "GIT_CONFIG_PARAMETERS", "GIT_GRAFT_FILE", "GIT_IMPLICIT_WORK_TREE",
    "GIT_NO_REPLACE_OBJECTS", "GIT_REPLACE_REF_BASE",
}


def _pytest(target: str, **env: str) -> subprocess.CompletedProcess[str]:
    """Run tests of this repository in a process of their own, with extra variables.

    `PYTEST_ADDOPTS` is dropped: a `--basetemp` in it would delete the directories of this run.
    """
    inherited = {k: v for k, v in os.environ.items() if k != "PYTEST_ADDOPTS"}
    return subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", target],
        cwd=ROOT, env={**inherited, **env}, capture_output=True, text=True, check=False,
    )


def _files(root: Path) -> dict[Path, bytes | None]:
    return {p: p.read_bytes() if p.is_file() else None for p in root.rglob("*")}


@pytest.mark.parametrize(("target", "names"), [
    ("tests/test_session_state.py::test_require_released_hotfix_with_all_four_conditions_passes",
     {"GIT_DIR": ".git", "GIT_WORK_TREE": "."}),
    ("tests/test_session_start.py::test_host_cursor_linked_mirror_entry_asks_to_delete_the_link",
     {"GIT_DIR": ".git", "GIT_WORK_TREE": "."}),
    ("tests/test_bridge_state.py", {"GIT_CONFIG": ".git/config"}),
])
def test_git_fixtures_do_not_write_in_the_repository_of_the_caller(
    tmp_path: Path, target: str, names: dict[str, str]
) -> None:
    outer = tmp_path / "outer"
    subprocess.run(["git", "init", "-q", "-b", "main", str(outer)], check=True)
    before = _files(outer)
    result = _pytest(target, **{name: str(outer / path) for name, path in names.items()})
    assert result.returncode == 0, result.stdout
    assert _files(outer) == before


@pytest.mark.skipif(importlib.util.find_spec("graphify") is None, reason="graphifyy is not installed")
def test_graphify_does_not_write_in_the_output_directory_of_the_caller(tmp_path: Path) -> None:
    outer = tmp_path / "outer"
    outer.mkdir()
    result = _pytest(
        "tests/test_graph_update.py::test_real_graphify_writes_its_outputs_again_without_the_removed_nodes",
        GRAPHIFY_OUT=str(outer),
    )
    assert result.returncode == 0, result.stdout
    assert list(outer.iterdir()) == []


def test_only_the_named_variables_are_removed(monkeypatch: pytest.MonkeyPatch) -> None:
    spec = importlib.util.spec_from_file_location("conftest_under_test", ROOT / "tests" / "conftest.py")
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    kept = {"GIT_CONFIG_COUNT": "0", "GIT_AUTHOR_NAME": "t", "GRAPHIFYX": "1"}
    for name in (*REMOVED, "GRAPHIFY_OUT", "GRAPHIFY_FORCE"):
        monkeypatch.setenv(name, "x")
    for name, value in kept.items():
        monkeypatch.setenv(name, value)
    spec.loader.exec_module(module)
    left = {k: v for k, v in os.environ.items() if k in REMOVED or k.startswith("GRAPHIFY_") or k in kept}
    assert left == kept


def test_each_variable_that_git_ties_to_a_repository_is_classified() -> None:
    """A new git can add a name: it then needs a decision, removed or kept."""
    names = subprocess.run(["git", "rev-parse", "--local-env-vars"], capture_output=True, text=True, check=True)
    assert set(names.stdout.split()) - set(REMOVED) - KEPT == set()
