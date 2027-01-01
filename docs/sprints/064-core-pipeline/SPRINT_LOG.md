# 📝 Sprint Log: #064
**Session Tracker**: 51623a2d-edf4-43e0-bfbc-5ab92073406d
**Role Active**: `orchestrator` (Phase 3)

---

## 🚦 Session Metadata
| Parameter | Value |
| :--- | :--- |
| **Active Layer** | core / pipeline |
| **Strategic Goal** | host-findings-and-return-circuit: the end state in `IMPLEMENTATION_PLAN.md` `## Context` |
| **Intelligence State** | Plan approved by the human on 2026-12-30 at `4be76b69`, 31 units, after five audit rounds recorded in `task_scope.md`; W-07 and W-08 added and approved the same day at `0c2c5f6c`, 33 units, after rounds 6 to 8. Phase 6 in progress. |
| **Start Time** | 2026-12-30 |

Base: `main` at `8016fcb5`. Branch: `ai-sprint/064`.

---

## 🏁 Sprint Progression
One objective per wave of the plan's `## Work`. Unit status is in `task_scope.md`.

- [x] **Sprint opening**
    - `[x]` Five deployment notes of Sprint 066 cherry-picked: `d2c88305`, `15c43461`, `950e97af`, `d4ae15ca`, `8be955a6`
    - `[x]` Draft plan committed at `fa383e14`, then amended with D14 and D15
    - `[x]` Phase 2 checks, 2026-12-30: `check_venv_relocatable.py`, `install_lock.py check` and `bridge_state.py` each exit 0; no Docker or database is touched
    - `[x]` Phase 5 approval, 2026-12-30, plan at `4be76b69`
- [x] **Objective 1, Wave 1**: R-01 to R-04 (D1 to D4). Landed and reviewed by both gates (`RECORD`); remediation QG1-1 to QG1-6 landed; the whole suite after it: 4416 passed, 1 skipped
- [x] **Objective 2, Wave 2**: C-01 to C-05 (D5, D6, D14, D15). Landed and reviewed by both gates (`RECORD`); remediation QG2-1 to QG2-4 and QG3-1 landed; the whole suite after it: 4481 passed, 1 skipped
- [x] **Objective 3, Wave 3**: G-01 to G-11 (D7 to D11). Landed (G-04 reverted) and reviewed by both gates (`RECORD`); remediation up to QG7-2 landed; the whole suite after it: 4867 passed, 1 skipped
- [x] **Objective 4, Wave 4**: W-01 to W-08, T-01 to T-05 (D1, D13, D16). Landed and reviewed by both gates (QA round 13 `APPROVED`, Tester round 5 `RECORD`, `S3`); the whole suite after it: 4978 passed, 1 skipped
- [x] **Phase 8 (Sprint Closeout)** (2027-01-02)
    - `[x]` Artifacts: `graph_stats.json` (`7044cfea`), `MODEL_LEDGER.md` (`f49d3682`), `CHANGELOG.md` (`0d25072a`), plan results (`98ebd0a9`), `PHASE_REGISTER.md`
    - `[x]` `noise_purge`: the only empty folders are of the harness (`.claude/`) and stay
    - `[x]` `rules_optimization` skipped: skillopt stack absent (`ModuleNotFoundError: No module named 'skillopt'`)
    - `[x]` `docs_freshness_gate`: first run `BLOCK` (structural delta 7383 over p90 7188 since Sprint 059); resolved by `/agents:audit`: `PIPELINE_AUDIT_REPORT-064.md` (`7d946d75`), `mark-audited` exit 0, second run exit 0 (WARN only)
    - `[x]` `readme_counts`: exit 0. `repo_docs_check`: the four documents exist; the sprint adds no vendored content
    - `[x]` `host_term_scan`: `check_host_terms.py` exit 0, `ok`
    - `[x]` `prompt_count_advisory`: exit 0 (1708 tool uses, 1686 decided by config, 15 other, 7 without decision, session `db82c69c`, during the close)
    - `[x]` `double_gate_evidence`, `plan_closure_gate`: exit 0. `unit_cost_compare` (advisory): first run exit 2, the unit SHAs had no backticks (`7224924f`, KI-064-15); then exit 0 (total fresh 3431486, overhead 10444164)
    - `[x]` `graph_usage_check`: exit 0, `guard: registered`, no `judged from:` line
    - `[x]` `heuristic_pulse_gate`: the human approved on 2027-01-02 the routing: `discard` for KI-064-1, 2 and 4 to 14 and for the two entries of the error log; `nucleus`, already in appendix 067 row 4, for KI-064-3; `nucleus`, new rows 45 to 49 of appendix 065 (`a4277eb7`), for KI-064-15 and A64-1 to A64-9 with A4 of the 059 report; `nucleus`, new rows 16 (`06be017f`) and 17 (`a4277eb7`) of appendix 067, for T5-1 and the amendment of ADR-0042; no `host` survivor, so `memory_index.json` gets `last_update` and `sprint_id` only
    - `[x]` `memory_wipe`: `memory/` deleted after that approval; it held two `MESSAGE_GATE_VIOLATION` entries of 2026-12-30 and a generated summary
    - `[x]` `platform_recheck`: `session_probe.py --force-platform` exit 0
    - `[x]` `branch_audit`: exit 2 on `deploy-notes/066` only, because the sandbox denies the `gh` configuration; `git cherry HEAD deploy-notes/066` marks its five commits `-`, so the deployment merge integrates it
    - `[x]` `deployment_handoff`: stopped before it, as agreed with the human on 2027-01-02; the deployment starts on their word

---

## 🧠 Rule Amendments & Heuristic Harvest
Extraction of knowledge for the **Memory Purge Protocol**.

| Friction Point | Resolution / Workaround | KI ID |
| :--- | :--- | :--- |
| S3: `scripts/check_sprint_refs.py` reads the tail of a longer host finding id as its own finding id. Observed on the draft plan, which cited the id of appendix 065 row 32: exit 2; without that citation, exit 0. | Corrected in unit G-09 (`f8ec7f08`). The id is cited as "appendix 065 row 32". | KI-064-1 |
| S2: unit C-02 emptied `claude/mcp.json` and `make verify` failed at `tests/test_installer.sh:71`, which required the `graphify` server in the host `.mcp.json`. The audit of the plan did not name the file: `python3 scripts/graph_query.py dependents claude/mcp.json` does not list it, and the simulation of round 3 ran `pytest` only. | Corrected in the companion commit `test(install)` of C-02 (`bfda98d6`). Unit W-07 (`9d7bc97c`), added by the human on 2026-12-30. | KI-064-2 |
| S3: `_write_mcp` of `scripts/cursor_adapter.py` writes `.cursor/mcp.json` whole, so `install.py --target cursor` also removes the servers of the host. Observed in a scratch host with an `own` server. It predates the sprint. | Open. Unit W-04 (`d965f1c8`) put it in appendix 067 row 4, with RV-64-16. | KI-064-3 |
| S3: `workflows/start_workflow.md:26` offers MCP as a route to build or query the graph; decision D14 says the base route has no MCP server. No unit changes that file. | Corrected in unit W-08 (`546b46d1`), added by the human on 2026-12-30. | KI-064-4 |
| S1: `scripts/check_fix_reproduces.py` gives `OK` to a `fix(` whose `Repro:` test fails on the parent and is skipped at the commit, because pytest exits 0. Reproduced by the implementer of G-04 (`1c96c796`) in a throwaway repository. It predates the sprint. The vitest route does the same for an id that is only a file. | Corrected in QG5-4 (`b6cb9603`), the re-plan that the human approved on 2026-12-31. | KI-064-5 |
| S2: four statements became false or incomplete with Wave 3 and no plan row covers them: `agents/qa_agent.md:20` and `workflows/pipeline_workflow.md:25` omit `REPAIRED`; the latter also gives sprint 62 as fixed and says that `check_sprint_refs.py` reads any `R<n>-<n>` token; `docs/standards/templates/SPRINT_LOG_TEMPLATE.md:95` gives sprint 58 as fixed. | Corrected in QG4-6 and QG4-7. `agents/qa_agent.md:20` and the sentence on `REPAIRED` are true again with the revert of G-04 (`1c96c796`). | KI-064-6 |
| S3: the subject of `d6648054` (G-02) cites the finding of unit G-08 (`bb271ecf`); the finding of G-02 is `H-REPRO-1`. | Not amended (`RA-08`); this row is the correction. | KI-064-7 |
| S1: the vitest route of `scripts/check_fix_reproduces.py` counts a test file that does not load on the parent as a reproduction. The junit reporter of vitest 4.1.12 writes it as a `<failure>`, never as an `<error>`, so the verdict is `OK` where pytest gives `WRONG_FAILURE`. Read in its source by the implementer of QG4-5; vitest was not run. A failed hook of a describe is written the same way (R5-2). It predates the sprint. | Corrected in QG5-4 (`b6cb9603`), the re-plan that the human approved on 2026-12-31. | KI-064-8 |
| S2: the vitest route of `scripts/check_fix_reproduces.py` runs `pnpm exec` in a clone whose `node_modules` is a symlink to the one of the main checkout. When the `package.json` of the clone does not match what is installed, pnpm 11.23.0 runs `pnpm install` first, tries to remove that directory through the symlink, refuses (`ERR_PNPM_UNSAFE_MODULES_DIR`) and exits 1, so vitest does not start and the id is not `OK`. Measured on 2026-12-31 on disposable copies: the linked directory stayed intact, a clone with the same manifest works, and `pnpm --config.verify-deps-before-run=false exec` works in both. Other versions of pnpm were not measured. It predates the sprint. | Corrected in QG5-4 (`b6cb9603`), as the human decided on 2026-12-31. | KI-064-9 |
| S3: `agents/qa_agent.md:20` says that a `Repro:` test fails on the parent with exit exactly `1`. That is the condition of pytest only: the replay does not read the exit code of vitest on the parent. The session of 2026-12-31 could not correct it, because its sandbox denies writes to that file. | Corrected in QG5-7, ordered by the human on 2026-12-31. | KI-064-10 |
| S3: `rules/project_topology.md:11` cites lines 251 and 620 of `scripts/check_fix_reproduces.py`, which hold other code. Noted by rule audit round 12; it predates the re-plan. | Corrected in QG6-7. | KI-064-11 |
| S1: `_copy_tests` of `scripts/check_fix_reproduces.py` writes each test file with `write_text`, which follows a symlink of the clone. When the parent, or the commit, holds a symlink in that place, the replay overwrites the file it leads to, also outside the clone. Found by rule audit round 17, reproduced by the main session; it predates the sprint. | Fixed in `eebda901` (QG7-1, condition (12)). | KI-064-12 |
| S2 (estimate of the auditor): step `read_graph` of `workflows/start_workflow.md` takes a `graphify-out/.graphify_root` other than the root of the checkout as a graph built elsewhere. The file holds `.`, because `graph_update.py` passes `Path(".")`, so a literal reader rebuilds with `--force` each time and a copied graph is not detected. Found by rule audit round 25; it predates the sprint. | QG10-1 (`c21cdc0b`) and QG10-2 (`64b23244`), ordered by the human on 2027-01-01; R11-1 corrected by QG11-1 (`6d77ee5c`). Measured that day: a host graph holds 2729 nodes of a directory that no longer exists, its marker is `.`, and `--force` does not remove such nodes. | KI-064-13 |
| S2 (Tester Gate 2 round 4, T4-3): the git fixtures of `tests/test_session_state.py` and `tests/test_session_start.py` inherit `GIT_DIR`, so a run of pytest with it set commits into the outer repository. It predates the range of the round. | Corrected by TG4-1 (`bf6f9b62`, pytest) and TG4-4 (`8aaa3ef2`, `tests/test_installer.sh`, same defect, RV-64-101), ordered by the human on 2027-01-01. | KI-064-14 |
| S3: `scripts/check_task_scope.py` accepts a done unit whose SHA has no backticks. `scripts/check_sprint_refs.py` then asks no KI row for that SHA and `scripts/unit_cost.py` exits 2. Found at the close: 33 rows, and eight KI rows lacked the SHA of their unit. Sprint 063 corrected the same by hand. | The records are corrected in `7224924f`. The script is not: destination appendix 065 row 45, by decision of the human on 2027-01-02. | KI-064-15 |

---

## 🚦 Quality Gate

Transcribed here by `orchestrator` from the gate agents' emissions at Phase 7
(`workflows/pipeline_workflow.md`). No data rows until Phase 7.

<!--
Verdict vocabulary (`rules/qa_and_testing.md §4`, `RA-17`):
  Verdict ∈ APPROVED | REJECTED | RECORD
  APPROVED  → Class cell empty
  REJECTED  → Class ∈ charter | instructing   (more than 3 consecutive REJECTED
              of one logic block → workflows/remediation_workflow.md Phase 0)
  RECORD    → Class = testifying               (does NOT count toward remediation)
Gate cell: Gate 1 row starts with "QA"; Gate 2 row starts with "Tester".
Severity cell ∈ S0 | S1 | S2 | S3 | none. Scale and definitions: `rules/qa_and_testing.md §4`
  (not restated here). Write the highest severity found in that round; write
  `none` for a round with no findings.
escape token: write the literal lowercase word `escape` in the Notes cell of a
  row when that round reports an S0 or S1 finding that is new in round 2 or later
  AND sits on material an earlier round of the same gate already reviewed
  (`rules/qa_and_testing.md §4` convergence rule 2; an S2 or S3 carries no token). Write it
  once per row, with no other use of the word `escape` in Notes. Rows without
  such a finding carry no token.
-->

| Gate | Round | Verdict | Class | Severity | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| QA Gate 1 | 1 | RECORD | testifying | S2 | Wave 1. `8016fcb5..b71d4911`: `check_fix_reproduces.py` 0, 2 OK; `check_remediation_chain.py` 0, 0 chains; `graph_battery.py` 0; paired tests 0, 128 passed; ruff, `quality_audit.py`, `check_changelog_tags.py` 0. R1-1, R1-2, R1-3 (S2), R1-4 (S3) |
| Tester Gate 2 | 1 | RECORD | testifying | S2 | Wave 1. `8016fcb5..36d9c662`: full suite in 5 parts over 108 files, each exit 0, 4402 passed, 1 skipped; `check_changelog_tags.py`, `verify_references.py`, `upstream_intake.py` 0; 38 mutations, 29 killed, 9 survived. T1-1, T1-2, T1-3 (S2); T1-3 predates the range |
| QA Gate 1 | 2 | REJECTED | instructing | S2 | Wave 2 and QG1-1 to QG1-6. `8016fcb5..14c2727f`: `check_fix_reproduces.py` 0, 7 OK; `check_remediation_chain.py` 0, 1 chain (C-01, C-02); `graph_battery.py` 0; 8 paired files 0, 594 passed; `test_installer.sh`, ruff, `quality_audit.py`, `verify_references.py` 0; 15 mutants killed. R2-1 (S2); R2-2, R2-3, R2-4 (S3) |
| QA Gate 1 | 3 | RECORD | testifying | S2 | `14c2727f..2a6b6df1` and the fix of R2-1: `check_fix_reproduces.py` 0, 7 OK; `check_remediation_chain.py` 0, 1 chain (C-01, C-02); `graph_battery.py`, `verify_references.py`, `check_gate_log.py`, `check_readme_counts.py`, `check_host_terms.py`, `verify_commands.py` 0. R2-1 and R2-4 fixed. R3-1 (S2) |
| Tester Gate 2 | 2 | RECORD | testifying | S2 | `36d9c662..a8ffdc75`: full suite in 5 parts over 108 files, each exit 0, 4477 passed, 1 skipped; `test_installer.sh`, `check_changelog_tags.py`, `verify_references.py`, `upstream_intake.py` 0; 68 mutants, 64 killed, 4 survived, 2 equivalent; scratch installs run twice, abort criterion 2 not met. T2-1 (S2), T2-2 (S3), both C-03 |
| QA Gate 1 | 4 | REJECTED | charter | S1 | Wave 3, QG3-1, QG2-4. `2a6b6df1..7c88ffc3`; first three checks from `8016fcb5`: `check_fix_reproduces.py` 0, 12 OK; `check_remediation_chain.py` 0, 1 chain; `graph_battery.py` 0; paired tests 0, 1513 passed; ruff, `quality_audit.py`, `verify_references.py`, `check_sprint_refs.py` 0; 14 mutants killed. Abort criterion 1 met with a vitest stand-in. R4-1 (S1); R4-2, R4-3, R4-4 (S2); R4-5, R4-6 (S3) |
| QA Gate 1 | 5 | REJECTED | charter | S1 | `7c88ffc3..5cefe514`; first three checks from `8016fcb5`: `check_fix_reproduces.py` 0, 14 OK; `check_remediation_chain.py` 0, 1 chain; `graph_battery.py` 0; paired tests 0, 302 passed; ruff, `quality_audit.py`, `verify_references.py`, `check_sprint_refs.py` 0; 11 mutants, 10 killed, 1 equivalent. escape; remediation-regression. R5-1, R5-2 (S1); R5-3, R5-4 (S2); R5-5, R5-6, R5-7 (S3) |
| QA Gate 1 | 6 | REJECTED | charter | S1 | `5cefe514..f3af1031`; first three checks from `8016fcb5`: `check_fix_reproduces.py` 0, 17 OK; `check_remediation_chain.py` 2, 2 chains, decision of chain 2 recorded; `graph_battery.py` 0; 5 test files 0, 492 passed; ruff, `quality_audit.py`, `verify_references.py` 0; 25 mutants, 19 killed. remediation-regression. R6-1 (S1); R6-2 (S2); R6-3, R6-4, R6-5, R6-6 (S3) |
| QA Gate 1 | 7 | REJECTED | charter | S2 | `c61143af..b4316e96`; first three checks from `8016fcb5`: `check_fix_reproduces.py` 0, 21 OK; `check_remediation_chain.py` 2, 2 chains, approved; `graph_battery.py` 0; 4 test files 0, 250 passed; ruff, `quality_audit.py`, `verify_references.py` 0; 34 mutants, 29 killed. remediation-regression. No false OK found. R7-1, R7-2 (S2); R7-3, R7-4, R7-5 (S3) |
| QA Gate 1 | 8 | RECORD | testifying | S3 | `b4316e96..1aa90741`; first three checks from `8016fcb5`: `check_fix_reproduces.py` 0 per commit, 22 OK; `check_remediation_chain.py` 2, 2 chains, approved; `graph_battery.py` 0; paired test file 0, 197 passed; ruff, `quality_audit.py`, `verify_references.py` 0; 24 mutants, 22 killed. R7-1 to R7-5 and KI-064-12 closed. No regression found. R8-1 (S3) |
| Tester Gate 2 | 3 | RECORD | testifying | S2 | `a8ffdc75..b6d3aa89`: full suite in 6 parts over 108 files, each exit 0, 4867 passed, 1 skipped; `test_installer.sh`, `check_changelog_tags.py`, `verify_references.py`, `upstream_intake.py` 0; 129 mutants, 120 killed, 9 survived, 5 equivalent. T2-1, T2-2 closed. T3-1, T3-2 (S2), T3-3 (S3), all in `check_fix_reproduces.py` |
| QA Gate 1 | 9 | REJECTED | charter | S2 | `1aa90741..3719a03e`; first three checks from `8016fcb5`: `check_fix_reproduces.py` 0 per commit, 22 OK; `check_remediation_chain.py` 2, the 2 approved chains; `graph_battery.py` 2 (R9-1), 0 in a clone with a rebuilt graph; paired tests, ruff, `quality_audit.py`, `verify_references.py` 0; 12 mutants of the title killed. No defect found in code. R9-1 (S2), R9-2 to R9-4 (S3) |
| QA Gate 1 | 10 | RECORD | testifying | S3 | `3719a03e..5897a747`; first three checks from `8016fcb5`: `check_fix_reproduces.py` 0 per commit, 22 OK; `check_remediation_chain.py` 2, the 2 approved chains; `graph_battery.py` 0; 108 test files 0, 4942 passed, 1 skipped; `test_installer.sh`, ruff, `quality_audit.py`, `verify_references.py` 0; 12 mutants killed. R9-1 to R9-4 closed. No defect found in code. R10-1 (S3) |
| QA Gate 1 | 11 | REJECTED | charter | S2 | `5897a747..fc1ce8af`; from `8016fcb5`: `check_fix_reproduces.py` 0 per commit, 23 OK; `check_remediation_chain.py` 2, the 2 approved chains; `graph_battery.py` 0; paired tests, `test_installer.sh`, ruff, `quality_audit.py`, `verify_references.py` 0. R10-1 closed. R11-1 (S2): the removal before the rebuild defeats the shrink guard of graphify, exit 0 with nodes lost. R11-2 (S3) |
| QA Gate 1 | 12 | RECORD | testifying | S3 | `fc1ce8af..eaa32c7f`; from `8016fcb5`: `check_fix_reproduces.py` 0 per commit, 24 OK; `check_remediation_chain.py` 2, 3 approved chains; `graph_battery.py` 0; 108 test files 0, 4970 passed, 1 skipped; `test_installer.sh`, ruff, `quality_audit.py`, `verify_references.py` 0; 21 mutants killed. R11-1, R11-2 closed. R12-1 (S3) |
| Tester Gate 2 | 4 | RECORD | testifying | S2 | `b6d3aa89..9d997084`: full suite in 6 parts over 108 files, each exit 0, 4970 passed, 1 skipped; `test_installer.sh`, `check_changelog_tags.py`, `verify_references.py`, `upstream_intake.py` 0; 104 mutants, 97 killed, 7 survived, 1 equivalent. T3-1 to T3-3 closed. No defect found in code. T4-1, T4-2 (S2, tests of `graph_update.py`), T4-3 (S2, predates the range) |
| QA Gate 1 | 13 | APPROVED |  | none | `eaa32c7f..33c11abc`; from `8016fcb5`: `check_fix_reproduces.py` 0 per commit, 24 OK; `check_remediation_chain.py` 2, 3 approved chains; `graph_battery.py` 0; 109 test files 0, 4978 passed, 1 skipped, also with the ten git variables and `GRAPHIFY_OUT` set; `test_installer.sh`, ruff, `quality_audit.py` 0; 20 mutants killed. R12-1, KI-064-14 closed. No findings |
| Tester Gate 2 | 5 | RECORD | testifying | S3 | `9d997084..19d583e4`: 109 test files exit 0, 4978 passed, 1 skipped, also in one process and with the git variables and `GRAPHIFY_OUT` set; `test_installer.sh`, `check_changelog_tags.py`, `verify_references.py`, `upstream_intake.py` 0; 28 mutants, 26 killed, 2 survived (1 no effect, 1 RV-64-103). T4-1 to T4-3 closed. No defect found in code. T5-1 (S3) |

The Notes cell holds at most 400 characters: commands and exits, finding ids,
counts. Each S0-S2 finding gets one row below, whose `Check` is the command that
reproduces it; `scripts/check_sprint_refs.py` exits 2 on a longer Notes cell or a
cited finding id with no row.

The Quality Gate table MAY hold a `Unit` column, placed after `Verdict`; rounds then
run 1 to n per gate and unit. `scripts/check_gate_log.py` exits 2 on a missing or
repeated round, on `Unit` before `Verdict` and on an empty `Unit` cell in a row with
a verdict.

### Gate findings

When the Quality Gate table holds a `Unit` column, this table holds it too, in any
position. An S0-S2 gate row needs a row here of its unit and round, and a cited id a
row of its unit. An id is in one row only: its number is unique across the units of
one gate round. An empty `Unit` cell, or a missing column, exits 2.

| Round | ID | Severity | File:line | Check |
| :--- | :--- | :--- | :--- | :--- |
| 1 | R1-1 | S2 | `scripts/upstream_intake.py:36` | Two hosts with the same id and artifact and one `accept` row: both entries are counted as classified, and no text states it |
| 1 | R1-2 | S2 | `docs/audits/UPSTREAM_FINDINGS_FROM_HOSTS.md:24` | `grep -nE "not released\|no verdict yet" docs/audits/UPSTREAM_FINDINGS_FROM_HOSTS.md` prints statements that later rows contradict |
| 1 | R1-3 | S2 | `scripts/session_start.py:234` | `section_upstream` on a register that holds the bytes `ff fe` raises `UnicodeDecodeError`; the defect predates the range |
| 1 | R1-4 | S3 | `scripts/upstream_intake.py:384` | `grep -n "host: dict\[str" scripts/upstream_intake.py` |
| 1 | T1-1 | S2 | `tests/test_check_changelog_tags.py:258` | Three mutants survive: `Fixed in` in any cell, a cell split that ignores the escape, and no `-` in the `HOST_PREFIX_RE` lookbehind |
| 1 | T1-2 | S2 | `tests/test_upstream_intake.py:563` | Six mutants of `read_verdicts`, `_record` and `pending_lines` survive; the `unescaped-pipe` case passes without the cell-count check |
| 1 | T1-3 | S2 | `scripts/session_start.py:142` | `load_anchor` on a `docs/active_state.json` that holds the bytes `ff fe` raises `UnicodeDecodeError`; same family as R1-3 |
| 2 | R2-1 | S2 | `commands/graphify.md:62` | `sed -n 62p commands/graphify.md` at `14c2727f`: the row for the vendored MCP example replaces only the command, and `rules/graphify.md:26` says that a registration MUST put `-I` first |
| 2 | R2-2 | S3 | `scripts/merge_json.py:221` | `merge` over a `graphify` entry with args `-Im graphify.serve`: the notice says that it is not isolated, and `python3 -Im` isolates. Raised to S2 as R3-1 and corrected there |
| 2 | R2-3 | S3 | `scripts/merge_json.py:243` | `merge_into` on a `.mcp.json` in a read-only directory prints the removal and then exits 3 without writing. The print order predates the sprint. Not corrected |
| 2 | R2-4 | S3 | `README.md:184` | `sed -n 184p README.md` at `14c2727f` names the servers that the template merges, and it ships none; the same in `docs/guides/AGENTS_SLASH_COMMANDS_GUIDE.md:98` |
| 3 | R3-1 | S2 | `scripts/merge_json.py:221` | R2-2 was closed as an S3, and it is a false statement in the output of the installer: `_kept_notice` on args `-Im graphify.serve` prints that the entry is not isolated, and `python3 -Im` does not run a local `graphify/serve.py` |
| 2 | T2-1 | S2 | `tests/test_install.py:134` | The mutant `if True:` for `if removed_auto:` in `_write_nucleus_settings` survives: no test installs the nucleus with `auto` and without `disableAutoMode` |
| 2 | T2-2 | S3 | `tests/test_install.py:122` | The mutant that compares `disableAutoMode` with `disable` survives: no test holds another value of the key |
| 4 | R4-1 | S1 | `scripts/check_fix_reproduces.py:396` | With a `pnpm` stand-in that selects files by path substring and tests by unanchored regex: id `web/a.test.ts::adds`, where `adds` passes on the parent and `adds two` fails there, gives `REPAIRED`, exit 0; id `web/a.test.ts`, with only `web/src/data.test.ts` failing on the parent, too. G-03 opens the second case on the `OK` path; the first predates the range there |
| 4 | R4-2 | S2 | `rules/qa_and_testing.md:73` | A host with `{"notes": 3, "rounds": 3, "scripts": 3}` and a wrong log in `docs/sprints/003-a-b/`: `check_gate_log.py --sprint-dir` exits 0. The rule does not state the floor of 31 (`SKIP_BEFORE`) |
| 4 | R4-3 | S2 | `CONTRIBUTING.md:11` | `grep -n "it must pass" CONTRIBUTING.md`: with `REPAIRED`, a `fix(` whose own test fails at the commit is accepted |
| 4 | R4-4 | S2 | `docs/sprints/064-core-pipeline/SPRINT_LOG.md:50` | `grep -n "not decided" docs/sprints/064-core-pipeline/SPRINT_LOG.md`: `KI-064-5` and `KI-064-6` had no destination, and their severities were too low |
| 4 | R4-5 | S3 | `scripts/check_gate_log.py` | A gate row with Round `²`: a traceback, exit 1; `isdigit()` accepts it and `int()` refuses it. The defect predates the range |
| 4 | R4-6 | S3 | `docs/sprints/064-core-pipeline/SPRINT_LOG.md` | The `**Next Phase**` line said that Wave 3 came next after its units had landed |
| 5 | R5-1 | S1 | `scripts/check_fix_reproduces.py:379` | A `fix(` with two trailers, one id that fails on the parent and one that passes there: `OK 2 vitest id(s) fail on the parent`, exit 0; two `.py` ids give the same. Predates the sprint |
| 5 | R5-2 | S1 | `scripts/check_fix_reproduces.py:447` | Report on the parent with `math > adds` passing and an entry `math` that holds a `<failure>` (vitest 4.1.12 writes it when a hook of the describe fails), id `a.test.ts::adds`: `OK`, exit 0. Predates the sprint |
| 5 | R5-3 | S2 | `scripts/check_fix_reproduces.py:388` | Id `src/a.test.ts::adds` and a vitest config with `root: 'src'`: `WRONG_FAILURE`, exit 2; at `7c88ffc3`, `OK`. Introduced by QG4-5 (`52e2a116`) |
| 5 | R5-4 | S2 | `workflows/pipeline_workflow.md:25` | A host without `.agents-gate-log.json`, sprint 070, a round 1 note that runs only `true`: `check_gate_log.py --sprint-dir` exits 0, and the line said 2. Introduced by QG4-6 (`2e519de7`) |
| 5 | R5-5 | S3 | `scripts/check_fix_reproduces.py:436` | Id `a.test.ts::adds`, `adds` passes on the parent and `adds > two` fails: `OK`, exit 0 |
| 5 | R5-6 | S3 | `docs/sprints/064-core-pipeline/task_scope.md:369` | `grep -n "S116-N2-R" docs/roadmaps/core/pipeline/021-030-program-queue.md` prints row 30: W-04 updates it and does not add it |
| 5 | R5-7 | S3 | `scripts/check_sprint_refs.py:209` | A gate row of Round `²`: `ValueError`; the same at `scripts/check_plan_closure.py:251`. Predates the range |
| 6 | R6-1 | S1 | `scripts/check_fix_reproduces.py:539` | pnpm workspace, `packages/app` depends on `packages/lib` (`workspace:*`). The linked `node_modules/lib` points to the main checkout, so both clones load its `lib`. (a) A `fix(` renames an export of `lib` and adapts `app`; the test passes on the true parent: `OK`, exit 0. (b) A `fix(` corrects `lib`, with a red-to-green test in `app`: `PASSES_ON_PARENT`, exit 2. At `5cefe514`: (a) `PASSES_ON_PARENT`, (b) `OK`. Introduced by QG5-4 (`b6cb9603`) |
| 6 | R6-2 | S2 | `tests/test_check_fix_reproduces.py` | Six mutants survive its 132 tests. Three of them give a false `OK`: only the first failed pytest test is checked at the commit; a setup error is ignored when another test fails; two entries of one title, one passed and one failed on the parent, are not checked at the commit. One gives a false `WRONG_FAILURE`: no `re.escape` on `-t` |
| 6 | R6-3 | S3 | `rules/code_craft.md:105` | `RV-64-42`, carried as `RECORD`: id `a.test.ts::adds` with a failing `a.test.tsx` beside it gives `FAILS_AT_COMMIT`. Neither the rule nor the docstring states this limit |
| 6 | R6-4 | S3 | `scripts/check_fix_reproduces.py:291` | A `fix(` that also adds `tests/pytest.ini` changes the pytest rootdir and the `classname`: `FAILS_AT_COMMIT`; at `5cefe514`, `OK`. Two docstring limits (shared clone, name that differs between runs) are not in `rules/code_craft.md` section 6 |
| 6 | R6-5 | S3 | `scripts/check_fix_reproduces.py:354` | A `Repro:` file that does not exist at the commit ends the whole range with `ERROR: RuntimeError`, exit 2, with no verdict for that commit or the later ones. Same at `5cefe514` |
| 6 | R6-6 | S3 | `scripts/_current_sprint.py:95` | By reading: `isdigit()` then `int()`, so a sprint id `²` raises `ValueError` instead of `CurrentSprintError`. Also `scripts/session_probe.py:231` and `scripts/docs_freshness_check.py:383`. Predates the range |
| 7 | R7-1 | S2 | `scripts/check_fix_reproduces.py:299` | `--rootdir=<clone>` changes `config.rootpath` when the pytest configuration is in a subdirectory (`backend/pytest.ini`). A correct `fix(` whose test reads a file under `rootpath` gives `FAILS_AT_COMMIT`; a `conftest.py` that skips by `rootpath` gives `PASSES_ON_PARENT`. Both `OK` at `c61143af`. Introduced by QG6-1 (`e6155990`) |
| 7 | R7-2 | S2 | `scripts/check_fix_reproduces.py:430` | The code is right and no test covers it: a mutant of `_check_links` that follows one hop instead of `realpath` survives, and gives a false `OK` for `lib -> <global>/node_modules/lib -> <main>/lib` |
| 7 | R7-3 | S3 | `scripts/check_fix_reproduces.py:481` | A repository that tracks a `node_modules` beside a tracked `package.json`: every JS/TS id is `UNREPLAYED`, `Directory not empty`; `OK` at `c61143af`. Neither `rules/code_craft.md` section 6 nor the docstring states it |
| 7 | R7-4 | S3 | `rules/code_craft.md` section 6 | Only the test file of an id is copied to the parent, so a `fix(` that updates a snapshot file gives `PASSES_ON_PARENT`. The rule does not state this limit. Predates the range |
| 7 | R7-5 | S3 | `scripts/check_fix_reproduces.py:299` | Condition (10) asks for the resolved path of the clone and the mutant `--rootdir={cwd}` survives the tests. No verdict is known that it changes |
| 8 | R8-1 | S3 | `scripts/check_fix_reproduces.py:349` | `run_pytest` joins the results of equal test ids with `update`; the code is right and no test covers it. The mutant that keeps the last result passes all 197 tests. Input: `addopts = tests/test_a.py --keep-duplicates`, a fixture that raises only in the first run on the parent. Script: `WRONG_FAILURE`; mutant: `OK`. The `update` predates the range |
| 3 | T3-1 | S2 | `scripts/check_fix_reproduces.py:852` | The code is right and no test covers it: the mutant `if code == 1:` for `if code != 0:` in `_judge_commit` passes all 197 tests. Input: a file id whose `test_add` goes red to green and whose second test calls `pytest.exit(returncode=3)` at the commit. Script: `FAILS_AT_COMMIT`; mutant: `OK`, exit 0 |
| 3 | T3-2 | S2 | `scripts/check_fix_reproduces.py:537` | The code is right and no test covers it: the mutant of `package_dirs` that lists `HEAD` instead of the judged commit passes all 197 tests. Input: vitest only in `web/node_modules`, and a later commit that removes `web/package.json`. Script: `OK`; mutant: `UNREPLAYED`, exit 2 |
| 3 | T3-3 | S3 | `scripts/check_fix_reproduces.py:725` | Two refusals of malformed input have no test. A `vitest/package.json` of `{`, `[]` or `{"bin": "x.mjs"}`: script `UNREPLAYED`; mutant without `ValueError` and `TypeError`: no verdict line. `ancestorTitles: [1]` in a report: script unreadable; mutant without that type check reads it as a test |
| 9 | R9-1 | S2 | `graphify-out/graph.json` (git-ignored) | `graph_battery.py` exits `2`: `FAIL callees scripts/session_start.py::build_briefing`. The main session did not rebuild the graph after the code commits of Waves 3 and 4, as `graph_sync` of `agents.md` requires, so `graph_query.py dependents scripts/session_state.py` omits `scripts/session_start.py`. In a clone with a rebuilt graph the battery exits `0`. No tracked file is wrong |
| 9 | R9-2 | S3 | `workflows/pipeline_workflow.md:24` | W-07 requires `tests/test_installer.sh` after the commit of each unit in series dispatch. T-01 to T-05 (`c20732d0` to `32d6969f`) were committed within 2 seconds, and the main session ran the test once, after `32d6969f`: exit `0`. Record only |
| 9 | R9-3 | S3 | `workflows/start_workflow.md:26` | After W-08, "run the same command with `--force`" follows the `graph_query.py` command, which exits `2` with `unrecognized arguments: --force`. The command meant is `graph_update.py` |
| 9 | R9-4 | S3 | `docs/audits/UPSTREAM_FINDINGS_FROM_HOSTS.md:25` | "the commits of Sprint 064 in this section, other than `1f4e0ad9`" reads as if `1f4e0ad9` were of Sprint 064; it is of Sprint 066 and shipped in `v4.47.0` |
| 10 | R10-1 | S3 | `docs/roadmaps/core/pipeline/021-030-program-queue.md:2009` | The introduction of appendix 065 says "Rows 40 to 43 come from the close of Sprint 066" and "the order of rows 12 to 43", and the table has a row 44 (`KI-066-47`), added by `d4ae15ca`. Row 44 states its own origin and state |
| 11 | R11-1 | S2 | `scripts/graph_update.py:167` | The removal lowers the node count that the shrink guard of graphify compares. Recomputed nodes then hide those of a file that could not be read: exit 0, its nodes lost; the script of `c21cdc0b^` exits 1 and keeps them. The next run with the file readable restores them |
| 11 | R11-2 | S3 | `docs/sprints/064-core-pipeline/task_scope.md:1326` | "Present script" means the script of `c21cdc0b^`; since `c21cdc0b` the present script is that of QG10-1 |
| 12 | R12-1 | S3 | `scripts/graph_update.py:36` | The limits do not state one case: a file that cannot be read and whose own nodes carry the path of another checkout. They are removed and the run exits 0, as a build from nothing does; the next run with the file readable restores them. Open: one sentence of the docstring |
| 4 | T4-1 | S2 | `scripts/graph_update.py` | No test covers a `graph.json` that cannot be read. The script exits 1, which is right; a mutant that exits 0 passes the paired file, and so does `except OSError` at the boundary of `main` |
| 4 | T4-2 | S2 | `tests/test_graph_update.py:329` | The two tests with the installed graphify inherit `GRAPHIFY_OUT`: with it set they fail, and with an absolute value they write outside `tmp_path` |
| 4 | T4-3 | S2 | `tests/test_session_state.py:880` | With `GIT_DIR` inherited, the git fixtures of this file and of `tests/test_session_start.py` commit into the outer repository. Shown in clones; no caller that sets it was found. Predates the range (KI-064-14) |
| 5 | T5-1 | S3 | `tests/test_conftest.py:19` | The classification test fails with a git that prints `GIT_INTERNAL_SUPER_PREFIX`, which git before 2.40 may do (not confirmed). Open: destination appendix 067 row 16, by decision of the human on 2027-01-02 |

### Remediation notes

The remediator fills this table before re-sending a REJECTED round to its gate, one
row per command run; `scripts/check_gate_log.py` (sprint ids >= 58) exits 2 when a
Quality Gate row of Round N >= 2 has no row here for the same Gate and Round N-1.
No data rows until a gate emits a REJECTED round.
When the Quality Gate table holds a `Unit` column, this table holds it too, in any
position, and a note row counts for its own Gate and unit only. An empty `Unit` cell,
or a missing column, exits 2.

<!--
Gate: repeats the Gate cell of the Quality Gate table (compared case-insensitively).
Round: the REJECTED round being remediated.
Command: at least one backticked command.
Exit: a non-negative integer, read with `$?` on that command alone, never through a pipe.
-->

| Gate | Round | Command | Exit |
| :--- | :--- | :--- | :--- |
| QA Gate 1 | 1 | `python3 scripts/check_fix_reproduces.py --range 8016fcb5..HEAD` | 0 |
| QA Gate 1 | 1 | `python3 scripts/check_remediation_chain.py --range 8016fcb5..HEAD` | 0 |
| QA Gate 1 | 1 | `python3 scripts/graph_battery.py` | 0 |
| QA Gate 1 | 1 | `venv_skillopt/bin/ruff check scripts tests` | 0 |
| QA Gate 1 | 1 | `python3 scripts/quality_audit.py` | 0 |
| QA Gate 1 | 1 | `python3 scripts/check_changelog_tags.py` | 0 |
| QA Gate 1 | 1 | `python3 scripts/upstream_intake.py` | 0 |
| QA Gate 1 | 1 | `python3 scripts/verify_references.py` | 0 |
| QA Gate 1 | 1 | `python3 scripts/check_host_terms.py` | 0 |
| Tester Gate 2 | 1 | `FILTER_REPO_BIN="$PWD/venv_skillopt/bin/git-filter-repo" venv_skillopt/bin/python -m pytest -q -p no:cacheprovider` | 0 |
| Tester Gate 2 | 1 | `python3 scripts/check_changelog_tags.py` | 0 |
| Tester Gate 2 | 1 | `python3 scripts/verify_references.py` | 0 |
| Tester Gate 2 | 1 | `python3 scripts/upstream_intake.py` | 0 |
| QA Gate 1 | 2 | `python3 scripts/check_fix_reproduces.py --range 8016fcb5..HEAD` | 0 |
| QA Gate 1 | 2 | `python3 scripts/check_remediation_chain.py --range 8016fcb5..HEAD` | 0 |
| QA Gate 1 | 2 | `python3 scripts/graph_battery.py` | 0 |
| QA Gate 1 | 2 | `venv_skillopt/bin/ruff check scripts tests` | 0 |
| QA Gate 1 | 2 | `python3 scripts/quality_audit.py` | 0 |
| QA Gate 1 | 2 | `python3 scripts/verify_references.py` | 0 |
| QA Gate 1 | 2 | `python3 scripts/check_changelog_tags.py` | 0 |
| QA Gate 1 | 2 | `python3 scripts/check_host_terms.py` | 0 |
| QA Gate 1 | 2 | `bash tests/test_installer.sh` | 0 |
| QA Gate 1 | 2 | `venv_skillopt/bin/python -m pytest -q -p no:cacheprovider` on the 8 paired files | 0 |
| QA Gate 1 | 3 | `venv_skillopt/bin/python -m pytest -q -p no:cacheprovider tests/test_merge_json.py` | 0 |
| QA Gate 1 | 3 | `python3 scripts/check_remediation_chain.py --range 8016fcb5..HEAD` | 0 |
| QA Gate 1 | 3 | `python3 scripts/check_fix_reproduces.py --range 8016fcb5..HEAD` | 0 |
| QA Gate 1 | 3 | `python3 scripts/graph_battery.py` | 0 |
| QA Gate 1 | 4 | `python3 scripts/check_fix_reproduces.py --range 8016fcb5..HEAD` | 0 |
| QA Gate 1 | 4 | `python3 scripts/check_remediation_chain.py --range 8016fcb5..HEAD` | 0 |
| QA Gate 1 | 4 | `python3 scripts/graph_battery.py` | 0 |
| QA Gate 1 | 4 | `venv_skillopt/bin/python -m pytest -q -p no:cacheprovider <each of the 108 files of tests/>` | 0 |
| QA Gate 1 | 4 | `bash tests/test_installer.sh` | 0 |
| QA Gate 1 | 4 | `venv_skillopt/bin/ruff check --no-cache .` | 0 |
| QA Gate 1 | 4 | `python3 scripts/quality_audit.py .` | 0 |
| QA Gate 1 | 4 | `python3 scripts/verify_references.py` | 0 |
| QA Gate 1 | 4 | `python3 scripts/check_sprint_refs.py --current-sprint` | 0 |
| QA Gate 1 | 5 | `python3 scripts/check_fix_reproduces.py --range 8016fcb5..HEAD` | 0 |
| QA Gate 1 | 5 | `python3 scripts/check_remediation_chain.py --range 8016fcb5..HEAD`; chain 2 is `ca16cc20`, `52e2a116`, `b6cb9603`, with the A-1 decision of the human in `task_scope.md` | 2 |
| QA Gate 1 | 5 | `python3 scripts/graph_battery.py` | 0 |
| QA Gate 1 | 5 | `venv_skillopt/bin/python -m pytest -q -p no:cacheprovider <each of the 108 files of tests/>` | 0 |
| QA Gate 1 | 5 | `bash tests/test_installer.sh` | 0 |
| QA Gate 1 | 5 | `venv_skillopt/bin/python3 -m ruff check --no-cache .` | 0 |
| QA Gate 1 | 5 | `python3 scripts/quality_audit.py .` | 0 |
| QA Gate 1 | 5 | `python3 scripts/verify_references.py` | 0 |
| QA Gate 1 | 5 | `python3 scripts/check_sprint_refs.py --current-sprint` | 0 |
| QA Gate 1 | 6 | `python3 scripts/check_fix_reproduces.py --range 8016fcb5..HEAD`, run as six consecutive ranges in parallel; 21 OK | 0 |
| QA Gate 1 | 6 | `python3 scripts/check_remediation_chain.py --range 8016fcb5..HEAD`; chain 2 gains `e6155990`, approved by the human in `task_scope.md` | 2 |
| QA Gate 1 | 6 | `python3 scripts/graph_battery.py` | 0 |
| QA Gate 1 | 6 | `venv_skillopt/bin/python -m pytest -q -p no:cacheprovider <each of the 108 files of tests/>` | 0 |
| QA Gate 1 | 6 | `bash tests/test_installer.sh` | 0 |
| QA Gate 1 | 6 | `venv_skillopt/bin/python -m ruff check scripts tests` | 0 |
| QA Gate 1 | 6 | `python3 scripts/quality_audit.py` | 0 |
| QA Gate 1 | 6 | `python3 scripts/verify_references.py` | 0 |
| QA Gate 1 | 7 | `venv_skillopt/bin/python scripts/check_fix_reproduces.py --range <sha>^..<sha>` for each of the 22 `fix(` commits of `8016fcb5..8fef856c` | 0 |
| QA Gate 1 | 7 | `python3 scripts/check_remediation_chain.py --range 8016fcb5..HEAD` | 2 |
| QA Gate 1 | 7 | `python3 scripts/graph_battery.py` | 0 |
| QA Gate 1 | 7 | `venv_skillopt/bin/python -m ruff check .` | 0 |
| QA Gate 1 | 7 | `python3 scripts/quality_audit.py` | 0 |
| QA Gate 1 | 7 | `python3 scripts/check_changelog_tags.py` | 0 |
| QA Gate 1 | 7 | `python3 scripts/upstream_intake.py` | 0 |
| QA Gate 1 | 7 | `python3 scripts/verify_references.py` | 0 |
| QA Gate 1 | 7 | `python3 scripts/check_host_terms.py` | 0 |
| QA Gate 1 | 8 | `venv_skillopt/bin/python -m pytest -q -p no:cacheprovider <each of the 108 files of tests/>`, at `3719a03e`: 4942 passed, 1 skipped | 0 |
| QA Gate 1 | 8 | `bash tests/test_installer.sh` | 0 |
| QA Gate 1 | 8 | `python3 scripts/verify_references.py` | 0 |
| QA Gate 1 | 8 | `python3 scripts/check_changelog_tags.py` | 0 |
| QA Gate 1 | 8 | `venv_skillopt/bin/python scripts/check_fix_reproduces.py --range <sha>^..<sha>`, 22 commits; not run by the main session before round 9, this is the result of the gate | 0 |
| QA Gate 1 | 8 | `python3 scripts/check_remediation_chain.py --range 8016fcb5..HEAD`; not run by the main session before round 9, this is the result of the gate | 2 |
| QA Gate 1 | 8 | `python3 scripts/graph_battery.py`; not run by the main session before round 9, this is the result of the gate (R9-1) | 2 |
| QA Gate 1 | 9 | `venv_skillopt/bin/python scripts/check_fix_reproduces.py --range <sha>^..<sha>` for each of the 22 `fix(` commits of `8016fcb5..7fbde4b9`, run by the main session; 22 OK | 0 |
| QA Gate 1 | 9 | `python3 scripts/check_remediation_chain.py --range 8016fcb5..HEAD`; the two chains of round 8, approved | 2 |
| QA Gate 1 | 9 | `venv_skillopt/bin/python -I scripts/graph_update.py` | 0 |
| QA Gate 1 | 9 | `python3 scripts/graph_battery.py`; 14 cases equal the AST | 0 |
| QA Gate 1 | 9 | `venv_skillopt/bin/python -m pytest -q -p no:cacheprovider <each of the 108 files of tests/>`, at `7fbde4b9`: 4942 passed, 1 skipped | 0 |
| QA Gate 1 | 9 | `bash tests/test_installer.sh` | 0 |
| QA Gate 1 | 9 | `venv_skillopt/bin/python -m ruff check .` | 0 |
| QA Gate 1 | 9 | `venv_skillopt/bin/python scripts/quality_audit.py .` | 0 |
| QA Gate 1 | 9 | `python3 scripts/verify_references.py` | 0 |
| QA Gate 1 | 9 | `python3 scripts/check_changelog_tags.py` | 0 |
| QA Gate 1 | 9 | `python3 scripts/check_host_terms.py` | 0 |
| QA Gate 1 | 10 | `venv_skillopt/bin/python scripts/check_fix_reproduces.py --range <sha>^..<sha>` for each of the 23 `fix(` commits of `8016fcb5..e9fce1bc`; 23 OK | 0 |
| QA Gate 1 | 10 | `python3 scripts/check_remediation_chain.py --range 8016fcb5..HEAD`; the two chains of round 8, approved | 2 |
| QA Gate 1 | 10 | `venv_skillopt/bin/python -I scripts/graph_update.py` | 0 |
| QA Gate 1 | 10 | `python3 scripts/graph_battery.py`; 14 cases equal the AST | 0 |
| QA Gate 1 | 10 | `venv_skillopt/bin/python -m pytest -q -p no:cacheprovider <each of the 108 files of tests/>`, at `e9fce1bc`: 4961 passed, 1 skipped | 0 |
| QA Gate 1 | 10 | `bash tests/test_installer.sh` | 0 |
| QA Gate 1 | 10 | `venv_skillopt/bin/python -m ruff check .` | 0 |
| QA Gate 1 | 10 | `venv_skillopt/bin/python scripts/quality_audit.py .` | 0 |
| QA Gate 1 | 10 | `python3 scripts/verify_references.py` | 0 |
| QA Gate 1 | 10 | `python3 scripts/check_changelog_tags.py` | 0 |
| QA Gate 1 | 10 | `python3 scripts/check_host_terms.py` | 0 |
| QA Gate 1 | 11 | `venv_skillopt/bin/python scripts/check_fix_reproduces.py --range <sha>^..<sha>` for each of the 24 `fix(` commits of `8016fcb5..349d9d95`; 24 OK | 0 |
| QA Gate 1 | 11 | `python3 scripts/check_remediation_chain.py --range 8016fcb5..HEAD`; the two chains of round 8 and chain 3 (`c21cdc0b`, `6d77ee5c`), each approved by the human | 2 |
| QA Gate 1 | 11 | `venv_skillopt/bin/python -I scripts/graph_update.py` | 0 |
| QA Gate 1 | 11 | `python3 scripts/graph_battery.py`; 14 cases equal the AST | 0 |
| QA Gate 1 | 11 | `venv_skillopt/bin/python -m pytest -q -p no:cacheprovider <each of the 108 files of tests/>`, at `349d9d95`: 4970 passed, 1 skipped | 0 |
| QA Gate 1 | 11 | `bash tests/test_installer.sh` | 0 |
| QA Gate 1 | 11 | `venv_skillopt/bin/python -m ruff check .` | 0 |
| QA Gate 1 | 11 | `venv_skillopt/bin/python scripts/quality_audit.py .` | 0 |
| QA Gate 1 | 11 | `python3 scripts/verify_references.py` | 0 |
| QA Gate 1 | 11 | `python3 scripts/check_changelog_tags.py` | 0 |
| QA Gate 1 | 11 | `python3 scripts/check_host_terms.py` | 0 |
| QA Gate 1 | 12 | `venv_skillopt/bin/python scripts/check_fix_reproduces.py --range <sha>^..<sha>` for each of the 24 `fix(` commits of `8016fcb5..8aaa3ef2`; 24 OK | 0 |
| QA Gate 1 | 12 | `python3 scripts/check_remediation_chain.py --range 8016fcb5..HEAD`; the three chains of round 11, approved | 2 |
| QA Gate 1 | 12 | `venv_skillopt/bin/python -I scripts/graph_update.py` | 0 |
| QA Gate 1 | 12 | `python3 scripts/graph_battery.py`; 14 cases equal the AST | 0 |
| QA Gate 1 | 12 | `venv_skillopt/bin/python -m pytest -q -p no:cacheprovider <each of the 109 files of tests/>`, at `8aaa3ef2`: 4978 passed, 1 skipped | 0 |
| QA Gate 1 | 12 | `bash tests/test_installer.sh` | 0 |
| QA Gate 1 | 12 | `venv_skillopt/bin/python -m ruff check .` | 0 |
| QA Gate 1 | 12 | `venv_skillopt/bin/python scripts/quality_audit.py .` | 0 |
| QA Gate 1 | 12 | `python3 scripts/verify_references.py` | 0 |
| QA Gate 1 | 12 | `python3 scripts/check_changelog_tags.py` | 0 |
| QA Gate 1 | 12 | `python3 scripts/check_host_terms.py` | 0 |
| Tester Gate 2 | 2 | `FILTER_REPO_BIN="$PWD/venv_skillopt/bin/git-filter-repo" venv_skillopt/bin/python -m pytest -q -p no:cacheprovider` | 0 |
| Tester Gate 2 | 2 | `bash tests/test_installer.sh` | 0 |
| Tester Gate 2 | 3 | `venv_skillopt/bin/python -m pytest -q -p no:cacheprovider <each of the 108 files of tests/>`, at `3719a03e`: 4942 passed, 1 skipped | 0 |
| Tester Gate 2 | 3 | `bash tests/test_installer.sh` | 0 |
| Tester Gate 2 | 4 | `venv_skillopt/bin/python -m pytest -q -p no:cacheprovider <each of the 109 files of tests/>`, at `8aaa3ef2`: 4978 passed, 1 skipped | 0 |
| Tester Gate 2 | 4 | `bash tests/test_installer.sh` | 0 |

---

## 🛑 Abort Criteria

`principal_agent` measures each numbered item of the plan's `## Abort criterion` at
every phase boundary and appends one row per measurement; `scripts/check_plan_closure.py`
reads it at close (`workflows/close_workflow.md` Phase 2.6) and requires at least one
row per criterion. No data rows until the first measurement.

<!--
Criterion: the integer of a numbered item in the plan's `## Abort criterion`.
Command: at least one backticked command.
Exit: an integer.
Observation: what the command showed. A criterion closes only on the observation it
  names; "met by arithmetic" leaves it open.
-->

| Criterion | Command | Exit | Observation |
| :--- | :--- | :--- | :--- |
| 1 | `git log --oneline 8016fcb5..HEAD -- scripts/check_fix_reproduces.py` | 0 | End of Wave 1: no output, G-04 has not run |
| 2 | `git log --oneline 8016fcb5..HEAD -- scripts/merge_json.py claude/mcp.json` | 0 | End of Wave 1: no output, C-01 and C-02 have not run |
| 3 | `python3 scripts/check_gate_log.py --current-sprint` | 0 | Met by R-04 on 2026-12-30, with the reading of Sprint 066 (rounds of both gates count): QA Gate 1 round 1 (R1-1) and Tester Gate 2 round 1 (T1-2) open an `S2`. Neither shows wrong behavior; QG1-1 and QG1-5 corrected them. Re-planned with the human the same day: R-04 stays as it is and Wave 2 goes on |
| 1 | `git log --oneline 8016fcb5..HEAD -- scripts/check_fix_reproduces.py` | 0 | End of Wave 2: no output, G-04 has not run |
| 2 | `bash tests/test_installer.sh` | 0 | End of Wave 2: not met. The install removes the retired entry and keeps the server of the host. QA round 2 and Tester round 2 installed over the three shapes of D5 and over changed entries, and found none wrongly removed or left |
| 3 | `python3 scripts/check_gate_log.py --current-sprint` | 0 | End of Wave 2: not met by a unit of the wave. Order of the rounds: QA 2 opened an `S2` in C-04 (R2-1), QA 3 in C-01 (R3-1), Tester 2 in C-03 (T2-1); no unit has one in two rounds in a row. R3-1 raises R2-2, which QA 2 opened in C-01 as `S3` |
| 1 | `python3 scripts/check_fix_reproduces.py --range <base>..HEAD` in a throwaway repository, with a `pnpm` stand-in | 0 | Wave 3, QA round 4: **met** on the vitest route (R4-1). A `fix(` whose named test passes on the parent got `REPAIRED`. No breach on the pytest route. Real vitest was not run |
| 2 | `bash tests/test_installer.sh` | 0 | Wave 3: not met; no unit of the wave changes the merge |
| 3 | `python3 scripts/check_gate_log.py --current-sprint` | 0 | Wave 3, QA rounds 4 and 5: **met** by G-03, the vitest route of `check_fix_reproduces.py`: R4-1, then R5-1 to R5-3. It was re-planned with the human as QG5-4, and round 6 opened R6-1 and R6-2 in it: **met** again. Work on that route stops; it is re-planned with the human |
| 3 | `python3 scripts/check_gate_log.py --current-sprint` | 0 | Wave 3, QA round 7: **met** again by G-03 (R7-1, R7-2). Rounds 4 to 7 are four consecutive `REJECTED` of `scripts/check_fix_reproduces.py`, so `workflows/remediation_workflow.md` applies: the sprint is blocked until the human decides. The working tree held no uncommitted change, so its Phase 1 had nothing to stash or restore |
| 1 | `git log --oneline 8016fcb5..HEAD -- scripts/check_fix_reproduces.py` | 0 | Close: G-04 was reverted by `b07215e9` after the breach of QA round 4, as the criterion orders; no `REPAIRED` verdict exists |
| 2 | `bash tests/test_installer.sh` | 0 | Close: not met |
| 3 | `python3 scripts/check_gate_log.py --current-sprint` | 0 | Close: not met after QA round 7: no unit opens an `S0`-`S2` in two rounds in a row. QA round 9 opened R9-1 (the graph was not rebuilt), QA round 11 R11-1 (QG10-1), and Tester round 4 T4-1 to T4-3 (tests), with round 12 (`S3`) between the last two |

---

## ✅ Plan Results

`principal_agent` fills this table at close; `scripts/check_plan_closure.py` reads it
and requires exactly one row per data row of the plan's Tests table and per data row
of its Verification table, each with a non-empty Result. No data rows until close.

<!--
Section: `Tests` or `Verification`.
Row: the 1-based index of a data row in that plan table.
Check: the check that row names.
Result: non-empty; the observed outcome.
-->

| Section | Row | Check | Result |
| :--- | :--- | :--- | :--- |
| Tests | 1 | A citation in backticks in `[Unreleased]` is refused (R-03) | Exit 0, 6 cases of `tests/test_check_changelog_tags.py`: `test_unreadable_citation_in_unreleased_exits_2` (`235d0f1c`) |
| Tests | 2 | A `Fixed in` row without a citation is refused (R-03) | Exit 0, 7 cases of `tests/test_check_changelog_tags.py`: `test_fixed_row_needs_a_readable_citation` (`235d0f1c`) |
| Tests | 3 | The queue separates what is classified (R-04) | Exit 0, 5 cases of `tests/test_upstream_intake.py`: `test_classified_entry_is_counted_and_not_listed`, `test_deferred_entry_is_listed_and_marked` (`590a60e8`) |
| Tests | 4 | A host loses the shipped `graphify` server and keeps a changed one (C-01, C-02) | Exit 0, 23 cases of `tests/test_merge_json.py`: `test_created_shape_is_removed`, `test_changed_entry_is_kept_and_reported` (`466053fe`, `bfda98d6`) |
| Tests | 5 | The removal notice names the two scripts, another name and `-I` (C-01) | Exit 0, 2 cases of `tests/test_merge_json.py`: `test_removal_notice_says_how_to_go_on`, `test_other_removal_notice_has_no_graph_advice` (`466053fe`) |
| Tests | 6 | The entry with `-I` at the end is removed (C-01, C-02) | Exit 0: the shape `appended -I` is one of the cases of `test_created_shape_is_removed` in row 4 (`466053fe`) |
| Tests | 7 | The notice of a kept entry without isolation says so (C-01) | Exit 0, 21 cases of `tests/test_merge_json.py`: `test_entry_without_leading_i_is_flagged`, `test_kept_entry_without_the_warning` (`466053fe`) |
| Tests | 8 | A host without `mcp` builds and queries the graph (C-02) | Exit 0 at the close, in a scratch host with `.agents` as a submodule and a Python where `import mcp` fails: `graph_update.py` wrote `graph.json` and `graph_query.py impact backend/b.py` answered `backend/a.py` |
| Tests | 9 | A host with `auto` and `disable` keeps neither (C-03) | Exit 0, 5 cases of `tests/test_install.py`: `test_merge_into_removes_auto_held_with_disable_auto_mode`, `test_nucleus_install_removes_auto_and_says_so` (`a59b44b3`) |
| Tests | 10 | An `auto` without `disableAutoMode` is kept (C-03) | Exit 0, 3 cases of `tests/test_install.py`: `test_merge_into_keeps_default_mode`, `test_nucleus_install_keeps_auto_held_alone` (`a59b44b3`) |
| Tests | 11 | A `fix(` that changes only `requirements.txt` is judged (G-01) | Exit 0, 24 cases of `tests/test_repro_grammar.py`, with `test_replay_judges_a_requirements_only_fix` (`cbbbf73d`) |
| Tests | 12 | The range says how many `fix(` it did not judge (G-02) | Exit 0, 3 cases of `tests/test_check_fix_reproduces.py`: `test_unjudged_fixes_are_counted_and_named_when_nothing_is_judged` and 2 more (`d6648054`) |
| Tests | 13 | Vitest in a subdirectory (G-03) | Exit 0, 2 cases of `tests/test_check_fix_reproduces.py`: `test_vitest_runs_in_the_package_directory_of_the_test`, `test_vitest_uses_the_nearest_package_json` (`ca16cc20`, `e6155990`, `eebda901`) |
| Tests | 14 | A `fix(` with a test repaired later gives `REPAIRED` (G-04) | Not delivered: G-04 (`1c96c796`) was reverted by `b07215e9`, abort criterion 1. The verdict stays `FAILS_AT_COMMIT`; appendix 065 row 30 stays open |
| Tests | 15 | A trailer whose repaired test passes on the parent stays a violation (G-04) | Holds without G-04: the code reads no such trailer. Exit 0, 19 cases of `tests/test_check_fix_reproduces.py` on `FAILS_AT_COMMIT` |
| Tests | 16 | Notes that name only `true` are refused (G-05) | Exit 0, 1 case of `tests/test_check_gate_log.py`: `test_notes_that_only_name_true_are_rejected` (`7a2e98a0`) |
| Tests | 17 | A host sets its first sprint (G-06) | Exit 0, 8 cases of `tests/test_check_gate_log.py`: `test_a_host_value_moves_the_start_of_its_rule` (`360a0ebc`) |
| Tests | 18 | The rounds rule of `check_role_artifact.py` uses the sprint of the host (G-11) | Exit 0, 10 cases of `tests/test_check_role_artifact.py`: `test_host_rounds_start` (`962a6842`) |
| Tests | 19 | `open-sprint` prints the title when it opens and when it repeats (T-01) | Exit 0, 7 cases of `tests/test_session_state.py`: `test_open_sprint_prints_the_title_of_the_sprint_it_opens`, `test_open_sprint_prints_the_title_on_the_idempotent_path` and others (`c20732d0`) |
| Tests | 20 | The boot gives the title of the branch (T-02) | Exit 0, 17 cases of `tests/test_session_start.py` on the title and 22 of `tests/test_session_state.py`: `test_chat_title_of_each_branch_form`, `test_chat_title_survives_an_unusable_state` (`eae980fa`) |
| Tests | 21 | The Cursor rule asks for the common form (T-05) | Exit 0, 2 cases of `tests/test_cursor_adapter.py`: `test_chat_title_rule_asks_for_the_printed_title` (`32d6969f`). Not seen in a Cursor session |
| Tests | 22 | A directory with only bytecode is no skill (G-07) | Exit 0, 6 cases of `tests/test_check_readme_counts.py`: `test_skills_counter_requires_a_skill_md_file` (`eb0dcbab`) |
| Tests | 23 | The tail of a host id is not read as an own finding (G-09) | Exit 0, 10 cases of `tests/test_check_sprint_refs.py`: `test_the_tail_of_a_longer_id_is_not_a_finding`, `test_a_longer_id_and_a_real_id_on_one_line` (`f8ec7f08`) |
| Verification | 1 | `check_changelog_tags.py` | Exit 0, 100 cited SHAs resolved |
| Verification | 2 | `verify_references.py` | Exit 0 |
| Verification | 3 | `check_sprint_refs.py --current-sprint` | Exit 0 |
| Verification | 4 | `check_readme_counts.py` | Exit 0, 31 skills |
| Verification | 5 | `check_host_terms.py` | Exit 0, 0 findings |
| Verification | 6 | `graphify.serve` in `claude/mcp.json` | No output |
| Verification | 7 | `Vendored MCP example` in `rules/graphify.md` | Exit 0, line 26 |
| Verification | 8 | `test_installer.sh` in `workflows/pipeline_workflow.md` | Exit 0, line 24 |
| Verification | 9 | `graph_query.py` in `workflows/start_workflow.md` | Exit 0, line 26 |
| Verification | 10 | `MCP/CLI` in `workflows/start_workflow.md` | No output |
| Verification | 11 | `upstream_intake.py` | Exit 0: 23 entries classified, one deferred entry listed (`S117-mcp-create-pr-interactive-form`) |
| Verification | 12 | `shipped_host_ids` from `v4.46.0` to `HEAD` | 21 ids, with those of R-02 and W-06. The whole update needs the signed tag of the release, so it was not run |
| Verification | 13 | Full suite with `FILTER_REPO_BIN` | Exit 0 at `19d583e4`: 109 files, 4978 passed, 1 skipped (Tester round 5); later commits change only records and documents |

---

## ⚓ Documentation Entry Point Seal
Closing the session state and certifying traceability.

**Strategic Lock**: closed on 2027-01-02; Phase 5 approved on 2026-12-30
**Next Phase**: Phase 6, Wave 3: units landed, QA Gate 1 round 4 `REJECTED`, abort criterion 1 met by G-04. The human chose to revert G-04 (`b07215e9`); QG4-1 to QG4-7 landed. QA Gate 1 round 5 `REJECTED`; abort criterion 3 met by G-03. The replay was re-planned with the human on 2026-12-31 and QG5-3 to QG5-7 landed; `check_remediation_chain.py` exits 2 from `b6cb9603` on, with the A-1 decision recorded in `task_scope.md`. QA Gate 1 round 6 `REJECTED` (R6-1, S1) with the second `remediation-regression` label of the sprint: work on the replay stopped. The human approved its redesign on 2026-12-31 (QG6-1 to QG6-6 in `task_scope.md`) and rule audit rounds 12 to 14 closed with RV-64-49 (S3) open. The human approved the audited text the same day and QG6-1 to QG6-7 landed. QA round 7 `REJECTED` (R7-1, S2, `remediation-regression`), the fourth in a row: the sprint was blocked (`TERMINAL_REMEDIATION_LOOP`) and the human ordered to unblock it on 2026-12-31. Origin: QG6-1 made pytest report equal names by changing the rootdir of the run, instead of comparing the names without the rootdir. Rule audit rounds 15 to 17 each opened an S1 in the text of QG7-1, so the audit loop stopped. The human approved three re-plans; rounds 18 to 23 closed with `S3` only, QG7-1 landed as `eebda901` and QG7-2 as `8fef856c`. QA round 8: `RECORD`, `testifying` (R8-1, S3). Tester round 3: `RECORD`, `testifying` (T3-1, T3-2, S2; T3-3, S3; tests only). The human chose to add those tests, and QG8-1 landed as `1675a2c9`. Wave 4 has landed, W-01 to W-08 and T-01 to T-05. QA Gate 1 round 9 `REJECTED` (R9-1, S2, `charter`): the graph was not rebuilt; it is rebuilt and `graph_battery.py` exits 0. Rule audit round 25 closed with two S3; the human approved, and QG9-1 (`1b33f11a`) and QG9-2 (`7fbde4b9`) landed. QA Gate 1 round 10 `RECORD` (R10-1, S3). The human ordered the correction of `KI-064-13`. Rule audit rounds 26 to 28 on QG10-1 to QG10-4 opened S1, S2 and S2, so the loop stopped, and the human approved the re-plan of QG10-1. Round 29 opened an S2 in the text and round 30 opened none; QG10-1 (`c21cdc0b`), QG10-2 (`64b23244`), QG10-3 (`7fb93137`) and QG10-4 (`e9fce1bc`) landed. QA Gate 1 round 11 `REJECTED` (R11-1, S2, `charter`) on QG10-1. The human approved its re-plan (QG11-1 to QG11-3) and a third remediation chain. Rule audit rounds 31 and 32 opened an S2 each, corrected, and round 33 opened an S3; QG11-1 (`6d77ee5c`), QG11-2 and QG11-3 (`349d9d95`) landed. QA Gate 1 round 12 `RECORD` (R12-1, S3). Tester Gate 2 round 4 `RECORD` (T4-1 to T4-3, S2, tests only). The human ordered their correction (TG4-1 to TG4-4); rule audit round 34 opened three S2, corrected, and round 35 two S3; they landed as `bf6f9b62`, `f4b34d90`, `560ffef3` and `8aaa3ef2`. QA Gate 1 round 13 `APPROVED`. Tester Gate 2 round 5 `RECORD` (T5-1, S3). The human ordered the close on 2027-01-02. Next: `/agents:deployment`, on the word of the human

<!-- A superseded Next Phase stays, reduced to one line naming what superseded it. -->

*Certified under conventional commit standard: feat(scope): message #064*
