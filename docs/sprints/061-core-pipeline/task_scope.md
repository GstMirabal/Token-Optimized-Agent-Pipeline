# Task Scope — Sprint 061 (core-pipeline)

Source: `docs/sprints/061-core-pipeline/IMPLEMENTATION_PLAN.md` (`## Work`: 30 rows P-01, P-02, G-01..G-16, C-01..C-05, R-01..R-07, G-15 added by re-plan 4 `759665d`, G-16 by re-plan 5 `e0daef3`; `## Design` D1-D15; `## Abort criterion`), HEAD `c4691543` for round 1 and `cb0797e0` for round 2 (P-02 entered the plan there). Unit count: the 30 ids of the three Work tables of the plan (`## Work` section only; `check_task_scope.py` `plan_work_ids` reads the same section and the check below reports any id on one side only).
Staffing authority: `agent_assignment.md` (Phase 4.1, `9bf59f27`, updated by `264bf501`): no disagreement with the plan, so the plan's `Assignee (proposed)` column is used verbatim (`implementer_agent` 12, `doc_orchestrator` 17, `orchestrator` 1 for the 30 units that file counts, P-02, G-15 and G-16 included; `grep -c "^| [PGCR]-[0-9].*doc_orchestrator"` over the plan returns 17). `skill_assignment.md` (Phase 4.2, `c4691543`, updated by `89ce91ed`) was read: it assigns no skill that adds a Work row.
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
| G-11, C-04, R-06, G-16 | `modify/doc/low` | 2798 |

Segments (sums in file row order, `Suspend after: yes` zeroes the sum after that unit is counted):

| Segment closes at | Accumulated `Est. cost` | Why there |
| :--- | :--- | :--- |
| G-02 | 239074 | Round 2 cut, moved from G-03: P-01, P-02, G-01, G-02 (4613 + 115354 + 3753 + 115354); margin 3374 to 242448. G-03 would reach 243687, which is 1239 over 242448 (round 1 had P-01, G-01, G-02, G-03 = 239934 with G-01 at 115354 as `create/doc`; P-02 adds 115354 and G-01 falls to 3753), so the cut is arithmetic |
| G-12 | 204789 | Round 2: G-03..G-12 (4613 + 15109 + 10101 + 33574 + 3753 + 115354 + 7867 + 7867 + 2798 + 3753; round 1 segment 200176 plus G-03 4613); G-13 would reach 320143, so the cut is arithmetic |
| G-16 | 187154 | G-13, G-14, G-15, G-16 (115354 + 66204 + 2798 + 2798); the end of Wave 1. Re-plan 4: M2 failed, so G-14 runs (no skip case), and G-15 is added after it. Re-plan 5: G-16 is added after G-15 and the cut moves from G-15 to G-16 to keep the Wave 1 barrier. C-01..R-05 after G-16 would reach 251306 (187154 + 64152), over 242448, so a cut is required by arithmetic |
| C-05 | 74456 | C-01..C-04, R-01..R-07, C-05 (10101 + 4613 + 10101 + 2798 + 7867 + 10101 + 10101 + 4717 + 3753 + 2798 + 3753 + 3753); the last unit of the sprint: Phase 7 gates run in fresh dispatches after it |

## Work

Status values: ⏳ pending, ✅ committed (short SHA). Risk and Operation are transcribed from the plan. No `Depends on` column: the plan states no dependency between units except the same-file order below, so units run in series in table order. The three tables are the plan's three Work tables (a table is a barrier for `check_task_scope.py`).

### Human-decided commits before the plan units (KI-061-01, KI-061-02)

These two rows are not plan units: the plan `## Work` section has no row for them, and a row with the Work-table header (`File`, `Operation`, `Risk`, `Assignee`) and an id absent from the plan makes `check_task_scope.py` exit `2` (measured, RV-61-03). The table below therefore uses the headers `Subject` and `Committer`, so `jurisdictional_lock` is still read from it by file name, but the script neither sums nor schedules them. Each lands in its own commit by the main session, which does not edit either file, before P-01 starts; no `Est. cost` is counted (a commit of an existing edit reads no source).

| # | Subject | Operation | Risk | Committer | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| KI-061-02 | `CHANGELOG.md` | commit the existing edit (H-010 entry cites `ee672119`) as `docs(changelog)`; do not edit | low | main session | ✅ 540514e |
| KI-061-01 | `docs/plans/061_PHASE1_DEBATE.md` | commit the untracked file as `docs(plan)`; do not edit | low | main session | ✅ 445c4dc |

### Precondition

| # | File | Operation | Risk | Assignee | Model | Effort | Est. cost | Suspend after | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| P-01 | `config/model_tiers.json` | modify — `catalog_snapshot.cli_version` `2.1.345`, aliases confirmed by the human (D10); done when `make verify` exits `0` or a new failure is recorded as a KI | low | `implementer_agent` | sonnet | medium | 4613 | | ✅ 506792bd |
| P-02 | `docs/sprints/061-core-pipeline/GITHUB_ACCESS_MEASUREMENT.md` | create — manual install section before G-01 (RV-61-02, human decision 2026-12-15): the human creates a GitHub App in `app` mode (D2: Callback URL `http://localhost/callback`, Device Flow on, Contents and Pull requests RW, Actions R, Metadata R, no webhook), installs it on one host repository, downloads `github-mcp-server` `v2.3.0`, checks its sha256 against the release checksums file, registers it with `claude mcp add --scope local github` in a host project of the human's choice and logs in; if the login without a secret fails with `incorrect_client_credentials` (measured 2026-12-17, `68effa36`), the human generates the App client secret, reads it with `read -s` into a shell variable (the value stays out of the history, the command with the variable name does not) and registers again with `-e GITHUB_OAUTH_CLIENT_SECRET="$<variable>"`; the value travels in the argv of the running `claude mcp add` process (a vector M1 enumerates; `4148e7ce`); the file records version, comparison result and `claude mcp list` output, no host name or path and no App name, owner or Client ID (`RA-15`); which modes G-03, G-04, G-08 and G-13 build is decided by abort criterion 1 (M1 and M3); done when the sha256 matches and `claude mcp list` shows the server connected, else the sprint stops and returns to Phase 1 | medium | `doc_orchestrator` | sonnet | medium | 115354 | | ✅ d711509 |

### Wave 1 — GitHub access

| # | File | Operation | Risk | Assignee | Model | Effort | Est. cost | Suspend after | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| G-01 | `docs/sprints/061-core-pipeline/GITHUB_ACCESS_MEASUREMENT.md` | modify — with the server installed in P-02: M1 (App user-token reach, read in the host and `404`/`403` on a private repository without the App; login with the secret of the local registration; enumeration of the read vectors of that secret from the host agent, each with its literal result: `cat` of `~/.claude.json`, the Read and Grep tools on it, `claude mcp get github` and `claude mcp list` from the sandbox (only an output showing `Local config` counts; the project-scope `github` entry is that of `KI-061-04`), `ps -E`/`ps eww` of the server process from the sandbox, `ps` from the sandbox while the human runs a test `claude mcp add -e` (argv of the child process; `dc2fe449`); the MCP server runs outside the sandbox (`F-055-N1`), recorded as an unclosed vector; the file also records the host `.agents` tag and `rg -n "claude.json" .claude/settings.json` in the host, which must show the `v4.43.0` or later rules; `4148e7ce`), M2, write-vector enumeration, D6 reads, L1, M3 after M1 (the human registers a second server `github-builtin` on the same host with the P-02 binary, `claude mcp add --scope local github-builtin -- <binary> stdio --read-only`, no `--oauth-client-id`, and logs in; M3 records connected or literal error and the result of reading the M1 repository without the App with that token, the reach; then the human runs `claude mcp remove github-builtin` and the file records its output), R1 (the main session builds the pre-filled registration link with the P-02 parameters from the docs.github.com page "Registering a GitHub App using URL parameters" and writes it in the file with placeholders; the human opens it and creates a test App; R1 records which parameters GitHub applied, the rest stay manual steps that G-13 copies from this file); the file holds no repository name, remote URL, or App name, owner or Client ID (`RA-15`) (the main session measures, the assignee writes the file) | high | `doc_orchestrator` | sonnet | medium | 3753 | | ✅ 0e7842f |
| G-02 | `docs/architecture/GITHUB_ACCESS_BLUEPRINT.md` | create — module blueprint before the code | low | `doc_orchestrator` | sonnet | medium | 115354 | yes | ✅ 645bfdd |
| G-03 | `config/github_mcp.json` | create — version, sha256, `tools` allowlist (with `repository_ruleset_read` and `get_job_logs`), `--toolsets` with `governance` and `actions`, lockdown repositories, install directory, `app` and `builtin` modes with their arguments (D2); done when the D5 command prints `False False` and `python3 -I -c "import json;print(sorted(json.load(open('config/github_mcp.json'))['modes']))"` prints the modes that abort criterion 1 leaves in 061 | low | `implementer_agent` | sonnet | medium | 4613 | | ✅ f530f05 |
| G-04 | `scripts/install_github_mcp.py` | create — download, verify sha256, install, register; `--mode app --client-id <id>` or `--mode builtin`, no default mode (no `--mode` exits `2`); in `app` the client secret comes from `GITHUB_OAUTH_CLIENT_SECRET` in the environment or, with a terminal, from `getpass`, never from an argument of the script, neither source exits `2`, and the registration passes `-e GITHUB_OAUTH_CLIENT_SECRET=<value>` in the argv of the child `claude mcp add` process (a vector M1 enumerates), the script writing the value to no disk file (`4148e7ce`); `--mode builtin` without `--accept-all-repositories` prints the reach measured in M3 and exits `2` without registering anything, with no interactive prompt so it works without a terminal (D2); paired test `tests/test_install_github_mcp.py` in the same commit (companion, not a second subject) | high | `implementer_agent` | sonnet | medium | 15109 | | ✅ cf90dfa |
| G-05 | `claude/settings.hooks.json` | modify — `denyWrite`, `permissions.deny` of `~/.config/agents-github` and of the file and ruleset MCP tools (D4, D5); done also requires a literal Write and Edit rejection on `~/.config/agents-github/` in a host with the template, else at acceptance (re-plan 3) | medium | `implementer_agent` | sonnet | medium | 10101 | | ✅ fc0acef (host Write and Edit rejection measured at acceptance, abort criterion 3) |
| G-06 | `scripts/check_github_posture.py` | create — rulesets, tags, `bypass_actors` from `--rulesets-json`; `--rulesets-error` with the private Free `403` exits `2` unless `--accepted-risk-adr` names an existing ADR containing `rulesets` (D6, re-plan 3); every other input exits `2` with its cause named, one test per input (RV-61-30, `b4df1884`); paired test `tests/test_check_github_posture.py` in the same commit | medium | `implementer_agent` | sonnet | medium | 33574 | | ✅ 42381db |
| G-07 | `workflows/repository_hardening_workflow.md` | modify — human steps (rulesets, `delete_branch_on_merge` in the web, the three private Free choices of D6), `dependency-advisories` required after the 061 merge, `check_github_posture.py` as invoker | medium | `doc_orchestrator` | sonnet | medium | 3753 | | ✅ 50ccd7d |
| G-08 | `docs/decisions/ADR-0038-github-access.md` | create — D2-D7 and D14, with the two D2 modes and why `app` is recommended; amends `ADR-0025` and `ADR-0019` D2; done when `verify_references.py` and `check_absolute_paths.py` exit `0` | medium | `doc_orchestrator` | sonnet | medium | 115354 | | ✅ 0829d43 |
| G-09 | `agents.md` | modify — `RA-09` and the `devops_agent` row, no added lines (`wc -l agents.md` = 179 at base) | medium | `doc_orchestrator` | sonnet | medium | 7867 | | ✅ fa51d47 |
| G-10 | `rules/project_topology.md` | modify — rows `S-5` (`gh`, `git push`): in a host the branch push is a human step outside the sandbox (D3, re-plan 4); done when `rg -n "branch push is a human step" rules/project_topology.md` exits `0`, and `verify_references.py` and `make verify` exit `0` | medium | `doc_orchestrator` | sonnet | medium | 7867 | | ✅ 76f50d7 |
| G-11 | `agents/devops_agent.md` | modify — GitHub operations through the project MCP; in a host the agent prepares `git push origin <branch>` and the human runs it outside the sandbox (D3, re-plan 4); broker only in the nucleus until 062; done when `rg -n "branch push is a human step" agents/devops_agent.md`, `check_model_tiers.py` and `make verify` exit `0` | low | `doc_orchestrator` | sonnet | medium | 2798 | | ✅ c8101e3 |
| G-12 | `workflows/deployment_workflow.md` | modify — host branch: `git push origin <branch>` as a human step outside the sandbox with the command prepared by the agent (D3, re-plan 4), plus MCP (PR, status, merge); nucleus unchanged (D7); done when `rg -n "branch push is a human step" workflows/deployment_workflow.md`, `map_workflows.py --check` and `verify_references.py` exit `0` | medium | `doc_orchestrator` | sonnet | medium | 3753 | yes | ✅ 2220b78 |
| G-13 | `docs/guides/GITHUB_ACCESS_GUIDE.md` | create — per operating system: table of the two D2 modes with their reach; `app` mode: create the App from the pre-filled link built in G-01 (R1) plus the manual steps R1 leaves and the warning that an unreplaced name placeholder creates an App with that literal name, generate the client secret (never the private key), install it on the repository; `builtin` mode: the reach measured in M3 before the command; `install_github_mcp.py`, session restart, browser authorization, rulesets, and the branch push as a human terminal step outside the sandbox with the cause measured in M2 (D3, re-plan 4); done when `rg -n "branch push is a human step" docs/guides/GITHUB_ACCESS_GUIDE.md`, `verify_references.py` and `check_absolute_paths.py` exit `0` | medium | `doc_orchestrator` | sonnet | medium | 115354 | | ✅ c947e63 |
| G-14 | `scripts/github_broker.py` | modify — active, M2 failed (G-01 `0e7842f`); protects the nucleus broker `push_branch`, the only one in 061 (D3, D7, re-plan 4): `push_branch` requires each root commit of the tip in the destination `root_commits`; test in `tests/test_github_broker.py`, `fix(` commit | high | `implementer_agent` | sonnet | medium | 66204 | | ✅ 373c52a |
| G-15 | `docs/decisions/ADR-0038-github-access.md` | modify — re-plan 4: every host push text of the ADR (section 2.3 row `ADR-0025` D1, section 2.1 row D3, section 3 host push rows incl. "no other path in 061", section 5 "Push" rows; broker per host added as rejected) states the human push outside the sandbox with the cause measured in M2; done when `rg -n "branch push is a human step"` exits `0`, `rg -n "no other path in 061"` and `rg -n "from the session \(chosen\)"` exit `1` on the ADR, and `verify_references.py` and `check_absolute_paths.py` exit `0` | low | `doc_orchestrator` | sonnet | medium | 2798 | | ✅ a5c4131 |
| G-16 | `docs/guides/GITHUB_BROKER_SETUP_GUIDE.md` | modify — re-plan 5, after G-14 (`373c52a`): a `root_commits` row in the `config.json` field table of section 3.4 (non-empty list of 40-hex SHAs, value of `git rev-list --max-parents=0 HEAD` in a clone of the repository with `main` at the tip, never `--all`, which would include roots of foreign refs fetched into the clone; required by `push_branch` only); step 1 of that section names five fields; step 3 also checks that `root_commits` is a non-empty list of 40-hex SHAs; a troubleshooting row for each `push_branch` refusal G-14 added (`root_commits` missing or malformed, and an unlisted root commit); every citation of `scripts/github_broker.py` in the guide, the `Read at` column of the field table included, names the function or constant instead of line numbers, which were already wrong before G-14 (RV-61-42); done when `rg -n "^\| .root_commits. \|"`, `rg -n "not listed in .root_commits."` and `rg -n "five fields"` exit `0`, `rg -n "four fields"`, `rg -n "github_broker\.py.? lines? [0-9]"` and `rg -n "\| lines? [0-9]"` exit `1` on the guide, the step 3 command exits `0` on a test `config.json` in `$TMPDIR` with `root_commits` and `2` on the same file without that key, with `root_commits: []` and with a 39-character SHA (RV-61-46), and `verify_references.py` and `check_absolute_paths.py` exit `0` | low | `doc_orchestrator` | sonnet | medium | 2798 | yes | ✅ 777bd81 |

### Wave 2 — green CI and deployment without breaks

| # | File | Operation | Risk | Assignee | Model | Effort | Est. cost | Suspend after | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| C-01 | `requirements-skillopt.txt` | modify — `skillopt[claude]` without `webui`, closure and hashes regenerated, header updated (D8); done when `check_dependency_advisories.py --check` exits `0` | medium | `implementer_agent` | sonnet | medium | 10101 | | ✅ 641bcf0 |
| C-02 | `config/advisory_exceptions.json` | create — empty list with schema (D9) | low | `implementer_agent` | sonnet | medium | 4613 | | ✅ 044872f |
| C-03 | `scripts/check_dependency_advisories.py` | modify — read exceptions, exit `2` on an expired or incomplete one (D9); test in `tests/test_check_dependency_advisories.py` | medium | `implementer_agent` | sonnet | medium | 10101 | | ✅ c47f17b |
| C-04 | `docs/hotfixes/H-010-broker.md` | modify — `Resolved` with PR #104 and `ee672119`; the remote `hotfix/H-010` deletion is written only with the human's output proving it (RV-61-05) | low | `doc_orchestrator` | sonnet | medium | 2798 | | ✅ eec5c0d |
| R-01 | `agents.md` | modify — `RA-08`: merge commit at deployment and hotfix, squash prohibited in the merge (D12) | medium | `doc_orchestrator` | sonnet | medium | 7867 | | ✅ 47bf711, cfbbef1 |
| R-02 | `scripts/check_changelog_tags.py` | modify — check 3: each SHA cited from `[Unreleased]`/`4.44.0` resolves with `git cat-file -e`; shallow clone exits `2`; test in `tests/test_check_changelog_tags.py`, `fix(` commit (D12) | medium | `implementer_agent` | sonnet | medium | 10101 | | ✅ 8b95f42 |
| R-03 | `scripts/check_role_artifact.py` | modify — `--owner-commit seal`; test in `tests/test_check_role_artifact.py`, `fix(` commit (D13) | medium | `implementer_agent` | sonnet | medium | 10101 | | ✅ 0f442d7 |
| R-04 | `tests/test_branch_sovereignty.py` | modify — case of a branch integrated by merge commit in `audit` and `prune` (D12) | low | `implementer_agent` | sonnet | medium | 4717 | | ✅ 6fe152a |
| R-05 | `workflows/deployment_workflow.md` | modify — `pr_flow` with `merge_method: merge`, `get_job_logs`, `ledger_seal` step (1) with `--owner-commit seal`, squash texts (D12, D13, D14) | medium | `doc_orchestrator` | sonnet | medium | 3753 | | ✅ c0d1820 |
| R-06 | `workflows/close_workflow.md` | modify — squash texts of phases 5.5 and 6 (D12) | low | `doc_orchestrator` | sonnet | medium | 2798 | | ✅ dfdedb4 |
| R-07 | `workflows/repository_hardening_workflow.md` | modify — phase 8: `enforcement`, `actor_id`, `bypass_mode`, stop rules (D15) | medium | `doc_orchestrator` | sonnet | medium | 3753 | | ✅ 28e76fa |
| C-05 | `docs/roadmaps/core/pipeline/021-030-program-queue.md` | modify — appendix 061 closed, appendices 062 and 063, purge ticket reference | medium | `orchestrator` | sonnet | medium | 3753 | yes | ✅ cab8b3f |

### Quality Gate remediation — QA round 1 (human decision 2026-12-21)

Not plan units: same `Subject`/`Committer` headers as the KI rows, so `check_task_scope.py` neither sums nor schedules them. Each lands in its own commit, in table order.

| # | Subject | Operation | Risk | Committer | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| QG1-1 | `docs/sprints/061-core-pipeline/SPRINT_LOG.md` | transcribe the QA round 1 row and its S0-S2 finding rows (QA61-01, QA61-02, QA61-03); done when `check_gate_log.py` exits 0 | low | main session | ✅ 0526e63 |
| QG1-2 | `docs/sprints/061-core-pipeline/IMPLEMENTATION_PLAN.md` | QA61-01: restate the `check_github_posture.py` Verification row to the delivered flags, a measured positive control, and the `dependency-advisories` requirement `not measurable` by the script with its human criterion; done when `audit_plan.py` exits 0 | low | main session | ✅ bb9e976 |
| QG1-3 | `workflows/repository_hardening_workflow.md` | QA61-02 (human decision 2026-12-21, replaces the `scripts/map_workflows.py` fix): put `<!-- map_workflows:skip-table -->` before the two Phase 9 detail tables (Step/Actor and Exit/Host action), regenerate `docs/guides/WORKFLOWS_STEP_MAP_GUIDE.md`; done when `map_workflows.py --check` exits 0 and the guide has no `(1)`..`(6)` or `(a)`..`(c)` step rows | low | main session | ✅ 4874bf5 |
| QG1-4 | `scripts/check_github_posture.py` | QA61-03: restate the module docstring to "only active rulesets are evaluated"; done when `ruff` and `make verify` exit 0 | low | main session | ✅ 1a2d5ff |
| QG1-5 | `graphify-out/graph.json` (local, not committed) | QA61-05: run `venv_skillopt/bin/python -I scripts/graph_update.py`; done when `graph_query.py impact` exits 0 on `scripts/check_github_posture.py` and `scripts/install_github_mcp.py` | low | main session | ✅ no commit: local graph rebuilt, both impact queries exit 0 |
| QG2-1 | `workflows/pipeline_workflow.md` | QA61-08 S3 (QA round 2, human decision 2026-12-21 under clause (b): applied without another round): put `<!-- map_workflows:skip-table -->` before the Phase 4.3 round loop clause table, regenerate `docs/guides/WORKFLOWS_STEP_MAP_GUIDE.md`; done when `map_workflows.py --check` exits 0 and the guide has no `(a) Round scope` row | low | main session | ✅ 493769b |
| QG3-1 | `scripts/check_role_artifact.py` | T61-01 (Tester round 1, human decision 2026-12-21): `fix(` that bounds `find_seal_commit` to `<newest version tag reachable from HEAD>..HEAD` (whole history when no tag is reachable), a seal only before that tag exits 2; paired test in `tests/test_check_role_artifact.py` for the stale-seal case; done when the test fails on the parent and passes at the commit (`check_fix_reproduces.py`), and `ruff`, `make quality-audit` and `make verify` exit 0 | high | `implementer_agent` | ✅ b0ed711 |
| QG3-2 | `workflows/deployment_workflow.md` | T61-01: restate step (1) of `ledger_seal` to the most recent seal commit after the newest version tag; done when `map_workflows.py --check` and `verify_references.py` exit 0 | low | main session | ✅ 7b1eeab |
| QG4-1 | `scripts/check_role_artifact.py` | T61-03 (Tester round 2, human decision 2026-12-21): `fix(` that removes `_newest_tag` and the tag bound; `find_seal_commit` takes the newest non-merge commit that changes `CHANGELOG.md` and exits 2 when it is not a ledger seal; paired tests in `tests/test_check_role_artifact.py` for the tagless cases (old seal then malformed seal, old seal then no new seal, only a non-v tag); done when the no-new-seal test fails on the parent and passes at the commit (`check_fix_reproduces.py`), and `ruff`, `make quality-audit` and `make verify` exit 0 | high | `implementer_agent` | ✅ 8106d62 |
| QG4-2 | `workflows/deployment_workflow.md` | T61-03: restate step (1) of `ledger_seal` to the newest non-merge commit that changes `CHANGELOG.md`, which must be a seal; done when `map_workflows.py --check` and `verify_references.py` exit 0 | low | main session | ✅ 700e483 |
| QG5-1 | `scripts/check_role_artifact.py` | T61-05 (Tester round 3, human decision 2026-12-21: option B, D13 retired): `fix(` that removes `find_seal_commit` and the `seal` form of `--owner-commit`, so `seal` is an unresolvable revision and exits 2; tests: the seal-resolution tests removed, one test for the T61-05 shape (prior seal, no new seal) asserting `--owner-commit seal` exits 2; done when that test fails on the parent and passes at the commit (`check_fix_reproduces.py`), and `ruff`, `make quality-audit` and `make verify` exit 0 | high | `implementer_agent` | ✅ fe5e328 |
| QG5-2 | `workflows/deployment_workflow.md` | T61-06, T61-07: restate step (1) of `ledger_seal` to `--owner-commit HEAD` run at the seal commit, a commit after the seal failing closed to the writer (`ADR-0020`); done when `map_workflows.py --check` and `verify_references.py` exit 0 | medium | main session | ✅ 1293608 |
| QG5-3 | `docs/sprints/061-core-pipeline/IMPLEMENTATION_PLAN.md` | mark D13 retired (human decision 2026-12-21, T61-05) and remove the `--owner-commit seal` mechanism row; done when `audit_plan.py` exits 0 | low | main session | ✅ 10fa51e |
| QG5-4 | `docs/roadmaps/core/pipeline/021-030-program-queue.md` | row 10 of the 061 appendix: record D13 retired in Phase 7 with the QG5-1 commit; done when `check_absolute_paths.py` and `make verify` exit 0 | low | main session | ✅ 52503fd |
| QG6-1 | `workflows/deployment_workflow.md` | T61-08 S3 (Tester round 4, human decision 2026-12-21 under clause (b): applied without another round): narrow the step (1) sentence to "a later commit that is not a ledger seal within the owner_writes bound makes the step exit non-zero"; done when `map_workflows.py --check` and `verify_references.py` exit 0 | low | main session | ✅ 0e83b62 |
| QG6-2 | `docs/sprints/061-core-pipeline/IMPLEMENTATION_PLAN.md` | T61-09 S3 (same decision): remove the `KI-060-53` citation from the D13 row (KI-060-53 is the Sprint 060 Vale pin); done when `audit_plan.py` exits 0 | low | main session | ✅ 495335a |
| QG6-3 | `docs/roadmaps/core/pipeline/021-030-program-queue.md` | T61-09 S3 (same decision): remove the `KI-060-53` citations from row 10 of the 061 appendix (lines 1868 and 1890); done when `grep -c KI-060-53` on the file prints 0 and `check_absolute_paths.py` exits 0 | low | main session | ✅ 6b83ac2 |

## Same-file ordering (`jurisdictional_lock`, `no_interference`)

One structural subject per row; the paired tests of G-04, G-06, G-14, C-03, R-02 and R-03 are companions of a `fix(` or of a new script, not second subjects. No two rows are in progress on one file because the units run in series. Files claimed by two rows, measured by reading the `File` column of the three Work tables:

| File | Rows in order | Order recorded |
| :--- | :--- | :--- |
| `agents.md` | G-09, R-01 | table order: G-09 (Wave 1) before R-01 (Wave 2) |
| `workflows/repository_hardening_workflow.md` | G-07, R-07 | table order |
| `workflows/deployment_workflow.md` | G-12, R-05 | table order |
| `docs/decisions/ADR-0038-github-access.md` | G-08, G-15 | table order: G-08 (creates, landed `0829d43`) before G-15 (re-plan 4, modifies) |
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
| G-16 | `dependents docs/guides/GITHUB_BROKER_SETUP_GUIDE.md` | `[]` | `git grep -l "GITHUB_BROKER_SETUP_GUIDE"`: `scripts/github_broker.py`, `scripts/install_broker.py` (`invoked_by`), `workflows/deployment_workflow.md`, `workflows/repository_hardening_workflow.md`; none cites a line of the guide, so the edit breaks no reference |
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

## Re-plan round 1 — audit of the 2026-12-16 D2 re-plan (clause a)

Loop note: the last line before this section is `**Human decision**: 2026-12-16; approval`, which already starts a fresh loop in `scripts/check_task_scope.py` (`round_findings` resets `rounds` at each such line). Clause (d) reserves a `**Human decision**:` line to the main session, which writes it when the human decides, and the checker needs none to parse this round; this round therefore adds no `re-plan` line.

Diff audited: the re-plan commits and nothing else. Measured: `git show 506eff89` (one file, `IMPLEMENTATION_PLAN.md`, 13 insertions, 9 deletions: D2, rows P-02, G-01, G-03, G-04, G-08, G-13, abort criterion 1 and the line after it, a `Re-plan` row in the approval block); `git show 43ecf431` (one file, `SPRINT_LOG.md`, the Strategic Goal cell). `git show --stat 506eff89` confirms the single file.

Task-scope changes made in this round: the Operation cells of P-02, G-01, G-03, G-04, G-08 and G-13 restate the amended plan rows. Model, Effort, `Est. cost` and `Suspend after` are unchanged: no row changed type or risk (`create/doc`, `modify/doc`, `risk low`, `create/script/high` groups of `config/unit_cost_estimates.json`), so the segments of the Cost basis table stand. `agent_assignment.md` and `skill_assignment.md` need no change: the operations (`create`/`modify`), assignees and subjects of the six rows are the same, and the `env-shielding-auditor` reasons of G-03 and G-04 (no stored secret) still hold; `python3 scripts/graph_query.py dependents docs/sprints/061-core-pipeline/IMPLEMENTATION_PLAN.md` returns `[]` (the files are not in the graph), so `grep` over the sprint directory was the cross-check (`grep -n -i "builtin" SPRINT_LOG.md agent_assignment.md skill_assignment.md` prints nothing; the Strategic Goal is the only restated sentence, `SPRINT_LOG.md` line 11).

| ID | Severity | Finding | Proof |
| :--- | :--- | :--- | :--- |
| RV-61-08 | S2 | Row P-02 still says "G-03 y G-04 se construyen solo si M1 pasa (criterio de aborto 1)". The amended abort criterion 1 builds G-03, G-04, G-08 and G-13 with `builtin` when M1 fails and M3 passes. P-02 is one of the amended rows and the sentence contradicts the criterion that `principal_agent` measures at the phase boundary (RA-14: the patch was not propagated to every statement of the term) | `grep -n "solo si M1 pasa" docs/sprints/061-core-pipeline/IMPLEMENTATION_PLAN.md` prints line 79 only; plan lines 229-230 ("se construyen solo con `builtin` si M3 pasa") |
| RV-61-09 | S2 | M3 (G-01) measures a login in `builtin` mode "en el mismo host", but P-02 registers the server in `app` mode only and no unit installs or registers a `builtin` registration before G-01: G-03 (modes and arguments) and G-04 (`--mode builtin`) come after G-01. No row says who registers the server for M3, with which arguments, or in which order against the `app` registration. M3 gates abort criterion 1, so the order is load-bearing | `grep -n "builtin" docs/sprints/061-core-pipeline/IMPLEMENTATION_PLAN.md` returns lines 51, 85, 87, 88, 97, 229, 238, 250: none in row P-02 (line 79); plan lines 79, 85, 87-88 for the order |
| RV-61-10 | S2 | R1 (G-01) tests "el enlace prerrellenado de G-13", but G-13 is the 13th Wave 1 row, after G-01, and no unit before G-01 builds that link: P-02 has the human create the App by hand. The row measures an artifact that a later row is told to take from the measurement (G-13: "el enlace prerrellenado medido en R1"), so neither row produces the link | `grep -n "enlace prerrellenado" docs/sprints/061-core-pipeline/IMPLEMENTATION_PLAN.md` prints lines 51, 85, 97; line 85 (G-01 R1 reads "de G-13") against line 97 (G-13 reads "medido en R1") |
| RV-61-11 | S3 | G-04 "exige confirmación" for `builtin` states no mechanism or exit: interactive prompt, flag, or behavior with no terminal. The test file has no stated case for it (`unambiguous_action`: operation, target and done-criterion) | `grep -n "exige confirmación" docs/sprints/061-core-pipeline/IMPLEMENTATION_PLAN.md` prints line 88 only; the row's only done-criterion is the paired test |
| RV-61-12 | S3 | "el token ... alcanza todos los repositorios del usuario" is stated as fact in D2 and printed to users by G-04 and G-13, while M3 measures only that the login connects; no measurement reads a repository outside the one used in P-02 with the `builtin` token (`fail_closed_claims`: a claim needs the instrument that supports it). M1 carries the same claim for `app` as an explicit hypothesis, `builtin` does not | `grep -n "alcanza todos" docs/sprints/061-core-pipeline/IMPLEMENTATION_PLAN.md` prints lines 51 and 88; row G-01 M3 text ends at "conectado o error literal" |
| RV-61-13 | S3 | G-03 now carries two modes and their arguments, but its done-criterion (the D5 command printing `False False`) reads only the `tools` list; no check covers the new `app`/`builtin` keys. P-02 and R1 create Apps on GitHub, and the measurement file may record the App slug, owner or client id, while `RA-15` and the P-02 sentence name only "nombre ni ruta del host" | plan lines 51, 87 (D5 check) and 79; `grep -n "RA-15" docs/sprints/061-core-pipeline/IMPLEMENTATION_PLAN.md` |

No other finding. Checked and clean: `agents.md §1 language` (English in the added task-scope text; the plan is a Spanish-permitted artifact, `user_chat`); `jurisdictional_lock` (the six re-planned rows keep one subject each; P-02 and G-01 share `GITHUB_ACCESS_MEASUREMENT.md` in the order the plan's shared-file note fixes, plan line 71); `RA-14` propagation of the re-plan: `grep -rn -i "GitHub App propia\|user's own GitHub App" docs/sprints/061-core-pipeline` finds only the restated D2 (plan line 51), the restated Strategic Goal (`SPRINT_LOG.md` line 11) and this file, so no stale single-mode sentence remains; RA-15 in the diff (no host name or path added); abort criterion 1 against M3 and G-03/G-04/G-08/G-13 (consistent apart from RV-61-08); D2 against G-04 and G-13 (modes, `--mode`, reach shown before the command: consistent); cost columns (unchanged by construction, `check_task_scope.py` budget check exit 0).

Checks (clause e):

| Command | Exit | Output |
| :--- | :--- | :--- |
| `python3 scripts/check_task_scope.py --current-sprint` | 0 | `[OK] check_task_scope: .../061-core-pipeline/task_scope.md` |
| `python3 scripts/check_sprint_refs.py --current-sprint` | 0 | `[OK] check_sprint_refs: .../061-core-pipeline` |
| `python3 scripts/check_absolute_paths.py` | 0 | `No local developer-machine absolute paths found.` |

**Round result**: opened RV-61-08 S2, RV-61-09 S2, RV-61-10 S2, RV-61-11 S3, RV-61-12 S3, RV-61-13 S3; highest S2; next round 2

## Re-plan round 2 — audit of the round-1 fixes of the D2 re-plan (clause a)

Diff audited: the fix commit of RV-61-08..13 and nothing else; no plan row entered after round 1. Measured: `git show 2807e168` (one file, `IMPLEMENTATION_PLAN.md`); `git diff --stat 2807e168^ 2807e168` (1 file, 6 insertions, 6 deletions: D2, rows P-02, G-01, G-03, G-04, G-13). Rows G-08 and abort criterion 1 are not in the diff and were read only for consistency with it. The S3 findings of round 1 were audited here because the fix commit touches them (RV-61-11..13).

Task-scope changes made in this round: the Operation cells of P-02, G-01, G-03, G-04 and G-13 restate the plan rows of `2807e168` (G-13 is included because the same commit changed its reach wording; RA-14). Model, Effort, `Est. cost` and `Suspend after` are unchanged: no row changed type or risk, so the Cost basis segments stand. `git grep -n -i "builtin" -- docs/sprints/061-core-pipeline/SPRINT_LOG.md docs/sprints/061-core-pipeline/agent_assignment.md docs/sprints/061-core-pipeline/skill_assignment.md` prints nothing, so no assignment file restates the changed text.

Closure of round-1 findings:

| ID | Verdict | Proof |
| :--- | :--- | :--- |
| RV-61-08 | closed | `grep -n "solo si M1 pasa" docs/sprints/061-core-pipeline/IMPLEMENTATION_PLAN.md` prints nothing (exit 1); row P-02 now reads "Qué modos construyen G-03, G-04, G-08 y G-13 lo decide el criterio de aborto 1 (M1 y M3)" and abort criterion 1 (plan lines 227-231) and its trailing paragraph (lines 237-238) state the same three outcomes (M1 fails and M3 passes: `builtin` only; M1 passes and M3 fails: `app` only; both fail: back to Phase 1) |
| RV-61-09 | closed | row G-01 now orders M3 after M1 and names the registrant (the human), the second server name `github-builtin`, the command `claude mcp add --scope local github-builtin -- <binario> stdio --read-only` without `--oauth-client-id`, and the recorded result; `grep -n "github-builtin" docs/sprints/061-core-pipeline/IMPLEMENTATION_PLAN.md` prints line 85 only. The residual cleanup question is RV-61-15 |
| RV-61-10 | closed | `grep -n "de G-13" docs/sprints/061-core-pipeline/IMPLEMENTATION_PLAN.md` prints nothing; G-01 R1 says the main session builds the link and writes it in the file, and G-13 says "enlace prerrellenado construido en G-01 (R1)"; the link has one producer and G-01 precedes G-13. The residual source question is RV-61-16 |
| RV-61-11 | closed | row G-04 states the mechanism and the exit: `--mode builtin` without `--accept-all-repositories` prints the reach measured in M3 and exits `2` without registering, no interactive prompt; `grep -n "exige confirmación" docs/sprints/061-core-pipeline/IMPLEMENTATION_PLAN.md` prints nothing |
| RV-61-12 | closed | D2 now states the all-repositories reach as a hypothesis that M3 measures with a repository without the App; G-01 M3 records that read; G-04 and G-13 print or show the reach "medido en M3" (`grep -n "alcanza todos\|alcance medido" docs/sprints/061-core-pipeline/IMPLEMENTATION_PLAN.md` shows the claim only as hypothesis at line 51 and the measured form at lines 88 and 97) |
| RV-61-13 | closed | G-03 done-criterion adds the `modes` command (`python3 -I -c "import json;print(sorted(json.load(open('config/github_mcp.json'))['modes']))"`) and P-02 now excludes the App name, owner and Client ID (`grep -n "Client ID" docs/sprints/061-core-pipeline/IMPLEMENTATION_PLAN.md` prints line 79). The `RA-15` scope of the other writes into the same file is RV-61-14 |

| ID | Severity | Finding | Proof |
| :--- | :--- | :--- | :--- |
| RV-61-14 | S3 | The `RA-15` restriction (no host name or path, no App name, owner or Client ID) is stated in row P-02 only, while G-01 writes into the same file the outputs of M1 (the name of the repository without the App), M2 (`git push --dry-run origin` output, which carries the remote URL), M3 (that repository again) and R1 (a pre-filled link, which carries an App `name` parameter, and a test App created from it). The shared-file note makes P-02 and G-01 one document, but the restriction does not cover the G-01 sections, and no check reads the file for those strings | `grep -n "RA-15" docs/sprints/061-core-pipeline/IMPLEMENTATION_PLAN.md` prints line 79 only; plan lines 71 (shared-file note) and 85 (G-01) |
| RV-61-15 | S3 | G-01 M3 has the human register a second server `github-builtin` on the host with a token that, by hypothesis, reaches all the user's repositories, and no row or abort branch removes that registration: not after M3, not when M1 passes and M3 passes but `builtin` is kept, and not when M3 fails and `builtin` leaves 061 (trailing paragraph of the abort criterion). P-02's done-criterion (`claude mcp list` shows the server connected) is not repeated after M3 either | `grep -n "claude mcp remove" docs/sprints/061-core-pipeline/IMPLEMENTATION_PLAN.md` prints nothing (exit 1); plan lines 85 and 237-238 |
| RV-61-16 | S3 | G-01 R1 builds the link "desde la documentación de GitHub de registro por parámetros de URL" and names no source (no URL, no file), while network access is prohibited to this role and the plan names no fetch step; the instrument of R1 cannot be reproduced from the sprint files (`fail_closed_claims`, `unambiguous_action`: the target of the operation is unnamed) | `grep -n "parámetros de URL" docs/sprints/061-core-pipeline/IMPLEMENTATION_PLAN.md` prints line 85 only; `grep -n "docs.github.com" docs/sprints/061-core-pipeline/IMPLEMENTATION_PLAN.md` prints nothing |

No other finding. Checked and clean: `agents.md §1 language` (the 2807e168 additions are Spanish in the plan, which `user_chat` permits; English in this file); `jurisdictional_lock` (the five changed rows keep one subject each; P-02 and G-01 keep the shared-file order); `RA-14` propagation of the changed terms across the sprint directory (`grep -n "solo si M1 pasa\|de G-13\|exige confirm" docs/sprints/061-core-pipeline/IMPLEMENTATION_PLAN.md` prints nothing; the same strings remain in this file only inside the round-1 finding rows that quote them); D2, P-02, G-01, G-03, G-04, G-13 and abort criterion 1 mutually consistent on the mode set, `--mode` handling, reach-from-M3 and the order P-02, G-01 (M1, M3, R1), G-03, G-04, G-13; the plan passes `python3 skills/token-saver-auditor/scripts/audit_plan.py docs/sprints/061-core-pipeline/IMPLEMENTATION_PLAN.md` (exit 0); RA-15 in the diff (no host name, path, App identifier added); the `Re-plan` approval row still reads "Aprobación pendiente" (a human line, not a defect).

Checks (clause e):

| Command | Exit | Output |
| :--- | :--- | :--- |
| `python3 scripts/check_task_scope.py --current-sprint` | 0 | `[OK] check_task_scope: .../061-core-pipeline/task_scope.md` |
| `python3 scripts/check_sprint_refs.py --current-sprint` | 0 | `[OK] check_sprint_refs: .../061-core-pipeline` |
| `python3 scripts/check_absolute_paths.py` | 0 | `No local developer-machine absolute paths found.` |

**Round result**: opened RV-61-14 S3, RV-61-15 S3, RV-61-16 S3; highest S3; next human approval

### Human decisions on the open S3 findings of the re-plan (2026-12-16, clause b)

| Finding | Decision | Commit |
| :--- | :--- | :--- |
| RV-61-14 | applied without another round | `d169ac4b` |
| RV-61-15 | applied without another round | `d169ac4b` |
| RV-61-16 | applied without another round | `d169ac4b` |

**Human decision**: 2026-12-16; approval

## Re-plan 2 round 1 — audit of the 2026-12-17 client-secret re-plan (clause a)

Loop note: the last line before this section is `**Human decision**: 2026-12-16; approval`, which starts a fresh loop in `scripts/check_task_scope.py`; as in the first re-plan, this round adds no `re-plan` line (clause (d) reserves `**Human decision**:` lines to the main session).

Diff audited: `git show 68effa36` and nothing else (one file, `IMPLEMENTATION_PLAN.md`, 7 insertions, 6 deletions: D2, rows P-02, G-01, G-04, G-13, abort criterion 1, a `Re-plan 2` approval row). `SPRINT_LOG.md` KI-061-04 (`2178a74b`) was read for consistency only.

Task-scope changes made in this round: the Operation cells of P-02, G-01, G-04 and G-13 restate the plan rows of `68effa36`. Model, Effort, `Est. cost` and `Suspend after` are unchanged: no row changed type or risk (`create/doc`, `modify/doc`, `create/script/high`), so the Cost basis segments stand.

Measured against the cited lines: `sed -n 25,27p claude/settings.hooks.json` prints the three `~/.claude.json` entries (`Read`, `Edit`, `Write`), and `sed -n 111p` prints `"~/.claude.json"` inside the `denyRead` list (opens at line 97, closes at line 113): the cited line numbers are correct. The entries exist since `v4.43.0` (`git log -S'~/.claude.json' -- claude/settings.hooks.json` returns `99ad61a5` only).

| ID | Severity | Finding | Proof |
| :--- | :--- | :--- | :--- |
| RV-61-17 | S2 | D2 states that the secret in `~/.claude.json` is "fuera del alcance de lectura del agente" and the M1 hypothesis states "el agente del host no lee el client secret". Both are boundary claims. `RA-09` and `RA-19` limit these denies to exposure reduction and forbid a boundary claim without a measured enumeration of every vector. M1 measures two vectors only (`cat` and the Read tool); the plan enumerates no other (`claude mcp get` or `claude mcp list` printing the registered env, the environment of the MCP server process that runs outside the sandbox (`F-055-N1`), the Grep tool, a process listing), and abort criterion 1 turns "el agente lee el secret" into a binary gate on that partial subset. The plan names `RA-19` only in D4 | `grep -n "fuera del alcance de lectura" docs/sprints/061-core-pipeline/IMPLEMENTATION_PLAN.md` prints line 51 only; `grep -n "RA-19" docs/sprints/061-core-pipeline/IMPLEMENTATION_PLAN.md` prints line 53 (D4) and no D2, M1 or abort-criterion line; `grep -n "RA-09\|RA-19" agents.md` (the `RA-19` row demands the enumeration; the `RA-09` row says "Exposure reduction, no boundary claim") |
| RV-61-18 | S3 | G-04 and P-02 are stated as keeping the secret out of arguments ("nunca de un argumento", `read -s` "no queda en el historial"), but `claude mcp add -e` takes `KEY=value`, so the value reaches the argument list of the `claude` child process (visible to a process listing while it runs); the row writes `-e GITHUB_OAUTH_CLIENT_SECRET` with no value and no statement of how the value is passed. The exposure of the registration command itself is neither stated nor measured | `grep -n "nunca de un argumento" docs/sprints/061-core-pipeline/IMPLEMENTATION_PLAN.md` prints line 88 only; `grep -n "read -s" docs/sprints/061-core-pipeline/IMPLEMENTATION_PLAN.md` prints line 79 only; `claude mcp add --help` is not run here (the registry file is denied to this role) |
| RV-61-19 | S3 | `skill_assignment.md` still justifies the `env-shielding-auditor` reason of G-04 as "installer handles a downloaded binary and a login without a stored secret" (line 49) and G-03 as "no secret" (line 48). After `68effa36` G-04 reads and registers a client secret, so the G-04 sentence is false (`RA-14`: a patch is followed by a grep of its term across the sprint artifact set). The first re-plan round recorded that "no stored secret" still held; it no longer does | `grep -n "stored secret" docs/sprints/061-core-pipeline/skill_assignment.md` prints line 49; plan line 88 (`GITHUB_OAUTH_CLIENT_SECRET`) |
| RV-61-20 | S3 | M1 measures the host agent's read of the secret, but the denies it relies on come from the host's installed `.claude/settings.json`, which a host takes from `install.py` at its pinned tag. The plan does not say that the M1 host must hold the `~/.claude.json` entries (present since `v4.43.0`) or that the file records which settings were active, so a pass on a host with an older pin cannot be told from a pass under the denies | `git log -S'~/.claude.json' --format=%h -- claude/settings.hooks.json` prints `99ad61a5` (`v4.43.0`); `grep -n "settings" docs/sprints/061-core-pipeline/IMPLEMENTATION_PLAN.md` row G-01 (line 85) names no settings precondition |

No other finding. Checked and clean: `agents.md §1 language` (the added plan text is Spanish, which `user_chat` permits; English in this file; no `TODO` or `FIXME` in the diff); `RA-15` in the diff (no host name, path or App identifier added; the variable name `GITHUB_OAUTH_CLIENT_SECRET` is a framework name); `RA-09` as to the value (no secret value appears in the plan, the diff or this file); `jurisdictional_lock` (the four changed rows keep one subject each; P-02 and G-01 keep the shared-file order); D2, M1, P-02, G-01, G-04, G-13 and abort criterion 1 mutually consistent on `app` mode carrying the secret, never the private key (G-13 and D2), and on abort criterion 1 testing the agent read of the secret instead of the old stored-secret clause; the cost columns (`check_task_scope.py` budget check exit 0); KI-061-04 (`2178a74b`) concerns the template `claude/mcp.json` server named `github`, which the plan notes local scope overrides, and is unchanged by `68effa36`; the `Re-plan 2` approval row reads "Aprobación pendiente" (a human line, not a defect).

Checks (clause e):

| Command | Exit | Output |
| :--- | :--- | :--- |
| `python3 scripts/check_task_scope.py --current-sprint` | 0 | `[OK] check_task_scope: .../061-core-pipeline/task_scope.md` |
| `python3 scripts/check_sprint_refs.py --current-sprint` | 0 | `[OK] check_sprint_refs: .../061-core-pipeline` |
| `python3 scripts/check_absolute_paths.py` | 0 | `No local developer-machine absolute paths found.` |

**Round result**: opened RV-61-17 S2, RV-61-18 S3, RV-61-19 S3, RV-61-20 S3; highest S2; next round 2

## Re-plan 2 round 2 — audit of the round-1 fixes of the client-secret re-plan (clause a)

Loop note: no `**Human decision**:` line follows the round-1 record of Re-plan 2, so this round continues that loop; clause (d) reserves such lines to the main session.

Diff audited: `git show 4148e7ce` (`IMPLEMENTATION_PLAN.md`: D2, P-02, G-01, G-04, abort criterion 1) and `git show 7bb6d499` (`skill_assignment.md`: row G-04), nothing else.

Task-scope changes made in this round: the Operation cells of P-02, G-01 and G-04 restate the plan rows of `4148e7ce`. Model, Effort, `Est. cost` and `Suspend after` are unchanged: no row changed type or risk (`create/doc`, `modify/doc`, `create/script/high`).

Closure of the round-1 findings:

| ID | Verdict | Proof |
| :--- | :--- | :--- |
| RV-61-17 | closed | `grep -n "fuera del alcance de lectura" docs/sprints/061-core-pipeline/IMPLEMENTATION_PLAN.md` prints nothing; `grep -n "RA-19" docs/sprints/061-core-pipeline/IMPLEMENTATION_PLAN.md` now prints D2 (line 51), D4 (line 53) and the unit rows; D2 states "reducción de exposición, no un límite (`RA-19`)" and the M1 hypothesis names "los vectores de lectura ... que M1 enumera"; G-01 (line 85) lists `cat`, Read, Grep, `claude mcp get`, `claude mcp list`, `ps -E`/`ps eww` and `F-055-N1` as unclosed |
| RV-61-18 | closed in the statement, see RV-61-21 | `grep -n "nunca de un argumento" docs/sprints/061-core-pipeline/IMPLEMENTATION_PLAN.md` prints line 88 with "del script" added; P-02 (line 79) and G-04 (line 88) name the argv of `claude mcp add` as an M1 vector |
| RV-61-19 | closed | `git show 7bb6d499 --stat` touches one file; `grep -n "stored secret" docs/sprints/061-core-pipeline/skill_assignment.md` prints nothing; the G-03 "no secret" reason (line 48) stays true (`config/github_mcp.json` holds a checksum and a directory) |
| RV-61-20 | closed | `grep -n "etiqueta de \`.agents\` del host" docs/sprints/061-core-pipeline/IMPLEMENTATION_PLAN.md` prints line 85 (G-01 records the host tag and `rg -n "claude.json" .claude/settings.json`, which must show the `v4.43.0` rules) |

New findings:

| ID | Severity | Finding | Proof |
| :--- | :--- | :--- | :--- |
| RV-61-21 | S3 | P-02 and G-04 call the argv of the `claude mcp add` child process "vector que M1 enumera", but G-01 enumerates only the process listing of the server process (`ps -E`/`ps eww` of the server); no G-01 step lists the argv of the running `claude mcp add`. `RA-19` forbids a boundary claim over an unmeasured vector, and RA-14 requires the term to agree across rows | `grep -n "vector que M1 enumera" docs/sprints/061-core-pipeline/IMPLEMENTATION_PLAN.md` prints lines 79 and 88; `grep -n "ps -E" docs/sprints/061-core-pipeline/IMPLEMENTATION_PLAN.md` prints line 85 only, scoped to "el proceso del servidor" |
| RV-61-22 | S3 | D2 hypothesis says none of the vectors M1 enumerates returns the secret, while G-01 enumerates `F-055-N1` as "no cerrado" and abort criterion 1 excludes it ("no cuenta"). A hypothesis that includes a vector known open contradicts the criterion that excludes it | `grep -n "no cerrado\|no cuenta" docs/sprints/061-core-pipeline/IMPLEMENTATION_PLAN.md` prints lines 85 and 229; the D2 hypothesis (line 51) carries no exclusion |
| RV-61-23 | S3 | G-01 runs `claude mcp get github`, but P-02 registers the server with `claude mcp add --scope local` and states no server name; KI-061-04 records that the template server is also named `github`, so the name decides which entry the command reads | `grep -n "claude mcp get github" docs/sprints/061-core-pipeline/IMPLEMENTATION_PLAN.md` prints line 85; `grep -o "registra con \`claude mcp add --scope local\` en un proyecto host" docs/sprints/061-core-pipeline/IMPLEMENTATION_PLAN.md` prints the P-02 phrase with no name after it |

Checked and clean: `agents.md §1 language` (added plan text Spanish, this file English; no `TODO` or `FIXME` in either diff); `RA-09` (no secret value in either diff or this file); `RA-15` (only the framework variable name `GITHUB_OAUTH_CLIENT_SECRET`, no host, App or path identifier); `check_absolute_paths.py` below; `jurisdictional_lock` (P-02 and G-01 keep one subject and the shared-file order; G-04 keeps its paired test as companion); `unambiguous_action` (each changed cell states operation, target and done-criterion); D2, M1, P-02, G-01, G-04 and abort criterion 1 agree on `app` mode carrying the secret, never the private key.

Checks (clause e):

| Command | Exit | Output |
| :--- | :--- | :--- |
| `python3 scripts/check_sprint_refs.py --current-sprint` | 0 | `[OK] check_sprint_refs` |
| `python3 scripts/check_absolute_paths.py` | 0 | `No local developer-machine absolute paths found.` |
| `python3 scripts/check_task_scope.py --current-sprint` | 0 | `[OK] check_task_scope` |

**Round result**: opened RV-61-21 S3, RV-61-22 S3, RV-61-23 S3; highest S3; next human approval

### Human decisions on the open S3 findings of re-plan 2 (2026-12-17, clause b)

| Finding | Decision | Commit |
| :--- | :--- | :--- |
| RV-61-21 | applied without another round | `dc2fe449` |
| RV-61-22 | applied without another round | `dc2fe449` |
| RV-61-23 | applied without another round | `dc2fe449` |

**Human decision**: 2026-12-17; approval

## Re-plan 3 round 1 — audit of the post-G-01 re-plan (clause a)

Loop note: the last line before this section is `**Human decision**: 2026-12-17; approval` (the approval of re-plan 2), which starts a fresh loop in `scripts/check_task_scope.py`; this round adds no `re-plan` line (clause (d) reserves `**Human decision**:` lines to the main session). The 2026-12-17 human decision that motivates re-plan 3 is recorded in the plan row `Re-plan 3` and in the commit message, not in a `**Human decision**:` line here.

Diff audited: `git show 56d71155` and nothing else (`git show --stat 56d71155`: one file, `IMPLEMENTATION_PLAN.md`, 7 insertions, 6 deletions: D6, rows G-03, G-05, G-06, G-07, G-13, and a `Re-plan 3` approval row). `GITHUB_ACCESS_MEASUREMENT.md` (`0e7842f`) was read for consistency of the measured facts only: M1 PASS, M2 FAIL, write vectors open on `v4.43.0`, D6 PARTIAL, L1 PASS, M3 PASS, R1 PASS (section `## G-01 — Outcomes`). The cited facts agree with it: `bypass_actors` readable with `repository_ruleset_read` (toolset `governance`), no v2.3.0 tool returns `delete_branch_on_merge`, ruleset list `403` on a private Free repository, R1 literal-placeholder name.

Task-scope changes made in this round: none. The instruction for this round limits the edit to this appended section, so the stale Operation cells are reported as RV-61-29 instead of restated.

| ID | Severity | Finding | Proof |
| :--- | :--- | :--- | :--- |
| RV-61-24 | S2 | Abort criterion 2 is unamended. Its text still reads "G-01 mide un vector de escritura del agente sobre `~/.config/agents-github/` que la plantilla no cierra: no se registra ningún servidor MCP; vuelve a Phase 1", and G-01 measured exactly that (write vectors open on `v4.43.0`, `## G-01 — Write vectors`). The only trace of the decision "criterio 2 no aplicado" is the `Re-plan 3` approval row. A reader or gate applying the plan's own stop conditions halts a sprint that the human decided to continue; the criterion and the decision contradict each other inside the plan (`RA-14`: a patch is followed by a grep of its term; D4 also says "G-01 enumera los vectores de escritura medidos" with no consequence stated) | `grep -n "no se registra ningún servidor" docs/sprints/061-core-pipeline/IMPLEMENTATION_PLAN.md` prints line 234 (unchanged by `56d71155`: `git show 56d71155 -U0 \| grep -c "no se registra"` prints `0`); `grep -n "criterio de aborto 2" docs/sprints/061-core-pipeline/IMPLEMENTATION_PLAN.md` prints line 253 only; `grep -n "Abort criterion 2" docs/sprints/061-core-pipeline/GITHUB_ACCESS_MEASUREMENT.md` prints the "Not applied" row |
| RV-61-25 | S2 | G-05 now reads "si no puede medirse antes del despliegue, se mide en la aceptación (criterio de aborto 3)", but no acceptance step of the plan lists the Write and Edit rejection measurement, and criterion 3 tests only "el host no completa push, PR y merge con `v4.44.0`". The fallback of a done-criterion points at an instrument that does not contain it, so G-05 can be closed on `rg` and `make verify` alone (the two checks that already passed on `v4.43.0` text) while the vectors G-01 measured open stay unmeasured. The criterion also needs a host with the installed template, which the `implementer_agent` assignee of G-05 does not have (the row itself says `.claude/settings.json` of the nucleus is applied by the human with `install.py`) | `grep -n -i "accept" docs/sprints/061-core-pipeline/IMPLEMENTATION_PLAN.md` prints line 88 only (an English word inside G-04) and no acceptance section; `grep -n "aceptación" docs/sprints/061-core-pipeline/IMPLEMENTATION_PLAN.md` prints lines 89 and 235 only; line 235 reads push, PR and merge, nothing on Write or Edit |
| RV-61-26 | S3 | D6 still states "`scripts/check_github_posture.py` (solo lectura) sale `2` si falta algo" over a policy that includes `delete_branch_on_merge`, but G-06 no longer validates it (it validates `main` and tag rules and `bypass_actors`) and G-07 makes it a web step with no check. The plan states a coverage claim that its own unit does not implement, and the row 14 line "`delete_branch_on_merge` (G-07) cubre el borrado" counts a human step with no instrument as coverage (`fail_closed_claims`: a subset check MUST state its subset) | `grep -n "sale \`2\` si falta algo" docs/sprints/061-core-pipeline/IMPLEMENTATION_PLAN.md` prints line 55; `grep -n "delete_branch_on_merge" docs/sprints/061-core-pipeline/IMPLEMENTATION_PLAN.md` prints G-06 (line 90) with no `delete_branch_on_merge` clause and lines 55, 91, 192, 217, 221 |
| RV-61-27 | S3 | G-06 states the private-Free behavior without a mechanism: "ante el `403` de plan ... exit `2` con la causa nombrada, salvo que el host pase el ADR de su excepción". It names no input from which the script sees the `403` (the script reads rules "API sin token" and a stored JSON; on a private repository the unauthenticated API returns no rules at all, and the `403` text was measured through the MCP), no flag or argument that carries the ADR, no check that the ADR exists or what it must declare, and no test case among the stated ones (`unambiguous_action`; same class as RV-61-11) | `grep -n "403" docs/sprints/061-core-pipeline/IMPLEMENTATION_PLAN.md` prints lines 55 and 90, neither naming an input, a flag or a test case; `sed -n 90p docs/sprints/061-core-pipeline/IMPLEMENTATION_PLAN.md` ends at "tests/test_check_github_posture.py en el mismo commit" |
| RV-61-28 | S3 | G-03 says `governance` and `actions` are "fuera del conjunto por defecto de `v2.3.0`" citing G-01. G-01 measured only `governance` as outside the default set (`list-scopes --toolsets=all`: "`repository_ruleset_read` is in toolset `governance`, not in the default set"); for `actions` it records a working registration with `--toolsets=default,actions` and a `get_job_logs` result, not that `actions` is absent from the default set. The cited source does not state half of the claim | `grep -n "toolset" docs/sprints/061-core-pipeline/GITHUB_ACCESS_MEASUREMENT.md` prints lines 96-99 (governance) and 110 (`--toolsets=default,actions`); `grep -n "not in the default" docs/sprints/061-core-pipeline/GITHUB_ACCESS_MEASUREMENT.md` prints the governance rows only |
| RV-61-29 | S3 | Operation cells of `task_scope.md` still carry the pre-re-plan text: G-06 still lists `delete_branch_on_merge` (line 76); G-03, G-05, G-07 and G-13 lack the `--toolsets`, the literal-rejection done-criterion, the three exits for a private Free repository and the R1 warning. `task_scope.md` is the file `jurisdictional_lock` and the unit contract are read from (`RA-14`). Model, Effort, `Est. cost` and `Suspend after` need no change: no row changed type or risk (`create/config`, `create/script`, `modify/config`, `modify/doc`) | `grep -n "delete_branch_on_merge" docs/sprints/061-core-pipeline/task_scope.md` prints line 76; `grep -n "toolsets" docs/sprints/061-core-pipeline/task_scope.md` prints nothing (exit 1); `git log --oneline -1 -- docs/sprints/061-core-pipeline/task_scope.md` prints `b5a099aa`, older than `56d71155` |

No other finding. Checked and clean: `agents.md §1 language` (the added plan text is Spanish, which `user_chat` permits; this section is English; no `TODO` or `FIXME` in the diff); `RA-15` (no host name, path, App name or Client ID in the diff); `RA-09` (no secret value in the diff or here); `jurisdictional_lock` (the five changed rows keep one subject each; G-06 keeps its paired test); D6, G-03, G-06, G-07 mutually consistent on `bypass_actors` through `repository_ruleset_read` and `delete_branch_on_merge` as a web step; G-03 `get_job_logs` consistent with D14 and L1 PASS; G-13 R1 warning consistent with the R1 outcome (`<` `>` accepted, literal name); the human decision (option (a): exit `2` naming the cause, host chooses GitHub Pro, a public repository or an ADR exception) is reflected in D6, G-06 and G-07; the `Re-plan 3` row reads "Pendiente de aprobación" (a human line, not a defect).

Checks (clause e):

| Command | Exit | Output |
| :--- | :--- | :--- |
| `python3 scripts/check_task_scope.py --current-sprint` | 0 | `[OK] check_task_scope` |
| `python3 scripts/check_sprint_refs.py --current-sprint` | 0 | `[OK] check_sprint_refs` |
| `python3 scripts/check_absolute_paths.py` | 0 | `No local developer-machine absolute paths found.` |

**Round result**: opened RV-61-24 S2, RV-61-25 S2, RV-61-26 S3, RV-61-27 S3, RV-61-28 S3, RV-61-29 S3; highest S2; next round 2

## Re-plan 3 round 2 — audit of the round-1 fixes of the post-G-01 re-plan (clause a)

Loop note: no `**Human decision**:` line follows the round-1 record of Re-plan 3 (the last one is `**Human decision**: 2026-12-17; approval`, before round 1), so this round continues that loop as its second consecutive round; clause (d) reserves such lines to the main session.

Diff audited: `git show 941075fc` (`IMPLEMENTATION_PLAN.md`: the `Hecho al terminar` line, D6, G-03, G-05, G-06, row 14 of the out-of-scope table, abort criteria 2 and 3) and `git show 3c02d1be` (`task_scope.md`: Operation cells of G-03, G-05, G-06, G-07, G-13), nothing else. Measured with `git diff --stat 941075fc~1 3c02d1be`: two files, 15 insertions, 12 deletions. Facts cited by the fixes were compared with `GITHUB_ACCESS_MEASUREMENT.md` and with `~/.config/agents-github/github-mcp-server stdio --help`.

Task-scope changes made in this round: none. Model, Effort, `Est. cost` and `Suspend after` need no change: no row changed type or risk.

Closure of the round-1 findings:

| ID | Verdict | Proof |
| :--- | :--- | :--- |
| RV-61-24 | closed | `grep -n "registra ningún servidor" docs/sprints/061-core-pipeline/IMPLEMENTATION_PLAN.md` prints line 235 inside the amended criterion 2 (lines 233-237: "plantilla con G-05 ... no cierra", "Medido en G-01 (`0e7842f`): Bash cerrado por el sandbox, Write y Edit abiertos en `v4.43.0` y cerrados por G-05; criterio no activado"); `grep -n "Abort criterion 2" docs/sprints/061-core-pipeline/GITHUB_ACCESS_MEASUREMENT.md` prints "Not applied" (line 87) |
| RV-61-25 | closed | `sed -n 42p` of the plan holds the Write and Edit rejection in `Hecho al terminar`; `sed -n 238,239p` holds it in criterion 3 ("o Write o Edit sobre `~/.config/agents-github/` no devuelve un rechazo literal (G-05)"); the G-05 fallback "se mide en la aceptación (criterio de aborto 3)" now points at an instrument that contains the measurement; the task_scope G-05 cell carries the same done-criterion (`git show 3c02d1be`) |
| RV-61-26 | closed | `grep -c "sale \`2\` si falta algo" docs/sprints/061-core-pipeline/IMPLEMENTATION_PLAN.md` prints `0`; D6 (line 55) names the script's subset (main rule, tag rule, non-empty `bypass_actors`) and "`delete_branch_on_merge` no lo comprueba el script"; row 14 (line 217) reads "paso humano en la web sin comprobación automática, D6" |
| RV-61-27 | closed in the statement, see RV-61-30 | `git show 941075fc` G-06: inputs `--rulesets-json`, `--rulesets-error`, flag `--accepted-risk-adr <ruta>` (exists and contains `rulesets` → exit `0` with warning, else `2`) and three test cases (`403` without ADR → `2`, `403` with valid ADR → `0`, missing ADR → `2`) |
| RV-61-28 | closed | `~/.config/agents-github/github-mcp-server stdio --help` prints "default ... of: context, copilot, issues, pull_requests, repos, users" and lists `actions` and `governance` among the available toolsets, the same list G-03 now cites; `grep -n "toolsets=default,actions" docs/sprints/061-core-pipeline/GITHUB_ACCESS_MEASUREMENT.md` prints the L1 registration the G-03 cell cites |
| RV-61-29 | closed | `grep -n "delete_branch_on_merge" docs/sprints/061-core-pipeline/task_scope.md` prints line 77 (G-07, web step) and lines of the round records only, no longer G-06 (line 76); `grep -n "toolsets" docs/sprints/061-core-pipeline/task_scope.md` prints line 73 (G-03 cell) besides the round records; G-05, G-06, G-07 and G-13 cells carry the re-plan 3 text (`git show 3c02d1be`) |

New findings:

| ID | Severity | Finding | Proof |
| :--- | :--- | :--- | :--- |
| RV-61-30 | S3 | G-06 states only the `403` + `Upgrade to GitHub Pro` branch of `--rulesets-error` and the three test cases that branch needs. It states no exit for the other inputs: neither `--rulesets-json` nor `--rulesets-error` given, both given, an error file that is not a `403` plan error (for example `404` or `401`), or a `--rulesets-json` that parses but lacks the `main` or tag rule. `fail_closed_claims` requires non-zero on bad input and `unambiguous_action` requires a stated done-criterion per behavior; the unit is implementable only by guessing the other exits | `sed -n 90p docs/sprints/061-core-pipeline/IMPLEMENTATION_PLAN.md` lists the three cases and no other input; `sed -n 90p docs/sprints/061-core-pipeline/IMPLEMENTATION_PLAN.md \| grep -c 404` prints `0` |

Checked and clean: `agents.md §1 language` (added plan text Spanish, this file English; `grep -n "TODO\|FIXME"` over `git show 941075fc 3c02d1be` prints nothing); `RA-09` (no secret value in either diff or this file); `RA-15` (no host, repository, App or path identifier added); `RA-14` (D6, G-06, G-07, row 14 and the task_scope cells agree on `delete_branch_on_merge` as a web step with no instrument; criterion 2, criterion 3, `Hecho al terminar`, G-05 and the `Re-plan 3` row agree on the Write and Edit rejection); `jurisdictional_lock` (G-03, G-05, G-06, G-07, G-13 keep one subject each; the G-06 paired test stays a companion); `python3 skills/token-saver-auditor/scripts/audit_plan.py docs/sprints/061-core-pipeline/IMPLEMENTATION_PLAN.md` exits `0`.

Checks (clause e):

| Command | Exit | Output |
| :--- | :--- | :--- |
| `python3 scripts/check_task_scope.py --current-sprint` | 0 | `[OK] check_task_scope` |
| `python3 scripts/check_sprint_refs.py --current-sprint` | 0 | `[OK] check_sprint_refs` |
| `python3 scripts/check_absolute_paths.py` | 0 | `No local developer-machine absolute paths found.` |

**Round result**: opened RV-61-30 S3; highest S3; next human approval

### Human decisions on the open S3 findings of re-plan 3 (2026-12-17, clause b)

| Finding | Decision | Commit |
| :--- | :--- | :--- |
| RV-61-30 | applied without another round | `b4df1884` |

Row G-06 restated to `b4df1884`.

**Human decision**: 2026-12-17; approval

## Re-plan 4 round 1 — audit of the post-M2 host push re-plan (clause a)

Loop note: the last line before this section is `**Human decision**: 2026-12-17; approval` (the approval of re-plan 3), which starts a fresh loop in `scripts/check_task_scope.py`; this round adds no `re-plan` line (clause (d) reserves `**Human decision**:` lines to the main session). The 2026-12-18 human decision that motivates re-plan 4 (option b: in a host the branch push is a human step outside the sandbox) is recorded in the plan row `Re-plan 4` and in the commit message of `759665d`.

Diff audited: `git show 759665d` (one file, `IMPLEMENTATION_PLAN.md`: D3, rows G-10, G-11, G-12, G-13, new row G-15, abort criterion 3, and a `Re-plan 4` approval row), read against `GITHUB_ACCESS_MEASUREMENT.md` (section `## G-01 — M2 host sandbox push`), `docs/decisions/ADR-0038-github-access.md` (`0829d43`) and `agents.md` (`fa51d47`). Auditor: `rule_validator`, fresh dispatch; transcribed by the main session.

Task-scope changes made in this round: none.

| ID | Severity | Finding | Proof |
| :--- | :--- | :--- | :--- |
| RV-61-31 | S2 | The G-15 done-criterion `rg -n "outside the sandbox" docs/decisions/ADR-0038-github-access.md` is already true before G-15 runs, so it cannot show that G-15 landed | `grep -n "outside the sandbox" docs/decisions/ADR-0038-github-access.md` matches lines 20, 41 and 101, none about the host push |
| RV-61-32 | S2 | G-15 names only the 2.1 D3 row, the section 3 negative consequence and one section 5 alternative; other ADR-0038 push text stays contradictory (`RA-14`): line 62 (2.3, push through the project MCP of D2), line 80 (`git push origin` plus MCP mapped to G-12), line 83 ("no other path in 061"), line 108 (`git push origin` from the session, chosen) and line 109 (one broker push for everything) | `grep -n -i "push" docs/decisions/ADR-0038-github-access.md` prints lines 62, 80, 83, 108 and 109 as described |
| RV-61-33 | S2 | The `Hecho al terminar` line still says the host does push, PR and merge end to end with the automatic solution; push is now a human step (D3, re-plan 4), so the sprint's definition of done contradicts D3 and abort criterion 3 | `sed -n 41p docs/sprints/061-core-pipeline/IMPLEMENTATION_PLAN.md` prints the unchanged line |
| RV-61-34 | S2 | G-15 is in the plan but has no row in this file, so the sprint check fails; the shared-file table does not list `ADR-0038` for G-08 and G-15; the Operation cells of G-10, G-11, G-12 and G-13 lack the re-plan 4 text (RV-61-29 precedent); the unit counts still say 28 and `doc_orchestrator` 15 in this file, `agent_assignment.md` and `skill_assignment.md`; G-14 still reads "only if M2 fails" | `python3 scripts/check_task_scope.py --sprint-dir docs/sprints/061-core-pipeline` prints "Unit G-15: in the plan Work section but not in task_scope.md."; `grep -c "^\| [PGCR]-[0-9]" docs/sprints/061-core-pipeline/IMPLEMENTATION_PLAN.md` prints 29 |
| RV-61-35 | S2 | The plan cost row "Work units" still says 28 (27 + G-14 condicional); G-15 makes 29 and M2 FAIL makes G-14 unconditional; the segment table of this file still carries "G-14 runs only if M2 fails" and arithmetic without G-15 | `sed -n 147p docs/sprints/061-core-pipeline/IMPLEMENTATION_PLAN.md`; line 44 of this file |
| RV-61-36 | S3 | G-14 keeps "solo si M2 falla" although M2 FAIL is measured, and does not state what it now protects (the nucleus `push_branch`, D7) | `grep -n "solo si M2 falla" docs/sprints/061-core-pipeline/IMPLEMENTATION_PLAN.md` returns the G-14 row |
| RV-61-37 | S3 | The done-criteria of G-10..G-13 run only `verify_references.py`, `make verify`, `map_workflows.py --check` and `check_model_tiers.py`; none checks that the human-push text is present, so each row can pass without the re-plan 4 content (`unambiguous_action`, `fail_closed_claims`) | plan lines 94-97 |
| RV-61-38 | S3 | `agents.md` `RA-09` says "keychain service and git credential helper stay open (`KI-059-21`)"; G-01 M2 measured that inside the host sandbox the helper returns no password (`login.keychain-db` in `denyRead`); re-plan 4 builds D3 on that fact and no unit reconciles the two statements | `GITHUB_ACCESS_MEASUREMENT.md` line 145 against `agents.md` line 157 |

Checked and clean: abort criterion 3 against D3; the abort-criteria summary ("M2 no es criterio de aborto"); the `Re-plan 4` approval row reads "Aprobación pendiente" (a human line, not a defect); G-15 assignee and risk against the cost group `modify/doc/low`; `RA-09` and `RA-15` in the diff (no secret, no host identifier); row 14 of the out-of-scope table.

**Round result**: opened RV-61-31 S2, RV-61-32 S2, RV-61-33 S2, RV-61-34 S2, RV-61-35 S2, RV-61-36 S3, RV-61-37 S3, RV-61-38 S3; highest S2; next round 2

## Re-plan 4 round 2 — audit of the round-1 fixes of the post-M2 host push re-plan (clause a)

Loop note: no `**Human decision**:` line follows the round-1 record of Re-plan 4, so this round continues that loop as its second consecutive round; clause (d) reserves such lines to the main session.

Diff audited: `git show 9fd8ee8` (`IMPLEMENTATION_PLAN.md`: `Hecho al terminar`, D3, shared-file note, G-10..G-15, files table, Work units) and `git show 9694d25` (`task_scope.md`, `agent_assignment.md`, `skill_assignment.md`), nothing else. Auditor: `rule_validator`, fresh dispatch; transcribed by the main session. The auditor numbered its new findings from RV-61-40; they are renumbered here RV-61-39 and RV-61-40 so the series has no gap.

Task-scope changes made in this round: none.

Closure of the round-1 findings:

| ID | Verdict | Proof |
| :--- | :--- | :--- |
| RV-61-31 | closed | G-15 criterion `rg -n "branch push is a human step" docs/decisions/ADR-0038-github-access.md` exits `1` today; `rg -n "no other path in 061"` (line 83) and `rg -n "from the session \(chosen\)"` (line 108) exit `0` today; all three flip only after G-15 |
| RV-61-32 | closed | plan G-15 lists every push text: `grep -n -i push docs/decisions/ADR-0038-github-access.md` gives lines 40, 62, 80, 83, 108, 109, all in scope; lines 22 (M2 measured) and 82 (G-14) need no change |
| RV-61-33 | closed | plan line 41 states PR, status and merge by the MCP and the branch push as a human step outside the sandbox (D3, re-plan 4), consistent with abort criterion 3 |
| RV-61-34 | closed | `check_task_scope.py --current-sprint` exits `0`; G-15 row present; `ADR-0038` shared-file row present; G-10..G-14 cells restated; `grep -c "^\| [PGCR]-[0-9]"` over the plan gives 29, `doc_orchestrator` 16, `implementer_agent` 12 |
| RV-61-35 | closed | plan Work units 29; segments recomputed: G-02 239074, G-12 204789, G-15 184356 (115354 + 66204 + 2798), C-05 74456; C-01..R-05 after G-15 would reach 248508 > 242448, so the cut at G-15 is arithmetic |
| RV-61-36 | closed | `grep -rn "only if M2 fails\|solo si M2 falla" docs/sprints/061-core-pipeline` matches only quotes inside the round-1 record; G-14 states the nucleus `push_branch` purpose in the plan, this file and both assignment files |
| RV-61-37 | closed | the five criteria fail today: `rg` exits `1` on `rules/project_topology.md`, `agents/devops_agent.md`, `workflows/deployment_workflow.md` and the ADR, and `2` on the not yet created guide; D3 names the literal |
| RV-61-38 | open | `agents.md` line 157 unchanged ("keychain service and git credential helper stay open (`KI-059-21`)"); M2 reads "helper returns no password"; no unit reconciles the two |

New findings:

| ID | Severity | Finding | Proof |
| :--- | :--- | :--- | :--- |
| RV-61-39 | S3 | `skill_assignment.md` line 106 now cites 29 Work rows but keeps "7 of the 28 units" in the same cell (`RA-14` residue; the 7 units still hold, G-15 is Markdown) | `grep -n "7 of the 28" docs/sprints/061-core-pipeline/*.md` matches line 106 only |
| RV-61-40 | S3 | The G-10 criterion says the literal exits `0` "en una fila `S-5`"; `rg -n` over the file proves the phrase, not the row, so the clause is not executable as written | plan line 94, this file line 80; `rg -n "branch push is a human step" rules/project_topology.md` exits `1` today |

Checked and clean: segment arithmetic above; G-15 cost group `modify/doc/low` = 2798; the `Suspend after` mark moved from G-14 to G-15 with file order G-13, G-14, G-15.

Checks (clause e):

| Command | Exit | Output |
| :--- | :--- | :--- |
| `python3 scripts/check_task_scope.py --current-sprint` | 0 | `[OK] check_task_scope` |
| `python3 scripts/check_sprint_refs.py --current-sprint` | 0 | `[OK] check_sprint_refs` |
| `python3 scripts/check_absolute_paths.py` | 0 | `No local developer-machine absolute paths found.` |
| `python3 skills/token-saver-auditor/scripts/audit_plan.py --current-sprint` | 0 | `[OK] audit_plan` |

**Round result**: opened RV-61-39 S3, RV-61-40 S3 (closed RV-61-31..37, RV-61-38 S3 still open); highest S3; next human approval

### Human decisions on the open S3 findings of re-plan 4 (2026-12-18, clause b)

| Finding | Decision | Commit |
| :--- | :--- | :--- |
| RV-61-38 | no change to `agents.md`: "stay open" in `RA-09` means reachable, which M2 confirms ("KI-059-21 re-measured: the helper is reachable and returns no credential", `GITHUB_ACCESS_MEASUREMENT.md` section `## G-01 — M2 host sandbox push`) | none |
| RV-61-39 | applied without another round | `b35d770` |
| RV-61-40 | applied without another round | `b35d770` |

Re-plan 4 approved at plan commit `b35d770`.

**Human decision**: 2026-12-18; approval

## Re-plan 5 round 1 — audit of the post-G-14 broker guide re-plan (clause a)

Loop note: the last line before this section is `**Human decision**: 2026-12-18; approval` (the approval of re-plan 4), which starts a fresh loop in `scripts/check_task_scope.py`; this round adds no `re-plan` line (clause (d) reserves `**Human decision**:` lines to the main session). The 2026-12-20 decision that motivates re-plan 5 (G-14 `373c52a` makes `push_branch` require `root_commits`, which `docs/guides/GITHUB_BROKER_SETUP_GUIDE.md` does not name) is recorded in the plan row `Re-plan 5` and in the commit message of `e0daef3`.

Diff audited: `git show e0daef3` (one file, `IMPLEMENTATION_PLAN.md`: new row G-16, Cost row, Documentary impact row and a `Re-plan 5` approval row), read against `git show 373c52a` and `docs/guides/GITHUB_BROKER_SETUP_GUIDE.md`. Auditor: `rule_validator`, fresh dispatch; transcribed by the main session.

Task-scope changes made in this round: none.

| ID | Severity | Finding | Proof |
| :--- | :--- | :--- | :--- |
| RV-61-41 | S2 | G-16 is in the plan but has no row in this file, in `agent_assignment.md` or in `skill_assignment.md`; the counts stay at 29 units and `doc_orchestrator` 16 (`RA-14`) | `check_task_scope.py --sprint-dir docs/sprints/061-core-pipeline` exits `2` ("Unit G-16: in the plan Work section but not in task_scope.md"); `check_sprint_refs.py` exits `2` on `task_scope.md` and `agent_assignment.md` |
| RV-61-42 | S2 | The G-16 clause on the `scripts/github_broker.py` line citations has no instrument in its done-criterion (RV-61-40 class), and the citations were already wrong before G-14, so "tras G-14" understates the work | at `373c52a~1`, `sed -n 247p` prints `Returns:`, `253p` prints `now = int(time.time())`, `272p` prints `BrokerRefusal: GitHub did not issue a token.`; the guide cites those lines for other code (lines 60, 89-92, 182, 184 of the guide) |
| RV-61-43 | S3 | The plan takes `root_commits` from `git rev-list --max-parents=0 --all`; in a clone that holds fetched foreign or fork refs `--all` lists foreign roots and whitelists them, against the purpose of G-14; the broker refusal text says `HEAD` | `git show 373c52a -- scripts/github_broker.py` prints "(list them with `git rev-list --max-parents=0 HEAD`)" |
| RV-61-44 | S3 | `rg -n "root_commits"` exits `0` on a single match, so it does not prove the field row, the five fields, step 3 and the two problem rows; the "four fields" change is not asserted | `grep -n "four fields" docs/guides/GITHUB_BROKER_SETUP_GUIDE.md` matches line 96 today |
| RV-61-45 | S3 | `skill_assignment.md` line 23 says "Existing tools cover the 28 units", stale since G-14 and G-15 (`RA-14` residue of RV-61-39) | `grep -n "28 units" docs/sprints/061-core-pipeline/skill_assignment.md` matches line 23 |

Checked and clean: the Cost row 30 (`grep -c "^| [PGCR]-[0-9]"` over the plan gives 30, `doc_orchestrator` 17, `implementer_agent` 12); the files-table row; the `Re-plan 5` approval row reads "Pendiente de aprobación" (a human line, not a defect); G-16 assignee and risk against the `modify/doc/low` group; the guide is a live subject (`scripts/github_broker.py` and `scripts/install_broker.py` cite it); the guide's step 3 command exits `2` on a failed check, which supports the planned `0`/`2` criterion; no `RA-09` or `RA-15` content in the diff. `audit_plan.py` and `check_forge_ladder.py` exit `0`.

**Round result**: opened RV-61-41 S2, RV-61-42 S2, RV-61-43 S3, RV-61-44 S3, RV-61-45 S3; highest S2; next round 2

## Re-plan 5 round 2 — audit of the round-1 fixes of the post-G-14 broker guide re-plan (clause a)

Loop note: no `**Human decision**:` line follows the round-1 record of Re-plan 5, so this round continues that loop as its second consecutive round; clause (d) reserves such lines to the main session.

Diff audited: `git show c117e90` (`IMPLEMENTATION_PLAN.md`: G-16 row) and `git show 3a8ba1c` (`task_scope.md`, `agent_assignment.md`, `skill_assignment.md`). Auditor: `rule_validator`, fresh dispatch; transcribed by the main session.

Task-scope changes made in the round-1 fixes: G-16 row added; segment cut moved from G-15 to G-16 (187154).

| ID | Status | Proof |
| :--- | :--- | :--- |
| RV-61-41 | closed | G-16 rows in `task_scope.md`, `agent_assignment.md` and `skill_assignment.md`; counts 30 and `doc_orchestrator` 17; `check_task_scope.py`, `check_sprint_refs.py` and `check_forge_ladder.py` exit `0` |
| RV-61-42 | closed | the plan G-16 cites by function or constant; `rg -n "github_broker\.py.? lines? [0-9]"` (guide lines 17, 60, 74, 125, 128, 179, 182, 184) and `rg -n "\| lines? [0-9]"` (guide lines 89-92) exit `0` today, target `1` |
| RV-61-43 | closed | the plan names `git rev-list --max-parents=0 HEAD`, never `--all`, as the broker message at `scripts/github_broker.py:387` does |
| RV-61-44 | closed | field-row `rg` and refusal-row `rg` exit `1` today, target `0` (the refusal text is the literal of `scripts/github_broker.py:398`); `rg -n "four fields"` exits `0` today, target `1` |
| RV-61-45 | closed | `skill_assignment.md` line 23 reads "cover the 30 units" |

| ID | Severity | Finding | Proof |
| :--- | :--- | :--- | :--- |
| RV-61-46 | S3 | "Step 1 names five fields" is proven only by the absence of `four fields`; "step 3 checks a non-empty list of 40-hex SHAs" is proven only by exit `0` with the key and `2` without it, with no malformed `root_commits` case | plan G-16 done-criterion (`c117e90`); guide lines 96 and 98 |

Checked and clean: segment G-16 115354 + 66204 + 2798 + 2798 = 187154; C-01..R-05 after G-16 = 251306 > 242448; counts over the plan 30, `doc_orchestrator` 17, `implementer_agent` 12, `orchestrator` 1; the task_scope G-16 Operation cell matches the plan row clause by clause; `graph_query.py dependents` prints `[]`. `audit_plan.py`, `check_task_scope.py`, `check_sprint_refs.py` and `check_forge_ladder.py` exit `0`.

**Round result**: opened RV-61-46 S3 (closed RV-61-41..45); highest S3; next human approval

### Human decisions on the open S3 findings of re-plan 5 (2026-12-20, clause b)

| Finding | Decision | Commit |
| :--- | :--- | :--- |
| RV-61-46 | applied without another round | `8eec82a` |

Re-plan 5 approved at plan commit `8eec82a`.

**Human decision**: 2026-12-20; approval

## Wave 2 execution decisions (2026-12-20)

| Unit | Decision | Commit |
| :--- | :--- | :--- |
| R-01 | `47bf711` also prohibited rebase, which D12 does not state; the human chose to remove it, so the `RA-08` row prohibits only squash | `cfbbef1` |
| R-01 | Squash-merge texts outside R-05 and R-06 (`workflows/start_workflow.md` line 27, docstrings and comments of `scripts/detect_drift.py`, `scripts/session_state.py`, `scripts/branch_sovereignty.py`) stay out of 061; the human chose a 062 roadmap entry, which C-05 writes in appendix 062 | none |
