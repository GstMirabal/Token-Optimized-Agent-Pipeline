# Task Scope — Sprint 063 (core-pipeline)

Source: `docs/sprints/063-core-pipeline/IMPLEMENTATION_PLAN.md` (`## Work`, `## Design` D1-D12, `## Abort criterion` 1-4), HEAD `bda87b64`, base `6889f52f`.
Staffing authority: `agent_assignment.md`. `skill_assignment.md` was read: it adds no Work row.
Phase 4.3 of `workflows/pipeline_workflow.md`, enforced by `scripts/check_task_scope.py`.
Mode: `claude_code`, `delegation_mode: native`. Model, Effort, `Est. cost` and `Suspend after` are required (sprint 63).

## Tier transcription

Model and tier come from each assignee's profile; effort from `config/model_tiers.json` `tiers.<tier>.claude_code`.

| Assignee | model | tier | effort |
| :--- | :--- | :--- | :--- |
| `implementer_agent`, `doc_orchestrator`, `rule_validator`, `orchestrator` | sonnet | author | medium |
| `git_sync_agent` | haiku | mechanical | low |

Declared escalations: none. No `token_economy_agent` verdict was produced for this sprint. The only mechanical-profile rows (N-01, N-02) are low risk.

## Cost basis

`baseline_context` = 60612 (`config/unit_cost_estimates.json`). The check refuses an accumulated `Est. cost` above 242448 between two `Suspend after: yes`. Group per row: exact `operation/filetype/risk`, else `operation/filetype`, else the risk group. `rules/*.md` and `agents.md` use `rule`; workflows, profiles, ADRs and `docs/` use `doc`; `*.py` uses `script`; JSON uses the risk group.

| Segment closes at | Accumulated `Est. cost` | Reason |
| :--- | :--- | :--- |
| S-03 | 148105 | Added for cost: N-01 to S-07 sum to 349865 |
| S-07 | 201760 | Plan `## Cost`: after block S |
| I-07 | 205458 | Plan `## Cost`: after blocks H and I |
| P-09 | 158913 | Plan `## Cost`: after block P |
| C-02 | 236304 | Last unit; Phase 7 follows |

Total estimate: 950540 `fresh` tokens over the 35 units. Phases 2-4, Phase 7 and Phase 8 are not in the figure.

## Work

Status: ⏳ pending, ✅ committed (short SHA). No `Depends on` column: units run in row order, and the dispatch groups of `agent_assignment.md` apply.

| # | File | Operation | Risk | Assignee | Model | Effort | Est. cost | Suspend after | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| N-01 | `docs/sprints/062-core-pipeline/SPRINT_LOG.md` | cherry-pick `492950ee`, `d023f3e9` | low | `git_sync_agent` | haiku | low | 2798 | | ⏳ |
| N-02 | `docs/roadmaps/core/pipeline/021-030-program-queue.md` | cherry-pick `770c83f8` | low | `git_sync_agent` | haiku | low | 2798 | | ⏳ |
| S-09 | `hooks/host_git.py` | create (D2) | high | `implementer_agent` | sonnet | medium | 15109 | | ⏳ |
| S-01 | `scripts/install.py` | modify (D2) | medium | `implementer_agent` | sonnet | medium | 10101 | | ⏳ |
| S-02 | `hooks/on_commit.py` | modify (D2) | high | `implementer_agent` | sonnet | medium | 66204 | | ⏳ |
| S-03 | `hooks/safe_write.py` | modify (D3) | high | `implementer_agent` | sonnet | medium | 66204 | | ⏳ |
| S-08 | `scripts/install.py` | modify (D3) | high | `implementer_agent` | sonnet | medium | 66204 | yes | ⏳ |
| S-04 | `scripts/cursor_adapter.py` | modify (D3) | high | `implementer_agent` | sonnet | medium | 66204 | | ⏳ |
| S-05 | `scripts/session_start.py` | modify (D3) | medium | `implementer_agent` | sonnet | medium | 10101 | | ⏳ |
| S-06 | `scripts/loop_guard.py` | modify (D3) | medium | `implementer_agent` | sonnet | medium | 10101 | | ⏳ |
| S-07 | `docs/sprints/063-core-pipeline/SANDBOX_ENUMERATION.md` | create | medium | `doc_orchestrator` | sonnet | medium | 115354 | yes | ⏳ |
| H-01 | `scripts/session_probe.py` | modify (D5) | medium | `implementer_agent` | sonnet | medium | 10101 | | ⏳ |
| H-02 | `agents/qa_agent.md` | modify (D5) | low | `doc_orchestrator` | sonnet | medium | 2798 | | ⏳ |
| H-03 | `scripts/check_graph_usage.py` | modify (D6) | medium | `implementer_agent` | sonnet | medium | 10101 | | ⏳ |
| H-04 | `scripts/session_state.py` | modify | low | `implementer_agent` | sonnet | medium | 4717 | | ⏳ |
| H-05 | `docs/audits/UPSTREAM_FINDINGS_FROM_HOSTS.md` | modify (D4) | low | `doc_orchestrator` | sonnet | medium | 2798 | | ⏳ |
| H-06 | `scripts/upstream_intake.py` | modify | low | `implementer_agent` | sonnet | medium | 4717 | | ⏳ |
| H-07 | `workflows/pipeline_workflow.md` | modify (D5) | low | `doc_orchestrator` | sonnet | medium | 2798 | | ⏳ |
| I-01 | `scripts/install.py` | modify (row 11) | medium | `implementer_agent` | sonnet | medium | 10101 | | ⏳ |
| I-02 | `scripts/install.py` | modify (row 12) | low | `implementer_agent` | sonnet | medium | 4717 | | ⏳ |
| I-03 | `scripts/check_remediation_chain.py` | modify (row 13) | medium | `implementer_agent` | sonnet | medium | 10101 | | ⏳ |
| I-04 | `scripts/graph_first_guard.py` | modify (row 14) | medium | `implementer_agent` | sonnet | medium | 10101 | | ⏳ |
| I-05 | `hooks/on_commit.py` | modify (row 7, D7) | high | `implementer_agent` | sonnet | medium | 66204 | | ⏳ |
| I-06 | `hooks/on_commit.py` | modify (row 8, D7) | high | `implementer_agent` | sonnet | medium | 66204 | | ⏳ |
| I-07 | `workflows/start_workflow.md` | modify (row 6) | low | `doc_orchestrator` | sonnet | medium | 2798 | yes | ⏳ |
| P-01 | `docs/decisions/ADR-0041-harness-policy.md` | create (D8, D9) | medium | `doc_orchestrator` | sonnet | medium | 115354 | | ⏳ |
| P-02 | `config/github_mcp.json` | modify (D9) | medium | `implementer_agent` | sonnet | medium | 10101 | | ⏳ |
| P-03 | `config/model_tiers.json` | modify (row 5) | low | `implementer_agent` | sonnet | medium | 4613 | | ⏳ |
| P-04 | `rules/project_topology.md` | modify (D10) | medium | `rule_validator` | sonnet | medium | 7867 | | ⏳ |
| P-05 | `agents.md` | modify (D10) | medium | `rule_validator` | sonnet | medium | 7867 | | ⏳ |
| P-06 | `scripts/verify_references.py` | modify (D10) | low | `implementer_agent` | sonnet | medium | 4717 | | ⏳ |
| P-07 | `docs/architecture/GITHUB_ACCESS_BLUEPRINT.md` | modify | low | `doc_orchestrator` | sonnet | medium | 2798 | | ⏳ |
| P-08 | `docs/guides/GITHUB_ACCESS_GUIDE.md` | modify | low | `doc_orchestrator` | sonnet | medium | 2798 | | ⏳ |
| P-09 | `workflows/repository_hardening_workflow.md` | modify | low | `doc_orchestrator` | sonnet | medium | 2798 | yes | ⏳ |
| A-01 | `docs/audits/HARNESS_PORTABILITY_AUDIT.md` | create (D11) | medium | `doc_orchestrator` | sonnet | medium | 115354 | | ⏳ |
| A-02 | `docs/decisions/ADR-0042-harness-distribution.md` | create (D12) | high | `doc_orchestrator` | sonnet | medium | 115354 | | ⏳ |
| C-01 | `docs/roadmaps/core/pipeline/021-030-program-queue.md` | modify | low | `orchestrator` | sonnet | medium | 2798 | | ⏳ |
| C-02 | `docs/sprints/062-core-pipeline/SPRINT_LOG.md` | modify | low | `orchestrator` | sonnet | medium | 2798 | | ⏳ |

## Jurisdiction and ordering

One subject per unit; a file claimed by two units is taken in series and is locked while one is in progress.

| Shared file or chain | Order |
| :--- | :--- |
| `scripts/install.py` | S-01, I-01, I-02 |
| `hooks/on_commit.py` | S-02, I-05, I-06 |
| safe write helper | S-03 before S-04, S-05, S-06 |
| size limit | P-04, P-05, P-06 |
| MCP pin | P-01, P-02, then P-07, P-08, P-09 |
| analysis | A-01 before A-02 |
| previous sprint records | N-01 before C-02; N-02 before C-01 |

## Dependents and companions

Dependents: `python3 scripts/graph_query.py dependents <file>` (exit 0; exit 2, unknown to the graph, for the two JSON files). "Also pins" lists tests found by Grep that the graph does not report. The paired test of each row is a companion of its commit.

| Units | Graph dependents (tests omitted when paired) | Paired test | Also pins or breaks |
| :--- | :--- | :--- | :--- |
| S-01, I-01, I-02 | `session_start.py`, `session_state.py` | `tests/test_install.py` | `tests/test_session_start.py` (RV-63-11); `tests/test_hook_writes.py` if a write call changes; `test_install_permission.py`, `test_install_nucleus_sandbox.py`, `test_install_with_env_render.py` |
| S-02, I-05, I-06 | `on_commit_msg.py`, `upstream_outbox.py`, `test_code_craft_gates.py` | `tests/test_on_commit.py` | `tests/test_code_craft_gates.py`, `tests/test_hook_writes.py` |
| S-03 | `on_commit.py`, `state_mirror.py`, `telemetry.py`, `install.py`, `persist_session_context.py`, `session_state.py` | `tests/test_safe_write.py` | `tests/test_hook_writes.py`, `test_install.py`, `test_session_state.py` |
| S-04 | `bridge_state.py`, `install.py`, `session_start.py` | `tests/test_cursor_adapter.py` | `tests/test_hook_writes.py` (RV-63-12), `test_mcp_template.py` |
| S-05 | none | `tests/test_session_start.py` | `tests/test_hook_writes.py` (RV-63-12), `test_cursor_adapter.py`, `test_merge_json.py`, `test_session_state.py` |
| S-06 | none besides paired | `tests/test_loop_guard.py` | `tests/test_current_sprint_matrix.py`, `test_token_saver_auditor.py` |
| H-01 | `test_session_protocol.py` | `tests/test_session_probe.py` | `test_session_protocol.py`, `test_session_start.py`, `test_session_state.py`, `test_token_economy_soft_bound.py` |
| H-02 | none | none | `test_agent_profile_census.py`, `test_gate_row_wording.py`, `test_verify_references.py`, `test_check_task_scope.py` |
| H-03 | none besides paired | `tests/test_check_graph_usage.py` | `test_graph_first_guard.py`, `test_current_sprint_matrix.py` |
| H-04 | `session_probe.py`, `test_session_protocol.py` | `tests/test_session_state.py` | `test_session_end_hook.py`, `test_artifact_registry.py` |
| H-06 | `check_host_terms.py`, `session_start.py` | `tests/test_upstream_intake.py` (line 62 pins the current line) | `test_upstream_outbox.py` |
| I-03 | none | `tests/test_check_remediation_chain.py` | `tests/test_hook_writes.py` if a write call changes |
| I-04 | `check_graph_usage.py` | `tests/test_graph_first_guard.py` | `test_check_graph_usage.py`, `test_install_broker.py`, `test_install_nucleus_sandbox.py`, `test_merge_json.py`, `test_template_sandbox.py`; installed copy (RV-63-15) |
| I-07 | none | none | `test_cursor_phase1.py`; regenerates `docs/guides/WORKFLOWS_STEP_MAP_GUIDE.md` |
| P-02 | not in graph | none | `test_install_github_mcp.py`, `test_mcp_template.py`, `test_merge_json.py` |
| P-03 | not in graph | none | `test_agent_profile_census.py`, `test_audit_cursor_models.py`, `test_session_protocol.py`, `test_session_start.py`, `test_verify_references.py` |
| P-04 | none | none | `test_github_broker.py`, `test_install_user_sandbox_advice.py`, `test_session_start.py`, `test_venv_roles.py` |
| P-05 | none | none | `test_cursor_phase1.py` (requires `RA-18` and `CURSOR_PHASE1_NO_PLAN_MODE`); other tests read `agents.md`: run the whole suite |
| P-06 | `test_invocation_coverage.py` | `tests/test_verify_references.py` | `test_quality_audit.py`, `test_root_resolution.py` |
| P-09 | none found | none | regenerates `docs/guides/WORKFLOWS_STEP_MAP_GUIDE.md` |

N, S-07, H-05, P-01, P-07, P-08, A and C units are documents with no graph dependents or pinning test found.

## Audit round 1

Audited diff: `git diff --stat 6889f52f HEAD` (four files, 656 insertions, all under `docs/sprints/063-core-pipeline/`).
Fixtures ran in throwaway repositories under `$TMPDIR` with `GIT_CONFIG_GLOBAL=/dev/null`, git 2.54.0. A live sandboxed session was not measured.
Verified as stated: the three commits of N-01 and N-02 touch only the files their rows name (`git show --stat`), and `git log --oneline 6889f52f..deploy-notes/062` lists exactly those three; `2e907e3e` exists (`git log -1`); `wc -c agents.md` gives 20154; `on_commit.py` is the only wired hook found that refreshes a git index in the host root (the others call `rev-parse` or `remote get-url`, read in code, not measured); `verify_references.py` changes directory to the framework root, so the D10 limit judges the same file in a host.

### Findings

| Id | Severity | Place | Evidence | Consequence | Proposed change |
| :--- | :--- | :--- | :--- | :--- | :--- |
| RV-63-1 | S0 | D2, S-02 | Nested host, planted `.git` DIRECTORY (`HEAD`, `objects/`, `refs/`, `config` with `core.fsmonitor`): `python3 hooks/on_commit.py` with a `git commit` payload exit 0, program ran | D2 judges only a `.git` file; `KI-062-39` stays open after S-02 | S-02 sets, before its first git call and for child processes (`GIT_CONFIG_COUNT`), `core.fsmonitor=false` and `safe.bareRepository=explicit`, keeping the D2 refusal. Measured with that environment: program not run. Add this case to the S-02 test and S-07 |
| RV-63-2 | S0 | D2, S-02 | Same host with no `.git` entry at all: `HEAD`, `config` (`bare=false`, `worktree=.`, `fsmonitor`), `objects/`, `refs/` at the host root. `git rev-parse --git-dir` prints `.`; hook exit 0, program ran | No path named `.git` is needed, so any protection of `.git` writes does not apply | Same change as RV-63-1; with the environment set, `git diff --cached` exits 129 and the hook must refuse. Add to the test and S-07 |
| RV-63-3 | S2 | D2 "apunta dentro de" | `.git` = `gitdir: ../.git/modules/../../host/evil`: hook exit 0, program ran; a textual prefix test would accept it | The rule does not require path resolution | State in D2 that both paths are resolved (`Path.resolve()`) before the containment test; add the `..` case to the S-02 test |
| RV-63-4 | S0 (suspected in a live sandbox) | `scripts/install.py` `_write_json`; no unit | Host fixture with `.mcp.json` a dangling link to an outside path: `install.py --target claude` exit 0 and the outside file is created with the template. `hooks/on_init.py` runs the installer at SessionStart, outside the sandbox. `tests/test_hook_writes.py` lists the call as reviewed and open | Same family as `KI-062-40`, reachable through a wired hook; D3 names three other files. Whether the sandbox lets the agent create the link is not measured | Add a unit on `scripts/install.py` (after I-02): JSON reads and writes of `merge_into`, `merge_platform_env`, `merge_nucleus_sandbox` and `prune_rendered_exclusions` go through `safe_write` and refuse a link; update the census. If the human excludes it: a KI with destination |
| RV-63-5 | S1 | D2, S-02, abort criterion 1 | Legitimate layouts built with git: submodule inside a submodule (first ancestor `.git` is a file, target under the top `.git/modules/<a>/modules/<b>`); submodule inside a worktree, outside or inside (target under `.git/worktrees/<w>/modules/`); `--separate-git-dir` inside a repository | Read literally ("`modules/` of that `.git`"), D2 refuses real submodules; the planned test covers none of these | Resolve the ancestor's `.git` file to its git directory first, and accept a target below any ancestor's resolved git directory or common directory, under `modules/` or `worktrees/`. Add the three submodule cases to the test; state that `--separate-git-dir` inside a repository is refused |
| RV-63-6 | S1 | D5, H-02 | `workflows/pipeline_workflow.md` Phase 7 row, "Gate 1 third check", demands `graph_battery.py` exit 0 with exit 2 = `charter` `REJECTED`, with no host condition | After H-02 the workflow and the profile contradict each other; a host gate that follows the workflow still rejects | Add the same condition to that row (a unit on `workflows/pipeline_workflow.md`, with the step map regenerated), and state in both the command that decides whether the diff changes the `.agents` pin |
| RV-63-7 | S1 | D7, I-06 | `_is_manifest` accepts any path holding `requirements`. `test_prose_under_a_requirements_path_adds_nothing` stages the lines `Overview` and `Python` in `docs/requirements.md`; both start with a PEP 508 name | False refusal on prose and on YAML under such a path | D7 defines the files (basename holds `requirements`, suffix `.txt`, `.in` or `.pip`) and the accepted rest of line (end, `[`, `;`, `@`, a version operator, a `--` option); other paths keep the current pattern |
| RV-63-8 | S2 | D7, I-05 | The plan names no tables, no behavior for invalid TOML, and no name comparison. `test_a_move_between_formats_adds_no_dependency` stages the line `"Flask_Login>=1",` as a whole `pyproject.toml`, which is not TOML | Comparing every table refuses new tool settings; a per-table comparison refuses a move between groups | List the tables (`project.dependencies`, `project.optional-dependencies`, `dependency-groups`, `build-system.requires`, Poetry tables), compare the union of normalised names across all staged manifests, and use the current line rule when `tomllib` cannot parse either side |
| RV-63-9 | S2 | D6, H-03 | Transcripts of this project hold `is_error` results that contain `graph-first` and were not blocks (failed searches over the guard's own files) | "`is_error` and the hook text" as a substring excuses a search that ran | Require the result content to START with the hook refusal prefix, matched to the call by `tool_use_id`; add to the test a failed search whose output quotes the message |
| RV-63-10 | S2 | H-03 "transcripción real" | 0 of the `is_error` results found in this project's transcripts is a hook refusal | The required sample has no source named | The main session produces one blocked search in a session with the guard installed and passes the entry to the unit |
| RV-63-11 | S2 | S-01 | Clone with a `.git` requirement added to `install.py`: `pytest tests/test_session_start.py -k "host_claude or host_cursor or host_both or profile"` gives 8 failed, 1 passed (the `host_checkout` host has no `.git`) | S-01 cannot land with `tests/test_install.py` alone | Name `tests/test_session_start.py` as a companion of S-01 (the fixture creates the host `.git`) |
| RV-63-12 | S2 | S-04, S-05 | `tests/test_hook_writes.py` `REVIEWED` pins every write call of `cursor_adapter.py` and `_refresh_bridge_lock`; `tests/test_session_start.py` lines 1164-1199 fake `PermissionError` through `Path.write_text` | Both tests fail after the units; a refused link raises `safe_write.Refused`, which the current `except PermissionError` does not catch | Name both tests as companions; S-05 handles `Refused` with its own message and exit code |
| RV-63-13 | S2 | D3 check, Verification row 3 | `scripts/cursor_adapter.py` line 171 is `path.unlink()`; the `write_text` pattern does not match it | The row passes while a deletion still follows a link | Replace the pattern with `write_text\|unlink\(` and cite `tests/test_hook_writes.py` for `.mkdir` |
| RV-63-14 | S2 | D8 check | `rg -n -e U3 -e U4 -e U5 -e U6 docs/roadmaps/core/pipeline/021-030-program-queue.md` exits 0 at base (rows of an earlier program use the same ids) | The check passes before C-01 writes anything | Grep a string only C-01 writes, for example `ADR-0041` |
| RV-63-15 | S2 | I-04, Documentary impact | The nucleus hook runs the installed copy under the graph home with no `cd` (`nucleus_settings_block`); `scripts/install_broker.py` installs that copy | A fix that uses the process directory does nothing in the nucleus, and no fix reaches it until reinstall | Take the root from `CLAUDE_PROJECT_DIR`, fall back to the process directory; add the human reinstall step to the close and `CHANGELOG.md` |
| RV-63-16 | S2 | P-02, abort criterion 3 | `scripts/install_github_mcp.py` lines 272-273 pass `--tools=` and `--toolsets=default,governance,actions`; the criterion covers only a MISSING tool | New write tools of the toolsets can reach the agent with no `deny` entry (upstream flag semantics not measured here) | P-02 records `tools/list` with the same argv for both versions and checks each added tool against `permissions.deny` |
| RV-63-17 | S3 | I-02 | `install_nucleus_bridge` appends `@agents.md` through the same helper | The nucleus path keeps the glued line if only `add_claude_import` changes | Fix in `_append_to_host_file` |
| RV-63-18 | S3 | Verification row 5 vs abort criterion 3 | If P-02 is not applied, `config/github_mcp.json` keeps `v2.3.0` and the row expects no output | The row cannot pass in that branch | State the expected output of that branch |

D1 to D12 each map to a unit, a roadmap entry or a stated exclusion; appendix 063 rows 1-3 and 5-14 map to units and row 4 is excluded by D1.

### Round record

| Command | Exit |
| :--- | :--- |
| `python3 scripts/check_task_scope.py --current-sprint` | 0 |
| `python3 scripts/check_sprint_refs.py --current-sprint` | 0 |

**Round result**: opened RV-63-1 (S0), RV-63-2 (S0), RV-63-3 (S2), RV-63-4 (S0), RV-63-5 (S1), RV-63-6 (S1), RV-63-7 (S1), RV-63-8 (S2), RV-63-9 (S2), RV-63-10 (S2), RV-63-11 (S2), RV-63-12 (S2), RV-63-13 (S2), RV-63-14 (S2), RV-63-15 (S2), RV-63-16 (S2), RV-63-17 (S3), RV-63-18 (S3); highest S0; next round 2
