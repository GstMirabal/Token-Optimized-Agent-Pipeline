# Agent Assignment — Sprint 061 (core-pipeline)

Source: `docs/sprints/061-core-pipeline/IMPLEMENTATION_PLAN.md` (`## Work`).
Phase 4.1 of `workflows/pipeline_workflow.md`. This file is the staffing
authority: it may overwrite the plan's `Assignee (proposed)` column. A Work row
is not closed until it appears here.

Mode: **claude_code**, `delegation_mode: native` — the
`Assignee` column names which profile's ruleset governs each write.

## Scope of this artifact (Phase 4.1 only)

| Owns | Does **not** own |
| :--- | :--- |
| Which ruleset governs each unit | Cursor model / effort (`task_scope.md`) |
| Agent-forge destination on units that create agents | `tier_escalation` proposals |

`Destination` is **required** on every unit that **creates** an agent profile.
Values: `host:.claude/agents/` (default), `profile:<path>`, `nucleus:PR`.
Units that do not create a profile use `N/A`. No Sprint 061 unit creates an agent
profile, so every row below carries `N/A`.

Mode column: `sequential` for every unit. Units that share a Target file
(`agents.md`: G-09 and R-01; `workflows/repository_hardening_workflow.md`: G-07 and
R-07; `workflows/deployment_workflow.md`: G-12 and R-05) MUST NOT run in the same
parallel batch (`agents.md §2 jurisdictional_lock`).

---

## Staffing

### Precondition

| # | Target | Operation | Mode | Assignee | Destination | Ruleset file |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| P-01 | `config/model_tiers.json` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| P-02 | `docs/sprints/061-core-pipeline/GITHUB_ACCESS_MEASUREMENT.md` | create | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |

### Wave 1 — GitHub access

| # | Target | Operation | Mode | Assignee | Destination | Ruleset file |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| G-01 | `docs/sprints/061-core-pipeline/GITHUB_ACCESS_MEASUREMENT.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| G-02 | `docs/architecture/GITHUB_ACCESS_BLUEPRINT.md` | create | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| G-03 | `config/github_mcp.json` | create | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| G-04 | `scripts/install_github_mcp.py` | create | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| G-05 | `claude/settings.hooks.json` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| G-06 | `scripts/check_github_posture.py` | create | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| G-07 | `workflows/repository_hardening_workflow.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| G-08 | `docs/decisions/ADR-0038-github-access.md` | create | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| G-09 | `agents.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| G-10 | `rules/project_topology.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| G-11 | `agents/devops_agent.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| G-12 | `workflows/deployment_workflow.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| G-13 | `docs/guides/GITHUB_ACCESS_GUIDE.md` | create | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| G-14 | `scripts/github_broker.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| G-15 | `docs/decisions/ADR-0038-github-access.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| G-16 | `docs/guides/GITHUB_BROKER_SETUP_GUIDE.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |

G-14 is active: measurement M2 failed (G-01 `0e7842f`, plan D3); it protects the nucleus broker `push_branch` (re-plan 4). G-15 entered with re-plan 4 (`759665d`) and shares `ADR-0038` with G-08, which ran first. G-16 entered with re-plan 5 (`e0daef3`, after G-14 `373c52a`); it touches the broker guide, which no earlier unit claims.

### Wave 2 — green CI and deployment without breaks

| # | Target | Operation | Mode | Assignee | Destination | Ruleset file |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| C-01 | `requirements-skillopt.txt` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| C-02 | `config/advisory_exceptions.json` | create | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| C-03 | `scripts/check_dependency_advisories.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| C-04 | `docs/hotfixes/H-010-broker.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| R-01 | `agents.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| R-02 | `scripts/check_changelog_tags.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| R-03 | `scripts/check_role_artifact.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| R-04 | `tests/test_branch_sovereignty.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| R-05 | `workflows/deployment_workflow.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| R-06 | `workflows/close_workflow.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| R-07 | `workflows/repository_hardening_workflow.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| C-05 | `docs/roadmaps/core/pipeline/021-030-program-queue.md` | modify | sequential | `orchestrator` | N/A | `agents/orchestrator.md` |

Unit count: 30 rows (P-01, P-02, G-01..G-16, C-01..C-05, R-01..R-07), matching the plan's
`Work units` cost row (`grep -c "^| [PGCR]-[0-9]"` over the plan: 30). Count by assignee,
measured with `grep -c` over the plan Work rows: `implementer_agent` 12,
`doc_orchestrator` 17, `orchestrator` 1 (G-15 added by re-plan 4, G-16 by re-plan 5). P-02 entered the plan in Phase 4.3 round 1
(RV-61-02; the plan's P-02 row records the human decision as "humano 2026-12-15") and G-01 changed from create to modify with it.

## Candidates

Forge trigger of `docs/decisions/ADR-0028-forge-trigger.md`. Measurement notes:
`agent_orchestrator` has no `Bash` and could not run `python3 scripts/capability_usage.py`;
the lead agent ran it in session #138 with `--sprints-dir docs/sprints` and
`--transcripts-dir` set to the nucleus project's Claude Code transcript directory
(675 transcript files, 0 malformed lines) and transcribed its counts into the
`Evidence` cells. Criterion (a) was measured over the current plan only, by a `Grep` count of the
plan Work rows per assignee in `docs/sprints/061-core-pipeline/IMPLEMENTATION_PLAN.md`;
the "2 of the previous 5 sprints" half of criterion (a) was not measured. Criterion
(b) was measured by a `Grep` of `rules/[a-z_]+\.md` over the profile file: it found
`rules/code_craft.md` and `rules/qa_and_testing.md` in `agents/implementer_agent.md`
(lines 20 and 22), `rules/graphify.md` and `rules/documentation_standard.md` in
`agents/doc_orchestrator.md` (line 19). No A/B of `fresh` tokens was run for any
candidate, so no candidate can be `forge`.

| Candidate | Units | Criterion (a/b) | Evidence | Decision | Reason |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Python check-script and test author | G-04, G-06, G-14, C-03, R-02, R-03, R-04 | a | `Grep` of `\| implementer_agent \|` over the plan Work rows: 12 units, 7 of them create or modify a `scripts/*.py` file or a `tests/` file with the same operation on the same class of subject; `capability_usage.py`: `implementer_agent` 146 invocations, 523 assignments | reuse | `agents/implementer_agent.md` already cites `rules/code_craft.md` and `rules/qa_and_testing.md` for this subject (ADR-0009); no A/B of `fresh` tokens measured, so the 30 % threshold is not met |
| Workflow, rule and document editor | P-02, G-01, G-02, G-07, G-08, G-09, G-10, G-11, G-12, G-13, G-15, G-16, C-04, R-01, R-05, R-06, R-07 | a | `grep -c` of `\| doc_orchestrator \|` over the plan Work rows: 17 units editing Markdown under `docs/`, `workflows/`, `rules/`, `agents/` and `agents.md`; `capability_usage.py`: `doc_orchestrator` 182 invocations, 365 assignments | reuse | `agents/doc_orchestrator.md` cites `rules/documentation_standard.md` for this subject; no A/B of `fresh` tokens measured, so the 30 % threshold is not met |
| Sandbox settings editor | G-05 | b | `Grep` of `rules/[a-z_]+\.md` over `agents/implementer_agent.md`: only `rules/code_craft.md` and `rules/qa_and_testing.md`; the subject `claude/settings.hooks.json` (sandbox `denyWrite`, `permissions.deny`) is governed by `rules/project_topology.md §5` (`agents.md` row `RA-09`), which `implementer_agent` does not cite; criterion (a) count is 1 unit | reuse | One unit does not justify a profile; the uncited rule is handled by the unit's `task_scope.md` row and the QA gate; no A/B of `fresh` tokens measured |
| Model-tier configuration editor | P-01 | b | `Grep` of `rules/[a-z_]+\.md` over `agents/implementer_agent.md`: `rules/token_economy.md` is absent, and `agents.md §0 Rule Contexts` loads it when "changing model tiers"; criterion (a) count is 1 unit | reuse | One unit; plan D10 already routes it (`token_economy_agent` proposes, human confirms, `implementer_agent` edits); no A/B of `fresh` tokens measured |

## Disagreements with the plan

None. Every `Assignee (proposed)` of the plan stands: P-01, G-03, G-04, G-05, G-06,
G-14, C-01, C-02, C-03, R-02, R-03, R-04 to `implementer_agent`; P-02, G-01, G-02, G-07 to
G-13, G-15, G-16, C-04, R-01, R-05, R-06, R-07 to `doc_orchestrator`; C-05 to `orchestrator`.
G-05 (`claude/settings.hooks.json`) stays with `implementer_agent` because the file is
not under framework-root `scripts/`, `hooks/` or `tests/`, so `ADR-0009` does not
require it, and `devops_agent` is not assigned any write in this sprint.
