# Agent Assignment — Sprint 066 (open-s0-and-gate-defects)

Source: `docs/sprints/066-core-pipeline/IMPLEMENTATION_PLAN.md` (`## Work`).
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

In the `Mode` column, `sequential` marks a unit that appears in `## Execution order`; `ruleset` marks a unit with no order constraint recorded there.

### Wave 1 — hooks

| # | Target | Operation | Mode | Assignee | Destination | Ruleset file |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| S-01 | `tests/test_on_commit.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| S-02 | `hooks/git_data.py` | create | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| S-03 | `hooks/on_commit.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| S-04 | `scripts/check_remediation_chain.py` | modify | ruleset | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| S-05 | `scripts/submodule_purity.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| S-06 | `hooks/on_push.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| S-07 | `hooks/on_commit.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| S-08 | `hooks/on_commit.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| S-09 | `hooks/on_commit.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| S-10 | `hooks/on_commit.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| S-11 | `scripts/upstream_outbox.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| S-12 | `hooks/state_mirror.py` | modify | ruleset | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| S-13 | `hooks/on_push.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| S-15 | `hooks/on_commit.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| S-16 | `hooks/on_commit_msg.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| S-17 | `hooks/on_commit.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| S-18 | `hooks/on_commit.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| S-19 | `scripts/upstream_outbox.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| S-20 | `hooks/on_commit.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| S-21 | `hooks/on_commit.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| S-22 | `hooks/on_commit.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| S-23 | `hooks/on_commit.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| S-24 | `tests/test_on_commit.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| S-25 | `hooks/git_data.py` | modify | ruleset | `implementer_agent` | N/A | `agents/implementer_agent.md` |

### Wave 2 — installer

| # | Target | Operation | Mode | Assignee | Destination | Ruleset file |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| I-01 | `docs/sprints/066-core-pipeline/INSTALLER_WRITE_ENUMERATION.md` | create | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| I-02 | `hooks/safe_write.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| I-03 | `scripts/install.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| I-04 | `scripts/install.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| I-05 | `scripts/install.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| I-06 | `scripts/install.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| I-07 | `scripts/install.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| I-10 | `scripts/install.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| I-08 | `scripts/session_start.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |

### Wave 3 — gates and boot

| # | Target | Operation | Mode | Assignee | Destination | Ruleset file |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| B-01 | `scripts/session_start.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| B-02 | `scripts/session_start.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| B-03 | `scripts/bridge_state.py` | modify | ruleset | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| B-04 | `scripts/loop_guard.py` | modify | ruleset | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| B-05 | `scripts/cursor_adapter.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| B-06 | `scripts/session_probe.py` | modify | ruleset | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| B-07 | `workflows/start_workflow.md` | modify | ruleset | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| B-08 | `scripts/check_graph_usage.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| B-09 | `docs/sprints/066-core-pipeline/HOOK_PAYLOAD_RECORD.md` | create | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| B-10 | `docs/roadmaps/core/pipeline/021-030-program-queue.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| B-11 | `scripts/graph_first_guard.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| B-12 | `docs/sprints/066-core-pipeline/SANDBOX_ENUMERATION.md` | create | sequential | `doc_orchestrator`; `implementer_agent` runs the measurement script first, no commit | N/A | `agents/doc_orchestrator.md` |
| B-13 | `scripts/check_task_scope.py` | modify | ruleset | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| B-14 | `scripts/check_gate_log.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| B-15 | `scripts/check_fix_reproduces.py` | modify | ruleset | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| B-16 | `rules/qa_and_testing.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| B-17 | `scripts/check_sprint_refs.py` | modify | ruleset | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| B-18 | `workflows/pipeline_workflow.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| B-19 | `docs/standards/templates/SPRINT_LOG_TEMPLATE.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| B-21 | `workflows/close_workflow.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| B-22 | `scripts/sync_agents_pin.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| B-23 | `scripts/sync_agents_pin.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| B-24 | `scripts/install_broker.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| B-25 | `scripts/sync_agents_pin.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| B-26 | `scripts/sync_agents_pin.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| B-27 | `workflows/start_workflow.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| B-28 | `workflows/reconciliation_workflow.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| B-29 | `workflows/reverse_documentation_workflow.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| B-30 | `scripts/sync_agents_pin.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| B-31 | `workflows/start_workflow.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| B-32 | `docs/roadmaps/core/pipeline/021-030-program-queue.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| B-33 | `scripts/sync_agents_pin.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| B-34 | `scripts/install_broker.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| B-35 | `scripts/sync_agents_pin.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| B-36 | `workflows/start_workflow.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| B-37 | `scripts/install_broker.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |

## Phase 7 gates and Phase 8

Each gate is dispatched as a new agent with fresh context. The gates emit verdicts and hold no `Write` or `Edit`; `orchestrator` transcribes each row into `SPRINT_LOG.md` (`workflows/pipeline_workflow.md` row 7).

| Step | Scope | First | Second | Transcriber or writer |
| :--- | :--- | :--- | :--- | :--- |
| Wave 1 gates | S-01 to S-25 | `qa_agent` (fresh) | `tester_agent` (fresh) | `orchestrator` |
| Wave 2 gates | I-01 to I-10 | `qa_agent` (fresh) | `tester_agent` (fresh) | `orchestrator` |
| Wave 3 gates | B-01 to B-19 and B-21 to B-37 | `qa_agent` (fresh) | `tester_agent` (fresh) | `orchestrator` |
| Phase 8 closeout | `PHASE_REGISTER.md`, `CHANGELOG.md` | `principal_agent` (owner, content) | — | `doc_orchestrator` |

## Human steps

| Step | Assignee | Agent support |
| :--- | :--- | :--- |
| H1 (create the `host-finding` label) | human | none |
| H2 (run `claude -p` in a disposable project) | human | `implementer_agent` prepares the disposable project and its capture hook; no commit in this repository |
| H3 (reinstall after deployment) | human | none |

## Execution order

One unit is one commit. Units in the same row of the first table run in series because they share a file.

| Shared file | Series | Note |
| :--- | :--- | :--- |
| `hooks/on_commit.py` | S-03, S-07, S-08, S-09, S-10, S-15, S-17, S-18, S-20, S-21, S-22, S-23 | S-01 and S-24 edit the paired `tests/test_on_commit.py`: S-01 runs before them and S-24 after them |
| `scripts/install.py` | I-03, I-04, I-05, I-06, I-07, I-10 | I-03 to I-05 and I-10 share `tests/test_install_links.py`; I-06 and I-07 share `tests/test_install.py` |
| `hooks/on_push.py` | S-06, S-13 | Both pair with `tests/test_on_push.py` |
| `scripts/upstream_outbox.py` | S-11, S-19 | Both pair with `tests/test_upstream_outbox.py` |
| `scripts/session_start.py` | I-08, B-01, B-02 | All pair with `tests/test_session_protocol.py` |
| `docs/sprints/066-core-pipeline/` records | B-12, B-10 | Last two units, in this order (plan `Work`) |

| Order dependency | Source |
| :--- | :--- |
| S-02 before S-03 and S-05 | Dispatch of Phase 4.1; plan D2 and D3 |
| I-01 and I-02 before I-03 | Dispatch of Phase 4.1; plan D8 |
| I-06 before B-08 | Dispatch of Phase 4.1; plan D9 |
| H2 before B-09 before B-11 | Dispatch of Phase 4.1; plan rows B-09 and B-11 |
| I-03 before I-08 | Found at Phase 4.1: the I-08 messages describe the `HOST_FILE_REFUSED` behavior that D7 gives to I-03 |
| S-08 before S-11; B-01 before B-05 | Audit round 1: RV-66-8, RV-66-11 |
| S-10 before S-15; I-04 before I-10 | Plan amendment 2: each pair changes one file |
| S-15 before S-17, S-17 before S-18, S-18 before S-20 | Plan amendment 3: the four change `hooks/on_commit.py` |
| S-11 before S-19 | Plan amendment 3: both change `scripts/upstream_outbox.py` |
| S-12 before S-21, S-21 before S-22, S-22 before S-23, S-23 before S-24 | Plan amendment 4: the reverts go in the inverse order of the units, and the tests of S-24 pass only after them |
| S-13 and S-15 before S-16 | Plan amendment 2: the test of S-16 reads the docstrings of the three hooks |
| B-14 before B-16, B-18 and B-19 | Plan amendment 1: the documents describe what the check does |
| B-08 before B-11 | Found at Phase 4.1: `scripts/check_graph_usage.py` imports `classify` from `scripts/graph_first_guard.py` |

## Candidates

Forge trigger of `docs/decisions/ADR-0028-forge-trigger.md`. Usage figures below come from `python3 scripts/capability_usage.py`, run by the main session on 2026-12-27. `Units` counts come from the plan Work rows. Rule mentions come from a Grep of the script names over `rules/`, and profile citations from a Grep of `rules/` paths over `agents/`.

| Candidate | Units | Criterion (a/b) | Evidence | Decision | Reason |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Git-query isolation specialist | S-02, S-03, S-05, S-06, S-13 | a, b | Plan Work rows: 5 units; `rules/project_topology.md` names `on_commit` and `submodule_purity` and `agents/implementer_agent.md` does not cite it; `capability_usage.py`: implementer_agent 575 assignments, 169 invocations | reuse | No A/B was run; `forge` requires >= 30 % fewer `fresh` tokens |
| Commit-hook rule specialist | S-03, S-07, S-08, S-09, S-10, S-15, S-17, S-18, S-20 to S-23 | a, b | Plan Work rows: 12 units on `hooks/on_commit.py`; `rules/project_topology.md` names `on_commit`, not cited by the assignee; `capability_usage.py`: implementer_agent 575 assignments | reuse | No A/B was run. `implementer_agent` cites `rules/code_craft.md`, which also names `on_commit` |
| Installer write-safety specialist | I-02, I-03, I-04, I-05, I-06, I-07 | a, b | Plan Work rows: 6 units; `rules/project_topology.md` names `install.py`, not cited by the assignee; `capability_usage.py`: implementer_agent 169 invocations | reuse | No A/B was run; `forge` requires >= 30 % fewer `fresh` tokens |
| Import-order specialist | I-07, B-01, B-04, B-05 | a, b | Plan Work rows: 4 units; `rules/loop_governance.md` names `loop_guard` (B-04), not cited by the assignee; `capability_usage.py`: implementer_agent 575 assignments | reuse | No A/B was run; `forge` requires >= 30 % fewer `fresh` tokens |
| Graph-tooling specialist | B-06, B-08, B-11 | a, b | Plan Work rows: 3 units; `rules/graphify.md` names `graph_first_guard` and `check_graph_usage`, not cited by the assignee; `capability_usage.py`: implementer_agent 575 assignments | reuse | No A/B was run; `forge` requires >= 30 % fewer `fresh` tokens |
| Sprint documentation specialist | I-01, B-07, B-09, B-10 | a | Plan Work rows: 4 units; `capability_usage.py`: doc_orchestrator 412 assignments, 159 invocations | reuse | `doc_orchestrator` holds `Write`, `Edit` and `Bash`; no A/B was run |

## Disagreements with the plan

None. The 52 `Assignee (proposed)` values stand.
