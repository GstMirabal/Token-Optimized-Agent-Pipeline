# Task Scope — Sprint 061 (core-pipeline)

Source: `docs/sprints/061-core-pipeline/IMPLEMENTATION_PLAN.md` (`## Work`: 28 rows P-01, P-02, G-01..G-14, C-01..C-05, R-01..R-07; `## Design` D1-D15; `## Abort criterion`), HEAD `c4691543` for round 1 and `cb0797e0` for round 2 (P-02 entered the plan there). Unit count: the 28 ids of the three Work tables of the plan (`## Work` section only; `check_task_scope.py` `plan_work_ids` reads the same section and the check below reports any id on one side only).
Staffing authority: `agent_assignment.md` (Phase 4.1, `9bf59f27`, updated by `264bf501`): no disagreement with the plan, so the plan's `Assignee (proposed)` column is used verbatim (`implementer_agent` 12, `doc_orchestrator` 15, `orchestrator` 1 for the 28 units that file counts, P-02 included; `grep -c "^| [PGCR]-[0-9].*doc_orchestrator"` over the plan returns 15). `skill_assignment.md` (Phase 4.2, `c4691543`, updated by `89ce91ed`) was read: it assigns no skill that adds a Work row.
Phase 4.3 of `workflows/pipeline_workflow.md`. Enforced by `scripts/check_task_scope.py`.
Mode: `claude-code` (`docs/active_state.json` `session_tool`), `delegation_mode: native`. Sprint id 61 >= `MODEL_FROM_SPRINT` (28) and >= `COST_FROM_SPRINT` (60), so Model, Effort, `Est. cost` and `Suspend after` are all required.

## Tier transcription

Model and Effort are transcribed from each assignee's `agents/<role>.md` frontmatter (`model:`, `tier:`; `grep -n -e "^model:" -e "^tier:"` over the three profiles) and the `claude_code` column of `config/model_tiers.json` (`tiers.author.claude_code` = `sonnet` / `medium`). No tier is invented and no dated model ID is written. `session_tool` is `claude-code`, so `make cursor-tiers` does not apply.

| Assignee | model | tier | effort |
| :--- | :--- | :--- | :--- |
| `implementer_agent` | sonnet | author | medium |
| `doc_orchestrator` | sonnet | author | medium |
| `orchestrator` | sonnet | author | medium |

Declared escalations: none. No Work row is assigned to a mechanical profile (`devops_agent`, `git_sync_agent`, `topology_mapper`), so the mechanical-at-high-risk check does not apply. The high-risk rows (G-01, G-04, G-14) stay on the `author` tier: the adversarial check on them is the Phase 7 gate. No `token_economy_agent` verdict on tiers was produced for this sprint, so none is transcribed.

## Cost basis

`baseline_context` = 60612 (`config/unit_cost_estimates.json`); the ceiling is `baseline_context + sum <= 5 * baseline_context`, i.e. an accumulated `Est. cost` of at most 242448 between two `Suspend after: yes`, summed in file row order (`check_task_scope.py` `budget_findings`). Group per row: the exact `operation/filetype/risk` group when it exists, else `operation/filetype`, else the `risk` group (config, JSON, `.txt`). `rules/*.md` and `agents.md` use `rule`; `workflows/*.md`, `agents/*.md`, ADRs, guides, roadmaps, hotfix records and sprint documents use `doc`; `tests/*.py` and `scripts/*.py` use `script` (the file has no test filetype group).

| Unit | Group | Est. cost |
| :--- | :--- | :--- |
| P-01, G-03, C-02 | `risk low` (config JSON; no `create/config` or `modify/config` group) | 4613 |
| G-05, C-01 | `risk medium` (`claude/` JSON and `.txt`; no filetype group) | 10101 |
| P-02, G-02, G-08, G-13 | `create/doc` (no risk split) | 115354 |
| G-04 | `create/script/high` | 15109 |
| G-06 | `create/script/medium` | 33574 |
| G-14 | `modify/script/high` | 66204 |
| C-03, R-02, R-03 | `modify/script/medium` | 10101 |
| R-04 | `modify/script/low` | 4717 |
| G-09, G-10, R-01 | `modify/rule/medium` | 7867 |
| G-01, G-07, G-12, R-05, R-07, C-05 | `modify/doc` (the `medium` and `high` risks have no split; G-01 changed from `create/doc` to `modify/doc` in round 2) | 3753 |
| G-11, C-04, R-06 | `modify/doc/low` | 2798 |

Segments (sums in file row order, `Suspend after: yes` zeroes the sum after that unit is counted):

| Segment closes at | Accumulated `Est. cost` | Why there |
| :--- | :--- | :--- |
| G-02 | 239074 | Round 2 cut, moved from G-03: P-01, P-02, G-01, G-02 (4613 + 115354 + 3753 + 115354); margin 3374 to 242448. G-03 would reach 243687, which is 1239 over 242448 (round 1 had P-01, G-01, G-02, G-03 = 239934 with G-01 at 115354 as `create/doc`; P-02 adds 115354 and G-01 falls to 3753), so the cut is arithmetic |
| G-12 | 204789 | Round 2: G-03..G-12 (4613 + 15109 + 10101 + 33574 + 3753 + 115354 + 7867 + 7867 + 2798 + 3753; round 1 segment 200176 plus G-03 4613); G-13 would reach 320143, so the cut is arithmetic |
| G-14 | 181558 | G-13, G-14 (115354 + 66204); the end of Wave 1. G-14 runs only if M2 fails (plan D3); when G-14 is skipped the segment is G-13 + Wave 2 = 189810, still under 242448. When G-14 runs, C-01..R-05 after it would reach 245710 (181558 + 64152), so a cut is required by arithmetic |
| C-05 | 74456 | C-01..C-04, R-01..R-07, C-05 (10101 + 4613 + 10101 + 2798 + 7867 + 10101 + 10101 + 4717 + 3753 + 2798 + 3753 + 3753); the last unit of the sprint: Phase 7 gates run in fresh dispatches after it |

## Work

Status values: ⏳ pending, ✅ committed (short SHA). Risk and Operation are transcribed from the plan. No `Depends on` column: the plan states no dependency between units except the same-file order below, so units run in series in table order. The three tables are the plan's three Work tables (a table is a barrier for `check_task_scope.py`).

### Human-decided commits before the plan units (KI-061-01, KI-061-02)

These two rows are not plan units: the plan `## Work` section has no row for them, and a row with the Work-table header (`File`, `Operation`, `Risk`, `Assignee`) and an id absent from the plan makes `check_task_scope.py` exit `2` (measured, RV-61-03). The table below therefore uses the headers `Subject` and `Committer`, so `jurisdictional_lock` is still read from it by file name, but the script neither sums nor schedules them. Each lands in its own commit by the main session, which does not edit either file, before P-01 starts; no `Est. cost` is counted (a commit of an existing edit reads no source).

| # | Subject | Operation | Risk | Committer | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| KI-061-02 | `CHANGELOG.md` | commit the existing edit (H-010 entry cites `ee672119`) as `docs(changelog)`; do not edit | low | main session | ⏳ |
| KI-061-01 | `docs/plans/061_PHASE1_DEBATE.md` | commit the untracked file as `docs(plan)`; do not edit | low | main session | ⏳ |

### Precondition

| # | File | Operation | Risk | Assignee | Model | Effort | Est. cost | Suspend after | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| P-01 | `config/model_tiers.json` | modify — `catalog_snapshot.cli_version` `2.1.345`, aliases confirmed by the human (D10); done when `make verify` exits `0` or a new failure is recorded as a KI | low | `implementer_agent` | sonnet | medium | 4613 | | ✅ 506792bd |
| P-02 | `docs/sprints/061-core-pipeline/GITHUB_ACCESS_MEASUREMENT.md` | create — manual install section before G-01 (RV-61-02, human decision 2026-12-15): the human downloads `github-mcp-server` `v2.3.0`, checks its sha256 against the release checksums file, registers it with `claude mcp add --scope local` in a host project of the human's choice and logs in; the file records version, comparison result and `claude mcp list` output, no host name or path (`RA-15`); done when the sha256 matches and `claude mcp list` shows the server connected, else the sprint stops and returns to Phase 1 | medium | `doc_orchestrator` | sonnet | medium | 115354 | | ⏳ |

### Wave 1 — GitHub access

| # | File | Operation | Risk | Assignee | Model | Effort | Est. cost | Suspend after | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| G-01 | `docs/sprints/061-core-pipeline/GITHUB_ACCESS_MEASUREMENT.md` | modify — with the server installed in P-02: M1, M2, write-vector enumeration, D6 reads, L1 (the main session measures, the assignee writes the file) | high | `doc_orchestrator` | sonnet | medium | 3753 | | ⏳ |
| G-02 | `docs/architecture/GITHUB_ACCESS_BLUEPRINT.md` | create — module blueprint before the code | low | `doc_orchestrator` | sonnet | medium | 115354 | yes | ⏳ |
| G-03 | `config/github_mcp.json` | create — version, sha256, `tools` allowlist, lockdown repositories, install directory | low | `implementer_agent` | sonnet | medium | 4613 | | ⏳ |
| G-04 | `scripts/install_github_mcp.py` | create — download, verify sha256, install, register; paired test `tests/test_install_github_mcp.py` in the same commit (companion, not a second subject) | high | `implementer_agent` | sonnet | medium | 15109 | | ⏳ |
| G-05 | `claude/settings.hooks.json` | modify — `denyWrite`, `permissions.deny` of `~/.config/agents-github` and of the file and ruleset MCP tools (D4, D5) | medium | `implementer_agent` | sonnet | medium | 10101 | | ⏳ |
| G-06 | `scripts/check_github_posture.py` | create — rulesets, tags, `delete_branch_on_merge`, `bypass_actors`; paired test `tests/test_check_github_posture.py` in the same commit | medium | `implementer_agent` | sonnet | medium | 33574 | | ⏳ |
| G-07 | `workflows/repository_hardening_workflow.md` | modify — human steps, `dependency-advisories` required after the 061 merge, `check_github_posture.py` as invoker | medium | `doc_orchestrator` | sonnet | medium | 3753 | | ⏳ |
| G-08 | `docs/decisions/ADR-0038-github-access.md` | create — D2-D7 and D14; amends `ADR-0025` and `ADR-0019` D2 | medium | `doc_orchestrator` | sonnet | medium | 115354 | | ⏳ |
| G-09 | `agents.md` | modify — `RA-09` and the `devops_agent` row, no added lines (`wc -l agents.md` = 179 at base) | medium | `doc_orchestrator` | sonnet | medium | 7867 | | ⏳ |
| G-10 | `rules/project_topology.md` | modify — rows `S-5` (`gh`, `git push`) | medium | `doc_orchestrator` | sonnet | medium | 7867 | | ⏳ |
| G-11 | `agents/devops_agent.md` | modify — GitHub operations through the project MCP; broker only in the nucleus until 062 | low | `doc_orchestrator` | sonnet | medium | 2798 | | ⏳ |
| G-12 | `workflows/deployment_workflow.md` | modify — host branch: `git push origin` plus MCP; nucleus unchanged (D7) | medium | `doc_orchestrator` | sonnet | medium | 3753 | yes | ⏳ |
| G-13 | `docs/guides/GITHUB_ACCESS_GUIDE.md` | create — per operating system: user login in the App, App install, `install_github_mcp.py`, session restart, rulesets | medium | `doc_orchestrator` | sonnet | medium | 115354 | | ⏳ |
| G-14 | `scripts/github_broker.py` | modify — only if M2 fails: `push_branch` requires each root commit of the tip in the destination `root_commits`; test in `tests/test_github_broker.py`, `fix(` commit | high | `implementer_agent` | sonnet | medium | 66204 | yes | ⏳ |

### Wave 2 — green CI and deployment without breaks

| # | File | Operation | Risk | Assignee | Model | Effort | Est. cost | Suspend after | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| C-01 | `requirements-skillopt.txt` | modify — `skillopt[claude]` without `webui`, closure and hashes regenerated, header updated (D8); done when `check_dependency_advisories.py --check` exits `0` | medium | `implementer_agent` | sonnet | medium | 10101 | | ⏳ |
| C-02 | `config/advisory_exceptions.json` | create — empty list with schema (D9) | low | `implementer_agent` | sonnet | medium | 4613 | | ⏳ |
| C-03 | `scripts/check_dependency_advisories.py` | modify — read exceptions, exit `2` on an expired or incomplete one (D9); test in `tests/test_check_dependency_advisories.py` | medium | `implementer_agent` | sonnet | medium | 10101 | | ⏳ |
| C-04 | `docs/hotfixes/H-010-broker.md` | modify — `Resolved` with PR #104 and `ee672119`; the remote `hotfix/H-010` deletion is written only with the human's output proving it (RV-61-05) | low | `doc_orchestrator` | sonnet | medium | 2798 | | ⏳ |
| R-01 | `agents.md` | modify — `RA-08`: merge commit at deployment and hotfix, squash prohibited in the merge (D12) | medium | `doc_orchestrator` | sonnet | medium | 7867 | | ⏳ |
| R-02 | `scripts/check_changelog_tags.py` | modify — check 3: each SHA cited from `[Unreleased]`/`4.44.0` resolves with `git cat-file -e`; shallow clone exits `2`; test in `tests/test_check_changelog_tags.py`, `fix(` commit (D12) | medium | `implementer_agent` | sonnet | medium | 10101 | | ⏳ |
| R-03 | `scripts/check_role_artifact.py` | modify — `--owner-commit seal`; test in `tests/test_check_role_artifact.py`, `fix(` commit (D13) | medium | `implementer_agent` | sonnet | medium | 10101 | | ⏳ |
| R-04 | `tests/test_branch_sovereignty.py` | modify — case of a branch integrated by merge commit in `audit` and `prune` (D12) | low | `implementer_agent` | sonnet | medium | 4717 | | ⏳ |
| R-05 | `workflows/deployment_workflow.md` | modify — `pr_flow` with `merge_method: merge`, `get_job_logs`, `ledger_seal` step (1) with `--owner-commit seal`, squash texts (D12, D13, D14) | medium | `doc_orchestrator` | sonnet | medium | 3753 | | ⏳ |
| R-06 | `workflows/close_workflow.md` | modify — squash texts of phases 5.5 and 6 (D12) | low | `doc_orchestrator` | sonnet | medium | 2798 | | ⏳ |
| R-07 | `workflows/repository_hardening_workflow.md` | modify — phase 8: `enforcement`, `actor_id`, `bypass_mode`, stop rules (D15) | medium | `doc_orchestrator` | sonnet | medium | 3753 | | ⏳ |
| C-05 | `docs/roadmaps/core/pipeline/021-030-program-queue.md` | modify — appendix 061 closed, appendices 062 and 063, purge ticket reference | medium | `orchestrator` | sonnet | medium | 3753 | yes | ⏳ |

## Same-file ordering (`jurisdictional_lock`, `no_interference`)

One structural subject per row; the paired tests of G-04, G-06, G-14, C-03, R-02 and R-03 are companions of a `fix(` or of a new script, not second subjects. No two rows are in progress on one file because the units run in series. Files claimed by two rows, measured by reading the `File` column of the three Work tables:

| File | Rows in order | Order recorded |
| :--- | :--- | :--- |
| `agents.md` | G-09, R-01 | table order: G-09 (Wave 1) before R-01 (Wave 2) |
| `workflows/repository_hardening_workflow.md` | G-07, R-07 | table order |
| `workflows/deployment_workflow.md` | G-12, R-05 | table order |
| `docs/sprints/061-core-pipeline/GITHUB_ACCESS_MEASUREMENT.md` | P-02, G-01 | table order: P-02 (Precondition, creates the file) before G-01 (Wave 1, modifies it); same pair as the plan `## Work` note (`cb0797e0`) |

`CHANGELOG.md` is claimed by KI-061-02 now and by the Phase 8 closeout entry later (`doc_orchestrator`); the two never overlap in time.

## Dependent files (graphify and reference graph)

`python3 scripts/graph_query.py dependents <file>`, then `git grep -l` over `scripts tests hooks Makefile .github` as the cross-check for files absent from the graph or returning `[]` (`rules/graphify.md`, known coverage gaps; Markdown and JSON are not in the graph).

| Unit | Query | Returned | Cross-check and dependent files to re-check |
| :--- | :--- | :--- | :--- |
| P-01 | `dependents config/model_tiers.json` | `unknown file` (exit 2) | `git grep -l "model_tiers.json"`: `Makefile`, `scripts/audit_cursor_models.py`, `check_model_tiers.py`, `cursor_adapter.py`, `detect_new_models.py`, `session_cost.py`, `session_start.py`, `verify_references.py`, `tests/test_agent_profile_census.py`, `test_audit_cursor_models.py`, `test_session_protocol.py`, `test_session_start.py`, `test_verify_references.py` |
| G-02, G-08, G-13 (new files) | not queried | a file that does not exist has no entry in the graph | none exist yet |
| P-02, G-01 | `dependents docs/sprints/061-core-pipeline/GITHUB_ACCESS_MEASUREMENT.md` | `unknown file` (exit 2; the file does not exist yet) | `git grep -l "GITHUB_ACCESS_MEASUREMENT"` returns `docs/sprints/061-core-pipeline/IMPLEMENTATION_PLAN.md`, `agent_assignment.md` (row G-01, operation `create`, stale, RV-61-06) and this file; no script, test, hook or workflow reads it |
| G-03, G-04, G-06, C-02 (new files) | `dependents scripts/install_github_mcp.py`; `dependents scripts/check_github_posture.py` | `unknown file` each | none exist yet; the invokers are named by the plan (`docs/guides/GITHUB_ACCESS_GUIDE.md`, `workflows/repository_hardening_workflow.md`) |
| G-05 | `dependents claude/settings.hooks.json` | `unknown file` | `git grep -l "settings.hooks.json"`: `hooks/on_commit.py`, `hooks/on_init.py`, `hooks/state_mirror.py`, `scripts/check_role_artifact.py`, `graph_first_guard.py`, `install.py`, `merge_json.py`, `persist_session_context.py`, `session_end_hook.py`, `session_start.py`, `with_env.py`, `tests/test_install.py`, `test_install_nucleus_sandbox.py`, `test_merge_json.py`, `test_on_commit.py`, `test_repro_grammar.py`, `test_session_start.py`, `test_template_sandbox.py` |
| G-07, R-07 | `dependents workflows/repository_hardening_workflow.md` | `[]` | `git grep -l` over the three workflow names: `Makefile`, `hooks/on_commit.py`, `hooks/state_mirror.py` and 25 scripts and 6 tests; re-check `tests/test_invocation_coverage.py` (RA-16 invoker of `check_github_posture.py`) |
| G-09, R-01 | `dependents agents.md` | `[]` | `git grep -l -e RA-08 -e RA-09`: `hooks/on_commit.py`, `scripts/capability_usage.py`, `scripts/with_env.py`, `tests/test_on_commit.py` |
| G-10 | `dependents rules/project_topology.md` | `[]` | `git grep -l -e project_topology -e devops_agent`: `Makefile`, `config/model_tiers.json`, `config/rule_triggers.json`, `scripts/check_task_scope.py`, `install.py`, `session_start.py`, `with_env.py`, `tests/test_check_task_scope.py`, `test_implementer_role.py`, `test_install_user_sandbox_advice.py`, `test_session_start.py`, `test_venv_roles.py` |
| G-11 | `dependents agents/devops_agent.md` | `[]` | the same `git grep` as G-10 |
| G-12, R-05 | `dependents workflows/deployment_workflow.md` | `[]` | `git grep -l "check_role_artifact"` lists `workflows/deployment_workflow.md` and `workflows/pipeline_workflow.md`; `ledger_seal` step (1) calls `scripts/check_role_artifact.py` (R-03 subject) |
| G-14 | `dependents scripts/github_broker.py` | `[]` | `git grep -l "github_broker"`: `scripts/graph_mcp.py`, `scripts/install_broker.py`, `tests/test_github_broker.py`, `tests/test_install_broker.py`; the graph returned `[]` although the test exists, so the cross-check is the instrument |
| C-01 | `dependents requirements-skillopt.txt` | `unknown file` | `git grep -l "requirements-skillopt"`: `skills/skill-creator/SKILL.md`, `skills/skillopt/SKILL.md` |
| C-03 | `dependents scripts/check_dependency_advisories.py` | `["tests/test_check_dependency_advisories.py"]` | `.github/workflows/ci.yml` job `dependency-advisories` (plan, Mechanisms); `Makefile` does not run it (`grep -n check_dependency_advisories Makefile`: no output) |
| C-04 | `dependents docs/hotfixes/H-010-broker.md` | `[]` | none |
| R-02 | `dependents scripts/check_changelog_tags.py` | `["tests/test_check_changelog_tags.py"]` | `Makefile` line 91, `.github/workflows/ci.yml`, `workflows/deployment_workflow.md` |
| R-03 | `dependents scripts/check_role_artifact.py` | `["scripts/audit_cursor_era.py"]` | `git grep -l "check_role_artifact"`: `scripts/audit_cursor_era.py`, `session_state.py`, `tests/test_check_role_artifact.py`, `workflows/deployment_workflow.md` |
| R-04 | `dependents tests/test_branch_sovereignty.py` | `[]` | the subject under test is `scripts/branch_sovereignty.py` (no unit edits it) |
| R-06 | `dependents workflows/close_workflow.md` | `[]` | the same three-workflow `git grep` as G-07 |
| C-05 | `dependents docs/roadmaps/core/pipeline/021-030-program-queue.md` | `[]` | none |
| KI-061-02 | `dependents CHANGELOG.md` | `[]` | `scripts/check_changelog_tags.py` reads it (R-02) |
| KI-061-01 | `dependents docs/plans/061_PHASE1_DEBATE.md` | `[]` | cited by the plan Context and Design D8 |

## Round 1 — audit of the plan diff (clause a)

Diff audited: the whole plan, because it entered the branch in one commit. Measured: `git show --stat cb7ff47b` (one file, `docs/sprints/061-core-pipeline/IMPLEMENTATION_PLAN.md`, 250 insertions); `git diff --stat main...HEAD -- docs/sprints/061-core-pipeline/IMPLEMENTATION_PLAN.md` (250 insertions, 0 deletions); `git log --oneline main..HEAD -- docs/sprints/061-core-pipeline/IMPLEMENTATION_PLAN.md` (one commit, `cb7ff47b`). The audit read the plan against `agents.md`, `rules/qa_and_testing.md` section 4 and `scripts/check_task_scope.py`.

Claims of the plan re-measured and found true: `wc -l agents.md` = 179; `grep -n "broker" agents.md` returns lines 121 and 157 (plan Verification row 5); `grep -n "_assert_cwd_is_repository" scripts/github_broker.py` returns lines 342, 384, 469; `grep -n "verify-tag" scripts/sync_agents_pin.py` returns line 9; `grep -n "fetch-depth" .github/workflows/ci.yml` returns line 29; `grep -n "check_changelog_tags" Makefile` returns line 91; `grep -n "check_dependency_advisories" Makefile` returns no output; `grep -rln -e webui -e gradio skills scripts Makefile docs/guides requirements-skillopt.txt` returns only `requirements-skillopt.txt` (D8); `ls docs/decisions` ends at `ADR-0037`, so `ADR-0038` is the next number; `python3 skills/token-saver-auditor/scripts/audit_plan.py <plan>` prints `[OK]`; the 27 ids and the assignee counts of `agent_assignment.md` (12, 14, 1) reproduce from the plan Work tables.

| ID | Severity | Finding | Proof |
| :--- | :--- | :--- | :--- |
| RV-61-01 | S2 | The reconciled `[Unreleased]` H-010 entry that row KI-061-02 commits still names `c834c5a` and `7f203c0` in its prose. R-02 (D12) adds a check that every SHA cited from `[Unreleased]` resolves, and neither resolves, so `make verify` (which runs `check_changelog_tags.py`, `Makefile` line 91) would exit `2` on that entry after R-02 lands. The plan states no exemption for a SHA cited as "did not survive" and no unit rewrites the entry | `git diff CHANGELOG.md` shows the added line holding `c834c5a` and `7f203c0`; `git cat-file -e c834c5a^{commit}` exit 128 and `git cat-file -e 7f203c0^{commit}` exit 128; `git cat-file -e ee672119^{commit}` exit 0; plan line 108 (R-02) and line 61 (D12) |
| RV-61-02 | S2 | G-01 (first Wave 1 row) measures M1, the write vectors on `~/.config/agents-github/`, D6 and L1 (`get_job_logs`) through the official MCP server, but the unit that installs and registers that server is G-04 (fifth row), and G-03 (the pinned checksums) also follows G-01. No unit and no Out-of-scope row says who installs the binary by hand before G-01, or from which host session M1 and M2 are measured. Abort criterion 1 depends on M1, so the order is load-bearing | plan lines 84 (G-01), 86-87 (G-03, G-04), 51 (D2: "Registro ... con un script que ejecuta el humano"), 226-227 (abort criterion 1); `grep -n "install_github_mcp" docs/sprints/061-core-pipeline/IMPLEMENTATION_PLAN.md` shows the script only in G-04, D4 and Mechanisms |
| RV-61-03 | S3 | The two human-decided commits (KI-061-01, KI-061-02) are not rows of the plan `## Work` section. `check_task_scope.py` compares the ids of the plan Work section with the ids of every Work table of this file and reports an id on one side only (`plan_findings`), so those two rows cannot sit in a table whose header holds `File`, `Operation`, `Risk` and `Assignee`. Measured: with both rows in a Work table, `python3 scripts/check_task_scope.py --current-sprint` exited `2` with "Unit KI-061-01: in task_scope.md but not in the plan Work section." and the same for KI-061-02 (and a cumulative-cost finding on G-03, because the two rows added 5596 before it); they now sit in a table headed `Subject` and `Committer`, which the script does not read as a Work table. The plan should carry them as rows if the human wants them scheduled by `--batches` | `sed -n 653,672p scripts/check_task_scope.py` (`plan_findings`); `grep -n -e "KI-061-01" -e "KI-061-02" docs/sprints/061-core-pipeline/SPRINT_LOG.md` lines 38-39 |
| RV-61-04 | S3 | Sixteen Work rows state an operation and a target but name no command, count or exit as done-criterion in the row: G-02, G-03, G-05, G-07, G-08, G-10, G-11, G-12, G-13, C-02, R-01, R-04, R-05, R-06, R-07, C-05 (only P-01 and C-01 carry "hecho cuando"). `agents.md §1 unambiguous_action` requires the done-criterion of every instruction; the Tests and Verification tables carry a criterion for some of these rows, not for the others | `grep -c "hecho cuando" docs/sprints/061-core-pipeline/IMPLEMENTATION_PLAN.md` returns 2; plan lines 85, 86, 88, 90, 91, 93-96, 104, 107, 110-114 (measured by reading the 27 rows) |
| RV-61-05 | S3 | C-04 writes "remote branch deleted" into the H-010 record, but deleting `hotfix/H-010` on the remote is a human step listed Out of scope; no row or ordering ensures the human step precedes C-04. Not measurable here: `git ls-remote` is network access and is PROHIBITED to this role (`git branch -a --list "*H-010*"` returns nothing locally) | plan line 106 (C-04) and line 220 (Out of scope, last row) |

Checks (clause e):

| Command | Exit | Output |
| :--- | :--- | :--- |
| `python3 scripts/check_task_scope.py --current-sprint` | 0 | `[OK] check_task_scope: .../061-core-pipeline/task_scope.md` (an earlier run with the two human-decided rows in a Work table exited 2, see RV-61-03) |
| `python3 scripts/check_sprint_refs.py --current-sprint` | 0 | `[OK] check_sprint_refs: .../061-core-pipeline` (an earlier run exited 2 on a truncated KI id written in this file, which the check reads as a KI citation; the text was rewritten) |
| `python3 scripts/check_absolute_paths.py` | 0 | `No local developer-machine absolute paths found.` |

**Round result**: opened RV-61-01 S2, RV-61-02 S2, RV-61-03 S3, RV-61-04 S3, RV-61-05 S3; highest S2; next round 2

## Round 2 — audit of the round-1 fixes (clause a)

Diff audited: the two fix commits and the row P-02, nothing else. Measured: `git show 540514ec` (one file, `CHANGELOG.md`, one line replaced); `git show cb0797e0` (one file, `docs/sprints/061-core-pipeline/IMPLEMENTATION_PLAN.md`: the shared-file note, the row P-02 added, the row G-01 changed from `create` to `modify`); `git diff --stat 540514ec^ cb0797e0 -- CHANGELOG.md docs/sprints/061-core-pipeline/IMPLEMENTATION_PLAN.md` (2 files, 4 insertions, 3 deletions). The S3 findings RV-61-03..05 were not re-audited (clause b).

Task-scope changes made in this round: row P-02 added to Precondition (`create/doc`, 115354); G-01 changed to `modify` (`modify/doc`, 3753); ordering row P-02 before G-01 recorded; dependents row added. Suspend cuts recomputed: the cut at G-03 moves to G-02, because P-01 + P-02 + G-01 + G-02 + G-03 = 4613 + 115354 + 3753 + 115354 + 4613 = 243687 > 242448; the cut at G-12 stays and its segment grows to 204789; the cuts at G-14 (181558) and C-05 (74456) are unchanged.

Closure of round-1 findings:

| ID | Verdict | Proof |
| :--- | :--- | :--- |
| RV-61-01 | closed | `git show 540514ec` replaces the line holding `c834c5a` and `7f203c0` with one citing only `ee672119`; `git grep -n -e "c834c5a" -e "7f203c0" -- CHANGELOG.md` prints nothing (exit 1); `git cat-file -e ee672119^{commit}` exit 0; `git merge-base --is-ancestor ee672119 main` exit 0; the `[Unreleased]` section holds that one entry (`git show 540514ec` context ends at `## [4.43.0]`) |
| RV-61-02 | closed | `git show cb0797e0`: P-02 sits in Precondition, before G-01 (Wave 1) and G-03/G-04; it names the manual install, the sha256 comparison against the release checksums file, `claude mcp add --scope local` and the login, with a done-criterion and a stop condition; G-01 now says `modify — con el servidor instalado en P-02`; the shared-file note names `GITHUB_ACCESS_MEASUREMENT.md`: P-02 y G-01 (`grep -n "P-02" docs/sprints/061-core-pipeline/IMPLEMENTATION_PLAN.md` lines 71, 79, 85). The new gap this exposed is RV-61-06 |

| ID | Severity | Finding | Proof |
| :--- | :--- | :--- | :--- |
| RV-61-06 | S2 | The addition of P-02 and the change of G-01 were not propagated to the artifacts that count or list the plan units (`RA-14`). `agent_assignment.md` has no row for P-02 (`pipeline_workflow.md` 4.1 done-criterion: every step names an assignee in that file; a Work row is not closed until it does), still lists G-01 with operation `create`, and states "27 rows (P-01, G-01..G-14, ...)" with `doc_orchestrator` 14, which the plan now contradicts (28 rows, `doc_orchestrator` 15). The plan Cost table still reads `Work units \| 27 (26 + G-14 condicional)`. `skill_assignment.md` row "Workflow, rule and document editor" counts 14 units and omits P-02 | `grep -n -e "P-02" -e "27" docs/sprints/061-core-pipeline/agent_assignment.md` (no P-02; lines 42, 76-78); `sed -n 146p docs/sprints/061-core-pipeline/IMPLEMENTATION_PLAN.md`; `grep -n "G-01, G-02, G-07" docs/sprints/061-core-pipeline/skill_assignment.md` line 105; `grep -c "^| [PGCR]-[0-9]" docs/sprints/061-core-pipeline/IMPLEMENTATION_PLAN.md` counts the plan rows (28 after `cb0797e0`) |

Checks (clause e):

| Command | Exit | Output |
| :--- | :--- | :--- |
| `python3 scripts/check_task_scope.py --current-sprint` | 0 | `[OK] check_task_scope: .../061-core-pipeline/task_scope.md` |
| `python3 scripts/check_sprint_refs.py --current-sprint` | 2 | `check_sprint_refs: .../061-core-pipeline` then `agent_assignment.md: unit P-02 of the plan is missing`; this is the mechanical proof of RV-61-06 and the only finding of the run |
| `python3 scripts/check_absolute_paths.py` | 0 | `No local developer-machine absolute paths found.` |

**Round result**: opened RV-61-06 S2; highest S2; next round 3

## Round 3 — audit of the round-2 fixes (clause a)

Diff audited: the four fix commits of RV-61-06, nothing else; no plan row entered after round 2. Measured: `git show bd7b18e5` (one file, `IMPLEMENTATION_PLAN.md`, the `Work units` cost cell `27 (26 + G-14 condicional)` replaced by `28 (27 + G-14 condicional)`); `git show 264bf501` (`agent_assignment.md`: row P-02 added to Precondition, G-01 changed from `create` to `modify`, unit count 28 with `doc_orchestrator` 15, P-02 added to the Candidates row and to the Disagreements list); `git show 89ce91ed` (`skill_assignment.md`: P-02 tool row, 27 changed to 28, the doc-editor Candidates row lists P-02 and counts 15, the script-author row counts 28); `git show 10345cae` (`SPRINT_LOG.md`: Wave 1 line lists P-02); `git diff --stat bd7b18e5^ 10345cae` (4 files, 15 insertions, 11 deletions, all under `docs/sprints/061-core-pipeline/`). The S3 findings RV-61-03..05 were not re-audited (clause b).

Task-scope change made in this round: the header line "Staffing authority" now states the 28-unit counts (12, 15, 1) and cites `264bf501` and `89ce91ed`. No table row changed.

Closure of the round-2 finding:

| ID | Verdict | Proof |
| :--- | :--- | :--- |
| RV-61-06 | closed | Counts reproduce from the plan: `grep -c "^| [PGCR]-[0-9]"` over `IMPLEMENTATION_PLAN.md` returns 28; `grep -c "^| [PGCR]-[0-9].*doc_orchestrator"` returns 15; `grep -c "^| [PGCR]-[0-9].*implementer_agent"` returns 12. `grep -n "P-02" agent_assignment.md skill_assignment.md` finds P-02 in the assignment row (line 37), the Candidates rows and the Disagreements list of the first file, and in the tool row (line 45) and the Candidates row (line 106) of the second. `grep -rn -E "\b27\b\|\b26\b\|\b14\b"` over the sprint directory outside this file leaves only `G-14` ids, plan Design and Out-of-scope row numbers, and the plan Cost cell `28 (27 + G-14 condicional)`; `grep -rn "P-01, G-01"` over the directory finds no list that omits P-02. `python3 scripts/check_forge_ladder.py --sprint-dir docs/sprints/061-core-pipeline` exits 0; `python3 skills/token-saver-auditor/scripts/audit_plan.py <plan>` prints `[OK]`; `check_sprint_refs.py`, which exited 2 in round 2, exits 0 below |

| ID | Severity | Finding | Proof |
| :--- | :--- | :--- | :--- |
| RV-61-07 | S3 | `agent_assignment.md` (added by `264bf501`) states that P-02 entered the plan "in Phase 4.3 round 1 (RV-61-02, human decision 2026-12-15)". No artifact of the sprint records a human decision on P-02: the only 2026-12-15 human decision recorded is for the `CHANGELOG.md` commit (KI-061-02), and no `**Human decision**:` line exists. The claim cannot be reproduced from the sprint files (`agents.md §1 fail_closed_claims`); P-02 entered by the round-1 finding RV-61-02, and the sentence should cite that finding alone | `git show 264bf501` (added line "P-02 entered the plan in Phase 4.3 round 1 (RV-61-02, human decision 2026-12-15)"); `grep -rn -i "human decision" docs/sprints/061-core-pipeline` returns `SPRINT_LOG.md` line 39 (KI-061-02) and this file only |

No other finding. Checked and clean: Candidates rows of both assignment files carry non-empty `Evidence` and `Decision` cells (`check_forge_ladder.py` exit 0); `agents.md §1 language` (English, no TODO or FIXME in the four diffs, `git show` of each); `RA-14` propagation of the 28 and 15 counts (grep above); one structural subject per commit (each commit touches one file).

Checks (clause e):

| Command | Exit | Output |
| :--- | :--- | :--- |
| `python3 scripts/check_task_scope.py --current-sprint` | 0 | `[OK] check_task_scope: .../061-core-pipeline/task_scope.md` |
| `python3 scripts/check_sprint_refs.py --current-sprint` | 0 | `[OK] check_sprint_refs: .../061-core-pipeline` |
| `python3 scripts/check_absolute_paths.py` | 0 | `No local developer-machine absolute paths found.` |

**Round result**: opened RV-61-07 S3; highest S3; next human approval

### Human decisions on the open S3 findings (2026-12-16, clause b)

| Finding | Decision | Commit |
| :--- | :--- | :--- |
| RV-61-03 | carried to Phase 7 as `RECORD` | none |
| RV-61-04 | applied without another round | `f5d8421b` |
| RV-61-05 | applied without another round | `f5d8421b`, `dfa346e0` |
| RV-61-07 | applied without another round | `b18f8cb4` |

**Human decision**: 2026-12-16; approval
