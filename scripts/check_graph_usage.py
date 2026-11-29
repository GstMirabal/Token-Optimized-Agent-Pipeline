"""Check that a session transcript queried the graph before it searched by text.

`rules/graphify.md` puts the structural query first: an agent asks
`scripts/graph_query.py` (or an `mcp__<SERVER_NAME>__*` tool) about a symbol or
file before it greps for it. This script reads the session transcripts Claude
Code already wrote for the current project and reports every transcript whose
first text search came before its first graph query. The claim is limited to
transcripts, not to pipeline phases.

**Scope.** The transcripts are `*.jsonl` and `<session>/subagents/*.jsonl` of
`PROJECTS / project_slug(<current directory>)`, both imported from
`scripts/session_cost.py`. `--current-sprint` keeps the transcripts that hold an
entry whose `gitBranch` is the sprint branch of `docs/active_state.json`, and
judges only entries whose `timestamp` is after the commit date of the commit that
adds this script (`git log --diff-filter=A --format=%cI`). `--since <ISO 8601>`
sets that bound instead. An empty bound under `--current-sprint` exits `2`.

**Classification.** A text search is a `Grep` or `Glob` tool call, or a
`Bash`/`bash` call whose command, case-insensitive, starts with `grep`, `rg` or
`find`. A graph query is a `Bash`/`bash` call whose command runs
`scripts/graph_query.py`, or a tool named `mcp__<SERVER_NAME>__*` with
`SERVER_NAME` imported from `scripts/graph_mcp.py`. A transcript with a text
search and no graph query before it is a violation.

**Output.** One line per violation: the transcript path relative to the project
directory, the tool name and the `timestamp`. Never a tool input or result,
because the transcript holds every prompt and tool result. Writes no file.

invoked_by: workflows/close_workflow.md.

Usage:
    python3 scripts/check_graph_usage.py [--current-sprint] [--since <ISO 8601>]

Exit codes:
    0 - every judged transcript queried the graph before searching by text
    2 - a violation, a missing or unreadable directory or transcript, an
        unreadable `docs/active_state.json`, an invalid `--since`, or an empty
        bound under `--current-sprint` (fail-closed)
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from collections.abc import Iterator
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _root import agents_root
from graph_mcp import SERVER_NAME
from session_cost import PROJECTS, project_slug

SCRIPT_REL = "scripts/check_graph_usage.py"
SHELL_TOOLS = ("Bash", "bash")
SEARCH_TOOLS = ("Grep", "Glob")
SEARCH_PREFIXES = ("grep", "rg", "find")
QUERY_MARKER = "scripts/graph_query.py"


def parse_timestamp(text: str) -> datetime:
    """Parse an ISO 8601 timestamp; a naive value is read as UTC.

    Args:
        text: ISO 8601 date or date-time, `Z` suffix allowed.

    Returns:
        datetime: Timezone-aware value.

    Raises:
        ValueError: `text` is not ISO 8601.
    """
    value = datetime.fromisoformat(text.strip().replace("Z", "+00:00"))
    return value if value.tzinfo else value.replace(tzinfo=timezone.utc)


def read_entries(path: Path) -> list[dict]:
    """Read the JSON object of every non-blank line of a transcript.

    Args:
        path: A `.jsonl` transcript.

    Returns:
        list[dict]: One dict per entry, in file order.

    Raises:
        OSError: The file cannot be read.
        ValueError: A line is not JSON.
        TypeError: A line is JSON but not an object.
    """
    entries: list[dict] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        entry = json.loads(line)
        if not isinstance(entry, dict):
            raise TypeError("transcript line is not a JSON object")
        entries.append(entry)
    return entries


def tool_calls(entry: dict) -> Iterator[tuple[str, str]]:
    """Yield `(tool name, shell command or "")` for each tool call of an entry.

    Args:
        entry: One transcript entry.

    Yields:
        tuple[str, str]: Tool name and, for a shell tool, its command text.
    """
    message = entry.get("message")
    content = message.get("content") if isinstance(message, dict) else None
    if not isinstance(content, list):
        return
    for block in content:
        if not isinstance(block, dict) or block.get("type") != "tool_use":
            continue
        name = block.get("name")
        tool_input = block.get("input")
        command = tool_input.get("command") if isinstance(tool_input, dict) else None
        yield str(name), command if isinstance(command, str) else ""


def classify(name: str, command: str) -> str:
    """Classify a tool call as `search`, `query` or `other`.

    Args:
        name: Tool name.
        command: Shell command text, empty for a non-shell tool.

    Returns:
        str: `search`, `query` or `other`.
    """
    if name.startswith(f"mcp__{SERVER_NAME}__"):
        return "query"
    if name in SEARCH_TOOLS:
        return "search"
    if name not in SHELL_TOOLS:
        return "other"
    if QUERY_MARKER in command:
        return "query"
    if command.strip().lower().startswith(SEARCH_PREFIXES):
        return "search"
    return "other"


def after_bound(entry: dict, bound: datetime | None) -> bool:
    """Tell whether an entry is judged under the bound.

    Args:
        entry: One transcript entry.
        bound: Entries at or before it are ignored; `None` judges every entry.

    Returns:
        bool: True when the entry is judged. An entry without a valid
            `timestamp` is not judged when a bound is set.
    """
    if bound is None:
        return True
    try:
        return parse_timestamp(str(entry.get("timestamp"))) > bound
    except ValueError:
        return False


def first_violation(entries: list[dict], bound: datetime | None) -> tuple[str, str] | None:
    """Find a text search that has no graph query before it.

    Args:
        entries: Transcript entries in file order.
        bound: Lower bound on `timestamp`, or `None`.

    Returns:
        tuple[str, str] | None: `(tool name, timestamp)` of the first text
            search made before any graph query, or `None`.
    """
    for entry in entries:
        if not after_bound(entry, bound):
            continue
        kinds = [(classify(name, command), name) for name, command in tool_calls(entry)]
        decisive = next(((kind, name) for kind, name in kinds if kind != "other"), None)
        if decisive is None:
            continue
        return None if decisive[0] == "query" else (decisive[1], str(entry.get("timestamp")))
    return None


def transcripts_of(directory: Path) -> list[Path]:
    """List session and subagent transcripts under the project directory.

    Args:
        directory: `PROJECTS / project_slug(project)`.

    Returns:
        list[Path]: Sorted `*.jsonl` and `<session>/subagents/*.jsonl` paths.

    Raises:
        OSError: The directory cannot be listed.
    """
    found = set(directory.glob("*.jsonl")) | set(directory.glob("*/subagents/*.jsonl"))
    return sorted(found)


def sprint_branch(project: Path) -> str:
    """Read the sprint branch from the project's `docs/active_state.json`.

    Args:
        project: Project root.

    Returns:
        str: The `current_sprint.branch` value.

    Raises:
        ValueError: The file is unreadable or holds no branch.
    """
    try:
        state = json.loads((project / "docs" / "active_state.json").read_text(encoding="utf-8"))
        branch = state["current_sprint"]["branch"]
    except (OSError, ValueError, KeyError, TypeError) as exc:
        raise ValueError(f"no sprint branch in docs/active_state.json: {type(exc).__name__}") from exc
    if not isinstance(branch, str) or not branch:
        raise ValueError("no sprint branch in docs/active_state.json")
    return branch


def commit_bound(root: Path) -> str:
    """Return the commit date of the commit that adds this script.

    Args:
        root: Framework root, where the git history of the script lives.

    Returns:
        str: ISO 8601 commit date, or `""` when git fails or no commit adds it.
    """
    try:
        result = subprocess.run(
            ["git", "log", "--diff-filter=A", "--format=%cI", "--", SCRIPT_REL],
            cwd=root, capture_output=True, text=True, check=False,
        )
    except OSError:
        return ""
    lines = result.stdout.split() if result.returncode == 0 else []
    return lines[-1] if lines else ""


def has_branch(entries: list[dict], branch: str) -> bool:
    """Tell whether any entry carries the sprint branch.

    Args:
        entries: Transcript entries.
        branch: Sprint branch name.

    Returns:
        bool: True when an entry's `gitBranch` equals `branch`.
    """
    return any(entry.get("gitBranch") == branch for entry in entries)


def resolve_bound(args: argparse.Namespace, root: Path) -> datetime | None:
    """Resolve the lower timestamp bound from the arguments.

    Args:
        args: Parsed arguments.
        root: Framework root.

    Returns:
        datetime | None: The bound, or `None` for no bound.

    Raises:
        ValueError: `--since` is invalid, or `--current-sprint` has no bound.
    """
    text = args.since if args.since is not None else (commit_bound(root) if args.current_sprint else None)
    if text is None:
        return None
    if not text.strip():
        raise ValueError("empty bound: no commit adds " + SCRIPT_REL)
    return parse_timestamp(text)


def check(directory: Path, project: Path, args: argparse.Namespace, bound: datetime | None) -> int:
    """Judge every selected transcript and print one line per violation.

    Args:
        directory: Project transcript directory.
        project: Project root.
        args: Parsed arguments.
        bound: Lower timestamp bound, or `None`.

    Returns:
        int: `0` when no violation, `2` otherwise.

    Raises:
        OSError: A transcript or the directory cannot be read.
        ValueError: A transcript line is not JSON, or the sprint branch is unknown.
    """
    branch = sprint_branch(project) if args.current_sprint else None
    status = 0
    for path in transcripts_of(directory):
        entries = read_entries(path)
        if branch is not None and not has_branch(entries, branch):
            continue
        found = first_violation(entries, bound)
        if found is not None:
            print(f"{path.relative_to(directory)} {found[0]} {found[1]}")
            status = 2
    return status


def main(argv: list[str] | None = None) -> int:
    """Run the check.

    Args:
        argv: Arguments, or `None` for `sys.argv`.

    Returns:
        int: Exit code, see the module docstring.
    """
    parser = argparse.ArgumentParser(description="Graph query before text search, per transcript.")
    parser.add_argument("--current-sprint", action="store_true", help="only transcripts of the sprint branch")
    parser.add_argument("--since", help="ISO 8601 lower bound on entry timestamps")
    args = parser.parse_args(argv)
    project = Path.cwd()
    directory = PROJECTS / project_slug(project)
    try:
        if not directory.is_dir():
            raise OSError("project transcript directory is missing")
        bound = resolve_bound(args, agents_root())
        return check(directory, project, args, bound)
    except Exception as exc:  # noqa: BLE001 - fault boundary: any failure exits 2
        print(f"check_graph_usage: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
