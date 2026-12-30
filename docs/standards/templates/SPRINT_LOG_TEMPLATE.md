# 📝 Sprint Log: #{{SPRINT_ID}}
**Session Tracker**: {{SESSION_ID}}
**Role Active**: {{ACTIVE_ROLE}}

---

## 🚦 Session Metadata
| Parameter | Value |
| :--- | :--- |
| **Active Layer** | {{LAYER}} |
| **Strategic Goal** | {{GOAL}} |
| **Intelligence State** | {{INTEL_STATUS}} |
| **Start Time** | {{ISO_START}} |

---

## 🏁 Sprint Progression
Tracking of atomic goals achieved during the session.

- [ ] **Objective 1**: {{DESCRIPTION}}
    - `[x]` Action A
    - `[ ]` Action B (Pending)
- [ ] **Objective 2**: {{DESCRIPTION}}

---

## 🧠 Rule Amendments & Heuristic Harvest
Extraction of knowledge for the **Memory Purge Protocol**.

| Friction Point | Resolution / Workaround | KI ID |
| :--- | :--- | :--- |
| {{FRICTION}} | {{RESOLUTION}} | {{KI_ID}} |

---

## 🚦 Quality Gate

Transcribed here by `orchestrator` from the gate agents' emissions at **Phase 7**
(`workflows/pipeline_workflow.md`; gates emit, they do not write). Leave the table
with **no data rows until Phase 7** — `scripts/check_gate_log.py` (run by `make
verify` and `config/template_gates.json`) rejects any placeholder verdict token,
and a fabricated row would teach authors to invent verdicts
(`config/template_gates.json` `gate_exceptions`).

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
Example (do not uncomment — Phase 7 writes the real rows):
  | QA Agent (Gate 1)     | 1 | REJECTED | instructing | S2 | 1 finding in scripts/x.py. |
  | QA Agent (Gate 1)     | 2 | APPROVED |  | none | ruff + lint clean; structure verified. |
  | Tester Agent (Gate 2) | 1 | RECORD   | testifying | S3 | 701 passed, zero regression; N items recorded. |
  | Tester Agent (Gate 2) | 2 | REJECTED | instructing | S1 | escape: new failure in a module round 1 reviewed. |
-->

| Gate | Round | Verdict | Class | Severity | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |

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

### Remediation notes

The remediator fills this table before re-sending a REJECTED round to its gate, one
row per command run; `scripts/check_gate_log.py` (from sprint 58; a host can change it, `rules/qa_and_testing.md` §4) exits 2 when a
Quality Gate row of Round N >= 2 has no row here for the same Gate and Round N-1.
Leave it with **no data rows** until a gate emits a REJECTED round.
When the Quality Gate table holds a `Unit` column, this table holds it too, in any
position, and a note row counts for its own Gate and unit only. An empty `Unit` cell,
or a missing column, exits 2.

<!--
Gate: repeats the Gate cell of the Quality Gate table (compared case-insensitively).
Round: the REJECTED round being remediated.
Command: at least one backticked command.
Exit: a non-negative integer, read with `$?` on that command alone, never through a pipe.
Example (do not uncomment):
  | QA Agent (Gate 1) | 1 | `python3 -I -m pytest tests/test_x.py` | 0 |
-->

| Gate | Round | Command | Exit |
| :--- | :--- | :--- | :--- |

---

## 🛑 Abort Criteria

`principal_agent` measures each numbered item of the plan's `## Abort criterion` at
every phase boundary and appends one row per measurement; `scripts/check_plan_closure.py`
reads it at close (`workflows/close_workflow.md` Phase 2.6) and requires at least one
row per criterion. Leave it with **no data rows** until the first measurement.

<!--
Criterion: the integer of a numbered item in the plan's `## Abort criterion`.
Command: at least one backticked command.
Exit: an integer.
Observation: what the command showed. A criterion closes only on the observation it
  names; "met by arithmetic" leaves it open.
Example (do not uncomment):
  | 1 | `make verify` | 0 | verify passes at the Phase 3 boundary. |
-->

| Criterion | Command | Exit | Observation |
| :--- | :--- | :--- | :--- |

---

## ✅ Plan Results

`principal_agent` fills this table at close; `scripts/check_plan_closure.py` reads it
and requires exactly one row per data row of the plan's Tests table and per data row
of its Verification table, each with a non-empty Result. Leave it with **no data rows**
until close.

<!--
Section: `Tests` or `Verification`.
Row: the 1-based index of a data row in that plan table.
Check: the check that row names.
Result: non-empty; the observed outcome.
Example (do not uncomment):
  | Tests | 1 | tests/test_x.py passes | 12 passed, exit 0. |
  | Verification | 1 | make verify | exit 0. |
-->

| Section | Row | Check | Result |
| :--- | :--- | :--- | :--- |

---

## ⚓ Documentation Entry Point Seal
Closing the session state and certifying traceability.

**Strategic Lock**: {{LOCK_STATE}}
**Next Phase**: {{NEXT_OBJECTIVE}}

<!-- A superseded Next Phase stays, reduced to one line naming what superseded it. -->

*Certified under conventional commit standard: feat(scope): message #{{SPRINT_ID}}*
