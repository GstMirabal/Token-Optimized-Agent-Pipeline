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

**Registration date (D9).** `scripts/install.py` stores the date it first
registered the graph-first hook in `.agent_state/graph_guard_registered.json` of
the project. When the file exists, entries are judged from the later of that date
and the bound above, and stdout prints `judged from: <date used> (graph-first
hook registered at <stored date>)` before the `guard:` line. A date later than
the run, or a file that holds no date, exits `2`. Without the file the bound
above applies alone. Limit: the agent can write that file, so the close reads
the printed date.

**Classification.** `classify(name, tool_input, cwd)` of
`scripts/graph_first_guard.py` decides each tool call (`search`, `query` or
`other`); its docstring holds the rules, shared with the `PreToolUse` hook. `cwd`
is the `cwd` field of the transcript entry. `classify()` resolves the `path` of a
`Grep` and the last operand of a `Bash` search against the filesystem at
audit time, not at call time, in both directions: a file renamed or deleted
after the call gives `search`, and a file created after the call gives `other`.
A transcript with a text search and no graph query before it is a violation.

**Blocked calls.** A call that `graph_first_guard.py` refused never ran, so it
is skipped and the scan continues. It is refused when a `tool_result` with its
`tool_use_id` has `is_error` `true` and a text that STARTS WITH
`PreToolUse:<tool name> hook error: [command hook <number>]: graph-first: `.
Limit: the check trusts the text Claude Code writes in the transcript, and that
format was observed in one sample on 2026-12-27. If the format changes, a
blocked search counts as a violation again (fail-closed).

**Unreadable lines.** Without `--current-sprint` an unreadable line exits `2`.
Under `--current-sprint` a transcript whose readable lines carry no sprint branch
is skipped; in a transcript of the branch an unreadable last line (a transcript
still being written) is skipped, the other lines are judged and stderr prints
`<path> partial`; an unreadable line before the last exits `2`.

**Output.** One line per violation: the transcript path relative to the project
directory, the tool name and the `timestamp`. Never a tool input or result,
because the transcript holds every prompt and tool result. Writes no file. The
last stdout line is `guard: registered` when the project `.claude/settings.json`
holds a `PreToolUse` command containing `graph_first_guard.py`, else
`guard: not registered`; it is printed only when the judgement completed.

invoked_by: workflows/close_workflow.md.

Usage:
    python3 scripts/check_graph_usage.py [--current-sprint] [--since <ISO 8601>]

Exit codes:
    0 - every judged transcript queried the graph before searching by text
    2 - a violation, a missing or unreadable directory or transcript, an
        unreadable `docs/active_state.json`, an invalid `--since`, an empty
        bound under `--current-sprint`, or a registration date that is unusable
        or later than the run (fail-closed)
"""

from __future__ import annotations

import argparse
import json
import re
import stat
import subprocess
import sys
from collections.abc import Iterator
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _root import agents_root
from graph_first_guard import classify
from session_cost import PROJECTS, project_slug

SCRIPT_REL = "scripts/check_graph_usage.py"
GUARD_SCRIPT = "graph_first_guard.py"
# Same path and key as `GRAPH_GUARD_DATE_PATH` and `_KEY` of scripts/install.py.
GUARD_DATE_REL = ".agent_state/graph_guard_registered.json"
GUARD_DATE_KEY = "registered_at"
GUARD_DATE_MAX_BYTES = 4096
REFUSAL = r"PreToolUse:{tool} hook error: \[command hook \d+\]: graph-first: "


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


def read_entries(path: Path) -> tuple[list[dict], list[tuple[bool, Exception]]]:
    """Read the JSON object of every non-blank line of a transcript.

    Args:
        path: A `.jsonl` transcript.

    Returns:
        tuple[list[dict], list[tuple[bool, Exception]]]: The readable entries in
            file order, and one `(is_last_line, error)` per unreadable line
            (not JSON: `ValueError`; JSON but not an object: `TypeError`).

    Raises:
        OSError: The file cannot be read.
        ValueError: The file is not valid UTF-8.
    """
    lines = [line for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    entries: list[dict] = []
    errors: list[tuple[bool, Exception]] = []
    for position, line in enumerate(lines):
        try:
            entry = json.loads(line)
        except ValueError as exc:
            errors.append((position == len(lines) - 1, exc))
            continue
        if isinstance(entry, dict):
            entries.append(entry)
        else:
            errors.append((position == len(lines) - 1, TypeError("transcript line is not a JSON object")))
    return entries, errors


def blocks_of(entry: dict, kind: str) -> Iterator[dict]:
    """Yield the content blocks of one type in an entry.

    Args:
        entry: One transcript entry.
        kind: Block `type`, such as `tool_use`.

    Yields:
        dict: Each matching block; a malformed entry yields nothing.
    """
    message = entry.get("message")
    content = message.get("content") if isinstance(message, dict) else None
    for block in content if isinstance(content, list) else []:
        if isinstance(block, dict) and block.get("type") == kind:
            yield block


def result_text(content: object) -> str:
    """Return the text of a `tool_result` content.

    Args:
        content: A string, or a list of `{"type": "text", "text": ...}` blocks.

    Returns:
        str: The text, or `""` for any other shape.
    """
    if isinstance(content, str):
        return content
    if not isinstance(content, list):
        return ""
    parts = [b.get("text") for b in content if isinstance(b, dict) and b.get("type") == "text"]
    if len(parts) != len(content) or not all(isinstance(part, str) for part in parts):
        return ""
    return "".join(parts)


def blocked_ids(entries: list[dict]) -> set[str]:
    """Collect the ids of the calls that the graph-first hook refused.

    Args:
        entries: Transcript entries; a result follows its call in a later entry.

    Returns:
        set[str]: `tool_use_id` of each refused call.
    """
    names = {
        block["id"]: str(block.get("name"))
        for entry in entries
        for block in blocks_of(entry, "tool_use")
        if isinstance(block.get("id"), str)
    }
    blocked: set[str] = set()
    for block in (b for entry in entries for b in blocks_of(entry, "tool_result")):
        call_id = block.get("tool_use_id")
        if block.get("is_error") is not True or not isinstance(call_id, str) or call_id not in names:
            continue
        if re.match(REFUSAL.format(tool=re.escape(names[call_id])), result_text(block.get("content"))):
            blocked.add(call_id)
    return blocked


def tool_calls(entry: dict, blocked: set[str]) -> Iterator[tuple[str, dict, str]]:
    """Yield `(tool name, tool input, cwd)` for each tool call of an entry that ran.

    Args:
        entry: One transcript entry.
        blocked: Ids of refused calls, which are left out.

    Yields:
        tuple[str, dict, str]: Tool name, its input object (empty when the
            input is not an object) and the entry's `cwd` (`.` when absent).
    """
    cwd = entry.get("cwd")
    cwd = cwd if isinstance(cwd, str) and cwd else "."
    for block in blocks_of(entry, "tool_use"):
        call_id = block.get("id")
        if isinstance(call_id, str) and call_id in blocked:
            continue
        tool_input = block.get("input")
        yield str(block.get("name")), tool_input if isinstance(tool_input, dict) else {}, cwd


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
            search made before any graph query, or `None`. Refused calls are
            neither searches nor queries.
    """
    blocked = blocked_ids(entries)
    for entry in entries:
        if not after_bound(entry, bound):
            continue
        kinds = [(classify(name, tool_input, cwd), name) for name, tool_input, cwd in tool_calls(entry, blocked)]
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


def registration_date(project: Path) -> datetime | None:
    """Read the date the installer first registered the graph-first hook.

    Args:
        project: Project root.

    Returns:
        datetime | None: The stored date, or `None` when the file is absent.

    Raises:
        OSError: The file cannot be read.
        ValueError: It is not a regular file, is over GUARD_DATE_MAX_BYTES, is
            not JSON, or holds a date that is not ISO 8601 or is later than now.
        KeyError: It holds no date.
        TypeError: It holds no JSON object.
        AttributeError: The date is not a string.
    """
    path = project / GUARD_DATE_REL
    try:
        info = path.stat()
    except FileNotFoundError:
        return None
    if not stat.S_ISREG(info.st_mode) or info.st_size > GUARD_DATE_MAX_BYTES:
        raise ValueError(f"{GUARD_DATE_REL} is not a regular file of a date")
    value = parse_timestamp(json.loads(path.read_text(encoding="utf-8"))[GUARD_DATE_KEY])
    if value > datetime.now(timezone.utc):
        raise ValueError(f"{GUARD_DATE_REL} holds {value.isoformat()}, later than this run")
    return value


def select_entries(
    path: Path, branch: str | None
) -> tuple[list[dict] | None, bool]:
    """Read a transcript and decide whether it is judged.

    Args:
        path: A `.jsonl` transcript.
        branch: Sprint branch under `--current-sprint`, else `None`.

    Returns:
        tuple[list[dict] | None, bool]: The entries to judge (`None` when the
            transcript is skipped) and whether an unreadable last line was left out.

    Raises:
        OSError: The transcript cannot be read.
        ValueError: An unreadable line that may not be skipped (any line without
            a branch filter; a line before the last in a transcript of the branch).
        TypeError: Same, for a line that is JSON but not an object.
    """
    entries, errors = read_entries(path)
    if branch is not None and not has_branch(entries, branch):
        return None, False
    blocking = [exc for is_last, exc in errors if branch is None or not is_last]
    if blocking:
        raise blocking[0]
    return entries, bool(errors)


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
        entries, partial = select_entries(path, branch)
        if entries is None:
            continue
        if partial:
            print(f"{path.relative_to(directory)} partial", file=sys.stderr)
        found = first_violation(entries, bound)
        if found is not None:
            print(f"{path.relative_to(directory)} {found[0]} {found[1]}")
            status = 2
    return status


def hook_commands(settings: object) -> list[str]:
    """List the `PreToolUse` hook commands of a parsed settings file.

    Args:
        settings: The parsed `.claude/settings.json`.

    Returns:
        list[str]: Each `command` string; malformed shapes contribute nothing.
    """
    hooks = settings.get("hooks") if isinstance(settings, dict) else None
    groups = hooks.get("PreToolUse") if isinstance(hooks, dict) else None
    groups = groups if isinstance(groups, list) else []
    inner = [g.get("hooks") for g in groups if isinstance(g, dict)]
    flat = [h for item in inner if isinstance(item, list) for h in item if isinstance(h, dict)]
    return [h["command"] for h in flat if isinstance(h.get("command"), str)]


def guard_line(project: Path) -> str:
    """Build the `guard:` line from the project's `.claude/settings.json`.

    Args:
        project: Project root.

    Returns:
        str: `guard: registered` when a `PreToolUse` command contains
            `graph_first_guard.py`, else `guard: not registered` (a missing or
            unreadable file included).
    """
    try:
        settings = json.loads((project / ".claude" / "settings.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return "guard: not registered"
    registered = any(GUARD_SCRIPT in command for command in hook_commands(settings))
    return "guard: registered" if registered else "guard: not registered"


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
        registered = registration_date(project)
        if registered is not None:
            bound = registered if bound is None else max(bound, registered)
        status = check(directory, project, args, bound)
        if registered is not None:
            print(f"judged from: {bound.isoformat()} "
                  f"(graph-first hook registered at {registered.isoformat()})")
        print(guard_line(project))
        return status
    except Exception as exc:  # noqa: BLE001 - fault boundary: any failure exits 2
        print(f"check_graph_usage: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
