"""Tests for `scripts/submodule_purity.py` `--ignored` anchor scanning.

Sprint 047 unit U23, paired with U17's `fix(` for `scripts/submodule_purity.py`.

U17 taught the script a second, narrowly-scoped scan: `ignored_anchors()` runs
`git status --porcelain --ignored=matching` restricted to exactly
`ANCHOR_PATHS` (`docs/active_state.json`, `.agent_state/`) — the two paths a
misrooted submodule-mode session can write straight into `.agents/` while
plain `git status --porcelain` (no `--ignored`) stays blind to them, because
they are gitignored by design (`agents.md §5 state_anchor`). `main()` gained a
`scan_ignored` parameter and a nucleus short-circuit: in nucleus mode
`--ignored` returns 0 immediately, because the nucleus's own anchor is
legitimately gitignored-but-present there.

Against `HEAD`'s `submodule_purity.py` (no `ANCHOR_PATHS`, no
`ignored_anchors()`, no `--ignored` flag, `main()` takes no arguments) the
nucleus-short-circuit and submodule-block cases below raise `TypeError` on the
unexpected `scan_ignored` keyword rather than returning an exit code — they
FAIL against HEAD and pass with U17 applied.

A real throwaway git repository is built under `tmp_path` for every case here
rather than a mocked `subprocess.run`: this is a git-behavior-correctness unit
(the exact `--ignored=matching` pathspec mode against a real `.gitignore`),
and a mock cannot catch a wrong flag reproducing the wrong git behaviour.
Skipped outright when `git` is not on `PATH`.

Sprint 066 unit S-05 (`KI-062-39`, `KI-066-2`) adds the cases of the section
"a real host": the script runs as a program from the `.agents` submodule of a
throwaway host repository, so no function of it is replaced.

invoked_by: Makefile verify via pytest tests/.
"""

from __future__ import annotations

import hashlib
import os
import shutil
import struct
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
import submodule_purity as sp

GIT_AVAILABLE = shutil.which("git") is not None

pytestmark = pytest.mark.skipif(not GIT_AVAILABLE, reason="git is not available on PATH")


def _run(args: list[str], cwd: Path) -> subprocess.CompletedProcess[str]:
    """Run a git command inside `cwd`, raising on a non-zero exit.

    Args:
        args: The full `git ...` argument vector.
        cwd: The repository directory to run it in.

    Returns:
        subprocess.CompletedProcess[str]: The completed process, text mode.
    """
    return subprocess.run(args, cwd=cwd, capture_output=True, text=True, check=True)


def _make_repo(root: Path) -> Path:
    """Initialize a throwaway git repo with a baseline commit and a `.gitignore`
    covering the anchor paths plus the other legitimately-ignored trees.

    Args:
        root: Directory to initialize as a git repository.

    Returns:
        Path: `root`, now a git repository with one commit.
    """
    _run(["git", "init", "-q"], root)
    _run(["git", "config", "user.email", "test@example.com"], root)
    _run(["git", "config", "user.name", "Test"], root)
    (root / ".gitignore").write_text(
        "docs/active_state.json\n"
        ".agent_state/\n"
        "venv_skillopt/\n"
        "graphify-out/\n"
        "memory/\n",
        encoding="utf-8",
    )
    (root / "README.md").write_text("# throwaway repo\n", encoding="utf-8")
    _run(["git", "add", "."], root)
    _run(["git", "commit", "-q", "-m", "baseline"], root)
    return root


def _write_anchor_file(repo: Path) -> None:
    """Write a gitignored `docs/active_state.json` into `repo`."""
    (repo / "docs").mkdir(exist_ok=True)
    (repo / "docs" / "active_state.json").write_text("{}", encoding="utf-8")


def _write_agent_state_dir(repo: Path) -> None:
    """Write a gitignored `.agent_state/` into `repo`."""
    (repo / ".agent_state").mkdir(exist_ok=True)
    (repo / ".agent_state" / "session.json").write_text("{}", encoding="utf-8")


def _write_both_anchors(repo: Path) -> None:
    """Write both stray anchor paths into `repo`."""
    _write_anchor_file(repo)
    _write_agent_state_dir(repo)


def test_ignored_scan_ignores_unrelated_ignored_trees(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Populated `venv_skillopt/`, `graphify-out/`, `memory/` beside a clean
    anchor state report nothing — `ANCHOR_PATHS` scopes the scan to exactly the
    two anchor paths, never the trees this check has no opinion on."""
    repo = _make_repo(tmp_path)
    (repo / "venv_skillopt" / "bin").mkdir(parents=True)
    (repo / "venv_skillopt" / "bin" / "python").write_text("x", encoding="utf-8")
    (repo / "graphify-out").mkdir()
    (repo / "graphify-out" / "graph.json").write_text("{}", encoding="utf-8")
    (repo / "memory").mkdir()
    (repo / "memory" / "note.md").write_text("x", encoding="utf-8")
    monkeypatch.setattr(sp, "agents_root", lambda: repo)

    assert sp.ignored_anchors() == []


@pytest.mark.parametrize(
    ("make_anchors", "expected_substrings"),
    [
        (_write_anchor_file, ("docs/active_state.json",)),
        (_write_agent_state_dir, (".agent_state/",)),
        (_write_both_anchors, ("docs/active_state.json", ".agent_state/")),
    ],
    ids=["anchor-file-alone", "agent-state-dir-alone", "both-anchors-together"],
)
def test_ignored_anchors_detects_stray_anchor_paths(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    make_anchors: Callable[[Path], None],
    expected_substrings: tuple[str, ...],
) -> None:
    """`ignored_anchors()` reports the anchor file alone, the anchor directory
    alone, and both together."""
    repo = _make_repo(tmp_path)
    make_anchors(repo)
    monkeypatch.setattr(sp, "agents_root", lambda: repo)

    found = sp.ignored_anchors()

    assert len(found) == len(expected_substrings)
    joined = " ".join(found)
    for substring in expected_substrings:
        assert substring in joined


def test_plain_scan_still_reports_modified_tracked_file(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """Without `--ignored`, a modified tracked file inside the fake `.agents`
    dir is still reported — the existing `porcelain()`/`classify()`/`report()`
    path is byte-for-byte unchanged by the new anchor scan."""
    repo = _make_repo(tmp_path)
    (repo / "framework.py").write_text("value = 1\n", encoding="utf-8")
    _run(["git", "add", "framework.py"], repo)
    _run(["git", "commit", "-q", "-m", "add framework file"], repo)
    (repo / "framework.py").write_text("value = 2\n", encoding="utf-8")
    monkeypatch.setattr(sp, "agents_root", lambda: repo)
    monkeypatch.setattr(sp, "is_nucleus", lambda: False)

    exit_code = sp.main()
    captured = capsys.readouterr()

    assert exit_code == 2
    assert "framework.py" in captured.err


def test_plain_scan_exits_zero_when_clean(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Without `--ignored`, a clean fake `.agents` dir still exits 0."""
    repo = _make_repo(tmp_path)
    monkeypatch.setattr(sp, "agents_root", lambda: repo)
    monkeypatch.setattr(sp, "is_nucleus", lambda: False)

    assert sp.main() == 0


def test_ignored_scan_short_circuits_in_nucleus_mode(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """`--ignored` in nucleus mode returns 0 immediately even with the
    nucleus's own anchor files present on disk. Fails against HEAD: `main()`
    there takes no `scan_ignored` argument at all."""
    repo = _make_repo(tmp_path)
    _write_both_anchors(repo)
    monkeypatch.setattr(sp, "agents_root", lambda: repo)
    monkeypatch.setattr(sp, "is_nucleus", lambda: True)

    assert sp.main(scan_ignored=True) == 0


def test_ignored_scan_blocks_in_submodule_mode_with_stray_anchor(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """`--ignored` in submodule mode with a stray gitignored anchor exits 2
    and names the anchor path. Fails against HEAD: the feature is absent."""
    repo = _make_repo(tmp_path)
    _write_anchor_file(repo)
    monkeypatch.setattr(sp, "agents_root", lambda: repo)
    monkeypatch.setattr(sp, "is_nucleus", lambda: False)

    exit_code = sp.main(scan_ignored=True)
    captured = capsys.readouterr()

    assert exit_code == 2
    assert "docs/active_state.json" in captured.err


def test_parse_args_defaults_ignored_false() -> None:
    """Default CLI parsing carries `ignored=False`."""
    args = sp._parse_args([])

    assert args.ignored is False


def test_parse_args_ignored_flag_sets_true() -> None:
    """`--ignored` on the command line sets `ignored=True`."""
    args = sp._parse_args(["--ignored"])

    assert args.ignored is True


# --- a real host with the framework as a submodule ----------------------

ROOT = SCRIPTS.parent
FRAMEWORK_FILES = (
    "scripts/submodule_purity.py", "scripts/_mode.py", "scripts/_root.py",
    "hooks/__init__.py", "hooks/git_data.py",
)
# git's `-c` option that lets a submodule be added from a local path.
LOCAL_SUBMODULE = ("-c", "protocol.file.allow=always")


@pytest.fixture
def git_env(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Keeps the configuration and repository variables of the machine out."""
    for key in [k for k in os.environ
                if k.startswith("GIT_") or k in ("XDG_CONFIG_HOME", "PYTHONPATH")]:
        monkeypatch.delenv(key)
    monkeypatch.setenv("HOME", str(tmp_path / "home"))
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    for who in ("AUTHOR", "COMMITTER"):
        monkeypatch.setenv(f"GIT_{who}_NAME", "t")
        monkeypatch.setenv(f"GIT_{who}_EMAIL", "t@example.invalid")


def _git(cwd: Path, *args: str) -> str:
    """Runs git in `cwd` and returns what it prints."""
    return _run(["git", *args], cwd).stdout


def _framework_repo(directory: Path) -> Path:
    """Creates a repository that holds the script and what it imports."""
    for name in FRAMEWORK_FILES:
        (directory / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(ROOT / name, directory / name)
    (directory / "README.md").write_text("one\ntwo\n", encoding="utf-8")
    (directory / "sub").mkdir()
    (directory / "sub" / "kept.txt").write_text("kept\n", encoding="utf-8")
    (directory / "link").symlink_to("README.md")
    (directory / ".gitignore").write_text(
        "__pycache__/\ndocs/active_state.json\n.agent_state/\n", encoding="utf-8")
    _git(directory, "init", "-q", "-b", "main")
    _git(directory, "add", "-A")
    _git(directory, "commit", "-qm", "framework")
    return directory


def _host(tmp_path: Path, framework: Path) -> Path:
    """Creates a host repository with `framework` checked out at `.agents`."""
    host = tmp_path / "host"
    host.mkdir()
    _git(host, "init", "-q", "-b", "main")
    _git(host, *LOCAL_SUBMODULE, "submodule", "add", "-q", str(framework), ".agents")
    _git(host, "commit", "-qm", "host")
    return host


@pytest.fixture
def host(tmp_path: Path, git_env: None) -> Path:
    return _host(tmp_path, _framework_repo(tmp_path / "framework"))


def _purity(host: Path, *args: str, **env: str) -> subprocess.CompletedProcess[str]:
    """Runs the script of the host's submodule."""
    script = host / ".agents" / "scripts" / "submodule_purity.py"
    return subprocess.run([sys.executable, "-B", str(script), *args], cwd=host,
                          env={**os.environ, **env}, capture_output=True, text=True,
                          check=False)


def _private_dir(host: Path) -> Path:
    """The git directory of the host's submodule."""
    return host / ".git" / "modules" / ".agents"


def _trap(tmp_path: Path) -> tuple[Path, Path]:
    """A program that leaves a trace when it runs, and the trace."""
    trace = tmp_path / "RAN"
    program = tmp_path / "trap.sh"
    program.write_text(f'#!/bin/sh\necho x >> "{trace}"\n', encoding="utf-8")
    program.chmod(0o755)
    return program, trace


@pytest.mark.parametrize("flags", [(), ("--ignored",)], ids=["default", "ignored"])
def test_a_program_of_the_submodule_configuration_does_not_run(
        host: Path, tmp_path: Path, flags: tuple[str, ...]) -> None:
    program, trace = _trap(tmp_path)
    _git(host / ".agents", "config", "core.fsmonitor", str(program))
    _git(host / ".agents", "status", "--porcelain")
    assert trace.exists(), "control: plain git does not run the planted program"
    trace.unlink()

    result = _purity(host, *flags)

    assert result.returncode == 0, result.stderr
    assert not trace.exists()


def test_a_program_of_a_nested_submodule_does_not_run(tmp_path: Path, git_env: None) -> None:
    host = _nested_host(tmp_path)
    program, trace = _trap(tmp_path)
    _git(host / ".agents" / "nested", "config", "core.fsmonitor", str(program))
    _git(host / ".agents", "status", "--porcelain")
    assert trace.exists(), "control: plain git does not run the planted program"
    trace.unlink()

    result = _purity(host)

    assert result.returncode == 0, result.stderr
    assert not trace.exists()


def _nested_host(tmp_path: Path) -> Path:
    """A host whose `.agents` holds a checked-out submodule, `nested`."""
    inner = tmp_path / "inner"
    inner.mkdir()
    _git(inner, "init", "-q", "-b", "main")
    (inner / "inner.txt").write_text("inner\n", encoding="utf-8")
    _git(inner, "add", "-A")
    _git(inner, "commit", "-qm", "inner")
    framework = _framework_repo(tmp_path / "framework")
    _git(framework, *LOCAL_SUBMODULE, "submodule", "add", "-q", str(inner), "nested")
    _git(framework, "commit", "-qm", "nested")
    host = _host(tmp_path, framework)
    _git(host / ".agents", *LOCAL_SUBMODULE, "submodule", "update", "-q", "--init")
    return host


@pytest.mark.parametrize("name", ["inner.txt", "added.txt"])
def test_content_inside_a_nested_submodule_is_reported(
        tmp_path: Path, git_env: None, name: str) -> None:
    """`STATUS_OPTIONS` alone would hide it."""
    host = _nested_host(tmp_path)
    assert _purity(host).returncode == 0
    (host / ".agents" / "nested" / name).write_text("changed\n", encoding="utf-8")

    result = _purity(host)

    assert result.returncode == 2
    assert "nested" in result.stderr


def _break_config(host: Path) -> dict[str, str]:
    with (_private_dir(host) / "config").open("a", encoding="utf-8") as config:
        config.write("[broken\n")
    return {}


def _break_index(host: Path) -> dict[str, str]:
    (_private_dir(host) / "index").write_bytes(b"not an index")
    return {}


def _remove_git_file(host: Path) -> dict[str, str]:
    (host / ".agents" / ".git").unlink()
    return {}


def _hide_git(host: Path) -> dict[str, str]:
    return {"PATH": str(host)}


@pytest.mark.parametrize("flags", [(), ("--ignored",)], ids=["default", "ignored"])
@pytest.mark.parametrize("damage", [_break_config, _break_index, _remove_git_file, _hide_git],
                         ids=lambda d: d.__name__.lstrip("_"))
def test_a_check_that_cannot_judge_exits_2_and_never_says_clean(
        host: Path, damage: Callable[[Path], dict[str, str]],
        flags: tuple[str, ...]) -> None:
    (host / ".agents" / "stray.md").write_text("x", encoding="utf-8")
    env = damage(host)

    result = _purity(host, *flags, **env)

    assert result.returncode == 2, result.stdout + result.stderr
    assert "could not judge" in result.stderr
    assert "clean" not in result.stdout


def _filemode(submodule: Path) -> tuple[str, str]:
    (submodule / "README.md").chmod(0o755)
    return "core.filemode", "false"


def _ignorecase(submodule: Path) -> tuple[str, str]:
    if not (submodule / "readme.md").exists():
        pytest.skip("the file system tells upper case from lower case")
    (submodule / "README.md").rename(submodule / "readme.md")
    return "core.ignorecase", "true"


def _symlinks(submodule: Path) -> tuple[str, str]:
    (submodule / "link").unlink()
    (submodule / "link").write_text("README.md", encoding="utf-8")
    return "core.symlinks", "false"


def _autocrlf(submodule: Path) -> tuple[str, str]:
    (submodule / "README.md").unlink()
    _git(submodule, "-c", "core.autocrlf=true", "checkout", "--", "README.md")
    assert b"\r\n" in (submodule / "README.md").read_bytes()
    # A new time makes git compare the content, not the cached stat.
    os.utime(submodule / "README.md", (1_000_000_000, 1_000_000_000))
    return "core.autocrlf", "true"


@pytest.mark.parametrize("prepare", [_filemode, _ignorecase, _symlinks, _autocrlf],
                         ids=lambda p: p.__name__.lstrip("_"))
def test_a_work_tree_setting_of_the_submodule_still_applies(
        host: Path, prepare: Callable[[Path], tuple[str, str]]) -> None:
    submodule = host / ".agents"
    key, value = prepare(submodule)
    default = {"true": "false", "false": "true"}[value]
    assert _git(submodule, "-c", f"{key}={default}", "status", "--porcelain"), (
        "control: the file looks changed only with the other value")
    _git(submodule, "config", key, value)

    result = _purity(host)

    assert result.returncode == 0, result.stderr


def test_info_exclude_of_the_submodule_still_applies(host: Path) -> None:
    (host / ".agents" / "local.txt").write_text("x", encoding="utf-8")
    assert _purity(host).returncode == 2
    (_private_dir(host) / "info" / "exclude").write_text("local.txt\n", encoding="utf-8")

    result = _purity(host)

    assert result.returncode == 0, result.stderr


def test_a_global_excludes_file_still_applies(host: Path, tmp_path: Path) -> None:
    excludes = tmp_path / "excludes"
    excludes.write_text("private.txt\n", encoding="utf-8")
    config = tmp_path / "gitconfig"
    config.write_text(f"[core]\n\texcludesFile = {excludes}\n", encoding="utf-8")
    env = {"GIT_CONFIG_GLOBAL": str(config)}
    (host / ".agents" / "private.txt").write_text("x", encoding="utf-8")

    clean = _purity(host, "--ignored", **env)
    _write_anchor_file(host / ".agents")
    stray = _purity(host, "--ignored", **env)

    assert clean.returncode == 0, clean.stderr
    assert stray.returncode == 2
    assert "docs/active_state.json" in stray.stderr
    assert "private.txt" not in stray.stderr


@pytest.mark.parametrize("bits", [
    ("--assume-unchanged",), ("--skip-worktree",),
    ("--assume-unchanged", "--skip-worktree"),
], ids=["assume-unchanged", "skip-worktree", "both"])
def test_an_index_bit_does_not_hide_a_modified_file(
        host: Path, bits: tuple[str, ...]) -> None:
    submodule = host / ".agents"
    for bit in bits:
        _git(submodule, "update-index", bit, "README.md")
    (submodule / "README.md").write_text("edited\n", encoding="utf-8")
    assert _git(submodule, "status", "--porcelain") == "", "control: plain git sees it"

    result = _purity(host)

    assert result.returncode == 2
    assert "README.md" in result.stderr
    index_tags = _git(submodule, "ls-files", "-v", "README.md")
    assert not index_tags.startswith("H"), "the check changed the real index"


@pytest.mark.parametrize("bit", ["--assume-unchanged", "--skip-worktree"])
def test_an_index_bit_on_an_unchanged_file_is_clean(host: Path, bit: str) -> None:
    _git(host / ".agents", "update-index", bit, "README.md")

    result = _purity(host)

    assert result.returncode == 0, result.stderr


def test_a_sparse_checkout_of_the_submodule_is_clean(host: Path) -> None:
    submodule = host / ".agents"
    _git(submodule, "sparse-checkout", "set", "scripts", "hooks")
    assert not (submodule / "sub" / "kept.txt").exists()

    result = _purity(host)

    assert result.returncode == 0, result.stdout + result.stderr


def _stat_bytes(path: Path) -> bytes:
    """The stat data of `path` as an index stores it."""
    info = path.lstat()
    values = (info.st_ctime_ns // 10**9, info.st_ctime_ns % 10**9,
              info.st_mtime_ns // 10**9, info.st_mtime_ns % 10**9,
              info.st_dev, info.st_ino, info.st_uid, info.st_gid, info.st_size)
    return struct.pack(">9I", *(value & 0xFFFFFFFF for value in values))


def test_a_forged_untracked_cache_does_not_hide_an_added_file(host: Path) -> None:
    submodule = host / ".agents"
    directory = submodule / "sub"
    os.utime(directory, (1_000_000_000, 1_000_000_000))
    _git(submodule, "config", "core.untrackedCache", "true")
    # git uses a cache only for the listing it was built for, here `-uall`.
    _git(submodule, "config", "status.showUntrackedFiles", "all")
    _git(submodule, "status", "--porcelain")
    _git(submodule, "status", "--porcelain")
    before = _stat_bytes(directory)
    (directory / "added.txt").write_text("x", encoding="utf-8")
    index = _private_dir(host) / "index"
    body = index.read_bytes()[:-20]
    assert before in body, "the untracked cache holds no entry for the directory"
    body = body.replace(before, _stat_bytes(directory))
    index.write_bytes(body + hashlib.sha1(body).digest())
    # A later index keeps git from treating the directory as changed in the
    # same second.
    later = directory.stat().st_mtime + 10
    os.utime(index, (later, later))
    assert _git(submodule, "status", "--porcelain") == "", "control: the forgery fails"

    result = _purity(host)

    assert result.returncode == 2
    assert "sub/added.txt" in result.stderr


def test_a_native_pre_commit_does_not_query_the_index_of_the_host(host: Path) -> None:
    """git gives a native hook the `GIT_INDEX_FILE` of the commit."""
    hook = host / ".git" / "hooks" / "pre-commit"
    hook.write_text(f'#!/bin/sh\nexec "{sys.executable}" -B '
                    '.agents/scripts/submodule_purity.py\n', encoding="utf-8")
    hook.chmod(0o755)
    (host / "app.txt").write_text("app\n", encoding="utf-8")
    _git(host, "add", "app.txt")

    result = subprocess.run(["git", "commit", "-qm", "app"], cwd=host,
                            capture_output=True, text=True, check=False)

    assert result.returncode == 0, result.stdout + result.stderr


def test_a_hooks_package_of_the_host_is_not_imported(host: Path, tmp_path: Path) -> None:
    trace = tmp_path / "IMPORTED"
    (host / "hooks").mkdir()
    (host / "hooks" / "__init__.py").write_text(
        f"open({str(trace)!r}, 'w').close()\n", encoding="utf-8")
    shutil.copy(host / "hooks" / "__init__.py", host / "hooks" / "git_data.py")
    subprocess.run([sys.executable, "-B", "-c", "import hooks"], check=True,
                   env={**os.environ, "PYTHONPATH": str(host)}, cwd=tmp_path)
    assert trace.exists(), "control: PYTHONPATH does not reach the host package"
    trace.unlink()

    result = _purity(host, PYTHONPATH=str(host))

    assert result.returncode == 0, result.stderr
    assert not trace.exists()
