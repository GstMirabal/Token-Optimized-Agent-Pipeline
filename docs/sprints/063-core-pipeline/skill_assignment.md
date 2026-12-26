# Skill Assignment — Sprint 063 (host-findings-and-harness-policy)

Source: `docs/sprints/063-core-pipeline/IMPLEMENTATION_PLAN.md`.
Phase 4.2 of `workflows/pipeline_workflow.md`. Drafted from
`docs/standards/templates/SKILL_ASSIGNMENT_TEMPLATE.md`.

Mode: **claude_code**, `delegation_mode: native`.

After writing this file, run:
`python3 scripts/check_forge_ladder.py --sprint-dir docs/sprints/063-core-pipeline`
(exit `2` rejects an empty forge destination or submodule contamination).

---

## 1. Priority ladder (record every rung)

`rules/skills_and_integrations.md §1` (`ADR-0039`). Only the local catalogue was
searched.

| Rung | Source | Result | Evidence |
| :--- | :--- | :--- | :--- |
| P1 | `skills/manifest_skills.json` | searched; one skill used, for reading Python targets (section 3) | `python3 skills/mass-standardizer/scripts/generate_manifest.py --check` exit 0, `Manifest up to date: 31 skills.` The entries were read in full |
| P2 | Three-File Standard at Destination | not reached | Every Candidates row is `none` |

---

## 2. Per-unit tool resolution

| Set | Commands | What it proves | What it does not prove |
| :--- | :--- | :--- | :--- |
| DOC | `python3 scripts/verify_references.py`, `python3 scripts/check_absolute_paths.py` | References and mechanism invokers resolve; no absolute path | That the prose matches the plan decision |
| PY | `venv_skillopt/bin/python -m ruff check .`, `venv_skillopt/bin/python scripts/quality_audit.py .`, and the named test under `venv_skillopt/bin/python -m pytest -q` | Lint, function length and nesting, the behaviour the test asserts | Behaviour the test does not assert |
| OMNI | `python3 skills/omni-context-minimizer/scripts/omni_minimizer.py <target>` | Lists the declarations of a target longer than 200 lines | Nothing about correctness |

`wc -l` gives more than 200 lines for each Python subject of this plan, so OMNI
applies to all of them. Before editing a symbol, `implementer_agent` also runs
`python3 scripts/graph_query.py callers|callees` (its `blast_radius` row). The
whole suite is `make verify`.

| Unit | Skill / tool | Destination | P1–P2 trail |
| :--- | :--- | :--- | :--- |
| N-01 | none; `git cherry-pick 492950ee`, later `git cherry-pick d023f3e9`; `python3 scripts/check_sprint_refs.py --sprint-dir docs/sprints/062-core-pipeline` | N/A | P1: no packaging skill |
| N-02 | none; `git cherry-pick 770c83f8`; `python3 scripts/verify_references.py` | N/A | P1: no packaging skill |
| S-09 | none; PY with `tests/test_host_git.py` | N/A | P1: no packaging skill |
| S-01 | OMNI; PY with `tests/test_install.py` | N/A | P1: OMNI for reading only |
| S-02 | OMNI; PY with `tests/test_on_commit.py` | N/A | P1: OMNI for reading only |
| S-03 | OMNI; PY with `tests/test_safe_write.py` | N/A | P1: OMNI for reading only |
| S-08 | OMNI; PY with `tests/test_install.py` and `tests/test_hook_writes.py` | N/A | P1: OMNI for reading only |
| S-04 | OMNI; PY with `tests/test_cursor_adapter.py`; plan `rg -n "write_text"` of D3 | N/A | P1: OMNI for reading only |
| S-05 | OMNI; PY with `tests/test_session_start.py`; plan `rg -n "write_text"` of D3 | N/A | P1: OMNI for reading only |
| S-06 | OMNI; PY with `tests/test_loop_guard.py`; plan `rg -n "write_text"` of D3 | N/A | P1: OMNI for reading only |
| S-07 | none; DOC. The sandbox measurement is a session the human launches; `scripts/sandbox_probe.py` covers M7, M9, A1 and B2 only | N/A | P1: no packaging skill |
| H-01 | OMNI; PY with `tests/test_session_probe.py` | N/A | P1: OMNI for reading only |
| H-02 | none; DOC | N/A | P1: no packaging skill |
| H-03 | OMNI; PY with `tests/test_check_graph_usage.py` | N/A | P1: OMNI for reading only |
| H-04 | OMNI; PY with `tests/test_session_state.py` | N/A | P1: OMNI for reading only |
| H-05 | none; DOC, `python3 scripts/check_host_terms.py` (`RA-15`) | N/A | P1: no packaging skill |
| H-06 | OMNI; PY with `tests/test_upstream_intake.py` | N/A | P1: OMNI for reading only |
| H-07 | none; DOC, `python3 scripts/map_workflows.py` | N/A | P1: no packaging skill |
| I-01 | OMNI; PY with `tests/test_install.py` | N/A | P1: OMNI for reading only |
| I-02 | OMNI; PY with `tests/test_install.py` | N/A | P1: OMNI for reading only |
| I-03 | OMNI; PY with `tests/test_check_remediation_chain.py` | N/A | P1: OMNI for reading only |
| I-04 | OMNI; PY with `tests/test_graph_first_guard.py` | N/A | P1: OMNI for reading only |
| I-05 | OMNI; PY with `tests/test_on_commit.py` | N/A | P1: OMNI for reading only |
| I-06 | OMNI; PY with `tests/test_on_commit.py` | N/A | P1: OMNI for reading only |
| I-07 | none; DOC, `python3 scripts/map_workflows.py`, then `python3 scripts/map_workflows.py --check` | N/A | P1: no packaging skill |
| P-01 | none; DOC | N/A | P1: no packaging skill |
| P-02 | none; `shasum -a 256` on the downloaded checksums file, `venv_skillopt/bin/python -m pytest -q tests/test_install_github_mcp.py tests/test_mcp_template.py` (section 5, gaps 1 and 2) | N/A | P1: no packaging skill |
| P-03 | none; `python3 scripts/check_model_tiers.py`. The alias measurement is a dispatch by the main session | N/A | P1: no packaging skill |
| P-04 | none; DOC | N/A | P1: no packaging skill |
| P-05 | none; DOC, `wc -c agents.md`, `venv_skillopt/bin/python -m pytest -q tests/test_cursor_phase1.py`, plan `rg -n "SwitchMode" agents.md` | N/A | P1: no packaging skill |
| P-06 | OMNI; PY with `tests/test_verify_references.py`; `python3 scripts/verify_references.py` | N/A | P1: OMNI for reading only |
| P-07 | none; DOC, `rg -n "v2\.3\.0" docs/architecture/GITHUB_ACCESS_BLUEPRINT.md` | N/A | P1: no packaging skill |
| P-08 | none; DOC, `rg -n "v2\.3\.0" docs/guides/GITHUB_ACCESS_GUIDE.md` | N/A | P1: no packaging skill |
| P-09 | none; DOC, `rg -n "v2\.3\.0" workflows/repository_hardening_workflow.md`; `python3 scripts/map_workflows.py` | N/A | P1: no packaging skill |
| A-01 | none; DOC, `command -v codex cursor cursor-agent`. Judgment on each matrix cell stays with the writer and Gate 1 | N/A | P1: no packaging skill |
| A-02 | none; DOC | N/A | P1: no packaging skill |
| C-01 | none; DOC | N/A | P1: no packaging skill |
| C-02 | none; DOC, `python3 scripts/check_sprint_refs.py --sprint-dir docs/sprints/062-core-pipeline` | N/A | P1: no packaging skill |

---

## Candidates

Governing decision: `docs/decisions/ADR-0028-forge-trigger.md` (D17). `PLAN` stands
for `docs/sprints/063-core-pipeline/IMPLEMENTATION_PLAN.md`; `PREV` stands for
`docs/sprints/05[89]-core-pipeline/IMPLEMENTATION_PLAN.md docs/sprints/06[012]-core-pipeline/IMPLEMENTATION_PLAN.md`.
A `PREV` count is matching lines, not distinct units. No A/B of `fresh` tokens was
run for any candidate. `python3 scripts/capability_usage.py` (exit 0, 596 transcript
files) reports the assignment totals `implementer_agent` 575, `doc_orchestrator` 407,
`rule_validator` 81, `orchestrator` 60, `git_sync_agent` 3.

| Candidate | Units | Criterion (a/b) | Evidence | Decision | Reason |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Change a framework Python script with its paired test | S-01 to S-06, H-01, H-03, H-04, H-06, I-01 to I-06, P-06 | a, b | `grep -cE '^. [A-Z]-[0-9]+ . .(scripts\|hooks\|tests)/' PLAN` gives 17; `grep -c 'rules/project_topology' agents/implementer_agent.md` gives 0 | none | No skill packages it; `ruff`, `quality_audit.py` and pytest are the gates |
| Reproduce a planted-file or symlink defect as a test | S-01 to S-06 | a | `grep -cE '^. S-0[1-6] .*(tests/test_\|safe_write)' PLAN` gives 6 | none | pytest with `tmp_path` runs it; no skill in the manifest builds a hostile repository |
| Replace a direct write or delete with `hooks/safe_write.py` | S-04, S-05, S-06 | a | `grep -cE '^. S-0[4-6] .*safe_write' PLAN` gives 3 | none | The module of S-03 is what packages it; the plan D3 `rg` checks it |
| Edit a governance or documentation file and run the reference checks | S-07, H-02, H-05, I-07, P-01, P-04, P-05, A-01, A-02, C-01, C-02 | a, b | `grep -cE '^. [SHIPAC]-[0-9]+ . .(docs\|rules\|workflows\|agents)(/\|\.md)' PLAN` gives 11; `grep -c -e 'rules/loop_governance' -e 'rules/token_economy' agents/doc_orchestrator.md` gives 0 (I-07); `grep -c 'rules/documentation_standard' agents/rule_validator.md agents/orchestrator.md` gives 0 and 0 (P-04, C-01, C-02) | none | The DOC checks are one command each; no skill edits governance text |
| Write an ADR from the template | P-01, A-02 | a | `grep -c 'docs/decisions/ADR-' PREV` gives 0, 13, 29, 3, 4 for Sprints 058 to 062 | none | `docs/standards/templates/ADR_TEMPLATE.md` is the package; no skill |
| Bring the deployment record commits of `deploy-notes/` into the sprint branch | N-01, N-02 | a, b | `grep -c 'deploy-notes' PREV` gives 0, 0, 4, 1, 2; `grep -c 'rules/documentation_standard' agents/git_sync_agent.md` gives 0 | none | One `git cherry-pick` per commit; no skill |
| Record verdicts for host findings | H-05 | a | `grep -c 'UPSTREAM_FINDINGS_FROM_HOSTS' PREV` gives 5, 7, 1, 0, 0 | none | No skill packages triage; the verdict is agent judgment |
| Change a pinned external value in `config/` after measuring it | P-02, P-03 | a, b | `grep -cE 'config/(github_mcp\|model_tiers)\.json' PREV` gives 0, 2, 5, 7, 2; `grep -c 'rules/token_economy' agents/implementer_agent.md` gives 0 (P-03) | none | No skill packages it; `scripts/check_model_tiers.py` and the installer tests check the result |

---

## 3. Skills used

| Skill | Why |
| :--- | :--- |
| `omni-context-minimizer` | Declarations of the Python targets over 200 lines (`agents.md §2 ast_skeleton`): S-01 to S-06, H-01, H-03, H-04, H-06, I-01 to I-06, P-06. Exit 0 on `scripts/loop_guard.py`. It parses code, so it is not assigned to Markdown or JSON targets |

## 4. Skills considered and rejected

| Candidate | Why rejected |
| :--- | :--- |
| `python-quality-auditor` | `venv_skillopt/bin/python skills/python-quality-auditor/scripts/python_quality_auditor.py scripts/install.py` exits 1 (Mypy and Bandit FAIL; Ruff and Radon PASS), so its exit code cannot judge a unit |
| `env-shielding-auditor` | Its `SKILL.md` states no procedure; the `pre-commit` hook (`hooks/on_commit.py`) does the secret check on each unit commit |
| `token-saver-auditor` | Audits the plan, not a unit; `make verify` runs it. `audit_plan.py` exits 0 on this plan |
| `graphify` | Structural questions go to `scripts/graph_query.py` (`agents.md §2 graph_sovereignty`); no unit needs a graph as output |
| `mass-standardizer` | No unit changes `skills/`; only its `--check` was run, for section 1 |
| `mcp-registry` | Routes MCP servers to subagents through its own `registry.json`; P-02 changes `config/github_mcp.json` |
| `compliance-checker` | Counts telemetry errors and appends clauses to `agents.md`; P-05 removes text by decision D10 |
| `readme-standardizer`, `topology-monitor`, `topology-scaffolder`, `slash-commander`, `sprint-architect` | No unit generates a README, audits legacy code, scaffolds `docs/`, or changes commands |
| `contract-writer`, `skill-creator`, `skillopt`, `js-standardizer` | No unit performs their operation (API contracts, skill authoring, prompt optimization, JS or TS) |
| The Django, frontend and Node.js skills of the manifest | No unit touches Django, frontend or Node.js code |

## 5. Gaps

| # | Units | Gap |
| :--- | :--- | :--- |
| 1 | P-02 | `v2.3.0` is also written in `docs/architecture/GITHUB_ACCESS_BLUEPRINT.md` (lines 16, 21, 61, 118) and `docs/guides/GITHUB_ACCESS_GUIDE.md` (line 107). No Work row and no Documentary impact row of the plan names either file |
| 2 | P-02 | The plan states no command that lists the tools of the new binary; the check of the `tools` list is a measurement of the main session |
| 3 | P-05 | `tests/test_cursor_phase1.py` requires `RA-18` and `CURSOR_PHASE1_NO_PLAN_MODE` in `agents.md`, while the plan `rg` requires `SwitchMode` to be absent. The dispatch of P-05 must carry both conditions |
