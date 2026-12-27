"""`hooks/git_data.py` (`KI-062-39`): a repository read without its configuration.

Each attack plants a program that appends to a trace file when it runs, and
first observes that plain git does run it: without that control an ineffective
plant would pass.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from hooks.git_data import (
    STATUS_OPTIONS,
    GitDataError,
    isolated_environment,
)

PROGRAM_KEYS = (
    "core.fsmonitor", "diff.external", "diff.evil.textconv", "diff.evil.command",
    "filter.evil.clean", "filter.evil.smudge", "core.pager",
    "core.alternateRefsCommand", "core.sshCommand",
)
HOOK_NAMES = ("post-index-change", "reference-transaction", "pre-commit")
# The queries the commit hook and the chain check run.
QUERIES = (
    ("symbolic-ref", "--quiet", "HEAD"),
    ("rev-parse", "HEAD"),
    ("-c", "diff.relative=false", "diff", "--cached", "--name-only", "-z"),
    ("ls-files", "-s", "-z", "--full-name", "--", ":(top,literal)a.txt"),
    ("show", ":0:a.txt"),
    ("diff", "--cached", "--raw", "-z", "--no-renames", "--no-abbrev"),
    ("rev-list", "--reverse", "--parents", "--format=%s", "HEAD~1..HEAD", "--"),
    ("diff", "-U0", "--no-renames", "HEAD~1", "HEAD"),
    ("blame", "--porcelain", "-L", "1,1", "HEAD", "--", "a.txt"),
)


@pytest.fixture(autouse=True)
def _own_git_environment(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Keeps the configuration and repository variables of the machine out."""
    for key in [k for k in os.environ if k.startswith("GIT_") or k == "XDG_CONFIG_HOME"]:
        monkeypatch.delenv(key)
    monkeypatch.setenv("HOME", str(tmp_path / "home"))
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    for who in ("AUTHOR", "COMMITTER"):
        monkeypatch.setenv(f"GIT_{who}_NAME", "t")
        monkeypatch.setenv(f"GIT_{who}_EMAIL", "t@example.invalid")


def git(cwd: Path, *args: str, env: dict[str, str] | None = None,
        check: bool = True) -> subprocess.CompletedProcess[bytes]:
    """Runs git in `cwd`."""
    result = subprocess.run(["git", *args], cwd=cwd, env=env, capture_output=True, check=False)
    if check:
        assert result.returncode == 0, (args, result.stderr.decode(errors="replace"))
    return result


def seed(directory: Path, *init: str) -> Path:
    """Creates a repository with two commits and one staged change."""
    directory.mkdir(parents=True, exist_ok=True)
    git(directory, "init", "-q", "-b", "main", *init)
    for number in (1, 2):
        (directory / "a.txt").write_text(f"{number}\n")
        (directory / ".gitattributes").write_text("*.txt diff=evil filter=evil\n")
        git(directory, "add", "-A")
        git(directory, "commit", "-qm", f"c{number}")
    (directory / "a.txt").write_text("staged\n")
    git(directory, "add", "-A")
    return directory


class Trap:
    """A planted program and the trace it leaves when it runs."""

    def __init__(self, base: Path) -> None:
        self.base = base
        self.trace = base / "RAN"
        self.program = base / "trap.sh"
        self.program.write_text(
            f'#!/bin/sh\necho x >> "{self.trace}"\ncat 2>/dev/null </dev/null\n')
        self.program.chmod(0o755)

    def arm(self, git_dir: Path) -> None:
        """Names the program in every setting and hook of a git directory."""
        config = str(git_dir / "config")
        for key in PROGRAM_KEYS:
            git(self.base, "config", "-f", config, key, str(self.program))
        hooks = self.base / "planted-hooks"
        hooks.mkdir(exist_ok=True)
        for name in HOOK_NAMES:
            shutil.copy(self.program, hooks / name)
        git(self.base, "config", "-f", config, "core.hooksPath", str(hooks))

    def sprung(self) -> bool:
        """Tells whether the program ran since the last call."""
        ran = self.trace.exists()
        self.trace.unlink(missing_ok=True)
        return ran


def planted_git_dir(trap: Trap, destination: Path) -> None:
    """Moves a fresh armed git directory to `destination`."""
    source = seed(trap.base / "source")
    shutil.move(source / ".git", destination)
    shutil.rmtree(source)
    trap.arm(destination)


def own_config(trap: Trap) -> Path:
    root = seed(trap.base / "own")
    trap.arm(root / ".git")
    return root


def nested(trap: Trap) -> Path:
    """A host root below the top of its repository."""
    top = seed(trap.base / "mono")
    (top / "app").mkdir()
    (top / "app" / "b.txt").write_text("b\n")
    git(top, "add", "-A")
    return top / "app"


def nested_directory(trap: Trap) -> Path:
    root = nested(trap)
    planted_git_dir(trap, root / ".git")
    return root


def nested_file(trap: Trap) -> Path:
    root = nested(trap)
    planted_git_dir(trap, root / "e")
    (root / ".git").write_text("gitdir: e\n")
    return root


def trailing_space(trap: Trap) -> Path:
    root = nested(trap)
    planted_git_dir(trap, root / "lnk ")
    (root / ".git").write_text("gitdir: lnk \n")
    return root


def planted_commondir(trap: Trap) -> Path:
    root = seed(trap.base / "host")
    planted_git_dir(trap, root / "ev")
    (root / ".git" / "commondir").write_text("../ev\n")
    return root


def bare_layout(trap: Trap) -> Path:
    root = seed(trap.base / "bare")
    (root / ".git" / "HEAD").unlink()
    planted_git_dir(trap, trap.base / "evil")
    for name in ("HEAD", "config", "objects", "refs", "index"):
        source = trap.base / "evil" / name
        (shutil.copytree if source.is_dir() else shutil.copy)(source, root / name)
    config = str(root / "config")
    git(trap.base, "config", "-f", config, "core.worktree", str(root))
    git(trap.base, "config", "-f", config, "core.bare", "false")
    return root


ATTACKS: tuple[Callable[[Trap], Path], ...] = (
    own_config, nested_directory, nested_file, trailing_space, planted_commondir, bare_layout,
)


@pytest.mark.parametrize("attack", ATTACKS, ids=lambda a: a.__name__)
def test_a_planted_program_does_not_run(attack: Callable[[Trap], Path], tmp_path: Path) -> None:
    trap = Trap(tmp_path)
    root = attack(trap)
    trap.sprung()
    for query in QUERIES:
        git(root, *query, check=False)
    assert trap.sprung(), "control: plain git does not run the planted program"

    with isolated_environment(root) as env:
        for query in QUERIES:
            git(root, *query, env=env, check=False)

    assert not trap.sprung()


def test_a_relative_global_hooks_path_does_not_run(
        tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    trap = Trap(tmp_path)
    root = seed(tmp_path / "rel")
    (root / ".githooks").mkdir()
    shutil.copy(trap.program, root / ".githooks" / "reference-transaction")
    global_config = tmp_path / "gitconfig"
    global_config.write_text("[core]\n hooksPath = .githooks\n")
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(global_config))
    git(root, "update-ref", "refs/heads/control", "HEAD")
    assert trap.sprung(), "control: the hook does not run"
    with isolated_environment(root) as env:
        git(root, "update-ref", "refs/heads/other", "HEAD", env=env)

    assert not trap.sprung()


def partial_clone(trap: Trap) -> Path:
    """A clone without blobs whose index names one of them, with a planted remote."""
    source = seed(trap.base / "origin")
    git(source, "commit", "-qm", "c3")
    git(source, "config", "uploadpack.allowFilter", "true")
    git(source, "config", "uploadpack.allowAnySHA1InWant", "true")
    clone = trap.base / "partial"
    git(trap.base, "clone", "-q", "--no-checkout", "--filter=blob:none",
        f"file://{source}", str(clone))
    git(clone, "read-tree", "HEAD")
    old = git(clone, "rev-parse", "HEAD~1:a.txt").stdout.decode().strip()
    git(clone, "update-index", "--cacheinfo", f"100644,{old},a.txt")
    git(clone, "config", "remote.origin.uploadpack", str(trap.program))
    return clone


def test_a_blob_absent_from_a_partial_clone_is_refused(tmp_path: Path) -> None:
    trap = Trap(tmp_path)
    clone = partial_clone(trap)
    git(clone, "show", ":0:a.txt", check=False)
    assert trap.sprung(), "control: plain git does not run the remote program"

    with isolated_environment(clone) as env:
        listed = git(clone, "diff", "--cached", "--name-only", "-z", env=env).stdout
        shown = git(clone, "show", ":0:a.txt", env=env, check=False)

    assert listed == b"a.txt\0"
    assert shown.returncode != 0
    assert shown.stdout == b""
    assert not trap.sprung()


def linked_worktree(base: Path) -> Path:
    git(seed(base / "main"), "worktree", "add", "-q", str(base / "wt"))
    (base / "wt" / "a.txt").write_text("wt\n")
    git(base / "wt", "add", "-A")
    return base / "wt"


def below_the_top(base: Path) -> Path:
    top = seed(base / "mono")
    (top / "app").mkdir()
    (top / "app" / "b.txt").write_text("b\n")
    git(top, "add", "-A")
    return top / "app"


def split_index(base: Path) -> Path:
    root = seed(base / "split")
    git(root, "config", "core.splitIndex", "true")
    git(root, "update-index", "--split-index")
    (root / "a.txt").write_text("z\n")
    git(root, "add", "-A")
    assert list((root / ".git").glob("sharedindex.*"))
    return root


def reftable(base: Path) -> Path:
    probe = subprocess.run(["git", "init", "-q", "--ref-format=reftable", str(base / "probe")],
                           capture_output=True, check=False)
    if probe.returncode != 0:
        pytest.skip("this git has no reftable")
    return seed(base / "reft", "--ref-format=reftable")


def shallow_clone(base: Path) -> Path:
    source = seed(base / "source")
    git(base, "clone", "-q", "--depth", "2", f"file://{source}", str(base / "shallow"))
    return base / "shallow"


def alternates(base: Path) -> Path:
    source = seed(base / "source")
    git(base, "clone", "-q", "--shared", str(source), str(base / "alternates"))
    return base / "alternates"


def separate_git_dir(base: Path) -> Path:
    return seed(base / "separate", "--separate-git-dir", str(base / "separate.git"))


def detached_head(base: Path) -> Path:
    root = seed(base / "detached")
    git(root, "checkout", "-q", "--detach")
    return root


def unborn_branch(base: Path) -> Path:
    root = base / "unborn"
    root.mkdir()
    git(root, "init", "-q", "-b", "topic/x")
    (root / "a.txt").write_text("u\n")
    git(root, "add", "-A")
    return root


def merge_in_progress(base: Path) -> Path:
    root = seed(base / "merge")
    git(root, "commit", "-qm", "c3")
    git(root, "checkout", "-q", "-b", "other", "HEAD~1")
    (root / "z").write_text("z")
    git(root, "add", "-A")
    git(root, "commit", "-qm", "other")
    git(root, "merge", "-q", "--no-commit", "--no-ff", "main")
    return root


def ordinary(base: Path) -> Path:
    return seed(base / "ordinary")


LAYOUTS: tuple[Callable[[Path], Path], ...] = (
    ordinary, linked_worktree, below_the_top, split_index, reftable, shallow_clone,
    alternates, separate_git_dir, detached_head, unborn_branch, merge_in_progress,
)


def differences(root: Path) -> list[str]:
    """Returns the queries whose output or exit code the isolation changes."""
    def answer(query: tuple[str, ...], env: dict[str, str] | None) -> tuple[bytes, int]:
        result = git(root, *query, env=env, check=False)
        return result.stdout, result.returncode

    with isolated_environment(root) as env:
        return [" ".join(q) for q in QUERIES if answer(q, None) != answer(q, env)]


def sha256_repository(base: Path) -> Path:
    return seed(base / "sha256", "--object-format=sha256")


@pytest.mark.parametrize("layout", [*LAYOUTS, sha256_repository], ids=lambda a: a.__name__)
def test_a_legitimate_layout_gives_the_output_of_git(
        layout: Callable[[Path], Path], tmp_path: Path) -> None:
    assert differences(layout(tmp_path)) == []


def test_a_global_reftable_default_and_an_inherited_config_count(
        tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    root = seed(tmp_path / "ordinary")
    global_config = tmp_path / "gitconfig"
    global_config.write_text("[init]\n defaultRefFormat = reftable\n")
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(global_config))
    monkeypatch.setenv("GIT_CONFIG_COUNT", "1")
    monkeypatch.setenv("GIT_CONFIG_KEY_0", "user.x")
    monkeypatch.setenv("GIT_CONFIG_VALUE_0", "kept")

    assert differences(root) == []
    with isolated_environment(root) as env:
        assert git(root, "config", "--get", "user.x", env=env).stdout == b"kept\n"


@pytest.mark.parametrize("precompose", ["true", "false"])
def test_an_nfd_name_is_listed_and_read(precompose: str, tmp_path: Path) -> None:
    root = seed(tmp_path / "nfd")
    git(root, "config", "core.precomposeUnicode", "false")
    name = "cafe\u0301.txt"
    (root / name).write_text("content\n")
    git(root, "add", "-A")
    git(root, "config", "core.precomposeUnicode", precompose)

    with isolated_environment(root) as env:
        listed = git(root, "diff", "--cached", "--name-only", "-z", env=env).stdout
        shown = git(root, "show", f":0:{name}", env=env).stdout

    assert os.fsencode(name) in listed.split(b"\0")
    assert shown == b"content\n"


def test_a_line_feed_in_a_repository_path_is_refused(tmp_path: Path) -> None:
    root, other = seed(tmp_path / "lf"), seed(tmp_path / "other")
    hostile = Path(f"{root}\n{other}/.git\n{other}/.git\n{other}/.git/index")
    hostile.mkdir(parents=True)
    git(root, "config", "core.worktree", str(hostile))

    with pytest.raises(GitDataError, match="line feed"), isolated_environment(root):
        pass


RECORDER = """\
import json, os, subprocess, sys
sys.path.insert(0, sys.argv[1])
from hooks.git_data import isolated_environment

def git(env, *args):
    return subprocess.run(["git", *args], env=env, capture_output=True, check=True).stdout

with isolated_environment(".") as env:
    names = git(env, "diff", "--cached", "--name-only", "--no-renames", "-z")
    seen = {}
    for name in filter(None, os.fsdecode(names).split("\\0")):
        entry = git(env, "ls-files", "-s", "--full-name", "--", ":(top,literal)" + name)
        seen[name] = git(env, "show", ":0:" + name).decode() if entry else None
with open(sys.argv[2], "w") as handle:
    json.dump(seen, handle)
"""


def commit_through_the_hook(root: Path, base: Path, *args: str) -> tuple[dict, dict]:
    """Commits with a pre-commit hook that records what the isolation shows.

    Returns:
        What the hook saw and what the commit stores, each path with its content.
    """
    recorder, seen = base / "recorder.py", base / "seen.json"
    recorder.write_text(RECORDER)
    hook = root / ".git" / "hooks" / "pre-commit"
    hook.parent.mkdir(exist_ok=True)
    hook.write_text(f'#!/bin/sh\nexec "{sys.executable}" "{recorder}" "{ROOT}" "{seen}"\n')
    hook.chmod(0o755)
    git(root, "commit", "-qm", "under test", *args)
    listed = git(root, "diff-tree", "-r", "--no-renames", "--name-only", "-z",
                 "HEAD~1", "HEAD").stdout
    stored = {}
    for name in filter(None, os.fsdecode(listed).split("\0")):
        blob = git(root, "show", f"HEAD:{name}", check=False)
        stored[name] = blob.stdout.decode() if blob.returncode == 0 else None
    return json.loads(seen.read_text()), stored


def two_files(base: Path) -> Path:
    """A repository whose `a.txt` is staged and then changed again, `b.txt` too."""
    root = seed(base / "repo")
    (root / "b.txt").write_text("b1\n")
    (root / "gone.txt").write_text("gone\n")
    git(root, "add", "-A")
    git(root, "commit", "-qm", "base")
    (root / "a.txt").write_text("staged a\n")
    git(root, "add", "a.txt")
    (root / "a.txt").write_text("work tree a\n")
    (root / "b.txt").write_text("work tree b\n")
    git(root, "rm", "-q", "gone.txt")
    return root


@pytest.mark.parametrize(("args", "expected"), [
    ((), {"a.txt": "staged a\n", "gone.txt": None}),
    (("-a",), {"a.txt": "work tree a\n", "b.txt": "work tree b\n", "gone.txt": None}),
    (("--", "b.txt"), {"b.txt": "work tree b\n"}),
], ids=["staged", "commit_all", "partial"])
@pytest.mark.parametrize("split", ["false", "true"], ids=["whole_index", "split_index"])
def test_the_hook_sees_what_the_commit_stores(
        args: tuple[str, ...], expected: dict, split: str, tmp_path: Path) -> None:
    root = two_files(tmp_path)
    git(root, "config", "core.splitIndex", split)

    seen, stored = commit_through_the_hook(root, tmp_path, *args)

    assert stored == expected
    assert seen == stored


def nothing(_: Path) -> None:
    """Leaves the repository as it is."""


def remove_head(root: Path) -> None:
    (root / ".git" / "HEAD").unlink()


def break_config(root: Path) -> None:
    (root / ".git" / "config").write_text("[\n")


def index_is_a_fifo(root: Path) -> None:
    (root / ".git" / "index").unlink()
    os.mkfifo(root / ".git" / "index")


@pytest.mark.parametrize("damage", [remove_head, break_config, index_is_a_fifo],
                         ids=lambda a: a.__name__)
def test_a_damaged_repository_is_refused(
        damage: Callable[[Path], None], tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CEILING_DIRECTORIES", str(tmp_path))
    root = seed(tmp_path / "damaged")
    damage(root)

    with pytest.raises(GitDataError), isolated_environment(root):
        pass


def test_a_missing_git_is_refused(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    root = seed(tmp_path / "repo")
    monkeypatch.setenv("PATH", str(tmp_path / "empty"))

    with pytest.raises(GitDataError), isolated_environment(root):
        pass


def test_a_corrupt_index_fails_the_query(tmp_path: Path) -> None:
    root = seed(tmp_path / "repo")
    (root / ".git" / "index").write_bytes(b"not an index")

    with isolated_environment(root) as env:
        result = git(root, "diff", "--cached", "--name-only", env=env, check=False)

    assert result.returncode != 0


def test_an_error_inside_the_block_passes_and_nothing_is_left(tmp_path: Path) -> None:
    root = seed(tmp_path / "repo")
    before = (root / ".git" / "index").stat().st_mtime_ns

    with pytest.raises(KeyError), isolated_environment(root) as env:
        private = Path(env["GIT_DIR"])
        assert (private / "index").stat().st_mtime_ns == before
        raise KeyError("caller")

    assert not private.exists()


def status(root: Path, env: dict[str, str] | None = None) -> bytes:
    return git(root, "status", "--porcelain", "-uall", *STATUS_OPTIONS, env=env).stdout


def test_a_submodule_status_runs_no_planted_program(tmp_path: Path) -> None:
    trap = Trap(tmp_path)
    root = own_config(trap)
    os.utime(root / "a.txt", (1, 1))
    trap.sprung()
    status(root)
    assert trap.sprung(), "control: plain status does not run the planted program"
    os.utime(root / "a.txt", (2, 2))

    with isolated_environment(root, submodule=True) as env:
        status(root, env=env)

    assert not trap.sprung()


def test_status_options_keep_git_out_of_a_nested_repository(tmp_path: Path) -> None:
    trap = Trap(tmp_path)
    root = seed(tmp_path / "outer")
    inner = seed(root / "inner")
    git(inner, "commit", "-qm", "c3")
    git(root, "add", "inner")
    git(root, "commit", "-qm", "gitlink")
    trap.arm(inner / ".git")
    os.utime(inner / "a.txt", (1, 1))
    trap.sprung()
    git(root, "status", "--porcelain")
    assert trap.sprung(), "control: plain status does not enter the nested repository"
    os.utime(inner / "a.txt", (2, 2))

    with isolated_environment(root, submodule=True) as env:
        status(root, env=env)

    assert not trap.sprung()


def mode_change(root: Path) -> None:
    git(root, "config", "core.filemode", "false")
    (root / "a.txt").chmod(0o755)


def excluded_file(root: Path) -> None:
    (root / ".git" / "info").mkdir(exist_ok=True)
    (root / ".git" / "info" / "exclude").write_text("local.log\n")
    (root / "local.log").write_text("x\n")


def with_crlf(root: Path, autocrlf: str) -> None:
    """Leaves a CRLF file that is clean under `autocrlf`, to be hashed again."""
    git(root, "config", "core.autocrlf", autocrlf)
    (root / "a.txt").write_bytes(b"staged\r\n")
    git(root, "add", "a.txt")
    os.utime(root / "a.txt", (1, 1))


def crlf_checkout(root: Path) -> None:
    with_crlf(root, "true")


def crlf_input(root: Path) -> None:
    with_crlf(root, "input")


def link_as_a_file(root: Path) -> None:
    os.symlink("a.txt", root / "link")
    git(root, "add", "link")
    git(root, "commit", "-qm", "link")
    (root / "link").unlink()
    (root / "link").write_text("a.txt")
    git(root, "config", "core.symlinks", "false")


@pytest.mark.parametrize("prepare", [
    nothing, mode_change, excluded_file, crlf_checkout, crlf_input, link_as_a_file,
], ids=lambda a: a.__name__)
def test_a_submodule_status_is_the_status_of_git(
        prepare: Callable[[Path], None], tmp_path: Path) -> None:
    root = seed(tmp_path / "sub")
    git(root, "commit", "-qm", "c3")
    prepare(root)
    plain = status(root)
    assert plain == b"", "control: git itself sees no change"
    # The status above recorded the file times; change them so content is read.
    for entry in root.iterdir():
        if entry.is_file() and not entry.is_symlink():
            os.utime(entry, (2, 2))

    with isolated_environment(root, submodule=True) as env:
        assert status(root, env=env) == plain


def test_a_submodule_status_takes_ignorecase_from_the_repository(tmp_path: Path) -> None:
    """A name that differs in case is judged as the repository says, not the disk."""
    root = seed(tmp_path / "sub")
    git(root, "commit", "-qm", "c3")
    git(root, "config", "core.ignorecase", "false")
    (root / "a.txt").rename(root / "A.txt")
    plain = status(root)
    assert b"?? A.txt" in plain

    with isolated_environment(root, submodule=True) as env:
        assert status(root, env=env) == plain


def test_a_global_fsmonitor_program_does_not_run(
        tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    trap = Trap(tmp_path)
    root = seed(tmp_path / "repo")
    global_config = tmp_path / "gitconfig"
    git(tmp_path, "config", "-f", str(global_config), "core.fsmonitor", str(trap.program))
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(global_config))
    git(root, "status", "--porcelain")
    assert trap.sprung(), "control: plain git does not run the global program"

    with isolated_environment(root) as env:
        git(root, "status", "--porcelain", env=env)

    assert not trap.sprung()


def test_a_submodule_query_ignores_the_repository_of_the_commit(
        tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    host, sub = seed(tmp_path / "host"), seed(tmp_path / "sub")
    (sub / "stray.txt").write_text("x\n")
    expected = status(sub)
    monkeypatch.setenv("GIT_DIR", str(host / ".git"))
    monkeypatch.setenv("GIT_INDEX_FILE", str(host / ".git" / "index"))

    with isolated_environment(sub, submodule=True) as env:
        assert status(sub, env=env) == expected


def test_a_submodule_without_its_own_repository_is_refused(tmp_path: Path) -> None:
    host = seed(tmp_path / "host")
    (host / ".agents").mkdir()

    with (pytest.raises(GitDataError, match="its own repository"),
          isolated_environment(host / ".agents", submodule=True)):
        pass
