# Task Scope — Sprint 063 (core-pipeline)

Source: `docs/sprints/063-core-pipeline/IMPLEMENTATION_PLAN.md` (`## Work`, `## Design` D1-D15, `## Abort criterion` 1-3), amended after audit rounds 1 to 20 (S-09, S-02 and S-08 left the sprint; S-10 and S-11 entered it), base `6889f52f`.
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
| S-04 | 204208 | Added for cost: N-01 to S-07 sum to 349865 |
| S-07 | 145657 | Plan `## Cost`: after block S |
| I-07 | 208256 | Plan `## Cost`: after blocks H and I |
| P-09 | 158913 | Plan `## Cost`: after block P |
| C-02 | 236304 | Last unit; Phase 7 follows |

Total estimate: 953338 `fresh` tokens over the 36 units. Phases 2-4, Phase 7 and Phase 8 are not in the figure.

## Work

Status: ⏳ pending, ✅ committed (short SHA). No `Depends on` column: units run in row order, and the dispatch groups of `agent_assignment.md` apply.

| # | File | Operation | Risk | Assignee | Model | Effort | Est. cost | Suspend after | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| N-01 | `docs/sprints/062-core-pipeline/SPRINT_LOG.md` | cherry-pick `492950ee`, `d023f3e9` | low | `git_sync_agent` | haiku | low | 2798 | | ✅ `1ff0b9bf`, `0f9792ae` |
| N-02 | `docs/roadmaps/core/pipeline/021-030-program-queue.md` | cherry-pick `770c83f8` | low | `git_sync_agent` | haiku | low | 2798 | | ✅ `71cb47ec` |
| S-10 | `hooks/on_commit.py` | modify (D13) | high | `implementer_agent` | sonnet | medium | 66204 | | ✅ `e6b96f8a` |
| S-03 | `hooks/safe_write.py` | modify (D3) | high | `implementer_agent` | sonnet | medium | 66204 | | ✅ `2dd3c643` |
| S-04 | `scripts/cursor_adapter.py` | modify (D3) | high | `implementer_agent` | sonnet | medium | 66204 | yes | ✅ `efc13bb6` |
| S-11 | `scripts/install.py` | modify (D3) | medium | `implementer_agent` | sonnet | medium | 10101 | | ✅ `51e21a2c` |
| S-05 | `scripts/session_start.py` | modify (D3) | medium | `implementer_agent` | sonnet | medium | 10101 | | ✅ `8f02ec24` |
| S-06 | `scripts/loop_guard.py` | modify (D3) | medium | `implementer_agent` | sonnet | medium | 10101 | | ✅ `38e34738` |
| S-07 | `docs/sprints/063-core-pipeline/SANDBOX_ENUMERATION.md` | create | medium | `doc_orchestrator` | sonnet | medium | 115354 | yes | ✅ `9ae87869` |
| H-01 | `scripts/session_probe.py` | modify (D5) | medium | `implementer_agent` | sonnet | medium | 10101 | | ✅ `71127d31` |
| H-02 | `agents/qa_agent.md` | modify (D5) | low | `doc_orchestrator` | sonnet | medium | 2798 | | ✅ `7deffdc4` |
| H-03 | `scripts/check_graph_usage.py` | modify (D6) | medium | `implementer_agent` | sonnet | medium | 10101 | | ✅ `7d1bfcb1` |
| H-04 | `scripts/session_state.py` | modify | low | `implementer_agent` | sonnet | medium | 4717 | | ✅ `b8a24d18` |
| H-05 | `docs/audits/UPSTREAM_FINDINGS_FROM_HOSTS.md` | modify (D4) | low | `doc_orchestrator` | sonnet | medium | 2798 | | ✅ `3c5f2914` |
| H-06 | `scripts/upstream_intake.py` | modify | low | `implementer_agent` | sonnet | medium | 4717 | | ✅ `9e9d8a55` |
| H-07 | `workflows/pipeline_workflow.md` | modify (D5) | low | `doc_orchestrator` | sonnet | medium | 2798 | | ✅ `d2249660` |
| I-01 | `scripts/merge_json.py` | modify (row 11) | medium | `implementer_agent` | sonnet | medium | 10101 | | ✅ `5ff477b0` |
| I-02 | `scripts/install.py` | modify (row 12) | low | `implementer_agent` | sonnet | medium | 4717 | | ✅ `26cdd87a` |
| I-03 | `scripts/check_remediation_chain.py` | modify (row 13) | medium | `implementer_agent` | sonnet | medium | 10101 | | ✅ `a40f17bf` |
| I-04 | `scripts/graph_first_guard.py` | modify (row 14) | medium | `implementer_agent` | sonnet | medium | 10101 | | ✅ `4dd90dc4` |
| I-05 | `hooks/on_commit.py` | modify (row 7, D7) | high | `implementer_agent` | sonnet | medium | 66204 | | ✅ `4860e3c9`, reverted `ba06b7aa` |
| I-06 | `hooks/on_commit.py` | modify (row 8, D7) | high | `implementer_agent` | sonnet | medium | 66204 | | ✅ `c8e8bfc4`, reverted `e7a5bb17` |
| I-07 | `workflows/start_workflow.md` | modify (row 6) | low | `doc_orchestrator` | sonnet | medium | 2798 | yes | ✅ `a1d6025f` |
| P-01 | `docs/decisions/ADR-0041-harness-policy.md` | create (D8, D9), with the `Amended by ADR-0041` lines of `ADR-0019` and `ADR-0023` | medium | `doc_orchestrator` | sonnet | medium | 115354 | | ✅ `e78405d3` |
| P-02 | `config/github_mcp.json` | modify (D9) | medium | `implementer_agent` | sonnet | medium | 10101 | | ✅ `eafbc4ea` |
| P-03 | `config/model_tiers.json` | modify (row 5) | low | `implementer_agent` | sonnet | medium | 4613 | | ✅ `bf9801a1` |
| P-04 | `rules/project_topology.md` | modify (D10) | medium | `rule_validator` | sonnet | medium | 7867 | | ✅ `1f3d27df` |
| P-05 | `agents.md` | modify (D10) | medium | `rule_validator` | sonnet | medium | 7867 | | ✅ `1d940c57` |
| P-06 | `scripts/verify_references.py` | modify (D10) | low | `implementer_agent` | sonnet | medium | 4717 | | ✅ `4f4ecac4` |
| P-07 | `docs/architecture/GITHUB_ACCESS_BLUEPRINT.md` | modify | low | `doc_orchestrator` | sonnet | medium | 2798 | | ✅ `7c39c8f1` |
| P-08 | `docs/guides/GITHUB_ACCESS_GUIDE.md` | modify | low | `doc_orchestrator` | sonnet | medium | 2798 | | ✅ `8b1a84d1` |
| P-09 | `workflows/repository_hardening_workflow.md` | modify | low | `doc_orchestrator` | sonnet | medium | 2798 | yes | ✅ `5a0f9e10` |
| A-01 | `docs/audits/HARNESS_PORTABILITY_AUDIT.md` | create (D11) | medium | `doc_orchestrator` | sonnet | medium | 115354 | | ✅ `719990a8` |
| A-02 | `docs/decisions/ADR-0042-harness-distribution.md` | create (D12) | high | `doc_orchestrator` | sonnet | medium | 115354 | | ✅ `24526f75` |
| C-01 | `docs/roadmaps/core/pipeline/021-030-program-queue.md` | modify | low | `orchestrator` | sonnet | medium | 2798 | | ✅ `86c9a215` |
| C-02 | `docs/sprints/062-core-pipeline/SPRINT_LOG.md` | modify | low | `orchestrator` | sonnet | medium | 2798 | | ✅ `6caa3925` |

## Jurisdiction and ordering

One subject per unit; a file claimed by two units is taken in series and is locked while one is in progress.

| Shared file or chain | Order |
| :--- | :--- |
| `scripts/install.py` | S-11, I-02 |
| `hooks/on_commit.py` | S-10, I-05, I-06 |
| safe write helper | S-03 before S-04, S-05, S-06; S-04 before S-11, S-11 before S-05 |
| battery condition | H-02 with H-07 (one dispatch, K-1) |
| size limit | P-04, P-05, P-06 |
| MCP pin | P-01, P-02, then P-07, P-08, P-09 |
| analysis | A-01 before A-02 |
| previous sprint records | N-01 before C-02; N-02 before C-01 |

## Dependents and companions

Dependents: `python3 scripts/graph_query.py dependents <file>` (exit 0; exit 2, unknown to the graph, for the two JSON files). "Also pins" lists tests found by Grep that the graph does not report. The paired test of each row is a companion of its commit.

| Units | Graph dependents (tests omitted when paired) | Paired test | Also pins or breaks |
| :--- | :--- | :--- | :--- |
| H-07 | none | none | `test_cursor_phase1.py`, `test_gate_row_wording.py`; regenerates `docs/guides/WORKFLOWS_STEP_MAP_GUIDE.md` |
| I-01 | `install.py` | `tests/test_merge_json.py`, `tests/test_install.py` | `test_mcp_template.py`, `test_template_sandbox.py` |
| S-11, I-02 | `session_start.py`, `session_state.py` | `tests/test_install.py` | `tests/test_hook_writes.py` if a write call changes; `test_install_permission.py`, `test_install_nucleus_sandbox.py`, `test_install_with_env_render.py` |
| S-10, I-05, I-06 | `on_commit_msg.py`, `upstream_outbox.py`, `test_code_craft_gates.py` | `tests/test_on_commit.py` | `tests/test_code_craft_gates.py`, `tests/test_template_sandbox.py`; `tests/test_hook_writes.py` if a write call changes |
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

## Audit round 2

Scope: clause (a) of the "Phase 4.3 round loop": `git diff bda87b64 HEAD` over `IMPLEMENTATION_PLAN.md`, `agent_assignment.md` and `skill_assignment.md`, with S-08, S-09 and H-07.
Fixtures ran under `$TMPDIR` with `GIT_CONFIG_GLOBAL=/dev/null`, git 2.54.0, and on a local clone of this repository. A live sandboxed session was not measured.

### Round 1 dispositions

| Id | State | Evidence |
| :--- | :--- | :--- |
| RV-63-1 | closed | The planted `.git` directory is refused by the D2 prototype (`anchor_test.sh` exit 0). Other routes to the same effect: RV-63-19 to RV-63-21 |
| RV-63-2 | closed | Nested bare layout is refused ("no own .git"). The same layout in a non-nested host: RV-63-20 |
| RV-63-3 | closed | D2 resolves the paths; the `..` layout is refused by the prototype. Wording: RV-63-26 |
| RV-63-4 | closed | S-08 added with its Verification row and S-07 count. Companions: RV-63-25 |
| RV-63-5 | closed | Prototype accepts both submodule-in-submodule and submodule-in-worktree layouts, and `--separate-git-dir` inside a repository |
| RV-63-6 | closed | H-07 added; D5 names `git diff --quiet <base>..HEAD -- .agents` |
| RV-63-7 | closed | D7 limits the new rule by suffix and name; `docs/requirements.md` keeps the current rule. Residue: RV-63-28 |
| RV-63-8 | closed | D7 names the tables, compares the union of PEP 503 names and falls back to the line rule |
| RV-63-9 | closed | D6 matches by `tool_use_id` and requires the refusal prefix at the start |
| RV-63-10 | closed | H-03 row and the H-03 dispatch condition name the main session as source of the sample |
| RV-63-11 | closed | S-01 names the fixtures of `tests/test_session_start.py`. 8 tests fail there with the D2 prototype in `install.py`, the set the row covers |
| RV-63-12 | closed | S-04 and S-05 name the census; S-05 treats `Refused` |
| RV-63-13 | closed | The new row's `rg` gives 10 lines at base and covers `unlink` |
| RV-63-14 | closed | `rg -c "ADR-0041 U[3-6]" ...` exits 1 at base |
| RV-63-15 | closed | I-04 reads `CLAUDE_PROJECT_DIR`; the reinstall step is in "Documentary impact" |
| RV-63-16 | closed | P-02 row compares the tool list with `v2.3.0` and stops on a new write tool |
| RV-63-17 | closed | I-02 row names `_append_to_host_file` |
| RV-63-18 | closed | The row states the output of the abort branch |

### New findings

| Id | Severity | Place | Evidence | Consequence | Proposed change |
| :--- | :--- | :--- | :--- | :--- | :--- |
| RV-63-19 | S0 | D2, S-09: the check reads `.git`, git discovers on its own | `.git` = `gitdir: lnk ` (trailing space), `lnk` a link to the parent's real git dir, a planted git dir in a directory named `lnk ` (with the space). Prototype (`.strip()`): accept. `git diff --cached` exit 0, planted `core.fsmonitor` ran. With `GIT_DIR` set to the verified path: not run | A planted program runs although the check accepts. `_mode._read_gitdir_pointer` strips the same way | After the check, the hook passes to every git child the resolved `GIT_DIR`, `GIT_COMMON_DIR` and `GIT_WORK_TREE`, and removes them for the `git -C .agents` calls of `submodule_purity.py`. The pin also covers a `.git` swapped between check and call, and an inherited `GIT_DIR`. The pointer is read as git reads it (only trailing CR and LF removed). Add the layout to the S-09 and S-02 tests |
| RV-63-20 | S0 (suspected in a live sandbox) | D2, S-09, ordinary host | Non-nested host: `.git/HEAD` removed, `HEAD`, `config`, `objects/`, `refs/` planted at the root. Prototype: accept; `git diff --cached` exit 0, program ran. With pinned `GIT_DIR`: exit 129, not run | git drops an invalid `.git` and takes the root as a bare repository. Not limited to nested hosts | Same pin as RV-63-19 (the hook then refuses). Add the layout to the tests and to S-07 |
| RV-63-21 | S0 (suspected in a live sandbox) | D2, S-09 | Ordinary host with `.git/commondir` naming a planted directory: prototype accept, program ran; `GIT_DIR` alone: ran; `GIT_DIR` plus `GIT_COMMON_DIR`: not run | git reads `config` from a directory the check never looks at. Whether the sandbox lets the agent write `.git/commondir` is not measured | Refuse when the root's git dir holds a `commondir`, unless that git dir is `<common>/worktrees/<name>` and `commondir` resolves to `<common>`; pin `GIT_COMMON_DIR`. Add the layout to the tests and S-07 |
| RV-63-22 | S1 | S-02, no companion for `tests/test_template_sandbox.py` | Clone with the D2 rule in `on_commit.py`: `pytest tests/test_template_sandbox.py tests/test_on_commit.py tests/test_code_craft_gates.py` 10 failed, 483 passed (control: 1 unrelated failure, `test_a_child_process_past_the_time_limit_is_killed`). Nine fail because `_make_host` puts `.agents`'s git dir outside `.git/modules`; `test_commit_gate_allows_a_sprint_commit_of_a_root_below_its_repository` asserts the opposite of D2 | `make verify` fails after S-02, and a behavior tested as supported is reversed without saying so | Name `tests/test_template_sandbox.py` as companion of S-02: `_make_host` builds a submodule layout and that test expects the refusal. State the reversal in "Documentary impact" |
| RV-63-23 | S1 | D2, S-09: "root" and the nucleus are not defined | The nucleus root holds no `.agents/.git`, so the literal rule refuses every nucleus commit and the `test_on_commit.py` runs in bare temporary directories. `_mode.is_nucleus()` cannot decide it: it is true for an embedded clone | The nucleus gate breaks, or the implementer skips the check through `is_nucleus()` and the embedded case is never judged | State: the hook applies the check only when `<cwd>/.agents` is the same directory as `agents_root()`; `install.py` applies it to `HOST_DIR` only past its nucleus branch. Test: nucleus root, and a directory without `.agents` |
| RV-63-24 | S2 | D2, embedded clone | `install.py` line 1272 sends a `.agents` with a `.git` directory to `install_nucleus`, which writes only under `.agents/`; `on_commit.py` takes it as nucleus. `git submodule absorbgitdirs` on an unregistered clone: exit 0, `.agents/.git` still a directory | The installer behavior D2 describes is unreachable as written, and the advised command does nothing for a plain clone | State which of the two programs judges an embedded clone and how `install.py` tells it from the nucleus, or declare it unchanged and out of D2; name `absorbgitdirs` only for a registered submodule, else `git submodule add` |
| RV-63-25 | S1 | S-08 companions | Clone with `_write_json` calling `safe_write.replace_bytes`: `tests/test_install_permission.py` (2) and `tests/test_install_with_env_render.py` (1) fail; 220 passed. An atomic rename replaces a file of mode 0444, so the denied-write exit does not happen. `safe_write.Refused` carries no `errno`, so the current `except` re-raises it | `make verify` fails after S-08; a read-only settings file is overwritten; a link ends in a traceback | S-08: `_write_json` refuses a destination that is not writable and turns `Refused` into a named non-zero exit; name both test files as companions |
| RV-63-26 | S3 | D2 "con las dos rutas resueltas" | Planted `.git` directory with `modules` linked to the real one: resolving `<git dir>/modules` contains the module dir (measured `True`); the prototype resolves only the git dir and refuses | A reading of the sentence accepts the attack; the planned 15-layout test would catch it | "The module git dir and the root's git dir are resolved; `modules` is appended to the second without resolving it" |
| RV-63-27 | S2 | Abort criterion 1 | Refusals made by design (embedded nested, a root below its repository, once that test is inverted) are valid Git configurations that are not among the accepted 15, so they meet the criterion. It reverts S-01 and S-02 only: `hooks/host_git.py` stays with no invoker (`RA-16`), and S-08, I-01 and I-02 sit on top of S-01 in `install.py` | The criterion fires on intended behavior and leaves a partial revert | "If the S-09 check refuses a layout D2 says it accepts: S-09, S-02 and the call added by S-01 are reverted, and `KI-062-39` returns to the human" |
| RV-63-28 | S3 | D7 | `requirements*` as name start leaves `dev-requirements.txt` and `test-requirements.txt` on the current rule; a name followed by a `--` option is not matched | Bare names and extras still pass silently in common files | Basename holds `requirements`; accept a `--` option after the name |
| RV-63-29 | S3 | D2 "host anidado rechazado" | Nested host with `.git` = `gitdir: ../.git` (the parent's git dir): prototype accept; no planted program ran | A nested host passes with one written file | State the case in D2 and S-07, or require the git dir to be the one whose `modules/` holds the module at the root's own relative path |

Verified as stated: 38 unit rows and 32 dispatches against the assignment tables; `rg` of D3 gives 10 lines at base; `v2\.3\.0` gives 7 lines; the prototype prints 9 accepted and 6 refused layouts; the order S-09, S-01, S-02 and S-03, S-08 matches the dependencies. Costs of S-08 (66204), S-09 (15109) and H-07 (2798) match their groups in `config/unit_cost_estimates.json`.

### Round record

| Command | Exit |
| :--- | :--- |
| `python3 scripts/check_task_scope.py --current-sprint` | 0 |
| `python3 scripts/check_sprint_refs.py --current-sprint` | 0 |

**Round result**: opened RV-63-19 (S0), RV-63-20 (S0), RV-63-21 (S0), RV-63-22 (S1), RV-63-23 (S1), RV-63-24 (S2), RV-63-25 (S1), RV-63-26 (S3), RV-63-27 (S2), RV-63-28 (S3), RV-63-29 (S3); highest S0; next round 3

## Audit round 3

Scope: clause (a) of the "Phase 4.3 round loop": `git diff ebe8e39b HEAD` over `IMPLEMENTATION_PLAN.md`, `agent_assignment.md` and `skill_assignment.md`.
Fixtures ran under `$TMPDIR` with `GIT_CONFIG_GLOBAL=/dev/null` unless stated, git 2.54.0, and on a local clone of this repository holding a throwaway implementation of S-09 and S-02 (the prototype's `isolated()` as `hooks/git_data.py`, every git call of `on_commit.py` routed through it) and of S-08. A live sandboxed session, the `safe.directory` case and a repository owned by another user were not measured.

### Round 2 dispositions

| Id | State | Evidence |
| :--- | :--- | :--- |
| RV-63-19 | closed | `isolate_test.py` exit 0: "trailing space", control ran, isolated did not run |
| RV-63-20 | closed | Same run: "bare layout at the root", isolated did not run |
| RV-63-21 | closed | Same run: "planted commondir", isolated did not run |
| RV-63-22 | moot | Nested hosts stay allowed. On the clone, `tests/test_template_sandbox.py` fails only on the RV-63-32 defect and passes with its change |
| RV-63-23 | moot | D2 no longer distinguishes host, nucleus or a directory without `.agents` |
| RV-63-24 | moot | No program judges an embedded clone under the new D2 |
| RV-63-25 | closed | On the clone, a `_write_json` that keeps the writability refusal and converts `Refused`: 504 passed, 2 skipped, 1 failed (the census the row names) |
| RV-63-26 | moot | The sentence left D2 |
| RV-63-27 | closed | Abort criterion 1 no longer refers to accepted layouts and reverts S-02 and S-09. New gap: RV-63-34 |
| RV-63-28 | closed | D7 takes `requirements` anywhere in the name and accepts a `--` option |
| RV-63-29 | moot | A nested host is allowed by design; no planted program runs through the isolated environment |

No route was found by which a program runs: not through the isolated queries in the prototype's six attacks, nor through the two `rev-parse` discovery calls with a promisor remote, `core.sshCommand`, `core.fsmonitor` and a `HEAD` naming a missing object (with inherited `GIT_*` variables unset: an object read runs the planted program, the two calls do not).

### New findings

| Id | Severity | Place | Evidence | Consequence | Proposed change |
| :--- | :--- | :--- | :--- | :--- | :--- |
| RV-63-30 | S0 | D2, S-09: the temporary git dir drops `core.precomposeUnicode` and `git init` writes `true` on macOS | Repository with `core.precomposeUnicode=false`, staged file with an NFD name holding a secret assignment. `python3 -I hooks/on_commit.py` at HEAD: exit 2. With S-02: exit 0. Isolated `ls-files` returns nothing for the name and `show :0:<name>` exits 128, so `_has_staged_blob` answers "no content". With `true` in the repository the hook at HEAD also exits 0 | The secret scan passes a staged secret that today's hook refuses (and the `true` case is an existing hole that S-09 keeps) | The isolated environment sets `core.precomposeUnicode=false` (second `GIT_CONFIG_*` pair): the hook only passes back names git printed. Measured with it: exit 2 in both cases. Add both to the S-09 and S-02 tests |
| RV-63-31 | S0 (suspected in a live sandbox) | D2, S-09: `rev-parse` output split by line, as in the prototype D2 cites | `core.worktree` = an existing directory path that embeds line feeds followed by the git dir, common dir and index of another repository. Secret staged in the real index: hook at HEAD exit 2; with S-02 exit 0; `git commit` then exit 0 and the file is committed. Whether the sandbox lets the agent write `.git/config` is not measured | The hook inspects an index the agent chose, not the one git commits | D2 and S-09: one `rev-parse` call per value, strip one trailing line feed, refuse a value that still holds one. Measured: exit 2. Add to the tests and S-07 |
| RV-63-32 | S1 | D2 "con copia del índice y de `HEAD`" | No ref exists in the temporary git dir. `HEAD` copied: `diff --cached --name-only` lists every file of the index, not only `a.txt`. `HEAD` written as a commit id (prototype): `symbolic-ref` exits 1, `audit_task_scope_precondition` passes; `test_code_craft_gates.py::test_message_file_refuses_sprint_commit_outside_dir_without_scope` and `test_template_sandbox.py::test_commit_gate_without_task_scope_blocks_from_a_subdirectory` fail. With a global `init.defaultRefFormat=reftable` the written `HEAD` file is ignored and every file is listed | As written the design either diffs against an empty tree or silently disables the task-scope gate | D2 and S-09: the temporary git dir holds the symbolic `HEAD` and that one branch with its commit id (detached: the id), written with `git symbolic-ref` and `git update-ref`, and is created with `GIT_DEFAULT_REF_FORMAT=files`. Add `symbolic-ref` (branch, detached, unborn) to the compared commands. Measured: `symbolic-ref` same in the three, both tests pass |
| RV-63-33 | S1 | S-09 and S-02 companions | On the clone, `tests/test_hook_writes.py::test_hook_writes_go_through_the_helper_or_are_reviewed` fails: `hooks/git_data.py` writes (`write_text`, `copyfile`, `TemporaryDirectory`) are reached from `on_commit.py` and are not in `REVIEWED`. S-09 and S-02 do not name it | `make verify` fails after S-02 | S-02 names `tests/test_hook_writes.py` as companion (census entries for `hooks/git_data.py`; `safe_write` does not apply, the writes go to a private temporary directory) |
| RV-63-34 | S2 | D2, abort criterion 1, S-09 "y un clon parcial" | Sparse partial clone (`--filter=blob:none`): `show :0:sub/c.txt` on a blob not downloaded exits 128 isolated (`bad object`), and plain git returns it by fetching. Also different by design: `submodule.lib.ignore=all` (isolated lists `lib`) and `info/grafts` (ignored) | The criterion reverts S-02 and S-09 for behavior the design requires: it cannot lazy-fetch without obeying the repository configuration | D2 states that a blob absent from a partial clone refuses the commit and that local ignore settings and grafts are not read; abort criterion 1 excepts those three cases |
| RV-63-35 | S2 | `skill_assignment.md`, the two "Candidate" rows edited in this diff | The quoted `grep -cE` commands give 18 (row says 17) and 5 (row says 6, and `S-0[1-6]` does not count S-08 or S-09) | Evidence cells that do not reproduce | Write 18 and 5, or widen the second pattern to `S-0[2-689]` and state its measured count |
| RV-63-36 | S3 | S-08 "adapta `tests/test_install_permission.py` y `tests/test_install_with_env_render.py`" | Both pass unchanged on the clone when the writability refusal is kept | The words invite weakening two tests that pin that refusal | "`tests/test_install_permission.py` and `tests/test_install_with_env_render.py` pass without edits" |

With the changes of RV-63-31 and RV-63-32 and the pair of RV-63-30 applied to the clone, `tests/test_on_commit.py`, `test_code_craft_gates.py`, `test_template_sandbox.py` and `test_hook_writes.py` give 513 passed, 8 failed: seven remediation-chain tests of `test_on_commit.py` that stub `subprocess.run` (the paired test of S-02) and the census of RV-63-33.

Verified as stated: 37 unit rows, assignee counts 20, 11, 2, 2, 2 (`git diff ebe8e39b HEAD` over `agent_assignment.md` and the Work table above); `isolate_test.py` prints 9 equal layouts and 6 attacks not run.

### Round record

| Command | Exit |
| :--- | :--- |
| `python3 /private/tmp/claude-501/s/093547756932/scratchpad/isolate_test.py` | 0 |
| `pytest` of the four files above on the clone, with the changes applied | 1 |
| `python3 scripts/check_task_scope.py --current-sprint` | 0 |
| `python3 scripts/check_sprint_refs.py --current-sprint` | 0 |

This is the third consecutive round that opens an `S0`-`S2`: clause (c) of the round loop stops it until a `**Human decision**:` line with `re-plan` exists.

**Round result**: opened RV-63-30 (S0), RV-63-31 (S0), RV-63-32 (S1), RV-63-33 (S1), RV-63-34 (S2), RV-63-35 (S2), RV-63-36 (S3); highest S0; next re-plan with human

**Human decision**: 2026-12-26; re-plan

The human chose to correct RV-63-30 to RV-63-36 in the plan and to run round 4. If round 4 opens an `S0`-`S2` in D2, S-02 or S-09, those two units leave this sprint for one of their own.

## Audit round 4

Scope: clause (a) of the "Phase 4.3 round loop": `git diff 68f4cd4a HEAD -- docs/sprints/063-core-pipeline/` (four files, 17 insertions, 9 deletions).
Fixtures ran under `$TMPDIR` with inherited `GIT_*` variables unset, git 2.54.0, and on a local clone of this repository holding a throwaway implementation of S-09 and S-02: the prototype's `isolated()` as `hooks/git_data.py`, entered once after the `git commit` recognition in `_run_gates`, its environment passed to every git call of `on_commit.py` and to `check_remediation_chain.py`, not to `submodule_purity.py`. Not measured: a live sandboxed session, the `safe.directory` case, a repository owned by another user, a global `core.fsmonitor=true` daemon, `make verify` on the clone, and a new implementation of S-08.

### Round 3 dispositions

| Id | State | Evidence |
| :--- | :--- | :--- |
| RV-63-30 | closed | Real hook, `core.precomposeUnicode=true`, NFD name with a secret: HEAD exit 0, clone exit 2; with `false` both exit 2. The prototype reads the content with both values |
| RV-63-31 | closed | Real hook with the line-feed `core.worktree`: HEAD exit 2, clone exit 2; the prototype refuses ("a repository path holds a line feed") |
| RV-63-32 | closed | Prototype: 14 layouts same output, `symbolic-ref` included, global reftable default included. On the clone `tests/test_code_craft_gates.py` and `tests/test_template_sandbox.py` have no failure |
| RV-63-33 | closed | S-02 names the census. On the clone `test_hook_writes_go_through_the_helper_or_are_reviewed` is the one failure outside `tests/test_on_commit.py` |
| RV-63-34 | closed | D2 declares the three cases and abort criterion 1 excepts them. The same family with other cases: RV-63-37 |
| RV-63-35 | closed | The `grep -cE` commands give 18 and 7, as written |
| RV-63-36 | closed | The S-08 row says both files pass without edits (round 3 measured it; `git diff 68f4cd4a HEAD` shows the sentence) |

Measured with the changes of the diff:

- No program chosen by the repository ran in the clone's full hook run (`core.fsmonitor`, `diff.external`, `textconv`, `filter.process`, `core.hooksPath` and others planted; `fix(` commit, so `check_remediation_chain.py` ran too). Control, the hook at HEAD: the program ran.
- Native `pre-commit` with the clone's hook refused a secret under `git commit -a`, `commit <path>`, `commit -i <path>`, `--amend`, a split index, a linked worktree and a subdirectory; two secret-free commits passed. No route was found by which the hook inspects something other than what `git commit` commits.

### New findings

| Id | Severity | Place | Evidence | Consequence | Proposed change |
| :--- | :--- | :--- | :--- | :--- | :--- |
| RV-63-37 | S2 | D2 "Tres diferencias con git son del diseño", abort criterion 1 (S-09, S-02) | Isolated and plain output of the hook's own commands differ with: `diff.renames=false` (`diff --cached --name-only`), `.git/info/attributes` `-diff` and `core.quotePath=false` (`diff -U0` of `check_remediation_chain.py`), a `refs/replace` entry (`diff --cached --raw`, `rev-list`, `diff -U0`). A global `includeIf "gitdir:..."` is not applied to the temporary git dir (plain `diff.renames` = `false`, isolated unset) | The sentence is false and the criterion reverts S-09 and S-02 for behavior the design has on purpose. Repeat of the RV-63-34 family, so a longer list is not the fix (`fail_closed_claims`) | D2: "the isolated queries read no repository setting, no ref outside the current branch and no global `includeIf gitdir:`, so their output can differ from git's". Abort criterion 1: the hook lists other paths (`diff --cached --name-only --no-renames`) or reads other blob content (`show :0:`, `cat-file`) than the index `git commit` commits, or a planted program runs |
| RV-63-38 | S2 | D2, S-09: the calls that write the temporary directory | Global `core.hooksPath=.githooks` (relative), `.githooks/reference-transaction` in the work tree. Control, plain `git update-ref`: ran. Isolated setup with `cwd` at the temporary directory, as in the prototype: not run. Same setup with `cwd` left at the repository root: ran. With `core.hooksPath=/dev/null` in the environment: not run | Neither D2 nor a planned S-09 test requires the property that keeps `update-ref` from running a work-tree file. An implementation without it runs that file from the `PreToolUse` hook, outside the sandbox (S0 in that implementation; the tree and the cited prototype do not have it) | S-09 adds a third `GIT_CONFIG_*` pair, `core.hooksPath=/dev/null`, and `tests/test_git_data.py` covers the relative global `hooksPath`; D2 names it |
| RV-63-39 | S3 | S-02 "adapta ... los siete tests de la cadena de remediación" | On the clone (isolation entered at gate entry) the seven pass unchanged, and six cases of `test_pre_commit_hook_exits_2_when_git_fails` fail on the refusal text. With the text `Cannot list the staged files` kept: `-k "when_git_fails or chain"` 19 passed. Which set fails depends on where the isolation is entered | The row predicts one implementation | "adapts in that file the tests that the isolation breaks, without removing an assertion; a failure of `hooks/git_data.py` keeps the text `Cannot list the staged files`" |

The human decision of 2026-12-26 above applies: this round opens `S2` findings in D2 (RV-63-37, RV-63-38), so S-09 and S-02 leave this sprint. The plan is not edited by this round. When it is: the two rows leave the Work tables (37 units to 35, 81313 `fresh` tokens less), the ordering "S-02 before I-05 and I-06" drops, the S-07, Tests, D2 and abort criterion 1 texts that name the two units change, and `KI-062-39` stays open.

Cell by cell: the D2 check cell reproduces (14 layouts, 2 NFD, 1 line feed, 6 attacks; 119 ms here against 114 ms written). The Tests rows for the NFD name, the line feed, the branch and the nested host reproduce. The Verification rows with `rg` and `wc -c` give their recorded `Dry run` values; `audit_plan.py` exits 0. Mechanisms agrees with S-09; the diff did not change Out of scope or Verification. The corrected counts in both assignment files reproduce.

### Round record

| Command | Exit |
| :--- | :--- |
| `python3 /private/tmp/claude-501/s/093547756932/scratchpad/isolate_test4.py` | 0 |
| `pytest` of `test_on_commit.py`, `test_code_craft_gates.py`, `test_template_sandbox.py`, `test_hook_writes.py` on the clone (514 passed, 7 failed) | 1 |
| `pytest tests/test_on_commit.py -k "when_git_fails or chain"` on the clone, refusal text kept (19 passed) | 0 |
| `python3 skills/token-saver-auditor/scripts/audit_plan.py docs/sprints/063-core-pipeline/IMPLEMENTATION_PLAN.md` | 0 |
| `python3 scripts/check_task_scope.py --current-sprint` | 0 |
| `python3 scripts/check_sprint_refs.py --current-sprint` | 0 |

**Round result**: opened RV-63-37 (S2), RV-63-38 (S2), RV-63-39 (S3); highest S2; next round 5

## Audit round 5

Scope: clause (a) of the "Phase 4.3 round loop": `git diff db66399f HEAD -- docs/sprints/063-core-pipeline/` (`git diff --stat`: five files, 211 insertions, 48 deletions; `COMMIT_HOOK_ISOLATION_DRAFT.md` is new).
Fixtures ran under `$TMPDIR` with inherited `GIT_*` variables unset, git 2.54.0, and a copy of `hooks/`, `scripts/` and `config/` at `HEAD` for the runs of the commit hook. Not measured: a live sandboxed session (whether the agent can write the files of each route), the `safe.directory` case, a repository owned by another user, a global `core.fsmonitor=true` daemon, and `make verify`.

### Round 4 dispositions

| Id | State | Evidence |
| :--- | :--- | :--- |
| RV-63-37 | moot | `git diff db66399f HEAD` removes S-09, S-02, the D2 sentence on three differences and the old abort criterion 1. The draft states the wider sentence and the proposed abort criterion |
| RV-63-38 | moot | No unit of the sprint writes a temporary git dir. Draft rule 4 names `core.hooksPath=/dev/null`; the prototype extracted from the draft exits 0 (`RESULT OK`), and without that pair it reports `isolated ran=True` and `RESULT FAIL` |
| RV-63-39 | moot | The S-02 row left the plan. Draft rule 6 keeps the text `Cannot list the staged files`, and its Work row adapts the tests without removing an assertion |

Verified as stated: 35 rows with the same ids in the plan and in the Work table; N 2, S 6, H 7, I 7, P 9, A 2, C 2; assignees 18, 11, 2, 2, 2; 29 dispatches (K-0 to K-3 hold 10 units); segments 138004, 201760, 208256, 158913, 236304 and total 943237, with 339764 from N-01 to S-07; the `grep -cE` counts of `skill_assignment.md` (16, 5, 3, 11) and the `code` count of `agent_assignment.md` (16). Abort criterion 2 is cited where the MCP binary criterion is meant. I-03, I-05 and I-06 have no remaining dependency on a removed unit (D7 and the three rows read staged content through the current hook and `check_remediation_chain.py`; I-05 stays before I-06), and S-07 is still the last unit of block S. `graph_query.py dependents hooks/on_commit.py` gives the four files of the I-05 row. The D2 check exits 1 at `6889f52f` and at `HEAD`, and prints 1 on the heading `## Appendix — Sprint 066, proposed`. The draft's prototype gives 14 layouts with the same output, both NFD reads, the line feed refused and seven attacks not run; 122 ms here against 124 ms written. `verify_references.py`, `check_absolute_paths.py`, `check_host_terms.py`, `audit_plan.py`, `check_forge_ladder.py`, `check_gate_log.py`, `check_readme_counts.py` and `map_workflows.py --check` exit 0 with the draft in the sprint folder, and its name follows `RA-06`.

### New findings

| Id | Severity | Place | Evidence | Consequence | Proposed change |
| :--- | :--- | :--- | :--- | :--- | :--- |
| RV-63-40 | S0 | Plan: the removed S-02 and its Tests row "nombre NFD" have no destination | Hook at `HEAD`, a file whose name is already NFD in `HEAD`, `core.precomposeUnicode=true` (the `git init` default on macOS), a secret assignment added and staged with `git add -u`: exit 0, and `git commit` records the secret. Same with `git -c core.precomposeUnicode=false add -A`. Control with an ASCII name: exit 2. This is the existing hole that RV-63-30 noted; it is not `KI-062-39`. Not an `escape`: this diff introduces the omission | The secret scan is bypassed, and no unit, KI, exclusion row or appendix records it; C-01 writes appendix 066 with `KI-062-39` only. The recorded exceptions to "an `S0` blocks the deployment" do not cover it | Human decides: (a) a unit on `hooks/on_commit.py` before I-05 that sets `core.precomposeUnicode=false` on its git calls, with this case in `tests/test_on_commit.py` (measured with that pair in the hook's environment: exit 2); or (b) a KI of its own with destination, named in D2, "Out of scope", C-01 and C-02 |
| RV-63-41 | S1 | Draft "Defect" ("a host whose root is below the top of its repository"); plan "Out of scope" row `KI-062-39` ("en un host anidado"); D2 carries no other scope | Hook at `HEAD`, host at the top of its repository: with a planted `.git/commondir` exit 0 and the program ran; with `.git/HEAD` removed and a bare layout at the root exit 0 and the program ran. RV-63-20 and RV-63-21 recorded both ("Not limited to nested hosts") | The statement is false. A plan of 066 that follows it, for example by refusing the nested layout in `install.py` (appendix 063 row 9), leaves ordinary hosts open. The exception that lets `KI-062-39` ship was recorded for the nested layout | Draft "Defect", the plan "Out of scope" row, D2 and the C-01 row state both reaches: nested host (planted `.git`) and ordinary host (planted `commondir`, or bare layout at the root). The human is told of the wider reach at Phase 5 |
| RV-63-42 | S2 | Plan row C-02 ("estado de los diez KI que este sprint trata, con el commit que cierra cada uno") | The ten are rows 5 to 14 of appendix 063; row 9 is `KI-062-39`, which D2 moves to appendix 066 and leaves open | No commit closes it, so the row cannot be done as written, or it records an open `S0` as closed | "Estado de los diez KI de las filas 5 a 14: nueve con su commit, y `KI-062-39` abierto con destino apéndice 066" |
| RV-63-43 | S3 | Draft text | "Findings RV-63-1, RV-63-2 and RV-63-19 to RV-63-21 record six routes": five ids, the sixth is the planted `.git` file of `KI-062-39` itself. "Sprint 063 audited this design in rounds 1 to 4": rounds 1 and 2 audited the design that judged `.git`. "It writes only beside itself": `isolated()` uses `tempfile.TemporaryDirectory()`, outside that directory. Its Work table no longer names the partial-clone case that the S-09 row tested | Wording | Correct the four sentences |
| RV-63-44 | S3 | Plan "Out of scope", `submodule_purity.py` row; "Documentary impact" | The row sends those calls to appendix 066, while the C-01 row writes only `KI-062-39` and draft rule 5 leaves `submodule_purity.py` unchanged. "Documentary impact" does not list `COMMIT_HOOK_ISOLATION_DRAFT.md` | A destination that no unit writes; an incomplete table | Add the calls to the C-01 row or drop "Apéndice 066"; add the draft to the table |

### Round record

| Command | Exit |
| :--- | :--- |
| `python3 -I` on the prototype extracted from the draft | 0 |
| `python3 skills/token-saver-auditor/scripts/audit_plan.py --current-sprint` | 0 |
| `python3 scripts/check_task_scope.py --current-sprint` | 0 |
| `python3 scripts/check_sprint_refs.py --current-sprint` | 0 |

This is the second consecutive round that opens an `S0`-`S2` since the `re-plan` decision of 2026-12-26, so clause (c) does not stop the loop yet.

**Round result**: opened RV-63-40 (S0), RV-63-41 (S1), RV-63-42 (S2), RV-63-43 (S3), RV-63-44 (S3); highest S0; next round 6

Human answer to RV-63-40 (2026-12-26): option (a), a unit in this sprint. It is S-10, placed in block S.

## Audit round 6

Scope: clause (a) of the "Phase 4.3 round loop": `git diff 355781b8 HEAD -- docs/sprints/063-core-pipeline/` (`git diff --stat`: six files, 46 insertions, 28 deletions).
Fixtures ran under `$TMPDIR` with inherited `GIT_*` variables unset, git 2.54.0, and on local clones of this repository: one unmodified, one with S-10 as the plan describes it (`git diff --stat`: `hooks/on_commit.py`, seven calls). `git diff --stat 6889f52f HEAD -- hooks scripts tests` is empty. Not measured: a live sandboxed session (whether the agent can run `git replace` there), a git build without `core.precomposeUnicode` (Linux, the CI runner), the I-03 implementation itself, the draft prototype (its code is not in this diff) and `make verify`.

### Round 5 dispositions

| Id | State | Evidence |
| :--- | :--- | :--- |
| RV-63-40 | closed | S-10 carries it. On the clone with S-10, a staged secret is refused by the `PreToolUse` payload and by native `pre-commit` for: NFD and NFC names, both values of `core.precomposeUnicode`, an NFD directory, a rename, an NFD subdirectory as current directory, an inherited `true` through `GIT_CONFIG_PARAMETERS` and `GIT_CONFIG_COUNT`, and eleven other configuration values; a non-UTF-8 index name is refused too. At `HEAD` the NFD name already in `HEAD` with value `true` passes (exit 0). Secret-free commits of NFD and NFC files and skills pass. A route outside configuration and name forms stays open: RV-63-45 |
| RV-63-41 | closed | `git diff 355781b8 HEAD`: the draft "Defect" table, D2, "Out of scope", Context item 1 and the C-01 row state the nested and the ordinary host |
| RV-63-42 | closed | The C-02 row names nine KI with their commit and `KI-062-39` open with destination 066 |
| RV-63-43 | closed | The four sentences changed: the route count is gone, rounds 3 and 4 are named, the prototype states where it writes, and the Work row names the partial-clone case |
| RV-63-44 | closed | The C-01 row writes a row for the `submodule_purity.py` calls and "Documentary impact" lists the draft |

D13 and S-10 by measurement: `tests/test_on_commit.py`, `test_code_craft_gates.py`, `test_template_sandbox.py` and `test_hook_writes.py`, in parallel processes, pass on the unmodified clone (411, 24, 58, 28). With S-10 the only failures are `test_a_failing_index_query_still_audits_the_skill` and `test_a_failing_blob_read_does_not_pass_the_skill`, both from a stub that matches `args[:2]`. A third stub of that shape passes without testing (RV-63-46). The `git -c` override of `GIT_CONFIG_COUNT`, which D13 gives to reject that route, reproduces.

The new Tests rows: the NFD secret row reproduces (value `true` exit 0; value `false` and ASCII name exit 2). The I-03 command reproduces (`true` exit 128 `no such path`; `false` exit 0); see RV-63-50.

Recomputed and verified: 36 rows with the same ids in the plan and the Work table; N 2, S 7, H 7, I 7, P 9, A 2, C 2; assignees 19, 11, 2, 2, 2; 30 dispatches; segments 204208, 201760, 208256, 158913, 236304, total 1009441, N-01 to S-07 405968; `Est. cost` 66204 is `modify/script/high`; serial order `hooks/on_commit.py` S-10, I-05, I-06; the `code` count 17 and the `grep -cE` count 17; `prev-code` 17, 73, 65, 7, 27; "seven calls" in S-10. Outside this diff: the row "Edit a governance or documentation file" of `skill_assignment.md` states 11 and its command gives 15, the same at `355781b8`.

### New findings

| Id | Severity | Place | Evidence | Consequence | Proposed change |
| :--- | :--- | :--- | :--- | :--- | :--- |
| RV-63-45 | S0 (`escape`: round 4 recorded `refs/replace` as a listing difference in RV-63-37 and did not run the secret scan with it) | D13, S-10: the calls fix name conversion and keep object replacement | Staged secret, then `git replace <staged blob> <HEAD blob>`. At `HEAD` and on the S-10 clone: `PreToolUse` exit 0, native `pre-commit` commits, and `git --no-replace-objects show HEAD:a.py` holds the secret. With `--no-replace-objects` added to the same seven calls: exit 2, commit refused; the four test files give the same two failures as S-10 alone | The secret scan reads the replacement, not what `git commit` records. Published in the current hook; no unit, KI or exclusion records it | S-10 adds `--no-replace-objects` to each call, with this case in `tests/test_on_commit.py`, and D13 and a KI record it. Else the human gives it a KI with destination |
| RV-63-46 | S2 | S-10 row "adapta en ese archivo los dos tests que reconocen la llamada por la posición" | There are three such stubs. `test_a_failing_index_entry_query_is_refused` (`args[:2] == ["git", "ls-files"]`) passes on the S-10 clone because the stub no longer matches. Mutation that lets a failing index query pass the file: that test fails on the unmodified clone and passes with S-10 | The guard of the fail-closed branch of `_blob_unless_absent` stops testing and the row does not ask to adapt it | "los tres tests", and the done criterion is that each stub is reached |
| RV-63-47 | S2 | Plan, Context item 1: "Dos `S0` están publicados en `v4.45.0`" (line edited by this diff) | D13 and RV-63-40 add `KI-063-1`, an `S0` published in `v4.45.0`; RV-63-45 is another | The text the human reads at Phase 5 undercounts the published `S0` defects and does not name `KI-063-1` | State the measured count and name `KI-063-1` with S-10 |
| RV-63-48 | S3 | D13 "el hook solo devuelve a git nombres que git imprimió" | `_resolve_indexed` builds a path from the content of a symlink blob and passes it to `_index_modes` and `_staged_blob`. A `SKILL.md` link whose target form differs from the index name is refused before and after S-10 | The sentence is false; no commit changes outcome | "...los nombres de archivo que git imprimió; el destino de un enlace se compara byte a byte" |
| RV-63-49 | S3 | S-10 and I-03 NFD tests; `.github/workflows/ci.yml` runs on `ubuntu-latest` | git applies `core.precomposeUnicode` on macOS only (not measured here on Linux) | The two tests can fail only on macOS, so CI does not guard the option | S-10 also asserts that every git call of the hook carries the options, independent of the platform |
| RV-63-50 | S3 | Tests row "La cadena de remediación lee un archivo de nombre NFD (I-03)" | The cell records a `git blame` command. The current script on a fixture with one chain through an NFD name prints `chains: 0`, exit 0; with `core.quotePath=false` it exits 2 (`no such path`) | "Observed at base" records git, not the mechanism | Add the script output to the cell |

### Round record

| Command | Exit |
| :--- | :--- |
| `bash /private/tmp/claude-501/s/093547756932/scratchpad/nfd.sh` (2 failed, 519 passed inside) | 0 |
| `python3 /private/tmp/claude-501/s/093547756932/scratchpad/r6_scan.py <clones>` | 0 |
| `pytest` of the four files on the unmodified clone | 0 |
| `pytest` of the four files on the S-10 clone | 1 |
| `python3 scripts/check_task_scope.py --current-sprint` | 0 |
| `python3 scripts/check_sprint_refs.py --current-sprint` | 0 |

This is the third consecutive round that opens an `S0`-`S2` since the `re-plan` decision of 2026-12-26: clause (c) of the round loop stops it until a new `**Human decision**:` line with `re-plan` exists.

**Round result**: opened RV-63-45 (S0), RV-63-46 (S2), RV-63-47 (S2), RV-63-48 (S3), RV-63-49 (S3), RV-63-50 (S3); highest S0; next re-plan with human

**Human decision**: 2026-12-26; re-plan

The human chose to widen S-10 with RV-63-45 and to set the limit of D14: from round 7, a defect of `hooks/on_commit.py` that exists at the base and that no plan row introduces or claims to close gets a KI with destination appendix 066 and does not hold the loop. It is measured and recorded with its severity in a table of its own, and the human reads the whole list before approving.

## Audit round 7

Scope: clause (a) of the "Phase 4.3 round loop": `git diff d901b1ad HEAD -- docs/sprints/063-core-pipeline/` (`git diff --stat`: five files, 25 insertions, 16 deletions), plus the siblings of the round 6 fix.
Fixtures ran under `$TMPDIR` with inherited `GIT_*` variables unset and `GIT_CONFIG_GLOBAL=/dev/null`, git 2.54.0, on two local clones (one unmodified, one with S-10 as the row describes it, seven calls) and on `git archive 6889f52f` of `hooks/`, `scripts/` and `config/`. `git diff --stat 6889f52f HEAD -- hooks scripts tests` is empty. Not measured: a live sandboxed session, git on Linux or Windows (the CI runner is `ubuntu-latest`), `make verify`, and `git push` under the Claude Code `permissions.deny` list.

### Round 6 dispositions

| Id | State | Evidence |
| :--- | :--- | :--- |
| RV-63-45 | closed | D13 and S-10 add `--no-replace-objects`. With S-10, a replaced blob, a replaced `HEAD` commit and a replaced `HEAD` tree are refused by the `PreToolUse` payload (exit 2) and by native `pre-commit` (no commit); at base the payload exits 0 in the three, and the replaced blob is committed. Secret-free commits pass in both forms (unborn branch, new NFD file, `commit -a`, rename, delete, NFD skill, grafted history, unrelated replace ref) |
| RV-63-46 | closed | The S-10 row names three tests and requires each stub to be reached. With the three adapted that way: 3 passed; a mutation that lets a failing index entry query pass the file then fails `test_a_failing_index_entry_query_is_refused` |
| RV-63-47 | closed | Context item 1 counts five and names `KI-063-1` and `KI-063-2`. The new total: RV-63-52 |
| RV-63-48 | closed | `git diff d901b1ad HEAD`: D13 limits the claim to file names and says a link target is compared byte for byte |
| RV-63-49 | closed | The S-10 and I-03 rows require an assertion, independent of the platform, that the git calls carry both options |
| RV-63-50 | closed | The Tests cell records the script output. Reproduced: value `true`, chain through an NFD name, `chains: 0`, exit 0; `git blame` exit 128 with `true` and 0 with `false` |

D13 and S-10 by measurement: `tests/test_on_commit.py`, `test_code_craft_gates.py`, `test_template_sandbox.py` and `test_hook_writes.py`, in parallel processes, pass on the unmodified clone (411, 24, 58, 28). With S-10 the only failures are `test_a_failing_index_query_still_audits_the_skill` and `test_a_failing_blob_read_does_not_pass_the_skill`; the third test of the row passes without testing, as the row's reached check covers. NFD name with `core.precomposeUnicode=true`: exit 0 at base, exit 2 and no commit with S-10; `false` and an ASCII name: refused in both.

I-03: a throwaway version with `-z` names and both options reports `chains: 1` for a plain name, a space, an accent, a quote and an NFD name with value `true`. At base the script gives `chains: 0` for the last three and exit 2 for the space.

Recomputed: the two S-10 Tests rows and their controls; "seven calls"; the `grep -cE` counts 15 (documents) and 17 (`code`); D14 and the C-01 row agree with each other.

### New findings

| Id | Severity | Place | Evidence | Consequence | Proposed change |
| :--- | :--- | :--- | :--- | :--- | :--- |
| RV-63-51 | S0 (`escape`: round 6 measured `git replace` against `on_commit.py` only) | `hooks/on_push.py` `ref_update_allowed`; D13 closes the family in one of the two gates that it reaches | Base hook, rewritten history: exit 1. After `git replace --graft <local> <remote>`: exit 0, and `git push --force` to a local bare remote rewrites `main` (exit 0). A `.git/info/grafts` line does the same with `--no-replace-objects`; with `GIT_GRAFT_FILE=/dev/null` added, exit 1. Published since before the base; no unit, KI or exclusion records it | The native force-push guard is bypassed. D14 does not route it: the file is not `hooks/on_commit.py` | Human decides: a unit on `hooks/on_push.py` (`git --no-replace-objects merge-base` with `GIT_GRAFT_FILE=/dev/null`, both cases in `tests/test_on_push.py`), or a KI with destination named in "Out of scope" and C-01 |
| RV-63-52 | S2 (second occurrence of the RV-63-47 family) | Context item 1 "Cinco defectos `S0` están publicados"; "Al terminar ... los dos huecos del control de secretos" | RV-63-51 and the routed `KI-063-3` and `KI-063-4` are three more `S0` defects published at base | The text the human reads at Phase 5 states a total that is false | Narrow the claim in place of a longer list: "cinco `S0` que este sprint trata; los demás que midió la auditoría están en `task_scope.md` y en el apéndice 066", and "los dos huecos que nombra S-10" |
| RV-63-53 | S3 | `skill_assignment.md`, row "Edit a governance or documentation file" | The count is now 15 and the command gives 15, but the Units cell lists 11; the other four matches are H-07, P-07, P-08 and P-09 | The evidence does not match its units, unlike the `code` row (17 and 17) | Add the four ids to the Units cell |
| RV-63-54 | S3 | Plan row C-01 | "el enlace a `COMMIT_HOOK_ISOLATION_DRAFT.md` una fila para las llamadas": the diff dropped " y" and put no comma | Wording | "..., una fila para las llamadas ... y una por cada KI que derive D14" |
| RV-63-55 | S3 | D14 | It excepts clause (b) of the "Phase 4.3 round loop" without naming it, and it keeps the `S0` deployment block but says nothing of a routed `S1`, which `rules/qa_and_testing.md` section 4 says is fixed before merge. The human set the limit, and no `S1` is routed this round | A later routed `S1` has two readings | D14 names the excepted clause and states that a routed `S1` needs the human's decision before merge |

### Routed to appendix 066

Each entry meets D14: the file is `hooks/on_commit.py`, the measurement ran on `git archive 6889f52f`, no plan row changes the code at fault (S-10 changes git calls, I-05 and I-06 the dependency audit), and no row claims to close it. These are the two found by reading the secret scan; the round did not search the whole hook for base defects. None of these ids counts in the round result line.

| KI | Severity | Defect | Measurement (`PreToolUse` payload, one staged file) | Why it does not count |
| :--- | :--- | :--- | :--- | :--- |
| KI-063-3 | S0 | The secret patterns miss common literal assignments | `const apiKey = "<key>";` (`.js`), `export API_KEY=<key>` (`.sh`), `"api_key": "<key>"` (`.json`), a Python dict entry `"api_key": "<key>",` and `self.password = "<key>"`: exit 0 each. Control `api_key = "<key>"` (`.py`): exit 2 | D14: base defect of the patterns |
| KI-063-4 | S0 | The forbidden-file names are case-sensitive | `server.PEM`, `id.KEY` and `Secrets.JSON`: exit 0. Controls `server.pem` and `secrets.json`: exit 2 | D14: base defect of `is_forbidden_secret_file` |

### Round record

| Command | Exit |
| :--- | :--- |
| `bash /private/tmp/claude-501/s/093547756932/scratchpad/s10.sh` (2 failed, 519 passed inside) | 0 |
| `bash $TMPDIR/r7.sh` (native `pre-commit`, replace and legitimate cases) | 0 |
| `bash $TMPDIR/r7b.sh` (routed cases and `on_push.py`) | 0 |
| `bash $TMPDIR/r7c.sh` (I-03 and its Tests row) | 0 |
| `bash $TMPDIR/r7d.sh` (three stubs adapted; mutation: 1 failed inside) | 0 |
| `bash $TMPDIR/r7e.sh` (grafts file) | 0 |
| `python3 scripts/check_task_scope.py --current-sprint` | 0 |
| `python3 scripts/check_sprint_refs.py --current-sprint` | 2 |

`check_sprint_refs.py` exits 2 on two lines, `KI-063-3 is cited but not in the SPRINT_LOG.md KI table` and the same for `KI-063-4`. This round writes only `task_scope.md`; the main session adds the two rows to the KI table of `SPRINT_LOG.md`, after which the command is run again.

**Round result**: opened RV-63-51 (S0), RV-63-52 (S2), RV-63-53 (S3), RV-63-54 (S3), RV-63-55 (S3); highest S0; next round 8

Human answer to RV-63-51 (2026-12-26): it goes to appendix 066 as KI-063-5, and the limit of D14 covers every file of `hooks/`. This answer does not restart the round count.

## Audit round 8

Scope: clause (a) of the "Phase 4.3 round loop": `git diff a6fbe3c1 HEAD -- docs/sprints/063-core-pipeline/` (`git diff --stat`: four files, 73 insertions, 7 deletions; `HEAD` is `bbd1743a`; the "Audit round 7" section in it is the record). `git diff --stat 6889f52f HEAD -- scripts hooks claude` is empty. Fixtures ran under `$TMPDIR` with inherited `GIT_*` variables unset and `GIT_CONFIG_GLOBAL=/dev/null`, git 2.54.0, on `6889f52f`. Not measured: a live sandboxed session, git on Linux or Windows, `make verify`, the deletion of `remove_retired_skills` through a linked `.claude/skills`, and a `.claude` that is itself a link.

### Round 7 dispositions

| Id | State | Evidence |
| :--- | :--- | :--- |
| RV-63-51 | closed (routed) | `hooks/on_push.py`, KI-063-5: "Out of scope" row, `SPRINT_LOG.md` KI row, C-01 cell and D14 ("un archivo de `hooks/`") agree. Native `pre-push` of the base: rewritten history, `git push --force` exit 1; after `git replace --graft`, exit 0 and the remote `main` is rewritten; same with `.git/info/grafts` |
| RV-63-52 | closed | Context item 1 says "Este sprint trata cinco" and lists five; the closing sentence names `KI-063-1` and `KI-063-2`. Residues: RV-63-57 and RV-63-58 |
| RV-63-53 | closed | `grep -cE` of the row gives 15; `grep -oE` lists S-07, H-02, H-05, H-07, I-07, P-01, P-04, P-05, P-07, P-08, P-09, A-01, A-02, C-01, C-02, the ids of the Units cell. The `code` row command gives 17 |
| RV-63-54 | closed | `git diff a6fbe3c1 HEAD`: the C-01 cell separates the draft link and the `submodule_purity.py` row |
| RV-63-55 | closed | D14 names clause (b) and states what a routed `S1` needs. Residue on `S0`: RV-63-59 |

Claims reproduced with the `PreToolUse` payload of the base `hooks/on_commit.py`, one staged file each. KI-063-3: `const apiKey = "<key>";`, a JSON `"api_key"` key and `export API_KEY=<key>` exit 0; control `api_key = "<key>"` in `.py` exit 2. KI-063-4: `server.PEM`, `id.KEY` and `Secrets.JSON` exit 0; controls `server.pem` and `secrets.json` exit 2.

A script compared the four unit tables: 36 ids in each; ids, order, file, risk and assignee agree between the plan and the Work table above, file and assignee also with `agent_assignment.md`, and `skill_assignment.md` section 2 holds the same 36 ids; `Est. cost` sums to 1009441. C-01 can write everything the texts send to appendix 066: all of it lands in its one file.

### New findings

| Id | Severity | Place | Evidence | Consequence | Proposed change |
| :--- | :--- | :--- | :--- | :--- | :--- |
| RV-63-56 | S0 (`escape`: round 1 read `_write_json` only; no round ran the installer on a linked directory; `tests/test_hook_writes.py` lists the calls as reviewed, and section 2 of the 062 enumeration records `.claude/*` as denied to the agent, which does not cover a link that arrives committed) | `scripts/install.py` `link_one` and `install_git_commit_msg`, `install_git_pre_commit`, `install_git_pre_push`; D3 and S-08 cover only the JSON writes | Submodule host with `.claude/agents` committed as a link (mode `120000`) to an outside directory: `install.py --target claude` exit 0, 14 entries created outside; `.claude/commands/agents` linked: 13. Through the wired `SessionStart` entry, `python3 .agents/hooks/on_init.py` exit 0 and 14 entries outside. A dangling `.git/hooks/pre-commit` link: the installer creates the outside file (this route needs a link planted in `.git`) | Writes outside the project from a command that a hook runs, published at the base. Same family as `KI-062-40` and RV-63-4; no unit, KI or exclusion records it. D14 does not route it: the file is under `scripts/`. Entries are relative links with framework names and an existing entry is not replaced | Human decides: a unit on `scripts/install.py` that refuses a linked parent directory in `link_one` and a linked git hook path, with a test for each and the census updated; or a KI with a destination named in "Out of scope" and in the C-01 cell, whose "una por cada otro KI que derive D14" does not cover it |
| RV-63-57 | S2 (third occurrence of the RV-63-47 and RV-63-52 family: a total claim wider than what was measured) | Context, closing sentence: "las escrituras a través de un enlace no se reproducen" | RV-63-56: they reproduce after every unit, because no row changes `link_one` or the git hook writers | The human approves an end state that the plan does not reach | Narrow it: "las escrituras a través de un enlace que nombran S-03 a S-06 y S-08 no se reproducen"; if a unit is added for RV-63-56, name it too |
| RV-63-58 | S3 | Context item 1: "No son todos los publicados: los que halló la auditoría están en la tabla KI de `SPRINT_LOG.md`" | The KI table holds KI-063-1 to KI-063-5. RV-63-4, found by the audit and published, has no row there; the bullet below it names it with S-08 | Read literally the sentence is not exact; no defect is hidden | "...los demás que halló la auditoría están en la tabla KI..." |
| RV-63-59 | S3 | D14, last sentence: "un `S0` abierto bloquea el despliegue sin excepción del humano" | `rules/qa_and_testing.md` section 4, row `S0`: "Blocks merge and deploy". D14 states the merge for a routed `S1` only | Three routed `S0` (KI-063-3 to KI-063-5) are open at the merge and the text names no merge exception for them. D14 changes no rule | "bloquea la fusión y el despliegue sin excepción del humano", and the approval request asks for that exception |
| RV-63-60 | S3 | C-01 cell: "el 066 se ejecuta después del 063 y antes del 064" | `grep -rn 066` over the sprint directory: D2, `SPRINT_LOG.md`, the draft and `task_scope.md` name the appendix and state no order; no `**Human decision**:` line records it | The files do not disagree; the order rests on one Work cell | The main session confirms that the human set the order and adds it to D2 |

### Routed to appendix 066

None. This round found no new defect of a file of `hooks/`. KI-063-3, KI-063-4 and KI-063-5 were routed in round 7 and were reproduced above.

### Round record

| Command | Exit |
| :--- | :--- |
| `bash $TMPDIR/r8b.sh` (linked directories and git hook link, submodule host) | 0 |
| `bash $TMPDIR/r8c.sh` (`on_init.py` entry point, KI-063-3 to KI-063-5) | 0 |
| `python3 -I $TMPDIR/r8d.py` (unit tables) | 0 |
| `python3 skills/token-saver-auditor/scripts/audit_plan.py docs/sprints/063-core-pipeline/IMPLEMENTATION_PLAN.md` | 0 |
| `python3 scripts/check_forge_ladder.py --sprint-dir docs/sprints/063-core-pipeline` | 0 |
| `python3 scripts/check_task_scope.py --current-sprint` | 0 |
| `python3 scripts/check_sprint_refs.py --current-sprint` | 0 |

This is the second consecutive round that opens an `S0`-`S2` since the `re-plan` decision of 2026-12-26 that followed round 6, so clause (c) does not stop the loop yet; it stops it if round 9 opens one.

**Round result**: opened RV-63-56 (S0), RV-63-57 (S2), RV-63-58 (S3), RV-63-59 (S3), RV-63-60 (S3); highest S0; next round 9

Human answer to RV-63-56 (2026-12-26): it goes to appendix 066 as KI-063-6, and the limit of D14 covers every file of the framework. This answer does not restart the round count.

## Audit round 9

Scope: clause (a) of the "Phase 4.3 round loop": `git diff bbd1743a HEAD -- docs/sprints/063-core-pipeline/` (`git diff --stat`: three files, 58 insertions, 6 deletions; `HEAD` is `b65f69ea`; the "Audit round 8" section in it is the record). `git diff --stat 6889f52f HEAD -- scripts hooks claude` is empty. Fixtures ran under `$TMPDIR` with inherited `GIT_*` variables unset and `GIT_CONFIG_GLOBAL=/dev/null`, on a submodule host with `.agents` at `6889f52f`. Not measured: a live sandboxed session, Linux, Windows, `make verify`, a `--profile` install through a linked directory, and the nucleus bridge through a linked directory.

### Round 8 dispositions

| Id | State | Evidence |
| :--- | :--- | :--- |
| RV-63-56 | closed (routed) | KI-063-6 agrees in the `SPRINT_LOG.md` KI row, the "Out of scope" row, the C-01 cell and D14. Reproduced: `.claude/agents` linked, `install.py --target claude` exit 0 and 14 entries outside; `.claude/commands/agents` linked, exit 0 and 13; dangling `.git/hooks/pre-commit`, `commit-msg` or `pre-push` link, exit 0 and the outside file created, with `--target claude` and with `--target cursor`; a link to an existing file leaves its content unchanged; `python3 .agents/hooks/on_init.py` with `.claude/agents` linked, exit 0 and 14. Two link places that the KI text does not name: routed below |
| RV-63-57 | closed | The sentence now reads "las escrituras a través de un enlace que nombran S-03 a S-06 y S-08 no se reproducen". Residue: RV-63-62 |
| RV-63-58 | closed | Context item 1 reads "los demás que halló la auditoría" |
| RV-63-59 | closed | D14 names merge and deploy, and says the exception is asked with the approval. Residue: RV-63-63 |
| RV-63-60 | closed | D2: "Orden propuesto: 063, 066, 064; el humano lo confirma al aprobar el plan". The C-01 cell states the same order. `SPRINT_LOG.md` and the draft name appendix 066 and state no order |

A script compared the four unit tables: 36 ids in each; ids, file, risk and assignee agree between the plan and the Work table above, file and assignee also with `agent_assignment.md`, and `skill_assignment.md` holds the same ids. Total `Est. cost` stays 1009441 (this diff adds no unit). Context item 1 counts five `S0` and lists five. "Las rondas 5 a 8 abrieron al menos uno cada una" holds: RV-63-40, RV-63-45, RV-63-51, RV-63-56. KI ids and destinations agree between the plan, `SPRINT_LOG.md` and this file. C-01 can write everything sent to appendix 066: all of it lands in its one file, and "una por cada otro KI que derive D14" covers KI-063-7.

### New findings

| Id | Severity | Place | Evidence | Consequence | Proposed change |
| :--- | :--- | :--- | :--- | :--- | :--- |
| RV-63-61 | S2 | S-08 row; D3 ("las escrituras de JSON de `install.py` (`.mcp.json` y los ajustes)"); "Out of scope" row KI-063-6 ("S-08 cubre solo sus escrituras de JSON", added by this diff) | The row does not fix the `root` of `safe_write` and tests only a linked `.mcp.json`. `safe_write` trusts `root` and follows it. Host with `.claude` linked outside: `replace_bytes("settings.json", root=<host>/.claude)` writes outside; `replace_bytes(".claude/settings.json", root=<host>)` raises `Refused`. `_append_to_host_file` of the same script uses `root=dest.parent`. At base, with `.claude` linked, `install.py --target claude` exit 0 and `settings.json` is created outside | An implementation that follows the script's own pattern passes the S-08 row and still writes `settings.json` through a linked `.claude`, while the plan says S-08 covers the JSON writes. `S0` in that implementation | S-08: "`root` es la raíz del proyecto, así un `.claude` enlazado se rechaza; test con `.claude` enlazado en `tests/test_install.py`". Or narrow D3 and the "Out of scope" row to "un archivo JSON enlazado" and add the linked `.claude` to KI-063-7 |
| RV-63-62 | S3 | Tests row "La instalación de Cursor no escribe ni borra por un enlace (S-03, S-04)" | A dangling `.git/hooks/pre-commit` link: `install.py --target cursor` exit 0 and the outside file is created. That route is KI-063-6, which S-03 and S-04 do not change | The row title is wider than its units; its `Observed at base` cell names `.cursor/rules` only | "...por un enlace en `.cursor/`" |
| RV-63-63 | S3 | D14, last sentence | `rules/qa_and_testing.md` section 4, row `S0`, says "Blocks merge and deploy. Never `RECORD`" and holds no exception; D14 words the exception as part of that rule. The "Out of scope" rows and the `SPRINT_LOG.md` KI rows of KI-063-3 to KI-063-6 state no severity | The human grants an exception that the rule does not provide, and the plan alone does not say for which KI ids. D14 otherwise states its own exception to clause (b) and I found no other conflict with a rule | "Es una excepción humana a la sección 4, que se pide con la aprobación para KI-062-39 y KI-063-3 a KI-063-7, todos `S0`" |

### Routed to appendix 066

| KI | Severity | Measurement on `6889f52f` | Why it meets D14 |
| :--- | :--- | :--- | :--- |
| KI-063-7 | S0 | `scripts/install.py` also writes through a linked `.claude/skills` (exit 0, 30 entries outside) and a linked `.claude` (exit 0, 62 entries outside), and `remove_retired_skills` deletes an outside link with the installer's link text through a linked `.claude/skills` (called directly: the link is removed) | A file of the framework, present at base; no plan row introduces it or claims to close these link places (the `settings.json` write through a linked `.claude` is counted in RV-63-61). It can be a new row of `SPRINT_LOG.md` or an addition to the text of KI-063-6 |

### Round record

| Command | Exit |
| :--- | :--- |
| `bash $TMPDIR/r9/fx.sh` (KI-063-6 and KI-063-7 routes) | 0 |
| `bash $TMPDIR/r9/sw.sh` (`safe_write` root, retired link deletion) | 0 |
| `python3` comparison of the four unit tables | 0 |
| `python3 skills/token-saver-auditor/scripts/audit_plan.py docs/sprints/063-core-pipeline/IMPLEMENTATION_PLAN.md` | 0 |
| `python3 scripts/check_forge_ladder.py --sprint-dir docs/sprints/063-core-pipeline` | 0 |
| `python3 scripts/check_task_scope.py --current-sprint` | 0 |
| `python3 scripts/check_sprint_refs.py --current-sprint` | 2 |

`check_sprint_refs.py` exits 2 with one line, `KI-063-7 is cited but not in the SPRINT_LOG.md KI table`: this round edits no other file, so the main session adds that row, or folds the two link places into the KI-063-6 row and replaces the KI-063-7 citations of this section.

This is the third consecutive round that opens an `S0`-`S2` since the `re-plan` decision of 2026-12-26 that followed round 6, so clause (c) stops the loop.

**Round result**: opened RV-63-61 (S2), RV-63-62 (S3), RV-63-63 (S3); highest S2; next re-plan with human

**Human decision**: 2026-12-26; re-plan

The human kept S-08 in this sprint with the correction of RV-63-61 (`root` is the project root) and asked for round 10.

## Audit round 10

Scope: clause (a) of the "Phase 4.3 round loop": `git diff b65f69ea HEAD -- docs/sprints/063-core-pipeline/` (`git diff --stat`: three files, 62 insertions, 8 deletions; `HEAD` is `b80cb491`; the "Audit round 9" section in it is the record). `git diff --stat 6889f52f HEAD -- scripts hooks claude` is empty. Fixtures ran under `$TMPDIR` with inherited `GIT_*` variables unset and `GIT_CONFIG_GLOBAL=/dev/null`, on a throwaway clone. S-08 was implemented there as the row describes it (`_write_json` through `safe_write` with the project root, reads of `.mcp.json` and the settings through `safe_write.read_bytes`, census edited); S-03 was not needed for it. Not measured: a live sandboxed session, Linux, Windows, `make verify`, the test files outside the five named, a `--profile` install, and a hard-linked settings file.

### Round 9 dispositions

| Id | State | Evidence |
| :--- | :--- | :--- |
| RV-63-61 | closed | The row fixes `root` to the project root and tests a linked `.claude`. Measured with the implementation that exits on a refused read or write: `.mcp.json` and `settings.json` as links, existing (content unchanged) and dangling, and `.claude` as a link, existing and dangling: installer exit 4 and no entry written outside (base: exit 0 and the file created or changed, 62 entries for an existing `.claude` link, exit 1 with a traceback and no write for a dangling one). Nucleus with `.claude` linked: exit 4, 0 entries (base: exit 0, 31). Plain installs (`claude` twice, `both`, `cursor`), a project reached through a link and a read-only `settings.json` (exit 3) behave as at base. Residue: RV-63-64 |
| RV-63-62 | closed | The row title reads "por un enlace en `.cursor/`". Reproduced at base: `.cursor/rules` linked outside, `--target cursor` exit 0, the outside `.mdc` deleted and 13 files written outside |
| RV-63-63 | closed | D14 says that the rule provides no exception and names `KI-062-39` and `KI-063-3` to `KI-063-7` as `S0`; the `SPRINT_LOG.md` rows of `KI-063-3` to `KI-063-7` state `S0`, and the 062 log row of `KI-062-39` records it as an `S0` |

### S-08 as amended: callers and tests

`_write_json` has four callers, all in `scripts/install.py`: `merge_into` (root: the project root; its current default `dest.parent.parent` is the folder above the project for `.mcp.json`, so `install_host_claude_bridge` passes `HOST_DIR`), `merge_platform_env` (`dest.parent.parent`), `prune_rendered_exclusions` (`host_dir`) and `merge_nucleus_sandbox` (`root`). Each one can pass the project root.

| Test file | Unmodified clone | Literal S-08 | S-08 that creates a missing root |
| :--- | :--- | :--- | :--- |
| `tests/test_install.py` | exit 0, 50 passed, 2 skipped | exit 1, 2 failed | exit 0 |
| `tests/test_install_permission.py` | exit 0 | exit 0 | exit 0 |
| `tests/test_install_with_env_render.py` | exit 0 | exit 0 | exit 0 |
| `tests/test_install_nucleus_sandbox.py` | exit 0 | exit 1, 3 failed | exit 0 |
| `tests/test_hook_writes.py` | exit 0 | exit 0 (two census entries removed) | exit 1 until the census keeps `_write_json` `.mkdir` |

The five failures of the literal form are `FileNotFoundError` on a project root that the test never creates. All five are in files that the row or its companion list above names, and creating the root inside `_write_json` passes them without editing them. The census is a companion that the row names.

### New findings

| Id | Severity | Place | Evidence | Consequence | Proposed change |
| :--- | :--- | :--- | :--- | :--- | :--- |
| RV-63-64 | S2 | S-08 row ("las lecturas de `.mcp.json` y de los ajustes no siguen enlaces"; "convierte un `Refused` en un mensaje con el archivo") | The row does not say what a refused read or write does to the install: stop, or print and continue. Three implementations measured. With `.claude/settings.local.json` linked to a file that holds `sandbox.excludedCommands`: base exit 2 (refused, entry named); stop on refusal, exit 4; print a message and treat the file as absent, **exit 0** with the exclusion check silently passed. That third form passes the five test files (census aside) | An implementation that satisfies the row and its three link tests removes a refusal of the exclusion gate (`surviving_exclusions`, `RA-09`, `RA-19`): `S0` in that implementation | S-08: "un `Refused` en una lectura o en una escritura termina el instalador con `HOST_FILE_REFUSED`, sin escribir nada más"; add to `tests/test_install.py` the case `.claude/settings.local.json` linked, exit different from 0 |
| RV-63-65 | S3 | "Out of scope" row `KI-063-7` ("S-08 cierra solo la escritura de `settings.json`") | With stop on refusal, the first read (`surviving_exclusions`) refuses a linked `.claude` before any write: 0 entries outside (base 62; nucleus base 31). With print and continue: 61. A linked `.claude/skills` keeps 30 entries and the deletion in every form (base and both forms measured) | The sentence holds for one implementation only, and is false with the change that RV-63-64 proposes | With RV-63-64 applied: "S-08 cierra la vía del `.claude` enlazado (se niega antes de escribir); quedan `.claude/skills` enlazado y el borrado", and the same in the `SPRINT_LOG.md` row and the C-01 text of `KI-063-7` |

### Routed to appendix 066

None. No new defect of a framework file was found that meets D14.

### Claims reproduced

`KI-063-7` at base through the installer: linked `.claude`, 62 entries outside; linked `.claude/skills`, 30 entries outside and an outside `graphify` link with the installer's link text deleted. Tests row of `.mcp.json`: dangling link, exit 0 and the outside file created. D14: it states its own exception to clause (b) and asks a human exception to `rules/qa_and_testing.md` section 4 instead of claiming one; I raise no conflict finding. KI ids, severities and destinations agree between the plan, `SPRINT_LOG.md` and this file. C-01 covers `KI-063-7` through "una por cada otro KI que derive D14".

### Round record

| Command | Exit |
| :--- | :--- |
| `git diff --stat b65f69ea HEAD -- docs/sprints/063-core-pipeline/` | 0 |
| `bash $TMPDIR/r10/fx.sh base` and `fx.sh s08` (link and ordinary installs) | 0 |
| `bash $TMPDIR/r10/tests.sh` (five test files, parallel; per-file exits in the table above) | 0 |
| `bash $TMPDIR/r10/ex.sh` (refusal variants) | 0 |
| `bash $TMPDIR/r10/kc.sh` (`KI-063-7` deletion, Cursor row) | 0 |
| `python3 scripts/check_task_scope.py --current-sprint` | 0 |
| `python3 scripts/check_sprint_refs.py --current-sprint` | 0 |

This is the first round that opens an `S0`-`S2` since the `re-plan` decision that followed round 9.

**Round result**: opened RV-63-64 (S2), RV-63-65 (S3); highest S2; next round 11

## Audit round 11

Scope: clause (a) of the "Phase 4.3 round loop": `git diff 161ffd91 HEAD -- docs/sprints/063-core-pipeline/` (`HEAD` is `caf27825`; two files change: the S-08 row and the `KI-063-7` "Out of scope" row of the plan, and the `KI-063-7` row of `SPRINT_LOG.md`). `git diff --stat 6889f52f HEAD -- scripts hooks claude` is empty. Fixtures ran under `$TMPDIR` with inherited `GIT_*` variables unset, `GIT_CONFIG_GLOBAL=/dev/null` and a throwaway `HOME`. Three throwaway forms of S-08 were built from `scripts/install.py`: "stop" (reads through `safe_write.read_bytes` with no `exists()` in front of them, every `Refused` exits 4), "guard" (the same, keeping each `dest.exists()` in front of the read) and "continue" (as "stop", but a refused `.mcp.json` is skipped and the install goes on). S-03 was not needed. Not measured: a live sandboxed session (whether an agent can create a `.mcp.json` link in one), Linux, Windows, `make verify`, the census of `tests/test_hook_writes.py`, a `--profile` install, a hard-linked settings file, and the nucleus with the "continue" form.

### Round 10 dispositions

| Id | State | Evidence |
| :--- | :--- | :--- |
| RV-63-64 | closed | The row says that a `Refused` on a read or a write names the file, exits with `HOST_FILE_REFUSED` and writes nothing more, and it adds the linked `.claude/settings.local.json` case. The "stop" form: that case exits 4 (base 2), so the print-and-continue form that round 10 measured at exit 0 no longer satisfies the row. Residue: RV-63-66, RV-63-67, RV-63-68 |
| RV-63-65 | closed | The plan row and the `SPRINT_LOG.md` row state the same text: S-08 closes the linked `.claude`, and `.claude/skills` and the deletion go to appendix 066. The "stop" form with `.claude` linked to an empty outside directory: exit 4, 0 entries outside (base exit 0, 62). C-01 writes `KI-063-7` through "una por cada otro KI que derive D14". Residue: RV-63-68 |

### New findings

| Id | Severity | Place | Evidence | Consequence | Proposed change |
| :--- | :--- | :--- | :--- | :--- | :--- |
| RV-63-66 | S0 (`escape`: round 10 proposed this wording and measured only the outside writes, not the steps that a stop skips) | S-08 row ("un `Refused` ... termina el instalador con `HOST_FILE_REFUSED`, sin escribir nada más") | Fresh host, `.mcp.json` linked outside, `.claude/settings.local.json` with `python3 -I .agents/scripts/with_env.py gh` in `sandbox.excludedCommands`. Base: exit 0, the exclusion pruned, `commit-msg`, `pre-commit` and `pre-push` installed. "stop": exit 4, **the exclusion stays**, **no git hook**, no `.gitignore` entries, no `CLAUDE.md` import. The `.mcp.json` merge runs before `prune_rendered_exclusions` and `install_host_git_hooks` in `install_host_claude_bridge` | A link at `.mcp.json` keeps an excluded command (execution outside the sandbox, `N1`) and leaves the host without the secret scan and the force-push guard, on each boot until a human removes the link. S-08 as written brings this in | S-08: "un `Refused` en la comprobación de exclusiones, anterior a toda escritura, o en la lectura de ajustes del núcleo, termina el instalador con `HOST_FILE_REFUSED` sin escribir nada; cualquier otro `Refused` no escribe ese archivo, lo nombra y el instalador sigue con los demás pasos y devuelve `HOST_FILE_REFUSED` sin locks". Test: with `.mcp.json` linked, the rendered exclusion is pruned and the three git hooks exist. Measured with "continue": exit 4, 0 exclusions, three hooks, outside file unchanged; `.claude` linked, exit 4, 0 entries. In the nucleus the stop must stay on the first read, which precedes the links under `.claude` |
| RV-63-67 | S2 | S-08 row ("nombra el archivo ... termina el instalador"); `scripts/session_start.py` `_install_broken_mirror` and `_install_failure_cause` | With "stop" and `.mcp.json` linked, `_install_broken_mirror` returns 0 and the note "`claude` installed except a host file that is a link or not a regular file; the `Not written:` line above names it", with no git hook installed. No unit changes that text. The row does not require the `Not written:` line that both messages cite | The boot reports an install that did not happen. It stays false for a refusal that stops before any write, also with the change of RV-63-66 | S-08: the file is named with `_refuse_host_file` (the `Not written:` line on stdout). S-05: the two `HOST_FILE_REFUSED` messages say that a host file was not written and that the install can be incomplete; `tests/test_session_start.py` asserts it and keeps the "Not written" assertions |
| RV-63-68 | S2 | S-08 row (the four link tests, "los cuatro con exit distinto de 0") | "guard" satisfies "las lecturas no siguen enlaces" for each file that it reads, and exits 4 in the `.claude`, `.mcp.json` and `settings.local.json` cases. With `.claude` linked to an empty outside directory, `exists()` follows the link, the reads are skipped and **61 entries are written outside** before the refused write ("stop": 0) | The planned tests pass while the linked `.claude` route stays open, against the `KI-063-7` text of the plan and of `SPRINT_LOG.md` | S-08 tests: "los cuatro: exit `HOST_FILE_REFUSED` y ningún archivo creado ni cambiado en el destino del enlace; el caso `.claude` enlaza una carpeta vacía" |

### Routed to appendix 066

None. No new defect of a framework file that meets D14 was found.

### Claims reproduced

Base through the installer: `.claude` linked, 62 entries outside; `.claude/settings.local.json` linked to a file with an exclusion, exit 2. Five test files (`test_install.py`, `test_install_permission.py`, `test_install_with_env_render.py`, `test_install_nucleus_sandbox.py`, `test_session_start.py`) on a clone: base, "stop" and "continue" each 175 passed, 2 skipped; "stop" and "continue" need an explicit write-permission check, because `safe_write.replace_bytes` replaces a read-only file, which the row already requires ("conserva la negativa"). The tests do not tell "stop" from "continue".

### Round record

| Command | Exit |
| :--- | :--- |
| `git diff 161ffd91 HEAD -- docs/sprints/063-core-pipeline/` | 0 |
| `git diff --stat 6889f52f HEAD -- scripts hooks claude` | 0 |
| `bash $TMPDIR/r11/fx.sh` (base, "stop", "guard" link fixtures) | 0 |
| `bash $TMPDIR/r11/c.sh` ("continue" fixtures and the boot note) | 0 |
| `bash $TMPDIR/r11/t.sh` (five test files, three forms) | 0 |
| `python3 scripts/check_task_scope.py --current-sprint` | 0 |
| `python3 scripts/check_sprint_refs.py --current-sprint` | 0 |

This is the second consecutive round that opens an `S0`-`S2` since the `re-plan` decision that followed round 9.

**Round result**: opened RV-63-66 (S0), RV-63-67 (S2), RV-63-68 (S2); highest S0; next round 12

## Audit round 12

Scope: clause (a) of the "Phase 4.3 round loop": `git diff caf27825 HEAD -- docs/sprints/063-core-pipeline/` (`HEAD` is `dc7cc167`; two files change: the S-08 and S-05 rows of the plan, and the round 11 record in `task_scope.md`). `git diff --stat 6889f52f HEAD -- scripts hooks claude` is empty. Fixtures ran on throwaway clones under `$TMPDIR` with inherited `GIT_*` variables unset, `GIT_CONFIG_GLOBAL=/dev/null` and a throwaway `HOME`. Forms built from base: "new" (S-08 and the S-05 message change as the two rows state them), "guard" (as "new", with `dest.exists()` in front of the read) and "alt" (as "new", with the change proposed in RV-63-69). "new" was run on a host and on the nucleus with `--target claude`, `cursor` and `both`, with no link and with `.mcp.json`, `settings.json`, `settings.local.json` and `.claude` linked. S-03 was not needed. Not measured: a live sandboxed session (whether an agent can create one of these links in one), Linux, Windows, `make verify`, the census of `tests/test_hook_writes.py`, a `--profile` install, a hard-linked settings file, a linked worktree of the nucleus, and the five new tests, which were not written.

### Round 11 dispositions

| Id | State | Evidence |
| :--- | :--- | :--- |
| RV-63-66 | closed | The row skips only the refused file on every other `Refused`. "new", host, `.mcp.json` linked, `claude` and `both`: exit 4, exclusion pruned, three git hooks, `.gitignore`, `CLAUDE.md` import, nothing written outside, no lock. The same loss of steps remains on the stop path: RV-63-69 |
| RV-63-67 | closed | The S-08 row requires `_refuse_host_file` and the S-05 row changes both `HOST_FILE_REFUSED` messages. "new": every exit 4 prints a `Not written:` line, which `_run_bridge_install` copies to stdout, and `tests/test_session_start.py` passes with both new messages. Residue: RV-63-70 |
| RV-63-68 | closed | The row forbids the `exists()` and its tests compare the link target, with `.claude` linked to an empty directory. "guard" writes 61 entries outside on a host and 30 on the nucleus, so those assertions fail for it; "new" writes 0 |

### New findings

| Id | Severity | Place | Evidence | Consequence | Proposed change |
| :--- | :--- | :--- | :--- | :--- | :--- |
| RV-63-69 | S0 (`escape`: round 11 proposed this stop wording and measured the skipped steps only for `.mcp.json`) | S-08 row ("un `Refused` en `surviving_exclusions` (host) o en la primera lectura de `merge_nucleus_sandbox` (núcleo) ... termina el instalador ... sin escribir nada") | Host, `.claude/settings.json` linked outside, `python3 -I .agents/scripts/with_env.py gh` in `.claude/settings.local.json`. Base `claude`: exit 0, exclusion pruned, `commit-msg`, `pre-commit` and `pre-push` installed. "new": exit 4, **the exclusion stays**, **no git hook**, no `.gitignore` entries, no `CLAUDE.md` import; with `both` the Cursor bridge is skipped too. Same result on the nucleus for the exclusion and the hooks. `settings.local.json` linked or `.claude` linked, host: no git hook (base: three). `.claude` linked, nucleus: no git hook | A link at `.claude/settings.json` keeps an excluded command (execution outside the sandbox, `N1`), and any of the three links leaves a checkout without hooks without the secret scan and the force-push guard, on each boot until a human removes the link | S-08: "un `Refused` en `surviving_exclusions` (host) o en la primera lectura de `merge_nucleus_sandbox` (núcleo) no escribe nada bajo `.claude` salvo retirar la exclusión de `with_env.py` de un `settings.local.json` que se lee sin seguir enlaces, instala los tres hooks de git y devuelve `HOST_FILE_REFUSED` sin locks"; the `settings.json`, `settings.local.json`, `.claude` and nucleus tests also assert the three hooks, and the `settings.json` test that the exclusion is removed. Measured with "alt" (host and nucleus, `claude` and `both`): exit 4, nothing written outside, three hooks in the three link cases, exclusion removed with `settings.json` linked; with `settings.local.json` linked the exclusion stays in the link target, which D3 does not write; the five test files give 175 passed, 2 skipped. "alt" still skips `.gitignore`, the `CLAUDE.md` import and, with `both`, the Cursor bridge |
| RV-63-70 | S2 | S-08 row ("todo `Refused` se nombra con `_refuse_host_file`"); `scripts/install.py` `_refuse_host_file` ("{dest} is a symbolic link, a hard link or not a regular file") | "new", host, `.claude` linked to an empty directory: the line says that `<host>/.claude/settings.json` is a symbolic link, a hard link or not a regular file; that file does not exist and the link is `.claude`. `safe_write.Refused` names the component, and the row drops it | The only line that the two S-05 messages cite names the wrong path, and the human is sent to change a file that is not the cause | S-08: "cuando el componente rechazado es `.claude`, la línea `Not written:` nombra `.claude`". Not measured |

### Routed to appendix 066

None. No new defect of a framework file that meets D14 was found.

### Claims reproduced

Base through the installer: `.claude` linked to an empty directory, 62 entries outside on a host and 31 on the nucleus; `.mcp.json` linked, one outside file written on a host and none on the nucleus, which does not write that file; `--target cursor` gives the same result for base and "new" in all five cases on both. Five test files (`test_install.py`, `test_install_permission.py`, `test_install_with_env_render.py`, `test_install_nucleus_sandbox.py`, `test_session_start.py`): base, "new" and "alt" each 175 passed, 2 skipped. The new write needs the root directory created first and an explicit write-permission check.

### Round record

| Command | Exit |
| :--- | :--- |
| `git diff caf27825 HEAD -- docs/sprints/063-core-pipeline/` | 0 |
| `git diff --stat 6889f52f HEAD -- scripts hooks claude` | 0 |
| `python3 -I $TMPDIR/r12/fx.py` (base, "new", "alt", "guard"; host and nucleus) | 0 |
| `pytest` on the five test files (base, "new", "alt") | 0 |
| `python3 scripts/check_task_scope.py --current-sprint` | 0 |
| `python3 scripts/check_sprint_refs.py --current-sprint` | 0 |

This is the third consecutive round that opens an `S0`-`S2` since the `re-plan` decision that followed round 9, so clause (c) stops the loop.

**Round result**: opened RV-63-69 (S0), RV-63-70 (S2); highest S0; next re-plan with human

**Human decision**: 2026-12-26; re-plan

The human took S-08 out of this sprint. `KI-063-6`, `KI-063-7` and the new `KI-063-8` (the defect of RV-63-4) go together to appendix 066 (plan row D15), with the requirements and measurements of rounds 9 to 12 in `INSTALLER_LINK_WRITES_DRAFT.md`. RV-63-69 and RV-63-70 close with the removal; the draft carries both as requirements. The message change of S-05 (RV-63-67) leaves with S-08, which was its cause.

## Audit round 13

Scope: clause (a) of the "Phase 4.3 round loop": `git diff dc92f5f0 HEAD -- docs/sprints/063-core-pipeline/` (`HEAD` is `e4984b09`; `git diff --stat`: six files, 91 insertions, 37 deletions, one of them the new `INSTALLER_LINK_WRITES_DRAFT.md`). At the request of the main session the round also checked S-04 and S-05, whose behavior depends on the base handling of `HOST_FILE_REFUSED` in `scripts/install.py` and `scripts/session_start.py`. `git diff --stat 6889f52f HEAD -- scripts hooks claude tests` is empty. Fixtures ran on throwaway repositories and clones at `6889f52f` under `$TMPDIR`, with inherited `GIT_*` variables unset, `GIT_CONFIG_GLOBAL=/dev/null` and a throwaway `HOME`. S-04 was built as throwaway forms of `scripts/cursor_adapter.py` (writes through `safe_write` with the project root, no prune of a linked directory): "raise" (`Refused` propagates), "permission" (`Refused` becomes the `bridge: permission denied` error), "skip" (the file is named and skipped, the adapter returns) and "alt" (as "skip", the adapter returns the refused directories and `scripts/install.py` reports them). Not measured: a live sandboxed session, Linux, Windows, `make verify`, a `--profile` install through a linked directory, a linked `.cursor`, `commands/` or `agents/` (only `.cursor/rules` was linked), and the deletion through a linked `.claude/skills` (round 10 measured it).

### Round 12 dispositions

| Id | State | Evidence |
| :--- | :--- | :--- |
| RV-63-69 | closed (unit removed) | No Work row changes what the installer does after a refusal: the rows of `scripts/install.py` are I-01 (`prune_deprecated_hooks`) and I-02 (final newline). Base, host, `.claude/settings.json` linked, existing and dangling, with the `with_env.py` exclusion in `settings.local.json`: exit 0, the exclusion removed, three git hooks. The outside write stays, as `KI-063-8` (plan rows D14, D15, Out of scope; `SPRINT_LOG.md`). The draft carries the finding as requirement 5 and in its Tests. The finding of the same class in S-04 is RV-63-71 |
| RV-63-70 | closed (unit removed) | The `Not written:` wording of S-08 left the plan. At base every `_refuse_host_file` call names a path that `safe_write` judges at its last component below the folder of the file (CLAUDE.md, `.gitignore`, `identity.config.json`, bridge locks). The draft carries it as requirement 7, marked not measured |

### Consistency of the plan without S-08

A script compared the plan rows with the Work table above: 35 ids, same ids and order; N 2, S 6, H 7, I 7, P 9, A 2, C 2. `Est. cost` sums to 943237; the segments are 204208 (to S-04), 135556, 208256, 158913 and 236304; N-01 to S-07 sum to 339764. `agent_assignment.md`: 35 units in 29 dispatches with groups K-0, K-1, K-2 and K-3. The four `grep -cE` figures of `skill_assignment.md` give 16, 4 and 15 (the fourth is the unchanged `safe_write` row). The D3 `rg` gives 10 lines at base; the D15 `rg` exits 1 at base. `S-08` remains only where the text records its removal (D15, the `KI-063-8` row of `SPRINT_LOG.md`, the draft, this file). No row depends on S-08. `KI-063-6` to `KI-063-8` agree in severity and destination between the plan, `SPRINT_LOG.md` and the C-01 cell.

### New findings

| Id | Severity | Place | Evidence | Consequence | Proposed change |
| :--- | :--- | :--- | :--- | :--- | :--- |
| RV-63-71 | S2 (`escape`: rounds 1 to 12 did not run the installer with S-04; the row did not change in this diff) | S-04 row ("un enlace en `.cursor/` ... se rechaza y se nombra") | The row does not say what the install does after the refusal, and `scripts/install.py` at base has no handler for it. Host, `.cursor/rules` linked, `--target cursor`. Base: exit 0, 13 files outside, three git hooks, `.gitignore`, lock. "raise": exit 1, 0 outside, **no git hook**, no `.gitignore`, no lock, and `_install_broken_mirror` returns 2 (boot stops). "permission": same losses, boot advisory that names a `PermissionError`. "skip": exit 0, three hooks, **lock written**, no boot note. Nucleus, "raise": exit 1, **no git hook** (base: three). With `--target both` on a host the hooks stay, because the Claude bridge installs them first | "raise" and "permission" satisfy the row and its link test, and leave a checkout without the secret scan and the force-push guard until a human removes the link (`S0` in those implementations, the class of RV-63-66 and RV-63-69). "skip" reports an incomplete mirror as installed | S-04: "un `Refused` no escribe ni borra por esa ruta; el resto del espejo se escribe y `install_cursor_bridge` devuelve los componentes rechazados". New unit on `scripts/install.py`, after S-04 and before I-01: "`install_nucleus` y `main` nombran cada componente devuelto con `_refuse_host_file`, así que el instalador instala los hooks, devuelve `HOST_FILE_REFUSED` y no escribe locks"; test in `tests/test_install.py`: `.cursor/rules` linked, host and nucleus, exit 4, three hooks, nothing outside. Measured with "alt": host `cursor` and `both`, nucleus `cursor`: exit 4, 0 outside, three hooks, one `Not written:` line, no lock on the host; on a host `cursor` the boot gives the base advisory "installed except a host file", which is then true. Eight test files (base: 241 passed, 2 skipped): 240 passed, 1 failed, the census of `tests/test_hook_writes.py` that the row names. The import of `hooks` in `cursor_adapter.py` needs the framework root on `sys.path` (without it one test of `tests/test_session_start.py` fails). The other choice for the human is "skip" inside S-04 alone, which keeps exit 0 and writes the lock |
| RV-63-72 | S3 | S-05 row ("un `Refused` se trata como el permiso denegado"); `scripts/session_start.py` `_refresh_bridge_lock` | Read, not run: the permission branch prints "cannot write <lock> (permission denied); the unsandboxed SessionStart hook refreshes it" (or "run the installer outside the sandbox"). For a linked lock neither is the cause, and the hook refuses it too | The boot names a wrong cause and remedy. No write through the link and exit 0 are as intended. The wording predates round 11 and returned with the removal of its message change | S-05: "...y el mensaje dice que el lock es un enlace y que se borre". Not measured |
| RV-63-73 | S3 | `INSTALLER_LINK_WRITES_DRAFT.md`, Defects table, `KI-063-6` row ("or a git hook file ... the outside hook file is created") | `install.py --target claude` with `.git/hooks/pre-commit` as a dangling link: the outside file is created. As a link to an existing file: exit 0 and the file unchanged (round 9 recorded the same) | The sentence holds for a dangling hook link only | "or a dangling git hook link" |

### Routed to appendix 066

None. No new defect of a framework file that meets D14 was found. RV-63-71 is not routed: S-04 is the row that introduces it.

### Claims reproduced

Base through the installer, submodule host: `.mcp.json` and `.claude/settings.json` linked, existing and dangling, exit 0 and the outside file changed or created; `.claude` linked to an empty directory, 62 entries outside (nucleus 31); `.claude/skills`, 30 entries; `.claude/agents`, 14; `.claude/commands/agents`, 13; dangling `pre-commit` link, outside file created. The round table of the draft and its requirements 1 to 8 agree with the records of rounds 9 to 12; requirements 2 to 6 do not contradict each other, and the exception for a linked git hook file is stated in its Tests. Not repeated: the five test files that need the root created (round 10) and the "alt" form of round 12.

### Round record

| Command | Exit |
| :--- | :--- |
| `git diff dc92f5f0 HEAD -- docs/sprints/063-core-pipeline/` | 0 |
| `git diff --stat 6889f52f HEAD -- scripts hooks claude tests` | 0 |
| `python3 -I $TMPDIR/r13/fx.py` (S-04 forms; draft defects at base) | 0 |
| `python3 -I $TMPDIR/r13/d.py` (recursive entry counts) | 0 |
| `python3 -I $TMPDIR/r13/t2.py` (eight test files on "alt") | 0 |
| `python3 -I $TMPDIR/r13/b.py` (boot note on "alt") | 0 |
| `python3 -I $TMPDIR/r13/c.py` (rows, costs, stale references) | 0 |
| `python3 scripts/check_task_scope.py --current-sprint` | 0 |
| `python3 scripts/check_sprint_refs.py --current-sprint` | 0 |

This is the first round that opens an `S0`-`S2` since the `re-plan` decision that followed round 12.

**Round result**: opened RV-63-71 (S2), RV-63-72 (S3), RV-63-73 (S3); highest S2; next round 14

## Audit round 14

Scope: clause (a) of the "Phase 4.3 round loop": `git diff e4984b09 HEAD -- docs/sprints/063-core-pipeline/` (`HEAD` is `e3a48540`; `git diff --stat`: five files, 75 insertions, 22 deletions). `git diff --stat 6889f52f HEAD -- scripts hooks claude tests` is empty. S-03, S-04, S-11 and S-05 were implemented in two throwaway clones: form A (no `mkdir` left in `cursor_adapter.py` except the one of the project root; writes through `safe_write` with the project root; delete function that refuses a linked leaf) and form B (as A, but the existing `mkdir` calls stay; only `write_text` and `unlink` are replaced). Host (submodule) and nucleus, `--target cursor` and `both`, base, A and B, with: no link; `.cursor` linked to an empty directory, to a full one and dangling; `rules/`, `commands/` and `agents/` linked (full or dangling; `commands/` also empty); a linked and a dangling rule file, a linked command file, agent file and orphan rule; `.cursor/mcp.json` linked and dangling. The boot (`_bridge_triage`) ran after each `cursor` install. Host installs with `--profile-path` and a linked directory ran on base, A and B; the linked bridge lock ran on base and A. Fixtures used `$TMPDIR`, inherited `GIT_*` variables unset, `GIT_CONFIG_GLOBAL=/dev/null` and a throwaway `HOME`. Not measured: a live sandboxed session, Cursor itself, Linux, Windows, `make verify`, a hard-linked file, a `--profile` (submodule) install, two linked components at once, and the new tests the rows require, which were not written.

### Round 13 dispositions

| Id | State | Evidence |
| :--- | :--- | :--- |
| RV-63-71 | closed | S-04 states that the rest of the mirror is written and the refused components are returned; S-11 reports them. Form A, host and nucleus, `cursor` and `both`, every link case: exit 4, three git hooks, nothing created, changed or deleted outside, one `Not written:` line, no installer lock; on a host the `.gitignore` entries stay, and with `both` the `CLAUDE.md` import. Base on the same cases: up to 46 entries written outside, or exit 1 on a dangling directory link. The case that the rows' checks do not reach is RV-63-74 |
| RV-63-72 | closed | The S-05 row now states the message. Form A with a linked and a dangling `.bridge_cursor.lock`, host and nucleus: exit 0, nothing written outside, "it is a link or not a regular file; delete it" (base: the lock is "refreshed" and the outside file changes). A denied write (read-only folder) still gives the permission message and 0 |
| RV-63-73 | closed | The row of the draft now reads "a dangling git hook link". Base, `--target claude`: dangling `pre-commit` link, the outside file is created; link to an existing file, unchanged |

### Consistency

A script compared the plan rows, the Work table and `agent_assignment.md`: 36 ids, same ids and order; N 2, S 7, H 7, I 7, P 9, A 2, C 2; `Est. cost` 953338; segments 204208, 145657, 208256, 158913, 236304; N-01 to S-07 349865; assignees 19, 11, 2, 2, 2; 30 dispatches with K-0 to K-3. The `skill_assignment.md` greps give 17, 0, 5, 3 and 15, as written. The `install.py` order (S-11, I-01, I-02) and the S-03, S-04, S-11 chain agree between the plan, `agent_assignment.md` and this file. No stale count of 35 units remains outside the earlier audit records.

### New findings

| Id | Severity | Place | Evidence | Consequence | Proposed change |
| :--- | :--- | :--- | :--- | :--- | :--- |
| RV-63-74 | S2 | S-04 row ("escrituras y borrados con `safe_write`") and D3 done-criterion (`rg -n -e "write_text" -e "\.unlink\(" ...`) | Neither names the `mkdir` calls of `cursor_adapter.py`, which follow links. Form B passes each named check: no `write_text` or `unlink` left, census adjusted, suite as form A, and with `.cursor/rules` linked (the only link of the S-11 test) exit 4, three hooks, nothing outside. Form B with `.cursor` linked to an empty directory creates three directories outside (`commands`, `rules`, `agents`). With `.cursor`, `rules/`, `commands/` or `agents/` dangling it exits 1 with `FileExistsError`, host `cursor` and nucleus with no git hook, boot exit 2 | An implementation that meets the written checks still writes through a `.cursor` link and, on a dangling link, breaks the row's "se rechaza ... el resto del espejo se escribe" | S-04: "`cursor_adapter.py` no crea directorios con `mkdir` bajo `.cursor/`: los crea `safe_write`"; its test covers `.cursor` linked to an empty directory (nothing created in the target) and a dangling `.cursor/rules` (returned as refused, no exception). Measured with form A: exit 4, nothing outside, three hooks, in both cases, host and nucleus |
| RV-63-75 | S3 | S-05 row ("test en `tests/test_session_start.py`") | Forms A and B fail `test_refresh_bridge_lock_survives_permission_error` and `test_refresh_bridge_lock_denied_for_cursor_names_the_installer` (lines 1164 and 1185), which fake the denial through `Path.write_text`. The row names the file and not the two tests, unlike S-10. RV-63-12 had asked to name them | The failure is visible when the unit runs; the row does not say that their assertions stay | S-05: "adapta esos dos tests para que simulen la denegación en `safe_write`, sin quitar ninguna aserción". Not written |
| RV-63-76 | S2 | S-04 and S-05 rows; `scripts/session_start.py` `_cursor_withheld_note` ("That command deletes each file named above ...") | Host, `.cursor`, `rules/`, `commands/` or `agents/` linked to a directory with a foreign file, form A: the boot says the install was not run because it would delete those files, and that the command deletes them. After S-04 the command refuses the link and deletes nothing there | The boot states a false effect and withholds the install, so the `Not written:` line that names the link is not shown | S-05: "`_cursor_prunable_files` no cuenta los archivos de un `.cursor/` o de un subdirectorio enlazado", with its test. Measured in a third form (A plus that skip), four cases: the boot runs the install, exit 4, nothing outside, advisory "installed except a host file"; `tests/test_session_start.py` fails only the two tests of RV-63-75 |
| RV-63-77 | S3 | S-04 row; `scripts/cursor_adapter.py` `install_cursor_bridge` ("✅ Cursor bridge written under ...") | Form A, `.cursor` linked: that line is printed, then the `Not written:` line; no file of the mirror was written | A success line for a bridge that was not written | S-04: the line is not printed when a component is refused, or says "except the refused paths". Not measured |

Observation, not a finding: for a linked rule or agent file, or a linked `mcp.json`, the next boot finds the mirror present, writes the host `cursor` lock and prints nothing. Base does the same when the lock is behind, and nothing is written through the link.

### Routed to appendix 066

None. The base crash on a dangling `.cursor` link is in the file that S-04 changes and is covered by the S-04 row.

### Claims reproduced

`git diff --stat` figures above. Plan verification row "13 archivos escritos fuera, el `.mdc` ajeno borrado": base, `.cursor/rules` full, 13 new and 1 deleted outside. Whole suite (`venv_skillopt` pytest): base 3287 passed, 2 skipped, 7 errors; A and B 3285 passed, 2 failed (RV-63-75), 2 skipped, 7 errors. The errors are at setup, have the same count on base, the node ids shown are in `tests/test_rewrite_host_terms.py`, and their cause was not investigated.

### Round record

| Command | Exit |
| :--- | :--- |
| `git diff e4984b09 HEAD -- docs/sprints/063-core-pipeline/` | 0 |
| `git diff --stat 6889f52f HEAD -- scripts hooks claude tests` | 0 |
| `python3 $TMPDIR/r14/run1.py` (link cases and boot) | 0 |
| `python3 $TMPDIR/r14/run2.py` (profile installs, linked lock) | 0 |
| `python3 $TMPDIR/r14/c.py` (rows, costs, assignments) | 0 |
| `python3 scripts/check_task_scope.py --current-sprint` | 0 |
| `python3 scripts/check_sprint_refs.py --current-sprint` | 0 |

This is the second consecutive round that opens an `S0`-`S2` since the `re-plan` decision that followed round 12.

**Round result**: opened RV-63-74 (S2), RV-63-75 (S3), RV-63-76 (S2), RV-63-77 (S3); highest S2; next round 15

## Audit round 15

Scope: clause (a) of the "Phase 4.3 round loop": `git diff e3a48540 HEAD -- docs/sprints/063-core-pipeline/` (`HEAD` is `a5186c0f`): rows S-04 and S-05 of the plan, the jurisdiction row and the source line of this file, and the round 14 record. S-03, S-04, S-11 and S-05 were implemented in throwaway clones, with the tests the rows require and the two adapted tests: form A (literal reading), form B (every `mkdir` of `cursor_adapter.py` kept), form D (only the `mkdir` of `.cursor/` in `install_cursor_bridge` kept, listed in the census) and form E (A plus the change proposed in RV-63-78). The delete function of forms A, D and E refuses a linked last component. Host (submodule) and nucleus, `--target cursor` and `both`, base, A and D, with: no link; `.cursor` linked to an empty directory, to a full one and dangling; `rules/`, `commands/` and `agents/` linked; a linked and a dangling rule file, an orphan rule link; `.cursor/mcp.json` linked and dangling. `_bridge_triage` ran after each `cursor` install. Host installs with `--profile-path` ran on base and A. Fixtures used `$TMPDIR`, inherited `GIT_*` variables unset, `GIT_CONFIG_GLOBAL=/dev/null` and a throwaway `HOME`. Not measured: a live sandboxed session, Cursor itself, Linux, Windows, `make verify`, a hard-linked file, a `--profile` install, two linked components at once, S-06, a delete function that removes a linked leaf, and a boot under form E with a linked directory that holds no foreign file.

### Round 14 dispositions

| Id | State | Evidence |
| :--- | :--- | :--- |
| RV-63-74 | closed | S-04 forbids `mkdir` under `.cursor/`. Form A, host and nucleus, `cursor` and `both`, every link case: exit 4, three git hooks, nothing created, changed or deleted outside the project (base: up to 46 entries written, up to 3 deleted, or exit 1 on a dangling directory link). Against the installer's other steps, A differs from base only in the locks of a refused install. The three tests of the row fail on base; two of them fail on form B. The case that no required test reaches is RV-63-79 |
| RV-63-75 | closed | The row names both tests and the surface. With the denial faked in `safe_write.replace_bytes` and the assertions unchanged, both pass on A |
| RV-63-76 | closed | The row states that a linked directory is not counted. Form A: `_cursor_prunable_files` returns an empty list for `.cursor`, `rules/`, `commands/` and `agents/` linked (the test fails on base in the four cases), the boot runs the install, exit 4, `Not written:` line, nothing outside. What the install then does inside the project is RV-63-78; the linked orphan file is RV-63-80 |
| RV-63-77 | closed | The row states that the line is not printed when a component is refused. Form A prints no `Cursor bridge written` with `.cursor/rules` linked |

### Consistency

`git diff e3a48540 HEAD` changes the order to S-03, S-04, S-11, S-05. The rows of the plan, the Work table, the "safe write helper" row of the jurisdiction table and `agent_assignment.md` lines 39 to 42 give the same order. Unit count, costs and assignees do not change in the diff.

### New findings

| Id | Severity | Place | Evidence | Consequence | Proposed change |
| :--- | :--- | :--- | :--- | :--- | :--- |
| RV-63-78 | S2 | S-05 row ("de modo que el boot ejecuta la instalación") | Host, `.cursor/rules`, `commands/` or `agents/` linked to a directory with one foreign file and one framework file missing, and one server added by hand to `.cursor/mcp.json`. Base: the boot does not run the install, the server stays. Form A: the boot runs the install, exit 4, and `mcp.json` is rewritten from the template, the server is gone; the mirror stays stale, so the second boot does the same | A boot now replaces, with no human command, a file that the withheld advisory named before as one the install overwrites. `ensure_gitignore_entries` lists `/.cursor/mcp.json`, so git does not restore it. Rated `S2` and not `S1`: the framework regenerates that file, and the base boot already replaces it when the mirror is stale and no file is prunable; only this case is new | S-05, instead of the skip in `_cursor_prunable_files`: `_cursor_withheld_note` returns, when `.cursor/` or one of its three subdirectories is a link, a note that the install was not run, names the link and asks to delete it, with no statement about deletions. Measured (form E): the server stays in the three cases, nothing outside, whole suite 3299 passed. With a linked directory and no foreign file, this also withholds an install that base runs (not measured) |
| RV-63-79 | S2 | S-04 row (test list) | The tests cover `.cursor` linked to an empty directory and a dangling `.cursor/rules`, not a dangling `.cursor`. Form D passes every required test and the whole suite (3299 passed), and with `.cursor` dangling exits 1 with `FileExistsError`: host `cursor` and nucleus with no git hook, boot exit 2 | An edge case without a test. The prose of the row forbids form D ("no conserva más `.mkdir` que el de la raíz del proyecto"), but the census that would check it is edited by the unit itself | S-04: add "`.cursor` como enlace roto" to the required tests. Measured: the test passes on A and fails on D |
| RV-63-80 | S3 | S-03 row ("función de borrado que no sigue enlaces"); S-05 row | Neither says whether the delete function removes a linked last component or refuses it. With the refusing form, an orphan `.cursor/rules/zz.mdc` link and a stale mirror: the boot says it would delete that file and that the command deletes it; the command refuses it (exit 4, `Not written:`) | A boot note with a false statement in one of the two readings; the command's own line then names the link and the remedy | S-03: state that the function removes the link itself when it is the last component, and refuses a linked parent. Not measured |

### Routed to appendix 066

None.

### Claims reproduced

`rg` is not available in the script shell; `grep -n -e "write_text" -e "\.unlink(" scripts/cursor_adapter.py scripts/session_start.py scripts/loop_guard.py` on form A gives one line, in `loop_guard.py` (S-06, not implemented). Whole suite (`venv_skillopt` pytest), with the new and adapted tests: base 14 failed (all new or adapted tests), 3285 passed; A 3299 passed; B 2 failed, 3297 passed; D and E 3299 passed. Each run has 2 skipped and 7 errors at setup; the errors also appear on base, the node ids shown are in `tests/test_rewrite_host_terms.py`, and their cause was not investigated.

### Round record

| Command | Exit |
| :--- | :--- |
| `git diff e3a48540 HEAD -- docs/sprints/063-core-pipeline/` | 0 |
| `sh $TMPDIR/r15/setup.sh` (clones and forms; its `rg` lines failed) | 0 |
| `python3 -I $TMPDIR/r15/addtests.py` and `sh $TMPDIR/r15/t.sh` (suites) | 0 |
| `python3 -I` on `$TMPDIR/r15/run1.py` (link cases and boot) | 0 |
| `python3 -I` on `$TMPDIR/r15/run2.py` and `run3.py` (boot with a customised `mcp.json`) | 0 |
| `sh $TMPDIR/r15/t2.sh` (dangling `.cursor` test, form E suite) | 0 |
| `python3 scripts/check_task_scope.py --current-sprint` | 0 |
| `python3 scripts/check_sprint_refs.py --current-sprint` | 0 |

This is the third consecutive round that opens an `S0`-`S2` since the `re-plan` decision that followed round 12: clause (c) stops the loop.

**Round result**: opened RV-63-78 (S2), RV-63-79 (S2), RV-63-80 (S3); highest S2; next re-plan with human

**Human decision**: 2026-12-26; re-plan

The human kept S-03, S-04 and S-05 in this sprint with the corrections of RV-63-78, RV-63-79 and RV-63-80, and asked for round 16. Accepted with the first one: on a host with a linked `.cursor/` or subdirectory, the boot withholds an install that the base can run, until a human removes the link.

## Audit round 16

First round since the `re-plan` decision that followed round 15.

### Scope audited

`git diff adf0f4f0 HEAD -- docs/sprints/063-core-pipeline/` (HEAD `6eb1b8c5`): rows S-03, S-04 and S-05, the header line of this file and the decision after round 15. S-03, S-04, S-11 and S-05 were implemented literally on a clone under `$TMPDIR/r16`, with 18 tests written from the four rows (`test_r16.py`, not in the repository). `git diff --stat 6889f52f HEAD -- scripts hooks tests claude` is empty, so the second clone is the base.

### Round 15 findings

| Id | Disposition | Evidence |
| :--- | :--- | :--- |
| RV-63-78 | closed | The S-05 row returns a note before counting files. Host, stale mirror with one hand-made server in `.cursor/mcp.json`, `.cursor/rules`, `commands/` or `agents/` linked with and without a foreign file: nothing written outside or inside, the server stays, no lock. Base without a foreign file rewrites `mcp.json`; base with a dangling subdirectory stops the boot with exit 2. A real `--boot --tool cursor` with `.cursor/rules` linked: exit 0, note shown, nothing outside (base: exit 0, 13 entries written outside) |
| RV-63-79 | closed | The S-04 row lists `.cursor` as a dangling link. The test passes on the implementation and fails on base with `FileExistsError`. The wrong form D of round 15 was not rebuilt |
| RV-63-80 | closed | The S-03 row fixes both cases. The two tests pass on the implementation and fail on base (no delete function). With an orphan `.cursor/rules/zz.mdc` link and `.cursor/rules` itself not linked, the install removes the link, so the "it would delete" note is true |

### New findings

| Id | Severity | Place | Evidence | Consequence | Proposed change |
| :--- | :--- | :--- | :--- | :--- | :--- |
| RV-63-81 | S2 | S-05 row ("tests de los dos cambios") | The row requires "roto o no" for `.cursor` and three subdirectories and names no test case. Wrong form F (`is_symlink() and is_dir()`) passes the four linked-directory boot tests. With a dangling `.cursor`, `rules/`, `commands/` or `agents/` and a stale host mirror, form F runs the install and `mcp.json` is rewritten from the template (exit 4 from the installer, boot exit 0) | An edge case without a test, the class of RV-63-79. The failure it allows is the one of RV-63-78 | S-05: require the boot test with `.cursor/rules` and `.cursor` as dangling links, besides a linked directory with no foreign file, asserting the note and no write of `.cursor/mcp.json`. Measured: the dangling tests pass on the implementation and fail on form F |
| RV-63-82 | S3 | D3; rows S-04 and S-05 | With `.cursor/mcp.json` of mode 0444, base: the install exits 1 (`bridge: permission denied`), the boot shows the permission advisory and the file is kept. Implementation: exit 0, the file is replaced, hooks and lock are written. A `.bridge_cursor.lock` of mode 0444 is likewise replaced instead of reported. Host and nucleus for `mcp.json`, host for the lock | A file a user made read-only to keep it is now overwritten, also by a boot. It is how `safe_write` already writes (it renames over the destination) | No code change proposed: D3 states that a read-only mirror file or lock is replaced. Not measured as text |

### Routed to appendix 066

None.

### Claims reproduced

- Whole suite with `FILTER_REPO_BIN` set (`venv_skillopt` pytest): base 3294 passed, 2 skipped; implementation with the 18 tests 3312 passed, 2 skipped, exit 0. The 18 tests on base: 18 failed. The 7 errors that round 15 recorded do not appear.
- A first form, with the root `mkdir` in `install_cursor_bridge`, fails 6 tests of `tests/test_cursor_adapter.py`, which call the helpers with a project root that does not exist. With that `mkdir` in the write helper the suite passes; the census then holds one `.mkdir` of `cursor_adapter.py`, as the S-04 row allows.
- `quality_audit.py` 0 violations and `ruff check hooks scripts` exit 0 on the final form; `grep -n -e "write_text" -e "\.unlink(" scripts/cursor_adapter.py scripts/session_start.py` exit 1.
- Installer and boot triage, host and nucleus, `cursor` and `both`, 18 cases (linked and dangling `.cursor`, subdirectories, leaves and lock; a directory or a file in the wrong place; mode 0444): no write or deletion outside the project on the implementation. Base writes or deletes outside in the linked-directory and linked-leaf cases. On the implementation each refused case exits 4 with the git hooks installed and no lock, except the linked lock itself, where the lock path is the planted link on base and implementation.
- In the nucleus the boot does not withhold: with a linked or dangling directory it runs the install, which rewrites `.cursor/mcp.json` when `.cursor` itself is not the link. Base does the same with a linked directory; with a dangling one, base stops before writing `mcp.json`.
- Not measured: Windows, Linux, the Cursor agent sandbox with rename-based writes, a link swapped in during a run, a profile with links, units other than S-03, S-04, S-11 and S-05.

### Round record

| Command | Exit |
| :--- | :--- |
| `git diff adf0f4f0 HEAD -- docs/sprints/063-core-pipeline/` | 0 |
| `python3 -I $TMPDIR/r16/impl.py` and `fix.py` (implementation) | 0 |
| `sh $TMPDIR/r16/run.sh $TMPDIR/r16/base --ignore=tests/test_r16.py` | 0 |
| `sh $TMPDIR/r16/run.sh $TMPDIR/r16/impl` (final form) | 0 |
| `python3 -I $TMPDIR/r16/measure.py install`, `measure.py stale`, `measureF.py stale`, `ro.py` | 0 |
| `python3 scripts/check_task_scope.py --current-sprint` | 0 |
| `python3 scripts/check_sprint_refs.py --current-sprint` | 0 |

**Round result**: opened RV-63-81 (S2), RV-63-82 (S3); highest S2; next round 17

## Audit round 17

Second round since the `re-plan` decision that followed round 15.

### Scope audited

`git diff 6eb1b8c5 HEAD -- docs/sprints/063-core-pipeline/` (HEAD `c8160cd0`): the read-only clause of D3, the `mkdir` clause of row S-04, the test list of row S-05, the header line of this file and the round 16 record. `git diff --stat 6889f52f HEAD -- scripts hooks tests claude` is empty, so a clone of HEAD is the base. S-03, S-04, S-11 and S-05 were implemented on a second clone under `$TMPDIR/r17` (the round 16 scripts, with the root `mkdir` in the write helper), with 16 tests written from the rows (not in the repository).

### Round 16 findings

| Id | Disposition | Evidence |
| :--- | :--- | :--- |
| RV-63-81 | closed | The S-05 row lists `.cursor/rules` and `.cursor` as dangling links. Wrong form F (`is_symlink() and is_dir()`) fails both tests; the four S-05 tests as listed (linked lock and three notices) pass on the implementation and fail on base. The subdirectories that the list does not name are RV-63-84 |
| RV-63-82 | closed | D3 states the replacement. Measured on the implementation: a mode 0444 rule, constitution, chat-title rule, command, agent, `mcp.json` or profile rule is replaced and keeps mode 0444, by the install (host and nucleus; profile on a host) and by each boot that runs it; both locks likewise. The clause about base is wrong for the lock: RV-63-83 |

### New findings

| Id | Severity | Place | Evidence | Consequence | Proposed change |
| :--- | :--- | :--- | :--- | :--- | :--- |
| RV-63-83 | S2 | D3 ("en la base la instalación falla y lo conserva") | On base, `install.py --target cursor` and `--target claude` with a mode 0444 lock exit 0 and replace it, on a host and on the nucleus: `write_bridge_locks` already writes with `safe_write`. A host `claude` boot with a stale lock replaces it too. Base keeps a read-only lock only in `_refresh_bridge_lock` (nucleus both targets, host `cursor`), where the boot returns 0. The `.cursor/` half of the sentence is true: base install exits 1 and keeps the file for every kind above | The plan states a false base behavior in the effect that the human is asked to accept | D3: "en la base la instalación falla ante un archivo de `.cursor/` y lo conserva; un lock ya lo reemplaza, y solo el refresco del lock en el boot lo conserva". Each clause measured |
| RV-63-84 | S2 | S-05 row (test list) | The row requires the notice for `.cursor/` or `rules/`, `commands/` or `agents/`, and its tests name only `.cursor` and `rules/`. Wrong form G (checks only `.cursor` and `.cursor/rules`) passes the listed tests and all of `tests/test_session_start.py` (88 passed). With `commands/` or `agents/` linked (no foreign file, or dangling) and a stale host mirror, form G runs the install and `.cursor/mcp.json` is rewritten from the template | An edge case without a test, the class of RV-63-81, second occurrence in this list. The failure it allows is the one of RV-63-78 | S-05: run the notice test for each of `.cursor`, `rules/`, `commands/` and `agents/` as a dangling link, and for each subdirectory linked to a folder with no foreign file. Measured for `commands/` and `agents/`, both shapes: 4 pass on the implementation, 4 fail on base and on form G |

### Routed to appendix 066

Meets D14: `tests/test_on_commit.py` is a framework file, the test is at base, and no plan row changes it or claims to close it (S-10 adds other tests to the file). This entry does not count in the round result line. It takes the next free KI number of the sprint; this round does not cite it, because `check_sprint_refs.py` exits 2 on an id that the KI table of `SPRINT_LOG.md` does not hold, and the round edits only this file.

| KI | Severity | Defect | Measurement | Why it does not count |
| :--- | :--- | :--- | :--- | :--- |
| next free | S2 | `test_a_child_process_past_the_time_limit_is_killed` fails when the fake `git` has not written `git.pid` within the 0.5 s limit, so the `pytest` row of the Verification table can fail with no change in the code | Whole suite, 5 runs: 2 failed on this test alone (one on base, one on the implementation) with `FileNotFoundError` on `git.pid`; alone it passes on both. With `sleep 1` before the `echo` of the fake it fails every time tried (1 run) with the same error; with a 5 s limit for that test it passes. `SHORT_LIMIT_DRIVER` is shared: raising its limit breaks `test_a_match_past_the_time_limit_exits_2`, so the child test needs its own | D14: base defect of a test |

### Claims reproduced

- Whole suite with `FILTER_REPO_BIN` set (`venv_skillopt` pytest): base 3294 passed, 2 skipped; implementation with the 16 tests 3310 passed, 2 skipped, exit 0. The 16 tests on base: 16 failed. The runs that hit the routed entry are listed above.
- "Seis tests actuales" (S-04): with no `mkdir` in `cursor_adapter.py`, 10 tests of `tests/test_cursor_adapter.py` fail; with it only in `install_cursor_bridge`, 6 fail, the six that call the helpers with a root that does not exist. With it in the write helper they pass, and the census holds one `.mkdir` of `cursor_adapter.py`, under that helper.
- `quality_audit.py hooks scripts` 0 violations; `ruff check hooks scripts` exit 0 after `--fix` of two style errors of the round's own implementation; `grep -n -e "write_text" -e "\.unlink(" scripts/cursor_adapter.py scripts/session_start.py` exit 1.
- Not measured: Windows, Linux, the Cursor agent sandbox with rename-based writes, a read-only directory or a file flag such as `uchg`, a link swapped in during a run, units other than S-03, S-04, S-11 and S-05.

### Round record

| Command | Exit |
| :--- | :--- |
| `git diff 6eb1b8c5 HEAD -- docs/sprints/063-core-pipeline/` | 0 |
| `git diff --stat 6889f52f HEAD -- scripts hooks tests claude` | 0 |
| `sh $TMPDIR/r17/setup.sh` (base and implementation) | 0 |
| `python3 -I $TMPDIR/r17/ro.py` (read-only matrix) | 0 |
| `sh $TMPDIR/r16/run.sh $TMPDIR/r17/impl` (final run) | 0 |
| `sh $TMPDIR/r16/run.sh $TMPDIR/r17/base` with the round's tests ignored (second run) | 0 |
| `python3 scripts/check_task_scope.py --current-sprint` | 0 |
| `python3 scripts/check_sprint_refs.py --current-sprint` | 0 |

**Round result**: opened RV-63-83 (S2), RV-63-84 (S2); highest S2; next round 18

## Audit round 18

Third round since the `re-plan` decision that followed round 15.

### Scope audited

`git diff c8160cd0 HEAD -- docs/sprints/063-core-pipeline/` (HEAD `c7f0d54f`): the base clause of D3, the notice cases of row S-05, `KI-063-9` in `SPRINT_LOG.md` and in "Out of scope", the header line of this file and the round 17 record. `git diff --stat c8160cd0 HEAD` lists only those three files. `git diff --stat 6889f52f HEAD -- scripts hooks tests claude` is empty, so a clone of HEAD is the base. S-03, S-04, S-11 and S-05 were implemented on a second clone under `$TMPDIR/r18` (the round 17 scripts), with tests written from the rows (not in the repository).

### Round 17 findings

| Id | Disposition | Evidence |
| :--- | :--- | :--- |
| RV-63-83 | closed | Measured on base, host and nucleus. Mode 0444 lock: `install.py --target cursor` and `--target claude` exit 0 and replace it. The boot refresh (nucleus both targets, host `cursor`) returns 0 and keeps it; the host `claude` boot reinstalls and replaces it, which is not the refresh. Mode 0444 `mcp.json`, rule, command and chat-title rule: the install exits 1 and keeps the file. Each clause of the D3 sentence holds |
| RV-63-84 | closed | The row lists the four paths as dangling links and the three subdirectories as links to a folder. Wrong form G (`.cursor` and `rules/` only) now fails four of the listed tests. The linked-lock test and the seven notice cases pass on the implementation and fail on base. Wrong forms F (`is_symlink() and is_dir()`) and H (dangling links only) fail too. Two other shapes that the row forbids are RV-63-85 and RV-63-86 |

### New findings

| Id | Severity | Place | Evidence | Consequence | Proposed change |
| :--- | :--- | :--- | :--- | :--- | :--- |
| RV-63-85 | S2 | S-05 row (test list) | The row requires the notice when `.cursor/` is a link, "roto o no", and lists `.cursor` only as a dangling link. Wrong form P (for `.cursor`, only a dangling link is refused) passes the linked lock, the seven notice cases, `tests/test_session_start.py`, `tests/test_hook_writes.py`, `tests/test_cursor_adapter.py`, `tests/test_install.py` and `tests/test_safe_write.py`. Run with `.cursor` linked to a folder and a stale host mirror: with no foreign file P runs the install and prints `Not written:`; with a foreign file P prints that the install would delete it | An edge case without a test. The two outputs are what the row forbids ("sin ejecutar", "sin afirmar que se borre nada"). Nothing outside changed in either run | See the text after this table |
| RV-63-86 | S2 | S-05 row (test list) | Each linked case of the list has no foreign file, so none tells "before counting files" from "after counting". Wrong form M (the link check runs only when the count finds nothing) passes the same tests as P. With `.cursor/rules` linked to a folder that holds a foreign file, M prints "it would delete .cursor/rules/x.mdc ... That command deletes each file named above", and does not name the link | An edge case without a test. The failure it allows is the false statement of RV-63-76 | See the text after this table |

Proposed change for both (one edit of S-05): replace the hand list with the full product, as `agents.md §1 fail_closed_claims` asks at a second occurrence of one family (the family of RV-63-79, RV-63-81 and RV-63-84): the notice test for each of `.cursor`, `rules/`, `commands/` and `agents/`, each as a dangling link, as a link to a folder with no foreign file and as a link to a folder with a foreign file (12 cases); each case asserts that the note names the link, asks to delete it and claims no deletion, that the install did not run and that `.cursor/mcp.json` is unchanged when it exists. Measured: the 12 cases and the linked lock pass on the implementation and all 13 fail on base; F fails 4, G 6, H 8, P 2 and M 4.

### KI-063-9

Described and routed correctly. `tests/test_on_commit.py` and the test are at base, no plan row changes that test (S-10 adds others to the file), and D14 sends such a defect to appendix 066. Row C-01 covers it with "una por cada otro KI que derive D14". `SPRINT_LOG.md` (`S2`, appendix 066) and "Out of scope" agree. Measured on a clone of base: the test passes alone, and with `sleep 1` before the `echo` of the fake `git` it fails with `FileNotFoundError` on `git.pid`. The two whole-suite runs of this round did not hit it.

### Cross-references

The seven cases of S-05 are four dangling links and three linked folders, as the row states. D3, the S-05 row, "Out of scope", the KI table and the header of this file agree. No other disagreement found in the diff.

### Claims reproduced

- Whole suite with `FILTER_REPO_BIN` set (`venv_skillopt` pytest): base 3294 passed, 2 skipped; implementation with 20 added tests 3314 passed, 2 skipped. The 16 tests that the rows list (S-03 2, S-04 4, S-11 2, S-05 8) fail on base. The `.cursor` foreign-file case was added after the whole-suite run and ran on its own.
- `quality_audit.py hooks scripts` 0 violations; `ruff check hooks scripts` reports 2 fixable errors in the throwaway implementation (as in round 17); `grep -n -e "write_text" -e "\.unlink(" scripts/cursor_adapter.py scripts/session_start.py` exit 1.
- The census entry of `tests/test_hook_writes.py` in the throwaway implementation was moved by hand to the write helper that holds the root `mkdir`.
- Not measured: Windows, Linux, the Cursor agent sandbox, a read-only directory or a file flag such as `uchg`, a link swapped in during a run, units other than S-03, S-04, S-11 and S-05.

### Round record

| Command | Exit |
| :--- | :--- |
| `git diff c8160cd0 HEAD -- docs/sprints/063-core-pipeline/` | 0 |
| `git diff --stat c8160cd0 HEAD` | 0 |
| `git diff --stat 6889f52f HEAD -- scripts hooks tests claude` | 0 |
| `sh $TMPDIR/r18/setup.sh` (base and implementation) | 0 |
| `python3 $TMPDIR/r18/ro.py` (read-only matrix on base) | 0 |
| `python3 scripts/check_task_scope.py --current-sprint` | 0 |
| `python3 scripts/check_sprint_refs.py --current-sprint` | 0 |

**Round result**: opened RV-63-85 (S2), RV-63-86 (S2); highest S2; next re-plan with human

**Human decision**: 2026-12-27; re-plan

The human approved the proposed change of round 18: the S-05 test list becomes the full product of four paths and three link states (12 cases). The design, the units and their order do not change. Round 19 audits the diff of this correction.

## Audit round 19

First round since the `re-plan` decision that followed round 18.

### Scope audited

`git diff b8d386ef HEAD -- docs/sprints/063-core-pipeline/` (HEAD `008b00ff`): the test list of row S-05, the header line of this file, the decision line that follows round 18 and its paragraph. `git diff --stat b8d386ef HEAD` lists only `IMPLEMENTATION_PLAN.md` and this file. `git diff --stat 6889f52f HEAD -- scripts hooks tests claude` is empty, so a clone of HEAD is the base. S-03, S-04, S-11 and S-05 were implemented on a second clone under `$TMPDIR/r19` with the implementation scripts of rounds 17 and 18; the tests of this round were written from the row text of HEAD (not in the repository).

### Round 18 findings

| Id | Disposition | Evidence |
| :--- | :--- | :--- |
| RV-63-85 | closed | The row lists `.cursor` in the three link states. Wrong form P (for `.cursor`, only a dangling link is refused) now fails the two linked-folder cases of `.cursor`. Forms F, G and H fail 4, 6 and 8 of the 12 cases. The 12 cases and the linked lock pass on the implementation (13 passed) and all 13 fail on base |
| RV-63-86 | closed | The row has a foreign-file case for each of the four paths. Wrong form M (the link check runs only when the count finds nothing) fails those four cases, when the foreign file is one that the count sees (`x.mdc` under `rules/`, `x.md` under `commands/` and `agents/`). The wording that leaves this choice open is RV-63-88 |

### New findings

| Id | Severity | Place | Evidence | Consequence | Proposed change |
| :--- | :--- | :--- | :--- | :--- | :--- |
| RV-63-87 | S2 | S-05 row (test list) | The row requires the notice for a link "roto o no". Its three states are a dangling link, a link to a folder without a foreign file and a link to a folder with one. No case is a link to a regular file. Wrong form Q (`path.is_symlink() and not path.is_file()`) passes the 12 cases and the linked lock. With `.cursor/rules` linked to a file and a stale host mirror, Q runs the install: `Not written:` is printed and `.cursor/mcp.json` is rewritten | An edge case without a test. The row forbids both outputs ("sin ejecutar", "así el boot no reescribe `.cursor/mcp.json`"). Nothing outside the project changed. The plain predicate `is_symlink()` handles the case; only a narrowed predicate fails. The three states were the proposal of round 18, so that proposal was incomplete | See the text after this table |
| RV-63-88 | S3 | S-05 row (test list) | "un archivo ajeno" does not say that the file is one that the install would delete. With the foreign file `x.txt`, form M passes the 12 cases | Wording. An implementer can write the four cases so that they do not tell "before counting files" from "after counting" | See the text after this table |

Proposed change for both (one edit of S-05): state the test list as the full product of four paths and four link targets (16 cases): "cada uno de `.cursor`, `rules/`, `commands/` y `agents/` como enlace roto, como enlace a un archivo, como enlace a una carpeta sin archivos ajenos y como enlace a una carpeta con un archivo que la instalación borraría". The code of the tests is two stacked `parametrize` lists, so a path or a target cannot be left out of one combination. Measured: the 16 cases and the linked lock pass on the implementation and all 17 fail on base; F fails 8, G 8, H 12, P 3, M 4 and Q 4.

### Cross-references

The row says twelve cases and lists four paths in three states. The paragraph that follows the decision line of round 18 says the same. The header of this file ("audit rounds 1 to 18") agrees with the records. No other file of the sprint states a case count for S-05. D3, S-03, S-04 and S-11 are not changed by the diff, and no contradiction with them was found.

### Claims reproduced

- `tests/test_session_start.py`, `tests/test_hook_writes.py`, `tests/test_cursor_adapter.py`, `tests/test_install.py`, `tests/test_safe_write.py` and the 17 tests of this round on the implementation: 227 passed, 2 skipped, 1 failed. The failure is `test_hook_writes_go_through_the_helper_or_are_reviewed`: the throwaway implementation keeps the census entry of the root `mkdir` under `install_cursor_bridge`, and the code holds it under `_put`. S-04 requires that move; this round did not apply it.
- Not measured: the whole suite (the diff changes only a test list), Windows, Linux, the Cursor agent sandbox, a read-only directory or a file flag such as `uchg`, a link loop, a link to a special file, a link swapped in during a run, units other than S-03, S-04, S-11 and S-05.

### Round record

| Command | Exit |
| :--- | :--- |
| `git diff b8d386ef HEAD -- docs/sprints/063-core-pipeline/` | 0 |
| `git diff --stat b8d386ef HEAD` | 0 |
| `git diff --stat 6889f52f HEAD -- scripts hooks tests claude` | 0 |
| `sh $TMPDIR/r19/setup.sh` (base and implementation) | 0 |
| `sh $TMPDIR/r19/mut.sh` (17 tests on implementation, base and six wrong forms) | 0 |
| `sh $TMPDIR/r19/q.sh` (form Q on the row suites; form M with `x.txt`) | 0 |
| `python3 scripts/check_task_scope.py --current-sprint` | 0 |
| `python3 scripts/check_sprint_refs.py --current-sprint` | 0 |

**Round result**: opened RV-63-87 (S2), RV-63-88 (S3); highest S2; next round 20

## Audit round 20

Second round since the `re-plan` decision that followed round 18.

### Scope audited

`git diff 008b00ff HEAD -- docs/sprints/063-core-pipeline/` (HEAD `16a5f72a`): the test list and the behavior clause of row S-05, the header line of this file and the round 19 record. `git diff --stat 008b00ff HEAD` lists only `IMPLEMENTATION_PLAN.md` and this file. `git diff --stat 6889f52f HEAD -- scripts hooks tests claude` is empty. The measurements ran on two clones of this repository checked out at `6889f52f` under `$TMPDIR/r20v`; on one of them S-03, S-04, S-11 and S-05 were implemented with the throwaway scripts of round 16 and the root `mkdir` in the write helper. The 16 cases of this round were written from the row text of HEAD (not in the repository).

### Round 19 findings

| Id | Disposition | Evidence |
| :--- | :--- | :--- |
| RV-63-87 | closed | The row lists a link to a file for each of the four paths, and the behavior clause states `Path.is_symlink()` without regard to the target. Wrong form Q (`is_symlink() and not is_file()`) fails the four link-to-file cases. The 16 cases and the linked lock pass on the implementation (17 passed) and all 17 fail on base |
| RV-63-88 | closed | The row says "un archivo que la instalación borraría", so a file such as `x.txt` no longer satisfies the case. With `x.mdc` under `rules/`, `x.md` under `commands/` and `agents/`, and `rules/x.mdc` for `.cursor`, `_cursor_prunable_files` lists the file in all four cases, and wrong form M (the link check runs only when the count finds nothing) fails those four. Residue: RV-63-89 |

The behavior clause added by the main session was measured. Wrong forms F (`is_symlink() and is_dir()`) fails 8 of the 16 cases, G (only `.cursor` and `rules/`) 8, H (only dangling links) 12, P (for `.cursor`, only dangling) 3, M 4 and Q 4. A link to itself, which no listed case holds, gets the notice on the implementation for each of the four paths (on base the install exits 1 and the boot stops with 2). No contradiction was found with D3: its rejected alternative is `is_symlink()` as the protection of a write, and here the call only chooses an advisory, while the writes stay in `safe_write` (S-04). S-04 and S-11 are unchanged by the clause, which applies to a host only, as before.

### New findings

| Id | Severity | Place | Evidence | Consequence | Proposed change |
| :--- | :--- | :--- | :--- | :--- | :--- |
| RV-63-89 | S3 | S-05 row (test list): "un archivo que la instalación borraría" | S-05 runs after S-04, whose row says that a `Refused` neither writes nor deletes through that path. Measured on the implementation: `install.py --target cursor` with the foreign file behind a linked `.cursor`, `rules/`, `commands/` or `agents/` exits 4 and keeps the file. The install of that tree deletes no such file; the file meant is one that the count `_cursor_prunable_files` lists (and that the base install deletes) | Wording. No wrong form was found that this phrase lets pass, and the file that fits the intended reading is the same one | "como enlace a una carpeta con un archivo que `_cursor_prunable_files` lista". Measured: the files of the four passing cases are the ones that the function returns |

### Routed to appendix 066

Meets D14: `scripts/bridge_state.py` and `scripts/session_start.py` hold the behavior at base, no plan row introduces it, and no row claims to close it. S-05 speaks of links and of what `_cursor_withheld_note` returns, and this failure happens before that function is called, with or without a link. This entry does not count in the round result line. It takes the next free KI number of the sprint; this round does not cite one, because it edits only this file.

| Id | Severity | Defect | Measurement | Proposed change |
| :--- | :--- | :--- | :--- | :--- |
| RV-63-90 | S2 | A host `.cursor` directory without search permission ends the boot bridge step in a `PermissionError` instead of an advisory: `bridge_stale` calls `is_dir()` on its members outside any handler | `_bridge_triage(fw, "cursor")` after `chmod 000 .cursor`: `raised PermissionError` on base and on the implementation. The same for `.cursor` linked to a folder of mode 000 or 600. `run_boot` calls the triage with no handler (read, not run). Nothing is written | A KI with destination appendix 066 (row C-01, "una por cada otro KI que derive D14"): catch the error in the triage and return an advisory |

### Cross-references

D3, S-03, S-04, S-11 and S-05 agree. `grep` over the sprint files found no other statement of the number of S-05 cases outside the earlier audit records. The header of this file ("audit rounds 1 to 19") agrees with the records. The counts of the round 19 record were reproduced (below).

### Claims reproduced

- "16 cases and the linked lock pass on the implementation and all 17 fail on base; F fails 8, G 8, H 12, P 3, M 4 and Q 4": reproduced with the tests of this round.
- `tests/test_session_start.py`, `tests/test_hook_writes.py`, `tests/test_cursor_adapter.py`, `tests/test_install.py` and `tests/test_safe_write.py` on the implementation, without the tests of this round: 210 passed, 2 skipped, 1 failed. The failure is `test_hook_writes_go_through_the_helper_or_are_reviewed`, the census entry that round 19 explains (the throwaway implementation does not move it as S-04 requires).

### Not measured

The whole suite (the diff changes only one plan row), Windows, Linux, the Cursor agent sandbox, a file flag such as `uchg`, a link to a FIFO or a socket, a link swapped in during a run, `run_boot` with the unreadable directory, and units other than S-03, S-04, S-11 and S-05.

### Round record

| Command | Exit |
| :--- | :--- |
| `git diff 008b00ff HEAD -- docs/sprints/063-core-pipeline/` | 0 |
| `git diff --stat 008b00ff HEAD` | 0 |
| `git diff --stat 6889f52f HEAD -- scripts hooks tests claude` | 0 |
| `sh $TMPDIR/r20v/run.sh` (base, implementation, 17 tests, probes, six wrong forms, row suites) | 0 |
| `sh $TMPDIR/r20v/extra.sh` (files listed by the count; unreadable directory without a link) | 0 |
| `python3 scripts/check_task_scope.py --current-sprint` | 0 |
| `python3 scripts/check_sprint_refs.py --current-sprint` | 0 |

**Round result**: opened RV-63-89 (S3); highest S3; next human approval

**Human decision**: 2026-12-27; approval

The human approved the plan at `575331fb` with these points of the approval request:

- An exception to the open-`S0` rule of `rules/qa_and_testing.md` section 4 (D14): Sprint 063 may merge and deploy with `KI-062-39` and `KI-063-3` to `KI-063-8` open. The merge and the deployment are asked for separately.
- Sprint order 063, 066, 064 (D2).
- The effect of D3 on read-only files of `.cursor/` and on bridge locks.
- RV-63-89 (`S3`): applied without another round.
- `KI-063-9` and `KI-063-10` (`S2`): appendix 066.

## Quality Gate remediation

Human decision, 2026-12-27: revert I-05 and I-06, with destination appendix 066 and not 064. R1-4, R1-5 and R1-6 (`S3`) are not changed.

| ID | Subject | Change | Committer | Status |
| :--- | :--- | :--- | :--- | :--- |
| QG1-1 | `hooks/on_commit.py` | R1-3: revert I-06, built on I-05, with its tests in `tests/test_on_commit.py`; abort criterion 1 | main session | ✅ `e7a5bb17` |
| QG1-2 | `hooks/on_commit.py` | R1-3: revert I-05, with its tests in `tests/test_on_commit.py`; abort criterion 1 | main session | ✅ `ba06b7aa` |
| QG1-3 | `rules/project_topology.md` | R1-2: section 4, `gh` row | main session | ✅ `13476205` |
| QG1-4 | `agents/devops_agent.md` | R1-2: row `secret_sovereignty` | main session | ✅ `27378aa2` |
| QG1-5 | `docs/architecture/GITHUB_BROKER_BLUEPRINT.md` | R1-2: row Claim limit | main session | ✅ `212121ef` |
| QG1-6 | `docs/guides/GITHUB_BROKER_SETUP_GUIDE.md` | R1-2: the sentence on enumerated boundary claims is deleted | main session | ✅ `b3b622d5` |
| QG1-7 | `docs/audits/HARNESS_PORTABILITY_AUDIT.md` | R1-1: an id of section 6 on each `not measured` line; rows N17 to N23 | main session | ✅ `1745e8d9` |
| QG1-8 | `docs/roadmaps/core/pipeline/021-030-program-queue.md` | R1-1 and R1-3: destinations in appendices 063, 064 and 066 | main session | ✅ `fb8deec1` |
| QG1-9 | `docs/sprints/062-core-pipeline/SPRINT_LOG.md` | R1-3: `KI-062-32` and `KI-062-33` open again | main session | ✅ `9929a1e6` |
| QG1-10 | `docs/sprints/063-core-pipeline/IMPLEMENTATION_PLAN.md` | R1-3: abort criterion 1 applied | main session | ✅ `5e9ae3e4` |
| QG2-1 | `docs/audits/HARNESS_PORTABILITY_AUDIT.md` | R2-1: row X1 cites `block()` by name | main session | ✅ `cebe4b2f` |
| QG2-2 | `docs/decisions/ADR-0041-harness-policy.md` | R2-2: section 2.2 amends `ADR-0025` | main session | ✅ `0ecb87d1` |
| QG2-3 | `docs/decisions/ADR-0025-github-app-broker.md` | R2-2: `Amended by ADR-0041` on three clauses | main session | ✅ `f92b4581` |
| QG2-4 | `docs/sprints/063-core-pipeline/IMPLEMENTATION_PLAN.md` | R2-2: D8 and documentary impact | main session | ✅ `db196385` |
