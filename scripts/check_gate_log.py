"""Fail when a sprint's SPRINT_LOG.md gate rows violate verdict vocabulary.

Sprint ids below 31 are skipped (historical APPROVED/REJECTED without Class).
From 031, each Gate-1 and Gate-2 row emits APPROVED | REJECTED | RECORD.
REJECTED requires class charter or instructing. RECORD requires testifying.
RECORD rows do not count toward consecutive-rejection remediation.

Remediation notes (R-4, "the gate is never the first verifier"). Before work is
re-sent to a gate, the remediator runs each command of that gate and records
its exit code, read with `$?` and never through a pipe, in a Markdown table
whose header names the columns Gate, Round, Command and Exit:

    | Gate | Round | Command | Exit |
    | :--- | :--- | :--- | :--- |
    | QA Agent \\| Gate 1 | 1 | `make verify` | 0 |

Gate repeats the gate cell of the gate table. Round is the round that was
REJECTED and is being remediated. Command holds at least one backticked
command. Exit is a non-negative integer. A gate row with Round N >= 2 needs
one such row for the same Gate (case-insensitive) with Round N-1; a row with
no backticked command or a non-integer Exit is a finding, as is a Round cell
that is not an integer.

Scope of the remediation-notes check: it runs only when the sprint id parsed
from the directory name is >= 58 (`NOTES_FROM`). Earlier sprint logs carry
round >= 2 rows with no notes table and are not examined by it.

Gate scripts (plan D9 of Sprint 064). `config/gate_commands.json` lists, for the
"QA" and "Tester" gates, the scripts that gate runs. For each round that needs a
notes row (above), the Command cells of all the notes rows of that gate (and
unit) and round, taken together, run every script of the gate. A backticked
span is split at `;`, `&`, `|` and parentheses (also when quoted alone, as in
`';'`); after leading `NAME=value`
words, the first word of each part is the program, and for a `python` program it
is the `-m` module or the first argument that is not an option. Names are
compared without their path. Limits: a name anywhere else does not count, so a
script started through another wrapper (`uv run`, `timeout`, `env`, `bash`) is
reported missing; the arguments, the Exit value and whether the command was run
are not examined; a gate cell starting with neither "QA" nor "Tester" is not
examined by this rule. It runs in the nucleus from sprint id 64
(`SCRIPTS_FROM`), and in a host only from the sprint the host sets (see Start
sprints). Where it runs, a missing, unreadable or malformed
`config/gate_commands.json` is a finding.

Start sprints (``rule_starts``, plan D10 of Sprint 064). Each rule above and
below applies from a sprint id:

| Key        | Rule                          | Default                     |
| :--------- | :---------------------------- | :-------------------------- |
| `notes`    | Remediation notes, Unit column| 58 (`NOTES_FROM`)           |
| `findings` | Gate findings rows            | 60 (`FINDINGS_FROM`)        |
| `rounds`   | Round sequence                | 62 (`ROUNDS_FROM`)          |
| `scripts`  | Gate scripts                  | 64 (`SCRIPTS_FROM`) nucleus,|
|            |                               | never in a host             |

A host changes them in `.agents-gate-log.json` at its root, one JSON object
such as ``{"notes": 40, "scripts": 70}``. A key left out keeps its default; a
key starting with ``_`` is a comment; a value is an integer of 1 or more. A
file that is present and cannot be used (not a regular file, unreadable, not
JSON, not an object, unknown or repeated key, other value) is a finding, and no
start-sprint rule is applied in that run. The nucleus does not read the file.
Each finding of these four rules ends with the file that sets its start.

The host root is the nearest ancestor of the judged sprint directory that holds
``.git`` (`_current_sprint.project_root`), so records are judged by the file of
the repository that holds them, whatever the working directory; a direct
``collect_findings`` call with no root starts from the working directory.

Limits: a start below `SKIP_BEFORE` (31) acts as 31, since earlier sprint
logs are not examined at all. The file is not read without a `SPRINT_LOG.md` or
a sprint id. Where `notes` does not apply yet, `rounds` itself reports a
non-integer Round, and `scripts` reports a round that has no notes row.

Gate findings rows (RV-8, "one row per S0-S2 finding"). When the sprint id is
>= 60 (`FINDINGS_FROM`), a gate row whose Severity cell is S0, S1 or S2 needs
at least one row of the ``### Gate findings`` table (columns Round and ID) for
the same Round, and every finding id of the form ``R12-3`` or ``T3-1`` that its
Notes cell cites needs a row with that ID, unless the id is followed by
``(S3)``. An id is read whole: in ``QA-B1-A15-1`` the id is that token, not
``A15-1``. Earlier sprint logs predate the check and are not examined by it.

Unit column (plan D14 of Sprint 066). A gate table that holds Gate and Verdict
may hold a ``Unit`` column, placed after Verdict. When any such table holds it,
rounds and Remediation notes are judged per gate and unit, and Gate findings
rows, whose table names no gate, per unit and round (a cited id needs a row of
the same unit). From `NOTES_FROM` these are findings: ``Unit`` placed before
Verdict, and an empty ``Unit`` cell in a verdict row. The Remediation notes
table (from `NOTES_FROM`) and the Gate findings table (from `FINDINGS_FROM`)
then need the column too: a table without it, an empty cell in it, and an id in
more than one Gate findings row are findings. A cell that a row does not write
is an empty cell. A row of a table that holds ``Unit``, with fewer cells than
its header, is a finding even when a value lands under ``Unit``: the cell left
out may be the unit, and the value a neighbour's. A log with no ``Unit`` column in
such a table is judged without units, and a ``Unit`` column elsewhere in it is
not read.

Round sequence (``round_findings``). When the sprint id is >= 62
(`ROUNDS_FROM`, key `rounds`), the Round cells of the visible gate rows that carry a verdict
are exactly 1..n for each gate (for each gate and unit under the Unit column),
each value once, in any order: a missing round,
a round 0 and a repeated round are findings. The gate is the prefix of the Gate
cell, "QA" or "Tester" (case-sensitive); a verdict row whose Gate cell starts
with neither is a finding, and a table with no Gate column is not read by this
part. A table line inside an HTML comment, closed or unterminated, is a finding
when its first cell starts with "QA" or "Tester", its second is an integer and
its third is a known verdict. Exempt are the lines whose cells equal those of a
row inside a comment of
`docs/standards/templates/SPRINT_LOG_TEMPLATE.md`; an unreadable template
exempts none. A non-integer Round is left to the remediation-notes check.
Earlier sprint logs are not examined by it.

invoked_by: workflows/close_workflow.md Phase 2.6, workflows/pipeline_workflow.md
Phase 7, Makefile `verify`.

Usage:
    python3 scripts/check_gate_log.py --sprint-dir docs/sprints/031-core-pipeline
    python3 scripts/check_gate_log.py --current-sprint

Output: after the verdict line, `escape rows: <N>` (advisory; never changes
the exit code).

Exit codes:
    0 — pass, skip (historical / no file / no rows / no anchor or no
        ``current_sprint`` block)
    2 — a missing ``--sprint-dir``, an anchor that names no existing sprint
        directory, vocabulary or class mismatch (RA-17; exit-code-2 blocking per RA-11 semantics)
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shlex
import sys
from collections import Counter
from itertools import groupby
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _current_sprint import CurrentSprintError, current_sprint_dir, project_root
from _md_table import split_cells
from _mode import is_nucleus
from _root import agents_root
from check_task_scope import sprint_id_from_dir

SKIP_BEFORE = 31
NOTES_FROM = 58
FINDINGS_FROM = 60
ROUNDS_FROM = 62
SCRIPTS_FROM = 64
GATE_LOG_CONFIG = ".agents-gate-log.json"
_DEFAULT_STARTS = {
    "notes": NOTES_FROM,
    "findings": FINDINGS_FROM,
    "rounds": ROUNDS_FROM,
    "scripts": SCRIPTS_FROM,
}
GATE_COMMANDS = Path("config", "gate_commands.json")
_INTERPRETER = re.compile(r"python(\d+(\.\d+)?)?")
_ASSIGNMENT = re.compile(r"[A-Za-z_]\w*=")
_MODULE_OPTION = re.compile(r"-[bBdEhiIOPqsSuvx]*m(.*)")
_SEPARATORS = frozenset(";&|()")
GATE_PREFIXES = ("QA", "Tester")
SEVERE = frozenset({"S0", "S1", "S2"})
_FINDING_ID = re.compile(r"(?<!\w)(?<!\w-)(?:\w+-)*[A-Z]\d+-\d+\b(?!\s*\(S3\))")
VERDICTS = frozenset({"APPROVED", "REJECTED", "RECORD"})
REJECTED_CLASSES = frozenset({"charter", "instructing"})
RECORD_CLASS = "testifying"
_HTML_COMMENT = re.compile(r"<!--.*?-->", re.DOTALL)
_ESCAPE = re.compile(r"\bescape\b")
_TEMPLATE = Path("docs", "standards", "templates", "SPRINT_LOG_TEMPLATE.md")


def _strip_html_comments(text: str) -> str:
    """Remove every ``<!-- ... -->`` region so no commented line is parsed.

    Well-formed comments are deleted whether they sit on a single line or
    span several lines. A comment that opens with ``<!--`` and is never
    closed swallows the rest of the file, mirroring how HTML and Markdown
    renderers treat an unterminated comment.

    Args:
        text: The full SPRINT_LOG.md content.

    Returns:
        The content with every comment region removed.
    """
    without_closed = _HTML_COMMENT.sub("", text)
    unclosed = without_closed.find("<!--")
    if unclosed != -1:
        return without_closed[:unclosed]
    return without_closed


def _cells(line: str) -> list[str]:
    return [cell.strip("`") for cell in split_cells(line)]


def _is_separator(line: str) -> bool:
    stripped = line.strip()
    return stripped.startswith("|") and set(stripped) <= set("|:- ")


def _plain(cell: str) -> str:
    return cell.replace("*", "").replace("`", "").strip()


def _parse_gate_table(lines: list[str], index: int) -> tuple[list[list[str]], int]:
    """Parse the row block that follows one Verdict-bearing header line.

    Args:
        lines: All (comment-stripped) lines of the SPRINT_LOG.md content.
        index: Index of the line right after the header line.

    Returns:
        tuple[list[list[str]], int]: (rows, next_index) — the table's data
        rows and the index to resume scanning from.
    """
    if index < len(lines) and _is_separator(lines[index]):
        index += 1
    rows: list[list[str]] = []
    while index < len(lines) and lines[index].strip().startswith("|"):
        if not _is_separator(lines[index]):
            rows.append(_cells(lines[index]))
        index += 1
    return rows, index


def gate_tables(text: str) -> list[tuple[list[str], list[list[str]]]]:
    """Tables whose header includes Verdict."""
    tables: list[tuple[list[str], list[list[str]]]] = []
    lines = _strip_html_comments(text).splitlines()
    index = 0
    while index < len(lines):
        line = lines[index]
        if not (line.strip().startswith("|") and not _is_separator(line)):
            index += 1
            continue
        header = _cells(line)
        if "Verdict" not in header:
            index += 1
            continue
        rows, index = _parse_gate_table(lines, index + 1)
        tables.append((header, rows))
    return tables


def _col(header: list[str], row: list[str], name: str) -> str:
    try:
        position = header.index(name)
    except ValueError:
        return ""
    return row[position] if position < len(row) else ""


def _row_finding(header: list[str], row: list[str]) -> str | None:
    verdict = _plain(_col(header, row, "Verdict")).upper()
    klass = _plain(_col(header, row, "Class")).lower()
    if not verdict:
        return None
    if verdict not in VERDICTS:
        return f"unknown verdict {verdict!r} (emit APPROVED | REJECTED | RECORD)"
    if verdict == "REJECTED" and klass not in REJECTED_CLASSES:
        return f"REJECTED requires class charter or instructing, got {klass!r}"
    if verdict == "RECORD" and klass != RECORD_CLASS:
        return f"RECORD requires class testifying, got {klass!r}"
    if verdict == "APPROVED" and klass:
        return f"APPROVED must have empty Class, got {klass!r}"
    return None


def _table_findings(header: list[str], rows: list[list[str]]) -> list[str]:
    """Vocabulary findings for every row of one gate table, in row order.

    Args:
        header: Column header names for the table.
        rows: The table's data rows.

    Returns:
        list[str]: Non-empty finding messages.
    """
    return [item for row in rows if (item := _row_finding(header, row))]


class GateLogConfigError(Exception):
    """``.agents-gate-log.json`` is present and cannot be used."""


def _host_starts(path: Path) -> dict[str, int]:
    """Read the start sprints a host sets; empty when the file does not exist.

    Args:
        path: ``<host-root>/.agents-gate-log.json``.

    Returns:
        dict[str, int]: Start sprint per rule key that the file holds.

    Raises:
        OSError: If the path exists and is not a regular file, or is unreadable.
        TypeError: If it is JSON and not an object.
        ValueError: If it is not JSON, or a key or value is refused.
    """
    try:
        os.lstat(path)
    except FileNotFoundError:
        return {}
    if not path.is_file():
        raise OSError("not a regular file")
    data = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=_unique_keys)
    if not isinstance(data, dict):
        raise TypeError("expected a JSON object")
    values = {key: value for key, value in data.items() if not key.startswith("_")}
    for key, value in values.items():
        if key not in _DEFAULT_STARTS:
            raise ValueError(f"unknown key {key!r}, expected {', '.join(_DEFAULT_STARTS)}")
        if type(value) is not int or value < 1:
            raise ValueError(f"{key!r} must be an integer of 1 or more, got {value!r}")
    return values


def rule_starts(root: Path | None = None) -> dict[str, int | None]:
    """The first sprint id of each rule that has a start sprint.

    Args:
        root: Host root that may hold ``.agents-gate-log.json``; None means the
            root found from the working directory. Not used in the nucleus.

    Returns:
        dict[str, int | None]: Keys ``notes``, ``findings``, ``rounds`` and
        ``scripts``. None means the rule never applies. No number is below
        ``SKIP_BEFORE``.

    Raises:
        GateLogConfigError: If the file is present and cannot be used.
    """
    starts: dict[str, int | None] = dict(_DEFAULT_STARTS)
    if not is_nucleus():
        path = (root or project_root()) / GATE_LOG_CONFIG
        starts["scripts"] = None
        try:
            starts.update(_host_starts(path))
        except (OSError, TypeError, ValueError, RecursionError) as exc:
            raise GateLogConfigError(f"cannot use {path}: {exc}") from exc
    return {
        rule: None if start is None else max(start, SKIP_BEFORE)
        for rule, start in starts.items()
    }


def _origin(rule: str, start: int) -> str:
    """The end of a finding: from which sprint its rule applies, set by what."""
    where = (
        "set in scripts/check_gate_log.py"
        if is_nucleus()
        else f"set by the key {rule!r} of {GATE_LOG_CONFIG} at the host root"
    )
    return f" [rule {rule!r} applies from sprint {start}, {where}]"


def _non_integer_rounds(text: str) -> list[str]:
    """Findings for verdict rows whose Round is not an integer."""
    return [
        f"gate {gate!r}: Round {number!r} is not an integer"
        for gate, number in _verdict_rows(text)
        if not number.isdecimal()
    ]


def _rule_findings(rule: str, text: str, active: set[str]) -> list[str]:
    """Findings of one rule.

    Args:
        rule: A key of ``rule_starts``.
        text: The full SPRINT_LOG.md content.
        active: The rules that apply to this sprint; without ``notes``,
            ``rounds`` and ``scripts`` report what it would have reported.

    Returns:
        list[str]: Non-empty finding messages.
    """
    if rule == "notes":
        return unit_column_findings(text) + remediation_findings(text)
    if rule == "findings":
        return finding_row_findings(text)
    if rule == "rounds":
        unnumbered = [] if "notes" in active else _non_integer_rounds(text)
        return round_findings(text) + unnumbered
    return script_findings(text, require_notes="notes" not in active)


def collect_findings(text: str, sprint_id: int | None, root: Path | None = None) -> list[str]:
    """Findings of one sprint log. Empty means pass or skip.

    Args:
        text: The full SPRINT_LOG.md content.
        sprint_id: Sprint number; None applies the vocabulary rule only.
        root: Host root, passed to ``rule_starts``.

    Returns:
        list[str]: Non-empty finding messages.
    """
    if sprint_id is not None and sprint_id < SKIP_BEFORE:
        return []
    findings: list[str] = []
    for header, rows in gate_tables(text):
        findings.extend(_table_findings(header, rows))
    if sprint_id is None:
        return findings
    try:
        starts = rule_starts(root)
    except GateLogConfigError as exc:
        return [*findings, str(exc)]
    active = {rule for rule, start in starts.items() if start is not None and sprint_id >= start}
    for rule, start in starts.items():
        if rule in active:
            suffix = _origin(rule, start)
            findings.extend(item + suffix for item in _rule_findings(rule, text, active))
    return findings


def _unit_tables(text: str) -> list[tuple[list[str], list[list[str]]]]:
    """Gate tables that name both Gate and Verdict."""
    return [(header, rows) for header, rows in gate_tables(text) if "Gate" in header]


def _uses_units(text: str) -> bool:
    """True when a table that holds Gate and Verdict also holds Unit."""
    return any("Unit" in header for header, _ in _unit_tables(text))


def _unit_label(unit: str) -> str:
    """The unit part of a finding message; empty without a unit."""
    return f" unit {unit!r}" if unit else ""


def _unit_cell_fault(unit: str, short: bool) -> str:
    """What is wrong with the Unit cell of one row; empty when nothing is.

    Args:
        unit: The text read under the Unit column.
        short: Whether the row holds fewer cells than its header.

    Returns:
        str: The end of a finding message, or an empty string.
    """
    if not unit:
        return "empty Unit cell"
    return "fewer cells than its header, the Unit cell is not certain" if short else ""


def unit_column_findings(text: str) -> list[str]:
    """Findings for the placement and the cells of the Unit column of gate tables.

    Args:
        text: The full SPRINT_LOG.md content.

    Returns:
        list[str]: Empty when no gate table holds the column.
    """
    if not _uses_units(text):
        return []
    findings: list[str] = []
    for header, rows in _unit_tables(text):
        if "Unit" in header and header.index("Unit") < header.index("Verdict"):
            findings.append("gate table: the Unit column must come after Verdict")
        findings.extend(
            f"gate {_plain(_col(header, row, 'Gate'))!r} round "
            f"{_plain(_col(header, row, 'Round'))}: {fault}"
            for row in rows
            if _plain(_col(header, row, "Verdict"))
            and (fault := _unit_cell_fault(_plain(_col(header, row, "Unit")), len(row) < len(header)))
        )
    return findings


def _missing_unit_column(table: str, header: list[str], units: bool) -> list[str]:
    """The finding for a table that must name Unit and does not."""
    return [f"{table} table has no Unit column"] if units and "Unit" not in header else []


def _note_tables(text: str) -> tuple[dict[tuple[str, str, int], list[str]], list[str]]:
    """Collect the (gate, unit, round) keys recorded by Remediation notes tables.

    A table qualifies when its header names Gate, Round, Command and Exit.

    Args:
        text: The full SPRINT_LOG.md content.

    Returns:
        tuple: (Command cells per recorded key, findings for malformed note
        rows and, under the Unit column, for a table without it or an empty
        cell). The unit is empty when the log uses no units.
    """
    units = _uses_units(text)
    recorded: dict[tuple[str, str, int], list[str]] = {}
    findings: list[str] = []
    header: list[str] = []
    for line in _strip_html_comments(text).splitlines():
        if not line.strip().startswith("|"):
            header = []
            continue
        if _is_separator(line):
            continue
        cells = [_plain_keep(cell) for cell in split_cells(line)]
        if {"Gate", "Round", "Command", "Exit"} <= {_plain(c) for c in cells}:
            header = [_plain(c) for c in cells]
            findings.extend(_missing_unit_column("Remediation notes", header, units))
            continue
        if header:
            _note_row(header, cells, units, recorded, findings)
    return recorded, findings


def _plain_keep(cell: str) -> str:
    """Strip emphasis asterisks from a table cell, keeping backtick marks.

    Args:
        cell: One cell of a Markdown table row.

    Returns:
        str: The cell without ``*`` characters, trimmed.
    """
    return cell.replace("*", "").strip()


def _note_row(
    header: list[str],
    cells: list[str],
    units: bool,
    recorded: dict[tuple[str, str, int], list[str]],
    findings: list[str],
) -> None:
    """Validate one note row and add its key to ``recorded`` when well formed.

    Args:
        header: Header names of the Remediation notes table.
        cells: Cells of the row, in header order.
        units: Whether the log uses the Unit column.
        recorded: Command cells of the (gate, unit, round) keys accepted so far;
            a well-formed row adds its cell.
        findings: Findings so far; a malformed row appends one.
    """
    row = dict(zip(header, cells, strict=False))
    gate = _plain(row.get("Gate", "")).casefold()
    round_text = _plain(row.get("Round", ""))
    command = row.get("Command", "")
    exit_text = _plain(row.get("Exit", ""))
    if not round_text.isdecimal() or not re.search(r"`[^`]+`", command) or not exit_text.isdecimal():
        findings.append(f"malformed Remediation notes row for gate {gate!r}: {cells}")
        return
    unit = _plain(row.get("Unit", "")) if units else ""
    if units and "Unit" in header and (fault := _unit_cell_fault(unit, len(cells) < len(header))):
        findings.append(f"Remediation notes row for gate {gate!r} round {round_text}: {fault}")
    recorded.setdefault((gate, unit, int(round_text)), []).append(command)


def _round_finding(
    header: list[str], row: list[str], units: bool, recorded: dict[tuple[str, str, int], list[str]]
) -> str | None:
    """Find the missing Remediation note for one gate row.

    Args:
        header: Header names of the gate table.
        row: Cells of the gate row, in header order.
        units: Whether the log uses the Unit column.
        recorded: (gate, unit, round) keys that have a well-formed note row.

    Returns:
        str | None: The finding, or None when the row has no verdict yet, is
        round 1, or has a note for the prior round.
    """
    if not _plain(_col(header, row, "Verdict")):
        return None
    gate = _plain(_col(header, row, "Gate"))
    round_text = _plain(_col(header, row, "Round"))
    if not round_text.isdecimal():
        return f"gate {gate!r}: Round {round_text!r} is not an integer"
    previous = int(round_text) - 1
    unit = _plain(_col(header, row, "Unit")) if units else ""
    if previous >= 1 and (gate.casefold(), unit, previous) not in recorded:
        return (
            f"gate {gate!r}{_unit_label(unit)} round {round_text}: no Remediation notes row for "
            f"round {previous} with a backticked command and an Exit code"
        )
    return None


def remediation_findings(text: str) -> list[str]:
    """Findings for gate rows of Round >= 2 lacking a note for the prior round.

    Args:
        text: The full SPRINT_LOG.md content.

    Returns:
        list[str]: Non-empty finding messages; empty means the rule holds.
    """
    recorded, findings = _note_tables(text)
    units = _uses_units(text)
    for header, rows in gate_tables(text):
        items = (_round_finding(header, row, units, recorded) for row in rows)
        findings.extend(item for item in items if item)
    return findings


def _unique_keys(pairs: list[tuple[str, object]]) -> dict[str, object]:
    """Build one JSON object, refusing a key written twice."""
    if len({key for key, _ in pairs}) != len(pairs):
        raise ValueError("duplicate key")
    return dict(pairs)


def _is_script_list(names: object) -> bool:
    """True for a non-empty list of names that hold no path separator."""
    return (
        isinstance(names, list)
        and bool(names)
        and all(isinstance(name, str) and name and "/" not in name for name in names)
    )


def _gate_commands() -> dict[str, list[str]]:
    """Read the scripts that each gate runs from ``config/gate_commands.json``.

    Returns:
        dict[str, list[str]]: Script names per gate prefix.

    Raises:
        OSError: If the file is absent, not a regular file or unreadable.
        ValueError: If it is not JSON or does not have the expected shape.
    """
    path = agents_root() / GATE_COMMANDS
    if not path.is_file():
        raise OSError("not a regular file")
    data = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=_unique_keys)
    if not isinstance(data, dict) or {k for k in data if not k.startswith("_")} != {"gates"}:
        raise ValueError("expected an object with the key 'gates'")
    gates = data["gates"]
    if not isinstance(gates, dict) or set(gates) != set(GATE_PREFIXES):
        raise ValueError("'gates' must hold the keys 'QA' and 'Tester' only")
    if not all(_is_script_list(names) for names in gates.values()):
        raise ValueError("each gate needs a non-empty list of script names without a path")
    return gates


def _program_name(words: list[str]) -> str:
    """Name, without path, of what one simple command runs; empty if unknown."""
    while words and _ASSIGNMENT.match(words[0]):
        words = words[1:]
    if not words:
        return ""
    program = Path(words[0]).name
    if not _INTERPRETER.fullmatch(program):
        return program
    arguments = iter(words[1:])
    for word in arguments:
        if module := _MODULE_OPTION.fullmatch(word):
            return module.group(1) or next(arguments, "")
        if word.startswith("-c"):
            return ""
        if word in ("-W", "-X"):
            next(arguments, "")
            continue
        if not word.startswith("-"):
            return Path(word).name
    return ""


def _tokens(span: str) -> list[str]:
    """Shell words and operators of one span; none when a quote is not closed."""
    lexer = shlex.shlex(span, posix=True, punctuation_chars=True)
    lexer.whitespace_split = True
    try:
        return list(lexer)
    except ValueError:
        return []


def _run_names(cell: str) -> set[str]:
    """Names of the programs and scripts that the backticked spans of a cell run."""
    return {
        _program_name(list(words))
        for span in re.findall(r"`([^`]+)`", cell)
        for separator, words in groupby(_tokens(span), key=lambda t: set(t) <= _SEPARATORS)
        if not separator
    }


def _script_finding(
    header: list[str],
    row: list[str],
    units: bool,
    recorded: dict[tuple[str, str, int], list[str]],
    required: dict[str, list[str]],
    require_notes: bool,
) -> str | None:
    """Find the gate scripts that the notes of the prior round do not run.

    Args:
        header: Header names of the gate table.
        row: Cells of the gate row, in header order.
        units: Whether the log uses the Unit column.
        recorded: Command cells per (gate, unit, round).
        required: Script names per gate prefix.
        require_notes: Report a round that has no note row.

    Returns:
        str | None: The finding, or None when nothing is missing, the row needs
        no note, or the note is absent and ``require_notes`` is False
        (``_round_finding`` reports that).
    """
    gate = _plain(_col(header, row, "Gate"))
    round_text = _plain(_col(header, row, "Round"))
    prefix = _gate_of(gate)
    if not _plain(_col(header, row, "Verdict")) or prefix is None or not round_text.isdecimal():
        return None
    previous = int(round_text) - 1
    unit = _plain(_col(header, row, "Unit")) if units else ""
    cells = recorded.get((gate.casefold(), unit, previous))
    if previous < 1 or (cells is None and not require_notes):
        return None
    ran = set().union(*(_run_names(cell) for cell in cells or []))
    missing = [name for name in required[prefix] if name not in ran]
    if not missing:
        return None
    return (
        f"gate {gate!r}{_unit_label(unit)} round {round_text}: the Remediation notes of round "
        f"{previous} do not run {', '.join(missing)} ({GATE_COMMANDS.as_posix()})"
    )


def script_findings(text: str, require_notes: bool = False) -> list[str]:
    """Findings for notes that leave out a script of their gate.

    No sprint id is consulted here: ``collect_findings`` applies the start.

    Args:
        text: The full SPRINT_LOG.md content.
        require_notes: Report a round that has no note row; True when the
            ``notes`` rule does not apply.

    Returns:
        list[str]: One finding per gate row lacking scripts, or one naming the
        config file when it cannot be used.
    """
    try:
        required = _gate_commands()
    except (OSError, ValueError, RecursionError) as exc:
        return [f"cannot use {GATE_COMMANDS.as_posix()}: {exc}"]
    recorded = _note_tables(text)[0]
    units = _uses_units(text)
    items = (
        _script_finding(header, row, units, recorded, required, require_notes)
        for header, rows in gate_tables(text)
        for row in rows
    )
    return list(dict.fromkeys(item for item in items if item))


def _findings_rows(
    text: str,
) -> tuple[list[list[str]], list[dict[str, str]], list[dict[str, str]]]:
    """Headers and data rows of the ``### Gate findings`` tables.

    A table qualifies when its header names Round, ID and Check.

    Args:
        text: The full SPRINT_LOG.md content.

    Returns:
        tuple: (header of each table, rows as header-to-cell mappings, those of
        the rows that wrote fewer cells than their header). A cell that a row
        does not write maps to an empty string.
    """
    headers: list[list[str]] = []
    rows: list[dict[str, str]] = []
    short: list[dict[str, str]] = []
    header: list[str] = []
    for line in _strip_html_comments(text).splitlines():
        if not line.strip().startswith("|"):
            header = []
            continue
        if _is_separator(line):
            continue
        cells = [_plain(c) for c in _cells(line)]
        if {"Round", "ID", "Check"} <= set(cells):
            header = cells
            headers.append(header)
            continue
        if header:
            rows.append(dict(zip(header, cells + [""] * len(header), strict=False)))
            short.extend(rows[-1:] if len(cells) < len(header) else [])
    return headers, rows, short


def _findings_unit_findings(
    headers: list[list[str]], rows: list[dict[str, str]], short: list[dict[str, str]]
) -> list[str]:
    """Findings that the Unit column brings to the Gate findings tables.

    Args:
        headers: Header of each Gate findings table.
        rows: Rows of those tables.
        short: The rows that wrote fewer cells than their header.

    Returns:
        list[str]: A table without the column, an empty or uncertain cell in it,
        or an id that more than one row carries.
    """
    findings = [item for header in headers
                for item in _missing_unit_column("Gate findings", header, True)]
    findings += [
        f"Gate findings row {row.get('ID', '')!r} round {row.get('Round', '')}: {fault}"
        for row in rows
        if "Unit" in row and (fault := _unit_cell_fault(row["Unit"], row in short))
    ]
    counts = Counter(row["ID"] for row in rows if row.get("ID"))
    return findings + [
        f"Gate findings: id {name} appears {count} times"
        for name, count in counts.items()
        if count > 1
    ]


def _missing_row_finding(
    header: list[str],
    row: list[str],
    unit: str,
    rounds: set[tuple[str, str]],
    ids: set[tuple[str, str]],
) -> list[str]:
    """Findings for one gate row that reports S0-S2 without Gate findings rows.

    Args:
        header: Header names of the gate table.
        row: Cells of the gate row, in header order.
        unit: Unit of the row; empty when the log uses no units.
        rounds: (unit, round) keys that have a Gate findings row.
        ids: (unit, finding id) keys that have a Gate findings row.

    Returns:
        list[str]: Zero or more finding messages.
    """
    if _plain(_col(header, row, "Severity")).upper() not in SEVERE:
        return []
    gate = _plain(_col(header, row, "Gate"))
    round_text = _plain(_col(header, row, "Round"))
    cited = _FINDING_ID.findall(_col(header, row, "Notes"))
    where = f"gate {gate!r}{_unit_label(unit)} round {round_text}"
    found = [f"{where}: {i} has no Gate findings row" for i in cited if (unit, i) not in ids]
    if not found and (unit, round_text) not in rounds:
        found.append(f"{where}: S0-S2 severity with no Gate findings row")
    return found


def finding_row_findings(text: str) -> list[str]:
    """Findings for S0-S2 gate rows that lack their Gate findings rows.

    Args:
        text: The full SPRINT_LOG.md content.

    Returns:
        list[str]: Non-empty finding messages; empty means the rule holds.
    """
    units = _uses_units(text)
    headers, found, short = _findings_rows(text)
    keys = [(r.get("Unit", "") if units else "", r) for r in found]
    rounds = {(unit, r.get("Round", "")) for unit, r in keys}
    ids = {(unit, r.get("ID", "")) for unit, r in keys}
    findings = _findings_unit_findings(headers, found, short) if units else []
    return findings + [
        item
        for header, rows in gate_tables(text)
        for row in rows
        for item in _missing_row_finding(
            header, row, _plain(_col(header, row, "Unit")) if units else "", rounds, ids
        )
    ]


def _gate_of(cell: str) -> str | None:
    """Map a Gate cell to its prefix, "QA" or "Tester"; None for any other."""
    return next((p for p in GATE_PREFIXES if cell.startswith(p)), None)


def _commented_rows(text: str) -> list[tuple[str, ...]]:
    """Normalised cells of every commented line that reads as a gate row.

    Args:
        text: The full SPRINT_LOG.md content.

    Returns:
        list[tuple[str, ...]]: One tuple per table line inside a closed or
        unterminated comment whose cells are a QA/Tester gate, an integer
        round and a known verdict.
    """
    regions = _HTML_COMMENT.findall(text)
    _, opener, tail = _HTML_COMMENT.sub("", text).partition("<!--")
    regions.append(opener + tail)
    lines = (
        line.strip().removeprefix("<!--").removesuffix("-->").strip()
        for region in regions
        for line in region.splitlines()
    )
    rows = (
        tuple(_plain(cell) for cell in split_cells(line))
        for line in lines
        if line.startswith("|")
    )
    return [cells for cells in rows if _is_gate_row(cells)]


def _is_gate_row(cells: tuple[str, ...]) -> bool:
    """True when the first three cells are a gate, an integer round and a verdict."""
    if len(cells) < 3 or _gate_of(cells[0]) is None:
        return False
    return cells[1].isdecimal() and cells[2].upper() in VERDICTS


def _template_examples() -> set[tuple[str, ...]]:
    """Gate rows commented in the sprint log template; none if it is unreadable."""
    path = agents_root() / _TEMPLATE
    try:
        if not path.is_file():
            raise OSError("not a regular file")
        return set(_commented_rows(path.read_text(encoding="utf-8")))
    except (OSError, ValueError) as exc:
        print(f"check_gate_log: cannot read {path}, no row is exempt: {exc}", file=sys.stderr)
        return set()


def _hidden_row_findings(text: str, gate: str | None) -> list[str]:
    """Findings for commented gate rows that are not template examples."""
    rows = _commented_rows(text)
    if not rows:
        return []
    examples = _template_examples()
    return [
        f"gate {_gate_of(cells[0])!r} round {cells[1]}: gate row inside an HTML comment"
        for cells in rows
        if cells not in examples and gate in (None, _gate_of(cells[0]))
    ]


def _unit_verdict_rows(text: str) -> list[tuple[str, str, str]]:
    """(Gate, Round, unit) cells of every visible verdict row under a Gate column."""
    units = _uses_units(text)
    return [
        (_plain(_col(header, row, "Gate")), _plain(_col(header, row, "Round")),
         _plain(_col(header, row, "Unit")) if units else "")
        for header, rows in _unit_tables(text)
        for row in rows
        if _plain(_col(header, row, "Verdict"))
    ]


def _verdict_rows(text: str) -> list[tuple[str, str]]:
    """(Gate cell, Round cell) of every visible verdict row under a Gate column."""
    return [(gate, number) for gate, number, _ in _unit_verdict_rows(text)]


def _visible_rounds(text: str) -> tuple[dict[tuple[str, str], Counter[int]], list[str]]:
    """Count the rounds of the visible verdict rows of each gate and unit.

    Args:
        text: The full SPRINT_LOG.md content.

    Returns:
        tuple: (round counts per (gate prefix, unit), findings for Gate cells
        with neither prefix). The unit is empty when the log uses no units.
    """
    rounds: dict[tuple[str, str], Counter[int]] = {}
    unknown: list[str] = []
    for cell, number, unit in _unit_verdict_rows(text):
        prefix = _gate_of(cell)
        if prefix is None:
            unknown.append(f"gate cell {cell!r} starts with neither 'QA' nor 'Tester'")
            continue
        if number.isdecimal():
            rounds.setdefault((prefix, unit), Counter())[int(number)] += 1
    return rounds, unknown


def _sequence_findings(where: str, counts: Counter[int]) -> list[str]:
    """Findings for one gate (and unit) whose rounds are not exactly 1..n, each once."""
    findings = [f"{where}: round 0, rounds start at 1"] if 0 in counts else []
    previous = 0
    for number in sorted(counts.keys() - {0}):
        if number - previous > 1:
            first, last = previous + 1, number - 1
            span = str(first) if first == last else f"{first}-{last}"
            findings.append(f"{where}: missing round {span}")
        previous = number
    findings.extend(
        f"{where}: round {number} appears {count} times"
        for number, count in sorted(counts.items())
        if count > 1
    )
    return findings


def round_findings(text: str, gate: str | None = None) -> list[str]:
    """Findings for missing, repeated or commented-out Quality Gate rounds.

    No sprint id is consulted here: a caller applies the ``rounds`` start of ``rule_starts`` itself.

    Args:
        text: The full SPRINT_LOG.md content.
        gate: "QA" or "Tester" to report that gate only; None reports both.
            A Gate cell with neither prefix is reported in every case.

    Returns:
        list[str]: Non-empty finding messages; empty means the rule holds.

    Raises:
        ValueError: If ``gate`` is another value, which would filter out every
            finding and pass.
    """
    if gate is not None and gate not in GATE_PREFIXES:
        raise ValueError(f"gate must be 'QA', 'Tester' or None, got {gate!r}")
    rounds, findings = _visible_rounds(text)
    for prefix, unit in sorted(rounds, key=lambda key: GATE_PREFIXES.index(key[0])):
        if gate in (None, prefix):
            where = f"gate {prefix!r}{_unit_label(unit)}"
            findings.extend(_sequence_findings(where, rounds[prefix, unit]))
    findings.extend(_hidden_row_findings(text, gate))
    return findings


def count_escape_rows(text: str) -> int:
    """Count gate rows whose Notes cell holds the whole word ``escape``.

    Advisory only (rules/qa_and_testing.md §4, convergence rule 2): the count
    never feeds an exit code. Only the Notes cell is matched, so ``escaped``
    or ``escape`` in another column is not counted. A table with no Notes
    column contributes 0.

    Args:
        text: The full SPRINT_LOG.md content.

    Returns:
        int: Number of gate rows marked ``escape``.
    """
    return sum(
        1
        for header, rows in gate_tables(text)
        for row in rows
        if _ESCAPE.search(_col(header, row, "Notes"))
    )


def check(sprint_dir: Path) -> int:
    """Audit one sprint directory. Returns the process exit code."""
    path = sprint_dir / "SPRINT_LOG.md"
    if not path.is_file():
        print(f"[OK] check_gate_log: no SPRINT_LOG.md under {sprint_dir} (skip)")
        return 0
    sprint_id = sprint_id_from_dir(sprint_dir)
    text = path.read_text(encoding="utf-8")
    findings = collect_findings(text, sprint_id, project_root(sprint_dir))
    if not findings:
        print(f"[OK] check_gate_log: {path}")
        print(f"escape rows: {count_escape_rows(text)}")
        return 0
    print(f"❌ check_gate_log: {path}", file=sys.stderr)
    for item in findings:
        print(f"   • {item}", file=sys.stderr)
    print(f"escape rows: {count_escape_rows(text)}")
    return 2


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    parser.add_argument("--sprint-dir", type=Path, help="Canonical sprint directory")
    parser.add_argument("--current-sprint", action="store_true")
    args = parser.parse_args()
    if args.current_sprint:
        try:
            target = current_sprint_dir(project_root())
        except CurrentSprintError as exc:
            print(f"❌ check_gate_log: {exc}", file=sys.stderr)
            return 2
        if target is None:
            print("[OK] check_gate_log: no current sprint directory (skip)")
            return 0
        return check(target)
    if args.sprint_dir is None:
        parser.error("--sprint-dir or --current-sprint is required")
    if not args.sprint_dir.is_dir():
        print(f"❌ check_gate_log: --sprint-dir {args.sprint_dir} is not a directory", file=sys.stderr)
        return 2
    return check(args.sprint_dir)


if __name__ == "__main__":
    sys.exit(main())
