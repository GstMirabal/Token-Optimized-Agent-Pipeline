"""Tests for scripts/check_forge_ladder.py host forge ladder (Sprint 036 M2).

Fixture layout mirrors tests/test_installer.sh: a host tree with
``.agents/.git`` as a ``gitdir:`` pointer plus ``.claude/agents/`` and
``.claude/skills/``. ``_mode.is_nucleus`` and ``agents_root`` are patched so
the real checkout mode never affects outcomes.
"""

from __future__ import annotations

import importlib
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
SCRIPTS = REPO / "scripts"

AGENT_NAME = "forged_agent.md"
SKILL_NAME = "demo-skill"

AGENT_ASSIGNMENT = f"""\
# Agent Assignment — fixture

| # | Target | Operation | Mode | Assignee | Destination | Ruleset file |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| F1 | `agents/{AGENT_NAME}` | create | sequential | `agent_orchestrator` | `host:.claude/agents/` | `agents/agent_orchestrator.md` |
"""

SKILL_ASSIGNMENT = f"""\
# Skill Assignment — fixture

P3 miss recorded for ``{SKILL_NAME}``.

{{"source": "skills.sh", "hit": false}}

Forged to `.claude/skills/{SKILL_NAME}/SKILL.md`.
"""


def _host_layout(tmp_path: Path) -> tuple[Path, Path]:
    """Return ``(host_root, agents_root)`` matching test_installer.sh layout."""
    host = tmp_path / "host"
    agents = host / ".agents"
    agents.mkdir(parents=True)
    (agents / ".git").write_text("gitdir: ../.git/modules/.agents\n")
    (host / ".claude" / "agents").mkdir(parents=True)
    (host / ".claude" / "skills").mkdir(parents=True)
    (agents / "agents").mkdir(parents=True)
    (agents / "skills").mkdir(parents=True)
    return host, agents


@pytest.fixture()
def forge_mod(monkeypatch: pytest.MonkeyPatch, tmp_path: Path):
    host, agents = _host_layout(tmp_path)
    monkeypatch.syspath_prepend(str(SCRIPTS))
    sys.modules.pop("check_forge_ladder", None)
    mod = importlib.import_module("check_forge_ladder")
    monkeypatch.setattr(mod, "is_nucleus", lambda: False)
    monkeypatch.setattr(mod, "agents_root", lambda: agents)
    sprint = tmp_path / "036-core-pipeline"
    sprint.mkdir()
    return mod, host, agents, sprint


def _write_assignments(sprint: Path, *, agent: bool, skill: bool) -> None:
    if agent:
        (sprint / "agent_assignment.md").write_text(AGENT_ASSIGNMENT, encoding="utf-8")
    if skill:
        (sprint / "skill_assignment.md").write_text(SKILL_ASSIGNMENT, encoding="utf-8")


def test_host_agent_missing_forge_file_exits_2(
    forge_mod: tuple, capsys: pytest.CaptureFixture[str]
) -> None:
    mod, _host, _agents, sprint = forge_mod
    _write_assignments(sprint, agent=True, skill=False)

    assert mod.check(sprint) == 2
    err = capsys.readouterr().err
    assert "missing host forge file" in err


def test_host_agent_forged_under_claude_agents_exits_0(
    forge_mod: tuple, capsys: pytest.CaptureFixture[str]
) -> None:
    mod, host, _agents, sprint = forge_mod
    _write_assignments(sprint, agent=True, skill=False)
    (host / ".claude" / "agents" / AGENT_NAME).write_text("# forged\n", encoding="utf-8")

    assert mod.check(sprint) == 0
    assert "OK" in capsys.readouterr().out


def test_host_agent_forged_under_agents_submodule_exits_2(
    forge_mod: tuple, capsys: pytest.CaptureFixture[str]
) -> None:
    mod, _host, agents, sprint = forge_mod
    _write_assignments(sprint, agent=True, skill=False)
    (agents / "agents" / AGENT_NAME).write_text("# contamination\n", encoding="utf-8")

    assert mod.check(sprint) == 2
    err = capsys.readouterr().err
    assert "contamination" in err


def test_host_skill_missing_forge_file_exits_2(
    forge_mod: tuple, capsys: pytest.CaptureFixture[str]
) -> None:
    mod, _host, _agents, sprint = forge_mod
    _write_assignments(sprint, agent=False, skill=True)

    assert mod.check(sprint) == 2
    err = capsys.readouterr().err
    assert "missing host skill file" in err
    assert SKILL_NAME in err


def test_host_skill_forged_under_claude_skills_exits_0(
    forge_mod: tuple, capsys: pytest.CaptureFixture[str]
) -> None:
    mod, host, _agents, sprint = forge_mod
    _write_assignments(sprint, agent=False, skill=True)
    skill_dir = host / ".claude" / "skills" / SKILL_NAME
    skill_dir.mkdir(parents=True)
    (skill_dir / "SKILL.md").write_text("---\nname: demo-skill\n---\n", encoding="utf-8")

    assert mod.check(sprint) == 0
    assert "OK" in capsys.readouterr().out


def test_host_skill_forged_under_agents_skills_exits_2(
    forge_mod: tuple, capsys: pytest.CaptureFixture[str]
) -> None:
    mod, _host, agents, sprint = forge_mod
    _write_assignments(sprint, agent=False, skill=True)
    skill_dir = agents / "skills" / SKILL_NAME
    skill_dir.mkdir(parents=True)
    (skill_dir / "SKILL.md").write_text("---\nname: demo-skill\n---\n", encoding="utf-8")

    assert mod.check(sprint) == 2
    err = capsys.readouterr().err
    assert "contamination" in err
    assert SKILL_NAME in err


def test_escaped_pipe_in_a_cell_does_not_shift_the_destination_column(forge_mod) -> None:
    """An escaped pipe in the Operation cell keeps Destination in its column."""
    mod = forge_mod[0]
    text = AGENT_ASSIGNMENT.replace("| create |", r"| create \| edit |")
    header, rows = mod._tables(text)[0]
    assert mod._col(header, rows[0], "Operation") == "create | edit"
    assert mod._col(header, rows[0], "Destination") == "host:.claude/agents/"


CANDIDATES_HEADER = (
    "| Candidate | Units | Criterion (a/b) | Evidence | Decision | Reason |\n"
    "| :--- | :--- | :--- | :--- | :--- | :--- |\n"
)


def _candidates_doc(row: str | None) -> str:
    """Build an assignment document; `row` None omits the Candidates section."""
    doc = "# Assignment fixture\n\nProse without forge claims.\n"
    if row is None:
        return doc
    return doc + "\n## Candidates\n\n" + CANDIDATES_HEADER + row + "\n\n## Next\n"


def _numbered_sprint(tmp_path: Path, name: str, row: str | None) -> Path:
    sprint = tmp_path / name
    sprint.mkdir()
    (sprint / "agent_assignment.md").write_text(_candidates_doc(row), encoding="utf-8")
    return sprint


GOOD_ROW = "| Cand A | U-01 | a | 3 rows | reuse | gap is text |"


def test_missing_candidates_table_fails(forge_mod, tmp_path: Path) -> None:
    mod = forge_mod[0]
    sprint = _numbered_sprint(tmp_path, "060-core-pipeline", None)
    assert mod.check(sprint) == 2


def test_complete_candidates_table_passes(forge_mod, tmp_path: Path) -> None:
    mod = forge_mod[0]
    sprint = _numbered_sprint(tmp_path, "060-core-pipeline", GOOD_ROW)
    assert mod.check(sprint) == 0


def test_empty_evidence_fails(forge_mod, tmp_path: Path) -> None:
    mod = forge_mod[0]
    sprint = _numbered_sprint(
        tmp_path, "061-core-pipeline", "| Cand A | U-01 | a |  | reuse | gap |"
    )
    assert mod.check(sprint) == 2


def test_empty_decision_fails(forge_mod, tmp_path: Path) -> None:
    mod = forge_mod[0]
    sprint = _numbered_sprint(
        tmp_path, "061-core-pipeline", "| Cand A | U-01 | a | 3 rows |  | gap |"
    )
    assert mod.check(sprint) == 2


def test_sprint_below_60_without_table_is_unaffected(forge_mod, tmp_path: Path) -> None:
    mod = forge_mod[0]
    sprint = _numbered_sprint(tmp_path, "059-core-pipeline", None)
    assert mod.check(sprint) == 0


def test_interim_decision_value_passes(forge_mod, tmp_path: Path) -> None:
    mod = forge_mod[0]
    row = "| Cand A | U-01 | a, b | 6 rows | `forge-pending-O-09` | gap |"
    sprint = _numbered_sprint(tmp_path, "060-core-pipeline", row)
    assert mod.check(sprint) == 0


def test_skill_assignment_without_table_fails_for_sprint_60(
    forge_mod, tmp_path: Path
) -> None:
    mod = forge_mod[0]
    sprint = tmp_path / "060-core-pipeline"
    sprint.mkdir()
    (sprint / "skill_assignment.md").write_text(_candidates_doc(None), encoding="utf-8")
    assert mod.check(sprint) == 2


RUNG1_TRAIL = '{"source": "manifest_skills.json", "query": "demo", "hit": false}'
SKILLS_SH_TRAIL = '{"source": "skills.sh", "query": "demo", "hit": false}'
CREATED = f"Forged to `.claude/skills/{SKILL_NAME}/SKILL.md`."


def _creation_sprint(forge_mod: tuple, tmp_path: Path, name: str, *lines: str) -> Path:
    """Sprint directory `name` with an existing host skill and the given trail."""
    host = forge_mod[1]
    skill_dir = host / ".claude" / "skills" / SKILL_NAME
    skill_dir.mkdir(parents=True, exist_ok=True)
    (skill_dir / "SKILL.md").write_text("---\nname: demo-skill\n---\n", encoding="utf-8")
    sprint = tmp_path / name
    sprint.mkdir(exist_ok=True)
    doc = "\n\n".join(["# Skill Assignment", *lines, CREATED])
    if name.startswith(("060-", "061-", "062-", "063-")):
        doc += "\n\n## Candidates\n\n" + CANDIDATES_HEADER + GOOD_ROW + "\n"
    (sprint / "skill_assignment.md").write_text(doc, encoding="utf-8")
    return sprint


@pytest.mark.parametrize(
    "trail",
    [RUNG1_TRAIL, RUNG1_TRAIL.replace("manifest_", "skills/manifest_")],
    ids=["file_name", "path"],
)
def test_sprint_62_creation_with_rung_1_miss_passes(
    forge_mod: tuple, tmp_path: Path, trail: str
) -> None:
    sprint = _creation_sprint(
        forge_mod, tmp_path, "062-core-pipeline", trail, "P2 forged."
    )

    assert forge_mod[0].check(sprint) == 0


@pytest.mark.parametrize(
    "trail",
    [
        SKILLS_SH_TRAIL,
        "Nothing searched.",
        RUNG1_TRAIL.replace("false", "true"),
        "| U-01 | none | N/A | P1 miss; no forge |",
    ],
    ids=["skills_sh_only", "none", "json_hit", "prose_only"],
)
def test_sprint_62_creation_without_rung_1_miss_exits_2(
    forge_mod: tuple, tmp_path: Path, capsys: pytest.CaptureFixture[str], trail: str
) -> None:
    sprint = _creation_sprint(
        forge_mod, tmp_path, "062-core-pipeline", trail, "P2 forged."
    )

    assert forge_mod[0].check(sprint) == 2
    assert "rung 1" in capsys.readouterr().err


@pytest.mark.parametrize(
    ("name", "trail", "expected"),
    [
        ("061-core-pipeline", SKILLS_SH_TRAIL, 0),
        ("061-core-pipeline", RUNG1_TRAIL, 2),
        ("062-core-pipeline", RUNG1_TRAIL, 0),
        ("062-core-pipeline", SKILLS_SH_TRAIL, 2),
        ("063-core-pipeline", SKILLS_SH_TRAIL, 2),
    ],
)
def test_criterion_boundary_is_between_61_and_62(
    forge_mod: tuple, tmp_path: Path, name: str, trail: str, expected: int
) -> None:
    sprint = _creation_sprint(forge_mod, tmp_path, name, trail)

    assert forge_mod[0].check(sprint) == expected


def test_creation_in_unnumbered_sprint_directory_exits_2(
    forge_mod: tuple, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    sprint = _creation_sprint(
        forge_mod, tmp_path, "sprint", SKILLS_SH_TRAIL, RUNG1_TRAIL
    )

    assert forge_mod[0].check(sprint) == 2
    assert "sprint number" in capsys.readouterr().err


def test_sprint_62_routine_rung_1_misses_are_not_a_creation(
    forge_mod: tuple, tmp_path: Path
) -> None:
    sprint = tmp_path / "062-core-pipeline"
    sprint.mkdir()
    doc = "| U-01 | none | N/A | P1 miss; P3 withdrawn; nothing built |\n"
    doc += "\n## Candidates\n\n" + CANDIDATES_HEADER + GOOD_ROW + "\n"
    (sprint / "skill_assignment.md").write_text(doc, encoding="utf-8")

    assert forge_mod[0].check(sprint) == 0


def test_sprint_62_rung_2_creation_without_skill_path_exits_2(
    forge_mod: tuple, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    sprint = tmp_path / "062-core-pipeline"
    sprint.mkdir()
    doc = "| P2 | Three-File Standard | forged | new |\n\n" + RUNG1_TRAIL
    doc += "\n\n## Candidates\n\n" + CANDIDATES_HEADER + GOOD_ROW + "\n"
    (sprint / "skill_assignment.md").write_text(doc, encoding="utf-8")

    assert forge_mod[0].check(sprint) == 2
    assert "rung 1 miss recorded but no skill name" in capsys.readouterr().err
