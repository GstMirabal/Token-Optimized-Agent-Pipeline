"""Tests for `scripts/release_preflight.py` (Sprint 062 unit G-08).

Each case runs a copy of the script inside a temporary repository whose
`origin` is a local bare repository. No network, no user git configuration.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"
sys.path.insert(0, str(SCRIPTS))
import release_preflight

VALID = "# Ledger\n\n## [Unreleased]\n\n## [1.2.3] - 2026-01-02\n\n- Change.\n\n## [1.2.2]\n\n- Old.\n"


@pytest.fixture(autouse=True)
def isolated_git(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Cut git off from the user's configuration, identity and signing setup."""
    for name in [n for n in os.environ if n.startswith("GIT_")]:
        monkeypatch.delenv(name)
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    for role in ("AUTHOR", "COMMITTER"):
        monkeypatch.setenv(f"GIT_{role}_NAME", "Test")
        monkeypatch.setenv(f"GIT_{role}_EMAIL", "test@example.invalid")


def git(repo: Path, *args: str) -> str:
    """Run git in `repo` and return its stripped stdout."""
    result = subprocess.run(
        ["git", "-C", str(repo), *args], capture_output=True, text=True, check=True
    )
    return result.stdout.strip()


def make_repo(tmp_path: Path, changelog: str | bytes = VALID) -> Path:
    """Build a work repository on `main`, pushed to a bare `origin`."""
    origin, work = tmp_path / "origin.git", tmp_path / "work"
    subprocess.run(["git", "init", "-q", "--bare", "-b", "main", str(origin)], check=True)
    subprocess.run(["git", "init", "-q", "-b", "main", str(work)], check=True)
    (work / "scripts").mkdir()
    for name in ("release_preflight.py", "_root.py"):
        shutil.copy(SCRIPTS / name, work / "scripts" / name)
    data = changelog.encode("utf-8") if isinstance(changelog, str) else changelog
    (work / "CHANGELOG.md").write_bytes(data)
    git(work, "add", "-A")
    git(work, "commit", "-q", "-m", "init")
    git(work, "remote", "add", "origin", str(origin))
    git(work, "push", "-q", "origin", "main")
    return work


def run(work: Path, *args: str) -> subprocess.CompletedProcess[str]:
    """Run the copied script; default arguments pass `HEAD` as the commit."""
    arguments = list(args) or ["--commit", git(work, "rev-parse", "HEAD")]
    return subprocess.run(
        [sys.executable, "-B", str(work / "scripts" / "release_preflight.py"), *arguments],
        capture_output=True,
        text=True,
        check=False,
        cwd=work.parent,
    )


def assert_fails(result: subprocess.CompletedProcess[str], message: str) -> None:
    """Assert the failure code, the reason and the absence of workflow commands."""
    assert result.returncode == 2, result.stdout + result.stderr
    assert message in result.stderr
    lines = (result.stdout + result.stderr).splitlines()
    assert not [line for line in lines if line.startswith("::")]


def test_passes_and_writes_nothing(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    work = make_repo(tmp_path)
    sinks = []
    for name in ("GITHUB_OUTPUT", "GITHUB_ENV", "GITHUB_STEP_SUMMARY"):
        sink = tmp_path / name
        sink.write_text("")
        monkeypatch.setenv(name, str(sink))
        sinks.append(sink)

    result = run(work)

    assert result.returncode == 0, result.stderr
    assert "v1.2.3" in result.stdout
    assert [sink.read_text() for sink in sinks] == ["", "", ""]
    assert git(work, "status", "--porcelain") == ""


@pytest.mark.parametrize(
    "heading",
    [
        "## [v1.3.0]",
        "## [1.3]",
        "## [1.3.0-rc1]",
        "## [01.3.0]",
        "## [1.3.0]suffix",
        "## [1.3.\u0663]",
        "## [1.3.0",
        "## [Unreleased] - soon",
    ],
)
def test_malformed_first_heading_is_not_skipped(tmp_path: Path, heading: str) -> None:
    work = make_repo(tmp_path, f"## [Unreleased]\n\n{heading}\n\n- New.\n\n{VALID}")
    assert_fails(run(work), "malformed version heading")


def test_no_version_section(tmp_path: Path) -> None:
    work = make_repo(tmp_path, "# Ledger\n\n## [Unreleased]\n\n- Pending.\n")
    assert_fails(run(work), "no version section")


@pytest.mark.parametrize("tail", ["", "\n\n   \n", "\n\n## [1.2.2]\n\n- Old.\n"])
def test_empty_section(tmp_path: Path, tail: str) -> None:
    work = make_repo(tmp_path, f"## [1.2.3] - 2026-01-02{tail}")
    assert_fails(run(work), "empty section for version 1.2.3")


def test_commit_differs_from_head(tmp_path: Path) -> None:
    work = make_repo(tmp_path)
    old = git(work, "rev-parse", "HEAD")
    git(work, "commit", "-q", "--allow-empty", "-m", "next")
    git(work, "push", "-q", "origin", "main")
    git(work, "checkout", "-q", old)
    tip = git(work, "rev-parse", "main")
    assert_fails(run(work, "--commit", tip), "is not the checked-out HEAD")


def test_remote_main_ahead_while_local_refs_are_stale(tmp_path: Path) -> None:
    work = make_repo(tmp_path)
    other = tmp_path / "other"
    subprocess.run(
        ["git", "clone", "-q", str(tmp_path / "origin.git"), str(other)], check=True
    )
    git(other, "commit", "-q", "--allow-empty", "-m", "remote advance")
    git(other, "push", "-q", "origin", "main")
    head = git(work, "rev-parse", "HEAD")
    assert git(work, "rev-parse", "main") == head
    assert git(work, "rev-parse", "origin/main") == head

    assert_fails(run(work), "is not the tip of main on origin")


def test_origin_without_main(tmp_path: Path) -> None:
    work = make_repo(tmp_path)
    origin = tmp_path / "origin.git"
    git(origin, "update-ref", "-d", "refs/heads/main")
    assert_fails(run(work), "origin has no refs/heads/main")


@pytest.mark.parametrize("annotated", [False, True])
def test_tag_on_remote_only(tmp_path: Path, annotated: bool) -> None:
    work = make_repo(tmp_path)
    origin = tmp_path / "origin.git"
    options = ["-a", "-m", "release"] if annotated else []
    git(origin, "tag", *options, "v1.2.3", "main")
    assert git(work, "tag", "--list") == ""

    assert_fails(run(work), "tag v1.2.3 already exists on origin")


def test_tag_sharing_only_a_path_tail_is_not_counted(tmp_path: Path) -> None:
    work = make_repo(tmp_path)
    origin = tmp_path / "origin.git"
    head = git(origin, "rev-parse", "main")
    git(origin, "update-ref", "refs/other/refs/tags/v1.2.3", head)
    git(origin, "update-ref", "refs/other/refs/heads/main", head)
    assert "refs/other/refs/tags/v1.2.3" in git(work, "ls-remote", "origin", "refs/tags/v1.2.3")

    result = run(work)

    assert result.returncode == 0, result.stderr


def test_unreachable_origin(tmp_path: Path) -> None:
    work = make_repo(tmp_path)
    shutil.rmtree(tmp_path / "origin.git")
    assert_fails(run(work), "git ls-remote failed")


def test_not_a_git_repository(tmp_path: Path) -> None:
    work = make_repo(tmp_path)
    head = git(work, "rev-parse", "HEAD")
    shutil.rmtree(work / ".git")
    assert_fails(run(work, "--commit", head), "git rev-parse failed")


@pytest.mark.parametrize("commit", ["", "abc123", "A" * 40, "g" * 40, "a" * 40 + "\n::x"])
def test_malformed_commit(tmp_path: Path, commit: str) -> None:
    work = make_repo(tmp_path)
    assert_fails(run(work, "--commit", commit), "is not a 40 character hex SHA")


@pytest.mark.parametrize(
    "args",
    [["--help"], ["--commit"], ["--comm", "a" * 40], ["--commit", "a" * 40, "\n::warning::x"]],
)
def test_malformed_arguments(tmp_path: Path, args: list[str]) -> None:
    work = make_repo(tmp_path)
    assert_fails(run(work, *args), "error: arguments:")


def test_non_utf8_changelog(tmp_path: Path) -> None:
    work = make_repo(tmp_path, VALID.encode() + b"\xff\xfe\n")
    assert_fails(run(work), "cannot read CHANGELOG.md")


@pytest.mark.parametrize("kind", ["missing", "symlink", "directory"])
def test_changelog_not_a_regular_file(tmp_path: Path, kind: str) -> None:
    work = make_repo(tmp_path)
    path = work / "CHANGELOG.md"
    path.unlink()
    if kind == "symlink":
        (tmp_path / "elsewhere.md").write_text(VALID)
        path.symlink_to(tmp_path / "elsewhere.md")
    if kind == "directory":
        path.mkdir()
    assert_fails(run(work), "missing or not a regular file")


@pytest.mark.parametrize(
    "error",
    [subprocess.TimeoutExpired(cmd="git", timeout=1), OSError("no git")],
)
def test_git_timeout_or_missing_binary(
    monkeypatch: pytest.MonkeyPatch, error: Exception
) -> None:
    def broken(*_args: object, **kwargs: object) -> None:
        assert kwargs["timeout"] == release_preflight.GIT_TIMEOUT_SECONDS
        assert kwargs["env"]["GIT_TERMINAL_PROMPT"] == "0"
        raise error

    monkeypatch.setattr(release_preflight.subprocess, "run", broken)
    with pytest.raises(release_preflight.PreflightError, match="did not run"):
        release_preflight.git_output(["ls-remote"])


def test_unexpected_error_fails(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    class Unlisted(Exception):
        pass

    def broken(_commit: str) -> str:
        raise Unlisted("\n::error::x")

    monkeypatch.setattr(release_preflight, "preflight", broken)
    monkeypatch.chdir(Path.cwd())

    assert release_preflight.main(["--commit", "a" * 40]) == 2
    err = capsys.readouterr().err
    assert "unexpected Unlisted" in err
    assert not [line for line in err.splitlines() if line.startswith("::")]
