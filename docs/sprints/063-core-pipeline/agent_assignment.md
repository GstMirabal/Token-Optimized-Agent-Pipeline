# Agent Assignment — Sprint 063 (host-findings-and-harness-policy)

Source: `docs/sprints/063-core-pipeline/IMPLEMENTATION_PLAN.md` (`## Work`).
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
Units that do not create a profile use `N/A`. No Sprint 063 unit creates an agent
profile, so every row below carries `N/A`.

---

## Staffing

### Block N — Record of the previous deployment

| # | Target | Operation | Mode | Assignee | Destination | Ruleset file |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| N-01 | `docs/sprints/062-core-pipeline/SPRINT_LOG.md` | modify | sequential | `git_sync_agent` | N/A | `agents/git_sync_agent.md` |
| N-02 | `docs/roadmaps/core/pipeline/021-030-program-queue.md` | modify | sequential | `git_sync_agent` | N/A | `agents/git_sync_agent.md` |

### Block S — The two `S0`

| # | Target | Operation | Mode | Assignee | Destination | Ruleset file |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| S-09 | `hooks/host_git.py` | create | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| S-01 | `scripts/install.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| S-02 | `hooks/on_commit.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| S-03 | `hooks/safe_write.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| S-08 | `scripts/install.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| S-04 | `scripts/cursor_adapter.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| S-05 | `scripts/session_start.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| S-06 | `scripts/loop_guard.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| S-07 | `docs/sprints/063-core-pipeline/SANDBOX_ENUMERATION.md` | create | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |

### Block H — Host findings

| # | Target | Operation | Mode | Assignee | Destination | Ruleset file |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| H-01 | `scripts/session_probe.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| H-02 | `agents/qa_agent.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| H-03 | `scripts/check_graph_usage.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| H-04 | `scripts/session_state.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| H-05 | `docs/audits/UPSTREAM_FINDINGS_FROM_HOSTS.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| H-06 | `scripts/upstream_intake.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| H-07 | `workflows/pipeline_workflow.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |

### Block I — Appendix defects

| # | Target | Operation | Mode | Assignee | Destination | Ruleset file |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| I-01 | `scripts/install.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| I-02 | `scripts/install.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| I-03 | `scripts/check_remediation_chain.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| I-04 | `scripts/graph_first_guard.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| I-05 | `hooks/on_commit.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| I-06 | `hooks/on_commit.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| I-07 | `workflows/start_workflow.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |

### Block P — Policy

| # | Target | Operation | Mode | Assignee | Destination | Ruleset file |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| P-01 | `docs/decisions/ADR-0041-harness-policy.md` | create | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| P-02 | `config/github_mcp.json` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| P-03 | `config/model_tiers.json` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| P-04 | `rules/project_topology.md` | modify | sequential | `rule_validator` | N/A | `agents/rule_validator.md` |
| P-05 | `agents.md` | modify | sequential | `rule_validator` | N/A | `agents/rule_validator.md` |
| P-06 | `scripts/verify_references.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| P-07 | `docs/architecture/GITHUB_ACCESS_BLUEPRINT.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| P-08 | `docs/guides/GITHUB_ACCESS_GUIDE.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| P-09 | `workflows/repository_hardening_workflow.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |

### Block A — Analysis and decision for Sprint 064

| # | Target | Operation | Mode | Assignee | Destination | Ruleset file |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| A-01 | `docs/audits/HARNESS_PORTABILITY_AUDIT.md` | create | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| A-02 | `docs/decisions/ADR-0042-harness-distribution.md` | create | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |

### Block C — Record

| # | Target | Operation | Mode | Assignee | Destination | Ruleset file |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| C-01 | `docs/roadmaps/core/pipeline/021-030-program-queue.md` | modify | sequential | `orchestrator` | N/A | `agents/orchestrator.md` |
| C-02 | `docs/sprints/062-core-pipeline/SPRINT_LOG.md` | modify | sequential | `orchestrator` | N/A | `agents/orchestrator.md` |

Unit count: 38 rows (N 2, S 9, H 7, I 7, P 9, A 2, C 2). Count by assignee:
`implementer_agent` 21, `doc_orchestrator` 11, `rule_validator` 2, `orchestrator` 2,
`git_sync_agent` 2.

## Dispatch conditions

| Units | Condition the dispatch prompt MUST carry | Profile row or plan row it comes from |
| :--- | :--- | :--- |
| N-01, N-02 | Three cherry-picks, one commit each, in the order `492950ee`, `770c83f8`, `d023f3e9`; each commit message stays unchanged; on a conflict the assignee stops and reports. Both land before C-01 and C-02 | `agents/git_sync_agent.md` declares no `Write`/`Edit` |
| S-07 | The main session and the human pass each measured command, exit code and output; a measurement not run is written `not measured` | `agents/doc_orchestrator.md` row `bash_scope`; plan row S-07 |
| H-05, A-01, A-02, P-01 | The main session passes every measured value, source text and human decision in the prompt | `agents/doc_orchestrator.md` rows `bash_scope` and frontmatter `tools:` (no `WebFetch`) |
| H-07, I-07 | The main session runs `python3 scripts/map_workflows.py` to regenerate `docs/guides/WORKFLOWS_STEP_MAP_GUIDE.md` and commits both files | `agents/doc_orchestrator.md` row `bash_scope` |
| H-03 | The main session passes a real transcript sample of a search that the hook refused (RV-63-10) | Plan row D6 |
| P-02 | The main session passes the release notes of the intermediate versions, the measured tool list of the new binary and its checksum; `version`, `checksums_file` and `checksums_sha256` change together | `agents/implementer_agent.md` declares no `WebFetch`; `config/github_mcp.json` lines 3 to 5 |
| P-03 | The main session measures which model the `haiku` alias resolves to and passes the result, or `not measured` | `agents/implementer_agent.md` declares no subagent tool |
| P-05 | The main session runs `python3 scripts/verify_references.py` and `make verify` | `agents/rule_validator.md` row `bash_scope` |
| P-05 | `RA-18` and `CURSOR_PHASE1_NO_PLAN_MODE` stay in `agents.md`, and `SwitchMode` leaves it | `tests/test_cursor_phase1.py`; the plan's Verification table |
| P-04, P-05 | The main session makes the commit | `agents/rule_validator.md` row `bash_scope` prohibits `commit` |
| C-01, C-02 | The main session passes every state and closing SHA; both run after the units they record | `agents/orchestrator.md` frontmatter `tools:` has no `Bash` |

## Dispatch groups

One group is one dispatch; each unit keeps its own commit and its own `task_scope.md`
row. Every unit not listed is dispatched alone, so the 38 units take 32 dispatches.

| Group | Units | Assignee | Commit handling |
| :--- | :--- | :--- | :--- |
| K-0 | N-01, N-02 | `git_sync_agent` | The assignee makes the three cherry-pick commits; dispatched first |
| K-1 | H-02, H-07, I-07 | `doc_orchestrator` | Disjoint files; the main session commits one unit at a time |
| K-3 | P-07, P-08, P-09 | `doc_orchestrator` | Disjoint files; dispatched after P-02; the main session commits one unit at a time and regenerates the step map for P-09 |
| K-2 | C-01, C-02 | `orchestrator` | Disjoint files; dispatched last; the main session commits one unit at a time |

Serial order on shared files (`agents.md §2 no_interference`): `scripts/install.py`
S-01, S-08, I-01, I-02; `hooks/on_commit.py` S-02, I-05, I-06.

## Candidates

Forge trigger of `docs/decisions/ADR-0028-forge-trigger.md`. `agent_orchestrator`
has no `Bash`, and the dispatch prompt carried no output of
`scripts/capability_usage.py`, so every count below comes from the `Grep` tool,
run on 2026-12-26. No A/B of `fresh` tokens was run for any candidate, so no
candidate can be `forge`.

Patterns used. "Plan rows" is `IMPLEMENTATION_PLAN.md` of Sprint 063; "previous rows"
is the matching lines of `agent_assignment.md` of Sprints 058, 059, 060, 061 and 062,
in that order. The previous-row counts are matching table lines, not distinct units.

```text
code     ^\| [A-Z]-0\d \| `(scripts|hooks|tests)/
config   ^\| [A-Z]-0\d \| `config/
docs     ^\| [A-Z]-0\d \| `docs/
rules    ^\| [A-Z]-0\d \| `(rules/|workflows/|agents/|agents\.md)
prev-code   ^\| `?[A-Z]+-?\d+[a-z]?`? \| `(scripts|hooks|tests)/
prev-config ^\| `?[A-Z]+-?\d+[a-z]?`? \| `config/
prev-docs   ^\| `?[A-Z]+-?\d+[a-z]?`? \| `(rules/|workflows/|agents/|agents\.md|docs/)
cites    rules/[a-z_A-Z]+\.md   (over agents/)
```

| Candidate | Units | Criterion (a/b) | Evidence | Decision | Reason |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Python script and test author | S-01 to S-06, H-01, H-03, H-04, H-06, I-01 to I-06, P-06 | a, b | `Grep` `code` on plan rows: 17; `prev-code`: 17, 73, 65, 7, 27; `cites`: `agents/implementer_agent.md` cites `rules/code_craft.md` and `rules/qa_and_testing.md`, not `rules/project_topology.md`, whose globs in `config/rule_triggers.json` include `scripts/**` and `hooks/**` | reuse | `agents/implementer_agent.md` holds `scripts/`, `hooks/` and `tests/` (row `write_scope`); no A/B measured |
| Configuration file editor | P-02, P-03 | a, b | `Grep` `config` on plan rows: 2; `prev-config`: 3, 4, 5, 3, 3; `cites`: `agents/implementer_agent.md` does not cite `rules/token_economy.md`, whose globs include `config/model_tiers.json` | reuse | Row `write_scope` of `agents/implementer_agent.md` names `config/`; no A/B measured |
| Documentation and decision writer | S-07, H-02, H-05, I-07, P-01, P-07 to P-09 (added after the count), A-01, A-02 | a, b | `Grep` `docs` on plan rows: 8, `rules`: 4; `prev-docs`: 19, 130, 152, 18, 24; `cites`: `agents/doc_orchestrator.md` does not cite `rules/loop_governance.md` or `rules/token_economy.md`, whose globs cover `workflows/start_workflow.md` (I-07) | reuse | `agents/doc_orchestrator.md` row `responsibility` covers markdown files; no A/B measured |
| Governance rule editor | P-04, P-05 | a, b | `Grep` `rules` on plan rows: 4; `prev-docs`: 19, 130, 152, 18, 24; `cites`: `agents/rule_validator.md` cites only `rules/graphify.md`, not `rules/documentation_standard.md`, whose globs include `rules/*.md` | reuse | `agents/rule_validator.md` row `responsibility` creates and indexes structural norms; no A/B measured |
| Roadmap and sprint log editor | C-01, C-02 | b | `Grep` `docs` on plan rows: 8, of which 2 are C units; `cites`: `agents/orchestrator.md` cites only `rules/qa_and_testing.md`, not `rules/documentation_standard.md`, whose globs include `docs/**` | reuse | Two units do not justify a profile; no A/B measured |
| Git history operator | N-01, N-02 | b | `Grep` `docs` on plan rows: 8, of which 1 is an N unit (N-02 was split from N-01 after the count); `cites`: `agents/git_sync_agent.md` cites no `rules/` file, while `docs/**` is in the globs of `rules/documentation_standard.md` | reuse | Two units do not justify a profile; no A/B measured |

## Disagreements with the plan

| Unit | Plan proposal | Assigned | Reason |
| :--- | :--- | :--- | :--- |
| S-07 | `rule_validator` | `doc_orchestrator` | The subject is a sprint record, not a `/rules` file or a structural norm (`agents/rule_validator.md` row `responsibility`). `agents/doc_orchestrator.md` row `responsibility` covers it, and the Sprint 059 assignment gave `SANDBOX_ENUMERATION.md` to that profile |
| H-02 | `rule_validator` | `doc_orchestrator` | The subject is an agent profile under `agents/`, outside `/rules`. `rule_validator` holds `Write`/`Edit` and no row prohibits the path; the change is by best fit, not by incapacity |
| I-07 | `rule_validator` | `doc_orchestrator` | The subject is a workflow under `workflows/`, outside `/rules`. Same basis as H-02: best fit, not incapacity |
| P-02 | `devops_agent` | `implementer_agent` | `agents/devops_agent.md` declares `Read, Glob, Grep, Bash` and its row `write_scope` states it holds no `Write`/`Edit`. Row `write_scope` of `agents/implementer_agent.md` names `config/` |

The plan was amended to these four assignees after this phase. Every other
`Assignee (proposed)` of the plan stands.
