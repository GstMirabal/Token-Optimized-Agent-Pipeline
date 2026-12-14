"""Tests for scripts/capability_usage.py with synthetic fixtures only."""

from __future__ import annotations

import json
import logging
import sys
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
import capability_usage as cu

SENTINEL = "SENTINEL-MESSAGE-TEXT-9f3a"

AGENT_FILE = """# Agent Assignment

| # | Target | Operation | Assignee | Ruleset |
| :--- | :--- | :--- | :--- | :--- |
| A-01 | `x.md` | create | `doc_orchestrator` | `agents/doc_orchestrator.md` |
| A-02 | `y.py` | create | `implementer_agent` | `agents/doc_orchestrator.md` |
| A-02 | `y.py` | create | `implementer_agent` | dup row |
| A-03 | `z.py` | create | `ghost_agent` | unknown |
"""

SKILL_FILE = """# Skill Assignment

| Unit | Skills | Reason |
| :--- | :--- | :--- |
| O-01 | `python-quality-auditor`, `env-shielding-auditor` | uses `graphify` in prose |
| O-02 | none | nothing |
"""


def use(use_id: str, name: str, tool_input: dict) -> dict:
    """An assistant record holding one tool_use block."""
    return {"type": "assistant", "message": {"id": "m" + use_id, "content": [
        {"type": "text", "text": SENTINEL},
        {"type": "tool_use", "id": use_id, "name": name, "input": tool_input}]}}


def write_jsonl(path: Path, records: list, extra: str = "") -> None:
    """Write records as JSONL, then raw extra text."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(json.dumps(r) for r in records) + "\n" + extra, encoding="utf-8")


@pytest.fixture
def world(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> dict:
    """Fixture transcripts, sprints and a framework root under tmp_path."""
    transcripts = tmp_path / "transcripts"
    write_jsonl(transcripts / "s1.jsonl", [
        use("u1", "Agent", {"subagent_type": "doc_orchestrator", "prompt": SENTINEL}),
        use("u2", "Agent", {"subagent_type": "doc_orchestrator"}),
        use("u3", "Skill", {"skill": "graphify"}),
        use("u4", "Bash", {"command": SENTINEL}),
        use("u5", "Agent", {"prompt": "no subagent type"}),
    ], extra="not json at all\n{broken\n")
    write_jsonl(transcripts / "s1" / "subagents" / "a.jsonl", [
        use("u2", "Agent", {"subagent_type": "doc_orchestrator"}),
        use("u6", "Task", {"subagent_type": "qa_agent"}),
    ])
    sprints = tmp_path / "sprints"
    (sprints / "001-x").mkdir(parents=True)
    (sprints / "001-x" / "agent_assignment.md").write_text(AGENT_FILE, encoding="utf-8")
    (sprints / "001-x" / "skill_assignment.md").write_text(SKILL_FILE, encoding="utf-8")
    (sprints / "002-y").mkdir()
    (sprints / "002-y" / "agent_assignment.md").write_text("no table here\n", encoding="utf-8")
    root = tmp_path / "root"
    for name in ("doc_orchestrator", "implementer_agent", "qa_agent", "idle_agent"):
        (root / "agents").mkdir(parents=True, exist_ok=True)
        (root / "agents" / f"{name}.md").write_text("x", encoding="utf-8")
    (root / "agents" / "README.md").write_text("x", encoding="utf-8")
    for name in ("graphify", "python-quality-auditor", "env-shielding-auditor", "idle-skill"):
        (root / "skills" / name).mkdir(parents=True, exist_ok=True)
    (root / "skills" / "manifest.json").write_text("{}", encoding="utf-8")
    monkeypatch.setattr(cu, "agents_root", lambda: root)
    return {"transcripts": transcripts, "sprints": sprints, "root": root}


def run(world: dict, *extra: str) -> list[str]:
    """CLI arguments pointing at the fixture directories."""
    return ["--transcripts-dir", str(world["transcripts"]),
            "--sprints-dir", str(world["sprints"]), *extra]


def test_counts_agent_and_skill_invocations(world: dict) -> None:
    report = cu.build_report(world["transcripts"], world["sprints"], world["root"])
    assert report["agent_invocations"] == {"doc_orchestrator": 2, "qa_agent": 1}
    assert report["skill_invocations"] == {"graphify": 1}
    assert report["transcript_files"] == 2


def test_malformed_lines_are_skipped_and_counted(world: dict) -> None:
    report = cu.build_report(world["transcripts"], world["sprints"], world["root"])
    assert report["malformed_lines"] == 2


def test_never_prints_message_text(world: dict, capsys: pytest.CaptureFixture) -> None:
    assert cu.main(run(world)) == 0
    assert cu.main(run(world, "--json")) == 0
    captured = capsys.readouterr()
    assert SENTINEL not in captured.out + captured.err


def test_counts_assignment_rows(world: dict) -> None:
    report = cu.build_report(world["transcripts"], world["sprints"], world["root"])
    assert report["agent_assignments"] == {"doc_orchestrator": 1, "implementer_agent": 1}
    assert report["skill_assignments"] == {"env-shielding-auditor": 1, "python-quality-auditor": 1}
    assert report["files_without_rows"] == ["002-y/agent_assignment.md"]


def test_missing_transcripts_dir_exits_2(world: dict, tmp_path: Path,
                                         capsys: pytest.CaptureFixture) -> None:
    args = ["--transcripts-dir", str(tmp_path / "absent"), "--sprints-dir", str(world["sprints"])]
    assert cu.main(args) == 2
    assert "not found" in capsys.readouterr().err


def test_bad_argument_exits_2() -> None:
    with pytest.raises(SystemExit) as raised:
        cu.main(["--no-such-flag"])
    assert raised.value.code == 2


def test_json_shape(world: dict, capsys: pytest.CaptureFixture) -> None:
    assert cu.main(run(world, "--json")) == 0
    report = json.loads(capsys.readouterr().out)
    assert set(report) == {
        "agent_invocations", "skill_invocations", "malformed_lines", "transcript_files",
        "agent_assignments", "skill_assignments", "files_without_rows",
        "unused_in_transcripts", "unused_in_assignments"}


def test_zero_usage_listing(world: dict) -> None:
    report = cu.build_report(world["transcripts"], world["sprints"], world["root"])
    assert report["unused_in_transcripts"]["agents"] == ["idle_agent", "implementer_agent"]
    assert report["unused_in_transcripts"]["skills"] == [
        "env-shielding-auditor", "idle-skill", "python-quality-auditor"]
    assert report["unused_in_assignments"]["agents"] == ["idle_agent", "qa_agent"]
    assert "idle-skill" in report["unused_in_assignments"]["skills"]


def test_human_table_lists_names_and_counts(world: dict, capsys: pytest.CaptureFixture) -> None:
    assert cu.main(run(world)) == 0
    out = capsys.readouterr().out
    assert "doc_orchestrator" in out and "unused_in_transcripts" in out


def test_fault_boundary_exits_2_and_logs(world: dict, monkeypatch: pytest.MonkeyPatch,
                                         capsys: pytest.CaptureFixture,
                                         caplog: pytest.LogCaptureFixture) -> None:
    def boom(*_args: object) -> dict:
        raise RuntimeError("unexpected")

    monkeypatch.setattr(cu, "build_report", boom)
    with caplog.at_level(logging.ERROR, logger="capability_usage"):
        assert cu.main(run(world)) == 2
    assert "unexpected" in capsys.readouterr().err
    assert "unexpected" in caplog.text
