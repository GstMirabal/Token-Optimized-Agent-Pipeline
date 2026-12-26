# Task Scope — Sprint 062 (core-pipeline)

Source: `docs/sprints/062-core-pipeline/IMPLEMENTATION_PLAN.md` (`## Work`: P-01, P-02, S-01 to S-41, G-01 to G-24 without G-10, G-13, G-20 and G-22, C-01 to C-12, 75 units; `## Design` D1-D15; `## Abort criterion` 1-3), HEAD `fa8718ab` (re-plan of session 148) with the fixes of audit round 22 and the re-plans of session 152 (`364dceb9` and the round 24 section), base `a3afca1b`.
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

`baseline_context` = 60612 (`config/unit_cost_estimates.json`). The check refuses an accumulated `Est. cost` above 242448 between two `Suspend after: yes`, summed in file row order. Group per row: the exact `operation/filetype/risk` group when it exists, else `operation/filetype`, else the `risk` group. `rules/*.md` uses `rule`; `workflows/*.md`, `agents/*.md`, ADRs, guides, roadmaps, sprint documents and `SKILL.md` use `doc`; `scripts/*.py`, `hooks/*.py` and `tests/*.py` use `script`; JSON, YAML and skill directories use the `risk` group.

| Units | Group | Est. cost each |
| :--- | :--- | :--- |
| P-01, S-02, S-08, S-12 to S-21, S-28, S-33 | `risk low` | 4613 |
| P-02, S-01, S-11, G-06, G-07 | `create/doc` (no risk split) | 115354 |
| S-22, G-04 | `risk medium` | 10101 |
| G-09 | `risk high` | 54797 |
| S-03, S-07, S-25, S-27, S-32, S-35, S-36, S-39, S-41, G-02, G-05, G-21, G-23, C-05, C-06 | `modify/script/medium` | 10101 |
| S-26, S-37, S-40, G-03, C-02, C-03, C-04, C-08, C-12 | `modify/script/low` | 4717 |
| G-11 | `modify/script/high` | 66204 |
| S-23, G-08 | `create/script/medium` | 33574 |
| S-04, G-19 | `modify/rule/medium` | 7867 |
| S-05, G-01, G-14, G-15, G-16, G-17 | `modify/doc` (no medium or high split) | 3753 |
| S-06, S-09, S-10, S-24, S-29, S-30, S-31, S-38, G-12, G-18, G-24, C-01, C-07, C-09, C-10, C-11 | `modify/doc/low` | 2798 |
| S-34 | `modify/rule/low` | 4037 |

| Segment closes at | Accumulated `Est. cost` | Reason |
| :--- | :--- | :--- |
| S-02 | 239934 | P-01 to S-02; S-26 would reach 244651 |
| S-09 | 52236 | S-26, S-03 to S-07, S-27 and S-09; S-11 opens the next segment |
| S-33 | 200653 | S-11 to S-33 in row order, with S-34 before S-32; S-22 to S-25 would reach 257227 |
| S-25 | 56574 | S-22 to S-25 |
| S-40 | 52636 | End of blocks P and S (plan `## Cost`): S-35 to S-41, with S-41 before S-38 |
| G-05 | 38773 | G-01 to G-05; G-06 plus G-07 would reach 269481 |
| G-07 | 230708 | G-06, G-07; G-08 would reach 264282 |
| G-21 | 206050 | End of block G (plan `## Cost`): G-08 to G-21 in row order |
| C-12 | 57777 | Block C; last unit, Phase 7 follows in fresh dispatches |

Total estimate: 1135341 `fresh` tokens over the 75 units. Phases 2-4, the two Phase 7 gates and Phase 8 are not in the figure.

## Work

Status values: ⏳ pending, ✅ committed (short SHA). Risk is transcribed from the plan; Operation is the plan's operation, shortened. No `Depends on` column: the column would switch Phase 6 to the parallel-batch procedure, whose rule against a committing subagent contradicts dispatch group K-1 of `agent_assignment.md`. Units run in series in row order; the order constraints are listed under "Jurisdiction, ordering and companions".

### Precondition

| # | File | Operation | Risk | Assignee | Model | Effort | Est. cost | Suspend after | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| P-01 | `config/model_tiers.json` | modify — `catalog_snapshot.cli_version` to the installed CLI, human-confirmed; `make verify` exits 0 or the new failure is a KI | low | `implementer_agent` | sonnet | medium | 4613 | | ✅ `c773d6bd` |
| P-02 | `docs/sprints/062-core-pipeline/RELEASE_MEASUREMENT.md` | create — A1: deploy keys offered as bypass actor and no other write deploy key; A2: environment `release` with a required reviewer and restricted to `main`, self-approval allowed; the App reads of 2026-12-22 behind the re-plan. No Client ID, no secret, no name of another project | high | `doc_orchestrator` | sonnet | medium | 115354 | | ✅ `15c6c3e4` |

### Block S — External skills

| # | File | Operation | Risk | Assignee | Model | Effort | Est. cost | Suspend after | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| S-01 | `docs/decisions/ADR-0039-external-skill-intake.md` | create — D3 to D6; amends `ADR-0028` section 2.4 and the D8 row of `ADR-0024` | medium | `doc_orchestrator` | sonnet | medium | 115354 | | ✅ `0dbaa360` |
| S-02 | `claude/settings.hooks.json` | modify — remove `skills.sh` from `sandbox.network.allowedDomains` | low | `implementer_agent` | sonnet | medium | 4613 | yes | ✅ `36db3d27` |
| S-26 | `tests/test_install.py` | modify — the fixture `install` sets `AGENTS_GRAPH_HOME` to a directory of `tmp_path` (KI-062-03) | low | `implementer_agent` | sonnet | medium | 4717 | | ✅ `158c694a` |
| S-03 | `scripts/merge_json.py` | modify — `RETIRED_VALUES` removes `skills.sh` from hosts; test `tests/test_merge_json.py` | medium | `implementer_agent` | sonnet | medium | 10101 | | ✅ `073ddad3` |
| S-04 | `rules/skills_and_integrations.md` | modify — two-rung ladder and entry rule D4 | medium | `doc_orchestrator` | sonnet | medium | 7867 | | ✅ `0b9cd43a` |
| S-05 | `agents/skill_architect.md` | modify — `skill_search` and description without external search; `check_model_tiers.py` exits 0 | medium | `doc_orchestrator` | sonnet | medium | 3753 | | ✅ `831b4bd8` |
| S-06 | `docs/standards/templates/SKILL_ASSIGNMENT_TEMPLATE.md` | modify — rung table and example without `skills.sh` and `autoskills-3rd`; `check_template_gates.py` exits 0 | low | `doc_orchestrator` | sonnet | medium | 2798 | | ✅ `56eaef49` |
| S-07 | `scripts/check_forge_ladder.py` | modify — from sprint 62 a creation needs a rung 1 miss; earlier sprints unchanged; test `tests/test_check_forge_ladder.py` | medium | `implementer_agent` | sonnet | medium | 10101 | | ✅ `b84ebbc7` |
| S-27 | `hooks/on_commit.py` | modify — `audit_three_file_standard` skips a skill with no file left in the git index and refuses one that keeps files without `SKILL.md`, also when `SKILL.md` was moved out (`--no-renames` in this audit only) (KI-062-05); docstring names rung P2 (KI-062-04); test in a real git repository in `tests/test_on_commit.py` | medium | `implementer_agent` | sonnet | medium | 10101 | | ✅ `0614090a` |
| S-09 | `skills/README.md` | modify — third-party example without `autoskills-3rd` | low | `doc_orchestrator` | sonnet | medium | 2798 | yes | ✅ `9f84260f` |
| S-11 | `docs/sprints/062-core-pipeline/SKILL_PROVENANCE.md` | create — 17 rows with the literal `skill` in the first column: repository, commit, differences, full read, `keep` or `delete`; downloads are data | high | `skill_architect` | sonnet | medium | 115354 | | ✅ `7b17bd6d` |
| S-08 | `skills/autoskills-3rd` | delete — with its entries in `skills/manifest_skills.json` and `config/invocation_exceptions.json` | low | `skill_architect` | sonnet | medium | 4613 | | ✅ `e7279ea1` |
| S-10 | `skills/sprint-architect/SKILL.md` | modify — `Origin` line without `skills.sh` | low | `skill_architect` | sonnet | medium | 2798 | | ✅ `208d94d1` |
| S-12 | `skills/accessibility` | modify — rename to `-3rd` or delete per S-11; create, rename or remove its `NOTICE.md` row and manifest entry | low | `skill_architect` | sonnet | medium | 4613 | | ✅ `5f7b161f` |
| S-13 | `skills/frontend-design` | modify — same as S-12 | low | `skill_architect` | sonnet | medium | 4613 | | ✅ `695a09a3` |
| S-14 | `skills/nodejs-backend-patterns` | modify — same as S-12 | low | `skill_architect` | sonnet | medium | 4613 | | ✅ `48c09a55` |
| S-15 | `skills/nodejs-best-practices` | modify — same as S-12 | low | `skill_architect` | sonnet | medium | 4613 | | ✅ `9ec2bbc2` |
| S-16 | `skills/seo` | modify — same as S-12 | low | `skill_architect` | sonnet | medium | 4613 | | ✅ `0450c395` |
| S-17 | `skills/tailwind-css-patterns` | modify — same as S-12 | low | `skill_architect` | sonnet | medium | 4613 | | ✅ `3425aab6` |
| S-18 | `skills/typescript-advanced-types` | modify — same as S-12 | low | `skill_architect` | sonnet | medium | 4613 | | ✅ `00a8cf79` |
| S-19 | `skills/vercel-composition-patterns` | modify — same as S-12 | low | `skill_architect` | sonnet | medium | 4613 | | ✅ `374b2bf9` |
| S-20 | `skills/vercel-react-best-practices` | modify — same as S-12 | low | `skill_architect` | sonnet | medium | 4613 | | ✅ `d803a011` |
| S-21 | `skills/vite` | modify — same as S-12 | low | `skill_architect` | sonnet | medium | 4613 | | ✅ `fa2e360e` |
| S-28 | `skills/skills-samples-3rd` | delete — with its entries in `skills/manifest_skills.json` and `config/invocation_exceptions.json` and the skill count of `README.md` | low | `skill_architect` | sonnet | medium | 4613 | | ✅ `609549f0` |
| S-29 | `docs/sprints/062-core-pipeline/SKILL_PROVENANCE.md` | modify — row 18 for `skills/graphify` (single file identical at `461e346f`, no tree match), and the mode of `aggregate_benchmark.py` corrected; the D5 check gives 18 | low | `skill_architect` | sonnet | medium | 2798 | | ✅ `8649d0d3` |
| S-30 | `commands/graphify.md` | modify — replace Step 1 and the interpreter guard of the skill with the `venv_skillopt` interpreter, stop when the import fails; prohibit every install the skill asks for, `graphify hook install` and `graphify claude install`; module form only | low | `doc_orchestrator` | sonnet | medium | 2798 | | ✅ `2f95b481` |
| S-31 | `NOTICE.md` | modify — `graphify` row, line 3 corrected, `skill-creator` declared modified, MIT text with 7 verbatim copyright lines, the two repositories without a licence file declared (KI-062-11) | low | `doc_orchestrator` | sonnet | medium | 2798 | | ✅ `2595be75` |
| S-34 | `rules/skills_and_integrations.md` | modify — the `-3rd` suffix rule names its two exceptions, `skills/skill-creator` and `skills/graphify`, both recorded in `config/external_skills.json` | low | `doc_orchestrator` | sonnet | medium | 4037 | | ✅ `0ce46e6a` |
| S-32 | `hooks/on_commit.py` | modify — audit the git index instead of the disk, following an indexed symlink; refuse the commit when `git diff --cached` fails; `fix(` with tests in `tests/test_on_commit.py` (KI-062-07, KI-062-08) | medium | `implementer_agent` | sonnet | medium | 10101 | | ✅ `78e7546f` |
| S-33 | `config/quality_audit_exclusions.json` | modify — ten entries and `_doc` to upstream commit `2c7ec5e7` with `match` measured again (KI-062-10) | low | `implementer_agent` | sonnet | medium | 4613 | yes | ✅ `ca725e28` |
| S-22 | `config/external_skills.json` | create — after S-28 to S-34, with the S-11 table, the S-29 row and the list of own directories confirmed by the human (16 external, 15 own): directory, repository, commit and local tree hash per kept skill, a modified-copy mark for a kept skill without a match (not for `skills/graphify`, whose single file is identical), and the list of own directories; an unmatched `-3rd` or `skill-creator` returns to Phase 1 before any deletion | medium | `implementer_agent` | sonnet | medium | 10101 | | ✅ `adf1e3ed` |
| S-23 | `scripts/check_external_skills.py` | create — exit 2 on a directory neither recorded nor listed as own, a missing record, a missing directory or a hash difference; `Makefile` call; test `tests/test_check_external_skills.py` | medium | `implementer_agent` | sonnet | medium | 33574 | | ✅ `ccabf640` |
| S-24 | `docs/audits/THIRD_PARTY_PROVENANCE_REGISTER.md` | modify — close each open row with the S-11 result | low | `doc_orchestrator` | sonnet | medium | 2798 | | ✅ `702e8a4a` |
| S-25 | `scripts/install.py` | modify — remove from the host the broken `.claude/skills` links into `.agents/skills`; stop linking `skills/graphify` and remove its existing link; where copies are installed, name those in `RETIRED_SKILLS` (with `graphify`) and delete none; tests `tests/test_install.py`, `tests/test_installer.sh` | medium | `implementer_agent` | sonnet | medium | 10101 | yes | ✅ `9a3fc304` |
| S-35 | `hooks/on_commit.py` | modify — exit 2 when `git show` or `git diff` fails, except a deleted path, a gitlink and an unmerged path; that `git diff` ignores colour, external diff and textconv settings; scan files that are not UTF-8; an unexpected exception in `main()` exits 2, a failed state mirror does not; `fix(` with tests in `tests/test_on_commit.py` (KI-062-12, KI-062-13) | medium | `implementer_agent` | sonnet | medium | 10101 | | ✅ `9c107067` |
| S-36 | `hooks/on_commit.py` | modify — recognise `git commit` and `git push` behind global options, quoted values included; refuse every refspec whose destination is `main` or `master`; for the commit, `-C`, `--git-dir` and `--work-tree` stay out and the docstring declares it; `fix(` with test in `tests/test_on_commit.py` (KI-062-15) | medium | `implementer_agent` | sonnet | medium | 10101 | | ✅ `73edb6fd` |
| S-37 | `hooks/telemetry.py` | modify — `log_error` creates its file inside the `try`, which catches every `Exception`; `fix(` with test `tests/test_telemetry.py` (KI-062-14) | low | `implementer_agent` | sonnet | medium | 4717 | | ✅ `a7c48a4f` |
| S-41 | `scripts/graph_query.py` | modify — without `--root`, a host reads the graph of its project and not the one of `.agents`; the nucleus does not change; `fix(` with test in `tests/test_graph_query.py` (RV-62-68) | medium | `implementer_agent` | sonnet | medium | 10101 | | ✅ `2e907e3e` |
| S-38 | `commands/graphify.md` | modify — quoted interpreter in the `Invocation form` table; section `Questions` sends code questions to `scripts/graph_query.py` (after S-41), no natural-language query; other corpora go to `GRAPH_REPORT.md` (KI-062-16, KI-062-17) | low | `doc_orchestrator` | sonnet | medium | 2798 | | ✅ `23971d56` |
| S-39 | `scripts/session_start.py` | modify — in a host, `_bridge_triage` runs the installer when the `claude` bridge lock is stale; `cursor` keeps the lock refresh (KI-062-20), and an incomplete or divergent `cursor` mirror that holds files the install would delete gives an advisory instead of an install; a failed install over an intact mirror is an advisory and the boot exits 0; `fix(` with test in `tests/test_session_start.py` (KI-062-18) | medium | `implementer_agent` | sonnet | medium | 10101 | | ✅ `596953f0` |
| S-40 | `scripts/install.py` | modify — link only directories that hold `SKILL.md` and remove the installer link of one that does not; `fix(` with test in `tests/test_install.py` (KI-062-19) | low | `implementer_agent` | sonnet | medium | 4717 | yes | ✅ `9b28e918` |

### Block G — Signed release, broker and GitHub access

| # | File | Operation | Risk | Assignee | Model | Effort | Est. cost | Suspend after | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| G-01 | `docs/guides/GITHUB_ACCESS_GUIDE.md` | modify — `claude mcp list` with the `get` warning; `CERTIFICATE_VERIFY_FAILED` row per operating system | medium | `doc_orchestrator` | sonnet | medium | 3753 | | ✅ `e7b8e3f8` |
| G-02 | `scripts/install_github_mcp.py` | modify — write to a temporary file and rename; `fix(` with test `tests/test_install_github_mcp.py` | medium | `implementer_agent` | sonnet | medium | 10101 | | ✅ `c869b1e6` |
| G-03 | `scripts/install_github_mcp.py` | modify — detect an existing `github` registration and print the removal command; `fix(` with test | low | `implementer_agent` | sonnet | medium | 4717 | | ✅ `32964086` |
| G-04 | `claude/mcp.json` | modify — remove the remote `github` server; test `tests/test_mcp_template.py` | medium | `implementer_agent` | sonnet | medium | 10101 | | ✅ `9c521e4b` |
| G-05 | `scripts/merge_json.py` | modify — remove the remote `github` server from hosts by `url`; a changed entry stays; test `tests/test_merge_json.py` | medium | `implementer_agent` | sonnet | medium | 10101 | yes | ✅ `eb087af8` |
| G-06 | `docs/architecture/RELEASE_BLUEPRINT.md` | create — blueprint from the template, before the code | low | `doc_orchestrator` | sonnet | medium | 115354 | | ✅ `5af6c80a` |
| G-07 | `docs/decisions/ADR-0040-release-in-actions.md` | create — D7 to D13; amends `ADR-0025` (also D2, local scope in the nucleus), removes the nucleus registration from `ADR-0038` D14, amends `ADR-0035`, `ADR-0037`, `ADR-0038` D6 and D7 and the listing command of `ADR-0036` | high | `doc_orchestrator` | sonnet | medium | 115354 | yes | ✅ `83ac27cc` |
| G-08 | `scripts/release_preflight.py` | create — D9 (2): first `## [X.Y.Z]` section of `CHANGELOG.md`, commit equal to the tip of `main`, tag absent; passes or fails, no outputs; `invoked_by: .github/workflows/release.yml`; test `tests/test_release_preflight.py` | medium | `implementer_agent` | sonnet | medium | 33574 | | ✅ `d2c3be43` |
| G-09 | `.github/workflows/release.yml` | create — `workflow_dispatch` with no inputs, no job outputs, environment `release`, pinned actions, `contents: write` on the signing job only; preflight job with no environment or secrets; signing job per D9 (3): version from `CHANGELOG.md` in the full `X.Y.Z` form, signs `github.sha`, no `${{ }}` inside `run:`, no interpreter that loads checkout files, pinned `actions/checkout` with `persist-credentials: false` as its only action, Release body and `config/allowed_signers` read as data; annotated signed tag `vX.Y.Z`, `verify-tag`, push without force with the deploy key and pinned host key, then in a later step the Release of that tag already on the remote, named `vX.Y.Z`, not a prerelease, body the full text of the `## [X.Y.Z]` section of `CHANGELOG.md`; both keys in `600` temporary files, always removed; test `tests/test_release_workflow.py`: the whole file equals a reviewed copy held in that test file, and the version and body steps, read from the YAML, run with `bash` on temporary `CHANGELOG.md` files (a sealed version gives exactly that version and the text of its section, without the next one; a heading that is not `X.Y.Z`, a multi-line value, no version or an empty section exit non-zero); no other step runs before deployment | high | `implementer_agent` | sonnet | medium | 54797 | | ✅ `b718aab8` |
| G-11 | `scripts/github_broker.py` | modify — remove `push_tag` and `create_release` with their tests; `merge_pr` compares the `.github/workflows` tree of the head with `main`, refuses a difference and sends the checked head `sha` (D11); needs `H-011` in the branch and keeps its isolation tests, minus the `push_tag` cases (RV-62-23, RV-62-35); tests in `tests/test_github_broker.py` | high | `implementer_agent` | sonnet | medium | 66204 | | ✅ `94977e29` |
| G-12 | `docs/architecture/GITHUB_BROKER_BLUEPRINT.md` | modify — five operations, the D11 refusal and the local-scope registration | low | `doc_orchestrator` | sonnet | medium | 2798 | | ✅ `6eeaf9fe` |
| G-14 | `workflows/deployment_workflow.md` | modify — nucleus push, PR, status and merge by broker, except a PR that changes `.github/workflows/`, which the human merges in the web with a merge commit (D11, `RA-08`); `release_tagging` and `github_release` become one step in which the human launches `release.yml` with no inputs and approves it, and the agent verifies the tag after `git fetch --tags origin`; `broker_precondition` names four tools; the three acts PROHIBITED to the agent; if the tag is pushed and the Release fails, the human creates it in the web from that tag with the same `CHANGELOG.md` section as body; D12 exit; a failing check is diagnosed with the public API, then the same command locally, then a log pasted by the human (KI-062-25) | high | `doc_orchestrator` | sonnet | medium | 3753 | | ✅ `a3164b51` |
| G-15 | `workflows/deployment_workflow.md` | modify — listing (b1) with `--paginate`, `includes_parents=false` and a `main` or tags filter | medium | `doc_orchestrator` | sonnet | medium | 3753 | | ✅ `8d307cc1` |
| G-23 | `scripts/check_github_posture.py` | modify — repeatable option naming each admitted actor (`Integration` with `actor_id`, or `DeployKey`) on the creation-only tag ruleset, exact match; `fix(` with test `tests/test_check_github_posture.py` | medium | `implementer_agent` | sonnet | medium | 10101 | | ✅ `49cf6b6f` |
| G-16 | `workflows/repository_hardening_workflow.md` | modify — environment with self-approval allowed and the administrator bypass turned off (recommended to an adopter, not required; KI-062-26), two secrets, deploy key generated outside agent-readable paths and deleted after upload, deploy key as bypass actor, a step that lists the deploy keys again (one with write access), later removal of the broker App actor, add the D11 refusal to the `merge_pr` paragraph, call the check with the G-23 option | medium | `doc_orchestrator` | sonnet | medium | 3753 | | ✅ `ae42e459` |
| G-17 | `docs/guides/GITHUB_BROKER_SETUP_GUIDE.md` | modify — the five operations of D10, local-scope registration run from the nucleus checkout and never from the temporary clone, after `claude mcp remove agents-broker -s user`, removal of the local signing key and broker reinstall in one step after `v4.45.0` verifies (D8, D12) | medium | `doc_orchestrator` | sonnet | medium | 3753 | | ✅ `d932b71e` |
| G-18 | `agents/devops_agent.md` | modify — nucleus operations per D10 | low | `doc_orchestrator` | sonnet | medium | 2798 | | ✅ `cde7e81e` |
| G-19 | `rules/project_topology.md` | modify — `gh` row: broker operations per D10, the D11 refusal and the G-14 prohibition; "until Sprint 062" removed | medium | `doc_orchestrator` | sonnet | medium | 7867 | | ✅ `70f42138` |
| G-24 | `docs/architecture/GITHUB_ACCESS_BLUEPRINT.md` | modify — remove "until Sprint 062", describe the nucleus path per D10 and D11, and state the G-23 option in the two rows about non-empty `bypass_actors` | low | `doc_orchestrator` | sonnet | medium | 2798 | | ✅ `8afff54c` |
| G-21 | `scripts/sync_agents_pin.py` | modify — own message for a rewritten tag, with the host step; `fix(` with test `tests/test_sync_agents_pin.py` | medium | `implementer_agent` | sonnet | medium | 10101 | yes | ✅ `3a814fdb` |

### Block C — Texts and checks

| # | File | Operation | Risk | Assignee | Model | Effort | Est. cost | Suspend after | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| C-01 | `workflows/start_workflow.md` | modify — `drift_check` per the merge commit; `bridge_check` per S-39 | low | `doc_orchestrator` | sonnet | medium | 2798 | | ✅ `721d16e8` |
| C-02 | `scripts/detect_drift.py` | modify — docstrings and message | low | `implementer_agent` | sonnet | medium | 4717 | | ✅ `fa84cab2` |
| C-03 | `scripts/session_state.py` | modify — comments, docstring and help | low | `implementer_agent` | sonnet | medium | 4717 | | ✅ `24daef9f` |
| C-04 | `scripts/branch_sovereignty.py` | modify — docstring and help; squash-recognition code stays | low | `implementer_agent` | sonnet | medium | 4717 | | ✅ `4b47fb23` |
| C-05 | `scripts/check_gate_log.py` | modify — consecutive rounds per gate from 1; `fix(` with test `tests/test_check_gate_log.py` | medium | `implementer_agent` | sonnet | medium | 10101 | | ✅ `7312567c` |
| C-06 | `scripts/check_role_artifact.py` | modify — same criterion; `fix(` with test `tests/test_check_role_artifact.py` | medium | `implementer_agent` | sonnet | medium | 10101 | | ✅ `0ff4a3ea` |
| C-07 | `workflows/pipeline_workflow.md` | modify — Phase 7 remediation id convention; row 4.2 states that the forge check refuses a claimed creation without the miss its sprint requires (KI-062-04) | low | `doc_orchestrator` | sonnet | medium | 2798 | | ✅ `b5ff8df6` |
| C-08 | `scripts/unit_cost.py` | modify — `UnitCostError` when no unit resolves; `fix(` with test `tests/test_unit_cost.py` | low | `implementer_agent` | sonnet | medium | 4717 | | ✅ `ea1505a4` |
| C-09 | `docs/roadmaps/core/pipeline/021-030-program-queue.md` | modify — measured state of appendix 062, broker retirement recorded as decided against; appendices 063, 064 (KI-062-20, KI-062-22), 065 (KI-062-21, KI-062-23, KI-062-24) | low | `orchestrator` | sonnet | medium | 2798 | | ✅ `334cbab8` |
| C-10 | `workflows/start_workflow.md` | modify — Operator path rows 1 and 2 and row `lightweight_sync` per the code (KI-062-29) | low | `doc_orchestrator` | sonnet | medium | 2798 | | ✅ `c1c6379d` |
| C-11 | `commands/start.md` | modify — step 1 limits `/agents:reconcile` to the drift exit `2` (KI-062-29) | low | `doc_orchestrator` | sonnet | medium | 2798 | | ✅ `42cb3704` |
| C-12 | `scripts/session_start.py` | modify — module docstring (network use, causes of exit `2`) and the pin stop message (KI-062-29) | low | `implementer_agent` | sonnet | medium | 4717 | | ✅ `503db1eb` |

## Jurisdiction, ordering and companions

One structural subject per unit. Units that share a subject never run together.

| Constraint | Source |
| :--- | :--- |
| P-01 first; P-02 before G-08, G-09, G-14, G-16 | Plan, abort criterion 1 |
| `H-011` before S-11 and before every G unit: pull request 106 merged and `main` merged into `ai-sprint/062`, done when `git merge-base --is-ancestor 996723df HEAD` exits 0; for S-11 and for any broker call, also the broker reinstalled by the human and Claude Code restarted after the reinstall | RV-62-23, RV-62-36, RV-62-41, RV-62-44 |
| S-02 before S-26; S-26 before S-03 and S-25; S-02 before S-03; S-04, S-05, S-06, S-09, S-27 before S-08; S-27 before S-12 to S-21 | The commit hook refuses the deletion of a whole skill until S-27 (KI-062-05); retired value must leave the template first; no live rule names a deleted path |
| S-11 before S-08, S-10, S-12 to S-22 and S-28 (group K-1 starts after S-11 and after the human confirms its table, `ADR-0039` section 2.2) | Plan S-11; `agent_assignment.md` dispatch groups |
| S-08, S-12 to S-21, S-28 in series; S-28 to S-34 before S-22; S-29 before S-31 and S-34; S-30 before S-25; S-22 before S-23; S-21 before S-24 and S-25 | Shared `skills/manifest_skills.json`, `NOTICE.md`; plan S-24, S-25 |
| S-35 before S-36; S-41 before S-38; S-39 before S-40 and C-01; S-35 to S-41 before G-01 | Shared file; plan S-38, S-39, S-40, C-01; human decision of 2026-12-23 |
| G-02 before G-03; G-04 before G-05 | Shared file; retired server must leave the template first |
| G-06 before G-08; G-07 before G-08 to G-11 | Plan G-06, G-07 |
| G-11 before G-12 | Plan G-11 |
| G-23 before G-16; G-14 before G-15 | Plan G-23; shared files |
| C-10 before C-11 | Plan C-11 |

| Companion | Units | Rule |
| :--- | :--- | :--- |
| `README.md` | S-08, a deleting S-12 to S-21, S-28, S-22, S-23, S-25, G-08 | `check_readme_counts.py` exits 0 before the commit; `--write` rewrites only the script and config counts, the skill count is edited by hand. `implementer_agent` has no write scope on `README.md`: the main session updates it |
| `docs/guides/WORKFLOWS_STEP_MAP_GUIDE.md` | G-14, G-15, G-16, C-01, C-07 when a step table changes | Regenerate with `python3 scripts/map_workflows.py`; `--check` exits 0 |
| `skills/manifest_skills.json`, `NOTICE.md`, `config/invocation_exceptions.json` | S-08, S-12 to S-21, S-28 | Plan rows S-08, S-12, S-28 |
| `Makefile` | S-23 | `RA-16` |
| `tests/test_install.py`, `tests/test_installer.sh` | S-25 | Plan row S-25 |
| `tests/test_on_commit.py` | S-32, S-35, S-36 | Plan rows S-32, S-35, S-36 |
| `hooks/on_commit_msg.py` (docstring) | S-35 | Plan row S-35 |
| `tests/test_telemetry.py` (new) | S-37 | Plan row S-37 |
| `tests/test_graph_query.py` | S-41 | Plan row S-41 |
| `tests/test_session_start.py` | S-39, C-12 | Plan rows S-39, C-12 |
| `tests/test_install.py` | S-40 | Plan row S-40 |
| `tests/test_merge_json.py` `test_retired_values_are_exactly_the_reviewed_four_lists` | S-03 | The test pins the list of paths; the unit changes it in its commit |

## Dependent files (graphify and reference graph)

`python3 scripts/graph_query.py dependents <subject>`. `claude/settings.hooks.json`, `config/model_tiers.json` and `config/github_mcp.json` answer `unknown file` (exit 2); their consumers were found with `grep`. Subjects not listed returned `[]` or are new files.

| Subject | Dependents (graph) | Dependents found by `grep` only |
| :--- | :--- | :--- |
| `scripts/merge_json.py` | `scripts/install.py`, `tests/test_merge_json.py` | none |
| `claude/settings.hooks.json` | not in graph | `tests/test_template_sandbox.py`, `tests/test_merge_json.py`, `scripts/session_start.py`, `scripts/install.py` |
| `claude/mcp.json` | `[]` | `tests/test_mcp_template.py`, `scripts/cursor_adapter.py`, `scripts/install.py`, `tests/test_merge_json.py` |
| `config/github_mcp.json` | not in graph | `scripts/install_github_mcp.py`, `tests/test_install_github_mcp.py` |
| `scripts/install.py` | `scripts/session_start.py`, `scripts/session_state.py` | `tests/test_install.py` and the other install tests under `tests/` |
| `docs/architecture/GITHUB_ACCESS_BLUEPRINT.md` | `[]` | `docs/decisions/ADR-0038-github-access.md` |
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
| `hooks/on_commit.py` | `hooks/on_commit_msg.py`, `scripts/upstream_outbox.py`, `tests/test_code_craft_gates.py`, `tests/test_on_commit.py` | not searched |
| `hooks/telemetry.py` | `hooks/on_commit.py`, `hooks/on_commit_msg.py`, `hooks/on_init.py` | not searched |
| `scripts/graph_query.py` | `scripts/graph_mcp.py`, `tests/test_graph_query.py` | `scripts/install_broker.py`, `tests/test_install_broker.py` |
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

## Round 2 — audit of the round 1 fixes and of the rows added since (clause a)

Diff audited: `git diff HEAD --stat -- docs/sprints/062-core-pipeline` lists `IMPLEMENTATION_PLAN.md`, `SPRINT_LOG.md`, `agent_assignment.md` and `skill_assignment.md` (4 files, 36 insertions, 28 deletions), all uncommitted over HEAD `a9b3b212`; the content was read with `git diff HEAD -- docs/sprints/062-core-pipeline`. New rows: S-25 and G-24.

| Command of clause (e) | Exit |
| :--- | :--- |
| `python3 scripts/check_task_scope.py --current-sprint` | 0 |
| `python3 scripts/check_sprint_refs.py --current-sprint` | 0 |

`python3 skills/token-saver-auditor/scripts/audit_plan.py docs/sprints/062-core-pipeline/IMPLEMENTATION_PLAN.md` exits 0.

### Round 1 findings

| Id | State | Closing text |
| :--- | :--- | :--- |
| RV-62-01 | closed | D7: a write deploy key held as an environment secret is the bypass actor, with GitHub Actions rejected by name; A1, G-09, G-16 and G-23 follow it |
| RV-62-02 | closed | D11 grants `Workflows: write`; D12 names the installed broker as the exit if the merge is refused |
| RV-62-03 | closed | A4 is a human read of the App permission page, which has an instrument; the launch is recorded at deployment. See RV-62-13 |
| RV-62-04 | closed | G-07 amends `ADR-0038` D6 and D7 |
| RV-62-05 | closed | D11 grants `Dependabot alerts: read`; A5 measures the read; G-20 documents it |
| RV-62-06 | closed | `## Documentary impact` names `docs/guides/WORKFLOWS_STEP_MAP_GUIDE.md` |
| RV-62-07 | closed | Unit G-24. See RV-62-14 |
| RV-62-08 | closed | Unit S-25 |
| RV-62-09 | closed | S-22: "Una `-3rd` existente o `skill-creator` sin coincidencia" |
| RV-62-10 | closed | S-11: literal `skill` in the first column, 17 rows (10 unmarked, `skill-creator`, 6 `-3rd`; `ls skills` agrees) |
| RV-62-11 | closed | S-12: "crea, renombra o quita su fila de `NOTICE.md`"; S-13 to S-21 inherit it |

### External facts

They are claims read by the main session, not measured in this audit. The `DeployKey` schema entry supports that the ruleset can name the actor; that GitHub honours it on a tag push is first observed at deployment (abort criterion 2 covers the failure). The `Deployments` write requirement supports the D11 sentence as worded ("según la documentación"); A4 reads permissions and observes no refusal. The secrets-after-protection-rules fact supports D7.

### Findings

| Id | Severity | File:line | Proof | Finding | Smallest fix |
| :--- | :--- | :--- | :--- | :--- | :--- |
| RV-62-12 | S0 (suspected) | `IMPLEMENTATION_PLAN.md:64` (D8), `:67` (D11), G-09 | `grep -n "required_approving_review_count" workflows/repository_hardening_workflow.md` prints 0 approvals (lines 138, 153); `grep -n "merge_pull_request" config/github_mcp.json` prints line 25; `ADR-0035` sections 2.2 and 3 | The agent authors `release.yml` and `release_preflight.py` and, with D11, merges a change of them to `main` with no human review. That code runs with the signing key and the deploy key once the human approves the next run. The approval releases the secrets; it does not show that the code is unchanged. D8 states that the agent reads the key in no step, which holds only for direct reads (`rules/project_topology.md` section 5, safety procedure that runs agent-writable content). Not a regression: today the installed broker signs with no approval. `ADR-0035` rested on no workflow reading secrets, and G-09 ends that | Human decides. G-07 records the vector and amends `ADR-0035`; D8 narrows to direct reads; G-14 adds a human step before approval: read `git diff <previous tag>..<commit> -- .github/workflows/release.yml scripts/release_preflight.py` |
| RV-62-13 | S2 | `IMPLEMENTATION_PLAN.md:92` (A4) | `ADR-0035` section 3: the human sets the permission and also accepts the request on the installation | A4 reads the App permission page, which shows the requested permissions. A4 passes while the installation has not accepted them, and the merge or the alert read is then refused | A4: read the permissions of the installation (Settings, Applications, Installed GitHub Apps), not of the App |
| RV-62-14 | S2 | `docs/architecture/GITHUB_ACCESS_BLUEPRINT.md:84`, `:106` | `grep -n "bypass_actors" docs/architecture/GITHUB_ACCESS_BLUEPRINT.md` | Both lines state that the posture check exits 2 on a non-empty `bypass_actors`; G-23 changes that, and the G-24 row covers only the nucleus path | Add to G-24: the posture check rows per G-23 |
| RV-62-15 | S3 | `IMPLEMENTATION_PLAN.md:92` (A1), G-16 | `grep -n "deploy key" docs/sprints/062-core-pipeline/IMPLEMENTATION_PLAN.md` | The `DeployKey` actor admits every deploy key of the repository; "no other write deploy key" is checked once in P-02 and G-16 adds no step that repeats it | G-16: the human step lists deploy keys and expects one with write access |

**Round result**: opened RV-62-12 S0, RV-62-13 S2, RV-62-14 S2, RV-62-15 S3; highest S0; next round 3

## Round 3 — audit of the round 2 fixes (clause a)

Diff audited: `git diff HEAD --stat -- docs/sprints/062-core-pipeline` lists `IMPLEMENTATION_PLAN.md`, `SPRINT_LOG.md`, `agent_assignment.md`, `skill_assignment.md` and `task_scope.md` (5 files, 108 insertions, 52 deletions, measured before this record). The plan content was read with `git diff HEAD -- docs/sprints/062-core-pipeline/IMPLEMENTATION_PLAN.md`, which shows the round 1 and round 2 fixes together because neither is committed. Audited: the round 2 text of D8, D9, D11, D12, P-02 (A4, A6), G-07, G-09, G-14, G-16, G-17, G-20, G-24 and abort criterion 1. No unit entered the plan after round 2 (60 units).

Human decision on RV-62-12, 2026-12-22, relayed by the main session: option A. The publisher's MCP App gets no `Workflows` permission, the human merges in the web each pull request that changes `.github/workflows/`, and the job that holds the keys runs no file of the repository. Fallback if A6 fails: the human reads the diff before each release.

| Command of clause (e) | Exit |
| :--- | :--- |
| `python3 scripts/check_task_scope.py --current-sprint` | 0 |
| `python3 scripts/check_sprint_refs.py --current-sprint` | 0 |

### Earlier findings

| Id | State | Closing text |
| :--- | :--- | :--- |
| RV-62-02 | closed under option A | D11 withholds `Workflows`; D11 and G-14 give the merge of a workflow change, the 062 pull request included, to the human in the web; the branch push still works because the broker App holds `Workflows` (`ADR-0035`) |
| RV-62-12 | closed for the vector it named | D9 and G-09 move the repository script to a job with no secrets; D11 withholds `Workflows`; A6 measures the refusal (not yet measured); D12 declares that the installed broker can merge a workflow change until the human reinstalls it. A different route to the same keys is RV-62-16 |
| RV-62-13 | closed | A4 reads the installation page, which lists accepted permissions |
| RV-62-14 | closed | The G-24 row covers the two `bypass_actors` rows; `grep -n "bypass_actors\|until Sprint 062" docs/architecture/GITHUB_ACCESS_BLUEPRINT.md` shows them at lines 84 and 106 |
| RV-62-15 | closed | G-16 lists the deploy keys again |

### Findings

| Id | Severity | File:line | Proof | Finding | Smallest fix |
| :--- | :--- | :--- | :--- | :--- | :--- |
| RV-62-16 | S0 (suspected) | `IMPLEMENTATION_PLAN.md:65` (D9), `:136` (G-09) | `grep -n -e "inputs\." -e "github\.sha" -e "python3 -I" docs/sprints/062-core-pipeline/IMPLEMENTATION_PLAN.md` prints nothing (exit 1) | No plan text forbids data from becoming code in the signing job. Entry points: the `version` input the agent sends with `actions_run_trigger`, and the outputs of the preflight job, produced by `release_preflight.py`, which the agent can change through a merge with no human review (G-08 puts the Release body extraction there). A `run:` step of the signing job that expands either one with a `${{ }}` expression executes agent-chosen text beside both keys, after the human merged and approved. An inline interpreter started in the checkout also imports a planted module without calling any repository file by name. Each case satisfies every G-09 test listed. The `version` input was already in D7 at rounds 1 and 2 and was not raised; the preflight-output route is new in the round 2 fix | D9 and G-09: the signing job takes inputs, job outputs and file content only through `env:` as quoted data, never a `${{ }}` expression inside `run:`; it checks the `X.Y.Z` form itself, tags `github.sha`, and starts no interpreter from the checkout directory without `-I`; `tests/test_release_workflow.py` asserts the absence of `${{` in every `run:` block of that job |
| RV-62-17 | S2 | `skill_assignment.md:57` | `grep -rn "A5" docs/sprints/062-core-pipeline/skill_assignment.md` prints "A1 to A5"; plan line 92 defines A1 to A6 | The round 2 fix added A6 and the grep of `RA-14` did not reach this file | Write "A1 to A6" |
| RV-62-18 | S3 | `IMPLEMENTATION_PLAN.md:141` (G-14) | `grep -n "merge commit" workflows/deployment_workflow.md` shows the method stated for the tool call in row `pr_flow` | The human web merge added in round 2 names no merge method, and `RA-08` prohibits squash | G-14: the human chooses a merge commit. The G-14 operation above already says it |

Third consecutive round that opens an `S0`-`S2` (rounds 1, 2 and 3): clause (c) stops the loop. No round 4 runs before the human and `principal_agent` re-plan and a `re-plan` decision line exists.

**Round result**: opened RV-62-16 S0, RV-62-17 S2, RV-62-18 S3; highest S0; next re-plan with human

**Human decision**: 2026-12-22; re-plan

## Round 4 — audit of the re-plan diff (clause a)

First round of the loop that starts after the `re-plan` decision line.

Diff audited: `git diff HEAD --stat -- docs/sprints/062-core-pipeline` lists `IMPLEMENTATION_PLAN.md`, `skill_assignment.md` and `task_scope.md` (3 files, 8 insertions, 6 deletions, measured before this record), all uncommitted over HEAD `34007de8`. The content was read with `git diff HEAD -- docs/sprints/062-core-pipeline`: D7, D9, G-08, G-09 and G-14 of the plan, the P-02 row of `skill_assignment.md`, and the round 3 decision line of this file. No unit entered the plan (60 units).

| Command of clause (e) | Exit |
| :--- | :--- |
| `python3 scripts/check_task_scope.py --current-sprint` | 0 |
| `python3 scripts/check_sprint_refs.py --current-sprint` | 0 |

`python3 skills/token-saver-auditor/scripts/audit_plan.py docs/sprints/062-core-pipeline/IMPLEMENTATION_PLAN.md` exits 0.

### Earlier findings

| Id | State | Closing text |
| :--- | :--- | :--- |
| RV-62-16 | closed in the plan text; the code does not exist yet | D7 and D9 (1) remove inputs and job outputs, so neither route the finding named remains. D9 (3) bars `${{ }}` inside `run:` and interpreters that load checkout files, demands the full `X.Y.Z` form and signs `github.sha`. `actions/checkout` is the only action of the signing job, so it restores no cache or artifact written by the preflight job. No other route from agent-controlled content to code beside the keys was found; `CHANGELOG.md` content still reaches the job as data, and D11 (human merge of `.github/workflows/`, A6 not yet measured) and D12 (installed broker until reinstall) remain the declared limits |
| RV-62-17 | closed | `skill_assignment.md` line 57 reads "A1 to A6" (`git diff HEAD`) |
| RV-62-18 | closed | The G-14 plan row reads "con merge commit (D11, `RA-08`)" |

### Findings

| Id | Severity | File:line | Proof | Finding | Smallest fix |
| :--- | :--- | :--- | :--- | :--- | :--- |
| RV-62-19 | S2 | `IMPLEMENTATION_PLAN.md:65` (D9 (3)), `:136` (G-09) | `grep -n -o "no ejecuta Actions" docs/sprints/062-core-pipeline/IMPLEMENTATION_PLAN.md` prints line 136; the only test G-09 names for `release.yml` is the equality with a reviewed copy | D9 (3) moves the version extraction and the `X.Y.Z` check into shell steps of `release.yml`, and no test runs them: the equality test passes for a wrong extraction or for a line-based check that accepts a multi-line value. The first execution is at deployment, after the merge. Edge case without a test | G-09: `tests/test_release_workflow.py` also reads the version step out of `release.yml` and runs it with `bash` against temporary `CHANGELOG.md` files (a sealed version, a non-conforming first heading, no version): the first gives that version, the other two exit non-zero or take no non-conforming value |
| RV-62-20 | S3 | `IMPLEMENTATION_PLAN.md:136` (G-09), `:65` (D9 (4)) | `grep -n -o "copia revisada" docs/sprints/062-core-pipeline/IMPLEMENTATION_PLAN.md` prints lines 65 and 136 | The reviewed copy has no named location: the test file or a separate fixture, which the unit row would not list | G-09: state that the copy is held in `tests/test_release_workflow.py` |

**Round result**: opened RV-62-19 S2, RV-62-20 S3; highest S2; next round 5

## Round 5 — audit of the round 4 fixes (clause a)

Diff audited: `git diff HEAD --stat -- docs/sprints/062-core-pipeline` lists `IMPLEMENTATION_PLAN.md` only (1 file, 2 insertions, 2 deletions, measured before this record), uncommitted over HEAD `474cb303`. The content was read with `git diff HEAD -- docs/sprints/062-core-pipeline/IMPLEMENTATION_PLAN.md`: the G-09 row and the G-14 row. No unit entered the plan (60 units).

| Command of clause (e) | Exit |
| :--- | :--- |
| `python3 scripts/check_task_scope.py --current-sprint` | 0 |
| `python3 scripts/check_sprint_refs.py --current-sprint` | 0 |

### Earlier findings

| Id | State | Closing text |
| :--- | :--- | :--- |
| RV-62-19 | closed in the plan text; the code does not exist yet | G-09 runs the version step, read from the YAML, with `bash` against temporary `CHANGELOG.md` files. The expected results that the round 4 fix named are not in the row: RV-62-22. PyYAML `6.0.4` is in `requirements-quality.txt`, which `ci.yml` line 37 installs, and `venv_skillopt` imports it |
| RV-62-20 | closed | G-09 states that the reviewed copy is held in `tests/test_release_workflow.py` |

### Findings

| Id | Severity | File:line | Proof | Finding | Smallest fix |
| :--- | :--- | :--- | :--- | :--- | :--- |
| RV-62-21 | S2 | `IMPLEMENTATION_PLAN.md:136` (G-09), `:141` (G-14), `:65` (D9 (3)) | `git log -p -3 -G"G-08 . .scripts/release_preflight" -U0 -- docs/sprints/062-core-pipeline/IMPLEMENTATION_PLAN.md` shows that commit `474cb303` removed "extracción del cuerpo desde `CHANGELOG.md`" from G-08 and added it to no row; `grep -n "github_release" workflows/deployment_workflow.md` shows that the row G-14 replaces defines the body as the full `## [X.Y.Z]` section | No row states what the Release body is in the new path, and its extraction moved from a tested script to a `release.yml` step that no test runs ("El resto de los pasos no se ejecuta antes del despliegue"). A wrong or empty body is published with no failure. The human web creation that this diff adds to G-14 names no body either. Missed by round 4, which reviewed the removal | G-09: the Release body is the text of the `## [X.Y.Z]` section of the version; the `bash` test also runs the body step and compares its output with that section. G-14: the web creation uses that section as body |
| RV-62-22 | S3 | `IMPLEMENTATION_PLAN.md:136` (G-09) | `grep -n -o "ninguna versión\. El resto" docs/sprints/062-core-pipeline/IMPLEMENTATION_PLAN.md` prints line 136: the list of four inputs ends with no expected result | The row does not state what the test asserts for each input; D9 (3) implies it | G-09: the sealed version is returned; the other three exit non-zero or give no value that is not `X.Y.Z` |

Second consecutive round with an `S0`-`S2` since the `re-plan` decision line (rounds 4 and 5). Under clause (c), an `S0`-`S2` opened in round 6 stops the loop.

**Round result**: opened RV-62-21 S2, RV-62-22 S3; highest S2; next round 6

## Round 6 — audit of the round 5 fixes (clause a)

Diff audited: `git diff HEAD --stat -- docs/sprints/062-core-pipeline` lists `IMPLEMENTATION_PLAN.md` only (1 file, 2 insertions, 2 deletions, measured before this record), uncommitted over HEAD `9910f9f0`. The content was read with `git diff HEAD -- docs/sprints/062-core-pipeline/IMPLEMENTATION_PLAN.md`: the G-09 row and the G-14 row. No unit entered the plan (60 units).

| Command of clause (e) | Exit |
| :--- | :--- |
| `python3 scripts/check_task_scope.py --current-sprint` | 0 |
| `python3 scripts/check_sprint_refs.py --current-sprint` | 0 |

### Claim of the G-09 row against the current deployment rows

The rows were read with `grep -n "release_tagging\|github_release" workflows/deployment_workflow.md` (lines 26 and 27).

| Condition of the current rows | Where the re-planned path holds it |
| :--- | :--- |
| Tag `vX.Y.Z` matching the sealed ledger section; commit on `main` | D9 (2) and (3) |
| Annotated signed tag, push without force | G-09 |
| Release in a separate step, only for a tag already pushed | G-09 |
| Name `vX.Y.Z`, not a prerelease, body the full `## [X.Y.Z]` section read from the file | G-09 |
| Missing section: no Release | G-08 preflight fails; the body step exits non-zero on a missing or empty section |

The claim holds for the tag and the Release. The other sentences of the two rows (`not run: host`, stop with no substitute command on a refused push, record of the Release `id` and `url`) are procedure text of the step that G-14 writes, not of the workflow file.

### Earlier findings

| Id | State | Closing text |
| :--- | :--- | :--- |
| RV-62-21 | closed in the plan text; the code does not exist yet | G-09 defines the body as the full text of the `## [X.Y.Z]` section and runs the body step with `bash` against temporary `CHANGELOG.md` files, without the next section; G-14 gives the human web creation the same body |
| RV-62-22 | closed | G-09 states the expected result of each input: the sealed version returns that version and its section; the other inputs exit non-zero |

### Findings

None. No finding of rounds 1 to 5 remains open.

This round opens no `S0`-`S2`: clause (b) closes the loop. There is no `S3` for the human to decide.

**Round result**: opened none; highest none; next human approval

**Human decision**: 2026-12-22; approval

**Human decision**: 2026-12-22; re-plan

Scope of that decision (chat, 2026-12-22): the nucleus keeps the broker for push, pull request, status and merge; no new GitHub App and no MCP registration in the nucleus; `merge_pr` refuses a pull request that changes `.github/workflows/`; the human launches and approves each release. Units G-10, G-13, G-20 and G-22 leave the plan.

## Round 7 — audit of the broker re-plan (clause a)

First round of the loop that starts after the second `re-plan` decision line.

Diff audited: `git diff HEAD --stat -- docs/sprints/062-core-pipeline` lists `IMPLEMENTATION_PLAN.md`, `agent_assignment.md`, `skill_assignment.md` and `task_scope.md` (4 files, 63 insertions, 78 deletions, measured before this record), all uncommitted over HEAD `4dfdd032`. The content was read with `git diff HEAD -- docs/sprints/062-core-pipeline`. Units G-10, G-13, G-20 and G-22 left the plan (56 units). The unit counts, the cost total, the segment sums and the counts in the three `Candidates` rows that changed were measured again and hold.

| Command of clause (e) | Exit |
| :--- | :--- |
| `python3 scripts/check_task_scope.py --current-sprint` | 0 |
| `python3 scripts/check_sprint_refs.py --current-sprint` | 0 |

### Earlier findings

| Id | State | Closing text |
| :--- | :--- | :--- |
| RV-62-01 to RV-62-22 | no change to their closure, except as stated here | The App permissions of RV-62-02, RV-62-05 and RV-62-13 and the measurement A6 left the plan. The vector of RV-62-12 (the agent carries a workflow change to `main`) is now held by broker code in place of a withheld permission: see RV-62-23, RV-62-24 and RV-62-26 |

### Findings

| Id | Severity | File:line | Proof | Finding | Smallest fix |
| :--- | :--- | :--- | :--- | :--- | :--- |
| RV-62-23 | S0 (suspected) | `IMPLEMENTATION_PLAN.md:67` (D11), `:64` (D8), G-11; `scripts/github_broker.py:335`, `:423` | `cat .git/hooks/pre-push` ends in `exec python3 hooks/on_push.py "$@"`; `test -w hooks/on_push.py` exits 0 inside the sandbox and `test -w .git/hooks/pre-push` exits 1; `denyWrite` of `.claude/settings.json` lists `./.env`, `./agents` and `./venv_skillopt` only; `git_env` puts the installation token in the environment of the `git push` child. Not executed: a reproduction needs a write and a broker push | The broker runs `git push` outside the sandbox in the checkout, and git runs the `pre-push` hook, which runs a working-tree file the agent can edit without a commit. A call to `push_branch` then executes agent-written code as the user, with the token in its environment and with `~/.config/agents-broker/keys/` readable: the App private key and, until it is deleted, the signing key. With the token or the App key the code merges a workflow change through the REST API without `merge_pr`, and that workflow reads both environment secrets after the next approval. D11 and the word "directamente" of D8 do not hold, and no plan text declares this route. It predates the re-plan and rounds 1 to 6 did not raise it | G-11: every `git` child of the broker runs with `-c core.hooksPath=/dev/null`, with a test that installs a marker `pre-push` hook in a temporary repository and asserts it does not run. D11 and D8 state that the barrier exists only after the human reinstalls the broker, and G-07 records the route. The human decides whether it ships before 062 as an `RA-03` hotfix. Remediation re-runs the `RA-19` enumeration |
| RV-62-24 | S2 | `IMPLEMENTATION_PLAN.md:67` (D11) against `:68` (D12) | D11 reads "incluido el de 062" followed by "Lo aplica `merge_pr` del broker"; D12 reads that the installed `merge_pr` can merge workflow changes until the reinstall; `scripts/install_broker.py` accepts `--commit` only for an ancestor of `main` and `--tag` only for a signed tag | For the 062 pull request nothing enforces D11: the refusal is not installed until after `v4.45.0`. The human merge rests on the text of G-14 alone | D11: state that the 062 merge is a procedural step only, and that the code barrier starts at the reinstall of D12 |
| RV-62-25 | S2 | `workflows/deployment_workflow.md:19` (`broker_precondition`), `IMPLEMENTATION_PLAN.md:139` (G-14) | `grep -n "all six tool names" workflows/deployment_workflow.md` prints line 19, which requires `push_tag` and `create_release` | After the reinstall of D12 the broker lacks two of the six names, so the row blocks every broker step of the next deployment. The G-14 row says "como hoy" and names `release_tagging` and `github_release` only. During 062 and in the D12 exit the two names are still needed | G-14: `broker_precondition` requires `push_branch`, `open_pr`, `pr_status` and `merge_pr`, and requires `push_tag` and `create_release` only on the D12 exit; the closing note of the file says which tools sign and publish |
| RV-62-26 | S2 | `rules/project_topology.md:44`, `IMPLEMENTATION_PLAN.md:144` (G-19), `:63` (D7) | Line 44 lets the agent run `gh` in an unsandboxed session for calls outside the `ADR-0025` D4 set and lists `gh pr merge` and `gh release create`; `git diff HEAD` shows that the D11 sentence on who can approve the environment was removed | Once `create_release` leaves the set, no text forbids the agent from using `gh` with the human's credential to merge a workflow pull request, launch `release.yml` or approve its environment, any of which passes around `merge_pr`. D7 and D11 rest on who performs the step and no row states it as a prohibition. Which tools the `github` MCP server visible to the session can reach was not measured | G-19 and G-14: PROHIBITED for the agent, in any session and through any tool: merging a pull request that changes `.github/workflows/`, launching `release.yml` and approving a pending deployment. D11 limit: name the other credentials as not enumerated |
| RV-62-27 | S2 | `IMPLEMENTATION_PLAN.md:63` (D7), `:64` (D8), `:141` (G-16) | `grep -n "deploy key" docs/sprints/062-core-pipeline/IMPLEMENTATION_PLAN.md`: no line says where the private half is generated or that the local copy is deleted; D8 deletes the signing key copy only | A deploy key generated in the checkout, in `$TMPDIR` or in an unlisted home path stays readable by the agent and is the only bypass actor of tag creation | G-16: generate it in a new `700` directory outside every path the sandbox reads or writes (or under `~/.config/agents-broker/`), upload it, delete both halves' local files, with a `test ! -e` done-criterion |
| RV-62-28 | S2 | `SPRINT_LOG.md:62`, `:67`, `:163`, `:165`; `IMPLEMENTATION_PLAN.md:269` | `grep -n "G-10\|G-22\|A1, A2 and A4\|row A3" docs/sprints/062-core-pipeline/SPRINT_LOG.md`; `scripts/check_plan_closure.py:236` demands a row with a command and an exit for every numbered criterion | The patch did not reach the sprint log (`RA-14`): it still orders G-10 and G-22, measures criterion 1 with A4 and criterion 3 with A3, and records no second re-plan. Item 3 stays numbered as "Retirado", so the close check still demands a measurement for it | `orchestrator` updates the log rows; at close record the criterion 3 row with `grep -c "Retirado" <plan>` and its exit, or renumber the criteria so that no retired item is numbered |
| RV-62-29 | S3 | `IMPLEMENTATION_PLAN.md:134` (G-07), `:69` (D13), `:238` | `sed -n 45p docs/decisions/ADR-0038-github-access.md` (D14: the official MCP is registered in the nucleus, `get_job_logs`) | Residue of the earlier design: G-07 amends `ADR-0031` although `dependabot_alert` stays; D13 rejects a broker operation as "contradice D10", whose text no longer says one operation; `ADR-0038` D14 is not amended although the decision registers no MCP in the nucleus and `pr_flow` calls `get_job_logs`; "G-07 before G-08 to G-11" spans a removed unit; `## Documentary impact` still lists "permisos"; G-17 does not name the tag-signing key section 3.3 of the setup guide | G-07: drop `ADR-0031` and state how `ADR-0038` D14 stands; D13: give the `Administration` reason alone; G-17: section 3.3 applies only until `v4.45.0` |
| RV-62-30 | S3 | `IMPLEMENTATION_PLAN.md:161` (C-09) | `sed -n 1907p docs/roadmaps/core/pipeline/021-030-program-queue.md` (row 1: G5 and retirement of the broker) | The broker is kept, so the second half of row 1 and the declared cost of D10 have no destination; C-09 does not name them | C-09: record the retirement of the broker as decided against on 2026-12-22, or give it an appendix row |
| RV-62-31 | S3 | `IMPLEMENTATION_PLAN.md:83`, `:138`, `:139`, `:143`, `:144` | `python3 scripts/verify_references.py` and `check_absolute_paths.py` exit on references and paths, not on the content these rows change | The done-criteria of G-12, G-14, G-18 and G-19 cannot fail for an unchanged or wrong file; G-17 has the same shape | One `rg` per row that fails at base, for example `rg -n "until Sprint 062" rules/project_topology.md agents/devops_agent.md` exit 1, and a `merge_pr` refusal term expected in G-12, G-14 and G-19 |
| RV-62-32 | S3 | `IMPLEMENTATION_PLAN.md:92` (A2), `:141` (G-16) | `grep -c "autoaprob" docs/sprints/062-core-pipeline/IMPLEMENTATION_PLAN.md` prints 0 | The human launches and approves with one account. The removed D11 sentence said the option that prevents self-review stays off; no row says it now, and with it on the release cannot be approved | A2 and G-16: "Prevent self-review" off |
| RV-62-33 | S3 | `IMPLEMENTATION_PLAN.md:67` (D11), `:137` (G-11) | Not measured: whether the file list and `changed_files` of a pull request can lag behind its head `sha` after a push | Both values come from the same GitHub computation, so their equality does not show that they belong to the checked head | Optional hardening in G-11: also refuse unless the `.github/workflows` tree at the head `sha` equals the one at the tip of `main`, both read by `sha` |
| RV-62-34 | S3 | `IMPLEMENTATION_PLAN.md:282`, `task_scope.md:3` | `git log --oneline -1` prints `4dfdd032` | The `Approval` table cites plan commit `7a9d0c67`, which lacks this re-plan, and the `Source:` line names HEAD `34007de8` | At the approval of this re-plan, record its commit in the table and in the `Source:` line |

Under clause (c) this is the first round with an `S0`-`S2` since the last `**Human decision**:` line. The `S0` blocks merge and deploy until it is measured.

**Round result**: opened RV-62-23 S0, RV-62-24 S2, RV-62-25 S2, RV-62-26 S2, RV-62-27 S2, RV-62-28 S2, RV-62-29 S3, RV-62-30 S3, RV-62-31 S3, RV-62-32 S3, RV-62-33 S3, RV-62-34 S3; highest S0; next round 8

## Round 8 — audit of the round 7 fixes, S-01 and the records (clause a)

Diff audited: commits `e7ab7a86`, `0dbaa360` and `dade6a9a`, read by a fresh `rule_validator`; hotfix `H-011` read from its branch, before its merge.

| Command of clause (e) | Exit |
| :--- | :--- |
| `python3 scripts/check_task_scope.py --current-sprint` | 0 |
| `python3 scripts/check_sprint_refs.py --current-sprint` | 0 |

### Earlier findings

| Id | State | Closing text |
| :--- | :--- | :--- |
| RV-62-23 | open until pull request 106 is merged and the human reinstalls the broker | `H-011` runs `git` in a private repository |
| RV-62-24 to RV-62-28, RV-62-30, RV-62-32 to RV-62-34 | closed | Text of the plan and of this file |
| RV-62-29 | closed in this round | G-07 names `ADR-0038` D14 |
| RV-62-31 | closed in this round | G-14, G-17 and G-18 have a done-criterion that reads the changed content |

### Findings

| Id | Severity | File:line | Proof | Finding | Fix applied |
| :--- | :--- | :--- | :--- | :--- | :--- |
| RV-62-35 | S2 | `IMPLEMENTATION_PLAN.md` D11, G-11 | `git show hotfix/H-011:docs/hotfixes/H-011-broker.md`, section 3 | G-11 ordered `core.hooksPath=/dev/null`, which the hotfix review rejected | D11 and G-11 require `H-011` and name the tests that stay |
| RV-62-36 | S2 | Ordering table of this file | `git merge-base main hotfix/H-011` prints `a3afca1b` | No row brought `H-011` into the sprint branch before the G units | Ordering row added |
| RV-62-37 | S2 | `IMPLEMENTATION_PLAN.md` G-17, `ADR-0025` D2 | `ADR-0025` D2 and the blueprint say user scope | The local-scope registration contradicted two documents that no unit changed | G-07, G-12 and G-17 |
| RV-62-38 | S2 | `agent_assignment.md` K-1 | `grep -c -i confirm agent_assignment.md` printed 0 | The dispatch of the deletions did not wait for the confirmation of `ADR-0039` section 2.2 | K-1 and the ordering row |
| RV-62-39 | S3 | `IMPLEMENTATION_PLAN.md` G-14 | The hotfix signs the tag outside the local repository | The tag check lacked `git fetch --tags origin` | G-14 |
| RV-62-40 | S3 | `IMPLEMENTATION_PLAN.md` S-22 | `ADR-0039` section 3 | Nobody confirmed the list of own directories | S-22 |

**Round result**: opened RV-62-35 S2, RV-62-36 S2, RV-62-37 S2, RV-62-38 S2, RV-62-39 S3, RV-62-40 S3; highest S2; next round 9

## Round 9 — audit of the round 8 fixes and the merge of H-011 (clause a)

Diff audited by a fresh `rule_validator`: `git show 91a82c68`, `git show --cc f9ca559e`, `git show fd22a6f9`. Commit `36db3d27` (S-02) landed during the audit and was not read.

| Command of clause (e) | Exit |
| :--- | :--- |
| `python3 scripts/check_task_scope.py --current-sprint` | 0 |
| `python3 scripts/check_sprint_refs.py --current-sprint` | 0 |

### Earlier findings

| Id | State | Closing text |
| :--- | :--- | :--- |
| RV-62-23 | open until Claude Code restarts | Pull request 106 is merged and the human reinstalled the broker; the running process is still the old one |
| RV-62-29, RV-62-31, RV-62-35, RV-62-38 to RV-62-40 | closed | Text of the plan and of this file |
| RV-62-36 | closed | Remaining defects: RV-62-41 and RV-62-44 |
| RV-62-37 | closed | Remaining defects: RV-62-42 and RV-62-43 |

### Findings

No fix is applied: clause (c) stops the loop until the human decides.

| Id | Severity | File:line | Proof | Finding | Fix proposed |
| :--- | :--- | :--- | :--- | :--- | :--- |
| RV-62-41 | S1 | Ordering row of `H-011` in this file; `SPRINT_LOG.md` line of `H-011` | `GITHUB_BROKER_SETUP_GUIDE.md` section 3.5: a running session keeps the broker process it started | Both rows accept the reinstall alone, so S-11 or a push could use the old process | Both rows also require Claude Code restarted after the reinstall |
| RV-62-42 | S2 | `IMPLEMENTATION_PLAN.md` G-17 | `grep -n "mcp remove" docs/sprints/062-core-pipeline/*.md` printed nothing | G-17 adds the local registration and does not remove the user-scope one, so host sessions still list the broker | G-17: the guide runs `claude mcp remove agents-broker -s user` before the local registration, in the D12 reinstall step |
| RV-62-43 | S3 | `IMPLEMENTATION_PLAN.md` G-12 | `GITHUB_BROKER_BLUEPRINT.md:85` says "from the user-scope registration" | The list of places in G-12 omits Flow 1 step 1 | Delete the list |
| RV-62-44 | S3 | Ordering row of `H-011` in this file | `git branch -a --list '*H-011*'` shows only the local branch | The criterion names a branch that pruning deletes | Name `996723df` |
| RV-62-45 | S3 | `IMPLEMENTATION_PLAN.md:223` | `grep -n -e "def push_tag" -e "def create_release" scripts/github_broker.py` prints 632 and 671 | The cell cites lines 485 and 521 | Delete the line numbers |
| RV-62-46 | S3 | Row G-18 of this file | The plan row of G-18 has `rg -c "release.yml"` | This row keeps only a criterion that an unchanged file passes | Delete the criterion from this row |

**Round result**: opened RV-62-41 S1, RV-62-42 S2, RV-62-43 S3, RV-62-44 S3, RV-62-45 S3, RV-62-46 S3; highest S1; next re-plan with human

**Human decision**: 2026-12-22; re-plan

The human approved the six proposed fixes and the new unit S-26 (`KI-062-03`). They are applied in the commit that adds this line.

## Round 10 — audit of the re-plan fixes, S-02 and S-26 (clause a)

Diff audited by a fresh `rule_validator`: `git diff fd22a6f9 75281a79`.

| Command of clause (e) | Exit |
| :--- | :--- |
| `python3 scripts/check_task_scope.py --current-sprint` | 0 |
| `python3 scripts/check_sprint_refs.py --current-sprint` | 0 |

RV-62-41 to RV-62-46 are closed. S-02 and S-26 have no finding; the counts, the cost total and the segment sums were measured again and hold.

| Id | Severity | File:line | Proof | Finding | Fix applied |
| :--- | :--- | :--- | :--- | :--- | :--- |
| RV-62-47 | S2 | `IMPLEMENTATION_PLAN.md` G-17 | `grep -c "claude mcp remove agents-broker -s user" docs/guides/GITHUB_BROKER_SETUP_GUIDE.md` prints 1, the troubleshooting row of line 191 | The criterion "2 or more" passed only if that row kept the retired user scope | G-17: one `-s user` line, one or more `-s local` lines, and the troubleshooting rows change to local scope |

**Round result**: opened RV-62-47 S2; highest S2; next round 11

## Round 11 — audit of the round 10 fix (clause a)

Diff audited by a fresh `rule_validator`: `git diff 75281a79 7f9980c2 -- docs/sprints/062-core-pipeline`.

| Command of clause (e) | Exit |
| :--- | :--- |
| `python3 scripts/check_task_scope.py --current-sprint` | 0 |
| `python3 scripts/check_sprint_refs.py --current-sprint` | 0 |

RV-62-47 is closed.

| Id | Severity | File:line | Proof | Finding | Fix proposed |
| :--- | :--- | :--- | :--- | :--- | :--- |
| RV-62-48 | S3 | `IMPLEMENTATION_PLAN.md` G-17 | `rg -n -e "--scope user agents-broker" -e "with .--scope user" docs/guides/GITHUB_BROKER_SETUP_GUIDE.md` prints lines 129 and 193 | No count of the G-17 criterion reads those two lines, so the unit could be marked done while they keep user scope | G-17: the same command prints nothing and exits 1 |

This round opens no `S0`-`S2`: clause (b) closes the loop. The human decides RV-62-48.

**Round result**: opened RV-62-48 S3; highest S3; next human approval

**Human decision**: 2026-12-22; approval

The human chose to apply RV-62-48 without another round (clause (b)). The commit that adds this line changes G-17.

## Closure of RV-62-23 (2026-12-22, session 145)

RV-62-23 is closed. Pull request 106 is merged (`git merge-base --is-ancestor 996723df HEAD` exits 0), the human reinstalled the broker at `996723df`, and the human confirmed in session 145 that Claude Code was restarted after the reinstall. The restart is the human's statement: the sandbox hides other processes, so no command of the agent measured it. S-11 and the broker calls are no longer held by this finding.

## Re-plan of 2026-12-22, session 145

Unit S-27 (`KI-062-05`) enters the plan and C-07 gains the text of row 4.2 (`KI-062-04`). The human approved both in chat before any edit.

**Human decision**: 2026-12-22; re-plan

## Round 12 — audit of the re-plan of session 145 (clause a)

Diff audited by a fresh `rule_validator`: `git show 55e7d719 -- docs/sprints/062-core-pipeline`.

| Command of clause (e) | Exit |
| :--- | :--- |
| `python3 scripts/check_task_scope.py --current-sprint` | 0 |
| `python3 scripts/check_sprint_refs.py --current-sprint` | 0 |

The counts, the cost total, the segment sums and the dispatch count were measured again and hold.

| Id | Severity | File:line | Proof | Finding | Fix applied |
| :--- | :--- | :--- | :--- | :--- | :--- |
| RV-62-49 | S2 | `IMPLEMENTATION_PLAN.md` S-27; `hooks/on_commit.py:44` | In a throwaway repository, after `git mv skills/x/SKILL.md docs/moved.md`, `git diff --cached --name-only` prints only `docs/moved.md` and `audit_three_file_standard()` returns `True` with `skills/x/notes.md` in the index | Rename detection hides the old path, so the refusal S-27 claimed does not happen. The gap predates S-27 | S-27: this audit lists the staged paths with `--no-renames`; test in a real git repository |
| RV-62-50 | S2 | `IMPLEMENTATION_PLAN.md` C-07; `workflows/pipeline_workflow.md:21` | A `062-x` sprint directory whose `skill_assignment.md` says "No skill was forged." with no trail exits 0 | Row 4.2 says that case is refused; the C-07 criterion passed with the false statement kept | C-07: the row names a claimed creation, and the criterion reads "No skill was forged" |
| RV-62-51 | S2 | Segment table of this file, row S-09 | The S-09 row precedes the S-08 row; 52236 covers 8 units without S-08 | The cell listed S-08 in the wrong segment | S-08 deleted from the cell |
| RV-62-52 | S3 | `IMPLEMENTATION_PLAN.md` S-27 | `rg -n "P4" hooks/on_commit.py` prints lines 999 and 1000 | The docstring change had no done-criterion | S-27: that command exits 1 |

**Round result**: opened RV-62-49 S2, RV-62-50 S2, RV-62-51 S2, RV-62-52 S3; highest S2; next round 13

## Round 13 — audit of the round 12 fixes (clause a)

Diff audited by a fresh `rule_validator`: `git show 3b0b3f3a -- docs/sprints/062-core-pipeline`.

| Command of clause (e) | Exit |
| :--- | :--- |
| `python3 scripts/check_task_scope.py --current-sprint` | 0 |
| `python3 scripts/check_sprint_refs.py --current-sprint` | 0 |

RV-62-49 to RV-62-52 are closed. No finding is open.

**Round result**: opened none; highest none; next human approval

The human's approval of 2026-12-22 (chat, session 145) covered adding S-27 and the C-07 text, auditing them, and then executing S-27 and S-08. It was given before rounds 12 and 13. The `--no-renames` clause of S-27 entered in round 12.

## Re-plan of 2026-12-22, session 146

The human confirmed the S-11 table (`SKILL_PROVENANCE.md`) in chat. The message that asked for the confirmation said that a unit would be added to delete `skills/skills-samples-3rd` and that `skill-creator` would be recorded as a modified copy. Unit S-28 enters the plan and S-22 gains the modified-copy mark.

**Human decision**: 2026-12-22; re-plan

## Round 14 — audit of the re-plan of session 146 (clause a)

Diff audited by a fresh `rule_validator`: `git show afe9e4e3 -- docs/sprints/062-core-pipeline`.

| Command of clause (e) | Exit |
| :--- | :--- |
| `python3 scripts/check_task_scope.py --current-sprint` | 0 |
| `python3 scripts/check_sprint_refs.py --current-sprint` | 0 |

The counts, the cost total, the segment sums, the dispatch count and the consumers of `skills/skills-samples-3rd` were measured again and hold.

| Id | Severity | File:line | Proof | Finding | Fix applied |
| :--- | :--- | :--- | :--- | :--- | :--- |
| RV-62-53 | S2 | Row S-22 of this file | `grep -n -o -E "an unmatched .{0,60}"` on this file prints the row without the condition; `IMPLEMENTATION_PLAN.md` S-22 ends the sentence with "antes de borrarse" | The row records a kept unmatched skill with a modified-copy mark and also returns every unmatched one to Phase 1: it contradicts itself | S-22: "returns to Phase 1 before any deletion" |

**Round result**: opened RV-62-53 S2; highest S2; next round 15

## Round 15 — audit of the round 14 fix (clause a)

Diff audited by a fresh `rule_validator`: `git show 26340527 -- docs/sprints/062-core-pipeline`.

| Command of clause (e) | Exit |
| :--- | :--- |
| `python3 scripts/check_task_scope.py --current-sprint` | 0 |
| `python3 scripts/check_sprint_refs.py --current-sprint` | 0 |

RV-62-53 is closed. No finding is open.

**Round result**: opened none; highest none; next human approval

The human confirmed the S-11 table on 2026-12-22 (chat, session 146) after a message that named the next steps: S-10, S-12 to S-21 and a new unit for `skills/skills-samples-3rd`. That confirmation was given before rounds 14 and 15.

**Human decision**: 2026-12-22; approval

## Re-plan of 2026-12-23, session 146

The human asked for the measurement of `skills/graphify`, which S-11 left out, and approved keeping it and adding five units (S-29 to S-33) in chat. The proposal stated that the approval also confirmed the list of own directories. S-34 was added afterwards: the name exception of `skills/graphify` needs a text that none of the five units edits. The human was told of S-34 as an `ADR-0039` edit; round 16 moved it to the rule and widened S-25. The approval after the audit covers both.

Measured on 2026-12-23, beyond what `SPRINT_LOG.md` recorded: with `GIT_DIR` set to an absent directory, `audit_three_file_standard` and `audit_secret_shielding` both return `True` (KI-062-08).

| List | Directories under `skills/` |
| :--- | :--- |
| Own (15) | `compliance-checker`, `contract-writer`, `env-shielding-auditor`, `js-standardizer`, `mass-standardizer`, `mcp-registry`, `omni-context-minimizer`, `python-quality-auditor`, `readme-standardizer`, `skillopt`, `slash-commander`, `sprint-architect`, `token-saver-auditor`, `topology-monitor`, `topology-scaffolder` |
| External (16) | the 14 directories with the `-3rd` suffix, `skill-creator`, `graphify` |

The own list rests on a search for foreign authorship marks; it was not compared with any repository.

**Human decision**: 2026-12-23; re-plan

## Round 16 — audit of the re-plan of 2026-12-23 (clause a)

Diff audited by a fresh `rule_validator`: `git show 17622240 -- docs/sprints/062-core-pipeline`.

| Command of clause (e) | Exit |
| :--- | :--- |
| `python3 scripts/check_task_scope.py --current-sprint` | 0 |
| `python3 scripts/check_sprint_refs.py --current-sprint` | 0 |

The counts, sums, dispatch count, upstream identities and own and external lists were measured again and hold.

| Id | Severity | File:line | Proof | Finding | Fix applied |
| :--- | :--- | :--- | :--- | :--- | :--- |
| RV-62-54 | S1 | Plan row S-30 | `scripts/install.py` links every directory of `skills/` into the host `.claude/skills/`; the skill declares `trigger: /graphify` | A host can invoke the skill directly, without the prohibitions of `commands/graphify.md`, and its Step 1 installs an unpinned package | S-25 stops linking `skills/graphify` and removes the existing link; the command stays as the only linked route |
| RV-62-55 | S2 | Plan row S-34 | `rules/documentation_standard.md` section 3: an accepted ADR is never edited in place; `ADR-0039` is `Accepted` | S-34 edited an accepted ADR | S-34 edits the rule instead; `ADR-0039` is not edited |
| RV-62-56 | S2 | `rules/skills_and_integrations.md:22` | The rule requires the `-3rd` suffix for every external skill | Two kept skills break the rule and no unit named the exception | S-34 names both exceptions in the rule |
| RV-62-57 | S2 | Plan row S-31 | The only criterion counted copyright lines | The unit could pass without the MIT text | Six criteria, and the seven repositories named |
| RV-62-58 | S2 | Plan rows S-30, S-34 | `rg -n "install" skills/graphify/SKILL.md` prints lines 234 and 1046 beside Step 1; the interpreter guard starts at line 768 | No done-criterion; two installs and the guard were not covered | S-30 covers every install and the guard; both units have `rg` criteria |
| RV-62-59 | S2 | `agent_assignment.md` group K-6 | K-6 lands S-34, which held the suspension, before S-32 and S-33 | The suspension fired with two units pending | S-34 moves before S-32 in row order; the suspension moves to S-33 |
| RV-62-60 | S2 | Line 3 of this file | `git show e7ab7a86:` of the plan holds no S-28 to S-34 | The source line cited an older plan | It cites `17622240` and this round |
| RV-62-61 | S3 | Plan `## Documentary impact` | No row for `commands/graphify.md` | Missing row | Row added |

**Round result**: opened RV-62-54 S1, RV-62-55 S2, RV-62-56 S2, RV-62-57 S2, RV-62-58 S2, RV-62-59 S2, RV-62-60 S2, RV-62-61 S3; highest S1; next round 17

## Round 17 — audit of the round 16 fixes (clause a)

Diff audited by a fresh `rule_validator`: `git show 92005a81 -- docs/sprints/062-core-pipeline`.

| Command of clause (e) | Exit |
| :--- | :--- |
| `python3 scripts/check_task_scope.py --current-sprint` | 0 |
| `python3 scripts/check_sprint_refs.py --current-sprint` | 0 |

RV-62-54 to RV-62-61 are closed.

| Id | Severity | File:line | Proof | Finding | Fix applied |
| :--- | :--- | :--- | :--- | :--- | :--- |
| RV-62-62 | S3 | Plan rows S-30, S-34 | Two sample lines that permit the installs satisfy every `rg` text of S-30 | The criteria test that a term appears, not what the text says | None in the plan: the main session reads both texts before each commit, and Phase 7 reads them again |
| RV-62-63 | S3 | `skills/manifest_skills.json:120`; fix cell of RV-62-54 | The manifest entry keeps `path: graphify` | An agent that opens the skill through the manifest does not read `commands/graphify.md`; "installed route" was too wide | The cell says "linked route" |

**Not measured**: whether Cursor or Codex discover `.agents/skills/` in a host on their own.

**Round result**: opened RV-62-62 S3, RV-62-63 S3; highest S3; next human approval

The human approved the audited extension (S-29 to S-34 and the widened S-25) and its execution in chat on 2026-12-23, after round 17 and after a message that listed the seven units and the limits of RV-62-62 and RV-62-63.

**Human decision**: 2026-12-23; approval

## Re-plan of 2026-12-23, session 148

The human decided on 2026-12-23 that KI-062-12 to KI-062-19 come before block G, and in session 148 accepted in chat that the main session write six units (S-35 to S-40). That was the order to write the re-plan, not its approval: the approval follows the audit.

Measured on 2026-12-23 in throwaway repositories, against HEAD `9dae2c3c`:

| KI | Result |
| :--- | :--- |
| KI-062-12 | `_scan_file_for_secrets` returns `None` for a staged file whose blob is gone, and for a file with a test key and one byte `0xE9`; it reports the same key without that byte. `git show :<path>` exits 128 for a deleted path and for a gitlink, so S-35 admits both |
| KI-062-13 | `newly_added_dependencies` returns `set()` with `GIT_DIR` set to an absent directory |
| KI-062-14 | `log_error` raises `NotADirectoryError` when its directory cannot be created |
| KI-062-15 | The hook exits 0 on `git -c a.b=c commit -m "bad"` and on `git -c a.b=c push origin main`; without `-c` it exits 2 on both |
| KI-062-19 | A link to a directory that holds only `node_modules` is not broken |

KI-062-16, KI-062-17 and KI-062-18 were read, not executed. Three points differ from the proposal shown in chat, and the approval request names them: S-35 also turns an unexpected exception of `main()` into exit 2; S-36 also covers `git push`; S-38 uses no natural-language query, because `rules/graphify.md` already prohibits it. `commands_stale` reads `commands/` under the host root, which a host does not have, so it returns `False` there: KI-062-20, out of S-39 since audit round 19.

**Human decision**: 2026-12-23; re-plan

## Round 18 — audit of the re-plan of session 148 (clause a)

Diff audited by a fresh `rule_validator`: `git show 645cbd6b -- docs/sprints/062-core-pipeline`.

| Command of clause (e) | Exit |
| :--- | :--- |
| `python3 scripts/check_task_scope.py --current-sprint` | 0 |
| `python3 scripts/check_sprint_refs.py --current-sprint` | 0 |

The counts, sums and dispatch count were measured again and hold.

| Id | Severity | File:line | Proof | Finding | Fix applied |
| :--- | :--- | :--- | :--- | :--- | :--- |
| RV-62-65 | S1 | Plan row S-35 | In a merge conflict `git show :f` exits 128 with `is in the index, but not at stage 0` | `git add f && git commit` that resolves a merge would be blocked, because `PreToolUse` reads the index before the `git add` | S-35 admits an unmerged path, with a test |
| RV-62-66 | S1 | Plan row S-35 | `newly_added_dependencies` returns `set()` with `color.ui=always` and with `GIT_EXTERNAL_DIFF=true`; `git diff` exits 0 | The gate still passed in silence under user git settings | S-35 passes `--no-color --no-ext-diff --no-textconv`, with a test |
| RV-62-67 | S1 | `hooks/on_commit.py` `is_blocked_push` | `False` for `HEAD:main`, `<branch>:main`, `refs/heads/main`, `+main` and `-o x origin main` | The RA-12 push guard passes ordinary refspecs; the defect predates the re-plan | S-36 refuses them and declares the push that names no destination |
| RV-62-68 | S1 | Plan row S-38 | In a host, `python3 .agents/scripts/graph_query.py dependents ...` exits 2 with `graph missing` when only the project has a graph | The route S-38 names reads the graph of `.agents` | New unit S-41, before S-38 |
| RV-62-69 | S2 | Plan row S-39 | `install.py --target claude` exits 2 on a host with an `excludedCommands` entry | S-39 would stop every boot of that host after a pin change | A failed install over an intact mirror is an advisory |
| RV-62-70 | S2 | Plan row S-39 | `run_boot` runs `_bridge_triage` in the process that moved the pin | The boot that moves a host to `v4.45.0` runs the old triage | Row `CHANGELOG.md` of `## Documentary impact`: the host runs the installer once |
| RV-62-71 | S2 | `## Dependent files` | `graph_query.py dependents` prints importers for both hook files | Two subjects with dependents were not listed | Rows added |
| RV-62-72 | S3 | Plan row S-36 | `git -c user.name="A B" commit` is valid | Quoted values were not named | S-36 names them |
| RV-62-73 | S3 | Plan row S-35 | `mirror_active_state` is guarded by `except ImportError` only | A failed mirror would block; a docstring would be stale | S-35 covers both |
| RV-62-74 | S3 | Plan row S-38 | `graph_query.py` answers only code symbols | No route for a corpus that is not code | S-38 names `GRAPH_REPORT.md` and the wiki |

**Not measured**: the test suite; S-39 under a real host sandbox; false positives of the non-UTF-8 scan in hosts; S-40 on a host with a leftover directory; platforms without symlinks.

**Round result**: opened RV-62-65 S1, RV-62-66 S1, RV-62-67 S1, RV-62-68 S1, RV-62-69 S2, RV-62-70 S2, RV-62-71 S2, RV-62-72 S3, RV-62-73 S3, RV-62-74 S3; highest S1; next round 19

## Round 19 — audit of the round 18 fixes (clause a)

Diff audited by a fresh `rule_validator`: `git show f9d868c1 -- docs/sprints/062-core-pipeline`.

| Command of clause (e) | Exit |
| :--- | :--- |
| `python3 scripts/check_task_scope.py --current-sprint` | 0 |
| `python3 scripts/check_sprint_refs.py --current-sprint` | 0 |

RV-62-65 to RV-62-74 are closed. The counts, sums and dispatch count were measured again and hold.

| Id | Severity | File:line | Proof | Finding | Fix applied |
| :--- | :--- | :--- | :--- | :--- | :--- |
| RV-62-75 | S1 | Plan row S-39; `install_cursor_bridge` of `scripts/cursor_adapter.py` | In a throwaway host, an install with `profile_dir=None` removes the rule and the agent that an install with a profile wrote | S-39 would delete the profile rules and agents of a Cursor host on every pin change, with exit 0 | S-39 covers `claude` only; KI-062-20 records Cursor; the `CHANGELOG.md` row names `--profile-path` |
| RV-62-76 | S2 | Plan row S-41; `scripts/install_broker.py`, `scripts/graph_battery.py` | Both take `agents_root()`, which in a host is `.agents` | After S-41 the command reads the project graph while the MCP server and the QA battery read the one of `.agents` | KI-062-21, appendix 065 |
| RV-62-77 | S2 | Plan row S-38 | `grep -c 'cat graphify-out/.graphify_python)' commands/graphify.md` prints 1 on the unchanged file | The criterion passed before any work | The pattern is anchored to a table row and exits 1 today |
| RV-62-78 | S3 | Plan row S-41 | Read: the installed copy has no `_mode.py` | The import could exit 1 instead of 2 | S-41 puts it inside the `try` |
| RV-62-79 | S3 | Plan `## Documentary impact` | Read: `sync_agents_pin.py` prints the path of the file | It names the file and does not show it | Verb corrected |

**Not measured**: the test suite; S-39 under a real host or sandbox; a host graph queried after S-41; false positives of the non-UTF-8 scan; a manifest marked `-diff` in `.gitattributes`; refspecs in chained commands.

**Round result**: opened RV-62-75 S1, RV-62-76 S2, RV-62-77 S2, RV-62-78 S3, RV-62-79 S3; highest S1; next round 20

## Round 20 — audit of the round 19 fixes (clause a)

Diff audited by a fresh `rule_validator`: `git show 369c92ba -- docs/sprints/062-core-pipeline`.

| Command of clause (e) | Exit |
| :--- | :--- |
| `python3 scripts/check_task_scope.py --current-sprint` | 0 |
| `python3 scripts/check_sprint_refs.py --current-sprint` | 0 |

RV-62-75 to RV-62-79 are closed. The unit count and the cost sum were measured again and hold; the dispatch count was read, not recomputed.

| Id | Severity | File:line | Proof | Finding | Smallest fix |
| :--- | :--- | :--- | :--- | :--- | :--- |
| RV-62-80 | S1 (`escape`) | `_bridge_triage` of `scripts/session_start.py`; KI-062-20 | In a throwaway host, after an install with `--profile-path`, removing `.cursor/commands/graphify.md` and calling `_bridge_triage(root, "cursor")` returns `(0, [])` and the profile rule is gone | The current boot already reinstalls an incomplete Cursor mirror without the profile and deletes the profile copies. The defect predates the plan; a reinstall with `--profile-path` restores the copies; no name added since `v4.44.0` triggers it | A unit, or KI-062-20 corrected with destination 064: a human decision |
| RV-62-81 | S2 | Plan row C-01; plan `## Tests`, row S-39 | Both say that a stale lock in a host runs the installer, without the target | The narrowing of S-39 did not reach them; C-01 would write a rule that is false for Cursor | Name the `claude` target in both rows |
| RV-62-82 | S3 | Plan row S-38 | "da al menos 1 (hoy sale `1`)" | The exit code reads as a count | "hoy: exit `1`, sin coincidencias" |

**Not measured**: the test suite; S-39 under a real host or sandbox; a host graph queried after S-41; the deletion of a profile agent through the boot; Cursor itself.

Rounds 18, 19 and 20 opened an `S0`-`S2` in a row, so clause (c) stops the loop. The three findings were left unfixed until the human decision below.

**Round result**: opened RV-62-80 S1, RV-62-81 S2, RV-62-82 S3; highest S1; next re-plan with human

## Re-plan after round 20, session 148

The human chose in chat on 2026-12-23 to fix RV-62-80 inside S-39 instead of leaving it to appendix 064, after a message that gave both options and the cost of the first: the Cursor mirror stays incomplete until someone runs the command of the advisory. This closes the stop of clause (c); it is not the approval of the plan.

| Id | Fix applied |
| :--- | :--- |
| RV-62-80 | S-39 does not install over an incomplete `cursor` mirror that holds a file the install would delete; it prints the files and the command. KI-062-20 keeps the old copies |
| RV-62-81 | C-01 and the Tests row name the `claude` target |
| RV-62-82 | S-38 says exit `1`, no matches |

**Human decision**: 2026-12-23; re-plan

## Round 21 — audit of the round 20 fixes (clause a)

Diff audited by a fresh `rule_validator`: `git show 32afd2a2 -- docs/sprints/062-core-pipeline`.

| Command of clause (e) | Exit |
| :--- | :--- |
| `python3 scripts/check_task_scope.py --current-sprint` | 0 |
| `python3 scripts/check_sprint_refs.py --current-sprint` | 0 |

RV-62-81 and RV-62-82 are closed. RV-62-80 is closed for the incomplete mirror; the divergent mirror is RV-62-83.

| Id | Severity | File:line | Proof | Finding | Fix applied |
| :--- | :--- | :--- | :--- | :--- | :--- |
| RV-62-83 | S1 (`escape`) | Plan row S-39; `commands_stale` of `scripts/cursor_adapter.py` | In a throwaway host with a profile, a complete mirror and its own `commands/` directory, `mirror_missing` is `False`, `content_stale` is `True`, `_bridge_triage` returns `(0, [])` and the profile rule and agent are gone | Every Cursor boot of that host deletes the profile copies, and the guard of S-39 covered only the incomplete mirror | The guard runs before every Cursor install that the boot launches in a host; C-01 and the tests follow it |
| RV-62-84 | S2 | Plan row S-39; `_prune_dir` of `scripts/cursor_adapter.py` | A rule written by hand in `.cursor/rules/` is absent after `install.py --target cursor`, with and without `--profile-path` | The advisory offered a command that deletes a file no profile supplies, without saying so | The advisory says it |

Observed outside the diff: a Cursor install overwrites `.cursor/mcp.json` and a server added by the host is lost. Recorded as KI-062-22, appendix 064.

**Not measured**: the test suite; S-39 itself; a real host, a sandbox or Cursor; whether a real host has a `commands/` directory; a host graph queried after S-41.

**Round result**: opened RV-62-83 S1, RV-62-84 S2; highest S1; next round 22

## Round 22 — audit of the round 21 fixes (clause a)

Diff audited by a fresh `rule_validator`: `git show fa8718ab -- docs/sprints/062-core-pipeline`.

| Command of clause (e) | Exit |
| :--- | :--- |
| `python3 scripts/check_task_scope.py --current-sprint` | 0 |
| `python3 scripts/check_sprint_refs.py --current-sprint` | 0 |

RV-62-80, RV-62-83 and RV-62-84 are closed. `_bridge_triage` is the only boot path that installs `cursor`.

| Id | Severity | File:line | Proof | Finding | Fix applied |
| :--- | :--- | :--- | :--- | :--- | :--- |
| RV-62-85 | S2 (`escape`) | Plan `## Documentary impact`, row `CHANGELOG.md` | In a throwaway host, a rule written by hand is absent after `install.py --target cursor --profile-path prof` | The host note offered the command and warned only about omitting the profile; the fix of RV-62-84 did not reach it (`RA-14`) | The row warns of the deletion and of the overwritten `.cursor/mcp.json`; the advisory of S-39 names `mcp.json` too |
| RV-62-86 | S3 | Plan row S-39 | In a host with a profile and its own `commands/`, `content_stale` stays `True` after the install with the profile | The advisory would repeat at every boot and the row did not say so | S-39 declares the limit |

**Not measured**: the test suite; S-39 itself; a real host, a sandbox or Cursor; whether a real host has a `commands/` directory or hand-written `.cursor` files.

**Round result**: opened RV-62-85 S2, RV-62-86 S3; highest S2; next round 23

## Round 23 — audit of the round 22 fixes (clause a)

Diff audited by a fresh `rule_validator`: `git show 71cdeaf9 -- docs/sprints/062-core-pipeline`.

| Command of clause (e) | Exit |
| :--- | :--- |
| `python3 scripts/check_task_scope.py --current-sprint` | 0 |
| `python3 scripts/check_sprint_refs.py --current-sprint` | 0 |

RV-62-85 and RV-62-86 are closed. The five artifacts agree on the changed text.

| Id | Severity | File:line | Proof | Finding | Smallest fix |
| :--- | :--- | :--- | :--- | :--- | :--- |
| RV-62-87 | S3 | Plan `## Documentary impact`, row `CHANGELOG.md`; the gloss of the guard in row S-39 | In a throwaway host the install deletes `rules/hand.mdc` and keeps `rules/notes.txt`, `rules/hand.md`, `commands/sub/x.md` and `agents/.DS_Store` | "todo archivo" is too wide: `_prune_dir` deletes only top-level `.md` files of `commands` and `agents` and `.mdc` files of `rules` | Name the suffixes in both rows |
| RV-62-88 | S3 | Plan row S-39 | With its own `commands/` and a profile that has only `skills/`, `content_stale` is `True` and no name is outside the framework set | The advisory repeats only when the profile supplies rules or agents | Name that condition |

**Not measured**: the test suite; S-39 itself; `_bridge_triage` and `install.py` end to end in this round; a real host, a sandbox or Cursor.

**Round result**: opened RV-62-87 S3, RV-62-88 S3; highest S3; next human approval

The human approved S-35 to S-41 and their execution in chat on 2026-12-23, after round 23 and after a message that listed the seven units, the declared limits and both open `S3`. The human chose to apply RV-62-87 and RV-62-88 without another round; the plan rows S-39 and `CHANGELOG.md` carry them.

**Human decision**: 2026-12-23; approval

## Re-plan of 2026-12-24, session 152

Unit C-10 (`KI-062-29`) enters the plan. The human approved adding it in chat before any edit, after a message that named the three texts.

**Human decision**: 2026-12-24; re-plan

## Round 24 — audit of the re-plan of session 152 (clause a)

Diff audited by a fresh `rule_validator`: `git show 364dceb9 -- docs/sprints/062-core-pipeline`.

| Command of clause (e) | Exit |
| :--- | :--- |
| `python3 scripts/check_task_scope.py --current-sprint` | 0 |
| `python3 scripts/check_sprint_refs.py --current-sprint` | 0 |

Measured and holding: 73 units with the same ids in the four artifacts, total 1127826, block C segment 50262, 49 dispatches, the candidate table counts, and the code statements of the C-10 row.

| Id | Severity | File | Proof | Finding | Fix applied |
| :--- | :--- | :--- | :--- | :--- | :--- |
| RV-62-89 | S2 | `IMPLEMENTATION_PLAN.md`, row C-10 | Removing only `No network.` from the workflow makes the criterion pass | The done-criterion proves one of the three corrections | Three more `rg` checks in the criterion |
| RV-62-90 | S2 | `workflows/start_workflow.md`, row `lightweight_sync` | In `bump_if_behind` the dirty check returns before `verify_tag`, so a signature failure happens on a clean tree | `stop Phase 2 until clean` reads as lifted after a signature failure; `run_boot` prints the same text | C-10 replaces the sentence; C-12 changes the message |
| RV-62-91 | S3 | `IMPLEMENTATION_PLAN.md`, row C-10 | `scripts/check_dependency_advisories.py` calls `urlopen` through `build_briefing` | The row did not name the network calls | Named in the row |
| RV-62-92 | S3 | `task_scope.md`, `Source` line | The plan at `fa8718ab` has no C-10 | The line cited a revision without C-10 | The line cites the re-plans of session 152 |
| RV-62-93 | S3 | `IMPLEMENTATION_PLAN.md`, shared files | C-01 and C-10 have the same subject | `workflows/start_workflow.md` missing from the list | Added |

**Not measured**: the test suite and `make verify`; a real boot; a host checkout; a signature or moved-tag failure end to end.

**Round result**: opened RV-62-89 S2, RV-62-90 S2, RV-62-91 S3, RV-62-92 S3, RV-62-93 S3; highest S2; next round 25

Units C-11 and C-12 (`KI-062-29`) enter the plan with the fixes above. The human approved adding both in chat before any edit. The message change of C-12 comes from RV-62-90 and was not in that approval.

**Human decision**: 2026-12-24; re-plan

## Round 25 — audit of the round 24 fixes and of units C-11 and C-12 (clause a)

Diff audited by a fresh `rule_validator`: `git show 03e99d30 -- docs/sprints/062-core-pipeline`.

| Command of clause (e) | Exit |
| :--- | :--- |
| `python3 scripts/check_task_scope.py --current-sprint` | 0 |
| `python3 scripts/check_sprint_refs.py --current-sprint` | 0 |

Measured and holding: 75 units in the plan and in this file, total 1135341, block C segment 57777, assignees 33, 26, 15 and 1, candidate counts 27 and 30. RV-62-89 to RV-62-93 are closed for the texts they named.

| Id | Severity | File | Proof | Finding | Fix applied |
| :--- | :--- | :--- | :--- | :--- | :--- |
| RV-62-94 | S2 | `IMPLEMENTATION_PLAN.md`, row C-12 | Deleting `No network.` alone meets the criterion | The criterion proves one of three corrections | Checks of the message and of both exit `2` causes |
| RV-62-95 | S2 | `IMPLEMENTATION_PLAN.md`, row C-11 | Deleting the sentence meets the criterion | Neither the drift limit nor the pointer is proven | Checks of `drift exit` and `Operator path` |
| RV-62-96 | S3 | `IMPLEMENTATION_PLAN.md`, `task_scope.md` | S-39 and C-12 share `scripts/session_start.py`; no Tests row, companion or impact row for the new units | Incomplete records | The four records added |
| RV-62-97 | S3 | Both ordering tables | No row for C-10 before C-11 | Order stated in the plan only | Row added in both |
| RV-62-98 | S3 | `IMPLEMENTATION_PLAN.md`, row C-12 | `_refresh_bridge_lock` returns 0 on `PermissionError` and 2 when `git rev-parse HEAD` fails | The row would produce a false docstring | The row names the `git rev-parse HEAD` failure |
| RV-62-99 | S3 | `IMPLEMENTATION_PLAN.md`, row C-10 | A row that keeps `Prints .agents/CHANGELOG.md` passes | Part of the `lightweight_sync` correction is unproven | Two more checks |

**Not measured**: the test suite and `make verify`; `verify_commands.py`; a real boot; a host checkout.

**Round result**: opened RV-62-94 S2, RV-62-95 S2, RV-62-96 S3, RV-62-97 S3, RV-62-98 S3, RV-62-99 S3; highest S2; next round 26

## Round 26 — audit of the round 25 fixes to units C-10, C-11 and C-12 (clause a)

Diff audited by a fresh `rule_validator`: `git show 82c9f197 -- docs/sprints/062-core-pipeline`.

| Command of clause (e) | Exit |
| :--- | :--- |
| `python3 scripts/check_task_scope.py --current-sprint` | 0 |
| `python3 scripts/check_sprint_refs.py --current-sprint` | 0 |

RV-62-94 to RV-62-99 are closed, each measured with `rg`, `git show` or the cited code.

| Id | Severity | File | Proof | Finding | Fix applied |
| :--- | :--- | :--- | :--- | :--- | :--- |
| RV-62-100 | S2 | `IMPLEMENTATION_PLAN.md`, row C-10 | An in-memory `sed` that writes none of the network calls, nothing for a refused claim, a pin stop or a bridge failure, and keeps the nucleus sentence passes the six checks | The criterion does not prove the whole unit | One check per required text; the row states that the checks prove presence and that the main session reads the diff against the code |
| RV-62-101 | S3 | `IMPLEMENTATION_PLAN.md`, Tests row of C-12 | At `a3afca1b` the message is on line 963, not 1093 | The line is not the line at base | Line corrected |

**Not measured**: the test suite and `make verify`; a real boot; a host checkout; the unit and token totals, which this diff does not change.

**Round result**: opened RV-62-100 S2, RV-62-101 S3; highest S2; next round 27

## Round 27 — audit of the round 26 fixes to units C-10 and C-12 (clause a)

Diff audited by a fresh `rule_validator`: `git show 13c30608 -- docs/sprints/062-core-pipeline`.

| Command of clause (e) | Exit |
| :--- | :--- |
| `python3 scripts/check_task_scope.py --current-sprint` | 0 |
| `python3 scripts/check_sprint_refs.py --current-sprint` | 0 |

RV-62-100 is closed for the edit it named: all 14 checks of row C-10 fail today. RV-62-101 is closed: line 963 at `a3afca1b`.

| Id | Severity | File | Proof | Finding | Smallest fix |
| :--- | :--- | :--- | :--- | :--- | :--- |
| RV-62-102 | S2 | `IMPLEMENTATION_PLAN.md`, row C-10 | An in-memory `sed` passes the 14 checks while row 1 omits `git fetch --tags` and the `gh` calls, row 2 loses the drift limit, and the nucleus, `CHANGELOG.md`, dirty-tree and checkout texts are missing | The row says that the `rg` checks prove each text is present; they prove a subset (`agents.md` §1 `fail_closed_claims`). Same family as RV-62-89, -94, -95, -99 and -100 | Narrow the claim, add no `rg`: the row states the subset and lists what the main session checks when it reads the diff |

**Not measured**: the test suite and `make verify`; `verify_commands.py`; a real boot; a host checkout; the unit and token totals.

**Round result**: opened RV-62-102 S2; highest S2; next re-plan with human

Third consecutive round that opens an `S0`-`S2` (rounds 25, 26 and 27): clause (c) stops the loop. The fix of RV-62-102 waited for the human decision.

The human approved in chat, after a message that named the cause and the three steps: narrow the claim of row C-10 with no new `rg`; run round 28; execute C-10, C-11 and C-12 if round 28 opens no `S0`-`S2`. The approval includes the message change of C-12.

**Human decision**: 2026-12-24; re-plan

## Round 28 — audit of the round 27 fix to unit C-10 (clause a)

Diff audited by a fresh `rule_validator`: `git show 257fc7a8 -- docs/sprints/062-core-pipeline`.

| Command of clause (e) | Exit |
| :--- | :--- |
| `python3 scripts/check_task_scope.py --current-sprint` | 0 |
| `python3 scripts/check_sprint_refs.py --current-sprint` | 0 |

RV-62-102 is closed: row C-10 says that the `rg` checks cover part of the required texts and names the rest. All 14 checks fail on the current workflow. The stated causes match `main`, `bump_if_behind` and `init_submodule` of `scripts/sync_agents_pin.py`.

**Not measured**: the test suite and `make verify`; `verify_commands.py`; a real boot; a host checkout; the unit and token totals.

**Round result**: opened none; highest none; next human approval

The human approved the execution of C-10, C-11 and C-12 before this round, in the message recorded after round 27, on the condition that it opened no `S0`-`S2`. The condition is met.

**Human decision**: 2026-12-24; approval

## Quality Gate remediation

| ID | Subject | Change | Committer | Status |
| :--- | :--- | :--- | :--- | :--- |
| QG1-1 | `workflows/deployment_workflow.md` | R1-1: `ledger_seal` asks for the `[X.Y.Z]` heading | main session | ✅ `0ecd4bea` |
| QG1-2 | `agents.md` | R1-1: same form in the Master Ledger row | main session | ✅ `0ed6358a` |
| QG1-3 | `docs/guides/RULE_PRECEDENTS_GUIDE.md` | R1-1: same form in its Master Ledger entry | main session | ✅ `82e9591e` |
| QG1-4 | `docs/standards/templates/CHANGELOG_TEMPLATE.md` | R1-1: same form; copy found by the `RA-14` grep, not named by the gate | main session | ✅ `b55cf334` |
| QG1-5 | `docs/architecture/RELEASE_BLUEPRINT.md` | R1-4: states the module as built on the sprint branch | main session | ✅ `2f6e1ef2` |
| QG1-6 | `hooks/on_commit.py` | T1-1 to T1-4 of Tester round 1, with tests in `tests/test_on_commit.py` | main session | ✅ `b67a584f` |
| QG1-7 | `hooks/on_commit_msg.py` | Docstring: the undecodable manifest of QG1-6 is a cause of exit `2` | main session | ✅ `ae69c3ea` |
| QG3-1 | `hooks/on_commit.py` | R3-1 and KI-062-32, with tests in `tests/test_on_commit.py`, the four cases of R3-3 included | main session | ✅ `a0805c47` |
| QG4-1 | `hooks/on_commit.py` | R4-1 to R4-4, with a table test in `tests/test_on_commit.py` that compares requirement lines with the result of pip | main session | ✅ `642da04c` |
| QG5-1 | `hooks/on_commit.py` | R5-1 to R5-4: withdraw the requirements parser of QG3-1 and QG4-1 and return to the name rule of `a3afca1b`, applied to the blobs that QG1-6 reads | main session | ✅ `676cbdd0` |
| QG5-2 | `rules/code_craft.md` | Section 7: the dependency duty is wider than what the hook sees | main session | ✅ `51f61ba5` |
| QG6-1 | `docs/roadmaps/core/pipeline/021-030-program-queue.md` | R6-1: appendix 063, row 8 cites the open defects only | main session | ✅ `1c866369` |
| QG7-1 | `claude/settings.hooks.json` | T2-1 (KI-062-34): every hook command finds its script from any directory (the one of `on_commit.py` entered the session's repository until QG8-1), with a test that launches them from a subdirectory | main session | ✅ `a65b607e` |
| QG7-2 | `scripts/merge_json.py` | T2-1 (KI-062-34): list the replaced hook commands in `DEPRECATED_HOOK_COMMANDS`, so an updated host does not keep both. Lands before QG7-1 | main session | ✅ `b7ed4d83` |
| QG8-1 | `claude/settings.hooks.json` | R7-1, R7-2 and R7-3: the command of `on_commit.py` runs from the project root, like the others | main session | ✅ `c8ae9ade` |
| QG8-2 | `hooks/safe_write.py` | R7-5: new helper that reads and replaces a file under the project root without following a symbolic link | main session | ✅ `c4b2bf13` |
| QG8-3 | `hooks/state_mirror.py` | R7-5 (KI-062-37): use the helper for the source and the mirror | main session | ✅ `91de1bbd` |
| QG8-4 | `hooks/telemetry.py` | R7-5 family: use the helper for `memory/telemetry/raw_errors.json` | main session | ✅ `300b69e7` |
| QG8-5 | `docs/sprints/062-core-pipeline/SANDBOX_ENUMERATION.md` | `RA-19` enumeration of the wired hooks after QG8-1 to QG8-4 | main session | ✅ `8b899deb` |
| QG9-1 | `scripts/session_state.py` | `V4`: read and write the state anchor without following a link; a FIFO does not block. Companions: `scripts/session_probe.py`, `hooks/safe_write.py` | main session | ✅ `9261a995` |
| QG9-2 | `scripts/persist_session_context.py` | `V3`: read the anchor without following a link, and do not print "Mirrored anchor" when the mirror was refused | main session | ✅ `eef54ae3` |
| QG9-3 | `hooks/on_commit.py` | `V5`: read the anchor without following a link | main session | ✅ `dc6ad017` |
| QG9-4 | `scripts/install.py` | `V2`: do not write through a link at `CLAUDE.md`, `.gitignore` or `identity.config.json`. Companion: `scripts/session_start.py` | main session | ✅ `9c182111` |
| QG9-5 | `docs/sprints/062-core-pipeline/SANDBOX_ENUMERATION.md` | State of `V1` to `V5` after QG9-1 to QG9-4 | main session | ✅ `03d878a6` |
| QG9-6 | `workflows/start_workflow.md` | `bridge_check`: a refused host file (installer exit `4`) is an advisory, not exit `2` | main session | ✅ `bdbe609a` |
| QG10-1 | `hooks/on_commit.py` | R8-1: use `last_close_commit` only when it is a commit id; skip with the existing warning otherwise | main session | ✅ `16e4cb9b` |
| QG10-2 | `scripts/check_remediation_chain.py` | R8-1: git never reads the range as an option | main session | ✅ `2f6756e7` |
| QG10-3 | `hooks/safe_write.py` | R8-3: refuse a directory at the path | main session | ✅ `8e084522` |
| QG10-4 | `docs/sprints/062-core-pipeline/SANDBOX_ENUMERATION.md` | R8-1, R8-5: agent-writable values that reach a program as an argument, and `loop_guard.py` in section 5 | main session | ✅ `e52a261b` |
| QG11-1 | `hooks/on_commit.py` | KI-062-42: the hook refuses the commit with exit `2` when its own time limit, well below the 600 s of Claude Code, ends | main session | ✅ `8545c11d` |
| QG12-1 | `scripts/check_remediation_chain.py` | R9-1: read 64-digit commit ids in the output of `git blame` | main session | ✅ `53493761` |

### A-1 stop of QA round 1

`python3 scripts/check_remediation_chain.py --range a3afca1b..HEAD` exits 2 with `chains: 3`: hotfix H-011 (`8f8dbcdc` to `319a6e35`), already on `main`; S-27, S-32 and S-35 in `hooks/on_commit.py`; S-39 and C-12 in `scripts/session_start.py`. The second chain exists since S-32 (`78e7546f`) and was not reported in Phase 6 (R1-3).

The human accepted the three chains as they are in chat on 2026-12-24, after a message that named each chain, its units and the alternative of a new plan for `hooks/on_commit.py`. No block is redone. The check keeps exiting 2, because it counts commits that exist. A new link in any of the three chains needs a new decision.

After Tester round 1 the human decided in chat on 2026-12-24 to fix T1-1 to T1-4 before the deployment, after a message that said that `hooks/on_commit.py` carries an accepted chain and that the fix needs a new decision. This decision covers the link that QG1-6 adds to that chain.

QG1-6 also joins S-36 (`73edb6fd`) to that chain: `check_remediation_chain.py` still prints `chains: 3`.

After QA round 3 the human decided in chat on 2026-12-24 to fix R3-1 and both parts of KI-062-32 before the deployment. This decision covers the link that QG3-1 adds to the same chain.

After QA round 4 the human decided in chat on 2026-12-25 to fix R4-1 to R4-4 before the deployment. This decision covers the link that QG4-1 adds to the same chain.

After QA round 5 the human decided in chat on 2026-12-25 to return to the name rule of `a3afca1b` instead of a third patch of the parser. This decision covers the link that QG5-1 adds to the same chain.

After QA round 7 the human decided in chat on 2026-12-26 to fix R7-1 and R7-5 before the deployment. This decision covers the link that QG8-1 adds to QG7-1 in `claude/settings.hooks.json`. `hooks/telemetry.py` and the read side of `hooks/state_mirror.py` are the same family as R7-5 and enter by `RA-19` (2).

After QG8-1 to QG8-4, `check_remediation_chain.py --range a3afca1b..HEAD` prints `chains: 5`: the three accepted ones, with QG8-3 joined to the one of `hooks/on_commit.py` through its test file; S-37 and QG8-4 in `hooks/telemetry.py`; QG7-1 and QG8-1 in `claude/settings.hooks.json`. The decision of 2026-12-26 names the last one. The chain of `hooks/telemetry.py` waits for the human.

The human decided in chat on 2026-12-26 to fix `V2` to `V5` (KI-062-38) before the deployment, to send `V1` (KI-062-39) to appendix 063 as an exception to the rule that an `S0` blocks the deployment, and to accept the chain of `hooks/telemetry.py` and the links that QG9-1 to QG9-4 add.

After QG9-1 to QG9-4 `check_remediation_chain.py --range a3afca1b..HEAD` prints `chains: 4`: H-011, `hooks/on_commit.py`, `claude/settings.hooks.json`, and one that joins S-39, C-12, S-37, QG8-4, QG9-1 and QG9-4 through shared test files. The human decisions above cover every link.

The human decided in chat on 2026-12-26 to fix R8-1 (KI-062-41), R8-3 and R8-5 before the deployment, to send KI-062-40 with `loop_guard.py` to appendix 063 as an exception to the rule that an `S0` blocks the deployment, and to accept the links that QG10-1 to QG10-3 add, the one of `hooks/on_commit.py` included.

The human decided in chat on 2026-12-26 to fix KI-062-42 before QA round 9 and to accept the link that QG11-1 adds to the chain of `hooks/on_commit.py`.

After QG11-1 `check_remediation_chain.py --range a3afca1b..HEAD` prints `chains: 4`, the four chains named above, with QG10-3 and QG11-1 as new links. The human decisions above cover both.
