"""Tests for scripts/graph_first_guard.py (deny-only graph-first hook)."""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"
GUARD = SCRIPTS / "graph_first_guard.py"
sys.path.insert(0, str(SCRIPTS))
import graph_first_guard


def make_cwd(tmp_path: Path, graph: bool = True) -> Path:
    """Build a working directory with a `scripts/` file and optional graph.

    Args:
        tmp_path: Pytest temporary directory.
        graph: Whether to create `graphify-out/graph.json`.

    Returns:
        Path: The working directory.
    """
    cwd = tmp_path / "work"
    (cwd / "scripts").mkdir(parents=True)
    (cwd / "scripts" / "check_graph_usage.py").write_text("x = 1\n", encoding="utf-8")
    if graph:
        (cwd / "graphify-out").mkdir()
        (cwd / "graphify-out" / "graph.json").write_text("{}", encoding="utf-8")
    return cwd


def write_transcript(tmp_path: Path, blocks: list[dict]) -> Path:
    """Write a transcript with one assistant entry per tool_use block.

    Args:
        tmp_path: Pytest temporary directory.
        blocks: `tool_use` blocks, in order.

    Returns:
        Path: The transcript file.
    """
    path = tmp_path / "transcript.jsonl"
    lines = ["not json yet"]
    for block in blocks:
        entry = {"message": {"content": [{"type": "tool_use", **block}]}}
        lines.append(json.dumps(entry))
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def run(
    script: Path, payload: str, root: str | None = None, at: Path | None = None
) -> subprocess.CompletedProcess:
    """Run a guard copy as `python3 -I` with `payload` on stdin.

    Args:
        script: Path of the guard script.
        payload: Stdin text.
        root: Value of `CLAUDE_PROJECT_DIR`; None leaves it unset.
        at: Process directory; the default is `tests/`, which has no graph.

    Returns:
        subprocess.CompletedProcess: The finished process.
    """
    env = {key: value for key, value in os.environ.items() if key != "CLAUDE_PROJECT_DIR"}
    if root is not None:
        env["CLAUDE_PROJECT_DIR"] = root
    return subprocess.run(
        [sys.executable, "-I", str(script)],
        cwd=at or Path(__file__).parent,
        env=env,
        input=payload,
        capture_output=True,
        text=True,
        check=False,
    )


def hook(name: str, tool_input: dict, cwd: Path, transcript: Path) -> str:
    """Build a hook payload.

    Args:
        name: Tool name.
        tool_input: Tool input object.
        cwd: Working directory.
        transcript: Transcript path.

    Returns:
        str: JSON text.
    """
    return json.dumps(
        {
            "tool_name": name,
            "tool_input": tool_input,
            "cwd": str(cwd),
            "transcript_path": str(transcript),
        }
    )


SEARCH_CASES = [
    ("Grep", {"pattern": "foo"}),
    ("Grep", {"pattern": "foo", "path": "scripts"}),
    ("Grep", {"pattern": "foo", "path": "missing_dir"}),
    ("Bash", {"command": "grep -r foo ."}),
    ("Bash", {"command": "GREP -R foo ."}),
    ("bash", {"command": "grep -rn foo ."}),
    ("Bash", {"command": "egrep -ri foo ."}),
    ("Bash", {"command": "grep --recursive foo ."}),
    ("Bash", {"command": "grep --dereference-recursive foo ."}),
    ("Bash", {"command": "rg foo"}),
    ("Bash", {"command": "git grep -n foo"}),
]


@pytest.mark.parametrize(("name", "tool_input"), SEARCH_CASES)
def test_search_class_denied_without_query(tmp_path: Path, name: str, tool_input: dict) -> None:
    """Each search class exits 2 with one stderr line naming graph_query.py."""
    cwd = make_cwd(tmp_path)
    transcript = write_transcript(tmp_path, [])
    result = run(GUARD, hook(name, tool_input, cwd, transcript))
    assert result.returncode == 2
    assert result.stdout == ""
    lines = result.stderr.strip().splitlines()
    assert len(lines) == 1
    assert "python3 scripts/graph_query.py" in lines[0]
    assert "python3 .agents/scripts/graph_query.py" in lines[0]


@pytest.mark.parametrize(("name", "tool_input"), SEARCH_CASES)
def test_search_class_classifies_as_search(tmp_path: Path, name: str, tool_input: dict) -> None:
    """classify returns `search` for every search class."""
    cwd = make_cwd(tmp_path)
    assert graph_first_guard.classify(name, tool_input, str(cwd)) == "search"


def test_grep_file_path_allowed(tmp_path: Path) -> None:
    """A Grep on a file path is `other` and exits 0."""
    cwd = make_cwd(tmp_path)
    transcript = write_transcript(tmp_path, [])
    tool_input = {"pattern": "x", "path": "scripts/check_graph_usage.py"}
    assert graph_first_guard.classify("Grep", tool_input, str(cwd)) == "other"
    assert run(GUARD, hook("Grep", tool_input, cwd, transcript)).returncode == 0


def test_grep_missing_path_denied(tmp_path: Path) -> None:
    """A Grep on a path that does not exist exits 2."""
    cwd = make_cwd(tmp_path)
    transcript = write_transcript(tmp_path, [])
    tool_input = {"pattern": "x", "path": "scripts/gone.py"}
    assert run(GUARD, hook("Grep", tool_input, cwd, transcript)).returncode == 2


@pytest.mark.parametrize(
    "command",
    [
        "rg foo scripts/check_graph_usage.py",
        "git grep -n foo -- scripts/check_graph_usage.py",
        "grep -rn foo scripts/check_graph_usage.py",
    ],
)
def test_last_operand_existing_file_allowed(tmp_path: Path, command: str) -> None:
    """A search whose last operand is an existing file is `other`."""
    cwd = make_cwd(tmp_path)
    transcript = write_transcript(tmp_path, [])
    result = run(GUARD, hook("Bash", {"command": command}, cwd, transcript))
    assert result.returncode == 0


def test_first_token_limit(tmp_path: Path) -> None:
    """A command that starts with another token is `other`."""
    cwd = make_cwd(tmp_path)
    transcript = write_transcript(tmp_path, [])
    command = "cd scripts && grep -r foo ."
    assert run(GUARD, hook("Bash", {"command": command}, cwd, transcript)).returncode == 0


def test_no_graph_allows_recursive_grep(tmp_path: Path) -> None:
    """Without graphify-out/graph.json under cwd the guard exits 0."""
    cwd = make_cwd(tmp_path, graph=False)
    transcript = write_transcript(tmp_path, [])
    assert run(GUARD, hook("Grep", {"pattern": "foo"}, cwd, transcript)).returncode == 0


def test_non_recursive_grep_allowed(tmp_path: Path) -> None:
    """A grep without a recursive flag is `other`."""
    cwd = make_cwd(tmp_path)
    transcript = write_transcript(tmp_path, [])
    result = run(GUARD, hook("Bash", {"command": "grep foo notes.txt"}, cwd, transcript))
    assert result.returncode == 0
    assert result.stdout == ""


@pytest.mark.parametrize(
    "block",
    [
        {"name": "Bash", "input": {"command": "python3 scripts/graph_query.py callers a b"}},
        {"name": "mcp__agents-graph__callers", "input": {}},
    ],
)
def test_earlier_query_allows(tmp_path: Path, block: dict) -> None:
    """An earlier query by Bash or by MCP lets the search through."""
    cwd = make_cwd(tmp_path)
    transcript = write_transcript(tmp_path, [block])
    assert run(GUARD, hook("Grep", {"pattern": "foo"}, cwd, transcript)).returncode == 0


def test_unreadable_transcript_denied(tmp_path: Path) -> None:
    """A search with an unreadable transcript exits 2."""
    cwd = make_cwd(tmp_path)
    missing = tmp_path / "absent.jsonl"
    assert run(GUARD, hook("Grep", {"pattern": "foo"}, cwd, missing)).returncode == 2


@pytest.mark.parametrize("payload", ["not json", "[1, 2]", ""])
def test_bad_stdin_denied(payload: str) -> None:
    """Stdin that is not a JSON object exits 2."""
    assert run(GUARD, payload).returncode == 2


def test_server_name_matches_graph_mcp() -> None:
    """SERVER_NAME equals the constant in scripts/graph_mcp.py."""
    text = (SCRIPTS / "graph_mcp.py").read_text(encoding="utf-8")
    match = re.search(r'^SERVER_NAME = "([^"]+)"', text, re.MULTILINE)
    assert match is not None
    assert graph_first_guard.SERVER_NAME == match.group(1)


def test_flat_copy_runs_as_repo_copy(tmp_path: Path) -> None:
    """A copy in tmp_path run with python3 -I exits as the repository copy does."""
    cwd = make_cwd(tmp_path)
    transcript = write_transcript(tmp_path, [])
    flat = tmp_path / "flat" / "graph_first_guard.py"
    flat.parent.mkdir()
    shutil.copy(GUARD, flat)
    for name, tool_input in (("Grep", {"pattern": "foo"}), ("Bash", {"command": "grep foo x"})):
        payload = hook(name, tool_input, cwd, transcript)
        assert run(flat, payload).returncode == run(GUARD, payload).returncode


def test_grep_naming_graph_query_is_not_a_query(tmp_path: Path) -> None:
    """Repro: a recursive grep that names graph_query.py is a search and exits 2."""
    cwd = make_cwd(tmp_path)
    transcript = write_transcript(tmp_path, [])
    command = "grep -rn scripts/graph_query.py ."
    result = run(GUARD, hook("Bash", {"command": command}, cwd, transcript))
    assert graph_first_guard.classify("Bash", {"command": command}, str(cwd)) == "search"
    assert result.returncode == 2


@pytest.mark.parametrize(
    "command",
    [
        "python3 -I scripts/graph_query.py callers a b",
        "venv_skillopt/bin/python scripts/graph_query.py impact x",
        "Python3 scripts/graph_query.py impact x",
    ],
)
def test_query_form_as_earlier_call_allows(tmp_path: Path, command: str) -> None:
    """An earlier call in the exact query form lets a later search exit 0."""
    cwd = make_cwd(tmp_path)
    transcript = write_transcript(tmp_path, [{"name": "Bash", "input": {"command": command}}])
    assert graph_first_guard.classify("Bash", {"command": command}, str(cwd)) == "query"
    assert run(GUARD, hook("Grep", {"pattern": "foo"}, cwd, transcript)).returncode == 0


@pytest.mark.parametrize(
    "command",
    [
        "grep -n foo scripts/graph_query.py",
        "echo scripts/graph_query.py",
        "python3 -m py_compile scripts/graph_query.py",
        "python3 -Ic scripts/graph_query.py",
        "python3 -V scripts/graph_query.py",
        "python3 -W error scripts/graph_query.py a",
        "python3 - scripts/graph_query.py",
        "python3 myscripts/graph_query.py impact x",
        "python3-config scripts/graph_query.py",
        "python3/ scripts/graph_query.py impact x",
        "python3. scripts/graph_query.py impact x",
        "python3 scripts/graph_query.py --help",
        'python3 scripts/graph_query.py impact "x',
        "python3 scripts/check_x.py scripts/graph_query.py",
        "cd /x && python3 scripts/graph_query.py impact a.py",
        'python3 scripts/graph_query.py "impact\n"',
    ],
)
def test_non_query_form_as_earlier_call_denies(tmp_path: Path, command: str) -> None:
    """An earlier call outside the exact query form is `other`; a later search exits 2."""
    cwd = make_cwd(tmp_path)
    transcript = write_transcript(tmp_path, [{"name": "Bash", "input": {"command": command}}])
    assert graph_first_guard.classify("Bash", {"command": command}, str(cwd)) == "other"
    assert run(GUARD, hook("Grep", {"pattern": "foo"}, cwd, transcript)).returncode == 2


def search_from(cwd: Path, transcript: Path) -> str:
    """Build the payload of a recursive grep made in `cwd`.

    Args:
        cwd: Working directory of the call.
        transcript: Transcript path.

    Returns:
        str: JSON text.
    """
    return hook("Bash", {"command": "grep -rn foo ."}, cwd, transcript)


def test_subdirectory_of_project_dir_denied(tmp_path: Path) -> None:
    """Repro: a search below CLAUDE_PROJECT_DIR, which has the graph, exits 2."""
    root = make_cwd(tmp_path)
    transcript = write_transcript(tmp_path, [])
    result = run(GUARD, search_from(root / "scripts", transcript), root=str(root))
    assert result.returncode == 2
    lines = result.stderr.strip().splitlines()
    assert len(lines) == 1
    assert lines[0].startswith("graph-first: ")
    assert "from the project root" in lines[0]


@pytest.mark.parametrize("value", [None, ""])
def test_process_directory_is_the_fallback_root(tmp_path: Path, value: str | None) -> None:
    """With the variable unset or empty, the process directory is the project root."""
    root = make_cwd(tmp_path)
    transcript = write_transcript(tmp_path, [])
    payload = search_from(root / "scripts", transcript)
    assert run(GUARD, payload, root=value, at=root).returncode == 2


def test_flat_copy_started_elsewhere_denied_below_project_dir(tmp_path: Path) -> None:
    """A flat copy started outside the project applies the graph of CLAUDE_PROJECT_DIR."""
    root = make_cwd(tmp_path)
    transcript = write_transcript(tmp_path, [])
    flat = tmp_path / "flat" / "graph_first_guard.py"
    flat.parent.mkdir()
    shutil.copy(GUARD, flat)
    payload = search_from(root / "scripts", transcript)
    assert run(flat, payload, root=str(root), at=flat.parent).returncode == 2


@pytest.mark.parametrize("name", ["elsewhere", "work2"])
def test_cwd_outside_project_without_graph_allowed(tmp_path: Path, name: str) -> None:
    """A search outside the project root, sibling prefix included, exits 0."""
    root = make_cwd(tmp_path)
    outside = tmp_path / name
    outside.mkdir()
    transcript = write_transcript(tmp_path, [])
    result = run(GUARD, search_from(outside, transcript), root=str(root), at=root)
    assert result.returncode == 0


@pytest.mark.parametrize("linked_side", ["project_dir", "cwd"])
def test_symbolic_link_does_not_change_the_answer(tmp_path: Path, linked_side: str) -> None:
    """A link in the project directory or in cwd still counts as below the root."""
    root = make_cwd(tmp_path)
    link = tmp_path / "link"
    link.symlink_to(root, target_is_directory=True)
    transcript = write_transcript(tmp_path, [])
    project, cwd = (link, root) if linked_side == "project_dir" else (root, link)
    result = run(GUARD, search_from(cwd / "scripts", transcript), root=str(project))
    assert result.returncode == 2


def test_earlier_query_allows_from_subdirectory(tmp_path: Path) -> None:
    """An earlier query lets a search below the project root exit 0."""
    root = make_cwd(tmp_path)
    block = {"name": "mcp__agents-graph__callers", "input": {}}
    transcript = write_transcript(tmp_path, [block])
    payload = search_from(root / "scripts", transcript)
    assert run(GUARD, payload, root=str(root)).returncode == 0


def test_single_file_search_in_subdirectory_allowed(tmp_path: Path) -> None:
    """An operand relative to a subdirectory cwd still marks a single-file search."""
    root = make_cwd(tmp_path)
    transcript = write_transcript(tmp_path, [])
    command = {"command": "grep -rn foo check_graph_usage.py"}
    payload = hook("Bash", command, root / "scripts", transcript)
    assert run(GUARD, payload, root=str(root)).returncode == 0


QUERY_BLOCK = {"name": "mcp__agents-graph__callers", "input": {}}
AGENT_ID = "a1b2c3"


def subagent_search(cwd: Path, transcript: Path, agent_id: object) -> str:
    """Build the payload of a recursive grep made by a subagent.

    Args:
        cwd: Working directory of the call.
        transcript: Transcript path of the main session.
        agent_id: Value of the `agent_id` field.

    Returns:
        str: JSON text.
    """
    data = json.loads(search_from(cwd, transcript))
    return json.dumps({**data, "agent_id": agent_id, "agent_type": "general-purpose"})


def write_subagent_transcript(main: Path, blocks: list[dict]) -> Path:
    """Write the transcript of subagent `AGENT_ID` of the session of `main`.

    Args:
        main: Transcript of the main session.
        blocks: `tool_use` blocks, in order.

    Returns:
        Path: The subagent transcript.
    """
    directory = main.with_suffix("") / "subagents"
    directory.mkdir(parents=True)
    written = write_transcript(directory, blocks)
    return written.rename(directory / f"agent-{AGENT_ID}.jsonl")


def test_a_subagent_is_not_covered_by_the_query_of_the_main_session(tmp_path: Path) -> None:
    """Repro KI-063-16: the main session queried, the subagent did not."""
    cwd = make_cwd(tmp_path)
    main = write_transcript(tmp_path, [QUERY_BLOCK])
    write_subagent_transcript(main, [])
    result = run(GUARD, subagent_search(cwd, main, AGENT_ID))
    assert result.returncode == 2
    lines = result.stderr.strip().splitlines()
    assert len(lines) == 1
    assert lines[0].startswith("graph-first: query the graph")
    assert "scripts/graph_query.py" in lines[0]
    assert "a subagent runs its own query" in lines[0]


def test_a_subagent_that_queried_is_allowed(tmp_path: Path) -> None:
    """The query of the subagent counts although the main session has none."""
    cwd = make_cwd(tmp_path)
    main = write_transcript(tmp_path, [])
    write_subagent_transcript(main, [QUERY_BLOCK])
    assert run(GUARD, subagent_search(cwd, main, AGENT_ID)).returncode == 0


def test_a_subagent_without_a_transcript_file_is_denied(tmp_path: Path) -> None:
    """A missing subagent transcript never falls back to the main one."""
    cwd = make_cwd(tmp_path)
    main = write_transcript(tmp_path, [QUERY_BLOCK])
    result = run(GUARD, subagent_search(cwd, main, AGENT_ID))
    assert result.returncode == 2
    assert result.stderr.startswith("graph-first: query the graph")


@pytest.mark.parametrize("agent_id", [None, 7, "", "..", "x..y", "a/b", "/../../x", "a\\b", "a\x00"])
def test_an_unusable_agent_id_is_denied(tmp_path: Path, agent_id: object) -> None:
    """An unusable id denies although the main session has a query."""
    cwd = make_cwd(tmp_path)
    main = write_transcript(tmp_path, [QUERY_BLOCK])
    assert graph_first_guard.subagent_transcript(str(main), agent_id) is None
    assert run(GUARD, subagent_search(cwd, main, agent_id)).returncode == 2


def test_a_subagent_transcript_needs_a_jsonl_session_path(tmp_path: Path) -> None:
    """A session path without the suffix gives no subagent path."""
    assert graph_first_guard.subagent_transcript(str(tmp_path / "session"), AGENT_ID) is None
    assert graph_first_guard.subagent_transcript(None, AGENT_ID) is None


def test_a_subagent_call_that_is_no_search_needs_no_transcript(tmp_path: Path) -> None:
    """Only a tree search consults a transcript."""
    cwd = make_cwd(tmp_path)
    main = write_transcript(tmp_path, [])
    data = json.loads(hook("Bash", {"command": "ls"}, cwd, main))
    assert run(GUARD, json.dumps({**data, "agent_id": AGENT_ID})).returncode == 0
