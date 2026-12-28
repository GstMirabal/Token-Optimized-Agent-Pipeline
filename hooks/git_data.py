"""Query a repository through a private git directory without its configuration.

The hooks run outside the agent sandbox, and the agent can plant git files: a
`core.fsmonitor` or another program named by the repository configuration, a
`.git`, a `.git/commondir` or a bare layout at the root (`KI-062-39`). A query
run with the environment of `isolated_environment` reads the index and the
objects of the repository as data: the git directory it uses is a new one, so
no setting of the repository configuration reaches the query.

The global and system configuration and the `GIT_CONFIG*` variables of the
caller still apply, and a program they name can still run. The queries set
`core.fsmonitor` to `false`, but a value of `core.fsmonitor` in
`GIT_CONFIG_PARAMETERS`, which `git -c` writes, replaces that `false`, so its
program runs.

The isolated queries read no other repository setting, no ref other than the
current branch, no `info/attributes`, no replace ref, no graft and no global
`includeIf gitdir:`, so their output can differ from git's. A blob absent from
a partial clone makes the query fail: no remote is configured to fetch it.

A query still opens a submodule of the work tree with that submodule's own
configuration when it compares the work tree (`git status`, `git diff` without
`--cached`). A caller of `git status` adds `STATUS_OPTIONS`.

invoked_by: hooks/on_commit.py, scripts/submodule_purity.py.

Usage:
    with isolated_environment(root) as env:
        subprocess.run(["git", ...], cwd=root, env=env, ...)
"""

from __future__ import annotations

import os
import shutil
import stat
import subprocess
import tempfile
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import NamedTuple

# Keeps `git status` out of the work tree of a submodule, where git would start
# a child that reads the submodule's own configuration.
STATUS_OPTIONS = ("--ignore-submodules=dirty",)

# The work tree settings a `git status` needs to judge files as git does, with
# git's default for a repository that does not set them.
BOOLEAN_DEFAULTS = (
    ("core.filemode", "true"),
    ("core.ignorecase", "false"),
    ("core.symlinks", "true"),
)
# `core.fsmonitor=false` also keeps a global `true` from starting a daemon for
# the temporary git directory.
FIXED_SETTINGS = (
    ("core.bare", "false"),
    ("core.precomposeUnicode", "false"),
    ("core.hooksPath", os.devnull),
    ("core.fsmonitor", "false"),
)


class GitDataError(RuntimeError):
    """The isolated environment cannot be built; no answer may be assumed."""


class _Repository(NamedTuple):
    """Where git says the parts of one repository are."""

    top: str
    git_dir: Path
    common_dir: Path
    index: Path
    objects: str
    exclude: Path
    object_format: str
    head: str
    branch: str


def _run(args: tuple[str, ...], env: dict[str, str],
         cwd: str | Path) -> subprocess.CompletedProcess[bytes]:
    """Runs git and returns the result, whatever its exit code.

    Raises:
        OSError: git cannot be started.
    """
    return subprocess.run(["git", *args], cwd=cwd, env=env, capture_output=True, check=False)


def _failure(args: tuple[str, ...], result: subprocess.CompletedProcess[bytes]) -> GitDataError:
    """Describes a git call that failed."""
    error = result.stderr.decode("utf-8", errors="replace").strip()
    return GitDataError(f"git {' '.join(args)} exited {result.returncode}: {error}")


def _value(cwd: str | Path, env: dict[str, str], *args: str,
           may_be_absent: bool = False) -> str:
    """Returns the one value a git query prints.

    Args:
        cwd: Directory the query runs in.
        env: Environment of the query.
        *args: Arguments of git.
        may_be_absent: Whether exit 1, git's "no such value", gives "".

    Returns:
        The value without its final line feed.

    Raises:
        GitDataError: git failed, or the value holds a line feed.
        OSError: git cannot be started.
    """
    result = _run(args, env, cwd)
    if result.returncode == 1 and may_be_absent:
        return ""
    if result.returncode != 0:
        raise _failure(args, result)
    value = os.fsdecode(result.stdout).removesuffix("\n")
    if "\n" in value:
        raise GitDataError(f"git {' '.join(args)} gave a value that holds a line feed")
    return value


def _discovery_environment(submodule: bool) -> dict[str, str]:
    """Returns the environment of the queries on the real repository.

    Args:
        submodule: Whether the repository queried is not the one of the commit,
            so the inherited `GIT_DIR`, `GIT_INDEX_FILE` and the like name
            another repository and are dropped.

    Returns:
        A copy of the process environment.
    """
    if not submodule:
        return dict(os.environ)
    return {key: value for key, value in os.environ.items()
            if not key.startswith("GIT_") or key.startswith("GIT_CONFIG")}


def _locate(root: str | Path, env: dict[str, str]) -> _Repository:
    """Asks git, one call per value, where the repository of `root` is.

    These calls read the repository configuration. None of them reads the index
    or writes a ref, so none starts a program that the configuration names.

    Raises:
        GitDataError: A query failed or gave a value with a line feed.
        OSError: git cannot be started.
    """
    def path(*args: str) -> str:
        return _value(root, env, "rev-parse", "--path-format=absolute", *args)

    return _Repository(
        top=path("--show-toplevel"),
        git_dir=Path(path("--git-dir")),
        common_dir=Path(path("--git-common-dir")),
        index=Path(path("--git-path", "index")),
        objects=path("--git-path", "objects"),
        exclude=Path(path("--git-path", "info/exclude")),
        object_format=_value(root, env, "rev-parse", "--show-object-format"),
        head=_value(root, env, "rev-parse", "--verify", "--quiet", "HEAD", may_be_absent=True),
        branch=_value(root, env, "symbolic-ref", "--quiet", "HEAD", may_be_absent=True),
    )


def _worktree_settings(root: str | Path, env: dict[str, str]) -> list[tuple[str, str]]:
    """Reads the settings that decide whether a work tree file has changed.

    Raises:
        GitDataError: A value cannot be read or is not one git accepts.
        OSError: git cannot be started.
    """
    def get(*args: str) -> str:
        return _value(root, env, "config", *args, may_be_absent=True)

    settings = [(key, get("--type=bool", "--get", key) or default)
                for key, default in BOOLEAN_DEFAULTS]
    # `core.autocrlf` is a boolean or the word `input`; a key without a value
    # is true, which only the typed read tells.
    raw = _run(("config", "--get", "core.autocrlf"), env, root)
    if raw.returncode == 1:
        return settings
    if raw.stdout.strip().lower() == b"input":
        return [*settings, ("core.autocrlf", "input")]
    return [*settings, ("core.autocrlf", get("--type=bool", "--get", "core.autocrlf"))]


def _isolated_variables(base: dict[str, str], repository: _Repository, private: Path,
                        settings: list[tuple[str, str]]) -> dict[str, str]:
    """Returns the environment that points git at the private git directory.

    Every inherited `GIT_*` variable is dropped, except `GIT_CONFIG*` and the
    alternate object directories.

    Raises:
        ValueError: The inherited `GIT_CONFIG_COUNT` is not a number.
    """
    env = {key: value for key, value in base.items()
           if not key.startswith("GIT_") or key.startswith("GIT_CONFIG")
           or key == "GIT_ALTERNATE_OBJECT_DIRECTORIES"}
    first = int(env.get("GIT_CONFIG_COUNT") or 0)
    every = [*FIXED_SETTINGS, *settings]
    for number, (key, value) in enumerate(every, start=first):
        env[f"GIT_CONFIG_KEY_{number}"] = key
        env[f"GIT_CONFIG_VALUE_{number}"] = value
    env["GIT_CONFIG_COUNT"] = str(first + len(every))
    env["GIT_DIR"] = str(private)
    env["GIT_WORK_TREE"] = repository.top
    env["GIT_OBJECT_DIRECTORY"] = repository.objects
    # A `git init` whose default is reftable would ignore the refs written here.
    env["GIT_DEFAULT_REF_FORMAT"] = "files"
    return env


def _copy_if_present(source: Path, target: Path) -> None:
    """Copies a regular file and its modification time; an absent one is skipped.

    git compares the time of the index with the time of each file to find a
    change made in the same instant, so a newer copy could hide that change.

    Raises:
        GitDataError: The source is not a regular file.
        OSError: The file cannot be read or written.
    """
    try:
        info = source.stat()
    except FileNotFoundError:
        return
    if not stat.S_ISREG(info.st_mode):
        raise GitDataError(f"{source.name}: not a regular file")
    shutil.copyfile(source, target)
    os.utime(target, ns=(info.st_atime_ns, info.st_mtime_ns))


def _create(repository: _Repository, private: Path, env: dict[str, str]) -> None:
    """Creates the private git directory and copies the index into it.

    Raises:
        GitDataError: git failed, or a file to copy is not a regular file.
        OSError: A file cannot be copied or git cannot be started.
    """
    init = ("init", "-q", "--bare", "--template=",
            f"--object-format={repository.object_format}", str(private))
    plain = {key: value for key, value in env.items()
             if key not in ("GIT_DIR", "GIT_WORK_TREE", "GIT_OBJECT_DIRECTORY")}
    result = _run(init, plain, private.parent)
    if result.returncode != 0:
        raise _failure(init, result)
    _copy_if_present(repository.common_dir / "shallow", private / "shallow")
    for shared in repository.git_dir.glob("sharedindex.*"):
        _copy_if_present(shared, private / shared.name)
    _copy_if_present(repository.index, private / "index")


def _write_refs(repository: _Repository, private: Path, env: dict[str, str]) -> None:
    """Gives the private git directory the current branch and commit.

    Raises:
        GitDataError: git cannot write them.
        OSError: git cannot be started.
    """
    calls = []
    if repository.branch:
        calls.append(("symbolic-ref", "HEAD", repository.branch))
    if repository.head:
        ref = repository.branch or "HEAD"
        calls.append(("update-ref", "--no-deref", ref, repository.head))
    for args in calls:
        result = _run(args, env, private.parent)
        if result.returncode != 0:
            raise _failure(args, result)


def _build(root: str | Path, private: Path, submodule: bool) -> dict[str, str]:
    """Builds the private git directory of `root` and its environment."""
    base = _discovery_environment(submodule)
    repository = _locate(root, base)
    settings = []
    if submodule:
        # Without a `.git` of its own, git answers with the enclosing repository.
        if not os.path.samefile(repository.top, root):
            raise GitDataError(f"{root} is not the top of its own repository")
        settings = _worktree_settings(root, base)
    env = _isolated_variables(base, repository, private, settings)
    _create(repository, private, env)
    if submodule:
        (private / "info").mkdir(exist_ok=True)
        _copy_if_present(repository.exclude, private / "info" / "exclude")
    _write_refs(repository, private, env)
    return env


@contextmanager
def isolated_environment(root: str | Path = ".",
                         submodule: bool = False) -> Iterator[dict[str, str]]:
    """Yields the environment in which git does not read the repository settings.

    Run each query with this environment and with `root`, or a directory of the
    same work tree, as the working directory. The environment holds a snapshot
    of the index, the branch and the commit; it is valid inside the block only.

    Args:
        root: A directory of the work tree to query.
        submodule: False for the repository being committed: the inherited
            `GIT_DIR` and `GIT_INDEX_FILE` apply, so `git commit -a` and a
            partial commit show their own index. True for a `git status` of a
            submodule: the inherited repository variables are dropped, `root`
            must be the top of its own work tree, the settings
            `core.filemode`, `core.ignorecase`, `core.symlinks` and
            `core.autocrlf` are taken from the repository, and its
            `info/exclude` is copied.

    Yields:
        The environment for `subprocess.run`.

    Raises:
        GitDataError: A step failed, git cannot be started included. A caller
            must refuse on it and never read it as "nothing to report". Errors
            raised inside the block pass through unchanged; a query that fails
            there is the caller's to detect by its exit code.
    """
    try:
        holder = tempfile.TemporaryDirectory(prefix="git-data-")
    except OSError as exc:
        raise GitDataError(f"no temporary directory: {exc}") from exc
    with holder as directory:
        try:
            env = _build(root, Path(directory) / "git", submodule)
        except (OSError, ValueError) as exc:
            raise GitDataError(f"cannot isolate the repository: {exc}") from exc
        yield env
