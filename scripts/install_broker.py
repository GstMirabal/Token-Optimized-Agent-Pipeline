"""Install the GitHub broker from a signed tag or a `main` commit (ADR-0025 D5).

The human runs this script from a fresh clone that the sandbox cannot write, never
from the checkout an agent works in (H-011; section 3.5 of the guide named in
`invoked_by:`). It copies `scripts/github_broker.py` out of git
history (`git cat-file blob <commit>^{commit}:scripts/github_broker.py`), never
from the working tree (`RA-19` (3)).

What is written is read from the commit that was accepted (`D24`,
`KI-066-33`). For both flags `objects_intact` of `scripts/sync_agents_pin.py`
(`git fsck`) must pass first, so a stored object that differs from its id is
refused. For `--tag` the commit is the one `verified_commit` of that module
returns: an annotated tag object that names the requested version, signed by a
key listed in `config/allowed_signers` as committed at HEAD. The files are read
by that commit id, never by the tag name. The first bootstrap has no signed tag
yet, so `--commit` accepts a full 40-hex SHA that is an ancestor of (or equal
to) the local `main` ref; no signature is checked for it. Every git call runs
with replacement refs, the commit-graph file, the multi-pack index and the
graft file off, and the calls of this script also with hooks and fsmonitor off.
No call downloads an object that a partial clone lacks (`GIT_NO_LAZY_FETCH`,
`D27`, `KI-066-44`): an install from a partial clone is refused when a needed
object is missing; one that lacks no needed object installs. A git older than
2.45 may ignore the variable.

Accepted limit: whoever can rewrite the whole repository, the installed commit
included, can still deceive the check. For `--commit` that includes moving
`refs/heads/main`.

The destination is `$AGENTS_BROKER_HOME`, or `~/.config/agents-broker` when
unset (the same rule as `scripts/github_broker.py`). Only `github_broker.py` is
written there; `keys/` and `config.json` are never touched.

The same run installs the graph server with its import closure
(`graph_mcp.py`, `graph_query.py`, `graph_battery.py`,
`graph_first_guard.py`, `_root.py`), read from
the same ref, flat (no `scripts/` subdirectory) into `$AGENTS_GRAPH_HOME`, or
`~/.config/agents-graph` when unset. Every source is read before any file is
written. On success the script prints the user-scope registration command for
the human to run; it never runs `claude mcp add`. The command passes `--root`
because `agents_root()` of an installed copy does not point at the repository.

invoked_by: docs/guides/GITHUB_BROKER_SETUP_GUIDE.md

Usage:
    python3 scripts/install_broker.py --tag vX.Y.Z
    python3 scripts/install_broker.py --commit <40-hex sha>

Exit codes:
    0 - the files were installed; one line names the source ref and destination,
        then the registration command is printed
    2 - bad arguments, a failed `git fsck`, a tag that is not accepted, a
        commit not on `main`, a git failure or timeout, or an unreadable source
        file: nothing is written. A write failure also exits 2; each file is
        replaced atomically, but files already replaced stay (fail closed)
"""

from __future__ import annotations

import argparse
import contextlib
import os
import re
import shlex
import subprocess
import sys
import tempfile
from collections.abc import Iterator
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _root import agents_root
from sync_agents_pin import (
    NO_PROGRAMS,
    NO_SHORTCUTS,
    objects_intact,
    verified_commit,
)

SOURCE_PATH = "scripts/github_broker.py"
TARGET_NAME = "github_broker.py"
GRAPH_SOURCES = (
    "scripts/graph_mcp.py",
    "scripts/graph_query.py",
    "scripts/graph_battery.py",
    "scripts/graph_first_guard.py",
    "scripts/_root.py",
)
GRAPH_SERVER_NAME = "agents-graph"  # equals SERVER_NAME of scripts/graph_mcp.py
TAG_RE = re.compile(r"^v\d+\.\d+\.\d+$")
SHA_RE = re.compile(r"^[0-9a-f]{40}$")
GIT_TIMEOUT_S = 30


def broker_home() -> Path:
    """Return the broker install directory.

    Returns:
        Path: `$AGENTS_BROKER_HOME`, or `~/.config/agents-broker` when unset.
    """
    override = os.environ.get("AGENTS_BROKER_HOME")
    return Path(override) if override else Path.home() / ".config" / "agents-broker"


def graph_home() -> Path:
    """Return the graph server install directory.

    Returns:
        Path: `$AGENTS_GRAPH_HOME`, or `~/.config/agents-graph` when unset.
    """
    override = os.environ.get("AGENTS_GRAPH_HOME")
    return Path(override) if override else Path.home() / ".config" / "agents-graph"


def fail(reason: str) -> int:
    """Print a one-line reason on stderr.

    Args:
        reason: Why the installation was refused.

    Returns:
        int: Always 2.
    """
    print(f"[install_broker] {reason}", file=sys.stderr)
    return 2


@contextlib.contextmanager
def literal_objects() -> Iterator[None]:
    """Make every git call in the block answer from the stored objects.

    Sets the process environment, so it also reaches the git calls of
    `scripts/sync_agents_pin.py`. The previous environment is restored on exit.

    Yields:
        None: Replacement refs, grafts, commit-graph and multi-pack index off.
    """
    saved = os.environ.copy()
    count = int(saved.get("GIT_CONFIG_COUNT", "0"))
    settings = [item.split("=", 1) for item in NO_SHORTCUTS if item != "-c"]
    for index, (key, value) in enumerate(settings, start=count):
        os.environ[f"GIT_CONFIG_KEY_{index}"] = key
        os.environ[f"GIT_CONFIG_VALUE_{index}"] = value
    os.environ["GIT_CONFIG_COUNT"] = str(count + len(settings))
    os.environ["GIT_NO_REPLACE_OBJECTS"] = "1"
    os.environ["GIT_GRAFT_FILE"] = os.devnull
    os.environ["GIT_NO_LAZY_FETCH"] = "1"  # a download runs programs of its own
    try:
        yield
    finally:
        os.environ.clear()
        os.environ.update(saved)


def run_git(root: Path, args: list[str]) -> subprocess.CompletedProcess[bytes]:
    """Run git in `root` on the stored objects; does not raise on non-zero exit.

    Prompts, replacement refs, grafts, commit-graph, multi-pack index, hooks and
    fsmonitor are off.

    Args:
        root: Repository root.
        args: Arguments after `git`.

    Returns:
        subprocess.CompletedProcess[bytes]: Raw stdout and stderr.
    """
    env = os.environ.copy()
    env["GIT_TERMINAL_PROMPT"] = "0"
    env["GIT_NO_REPLACE_OBJECTS"] = "1"
    env["GIT_GRAFT_FILE"] = os.devnull
    return subprocess.run(
        ["git", *NO_PROGRAMS, *NO_SHORTCUTS, *args],
        cwd=root,
        capture_output=True,
        timeout=GIT_TIMEOUT_S,
        env=env,
        check=False,
    )


def commit_on_main(root: Path, sha: str) -> bool:
    """Tell whether `sha` is an ancestor of (or equal to) the local `main` ref.

    Args:
        root: Repository root.
        sha: Full 40-hex commit id.

    Returns:
        bool: True only when git exited 0.
    """
    args = ["merge-base", "--is-ancestor", f"{sha}^{{commit}}", "refs/heads/main"]
    return run_git(root, args).returncode == 0


def read_source(root: Path, commit: str, source: str = SOURCE_PATH) -> bytes | None:
    """Read one source file of `commit` from git history.

    `cat-file blob` returns the stored bytes; no textconv or filter applies.

    Args:
        root: Repository root.
        commit: Accepted commit id, never a ref name.
        source: Repository-relative path; defaults to the broker.

    Returns:
        bytes | None: File content, or None when git cannot produce it.
    """
    result = run_git(root, ["cat-file", "blob", f"{commit}^{{commit}}:{source}"])
    if result.returncode != 0 or not result.stdout:
        return None
    return result.stdout


def write_atomic(dest_dir: Path, content: bytes, name: str = TARGET_NAME) -> Path:
    """Write `content` to `dest_dir/name` atomically.

    Args:
        dest_dir: Install directory; created with mode 0o700 when missing.
        content: Bytes to install.
        name: File name inside `dest_dir`; defaults to the broker.

    Returns:
        Path: The installed file.
    """
    dest_dir.mkdir(mode=0o700, parents=True, exist_ok=True)
    target = dest_dir / name
    fd, tmp_name = tempfile.mkstemp(dir=dest_dir, prefix=f".{name}.")
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(content)
        os.chmod(tmp_name, 0o600)
        os.replace(tmp_name, target)
    except BaseException:
        Path(tmp_name).unlink(missing_ok=True)
        raise
    return target


def build_parser() -> argparse.ArgumentParser:
    """Build the CLI parser.

    Returns:
        argparse.ArgumentParser: Parser with the two source flags.
    """
    parser = argparse.ArgumentParser(description="Install the GitHub broker from git history.")
    parser.add_argument("--tag", help="signed tag vX.Y.Z")
    parser.add_argument("--commit", help="full 40-hex SHA of a commit of main")
    return parser


def argument_error(tag: str | None, commit: str | None) -> str | None:
    """Check the shape of the single source ref, without running git.

    Args:
        tag: Value of `--tag`, if given.
        commit: Value of `--commit`, if given.

    Returns:
        str | None: Reason to refuse, or None when the value is well formed.
    """
    if (tag is None) == (commit is None):
        return "exactly one of --tag or --commit is required"
    if tag is not None and not TAG_RE.match(tag):
        return f"tag {tag!r} does not match vX.Y.Z"
    if tag is None and not SHA_RE.match(commit or ""):
        return "--commit needs a full 40-hex lowercase SHA"
    return None


def accepted_commit(
    root: Path, tag: str | None, commit: str | None
) -> tuple[str | None, str | None]:
    """Resolve the source ref to the commit whose files may be installed.

    Args:
        root: Repository root.
        tag: Value of `--tag`, if given.
        commit: Value of `--commit`, if given.

    Returns:
        tuple[str | None, str | None]: Commit id and None, or None and the
        reason to refuse.
    """
    reason = argument_error(tag, commit)
    if reason:
        return None, reason
    if not objects_intact(root):
        return None, f"git fsck failed; {tag or commit} is not installed"
    if tag is not None:
        signed = verified_commit(root, tag)
        return signed, None if signed else f"tag {tag} has no valid signature"
    if not commit_on_main(root, commit or ""):
        return None, f"commit {commit} is not an ancestor of main"
    return commit, None


def registration_command(repo: Path, graph_dir: Path) -> str:
    """Build the user-scope registration command the human runs.

    Args:
        repo: Repository root passed as `--root`.
        graph_dir: Directory holding the installed `graph_mcp.py`.

    Returns:
        str: A shell-quoted `claude mcp add` command line.
    """
    server = graph_dir / "graph_mcp.py"
    parts = ["claude", "mcp", "add", "--scope", "user", GRAPH_SERVER_NAME, "--",
             "python3", str(server), "--root", str(repo)]
    return " ".join(shlex.quote(part) for part in parts)


def read_all(
    repo: Path, commit: str, ref: str
) -> tuple[bytes, dict[str, bytes]] | str:
    """Read the broker and every graph source before anything is written.

    Args:
        repo: Repository root.
        commit: Accepted commit id the files are read from.
        ref: Tag or SHA the human asked for, named in a failure.

    Returns:
        tuple[bytes, dict[str, bytes]] | str: Broker bytes and graph bytes by
        file name, or a failure reason naming the first unreadable path.
    """
    broker = read_source(repo, commit)
    if broker is None:
        return f"cannot read {SOURCE_PATH} at {ref}"
    graph: dict[str, bytes] = {}
    for source in GRAPH_SOURCES:
        data = read_source(repo, commit, source)
        if data is None:
            return f"cannot read {source} at {ref}"
        graph[Path(source).name] = data
    return broker, graph


def read_accepted(
    repo: Path, tag: str | None, commit: str | None
) -> tuple[bytes, dict[str, bytes]] | str:
    """Accept the source ref and read its files, on the stored objects only.

    Args:
        repo: Repository root.
        tag: Value of `--tag`, if given.
        commit: Value of `--commit`, if given.

    Returns:
        tuple[bytes, dict[str, bytes]] | str: The result of `read_all`, or the
        reason to refuse.
    """
    with literal_objects():
        accepted, reason = accepted_commit(repo, tag, commit)
        if accepted is None:
            return reason or "no commit accepted"
        return read_all(repo, accepted, tag or commit or "")


def main(argv: list[str] | None = None, root: Path | None = None) -> int:
    """Entry point.

    Args:
        argv: Arguments; defaults to `sys.argv[1:]`.
        root: Repository root; defaults to the framework root.

    Returns:
        int: 0 on success, 2 on every failure.
    """
    try:
        args = build_parser().parse_args(argv)
    except SystemExit as exc:
        return 0 if exc.code == 0 else 2
    repo = root if root is not None else agents_root()
    try:
        ref = args.tag or args.commit
        sources = read_accepted(repo, args.tag, args.commit)
        if isinstance(sources, str):
            return fail(sources)
        target = write_atomic(broker_home(), sources[0])
        graph_dir = graph_home()
        for name, data in sources[1].items():
            write_atomic(graph_dir, data, name)
    except Exception as exc:  # noqa: BLE001 - fault boundary: any failure exits 2
        return fail(f"{type(exc).__name__}: {str(exc)[:150]}")
    print(f"[install_broker] installed {ref} -> {target}")
    print(f"[install_broker] installed graph server {ref} -> {graph_dir}")
    print("[install_broker] register it (run this yourself):")
    print(registration_command(repo, graph_dir))
    return 0


if __name__ == "__main__":
    sys.exit(main())
