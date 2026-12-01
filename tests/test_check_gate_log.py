"""Tests for scripts/check_gate_log.py.

A gate proven only on a healthy tree proves nothing — fixtures must fail.
Sprint ids below 31 are skipped (historical APPROVED/REJECTED without Class).

The `_strip_html_comments` / commented-row cases exercise U13's fix for
`KI-046-3`: `gate_tables()` used to scan raw lines, so a commented example
row placed below a real Verdict header was parsed as data.
"""

from __future__ import annotations

import importlib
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
