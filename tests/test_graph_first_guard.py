"""Tests for scripts/graph_first_guard.py (deny-only graph-first hook)."""

from __future__ import annotations

import json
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


def run(script: Path, payload: str) -> subprocess.CompletedProcess:
    """Run a guard copy as `python3 -I` with `payload` on stdin.

    Args:
        script: Path of the guard script.
        payload: Stdin text.

    Returns:
        subprocess.CompletedProcess: The finished process.
    """
    return subprocess.run(
        [sys.executable, "-I", str(script)],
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
