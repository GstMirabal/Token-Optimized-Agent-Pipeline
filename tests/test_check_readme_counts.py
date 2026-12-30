"""Tests for scripts/check_readme_counts.py (Sprint 029 T1.0)."""

from __future__ import annotations

import importlib
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
SCRIPTS = REPO / "scripts"


@pytest.fixture()
def check_mod(monkeypatch: pytest.MonkeyPatch) -> object:
    monkeypatch.syspath_prepend(str(SCRIPTS))
    sys.modules.pop("check_readme_counts", None)
    return importlib.import_module("check_readme_counts")


def test_checks_include_scripts_and_config(check_mod) -> None:
    """Sprint 029 T1: At a Glance must verify scripts/ and config/ counts."""
    assert "scripts" in check_mod.CHECKS
    assert "config" in check_mod.CHECKS


def test_scripts_counter_counts_py_files_only(check_mod, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(REPO)
    _, counter = check_mod.CHECKS["scripts"]
    actual = counter()
    expected = len(list(Path("scripts").glob("*.py")))
    assert actual == expected
    assert actual >= 1


def test_config_counter_counts_json_files(check_mod, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(REPO)
    _, counter = check_mod.CHECKS["config"]
    actual = counter()
    expected = len(list(Path("config").glob("*.json")))
    assert actual == expected
    assert actual >= 1


def test_main_ignores_pytest_argv(check_mod, monkeypatch: pytest.MonkeyPatch) -> None:
    """T1.1 argparse must not treat pytest's sys.argv as script flags."""
    monkeypatch.chdir(REPO)
    monkeypatch.setattr(
        sys, "argv", ["pytest", "tests/test_check_readme_counts.py", "-q"]
    )
    assert check_mod.main() == 0


@pytest.mark.parametrize(
    ("directories", "files", "expected"),
    [
        (["x/scripts/__pycache__"], ["x/scripts/__pycache__/m.cpython-312.pyc"], 0),
        (["x"], [], 0),
        (["x"], ["x/SKILL.md"], 1),
        (["x/SKILL.md"], [], 0),
        (["x/nested"], ["x/nested/SKILL.md"], 0),
        ([], ["SKILL.md", "notes.md"], 0),
    ],
    ids=[
        "bytecode-only",
        "empty",
        "with-skill-md",
        "skill-md-is-a-directory",
        "skill-md-nested-only",
        "plain-files",
    ],
)
def test_skills_counter_requires_a_skill_md_file(
    check_mod,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    directories: list[str],
    files: list[str],
    expected: int,
) -> None:
    """S118: only a directory of skills/ that holds a SKILL.md file is a skill."""
    skills = tmp_path / "skills"
    skills.mkdir()
    for name in directories:
        (skills / name).mkdir(parents=True)
    for name in files:
        (skills / name).write_text("x", encoding="utf-8")
    monkeypatch.chdir(tmp_path)
    _, counter = check_mod.CHECKS["skills"]
    assert counter() == expected
