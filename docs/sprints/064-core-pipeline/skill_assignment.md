# Skill Assignment — Sprint 064 (host-findings-and-return-circuit)

Source: `docs/sprints/064-core-pipeline/IMPLEMENTATION_PLAN.md`.
Phase 4.2 of `workflows/pipeline_workflow.md`. Drafted from
`docs/standards/templates/SKILL_ASSIGNMENT_TEMPLATE.md`.

Mode: **claude-code**, `delegation_mode: native`.

After writing this file, run:
`python3 scripts/check_forge_ladder.py --sprint-dir docs/sprints/064-core-pipeline`
(exit `2` rejects an empty forge destination or submodule contamination).

---

## 1. Priority ladder (record every rung)

`rules/skills_and_integrations.md §1` (`ADR-0039`). Only the local catalogue was
searched.

| Rung | Source | Result | Evidence |
| :--- | :--- | :--- | :--- |
| P1 | `skills/manifest_skills.json` | searched; one skill used, for reading Python targets (section 3) | `python3 skills/mass-standardizer/scripts/generate_manifest.py --check` printed `Manifest up to date: 31 skills.`; the `name` and `description` lines of the manifest were read |
| P2 | Three-File Standard at Destination | not reached | Every Candidates row is `none` |

---

## 2. Per-unit tool resolution

| Set | Commands | What it proves | What it does not prove |
| :--- | :--- | :--- | :--- |
| DOC | `python3 scripts/verify_references.py`, `python3 scripts/check_absolute_paths.py`, `python3 scripts/check_host_terms.py` | References and mechanism invokers resolve; no absolute path; no listed host term | That the prose matches the plan decision |
| PY | `venv_skillopt/bin/python -m ruff check .`, `venv_skillopt/bin/python scripts/quality_audit.py .`, the paired test under `venv_skillopt/bin/python -m pytest -q -p no:cacheprovider`, and for a `fix(` commit `python3 scripts/check_fix_reproduces.py --range <parent>..HEAD` | Lint, function length and nesting, the behaviour the test asserts, and that the `Repro:` test fails on the parent | Behaviour the test does not assert |
| OMNI | `python3 skills/omni-context-minimizer/scripts/omni_minimizer.py <target>` | Lists the imports and declarations of a Python target longer than 200 lines | Nothing about correctness |

`wc -l` gives more than 200 lines for every Python subject of this plan except
`scripts/_repro_grammar.py` (131 lines). The paired tests named by the plan exist
at this base. `config/gate_commands.json` does not exist yet; G-05 creates it.

| Unit | Skill / tool | Destination | P1–P2 trail |
| :--- | :--- | :--- | :--- |
| R-01 | none; DOC | N/A | P1: no packaging skill |
| R-02 | none; DOC, `python3 scripts/check_changelog_tags.py` | N/A | P1: no packaging skill |
| R-03 | OMNI; PY with `tests/test_check_changelog_tags.py` | N/A | P1: OMNI for reading only |
| R-04 | OMNI; PY with `tests/test_upstream_intake.py` | N/A | P1: OMNI for reading only |
| C-01 | OMNI; PY with `tests/test_merge_json.py` | N/A | P1: OMNI for reading only |
| C-02 | none; PY with `tests/test_mcp_template.py` and `tests/test_merge_json.py`; `grep -n "graphify.serve" claude/mcp.json` | N/A | P1: no packaging skill |
| C-03 | OMNI; PY with `tests/test_install.py` | N/A | P1: OMNI for reading only |
| C-04 | none; DOC, `grep -n "Which graph route" rules/graphify.md` | N/A | P1: no packaging skill |
| C-05 | none; DOC | N/A | P1: no packaging skill |
| G-01 | none; PY with `tests/test_repro_grammar.py` | N/A | P1: no packaging skill |
| G-02 | OMNI; PY with `tests/test_check_fix_reproduces.py` | N/A | P1: OMNI for reading only |
| G-03 | OMNI; PY with `tests/test_check_fix_reproduces.py` | N/A | P1: OMNI for reading only |
| G-04 | OMNI; PY with `tests/test_check_fix_reproduces.py` | N/A | P1: OMNI for reading only |
| G-05 | OMNI; PY with `tests/test_check_gate_log.py`; `python3 scripts/check_readme_counts.py` | N/A | P1: OMNI for reading only |
| G-06 | OMNI; PY with `tests/test_check_gate_log.py` | N/A | P1: OMNI for reading only |
| G-07 | OMNI; PY with `tests/test_check_readme_counts.py` | N/A | P1: OMNI for reading only |
| G-08 | none; DOC, `grep -n "per unit when" rules/qa_and_testing.md` | N/A | P1: no packaging skill |
| G-09 | OMNI; PY with `tests/test_check_sprint_refs.py` | N/A | P1: OMNI for reading only |
| G-10 | none; DOC | N/A | P1: no packaging skill |
| G-11 | OMNI; PY with `tests/test_check_role_artifact.py` | N/A | P1: OMNI for reading only |
| W-01 | none; DOC, `python3 scripts/map_workflows.py --check` | N/A | P1: no packaging skill |
| W-02 | none; DOC, `python3 scripts/map_workflows.py --check` | N/A | P1: no packaging skill |
| W-07 | none; DOC, `python3 scripts/map_workflows.py --check`, `grep -n "test_installer.sh" workflows/pipeline_workflow.md` | N/A | P1: no packaging skill |
| W-08 | none; DOC, `python3 scripts/map_workflows.py --check`, `grep -n "MCP/CLI" workflows/start_workflow.md`, `grep -n "graph_query.py" workflows/start_workflow.md` | N/A | P1: no packaging skill |
| W-03 | none; DOC; runs only with the human measurement of D13 | N/A | P1: no packaging skill |
| W-04 | none; DOC, `grep -n "Sprint 067" docs/roadmaps/core/pipeline/021-030-program-queue.md` | N/A | P1: no packaging skill |
| T-01 | OMNI; PY with `tests/test_session_state.py` | N/A | P1: OMNI for reading only |
| T-02 | OMNI; PY with `tests/test_session_start.py` | N/A | P1: OMNI for reading only |
| T-03 | none; DOC | N/A | P1: no packaging skill |
| T-04 | none; DOC, `python3 scripts/map_workflows.py --check` | N/A | P1: no packaging skill |
| T-05 | OMNI; PY with `tests/test_cursor_adapter.py` | N/A | P1: OMNI for reading only |
| W-06 | none; DOC, `python3 scripts/check_changelog_tags.py` | N/A | P1: no packaging skill |
| W-05 | none; DOC | N/A | P1: no packaging skill |

---

## Candidates

Governing decision: `docs/decisions/ADR-0028-forge-trigger.md` (D17). `PLAN` stands
for `docs/sprints/064-core-pipeline/IMPLEMENTATION_PLAN.md`. No A/B of `fresh`
tokens was run for any candidate. `python3 scripts/capability_usage.py` (660
transcript files) reports the assignment totals `implementer_agent` 629,
`doc_orchestrator` 427, `omni-context-minimizer` 59 and `python-quality-auditor` 87.

| Candidate | Units | Criterion (a/b) | Evidence | Decision | Reason |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Change a framework script with its paired test | R-03, R-04, C-01, C-03, G-01 to G-07, G-09, G-11, T-01, T-02, T-05 | a, b | `grep -cE '^\| [RCGT]-[0-9]+ \| `scripts/' PLAN` gives 16; `grep -on "rules/[A-Za-z_]*\.md" agents/implementer_agent.md` names `code_craft` and `qa_and_testing` only, not `project_topology`, which `config/rule_triggers.json` applies to `scripts/**` | none | No skill packages it; `ruff`, `quality_audit.py` and pytest are the gates |
| Write or edit a record, rule, workflow or guide and run the reference checks | R-01, R-02, C-04, C-05, G-08, G-10, W-01 to W-08, T-03, T-04 | a | `grep -cE '^\| [RCGTW]-[0-9]+ \| `(docs\|rules\|workflows\|commands\|CHANGELOG)' PLAN` gives 16 | none | The DOC checks are one command each; no skill edits these documents |
| Record the fixed state of a host finding and cite its id | R-01, R-02, W-05, W-06 | a | `grep -cE '^\| (R-01\|R-02\|W-05\|W-06) ' PLAN` gives 4 | none | R-03 adds the control to `scripts/check_changelog_tags.py`; no skill packages the edit |
| Reproduce a replay verdict in a throwaway repository | G-02, G-03, G-04 | a | `grep -cE '^\| G-0[234] ' PLAN` gives 3 | none | pytest in `tests/test_check_fix_reproduces.py` runs it; no manifest description names it |
| Edit a workflow document under rules the profile does not cite | W-01, W-02, W-07, W-08, T-03, T-04 | b | `grep -on "rules/[A-Za-z_]*\.md" agents/doc_orchestrator.md` names `graphify` and `documentation_standard` only; `config/rule_triggers.json` applies `loop_governance` and `token_economy` to these files | none | The gap is a citation in a profile, not an operation a skill packages |

---

## 3. Skills used

| Skill | Why |
| :--- | :--- |
| `omni-context-minimizer` | Declarations of the Python targets over 200 lines (`agents.md §2 ast_skeleton`). It parses code, so it is not assigned to Markdown or JSON targets |

## 4. Skills considered and rejected

| Candidate | Why rejected |
| :--- | :--- |
| `python-quality-auditor` | `docs/sprints/066-core-pipeline/skill_assignment.md` records exit 1 of its script on `scripts/install.py` (Mypy and Bandit), not re-run here; the PY set judges each unit |
| `graphify` | Structural questions go to `scripts/graph_query.py` (`agents.md §2 graph_sovereignty`); C-04 edits `rules/graphify.md`, not the skill |
| `mcp-registry` | Judged from its manifest description: it registers and routes MCP servers, while C-01 and C-02 retire one entry of the template and of the merge script |
| `env-shielding-auditor`, `token-saver-auditor`, `compliance-checker`, `topology-monitor` | Judged from the manifest description: no unit performs their operation |
| `mass-standardizer` | No unit changes `skills/`; only its `--check` was run, for section 1 |
| `readme-standardizer`, `topology-scaffolder`, `slash-commander`, `sprint-architect`, `contract-writer`, `skill-creator`, `skillopt`, `js-standardizer` | Judged from the manifest description: no unit performs their operation |
| The Django, frontend and Node.js skills of the manifest | No unit touches Django, frontend or Node.js code |

## 5. Gaps

| # | Units | Gap |
| :--- | :--- | :--- |
| 1 | W-01, W-02, W-07, W-08, T-03, T-04 | `agents/doc_orchestrator.md` cites neither `rules/loop_governance.md` nor `rules/token_economy.md`; the dispatch of these units should name both files |
| 2 | R-03, R-04, C-01, C-03, G-01 to G-07, G-09, G-11, T-01, T-02, T-05 | `agents/implementer_agent.md` does not cite `rules/project_topology.md`; the dispatch of these units should name it |
