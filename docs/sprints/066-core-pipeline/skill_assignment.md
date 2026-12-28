# Skill Assignment — Sprint 066 (open-s0-and-gate-defects)

Source: `docs/sprints/066-core-pipeline/IMPLEMENTATION_PLAN.md`.
Phase 4.2 of `workflows/pipeline_workflow.md`. Drafted from
`docs/standards/templates/SKILL_ASSIGNMENT_TEMPLATE.md`.

Mode: **claude-code**, `delegation_mode: native`.

After writing this file, run:
`python3 scripts/check_forge_ladder.py --sprint-dir docs/sprints/066-core-pipeline`
(exit `2` rejects an empty forge destination or submodule contamination).

---

## 1. Priority ladder (record every rung)

`rules/skills_and_integrations.md §1` (`ADR-0039`). Only the local catalogue was
searched.

| Rung | Source | Result | Evidence |
| :--- | :--- | :--- | :--- |
| P1 | `skills/manifest_skills.json` | searched; one skill used, for reading Python targets (section 3) | `python3 skills/mass-standardizer/scripts/generate_manifest.py --check` exit 0, `Manifest up to date: 31 skills.` Names and the first 140 characters of each description were read |
| P2 | Three-File Standard at Destination | not reached | Every Candidates row is `none` |

---

## 2. Per-unit tool resolution

| Set | Commands | What it proves | What it does not prove |
| :--- | :--- | :--- | :--- |
| DOC | `python3 scripts/verify_references.py`, `python3 scripts/check_absolute_paths.py`, `python3 scripts/check_host_terms.py` | References and mechanism invokers resolve; no absolute path; no listed host term | That the prose matches the plan decision |
| PY | `venv_skillopt/bin/python -m ruff check .`, `venv_skillopt/bin/python scripts/quality_audit.py .`, the named test under `venv_skillopt/bin/python -m pytest -q -p no:cacheprovider`, and for a `fix(` commit `python3 scripts/check_fix_reproduces.py --range <parent>..HEAD` | Lint, function length and nesting, the behaviour the test asserts, and that the `Repro:` test fails on the parent | Behaviour the test does not assert |
| OMNI | `python3 skills/omni-context-minimizer/scripts/omni_minimizer.py <target>` | Lists the imports and declarations of a target longer than 200 lines | Nothing about correctness |

`wc -l` gives more than 200 lines for every existing Python subject measured for
this file except `hooks/on_push.py` (60 lines). Before editing a symbol,
`implementer_agent` also runs `python3 scripts/graph_query.py callers|callees`
(its `blast_radius` row). The graph is rebuilt with
`venv_skillopt/bin/python -I scripts/graph_update.py`. The whole suite is the
first command of the plan table `Verification`, and `make verify`.

| Unit | Skill / tool | Destination | P1–P2 trail |
| :--- | :--- | :--- | :--- |
| S-01 | OMNI; PY with `tests/test_on_commit.py`, run with the forced delay of plan `Tests` | N/A | P1: OMNI for reading only |
| S-02 | OMNI on `hooks/on_commit.py`; PY with `tests/test_git_data.py` (new); cases from the prototype of `docs/sprints/063-core-pipeline/COMMIT_HOOK_ISOLATION_DRAFT.md` | N/A | P1: OMNI for reading only |
| S-03 | OMNI; PY with `tests/test_on_commit.py`, `tests/test_hook_writes.py`, `tests/test_template_sandbox.py` | N/A | P1: OMNI for reading only |
| S-04 | OMNI; PY with `tests/test_check_remediation_chain.py`; `python3 scripts/check_remediation_chain.py --range <base>..HEAD` | N/A | P1: OMNI for reading only |
| S-05 | OMNI; PY with `tests/test_submodule_purity.py`, `tests/test_hook_writes.py` | N/A | P1: OMNI for reading only |
| S-06 | none; PY with `tests/test_on_push.py` | N/A | P1: no packaging skill |
| S-07 | OMNI; PY with `tests/test_on_commit.py` | N/A | P1: OMNI for reading only |
| S-08 | OMNI; PY with `tests/test_on_commit.py`; abort criterion 2 of the plan: run the new form over `git ls-files` before the commit | N/A | P1: OMNI for reading only |
| S-09 | OMNI; PY with `tests/test_on_commit.py`; `git show 4860e3c9` | N/A | P1: OMNI for reading only |
| S-10 | OMNI; PY with `tests/test_on_commit.py`; `git show c8e8bfc4` | N/A | P1: OMNI for reading only |
| S-11 | OMNI; PY with `tests/test_upstream_outbox.py` | N/A | P1: OMNI for reading only |
| S-12 | none; PY with `tests/test_state_mirror.py` | N/A | P1: no packaging skill |
| S-13 | none; PY with `tests/test_on_push.py` | N/A | P1: no packaging skill |
| S-15 | OMNI; PY with `tests/test_on_commit.py` | N/A | P1: OMNI for reading only |
| S-16 | none; PY with `tests/test_code_craft_gates.py` | N/A | P1: no packaging skill |
| S-17 | OMNI; PY with `tests/test_on_commit.py` | N/A | P1: OMNI for reading only |
| S-18 | OMNI; PY with `tests/test_on_commit.py` | N/A | P1: OMNI for reading only |
| S-19 | OMNI; PY with `tests/test_upstream_outbox.py` | N/A | P1: OMNI for reading only |
| S-20 | OMNI; PY with `tests/test_on_commit.py` | N/A | P1: OMNI for reading only |
| S-21 | `git revert` of `6ea50607`; PY with `tests/test_on_commit.py` | N/A | P1: no packaging skill |
| S-22 | `git revert` of `e0e8be14`; PY with `tests/test_on_commit.py` | N/A | P1: no packaging skill |
| S-23 | `git revert` of `23dfa3cd`; PY with `tests/test_on_commit.py`, `tests/test_code_craft_gates.py`, `tests/test_upstream_outbox.py` | N/A | P1: no packaging skill |
| S-24 | none; PY with `tests/test_on_commit.py`, also run on the hook of `157166cf` | N/A | P1: no packaging skill |
| S-25 | none; PY with `tests/test_git_data.py` | N/A | P1: no packaging skill |
| I-01 | OMNI on `scripts/install.py`; DOC; the call list of `tests/test_hook_writes.py`; requirement 1 of `docs/sprints/063-core-pipeline/INSTALLER_LINK_WRITES_DRAFT.md` | N/A | P1: OMNI for reading only |
| I-02 | OMNI; PY with `tests/test_safe_write.py`, `tests/test_hook_writes.py` | N/A | P1: OMNI for reading only |
| I-03 | OMNI; PY with `tests/test_install_links.py` (new), `tests/test_install.py`, `tests/test_install_nucleus_sandbox.py`, `tests/test_install_permission.py`, `tests/test_install_with_env_render.py`, `tests/test_hook_writes.py` | N/A | P1: OMNI for reading only |
| I-04 | OMNI; same commands as I-03 | N/A | P1: OMNI for reading only |
| I-05 | OMNI; same commands as I-03 | N/A | P1: OMNI for reading only |
| I-06 | OMNI; PY with `tests/test_install.py`, `tests/test_hook_writes.py` | N/A | P1: OMNI for reading only |
| I-07 | OMNI; PY with `tests/test_install.py`; the `PYTHONPATH` run of plan `Tests` | N/A | P1: OMNI for reading only |
| I-10 | OMNI; PY with `tests/test_install_links.py`, `tests/test_install.py` | N/A | P1: OMNI for reading only |
| I-08 | OMNI; PY with `tests/test_session_protocol.py` | N/A | P1: OMNI for reading only |
| B-01 | OMNI; PY with `tests/test_session_protocol.py`; the `PYTHONPATH` run of plan `Tests` | N/A | P1: OMNI for reading only |
| B-02 | OMNI; PY with `tests/test_session_protocol.py` | N/A | P1: OMNI for reading only |
| B-03 | OMNI; PY with `tests/test_bridge_state.py`, `tests/test_session_start.py` | N/A | P1: OMNI for reading only |
| B-04 | OMNI; PY with `tests/test_loop_guard.py`; the `PYTHONPATH` run of plan `Tests` | N/A | P1: OMNI for reading only |
| B-05 | OMNI; PY with `tests/test_cursor_adapter.py`; the `PYTHONPATH` run of plan `Tests` | N/A | P1: OMNI for reading only |
| B-06 | OMNI; PY with `tests/test_session_probe.py`; `grep -n "graphify update \." scripts/session_probe.py` | N/A | P1: OMNI for reading only |
| B-07 | none; DOC, `python3 scripts/map_workflows.py`, then `python3 scripts/map_workflows.py --check` (run by the lead session, section 5) | N/A | P1: no packaging skill |
| B-08 | OMNI; PY with `tests/test_check_graph_usage.py` | N/A | P1: OMNI for reading only |
| B-09 | none; DOC; the field names saved by human step H2 | N/A | P1: no packaging skill |
| B-10 | none; DOC | N/A | P1: no packaging skill |
| B-11 | OMNI; PY with `tests/test_graph_first_guard.py`; `docs/sprints/066-core-pipeline/HOOK_PAYLOAD_RECORD.md` (B-09) | N/A | P1: OMNI for reading only |
| B-12 | OMNI on the hook modules; a measurement script in throwaway repositories, run by `implementer_agent`; DOC; the module list and call list of `tests/test_hook_writes.py` | N/A | P1: OMNI for reading only |
| B-13 | OMNI; PY with `tests/test_check_task_scope.py` | N/A | P1: OMNI for reading only |
| B-14 | OMNI; PY with `tests/test_check_gate_log.py` | N/A | P1: OMNI for reading only |
| B-15 | OMNI; PY with `tests/test_check_fix_reproduces.py` | N/A | P1: OMNI for reading only |
| B-16 | none; DOC | N/A | P1: no packaging skill |
| B-17 | OMNI; PY with `tests/test_check_sprint_refs.py` | N/A | P1: OMNI for reading only |
| B-18 | none; DOC; `scripts/map_workflows.py` run by the main session | N/A | P1: no packaging skill |
| B-19 | none; DOC | N/A | P1: no packaging skill |

---

## Candidates

Governing decision: `docs/decisions/ADR-0028-forge-trigger.md` (D17). `PLAN` stands
for `docs/sprints/066-core-pipeline/IMPLEMENTATION_PLAN.md`. A count over an
earlier plan is matching lines, not distinct units. No A/B of `fresh` tokens was
run for any candidate. `python3 scripts/capability_usage.py` (exit 0, 663
transcript files) reports the assignment totals `implementer_agent` 575,
`doc_orchestrator` 412, `rule_validator` 81, `orchestrator` 60.

| Candidate | Units | Criterion (a/b) | Evidence | Decision | Reason |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Change a framework Python file with its paired test | S-01 to S-13, S-15 to S-25, I-02 to I-08, I-10, B-01 to B-06, B-08, B-11, B-13 to B-15, B-17 | a, b | `grep -cE -e '^. [SIB]-[0-9]+ . .hooks/' -e '^. [SIB]-[0-9]+ . .scripts/' -e '^. [SIB]-[0-9]+ . .tests/' PLAN` gives 44; `grep -c 'rules/project_topology' agents/implementer_agent.md` gives 0 | none | No skill packages it; `ruff`, `quality_audit.py` and pytest are the gates |
| Reproduce a planted-file, hostile-repository or link defect as a test | S-02, S-03, S-05, S-06, I-02 to I-05 | a | `grep -cE -e '^. S-0[2356] ' -e '^. I-0[2-5] ' PLAN` gives 8 | none | pytest with `tmp_path` runs it; no description in the manifest names building a hostile repository |
| Query git through an isolated git directory | S-02, S-03, S-05 | a | `grep -cE '^. S-0[235] ' PLAN` gives 3 | none | `hooks/git_data.py`, the subject of S-02, is what packages it |
| Replace a direct write or link with a `hooks/safe_write.py` call | I-02 to I-05 | a | `grep -cE '^. I-0[2-5] ' PLAN` gives 4 | none | The module of I-02 packages it; `tests/test_hook_writes.py` checks it |
| Put the framework module before the host module at import | I-07, B-01, B-04, B-05 | a | `grep -cE -e '^. I-07 ' -e '^. B-0[145] ' PLAN` gives 4 | none | A change of a few lines checked by the `PYTHONPATH` run of plan `Tests`; no skill packages it |
| Extend a detection form of the commit hook against the tracked files | S-07 to S-10 | a | `grep -cE -e '^. S-0[789] ' -e '^. S-10 ' PLAN` gives 4 | none | No skill packages it; `env-shielding-auditor` holds its own patterns and runs nothing of `hooks/on_commit.py` (section 4) |
| Write or edit a record or governance document and run the reference checks | I-01, B-07, B-09, B-10 | a | `grep -cE -e '^. I-01 ' -e '^. B-0[79] ' -e '^. B-10 ' PLAN` gives 4; `grep -c 'rules/documentation_standard' agents/doc_orchestrator.md` gives 1 | none | The DOC checks are one command each; no skill edits these documents |

---

## 3. Skills used

| Skill | Why |
| :--- | :--- |
| `omni-context-minimizer` | Declarations of the Python targets over 200 lines (`agents.md §2 ast_skeleton`). Exit 0 on `hooks/on_commit.py`: 1848 lines reduced to 83 lines of imports and declarations. It parses code, so it is not assigned to Markdown targets |

## 4. Skills considered and rejected

| Candidate | Why rejected |
| :--- | :--- |
| `python-quality-auditor` | `venv_skillopt/bin/python -B skills/python-quality-auditor/scripts/python_quality_auditor.py scripts/install.py` exits 1 at this base (Mypy and Bandit FAIL; Ruff and Radon PASS), so its exit code cannot judge a unit. Its `SKILL.md` states no procedure |
| `env-shielding-auditor` | Its `SKILL.md` states no procedure. Its script scans with its own `SECRET_PATTERNS`, not the functions S-07 and S-08 change |
| `token-saver-auditor` | Audits the plan, not a unit |
| `graphify` | Structural questions go to `scripts/graph_query.py` (`agents.md §2 graph_sovereignty`); no unit delivers a graph |
| `compliance-checker` | Its two commands count telemetry errors and append clauses to `agents.md`; no unit does either |
| `topology-monitor` | Its `SKILL.md` states no procedure; no unit audits legacy code |
| `mass-standardizer` | No unit changes `skills/`; only its `--check` was run, for section 1 |
| `mcp-registry`, `readme-standardizer`, `topology-scaffolder`, `slash-commander`, `sprint-architect`, `contract-writer`, `skill-creator`, `skillopt`, `js-standardizer` | Judged from the manifest description only: no unit performs their operation |
| The Django, frontend and Node.js skills of the manifest | No unit touches Django, frontend or Node.js code |

## 5. Gaps

| # | Units | Gap |
| :--- | :--- | :--- |
| 1 | B-07 | The `bash_scope` row of `agents/doc_orchestrator.md` allows `graph_query.py` and `git ls-files` only, so the assignee cannot run `scripts/map_workflows.py`. The lead session runs both commands |
| 2 | I-03 to I-05 | `tests/test_install_links.py` does not exist at this base; the plan writes `paired tests/test_install_links.py` and does not say which unit creates it. Resolved in the plan after Phase 4.2: I-03 creates it |
| 3 | S-07, S-08 | The comments of `skills/env-shielding-auditor/scripts/env_shielding_auditor.py` state that it agrees with `hooks/on_commit.py` on build file names. No Work row of the plan names that script, so the forms of D5 reach the hook and not the auditor. Recorded as KI-066-4 |
| 4 | none | `python-quality-auditor`, `env-shielding-auditor` and `topology-monitor` have a `SKILL.md` whose `Procedures` section holds the two unfilled items `Define step-by-step logic here` and `Document I/O contracts`. No unit of this plan changes them |
