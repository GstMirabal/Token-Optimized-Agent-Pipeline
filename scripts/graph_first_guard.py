"""Deny a recursive text search made before any graph query (deny-only hook).

`rules/graphify.md` puts the structural query first: an agent asks
`scripts/graph_query.py` (or an `mcp__agents-graph__*` tool) before it searches
a tree by text. This `PreToolUse` hook reads the hook JSON from stdin
(`tool_name`, `tool_input`, `transcript_path`, `cwd`) and exits `2` with one
stderr line when the call is a tree search and the session transcript holds no
earlier graph query. It never prints an `allow` decision: every other outcome
exits `0` with nothing on stdout.

Standard library only and no import from the repository, so it runs as
`python3 -I` from a flat copy.

**Classification.** `classify(name, tool_input, cwd)` returns:
- `search`: a `Grep` with no `path`, a directory `path` or a `path` that does
  not exist (fail closed); or a `Bash`/`bash` command whose first token,
  case-insensitive, is `grep` or `egrep` with a recursive flag (`-r`, `-R`, a
  short-flag cluster holding one, `--recursive`, `--dereference-recursive`),
  `rg`, or `git grep`, unless its last operand is an existing file.
- `query`: a `Bash`/`bash` command whose tokens match exactly: base name of the
  first token (text after the last `/`), lowercased, is `python`, `python3` or
  `python3.N`; then zero or more `-[IBEsSu]+` tokens; then `scripts/graph_query.py`
  or `.agents/scripts/graph_query.py`; then one of `callers`, `callees`,
  `dependents`, `impact`, `path` (later tokens are free: the form decides, not
  the result). A command that `shlex.split` cannot parse is never `query`. Or a
  tool named `mcp__agents-graph__*`.
- `other`: everything else, including a `Grep` with a file `path`.

Relative paths resolve against `cwd`. The first token decides all three classes
of a shell command: a search token gives `search` or `other`, never `query`, and
any other first token gives `query` only in the form above. `cd scripts && grep
-r foo .` and `cd /x && python3 scripts/graph_query.py impact a.py` are `other`.

The protocol applies only where a graph exists. `main()` exits `0` without
classifying unless `graphify-out/graph.json` is a file under `cwd`, or under the
project root when `cwd` is that root or a directory below it (both paths
resolved, so symbolic links do not change the answer). The project root is
`CLAUDE_PROJECT_DIR` when set and not empty, else the process directory.
Relative paths in the tool input still resolve against `cwd`.

invoked_by: claude/settings.hooks.json PreToolUse; scripts/install.py.

Usage:
    python3 scripts/graph_first_guard.py < hook.json

Exit codes:
    0 - allowed: no graph, not a tree search, or a graph query came first
    2 - a search with no earlier query, stdin that is not a JSON object, or an
        unreadable transcript (fail-closed)
"""

from __future__ import annotations

import json
import os
import re
import shlex
import sys
from pathlib import Path

SERVER_NAME = "agents-graph"
SHELL_TOOLS = ("Bash", "bash")
QUERY_FORM = re.compile(
    r"(?:python|python3|python3\.[0-9]+)\x00(?:-[IBEsSu]+\x00)*"
    r"(?:\.agents/)?scripts/graph_query\.py\x00(?:callers|callees|dependents|impact|path)(?:\x00|\Z)"
)
GRAPH_REL = "graphify-out/graph.json"
LONG_RECURSIVE = ("--recursive", "--dereference-recursive")


def resolve(path: str, cwd: str) -> Path:
    """Resolve a path against `cwd` when it is relative.

    Args:
        path: Path text from a tool input.
        cwd: Working directory of the call.

    Returns:
        Path: The absolute or `cwd`-relative path.
    """
    candidate = Path(path)
    return candidate if candidate.is_absolute() else Path(cwd) / candidate


def has_recursive_flag(tokens: list[str]) -> bool:
    """Tell whether grep arguments hold a recursive flag.

    Args:
        tokens: Tokens after the command name; scanning stops at `--`.

    Returns:
        bool: True when `-r`, `-R`, a cluster holding one, or a long form is present.
    """
    for token in tokens:
        if token == "--":
            return False
        if token in LONG_RECURSIVE:
            return True
        short = token.startswith("-") and not token.startswith("--")
        if short and ("r" in token[1:] or "R" in token[1:]):
            return True
    return False


def is_query_form(tokens: list[str]) -> bool:
    """Tell whether tokens are the exact `python graph_query.py <subcommand>` form.

    Args:
        tokens: Shell tokens of one command.

    Returns:
        bool: True when the tokens match `QUERY_FORM` (later tokens are free).
    """
    if not tokens:
        return False
    base = tokens[0].rsplit("/", 1)[-1].lower()
    if any("\x00" in token for token in tokens):
        return False
    joined = "\x00".join([base, *tokens[1:]])
    return QUERY_FORM.match(joined) is not None


def classify_shell(command: str, cwd: str) -> str:
    """Classify a shell command by its first token.

    Args:
        command: Shell command text.
        cwd: Working directory of the call.

    Returns:
        str: `search`, `query` or `other`.
    """
    try:
        tokens = shlex.split(command)
        parsed = True
    except ValueError:
        tokens = command.split()
        parsed = False
    if not tokens:
        return "other"
    first = tokens[0].lower()
    if first in ("grep", "egrep"):
        found = has_recursive_flag(tokens[1:])
    elif first == "rg":
        found = True
    else:
        found = first == "git" and len(tokens) > 1 and tokens[1].lower() == "grep"
    if not found:
        return "query" if parsed and is_query_form(tokens) else "other"
    last = tokens[-1]
    if len(tokens) > 1 and not last.startswith("-") and resolve(last, cwd).is_file():
        return "other"
    return "search"


def classify(name: str, tool_input: dict, cwd: str) -> str:
    """Classify a tool call as `search`, `query` or `other`.

    Args:
        name: Tool name.
        tool_input: The tool input object.
        cwd: Working directory of the call.

    Returns:
        str: `search`, `query` or `other`.
    """
    if name.startswith(f"mcp__{SERVER_NAME}__"):
        return "query"
    if name == "Grep":
        path = tool_input.get("path")
        if not isinstance(path, str) or not path:
            return "search"
        return "other" if resolve(path, cwd).is_file() else "search"
    if name in SHELL_TOOLS:
        command = tool_input.get("command")
        return classify_shell(command, cwd) if isinstance(command, str) else "other"
    return "other"


def tool_calls(entry: object) -> list[tuple[str, dict]]:
    """List the `tool_use` blocks of one parsed transcript entry.

    Args:
        entry: One parsed transcript line.

    Returns:
        list[tuple[str, dict]]: `(name, tool_input)` pairs; a non-object
        input becomes an empty dict.
    """
    message = entry.get("message") if isinstance(entry, dict) else None
    content = message.get("content") if isinstance(message, dict) else None
    calls: list[tuple[str, dict]] = []
    for block in content if isinstance(content, list) else []:
        if not isinstance(block, dict) or block.get("type") != "tool_use":
            continue
        tool_input = block.get("input")
        calls.append((str(block.get("name")), tool_input if isinstance(tool_input, dict) else {}))
    return calls


def queried_before(transcript: Path, cwd: str) -> bool:
    """Tell whether a transcript holds a graph query.

    Args:
        transcript: A `.jsonl` session transcript.
        cwd: Working directory of the call.

    Returns:
        bool: True when a `tool_use` block is a `query`.

    Raises:
        OSError: The transcript cannot be read.
        ValueError: The transcript is not valid UTF-8.
    """
    calls: list[tuple[str, dict]] = []
    for line in transcript.read_text(encoding="utf-8").splitlines():
        try:
            entry = json.loads(line)
        except ValueError:
            continue
        calls.extend(tool_calls(entry))
    return any(classify(name, call, cwd) == "query" for name, call in calls)


def graph_applies(cwd: str) -> bool:
    """Tell whether a knowledge graph covers a working directory.

    Args:
        cwd: Working directory of the call.

    Returns:
        bool: True when the graph is under `cwd`, or under the project root
        and `cwd` is that root or below it.
    """
    if (Path(cwd) / GRAPH_REL).is_file():
        return True
    root = Path(os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()).resolve()
    here = Path(cwd).resolve()
    return (here == root or root in here.parents) and (root / GRAPH_REL).is_file()


def decide(raw: str) -> int:
    """Decide the exit code for one hook payload.

    Args:
        raw: The stdin text.

    Returns:
        int: `0` to allow, `2` to deny.
    """
    data = json.loads(raw)
    if not isinstance(data, dict):
        raise TypeError("hook input is not a JSON object")
    cwd = data.get("cwd")
    cwd = cwd if isinstance(cwd, str) and cwd else "."
    if not graph_applies(cwd):
        return 0
    tool_input = data.get("tool_input")
    call = tool_input if isinstance(tool_input, dict) else {}
    if classify(str(data.get("tool_name")), call, cwd) != "search":
        return 0
    if queried_before(Path(str(data.get("transcript_path"))), cwd):
        return 0
    print(
        "graph-first: query the graph before a tree search: "
        "python3 scripts/graph_query.py (host form: "
        "python3 .agents/scripts/graph_query.py), run from the project root",
        file=sys.stderr,
    )
    return 2


def main() -> int:
    """Run the hook and fail closed on any fault.

    Returns:
        int: Process exit code.
    """
    try:
        return decide(sys.stdin.read())
    except Exception as exc:  # noqa: BLE001 - fault boundary: any failure is a denial
        print(f"graph-first: guard fault ({type(exc).__name__}); denied", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
