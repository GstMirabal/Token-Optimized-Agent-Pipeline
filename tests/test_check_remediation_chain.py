"""Tests for scripts/check_remediation_chain.py (A-1) on throwaway git repos."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

CHECK = Path(__file__).resolve().parent.parent / "scripts" / "check_remediation_chain.py"


def _git(repo: Path, *args: str) -> str:
    return subprocess.run(
        ["git", "-c", "user.name=t", "-c", "user.email=t@example.com",
         "-c", "commit.gpgsign=false", *args],
        cwd=repo, capture_output=True, text=True, check=True,
    ).stdout.strip()


def _commit(repo: Path, name: str, text: str, subject: str) -> str:
    (repo / name).write_text(text)
    _git(repo, "add", name)
    _git(repo, "commit", "-q", "-m", subject)
    return _git(repo, "rev-parse", "HEAD")


def _run(repo: Path, rng: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(CHECK), "--range", rng],
        cwd=repo, capture_output=True, text=True, check=False,
    )


def _run_equals(repo: Path, rng: str) -> subprocess.CompletedProcess[str]:
    """`--range=<value>`, the spelling argparse accepts for a value with a dash."""
    return subprocess.run(
        [sys.executable, str(CHECK), f"--range={rng}"],
        cwd=repo, capture_output=True, text=True, check=False,
    )


@pytest.fixture()
def repo(tmp_path: Path) -> Path:
    _git(tmp_path, "init", "-q")
    _commit(tmp_path, "base.txt", "x\n", "chore: base")
    return tmp_path


def test_no_fix_commits_exit_0(repo: Path) -> None:
    base = _git(repo, "rev-parse", "HEAD")
    _commit(repo, "a.txt", "1\n", "feat(a): add")
    r = _run(repo, f"{base}..HEAD")
    assert r.returncode == 0
    assert "chains: 0" in r.stdout


def test_one_chain_printed_exit_0(repo: Path) -> None:
    base = _git(repo, "rev-parse", "HEAD")
    a = _commit(repo, "a.txt", "1\n2\n", "fix(a): first")
    b = _commit(repo, "a.txt", "1\n2b\n", "fix(a): second")
    r = _run(repo, f"{base}..HEAD")
    assert r.returncode == 0
    assert "chains: 1" in r.stdout
    assert a[:7] in r.stdout and b[:7] in r.stdout


def test_three_link_chain_is_one_chain(repo: Path) -> None:
    base = _git(repo, "rev-parse", "HEAD")
    _commit(repo, "a.txt", "1\n", "fix: one")
    _commit(repo, "a.txt", "2\n", "fix: two")
    _commit(repo, "a.txt", "3\n", "fix: three")
    r = _run(repo, f"{base}..HEAD")
    assert r.returncode == 0
    assert "chains: 1" in r.stdout


def test_breaking_fix_subject_is_a_link(repo: Path) -> None:
    subject = "fix!: breaking"
    base = _git(repo, "rev-parse", "HEAD")
    a = _commit(repo, "a.txt", "1\n2\n", "fix(a): first")
    b = _commit(repo, "a.txt", "1\n2b\n", subject)
    r = _run(repo, f"{base}..HEAD")
    assert r.returncode == 0
    assert "chains: 1" in r.stdout
    assert a[:7] in r.stdout and b[:7] in r.stdout


def test_two_independent_chains_exit_2(repo: Path) -> None:
    base = _git(repo, "rev-parse", "HEAD")
    for name in ("a.txt", "b.txt"):
        _commit(repo, name, "1\n", f"fix({name[0]}): first")
        _commit(repo, name, "2\n", f"fix({name[0]}): second")
    r = _run(repo, f"{base}..HEAD")
    assert r.returncode == 2
    assert "chains: 2" in r.stdout


def test_fix_outside_range_is_not_a_link(repo: Path) -> None:
    _commit(repo, "a.txt", "1\n", "fix(a): earlier sprint")
    base = _git(repo, "rev-parse", "HEAD")
    _commit(repo, "a.txt", "2\n", "fix(a): in range")
    r = _run(repo, f"{base}..HEAD")
    assert r.returncode == 0
    assert "chains: 0" in r.stdout


def test_feat_touching_fix_line_is_not_a_link(repo: Path) -> None:
    base = _git(repo, "rev-parse", "HEAD")
    _commit(repo, "a.txt", "1\n", "fix(a): first")
    _commit(repo, "a.txt", "2\n", "feat(a): rewrite")
    r = _run(repo, f"{base}..HEAD")
    assert r.returncode == 0
    assert "chains: 0" in r.stdout


def test_added_only_hunk_and_deleted_file_do_not_crash(repo: Path) -> None:
    base = _git(repo, "rev-parse", "HEAD")
    _commit(repo, "a.txt", "1\n", "fix(a): first")
    _commit(repo, "a.txt", "1\n2\n", "fix(a): append only")
    (repo / "a.txt").unlink()
    _git(repo, "commit", "-q", "-am", "fix(a): delete")
    r = _run(repo, f"{base}..HEAD")
    assert r.returncode == 0
    assert "chains: 1" in r.stdout


def test_invalid_range_exit_2(repo: Path) -> None:
    r = _run(repo, "nope..HEAD")
    assert r.returncode == 2
    assert "error" in r.stderr


@pytest.mark.parametrize("option", ["--output={}", "--output={}..HEAD", "--all", "-n1"])
def test_a_range_is_never_read_as_an_option(
    repo: Path, tmp_path_factory: pytest.TempPathFactory, option: str
) -> None:
    """QG10-2 (R8-1): git refuses the value as a revision and writes nothing."""
    outside = tmp_path_factory.mktemp("outside")
    rng = option.format(outside / "x")
    victim = outside / ("x..HEAD" if rng.endswith("..HEAD") else "x")
    victim.write_text("PRECIOUS")

    r = _run_equals(repo, rng)

    assert r.returncode == 2, r.stdout + r.stderr
    assert "check_remediation_chain: error:" in r.stderr
    assert victim.read_text() == "PRECIOUS"
    assert sorted(p.name for p in outside.iterdir()) == [victim.name]


@pytest.mark.parametrize("rng", [
    "HEAD~2..HEAD", "v1..HEAD", "v1..topic", "refs/tags/v1..refs/heads/topic",
    "v1...topic",
])
def test_a_legitimate_range_keeps_working(repo: Path, rng: str) -> None:
    _git(repo, "tag", "v1")
    _commit(repo, "a.txt", "1\n2\n", "fix(a): first")
    _commit(repo, "a.txt", "1\n2b\n", "fix(a): second")
    _git(repo, "branch", "topic")

    r = _run(repo, rng)

    assert r.returncode == 0, r.stderr
    assert "chains: 1" in r.stdout


@pytest.mark.parametrize("separator", ["\r", "\x0c", "\x1c", "\x85", "\u2028"],
                         ids=["cr", "ff", "fs", "nel", "u2028"])
def test_a_subject_never_reaches_git_as_an_argument(
    repo: Path, tmp_path_factory: pytest.TempPathFactory, separator: str
) -> None:
    """QG10-2: git keeps these inside a subject; they do not end its line."""
    victim = tmp_path_factory.mktemp("outside") / "victim"
    victim.write_text("PRECIOUS")
    base = _git(repo, "rev-parse", "HEAD")
    subject = f"chore: a{separator}x --output={victim} HEAD{separator}fix: z"
    _git(repo, "commit", "-q", "--allow-empty", "-m", subject)
    (repo / "base.txt").write_text("changed\n")

    r = _run(repo, f"{base}..HEAD")

    assert victim.read_text() == "PRECIOUS"
    assert r.returncode == 0, r.stderr
    assert "chains: 0" in r.stdout


@pytest.mark.parametrize("header", [
    "commit --output=x", "commit " + "a" * 40 + " --output=x", "commit",
])
def test_an_id_that_is_no_commit_id_is_refused(
    monkeypatch: pytest.MonkeyPatch, header: str
) -> None:
    """QG10-2: only commit ids go back to git as arguments."""
    monkeypatch.syspath_prepend(str(CHECK.parent))
    import check_remediation_chain as chain

    monkeypatch.setattr(chain, "_git", lambda *args: f"{header}\nfix: z\n")

    with pytest.raises(RuntimeError, match="not a commit id"):
        chain.range_commits("a..b")


def test_a_diff_that_is_not_utf8_is_still_read(repo: Path) -> None:
    base = _git(repo, "rev-parse", "HEAD")
    (repo / "a.txt").write_bytes(b"caf\xe9\n")
    _git(repo, "add", "a.txt")
    _git(repo, "commit", "-q", "-m", "fix(a): first")
    _commit(repo, "a.txt", "tea\n", "fix(a): second")

    r = _run(repo, f"{base}..HEAD")

    assert r.returncode == 0, r.stderr
    assert "chains: 1" in r.stdout


def test_uppercase_fix_subject_is_a_link(repo: Path) -> None:
    base = _git(repo, "rev-parse", "HEAD")
    _commit(repo, "a.txt", "1\n2\n", "FIX(probe): first")
    _commit(repo, "a.txt", "1\n2b\n", "FIX(probe): second")
    r = _run(repo, f"{base}..HEAD")
    assert r.returncode == 0
    assert "chains: 1" in r.stdout


def test_a_sha256_repository_gets_its_chains(tmp_path: Path) -> None:
    """R9-1: a blamed commit id has 64 digits there."""
    _git(tmp_path, "init", "-q", "--object-format=sha256")
    _git(tmp_path, "config", "user.email", "t@example.com")
    _git(tmp_path, "config", "user.name", "t")
    _commit(tmp_path, "a.txt", "0\n", "chore: base")
    _commit(tmp_path, "a.txt", "1\n", "fix(a): first")
    _commit(tmp_path, "a.txt", "2\n", "fix(a): second")

    r = _run(tmp_path, "HEAD~2..HEAD")

    assert r.returncode == 0, r.stderr
    assert "chains: 1" in r.stdout
