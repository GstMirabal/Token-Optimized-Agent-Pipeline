# Skill Assignment — Sprint 062 (core-pipeline)

Source: `docs/sprints/062-core-pipeline/IMPLEMENTATION_PLAN.md`.
Phase 4.2 of `workflows/pipeline_workflow.md`. Drafted from
`docs/standards/templates/SKILL_ASSIGNMENT_TEMPLATE.md`.

Mode: **claude_code**, `delegation_mode: native`.

After writing this file, run:
`python3 scripts/check_forge_ladder.py --sprint-dir docs/sprints/062-core-pipeline`
(exit `2` rejects an empty forge destination or submodule contamination).

---

## 1. Priority ladder (record every rung)

`rules/skills_and_integrations.md §1`. Only the local manifest was searched. The
dispatch of this phase carried a security constraint: an active malware campaign in
public skill directories, whose route block S of the plan removes (plan rows D3 and
S-01 to S-08). The bridge skill and the external directory were therefore not run,
queried or installed from.

| Rung | Source | Result | Evidence |
| :--- | :--- | :--- | :--- |
| P1 | `skills/manifest_skills.json` | searched; used for part of the units (section 3) | `python3 skills/mass-standardizer/scripts/generate_manifest.py --check` exit 0, `Manifest up to date: 34 skills.` The manifest entries were read in full. |
| P2 | `autoskills-3rd` | not run | Security constraint of the dispatch; plan rows D6 and S-08 delete the directory. |
| P3 | `https://skills.sh/` | not run, not queried | Security constraint of the dispatch; plan rows D3 and S-01 to S-07 retire the external search. No `curl`, `WebSearch` or `WebFetch` call was made, so no exit code or HTTP code exists and nothing is claimed about the directory's content. |
| P4 | Three-File Standard at Destination | not reached | Every Candidates row below is `none`; nothing was written under `skills/` or the host skills destination. |

---

## 2. Per-unit tool resolution

Check sets, so that each row stays short:

| Set | Commands | What it proves | What it does not prove |
| :--- | :--- | :--- | :--- |
| DOC | `python3 scripts/verify_references.py`, `python3 scripts/check_absolute_paths.py` | References and mechanism invokers resolve; no absolute path | That the prose matches the plan decision |
| PY | `venv_skillopt/bin/python -m ruff check .`, `venv_skillopt/bin/python scripts/quality_audit.py .`, plus the named test under `venv_skillopt/bin/python -m pytest` | Lint, function length and nesting, the behaviour the test asserts | Behaviour the test does not assert |
| MAN | `skills/mass-standardizer/scripts/generate_manifest.py` (write, then `--check`), `python3 scripts/check_manifest_parity.py` | Manifest equals the `skills/` tree | Kept `category` and `tags` across a rename (section 5, gap 4) |

Every unit commit also passes the repository's `pre-commit` hook (`hooks/on_commit.py`:
secret shielding and Three-File Standard) and `commit-msg` hook. `OMNI` is
`skills/omni-context-minimizer/scripts/omni_minimizer.py`, assigned to Python targets
longer than 200 lines (`wc -l`); it was run on `scripts/merge_json.py`.

Baseline measured at Phase 4.2: one pytest run over the 13 existing test files named
below plus `tests/test_mass_standardizer.py` and `tests/test_code_craft_gates.py`
gave `493 passed`. `check_template_gates.py`, `check_model_tiers.py`,
`verify_references.py`, `quality_audit.py`, `check_readme_counts.py` and
`generate_manifest.py --check` exit 0. `detect_new_models.py --check` exits 2
(CLI `2.1.352` against snapshot `2.1.345`), which is the subject of P-01.

| Unit | Skill / tool | Destination | P1–P4 trail |
| :--- | :--- | :--- | :--- |
| P-01 | none; `scripts/detect_new_models.py --check`, `scripts/check_model_tiers.py`, `make verify` | N/A | P1: no packaging skill |
| P-02 | none; DOC. The measurements are reads of the GitHub web settings; no script verifies A1 and A2 | N/A | P1: no packaging skill |
| S-01 | none; DOC | N/A | P1: no packaging skill |
| S-02 | none; plan D3 `rg`, `tests/test_template_sandbox.py` (sandbox invariants; it does not assert the domain list) | N/A | P1: no packaging skill |
| S-26 | PY with `tests/test_install.py` | N/A | P1: no packaging skill |
| S-03 | OMNI; PY with `tests/test_merge_json.py` | N/A | P1: OMNI only |
| S-04 | none; DOC | N/A | P1: no packaging skill |
| S-05 | none; DOC, `scripts/check_model_tiers.py`, plan D3 `rg` | N/A | P1: no packaging skill |
| S-06 | none; DOC, `scripts/check_template_gates.py`, plan D3 `rg` | N/A | P1: no packaging skill |
| S-07 | OMNI; PY with `tests/test_check_forge_ladder.py`, `scripts/check_template_gates.py` | N/A | P1: OMNI only |
| S-27 | OMNI; PY with `tests/test_on_commit.py` | N/A | P1: OMNI only |
| S-08 | `mass-standardizer` (MAN); DOC, `scripts/check_readme_counts.py`, `test -d skills/autoskills-3rd` exit 1 | N/A | P1: `mass-standardizer` regenerates the manifest |
| S-09 | none; DOC | N/A | P1: no packaging skill |
| S-10 | none; DOC, `rg -n "skills\.sh" skills/sprint-architect/SKILL.md` exit 1, `generate_manifest.py --check` | N/A | P1: no packaging skill |
| S-11 | none; `git` (`clone`, `ls-tree`, `diff --no-index`) into a new directory outside the repository, the plan D5 `rg -c`, DOC. No repository script compares trees, and reading for hostile content is agent judgment | N/A | P1: no packaging skill |
| S-12 | `mass-standardizer` (MAN); DOC, `check_skill_dependencies.py`, `check_readme_counts.py` | N/A | P1: manifest step only |
| S-13 | same tools as S-12 | N/A | P1: manifest step only |
| S-14 | same tools as S-12 | N/A | P1: manifest step only |
| S-15 | same tools as S-12 | N/A | P1: manifest step only |
| S-16 | same tools as S-12 | N/A | P1: manifest step only |
| S-17 | same tools as S-12 | N/A | P1: manifest step only |
| S-18 | same tools as S-12 | N/A | P1: manifest step only |
| S-19 | same tools as S-12 | N/A | P1: manifest step only |
| S-20 | same tools as S-12 | N/A | P1: manifest step only |
| S-21 | same tools as S-12 | N/A | P1: manifest step only |
| S-28 | same tools as S-12 | N/A | P1: manifest step only |
| S-29 | none; `git ls-tree` on the clone of S-11, the plan D5 `rg -c`, DOC | N/A | P1: no packaging skill |
| S-30 | none; DOC | N/A | P1: no packaging skill |
| S-31 | none; DOC, the plan S-31 `rg -c` | N/A | P1: no packaging skill |
| S-34 | none; DOC | N/A | P1: no packaging skill |
| S-32 | OMNI; PY with `tests/test_on_commit.py`; `commit-msg` paired-test gate | N/A | P1: OMNI only |
| S-33 | none; `scripts/quality_audit.py`, `tests/test_ruff_config.py`, the plan S-33 `rg` | N/A | P1: no packaging skill |
| S-22 | none; JSON parse step of `make verify`, `check_readme_counts.py`. Record content is verified only once S-23 exists | N/A | P1: no packaging skill |
| S-23 | none; PY with `tests/test_check_external_skills.py` (created by this unit), `verify_references.py` for the `Makefile` invoker | N/A | P1: no packaging skill |
| S-24 | none; DOC | N/A | P1: no packaging skill |
| S-25 | OMNI; PY with `tests/test_install.py`; `tests/test_installer.sh` | N/A | P1: OMNI only |
| S-35 | OMNI; PY with `tests/test_on_commit.py`; `commit-msg` paired-test gate | N/A | P1: OMNI only |
| S-36 | OMNI; PY with `tests/test_on_commit.py`; `commit-msg` paired-test gate | N/A | P1: OMNI only |
| S-37 | none; PY with `tests/test_telemetry.py` | N/A | P1: no packaging skill |
| S-41 | OMNI; PY with `tests/test_graph_query.py` | N/A | P1: OMNI only |
| S-38 | none; DOC, the plan S-38 `rg -c` | N/A | P1: no packaging skill |
| S-39 | OMNI; PY with `tests/test_session_start.py` | N/A | P1: OMNI only |
| S-40 | OMNI; PY with `tests/test_install.py` | N/A | P1: OMNI only |
| G-01 | none; DOC, `rg -n "claude mcp get" docs/guides/GITHUB_ACCESS_GUIDE.md` | N/A | P1: no packaging skill |
| G-02 | OMNI; PY with `tests/test_install_github_mcp.py` (inode test written first); `commit-msg` paired-test gate | N/A | P1: OMNI only |
| G-03 | OMNI; PY with `tests/test_install_github_mcp.py`; `commit-msg` paired-test gate | N/A | P1: OMNI only |
| G-04 | none; `tests/test_mcp_template.py` (reviewed-copy equality, so the copy changes in the same commit), `rg -n "api.githubcopilot.com" claude/mcp.json` exit 1 | N/A | P1: no packaging skill |
| G-05 | OMNI; PY with `tests/test_merge_json.py` | N/A | P1: OMNI only |
| G-06 | none; DOC | N/A | P1: no packaging skill |
| G-07 | none; DOC | N/A | P1: no packaging skill |
| G-08 | none; PY with `tests/test_release_preflight.py` (created by this unit) | N/A | P1: no packaging skill |
| G-09 | none; YAML parse with `venv_skillopt` PyYAML `6.0.4` (syntax only) and `tests/test_release_workflow.py` (created by this unit). No tool here checks Actions semantics (section 5, gap 1) | N/A | P1: no packaging skill |
| G-11 | OMNI; PY with `tests/test_github_broker.py`, plan `rg -n -e "def push_tag" ...` exit 1 | N/A | P1: OMNI only |
| G-12 | none; DOC | N/A | P1: no packaging skill |
| G-14 | none; DOC. The workflow run itself is first exercised at deployment | N/A | P1: no packaging skill |
| G-15 | none; DOC. No repository tool executes the (b1) listing | N/A | P1: no packaging skill |
| G-16 | none; DOC. `check_github_posture.py` verifies the actor steps only after G-23 (section 5, gap 2) | N/A | P1: no packaging skill |
| G-17 | none; DOC | N/A | P1: no packaging skill |
| G-18 | none; DOC, `scripts/check_model_tiers.py` | N/A | P1: no packaging skill |
| G-19 | none; DOC | N/A | P1: no packaging skill |
| G-21 | OMNI; PY with `tests/test_sync_agents_pin.py`; `commit-msg` paired-test gate | N/A | P1: OMNI only |
| G-23 | OMNI; PY with `tests/test_check_github_posture.py`; `commit-msg` paired-test gate | N/A | P1: OMNI only |
| G-24 | none; DOC | N/A | P1: no packaging skill |
| C-01 | none; DOC | N/A | P1: no packaging skill |
| C-02 | OMNI; PY with `tests/test_detect_drift.py` | N/A | P1: OMNI only |
| C-03 | OMNI; PY with `tests/test_session_state.py` | N/A | P1: OMNI only |
| C-04 | OMNI; PY with `tests/test_branch_sovereignty.py` | N/A | P1: OMNI only |
| C-05 | OMNI; PY with `tests/test_check_gate_log.py`; `commit-msg` paired-test gate | N/A | P1: OMNI only |
| C-06 | OMNI; PY with `tests/test_check_role_artifact.py`; `commit-msg` paired-test gate | N/A | P1: OMNI only |
| C-07 | none; DOC | N/A | P1: no packaging skill |
| C-08 | OMNI; PY with `tests/test_unit_cost.py`; `commit-msg` paired-test gate | N/A | P1: OMNI only |
| C-09 | none; DOC, the plan D1 `rg`, `wc -c agents.md` (run by the main session) | N/A | P1: no packaging skill |
| C-10 | none; DOC, the plan C-10 `rg` | N/A | P1: no packaging skill |
| C-11 | none; DOC, `verify_commands.py`, the plan C-11 `rg` | N/A | P1: no packaging skill |
| C-12 | OMNI; PY with `tests/test_session_start.py`; the plan C-12 `rg` | N/A | P1: OMNI only |

---

## Candidates

Governing decision: `docs/decisions/ADR-0028-forge-trigger.md` (D17). Criterion (a)
was measured over the Work rows of this plan; the "2 of the previous 5 sprints" half
was not measured. Criterion (b) was measured with
`grep -rnoE "rules/[a-z_]+\.md" agents/<profile>.md` for the four assigned profiles.
No A/B of `fresh` tokens was run for any candidate. `PLAN` below stands for
`docs/sprints/062-core-pipeline/IMPLEMENTATION_PLAN.md`.

| Candidate | Units | Criterion (a/b) | Evidence | Decision | Reason |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Change a framework Python script with its paired test | S-03, S-07, S-23, S-25, S-26, S-27, S-32, S-35, S-36, S-37, S-39, S-40, S-41, G-02, G-03, G-05, G-08, G-11, G-21, G-23, C-02, C-03, C-04, C-05, C-06, C-08, C-12 | a | `grep -cE "^. [SGC]-[0-9]+ . .(scripts\|hooks\|tests)/" PLAN` gives 27; `python3 scripts/capability_usage.py`: `implementer_agent` 546 assignments | none | No skill packages it; `ruff`, `quality_audit.py` and pytest are the gates; no A/B |
| Edit a governance or documentation file and run the reference checks | P-02, S-01, S-04, S-05, S-06, S-09, S-10, S-11, S-24, S-29, S-30, S-31, S-34, S-38, G-01, G-06, G-07, G-12, G-14, G-15, G-16, G-17, G-18, G-19, G-24, C-01, C-07, C-09, C-10, C-11 | a, b | `grep -cE -e "^. [PSGC]-[0-9]+ . .docs/" -e "^. [PSGC]-[0-9]+ . .rules/" -e "^. [PSGC]-[0-9]+ . .agents/" -e "^. [PSGC]-[0-9]+ . .workflows/" -e "^. S-09 . .skills/" -e "^. S-10 . .skills/" -e "^. S-3[08] . .commands/" -e "^. C-11 . .commands/" -e "^. S-31 . .NOTICE" PLAN` gives 30; `capability_usage.py`: `doc_orchestrator` 391 assignments. (b) applies to C-09: `orchestrator` does not cite `rules/documentation_standard.md` | none | The two DOC scripts already run in one command each; no A/B |
| Rename or delete a skill directory and regenerate the manifest | S-08, S-12 to S-21, S-28 | a, b | `grep -cE -e "^. S-08 . .skills/" -e "^. S-1[2-9] . .skills/" -e "^. S-2[018] . .skills/" PLAN` gives 12; `skill_architect` cites no `rules/` file while `rules/skills_and_integrations.md` governs the subject; `capability_usage.py`: `skill_architect` 77 assignments | none | `mass-standardizer` covers the regeneration step only; the rename or delete is one `git` command; no A/B |
| Verify external skill provenance and integrity | S-11, S-22, S-23 | a, b | `grep -cE -e "^. S-11 . .docs/" -e "^. S-22 . .config/" -e "^. S-23 . .scripts/" PLAN` gives 3; neither `skill_architect` nor `implementer_agent` cites `rules/skills_and_integrations.md` | none | S-23 delivers the deterministic part as a script called by `make verify`; a skill would duplicate it; no A/B |
| Retire framework-shipped values from host settings | S-03, G-05 | a | `grep -cE "^. [SG]-[0-9]+ . .scripts/merge_json.py" PLAN` gives 2 | none | The operation lives in `scripts/merge_json.py` and its test; no A/B |
| Edit a shipped JSON or CI template | P-01, S-02, S-22, S-33, G-04, G-09 | a, b | `grep -cE -e "^. [PSG]-[0-9]+ . .config/" -e "^. [PSG]-[0-9]+ . .claude/" -e "^. [PSG]-[0-9]+ . .[.]github/" PLAN` gives 6; `implementer_agent` does not cite `rules/project_topology.md` | none | No skill packages it; no A/B |

---

## 3. Skills used

| Skill | Why |
| :--- | :--- |
| `omni-context-minimizer` | Skeleton of the Python targets over 200 lines (`agents.md §2 ast_skeleton`): S-03, S-07, S-25, S-32, S-35, S-36, S-39, S-40, S-41, G-02, G-03, G-05, G-11, G-21, G-23, C-02, C-03, C-04, C-05, C-06, C-08. It parses code, so it is not assigned to Markdown or JSON targets |
| `mass-standardizer` | Only `generate_manifest.py`, for S-08, S-12 to S-21 and S-28. `mass_standardizer.py` is not assigned: it creates missing files, which no unit asks for |

## 4. Skills considered and rejected

| Candidate | Why rejected |
| :--- | :--- |
| `python-quality-auditor` | Exit 1 at base on the 11 existing script subjects (Mypy, Bandit and Radon findings; Ruff passes), so its exit code cannot judge a unit. `ruff check` and `quality_audit.py` are used instead |
| `env-shielding-auditor` | On `.` it exits 1 at base with 615 reported leaks, the listed ones in test files and `memory_index.json`; on a file in a directory without `.gitignore` it exits 1 with no leak (`.github/workflows/ci.yml`). The `pre-commit` hook does the secret check |
| `token-saver-auditor` | Audits the plan (`audit_plan.py --current-sprint`, exit 0); it judges no unit. `make verify` runs it |
| `graphify` | Structural questions go to `scripts/graph_query.py` (`agents.md §2 graph_sovereignty`); no unit needs a graph as output |
| `mcp-registry` | Routes MCP servers to subagents through its own `registry.json`; G-04 edits the shipped template, which it does not check |
| `skill-creator`, `skills-samples-3rd` | No skill is created this sprint |
| `sprint-architect` | S-10 edits it; it is the subject, not a tool |
| `readme-standardizer` | Generates project READMEs; S-09 is a one-example edit of `skills/README.md` |
| `topology-monitor`, `slash-commander` | Already run inside `make verify`; no unit changes their subjects |
| `compliance-checker`, `contract-writer`, `topology-scaffolder`, `skillopt`, `js-standardizer` | No unit performs their operation (telemetry amendments, API contracts, `docs/` scaffolding, prompt optimization, JS or TS) |
| `django-expert-3rd`, `django-patterns-3rd`, `django-security-3rd`, `django-tdd-3rd`, `django-verification-3rd` | No unit touches Django code; S-11 measures their provenance |
| `autoskills-3rd` | Deleted by S-08; not run (section 1) |
| `accessibility`, `frontend-design`, `nodejs-backend-patterns`, `nodejs-best-practices`, `seo`, `tailwind-css-patterns`, `typescript-advanced-types`, `vercel-composition-patterns`, `vercel-react-best-practices`, `vite` | Under review in S-12 to S-21: subjects of those units, assigned to none |

## 5. Gaps

Measured on the plan at `725a6505`. The plan amendment that followed closes gaps 2 to 9
(units G-23 and S-24, and rows D5, S-11, S-12, G-05, G-16 and the shared-file list). Gap 1
stays open: the test reads the YAML and does not run Actions.

| # | Units | Gap |
| :--- | :--- | :--- |
| 1 | G-09 | `actionlint` is not installed and no test covers a workflow file. Only YAML syntax is checkable before merge; the behaviour is first exercised at deployment (plan D12, abort criterion 2) |
| 2 | P-02 (A1), G-16 | `scripts/check_github_posture.py` requires `bypass_actors` to be `[]` in every ruleset, while `workflows/repository_hardening_workflow.md` Phase 8 expects one `Integration` actor on `version-tags-create`. It cannot verify the actor changes; the verification is the saved ruleset read compared by the human or the agent |
| 3 | S-08, S-12 to S-23, G-08 | `README.md` declares 34 skills, 71 scripts and 14 config files, and `check_readme_counts.py` is a step of `make verify`. No plan unit names `README.md` |
| 4 | S-12 to S-21 | `generate_manifest.py` carries `category` and `tags` over by directory path, so a rename to `-3rd` resets them to `Uncategorized` and `[]` unless the path of the manifest entry is changed before regenerating |
| 5 | S-11 to S-21 | `NOTICE.md` and `docs/audits/THIRD_PARTY_PROVENANCE_REGISTER.md` name several of the reviewed directories by path, and no plan unit edits either file |
| 6 | S-11 | `NOTICE.md` names a source repository for `vite`, `seo` and `accessibility` only among the ten; for the other seven no source URL was found in `NOTICE.md` or in their `SKILL.md`. `skill_architect` has no web search tool |
| 7 | S-11 | `skills/skill-creator` is listed as vendored in `NOTICE.md`, carries no `-3rd` suffix, and is in neither group of plan row S-11 |
| 8 | G-05 | `_retire_mcp_servers` in `scripts/merge_json.py` compares `command` and `args`; a server declared by `url` needs new code |
| 9 | G-16 | `workflows/repository_hardening_workflow.md` line 167 describes agent merges through the broker's `merge_pr`; the G-16 row adds the D11 refusal to that paragraph |
