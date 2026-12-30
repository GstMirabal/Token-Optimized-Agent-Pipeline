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


# The `tool_result` block of a refused Bash search, verbatim from a transcript (2026-12-27).
REAL_REFUSAL = json.loads(
    r'{"type": "tool_result", "content": "PreToolUse:Bash hook error: [command hook 2]: graph-first: query the graph'
    r' before a tree search: python3 scripts/graph_query.py (host form: python3 .agents/scripts/graph_query.py)\n",'
    r' "is_error": true, "tool_use_id": "toolu_01DRKpRi4Wx4AJehDnaNJS43"}')
REFUSED_ID = REAL_REFUSAL["tool_use_id"]
REFUSAL_TEXT = REAL_REFUSAL["content"]
QUERY = "python3 scripts/graph_query.py callers a b"


def _use(call_id: str | None, ts: str, name: str = "Bash", command: str = "rg foo scripts") -> dict[str, Any]:
    entry = _call(name, ts, command)
    if call_id is not None:
        entry["message"]["content"][0]["id"] = call_id
    return entry


def _result(**changes: Any) -> dict[str, Any]:
    block = {**REAL_REFUSAL, **changes}
    return {"type": "user", "timestamp": "2026-01-01T00:00:02Z", "gitBranch": BRANCH,
            "message": {"content": [block]}}


def _violations(env: Path, capsys: pytest.CaptureFixture[str], entries: list[dict[str, Any]]) -> list[str]:
    _write(env / "s1.jsonl", entries)
    status = cgu.main([])
    lines = capsys.readouterr().out.splitlines()[:-1]
    assert status == (2 if lines else 0)
    return lines


SEARCH = _use(REFUSED_ID, "2026-01-01T00:00:01Z")
LATER_SEARCH = _use("toolu_later", "2026-01-01T00:00:03Z")
LATER_QUERY = _use("toolu_query", "2026-01-01T00:00:04Z", command=QUERY)


@pytest.mark.parametrize("result", [
    _result(),
    _result(content=REFUSAL_TEXT.replace("hook 2]", "hook 17]")),
    _result(content="PreToolUse:Bash hook error: [command hook 2]: graph-first: guard fault (KeyError); denied\n"),
    _result(content=[{"type": "text", "text": REFUSAL_TEXT}]),
], ids=["real-sample", "other-hook-number", "guard-fault", "list-content"])
@pytest.mark.parametrize("tail", [[], [LATER_QUERY]], ids=["only-search", "then-query"])
def test_blocked_search_is_not_a_violation(
        env: Path, capsys: pytest.CaptureFixture[str], result: dict[str, Any], tail: list[dict[str, Any]]) -> None:
    assert _violations(env, capsys, [SEARCH, result, result, *tail]) == []


def test_blocked_grep_is_not_a_violation(env: Path, capsys: pytest.CaptureFixture[str]) -> None:
    result = _result(content=REFUSAL_TEXT.replace("PreToolUse:Bash", "PreToolUse:Grep"))
    assert _violations(env, capsys, [_use(REFUSED_ID, "2026-01-01T00:00:01Z", name="Grep"), result]) == []


def test_search_that_ran_after_a_blocked_one_is_reported(env: Path, capsys: pytest.CaptureFixture[str]) -> None:
    lines = _violations(env, capsys, [SEARCH, _result(), LATER_SEARCH, LATER_QUERY])
    assert lines == ["s1.jsonl Bash 2026-01-01T00:00:03Z"]


@pytest.mark.parametrize("result", [
    _result(content="Exit code 2\n" + REFUSAL_TEXT),
    _result(is_error=False),
    _result(is_error="true"),
    _result(tool_use_id="toolu_another_call"),
    _result(content=REFUSAL_TEXT.replace("graph-first: ", "other-guard: ")),
    _result(content=REFUSAL_TEXT.replace("PreToolUse:Bash", "PreToolUse:Grep")),
    _result(content=[{"type": "image"}, {"type": "text", "text": REFUSAL_TEXT}]),
    _result(content={"type": "text", "text": REFUSAL_TEXT}),
], ids=["ran-and-quoted", "not-an-error", "is-error-string", "other-id", "other-hook", "other-tool",
        "mixed-list", "object-content"])
def test_result_that_is_not_a_refusal_does_not_excuse(
        env: Path, capsys: pytest.CaptureFixture[str], result: dict[str, Any]) -> None:
    assert _violations(env, capsys, [SEARCH, result]) == ["s1.jsonl Bash 2026-01-01T00:00:01Z"]


def test_call_without_id_is_never_blocked(env: Path, capsys: pytest.CaptureFixture[str]) -> None:
    entries = [_use(None, "2026-01-01T00:00:01Z"), _result(tool_use_id=None)]
    assert _violations(env, capsys, entries) == ["s1.jsonl Bash 2026-01-01T00:00:01Z"]


def test_only_the_blocked_call_of_an_entry_is_skipped(env: Path, capsys: pytest.CaptureFixture[str]) -> None:
    entry = _use(REFUSED_ID, "2026-01-01T00:00:01Z")
    entry["message"]["content"] += _use("toolu_ran", "", name="Grep")["message"]["content"]
    assert _violations(env, capsys, [entry, _result()]) == ["s1.jsonl Grep 2026-01-01T00:00:01Z"]


def test_blocked_query_does_not_count_as_a_query(env: Path, capsys: pytest.CaptureFixture[str]) -> None:
    refused_query = _use(REFUSED_ID, "2026-01-01T00:00:01Z", command=QUERY)
    lines = _violations(env, capsys, [refused_query, _result(), LATER_SEARCH])
    assert lines == ["s1.jsonl Bash 2026-01-01T00:00:03Z"]


# --- the registration date of the graph-first hook (Sprint 066, B-08, D9) ----

REGISTERED = "2026-01-02T00:00:00+00:00"
BEFORE_REGISTRATION = "2026-01-01T00:00:01Z"
AFTER_REGISTRATION = "2026-01-03T00:00:01Z"


def _registered(content: str) -> None:
    dest = Path.cwd() / ".agent_state" / "graph_guard_registered.json"
    dest.parent.mkdir(exist_ok=True)
    dest.write_text(content, encoding="utf-8")


def _dated(value: str) -> None:
    _registered(json.dumps({"registered_at": value}))


def test_a_search_before_the_registration_is_not_judged(
        env: Path, capsys: pytest.CaptureFixture[str]) -> None:
    _write(env / "s1.jsonl", [_call("Grep", BEFORE_REGISTRATION)])
    _dated(REGISTERED)
    assert cgu.main([]) == 0
    assert capsys.readouterr().out.splitlines() == [
        f"judged from: {REGISTERED} (graph-first hook registered at {REGISTERED})",
        "guard: not registered"]


def test_a_search_after_the_registration_is_reported(
        env: Path, capsys: pytest.CaptureFixture[str]) -> None:
    _write(env / "s1.jsonl", [_call("Grep", AFTER_REGISTRATION)])
    _dated(REGISTERED)
    assert cgu.main([]) == 2
    assert f"judged from: {REGISTERED} " in capsys.readouterr().out


@pytest.mark.parametrize("since, status", [
    ("2025-12-01T00:00:00+00:00", 0), ("2026-01-04T00:00:00+00:00", 0),
], ids=["registration-is-later", "since-is-later"])
def test_the_later_of_the_two_bounds_is_used(
        env: Path, capsys: pytest.CaptureFixture[str], since: str, status: int) -> None:
    ts = BEFORE_REGISTRATION if since < REGISTERED else AFTER_REGISTRATION
    _write(env / "s1.jsonl", [_call("Grep", ts)])
    _dated(REGISTERED)
    assert cgu.main(["--since", since]) == status
    used = max(since, REGISTERED)
    assert capsys.readouterr().out.startswith(f"judged from: {used} ")


@pytest.mark.parametrize("content", [
    json.dumps({"registered_at": "2999-01-01T00:00:00+00:00"}), "{not json", "{}", "[]",
    json.dumps({"registered_at": 1}), json.dumps({"registered_at": ""}),
    " " * 5000 + json.dumps({"registered_at": REGISTERED}),
], ids=["future", "not-json", "no-key", "not-an-object", "not-a-string", "empty", "too-long"])
def test_an_unusable_registration_date_exits_2(
        env: Path, capsys: pytest.CaptureFixture[str], content: str) -> None:
    _registered(content)
    assert cgu.main([]) == 2
    captured = capsys.readouterr()
    assert "guard:" not in captured.out
    if "2999" in content:
        assert "2999-01-01T00:00:00+00:00" in captured.err


def test_the_date_is_read_where_the_installer_writes_it() -> None:
    import install

    assert cgu.GUARD_DATE_REL == install.GRAPH_GUARD_DATE_PATH
    assert cgu.GUARD_DATE_KEY == install.GRAPH_GUARD_DATE_KEY
