# Task Scope — Sprint 062 (core-pipeline)

Source: `docs/sprints/062-core-pipeline/IMPLEMENTATION_PLAN.md` (`## Work`: P-01, P-02, S-01 to S-24, G-01 to G-23, C-01 to C-09, 58 units; `## Design` D1-D15; `## Abort criterion` 1-4), HEAD `ae89cd89`, base `a3afca1b`.
Staffing authority: `agent_assignment.md` (Phase 4.1). `skill_assignment.md` (Phase 4.2) was read: it assigns no skill that adds a Work row.
Phase 4.3 of `workflows/pipeline_workflow.md`. Enforced by `scripts/check_task_scope.py`.
Mode: `claude-code`, `delegation_mode: native`. Sprint id 62 is at or above `MODEL_FROM_SPRINT` (28) and `COST_FROM_SPRINT` (60), so Model, Effort, `Est. cost` and `Suspend after` are all required.
No repository template exists for this file (`git ls-files docs/standards/templates` lists none); the shape follows `scripts/check_task_scope.py` and the Sprint 061 file.

## Tier transcription

Model and Effort are transcribed from each assignee's profile (`tier: author` in `agents/implementer_agent.md`, `agents/doc_orchestrator.md`, `agents/skill_architect.md`, `agents/orchestrator.md`) and from `config/model_tiers.json` `tiers.author.claude_code` (`sonnet`, `medium`). No dated model ID is written.

| Assignee | model | tier | effort |
| :--- | :--- | :--- | :--- |
| `implementer_agent` | sonnet | author | medium |
| `doc_orchestrator` | sonnet | author | medium |
| `skill_architect` | sonnet | author | medium |
| `orchestrator` | sonnet | author | medium |

Declared escalations: none. No `token_economy_agent` verdict was produced for this sprint, so none is transcribed. No row is assigned to a mechanical profile, so the mechanical-at-high-risk check does not apply.

## Cost basis

`baseline_context` = 60612 (`config/unit_cost_estimates.json`). The check refuses an accumulated `Est. cost` above 242448 between two `Suspend after: yes`, summed in file row order. Group per row: the exact `operation/filetype/risk` group when it exists, else `operation/filetype`, else the `risk` group. `rules/*.md` uses `rule`; `workflows/*.md`, `agents/*.md`, ADRs, guides, roadmaps, sprint documents and `SKILL.md` use `doc`; `scripts/*.py` and `tests/*.py` use `script`; JSON, YAML and skill directories use the `risk` group.

| Units | Group | Est. cost each |
| :--- | :--- | :--- |
| P-01, S-02, S-08, S-12 to S-21, G-13 | `risk low` | 4613 |
| P-02, S-01, S-11, G-06, G-07 | `create/doc` (no risk split) | 115354 |
| S-22, G-04, G-10 | `risk medium` | 10101 |
| G-09 | `risk high` | 54797 |
| S-03, S-07, G-02, G-05, G-21, G-23, C-05, C-06 | `modify/script/medium` | 10101 |
| G-03, G-22, C-02, C-03, C-04, C-08 | `modify/script/low` | 4717 |
| G-11 | `modify/script/high` | 66204 |
| S-23, G-08 | `create/script/medium` | 33574 |
| S-04, G-19 | `modify/rule/medium` | 7867 |
| S-05, G-01, G-14, G-15, G-16, G-17 | `modify/doc` (no medium or high split) | 3753 |
| S-06, S-09, S-10, S-24, G-12, G-18, G-20, C-01, C-07, C-09 | `modify/doc/low` | 2798 |

| Segment closes at | Accumulated `Est. cost` | Reason |
| :--- | :--- | :--- |
| S-02 | 239934 | P-01 to S-02; S-03 would reach 250035 |
| S-09 | 37418 | S-03 to S-09; S-11 to S-24 (215368) then fits in one segment |
| S-24 | 215368 | End of blocks P and S (plan `## Cost`) |
| G-05 | 38773 | G-01 to G-05; G-06 plus G-07 would reach 269481 |
| G-07 | 230708 | G-06, G-07; G-08 would reach 264282 |
| G-22 | 225481 | End of block G (plan `## Cost`): G-08 to G-22 |
| C-09 | 47464 | Block C; last unit, Phase 7 follows in fresh dispatches |

Total estimate: 1035146 `fresh` tokens over the 58 units. Phases 2-4, the two Phase 7 gates and Phase 8 are not in the figure.

## Work

Status values: ⏳ pending, ✅ committed (short SHA). Risk is transcribed from the plan; Operation is the plan's operation, shortened. No `Depends on` column: the column would switch Phase 6 to the parallel-batch procedure, whose rule against a committing subagent contradicts dispatch group K-1 of `agent_assignment.md`. Units run in series in row order; the order constraints are listed under "Jurisdiction, ordering and companions".

### Precondition

| # | File | Operation | Risk | Assignee | Model | Effort | Est. cost | Suspend after | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| P-01 | `config/model_tiers.json` | modify — `catalog_snapshot.cli_version` to the installed CLI, human-confirmed; `make verify` exits 0 or the new failure is a KI | low | `implementer_agent` | sonnet | medium | 4613 | | ⏳ |
| P-02 | `docs/sprints/062-core-pipeline/RELEASE_MEASUREMENT.md` | create — measurements A1 to A5; human web steps; no Client ID, no secret | high | `doc_orchestrator` | sonnet | medium | 115354 | | ⏳ |

### Block S — External skills

| # | File | Operation | Risk | Assignee | Model | Effort | Est. cost | Suspend after | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| S-01 | `docs/decisions/ADR-0039-external-skill-intake.md` | create — D3 to D6; amends `ADR-0028` section 2.4 and the D8 row of `ADR-0024` | medium | `doc_orchestrator` | sonnet | medium | 115354 | | ⏳ |
| S-02 | `claude/settings.hooks.json` | modify — remove `skills.sh` from `sandbox.network.allowedDomains` | low | `implementer_agent` | sonnet | medium | 4613 | yes | ⏳ |
| S-03 | `scripts/merge_json.py` | modify — `RETIRED_VALUES` removes `skills.sh` from hosts; test `tests/test_merge_json.py` | medium | `implementer_agent` | sonnet | medium | 10101 | | ⏳ |
| S-04 | `rules/skills_and_integrations.md` | modify — two-rung ladder and entry rule D4 | medium | `doc_orchestrator` | sonnet | medium | 7867 | | ⏳ |
| S-05 | `agents/skill_architect.md` | modify — `skill_search` and description without external search; `check_model_tiers.py` exits 0 | medium | `doc_orchestrator` | sonnet | medium | 3753 | | ⏳ |
| S-06 | `docs/standards/templates/SKILL_ASSIGNMENT_TEMPLATE.md` | modify — rung table and example without `skills.sh` and `autoskills-3rd`; `check_template_gates.py` exits 0 | low | `doc_orchestrator` | sonnet | medium | 2798 | | ⏳ |
| S-07 | `scripts/check_forge_ladder.py` | modify — from sprint 62 a creation needs a rung 1 miss; earlier sprints unchanged; test `tests/test_check_forge_ladder.py` | medium | `implementer_agent` | sonnet | medium | 10101 | | ⏳ |
| S-09 | `skills/README.md` | modify — third-party example without `autoskills-3rd` | low | `doc_orchestrator` | sonnet | medium | 2798 | yes | ⏳ |
| S-11 | `docs/sprints/062-core-pipeline/SKILL_PROVENANCE.md` | create — one row per external skill: repository, commit, differences, full read, `keep` or `delete`; downloads are data | high | `skill_architect` | sonnet | medium | 115354 | | ⏳ |
| S-08 | `skills/autoskills-3rd` | delete — with its entries in `skills/manifest_skills.json` and `config/invocation_exceptions.json` | low | `skill_architect` | sonnet | medium | 4613 | | ⏳ |
| S-10 | `skills/sprint-architect/SKILL.md` | modify — `Origin` line without `skills.sh` | low | `skill_architect` | sonnet | medium | 2798 | | ⏳ |
| S-12 | `skills/accessibility` | modify — rename to `-3rd` or delete per S-11; `NOTICE.md` row and manifest entry | low | `skill_architect` | sonnet | medium | 4613 | | ⏳ |
| S-13 | `skills/frontend-design` | modify — same as S-12 | low | `skill_architect` | sonnet | medium | 4613 | | ⏳ |
| S-14 | `skills/nodejs-backend-patterns` | modify — same as S-12 | low | `skill_architect` | sonnet | medium | 4613 | | ⏳ |
| S-15 | `skills/nodejs-best-practices` | modify — same as S-12 | low | `skill_architect` | sonnet | medium | 4613 | | ⏳ |
| S-16 | `skills/seo` | modify — same as S-12 | low | `skill_architect` | sonnet | medium | 4613 | | ⏳ |
| S-17 | `skills/tailwind-css-patterns` | modify — same as S-12 | low | `skill_architect` | sonnet | medium | 4613 | | ⏳ |
| S-18 | `skills/typescript-advanced-types` | modify — same as S-12 | low | `skill_architect` | sonnet | medium | 4613 | | ⏳ |
| S-19 | `skills/vercel-composition-patterns` | modify — same as S-12 | low | `skill_architect` | sonnet | medium | 4613 | | ⏳ |
| S-20 | `skills/vercel-react-best-practices` | modify — same as S-12 | low | `skill_architect` | sonnet | medium | 4613 | | ⏳ |
| S-21 | `skills/vite` | modify — same as S-12 | low | `skill_architect` | sonnet | medium | 4613 | | ⏳ |
| S-22 | `config/external_skills.json` | create — directory, repository, commit and tree hash per kept skill; an unmatched `-3rd` returns to Phase 1 | medium | `implementer_agent` | sonnet | medium | 10101 | | ⏳ |
| S-23 | `scripts/check_external_skills.py` | create — exit 2 on a missing record, a missing directory or a hash difference; `Makefile` call; test `tests/test_check_external_skills.py` | medium | `implementer_agent` | sonnet | medium | 33574 | | ⏳ |
| S-24 | `docs/audits/THIRD_PARTY_PROVENANCE_REGISTER.md` | modify — close each open row with the S-11 result | low | `doc_orchestrator` | sonnet | medium | 2798 | yes | ⏳ |

### Block G — Signed release, broker and GitHub access

| # | File | Operation | Risk | Assignee | Model | Effort | Est. cost | Suspend after | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| G-01 | `docs/guides/GITHUB_ACCESS_GUIDE.md` | modify — `claude mcp list` with the `get` warning; `CERTIFICATE_VERIFY_FAILED` row per operating system | medium | `doc_orchestrator` | sonnet | medium | 3753 | | ⏳ |
| G-02 | `scripts/install_github_mcp.py` | modify — write to a temporary file and rename; `fix(` with test `tests/test_install_github_mcp.py` | medium | `implementer_agent` | sonnet | medium | 10101 | | ⏳ |
| G-03 | `scripts/install_github_mcp.py` | modify — detect an existing `github` registration and print the removal command; `fix(` with test | low | `implementer_agent` | sonnet | medium | 4717 | | ⏳ |
| G-04 | `claude/mcp.json` | modify — remove the remote `github` server; test `tests/test_mcp_template.py` | medium | `implementer_agent` | sonnet | medium | 10101 | | ⏳ |
| G-05 | `scripts/merge_json.py` | modify — remove the remote `github` server from hosts by `url`; a changed entry stays; test `tests/test_merge_json.py` | medium | `implementer_agent` | sonnet | medium | 10101 | yes | ⏳ |
| G-06 | `docs/architecture/RELEASE_BLUEPRINT.md` | create — blueprint from the template, before the code | low | `doc_orchestrator` | sonnet | medium | 115354 | | ⏳ |
| G-07 | `docs/decisions/ADR-0040-release-in-actions.md` | create — D7 to D13; amends `ADR-0025`, `ADR-0031`, `ADR-0037`, `ADR-0038` D7 and the listing command of `ADR-0036` | high | `doc_orchestrator` | sonnet | medium | 115354 | yes | ⏳ |
| G-08 | `scripts/release_preflight.py` | create — D9 conditions and `CHANGELOG.md` body extraction; test `tests/test_release_preflight.py` | medium | `implementer_agent` | sonnet | medium | 33574 | | ⏳ |
| G-09 | `.github/workflows/release.yml` | create — `workflow_dispatch`, environment `release`, pinned actions, sign, verify, push, Release; test `tests/test_release_workflow.py` | high | `implementer_agent` | sonnet | medium | 54797 | | ⏳ |
| G-10 | `config/github_mcp.json` | modify — add `actions_run_trigger` and, if A5 confirms, Dependabot alert reads; test in `tests/test_install_github_mcp.py` | medium | `implementer_agent` | sonnet | medium | 10101 | | ⏳ |
| G-11 | `scripts/github_broker.py` | modify — remove six operations and their tests in `tests/test_github_broker.py` | high | `implementer_agent` | sonnet | medium | 66204 | | ⏳ |
| G-12 | `docs/architecture/GITHUB_BROKER_BLUEPRINT.md` | modify — one operation | low | `doc_orchestrator` | sonnet | medium | 2798 | | ⏳ |
| G-13 | `claude/settings.hooks.json` | modify — remove the `pr_status` and `dependabot_alert` permissions; test `tests/test_template_sandbox.py` | low | `implementer_agent` | sonnet | medium | 4613 | | ⏳ |
| G-14 | `workflows/deployment_workflow.md` | modify — nucleus push by broker, PR and merge by MCP, tag and Release by `release.yml`, D12 exit | high | `doc_orchestrator` | sonnet | medium | 3753 | | ⏳ |
| G-15 | `workflows/deployment_workflow.md` | modify — listing (b1) with `--paginate`, `includes_parents=false` and a `main` or tags filter | medium | `doc_orchestrator` | sonnet | medium | 3753 | | ⏳ |
| G-23 | `scripts/check_github_posture.py` | modify — option admitting one `Integration` actor on the creation-only tag ruleset; `fix(` with test `tests/test_check_github_posture.py` | medium | `implementer_agent` | sonnet | medium | 10101 | | ⏳ |
| G-16 | `workflows/repository_hardening_workflow.md` | modify — environment, secret and bypass-actor human steps, remove the `merge_pr` paragraph, call the check with the G-23 option | medium | `doc_orchestrator` | sonnet | medium | 3753 | | ⏳ |
| G-17 | `docs/guides/GITHUB_BROKER_SETUP_GUIDE.md` | modify — `push_branch` only, local-scope registration, removal of the local signing key after D8 | medium | `doc_orchestrator` | sonnet | medium | 3753 | | ⏳ |
| G-18 | `agents/devops_agent.md` | modify — nucleus operations per D10; `check_model_tiers.py` exits 0 | low | `doc_orchestrator` | sonnet | medium | 2798 | | ⏳ |
| G-19 | `rules/project_topology.md` | modify — `gh` and `git push` rows per D10 | medium | `doc_orchestrator` | sonnet | medium | 7867 | | ⏳ |
| G-20 | `docs/guides/GITHUB_ACCESS_GUIDE.md` | modify — `Actions: write` for the publisher only and the mode difference of D11 | low | `doc_orchestrator` | sonnet | medium | 2798 | | ⏳ |
| G-21 | `scripts/sync_agents_pin.py` | modify — own message for a rewritten tag, with the host step; `fix(` with test `tests/test_sync_agents_pin.py` | medium | `implementer_agent` | sonnet | medium | 10101 | | ⏳ |
| G-22 | `scripts/merge_json.py` | modify — remove the retired broker permissions from hosts; test `tests/test_merge_json.py` | low | `implementer_agent` | sonnet | medium | 4717 | yes | ⏳ |

### Block C — Texts and checks

| # | File | Operation | Risk | Assignee | Model | Effort | Est. cost | Suspend after | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| C-01 | `workflows/start_workflow.md` | modify — `drift_check` per the merge commit | low | `doc_orchestrator` | sonnet | medium | 2798 | | ⏳ |
| C-02 | `scripts/detect_drift.py` | modify — docstrings and message | low | `implementer_agent` | sonnet | medium | 4717 | | ⏳ |
| C-03 | `scripts/session_state.py` | modify — comments, docstring and help | low | `implementer_agent` | sonnet | medium | 4717 | | ⏳ |
| C-04 | `scripts/branch_sovereignty.py` | modify — docstring and help; squash-recognition code stays | low | `implementer_agent` | sonnet | medium | 4717 | | ⏳ |
| C-05 | `scripts/check_gate_log.py` | modify — consecutive rounds per gate from 1; `fix(` with test `tests/test_check_gate_log.py` | medium | `implementer_agent` | sonnet | medium | 10101 | | ⏳ |
| C-06 | `scripts/check_role_artifact.py` | modify — same criterion; `fix(` with test `tests/test_check_role_artifact.py` | medium | `implementer_agent` | sonnet | medium | 10101 | | ⏳ |
| C-07 | `workflows/pipeline_workflow.md` | modify — Phase 7 remediation id convention | low | `doc_orchestrator` | sonnet | medium | 2798 | | ⏳ |
| C-08 | `scripts/unit_cost.py` | modify — `UnitCostError` when no unit resolves; `fix(` with test `tests/test_unit_cost.py` | low | `implementer_agent` | sonnet | medium | 4717 | | ⏳ |
| C-09 | `docs/roadmaps/core/pipeline/021-030-program-queue.md` | modify — measured state of appendix 062; appendices 063, 064, 065 | low | `orchestrator` | sonnet | medium | 2798 | | ⏳ |

## Jurisdiction, ordering and companions

One structural subject per unit. Units that share a subject never run together.

| Constraint | Source |
| :--- | :--- |
| P-01 first; P-02 before G-08, G-09, G-10, G-14, G-16 | Plan, abort criterion 1 |
| S-02 before S-03; S-04, S-05, S-06, S-09 before S-08 | Retired value must leave the template first; no live rule names a deleted path |
| S-11 before S-08, S-10, S-12 to S-22 (group K-1 starts after S-11) | Plan S-11; `agent_assignment.md` dispatch groups |
| S-08, S-12 to S-21 in series; S-22 before S-23; S-21 before S-24 | Shared `skills/manifest_skills.json`, `NOTICE.md` |
| G-02 before G-03; G-04 before G-05 | Shared file; retired server must leave the template first |
| G-06 before G-08; G-07 before G-08 to G-11 | Plan G-06, G-07 |
| G-11 before G-12 and G-22; G-13 before G-22 | Plan G-22; `prune_retired_values` keeps a value the template still ships |
| G-23 before G-16; G-14 before G-15; G-01 before G-20 | Plan G-23; shared files |
| A3 failure holds G-11, G-12, G-13, G-14, G-17, G-18, G-19, G-22 | Plan, abort criterion 3 |

| Companion | Units | Rule |
| :--- | :--- | :--- |
| `README.md` | S-08, a deleting S-12 to S-21, S-22, S-23, G-08 | `check_readme_counts.py` exits 0 before the commit; `--write` rewrites only the script and config counts, the skill count is edited by hand. `implementer_agent` has no write scope on `README.md`: the main session updates it |
| `docs/guides/WORKFLOWS_STEP_MAP_GUIDE.md` | G-14, G-15, G-16, C-01, C-07 when a step table changes | Regenerate with `python3 scripts/map_workflows.py`; `--check` exits 0 |
| `skills/manifest_skills.json`, `NOTICE.md`, `config/invocation_exceptions.json` | S-08, S-12 to S-21 | Plan rows S-08, S-12 |
| `Makefile` | S-23 | `RA-16` |
| `tests/test_merge_json.py` `test_retired_values_are_exactly_the_reviewed_three_lists` | S-03, G-22 | The test pins the list of paths; both units change it in their commit |

## Dependent files (graphify and reference graph)

`python3 scripts/graph_query.py dependents <subject>`. `claude/settings.hooks.json`, `config/model_tiers.json` and `config/github_mcp.json` answer `unknown file` (exit 2); their consumers were found with `grep`. Subjects not listed returned `[]` or are new files.

| Subject | Dependents (graph) | Dependents found by `grep` only |
| :--- | :--- | :--- |
| `scripts/merge_json.py` | `scripts/install.py`, `tests/test_merge_json.py` | none |
| `claude/settings.hooks.json` | not in graph | `tests/test_template_sandbox.py`, `tests/test_merge_json.py`, `scripts/session_start.py`, `scripts/install.py` |
| `claude/mcp.json` | `[]` | `tests/test_mcp_template.py`, `scripts/cursor_adapter.py`, `scripts/install.py`, `tests/test_merge_json.py` |
| `config/github_mcp.json` | not in graph | `scripts/install_github_mcp.py`, `tests/test_install_github_mcp.py` |
| `scripts/install_github_mcp.py` | `tests/test_install_github_mcp.py` | none |
| `scripts/github_broker.py` | `[]` | `tests/test_github_broker.py`, `scripts/install_broker.py`, `tests/test_install_broker.py` |
| `scripts/sync_agents_pin.py` | `scripts/install_broker.py` | `scripts/install.py`, `tests/test_sync_agents_pin.py` |
| `scripts/check_github_posture.py` | `tests/test_check_github_posture.py` | none |
| `scripts/detect_drift.py` | `tests/test_detect_drift.py`, `tests/test_session_protocol.py` | none |
| `scripts/session_state.py` | `scripts/session_probe.py`, `tests/test_session_protocol.py`, `tests/test_session_state.py` | none |
| `scripts/branch_sovereignty.py` | `tests/test_root_resolution.py`, `tests/test_session_protocol.py` | `tests/test_branch_sovereignty.py` |
| `scripts/check_gate_log.py` | `scripts/audit_cursor_era.py`, `scripts/check_plan_closure.py`, `scripts/check_role_artifact.py`, `scripts/model_ledger.py` | `tests/test_check_gate_log.py`, `config/template_gates.json` |
| `scripts/check_role_artifact.py` | `scripts/audit_cursor_era.py` | `tests/test_check_role_artifact.py` |
| `scripts/unit_cost.py` | `tests/test_unit_cost.py` | none |
| `scripts/check_forge_ladder.py` | `[]` | `tests/test_check_forge_ladder.py`, `config/template_gates.json` |
| `workflows/pipeline_workflow.md`, `workflows/start_workflow.md` | `[]` | `tests/test_cursor_phase1.py`, `tests/test_gate_row_wording.py` |

## Round 1 — audit of the plan diff (clause a)

Diff audited: `git diff --stat a3afca1b..HEAD` lists the program queue, the 061 `SPRINT_LOG.md` and four Sprint 062 files (6 files, 842 insertions, 2 deletions). The four Sprint 062 files and the files they name as subjects were audited.

| Command of clause (e) | Exit |
| :--- | :--- |
| `python3 scripts/check_task_scope.py --current-sprint` | 0 |
| `python3 scripts/check_sprint_refs.py --current-sprint` | 0 |

### Findings

| Id | Severity | File:line | Proof | Finding | Smallest fix |
| :--- | :--- | :--- | :--- | :--- | :--- |
| RV-62-01 | S0 (suspected) | `IMPLEMENTATION_PLAN.md:92` (A1), `:63` (D7) | `grep -n "branches:" .github/workflows/ci.yml` prints `ai-sprint/**`; `grep -n "Workflows" docs/decisions/ADR-0035-broker-workflows-permission.md` (line 72: the agent changes CI job definitions); `ADR-0037-broker-tag-creation-ruleset.md:71` | A1 makes GitHub Actions a bypass actor of the `creation` rule on `refs/tags/v*`. Any workflow of the repository then passes it, including one pushed on an `ai-sprint/*` branch with `permissions: contents: write`; the environment protects the signing key, not tag creation. An unsigned higher tag makes `scripts/sync_agents_pin.py:311` refuse and exit 2 at every host start. No unit records or closes this | Make the bypass actor a dedicated release App whose private key is a secret of environment `release`, and reword A1, D7, D8, G-09 and G-16; or the human accepts the risk and G-07 records it as a consequence |
| RV-62-02 | S1 | `IMPLEMENTATION_PLAN.md:66` (D10), `:67` (D11), `:146` (G-20) | `sed -n 18,21p docs/decisions/ADR-0035-broker-workflows-permission.md`; `grep -c Workflows docs/guides/GITHUB_ACCESS_GUIDE.md docs/decisions/ADR-0038-github-access.md docs/sprints/062-core-pipeline/IMPLEMENTATION_PLAN.md` prints 0 for each | D10 moves the nucleus merge to the MCP App, which holds no `Workflows` permission. The 062 pull request adds `.github/workflows/release.yml`; `ADR-0035` records that a push without `Workflows` is refused and expects the same for the merge (not measured) | Add `Workflows: read and write` for the publisher App to D11, G-07 and G-20, or make the merge of a workflow change a human step in G-14; add the case to P-02 |
| RV-62-03 | S1 | `IMPLEMENTATION_PLAN.md:92` (A4), `:263` (abort 1) | `grep -rn "workflow_dispatch\|environment:" .github` prints nothing (exit 1); `grep -c actions_run_trigger config/github_mcp.json` prints 0 | P-02 cannot meet A4: the registered tool list lacks `actions_run_trigger` until G-10, no workflow has `workflow_dispatch`, no environment deployment can be pending before `release.yml` is on `main`, and no listed tool approves one. Abort criterion 1 then holds G-08, G-09, G-10, G-14, G-16 on a measurement with no instrument | Rewrite A4 with its instrument: a temporary registration that adds the tool, a rerun of a `ci.yml` run, and either a temporary probe environment with a human-run approval call, or the approval rejection moved to the deployment and recorded as unmeasured before it |
| RV-62-04 | S2 | `IMPLEMENTATION_PLAN.md:133` (G-07), `:149` (G-23) | `sed -n 43p docs/decisions/ADR-0038-github-access.md` | `ADR-0038` D6 states that the posture check exits 2 when `bypass_actors` is not empty. G-23 changes that, and G-07 amends only D7 of `ADR-0038` | Add `ADR-0038` D6 to the G-07 row |
| RV-62-05 | S2 | `IMPLEMENTATION_PLAN.md:136` (G-10), `:146` (G-20) | `sed -n 64p docs/guides/GITHUB_ACCESS_GUIDE.md` lists Contents, Pull requests, Actions read, Metadata; `ADR-0035` line 20 shows `Dependabot alerts` was granted to the broker App only | G-10 adds Dependabot alert reads and G-11 removes `dependabot_alert`, but no unit grants `Dependabot alerts: read` to the MCP App | Add the permission to D11, G-07 and G-20, and to the A5 measurement |
| RV-62-06 | S3 | `IMPLEMENTATION_PLAN.md:239` | `grep -n "step map" scripts/map_workflows.py`; `make verify` runs `map_workflows.py --check` | `docs/guides/WORKFLOWS_STEP_MAP_GUIDE.md` changes with G-14 and is not named by the plan | Listed here under companions; no plan edit needed |
| RV-62-07 | S3 | `docs/architecture/GITHUB_ACCESS_BLUEPRINT.md:16` | `grep -n "until Sprint 062" docs/architecture/GITHUB_ACCESS_BLUEPRINT.md` | The blueprint keeps "nucleus-only until Sprint 062" and no unit edits it | Add it to the G-12 companions or to the Phase 8 blueprint update |
| RV-62-08 | S3 | `IMPLEMENTATION_PLAN.md:70` (D14) | `sed -n 1011,1013p scripts/install.py` | `install.py` links skills and prunes none: hosts keep dangling links for deleted or renamed skills, and copies (no-symlink hosts) keep the deleted content | Name it in the `v4.45.0` note, or add a pruning unit |
| RV-62-09 | S3 | `IMPLEMENTATION_PLAN.md:119` (S-22) | `sed -n 61p docs/sprints/062-core-pipeline/IMPLEMENTATION_PLAN.md` | D5 gives `skill-creator` the human-decides route, but S-22 names only an unmatched `-3rd` and no unit deletes `skill-creator` | S-22: "a `-3rd` skill or `skill-creator` without a match" |
| RV-62-10 | S3 | `IMPLEMENTATION_PLAN.md:61` (D5) | `rg -c "^\| skill " <file>` counts only rows whose first cell is `skill`; S-11 defines no such cell | The D5 check cannot count the rows S-11 describes | S-11: first column holds the literal `skill`, and the expected count is stated |
| RV-62-11 | S3 | `IMPLEMENTATION_PLAN.md:112` (S-12) | `cat NOTICE.md` has rows for `frontend-design`, `seo`, `accessibility`, `vite` only among the ten | A kept vendored skill without a `NOTICE.md` row gets none from the text "con su fila de `NOTICE.md`" | S-12: "creates or renames its `NOTICE.md` row" |

**Round result**: opened RV-62-01 S0, RV-62-02 S1, RV-62-03 S1, RV-62-04 S2, RV-62-05 S2, RV-62-06 S3, RV-62-07 S3, RV-62-08 S3, RV-62-09 S3, RV-62-10 S3, RV-62-11 S3; highest S0; next round 2
