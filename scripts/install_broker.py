"""Install the GitHub broker from a signed tag or a `main` commit (ADR-0025 D5).

The human runs this script from a fresh clone that the sandbox cannot write, never
from the checkout an agent works in (H-011; section 3.5 of the guide named in
`invoked_by:`). It copies `scripts/github_broker.py` out of git
history (`git show <ref>:scripts/github_broker.py`), never from the working
tree, so the installed content is the reviewed one (`RA-19` (3)). A tag is accepted only after `verify_tag` of
`scripts/sync_agents_pin.py` validates its SSH signature against
`config/allowed_signers`. The first bootstrap has no signed tag yet, so
`--commit` accepts a full 40-hex SHA that is an ancestor of (or equal to) the
local `main` ref.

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
    2 - bad arguments, invalid or unsigned tag, commit not on `main`, git
        failure, or write failure; nothing is written (fail closed)
"""

from __future__ import annotations

import argparse
import os
import re
import shlex
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _root import agents_root
from sync_agents_pin import verify_tag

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


def run_git(root: Path, args: list[str]) -> subprocess.CompletedProcess[bytes]:
    """Run git in `root` with prompts disabled; does not raise on non-zero exit.

    Args:
        root: Repository root.
        args: Arguments after `git`.

    Returns:
        subprocess.CompletedProcess[bytes]: Raw stdout and stderr.
    """
    env = os.environ.copy()
    env["GIT_TERMINAL_PROMPT"] = "0"
    return subprocess.run(
        ["git", *args],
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
    result = run_git(root, ["merge-base", "--is-ancestor", sha, "refs/heads/main"])
    return result.returncode == 0


def read_source(root: Path, ref: str, source: str = SOURCE_PATH) -> bytes | None:
    """Read one source file at `ref` from git history.

    Args:
        root: Repository root.
        ref: Tag name or commit SHA.
        source: Repository-relative path; defaults to the broker.

    Returns:
        bytes | None: File content, or None when git cannot produce it.
    """
    result = run_git(root, ["show", f"{ref}:{source}"])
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


def validate_ref(root: Path, tag: str | None, commit: str | None) -> str | None:
    """Check the single source ref; return a failure reason or None.

    Args:
        root: Repository root.
        tag: Value of `--tag`, if given.
        commit: Value of `--commit`, if given.

    Returns:
        str | None: Reason to refuse, or None when the ref is trusted.
    """
    if (tag is None) == (commit is None):
        return "exactly one of --tag or --commit is required"
    if tag is not None:
        if not TAG_RE.match(tag):
            return f"tag {tag!r} does not match vX.Y.Z"
        if not verify_tag(root, tag):
            return f"tag {tag} has no valid signature"
        return None
    if not SHA_RE.match(commit or ""):
        return "--commit needs a full 40-hex lowercase SHA"
    if not commit_on_main(root, commit or ""):
        return f"commit {commit} is not an ancestor of main"
    return None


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


def read_all(repo: Path, ref: str) -> tuple[bytes, dict[str, bytes]] | str:
    """Read the broker and every graph source before anything is written.

    Args:
        repo: Repository root.
        ref: Trusted tag name or commit SHA.

    Returns:
        tuple[bytes, dict[str, bytes]] | str: Broker bytes and graph bytes by
        file name, or a failure reason naming the first unreadable path.
    """
    broker = read_source(repo, ref)
    if broker is None:
        return f"cannot read {SOURCE_PATH} at {ref}"
    graph: dict[str, bytes] = {}
    for source in GRAPH_SOURCES:
        data = read_source(repo, ref, source)
        if data is None:
            return f"cannot read {source} at {ref}"
        graph[Path(source).name] = data
    return broker, graph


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
        reason = validate_ref(repo, args.tag, args.commit)
        if reason:
            return fail(reason)
        ref = args.tag or args.commit
        sources = read_all(repo, ref)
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
