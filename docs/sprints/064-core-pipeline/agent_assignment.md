# Agent Assignment — Sprint 064 (host-findings-and-return-circuit)

Source: `docs/sprints/064-core-pipeline/IMPLEMENTATION_PLAN.md` (`## Work`).
Phase 4.1 of `workflows/pipeline_workflow.md`. This file is the staffing
authority: it may overwrite the plan's `Assignee (proposed)` column. A Work row
is not closed until it appears here.

Mode: **claude-code**, `delegation_mode: native` — the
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

In the `Mode` column, `sequential` marks a unit that appears in `## Execution order`; `ruleset` marks a unit with no order constraint recorded there. Waves run in series (plan `Work`).

### Wave 1 — return circuit

| # | Target | Operation | Mode | Assignee | Destination | Ruleset file |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| R-01 | `docs/audits/UPSTREAM_FINDINGS_FROM_HOSTS.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| R-02 | `CHANGELOG.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| R-03 | `scripts/check_changelog_tags.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| R-04 | `scripts/upstream_intake.py` | modify | ruleset | `implementer_agent` | N/A | `agents/implementer_agent.md` |

### Wave 2 — configuration the host receives

| # | Target | Operation | Mode | Assignee | Destination | Ruleset file |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| C-01 | `scripts/merge_json.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| C-02 | `claude/mcp.json` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| C-03 | `scripts/install.py` | modify | ruleset | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| C-04 | `rules/graphify.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| C-05 | `rules/project_topology.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |

### Wave 3 — gate controls

| # | Target | Operation | Mode | Assignee | Destination | Ruleset file |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| G-01 | `scripts/_repro_grammar.py` | modify | ruleset | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| G-02 | `scripts/check_fix_reproduces.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| G-03 | `scripts/check_fix_reproduces.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| G-04 | `scripts/check_fix_reproduces.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| G-05 | `scripts/check_gate_log.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| G-06 | `scripts/check_gate_log.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| G-07 | `scripts/check_readme_counts.py` | modify | ruleset | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| G-08 | `rules/qa_and_testing.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| G-09 | `scripts/check_sprint_refs.py` | modify | ruleset | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| G-10 | `rules/code_craft.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| G-11 | `scripts/check_role_artifact.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |

### Wave 4 — procedures, chat title and queue

| # | Target | Operation | Mode | Assignee | Destination | Ruleset file |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| W-01 | `workflows/pipeline_workflow.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| W-02 | `workflows/reconciliation_workflow.md` | modify | ruleset | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| W-07 | `workflows/pipeline_workflow.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| W-08 | `workflows/start_workflow.md` | modify | ruleset | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| W-03 | `docs/guides/GITHUB_ACCESS_GUIDE.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| W-04 | `docs/roadmaps/core/pipeline/021-030-program-queue.md` | modify | ruleset | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| T-01 | `scripts/session_state.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| T-02 | `scripts/session_start.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| T-03 | `commands/start.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| T-04 | `workflows/pipeline_workflow.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| T-05 | `scripts/cursor_adapter.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| W-06 | `CHANGELOG.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| W-05 | `docs/audits/UPSTREAM_FINDINGS_FROM_HOSTS.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |

## Execution order

One unit is one commit. Text units with the same assignee may share one dispatch and keep one commit per unit. Units that change the same file run in series.

| Shared file | Series |
| :--- | :--- |
| `tests/test_merge_json.py` | C-01, C-02 |
| `scripts/check_fix_reproduces.py` and `tests/test_check_fix_reproduces.py` | G-02, G-03, G-04 |
| `scripts/check_gate_log.py` and `tests/test_check_gate_log.py` | G-05, G-06 |
| `docs/audits/UPSTREAM_FINDINGS_FROM_HOSTS.md` | R-01, W-05 |
| `CHANGELOG.md` | R-02, W-06 |
| `workflows/pipeline_workflow.md` | W-01, W-07, T-04 |

| Order dependency | Source |
| :--- | :--- |
| R-01 and R-02 before R-03 | Plan D3: the R-03 control requires a readable citation for each `Fixed in` row |
| C-02 before C-04 and C-05 | Plan C-04: the text states that the template server was removed |
| W-06 before W-05 | Plan D3: a `Fixed in` row needs its citation first |
| G-06 before G-11 | Plan D10: G-11 imports the function that G-06 adds |
| G-01, G-03 and G-04 before G-10 | Plan G-10: the rule describes D7, D8 and G-03 |
| T-01 before T-02 to T-05 | Plan D16: they use the title function or the format of T-01 |
| G-04, G-05 and G-06 before G-08 | Plan G-08: the rule describes D8, D9 and D10 |
| The human measurement of D13 before W-03 | Plan D13: without the measurement W-03 does not run |

`CHANGELOG.md` is changed by R-02 and W-06.

G-05 also changes `README.md` (plan G-05, the count). `README.md` is not in the `write_scope` row of `agents/implementer_agent.md`: `doc_orchestrator` writes that count, and it is staged in the G-05 commit.

## Candidates

Forge trigger of `docs/decisions/ADR-0028-forge-trigger.md`. Unit counts are counted from the plan Work tables: 33 units, 17 assigned to `implementer_agent` and 16 to `doc_orchestrator`, both existing profiles in `agents/`.

| Candidate | Units | Criterion (a/b) | Evidence | Decision | Reason |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Gate and intake script specialist | R-03, R-04, G-01 to G-07, G-09, G-11, T-01, T-02, T-05 | a, b | Plan Work tables: 14 units that modify a Python file under `scripts/`; `config/rule_triggers.json` applies `rules/project_topology.md` to `scripts/**`, and `agents/implementer_agent.md` does not cite it; `capability_usage.py`: implementer_agent 629 assignments, 190 invocations | reuse | No A/B was run; `forge` requires >= 30 % fewer `fresh` tokens |
| Host-configuration merge specialist | C-01, C-02, C-03 | a, b | Plan Work tables: 3 units on `scripts/merge_json.py`, `claude/mcp.json` and `scripts/install.py`; `rules/project_topology.md` names the three and the assignee does not cite it; `capability_usage.py`: implementer_agent 629 assignments, 190 invocations | reuse | No A/B was run; `forge` requires >= 30 % fewer `fresh` tokens |
| Ledger and record documentation specialist | R-01, R-02, W-04, W-05, W-06 | a | Plan Work tables: 5 units on the findings register, `CHANGELOG.md` and the program queue; `capability_usage.py`: doc_orchestrator 427 assignments, 155 invocations | reuse | No A/B was run; `forge` requires >= 30 % fewer `fresh` tokens |
| Rule, workflow and guide documentation specialist | C-04, C-05, G-08, G-10, W-01, W-02, W-03, W-07, W-08, T-03, T-04 | a, b | Plan Work tables: 11 units on `rules/`, `workflows/`, `commands/` and `docs/guides/`; `agents/doc_orchestrator.md` cites `rules/documentation_standard.md` and `rules/graphify.md`, not `rules/loop_governance.md` nor `rules/token_economy.md`, which `config/rule_triggers.json` applies to W-01, W-02, W-07, W-08, T-03 and T-04; `capability_usage.py`: doc_orchestrator 427 assignments, 155 invocations | reuse | No A/B was run; `forge` requires >= 30 % fewer `fresh` tokens |

Usage figures come from `python3 scripts/capability_usage.py`, run on 2026-12-30 before this file was written.

## Rules each dispatch names

The assigned profile does not cite these files, so the dispatch text names them (`skill_assignment.md` section 5).

| Units | Rule file |
| :--- | :--- |
| R-03, R-04, C-01 to C-03, G-01 to G-07, G-09, G-11, T-01, T-02, T-05 | `rules/project_topology.md` |
| W-01, W-02, W-07, W-08, T-03, T-04 | `rules/loop_governance.md`, `rules/token_economy.md` |

## Disagreements with the plan

None. The 33 `Assignee (proposed)` values stand.
