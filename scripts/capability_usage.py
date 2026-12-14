"""Count how often each agent profile and each skill is invoked or assigned.

Sprint 060 decision D16: capability usage is measured from the project's
session transcripts and from the sprints' assignment files, by a deterministic
script, not recalled. The output is the usage evidence for the capability
evaluation report (unit O-09) and for the `Candidates` tables of decision D17.

**Transcript counts (measured on the records, not inferred).**

- `agent_invocations`: `tool_use` blocks named `Agent` (or `Task`, the name older
  Claude Code versions gave the same tool) in `assistant` records, grouped by
  `input.subagent_type` with `-` written as `_`, because transcripts spell a
  profile `doc-orchestrator` and `agents/` names its file `doc_orchestrator.md`.
- `skill_invocations`: `tool_use` blocks named `Skill`, grouped by
  `input.skill`. A name such as `agents:close` is a slash command, not a
  `skills/*/` directory: it is counted but never matches the zero-usage list.

The subset counted: every `*.jsonl` directly in the transcripts directory plus
every `<uid>/subagents/*.jsonl` under it. Tool uses are keyed by block id, so a
block present in two files counts once. A line that is not a JSON object is
skipped and reported in `malformed_lines`. Only the two fields above are read
from a tool input; no message text, no other input field and no path outside
the repository is printed (`RA-09`, `RA-15`).

**Assignment counts.** For each `docs/sprints/*/agent_assignment.md` and
`skill_assignment.md`, one count per Work row, where a Work row is a table row
whose first cell is a unit id (letters, an optional hyphen, digits: `A-01`,
`W07`; the ladder rungs `P1`..`P9` are excluded). A unit id repeated inside one file counts once. In an agent file the profile is the
backticked name in the `Assignee` column (the first known profile in the row
when the file has no such header); in a skill file it is every known skill named
in the `Skill` column (cell 2 when there is no such header). Names that are not
a `agents/*.md` stem or a `skills/*/` directory are ignored. A file with no
such table (older sprints use other table shapes) adds zero rows and is listed
in `files_without_rows`; those sprints are therefore NOT in the assignment counts.

**Zero usage.** `unused_in_transcripts` and `unused_in_assignments` list the
profiles in `agents/*.md` (except `README.md`) and the skills in `skills/*/`
with zero counts in that source.

invoked_by: workflows/pipeline_workflow.md (Phase 4.1 and Phase 4.2, capability
evidence for the assignment files).

Usage:
    python3 scripts/capability_usage.py [--project DIR] [--transcripts-dir DIR]
        [--sprints-dir DIR] [--json]

Exit codes:
    0 - counted
    2 - transcripts directory missing or unreadable, bad arguments, or any
        unexpected failure (the reason is printed to stderr and logged)
"""

from __future__ import annotations

import argparse
import json
import logging
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from _root import agents_root
from prompt_count import parse_records
from session_cost import PROJECTS, project_slug

LOG = logging.getLogger("capability_usage")
AGENT_TOOLS = ("Agent", "Task")
UNIT_ID = re.compile(r"^(?!P\d$)[A-Za-z]+-?\d+$")
BACKTICKED = re.compile(r"`([^`]+)`")
HEADER_FIRST_CELLS = {"#", "unit", "id", "unit id"}


def transcript_files(directory: Path) -> list[Path]:
    """Main and subagent transcripts under a directory, sorted by path.

    Args:
        directory: the project's transcript directory.

    Returns:
        list: `*.jsonl` files of the directory and of `*/subagents/`.

    Raises:
        OSError: the directory cannot be listed.
    """
    files = sorted(directory.glob("*.jsonl"))
    files += sorted(directory.glob("*/subagents/*.jsonl"))
    return files


def _tool_uses(records: list[dict]) -> list[dict]:
    """The `tool_use` blocks of the `assistant` records.

    Args:
        records: parsed transcript records.

    Returns:
        list: dict blocks of type `tool_use`.
    """
    blocks: list[dict] = []
    for record in records:
        message = record.get("message")
        content = message.get("content") if isinstance(message, dict) else None
        if record.get("type") != "assistant" or not isinstance(content, list):
            continue
        blocks += [b for b in content if isinstance(b, dict) and b.get("type") == "tool_use"]
    return blocks


def _target(block: dict) -> tuple[str, str] | None:
    """The (kind, name) an Agent or Skill block invokes, or None.

    Args:
        block: one `tool_use` block.

    Returns:
        tuple | None: ("agent", subagent_type), ("skill", skill) or None.
    """
    tool_input = block.get("input")
    if not isinstance(tool_input, dict):
        return None
    name = block.get("name")
    if name in AGENT_TOOLS and isinstance(tool_input.get("subagent_type"), str):
        return "agent", tool_input["subagent_type"].replace("-", "_")
    if name == "Skill" and isinstance(tool_input.get("skill"), str):
        return "skill", tool_input["skill"]
    return None


def _count_file(path: Path, seen: set[str], agents: Counter[str],
                skills: Counter[str]) -> int:
    """Add one file's invocations to the counters.

    Args:
        path: a transcript file.
        seen: tool-use ids already counted; updated.
        agents: counter of `subagent_type`; updated.
        skills: counter of `skill`; updated.

    Returns:
        int: non-blank lines that are not JSON objects.

    Raises:
        OSError: the file cannot be read.
    """
    text = path.read_text(encoding="utf-8", errors="replace")
    records = parse_records(text)
    lines = sum(1 for line in text.split("\n") if line.strip(" \t\r"))
    for block in _tool_uses(records):
        use_id = str(block.get("id"))
        target = _target(block)
        if target is None or use_id in seen:
            continue
        seen.add(use_id)
        (agents if target[0] == "agent" else skills)[target[1]] += 1
    return lines - len(records)


def count_transcripts(files: list[Path]) -> dict:
    """Count Agent and Skill invocations across transcript files.

    Args:
        files: transcript paths from `transcript_files`.

    Returns:
        dict: `agent_invocations`, `skill_invocations` (name to count),
            `malformed_lines`, `transcript_files`.

    Raises:
        OSError: a file cannot be read.
    """
    agents: Counter[str] = Counter()
    skills: Counter[str] = Counter()
    seen: set[str] = set()
    malformed = sum(_count_file(path, seen, agents, skills) for path in files)
    return {"agent_invocations": dict(sorted(agents.items())),
            "skill_invocations": dict(sorted(skills.items())),
            "malformed_lines": malformed, "transcript_files": len(files)}


def _cells(line: str) -> list[str]:
    """Cells of a Markdown table row, or an empty list for any other line.

    Args:
        line: one line of an assignment file.

    Returns:
        list: stripped cell texts.
    """
    stripped = line.strip()
    if not (stripped.startswith("|") and stripped.endswith("|")):
        return []
    return [cell.strip() for cell in stripped.strip("|").split("|")]


def _names(cell: str, known: set[str]) -> list[str]:
    """Known names written in backticks inside a cell.

    Args:
        cell: one table cell.
        known: valid profile or skill names.

    Returns:
        list: names in order of appearance.
    """
    return [name for name in BACKTICKED.findall(cell) if name in known]


def _column(header: list[str], word: str, default: int | None) -> int | None:
    """Index of the first header cell containing a word, else the default.

    Args:
        header: header cells of the current table.
        word: lowercase word to look for.
        default: index to use when no cell matches.

    Returns:
        int | None: the column index or the default.
    """
    for index, cell in enumerate(header):
        if word in cell.lower():
            return index
    return default


def _row_names(cells: list[str], column: int | None, word: str, known: set[str]) -> list[str]:
    """Names one Work row assigns.

    Args:
        cells: cells of a row whose first cell is a unit id.
        column: header-derived column index, or None.
        word: `assignee` for an agent file, `skill` for a skill file.
        known: valid profile or skill names.

    Returns:
        list: the first profile of an agent row, every distinct skill of a skill row.
    """
    index = column if column is not None else (1 if word == "skill" else None)
    in_range = index is not None and index < len(cells)
    scope = cells[index] if in_range else " ".join(cells[1:])
    names = _names(scope, known)
    return names[:1] if word == "assignee" else list(dict.fromkeys(names))


def parse_assignment(text: str, known: set[str], word: str) -> list[str]:
    """Names assigned by the Work rows of one assignment file.

    Args:
        text: file contents.
        known: valid profile or skill names.
        word: `assignee` for an agent file, `skill` for a skill file.

    Returns:
        list: one entry per assigned name per distinct unit id.
    """
    column: int | None = None
    seen: set[str] = set()
    found: list[str] = []
    for cells in filter(None, (_cells(line) for line in text.split("\n"))):
        if cells[0].lower() in HEADER_FIRST_CELLS:
            column = _column(cells, word, None)
            continue
        if not UNIT_ID.match(cells[0]) or cells[0] in seen:
            continue
        seen.add(cells[0])
        found += _row_names(cells, column, word, known)
    return found


def _count_kind(sprints: Path, filename: str, known: set[str], word: str) -> tuple[dict, list[str]]:
    """Count assigned names over every sprint's file of one kind.

    Args:
        sprints: the `docs/sprints` directory.
        filename: `agent_assignment.md` or `skill_assignment.md`.
        known: valid profile or skill names.
        word: `assignee` or `skill`.

    Returns:
        tuple: (name to count, files that yielded no row).

    Raises:
        OSError: a file cannot be read.
    """
    counter: Counter[str] = Counter()
    empty: list[str] = []
    for path in sorted(sprints.glob(f"*/{filename}")):
        names = parse_assignment(path.read_text(encoding="utf-8", errors="replace"), known, word)
        counter.update(names)
        if not names:
            empty.append(f"{path.parent.name}/{filename}")
    return dict(sorted(counter.items())), empty


def count_assignments(sprints: Path, profiles: set[str], skills: set[str]) -> dict:
    """Count assigned Work rows per profile and per skill over all sprints.

    Args:
        sprints: the `docs/sprints` directory.
        profiles: known profile names.
        skills: known skill names.

    Returns:
        dict: `agent_assignments`, `skill_assignments`, `files_without_rows`.

    Raises:
        OSError: a file cannot be read.
    """
    agent_count, agent_empty = _count_kind(sprints, "agent_assignment.md", profiles, "assignee")
    skill_count, skill_empty = _count_kind(sprints, "skill_assignment.md", skills, "skill")
    return {"agent_assignments": agent_count, "skill_assignments": skill_count,
            "files_without_rows": agent_empty + skill_empty}


def known_capabilities(root: Path) -> tuple[set[str], set[str]]:
    """Profile names and skill names present in a framework root.

    Args:
        root: framework root holding `agents/` and `skills/`.

    Returns:
        tuple: (profile stems of `agents/*.md` except README, `skills/*/` names).
    """
    profiles = {p.stem for p in (root / "agents").glob("*.md") if p.name != "README.md"}
    skills = {p.name for p in (root / "skills").iterdir() if p.is_dir()}
    return profiles, skills


def build_report(transcripts: Path, sprints: Path, root: Path) -> dict:
    """Combine transcript counts, assignment counts and zero-usage lists.

    Args:
        transcripts: transcript directory.
        sprints: `docs/sprints` directory.
        root: framework root for the capability inventory.

    Returns:
        dict: every key named in the module docstring.

    Raises:
        OSError: a directory cannot be listed or a file read.
    """
    profiles, skills = known_capabilities(root)
    report = count_transcripts(transcript_files(transcripts))
    report.update(count_assignments(sprints, profiles, skills))
    used_t = set(report["agent_invocations"]) | set(report["skill_invocations"])
    used_a = set(report["agent_assignments"]) | set(report["skill_assignments"])
    report["unused_in_transcripts"] = {
        "agents": sorted(profiles - used_t), "skills": sorted(skills - used_t)}
    report["unused_in_assignments"] = {
        "agents": sorted(profiles - used_a), "skills": sorted(skills - used_a)}
    return report


def render(report: dict) -> None:
    """Print the report as plain tables of counts and names.

    Args:
        report: a `build_report` return value.
    """
    print(f"transcript_files: {report['transcript_files']}")
    print(f"malformed_lines: {report['malformed_lines']}")
    for key in ("agent_invocations", "skill_invocations",
                "agent_assignments", "skill_assignments"):
        print(f"\n{key}:")
        for name, count in report[key].items():
            print(f"  {count:>5}  {name}")
    for key in ("unused_in_transcripts", "unused_in_assignments"):
        print(f"\n{key}:")
        for kind, names in report[key].items():
            print(f"  {kind} ({len(names)}): {', '.join(names) or '-'}")
    print(f"\nfiles_without_rows: {', '.join(report['files_without_rows']) or '-'}")


def main(argv: list[str] | None = None) -> int:
    """Report capability usage; see the module docstring for exit codes.

    Args:
        argv: arguments; defaults to `sys.argv[1:]`.

    Returns:
        int: 0 counted, 2 unreadable transcripts directory, bad arguments or failure.
    """
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--project", type=Path, default=Path.cwd())
    parser.add_argument("--transcripts-dir", type=Path)
    parser.add_argument("--sprints-dir", type=Path)
    parser.add_argument("--json", action="store_true", help="machine-readable output")
    args = parser.parse_args(argv)
    transcripts = args.transcripts_dir or PROJECTS / project_slug(args.project)
    sprints = args.sprints_dir or args.project / "docs" / "sprints"
    try:
        if not transcripts.is_dir() or not sprints.is_dir():
            print("Transcripts directory or sprints directory not found.", file=sys.stderr)
            return 2
        report = build_report(transcripts, sprints, agents_root())
    except Exception as error:  # noqa: BLE001 - total fault boundary: any failure is exit 2, logged
        LOG.error("cannot measure capability usage: %s", error)
        print(f"Cannot measure capability usage: {error}", file=sys.stderr)
        return 2
    print(json.dumps(report, indent=2)) if args.json else render(report)
    return 0


if __name__ == "__main__":
    sys.exit(main())
