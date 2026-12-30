"""Tests for scripts/check_gate_log.py.

A gate proven only on a healthy tree proves nothing — fixtures must fail.
Sprint ids below 31 are skipped (historical APPROVED/REJECTED without Class).

The `_strip_html_comments` / commented-row cases exercise U13's fix for
`KI-046-3`: `gate_tables()` used to scan raw lines, so a commented example
row placed below a real Verdict header was parsed as data.
"""

from __future__ import annotations

import importlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
CHECK = REPO / "scripts" / "check_gate_log.py"
SCRIPTS = REPO / "scripts"
QA_RULE = REPO / "rules" / "qa_and_testing.md"

GATE_HEADER = "Gate | Round | Verdict | Class | Notes"


def _run(*args: str, cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(CHECK), *args],
        cwd=cwd or REPO,
        capture_output=True,
        text=True,
        check=False,
    )


def _log(tmp_path: Path, sprint_name: str, body: str) -> Path:
    sprint = tmp_path / "docs" / "sprints" / sprint_name
    sprint.mkdir(parents=True)
    (sprint / "SPRINT_LOG.md").write_text(body, encoding="utf-8")
    return sprint


def _phase7(*rows: str) -> str:
    lines = [
        "# Sprint Log",
        "",
        "## Phase 7 — Quality Gate",
        "",
        f"| {GATE_HEADER} |",
        "| :--- | :--- | :--- | :--- | :--- |",
        *rows,
        "",
    ]
    return "\n".join(lines)


def _section_four(text: str) -> str:
    start = text.find("## 4.")
    if start < 0:
        return ""
    end = text.find("\n## ", start + 1)
    return text[start:] if end < 0 else text[start:end]


def test_historical_030_is_skipped() -> None:
    """Pre-031 logs have no Class column; skip must be exit 0."""
    result = _run("--sprint-dir", "docs/sprints/030-core-pipeline")
    assert result.returncode == 0, result.stderr


def test_rejected_without_class_fails(tmp_path: Path) -> None:
    sprint = _log(
        tmp_path,
        "031-core-pipeline",
        _phase7("| QA (structural) | 1 | **REJECTED** | | missing class |"),
    )
    result = _run("--sprint-dir", str(sprint))
    assert result.returncode == 2
    combined = result.stderr.lower() + result.stdout.lower()
    assert "class" in combined or "rejected" in combined


def test_record_with_testifying_passes(tmp_path: Path) -> None:
    sprint = _log(
        tmp_path,
        "031-core-pipeline",
        _phase7("| QA (structural) | 1 | **RECORD** | testifying | stale comment |"),
    )
    result = _run("--sprint-dir", str(sprint))
    assert result.returncode == 0, result.stderr


def test_three_record_rows_are_not_a_remediation_streak(tmp_path: Path) -> None:
    sprint = _log(
        tmp_path,
        "031-core-pipeline",
        _phase7(
            "| QA (structural) | 1 | **RECORD** | testifying | a |",
            "| QA (structural) | 2 | **RECORD** | testifying | b |",
            "| Tester (functional) | 1 | **RECORD** | testifying | c |",
        ),
    )
    result = _run("--sprint-dir", str(sprint))
    assert result.returncode == 0, result.stderr


def test_qa_and_testing_section_4_names_record() -> None:
    """Live instructing rule must name RECORD in §4 (fails until R1)."""
    section = _section_four(QA_RULE.read_text(encoding="utf-8"))
    assert "RECORD" in section
    assert "testifying" in section.lower() or "instruct" in section.lower()


# --- U20 (KI-046-3): HTML-comment stripping in gate_tables() -------------------


@pytest.fixture
def check_mod():
    """Import scripts/check_gate_log.py as ``check_gate_log`` (sibling style)."""
    sys.path.insert(0, str(SCRIPTS))
    sys.modules.pop("check_gate_log", None)
    try:
        yield importlib.import_module("check_gate_log")
    finally:
        sys.modules.pop("check_gate_log", None)
        if str(SCRIPTS) in sys.path:
            sys.path.remove(str(SCRIPTS))


def _gate_table(*rows: str) -> str:
    """A minimal SPRINT_LOG-shaped Quality Gate section."""
    lines = [
        "## Quality Gate",
        "",
        f"| {GATE_HEADER} |",
        "| :--- | :--- | :--- | :--- | :--- |",
        *rows,
        "",
    ]
    return "\n".join(lines)


def test_strip_removes_single_line_comment(check_mod) -> None:
    assert check_mod._strip_html_comments("keep <!-- drop --> tail") == "keep  tail"


def test_strip_removes_multiline_region(check_mod) -> None:
    text = "before\n<!--\n| fake | row |\n-->\nafter"
    assert check_mod._strip_html_comments(text) == "before\n\nafter"


def test_strip_unclosed_comment_truncates_to_eof(check_mod) -> None:
    text = "keep me\n<!-- dangling\n| QA | 1 | BOGUS | charter | x |\n"
    assert check_mod._strip_html_comments(text) == "keep me\n"


def test_strip_returns_text_without_comment_unchanged(check_mod) -> None:
    text = "line one\nline two\n"
    assert check_mod._strip_html_comments(text) == text


def _parsed_rows(check_mod, body: str) -> list[list[str]]:
    return [row for _, rows in check_mod.gate_tables(body) for row in rows]


def test_commented_bogus_row_is_not_parsed_or_flagged(check_mod) -> None:
    """A bogus verdict sealed inside <!-- ... --> yields no finding.

    The real row still parses. First half fails against HEAD, which scans
    raw lines and flags the commented ``BOGUS`` row.
    """
    body = _gate_table(
        "| QA Agent (Gate 1) | 1 | APPROVED |  | real row | <!--",
        "| QA Agent (Gate 1) | 1 | BOGUS | charter | example |",
        "-->",
    )
    rows = _parsed_rows(check_mod, body)
    assert any(row[:3] == ["QA Agent (Gate 1)", "1", "APPROVED"] for row in rows)
    assert not any("BOGUS" in cell for row in rows for cell in row)
    assert check_mod.collect_findings(body, 47) == []


def test_uncommented_bogus_row_is_flagged(check_mod) -> None:
    """Move the same bogus row out of the comment: a finding is raised."""
    body = _gate_table(
        "| QA Agent (Gate 1) | 1 | APPROVED |  | real row |",
        "| QA Agent (Gate 1) | 1 | BOGUS | charter | example |",
    )
    findings = check_mod.collect_findings(body, 47)
    assert any("BOGUS" in item for item in findings)


def test_valid_table_produces_zero_findings(check_mod) -> None:
    """Regression: every allowed verdict/class combination stays clean."""
    body = _gate_table(
        "| QA Agent (Gate 1) | 1 | APPROVED |  | ruff clean |",
        "| QA Agent (Gate 1) | 2 | REJECTED | charter | bounced |",
        "| Tester Agent (Gate 2) | 1 | REJECTED | instructing | logic gap |",
        "| Tester Agent (Gate 2) | 2 | RECORD | testifying | recorded |",
    )
    assert check_mod.collect_findings(body, 47) == []


def test_sprint_dir_with_commented_stub_exits_zero(tmp_path: Path) -> None:
    """A SPRINT_LOG stub whose example rows sit in a comment passes --sprint-dir."""
    sprint = tmp_path / "047-core-pipeline"
    sprint.mkdir()
    body = "\n".join(
        [
            "# Sprint Log",
            "",
            "## Quality Gate",
            "",
            "<!--",
            "Verdict vocabulary (rules/qa_and_testing.md §4, RA-17):",
            "  | QA Agent (Gate 1)     | 1 | BOGUS  | charter | example only |",
            "  | Tester Agent (Gate 2) | 1 | RECORD | testifying | example only |",
            "-->",
            "",
            f"| {GATE_HEADER} |",
            "| :--- | :--- | :--- | :--- | :--- |",
            "",
        ]
    )
    (sprint / "SPRINT_LOG.md").write_text(body, encoding="utf-8")
    result = _run("--sprint-dir", str(sprint))
    assert result.returncode == 0, result.stderr


# --- W09: advisory `escape rows: N` count ---------------------------------------

HEADER6 = "Gate | Round | Verdict | Class | Severity | Notes"


def _phase7_six(*rows: str) -> str:
    lines = [
        "# Sprint Log",
        "",
        f"| {HEADER6} |",
        "| :--- | :--- | :--- | :--- | :--- | :--- |",
        *rows,
        "",
    ]
    return "\n".join(lines)


def test_two_escape_rows_counted_and_exit_unchanged(tmp_path: Path) -> None:
    sprint = _log(
        tmp_path,
        "057-core-pipeline",
        _phase7_six(
            "| QA (Gate 1) | 1 | APPROVED |  | S2 | escape: found later |",
            "| QA (Gate 1) | 2 | **REJECTED** | charter | S1 | an `escape` row |",
        ),
    )
    result = _run("--sprint-dir", str(sprint))
    assert result.returncode == 0, result.stderr
    assert "escape rows: 2" in result.stdout


def test_escape_count_does_not_mask_a_failing_exit(tmp_path: Path) -> None:
    sprint = _log(
        tmp_path,
        "057-core-pipeline",
        _phase7_six("| QA (Gate 1) | 1 | **REJECTED** |  | S1 | escape |"),
    )
    result = _run("--sprint-dir", str(sprint))
    assert result.returncode == 2
    assert "escape rows: 1" in result.stdout


def test_escape_outside_notes_or_inside_longer_word_not_counted(check_mod) -> None:
    body = _phase7_six(
        "| escape | 1 | APPROVED |  | S2 | escaped the gate |",
        "| QA (Gate 1) | 2 | APPROVED |  | S2 | no escapement here |",
        "| QA (Gate 1) | 3 | APPROVED |  | escape | clean |",
    )
    assert check_mod.count_escape_rows(body) == 0


def test_legacy_five_column_log_counts_zero_with_same_exit(tmp_path: Path) -> None:
    sprint = _log(
        tmp_path,
        "031-core-pipeline",
        _phase7("| QA (structural) | 1 | **RECORD** | testifying | stale comment |"),
    )
    result = _run("--sprint-dir", str(sprint))
    assert result.returncode == 0, result.stderr
    assert "escape rows: 0" in result.stdout


def test_escaped_pipe_in_a_cell_does_not_shift_the_verdict_column(check_mod) -> None:
    """An escaped pipe in the Gate cell keeps Verdict in its column (KI-057-3)."""
    body = _gate_table(
        r"| QA Agent \| Gate 1 | 1 | APPROVED |  | clean |",
    )
    assert check_mod.collect_findings(body, 47) == []
    assert _parsed_rows(check_mod, body)[0][:3] == ["QA Agent | Gate 1", "1", "APPROVED"]


# --- B-04 (R-4): Remediation notes required before a round >= 2 gate row --------

NOTES_HEADER = "| Gate | Round | Command | Exit |\n| :--- | :--- | :--- | :--- |"
ROUND2 = [
    r"| QA Agent \| Gate 1 | 1 | REJECTED | charter | S1 |",
    r"| QA Agent \| Gate 1 | 2 | APPROVED |  | none |",
]


def _notes_log(*note_rows: str) -> str:
    gate = "\n".join(
        [
            "| Gate | Round | Verdict | Class | Notes |",
            "| :--- | :--- | :--- | :--- | :--- |",
            *[r.rsplit("|", 2)[0] + "| x |" for r in ROUND2],
        ]
    )
    notes = NOTES_HEADER + "\n" + "\n".join(note_rows) if note_rows else ""
    return f"## Quality Gate\n\n{gate}\n\n## Remediation notes\n\n{notes}\n"


def _notes_exit(tmp_path: Path, sprint: str, *note_rows: str) -> int:
    sprint_dir = _log(tmp_path, sprint, _notes_log(*note_rows))
    return _run("--sprint-dir", str(sprint_dir)).returncode


GOOD = r"| QA Agent \| Gate 1 | 1 | `make verify` | 0 |"


def test_round_two_with_note_passes(tmp_path: Path) -> None:
    assert _notes_exit(tmp_path, "058-core-pipeline", GOOD) == 0


def test_round_two_without_note_fails(tmp_path: Path) -> None:
    assert _notes_exit(tmp_path, "058-core-pipeline") == 2


def test_note_without_exit_code_fails(tmp_path: Path) -> None:
    row = r"| QA Agent \| Gate 1 | 1 | `make verify` |  |"
    assert _notes_exit(tmp_path, "058-core-pipeline", row) == 2


def test_note_without_backticked_command_fails(tmp_path: Path) -> None:
    row = r"| QA Agent \| Gate 1 | 1 | make verify | 0 |"
    assert _notes_exit(tmp_path, "058-core-pipeline", row) == 2


def test_note_for_wrong_gate_or_round_fails(tmp_path: Path) -> None:
    wrong_gate = r"| Tester \| Gate 2 | 1 | `make verify` | 0 |"
    assert _notes_exit(tmp_path, "058-core-pipeline", wrong_gate) == 2
    wrong_round = r"| QA Agent \| Gate 1 | 2 | `make verify` | 0 |"
    assert _notes_exit(tmp_path / "b", "058-core-pipeline", wrong_round) == 2


def test_round_one_only_passes(tmp_path: Path) -> None:
    body = _phase7(r"| QA Agent \| Gate 1 | 1 | REJECTED | charter | S1 |")
    sprint_dir = _log(tmp_path, "058-core-pipeline", body)
    assert _run("--sprint-dir", str(sprint_dir)).returncode == 0


def test_historical_log_without_notes_is_not_examined(tmp_path: Path) -> None:
    assert _notes_exit(tmp_path, "057-core-pipeline") == 0


# --- Plan D37 M-03: a missing --sprint-dir and an unresolved anchor exit 2 ---


def test_missing_sprint_dir_exits_2(tmp_path: Path) -> None:
    result = _run("--sprint-dir", str(tmp_path / "docs" / "sprints" / "059-typo"))
    assert result.returncode == 2, result.stdout


def test_current_sprint_from_a_subdirectory_exits_2_on_a_missing_directory(
    tmp_path: Path,
) -> None:
    (tmp_path / ".git").mkdir()
    (tmp_path / "docs" / "sprints").mkdir(parents=True)
    (tmp_path / "docs" / "active_state.json").write_text(
        '{"current_sprint": {"id": "059"}}', encoding="utf-8"
    )
    result = _run("--current-sprint", cwd=tmp_path / "docs")
    assert result.returncode == 2, result.stdout + result.stderr


# --- E-01 (RV-8): one Gate findings row per S0-S2 finding -----------------------

SEV_HEADER = "| Gate | Round | Verdict | Class | Severity | Notes |\n| :--- | :--- | :--- | :--- | :--- | :--- |"
FINDINGS_HEADER = "### Gate findings\n\n| Round | ID | Severity | File:line | Check |\n| :--- | :--- | :--- | :--- | :--- |"
QA_ROW_S2 = r"| QA Agent \| Gate 1 | 1 | REJECTED | charter | S2 | R1-1 and T1-2 open. |"


def _findings_log(gate_rows: list[str], finding_rows: list[str]) -> str:
    gate = "\n".join([SEV_HEADER, *gate_rows])
    findings = "\n".join([FINDINGS_HEADER, *finding_rows])
    return f"## Quality Gate\n\n{gate}\n\n{findings}\n"


def _findings_exit(tmp_path: Path, sprint: str, gate_rows: list[str], finding_rows: list[str]) -> int:
    sprint_dir = _log(tmp_path, sprint, _findings_log(gate_rows, finding_rows))
    return _run("--sprint-dir", str(sprint_dir)).returncode


def test_s0_s2_finding_without_row_fails(tmp_path: Path) -> None:
    assert _findings_exit(tmp_path, "060-core-pipeline", [QA_ROW_S2], []) == 2


def test_s0_s2_finding_ids_each_need_a_row(tmp_path: Path) -> None:
    only_one = ["| 1 | R1-1 | S2 | `scripts/x.py:1` | `grep -c x y` |"]
    assert _findings_exit(tmp_path, "060-core-pipeline", [QA_ROW_S2], only_one) == 2


def test_s0_s2_findings_with_rows_pass(tmp_path: Path) -> None:
    rows = [
        "| 1 | R1-1 | S2 | `scripts/x.py:1` | `grep -c x y` |",
        "| 1 | T1-2 | S2 | `scripts/x.py:2` | `grep -c x y` |",
    ]
    assert _findings_exit(tmp_path, "060-core-pipeline", [QA_ROW_S2], rows) == 0


def test_s3_and_none_rows_need_no_finding_row(tmp_path: Path) -> None:
    gate = [
        r"| QA Agent \| Gate 1 | 1 | RECORD | testifying | S3 | R1-3 (S3) noted. |",
        r"| Tester Agent \| Gate 2 | 1 | APPROVED |  | none | no findings. |",
    ]
    assert _findings_exit(tmp_path, "060-core-pipeline", gate, []) == 0


def test_s2_row_without_a_cited_id_needs_a_round_row(tmp_path: Path) -> None:
    gate = [r"| QA Agent \| Gate 1 | 1 | RECORD | testifying | S2 | one finding. |"]
    assert _findings_exit(tmp_path, "060-core-pipeline", gate, []) == 2
    row = ["| 1 | R1-1 | S2 | `scripts/x.py:1` | `grep -c x y` |"]
    assert _findings_exit(tmp_path / "b", "060-core-pipeline", gate, row) == 0


def test_findings_check_skips_sprints_before_060(tmp_path: Path) -> None:
    assert _findings_exit(tmp_path, "059-core-pipeline", [QA_ROW_S2], []) == 0


# --- C-05 (plan row 10): consecutive rounds per gate, no commented gate rows ----

TEMPLATE = REPO / "docs" / "standards" / "templates" / "SPRINT_LOG_TEMPLATE.md"
TABLE_RULE = "| :--- | :--- | :--- | :--- | :--- | :--- |\n"


def _gate_row(gate: str, rnd: int, verdict: str = "RECORD") -> str:
    """One six-column gate row; a round >= 2 gets its note from ``_rounds_log``."""
    klass = {"RECORD": "testifying", "REJECTED": "charter"}.get(verdict, "")
    return f"| {gate} | {rnd} | {verdict} | {klass} | none | x |"


def _rounds_log(visible: list[str], commented: list[str] | None = None) -> str:
    """The real template with rows added to its example comment and gate table.

    Args:
        visible: Rows placed under the Quality Gate table header.
        commented: Rows placed after the template's example rows, inside the
            HTML comment.

    Returns:
        str: A SPRINT_LOG.md body with a Remediation note for every round.
    """
    text = TEMPLATE.read_text(encoding="utf-8")
    hidden = "".join(f"{row}\n" for row in commented or [])
    text = text.replace("-->\n\n| Gate | Round | Verdict", hidden + "-->\n\n| Gate | Round | Verdict")
    body = "".join(f"{row}\n" for row in visible)
    text = text.replace(TABLE_RULE, TABLE_RULE + body, 1)
    notes = "".join(
        f"| {gate} | {rnd} | `make verify` | 0 |\n"
        for gate in ("QA Agent (Gate 1)", "Tester Agent (Gate 2)", "QA")
        for rnd in range(1, 6)
    )
    return text.replace("| Gate | Round | Command | Exit |\n| :--- | :--- | :--- | :--- |\n",
                        "| Gate | Round | Command | Exit |\n| :--- | :--- | :--- | :--- |\n" + notes)


def _rounds_run(tmp_path: Path, body: str, sprint: str = "062-core-pipeline"):
    return _run("--sprint-dir", str(_log(tmp_path, sprint, body)))


QA = "QA Agent (Gate 1)"
TESTER = "Tester Agent (Gate 2)"
SHOWN_061 = [_gate_row(QA, 1, "REJECTED"), _gate_row(QA, 2),
             _gate_row(TESTER, 1, "REJECTED"), _gate_row(TESTER, 2, "REJECTED")]
HIDDEN_061 = [_gate_row(TESTER, 3, "REJECTED"), _gate_row(TESTER, 4)]


def test_rounds_hidden_in_the_template_comment_fail(tmp_path: Path) -> None:
    """Sprint 061 before 9027b43: Tester rounds 3 and 4 sat inside the comment."""
    result = _rounds_run(tmp_path, _rounds_log(SHOWN_061, HIDDEN_061))
    assert result.returncode == 2, result.stdout
    for rnd in (3, 4):
        assert f"gate 'Tester' round {rnd}" in result.stderr
    assert "scripts/x.py" not in result.stderr


@pytest.mark.parametrize(
    ("rows", "expected"),
    [
        ([_gate_row(QA, 1), _gate_row(QA, 3)], "gate 'QA': missing round 2"),
        ([_gate_row(QA, 1), _gate_row(QA, 5)], "gate 'QA': missing round 2-4"),
        ([_gate_row(TESTER, 2)], "gate 'Tester': missing round 1"),
        ([_gate_row(QA, 1), _gate_row("QA", 1)], "gate 'QA': round 1 appears 2 times"),
        ([_gate_row(QA, 0), _gate_row(QA, 1)], "gate 'QA': round 0"),
        ([_gate_row("Gate 1", 1)], "starts with neither"),
        ([_gate_row("qa", 1)], "starts with neither"),
    ],
    ids=["gap", "wide-gap", "start-at-2", "duplicate", "zero", "no-prefix", "lowercase"],
)
def test_broken_round_sequence_fails(tmp_path: Path, rows: list[str], expected: str) -> None:
    result = _rounds_run(tmp_path, _rounds_log(rows))
    assert result.returncode == 2, result.stdout
    assert expected in result.stderr


def test_out_of_order_rounds_pass(tmp_path: Path) -> None:
    rows = [_gate_row(QA, 3), _gate_row(TESTER, 1), _gate_row("QA", 1), _gate_row(QA, 2)]
    result = _rounds_run(tmp_path, _rounds_log(rows))
    assert result.returncode == 0, result.stderr


def test_untouched_template_passes(tmp_path: Path) -> None:
    result = _rounds_run(tmp_path, TEMPLATE.read_text(encoding="utf-8"))
    assert result.returncode == 0, result.stderr


@pytest.mark.parametrize("opener", ["<!--\n", "<!-- "])
def test_unterminated_comment_holding_a_gate_row_fails(tmp_path: Path, opener: str) -> None:
    body = _rounds_log([_gate_row(QA, 1)]) + f"\n{opener}{_gate_row(QA, 2)}\n"
    result = _rounds_run(tmp_path, body)
    assert result.returncode == 2, result.stdout
    assert "gate 'QA' round 2" in result.stderr


def test_rounds_are_not_examined_before_062(tmp_path: Path) -> None:
    result = _rounds_run(tmp_path, _rounds_log(SHOWN_061, HIDDEN_061), "061-core-pipeline")
    assert result.returncode == 0, result.stderr


def test_round_findings_filters_by_gate_prefix(check_mod) -> None:
    body = _rounds_log([_gate_row(QA, 1), _gate_row(TESTER, 2)], [_gate_row(QA, 7)])
    qa = check_mod.round_findings(body, "QA")
    tester = check_mod.round_findings(body, "Tester")
    assert qa and all("'QA'" in item for item in qa)
    assert tester == ["gate 'Tester': missing round 1"]
    assert sorted(check_mod.round_findings(body)) == sorted(qa + tester)


def test_non_integer_round_is_reported_once(check_mod) -> None:
    body = _rounds_log(["| QA | one | RECORD | testifying | none | x |"])
    findings = check_mod.collect_findings(body, 62)
    assert len([item for item in findings if "'one'" in item]) == 1


@pytest.mark.parametrize("content", [None, b"\xff\xfe\x00 not utf-8"], ids=["absent", "undecodable"])
def test_unreadable_template_exempts_nothing(
    check_mod, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, content: bytes | None
) -> None:
    body = TEMPLATE.read_text(encoding="utf-8")
    assert check_mod.round_findings(body) == []
    if content is not None:
        target = tmp_path / "docs" / "standards" / "templates" / TEMPLATE.name
        target.parent.mkdir(parents=True)
        target.write_bytes(content)
    monkeypatch.setattr(check_mod, "agents_root", lambda: tmp_path)
    assert len(check_mod.round_findings(body)) == 4


def test_round_findings_rejects_an_unknown_prefix(check_mod) -> None:
    with pytest.raises(ValueError):
        check_mod.round_findings("", "qa")


# --- Unit column and whole finding ids (Sprint 066, B-14, D14) ----------------

UNIT_GATE = "| Gate | Round | Verdict | Unit | Class | Severity | Notes |"
UNIT_NOTES = "| Gate | Round | Unit | Command | Exit |"
UNIT_FINDINGS = "| Round | Unit | ID | Severity | File:line | Check |"


def _unit_row(rnd: int, unit: str, severity: str = "none", notes: str = "x",
              gate: str = "QA") -> str:
    return f"| {gate} | {rnd} | RECORD | {unit} | testifying | {severity} | {notes} |"


QA_SCRIPTS = (
    "`python3 scripts/check_fix_reproduces.py` `python3 scripts/check_remediation_chain.py` "
    "`python3 scripts/graph_battery.py`"
)


def _note(rnd: int, unit: str) -> str:
    return f"| QA | {rnd} | {unit} | {QA_SCRIPTS} | 0 |"


def _finding(rnd: int, unit: str, ident: str) -> str:
    return f"| {rnd} | {unit} | {ident} | S2 | `x.py:1` | `true` |"


def _unit_log(gates: list[str], notes: list[str] | None = None,
              findings: list[str] | None = None) -> str:
    parts = ["## Quality Gate", "", UNIT_GATE, *gates, "",
             "### Gate findings", "", UNIT_FINDINGS, *(findings or []), "",
             "### Remediation notes", "", UNIT_NOTES, *(notes or []), ""]
    return "\n".join(parts)


def _unit_run(tmp_path: Path, body: str):
    return _run("--sprint-dir", str(_log(tmp_path, "066-core-pipeline", body)))


def test_rounds_are_counted_per_unit(tmp_path: Path) -> None:
    """Repro S117-gate-round-sequence-per-unit: two units each have a round 1."""
    result = _unit_run(tmp_path, _unit_log([_unit_row(1, "A-01"), _unit_row(1, "A-02")]))
    assert result.returncode == 0, result.stderr


def test_a_unit_does_not_borrow_the_round_of_another(tmp_path: Path) -> None:
    gates = [_unit_row(1, "A-01"), _unit_row(3, "A-01"), _unit_row(1, "A-02"), _unit_row(2, "A-02")]
    result = _unit_run(tmp_path, _unit_log(gates, [_note(2, "A-01"), _note(1, "A-02")]))
    assert result.returncode == 2
    assert "gate 'QA' unit 'A-01': missing round 2" in result.stderr
    assert "unit 'A-02': missing" not in result.stderr


def test_one_notes_row_serves_one_unit_only(tmp_path: Path) -> None:
    """S116-M6: the notes row of one unit does not satisfy the gate row of another."""
    gates = [_unit_row(n, unit) for unit in ("A-01", "A-02") for n in (1, 2)]
    result = _unit_run(tmp_path, _unit_log(gates, [_note(1, "A-01")]))
    assert result.returncode == 2
    assert "gate 'QA' unit 'A-02' round 2: no Remediation notes row" in result.stderr
    assert "unit 'A-01'" not in result.stderr
    both = _unit_log(gates, [_note(1, "A-01"), _note(1, "A-02")])
    assert _unit_run(tmp_path / "b", both).returncode == 0


@pytest.mark.parametrize(("gates", "notes", "findings", "expected"), [
    ([_unit_row(1, "")], [], [], "gate 'QA' round 1: empty Unit cell"),
    ([_unit_row(1, "A-01")], [_note(1, "")], [],
     "Remediation notes row for gate 'qa' round 1: empty Unit cell"),
    ([_unit_row(1, "A-01")], [], [_finding(1, "", "R1-1")],
     "Gate findings row 'R1-1' round 1: empty Unit cell"),
    ([_unit_row(1, "A-01"), _unit_row(1, "A-02")], [],
     [_finding(1, "A-01", "R1-1"), _finding(1, "A-02", "R1-1")],
     "Gate findings: id R1-1 appears 2 times"),
    ([_unit_row(1, "A-01", "S2"), _unit_row(1, "A-02")], [], [_finding(1, "A-02", "R1-1")],
     "gate 'QA' unit 'A-01' round 1: S0-S2 severity with no Gate findings row"),
    ([_unit_row(1, "A-01", "S2", "R1-1 open."), _unit_row(1, "A-02")], [],
     [_finding(1, "A-02", "R1-1")],
     "gate 'QA' unit 'A-01' round 1: R1-1 has no Gate findings row"),
])
def test_a_unit_column_finding(tmp_path: Path, gates: list[str], notes: list[str],
                               findings: list[str], expected: str) -> None:
    result = _unit_run(tmp_path, _unit_log(gates, notes, findings))
    assert result.returncode == 2
    assert expected in result.stderr


@pytest.mark.parametrize(("header", "expected"), [
    (UNIT_NOTES, "Remediation notes table has no Unit column"),
    (UNIT_FINDINGS, "Gate findings table has no Unit column"),
])
def test_the_other_tables_need_the_unit_column(tmp_path: Path, header: str, expected: str) -> None:
    body = _unit_log([_unit_row(1, "A-01")]).replace(header, header.replace(" Unit |", ""))
    result = _unit_run(tmp_path, body)
    assert result.returncode == 2
    assert expected in result.stderr


UNIT_LAST_GATE = "| Gate | Round | Verdict | Class | Severity | Notes | Unit |"
UNIT_LAST_NOTES = "| Gate | Round | Command | Exit | Unit |"
UNIT_LAST_FINDINGS = "| Round | ID | Severity | File:line | Check | Unit |"


def _unit_last_log(gate: str = "A-01", note: str = "A-01", finding: str = "A-01") -> str:
    """One row per table with Unit as the last column; None leaves the cell unwritten."""
    def end(unit: str | None) -> str:
        return "|" if unit is None else f"| {unit} |"

    return "\n".join([
        "## Quality Gate", "", UNIT_LAST_GATE,
        f"| QA | 1 | RECORD | testifying | none | x {end(gate)}", "",
        "### Gate findings", "", UNIT_LAST_FINDINGS,
        f"| 1 | R1-1 | S3 | `x.py:1` | `true` {end(finding)}", "",
        "### Remediation notes", "", UNIT_LAST_NOTES,
        f"| QA | 1 | `make verify` | 0 {end(note)}", "",
    ])


def test_a_log_with_the_unit_column_last_passes(tmp_path: Path) -> None:
    result = _unit_run(tmp_path, _unit_last_log())
    assert result.returncode == 0, result.stderr


@pytest.mark.parametrize("cell", [None, ""], ids=["absent", "empty"])
@pytest.mark.parametrize(("table", "expected"), [
    ("gate", "gate 'QA' round 1: empty Unit cell"),
    ("note", "Remediation notes row for gate 'qa' round 1: empty Unit cell"),
    ("finding", "Gate findings row 'R1-1' round 1: empty Unit cell"),
])
def test_an_unwritten_unit_cell_is_an_empty_one(
    tmp_path: Path, table: str, expected: str, cell: str | None
) -> None:
    """Repro KI-066-27: a row that stops before its Unit cell is a finding."""
    result = _unit_run(tmp_path, _unit_last_log(**{table: cell}))
    assert result.returncode == 2
    assert expected in result.stderr


@pytest.mark.parametrize(("header", "row", "expected"), [
    ("| Gate | Round | Verdict | Class | Severity | Unit | Notes |",
     "| QA | 1 | APPROVED |  | none | no findings |",
     "gate 'QA' round 1: fewer cells than its header"),
    (UNIT_NOTES.replace("Unit | Command | Exit", "Command | Exit | Unit | Comment"),
     "| QA | 1 | `make verify` | 0 | rerun |",
     "Remediation notes row for gate 'qa' round 1: fewer cells than its header"),
    (UNIT_FINDINGS, "| 1 | R1-1 | S3 | `x.py:1` | `true` |",
     "Gate findings row 'S3' round 1: fewer cells than its header"),
])
def test_a_short_row_that_shifts_a_value_under_unit_is_a_finding(
    tmp_path: Path, header: str, row: str, expected: str
) -> None:
    """The cell left out is not the last one, so a neighbour's value lands under Unit."""
    name = "Gate findings" if "ID" in header else "Remediation notes" if "Exit" in header else "Gate"
    body = f"## Quality Gate\n\n{UNIT_GATE}\n\n{header}\n{row}\n"
    if name == "Gate":
        body = f"## Quality Gate\n\n{header}\n{row}\n"
    result = _unit_run(tmp_path, body)
    assert result.returncode == 2
    assert expected in result.stderr


def test_the_unit_column_before_verdict_is_a_finding(tmp_path: Path) -> None:
    body = _unit_log([]).replace(UNIT_GATE, "| Gate | Round | Unit | Verdict | Class | Notes |")
    result = _unit_run(tmp_path, body)
    assert result.returncode == 2
    assert "the Unit column must come after Verdict" in result.stderr


def test_a_commented_row_is_still_found_with_the_unit_column(tmp_path: Path) -> None:
    body = _unit_log([_unit_row(1, "A-01")]) + f"<!--\n{_unit_row(2, 'A-01')}\n-->\n"
    result = _unit_run(tmp_path, body)
    assert result.returncode == 2
    assert "gate row inside an HTML comment" in result.stderr


def test_a_longer_finding_id_is_read_whole(tmp_path: Path) -> None:
    """Repro S117-gate-findings-id-tail-and-threshold, part 1."""
    gate = [r"| QA Agent \| Gate 1 | 1 | RECORD | testifying | S2 | QA-B1-A15-1 open. |"]
    row = ["| 1 | QA-B1-A15-1 | S2 | `scripts/x.py:1` | `grep -c x y` |"]
    assert _findings_exit(tmp_path, "060-core-pipeline", gate, row) == 0
    tail = ["| 1 | A15-1 | S2 | `scripts/x.py:1` | `grep -c x y` |"]
    assert _findings_exit(tmp_path / "b", "060-core-pipeline", gate, tail) == 2


def test_without_the_unit_column_the_notes_table_may_have_one(tmp_path: Path) -> None:
    """A log whose gate table names no Unit is judged as before."""
    body = _notes_log("| QA | 1 | `make verify` | 0 |").replace(
        "| Gate | Round | Command | Exit |", "| Gate | Round | Command | Exit | Unit |")
    result = _run("--sprint-dir", str(_log(tmp_path, "066-core-pipeline", body)))
    assert "Unit" not in result.stderr


def test_one_gate_table_with_unit_makes_every_gate_row_need_it(tmp_path: Path) -> None:
    """T4-1 (3): only the first of two gate tables holds Unit."""
    body = _unit_log([_unit_row(1, "A-01")]) + (
        f"\n## Quality Gate 2\n\n| {GATE_HEADER} |\n| :--- | :--- | :--- | :--- | :--- |\n"
        "| Tester | 1 | RECORD | testifying | x |\n")
    result = _unit_run(tmp_path, body)
    assert result.returncode == 2
    assert "gate 'Tester' round 1: empty Unit cell" in result.stderr


def test_a_unit_column_only_in_gate_findings_is_not_read(tmp_path: Path) -> None:
    """T4-1 (7): without Unit in a gate table, findings rows are not keyed by unit."""
    body = "\n".join([
        "## Quality Gate", "", SEV_HEADER, "| QA | 1 | RECORD | testifying | S2 | R1-1 open. |", "",
        "### Gate findings", "", UNIT_FINDINGS, _finding(1, "A-01", "R1-1"), "",
    ])
    result = _unit_run(tmp_path, body)
    assert result.returncode == 0, result.stderr


# --- G-05 (Sprint 064, D9): the notes of a round run the scripts of its gate ----

FIX = "python3 scripts/check_fix_reproduces.py --range a..HEAD"
CHAIN = "python3 scripts/check_remediation_chain.py --range a..HEAD"
BATTERY = "python3 scripts/graph_battery.py"
PYTEST = "venv_skillopt/bin/python -m pytest -q"
QA_NAMES = ["check_fix_reproduces.py", "check_remediation_chain.py", "graph_battery.py"]


def _script_log(*commands: str, gate: str = "QA Gate 1") -> str:
    """Two rounds of one gate and one note row of round 1 per command."""
    notes = "".join(f"| {gate} | 1 | `{command}` | 0 |\n" for command in commands)
    return (
        f"| {GATE_HEADER} |\n| :--- | :--- | :--- | :--- | :--- |\n"
        f"| {gate} | 1 | RECORD | testifying | x |\n"
        f"| {gate} | 2 | RECORD | testifying | x |\n\n{NOTES_HEADER}\n{notes}"
    )


def _scripts_run(tmp_path: Path, body: str, sprint: str = "064-core-pipeline"):
    return _run("--sprint-dir", str(_log(tmp_path, sprint, body)))


def test_shipped_gate_commands_hold_the_d9_lists() -> None:
    data = json.loads((REPO / "config" / "gate_commands.json").read_text(encoding="utf-8"))
    assert data["gates"] == {"QA": QA_NAMES, "Tester": ["pytest"]}


def test_notes_that_only_name_true_are_rejected(tmp_path: Path) -> None:
    result = _scripts_run(tmp_path, _script_log("true"))
    assert result.returncode == 2
    assert (
        "gate 'QA Gate 1' round 2: the Remediation notes of round 1 do not run "
        f"{', '.join(QA_NAMES)} (config/gate_commands.json)"
    ) in result.stderr


@pytest.mark.parametrize("absent", [0, 1, 2], ids=QA_NAMES)
def test_each_missing_script_is_named_alone(tmp_path: Path, absent: int) -> None:
    commands = [c for i, c in enumerate([FIX, CHAIN, BATTERY]) if i != absent]
    result = _scripts_run(tmp_path, _script_log(*commands))
    assert result.returncode == 2
    assert f"do not run {QA_NAMES[absent]} (" in result.stderr


def test_the_rows_of_a_round_count_together(tmp_path: Path) -> None:
    result = _scripts_run(tmp_path, _script_log(FIX, CHAIN, BATTERY))
    assert result.returncode == 0, result.stderr


def test_a_missing_note_is_reported_once(tmp_path: Path) -> None:
    result = _scripts_run(tmp_path, _script_log())
    assert result.returncode == 2
    assert result.stderr.count("\u2022") == 1
    assert "no Remediation notes row" in result.stderr


def test_a_repeated_round_reports_missing_scripts_once(check_mod) -> None:
    body = _script_log("true").replace(
        "| QA Gate 1 | 2 | RECORD | testifying | x |\n",
        "| QA Gate 1 | 2 | RECORD | testifying | x |\n" * 2,
    )
    assert len(check_mod.script_findings(body)) == 1


def test_a_round_without_a_verdict_needs_no_scripts(check_mod) -> None:
    body = _script_log("true").replace("| 2 | RECORD | testifying |", "| 2 |  |  |")
    assert check_mod.script_findings(body) == []


def test_notes_of_the_latest_round_are_not_examined(check_mod) -> None:
    body = _script_log(FIX, CHAIN, BATTERY) + "| QA Gate 1 | 2 | `true` | 0 |\n"
    assert check_mod.script_findings(body) == []


def test_each_round_is_judged_by_its_own_notes(check_mod) -> None:
    body = _script_log(FIX, CHAIN, BATTERY).replace(
        "\n\n| Gate | Round | Command", "\n| QA Gate 1 | 3 | RECORD | testifying | x |\n\n"
        "| Gate | Round | Command") + "| QA Gate 1 | 2 | `true` | 0 |\n"
    findings = check_mod.script_findings(body)
    assert len(findings) == 1 and "round 3" in findings[0]


@pytest.mark.parametrize("command", [
    "pytest", "pytest -q tests/", PYTEST, "python -m pytest", "python3.12 -I -m pytest",
    "python3 -Im pytest", "python3 -mpytest", "python3 -W error -X dev -m pytest",
    'FILTER_REPO_BIN="$PWD/venv/bin/git-filter-repo" venv_skillopt/bin/python -m pytest -q',
    "cd web && pytest -q", "true; pytest", "true | pytest", "(pytest)",
])
def test_the_forms_that_run_pytest(tmp_path: Path, command: str) -> None:
    command = command.replace("|", r"\|")
    result = _scripts_run(tmp_path, _script_log(command, gate="Tester Gate 2"))
    assert result.returncode == 0, result.stderr


@pytest.mark.parametrize("command", [
    "true", "ls tests/test_pytest.py", "echo pytest", "cat pytest", "pytest.bak", "mypytest",
    "python3 -m pytester", "python3 -c pytest", "python3 -cpass pytest", "python3 -m",
    "python3 -W pytest", "python3 tests/test_pytest.py", "true > pytest", "true # && pytest",
    "true 'unclosed && pytest", "PYTEST=pytest", "echo '; pytest'", "python3-config -m pytest",
])
def test_the_forms_that_do_not_run_pytest(tmp_path: Path, command: str) -> None:
    result = _scripts_run(tmp_path, _script_log(command, gate="Tester Gate 2"))
    assert result.returncode == 2
    assert "do not run pytest (" in result.stderr


@pytest.mark.parametrize("command", [
    "python3 scripts/graph_battery.py", "python3 .agents/scripts/graph_battery.py",
    "python3 /opt/x/scripts/graph_battery.py", "./scripts/graph_battery.py",
    "venv_skillopt/bin/python -I scripts/graph_battery.py --flag",
    'python3 "scripts/graph_battery.py"',
])
def test_the_path_of_a_script_is_not_compared(check_mod, command: str) -> None:
    assert check_mod.script_findings(_script_log(FIX, CHAIN, command)) == []


@pytest.mark.parametrize("command", [
    "python3 scripts/my_graph_battery.py", "python3 scripts/graph_battery.py.bak",
    "echo scripts/graph_battery.py", "cat graph_battery.py", "ruff check scripts/graph_battery.py",
    "python3 scripts/other.py scripts/graph_battery.py",
])
def test_a_near_miss_does_not_run_the_script(check_mod, command: str) -> None:
    findings = check_mod.script_findings(_script_log(FIX, CHAIN, command))
    assert len(findings) == 1 and "do not run graph_battery.py (" in findings[0]


def test_a_name_in_prose_outside_the_command_does_not_count(check_mod) -> None:
    body = _script_log(FIX, CHAIN)
    body +="| QA Gate 1 | 1 | `true` and python3 scripts/graph_battery.py | 0 |\n"
    assert "graph_battery.py" in check_mod.script_findings(body)[0]


def test_the_notes_of_one_gate_do_not_serve_another(check_mod) -> None:
    body = _script_log("true", gate="Tester Gate 2") + f"| QA Gate 1 | 1 | `{PYTEST}` | 0 |\n"
    assert "Tester Gate 2" in check_mod.script_findings(body)[0]


@pytest.mark.parametrize(("sprint", "code"), [("063-x-y", 0), ("064-x-y", 2), ("065-x-y", 2)])
def test_the_scripts_rule_starts_at_sprint_64(tmp_path: Path, sprint: str, code: int) -> None:
    assert _scripts_run(tmp_path, _script_log("true"), sprint).returncode == code


def test_a_host_is_not_examined(check_mod, monkeypatch: pytest.MonkeyPatch) -> None:
    body = _script_log("true")
    assert check_mod.collect_findings(body, 64)
    monkeypatch.setattr(check_mod, "is_nucleus", lambda: False)
    monkeypatch.setattr(check_mod, "_gate_commands", lambda: pytest.fail("config read in a host"))
    assert check_mod.collect_findings(body, 64) == []


def test_scripts_are_judged_per_unit(check_mod) -> None:
    gates = [_unit_row(n, unit) for unit in ("A-01", "A-02") for n in (1, 2)]
    notes = [_note(1, "A-01"), "| QA | 1 | A-02 | `true` | 0 |"]
    findings = check_mod.script_findings(_unit_log(gates, notes))
    assert len(findings) == 1 and "gate 'QA' unit 'A-02' round 2" in findings[0]


GOOD_GATES = '"gates": {"QA": ["a.py"], "Tester": ["pytest"]}'


@pytest.mark.parametrize("content", [
    None, b"\xff\xfe", b"", b"{", b"[]", b"{}", b"[" * 100000,
    b'{"gates": []}', b'{"gates": {}}', b'{"gates": {"QA": ["a.py"]}}',
    b'{"gates": {"QA": ["a.py"], "Tester": []}}',
    b'{"gates": {"QA": "a.py", "Tester": ["pytest"]}}',
    b'{"gates": {"QA": [1], "Tester": ["pytest"]}}',
    b'{"gates": {"QA": [""], "Tester": ["pytest"]}}',
    b'{"gates": {"QA": ["scripts/a.py"], "Tester": ["pytest"]}}',
    b'{"gates": {"QA": ["a.py"], "Tester": ["pytest"], "qa": ["b.py"]}}',
    ('{' + GOOD_GATES + ', "extra": 1}').encode(),
    ('{' + GOOD_GATES + ', ' + GOOD_GATES + '}').encode(),
])
def test_a_broken_config_exits_2_and_names_the_file(
    check_mod, tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str], content: bytes | None,
) -> None:
    if content is not None:
        (tmp_path / "config").mkdir()
        (tmp_path / "config" / "gate_commands.json").write_bytes(content)
    monkeypatch.setattr(check_mod, "agents_root", lambda: tmp_path)
    sprint = _log(tmp_path, "064-core-pipeline", _script_log(FIX))
    assert check_mod.check(sprint) == 2
    assert "cannot use config/gate_commands.json" in capsys.readouterr().err


def test_a_config_with_comment_keys_is_read(
    check_mod, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    (tmp_path / "config").mkdir()
    (tmp_path / "config" / "gate_commands.json").write_text(
        '{"_doc": "d", ' + GOOD_GATES + '}', encoding="utf-8")
    monkeypatch.setattr(check_mod, "agents_root", lambda: tmp_path)
    assert check_mod.script_findings(_script_log("python3 a.py")) == []


# --- G-06 (D10): a host sets the first sprint of each rule ---------------------

CONFIG = ".agents-gate-log.json"
HOST_DEFAULTS = {"notes": 58, "findings": 60, "rounds": 62, "scripts": None}
NUCLEUS_DEFAULTS = {**HOST_DEFAULTS, "scripts": 64}
ONE_RULE_LOGS = {
    "notes": (_phase7("| QA | 1 | **RECORD** | testifying | a |",
                      "| QA | 2 | **RECORD** | testifying | b |"),
              "no Remediation notes row"),
    "findings": (_findings_log(["| QA | 1 | **REJECTED** | charter | S1 | x |"], []),
                 "no Gate findings row"),
    "rounds": (_phase7("| QA | 2 | **RECORD** | testifying | a |"), "missing round 1"),
    "scripts": (_script_log("true"), "do not run"),
}


@pytest.fixture
def host(check_mod, monkeypatch: pytest.MonkeyPatch):
    """The module as it runs inside a host."""
    monkeypatch.setattr(check_mod, "is_nucleus", lambda: False)
    return check_mod


def _configure(root: Path, content: str | bytes) -> None:
    data = content.encode() if isinstance(content, str) else content
    (root / CONFIG).write_bytes(data)


def _rule_hits(mod, root: Path, rule: str, sprint: int) -> list[str]:
    body, needle = ONE_RULE_LOGS[rule]
    return [item for item in mod.collect_findings(body, sprint, root) if needle in item]


@pytest.mark.parametrize(("rule", "start"), [
    ("notes", 40), ("notes", 70), ("findings", 40), ("findings", 70),
    ("rounds", 40), ("rounds", 70), ("scripts", 40), ("scripts", 70),
])
def test_a_host_value_moves_the_start_of_its_rule(
    host, tmp_path: Path, rule: str, start: int
) -> None:
    _configure(tmp_path, json.dumps({rule: start}))
    assert _rule_hits(host, tmp_path, rule, start - 1) == []
    hits = _rule_hits(host, tmp_path, rule, start)
    assert len(hits) >= 1
    assert f"rule '{rule}' applies from sprint {start}," in hits[0]
    assert f"key '{rule}' of {CONFIG} at the host root" in hits[0]
    assert "set in scripts/check_gate_log.py" not in hits[0]


@pytest.mark.parametrize(("rule", "start"), [("notes", 58), ("findings", 60), ("rounds", 62)])
def test_a_host_without_the_file_keeps_the_numbers(
    host, tmp_path: Path, rule: str, start: int
) -> None:
    assert host.rule_starts(tmp_path) == HOST_DEFAULTS
    assert _rule_hits(host, tmp_path, rule, start - 1) == []
    assert _rule_hits(host, tmp_path, rule, start)


def test_a_host_without_the_scripts_key_never_judges_scripts(host, tmp_path: Path) -> None:
    _configure(tmp_path, '{"_doc": "c", "notes": 40}')
    assert host.rule_starts(tmp_path) == {**HOST_DEFAULTS, "notes": 40}
    assert _rule_hits(host, tmp_path, "scripts", 999) == []


@pytest.mark.parametrize("rule", ["notes", "findings", "rounds", "scripts"])
def test_each_key_changes_its_rule_only(host, tmp_path: Path, rule: str) -> None:
    _configure(tmp_path, json.dumps({rule: 45}))
    assert host.rule_starts(tmp_path) == {**HOST_DEFAULTS, rule: 45}


@pytest.mark.parametrize(("value", "expected"), [(1, 31), (31, 31), (32, 32)])
def test_no_start_is_below_the_skip_threshold(
    host, tmp_path: Path, value: int, expected: int
) -> None:
    _configure(tmp_path, json.dumps({"rounds": value}))
    assert host.rule_starts(tmp_path)["rounds"] == expected


@pytest.mark.parametrize("content", [
    b"", b"{", b"[]", b"3", b"null", b"\xff\xfe", b"\xef\xbb\xbf{}", b"[" * 100000,
    b'{"note": 40}', b'{"Notes": 40}', b'{"notes": 0}', b'{"notes": -1}',
    b'{"notes": true}', b'{"notes": "40"}', b'{"notes": 40.0}', b'{"notes": null}',
    b'{"notes": [40]}', b'{"notes": 40, "notes": 41}', b'{"notes": ' + b"9" * 5000 + b"}",
])
def test_an_invalid_file_is_one_finding_naming_it(host, tmp_path: Path, content: bytes) -> None:
    _configure(tmp_path, content)
    with pytest.raises(host.GateLogConfigError, match=CONFIG):
        host.rule_starts(tmp_path)
    findings = host.collect_findings(ONE_RULE_LOGS["rounds"][0], 64, tmp_path)
    assert len(findings) == 1 and findings[0].startswith("cannot use ")
    assert CONFIG in findings[0]


def test_an_invalid_file_keeps_the_vocabulary_findings(host, tmp_path: Path) -> None:
    _configure(tmp_path, "{")
    findings = host.collect_findings(_phase7("| QA | 1 | MAYBE | | a |"), 40, tmp_path)
    assert len(findings) == 2 and "unknown verdict" in findings[0]


@pytest.mark.parametrize("kind", ["directory", "dangling symlink", "unreadable"])
def test_a_present_file_that_cannot_be_read_is_not_absent(
    host, tmp_path: Path, kind: str
) -> None:
    path = tmp_path / CONFIG
    if kind == "directory":
        path.mkdir()
    elif kind == "dangling symlink":
        path.symlink_to(tmp_path / "gone.json")
    else:
        path.write_text("{}", encoding="utf-8")
        path.chmod(0)
    with pytest.raises(host.GateLogConfigError, match=CONFIG):
        host.rule_starts(tmp_path)


def test_the_nucleus_does_not_read_the_file(check_mod, tmp_path: Path) -> None:
    _configure(tmp_path, "{")
    assert check_mod.rule_starts(tmp_path) == NUCLEUS_DEFAULTS
    _configure(tmp_path, '{"notes": 40, "rounds": 99}')
    assert check_mod.rule_starts(tmp_path) == NUCLEUS_DEFAULTS


@pytest.mark.parametrize("rule", ["notes", "findings", "rounds", "scripts"])
def test_a_nucleus_finding_does_not_name_the_host_file(
    check_mod, tmp_path: Path, rule: str
) -> None:
    hits = _rule_hits(check_mod, tmp_path, rule, 64)
    start = NUCLEUS_DEFAULTS[rule]
    assert hits[0].endswith(
        f"[rule '{rule}' applies from sprint {start}, set in scripts/check_gate_log.py]"
    )
    assert CONFIG not in hits[0]


def test_a_delayed_notes_rule_still_reports_a_non_integer_round(host, tmp_path: Path) -> None:
    body = _phase7("| QA | x | **RECORD** | testifying | a |")
    _configure(tmp_path, '{"notes": 90, "rounds": 40}')
    findings = host.collect_findings(body, 40, tmp_path)
    assert len(findings) == 1 and "'x' is not an integer" in findings[0]
    _configure(tmp_path, '{"notes": 40, "rounds": 40}')
    assert len(host.collect_findings(body, 40, tmp_path)) == 1


def test_scripts_without_the_notes_rule_report_a_round_with_no_note(
    host, tmp_path: Path
) -> None:
    body = _phase7("| QA | 1 | **RECORD** | testifying | a |",
                   "| QA | 2 | **RECORD** | testifying | b |")
    _configure(tmp_path, '{"scripts": 40}')
    findings = host.collect_findings(body, 40, tmp_path)
    assert len(findings) == 1 and "do not run" in findings[0]
    _configure(tmp_path, '{"scripts": 40, "notes": 40}')
    findings = host.collect_findings(body, 40, tmp_path)
    assert len(findings) == 1 and "no Remediation notes row" in findings[0]


def test_without_a_sprint_id_the_file_is_not_read(host, tmp_path: Path) -> None:
    _configure(tmp_path, "{")
    assert host.collect_findings(ONE_RULE_LOGS["rounds"][0], None, tmp_path) == []


@pytest.mark.parametrize(("content", "code", "needle"), [
    ('{"rounds": 70, "notes": 70}', 0, "[OK]"),
    ('{"rounds": 40}', 2, "missing round 1"),
    ("{", 2, "cannot use "),
])
def test_the_file_of_the_sprint_dir_repository_is_read(
    tmp_path: Path, content: str, code: int, needle: str
) -> None:
    """A real host layout, run from a directory outside that host."""
    root = tmp_path / "host"
    agents = root / ".agents"
    shutil.copytree(SCRIPTS, agents / "scripts", ignore=shutil.ignore_patterns("__pycache__"))
    (agents / ".git").write_text("gitdir: ../.git/modules/.agents\n", encoding="utf-8")
    (root / ".git").mkdir()
    _configure(root, content)
    sprint = _log(root, "064-core-pipeline", ONE_RULE_LOGS["rounds"][0])
    result = subprocess.run(
        [sys.executable, str(agents / "scripts" / "check_gate_log.py"),
         "--sprint-dir", str(sprint)],
        cwd=tmp_path, capture_output=True, text=True, check=False,
    )
    assert result.returncode == code, result.stderr
    assert needle in result.stdout + result.stderr
    assert "Traceback" not in result.stderr


@pytest.mark.parametrize("where", ["gate", "note-round", "note-exit"])
def test_a_superscript_digit_is_a_finding_and_not_a_traceback(check_mod, where: str) -> None:
    """R4-5: `isdigit` accepts a superscript two, which `int` refuses."""
    odd = "\u00b2"
    gate_round = odd if where == "gate" else "2"
    note_round = odd if where == "note-round" else "1"
    note_exit = odd if where == "note-exit" else "0"
    text = _gate_table(
        "| QA Gate 1 | 1 | RECORD | testifying | a |",
        f"| QA Gate 1 | {gate_round} | RECORD | testifying | b |",
    ) + (
        "\n### Remediation notes\n\n| Gate | Round | Command | Exit |\n"
        "| :--- | :--- | :--- | :--- |\n"
        f"| QA Gate 1 | {note_round} | `make verify` | {note_exit} |\n"
    )
    findings = check_mod.remediation_findings(text)
    assert findings
    assert odd in " ".join(findings) or "integer" in " ".join(findings)
    check_mod.script_findings(text)
