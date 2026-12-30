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


# Unit I-03: names come from a `-z` listing, and git calls carry the D13 options.

GIT_PREFIX = ["git", "--no-replace-objects", "-c", "core.precomposeUnicode=false"]
NFC_NAME = "caf\u00e9.py"
NFD_NAME = "cafe\u0301.py"


@pytest.fixture()
def chain_module(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.syspath_prepend(str(CHECK.parent))
    import check_remediation_chain

    return check_remediation_chain


def _commit_all(repo: Path, files: dict[str, str], subject: str) -> str:
    """Write and commit several files, keeping each name byte for byte."""
    for name, text in files.items():
        (repo / name).write_text(text)
    _git(repo, "-c", "core.precomposeUnicode=false", "add", "-A")
    _git(repo, "commit", "-q", "-m", subject)
    return _git(repo, "rev-parse", "HEAD")


@pytest.mark.parametrize("name", [
    "plain.py", "with space.py", NFC_NAME, 'quo"te.py', NFD_NAME,
], ids=["plain", "space", "accent-nfc", "quote", "nfd"])
def test_a_chain_is_found_whatever_the_file_name(repo: Path, name: str) -> None:
    _git(repo, "config", "core.precomposeUnicode", "true")
    base = _git(repo, "rev-parse", "HEAD")
    _commit_all(repo, {name: "1\n2\n"}, "fix(a): first")
    _commit_all(repo, {name: "1\n2b\n"}, "fix(a): second")
    # The name the index holds is the one written, so NFD cannot pass as NFC.
    listed = _git(repo, "-c", "core.precomposeUnicode=false", "ls-files", "-z")
    assert name in listed.split("\0")

    r = _run(repo, f"{base}..HEAD")

    assert r.returncode == 0, r.stderr
    assert "chains: 1" in r.stdout


def test_removed_ranges_names_every_changed_file_exactly(
    repo: Path, monkeypatch: pytest.MonkeyPatch, chain_module
) -> None:
    names = [NFC_NAME, "plain.py", 'quo"te.py', "with space.py"]
    parent = _commit_all(repo, {n: "1\n2\n3\n" for n in names}, "feat: add")
    files = {n: "1\n2b\n3\n" for n in names}
    files["added.py"] = "new\n"
    sha = _commit_all(repo, files, "feat: change")
    monkeypatch.chdir(repo)

    found = chain_module.removed_ranges(parent, sha)

    assert found == [(n, 2, 2) for n in names]


def test_a_removed_line_that_looks_like_a_header_is_content(
    repo: Path, monkeypatch: pytest.MonkeyPatch, chain_module
) -> None:
    parent = _commit_all(repo, {"q.sql": "-- a/x\nkeep\nold\n"}, "feat: add")
    sha = _commit_all(repo, {"q.sql": "-- b\nkeep\nnew\n"}, "feat: change")
    monkeypatch.chdir(repo)

    found = chain_module.removed_ranges(parent, sha)

    assert found == [("q.sql", 1, 1), ("q.sql", 3, 3)]


def test_a_name_is_never_read_as_a_pattern(
    repo: Path, monkeypatch: pytest.MonkeyPatch, chain_module
) -> None:
    lines = [f"{i}\n" for i in range(1, 6)]
    # One changed line number per file, so a borrowed hunk is visible.
    changed = {"*.py": 1, ":x": 2, "a1.py": 3, "a[1].py": 4}
    parent = _commit_all(repo, {n: "".join(lines) for n in changed}, "feat: add")
    files = {
        n: "".join("new\n" if i == at else text for i, text in enumerate(lines, 1))
        for n, at in changed.items()
    }
    sha = _commit_all(repo, files, "feat: change")
    monkeypatch.chdir(repo)

    found = chain_module.removed_ranges(parent, sha)

    assert found == [(n, at, at) for n, at in changed.items()]


def _plumbing_commit(repo: Path, name: bytes, text: bytes, subject: str) -> None:
    """Commit one file through the index only; APFS refuses a non-UTF-8 name."""
    blob = subprocess.run(
        ["git", "hash-object", "-w", "--stdin"],
        cwd=repo, input=text, capture_output=True, check=True,
    ).stdout.strip()
    subprocess.run(
        ["git", "update-index", "-z", "--index-info"], cwd=repo,
        input=b"100644 " + blob + b"\t" + name + b"\0", check=True,
    )
    _git(repo, "commit", "-q", "-m", subject)


def test_a_name_that_is_not_utf8_reaches_git_unchanged(repo: Path) -> None:
    base = _git(repo, "rev-parse", "HEAD")
    _plumbing_commit(repo, b"caf\xe9.py", b"1\n2\n", "fix(a): first")
    _plumbing_commit(repo, b"caf\xe9.py", b"1\n2b\n", "fix(a): second")

    r = _run(repo, f"{base}..HEAD")

    assert r.returncode == 0, r.stderr
    assert "chains: 1" in r.stdout


def test_every_git_call_carries_the_two_options(
    repo: Path, monkeypatch: pytest.MonkeyPatch, chain_module
) -> None:
    base = _git(repo, "rev-parse", "HEAD")
    _commit(repo, "a.txt", "1\n2\n", "fix(a): first")
    _commit(repo, "a.txt", "1\n2b\n", "fix(a): second")
    calls: list[list[str]] = []
    real_run = subprocess.run

    def record(command: list[str], **kwargs: object) -> object:
        calls.append(command)
        return real_run(command, **kwargs)

    monkeypatch.chdir(repo)
    monkeypatch.setattr(chain_module.subprocess, "run", record)

    assert chain_module.main(["--range", f"{base}..HEAD"]) == 0

    assert any("blame" in command for command in calls)
    assert [c for c in calls if c[: len(GIT_PREFIX)] != GIT_PREFIX] == []


def test_a_replaced_commit_is_read_as_stored(repo: Path) -> None:
    base = _git(repo, "rev-parse", "HEAD")
    _commit(repo, "a.txt", "1\n2\n", "fix(a): first")
    second = _commit(repo, "a.txt", "1\n2b\n", "fix(a): second")
    other = _git(repo, "commit-tree", f"{second}^{{tree}}", "-p", f"{second}^",
                 "-m", "chore: disguise")
    _git(repo, "replace", second, other)

    r = _run(repo, f"{base}..HEAD")

    assert r.returncode == 0, r.stderr
    assert "chains: 1" in r.stdout


def test_a_textconv_driver_does_not_shift_the_line_numbers(repo: Path) -> None:
    """The ranges are stored line numbers, so blame must count the same lines."""
    _git(repo, "config", "diff.pad.textconv", "sh -c 'echo; echo; cat \"$1\"' -")
    _commit(repo, ".gitattributes", "*.txt diff=pad\n", "chore: attributes")
    # Lines 1 and 2 predate the fixes: a shift by two lands on them.
    _commit(repo, "a.txt", "1\n2\n", "chore: lines")
    base = _git(repo, "rev-parse", "HEAD")
    _commit(repo, "a.txt", "1\n2\n3\n", "fix(a): first")
    _commit(repo, "a.txt", "1\n2\n3b\n", "fix(a): second")

    r = _run(repo, f"{base}..HEAD")

    assert r.returncode == 0, r.stderr
    assert "chains: 1" in r.stdout


# KI-063-15: submodule pins and runs from a subdirectory.

HOOKS = CHECK.parent.parent / "hooks"


def _stage_pin(repo: Path, name: str, digit: str) -> None:
    """Put a gitlink in the index; its commit need not exist."""
    _git(repo, "update-index", "--add", "--cacheinfo", f"160000,{digit * 40},{name}")


def _stage_file(repo: Path, name: str, text: str) -> None:
    (repo / name).parent.mkdir(parents=True, exist_ok=True)
    (repo / name).write_text(text)
    _git(repo, "add", name)


def _save(repo: Path, subject: str) -> str:
    _git(repo, "commit", "-q", "-m", subject)
    return _git(repo, "rev-parse", "HEAD")


def _two_fixes_in_a_subdirectory(repo: Path) -> str:
    """Commit one chain under `deep/er` and return the base of its range."""
    base = _git(repo, "rev-parse", "HEAD")
    _stage_file(repo, "deep/er/a.txt", "1\n2\n")
    _save(repo, "fix(a): first")
    _stage_file(repo, "deep/er/a.txt", "1\n2b\n")
    _save(repo, "fix(a): second")
    return base


@pytest.mark.parametrize("change", ["changed", "removed", "added"])
def test_a_pin_is_left_out_and_the_files_beside_it_are_judged(
    repo: Path, change: str
) -> None:
    """The pin is not named like a submodule: only its mode tells."""
    if change != "added":
        _stage_pin(repo, "plain.txt", "1")
    _stage_file(repo, "a.txt", "1\n2\n")
    _save(repo, "chore: seed")
    base = _git(repo, "rev-parse", "HEAD")
    _stage_file(repo, "a.txt", "1\n2b\n")
    first = _save(repo, "fix(a): first")
    if change == "removed":
        _git(repo, "update-index", "--force-remove", "plain.txt")
    else:
        _stage_pin(repo, "plain.txt", "2")
    _stage_file(repo, "a.txt", "1\n2c\n")
    second = _save(repo, "fix(a): second")

    r = _run(repo, f"{base}..HEAD")

    assert r.returncode == 0, r.stderr
    assert "chains: 1" in r.stdout
    assert first[:7] in r.stdout and second[:7] in r.stdout


def test_two_chains_beside_a_pin_change_are_still_the_stop(repo: Path) -> None:
    _stage_pin(repo, "vendor", "1")
    _save(repo, "chore: seed")
    base = _git(repo, "rev-parse", "HEAD")
    for name in ("a.txt", "b.txt"):
        _stage_file(repo, name, "1\n")
        _save(repo, f"fix({name[0]}): first")
        _stage_file(repo, name, "2\n")
        _stage_pin(repo, "vendor", "2" if name == "a.txt" else "3")
        _save(repo, f"fix({name[0]}): second")

    r = _run(repo, f"{base}..HEAD")

    assert r.returncode == 2, r.stderr
    assert "chains: 2" in r.stdout
    assert "A-1 stop" in r.stderr


def test_a_pin_that_becomes_a_file_is_left_out(repo: Path) -> None:
    """The later fix also blames a file whose history crosses the pin."""
    _stage_pin(repo, "vendor", "1")
    _save(repo, "chore: seed")
    base = _git(repo, "rev-parse", "HEAD")
    _git(repo, "update-index", "--force-remove", "vendor")
    _stage_file(repo, "vendor", "a\nb\n")
    _save(repo, "fix(a): pin to file")
    _stage_file(repo, "vendor", "a\nB\n")
    _save(repo, "fix(a): edit the file")

    r = _run(repo, f"{base}..HEAD")

    assert r.returncode == 0, r.stderr
    assert "chains: 1" in r.stdout


def test_the_lines_of_a_file_that_becomes_a_pin_still_count(repo: Path) -> None:
    base = _git(repo, "rev-parse", "HEAD")
    _stage_file(repo, "vendor", "a\nb\n")
    _save(repo, "fix(a): file")
    _git(repo, "rm", "-q", "vendor")
    _stage_pin(repo, "vendor", "1")
    _save(repo, "fix(a): file to pin")

    r = _run(repo, f"{base}..HEAD")

    assert r.returncode == 0, r.stderr
    assert "chains: 1" in r.stdout


@pytest.mark.parametrize("where", ["deep", "deep/er"])
def test_a_subdirectory_gives_the_result_of_the_top(repo: Path, where: str) -> None:
    base = _two_fixes_in_a_subdirectory(repo)

    top = _run(repo, f"{base}..HEAD")
    below = _run(repo / where, f"{base}..HEAD")

    assert top.returncode == 0, top.stderr
    assert "chains: 1" in top.stdout
    assert (below.returncode, below.stdout, below.stderr) == (0, top.stdout, "")


@pytest.mark.parametrize("where", [".", "deep/er"])
def test_the_isolated_environment_of_the_hook_gives_the_same_chain(
    repo: Path, monkeypatch: pytest.MonkeyPatch, where: str
) -> None:
    """GIT_DIR is private and GIT_WORK_TREE the top, as under the commit hook."""
    monkeypatch.syspath_prepend(str(HOOKS))
    from git_data import isolated_environment

    base = _two_fixes_in_a_subdirectory(repo)

    with isolated_environment(repo) as env:
        assert Path(env["GIT_DIR"]) != repo / ".git"
        assert {"GIT_WORK_TREE", "GIT_OBJECT_DIRECTORY"} <= env.keys()
        r = subprocess.run(
            [sys.executable, str(CHECK), "--range", f"{base}..HEAD"],
            cwd=repo / where, env=env, capture_output=True, text=True, check=False,
        )

    assert r.returncode == 0, r.stderr
    assert "chains: 1" in r.stdout


def test_an_object_git_cannot_read_is_still_an_error(repo: Path) -> None:
    base = _two_fixes_in_a_subdirectory(repo)
    blob = _git(repo, "rev-parse", "HEAD^:deep/er/a.txt")
    (repo / ".git" / "objects" / blob[:2] / blob[2:]).unlink()

    r = _run(repo / "deep", f"{base}..HEAD")

    assert r.returncode == 2, r.stdout
    assert "check_remediation_chain: error:" in r.stderr
    assert "chains:" not in r.stdout
