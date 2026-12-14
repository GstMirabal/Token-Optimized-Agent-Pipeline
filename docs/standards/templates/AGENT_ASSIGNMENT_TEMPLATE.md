# Agent Assignment — Sprint {{SPRINT_ID}} ({{SPRINT_SLUG}})

Source: `docs/sprints/{{SPRINT_ID}}-{{STACK}}-{{LAYER}}/IMPLEMENTATION_PLAN.md` (`## Work`).
Phase 4.1 of `workflows/pipeline_workflow.md`. This file is the staffing
authority: it may overwrite the plan's `Assignee (proposed)` column. A Work row
is not closed until it appears here.

Mode: **{{SESSION_TOOL}}**, `delegation_mode: {{DELEGATION_MODE}}` — the
`Assignee` column names which profile's ruleset governs each write.

## Scope of this artifact (Phase 4.1 only)

| Owns | Does **not** own |
| :--- | :--- |
| Which ruleset governs each unit | Cursor model / effort (`task_scope.md`) |
| Agent-forge destination on units that create agents | `tier_escalation` proposals |

`Destination` is **required** on every unit that **creates** an agent profile.
Values: `host:.claude/agents/` (default), `profile:<path>`, `nucleus:PR`.
Units that do not create a profile use `N/A`.

---

## Staffing

One table per wave. Shape is mandatory:

`# | Target | Operation | Mode | Assignee | Destination | Ruleset file`

Target is the plan row's File and Operation holds only its verb
(`create`, `modify`, `delete`): `scripts/check_forge_ladder.py` reads both. The
plan's Operation text is not copied here; the unit id cites it.

| # | Target | Operation | Mode | Assignee | Destination | Ruleset file |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| {{ID}} | `{{PATH}}` | create/modify/delete | sequential / ruleset | `{{ROLE}}` | {{DESTINATION}} | `agents/{{ROLE}}.md` |

## Candidates

Forge trigger of `docs/decisions/ADR-0028-forge-trigger.md`. One row per
candidate agent profile. Criterion (a): the same operation on the same class of
subject appears in >= 3 plan units, or in >= 2 of the previous 5 sprints.
Criterion (b): the unit's subject is governed by a `rules/` file that the
assigned profile in `agents/` does not cite. `Criterion (a/b)` lists the
criteria met (`a`, `b` or `a, b`). `Evidence` names the command that measured
each criterion (a Grep count over the plan Work rows or over the previous
assignment files, or `python3 scripts/capability_usage.py`). `Decision` is
`forge` or `reuse`; `forge` requires an A/B of >= 30 % fewer `fresh` tokens over
the candidate's units, recorded in `Reason`. From Sprint 060 onward
`scripts/check_forge_ladder.py` exits `2` when this table is missing or a row
has an empty `Evidence` or `Decision` cell. When no unit meets either
criterion, keep the table with its header and write one row whose `Candidate`
cell is `None` with the measuring command in `Evidence` and `reuse` in
`Decision`.

| Candidate | Units | Criterion (a/b) | Evidence | Decision | Reason |
| :--- | :--- | :--- | :--- | :--- | :--- |
| {{CANDIDATE}} | {{UNIT_IDS}} | a / b / a, b | {{EVIDENCE_COMMAND_AND_COUNT}} | forge / reuse | {{REASON}} |

## Disagreements with the plan

Record every overwrite of `Assignee (proposed)` here, with the reason. Write
`None` when the plan proposal stands.

{{DISAGREEMENTS}}
