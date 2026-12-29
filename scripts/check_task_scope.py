"""Fail when the current sprint's task_scope.md omits Model/Effort.

``F-026-A2``: ``tier_escalation`` worked when a human asked, and slept for three
sprints when nobody did. This check makes the absence a deterministic finding.

Historical sprints before 028 are skipped (their tables never claimed those
columns). A ``--sprint-dir`` whose tables *claim* Model/Effort, or whose prose
declares Cursor, is always checked.

invoked_by: workflows/close_workflow.md Phase 2.6, workflows/pipeline_workflow.md
Phase 4.3, Makefile `verify`.

Usage:
    python3 scripts/check_task_scope.py --sprint-dir docs/sprints/030-core-pipeline
    python3 scripts/check_task_scope.py --current-sprint
    python3 scripts/check_task_scope.py --sprint-dir docs/sprints/059-core-pipeline --batches

An optional ``Depends on`` column in a Work table lists, per unit, ``-`` or an
empty cell (none) or comma-separated unit ids from the ``#`` column. When the
column is present the check refuses an id naming no unit, a unit depending on
itself, and a dependency cycle. ``--batches`` prints the remaining order of the
units whose Status is the pending mark, one ``batch N: id id`` line per batch of
at most ``MAX_BATCH`` units whose dependencies landed (a dependency on a
non-pending unit counts as landed) and whose ``File`` cells differ (plan D11 of
Sprint 059). ``--batches`` refuses, with exit 2 and no batch, a unit whose Status
is missing (no Status column, or an empty cell) or unrecognised; the audit does not.
The audit and ``--batches`` both refuse an id repeated in the ``#`` column of the
Work tables, with or without a ``Depends on`` column: ``schedule`` removes pending
units by id, so a repeated row would never be dispatched.

Also refuses a row whose assignee cannot perform the operation it is given: a
profile with no ``Write``/``Edit`` tool cannot ``create``/``modify``/``delete`` a
file. Sprints 030 and 031 recorded such rows as executed successfully.

``Est. cost`` and ``Suspend after`` columns (plan decisions D14 and D40 of Sprint
059) are required on every Work table from ``COST_FROM_SPRINT``, and checked on
an earlier sprint whose Work table carries either of them. ``Est. cost`` is a
non-negative integer of ``fresh`` tokens and ``Suspend after`` is ``yes`` or
empty. In file row order the check sums ``Est. cost``; a unit is non-compliant
when ``baseline_context + sum > 5 * baseline_context`` (equal passes), where
``baseline_context`` is read from ``config/unit_cost_estimates.json`` and a
missing or non-positive value is a finding. ``Suspend after: yes`` zeroes the
sum after that unit is counted.

From ``PLAN_FROM_SPRINT`` the audit also compares the ids of the table rows in the
``## Work`` section of ``IMPLEMENTATION_PLAN.md`` with the ``#`` ids of the Work
tables of ``task_scope.md`` (segment and dependent-file tables are not Work tables);
an id on one side only, or an unreadable plan, is a finding (RV-17, KI-060-02).
A plan id is read as a capital letter, a hyphen, digits and an optional lower-case
letter (``A-1``, ``A-100``, ``C-01b``); a plan row with another shape is not read.
The ids of ``task_scope.md`` are compared as written.

Round loop (Phase 4.3 round loop, ``workflows/pipeline_workflow.md``): only lines
that START with ``**Round result**:`` or ``**Human decision**:`` are read; a table
row holding either token in the middle is not. A loop runs from the start of the
file, or from a ``**Human decision**:`` line, to the next ``**Human decision**:``
line, and consecutive rounds are counted inside one loop only. Findings: (i) a
round with ``highest S3`` or ``none`` followed by another round, (ii) a fourth round
after three consecutive rounds with ``highest`` S0-S2, (iii) a ``next`` that
contradicts those rules, and a ``**Round result**:`` line that does not parse.
Rounds without such a line are not judged.

Exit codes:
    0 — pass, or skip (historical columns / non-canonical dir / no anchor or
        no ``current_sprint`` block)
    2 — a task_scope.md with no work-unit rows (empty, blank or headings only),
        a repeated unit id, a bad ``Depends on`` value, units ``--batches`` cannot schedule, an anchor that names no existing sprint directory, shape, undeclared mechanical-high row, incapable assignee, or a
        canonical sprint directory holding no task_scope.md at all (RA-11), a round-loop finding
"""

from __future__ import annotations

import argparse
import collections
import json
import re
import sys
from pathlib import Path
from typing import NamedTuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _current_sprint import CurrentSprintError, current_sprint_dir, project_root
from _md_table import split_cells
from _root import agents_root

MODEL_FROM_SPRINT = 28
COST_FROM_SPRINT = 60
PLAN_FROM_SPRINT = 60
PLAN_FILE = "IMPLEMENTATION_PLAN.md"
PLAN_ROW = re.compile(r"^\| ([A-Z]-[0-9]+[a-z]?) \|")
COST_COLUMNS = ("Est. cost", "Suspend after")
SOFT_MULTIPLE = 5
COST_CONFIG = "unit_cost_estimates.json"
MECHANICAL_PROFILES = frozenset({"devops_agent", "git_sync_agent", "topology_mapper"})
MECHANICAL_MODELS = frozenset({"haiku", "composer-2.5", "composer-2"})
WORK_KEYS = ("File", "Operation", "Risk", "Assignee")
MAX_BATCH = 4
NO_WORK_ROWS = (
    "task_scope.md holds no work-unit rows: a zero-byte, blank or heading-only "
    "file would disable jurisdictional_lock and no_interference while passing."
)
COMMITTED_STATUS = re.compile(r"^\u2705\s+`?[0-9a-f]{7,40}\b")
WRITE_TOOLS = frozenset({"Write", "Edit"})
# Matched as substrings: real tables write "modify/create", "create + delete"
# and "modify (hito 2 gate)", so equality missed most of them. Deliberately
# excludes "emit verdict" — a gate emits, the orchestrator transcribes, and
# ADR-0008 gives the emitting role no file to write.
MUTATING_OPERATIONS = (
    "create",
    "modify",
    "delete",
    "move",
    "regenerate",
    "append",
    "transcribe",
)


def sprint_id_from_dir(sprint_dir: Path) -> int | None:
    """Leading digits of ``030-core-pipeline`` → 30."""
    name = sprint_dir.name
    prefix, separator, _ = name.partition("-")
    if separator and len(prefix) >= 3 and prefix.isascii() and prefix.isdigit():
        return int(prefix)
    return None


def _cells(line: str) -> list[str]:
    """Split a Markdown table row into cells, honouring the ``\\|`` escape.

    Args:
        line: One raw table row.

    Returns:
        list[str]: Stripped cells; an escaped pipe stays inside its cell as ``|``.
    """
    return [cell.strip("`") for cell in split_cells(line)]


def _is_separator(line: str) -> bool:
    stripped = line.strip()
    return stripped.startswith("|") and set(stripped) <= set("|:- ")


def _is_work_header(line: str) -> bool:
    """True when this line is a table header row naming every WORK_KEYS.

    Args:
        line: One raw line from the source document.
    """
    return (line.strip().startswith("|") and not _is_separator(line)
            and all(key in _cells(line) for key in WORK_KEYS))


def _collect_rows(lines: list[str], start: int) -> tuple[list[list[str]], int]:
    """Collect the body rows of a table starting at ``start``.

    Args:
        lines: All lines of the source document.
        start: Index of the first line after the header (and its
            separator, if already skipped by the caller).

    Returns:
        tuple[list[list[str]], int]: The parsed rows, and the index of the
        first line that is no longer part of this table.
    """
    rows: list[list[str]] = []
    index = start
    while index < len(lines) and lines[index].strip().startswith("|"):
        if not _is_separator(lines[index]):
            rows.append(_cells(lines[index]))
        index += 1
    return rows, index


def work_tables(text: str) -> list[tuple[list[str], list[list[str]]]]:
    """Work tables: headers that include File, Operation, Risk, Assignee."""
    tables: list[tuple[list[str], list[list[str]]]] = []
    lines = text.splitlines()
    index = 0
    while index < len(lines):
        line = lines[index]
        if not _is_work_header(line):
            index += 1
            continue
        header = _cells(line)
        index += 1
        if index < len(lines) and _is_separator(lines[index]):
            index += 1
        rows, index = _collect_rows(lines, index)
        tables.append((header, rows))
    return tables


def requires_model_columns(sprint_id: int | None, text: str) -> bool:
    """True when this file must carry Model and Effort on every Work table."""
    if sprint_id is not None and sprint_id >= MODEL_FROM_SPRINT:
        return True
    lowered = text.lower()
    if "cursor" in lowered and (
        "session_tool" in lowered or "delegation_mode" in lowered or "**mode.**" in lowered
    ):
        return True
    return "Model | Effort" in text or "Model \\| Effort" in text


def requires_cost_columns(
    sprint_id: int | None, tables: list[tuple[list[str], list[list[str]]]]
) -> bool:
    """True when the budget columns are required or claimed by a Work table."""
    if sprint_id is not None and sprint_id >= COST_FROM_SPRINT:
        return True
    return any(name in header for header, _ in tables for name in COST_COLUMNS)


def _col(header: list[str], row: list[str], name: str) -> str:
    try:
        position = header.index(name)
    except ValueError:
        return ""
    return row[position] if position < len(row) else ""


def profile_tools(profile: str, root: Path) -> frozenset[str] | None:
    """Tools declared in a profile's frontmatter, or None when it has no file.

    Args:
        profile (str): Snake_case profile name as written in the Assignee cell.
        root (Path): Framework root holding ``agents/``.

    Returns:
        frozenset[str] | None: Declared tool names, or None if no such profile.
    """
    candidates = [root / "agents" / f"{profile}.md"]
    candidates.extend(sorted(root.glob(f"profiles/*/agents/{profile}.md")))
    for path in candidates:
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8")
        match = re.search(r"^tools:\s*(.+)$", text, re.MULTILINE)
        if match is None:
            return frozenset()
        return frozenset(part.strip() for part in match.group(1).split(",") if part.strip())
    return None


def _capability_findings(
    header: list[str], rows: list[list[str]], root: Path
) -> list[str]:
    """Rows whose assignee cannot perform the operation the row assigns it."""
    findings: list[str] = []
    for row in rows:
        operation = _col(header, row, "Operation").strip().lower()
        assignee = _col(header, row, "Assignee")
        profile = assignee.split()[0].strip("`,") if assignee else ""
        mutates = any(verb in operation for verb in MUTATING_OPERATIONS)
        if not mutates or not profile:
            continue
        unit = _col(header, row, "#") or "?"
        tools = profile_tools(profile, root)
        if tools is None:
            findings.append(f"Unit {unit}: assignee {profile!r} has no profile file.")
            continue
        if not tools & WRITE_TOOLS:
            findings.append(
                f"Unit {unit}: {profile} is assigned a {operation!r} but declares "
                f"no Write/Edit tool (declares: {', '.join(sorted(tools)) or 'none'})."
            )
    return findings


class Unit(NamedTuple):
    """One Work row: id, claimed file, dependencies, wave and Status text.

    ``pending`` is true only when the Status cell holds the pending mark.
    """

    id: str
    file: str
    deps: tuple[str, ...]
    has_column: bool
    table: int = 0
    status: str = ""

    @property
    def pending(self) -> bool:
        """True when the Status cell holds the pending mark."""
        return "\u23f3" in self.status

    @property
    def recognised(self) -> bool:
        """True when the Status is the pending mark, committed, replaced or RECORD."""
        return bool(
            self.pending
            or COMMITTED_STATUS.match(self.status)
            or self.status.startswith(("replaced", "RECORD"))
        )


def _parse_deps(cell: str) -> tuple[str, ...]:
    """Unit ids of a ``Depends on`` cell; ``-`` and empty mean none."""
    parts = (part.strip().strip("`") for part in cell.split(","))
    return tuple(part for part in parts if part and part != "-")


def _row_unit(header: list[str], row: list[str], table: int) -> Unit | None:
    unit_id = _col(header, row, "#")
    if not unit_id:
        return None
    return Unit(
        unit_id,
        _col(header, row, "File"),
        _parse_deps(_col(header, row, "Depends on")),
        "Depends on" in header,
        table,
        _col(header, row, "Status").strip(),
    )


def work_units(tables: list[tuple[list[str], list[list[str]]]]) -> list[Unit]:
    """Units of every Work table, in table order, rows without an id skipped.

    Each unit records the index of its table; ``schedule`` treats it as a wave.
    """
    parsed = (
        _row_unit(header, row, number)
        for number, (header, rows) in enumerate(tables)
        for row in rows
    )
    return [unit for unit in parsed if unit is not None]


def _dependency_problem(unit: Unit, dep: str, known: set[str]) -> str | None:
    if dep == unit.id:
        return f"Unit {unit.id}: depends on itself."
    if dep not in known:
        return f"Unit {unit.id}: depends on {dep!r}, which names no unit."
    return None


def _unit_dependency_findings(unit: Unit, known: set[str]) -> list[str]:
    problems = (_dependency_problem(unit, dep, known) for dep in unit.deps)
    return [problem for problem in problems if problem is not None]


def _cycle_members(units: list[Unit], known: set[str]) -> list[str]:
    """Units left after peeling every unit whose dependencies are all peeled."""
    waiting = {
        unit.id: {dep for dep in unit.deps if dep in known and dep != unit.id}
        for unit in units
    }
    while True:
        free = [name for name, deps in waiting.items() if not deps]
        if not free:
            return sorted(waiting)
        for name in free:
            del waiting[name]
        for deps in waiting.values():
            deps.difference_update(free)


def dependency_findings(units: list[Unit]) -> list[str]:
    """Unknown ids, self-dependencies and cycles. Empty without the column."""
    if not any(unit.has_column for unit in units):
        return []
    known = {unit.id for unit in units}
    findings: list[str] = []
    for unit in units:
        findings.extend(_unit_dependency_findings(unit, known))
    cyclic = _cycle_members(units, known)
    if cyclic:
        findings.append(
            "Dependency cycle among or behind units: " + ", ".join(cyclic) + "."
        )
    return findings


def duplicate_findings(units: list[Unit]) -> list[str]:
    """One finding per id that more than one unit carries."""
    counts = collections.Counter(unit.id for unit in units)
    return [f"Unit {name}: id appears {count} times." for name, count in counts.items() if count > 1]


def status_findings(units: list[Unit]) -> list[str]:
    """One finding per unit whose non-empty Status is not a recognised form."""
    return [
        f"Unit {unit.id}: unrecognised Status {unit.status!r} (expected the pending "
        "mark, a check mark and a short SHA, 'replaced' or 'RECORD')."
        for unit in units
        if unit.status and not unit.recognised
    ]


def _fill_batch(ready: list[Unit]) -> list[Unit]:
    """First units of ``ready`` (table order) with distinct files, up to MAX_BATCH."""
    batch: list[Unit] = []
    files: set[str] = set()
    for unit in ready:
        if len(batch) >= MAX_BATCH:
            break
        if unit.file and unit.file in files:
            continue
        files.add(unit.file)
        batch.append(unit)
    return batch


def schedule(units: list[Unit]) -> tuple[list[list[str]], list[str]]:
    """Batches of pending unit ids, and the ids that could not be scheduled.

    Only units whose Status holds the pending mark are scheduled. A unit whose
    Status is a recognised non-pending form (committed with a short SHA,
    ``replaced``, ``RECORD``) counts as landed for the dependencies of pending
    units and never appears in a batch.

    Args:
        units: Work units in table order.

    Returns:
        tuple[list[list[str]], list[str]]: Batches in dispatch order; each batch
        treats the earlier ones as landed and holds units of one table only: a
        table is a barrier, so the earliest table with a pending unit is placed
        entirely before the next one starts. The second item is empty on success.
    """
    landed = {unit.id for unit in units if not unit.pending}
    remaining = [unit for unit in units if unit.pending]
    batches: list[list[str]] = []
    while remaining:
        wave = remaining[0].table
        ready = [
            unit for unit in remaining
            if unit.table == wave and landed.issuperset(unit.deps)
        ]
        batch = _fill_batch(ready)
        if not batch:
            return batches, [unit.id for unit in remaining]
        ids = [unit.id for unit in batch]
        batches.append(ids)
        landed.update(ids)
        remaining = [unit for unit in remaining if unit.id not in ids]
    return batches, []


ROUND_LINE = re.compile(
    r"^\*\*Round result\*\*: opened (?P<opened>.+?); highest (?P<highest>S[0-3]|none); "
    r"next (?P<next>round \d+|human approval|re-plan with human)$"
)
HUMAN_LINE = re.compile(r"^\*\*Human decision\*\*: \d{4}-\d{2}-\d{2}; (approval|re-plan)$")
SEVERE = frozenset({"S0", "S1", "S2"})


def _expected_next(highest: str, streak: int) -> str:
    """Prefix the ``next`` of a round must start with."""
    if highest not in SEVERE:
        return "human approval"
    return "re-plan with human" if streak >= 3 else "round"


def _loop_findings(rounds: list[tuple[int, str, str]]) -> list[str]:
    """Findings (i)-(iii) for the rounds of one loop, as ``(line, highest, next)``."""
    findings: list[str] = []
    streak = 0
    previous = ""
    for line_no, highest, following in rounds:
        if previous and previous not in SEVERE:
            findings.append(
                f"Line {line_no}: a round follows a round with highest "
                f"{previous}, which had to go to the human first."
            )
        if streak >= 3:
            findings.append(
                f"Line {line_no}: a fourth consecutive round with highest S0-S2 "
                "runs without a re-plan with the human."
            )
        streak = streak + 1 if highest in SEVERE else 0
        if not following.startswith(_expected_next(highest, streak)):
            findings.append(
                f"Line {line_no}: highest {highest} (consecutive {streak}) "
                f"contradicts next '{following}'."
            )
        previous = highest
    return findings


def _round_line(line_no: int, line: str) -> tuple[str, tuple[int, str, str] | str | None]:
    """Classify one line as ``("human", error|None)``, ``("round", row|error)`` or ``("", None)``."""
    if line.startswith("**Human decision**:"):
        bad = None if HUMAN_LINE.match(line) else f"Line {line_no}: malformed **Human decision**: line."
        return "human", bad
    if not line.startswith("**Round result**:"):
        return "", None
    match = ROUND_LINE.match(line)
    if match is None:
        return "round", f"Line {line_no}: malformed **Round result**: line."
    return "round", (line_no, match["highest"], match["next"])


def round_findings(text: str) -> list[str]:
    """Round-loop findings (i)-(iii) and malformed ``**Round result**:`` lines."""
    findings: list[str] = []
    rounds: list[tuple[int, str, str]] = []
    for line_no, raw in enumerate(text.splitlines(), start=1):
        kind, item = _round_line(line_no, raw.rstrip())
        if kind == "human":
            findings.extend(([item] if item else []) + _loop_findings(rounds))
            rounds = []
            continue
        if isinstance(item, str):
            findings.append(item)
        if isinstance(item, tuple):
            rounds.append(item)
    return findings + _loop_findings(rounds)


def collect_findings(
    text: str, sprint_id: int | None, root: Path | None = None
) -> list[str]:
    """Dependency, shape, mechanical-high and capability findings. Empty means pass."""
    tables = work_tables(text)
    units = work_units(tables)
    if not units:
        return [NO_WORK_ROWS]
    resolved_root = root if root is not None else agents_root()
    findings = duplicate_findings(units) + dependency_findings(units)
    findings += round_findings(text)
    if requires_cost_columns(sprint_id, tables):
        findings += budget_findings(tables, resolved_root)
    if not requires_model_columns(sprint_id, text):
        return findings
    for header, rows in tables:
        findings.extend(_capability_findings(header, rows, resolved_root))
        if "Model" not in header or "Effort" not in header:
            findings.append(
                "Work table is missing Model/Effort columns "
                f"(header: {' | '.join(header)})."
            )
            continue
        findings.extend(_mechanical_high_findings(header, rows))
    return findings


def load_baseline(root: Path) -> tuple[int | None, str]:
    """Read ``baseline_context`` from the unit cost estimates.

    Args:
        root: Framework root holding ``config/``.

    Returns:
        tuple[int | None, str]: The baseline and an empty string, or None and
        the reason it is unusable.
    """
    path = root / "config" / COST_CONFIG
    try:
        value = json.loads(path.read_text(encoding="utf-8")).get("baseline_context")
    except (OSError, ValueError, AttributeError) as exc:
        return None, f"cannot read baseline_context from config/{COST_CONFIG}: {exc}"
    if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
        return None, f"baseline_context in config/{COST_CONFIG} is not a positive integer."
    return value, ""


def _cost_cells_problem(unit: str, cost: str, suspend: str) -> str | None:
    """Reason a unit's budget cells are malformed, or None."""
    if not (cost.isascii() and cost.isdigit()):
        return f"Unit {unit}: Est. cost {cost!r} is not a non-negative integer."
    if suspend not in ("", "yes"):
        return f"Unit {unit}: Suspend after {suspend!r} is neither 'yes' nor empty."
    return None


def _budget_rows(
    tables: list[tuple[list[str], list[list[str]]]],
) -> list[tuple[str, str, str]]:
    """Unit id, Est. cost and Suspend after cells of every row, in file row order."""
    return [
        (_col(header, row, "#"), _col(header, row, "Est. cost").strip(),
         _col(header, row, "Suspend after").strip())
        for header, rows in tables for row in rows if _col(header, row, "#")
    ]


def budget_findings(
    tables: list[tuple[list[str], list[list[str]]]], root: Path
) -> list[str]:
    """Missing budget columns, malformed cells and units past the soft bound."""
    missing = [
        f"Work table is missing {name} column (header: {' | '.join(header)})."
        for header, _ in tables for name in COST_COLUMNS if name not in header
    ]
    if missing:
        return missing
    baseline, reason = load_baseline(root)
    if baseline is None:
        return [reason]
    findings: list[str] = []
    total = 0
    for unit, cost, suspend in _budget_rows(tables):
        problem = _cost_cells_problem(unit, cost, suspend)
        if problem is not None:
            findings.append(problem)
            continue
        total += int(cost)
        if baseline + total > SOFT_MULTIPLE * baseline:
            findings.append(
                f"Unit {unit}: cumulative Est. cost {total} projects the cycle past "
                f"{SOFT_MULTIPLE}x baseline_context {baseline} with no earlier "
                "Suspend after: yes."
            )
        if suspend == "yes":
            total = 0
    return findings


def _mechanical_high_findings(header: list[str], rows: list[list[str]]) -> list[str]:
    findings: list[str] = []
    for row in rows:
        assignee = _col(header, row, "Assignee")
        risk = _col(header, row, "Risk").lower()
        model = _col(header, row, "Model").lower()
        profile = assignee.split()[0].strip("`,") if assignee else ""
        if profile not in MECHANICAL_PROFILES or risk != "high":
            continue
        note = assignee.lower() + " " + " ".join(row).lower()
        escalated = "escalat" in note or "keep" in note
        still_mechanical = any(token in model for token in MECHANICAL_MODELS) or not model
        if still_mechanical and not escalated:
            unit = _col(header, row, "#") or "?"
            findings.append(
                f"Unit {unit}: mechanical profile {profile} at high risk with "
                f"model {model or '(empty)'} and no escalation/keep note."
            )
    return findings


def plan_work_ids(plan_text: str) -> list[str]:
    """Unit ids of the table rows inside the plan's ``## Work`` section.

    Args:
        plan_text: Full text of ``IMPLEMENTATION_PLAN.md``.

    Returns:
        list[str]: Ids such as ``P-01`` in row order; rows outside ``## Work`` are not read.
    """
    ids: list[str] = []
    in_work = False
    for line in plan_text.splitlines():
        if line.startswith("## "):
            in_work = line.strip() == "## Work"
            continue
        match = PLAN_ROW.match(line) if in_work else None
        if match:
            ids.append(match.group(1))
    return ids


def plan_findings(sprint_dir: Path, scope_ids: list[str]) -> list[str]:
    """Ids present in the plan's Work section but not in task_scope.md, or the reverse.

    Args:
        sprint_dir: Sprint directory expected to hold ``IMPLEMENTATION_PLAN.md``.
        scope_ids: Unit ids read from the Work tables of ``task_scope.md``.

    Returns:
        list[str]: One finding for a missing plan file, else one per differing id.
    """
    plan = sprint_dir / PLAN_FILE
    try:
        plan_text = plan.read_text(encoding="utf-8")
    except OSError as exc:
        return [f"cannot read {PLAN_FILE} to compare Work ids: {exc}"]
    plan_ids, scope = set(plan_work_ids(plan_text)), set(scope_ids)
    return [f"Unit {unit}: in the plan Work section but not in task_scope.md."
            for unit in sorted(plan_ids - scope)] + [
            f"Unit {unit}: in task_scope.md but not in the plan Work section."
            for unit in sorted(scope - plan_ids)]


def check(sprint_dir: Path) -> int:
    """Audit one sprint directory. Returns the process exit code."""
    path = sprint_dir / "task_scope.md"
    sprint_id = sprint_id_from_dir(sprint_dir)
    if not path.is_file():
        if sprint_id is None:
            print(f"[OK] check_task_scope: {sprint_dir} is not a sprint directory (skip)")
            return 0
        print(
            f"❌ check_task_scope: no task_scope.md under {sprint_dir}. Phase 4.3 did "
            "not run, and jurisdictional_lock and no_interference are both applied by "
            "reading that file — they are disabled while appearing enforced.",
            file=sys.stderr,
        )
        return 2
    text = path.read_text(encoding="utf-8")
    findings = collect_findings(text, sprint_id)
    if sprint_id is not None and sprint_id >= PLAN_FROM_SPRINT:
        scope_ids = [unit.id for unit in work_units(work_tables(text))]
        findings += plan_findings(sprint_dir, scope_ids)
    if not findings:
        print(f"[OK] check_task_scope: {path}")
        return 0
    print(f"❌ check_task_scope: {path}", file=sys.stderr)
    for item in findings:
        print(f"   • {item}", file=sys.stderr)
    return 2


def print_batches(sprint_dir: Path) -> int:
    """Print the remaining batches of one sprint directory; exit code 0 or 2."""
    path = sprint_dir / "task_scope.md"
    if not path.is_file():
        print(f"❌ check_task_scope: no task_scope.md under {sprint_dir}", file=sys.stderr)
        return 2
    units = work_units(work_tables(path.read_text(encoding="utf-8")))
    findings = ([] if units else [NO_WORK_ROWS]) + duplicate_findings(units) + dependency_findings(units) + [
        f"Unit {unit.id}: Status is missing or empty." for unit in units if not unit.status
    ] + status_findings(units)
    batches, stuck = ([], []) if findings else schedule(units)
    if stuck:
        findings.append("Pending units cannot be scheduled: " + ", ".join(stuck) + ".")
    if findings:
        print(f"❌ check_task_scope: {path}", file=sys.stderr)
        for item in findings:
            print(f"   • {item}", file=sys.stderr)
        return 2
    for number, ids in enumerate(batches, start=1):
        print(f"batch {number}: {' '.join(ids)}")
    if not batches:
        print("no pending units")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    parser.add_argument("--sprint-dir", type=Path, help="Canonical sprint directory")
    parser.add_argument("--current-sprint", action="store_true")
    parser.add_argument(
        "--batches", action="store_true",
        help="Print the remaining parallel batches instead of auditing",
    )
    args = parser.parse_args()
    if args.current_sprint:
        try:
            target = current_sprint_dir(project_root())
        except CurrentSprintError as exc:
            print(f"❌ check_task_scope: {exc}", file=sys.stderr)
            return 2
        if target is None:
            print("[OK] check_task_scope: no current sprint directory (skip)")
            return 0
        return print_batches(target) if args.batches else check(target)
    if args.sprint_dir is None:
        parser.error("--sprint-dir or --current-sprint is required")
    return print_batches(args.sprint_dir) if args.batches else check(args.sprint_dir)


if __name__ == "__main__":
    sys.exit(main())
