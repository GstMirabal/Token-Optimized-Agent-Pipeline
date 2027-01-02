"""Tests for the shared ``Repro:`` trailer grammar (Sprint 057, A-4/B-1)."""

import os
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"
sys.path.insert(0, str(SCRIPTS))

from _repro_grammar import (
    REPRO_MANUAL,
    REPRO_TEST,
    ReproClaim,
    is_source_path,
    is_test_path,
    parse_trailers,
)

ACCEPTED = [
    ("Repro: tests/test_on_commit.py::test_x — fails at 948e91e",
     ReproClaim("test", "tests/test_on_commit.py", "test_x", "948e91e")),
    ("Repro: tests/test_on_commit.py -- fails at 46d07cf0a1b2c3d4e5f60718293a4b5c6d7e8f90",
     ReproClaim("test", "tests/test_on_commit.py", "", "46d07cf0a1b2c3d4e5f60718293a4b5c6d7e8f90")),
    ("Repro: tests/test_on_commit.py — fails at abc1234",
     ReproClaim("test", "tests/test_on_commit.py", "", "abc1234")),
    ("Repro: tests/calc.test.ts::adds — fails at abc1234",
     ReproClaim("test", "tests/calc.test.ts", "adds", "abc1234")),
    ("Repro: manual — SPRINT_LOG section 3", ReproClaim("manual", text="SPRINT_LOG section 3")),
    ("Repro: manual -- SPRINT_LOG section 3", ReproClaim("manual", text="SPRINT_LOG section 3")),
]

REJECTED = [
    "Repro: something",
    "Repro: manual",
    "Repro: manual — ",
    "Repro: tests/test_on_commit.py — fails at xyz",
    "Repro: tests/test_on_commit.py — fails at abc12",
    "Repro: tests/test_calc.py::test_add — SPRINT_LOG",  # loose-only: no "fails at"
    "Repro: tests/test_calc.py — fails at abc1234 trailing junk",  # loose-only: junk
    "Repro: tests/test_calc.py - fails at abc1234",  # single hyphen
    "Repro:tests/test_calc.py — fails at abc1234",  # no space after colon
    "Repro: a b — fails at abc1234",  # two tokens as path
]


@pytest.mark.parametrize(("trailer", "expected"), ACCEPTED)
def test_accepted_form_parses_identically(trailer: str, expected: ReproClaim) -> None:
    assert parse_trailers(f"fix(x): y #057\n\nbody\n\n{trailer}\n") == [expected]


@pytest.mark.parametrize("trailer", REJECTED)
def test_rejected_form_yields_no_claim(trailer: str) -> None:
    assert parse_trailers(f"fix(x): y #057\n\n{trailer}\n") == []


def test_no_trailer_gives_empty_list() -> None:
    assert parse_trailers("fix(x): y #057\n\nplain body\n") == []
    assert parse_trailers("") == []


def test_multiple_trailers_keep_message_order() -> None:
    msg = (
        "fix(x): y #057\n\n"
        "Repro: tests/test_a.py::test_one — fails at abc1234\n"
        "Repro: manual -- SPRINT_LOG 2\n"
        "Repro: tests/test_b.py -- fails at def5678\n"
    )
    assert [c.claim for c in parse_trailers(msg)] == [
        "tests/test_a.py::test_one",
        "manual",
        "tests/test_b.py",
    ]


def test_manual_wins_over_test_when_both_fit() -> None:
    claims = parse_trailers("Repro: manual — fails at abc1234\n")
    assert claims == [ReproClaim("manual", text="fails at abc1234")]


def test_regex_constants_match_the_hook_forms() -> None:
    assert REPRO_TEST.search("Repro: tests/t.py — fails at abc1234")
    assert REPRO_MANUAL.search("Repro: manual -- text")


@pytest.mark.parametrize("path", [
    "tests/test_on_commit.py", "test/helpers.py", "web/__tests__/a.js", "test_x.py",
    "app/tests.py", "pkg/calc_test.go", "src/calc.test.ts", "src/calc.spec.js",
])
def test_is_test_path_accepts_test_files(path: str) -> None:
    assert is_test_path(path)
    assert not is_source_path(path)


@pytest.mark.parametrize("path", [
    "scripts/x.py", "claude/settings.hooks.json", "scripts/install.sh", "Makefile", "src/a.ts",
])
def test_is_source_path_counts_code_config_and_suffixless_files(path: str) -> None:
    assert is_source_path(path)


@pytest.mark.parametrize("path", [
    "README.md", "docs/a.rst", "notes.txt", "ci.yml", "ci.yaml", "pyproject.toml",
])
def test_is_source_path_excludes_documentation_suffixes(path: str) -> None:
    assert not is_source_path(path)


@pytest.mark.parametrize("path", [
    "requirements.txt", "constraints.txt", "requirements-core.txt", "requirements_dev.txt",
    "constraints-ci.txt", "backend/requirements.txt", "a/b/c/constraints-py312.txt",
])
def test_is_source_path_counts_dependency_manifests(path: str) -> None:
    assert is_source_path(path)


@pytest.mark.parametrize("path", [
    "notes.txt", "requirements.md", "constraints.rst", "requirements.yml", "constraints.toml",
    "myrequirements.txt", "dev-constraints.txt", "requirement.txt", "constraint.txt",
    "requirements/notes.txt", "constraints/base.txt",
])
def test_is_source_path_excludes_manifest_near_misses(path: str) -> None:
    assert not is_source_path(path)


@pytest.mark.parametrize("path", [
    "tests/requirements.txt", "pkg/test/constraints.txt", "web/__tests__/requirements-e2e.txt",
    "tests/fixtures/app/requirements.txt", "requirements_test.txt",
])
def test_manifest_on_a_test_path_stays_a_test(path: str) -> None:
    assert is_test_path(path)
    assert not is_source_path(path)


def _git(repo: Path, *args: str) -> None:
    """Run git in a disposable repository, without the caller's git variables."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    subprocess.run(
        ["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid",
         "-c", "commit.gpgsign=false", "-c", f"core.hooksPath={os.devnull}", *args],
        cwd=repo, env=env, check=True, capture_output=True,
    )


def test_replay_judges_a_requirements_only_fix(tmp_path: Path) -> None:
    _git(tmp_path, "init", "-q")
    for pin, subject in (("pkg==1.0", "chore: seed"), ("pkg==1.1", "fix(deps): bump pkg")):
        (tmp_path / "requirements.txt").write_text(f"{pin}\n", encoding="utf-8")
        _git(tmp_path, "add", "requirements.txt")
        _git(tmp_path, "commit", "-q", "-m", subject)
    result = subprocess.run(
        [sys.executable, str(SCRIPTS / "check_fix_reproduces.py"),
         "--range", "HEAD~1..HEAD", "--repo", str(tmp_path), "--python", sys.executable],
        capture_output=True, text=True, check=False,
    )
    assert "1 fix( commits in range, 1 violation(s)" in result.stdout, result.stdout
    assert "MISSING_TRAILER" in result.stdout
    assert result.returncode == 2

