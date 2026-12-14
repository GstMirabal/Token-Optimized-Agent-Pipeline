"""Tests for scripts/check_graph_usage.py on fixture transcripts under tmp_path."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import pytest

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"
sys.path.insert(0, str(SCRIPTS))
import check_graph_usage as cgu
from graph_mcp import SERVER_NAME

BRANCH = "ai-sprint/999"
SECRET_INPUT = "SECRET_TOOL_INPUT_TOKEN"


def _call(name: str, ts: str, command: str | None = None, branch: str = BRANCH) -> dict[str, Any]:
    tool_input: dict[str, Any] = {"pattern": SECRET_INPUT}
    if command is not None:
        tool_input = {"command": command}
    block = {"type": "tool_use", "name": name, "input": tool_input}
    return {"type": "assistant", "timestamp": ts, "gitBranch": branch, "message": {"content": [block]}}


def _write(path: Path, entries: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(json.dumps(entry) for entry in entries) + "\n", encoding="utf-8")


@pytest.fixture
def env(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A project under tmp_path with an empty transcript directory; returns that directory."""
    project = tmp_path / "project"
    (project / "docs").mkdir(parents=True)
    (project / "docs" / "active_state.json").write_text(
        json.dumps({"current_sprint": {"branch": BRANCH}}), encoding="utf-8")
    projects = tmp_path / "projects"
    monkeypatch.setattr(cgu, "PROJECTS", projects)
    monkeypatch.chdir(project)
    directory = projects / cgu.project_slug(project)
    directory.mkdir(parents=True)
    return directory


def test_grep_before_query_exits_2_without_tool_input(env: Path, capsys: pytest.CaptureFixture[str]) -> None:
    _write(env / "s1.jsonl", [
        _call("Grep", "2026-01-01T00:00:01Z"),
        _call("Bash", "2026-01-01T00:00:02Z", "python3 scripts/graph_query.py callers a b"),
    ])
    assert cgu.main([]) == 2
    out = capsys.readouterr()
    assert out.out.splitlines()[:-1] == ["s1.jsonl Grep 2026-01-01T00:00:01Z"]
    assert out.out.splitlines()[-1].startswith("guard: ")
    assert SECRET_INPUT not in out.out + out.err


def test_bash_search_prefix_is_case_insensitive(env: Path, capsys: pytest.CaptureFixture[str]) -> None:
    _write(env / "s1.jsonl", [_call("bash", "2026-01-01T00:00:01Z", "  RG foo scripts")])
    assert cgu.main([]) == 2
    out = capsys.readouterr().out
    assert out.splitlines()[:-1] == ["s1.jsonl bash 2026-01-01T00:00:01Z"]
    assert out.splitlines()[-1].startswith("guard: ")


def test_query_first_exits_0(env: Path) -> None:
    _write(env / "s1.jsonl", [
        _call("Bash", "2026-01-01T00:00:01Z", "python3 scripts/graph_query.py dependents scripts/a.py"),
        _call("Grep", "2026-01-01T00:00:02Z"),
    ])
    assert cgu.main([]) == 0


def test_mcp_tool_of_server_name_counts_as_query(env: Path) -> None:
    _write(env / "s1.jsonl", [
        _call(f"mcp__{SERVER_NAME}__callers", "2026-01-01T00:00:01Z"),
        _call("Glob", "2026-01-01T00:00:02Z"),
    ])
    assert cgu.main([]) == 0


def test_other_mcp_server_is_not_a_query(env: Path) -> None:
    _write(env / "s1.jsonl", [
        _call("mcp__graphify__query_graph", "2026-01-01T00:00:01Z"),
        _call("Grep", "2026-01-01T00:00:02Z"),
    ])
    assert cgu.main([]) == 2


def test_entries_before_since_are_ignored(env: Path) -> None:
    _write(env / "s1.jsonl", [_call("Grep", "2026-01-01T00:00:01Z")])
    assert cgu.main(["--since", "2026-02-01T00:00:00+00:00"]) == 0
    assert cgu.main(["--since", "2025-12-01"]) == 2


def test_subagent_transcript_is_judged(env: Path, capsys: pytest.CaptureFixture[str]) -> None:
    _write(env / "sess" / "subagents" / "a.jsonl", [_call("Grep", "2026-01-01T00:00:01Z")])
    assert cgu.main([]) == 2
    assert capsys.readouterr().out.startswith("sess/subagents/a.jsonl Grep")


def test_missing_directory_exits_2(env: Path, monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setattr(cgu, "PROJECTS", tmp_path / "absent")
    assert cgu.main([]) == 2


def test_unreadable_transcript_exits_2(env: Path) -> None:
    (env / "bad.jsonl").write_text("not json\n", encoding="utf-8")
    assert cgu.main([]) == 2


def test_non_object_line_exits_2(env: Path) -> None:
    (env / "bad.jsonl").write_text("[1, 2]\n", encoding="utf-8")
    assert cgu.main([]) == 2


def test_invalid_since_exits_2(env: Path) -> None:
    assert cgu.main(["--since", "yesterday"]) == 2


def test_unexpected_exception_exits_2(env: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    def boom(*_args: object) -> int:
        raise KeyError("unexpected")

    monkeypatch.setattr(cgu, "check", boom)
    assert cgu.main([]) == 2


def test_current_sprint_without_adding_commit_exits_2(
        env: Path, monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    _write(env / "s1.jsonl", [_call("Grep", "2026-01-01T00:00:01Z")])
    not_a_repo = tmp_path / "not_a_repo"
    not_a_repo.mkdir()
    monkeypatch.setattr(cgu, "agents_root", lambda: not_a_repo)
    assert cgu.commit_bound(not_a_repo) == ""
    assert cgu.main(["--current-sprint"]) == 2


def test_current_sprint_selects_branch_transcripts(env: Path, capsys: pytest.CaptureFixture[str]) -> None:
    _write(env / "mine.jsonl", [_call("Grep", "2026-01-01T00:00:01Z")])
    _write(env / "other.jsonl", [_call("Grep", "2026-01-01T00:00:01Z", branch="main")])
    assert cgu.main(["--current-sprint", "--since", "2025-01-01"]) == 2
    out = capsys.readouterr().out
    assert out.splitlines()[:-1] == ["mine.jsonl Grep 2026-01-01T00:00:01Z"]
    assert out.splitlines()[-1].startswith("guard: ")


def test_current_sprint_other_branch_only_exits_0(env: Path) -> None:
    _write(env / "other.jsonl", [_call("Grep", "2026-01-01T00:00:01Z", branch="main")])
    assert cgu.main(["--current-sprint", "--since", "2025-01-01"]) == 0


def test_writes_no_file(env: Path, tmp_path: Path) -> None:
    _write(env / "s1.jsonl", [_call("Grep", "2026-01-01T00:00:01Z")])
    before = sorted(p.relative_to(tmp_path) for p in tmp_path.rglob("*"))
    cgu.main([])
    assert sorted(p.relative_to(tmp_path) for p in tmp_path.rglob("*")) == before


def _raw(path: Path, lines: list[str]) -> None:
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _line(entry: dict[str, Any]) -> str:
    return json.dumps(entry)


def test_truncated_transcript_of_another_branch_is_skipped(env: Path) -> None:
    other = _line(_call("Grep", "2026-01-01T00:00:01Z", branch="main"))
    _raw(env / "other.jsonl", [other, other[:20]])
    assert cgu.main(["--current-sprint", "--since", "2025-01-01"]) == 0


def test_truncated_last_line_in_branch_is_judged(env: Path, capsys: pytest.CaptureFixture[str]) -> None:
    mine = _line(_call("Grep", "2026-01-01T00:00:01Z"))
    _raw(env / "mine.jsonl", [mine, mine[:20]])
    assert cgu.main(["--current-sprint", "--since", "2025-01-01"]) == 2
    out = capsys.readouterr()
    assert out.out.splitlines()[0] == "mine.jsonl Grep 2026-01-01T00:00:01Z"
    assert out.err.splitlines() == ["mine.jsonl partial"]


def test_truncated_last_line_in_branch_without_violation_exits_0(env: Path, capsys: pytest.CaptureFixture[str]) -> None:
    mine = _line(_call("Bash", "2026-01-01T00:00:01Z", "ls"))
    _raw(env / "mine.jsonl", [mine, mine[:20]])
    assert cgu.main(["--current-sprint", "--since", "2025-01-01"]) == 0
    assert capsys.readouterr().err.splitlines() == ["mine.jsonl partial"]


def test_unreadable_middle_line_in_branch_exits_2(env: Path) -> None:
    mine = _line(_call("Bash", "2026-01-01T00:00:01Z", "ls"))
    _raw(env / "mine.jsonl", [mine, mine[:20], mine])
    assert cgu.main(["--current-sprint", "--since", "2025-01-01"]) == 2


def test_truncated_last_line_without_current_sprint_exits_2(env: Path) -> None:
    mine = _line(_call("Bash", "2026-01-01T00:00:01Z", "ls"))
    _raw(env / "mine.jsonl", [mine, mine[:20]])
    assert cgu.main([]) == 2


def _with_path(name: str, path: str | None) -> dict[str, Any]:
    entry = _call(name, "2026-01-01T00:00:01Z")
    tool_input = {"pattern": "x"} if path is None else {"pattern": "x", "path": path}
    entry["message"]["content"][0]["input"] = tool_input
    return entry


def test_glob_is_not_a_search(env: Path) -> None:
    _write(env / "s1.jsonl", [_call("Glob", "2026-01-01T00:00:01Z")])
    assert cgu.main([]) == 0


def test_grep_with_file_path_is_not_a_search(env: Path) -> None:
    target = env.parent / "target.txt"
    target.write_text("x", encoding="utf-8")
    _write(env / "s1.jsonl", [_with_path("Grep", str(target))])
    assert cgu.main([]) == 0


def test_grep_with_relative_file_path_resolves_against_entry_cwd(env: Path, tmp_path: Path) -> None:
    (tmp_path / "work").mkdir()
    (tmp_path / "work" / "f.txt").write_text("x", encoding="utf-8")
    entry = _with_path("Grep", "f.txt")
    entry["cwd"] = str(tmp_path / "work")
    _write(env / "s1.jsonl", [entry])
    assert cgu.main([]) == 0


def test_grep_with_missing_path_is_a_search(env: Path, tmp_path: Path) -> None:
    _write(env / "s1.jsonl", [_with_path("Grep", str(tmp_path / "absent.txt"))])
    assert cgu.main([]) == 2


def _settings(project: Path, content: str) -> None:
    (project / ".claude").mkdir(exist_ok=True)
    (project / ".claude" / "settings.json").write_text(content, encoding="utf-8")


def test_guard_registered_line(env: Path, capsys: pytest.CaptureFixture[str]) -> None:
    settings = {"hooks": {"PreToolUse": [{"matcher": "Grep", "hooks": [
        {"type": "command", "command": "python3 -I .agents/scripts/graph_first_guard.py"}]}]}}
    _settings(Path.cwd(), json.dumps(settings))
    assert cgu.main([]) == 0
    assert capsys.readouterr().out.splitlines()[-1] == "guard: registered"


def test_guard_not_registered_variants(env: Path, capsys: pytest.CaptureFixture[str]) -> None:
    project = Path.cwd()
    assert cgu.main([]) == 0
    assert capsys.readouterr().out.splitlines()[-1] == "guard: not registered"
    for content in ("{not json", json.dumps({"hooks": {"PostToolUse": [
            {"hooks": [{"command": "graph_first_guard.py"}]}]}}), json.dumps({"hooks": []})):
        _settings(project, content)
        assert cgu.main([]) == 0
        assert capsys.readouterr().out.splitlines()[-1] == "guard: not registered"


def test_guard_line_follows_violation_lines(env: Path, capsys: pytest.CaptureFixture[str]) -> None:
    _write(env / "s1.jsonl", [_call("Grep", "2026-01-01T00:00:01Z")])
    assert cgu.main([]) == 2
    assert capsys.readouterr().out.splitlines()[-1] == "guard: not registered"


def test_missing_directory_prints_no_guard_line(
        env: Path, monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    monkeypatch.setattr(cgu, "PROJECTS", tmp_path / "absent")
    assert cgu.main([]) == 2
    assert "guard:" not in capsys.readouterr().out
