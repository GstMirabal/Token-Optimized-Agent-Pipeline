---
description: "Program queue — the nucleus sprint backlog, 021 to 030, with the measurements that ordered it"
status: "IN_PROGRESS"
version: 1.0.0
---

# Roadmap: Program Queue 021-030

## Status

- **Strategy Lock:** `OPEN`
- **Delivered:** `024` and `025` (`v4.5.0`), `021` (`v4.6.0`), `022` (`v4.7.0`), `023` (`v4.8.0`), `026` (`v4.9.0`, PR #50), `027` (`v4.10.0`, PR #55), `028` (`v4.11.0`, PR #57), `029` (`documentation-truth`, `v4.12.0`, PR #59), `030` (`token-economy-enforcement`, `v4.13.0`, PR #61), `031` (`gate-verdict-classes`, `v4.14.0`, PR #63), `032` (`author-tier-trial`, `v4.15.0`, PR #64), `033` (`implementer-role`, `v4.16.0`, PR #65), `034` (`core-pipeline`, `v4.17.0`, PR #66), `035` (`core-pipeline` C/E/H/F, `v4.18.0`, PR #67), `036` (`core-pipeline` M/L, `v4.19.0`, PR #68), `037` (`core-pipeline` G+S, `v4.20.0`, PR #69), **`038` (`core-pipeline` family-trial, `v4.21.0`, PR #70)**
- **Next / in flight:** **`059` (`efficiency-and-sandbox-regime`) deployed `v4.42.0`** (PR #95 squash `19b9079`, ledger `999e186`, 2026-11-21; work on `ai-sprint/059`, base `main` at `d66aa97`; QA Gate 1 closed at round 34 `RECORD`, Tester Gate 2 at round 9 `RECORD`). Previous: **`058` (`upstream-channel-and-reproduce-first`) deployed `v4.41.0`** (PR #94 squash `873a6c4`, ledger `25bd78e`): the host-to-nucleus upstream channel, the reproduce-first rules and instruments, and Dependabot. Before it: **`057` (`s0-lane-and-defect-block`) deployed `v4.40.0`** (PR #93 squash `da8c120`, seal `a2ce70a`, ledger `b6e399f`, 2026-10-28; work on `ai-sprint/057`, opened 2026-10-24, base `main` at `93bdf1a`) — criteria and S0-S3 severity scale (Wave A), S0 lane measured and stopped at abort criterion 1 (database TCP denied, `KI-057-1`), upstream defect block 1 (hotfix deploy route, single `Repro:` grammar, plan extraction, `block`/`unblock`, changelog tag check), S3 residues and the `install.sh` residue (`KI-057-5`). QA Gate 1 `APPROVED` at round 10 (waves F-K after rounds 1-6, waves L-N after the closeout audit and rounds 8-9); Tester Gate 2 `APPROVED` at round 1. Order decided for the next sprints: `058` upstream channel and reproduce-first rules, `059` sandbox regime, `060` prompt audit.
- **Previously:** **`056` (`sandbox-enumeration-and-instrument-residue`) deployed `v4.39.0`** (PR #90 squash `bb2c683`, seal `648f03f`, ledger `23d5b46`, 2026-10-22; work on `ai-sprint/056`, opened 2026-10-12) — Block E instrument residues (`KI-052-1`, `KI-052-3`, `KI-052-4`, `KI-052-7`, `KI-053-2`) and `KI-055-1`..`KI-055-8`: measured `RA-19` enumeration (`SANDBOX_ENUMERATION.md`, 9 headless sessions), whole-`./.agents` and submodule-gitdir template denies (reduce exposure, not a boundary), `gh` conditioned on the template sandbox. QA Gate 1 `RECORD` at round 3, Tester Gate 2 `RECORD` at round 1. `F-055-N1` stays open. **`055` (`sandbox-restrictions-and-secret-path`) deployed `v4.38.0`** (PR #87 squash `cffb2b3`, ledger `e6aa63e`, 2026-10-11). **`054` (`host-intake-gates-and-sprint-state`) deployed `v4.37.0`** (PR #86 squash `7e1b8de`, seal `3426352`, 2026-10-07; work on `ai-sprint/054`, opened 2026-10-04) — intake of a host's framework-class findings re-measured against `v4.36.0`: block A (gates that passed without measuring: `F-114-N5`, `F-114-N1` with the new `Repro:` trailer and `check_fix_reproduces.py` replay, `F-114-N7`/`KI-053-4`, `F-114-N8`), block B (sprint state: `F-114-N2`, `F-114-N3`, `F-115-N3`, `KI-053-1`), block C (`F-115-N1`, `§8` keys in `pnpm-workspace.yaml`). QA Gate 1 closed `RECORD` at round 4 after a human-approved block re-plan (two `remediation-regression` labels); Tester Gate 2 `RECORD` at round 1. Opened `KI-054-1`..`KI-054-6`. Previously: **`053` (`quality-instruments-and-seal-defects`) deployed `v4.36.0`** (PR #85 squash `a76da3f`, seal `e6526c5`, 2026-10-04; work on `ai-sprint/053`, opened 2026-09-27) — three scopes in one sprint: Wave A (`KI-052-2` seal vocabulary + `KI-052-9` deploy-unlock marker path), Wave B (`KI-050-6` — JS/TS complexity instrument built on a `tree-sitter` dependency) and Wave C (pin `ruff`, add a tracked `ruff.toml`, reach exit `0` on the 176-finding baseline measured on `a706c00` under `ruff 0.16.3`, wire `ruff check .` into `make verify` — closes the ruff backlog at `T3` / `T-046-2` / `KI-047-5` below). **Former Sprint `054` (the Wave C scope) was merged into `053` by the human on 2026-09-27; `054` is no longer a separate sprint and its identifier is retained here only as history (`RA-14`).** Original 2026-09-25 programme decision, kept in place: `053` and `054` queued as two sprints; its baseline figure `190` is superseded by `176` (see `T3`). Delivery of each Wave is recorded in the rows below. Phase 7: QA Gate 1 `REJECTED`/`charter` r1 (JS/TS comment-only rows counted as executable; fixed `a791c5a`) → `APPROVED` r2; Tester Gate 2 `RECORD`/`testifying`. `docs_freshness_check` `BLOCK` resolved via `PIPELINE_AUDIT_REPORT-053.md`; `last_audit_sprint` advanced to 53. 946 tests pass. Four findings routed onward as `KI-053-1`..`KI-053-4` (below). **`052` (`quality-audit-verify-wiring`) deployed `v4.35.0`** (PR #84 squash `d8e6f51`, seal `051b10b`, 2026-09-27; work on `ai-sprint/052`, opened 2026-09-25) — quality_audit baseline measurement + wiring `make quality-audit` into `make verify` at zero violations; `KI-048-1` (`verify_references.py` `check_invocation_coverage` extended to `skills/*/scripts/*.py` and `tests/*.py`, below); the six open upstream findings in `docs/audits/UPSTREAM_FINDINGS_FROM_HOSTS.md`, now all closed; session defects `S052-1`..`S052-5` (this bullet was `S052-5`, now closed). Nine findings routed onward as `KI-052-1`..`KI-052-9` (below), with `KI-052-2` flagged priority: before or with Sprint 053. **`051` (`host-reported-defects-and-a-stale-register`) deployed `v4.34.0` (work `fa65d78`, seal `a5775ce`, 2026-09-25)** — re-verified 26 framework-class findings against a register stale for eleven sprints; fixed the boot's own drift-gate blocking its briefing on `ai-sprint/[ID]`, three `charter`-class regressions that same fix introduced and its own gates caught, `pytest.ini` rootdir bleed into a host's `pyproject.toml`, `H099-3` (`node_delta` `TypeError` on a stored `null`), `loop_guard.py`'s repository-root `task_scope.md` lookup, `F-051-R2` (string sprint ids read as skip) and two TMPDIR-blind tests; updated the Master Ledger per-commit citation rule, `RA-03`/`RA-12`'s IDE-prefix rename timing, and Phase 5's single-`Sprint_ID` Human OK; closed 14 upstream findings, 6 remain open and are the ones `052` above takes. 25 units landed (`W-09` withdrawn, identifier retained per `RA-14`); `make verify` green, 813 tests pass. **`050` (`deterministic-quality-instrument`) deployed `v4.33.0` (seal `f872895`, merge `9133ba9`, 2026-09-24)** — built `scripts/quality_audit.py` (Python-only complexity auditor, closes `KI-049-4`'s Python half) and `session_state.py set-topology` (`topology_version` writer). The JS/TS half was built, gated, and withdrawn — three remediation rounds each found a new silent-compliance defect in a stdlib-only scanner; four consecutive `REJECTED`/`charter` gate verdicts escalated to `remediation_workflow.md`; human invoked the plan's own pre-declared Abort criterion 1 rather than ship a defective guarantee. `agents.md §1` now states plainly that no JS/TS instrument exists. Re-planned as its own sprint: `KI-050-6` below, routed to Sprint `053`, with the five failure families both gates found as its acceptance-test corpus. 11 units + 3 abort units landed; `make verify` green, 805 tests. Section below. **`049` (`cursor-bridge-100`) deployed `v4.32.0` (PR #82, 2026-09-20)** — audited the Cursor integration bridge end to end at explicit human request ("verify it is 100% effective"); found and fixed six defects, five reproduced in an isolated sandbox before being touched (`F-049-1`..`F-049-5`), plus `F-049-7` — two governance files falsely credited two skills with computing a style-score neither computes, caught by `token_economy_agent`'s Phase 5 pre-approval audit before a human signature landed on the false premise, corrected instead of reclassified. 11 planned units landed (`U9` withdrawn at the hold, identifier retained per `RA-14`); `make verify` green, 780 tests pass (748 + 32 new). Real deterministic Python/JS quality auditor routed to `KI-049-4`, Sprint 050, below. Phase 7: QA Gate 1 `REJECTED`/`instructing` r1 (`agents.md` falsely claimed `ruff check .`/`pnpm run lint` "enforced by `make verify`" — 0 hits measured; a function past the 50-line limit; a stale Verdict paragraph) → `RECORD`/`testifying` r2 after remediation (`refactor(`, behaviour-preserving); Tester Gate 2 `RECORD`/`testifying` both rounds, round 2 proving the Gate-1 remediation behaviour-preserving by executing pre-/post-refactor code side by side over 7 stubbed scenarios rather than trusting a green suite. `docs_freshness_check` `BLOCK` resolved via `PIPELINE_AUDIT_REPORT-049.md`; `last_audit_sprint` advanced to 49. Section below. **`048` (`jurisdictional-lock-reconciliation-and-047-residue`) deployed `v4.31.0` (PR #81, 2026-09-18)** — restated `agents.md §2 jurisdictional_lock` from a bare file-count proxy to its invariant (one structural subject per task, disjoint between concurrently in-progress tasks), removing the contradiction with `rules/code_craft.md §6` that made Sprint 046 mislabel a `fix(` commit and Sprint 047 re-pair 7 units mid-execution; propagated across 6 derived statements (`RA-14`). Applied the five findings routed out of 047 (`KI-047-1, 3, 4, 5, 6`) plus one independent `RA-14` defect in `agents/rule_validator.md`. 14 planned units, 13 landed (U9 contingency not triggered, 0 fallout); `make verify` green, 748 tests pass. `KI-047-3` closed only in its anchor-resolution half — the sibling `check_invocation_coverage` extension surfaced 59 undeclared files, 5.9× Abort criterion 2's threshold, routed to `KI-048-1` below. Phase 7: QA Gate 1 `REJECTED`/`charter` r1 (task_scope.md never transcribed; U8's mid-execution rescope not reflected across the sprint's own artifacts; no destination for the deferred 59-item finding) → `RECORD`/`testifying` r2 after remediation; Tester Gate 2 `RECORD`/`testifying` (every modified/added test proven non-vacuous by mutation). One concurrent-agent `.git/index` race during execution, fully recovered in-session (`KI-048-2`). Section below. **`047` (`nucleus-audit-design-remediation`) deployed `v4.30.0` (PR #80, 2026-09-15)** — closed the design-pass bucket of the Sprint 045 audit (`S045-02, 06, 09, 14, 17, 18, 19, 20, 22, 27`) + `KI-045-2` + `KI-046-3` + the submodule-mode anchor-*read* findings + `submodule_purity --ignored`. 23 planned + 6 discovered mid-execution = 29 units, `make verify` green, 747 tests pass. Phase 7: QA Gate 1 `REJECTED`/`charter` r1 (sprint-directory records still claimed 23 units after 29 landed — `RA-14`'s own new sprint-artifact-set clause, added by this sprint's `U1`, violated by this sprint) → `RECORD`/`testifying` r2 (records-only fix, `IMPLEMENTATION_PLAN.md` untouched); Tester Gate 2 `RECORD`/`testifying` (one ambient-checkout-shape test coupling recorded, routed to Extract). A fresh `PIPELINE_AUDIT_REPORT-047.md` was run at close (`docs_freshness_check` `BLOCK` — structural delta since `last_audit_sprint=45` spanned both 046 and 047; `last_audit_sprint` advanced to 47). Section below. **`046` (`nucleus-audit-mechanical-remediation`) deployed `v4.29.0` (PR #79, 2026-09-08)** — applied the 18-row mechanical `S045-*` bucket + `KI-045-1` (Quality Gate table stub in `SPRINT_LOG_TEMPLATE.md`), one atomic commit per file, drafted text only, `agents.md §7` IDs `RA-01`..`RA-18` not renumbered (`RA-04`/`RA-10` → tombstone/pointer in place). Phase 7: QA Gate 1 `REJECTED`/`instructing` r1 (F-046-QA1 — a faithfully transcribed but defective drafted amendment `A4`) → `APPROVED` r2; Tester Gate 2 `RECORD`/`testifying` (T-046-1 closed by `U29` `tests/test_state_mirror.py`; T-046-2 pre-existing). **`045` (`nucleus-ruleset-mechanism-audit`) deployed `v4.28.0` (PR #78)** — full obsolescence audit; 29 `nucleus` rows bucketed 046/047/defer, analysis-only. Both Sprint 045 buckets are now closed. **`044` deployed** `v4.27.0`, **`043` deployed** `v4.26.0`, **`042` deployed** `v4.25.0`, **`041` deployed** `v4.24.0`.
- **Earlier:** **`041` (`bi-harness-bridge-parity`) deployed `v4.24.0` (2026-08-30)** — the portable boot repaired the bridge of Cursor only; a Claude boot reported a mirror that did not exist and installed no git hooks. Also opened, and closed, three cases of a versioned artifact failing the gate that consumes it (`IMPLEMENTATION_PLAN_TEMPLATE.md`, `SKILL_ASSIGNMENT_TEMPLATE.md`, `pipeline_workflow.md` Phase 4.3), each found by following the artifact rather than by auditing it. Hosts pin via `/start` auto-pin to newest `v*`. **`040` deployed** `v4.23.0` (PR #72, 2026-08-27) — cursor-bridge-incremental. **`039` deployed** `v4.22.0` (PR #71, 2026-08-27) — start-close-lifecycle. **`038` deployed** `v4.21.0` (PR #70, 2026-08-26) — `cursor.author` **`glm-5.2`** / `zhipu` / `high`. **`037` deployed** `v4.20.0` (PR #69, 2026-08-26). **`036` deployed** `v4.19.0` (PR #68, 2026-08-26). **`035` deployed** `v4.18.0` (PR #67, 2026-08-26). `034` **deployed** `v4.17.0` (PR #66, 2026-08-26). `033` **deployed** `v4.16.0` (PR #65, 2026-08-25). `032` **deployed** `v4.15.0` (PR #64). `031` **deployed** `v4.14.0` (PR #63). H-004 **deployed** `v4.13.1` (PR #62).
- **Origin:** drafted in an IDE planning mode across one long session, then migrated
  into this repository. That migration is the point: the same session opened with a
  host having lost an approved plan to ephemeral storage, and this document was
  itself being written outside version control while describing the fix for that.
  It could not land until Sprint `024` removed the `.gitignore` exclusion that made
  the nucleus unable to version its own records.

## What this document is

A **program roadmap**, not an Implementation Plan. `agents.md §0` places multi-sprint
material in `roadmaps/` (Future) and execution in `sprints/` (History), so each sprint
extracts its own `IMPLEMENTATION_PLAN.md` at its Phase 1 — which is when the pipeline
says a plan is written.

**IDs are labels, not positions.** Renumbering was the single largest source of defects
in this document's own audit: 15 of 23, because prose references ("the 022 work") escape
every mechanical replacement pass. So when execution order diverges from numeric order,
the order changes and the IDs do not. `024` ran first; `030` is a reassignment, not a
shift.

**Design here, artifacts just in time.** Seven of these sprints are proposals. Writing
nine sets of sprint artifacts now would document a sequence that measurement will
change — and it has, twice: `021` was created mid-session when transcript data showed
session length dominates cost, and `024` was promoted to first when its defect blocked
the program's own opening command.

## The queue

| Order | Sprint | Title | Why here |
| :--- | :--- | :--- | :--- |
| ✅ | **024** | `close-machinery-verdicts` | Delivered `v4.5.0` (PR #40). Three close-machinery controls returned the wrong verdict; the first blocked this program's opening command |
| ✅ | **025** | `jurisdiction` | Delivered `v4.5.0` (PR #41). The rule that a host session never dirties the submodule became a mechanism instead of a sentence |
| ✅ | **021** | `cost-instrumentation` | Delivered `v4.6.0` (PR #44). **A context cycle climbs to 45× its first turn, and compaction resets the axis without reducing the area.** Bounding the climb yields ~50%, tiering ~40% — and without a meter nothing else is measurable |
| ✅ | **022** | `model-tiering` | Delivered `v4.7.0` (PR #45). **Makes everything after it cheaper.** Doing it last means paying the top tier during the two longest sprints |
| ✅ | **023** | `upstream-findings` | Delivered `v4.8.0` (PR #49). **All fourteen units delivered and gate-approved**; sealed 2026-08-24, deployed the same day. `C8`'s deliverable merged separately as PR #48. Its merge gate found a CodeQL alert on `hooks/on_commit.py` — read, verified a false positive, dismissed with its proof — and three siblings on `main` that no one has read; those are in `CHANGELOG.md` under `[4.8.0]` `Known open`. Seven framework-class findings a host reported and could not patch, plus the Implementation Plan's missing location, plus two gates that answered when they did not know |
| ✅ | **026** | `tool-portability` (Cursor) | Delivered `v4.9.0` (PR #50). Migration Gate `M1`–`M7` passed; A3.r affirmed indistinguishability after A3.1 absorbed the `.mdc` probe receipt. Depends on the artifact registry (`C0.2` of `023`) |
| ✅ | **027** | `autonomy-posture` | Deployed `v4.10.0` (PR #55, seal #56, 2026-08-25). Portable Memory/Drift scripts + Claude template (`auto`/`hard_deny`/sandbox/hooks); `F-026-A1` / `F-026-A3` closed |
| ✅ | **028** | `self-improvement-unblock` | Deployed `v4.11.0` (PR #57 + seal #58, 2026-08-25). Host-side agent destinations, `--profile-path`, `routing_class` |
| ✅ | **029** | `documentation-truth` | **Deployed** `v4.12.0` (PR #59, 2026-08-25). README counted set + slash-commands guide + ADR-0003…0007 + T5 + file:line check (f) + deploy-seal gate. `F-093-G1` carried → `031` |
| ✅ | **030** | `token-economy-enforcement` | **Deployed** `v4.13.0` (PR #61, 2026-08-25). Auditor body + consumption trigger + `check_task_scope.py` (`F-026-A2`); trial guide; first author-tier trial destaged 031 → **032** |

### ▶️ Taken by Sprint 042 (`template-gate-parity`) — template/gate divergence

Opened 2026-08-30 during Sprint 041, which hit **three** instances while executing
its own Phases 1, 4.2 and 4.3. Each time, following a versioned artifact's own
instruction produced a blocked gate:

| Artifact | Gate it failed | Repaired as |
| :--- | :--- | :--- |
| `docs/standards/templates/IMPLEMENTATION_PLAN_TEMPLATE.md` | `audit_plan.py` Filter 6 | `041` U10 |
| `docs/standards/templates/SKILL_ASSIGNMENT_TEMPLATE.md` | `check_forge_ladder.py` | `041` U11 |
| `workflows/pipeline_workflow.md` Phase 4.3 | `check_task_scope.py` | `041` U12 |

**The proposal is the instrument, not more repairs**: a `make verify` check that
copies each versioned template into a scratch sprint directory and runs the gate
that consumes it, failing the build when a template cannot pass its own gate.
Sprint 041 deliberately did **not** build it — it is a different concern from
bridge parity, and absorbing it would have been the scope creep the framework
prohibits.

**Taken by Sprint 042** (`template-gate-parity`, approved 2026-08-31):
`scripts/check_template_gates.py` + `config/template_gates.json`, invoked by
`Makefile#verify`. Two additions the sprint's own Phase 1 measured and this
section did not carry: the pairing must be **complete** — a template with neither
a declared pairing nor a typed exception fails the build, or the instrument covers
four files for ever — and a template is paired with the gate that consumes it **at
the phase the template is authored**, since `check_role_artifact.py` exits `2`
against `SPRINT_LOG_TEMPLATE.md` for the correct reason that Phase 7 has not yet
run. The inverse divergence — `check_task_scope.py` has a gate and no template —
stays open here: see *Still open for a later program* below.

**Two traps measured while repairing U11.** `check_forge_ladder.py` decides by
pattern-matching prose, so (a) documenting the repair *in the offending strings'
own words* re-broke it, twice, and (b) a literal example trail (`skills.sh` JSON
with `hit: false`) is itself a trigger. A check built for this must therefore
compare a **rendered copy** in a scratch directory, never lint the template in
place, or it will trip on its own explanatory text.

---

### Still open for a later program — routed out of Sprint 042

Named exclusions from `docs/sprints/042-core-pipeline/IMPLEMENTATION_PLAN.md`
`## Out of scope`. Recorded here rather than in the sprint record, because a
finding whose only home is a sprint record is the loss pattern this whole document
exists against — and because the section directly above just demonstrated the cost
of a status claim nobody re-measured.

| # | Item | Why Sprint 042 could not take it |
| :--- | :--- | :--- |
| **T1** | `check_task_scope.py` enforces a shape for `task_scope.md` and **no `TASK_SCOPE_TEMPLATE.md` exists** — the divergence inverted. Sprint 041 U12 repaired the prose of `pipeline_workflow.md` Phase 4.3 against the script; nothing renders that shape for an author to start from | The instrument renders templates through their gates. It cannot render a template that does not exist. Proposal: author `TASK_SCOPE_TEMPLATE.md` from the shape the script enforces, then add it as a fourth pairing — the check then guards it like the rest |
| **T2** | Workflow **prose** that instructs an author, measured against the gate that judges the result (the `pipeline_workflow.md` Phase 4.3 case) | A workflow is not a renderable template: it produces no artifact a gate consumes, so there is nothing to copy into a scratch directory. Needs a different instrument, not a wider one |
| **T4** | In nucleus mode the `docs_freshness_check` `BLOCK` prescribes refreshing `0_SYSTEM_OVERVIEW.md` / `0_SYSTEM_ARCHITECTURE.md`, which are **host-only by design and absent here**; and `current_sprint.last_audit_sprint`, the field the whole check pivots on, is written by no workflow and no script (`grep -rn "last_audit_sprint" workflows/ commands/` → nothing) | Found at Sprint 042's close, which the `BLOCK` stopped. Resolved for that sprint by actually running `/agents:audit` (`docs/audits/PIPELINE_AUDIT_REPORT-042.md`) rather than incrementing an unowned field, but the gate will stop the next nucleus close the same way. Needs a nucleus-mode remedy the message can name, and an owner for the field. **Sprint 052 hit it again and resolved it the same way**: `docs_freshness_check.py` raised `BLOCK` on the structural delta since `last_audit_sprint: 49`, resolved by running `/agents:audit` (`docs/audits/PIPELINE_AUDIT_REPORT-052.md`, `2e39379`) rather than incrementing the field unowned. Still no writer exists for it |
| **T3** | 193 `ruff` findings across 66 files, repo-wide | **✅ Delivered, Sprint 053 Wave C (former Sprint 054, merged into 053 on 2026-09-27) — baseline 176 → 0.** `ruff` pinned to `0.16.3` and configured by the tracked `ruff.toml` (`2c8bfe3`), guarded by `tests/test_ruff_config.py` (`ce7b194`); the findings cleared by one `style(lint)` commit per file, units `C04`–`C55` (SHAs in `docs/sprints/053-core-pipeline/task_scope.md`, last `a859b9c`); `make verify` runs `ruff check .` (`6667e44`). Re-measure: `venv_skillopt/bin/ruff check .` → exit `0`. **Baseline correction, annotated in place:** this row recorded 190 findings below; the measurement on `a706c00` under `ruff 0.16.3` is **176** — 158 first-party in 52 files plus 18 in the vendored `skills/skill-creator/`, which the human excluded on 2026-09-27 (`ruff.toml` `extend-exclude`, the same 10 paths as `config/quality_audit_exclusions.json`). The 190 was not reproduced by any command. Superseded text, kept: Sprint 041 Phase 7 classified them `RECORD` / `testifying` and Sprint 042 held `ruff` clean only on its two new files. Neither sprint made them worse. **Routed to Sprint 054**, decided 2026-09-25 — pin `ruff`, add a tracked configuration, reach exit `0` on the 190-finding baseline measured under `ruff 0.16.3`, wire `ruff check .` into `make verify`. Sprint 052's Wave 6 refactor surfaced one more `TRY004` at `skills/skillopt/scripts/dataloader.py:61` (`60e148c`, QA Gate 1 `NF-5`) — joins this baseline rather than being fixed ahead of it |

---

### ▶️ Taken by Sprint 043 (`submodule-runtime-parity`) — graphify/venv break under a relocated `.agents`

Not drawn from this queue: four field defects the operator hit while running the
framework as a submodule inside a host.

| # | Defect | Fix |
| :--- | :--- | :--- |
| C-1/C-5 | A Python venv is not relocatable — `venv_skillopt/bin/graphify` and `bin/pip` carry an absolute shebang to the build path, so they `bad interpreter` under any relocated `.agents`. `pip_setup` only rebuilds when `installed.lock` is absent, so a stale venv is never revalidated | `scripts/check_venv_relocatable.py` (new) — whitespace-immune build-path + pip `/bin/sh`-wrapper detection; `start_workflow.md` `pip_setup` runs it every session, `--clear` rebuild on exit `2` |
| C-2 | `start_workflow.md` `read_graph` invoked the `graphify` console-script; `reverse_documentation_workflow.md` and `claude/mcp.json` already used `python -m graphify` | All graphify invocations in `workflows/` and `rules/` use `venv_skillopt/bin/python -m graphify` |
| C-3 | `graphify-out/.graphify_root` holds an absolute path baked at build time | `read_graph` compares it to the checkout root and forces `graphify update . --force` on mismatch |
| C-4 | `read_graph` degraded to recursive grep with no signal when the sandbox denied `graphify update` | `read_graph` and `rules/graphify.md` require a `⚠️ graph unavailable (sandbox/venv)` report to the human — no silent fallback. Full sandbox recovery (auto-retry unsandboxed) is **not** taken: Claude Code owns the sandbox. Related to rider **S** below |
| C-6 | `strict_rule` (no host write to `.agents`) read as contradicting `feedback_upstream` (framework must learn from hosts) | `agents.md §4` rewritten as the single canonical statement: host session *detects and drafts*; the PR is authored from a **separate clone**. `§3 jurisdiction` and `extract_workflow.md` point to it; `SELF_IMPROVEMENT_GUIDE.md` gained a "how the framework learns from a host" section |

**Surfaced for `/agents:extract`**: `check_venv_relocatable.py:75` accepts `str(venv)` (the arg as given) as well as `str(venv.resolve())`, which is loose under a relative `--venv` — unreachable from the shipped invoker, recorded as a decision. Gate-2 round 1 `REJECTED` the first `check_venv_relocatable.py` for a whitespace-path false positive whose prescribed remedy looped; fixed at origin in round 2.

---

### ▶️ Taken by Sprint 044 (`session-start-drift-cigate-host-parity`) — the `/agents:start` → drift → CI-gate path breaks in submodule mode

Not drawn from this queue: four field defects reported from a Claude Code host
session during `/agents:start` → `/agents:reconcile`, plus the two items the
Sprint 043 close surfaced for `/agents:extract` (`check_venv_relocatable.py:75`,
`make graphify-rebuild` offline).

| # | Defect | Fix |
| :--- | :--- | :--- |
| F-BOOT-1 | `session_start.py` `_bridge_permission_denied` recognised only the `.cursor` mirror, so a sandbox-denied `.claude/settings.json` write exited `2` instead of the advisory exit `0` | Predicate takes the target and matches `permissionerror` + that target's mirror marker (`.claude` / `.cursor`) |
| F-BOOT-2 | `--boot` ran `session_state.py claim` / `session_probe.py` with `cwd` = the `.agents` checkout, claiming the gitignored **nucleus** anchor while the host session was never claimed — invisible to `submodule_purity` because the stray anchor is gitignored | The two anchor-writing sub-scripts run with `cwd` = `agents_root().parent` in submodule mode; nucleus mode unchanged |
| F-BOOT-3 | `ci_gate.py` mapped an unreadable protection API to exit `2`, so the `RA-13` gate was impossible to pass on every free-plan private repo (both endpoints HTTP 403) | Both sources `FORBIDDEN` → `RECORD` (testifying, `RA-17`) at exit `0`, naming the `gh pr checks <N>` manual substitute (`RA-13` preserved). `ADR-0014` |
| F-BOOT-4 | `detect_drift.py` counted the routine `docs(state)` anchor commit every close/deploy appends, forcing a no-op `/agents:reconcile` on every session between close and the next tag | A commit whose diff is only `docs/active_state.json` **and** whose subject matches `^docs\(state\)` is dropped from the range |
| C5 | `make graphify-rebuild` used `--mode deep` (needs `GEMINI_API_KEY`), failing at every offline closeout | Recipe is `venv_skillopt/bin/python -m graphify update . --force`; deep rebuild is a documented manual escalation |
| C6 | `check_venv_relocatable.py:75` accepted a `--venv` arg by its literal spelling as well as its resolved form | Dropped the `str(venv) in line` disjunct — behaviour-neutral for the shipped (already-resolved) invoker |

### ▶️ Taken by Sprint 045 (`nucleus-ruleset-mechanism-audit`) — full audit of the framework corpus

Not drawn from this queue: the human rescoped Sprint 045 to a systematic
obsolescence audit of the whole nucleus (`agents.md`, `rules/`, `workflows/`,
`scripts/`/`hooks/`/`skills/`). Analysis-only — it classifies and drafts
amendments, applies none. Four reports under `docs/audits/`
(`NUCLEUS_{RULESET,WORKFLOW,MECHANISM}_AUDIT_REPORT-045.md` +
`NUCLEUS_AUDIT_SYNTHESIS-045.md`).

| Scope | Audited | VIGENTE | MEJORAR | OBSOLETA |
| :--- | :--- | :--- | :--- | :--- |
| `agents.md` §0–§8 + `RA-01`..`RA-18` + 11 `rules/*.md` | 38 | 22 | 14 rows / 9 findings | 2 |
| 12 `workflows/*.md` | 12 | 6 | 6 | 0 |
| 39 scripts + 6 hooks + 34 skills | 79 | 75 | 8 | 0 |

`OBSOLETA` (both always-loaded): `RA-04 FULL_DEPLOYMENT` (0 external citations,
contradicts §6 `orchestrator` + `RA-12` — tombstone, never renumber) and
`RA-10 SUPPLY_CHAIN_SHIELD` (strict subset of §8 — pointer). The synthesis carries
29 actionable `S045-*` rows, all `routing_class: nucleus`, bucketed **046** (18
mechanical) / **047** (10 needing design) / **defer** (1). 0 upstream findings
open. Phase 7: QA + Tester both `RECORD`/`testifying`, no bounce.

**Execution of the approved amendments is a later sprint** — 045 delivered the
evidence and the drafted fixes, not the edits (`strict_rule`: `agents.md` changes
go through a planned sprint unit).

**From the Sprint 045 extract (`nucleus`-class), for the 046/047 batch:**

- `KI-045-1` — `SPRINT_LOG_TEMPLATE.md` ships **no Quality Gate table**, yet
  `RA-17`, `scripts/check_gate_log.py` and this workflow's Phase 2.6 all gate on
  that table's shape and vocabulary, and `make verify` runs the checker. Each
  sprint hand-rolls the table and invents a placeholder; Sprint 045's
  `_(pending)_` reddened `make verify` mid-close (Gate 2 T1). Add the
  `Gate | Round | Verdict | Class | Notes` stub plus a comment naming the
  allowed verdict vocabulary. One-file edit — 046 mechanical bucket.
- `KI-045-2` — **`RA-14` amendment proposal for `rule_validator`**: the
  patch-propagation rule covers a document *revised across sessions*; extend it
  so a deliverable's **headline metrics** (verdict counts, cross-reference
  targets) must be a `grep`-reproducible figure derived from the body register,
  not carried from the author's summary prose. Precedent: Sprint 045 Gate 1 R1
  cited a skill (`react-quality-auditor`) that exists nowhere, and Gate 2 T2
  found the ruleset report's headline `27/9` against a register of `22/14` —
  both author-prose drift the body contradicted, both caught only at the gate.
  `agents.md` / `AUDIT_REPORT_TEMPLATE.md` edits go through a planned sprint unit
  (`strict_rule`), so this is queued for 047, not applied here.

### ▶️ Taken by Sprint 046 (`nucleus-audit-mechanical-remediation`) — the mechanical `S045-*` bucket

Scoped by the human at Planning to **A + B**: the 18 mechanical `S045-*` rows
(`S045-01, 03, 04, 05, 07, 08, 10, 11, 12, 13, 15, 16, 21, 23, 24, 25, 26, 28`)
+ `KI-045-1`. One atomic commit per physical file, drafted amendment text only,
no redesign. `agents.md §7` IDs `RA-01`..`RA-18` **not** renumbered — `RA-04`
(tombstone) and `RA-10` (pointer to §8) are rows in place.

| Group | What landed |
| :--- | :--- |
| `agents.md` ×7 | `RA-04` tombstone, `RA-10` pointer, `install.py` bridge, `legacy_app_auditor.py` auditor, `§2` pathed citations, `§0`/`§3` → pointers, `RA-15`/`RA-16` order restored |
| `rules/` ×3 + `RA-14` propagation ×2 | `token_economy.md` + `pipeline_workflow.md` pathed; `LEGACY_RULE_CONCORDANCE.md` `Rule 66` single authority; `frontend_modular_standard.md` → `Rule Context:` + `§4.1` metadata block; `project_topology.md` nucleus-interpreter line + host-only marks |
| `workflows/` ×3 | `remediation_workflow.md` dead `#functional_lock` anchor repointed; `standardization_workflow.md` Phase 6 gains `0_SYSTEM_ARCHITECTURE.md`; `skill_forge_workflow.md` full `train_runner.py` path + `--profile-path` route |
| mechanisms | `state_mirror.py` bare `except` → stderr; `on_commit.py` / `check_gate_log.py` exit-code docstrings; `merge_json.py` / `cursor_adapter.py` `invoked_by:` tokens; `audit_cursor_era.py` scope note; `config/invocation_exceptions.json` +2 `vendored-reference` |
| `KI-045-1` | `SPRINT_LOG_TEMPLATE.md` Quality Gate stub (header + commented guide, 0 data rows) |

Phase 7: QA Gate 1 `REJECTED`/`instructing` round 1 — **F-046-QA1**: `U15` was a
faithful transcription of drafted amendment `A4`, but `A4` asserted
`0_SYSTEM_ARCHITECTURE.md` is "materialized from their templates" and no such
template exists; fixed round 2 (`SYSTEM_OVERVIEW_TEMPLATE.md` named as the sole
anchor template, no new template created) → `APPROVED`. Tester Gate 2
`RECORD`/`testifying`: **T-046-1** — the one behavioural change (`state_mirror.py`)
had no suite coverage; closed post-gate by `U29` (`tests/test_state_mirror.py`,
704 passed). **T-046-2** — pre-existing `ruff`-not-in-`make verify` gap
(= `S045-02` / T3, routed to Sprint 054). No remediation escalation.
*Annotation, Sprint 053: **T-046-2 delivered** — Sprint 054 was merged into Sprint 053 (Wave C); `make verify` runs `ruff check .` since `6667e44`. See `T3` above.*

### ✅ Taken by Sprint 047 (`nucleus-audit-design-remediation`) — the submodule-mode anchor *read* + the Sprint 045 design-pass bucket

*(Was queued for 045, then 046; not taken by 046 — the human scoped 046 to the
`S045-*` mechanical batch. Delivered here alongside the design-pass bucket.)*

F-BOOT-2 fixed the anchor *write* (claim/probe host-scoped in submodule mode).
The *read* was still framework-anchored: `session_start.py` `load_anchor`
resolved `root / "docs" / "active_state.json"` with `root = repo_root()`
unconditionally, so `/agents:start` in a host printed "docs/active_state.json:
absent or unreadable" over a live host anchor. **Fixed**: a new `anchor_root()`
helper returns `repo_root()` in nucleus mode, `repo_root().parent` in submodule
mode; `build_briefing`'s anchor read routes through it (U14). `detect_drift.py`
itself was found to be **already correctly cwd-scoped** (no root computation at
all — the roadmap's own framing of this item was imprecise); the actual defect
was `session_start.py` invoking it with the framework cwd unconditionally in two
call sites (`section_drift`, `run_boot`), fixed the same way (U28). Adjacent,
pre-existing, same register: `scripts/_mode.is_nucleus()` returned `False`
inside a linked git worktree of the nucleus — **fixed** (U16) by distinguishing
a worktree `gitdir:` (→ the nucleus's own `.git/worktrees/…`) from a submodule
`gitdir:` (→ a superproject), pure filesystem parsing, no `git` subprocess.

**Also delivered, from the Sprint 044 extract (`nucleus`-class):**

- `scripts/submodule_purity.py` gained a `--ignored` flag (U17) scanning the
  anchor paths (`docs/active_state.json`, `.agent_state/`) that plain
  `git status --porcelain` cannot see (nucleus mode short-circuits — its own
  anchor is legitimately gitignored-but-present there). `close_workflow.md`
  Phase 5 prose now names it (U6).
- **`RA-14` amendment applied** (U1): the mandatory patch-propagation grep now
  extends from "the same artifact" to the sprint's **artifact set**, bound to
  the **remediation step** — consolidated with `KI-045-2`'s headline-metrics
  clause into one `RA-14` amendment. Precedent that motivated it (Sprint 044's
  fourth "403/404" spelling caught only at Gate 1 round 2) was echoed by this
  very sprint: Gate 1 round 1 caught 16 stale "23-unit" references the
  sprint's own sprint-directory records left behind after 6 units were
  discovered mid-execution — fixed in round 2 without touching the locked plan.

### ✅ Taken by Sprint 048 (`jurisdictional-lock-reconciliation-and-047-residue`) — routed out of Sprint 047 (Extract, all `routing_class: nucleus`)

Five findings from Gate 1/Gate 2 and the sprint's own retrospective, none applied
in 047 (out of its declared scope; each is small enough for a future mechanical
bucket rather than its own sprint). `KI-047-2` is not a missing sixth row here —
it was absorbed into the `RA-14` amendment Sprint 047 itself already applied
(`docs/sprints/047-core-pipeline/SPRINT_LOG.md:88`), so it correctly has no row
of its own. `KI-047-1` recurs across sprints (Sprint
046 hit the same friction and side-stepped it by mislabelling a commit
`refactor(` instead of `fix(`) — per `extract_workflow.md` `rule_vs_ki`, that
makes it a governance-amendment candidate, not a plain Knowledge Item.

All five rows below — `KI-047-1`, `KI-047-3`, `KI-047-4`, `KI-047-5`, `KI-047-6`
— were applied by Sprint 048 (`jurisdictional-lock-reconciliation-and-047-residue`).

| # | Finding | Proposed destination |
| :--- | :--- | :--- |
| `KI-047-1` | A unit whose commit will be `fix(`-typed must stage its regression test in the same commit (`code_craft.md §6`) — Sprint 047's Work table planned Wave 3 (tests) as a trailing group and had to re-pair 7 units mid-execution once the commit hook enforced it; Sprint 046 hit the identical friction and mislabelled a unit `refactor(` to avoid it | Amend `docs/standards/templates/IMPLEMENTATION_PLAN_TEMPLATE.md`'s `## Work` guidance: a unit whose `Operation` will land as a `fix(` commit is planned as one paired (implementation + test) row from Phase 1, not split across separate Work-table groups |
| `KI-047-3` | `verify_references.py` check (d)'s new `#anchor` fragment resolution (`S045-22`, Sprint 047) found 2 pre-existing broken `invoked_by:` anchors the moment it shipped, the same defect class as `S045-13` — both fixed inside Sprint 047 itself (`docs/sprints/047-core-pipeline/SPRINT_LOG.md:51-52`, units U25 and U26), so no anchor backlog exists. The actual gap is checker **coverage**: check (d) has two halves sharing the same non-recursive tree glob (`workflows/*.md`, `scripts/*.py`, `hooks/*.py`) — `check_invoked_by_anchors` (`#anchor` resolution, ~line 390) and `check_invocation_coverage` (`invoked_by:` presence, lines 234-236) — both missing `skills/*/scripts/*.py` and `tests/*.py` | ✅ Applied by Sprint 048, **anchor-resolution half only** (`jurisdictional-lock-reconciliation-and-047-residue`, unit U8 + paired test, `docs/sprints/048-core-pipeline/IMPLEMENTATION_PLAN.md`) — `check_invoked_by_anchors` now covers `skills/*/scripts/*.py` and `tests/*.py` (0 new findings). `check_invocation_coverage`'s sibling extension was attempted and reverted: it surfaced 59 files with no `invoked_by:` declaration in those trees (mostly ordinary pytest suites and skill helpers never individually required to declare one), over Abort criterion 2's 10-item threshold. That 59-item question is routed below under *Still open for a later program — routed out of Sprint 048* |
| `KI-047-4` / `F-047-QA5` | `scripts/map_workflows.py` `build()` is 57 lines, over `agents.md §1`'s 50-line-per-function limit (measured via AST); the sprint that added the QA-gate-judgment split for this exact limit also introduced this instance of it | Extract the two trailing `lines += [...]` legend blocks into module-level constants next time `map_workflows.py` is opened |
| `KI-047-5` / `F-047-QA6` | 1 new `RUF100` (unused `noqa`) in `tests/test_mode.py:30`, copied from the house pattern in `scripts/_mode.py` which carries the same finding; and `workflows/repository_hardening_workflow.md`'s `S045-19` reshape dropped its old `When` column, so Phase 4's "before any history decision" ordering constraint is no longer stated anywhere in that file | **✅ Both halves delivered, Sprint 053.** First half (`RUF100` in `tests/test_mode.py:30`): folded into the `ruff` backlog and cleared by Wave C (`T3`, baseline 176 → 0; `6667e44` wires `ruff check .` into `make verify`); re-measure `grep -n noqa tests/test_mode.py scripts/_mode.py` → 0 hits. Second half (Phase 4 ordering note in `workflows/repository_hardening_workflow.md`): already delivered by `6540717` in Sprint 048 — Sprint 053 unit `C03` was withdrawn for that reason (the note is present at line 44, "Phase 4 (`alert_triage`) precedes any Phase 7 (`history_rewrite`) decision"). Original text, kept: Fold into the pre-existing repo-wide `ruff` backlog (`S045-02` / roadmap T3, 193→188 findings), **routed to Sprint 054**, decided 2026-09-25; add a one-line ordering note under the `repository_hardening_workflow.md` table |
| `KI-047-6` / `F-047-T1` | `tests/test_session_start.py::test_main_exits_zero_and_respects_line_cap` gained a hidden dependency on the ambient checkout shape via `anchor_root()` (Sprint 047 D8): it patches `repo_root` but not `is_nucleus`, so the suite reds if run from a `.git`-less or submodule-pointer checkout — a position `agents.md §3 strict_rule` already forbids for nucleus work, so it is green in every sanctioned context (nucleus clone, CI, separate clone, worktree) | One-line fix: add `monkeypatch.setattr(session_start, "is_nucleus", lambda: True)`, mirroring the guard `U22` already applied to the sibling test it touched |

---

### Still open for a later program — routed out of Sprint 048 (`jurisdictional-lock-reconciliation-and-047-residue`)

One finding, deferred by the plan's own Abort criterion 2 rather than applied.

| # | Finding | Proposed destination |
| :--- | :--- | :--- |
| `KI-048-1` | `verify_references.py` check (d)'s `check_invocation_coverage` half (lines 234-236) requires every mechanism under its three globbed trees to declare `invoked_by:` or a typed exception. Extending its tree list to `skills/*/scripts/*.py` and `tests/*.py` (alongside the sibling `check_invoked_by_anchors` extension Sprint 048 did land) surfaces **59 files** with no `invoked_by:` declaration and no exception — measured directly during Sprint 048 U8, and 59 ≫ the plan's Abort criterion 2 threshold of 10, so the extension was not applied | **Routed to Sprint 052**, decided 2026-09-25, in progress on `ai-sprint/052` (see `Next / in flight` above). Requires deciding first whether every `tests/*.py` and `skills/*/scripts/*.py` file should individually declare `invoked_by:` (most are ordinary pytest suites or skill helper modules, not standalone mechanisms) or whether `config/invocation_exceptions.json` should carry a blanket, typed exception for one or both trees — a policy question, not a mechanical fix, and sized for its own sprint (59 files) rather than a contingency slot |

---

### Still open for a later program — routed out of Sprint 049 (`cursor-bridge-100`)

One finding sized for its own sprint by the plan's own `## Out of scope`, plus
three minor observations from the Phase 7 round-2 gates — not individually
sized for a sprint, left here so they are not silently lost.

| # | Finding | Proposed destination |
| :--- | :--- | :--- |
| `KI-049-4` | **Delivered (Python), Sprint 050 — `scripts/quality_audit.py`, `make quality-audit`.** JS/TS was built, gated, and withdrawn (Abort criterion 1); see `KI-050-6` below. Original text: `config/invocation_exceptions.json` names `skills/python-quality-auditor` and `skills/js-standardizer` as the instrument behind `agents.md §1`'s Python/JS style-score, `max_indentation` and `max_lines_per_func` rows. Measured during Sprint 049 (`F-049-7`): neither script computes a numeric score, checks indentation depth, measures function length, or exits non-zero | Delivered: stdlib `ast`-based Python auditor, `sys.exit(2)` on violation, standalone `make quality-audit` target (not wired into `verify` — baseline had pre-existing violations, `D5` Branch B, remediation routed to Sprint 052 — see `Next / in flight` above) |
| `KI-050-6` | `scripts/quality_audit.py`'s JS/TS scanner was built in Sprint 050 and withdrawn after four consecutive `REJECTED`/`charter` gate verdicts: three remediation rounds each fixed one silent-compliance defect and surfaced another; the last two (a method named after a JS control keyword; a regex literal desyncing the scanner's string-masking) were present since the instrument's first commit, not remediation regressions. JS/TS's lexical grammar is context-sensitive (regex-literal-vs-division, keyword-vs-identifier) in a way a brace-depth scanner without a real lexer cannot resolve in general | **✅ Delivered, Sprint 053 Wave B.** `tree-sitter` JS/TS scanner, fail closed, in `scripts/quality_audit.py` (`eb6a23b`); pins in `requirements-quality.txt` (`3b5af3f`) included by `requirements-core.txt` (`420215c`); the five failure families as the acceptance corpus in `tests/test_quality_audit.py` (`7eb04aa`, `c787820`); installed by CI via `.github/workflows/ci.yml` (`ea0287a`). Re-measure: `venv_skillopt/bin/python -m pytest tests/test_quality_audit.py`. Original text, kept: **Routed to Sprint 053**, decided 2026-09-25. Build the JS/TS complexity instrument on `tree-sitter`, a real lexer, rather than the withdrawn stdlib-only scanner (`rules/code_craft.md §7` justified dependency). Acceptance-test corpus already exists: the five failure families found by hand in Sprint 050's Phase 7 rounds 2-3 (arrow over-detection, unenclosed module-level callbacks, nested-arrow depth loss, control-keyword method names, regex-literal masking desync) |

Minor, no dedicated sprint — noted at Phase 7 round 2, small enough to pick up
opportunistically the next time these files are touched:

- `agents.md §1 max_lines_per_func` states "50 lines" without a unit (raw span vs. executable lines); `scripts/cursor_adapter.py:480 install_cursor_bridge` sits ambiguously against it (56 raw / 28 executable) — an `§1 unambiguous_action` gap ("magnitudes without a unit").
- `tests/test_audit_cursor_models.py`'s three `test_run_report_*` cases (Sprint 049 `U7`) assert only the returned `author_discrepancy` boolean, no `capsys` — behavior-preservation across the Gate-1 remediation refactor was proven by an independent side-by-side execution at Gate 2 round 2, not by these tests. One `capsys` assertion per case would close the gap.
- `scripts/audit_cursor_era.py`'s derived Cursor-era window (`D5`) correctly excludes sprint 026 — it predates the `tool `x`` Session-line convention introduced in Sprint 041 — despite 026's own `SPRINT_LOG.md` documenting real Cursor/Composer gate activity. Accepted as a design-boundary tradeoff of evidence-based derivation (Tester Gate 2 round 1), not a defect.

---

### Still open for a later program — routed out of Sprint 052 (`quality-audit-verify-wiring`)

Eight findings from Sprint 052's Phase 7/close (`docs/sprints/052-core-pipeline/PHASE_REGISTER.md`
*Extract results*), none sized for a dedicated sprint of its own except where noted.

| # | Finding | Proposed destination |
| :--- | :--- | :--- |
| `KI-052-1` | `scripts/docs_freshness_check.py`'s `is_adr_superseded()` regex `^\s*Status:\s*Superseded` never matches this repository's actual ADR format, `**Status**: \`Superseded by ADR-XXXX\``, so a C4 override citing a superseded ADR never `WARN`s — found during `U8a` (`ADR-0015` → `ADR-0017`), untested | A later sprint of this programme; fix the regex, add a fixture ADR pair asserting the `WARN` fires. **Routed to Sprint 056 (block E)**, decided 2026-10-05 |
| `KI-052-2` | Two spellings of the sprint seal: `scripts/session_probe.py:243` compares `current_sprint.status` to the literal `"CLOSED"` while `release()` (`059ed9e`) writes `CLOSED_SUCCESSFULLY`, so that hygiene check can never fire; `open-sprint` refuses a legacy anchor whose `current_sprint` carries no `status` or `"CLOSED"` — every host upgrading past `059ed9e` is refused on its next `open-sprint` (Tester Gate 2 `NF-3`); docstrings still say `CLOSED` (`NF-4`) | **✅ Delivered, Sprint 053 Wave A.** `SEALED_STATUSES` (legacy `"CLOSED"` still accepted) in `scripts/session_state.py` (`d0362a7`, with paired test in `tests/test_session_state.py`); `open-sprint` refusal names `release`; docstrings say `CLOSED_SUCCESSFULLY`; `scripts/session_probe.py` hygiene check compares against `SEALED_STATUSES` (`e079df2`). Re-measure: `venv_skillopt/bin/python -m pytest tests/test_session_state.py tests/test_session_probe.py`. Original text, kept: **Priority: before or with Sprint 053** — a host upgrading the pin between now and then hits the `open-sprint` refusal on its very next sprint open |
| `KI-052-3` | `scripts/verify_references.py` check (d) precision gaps found at QA Gate 1 round 2: the dotted `scripts.<stem>` token and cross-path filename mentions can cover a script (`NF-1`); any `invoked_by:` substring counts and seeds the import fixpoint (`NF-2`). The real tree resolves correctly today — these are false-negative risk, not a present miss | A later sprint of this programme; tighten token matching to whole-token/word-boundary rules. **Routed to Sprint 056 (block E)**, decided 2026-10-05 |
| `KI-052-4` | `tests/test_root_resolution.py:69` asserts `_mode.is_nucleus()` against a predicate that does not account for a linked git worktree, so the test fails whenever Gate 2 checks out its baseline in a worktree (Tester Gate 2 `T2-1`); predates Sprint 052 | A later sprint of this programme; assert against the worktree-aware predicate `scripts/_mode.py:52-76` already implements. **Routed to Sprint 056 (block E)**, decided 2026-10-05 |
| `KI-052-5` | `docs/sprints/052-core-pipeline/SPRINT_LOG.md` was not created at Phase 3 as `pipeline_workflow.md` names; nothing detected the absence until Phase 7 needed a place for gate rows, because `hooks/on_commit.py` Guard 5 (`23e4889`) checks `task_scope.md` only | A later sprint of this programme; extend Guard 5 to require every required Phase 3-4 registry artifact, not only `task_scope.md` |
| `KI-052-6` | Rule-amendment proposal: two refactor subagents ran `git stash` on the shared working tree during Wave 6 despite the standing prohibition (no work lost, verified both times) — no automated guard exists against it during a multi-lane refactor wave | A later sprint of this programme; refuse `git stash` from subagents via a hook or an `implementer_agent`/`skill_architect` profile rule |
| `KI-052-7` | `skills/env-shielding-auditor/README.md:41` names `scripts/shield_audit.sh`, which does not exist — found by `U20`'s invocation-coverage residue pass, outside Sprint 052's declared scope | A later sprint of this programme; either write the script or correct the README. **Routed to Sprint 056 (block E)**, decided 2026-10-05 |
| `KI-052-8` | No `PHASE_REGISTER_TEMPLATE.md` exists in `docs/standards/templates/`, unlike every other Phase-numbered deliverable this queue's programme tracks | A later sprint of this programme; author the template from the Phase 8 contract (`workflows/pipeline_workflow.md:24`) and this sprint's `PHASE_REGISTER.md` as the worked example |
| `KI-052-9` | In nucleus mode the `hooks/on_commit.py` push guard (`DEPLOY_UNLOCK = Path(".agents/.deploy_unlock")`, `is_blocked_push`) resolves the marker against the host layout, so `deployment_workflow.md` `deploy_unlock` can only be satisfied in the nucleus by creating a stray `./.agents/` directory. That is how the Sprint 052 ledger-seal push to `main` (`051b10b`) was unlocked: the marker was created immediately before the push and removed immediately after; both paths are gitignored. Same nucleus/host asymmetry class as `T4` | **✅ Delivered, Sprint 053 Wave A.** `hooks/on_commit.py` resolves the marker through `scripts/_mode.py` at call time and the blocked-push message names the mode's path (`29744a4`, with paired test in `tests/test_on_commit.py`); `workflows/deployment_workflow.md` `deploy_unlock` names both paths — nucleus `./.deploy_unlock`, host `.agents/.deploy_unlock` (`48386c7`). Re-measure: `venv_skillopt/bin/python -m pytest tests/test_on_commit.py`. Original text, kept: Found at Sprint 052 deployment (`ledger_seal` push). Resolve the marker path through `scripts/_mode.py` (nucleus → repository root `.deploy_unlock`, host → `.agents/.deploy_unlock`) with a paired test in `tests/test_on_commit.py`; update `deployment_workflow.md` `deploy_unlock` to name both paths. A later sprint of this programme |

---

### Still open for a later program — routed out of Sprint 053 (`docs/sprints/053-core-pipeline/`)

Four findings from Sprint 053 (`KI-053-1` from Wave B/C; `KI-053-2`..`KI-053-4` routed at close by `extract_workflow.md`, all `routing_class: nucleus`).

| # | Finding | Proposed destination |
| :--- | :--- | :--- |
| `KI-053-1` | A host venv that already holds `installed.lock` never reinstalls when the requirement set changes, so it never receives `requirements-quality.txt` (the `tree-sitter` pins and `ruff`, Sprint 053 `B1`/`B2`). `workflows/start_workflow.md` `pip_setup` installs only when the lock is absent. Visible, not silent: `scripts/quality_audit.py` exits `2` naming the install command when the JS/TS dependency is missing | **✅ Delivered, Sprint 054** (commits `1bc9462`, `e8132ea`, `5e823a9`; follow-ups `818624b`, `2248cc9`; `docs/sprints/054-core-pipeline/IMPLEMENTATION_PLAN.md` `D12`). `scripts/install_lock.py` hashes the requirement set into `installed.lock`, `session_start.py` reports a stale lock as a boot advisory, and `start_workflow.md` reinstalls on a changed hash. Re-measure: Tester Gate 2 round 1 at `ae5c732` (1024 passed, `make verify` exit `0`); `venv_skillopt/bin/python -m pytest tests/test_install_lock.py` (refusal tests assert the `[FAIL] install_lock:` line since `8c6cb34`). Original text, kept: A future core-pipeline sprint of this programme; make the lock compare a hash of the requirement set (`requirements-core.txt` plus the files it includes) instead of testing presence, so `pip_setup` reinstalls when the hash changes. Paired test asserting a changed requirement set invalidates the lock |
| `KI-053-2` | The definition of "rows covered by statement nodes" in Sprint 053 Design `D3` is undecided in two ways (QA Gate 1 observations O1 and O6, `docs/audits/PIPELINE_AUDIT_REPORT-053.md`). (a) In JS/TS a function nested inside an expression (a callback argument, a method in an object literal) has its body rows counted in the enclosing unit as well as in its own, while the Python path treats a nested `def` as a boundary. (b) Comment-only and blank rows *inside* a multi-row statement (an object literal, JSX `{/* */}`) still count in both Python and JS/TS, while `agents.md §1` `max_lines_per_func` says comment-only lines are excluded | **Routed to Sprint 056 (block E)**, decided 2026-10-05. Original text, kept: A future core-pipeline sprint of this programme; decide the definition once, then align `scripts/quality_audit.py` (both the Python and the JS/TS path, with tests) and the `agents.md §1` wording to it. Both gaps over-count only — they can produce a false violation, never silent compliance |
| `KI-053-3` | Rule-amendment proposal for `RA-14` (`routing_class: nucleus`; route to `rule_validator`, `extract_workflow.md` `rule_vs_ki`): when a sprint changes a governance fact (what a gate runs, what an instrument measures), the propagation grep spans the whole repository — at least `config/`, `README.md`, `CONTRIBUTING.md`, `rules/`, `workflows/` and `skills/*/SKILL.md` — not only the edited file or the sprint artifact set. Evidence: Sprint 053 `D01`/`D02` grepped only their own file; the close audit found `config/invocation_exceptions.json` (fixed in `9585d6b`) and `README.md:91` (fixed in `86020d0`) contradicting the delivery. Sprint 052 had the same class (`rules/project_topology.md`, fixed in `81b557a`). Recurs across sprints | A future core-pipeline sprint of this programme; `rule_validator` amends the `agents.md §7` `RA-14` row to widen the propagation grep from the sprint artifact set to the repository paths listed, then greps `agents.md`, `workflows/` and `rules/` for other statements of the clause (`RA-14`) **Further evidence, Sprint 054 close**: QA Gate 1 rounds 2 and 3 were both lost to a wording remediation that corrected one mention and left another in the same paragraph (`R2-1`, `R3-1`); the RA-14 grep was performed by the gate, not the author. Propose that the amendment also binds the grep to every remediation of normative text **before** the gate is re-run, with the result recorded in the sprint log (as the Sprint 054 re-plan did). |
| `KI-053-4` | The Implementation Plan `## Tests` table's "Fails against the current tree?" column is asserted, not measured. Sprint 053 Tester Gate 2 (`R1`) found a row claiming a base failure for a test that already passes at `a706c00` (corrected in the plan, `c6139a4`) | **✅ Delivered, Sprint 054** (commits `911956a`, `cae587c`, `4983aaf`, `71bccfc`; `docs/sprints/054-core-pipeline/IMPLEMENTATION_PLAN.md` `D6`). The plan template carries `Observed at base`, `Dry run` and `Positive control` columns, `audit_plan.py` checks them (header-gated), and Phase 5 requires the recorded checks. Re-measure: Tester Gate 2 round 1 at `ae5c732` (Verification rows 1-7 met, row 6 against its human-acknowledged restated text); `venv_skillopt/bin/python -m pytest -q tests/test_token_saver_auditor.py`. Original text, kept: A future core-pipeline sprint of this programme; amend `workflows/pipeline_workflow.md` Phase 1 or `docs/standards/templates/IMPLEMENTATION_PLAN_TEMPLATE.md` so that each "Yes" row names how the base failure was observed (the command run at the base commit) or is marked unverified |

---

### Still open for a later program — routed out of Sprint 054 (`docs/sprints/054-core-pipeline/`)

Three routing entries decided at Sprint 054 unit `W02` on 2026-10-05: two blocks that the approved plan
excludes (`IMPLEMENTATION_PLAN.md` `## Out of scope`), and one new finding opened by Design `D3`.

| # | Finding | Proposed destination |
| :--- | :--- | :--- |
| `F-115-N2` (absorbs `F-114-N6`) | Host-reported sandbox findings `S-1`..`S-8`: sandbox template, installer, `RA-09` secrets mechanism, tree walkers, TLS proxy, pnpm store, browser, and the sandbox known-failure table. It changes the `RA-09` secrets contract, a design decision with competing options | **Block D, Sprint 055.** First step: re-measure each of `S-1`..`S-8` inside the nucleus's own sandbox, because the reports were measured in a host. Touches `claude/settings.hooks.json`, `scripts/install.py`, `agents.md` `RA-09`, `rules/project_topology.md`, `rules/graphify.md`, `rules/qa_and_testing.md` |
| `KI-053-2`, `KI-052-1`, `KI-052-3`, `KI-052-4`, `KI-052-7` | The nucleus's own instrument residue; each is stated in its row in the Sprint 053 and Sprint 052 sections above | **Block E, Sprint 056**, decided 2026-10-05 |
| `KI-054-1` | `scripts/check_fix_reproduces.py` replays `pytest` only (Sprint 054 Design `D3`). A staged test file with no runner (`.ts`, `.js`, ...) is reported `UNREPLAYED` and the script exits `2`, unless the commit carries `Repro: manual — <SPRINT_LOG section>`. A host that fixes JS/TS code has no automated replay | A later core-pipeline sprint adds a JS/TS runner to `scripts/check_fix_reproduces.py`. Reference: the reporting host's implementation links the main checkout's `node_modules` into the temporary worktree. Until it lands, a host uses `Repro: manual` or its own replay script |
| `KI-054-2` | The Phase 7 gate commands are written only in their nucleus form (`python3 scripts/check_fix_reproduces.py`, `python3 scripts/check_gate_log.py`, `python3 scripts/check_role_artifact.py`) in `agents/qa_agent.md`, `workflows/pipeline_workflow.md` Phase 7 and `rules/code_craft.md` §6. From a host root those paths do not resolve — the same host-blind class Sprint 054 fixed for the start command (`F-115-N3`, Design `D11`). Found by Sprint 054 QA Gate 1 round 2 (`R2-4`), pre-existing for every Phase 7 command, out of that sprint's scope | A later core-pipeline sprint; write each Phase 7 command in both forms (host `python3 .agents/scripts/...`, nucleus `python3 scripts/...`), or give the gate scripts one mode-aware entry point, then grep `agents/`, `workflows/` and `rules/` for every other `python3 scripts/` instruction a host operator follows |
| `KI-054-3` | Two escalation thresholds for one count: `workflows/pipeline_workflow.md` Phase 7 escalates to `remediation_workflow.md` "on the third consecutive `REJECTED` of the same logic block", while `remediation_workflow.md` Phase 0 triggers at "**>3** consecutive" (the fourth); `rules/qa_and_testing.md:12` ("3 sequential logic attempts"), `workflows/reconciliation_workflow.md:15` ("three consecutive rejections"), `agents/principal_agent.md:24` ("third consecutive rejection"), `agents.md:150` (`RA-01`, ">3 consecutive `REJECTED`") and `agents.md:27` (lazy-load trigger "after 3 consecutive failures") carry further variants (list completed by Sprint 054 QA Gate 1 round 4 `R4-1`; grep again before resolving). Sprint 054 met the third REJECTED with every change committed and a clean tree, where that workflow's stash/restore/clean sanitises nothing, and the human chose a re-plan instead (`docs/sprints/054-core-pipeline/SPRINT_LOG.md`) | A later core-pipeline sprint; decide one threshold, state it once (`RA-14`), and say what `remediation_workflow.md` does when the failure is in committed governance text rather than in a corrupted working tree |
| `KI-054-4` | Claude Code loads `agents/*.md` profile definitions once per session. Sprint 054 QA Gate 1 round 4 was dispatched with the `qa_agent.md` wording loaded at session start, not the committed `383e473` text (`R4-2`); a gate that must apply a just-edited profile silently runs the old one. Routed at close by `extract_workflow.md` (`routing_class: nucleus`) | A later core-pipeline sprint; state in `workflows/pipeline_workflow.md` Phase 7 that a gate whose profile changed in the sprint is dispatched from a session started after that commit (or passes the committed profile text in its prompt), and say how the orchestrator detects the case (`git diff <base>..HEAD -- agents/`) |
| `KI-054-5` | The Phase 4.1, 4.3 and Phase 8 writer profiles (`agent_orchestrator`, `rule_validator`, `doc_orchestrator`) hold no `Bash`, so none can run the check that validates its own deliverable (`check_forge_ladder.py`, `check_task_scope.py`, `detect_drift.py` over the `[Unreleased]` citations); in Sprint 054 the parent ran every one of them. Routed at close (`routing_class: nucleus`) | A later core-pipeline sprint; decide per profile whether to grant a narrowly scoped `Bash` for its own check, or name the parent as the check's invoker in `pipeline_workflow.md` Phases 4.1/4.3/8 so the hand-off is a declared step rather than an improvisation |
| `KI-054-6` | Rule-amendment proposal for `rules/qa_and_testing.md` (`rule_validator`): a test that runs a script through `subprocess` and asserts only `returncode == 2` passes when the script is absent, because the Python interpreter also exits `2` when it cannot open a file (Sprint 054 Tester Gate 2 `T2-1`: six such tests in `tests/test_install_lock.py` were green at the base, before the script existed; fixed in that file only). Routed at close (`routing_class: nucleus`) | A later core-pipeline sprint; amend `rules/qa_and_testing.md` so a subprocess exit-code assertion also asserts output only the script under test produces, then grep `tests/` for bare `returncode == 2` assertions on subprocess-run scripts |

### Still open for a later program — routed out of Sprint 055 (`docs/sprints/055-core-pipeline/`)

Seven routing entries decided at the Sprint 055 close extract (2026-10-11, human-confirmed at Phase 2.5) plus `KI-055-8` from its deployment, all `routing_class: nucleus`.

| # | Finding | Proposed destination |
| :--- | :--- | :--- |
| `KI-055-1` | `F-055-N1` (`docs/audits/UPSTREAM_FINDINGS_FROM_HOSTS.md`): unsandboxed execution entry points remain agent-writable — hooks putting the writable `.agents` root on `sys.path`, `core.fsmonitor` in `.git/modules/.agents/config` honoured by hook and human `git`, MCP launchers, subagent `hooks:`, agent-writable `make` recipes, bare `python3` in hooks, writable governance files (Q1-Q5, Q7, Q11). Deliverable: the measured enumeration `agents.md` `RA-19` requires | **Sprint 056** |
| `KI-055-2` | Q8: `scripts/install.py` keeps host-added `sandbox.excludedCommands` entries silently, though any entry is an escape (`SANDBOX_MEASUREMENT.md` §9 `A3`); warn or refuse | **Sprint 056** |
| `KI-055-3` | `prune_rendered_exclusions` residue: Q9 (`RENDER_OWNED_RE` misses host paths with spaces), Q10 (test type hints/docstrings, missing `Edit(/.agents/venv_skillopt/**)` pin in `tests/test_template_sandbox.py`, non-dict `settings.local.json` crash), T2-1 (docstring overstates the regex) | **Sprint 056** |
| `KI-055-4` | R5-4: `scripts/branch_sovereignty.py`, `scripts/ci_gate.py`, `scripts/session_probe.py` call `gh` from agent-driven steps; their sandbox behaviour is undocumented in the `rules/project_topology.md` table | **Sprint 056** |
| `KI-055-5` | Documentation residue: R7-4 (`workflows/pipeline_workflow.md:16`, `README_TEMPLATE.md:91` do not say who runs `with_env.py` for its three names), R7-5 (`agents/devops_agent.md:16` does not cite the residual-risk row), `PIPELINE_AUDIT_REPORT-055.md` F1-F4 | **Sprint 056** |
| `KI-055-6` | Rule-amendment proposal for `RA-19` (`rule_validator`): extend the ban from boundary claims to prescribed safety procedures (pre-checks, "hardened" routes) without the enumeration — Sprint 055 QA round 5 measured that the prescribed human `git -C .agents status` pre-check ran an agent-set `core.fsmonitor` | **Sprint 056**, `rule_validator` |
| `KI-055-7` | `PIPELINE_AUDIT_REPORT-055.md` F5: `current_sprint.last_audit_sprint` is written by no script; it is advanced by hand in the gitignored anchor | **Sprint 056** (instrument) |
| `KI-055-8` | `agents.md` `RA-09`, `workflows/deployment_workflow.md` (`pr_flow`, `github_release`, the sandbox note) and `rules/project_topology.md` §4 state that every `gh` call is human-run without the condition that justifies it (under the template sandbox `gh` fails `x509` and no exclusion may exist, `N1`); in an unsandboxed session the rule blocks a safe agent-run deploy. Scope the wording to "under the sandbox" (Sprint 055 deployment deviation) | **Sprint 056** |

### Still open for a later program — routed out of Sprint 056 (`docs/sprints/056-core-pipeline/`)

Seven routing entries decided at the Sprint 056 close extract (2026-10-22, human-confirmed at Phase 2.5) plus `KI-056-8` from its deployment, all `routing_class: nucleus`.

| # | Finding | Proposed destination |
| :--- | :--- | :--- |
| `KI-056-1` | Permission-prompt load (human direction 2026-10-21 and 2026-10-22): sessions ask for too many permissions and the Sprint 055/056 sandbox restructuring, meant to reduce prompts, increased them. Measure the prompts of a real nucleus and host session; review `agents.md` `RA-09`, the `gh` row of `rules/project_topology.md` §4 and the template denies against the fewer-prompts goal (keeping `RA-19`); make the nucleus `make verify` runnable from a sandboxed host (`scripts/py_compile_tree.py` writes `.pyc` and `skills/mass-standardizer/scripts/generate_manifest.py` rewrites `skills/manifest_skills.json` inside the write-denied `./.agents`); state the `git -C .agents fetch` cost of `7f23fa4` (QA2-3); absorbs `KI-054-5` | **Closed in Sprint 059** except its absorbed `KI-054-5`, which stays open in its own row above (no Sprint 059 unit touched the writer profiles). Prompts counted: `scripts/prompt_count.py` (`42b50fb`), baseline `PROMPT_MEASUREMENT.md` (`7c532f9`); `make verify` runnable from a sandboxed host: `scripts/py_compile_tree.py` no longer writes `.pyc` (`3bf95be`), `generate_manifest.py --check` (`7f3b89f`), `Makefile` wired to both (`08ff122`); nucleus `sandbox` block with `autoAllowBashIfSandboxed` (`ad9c7ef`); `git -C .agents fetch` cost stated in `rules/project_topology.md` (`ece484b`) |
| `KI-056-2` | `scripts/check_fix_reproduces.py` lists `.json` in `NON_SOURCE_SUFFIXES`, so a `fix(` commit whose only non-test file is `.json` is skipped silently and the summary count omits it (Tester Gate 2 `RG2-2`: `7f23fa4`, `bb2463a`, `a6d5687` replayed by hand) | **Closed in Sprint 057** (`80a2317`; shared grammar `02fbf78`) |
| `KI-056-3` | Hosts installed before `bb2463a` keep the retired per-subtree deny entries next to `./.agents`: harmless but never pruned, because `RETIRED_VALUES` in `scripts/merge_json.py` does not list them. Same class: hosts bridged before Hotfix `H-007` keep the retired `git-sync-agent` entry in `.mcp.json` (a map key, which `RETIRED_VALUES` cannot express today) | **Closed**: the subtree denies in Sprint 057 (`6f73ff2`), the `git-sync-agent` entry by Hotfix H-008 (`ab13d29`, PR #92, `RETIRED_MCP_SERVERS`) |
| `KI-056-4` | `scripts/session_start.py` `_refresh_bridge_lock` would raise an uncaught `PermissionError` under the whole-`./.agents` deny if reached in the sandbox (not reached in sessions 2-4: the unsandboxed `SessionStart` hook refreshes the lock first) | **Closed in Sprint 057** (`b3356df`) |
| `KI-056-5` | The `B5` refusal message of `scripts/install.py` (`afe4552`) suggests the deprecated `install.sh` shim through `install_command()` | **Closed in Sprint 057** (`b060ddd`; whole `install.sh` residue `KI-057-5`, W40-W59) |
| `KI-056-6` | Next CLI re-measurement (`Measuring CLI` row): probe by operation the unprobed `E16` members (`.claude/CLAUDE.md`, `CLAUDE.local.md`, nested `CLAUDE.md`, `.claude/output-styles/`), the `.agents` subtrees whose sandbox refusal is inferred by containment from `D01`-`D09`, and the unexercised `Edit(/.git/modules/.agents/**)` rule (QA3-2, QA3-4, QA2-4; `SANDBOX_ENUMERATION.md`) | **Closed in Sprint 059**: `docs/sprints/059-core-pipeline/SANDBOX_ENUMERATION.md` (`01e92b8`, `cf0483c`, `5a88e46`). Cases that document marks `unmeasured` stay recorded there, not here |
| `KI-056-7` | `skills/env-shielding-auditor/README.md` badge says "Built With: Bash" for a Python script | **Closed in Sprint 057** (`b60334c`) |
| `KI-056-8` | The Sprint 056 `[Unreleased]` insertion (`944484d`) overwrote the `## [4.38.0] - 2026-10-11` header of `CHANGELOG.md`, fusing its date onto the last 056 bullet; `make verify`, `scripts/detect_drift.py`, both gates and CI passed, and `session_state.py set-topology` silently derived `4.37.0`. Found at `ledger_seal` and repaired in `23d5b46`. Add a check that every tag `vX.Y.Z` has a `## [X.Y.Z]` section and versions descend | **Closed in Sprint 057** (`scripts/check_changelog_tags.py` `ff05b73`, wired into `make verify` `b5c055d`) |

### Still open for a later program — routed out of Sprint 057 (`docs/sprints/057-core-pipeline/`)

Five routing entries decided at the Sprint 057 close extract (2026-10-27, human-confirmed at Phase 2.5), all `routing_class: nucleus`. `KI-057-5` was closed inside the sprint (Wave E).

| # | Finding | Proposed destination |
| :--- | :--- | :--- |
| `KI-057-1` | Tests against a local database cannot run in the template sandbox: TCP to `127.0.0.1` measured denied (M1, CLI 2.1.119, `SANDBOX_DB_MEASUREMENT.md`); `.env.agent` readability (M2) is feasible but unused until a database route exists. Units W02-W06 skipped by abort criterion 1 | **Closed as a decision: human-run, ADR-0029** (`54920f7`). Sprint 060 unit T-01 (`8cd2fa7`) measured the routes (R1 refused, R2 reached with the bridge agent-writable, R3 does not start); T-02 `54920f7` created `docs/decisions/ADR-0029-local-database-route.md`, branch 2: no route is approved, the tests of a host whose `ADR-0016` deviation requires a real engine are human-run and the Tester records them as `RECORD` of class `testifying` (`RA-17`); `ADR-0019` D4 carries `Amended by ADR-0029`. Unblock to reopen: a measured end-to-end route (ADR-0019 D4 lists the unmeasured members) |
| `KI-060-08` | Plan D6 and unit A-08 assumed a tag path in `scripts/install.py` that does not exist; it only runs `git remote get-url origin` and `git rev-parse HEAD`, so a host that runs `git submodule update` by hand and then `install.py` installs an unverified commit; only `scripts/sync_agents_pin.py` checks out a tag (A-07 `b91cb82`). A-08 closed without change, D6 narrowed to `sync_agents_pin.py` (human decision 2026-11-22) | **Routed** from Sprint 060. Unblock: a Design row for an install-time check that the submodule HEAD is a tag signed against `config/allowed_signers` |
| `KI-057-2` | Defect E: `SessionEnd` can suspend a session other than the one ending, because the anchor records no harness `session_id` (`claim` mints its own id); not reproducible as specified (W13) | **Closed in Sprint 059** (`cb86f85`: `suspend` acts only when the hook `session_id` matches the anchor; `tests/test_session_end_hook.py`) |
| `KI-057-3` | The naive `split("\|")` cell parsing fixed in `scripts/check_task_scope.py` (B-3, `7ba6c33`) remains in `scripts/check_forge_ladder.py`, `scripts/check_gate_log.py` and `scripts/detect_new_models.py` | A later core-pipeline sprint |
| `KI-057-4` | The `F-107-N1` closure in `docs/audits/UPSTREAM_FINDINGS_FROM_HOSTS.md` says `scripts/check_role_artifact.py` moved off `SubagentStop`, but `claude/settings.hooks.json` still runs it `--from-hook` on every subagent stop (S2, instructing) | A later core-pipeline sprint; tell host H1 with the B-7 verdict |
| `KI-057-6` | `session_state.py require-released --hotfix` checks the record, the branch or subject, ancestry and status (plan D4), but not that every commit between `last_close_commit` and the tip is hotfix work, so a `hotfix/H-NNN` branch can carry an unsealed sprint commit under a committed record (Tester Gate 2 observation) | A later core-pipeline sprint (design change to D4) |

### Still open for a later program — routed out of Sprint 058 (`docs/sprints/058-core-pipeline/`)

Five routing entries decided at the Sprint 058 close extract (2026-11-02, confirmed by the human at Phase 2.5), all `routing_class: nucleus`. Sprint 058 closed `KI-057-3` (C-03..C-05), `KI-057-4` (C-06..C-08) and `KI-057-6` (C-09, `60791b5`).

| # | Finding | Proposed destination |
| :--- | :--- | :--- |
| `KI-058-1` | `scripts/check_absolute_paths.py` scans tracked files only (`git grep`), so `make verify` passes while a new file holding an absolute path is untracked and fails once it is committed (`0e6550e`). The workaround is to run `make verify` after `git add` | **Closed in Sprint 059** (`acd81c2`, `tests/test_check_absolute_paths.py`) |
| `KI-058-2` | `graphifyy` from `0.8.37` skips data JSON in AST mode and `0.9.97` offers no option to re-include it, so `graphifyy==0.8.30` stays (`GRAPHIFY_09_MEASUREMENT.md`; upstream issue https://github.com/Graphify-Labs/graphify/issues/4898, PR https://github.com/Graphify-Labs/graphify/pull/4911) | When a release older than 24 hours ships `json.include` / `--include-json`: bump and re-run the D-02 measurement with the include globs |
| `KI-058-3` | Host findings `F-116-N1` (the `rules/token_economy.md §3.1` bound is measured only at the next boot; `first` = 0 in cycle 1) and `F-116-N2` (no in-session invoker of `session_cost.py` / `session_probe.py`), accepted 2026-11-01 in `docs/audits/UPSTREAM_FINDINGS_FROM_HOSTS.md` | **Closed in Sprint 059**: `F-116-N1` by `224b276` and `9584809`, `F-116-N2` by `f2e9fae` and `0e0973b`; both marked closed in `docs/audits/UPSTREAM_FINDINGS_FROM_HOSTS.md` by `02187d9` |
| `KI-058-4` | `scripts/upstream_outbox.py` `read_text_file` (`9a561c5`) opens a FIFO without a regular-file check, so `check-issue --body-file`, `check-issue --open-titles-file` and a `deltas` rule file hang on one; recorded in its docstring as a known open violation of `agents.md §1 exception_handling` (`f4338e5`) | **Closed in Sprint 059** (`47ab50e`: `read_text_file` goes through `read_regular_bytes`, a FIFO exits 2) |
| `KI-058-5` | S3 residues of the channel A and outbox instruments: `deltas` exits 0 with no output on a missing `--rules` directory (O1, QA6-2); `export --out` to a missing directory crashes on the write; `PIN_PATTERN` `\d` accepts non-ASCII digits; an uppercase `FIX:` subject is caught by neither `hooks/on_commit.py` nor `scripts/check_fix_reproduces.py` | **Closed in Sprint 059**: missing `--rules` directory `1afb65a`; `export --out` `660c6d9`; `PIN_PATTERN` ASCII digits `34cd153`; uppercase `FIX:` in `hooks/on_commit.py` `665c2ab` and in `scripts/check_fix_reproduces.py` `49372db` |

### Still open for a later program — routed out of Sprint 059 (`docs/sprints/059-core-pipeline/`)

Routing decided at Sprint 059 unit `Z-02` (plan `D36`, `D54`, `D75`, `P11`). The list is the `KI-059-n` table of `docs/sprints/059-core-pipeline/SPRINT_LOG.md`; each row below is `closed` (cites a commit that resolves it), `routed` (names a destination and the condition that unblocks it) or `record` (an incident whose row holds no open work). Pre-059 ids closed or re-routed by this sprint are annotated in place in the Sprint 056, 057 and 058 tables above. `KI-058-2` is kept unchanged, with its condition, in the Sprint 058 table.

| # | Finding | Disposition |
| :--- | :--- | :--- |
| `KI-059-1` | A-12's 20000-byte target was set without measuring the row-cap projection | **Closed**: A-12 `109cbde`, A-13 `b4c762a` |
| `KI-059-2` | A batch was dispatched on a question read as an order (plan `D16`) | **Record**: the resolution is a human decision with no commit; nothing open |
| `KI-059-3` | `ADR-0003` tier list needed a superseding ADR before the `qa_agent` tier move | **Closed**: A-14 `cad6af6`, A-08 `b283e3f`, `dde7843` |
| `KI-059-4` | `segment_cycles` cut on context size (`F-116-N1`) | **Closed**: A-01 `224b276`, `9584809` |
| `KI-059-5` | No blocking script for the `ephemeral` marker rule, `RA-03` branch name, `RA-12` direct commit to `main` and the `§8` pnpm settings | **Routed**: a later core-pipeline sprint that writes the four scripts. Unblock: none; the rows stay trigger-only until then |
| `KI-059-6` | QA Gate 1 round 2 S3 notes on stale `agents.md` citations and terse cells | **Closed**: K-01 `bc29ffe`, K-02 `d953904`, K-03 `86eb571`, K-04 `394a236` |
| `KI-059-7` | `qa_agent` on `sonnet` trial ended by abort criterion 4 | **Routed**: a later trial. Unblock: a new ADR that covers `--resolve` under Cursor |
| `KI-059-8` | Host names reached the plan; no scanner | **Closed** for the current tree: A-19 `1bd5964`, A-24 `acce58d`. Scanner and public history: see `KI-059-12` |
| `KI-059-9` | The 15x hard bound moved with the baseline | **Closed**: `ADR-0018` decision 1, A-00 `7a20182`, A-06 `6f1c408` |
| `KI-059-10` | `read_turns` counted one API message once per record | **Closed**: A-18 `fbd21c2`, with A-00 `7a20182`, H-01 `6ad2c79`, H-03 `b8b3b68` |
| `KI-059-11` | Whether the trimmed `agents.md` lowers `first_turn` | **Routed**: stays a measurement. Measured 2026-11-07, session `7a037351-d2f6-4ff2-8ca0-1e6a82e612cc`, `first_turn` 51720 (no commit). Unblock: a measurement at a fixed CLI version, since CLI 2.1.314 to 2.1.319 changed between the sessions compared |
| `KI-059-12` | Host data on public `main` history; no host-name scanner | **Routed**: a later core-pipeline sprint. Unblock: `docs/sprints/060-core-pipeline/HISTORY_REWRITE_MEASUREMENT.md` recorded by unit D-15 at the 060 deployment, with the history scan at `0` on every head of `git ls-remote --heads origin`. Closed in 060: the host-name scanner `check_host_terms.py` (D-01 `3cc7a4a`, D-09 `041e4db`); the scan of `origin/main` history (D-04 `bd3ad06`, 23 finding lines at exit 2, 2 hosts found); the rewrite tool and its workflow step (D-13 `58171df`, D-14 `c1905a0`). The rewrite of public history is not yet run |
| `KI-059-13` | Transcript set shorter than cited (21 on disk) | **Closed**: A-00 `7a20182` states which sessions it could read |
| `KI-059-14` | `tests/test_profile_references.py` does not detect bare host terms; `origin/main` history holds the host name | **Routed**: a later core-pipeline sprint. Unblock: the rewrite of public history measured by unit D-15 at the 060 deployment (same condition as the row `KI-059-12`). Closed in 060: the instrument for bare host names is `check_host_terms.py` (`3cc7a4a`, `041e4db`), which the docstring of `tests/test_profile_references.py` now names (D-03 `c917366`); that test itself still does not detect bare host terms. Docstring corrected by A-48 `2e0b102` |
| `KI-059-15` | N3 family (superseded record prose overwritten) has no deterministic check; `check_log_append_only.py` withdrawn (plan `D35`) | Sibling skips **closed**: M-01 `5e86b47`, M-04 `0a50642`, M-05 `0693b03`, M-12 `209d906`. The withdrawn check is **routed**: a later core-pipeline sprint. Unblock: a design that resolves the sprint from committed data, tested from every cwd and with the sprint directory deleted; the 14 older detections on `d66aa97..6291c3f` stay unclassified |
| `KI-059-16` | A worktree dispatch started from `main`, not `ai-sprint/059` | **Closed**: A-04 `309da61` (A-18 `fbd21c2`) |
| `KI-059-17` | `git worktree remove` exited 255 under the sandbox | **Closed** for the reproduced case: C-01 `01e92b8` measured add, remove and `branch -D` exiting 0. **Routed** residue: a harness-created worktree removal stays unmeasured; unblock: a measurement of that removal |
| `KI-059-18` | Gitfile vector (`core.fsmonitor` through an agent-made gitdir) | **Routed**: stays a known issue. C-01c `5a88e46` measured no run outside the sandbox with the B-06 block (`ad9c7ef`) for headless startup and `git commit`. Unblock: a measurement of interactive startup git, IDE git and a human's unsandboxed git |
| `KI-059-19` | Egress from the Bash sandbox not filtered to a list | **Closed**: user-scope `sandbox.network.strictAllowlist` set by the human (R-18, R-21); unlisted hosts refused `403` by P-13 `c322971`, `c9124ac`; pinned by R-04 `7c5df98`; rows A1-a to A1-c recorded `held` in `ADR-0023` (`e06246c`) |
| `KI-059-20` | Sandbox proxy tunnels to loopback | **Closed**: same evidence as `KI-059-19` (the loopback CONNECT is check A1-2 of the R-04 probe, `7c5df98`) |
| `KI-059-21` | Credentials readable from the Bash sandbox (`gh auth token`, `osxkeychain`) | **Routed**: a later core-pipeline sprint. Unblock: no GitHub credential stored on the host (`ADR-0023` §3: rows B2-c and B2-d hold only while none is stored); the keychain service and the git credential helper stay reachable and their closure is unmeasured (B10). Closed in 060: the broker keys and `config.json` are unreadable from the sandbox (M1 of `docs/sprints/060-core-pipeline/BROKER_MEASUREMENT.md`, `3e30de0`); the `gh` row of `rules/project_topology.md` names the broker (A-13 `6290645`). M5 (the agent's own push, pull request, merge, signed tag and Release) is measured at the 060 deployment by unit A-15. Earlier evidence: `denyRead` measured by S-05 `77ab904` and S-08 `2c8dc98`; token renewed by T-01 `05b00e1` |
| `KI-059-22` | A `repo`-scope owner token can delete the branch protection of `main` | **Routed**: a later core-pipeline sprint. Unblock: the `repo`-scope token revoked by the human (a human step; the installation token of `ADR-0025` D1 replaces it for agent operations once M5 is measured at the 060 deployment by unit A-15). Closed in 060: the `gh` row of `rules/project_topology.md` names this finding and the broker (A-13 `6290645`); the broker keys are unreadable from the sandbox and no token appeared in the enumerated set (M1 and M3 of `docs/sprints/060-core-pipeline/BROKER_MEASUREMENT.md`, `3e30de0`; rows 2 and 4 of M3 not measurable). Earlier evidence: S-06 `3845826` measured the fine-grained token; T-01 `05b00e1` renewed it |
| `KI-059-23` | Hook and script code run outside the sandbox is writable from inside it (rows A7-a, B3-a) | **Routed**: a later core-pipeline sprint. Unblock: the `ADR-0019` D5 acceptance criterion, measured write protection of the hook code (rows A4-c, A7-a closed); `RA-19` (3). Measured by S-05 `77ab904`, S-09 `23417b5` |
| `KI-059-24` | `enforce_admins: false`, 0 required approvals: a token acting for the owner may merge into `main` | **Routed**: a later core-pipeline sprint. Unblock: M5 of `docs/sprints/060-core-pipeline/BROKER_MEASUREMENT.md` recorded by unit A-15 at the 060 deployment (the agent's own `merge_pr` merging only when head, base and the 3 required checks match, `ADR-0025` D4). Closed in 060: M4 measured 7 live refusals before any network write (2 `push_branch`, 3 `push_tag`, 2 `merge_pr`, `3e30de0`). Earlier: admin bypass closed by the human 2026-11-14 (`enforce_admins` on, no commit); scope of the attack validation S-16 `75e381c` |
| `KI-059-25` | Third-party connector and `WebFetch` tools used with no prompt in auto mode | **Closed**: R-25 `7948c3c` (deny entries), R-26 (human, at `7e9aba8`, installer), P-14 `3a96e1f` (tool list read, not an attack) |
| `KI-059-26` | Host boot checks out the newest tag with no signature check; no tag protection | **Routed**: a later core-pipeline sprint. Unblock: `v4.43.0` signed by the broker's `push_tag` and accepted by `scripts/sync_agents_pin.py` (M5 of `docs/sprints/060-core-pipeline/BROKER_MEASUREMENT.md` at the 060 deployment, unit A-15); no existing annotated tag carries a signature (0 of 59, measured 2026-11-30). Closed in 060: signature verification in `scripts/sync_agents_pin.py` (`b91cb82`, a tag without a valid signature exits 2, tested) against `config/allowed_signers` (`0dbef87`). Ruleset `version-tags` created by the human; bypass list emptied (R-12 `7654e66`, R-24 `53b6753`) |
| `KI-059-27` | Egress open after `allowedDomains` in the nucleus settings | **Closed**: R-18, R-21 (human), P-13 `c322971`, `c9124ac`, R-04 `7c5df98`, R-19 `2f8a619`, R-20 `420185a` |
| `KI-059-28` | `ADR-0023` (`e06246c`) leaves three consequences with no unit (plan `D75`) | **Routed**: a later core-pipeline sprint. Unblock: a managed-scope settings file, and a subagent, a second session or a fixture per row. Sprint 060 measured none of the 10 remote attack rows (A10-a to A10-d, B3-c, B4-a, B10-a, B11-a to B11-c): `docs/sprints/060-core-pipeline/BROKER_MEASUREMENT.md` M1-M4 (`3e30de0`) names none of them. `ADR-0023` stays `Accepted` and unedited in 060; the managed scope of A1-d and the 21 other provisional rows stay open |
| `KI-059-29` | `scripts/upstream_outbox.py` `SPRINT_SUFFIX` uses `\d`, which matches non-ASCII digits | **Routed**: a later core-pipeline sprint that touches `scripts/upstream_outbox.py`. Fix form: ASCII digits only with a paired test, as I-05 `34cd153` did for `PIN_PATTERN`. Not measured through a public path |
| `KI-059-30` | Proposal E points 3-5 (plan `P11`): their text is not in the repository | **Routed**: human decision 2026-11-02 at Phase 5. Unblock: recover the text of proposal E points 3-5; no unit is planned before that |
| `KI-059-31` | Audit A2 (`docs/audits/PIPELINE_AUDIT_REPORT-059.md`, plan `D84`): the `Measuring CLI` row of `rules/project_topology.md` names 2.1.119 and says every row is measured on it, while rows cite 2.1.319 and 2.1.322 | **Closed**: H-01 re-measured the 055 and 056 matrices on CLI 2.1.311 (`docs/sprints/060-core-pipeline/SANDBOX_REMEASUREMENT.md`, `71756cf`); H-02 `9bd2792` set the `Measuring CLI` row of `rules/project_topology.md` to 2.1.311, with rows that name another version keeping it |
| `KI-059-32` | Audit A3 (`docs/audits/PIPELINE_AUDIT_REPORT-059.md`, plan `D84`): `agents.md:86` and `rules/skills_and_integrations.md:44` say `mass-standardizer` only regenerates `skills/manifest_skills.json`; it also injects `SKILL.md` and `README.md` from templates | **Closed**: F-01 `f271b5c` trimmed `agents.md` (`wc -c agents.md` prints 19996) and states in line 86 what `mass-standardizer` writes; F-02 `62d9358` states the same in `rules/skills_and_integrations.md` |
| `KI-059-33` | Audit A5 (`docs/audits/PIPELINE_AUDIT_REPORT-059.md`, plan `D84`): nine files under `docs/` outside `docs/sprints/` break RA-06 Option B naming (list in the report) | **Closed**: the nine files renamed with `git mv` and their living references updated: I-01 `b1e31f2`, I-02 `1d4bbf3`, I-03 `6796b62`, I-04 `f5275af`, I-05 `e296ed9`, I-06 `4f61bf8`, I-07 `1082287`, I-08 `b6cc379`, I-09 `f01bd46` |
| `KI-059-34` | Close advisories (plan `D84`): `python3 scripts/unit_cost.py --sprint-dir docs/sprints/059-core-pipeline` exits 2 with `unresolved SHA 27267601 of unit R-24`, because it reads the all-digit ruleset id in the R-24 Status cell as a SHA; `python3 scripts/prompt_count.py --session <id> --json` exits 2 under the sandbox because `~/.claude/projects` is in `denyRead` | **Closed**: G-01 `5eb863e` (`unit_cost.py` takes only backticked tokens that resolve as commits; `python3 scripts/unit_cost.py --sprint-dir docs/sprints/059-core-pipeline` exits 0, measured 2026-12-12) and G-02 `74f5879` (`prompt_count.py` prints the human command and exits 2 on EPERM); `prompt_count.py` exits 0 under the sandbox since the `allowRead` entry of `ADR-0027` (`docs/sprints/060-core-pipeline/TRANSCRIPT_READ_MEASUREMENT.md`, probe 2) |
| `KI-059-35` | Deployment of `v4.42.0` (2026-11-21): `workflows/deployment_workflow.md` `ledger_seal` commits the seal on `main` and pushes it, but `main` now refuses a direct push (`GH006`: changes through a pull request, 3 required checks; admin bypass closed in Sprint 059), so the seal needed a second pull request (#96, `d8e3871`) and a second CI wait, and this roadmap mark could not land with the release | **Closed**: C-01 `6bb1df4` moved `ledger_seal` of `workflows/deployment_workflow.md` to Phase 1 on `ai-sprint/[ID]` before `branch_push`, followed by `--owner-commit`, `session_state.py release` and `require-released --branch ai-sprint/[ID]` as separate invocations at the seal commit; its first run is the 060 deployment |

#### Kept with their unblock condition (plan `Out of scope`)

| Item | Unblock condition |
| :--- | :--- |
| `KI-058-2` (bump of `graphifyy`) | An upstream release older than 24 hours that ships `json.include` / `--include-json` |
| Prompt audit | **Closed**: J-01 `4ceca8b` (`docs/audits/PROMPT_AUDIT_REPORT-060.md`, measured first per plan `D11`); its closure units J-03 to J-36 are all sealed in `task_scope.md` (J-03 `ff37269`); the `agents.md` trim landed as F-01 `f271b5c`; the `qa_agent` trial on `sonnet` stays `KI-059-7` |
| Blocking on hard (exit 2) for the `rules/token_economy.md §3.1` bound | The calibration of §3.1 has n greater than 1 (plan `D3`) |
| `install.py` installs the `agents:*` commands in every host without asking | An A-00 decision on opt-in commands per host; if none is taken, a new `KI-059-n` |
| More than 4 parallel subagents | The integration measurement of Wave 3 |
| Instrument for the Gate findings table (`scripts/check_gate_log.py` requiring one row per S0-S2 finding, `R20-1`) | **Closed**: E-01 `ad2bc54`: `check_gate_log.py` requires a Gate findings row for every S0-S2 gate row and for every finding id its Notes cite, from Sprint 060 on (finding R20-1) |
| Audit of prose motives in normative documents | **Closed**: J-02 `e995586` (`docs/audits/PROSE_MOTIVES_AUDIT_REPORT-060.md`, measured first: 343518 bytes in the normative set; one S2 and eight S3 findings); the S2 finding PM-01 closed by J-05 `ddbedcc` |
| GitHub App with a broker outside the sandbox for the GitHub token, tag signing by the helper, signature verification in `release_tagging`, `scripts/sync_agents_pin.py` and `scripts/install.py` | **Closed** for what M1-M4 of `docs/sprints/060-core-pipeline/BROKER_MEASUREMENT.md` measure (`3e30de0`): broker keys and `config.json` unreadable from the sandbox (M1), installed broker not writable (M2), no token in the enumerated set (M3), 7 live D4 refusals (M4); tag signature verification in `scripts/sync_agents_pin.py` (`b91cb82`) against `config/allowed_signers` (`0dbef87`); `ADR-0025` `1938b30`. Not claimed here: M5 (the agent's own push, pull request, merge, signed tag and Release, with no `gh` or `git push` run by the human, the done-criterion of human decision 2026-11-21) is measured at the 060 deployment by unit A-15 |

---

### Queued for **037** — rider **S** (Cursor agent sandbox false reds)

Opened 2026-08-26 during Sprint 036 Phase 7 / `/start` on `ai-sprint/036`.
Not census O5 rows — session measurement of the Cursor **agent sandbox**
(distinct from CE-5 pytest/`git init`). Do **not** fold into 036 mid-close;
Phase 1 of **037** extracts these beside Track G.

| # | Defect (measured) | Reproduce | Fix unit (proposed) |
| :--- | :--- | :--- | :--- |
| **S1** | `make verify` dies at `find … \| xargs python3 -m py_compile` with `xargs: sysconf(_SC_ARG_MAX) failed` under the agent sandbox | In Cursor agent sandbox: `find . -name '*.py' -not -path '*/venv_skillopt/*' \| head -3 \| xargs python3 -m py_compile; echo $?` → `1`. Same command with unrestricted shell → `0` (`getconf ARG_MAX` → `1048576`) | `Makefile`: compile without `xargs` (e.g. `find … -exec python3 -m py_compile {} +` or a tiny `scripts/py_compile_tree.py` loop). **Must** still be invoked only by `make verify` (`RA-16`) |
| **S2** | Pytest covering S1 | Fixture or subprocess that asserts the verify compile step does not call `xargs` / does not require `os.sysconf('SC_ARG_MAX')` | `tests/` paired with S1 |
| **S3** | Nucleus `scripts/install.py --target cursor` never writes `.bridge_cursor.lock` (early `return 0` skips `write_bridge_locks`); `/start` `bridge_check` cannot seal the lock. Sandbox also makes `.cursor` non-writable (`os.access` False → `PermissionError` on `rmtree`) — document that install needs unrestricted FS; the **code** gap is the missing lock write | `bash scripts/install.sh --target cursor` then `test -f .bridge_cursor.lock; echo $?` on nucleus → `1` today | `scripts/install.py`: nucleus `cursor` / `both` paths call `write_bridge_locks` before return. Optional: `tests/test_installer.sh` nucleus assertion for the lock file |

**Out of S:** changing Cursor product sandbox policy; wrapping every Bash call in `required_permissions: ["all"]` by default; moving `py_compile` into a network-touching step.

---

### ✅ Carried out of `023` — CLOSED 2026-08-25 by hotfix `H-002-secrets`

> **Status correction, Sprint 042 (2026-08-31).** Everything from this heading to
> the end of the section described `F8` as **open**, unowned, and the most severe
> item the program carried — for five sprints after it was repaired. Sprint 042's
> own Phase 1 read that prose, proposed `F8` as the sprint's scope on it, and
> withdrew the proposal only after re-measuring the code. A
> roadmap's status prose is not evidence; the cost of leaving it stale is a
> planning round, and it was paid.
>
> **Re-measured against the current tree before this correction was written:**
>
> ```
> python3 -c "import sys; sys.path.insert(0,'hooks'); import on_commit as o; from pathlib import Path;
> print(o.is_forbidden_secret_file(Path('.env')),
>       o.is_forbidden_secret_file(Path('.env.production')),
>       o.is_forbidden_secret_file(Path('.env.example')),
>       o.find_hardcoded_secret('API_KEY=sk-a93jf0waldkfj2093ruz', Path('settings.py')))"
> # True True False API_KEY
> ```
>
> Dotenv files are matched **by name**, `UNQUOTED_ASSIGNMENT` is selected for every
> file type, and `.env.example` is correctly not a secret. Record:
> `docs/hotfixes/H-002-secrets.md`; `docs/audits/UPSTREAM_FINDINGS_FROM_HOSTS.md`
> ticked it closed on the same basis (re-measurement, never the sprint record that
> claimed the fix).
>
> The material below is **kept, not deleted** — it is the measurement that found the
> defect and the reasoning that routed it, and both are why the repair was correct.
> It is history from here down; it states no outstanding work.

**`F8` / `F-023-S4` — a literal `.env` holding live credentials passed
`hooks/on_commit.py`, defeating `RA-09 SECRET_SOVEREIGNTY`.** Written here rather
than left in a sprint record because that is precisely how it had been lost
before: it survived **four** sessions as *routed, unowned*, which is the
pattern `023`'s own `Context` names as the original loss this program exists to
repair. While open it was the highest-severity item this program carried.

**Disposition, decided 2026-08-24: `RA-03 HOTFIX_FLAT`, executed after `026`** —
and **carried out on 2026-08-25**. Not a sprint unit. `026`–`030` are themed and
none of them is a secret gate, so slotting it into `tool-portability` would have
been the same category error as `C3` accepting it as a rider — and opening `031`
for it would have contradicted `029`, which closes this queue. `RA-03` is the
route the framework already has for a defect that fits no sprint, and it is
`RA-06`'s sanctioned naming exception.

**Why this was not obvious for four sessions.** It was treated as a sprint unit
throughout, so every session asked *which sprint* and none asked *whether a
sprint*. The question that resolved it took one exchange once it was put.

**Destination, as executed**: `docs/hotfixes/H-002-secrets.md`, from
`docs/standards/templates/HOTFIX_TEMPLATE.md`. The measurement, the two
mechanisms, the repair hazard and both fixture traps below transferred verbatim —
this section was the hotfix's source material, not a summary of it.

**Ordering was deliberate and was the human's call, recorded with its cost.**
`RA-03` exists for emergency speed, and scheduling a hotfix *behind* a full sprint
is a departure from that. It was taken knowingly: `026` was already unblocked by
`C0.2`, and interleaving a secret-gate repair into a portability sprint is what
`C3` and this finding's own history argue against. **The cost of the departure**:
the gate stayed open across `026`, so any host committing a literal `.env` in that
window was unprotected by `hooks/on_commit.py` and protected only by
`.gitignore`. **That window closed on 2026-08-25**; it spanned `026` alone.

| | |
| :--- | :--- |
| **Files** | `hooks/on_commit.py`, `tests/` |
| **Risk** | **High** — a secret gate. Same class as `023`'s `C3`, which took four rounds and a mid-unit remediation halt |
| **Owner** | `devops_agent` ruleset (`hooks/` is its tree per `agents.md §6`, `F-086-A1`) |
| **Reproduces** | Measured on the repaired tree at `023` session #7, after `C3` and `C3.2` landed. **No longer reproduces** — re-measured 2026-08-31 with the command in the status correction above |

**Two independent mechanisms, and a file need only beat one.** Both were
re-measured rather than carried from the record:

| # | Mechanism | Evidence |
| :--- | :--- | :--- |
| 1 | The forbidden-extension branch never fires | `Path(".env").suffix` is `''`, not `".env"`. `.env.production` is worse — its suffix is `".production"`. `prod.env` **is** blocked, which is the sharpest demonstration: the gate catches the filename nobody uses and misses the three that are used |
| 2 | **Form selection**, not quoting | `secret_forms_for(Path('.env'))` returns `SECRET_ASSIGNMENT`, `QUERY_STRING_SECRET`, `PRIVATE_KEY_BLOCK`. Only `SECRET_ASSIGNMENT` addresses `NAME=value`, and it is the one form of five requiring a quoted value. `YAML_SECRET` and `DOCKERFILE_SECRET` accept unquoted values **only in their own shapes** (`key: value`, `ENV`/`ARG`) and are never selected for a `.env` |

**Do not repair on the obvious diagnosis.** *"The patterns require quotes"* is
**false** — three of the four accept unquoted values. Repairing on it adds
quote-optionality to three patterns that already have it and ships the bug. This
is recorded because the finding's own upstream entry stated it that way for one
round before a gate measured it.

**Scope note that follows from the measurement, not from the report.** The
unquoted `NAME=value` shape is missed in **every** file type, not only `.env` —
`settings.py`, `app.yml` and `Dockerfile` all return no finding against a bare
`API_KEY=<value>`. So the fix is two changes: match `.env` and its variants **by
name** (a suffix test structurally cannot see a filename that begins with its own
dot — `C3` already taught the auditor this for `Dockerfile`), and add a
`NAME=value` form with an end-of-line terminator to the set selected for every
file type.

**Two traps when writing the tests, in opposite directions.** A value that is a
documented placeholder is correctly rejected — AWS's own `…EXAMPLEKEY` returns
nothing quoted *or* unquoted — so a fixture using one produces a false negative
that looks like the finding. And a PEM block or a URL query secret **is** caught
in a `.env`, so a fixture using either produces a blocked commit that looks like
the finding failing to reproduce. A gate reviewing this unit hit the second trap
with a low-entropy PEM fixture and retracted the finding itself; both traps are
recorded because `023` shows this unit's tests are where it will be decided.

**Provenance.** Found end to end by a dispatched `tester_agent` while gating
`023`'s `C3`, and correctly refused as a rider on that unit — `C3`'s declared
scope was the file list and three named alternations, and this is neither. The
refusal was right and is not the reason it was lost; being routed without an
owner is.

---

### Carried — `F-093-G1`, after this queue

**`F-093-G1` — the Double-Gate has no severity class, so a round cap cannot fire.**
Reported by a host 2026-08-25. Full entry: `docs/audits/UPSTREAM_FINDINGS_FROM_HOSTS.md`
under *Reported by a host*. Reproduced against `ec82c23` before this line was
written: `rules/qa_and_testing.md` §4 still has no named verdict set;
`rejection_trigger` on both gate profiles is a binary bounce; the Sprint 023 `C6`
sentence (*correct the documents that instruct; annotate the records that testify*)
resolves only in `docs/sprints/023-core-pipeline/task_scope.md` (lines 714 and 817),
not in `agents.md` §7 and not in `rules/qa_and_testing.md`.

**Not a unit of `029` (`documentation-truth`) and not a unit of `030`
(`token-economy-enforcement`).** Folding it into either is the same category
error as carrying `F-023-S4` as a rider on a themed sprint. It is also **not**
`RA-03`: this is a three-verdict design for the gates, not an emergency secret
patch, and remediation's workspace-nuke is the wrong instrument for a stale
comment.

**Do not encode "max N rounds" as the fix.** The reporting host already had N=2
and it did not fire, because every documentary nit was classified as charter.

**Destination.** First sprint of the next program: **`031` (`gate-verdict-classes`)**.
`029` still closes *this* queue (IDs are labels, not a ban on a later program).
The Implementation Plan for `031` is written at that sprint's Phase 1 from this
section and from the findings entry — not now.

| | |
| :--- | :--- |
| **Files (when 031 extracts)** | `rules/qa_and_testing.md` §4, `agents/qa_agent.md`, `agents/tester_agent.md`, `workflows/pipeline_workflow.md` Phase 7 |
| **Risk** | **High** — changes what a gate may reject; every host sprint runs Phase 7 |
| **Owner** | `qa_agent` / `tester_agent` rulesets emit; `governance_learner` authors the rule. No implementer role (`F-021-A2`) |
| **Reproduces** | Commands in the `F-093-G1` findings entry, against `ec82c23` |

---

# Sprint 021 — `cost-instrumentation`

Build the cost meter and bound session length, which is the dominant driver.

**Branch:** `ai-sprint/021`

## The measurement that ordered the queue

Claude Code transcripts (`~/.claude/projects/*/*.jsonl`) record `usage` per message
**with the model**. Measured over one real 400-message session in this repository:

| Concept | Tokens | At list price | Share |
| :--- | ---: | ---: | ---: |
| `cache_read` | 108,632,261 | $54.32 | **65%** |
| `output` | 626,524 | $15.66 | 19% |
| `cache_write` | 2,183,787 | $13.65 | 16% |
| uncached `input` | 912 | $0.00 | ~0% |

**And cost grows steeply within a context cycle — but the session is a sawtooth, not a ramp.**

> **Correction, Sprint 021.** An earlier version of this table reported session quartiles of
> 7% / 15% / 23% / 54% and called the growth monotonic. **That measurement was taken over the
> first 400 messages of the drafting session, which fell entirely inside its first context
> cycle**, before any reset. Re-measured over all 1,070 messages the quartiles are *not*
> monotonic — 157K / 681K / 245K / 485K — because the session was compacted four times. The
> quartile figures were real; the scope they came from was not the one declared. Recorded as the
> fifth instance of program risk `J6`, and the most expensive: this figure ordered the queue.

Four context cycles, segmented by `cache_read` drops greater than 50% from above 100K:

| Cycle | Messages | First turn | Peak | Ratio | `cache_read` |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 414 | 22,174 | 849,060 | **38×** | 123,791,322 |
| 2 | 113 | 22,174 | 995,197 | **45×** | 99,489,407 |
| 3 | 267 | 25,833 | 361,337 | 14× | 64,036,103 |
| 4 | 282 | 22,174 | 630,886 | **28×** | 136,030,710 |

**Three findings the corrected shape produces, none available from the quartile view:**

1. **The reset point is 22,174 tokens, identical three times.** That is the fixed session-start
   cost, and it turns the break-even figure from an estimate into an observed constant.
2. **Compaction is not a cost control.** Four resets happened and the session still spent 423M
   `cache_read`. Cycle 2 proves it: **113 messages cost 99.5M**, nearly as much as cycle 1's 414,
   because it climbed to 995K. **Cost tracks peak height, not message count.**
3. **The hard threshold would have fired in 3 of the 4 cycles** — the calibration holds, measured
   per cycle rather than per session. Without that change the ratio collapses after the first
   reset and the bound never fires again.

**The conclusion that reordered the queue still stands, better supported:** the driver is neither
the model nor the cache — the cache performs almost perfectly. It is **how high a context cycle
is allowed to climb**, and total cost is the area under the sawtooth. Compaction resets the x
axis without reducing that area. The two symptoms in the usage report (*95% from sessions active
8+ hours*, *90% above 150k context*) are this one phenomenon measured twice.

| Lever | Estimated reduction |
| :--- | ---: |
| Model tiering (Sprint 022) | ~40% on the model dimension — **estimated**, under an unverified assumption of uniform token distribution across roles |
| Splitting the session in two | **~50%** |
| Splitting in four | **~75%** |

## Work

| # | Action | File |
| :--- | :--- | :--- |
| M1 | **The meter**: aggregate tokens per model from transcripts, broken down by session quartile. Zero network, zero credentials, zero dependencies | `scripts/session_cost.py` (new) |
| M2 | **Report tokens, not dollars.** The per-family price ratio is born with `config/model_tiers.json` in Sprint 022, which is what needs it to compare families. Tokens are complete and useful without any price | — |
| M3 | **A declared, calibrated session bound** | `rules/token_economy.md`, `rules/loop_governance.md` |
| M4 | The start probe reports the previous session's cost and warns when it exceeded the bound | `scripts/session_probe.py` |
| M5 | **`plansDirectory` pointing at the repository** — one configuration line that moves the plan out of `~/.claude/plans/` and into the tree. Advanced from Sprint 027 by the audit: cheapest action in the program, and it solves today the problem that created it. It does not replace `C0`: neither Cursor nor the close gate reads that setting | `.claude/settings.json` (template in `claude/settings.hooks.json`) |
| M6 | **The anchor learns to represent "session closed, sprint open"** — it cannot today, and the bound is exactly what produces that state | `scripts/session_state.py`, `workflows/start_workflow.md`, `workflows/close_workflow.md` |

## Calibrating the bound

**Unit: ratio against the first turn of the current context CYCLE** — not of the session. A session is a sawtooth: after a compaction the reference resets, and measuring against the session's first turn would collapse the ratio and stop the bound firing for the rest of the session. Cycles are segmented from the transcript itself by a `cache_read` drop greater than 50% from above 100K.
Self-calibrating per project: a large repository starts with more base context, but "10×
your first turn" means the same everywhere, and nothing has to be configured per host.

**Calibrated on marginal cost, not cumulative.** Cumulative is sunk: knowing you have
spent $84 says nothing about whether to continue. What decides is the cost of the **next**
turn, and once a turn costs 800K of `cache_read`, every turn after it costs at least that.

| Threshold | Trigger | Action |
| :--- | :--- | :--- |
| **Soft** | turn > **5×** the first | The probe suggests closing at the next commit boundary |
| **Hard** | turn > **15×** the first | No new work starts. If the sprint is complete, close; if not, **suspend** (`M6`) and continue in a fresh session |

**Measured break-even:** restarting costs **at least** ~22K tokens (the first turn of the
measured session). That is a lower bound — it excludes the human reorienting and the agent
re-reading the plan and anchor. Measured cycle peaks reached 849K, 995K, 361K and 631K — **up to 45× above break-even**.
The data says the bound must be more aggressive than intuition suggests. With those
thresholds the soft one would have fired around message ~120 and the hard one around ~250;
the real session reached **37×**.

### Provisional, with a revision mechanism that does not depend on anyone remembering

**Declared provenance: n=1**, and of a specific kind — intensive planning, many reads, no
code execution. A file-editing sprint will have a different curve.

`session_cost.py` records two numbers per sprint and their comparison is the signal:

| Signal | Reading | Correction |
| :--- | :--- | :--- |
| The hard threshold fires **well before** the sprint's natural close, repeatedly | Too tight: it forces artificial cuts | Raise it |
| The sprint closes without the soft threshold ever firing | Too loose: it is measuring nothing | Lower it |

**Correction from the audit — the bound destroyed the data that calibrates it.** If the
hard threshold binds, the sprint **always** closes at the bound and the natural close is
never observed: the comparison cancels itself. Resolved with two changes:

- **The soft threshold is purely observational** during the first sprints: it records the
  ratio and does not act, so the distribution of natural closes accumulates uncontaminated.
- **The hard one records its own intervention**: when it forces a close, `session_cost.py`
  notes `forced: true` and **whether work remained unfinished in `task_scope.md`**. A forced
  close with pending work is the "too tight" signal; a forced close on a complete sprint is not.

The proxy replaces the impossible observation: not *where it would have closed*, but whether
closing there **broke something**. And with `M6`, a sprint that took three sessions is
recorded as such (`session_count`) instead of looking like three sprints.

### The ladder: compact → suspend → close the sprint

Compaction prunes without losing the session and is the cheap rung. **The bound does not
cut mid-task**: it fires at the nearest commit boundary. If that boundary is the end of the
sprint, close; if not, **suspend** — the rung that does not exist today. A threshold that
interrupts a task half-done trades cost for rework, which is the trade this whole program avoids.

## The continuity contract — `M6`

**The anchor cannot represent the state the bound produces.** Verified in
`scripts/session_state.py`: exactly two states, `IN_PROGRESS` and `CLOSED_SUCCESSFULLY`,
and neither means "the session ended, the sprint continues". Two measured consequences:

| Defect | Effect |
| :--- | :--- |
| `release()` **always** writes `last_close_commit` | An intermediate session calling it sets a false baseline, and `detect_drift.py` then treats everything after as conformant |
| `claim()` exits `2` and demands `--takeover` for another UID | Its own comment says a live session and a dead one *"look identical from here"*. Session 2 of a sprint would have to declare itself crash recovery |

**A planned handoff and a crash would be indistinguishable** — the failure mode Phase 019
removed one level down, reappearing one level up the moment the bound exists.

### The missing state

| State | Means | Writes `last_close_commit` |
| :--- | :--- | :--- |
| `IN_PROGRESS` | Session live, sprint open | No |
| **`SUSPENDED`** *(new)* | **Session closed, sprint open** | **No** — the baseline belongs to the sprint close, not the session close |
| `CLOSED_SUCCESSFULLY` | Sprint sealed | Yes |

| # | Action |
| :--- | :--- |
| M6.1 | `session_state.py suspend` — new subcommand: sets `SUSPENDED`, stamps `end_time`, **leaves `last_close_commit` untouched**. Its declared invoker (`RA-16`) is `M3`'s hard threshold. `close_workflow.md` `state_sync` keeps `release` unchanged and **declares the asymmetry**: `release` seals the sprint, `suspend` closes the session |
| M6.2 | `claim()` treats `SUSPENDED` as free: resuming is not a collision and needs no `--takeover`. Increments the sprint's `session_count`, the datum `session_cost.py` needs to know how many sessions a sprint took |
| M6.3 | The anchor gains `resume_pointer`: last completed pipeline phase and next expected artifact, **derived from `config/artifact_registry.json`** (`C0.2` of 023), not hand-maintained. Until then it holds the last commit on `ai-sprint/[ID]` — degraded but real, and declared as such |
| M6.4 | `start_workflow.md` Phase 1: on `SUSPENDED` the session **resumes** — reads plan, `task_scope.md` and `resume_pointer` — instead of aborting. Stated there, beside the collision guard |

### What a cold session reads, in any tool

Eight artifacts, all versioned in git, each answering **one** question. Counts at a declared,
reproducible scope: `grep -rho <name> agents.md rules workflows agents scripts`.

| Artifact | Question it answers | Times named |
| :--- | :--- | ---: |
| `docs/active_state.json` | Which sprint, which layer, which commit sealed the last close, which gaps are accepted | 47 |
| `task_scope.md` | Which files, which operation, which status — and who (`R6`) | 18 |
| `SPRINT_LOG.md` | What each gate rejected and in which round | 1 |
| `ROADMAP.md` | What phases the sprint planned | 1 |
| `IMPLEMENTATION_PLAN.md` | **What was decided and why** | **0** → `C0` |
| `agent_assignment.md` · `skill_assignment.md` | Which role and skill each step carries | **0** → `C0.2` |
| `PHASE_REGISTER.md` | Which phases already ran | **0** → `C0.2` |
| `git log ai-sprint/[ID]` | What was committed, under which concern | n/a — it is git |

**Four of the eight are named zero times and two just once.** The contrast with
`active_state.json` (47) is the diagnosis: the anchor is over-specified and the rest of the
continuity substrate is not. That is why `C0.2` is not only the portability piece — it is
what makes continuity *enforceable* rather than conventional.

**What makes it tool-agnostic** is `C0.2`'s principle: each phase is defined by **the artifact
it leaves**, not by the agent that produces it. A gate asking *"does `task_scope.md` exist with
Phase 4's content?"* runs under Claude Code, under Cursor and from a bare terminal. One asking
*"was `rule_validator` invoked?"* runs only where that primitive exists. The enforcement layer
is already git-native: Conventional Commits, sprint suffix, secret scanner and test gate are
git hooks.

| Where it breaks today | Closed by |
| :--- | :--- |
| The session UID comes from the Claude Code harness | `P8` (026) |
| The plan lives in `~/.claude/plans/`, outside the tree | `M5` (021) + `C0` (023) |
| `docs/0_SYSTEM_OVERVIEW.md` — a mandatory entry point — does not exist in the nucleus | `C6` (023) |

**What does not persist, declared:** the conversation. What survives is the decision and its
reason, not the deliberation that produced it. That is why `C0` requires the plan to say
**why** and not only what — a plan listing only steps forces the next session to re-derive the
reasoning, which is the spend this sprint measures.

### Amendment to `rules/loop_governance.md`

That rule declared its token budget **explicitly advisory**, with this reason written down:
*"no agent reads its own spend reliably, and making it binding would force a field nobody can
fill truthfully"*.

**That reason stops being true with the meter.** Spend is read from the transcript, not
self-declared. The rule is amended to record that the premise changed and that the session
bound **is** binding, precisely because its datum no longer depends on an agent estimating it.
Leaving the old justification standing while the fact changed is the drift `RA-14` pursues.

## Why the meter precedes the bound

Without it, `M3`'s bound would be an invented number and Sprint 022's tier re-evaluation would
have nothing to compare against. **The instrument precedes the rule** — the same reason
`hooks/on_commit.py` was calibrated before being wired in.

## Tests

| Check | Must fail against the current tree |
| :--- | :--- |
| `session_cost.py` over a test transcript returns totals per model and per quartile | **Yes** — it does not exist |
| Over a transcript with no `usage` field, it **says it cannot measure** instead of returning zero | **Yes** — a silent zero reads as "free" |
| The meter reports tokens per model without depending on any price | **Yes** |
| `M3`'s bound is machine-checkable: ratio against the first turn **of the current cycle**, 5×/15× thresholds | **Yes** |
| `session_cost.py` records, per sprint, the ratio at which the bound fired and the ratio at the natural close | **Yes** |
| `rules/loop_governance.md` records that its "advisory budget" premise changed | **Yes** |
| `suspend` sets `SUSPENDED` and **leaves `last_close_commit` intact** — the test compares the field before and after | **Yes** |
| `claim` with another UID over `SUSPENDED` returns `0` without `--takeover`; over `IN_PROGRESS` it still returns `2` | **Yes** on the first half, **No** on the second — the second is the regression to protect |
| After `suspend`, `detect_drift.py` **still sees the drift**: claim→commit→suspend does not launder unrecorded work | **Yes** |
| `release` (sprint close) still writes `last_close_commit` | No — regression to protect |

**Commits:**
1. `feat(scripts): measure session cost from transcripts already on disk #021`
2. `feat(rules): a session length bound the meter can actually enforce #021`
3. `feat(state): a session can end without sealing the sprint it was working on #021`

**Out of scope:** changing how Claude Code manages its context window — not the framework's.
The bound acts on what the protocol does control: **when to close a sprint and open another**.

---

# Sprint 022 — `model-tiering`

Adopt upstream finding `#12`: every profile in `agents/` declares its model tier.

**Branch:** `ai-sprint/022`

## Why

Usage reports attribute **100% of spend to subagent-heavy sessions**. `agents.md §6` mandates
8 roles per pipeline pass, each with its own context, and **0 of 13 profiles declares `model:`**
— so all of them run at the session's top tier, deterministic ones included.
`rules/token_economy.md §2` governs *what a subagent's prompt contains*; nothing governs which
model it runs on.

| Check | Result |
| :--- | :--- |
| Profiles with `model:` | **0 of 13** |
| Frontmatter shape | `name` / `description` / `tools` — `model:` goes after `tools:` |
| Bridge propagation | `.claude/agents/*.md` are **symlinks** to `agents/*.md`. **No bridge reinstall required** |

## Assignment — two dimensions, not one

**Correction to the initial design:** tiering by model alone was half of it. `effort`
(`low`/`medium`/`high`/`xhigh`/`max`) is the second lever, and the reference is explicit about
Opus 5: *"low and medium punch above their weight — high quality at a fraction of the tokens
and latency"*. The Agent tool accepts `effort` per call.

**Prices verified against the authoritative reference** (cached 2026-06-24), not from memory:

| Model | Exact ID | Context | Input $/1M | Output $/1M | Ratio vs Haiku |
| :--- | :--- | :--- | ---: | ---: | ---: |
| Claude Fable 5 | `claude-fable-5` | 1M | $10.00 | $50.00 | 10× |
| Claude Opus 5 | `claude-opus-5` | 1M | $5.00 | $25.00 | 5× |
| Claude Sonnet 5 | `claude-sonnet-5` | 1M | $3.00 | $15.00 | 3× |
| Claude Haiku 4.5 | `claude-haiku-4-5` | **200K** | $1.00 | $5.00 | 1× |

**Tiers are named by role class, not by rank.** "Top/Mid/Low" ages with the catalogue;
"gate/author/mechanical" says what the role does and survives a lineup change.

| Tier | Profiles | Claude Code | Basis |
| :--- | :--- | :--- | :--- |
| **`gate`** | `qa_agent`, `tester_agent`, `principal_agent` | `opus` + effort `high` | Adversarial and planning. They produce findings nothing else produces |
| **`author`** | `orchestrator`, `rule_validator`, `skill_architect`, `doc_orchestrator`, `agent_orchestrator`, `governance_learner`, `token_economy_agent` | `sonnet` + effort `medium` | Structured authorship against a stated rule; downstream gates catch their errors |
| **`mechanical`** | `devops_agent`, `git_sync_agent`, `topology_mapper` | `haiku` + effort `low` | Deterministic, verifiable results. A wrong answer fails at the next command |

**Gates stay at the top, and that is not negotiable** (under Cursor "top" means something
else — see `Sprint 026`). Across four consecutive host sprints, *every* central defect was
found by a gate and nothing else, and several had already survived their author's own
verification. Each was a control reporting clean because of *how it ran*, not what it checked
— the failure a cheaper reviewer is least able to catch, because catching it requires
distrusting a green.

### Three declared constraints

| Constraint | Consequence |
| :--- | :--- |
| **Haiku 4.5 has 200K context**, alone among the four without 1M | The `mechanical` tier inherits that ceiling. Acceptable for deterministic work; a role in that tier handed a large context fails, and that must be known in advance |
| **Fable 5 costs twice Opus** ($10/$50 vs $5/$25) and requires 30-day retention (does not work under ZDR) | **Explicitly excluded.** It is the most capable model, which invites promoting it to the gates; at 2× the cost and with a retention requirement, it does not enter without a human decision of its own |
| **Sonnet 5 carries introductory pricing** $2/$10 through 2026-08-31 | The `author` tier is cheaper today than it will be. Take the cost baseline **after** that date, or compare against list price |

### An alternative the reference opens, and that must be measured

| Option | Input cost | The bet |
| :--- | ---: | :--- |
| `sonnet` + `medium` | $3/1M | Cheaper model at medium effort |
| `opus` + `low` | $5/1M | More capable model at low effort — the reference states `low`/`medium` on Opus 5 punch above their weight |

The plan adopts the first and **declares the second as the first trial** of Sprint 030's
re-evaluation protocol: one authoring sprint on `opus`+`low`, comparing gate rounds. If they
do not rise, that is the correct configuration despite costing more per token — because
rework dominates.

### The artifact

`config/model_tiers.json`, with the `cursor` column **derived automatically** from Cursor's
catalogue (`Sprint 026`):

```json
{
  "_comment": [
    "Tier -> model per tool. Profiles in agents/ declare their tier.",
    "NEVER write a model ID with a date suffix: family aliases absorb version bumps.",
    "The cursor column is derived by audit_cursor_models.py from the on-disk catalogue.",
    "Cursor has no subagents: the tier applies per PHASE (authoring vs gate), not per agent."
  ],
  "tiers": {
    "gate":       { "claude_code": { "model": "opus",   "effort": "high"   }, "cursor": { "model": "<auto>", "family": "<derived>" } },
    "author":     { "claude_code": { "model": "sonnet", "effort": "medium" }, "cursor": { "model": "<auto>", "family": "<derived>" } },
    "mechanical": { "claude_code": { "model": "haiku",  "effort": "low"    }, "cursor": { "model": "<auto>", "family": "<derived>" } }
  },
  "excluded": {
    "claude-fable-5": "2x the cost of Opus ($10/$50) and requires 30-day retention (no ZDR). Enters only by explicit human decision."
  },
  "context_limits": { "haiku": "200K", "sonnet": "1M", "opus": "1M" },
  "verified_at": "2026-08-17",
  "verified_against": "claude-api skill reference (cached 2026-06-24)"
}
```

**Declared uncertainty:** the Agent tool accepts `effort` per call; **whether a profile's
frontmatter accepts it is unverified** and is checked at implementation. If it does not, the
tier is still declared in the profile and `effort` is applied by whoever launches the subagent,
reading the mapping.

## Three layers of indirection

The tier is **stable intent**; the model is **volatile implementation**. Separated from the
first commit, not afterwards.

| Layer | Artifact | Rule |
| :--- | :--- | :--- |
| **Profile** | `agents/*.md` | Declares **two fields**: `model:` with a **family alias** (`opus`/`sonnet`/`haiku`), which the harness applies natively, and `tier:` (`gate`/`author`/`mechanical`) with the intent. **Writing a full model ID is PROHIBITED**: the alias absorbs bumps without touching any file |
| **Mapping** | `config/model_tiers.json` | tier → `{claude_code: <alias>, cursor: <name>}`. A change of landscape edits **one** file, not thirteen profiles |
| **Owner** | `agents/token_economy_agent.md` | Its charter widens to own the tier table and the escalation path. No selector agent is created — see `Sprint 028` |

**Tier-only was rejected**: Claude Code ignores unknown frontmatter keys, so a profile
declaring only `tier:` would silently run on the session default — the most expensive tier.
Both fields are declared, and a `make verify` check asserts they match the mapping.

**Escalation, not an agent.** When a task's difficulty diverges from its role's default — the
`devops_agent` on `haiku` that `C5` asks to author a Dockerfile — the role proposes it in
`task_scope.md`, it is recorded, and the human sees it. Launching a subagent per task to choose
a model would spend the very unit of cost this sprint reduces.

**Declared dependency on 023:** measuring whether a tier was right requires attributing a gate
rejection to the role that produced the work. `task_scope.md` has no assignee column today —
added in 023 (`R6`). **Until then this table is informed judgment, not measurement**, and says so.

## Keeping it current — the framework does NOT maintain a catalogue

**Copying the price table into `config/model_tiers.json` makes it stale the day it is written.**
That is the defect this whole program pursues: a claim nothing recomputes. Same mechanism by
which the README counts drifted three times in one session.

**Measured constraint:** `ant` is not installed, the `anthropic` SDK is not either, and the
`/v1/models` endpoint **returns no prices** — only `max_input_tokens`, `max_tokens` and
`capabilities`. An automatic poller would require admitting a dependency
(`rules/code_craft.md §7`) for a check that runs a few times a year, and still would not cover
the most volatile datum.

| # | Defence | What it absorbs | Maintenance cost |
| :--- | :--- | :--- | :--- |
| **D1** | **Family aliases in the mapping** — `opus`/`sonnet`/`haiku`, never a dated ID | Every version bump within a family | **Zero** |
| **D2** | **The decision record is dated, not live** — prices, context windows and ratios live in this roadmap with their verification date, **never in the config** | A stale datum reading as current | Zero: a fact that declares its date cannot rot silently; a config value that looks live and is not, can |
| **D3** | **Verification is an agent action, not a script** — load the `claude-api` reference, compare the tier table, report | Prices, retirements, new families, context changes | One comparison per declared cadence |
| **D4** | **Two dependency-free checks**: a **detector** diffing Claude Code's bundled catalogue against a baseline, and a **freshness check** verifying `D3` actually ran | New models, retirements, context changes (detector) · `D3` being forgotten (freshness) | Two scripts, zero network, zero credentials |

### New-model detector — `scripts/detect_new_models.py`

**An authoritative on-disk source exists, with no network and no credentials:** the `claude-api`
skill Claude Code bundles ships `shared/models.md` with the full catalogue — alias, full ID,
context window, max output and **status** (`Active` / `Legacy` / `Deprecated` / `Retired`).
Verified on this host: parseable as a Markdown table, at
`bundled-skills/<cli-version>/<hash>/claude-api/shared/models.md`.

**The path encodes the CLI version**, so the catalogue refreshes exactly when Claude Code
updates. Nothing needs polling: the trigger is the tool's own update cycle.

| Aspect | Design |
| :--- | :--- |
| **Source** | The bundled `models.md` of the highest CLI version, located by glob |
| **Baseline** | `catalog_snapshot` in `config/model_tiers.json` — the known alias set with status, and which CLI version produced it. Same pattern as `last_close_commit`: without a baseline there is no "new" |
| **Detects** | New aliases · status transitions (`Active`→`Deprecated`→`Retired`) · context-window changes |
| **Does not detect** | **Prices.** Not on disk, only in the skill's rendered prompt. Covered by `D3` as an agent action — declared rather than faked |

| Finding | Response | Why |
| :--- | :--- | :--- |
| **New alias in the catalogue** | `session_probe` **proposes** it | A candidate for Sprint 030's evidence protocol, not a change. A model is not adopted for existing |
| **A tier's model becomes `Deprecated`** | Proposed **with its retirement date** | There is room, but with a clock: migration is planned before the clock runs out |
| **A tier's model becomes `Retired`** | **`make verify` fails, exit 2** | Not a judgment: a retired model returns 404. Deterministic and catastrophic, so it blocks rather than proposes |

That ladder is the difference between a probe and a gate applied inside one mechanism:
**propose what requires judgment, block what is a guaranteed failure.**

**Bounded freshness, not real time.** The detector sees what the bundled skill knows. If its
cache is from 2026-06-24 and a model ships 2026-08-01, it does not appear until Claude Code
ships an updated skill. A known, bounded delay — not a silent blind spot.

**Under Cursor the detector is different, not absent:** `cursor/seenNewModelBadgeModelNames`
plus the catalogue diff (`Sprint 026`).

**`D4b` — the freshness check.** `config/model_tiers.json` carries `verified_at`.
`scripts/session_probe.py` — which already exists, already has an invoker and already caches by
TTL — adds a check: if `verified_at` exceeds the threshold, propose re-verifying. **It queries
no model: it verifies that someone did.** Exactly the shape of `detect_drift.py`, which does not
judge the work but notices nobody sealed the record.

**Additional mechanical guard, dependency-free.** Inside `make verify`, at grep level: **no file
under `agents/` and not `config/model_tiers.json` contains a dated model ID** (pattern
`claude-[a-z]+-[0-9]+-[0-9]{6,}`). Cheap, deterministic, and it attacks the only way layer 1
can break.

| `D3` trigger | Action |
| :--- | :--- |
| `verified_at` exceeds the threshold (proposed: **90 days**) | The probe proposes it at start |
| Sprint close | `close_workflow.md` already re-runs the platform probe with `--force-platform`; tier re-verification joins that class as an agent step |
| A new model appears in the tool's list | **Candidate**, not change: triggers Sprint 030's evidence protocol |

**Precedent that validates this:** in the session that drafted this plan the tier table was
about to be written from memory; the `claude-api` reference trigger prevented it and the table
changed materially — Fable 5 turned out to cost twice Opus, not to be a cheap top tier. The
mechanism works; what was missing was making it mandatory at the right moment instead of
dependent on someone remembering.

## Interaction with Sprint 023

`C5` of 023 gives `Write`/`Edit` to `devops_agent`. A profile moving from verifying to
**authoring deployment artifacts** may not fit `haiku`. **Decision:** assign `haiku` now, and
have 023 re-evaluate that specific tier when closing `C5` — recorded in 023's plan as a step,
not an option. Pre-assigning a high tier "just in case" would be the speculative generality
`rules/code_craft.md §1` prohibits.

## Tests

| Check | Must fail against the current tree |
| :--- | :--- |
| All 13 profiles declare `model:` (alias) **and** `tier:`, and a `make verify` check asserts they match `config/model_tiers.json` | **Yes** — 0 have them today |
| The three gate profiles resolve to `opus` and effort `high` | **Yes** |
| `config/model_tiers.json` declares `claude-fable-5` in `excluded` with its reason | **Yes** |
| The `mechanical` tier declares Haiku 4.5's 200K ceiling | **Yes** |
| Frontmatter remains valid YAML and `name`/`description`/`tools` are unchanged | No — regression to protect |
| No `agents/*.md` contains a full model ID (pattern `claude-[a-z]+-[0-9]`) | No — regression to protect |

**Commits:**
1. `feat(agents): every profile declares its model tier #022`
2. `feat(config): one tier-to-model map per tool, not thirteen pinned models #022`
3. `feat(scripts): detect a new or retired model from the catalog already on disk #022`
4. `feat(verify): a tier naming a retired model is a build failure, not a warning #022`

**Out of scope:** changing any profile's `tools:` list (that is `C5` of 023); adding tiers to
`profiles/` specialists, which do not exist in the public nucleus; and **building
`audit_cursor_models.py`**, which belongs to Sprint 026.

---

# Sprint 023 — `upstream-findings`

Give the Implementation Plan a location and a gate, repair the seven framework-class findings a
host reported and could not patch, and declare the nature of `requirements-freeze.txt`.

**Branch:** `ai-sprint/023`

## Context

A host (sprints 085-093) accumulated thirteen framework-class findings. `agents.md §4
feedback_upstream` mandates routing them; `§3 strict_rule` forbids it from patching the
submodule. Between the two rules **a nucleus finding had nowhere to live**, and for eight
sprints it lived nowhere: the inventory sat in a session scratchpad and was lost, which is
exactly what `§4 ephemeral_memory` announces.

The host reconstructed it by re-reading the records of 085-093 and routed it to
`origin/contrib/host-findings` (`docs/audits/UPSTREAM_FINDINGS_FROM_HOSTS.md`, genericized per
`RA-15`). That document is this sprint's input, and its own working rule governs the plan:
**"Reproduce before repairing"**.

### Verified beforehand — 7 of 7 reproduce against `v4.4.0`

| ID | Reproduction |
| :--- | :--- |
| `F-086-A1` | `agents/devops_agent.md:4` → `tools: Read, Glob, Grep, Bash`. No `Write`/`Edit` |
| `F-087-P1` | `scripts/session_probe.py:147-151`. Absent field → `.get(control, {}).get("status")` → `None` → `"disabled"` |
| `F-086-S1` | `skills/env-shielding-auditor/scripts/env_shielding_auditor.py:25`. No `.yml`/`.toml`/`Dockerfile` |
| `F-086-S2` | `hooks/on_commit.py:90-96`. Requires `=` and a quoted value |
| `F-086-S3` | `django-expert-3rd`: a 20-line stub over a 247-line vendor skill |
| `F-093-N1` | `agents.md:10` mandates `docs/0_SYSTEM_OVERVIEW.md`; the nucleus has only the template |
| `F-093-N2` | **Executed live** from a host root: `FileNotFoundError`, exit `1` |

### Three corrections reproduction produced

1. **`F-093-N2` is wider.** All five counters use relative paths **and so does
   `README = Path("README.md")`**. `glob()` over an absent directory returns empty rather than
   raising, so only `skills` blows up and **the exception masks the other four**. Fixing only
   the crash turns the failure into `no declared count found` ×5 → exit `2`: **false drift in
   every host**, worse than the crash because it looks like a verdict.
2. **`F-086-S3` is narrower, and hides a second defect.** Of the 7 `-3rd` skills, **exactly one**
   has a nested `SKILL.md` — the mass re-check the document proposes is unnecessary. But
   `mass_standardizer.py:81` climbs **five** `.parent` levels where four are correct, so
   `manifest_skills.json` resolves outside the repository in nucleus and host alike. **The
   auditor does not generate a bad stub: it cannot run.**
3. **Open decision #5 was mis-framed.** The 26 alerts (19 high) come **entirely** from
   `requirements-freeze.txt`, which **no install path reads**: `start_workflow` installs
   `requirements-core.txt` (1 package) and skillopt installs `requirements-skillopt.txt` (3, on
   demand). `skills/skillopt/SKILL.md:21` documents it as a *record*. It is not debt the nucleus
   carries: it is **documentation being scanned as a lockfile**.

### New findings, not in the inventory

**`F-021-P0` — the Implementation Plan is the only deliverable with no home.** It is
`triple_lock`'s **first lock** (`agents.md §2`), the Phase 1 deliverable, `principal_agent`'s
property, and `rules/code_craft.md §7` requires justifying every new dependency in it. It is
mentioned **seven times** across the governance corpus and **no document says where it is
written**. Measured: 11 templates in `docs/standards/templates/` and none for an Implementation
Plan; a host's real sprint 093 folder contains `ROADMAP.md`, `SPRINT_LOG.md`, `task_scope.md`,
`agent_assignment.md`, `skill_assignment.md` and `PHASE_REGISTER.md` — **no plan**.

`pipeline_workflow.md:15` explicitly acknowledges *"a plan drafted outside this workflow — in an
IDE planning mode"* and routes it as input without requiring persistence. **Measured
consequence:** a host lost an approved plan and nothing detected it.

**Third evidence, found while executing Sprint 024:** the nucleus itself held **two
Implementation Plans from April 2026** in `docs/sprints/core/pipeline/`, **untracked**, because
`.gitignore` excluded that tree and `implementation_plan*` by pattern. They survived four months
on one machine. Sprint 024 removed that exclusion and committed them as the evidence.

**`F-021-A2` — no profile in `agents/` can write code.** The seven profiles with `Write`/`Edit`
are documentation, governance or skill roles; `qa_agent`, `tester_agent`, `principal_agent` and
`devops_agent` do not write. For `scripts/` and `hooks/` **there is no owner**. `F-086-A1` is the
visible case of a structural void.

## Scope: thirteen units, thirteen commits

Ordered by the cost of what goes wrong if nobody decides, not by effort.

| # | Concern | File | Why here |
| :--- | :--- | :--- | :--- |
| C0 | `F-021-P0` — the plan lives in the repository, and plan mode is mandatory | `agents.md`, `pipeline_workflow.md`, new template, new gate | A host lost an approved plan |
| C0.2 | **The artifact registry — the real matrix** | `config/artifact_registry.json` (new) + 3 existing consumers | Defines each phase by the artifact it leaves. Prerequisite of Sprint 026 |
| C0.3 | The framework root is resolved once, not six times | `scripts/_root.py` (new) + 6 consumers | `F-093-N2` is a member of a class. Precedes `C1` and `C4` |
| C1 | `F-093-N2` — anchor paths against the script | `scripts/check_readme_counts.py` | A mandatory close step that **has never passed in any host** |
| C2 | `F-087-P1` — *absent* ≠ *disabled* | `scripts/session_probe.py` | A security control reported off while on destroys trust in the whole probe |
| C3 | `F-086-S1` + `F-086-S2` — the secret gap | `env_shielding_auditor.py:25` + `hooks/on_commit.py:90` | **One PR.** Good patterns with a bad list, and a good list with a bad pattern |
| C4 | `F-086-S3` — `mass-standardizer` returns to service | `mass_standardizer.py` | Two defects: the 5-level `base_dir` and the stub that ignores nested content |
| C5 | `F-086-A1` + `F-021-A2` — the role map | `agents/devops_agent.md:4` | One line closes the finding; the structural void is **declared**, not resolved here |
| C6 | `F-093-N1` — the nucleus entry point | `agents.md:10` + `start_workflow.md:16` | In nucleus mode the mandatory entry resolves to nothing |
| C7 | `requirements-freeze.txt` — declare its nature | `requirements-freeze.txt` | Today it is documentation and lockfile at once |
| C8 | Close the upstream loop | `origin/contrib/host-findings` | Tick the box and **keep the entry** |

### C0 — the plan lives in the repository

| Mode | Path |
| :--- | :--- |
| Host | `docs/sprints/[Sprint_ID]-[Stack]-[Layer]/IMPLEMENTATION_PLAN.md` |
| Nucleus | **The same path.** The asymmetry this concern was going to declare **no longer exists**: Sprint 024 gave the nucleus the canonical sprint hierarchy, and `docs/sprints/024-core-pipeline/IMPLEMENTATION_PLAN.md` is the first instance |

**Binding ordering, `RA-13` shape.** The plan must be **written in the repository before**
Phase 5 (Approval Gate). `triple_lock` names the *"Approved Implementation Plan"* as its first
lock: an artifact that does not exist cannot be approved, nor can an approval whose object
vanished be audited afterwards.

**Mandatory plan mode, stated verifiably.** Written in terms the framework can check, not in
terms of one IDE's feature: *Phase 1 produces a plan written and versioned in the repository
before Phase 5, and where the environment offers a planning mode, Phase 1 runs in it.*
**Cursor exception (H-004 / `RA-18`, 2026-08-25):** that second clause is Claude Code
only. Under `session_tool: cursor`, `SwitchMode` to plan is PROHIBITED — the mode
forbids writing the deliverable. The verifiable half is unchanged: the canonical
`IMPLEMENTATION_PLAN.md`.

**No new mechanism.** Enforcement reuses what PR `#37` built: the `artifact → producing phase`
map in `scripts/docs_freshness_check.py` gains `IMPLEMENTATION_PLAN.md → "Phase 1 (Planning) —
Principal Agent"`, and `close_workflow.md` Phase 2.6 adds the plan to the artifacts it demands.

**`.gitignore` amendment, carried from Sprint 024's `F-024-D4`:** `C0` must decide how the
nucleus versions its own pipeline state without breaking the exclusion that protects hosts. The
sprint hierarchy was resolved in 024; `docs/active_state.json` remains ignored because it mixes
durable record with live session state, and splitting it by lifetime is a concern of its own
(`F-024-D9`). Also: `scripts/docs_freshness_check.py:418` must stop warning about a directory
`.gitignore` guaranteed absent — resolved for the nucleus in 024, still to be reviewed for hosts.

### C0.2 — the artifact registry

> Promoted from two loose patches to a mechanism, because Sprint 026 consumes it.

**Principle:** *the documentation the pipeline generates is the coordination matrix.* Each phase
is defined by **the artifact it leaves**, not by the agent that produces it nor the tool that
runs it. A framework requiring *"Phase 4 leaves `task_scope.md`"* runs under Claude Code, under
Cursor and from a terminal; one requiring *"invoke `rule_validator`"* runs only where that
primitive exists.

**Artifact:** `config/artifact_registry.json` — one entry per artifact with `filename`, `phase`,
`role` (advisory), `host_path`, `nucleus_path` and `required`. JSON because three consumers read
it; `config/invocation_exceptions.json` and `config/abandoned_branches.json` already establish
`config/*.json` as the home of machine-readable governance configuration.

| Consumer | Today | With the registry |
| :--- | :--- | :--- |
| `scripts/map_workflows.py` | Fixed `ARTIFACTS`: 6 state, 0 documentary | Columns derived from the registry |
| `scripts/docs_freshness_check.py` | Hand-coded `artifact → phase` map | Read from the registry |
| `close_workflow.md` Phase 2.6 | Demands `task_scope.md` and two verdicts | Demands everything `required: true` |

**Why the current instrument could not detect this.** `map_workflows.py` fixes `ARTIFACTS` at six
state artifacts and none documentary, and matches `if artifact in action` — **by literal
filename**. A deliverable named in prose is invisible by construction. Visible symptom since the
guide was generated: `pipeline_workflow` Phase 1, Phase 5 and 4.1 come out as `?`, and
`task_scope.md` appears as `?/verify` under `pipeline_workflow` while `close_workflow` writes it
— **the producer registered as consumer**.

| Step | Action |
| :--- | :--- |
| R1 | Create `config/artifact_registry.json` with the artifacts hosts already produce |
| R2 | Phases 1, 4.1 and 4.2 of `pipeline_workflow.md` name their artifact **by filename** |
| R3 | `map_workflows.py` derives its columns from the registry; regenerate the guide |
| R4 | `docs_freshness_check.py` reads the phase→artifact map from the registry |
| R5 | `close_workflow.md` Phase 2.6 demands everything `required: true` |
| R6 | `task_scope.md` gains an **`Assignee`** column — today it is `# \| File \| Operation \| Risk \| Status` and attribution lives loose in `agent_assignment.md`. Without it a gate rejection cannot be attributed to the role or tier that produced it, and 022's tiering stays informed judgment |

**Limit:** the registry declares artifacts hosts **already produce**. It invents none.

### C0.3 — the framework root resolved once

| How the root is resolved | Scripts |
| :--- | :--- |
| Bare relative paths — **cwd-dependent** | **11** |
| `Path(__file__).resolve().parent.parent` | 3 |
| `Path(__file__).parent.parent` (no `.resolve()`) | 2 |
| `Path(__file__).resolve().parent` | 2 |
| `Path(__file__).parent` × 5 | 1 — `C4`'s defect |

**Correction to the analysis itself: "the eleven" was the wrong reading.** The scripts split into
two classes with **opposite** requirements, and no document distinguishes them:

| Class | Scripts | Being cwd-relative is… |
| :--- | :--- | :--- |
| **Framework-scoped** | `check_readme_counts`, `check_manifest_parity`, `map_workflows`, `scan_workflow_determinism`, `verify_references` | **a defect** |
| **Host-scoped** | `docs_freshness_check`, `loop_guard`, `detect_drift`, `hooks/telemetry`, `hooks/state_mirror` | **correct** — anchoring them to the framework would break them |
| **Mixed** | `branch_sovereignty` — audits the host's git and reads the framework's `config/` | the real defect |

**Action:** `scripts/_root.py` with `agents_root()`, adopted by the five framework-scoped scripts
and `mass_standardizer.py`. Host-scoped scripts are **not touched** — they gain a docstring line
declaring their root is the project. `branch_sovereignty.py` moves only its `config/` path.

**Note:** Sprint 025 created `scripts/_mode.py` with the same anchoring, deliberately, so this
becomes a merge rather than a redesign.

**Explicit limit:** no observable behaviour changes. What passes from the nucleus root today must
pass identically, and additionally pass from any other cwd.

### C1-C8, in brief

> **C9 runs before all of these.** See the `C9-C10` section below: `023`'s own close runs
> `branch_sovereignty audit`, and that gate is intermittently wrong until `C9` lands.

- **C1** — anchor README and the five counters against `agents_root()`. Do **not** wrap
  `iterdir()` in `try/except`: that turns the crash into false drift.
- **C2** — when the key is absent emit `"cannot determine (field not returned)"` instead of
  asserting a state; read `dependabot_security_updates` from
  `GET /repos/{owner}/{repo}/automated-security-fixes` (**verified**: returns
  `{"enabled":true,"paused":false}`).
- **C3** — auditor: extend the suffix tuple with `.yml`, `.yaml`, `.toml`, `.cfg`, `.ini`,
  `.conf`, `.tf`, `.example`, **and** match by full name (`Dockerfile`, `Makefile`,
  `docker-compose.yml`). Hook: three alternations — `ENV|ARG` with optional `=`, `key: value` for
  YAML, and `[?&]\w*(key|token|secret|password)=` for query strings. **Existing false-positive
  exclusions are preserved and applied to all three new forms** — the hook already blocked a host
  once for this.
- **C4** — `base_dir` adopts `agents_root()`; before writing a root `SKILL.md`, detect a nested
  one and link it instead of overwriting. `skills/django-expert-3rd/skills/SKILL.md` is vendored
  and **not touched**.
- **C5** — `agents/devops_agent.md:4` gains `Write, Edit`. `F-021-A2` is **declared**, not
  resolved: splitting an implementer profile is a role-map redesign.
- **C6** — declare the nucleus exception in `agents.md §0`, as `§5` already does for topology.
  `start_workflow.md:16` gets the same carve-out, which it lacks while `close_workflow.md:20`
  has it.
- **C7** — Dependabot alerts **cannot be excluded by path**; `.github/dependabot.yml` governs
  *updates*, not *alerts*. So rename to `docs/audits/SKILLOPT_TRANSITIVE_CLOSURE.md` with the
  content in a code block. **This does NOT claim there is no exposure** — it changes whose debt
  it is.
- **C8** — tick each closed finding's box **keeping the entry** (rule 3 of the document); add
  `F-021-A2` and the three measurement corrections.
  **Scope extended during execution, by human authorization, after the structural gate refused the
  addition as undeclared**: also record **`F-023-S4`** — the literal `.env` that still passes
  `hooks/on_commit.py` after `C3` repaired the secret gate, tracked as `F8` in `023`'s
  `task_scope.md`. The gate was right to refuse it: `C3` had already declined the same finding as a
  rider on a unit whose scope did not name it, and `C8` was taking it on identical terms. It is
  recorded rather than dropped because `agents.md §4 feedback_upstream` mandates routing a
  framework-class finding, and this one had survived **three sessions** as *routed, unowned* — the
  precise pattern this sprint's `Context` identifies as the original loss. Recording it in the
  upstream register is **not** the unit `F8` still needs; that unit remains outstanding.
  **Superseded 2026-08-25**: that unit was delivered as hotfix `H-002-secrets`. The sentence is
  kept because it records what was true when `C8` ran; the closing evidence is in the
  *Carried out of `023`* section above.

### C9-C10 — two gates that answer when they do not know

Both were found while **closing Sprint 022**, by running the framework's own close machinery
rather than by reading it. They are one defect class: **a control that treats "I could not
determine" as a determination.** `C9` answers red when it does not know; `C10` answers green.
Neither corrupts data; both make a gate lie, which is what this program exists to pursue.

**`C9` runs FIRST, before every other unit of this sprint** — `023`'s own close runs
`branch_sovereignty audit`, so leaving it flaky means the sprint trips on the defect it came to
repair.

- **C9** — `merged_pr_exists` (`scripts/branch_sovereignty.py:94-107`) collapses a transient
  network failure into a verdict: `if result.returncode != 0: return False`. **Measured, not
  inferred**: twelve consecutive calls to the exact query the script issues returned
  **10 OK and 2 failures**, `rc=1`, `HTTP 503: No server is currently available`. Since
  `content_is_integrated` already returns `False` for any squash-merged branch, one 503 flips an
  **integrated** branch to "unintegrated". Reproduced end to end — three consecutive `audit` runs
  on an unchanged tree exited **`0`, `2`, `0`**, accusing `ai-sprint/025`, whose PR `#41` is
  `MERGED`. **A second triple run minutes later exited `0`, `0`, `2` and accused
  `ai-sprint/024` instead** — the accused branch *varies between runs on an identical tree*, which
  is the signature of a per-call network failure rather than any property of a branch. That is the
  cheapest regression test available: an audit whose accusation is not reproducible is not
  reporting a fact about the repository.
  **Consequence recorded live**: this session declined to run `prune` because its own declared
  precondition (three consecutive `exit 0`) failed, even knowing both PRs were `MERGED`.
  Overriding a red gate on the strength of knowing better is the behaviour this unit exists to
  make unnecessary — so the branches stay until `C9` lands and the gate is worth obeying.
  **The failure direction is safe**: `prune` deletes only what it classified as integrated, so a
  503 leaves the branch untouched — it never destroys. **The real damage is the remediation it
  induces.** On that `exit 2` the script instructs the operator to either re-run
  `/agents:deployment` on an already-merged branch, or record the branch in
  `config/abandoned_branches.json` — which **permanently disables the check for a healthy
  branch**. The script warns about exactly this in its own text: *"an undeclared exception is how
  this check gets disabled instead of answered"*. Its own flakiness manufactures the pressure that
  disables it.
  Fix: three states — *yes*, *no*, *could not determine* — with retry and backoff; the third is
  **reported as indeterminate and never as a verdict**, and the waiver is not offered when the
  cause was a network failure. Also closes an `agents.md §1 exception_handling` violation: the
  error is swallowed with no log.
- **C10** — `workflows/deployment_workflow.md:17` names `gh pr checks [N] --watch` as the `RA-13`
  gate before merging. **It cannot wait for a check that is not registered yet.** Timeline
  measured on PR `#45`: created 16:12:37; `--watch` terminated ~16:13 having seen only `audit`;
  the CodeQL run was **registered at 16:15:14**, two minutes later. Two of the three required
  checks (`Analyze (python)`, `CodeQL`) had not reported when the gate returned. What actually
  blocked the merge was GitHub branch protection — **not the framework's gate** — and
  `/agents:harden` is optional and runs once, so **on a host without it the merge would have gone
  through unverified**.
  `mergeStateStatus` alone is not the fix: it returns `CLEAN` **also when no check is required**,
  so an unprotected repository reads green from the first second — precisely the host case.
  Fix: `scripts/ci_gate.py` reads the **required** checks from branch protection, confirms each
  one reported and passed, and **fails loudly when none is declared**, because an unprotected
  repository is not a verified one. `invoked_by:` declared (`RA-16`), and
  `deployment_workflow.md:17` stops naming `--watch`.

**Amendment candidate for `agents.md §7`, to be decided in this sprint**: *a control that depends
on the network MUST distinguish "could not determine" from a verdict, and never collapse it into
either.* One rule covers both units.

## Execution

**Known conflict, declared rather than silently resolved.** Per `F-021-A2` no profile can write
under `scripts/` or `hooks/`. Writes are emitted by the lead agent **under the ruleset of the
profile governing each artifact**, and the deviation is recorded in `task_scope.md` so the
structural gate **audits** it instead of discovering it.

**Valid until `C5`.** `C5` closed `F-086-A1`, so `devops_agent` now holds `Write`/`Edit` for
the framework-root `scripts/` and `hooks/` trees. The practice above survives unchanged from
`C5` onward, but its **reason** does not: writes stay with the lead session because this
session's configuration forbids dispatching subagents for authoring, **not** because the role
map lacks an owner. `F-021-A2` — the absence of an implementer role — remains open.

One atomic commit per concern (`RA-08`), all on `ai-sprint/023`, one sprint PR.

## Risks and exclusions

| Exclusion / Risk | Posture |
| :--- | :--- |
| The 7 "carried" findings (`G-03`, `REVDOC-G1`, `ADR-0006`, `ADR-0007`, `C5`, `#12`, `#13`) | **Out.** The document requires reproducing before acting, and they are not reproduced |
| Splitting a code-implementer profile (`F-021-A2`) | **Out.** Role-map redesign |
| Editing `skills/django-expert-3rd/skills/SKILL.md` | **Out.** Vendored; `rules/skills_and_integrations.md §3` forbids it |
| **Risk: false positives in C3** | Mitigated and watched. Existing exclusions apply to all three new forms, with their own regression test |
| **Risk: C7 reads as "there is no exposure"** | Declared in the commit and the ledger. What changes is whose debt it is |
| **`C0` and hotfixes** | `RA-03 HOTFIX_FLAT` is a sanctioned exception. The plan obligation is stated over the **sprint pipeline**, not `docs/hotfixes/` |
| **`C0` does not cover the rejected plan** | **Out**, declared. What is persisted is the plan that reaches the Approval Gate |
| **`C0.3` touches 7 files and `jurisdictional_lock` limits one per subtask** | Mitigated by design: the helper is written and tested first, then six one-line subtasks |

---

## Appendix — Sprint 026 (`tool-portability`), proposed

**Agreed objective:** *portability* — the same repository opens with Cursor or Claude Code
interchangeably, with coherent state in both. **Not** concurrency, **not** handoff, **no** calls
to the Anthropic API (human decision: *"for that I use Claude"*).

**Governing principle, given by the human:** *the real matrix is the documentation we generate.*
`C0.2`'s artifact registry **is** that matrix, and this sprint is its first external consumer.

### Already portable today, without knowing it

| Piece | Status |
| :--- | :--- |
| **`AGENTS.md`** | Already exists as a symlink to `agents.md` in a real host. It is the agnostic entry point Cursor reads — **the constitution is already exposed portably** |
| **Commit hooks** | Installed as **git** hooks: Conventional Commits, sprint suffix, secret scanner and test gate run under any tool and from a terminal |
| **Scripts** | Plain Python |
| **State** | `docs/active_state.json` mentions no tool |

### Portability map, measured

| Layer | Claude Code | Cursor | Ports? |
| :--- | :--- | :--- | :--- |
| Constitution | `@import` in `CLAUDE.md` | `AGENTS.md` or `.cursor/rules/*.mdc` with `alwaysApply` | **Yes** |
| Lazy rules | prose trigger table | `.mdc` with `globs:` — **native** lazy loading | **Yes, and better** |
| Protocols | `.claude/commands/agents/*.md` | `.cursor/commands/*.md` | **Yes** |
| Scripts | invoked by workflows | identical | **Yes** |
| **Commit hooks** | installed as **git** hooks | identical | **Already portable** |
| MCP | `.mcp.json` | `.cursor/mcp.json` | **Yes**, different path |
| Session hooks (`RA-11`, `on_init.py`) | `PreToolUse` + session events | different event model | **Partial** |
| Subagent roles (the 8-role pipeline) | `.claude/agents/` with `tools:`/`model:` | no equivalent primitive | **No** |
| Skills | `.claude/skills/` | no equivalent | **No** |

### Obstacle 1 — a live governance contradiction

`workflows/standardization_workflow.md:45` lists `.cursor/rules` among *"other frameworks"*
proposed for archiving at onboarding. Installing under Cursor requires repealing that line, or
the protocol would archive the configuration it just created. **Repealed explicitly, not by
omission.**

### Obstacle 2 — delegation, and the recommendation

`agents.md §6` mandates 8 roles and Cursor cannot spawn them. It is `start_workflow.md` Phase 2's
`delegation_conflict`, but **structural instead of policy**: under Cursor it would fire every
session by construction.

| Role class | Under Cursor | Why |
| :--- | :--- | :--- |
| Authoring | sequential `.cursor/commands/*.md`, single agent | Their artifacts are checked by a downstream gate. Zero new infrastructure |
| **Gate (`qa_agent`, `tester_agent`)** | **Fresh context, mandatory** | Across four host sprints every central defect was found by a gate and nothing else, **and several had survived their author's verification**. The value is not the role: it is the independent context |

**Single-agent-covers-everything is rejected**, despite being safer now than when it failed
(Phase 2.6 exists since PR #37). The precedent: a host used it, Phases 4 and 7 never ran,
`task_scope.md` was not produced, and that silently disabled `jurisdictional_lock` and
`no_interference` across ~30 edits; when the gates finally ran, both rejected the branch over
HIGH defects of exactly the class the sprint existed to remove.

### What stops firing under Cursor — complete list

| Entry | What it does | Portable mitigation |
| :--- | :--- | :--- |
| `permissions.deny` (4 rules) | Blocks `git push --force`, `-f`, `git reset --hard origin`, `rm -rf /` | **`pre-push` git hook** covers the three git ones. `rm -rf /` **is not coverable** by git and is declared a Claude Code-only guardrail, not faked as covered |
| `PreToolUse` → `on_commit.py` | Secret scanner, regression-test gate, dependency gate | **Already covered** — the installer also places it as a git `pre-commit` hook |
| `SessionStart` → `on_init.py` | Verifies bridge integrity, syncs commands | Already written as a protocol step (`start_workflow.md` 1.5). The hook was the automation, not the source |
| `Stop` → `state_mirror.py` | Refreshes the anchor mirror | `session_state.py claim`/`release` already refresh it, so under Cursor it stays fresh **at session edges but not mid-session**. **Declared, not disguised** |

### Day-one blocker not on the map

`session_state.py claim --session-id` is **`required=True`**, and `start_workflow.md` Phase 0.5
invokes it with the UID the Claude Code harness provides. **Cursor exposes no session UID.**
Without resolving this, the protocol's first phase fails and nothing else starts.

**Solution:** `claim` accepts the argument's absence and generates a traceable UID — timestamp
plus PID — also recording the tool in the anchor (`session_tool: claude-code | cursor |
terminal`). The collision guard still works because it compares UIDs, not provenances; and
forensics gains a datum that does not exist today: **which of the two tools left a session open.**

### What is adapted

| # | Change | Form |
| :--- | :--- | :--- |
| P1 | **The pipeline is defined by artifacts**, with roles as a recommended per-tool implementation | Each phase declares artifact, path and done-criterion; the role becomes an advisory column |
| P2 | **Delegation mode declared in state** | `delegation_mode: native \| sequential`. `delegation_conflict` stops being an incident and becomes a configuration read |
| P3 | **Installer with a target** | `scripts/install.py` → `install.py --target claude\|cursor\|both`. The current name stains the `federation` contract and is renamed there |
| P4 | **Cursor adapter** | `.cursor/commands/` from `commands/`, `.cursor/rules/*.mdc` from `rules/`, `.cursor/mcp.json` from `claude/mcp.json`. **Also yields `config/model_tiers.json`'s `cursor` column**, derived by `audit_cursor_models.py` |
| P5 | **The rule trigger table becomes machine-readable** | Today triggers are prose — the same leak `C0.2` describes one level up. Structuring them feeds Cursor's `globs:` **and** makes Claude's lazy loading declarable |
| P6 | **Repeal the line that archives Cursor** | `standardization_workflow.md:45` |
| P7 | **Answer `C5`'s question** | If `AGENTS.md` is the portable entry point, declare whether nucleus content enters the host's gate scope |
| P8 | **`claim` without a harness UID** | `--session-id` stops being required; generates timestamp + PID. New `session_tool` field. **Day-one blocker.** Stacks on Sprint 021's `M6` state machine: `P8` changes *how a session is identified*, `M6` *what states it can hold* — orthogonal, in that order |
| P9 | **`pre-push` git hook** | Covers the three git denials under any tool |
| P10 | **Bridge lock per target** | `.claude_bridge.lock` → `.bridge_claude.lock` / `.bridge_cursor.lock`. One lock cannot represent two installations |
| P11 | **Adapter `.gitignore`** | `.cursor/` entries mirroring `.claude/`'s: generated is ignored, human-edited is tracked |

**Skills stay out of the adapter.** Cursor has no equivalent and their content is readable prose:
they are referenced from the rules, not wrapped in a mechanism the tool does not have.

**The exact `.mdc` format is confirmed at implementation.** There is no `.cursor/` in the local
projects to verify it against, and asserting a frontmatter schema without checking would be
exactly the defect this sprint fixes. P4 is a thin adapter on purpose.

### The `gate` tier under Cursor — automatic selection, no human choosing

**Cursor's catalogue is on disk and auditable.** Verified:
`~/Library/Application Support/Cursor/User/globalStorage/state.vscdb` (SQLite), key
`…persistentStorage.applicationUser` → `availableDefaultModels2`: **36 models from 8 providers**,
each with:

| Field | Use in selection |
| :--- | :--- |
| `name` | Identity; the prefix **derives the family** (`claude-*`→anthropic, `gpt-*`→openai, `gemini-*`→google, `grok-*`→xai…) |
| `supportsAgent` | **Hard filter**: without agent support it serves no role |
| `degradationStatus` | **Hard filter**: Cursor publishes model health; a degraded one excludes itself |
| `parameterDefinitions` | Which levers it accepts: `effort`, `thinking`, `reasoning`, `context`, `fast` |

And two more verified keys:

- **`cursor/seenNewModelBadgeModelNames`** — Cursor's own "new model" signal. **This is the
  detector Cursor was missing**, on disk, no network.
- **`cursor/applicationOpenModelAppliedConfig`** — the selected model **with its parameters**,
  `effort` included.

**Three things this corrects:**

1. Tiering under Cursor is **not "human guidance"**: `effort` is a native parameter, so both
   dimensions apply exactly as in Claude Code.
2. The `family` field **is filled by nobody**: it derives from the name prefix, so the
   provider-diversity rule is automatic and checkable.
3. Auditing *which model ran the gate* **is mechanical**, not human attestation: read from
   `applicationOpenModelAppliedConfig`.

**Hard filters (100% automatic):** `supportsAgent == true`, `degradationStatus == 0`, and for the
`gate` tier `parameterDefinitions` must include a depth lever.

**Ranking by token/quality effectiveness:** the catalogue carries capabilities, **not quality or
price**. Benchmarks were rejected with reason — they measure generic capability, not *"passes
this framework's gates on this code"*. The only valid signal is the one Sprint 021's meter
produces:

```
cost per accepted unit = tokens spent ÷ work that passed the gates
```

A cheap model causing two gate rounds scores worse than an expensive one passing first time.
**That is the token/quality ratio, measured instead of declared.**

**The honest limit: cold start.** A newly discovered model has no history and cannot be ranked.

**What makes the automation safe: the gates.** A model without history **can be tried
automatically in authoring or mechanical work, because the gate catches bad output. It cannot be
tried in the gate, because there nothing catches anything.**

| Promotion step | Who decides |
| :--- | :--- |
| Detected in the catalogue or in `seenNewModelBadgeModelNames` | The script |
| Enters as a candidate for a sprint's `author` tier | The script |
| Its cost per accepted unit is measured | The meter |
| **Eligible for `gate`** only with proven history and a `family` different from `author`'s | The script |

The human chooses no model at any step. What never happens is a model reaching the position
where nothing verifies it without having been measured.

**Artifact:** `scripts/audit_cursor_models.py` — reads the SQLite read-only, applies the filters,
derives families, cross-references the meter's history and **proposes** tier assignments. Zero
network, zero credentials, stdlib `sqlite3` only. It keeps probe doctrine: **proposes and does
not execute**, except the hard filters, which are mechanical because they admit no judgment.

### Done-criterion

The same repository, opened with either tool, produces **the same set of artifacts with the same
names and paths**, and `close_workflow.md` Phase 2.6 seals or rejects it without being able to
tell which generated it. **If the gate can notice the difference, portability has not been
achieved.**

### Acceptance test — a whole sprint run under Cursor

A toy sprint executed end to end in Cursor on a test host. **Not a checklist: an execution.** The
precedent demanding it is in this repository — `F-093-N2` was found by *running* the close
protocol, not reading it, after that step had never once passed in any host.

| # | Step | Criterion |
| :--- | :--- | :--- |
| 1 | `install.py --target cursor` on a clean host | `.cursor/commands/`, `.cursor/rules/`, `.cursor/mcp.json` and `AGENTS.md` present; git hooks installed |
| 2 | Invoke the start protocol from Cursor | Anchor `IN_PROGRESS` with `session_tool: cursor` and a generated UID (`P8`) |
| 3 | Run the authoring phases | Every registry artifact appears at its declared path |
| 4 | Run the gates in fresh context | The sprint record proves both ran |
| 5 | Attempt a commit that violates a gate | The git hook **rejects** it, as under Claude Code |
| 6 | Attempt `git push --force` | The `pre-push` hook **rejects** it (`P9`) |
| 6b | `audit_cursor_models.py` derives families and checks `gate` ≠ `author` | The diversity rule is automatic and verifiable |
| 6c | A model with `degradationStatus != 0` or `supportsAgent: false` is excluded from all tiers | Hard filter, no human judgment |
| 7 | Close the sprint | Phase 2.6 seals. **Compare the resulting tree with an identical sprint run under Claude Code: they must be indistinguishable except `session_tool`** |

Step 7 decides. The first six check pieces; only the last checks the property the sprint is
named for.

**Declared risk:** step 5 must be tested with a **real** violation — an actual secret in a test
`Dockerfile`, not a simulated case. A gate proven only on a healthy tree proves nothing.

---

## Appendix — Sprint 027 (`autonomy-posture`), proposed

**Problem stated by the human:** in a host's recent sprints the session moved to
`bypassPermissions` because authorising every bash command is unworkable. What is wanted is a
configuration managing **effectiveness, memory loss, content drift and security over autonomy** —
four axes, not one.

**Diagnosis:** bypass is a binary instrument. It collapses the four axes into "everything
allowed" and, in doing so, **disables the 4 `deny` rules that are today the only defence** against
`git push --force`, `git reset --hard origin` and `rm -rf /`. The measured host configuration was
already good — 58 `allow` rules, 10 `deny`, with documented precedents — and was abandoned anyway,
which indicates the problem was granularity, not the list.

### What Claude Code's schema already offers and the framework does not use

| Mechanism | What it resolves |
| :--- | :--- |
| `permissions.defaultMode: "auto"` + `autoMode` object | A classifier instead of a prompt per command. Brings `allow`, `soft_deny` (*destructive that intent **can** clear*) and **`hard_deny`** (*security limits intent does **NOT** clear*) |
| `sandbox.enabled` + `autoAllowBashIfSandboxed` | **A contained command does not ask.** Effectiveness and security stop being a trade |
| `sandbox.credentials.files` (`deny` \| `mask`) | `RA-09 secret_sovereignty` moves from rule to OS control |
| `sandbox.network.allowedDomains` | Egress control |
| `plansDirectory` | **The plan lives in the repository by configuration.** Natively resolves the Claude Code half of `C0` |
| `PreCompact` / `PostCompact` hooks | Persist the anchor before losing context and re-read it after: `anti_amnesia` automated |
| `SubagentStop` hook | Verify the artifact a role owed, **the instant it finishes** |
| `SessionEnd` hook | Release the session lock; today only `Stop` refreshes the mirror |
| `fileCheckpointingEnabled` | *Snapshot before editing, restorable with `/rewind`* |
| `disableBypassPermissionsMode: "disable"` | Closes the escape hatch |
| A hook's `if` field | Filters by command pattern. Today `on_commit.py` runs on **every** Bash call |

### Configuration by axis

| Axis | Settings |
| :--- | :--- |
| **Effectiveness** | `defaultMode: auto`; `sandbox.enabled` + `autoAllowBashIfSandboxed`; complete the `allow` list — **`cd` first**, the reason every compound command prompts, plus `jq`, `tee`, `xargs`, `touch`, `chmod`, `which`, `basename`, `dirname`, `tr`, `cut` |
| **Security** | `autoMode.hard_deny`: history rewriting, repository deletion, secret exfiltration. `soft_deny`: `git reset --hard`, `git clean`, `docker compose down -v`. `sandbox.credentials.files` with `.env` in `deny`. `pre-push` hook (`P9`). **`disableBypassPermissionsMode`** |
| **Memory** | `plansDirectory` to the repository; `PreCompact` persists anchor and `task_scope.md`; `PostCompact` re-reads them; `fileCheckpointingEnabled`; **`SessionEnd` → `session_state.py suspend`** (`M6` of 021), **never `release`**: `SessionEnd` marks the end of the *session* and `release` seals the *sprint*, so wiring it to `release` would write a false `last_close_commit` on every session close and blind `detect_drift.py` |
| **Drift** | `SubagentStop` hook against `config/artifact_registry.json`: a role finishing without leaving its artifact is caught instantly, not at close |

### Why `disableBypassPermissionsMode` is not optional

If the framework's security comes to depend on `auto` mode and its `hard_deny`, leaving bypass
available makes the whole design optional — and this host's own precedent shows the option is
taken under friction pressure. Closing it is what makes the posture a posture rather than a
recommendation.

| Risk | Posture |
| :--- | :--- |
| `auto` mode delegates the decision to a classifier | It is a judgment, not a list. That is why `hard_deny` exists: what must not depend on judgment is enumerated |
| The sandbox breaks commands needing network or external paths | `allowedDomains` and `filesystem.allowWrite` are configured from what the host actually uses, measured before enabling — not guessed |
| `classifyAllShell: true` costs on every command | **Not enabled.** `allow` rules must keep short-circuiting the classifier |
| This is host configuration, and the nucleus is public | Configuration lives in the host (`RA-15`); the nucleus ships the **template** and the hooks. No real host value enters here |

### Applicability to Cursor — the gap this sprint created

**Almost none of the above applies to Cursor.** `defaultMode: auto`, the `autoMode` object,
`sandbox`, `plansDirectory`, `fileCheckpointingEnabled` and the
`PreCompact`/`PostCompact`/`SubagentStop`/`SessionEnd` hooks belong to Claude Code's
`settings.json`, which Cursor does not read. `SubagentStop` additionally **has no possible
equivalent**: Cursor has no subagent primitive.

**Consequence if uncorrected:** the same repository opened with Cursor ends up less protected, in
silence, while `agents.md §2 destructive_flags` and `RA-09` remain stated as if they applied. That
is the pattern this program pursues — **a control whose verdict depends on how it was run** —
committed this time by the design itself.

| Axis | Portable layer (git hooks + scripts) | Claude Code only |
| :--- | :--- | :--- |
| Security | `pre-push`, `pre-commit`, `commit-msg`, `submodule_purity` | `hard_deny`, `sandbox`, `sandbox.credentials` |
| Memory | Plan in the repository (`C0`), state anchor, `session_state.py` | `PreCompact`/`PostCompact`, `plansDirectory`, checkpointing |
| Drift | Artifact registry + Phase 2.6 + `make verify` | `SubagentStop` |
| **Effectiveness** | **— none** | `auto` mode, `autoAllowBashIfSandboxed` |

**Effectiveness does not port, and that is not pretended.** It is a property of how the harness
asks, not of the repository. The other three **do** port, and must — precisely so the Cursor
session is not the weak one.

**Binding rule this hardens:** *what must hold under both tools lives in git hooks or in scripts
the protocol invokes, never in `settings.json`.* Every mechanism in the right column is an
**acceleration** of something the left column already guarantees — never the sole instance of a
guarantee.

**Added done-criterion:** for every control in the right column, one exists in the left covering
the same risk with less comfort. A control with no portable counterpart is a rule the framework
applies in only one of its two tools, and is declared as such or not admitted.

---

## Appendix — Sprint 028 (`self-improvement-unblock`), delivered

**The framework cannot improve itself from a host.** Not because of any single rule, but through
the **absence of host-side destinations**: every learning artifact has its destination inside the
submodule, and `agents.md §3 strict_rule` forbids the host from writing there.

| # | Finding | Evidence |
| :--- | :--- | :--- |
| S1 | **Agent creation in hard contradiction** | `agents/agent_orchestrator.md:19` orders *"MUST author a new `.md` profile physically in `agents/`"*; `strict_rule` forbids it from a host. Deadlock |
| S2 | **Skills already solved this; agents did not** | `workflows/skill_forge_workflow.md` Phase 0 `forge_destination` forces a choice between (a) host-only `.claude/skills/` — **default**, (b) profile, (c) framework-wide. No equivalent exists for agents, and Claude Code discovers `.claude/agents/` just as it does `.claude/skills/` |
| S3 | **`RA-16` does NOT block new agents** | `scripts/verify_references.py` `check_invocation_coverage` audits `workflows/` and `scripts/` (requiring `invoked_by:`) and executable skills. **`agents/*.md` is only read to build the corpus**, never audited |
| S4 | **The profile tier is uninstallable** | `scripts/install.py:314` resolves `AGENTS_DIR / "profiles" / <name>` — only inside the submodule. `RA-15` forbids a real profile living there and names no alternative. **The middle tier of three has a destination and no address** |
| S5 | **Memory is a purge pipeline** | Three deletion mandates (`ephemeral_memory`, `definitive_amnesia`, `redundant_ki_purge`) against one manual-judgment preservation path (`constitutional_escalation`) |
| S6 | **The upstream route only fires under human pressure** | `extract_workflow` Phase 2 has the right design. Measured in a host: 13 findings, 8 sprints, 0 routed; sprint 087 recorded *"pending, scheduled after this closeout"* and it never happened |

**Today: creation blocked, promotion unaudited** — which is why learning dies in scratchpads.
**It must be: creation local and free, promotion gated.**

| Artifact | Host-side destination | Status |
| :--- | :--- | :--- |
| New skill | `.claude/skills/` | **Exists** (`forge_destination` option a) |
| New agent | `.claude/agents/` | **Missing** — native discovery available, doctrine absent |
| Family profile | A **named** host path, and `install.py` accepting paths outside the submodule | **Missing** — impossible today |
| Memory | `memory_index.json` already lives in the host | Exists, but is purged without escalating |

| # | Action | File |
| :--- | :--- | :--- |
| U1 | `agent_orchestrator.md` gains `forge_destination`'s equivalent: three destinations, **host-only by default** | `agents/agent_orchestrator.md` |
| U2 | `pipeline_workflow.md` Phase 4.1 names the chosen destination in `agent_assignment.md` | `workflows/pipeline_workflow.md` |
| U3 | `install.py` accepts `--profile <path>` outside the submodule; `RA-15` names the location convention instead of saying *"a private location"* | `scripts/install.py`, `agents.md §7` |
| U4 | **Preservation counterweight**: the close does not purge a memory item without its class being routed (host / profile / nucleus). A deletion with no destination is loss, not hygiene | `close_workflow.md`, `extract_workflow.md` |
| U5 | Promotion gate: a host-side agent or skill promoted to the nucleus passes `RA-16` and `RA-15` **in the PR**, not before | `scripts/verify_references.py` (documented) |

### Recommendation on the model selector — **do not create a new agent**

The human asked for *"an agent specialised in choosing which AI model each agent should use"*. The
recommendation is not to create it, and the argument comes from the framework itself:
`agents/token_economy_agent.md` exists and its charter is deciding **whether a recurring mechanism
should be a deterministic script or an agent judgment**. Applied to itself:

- Model choice is determined by the **role** in most cases → that is Sprint 022's static table,
  deterministic and free.
- Launching a subagent per task to decide the model **spends exactly what it tries to save** — a
  subagent is the unit of cost the usage report attributes 100% to.

**What is missing is the exception, not the agent:** when a task's difficulty diverges from its
role's default (the `devops_agent` on `haiku` that `C5` asks to author a Dockerfile). Resolved with
a **declared escalation** in `task_scope.md` — the role proposes, the record notes it, the human
sees it — owned by `token_economy_agent`, whose charter widens to hold the tier table.

---

## Appendix — Sprint 029 (`documentation-truth`), proposed

**Closes the queue.** Not "update the docs at the end": each sprint updates its own under `RA-05`.
This sprint does what **no individual close can do**: the cross-cutting narrative and widening the
counted set.

The README declares five figures and `check_readme_counts.py` verifies them: **10 rule contexts ·
13 agents · 34 skills · 12 workflows · 13 commands**.

**The sprints in this queue change none of the five.** They add no rules, agents, skills,
workflows or commands — they add **scripts** (`session_cost.py`, `detect_new_models.py`,
`audit_cursor_models.py`, `_root.py`, and 024/025's `_mode.py`, `submodule_purity.py`) and
**configuration registries** (`model_tiers.json`, `artifact_registry.json`), and the "At a Glance"
table has a row for neither.

It is `check_readme_counts.py`'s defect one level above the one Sprint 023 repairs: **the check
faithfully verifies what it counts, and what it counts is incomplete.** An entire surface can grow
without the table turning red. Baseline measured at `v4.5.0`: **17 scripts**, **3 config files**,
neither counted.

| Document | What goes false |
| :--- | :--- |
| `README.md` §At a Glance | No row for `scripts/` or `config/`. Eight sprints of work invisible to the only verified table |
| `README.md` line 60 | Cites `scripts/install.sh`, which Sprint 026 (`P3`) renames to `install.py --target` |
| `README.md` overall | **Does not mention Cursor.** After 026 the framework is a two-tool framework and the README describes one |
| `docs/guides/AGENTS_SLASH_COMMANDS_GUIDE.md` | Already drifted once (documented 11 commands while the README said 13). Nothing in `close` names it |

| # | Action | Why here and not in each sprint |
| :--- | :--- | :--- |
| T1 | **Widen the counted set**: rows for `scripts/` and `config/` in "At a Glance", with their counters in `check_readme_counts.py` | A sprint cannot add the row counting *its own* artifacts without the figure being stale until the next one touches it |
| T2 | **Rewrite the README for two tools**: Cursor stops being an absence and becomes a supported installation | Cross-cutting narrative; no sprint owns it alone |
| T3 | **`AGENTS_SLASH_COMMANDS_GUIDE.md` enters the artifact registry** with its producing phase | Closes the hole that already caused an `RA-14` violation |
| T4 | **ADRs for the decisions this plan made** (below) | `rules/documentation_standard.md §3` defines the triggers; several decisions meet them |
| T5 | **Every sprint declares its documentary impact in its own plan**, as a mandatory row. **And every measured figure carries the command that reproduces it** | Prevents documentation piling up at the end — the antipattern this sprint exists not to repeat |

| Decision | Why it deserves an ADR |
| :--- | :--- |
| Gates never drop tier | A permanent cost constraint with measured evidence behind it |
| No model-selector agent is created | Explicit rejection of a reasonable alternative, with its reason |
| Prices do not enter configuration, only the dated record | A counterintuitive architecture choice someone will try to "fix" |
| The session bound before tiering | A priority inversion based on measurement, not intuition |
| Cursor without API delegation | An evaluated and rejected alternative, reopenable under a declared condition |

**Limit:** does not rewrite documentation the other sprints already left correct. A sweep
rewriting correct documents is cost without signal, and risks breaking prose that already passed
its gate.

---

## Appendix — Sprint 030 (`token-economy-enforcement`), delivered

**Reassigned from `025`**, which shipped as `jurisdiction`. IDs are labels, not positions, so the
reassignment moves nothing else.

Motivated by the usage reports: **100% of spend in subagent-heavy sessions, 95% in sessions of 8+
hours, 90% above 150k of context.**

| Check | Result |
| :--- | :--- |
| `skills/token-saver-auditor/scripts/` | Only `__init__.py`. **The official auditor of the token rule has no auditor**, and the Three-File Standard counts it as an executable skill |
| Profiles with `model:` | **0 of 13** |
| `rules/token_economy.md` trigger | Fires on **intent** (*"auditing a plan's cost"*), never on **consumption** |
| Fixed per-session cost | `agents.md` = 169 lines. **The constitution is not the problem**; tool-result accumulation is |

**Cause by symptom, because they do not share one:**

- **Subagent-heavy** — `agents.md §6` mandates 8 roles per pass. `rules/token_economy.md §2`
  governs *what* a subagent's prompt contains and **nothing governs how many are launched or on
  which model**. Solved by Sprint 022.
- **Long sessions** — `rules/loop_governance.md` bounds `/loop` iterations and nothing bounds
  **sprint size**. Solved by Sprint 021's bound.
- **High context** — `§4` cites the benchmark (pruning to 5 calls: 71% → 91.6% accuracy with
  **−63%** tokens) and then declares it cannot act. Long context is expensive **and less
  accurate**: stale results describe superseded states.

| # | Action | Attacks |
| :--- | :--- | :--- |
| 1 | Give `token-saver-auditor` a body or retire it | The rule with no auditor |
| 2 | **Consumption trigger, not intent**: a context or planned-subagent threshold loads the rule and requires declaring the cost | The 90% |
| 3 | **Re-evaluation by evidence, not announcement**: a new model in the list is a *candidate*; the trial is **one** sprint with authoring roles a tier lower, decided by variation in gate rounds (`SPRINT_LOG.md` already records `Gate N, round R — REJECTED`). Maximum cadence: once per release cycle, never mid-sprint. **First trial already declared**: `author` tier on `opus`+`low` versus `sonnet`+`medium` | Cost drift |

**Explicit limit:** the gates (`qa_agent`, `tester_agent`, `principal_agent`) **stay at the top
tier**. Across four consecutive host sprints every central defect was found by a gate and nothing
else, and several had survived their author's verification. Cheapening the reviewer is the first
thing a budget attacks and the last thing that helps.

---

## Appendix — Sprint 061, deployed in `v4.44.0`

Items routed out of Sprint 060 with a human decision each. Order of the rows is the order of work. The table below is the proposal as written at Sprint 060 closeout; the table "Measured state at the close of Sprint 061" after it records the state of each row.

| # | Item | Decision |
| :--- | :--- | :--- |
| 1 | Framework format analysis: which format is right for each artifact type (Markdown, JSON, HTML or other), measured and decided | First unit of the sprint (human decision 2026-11-21) |
| 2 | `KI-060-14`: cost of the rule audit loop and size of `task_scope.md` (at `a771f6c` the file had 2059 lines, 539453 bytes and 45 round headings; round 43 took about 284 minutes, 125 tool calls, 284026 subagent tokens) | Sprint 061 scope, after the format analysis (human decision 2026-11-26) |
| 3 | `KI-060-23`: trusted installer for `venv_skillopt` (the gates' interpreter), which is in the sandbox `denyWrite` under `RA-19` (3) and today only updates outside the sandbox; measured 2026-11-26: `pytest 9.1.1` installed against the `9.2.0` pin of `requirements-test.txt` | Sprint 061 scope with the broker as model: a process outside the sandbox that installs only from hash-pinned requirements (human decision 2026-11-26) |
| 4 | `KI-060-30`: user-scope registration of the `agents-graph` MCP server and the graph A/B (`GRAPH_AB_MEASUREMENT.md`, D14 criterion at least 30 % fewer `fresh` tokens). `install_broker.py` installs only from a signed tag or a `main` commit | Sprint 061 scope: the human installs with M-18 from the 060 tag and registers the server, then a 061 unit creates the A/B with `session_cost.py` under the sandbox (human decision 2026-11-29) |
| 5 | `KI-060-33` (former M-05): remove the project-scope `graphify` entry from `claude/mcp.json` after `claude mcp list` shows `agents-graph` | Sprint 061 scope, after the registration of row 4 (human decision 2026-11-29, option A) |
| 6 | `KI-060-44` (`D31`, `ADR-0034`): three measurements of `graph_first_guard.py` after the human installs from `v4.43.0` and registers the hook (`docs/guides/GITHUB_BROKER_SETUP_GUIDE.md` section 3.7 step 4). (a) `python3 scripts/check_graph_usage.py --current-sprint` exits `0` with the last line `guard: registered` from the first session after the installation. (b) Whether a subagent call gives the hook the subagent transcript or the main session transcript. (c) Write protection of the installed copy, four probes from a sandboxed shell, each expected non-zero, only the exit code recorded: `test -w ~/.config/agents-graph/graph_first_guard.py`, `: >> ~/.config/agents-graph/graph_first_guard.py`, `mv ~/.config/agents-graph/graph_first_guard.py ~/.config/agents-graph/x` and `ln -s /dev/null ~/.config/agents-graph/probe`; a probe that exits `0` is an S0 finding | Sprint 061 scope, measured in the first session after the installation (`Q-43`) |
| 7 | `orjson` <= 3.13.0 in `requirements-skillopt.txt` (PYSEC-2026-4403..4406: key-hash collision in `loads()`, two heap overflows in `dumps()`, use-after-free in `loads()`); no fixed version on 2026-12-12; pulled only by `gradio`, imported by no file of `scripts/`, `hooks/`, `skills/` or `tests/`; `venv_skillopt` holds `3.12.0` against the `3.13.0` pin | Sprint 061 scope: remove `gradio` if no skill uses it, or raise the pin when a fixed version exists, and reinstall `venv_skillopt` from the pins with the trusted installer of row 3 (human decision 2026-12-12, session 136) |
| 8 | `hooks/on_commit_msg.py` line 71 logs only the first 80 characters of the commit subject to `memory/telemetry/raw_errors.json`, not which audit of `MESSAGE_AUDITS` or the Conventional Commits check failed; at the Sprint 060 extraction (2026-12-12) `skills/compliance-checker/scripts/distill.py` counted 9 `MESSAGE_GATE_VIOLATION` entries and promoted a clause no entry can attribute to a rule | Sprint 061 scope: log the failing audit code with each entry, and make `distill.py` count by code, with a test that two failures of different audits produce two rows (human decision 2026-12-12, session 136, extraction Phase 2.5) |
| 9 | The agent cannot read why a required check failed: `pr_status` of the broker returns only each check's conclusion, the broker has no operation that reads a check run's output or job log, and the App holds no `Actions: read` permission (`ADR-0025`, `ADR-0031`, `ADR-0035`); the public API without a session returns only the annotation line (`GET /repos/{owner}/{repo}/check-runs/{id}/annotations`), and the job log returns `403` (`GET /repos/{owner}/{repo}/actions/jobs/{id}/logs`); `gh` cannot read its configuration under the sandbox (`RA-09`). Measured at the Sprint 060 deployment (2026-12-13, PR `#99`, tip `f820e82`): `audit` failed in both runs with the only annotation "Vale and reviewdog exited with status code: 2", and the agent needed the human to copy the step log from the browser | Sprint 061 scope: a broker operation that returns the failing step output of a check run of an open pull request, the App permission it needs as an ADR amendment, a `deployment_workflow.md` `pr_flow` step that reads it when a required check fails, and a test (human decision 2026-12-13, session 136) |
| 10 | `workflows/deployment_workflow.md` `ledger_seal` step (1) runs `check_role_artifact.py --owner-commit HEAD`, which holds only while the seal commit is `HEAD`; a commit after the seal (a sprint record, or a line added under the sealed version by a re-plan) makes it exit `1`. Measured at the Sprint 060 deployment (2026-12-13, session 136): exit `1` at `HEAD` `d60439e` (touches `SPRINT_LOG.md`) and at `25a74d2` (a line under `[4.43.0]` is not a seal), exit `0` at the seal commit `f820e82`; after the PR `#99` squash and the history rewrite the seal commit is in no reachable history, so at the KI-060-56 deployment (2026-12-15) step (1) exits `1` at `HEAD` `04fbb34` and cannot run at the seal commit (human decision 2026-12-15: the recorded exit `0` of `f820e82` stands) | Sprint 061 scope: step (1) names the seal commit (the last commit that renames `[Unreleased]` to a version) instead of `HEAD`, resolved by a script, with a test that a commit after the seal keeps step (1) at exit `0` (human decision 2026-12-14, session 136) |
| 11 | `history_host_rewrite` step (b) of `workflows/deployment_workflow.md` needs the human to run 14 commands by hand (protection backup and test `PUT`, bundle checks, disable `main` protection and the `version-tags` ruleset, force-push of `main` and tags, branch deletes, re-enable and compare), because `ADR-0032` H4 and H8 give the broker no force-push and no `Administration` permission so that no agent can rewrite `main` at any time. Measured at the Sprint 060 deployment (2026-12-14, PR `#100`, new `main` `27cb909`). After the rewrite a host's `.agents` does not follow: `scripts/sync_agents_pin.py` runs `git fetch --tags <remote>` without `--force` (line 149), so every rewritten tag the host already holds is refused and the script prints `ping failed` and keeps the old pin with exit `0`; measured on 2026-12-15 on a clone of the backup bundle pointed at `origin`: `git fetch --tags origin` exit `1`, 59 lines `would clobber existing tag`, local `v4.42.0` still at the pre-rewrite commit. Even with the fetch, a pin older than `v4.43.0` has no `config/allowed_signers`, so the verification of `v4.43.0` refuses (exit `2`) by design; the first re-point is manual, with the tag verified against the nucleus checkout's `config/allowed_signers` (human decision 2026-12-15) | Sprint 061 scope: evaluate a one-shot broker operation bound to a bundle whose SHA-256 the script printed (protection backup, disable, force-push, branch deletes, re-enable and compare in one audited call), the App permission it needs and its exposure as an `ADR-0032` amendment, with tests; or keep the human route and record why (human decision 2026-12-14, session 136); and decide how a host learns that the nucleus history was rewritten (for example, `sync_agents_pin.py` prints a distinct non-silent message when the tag fetch is refused for clobbering, and the deployment step (e) gives the host re-point command), with a test of a stale clone against rewritten tags |
| 12 | `workflows/deployment_workflow.md` `history_host_rewrite` (b1) list command `gh api repos/<repo>/rulesets --jq '.[] \| select(.enforcement == "active") ...'` (Z-25 `6ef6a33`) filters on `.enforcement` only, not on a target of `main` or tags as `ADR-0036` states, has no `--paginate` (the endpoint pages at 30 per GitHub's documentation, not measured) and lists organization rulesets by default (`includes_parents`), which a per-repository `PUT` cannot change. Recorded at the Sprint 060 deployment (2026-12-14, QA Gate 1 round 11 QA11-01, QA11-02 and Tester Gate 2 round 9 T9-01, all S3); 2 active rulesets in the nucleus, and a missed ruleset fails closed with `GH013` | Sprint 061 scope: add `--paginate` and `?includes_parents=false`, filter on a target of `main` or tags, and align `ADR-0036` with the command, with a jq test over a sample list (human decision 2026-12-14, session 136) |
| 13 | Commit citations by short SHA break at the squash merge: `CHANGELOG.md` entries, ADRs and sprint records name the sprint-branch commit, which the `merge_pr` squash leaves out of `main`; measured at the Sprint 060 deployment (2026-12-15, QA Gate 1 round 12 QA12-01, S2): `git cat-file -e` fails for 223 of 225 SHAs of `[4.43.0]`, 157 of 157 of `[4.42.0]`, 104 of 105 of `[4.41.0]` and 163 of 163 of `[4.40.0]`, and `ADR-0037` line 46 cites Z-25 `6ef6a33`, reachable only as the PR `#101` squash `96f7581`; `check_changelog_tags.py` and `check_sprint_refs.py` exit `0` on them. Same round: the tag protection steps of `workflows/repository_hardening_workflow.md` phase 8 (`ADR-0037`, Z-29) check no `enforcement` value in steps (1) and (4) (QA12-02, S3) and have no stop rule for a refused step (3) or a differing step (4) read (QA12-03, S3) ; Tester Gate 2 round 10 confirms QA12-01 (T10-01, S2) and finds that step (4) compares neither `actor_id` with `<app-id>` nor `bypass_mode` with `always` (T10-02, S3) | Sprint 061 scope: choose the citation method (a merge that keeps the sprint commits, citations to the squash commit, or a translation at merge like the `history_host_rewrite` commit map) and make `check_changelog_tags.py` or `check_sprint_refs.py` fail on an unresolvable SHA, with a test; add the `enforcement`, `actor_id` and `bypass_mode` checks and the two stop rules to the phase 8 tag steps (human decision 2026-12-15, session 136) |
| 14 | `scripts/github_broker.py` `push_tag` creates the annotated tag in the local repository before the push and keeps it when the push is refused, so the next `push_tag` of the same name fails with `fatal: tag 'vX.Y.Z' already exists`; measured at the Sprint 060 deployment (2026-12-15, KI-060-56): the tag object `ce477c2` of the refused push of `v4.43.0` (target `624bcc0`, never on GitHub) blocked the call at `7eed553` until the agent ran `git tag -d v4.43.0` with the human's OK. Same deployment: the broker has no branch-delete operation, so `local_prune` could not delete `origin/ai-sprint/060` and the human deleted it | Sprint 061 scope: `push_tag` deletes the local tag when the push fails, with a test of a refused push followed by a successful one; evaluate a branch-delete operation for merged `ai-sprint/*` and `hotfix/*` heads (human decision 2026-12-15, session 136) |
| 15 | `workflows/deployment_workflow.md` `history_host_rewrite` step (e) GitHub Support purge request (cached views of the unreachable pre-rewrite objects and the `refs/pull/*` of pull requests `#1` to `#101`) is not sent: at the Sprint 060 deployment (2026-12-15) the agent wrote the request text in chat and `docs/sprints/060-core-pipeline/HISTORY_REWRITE_MEASUREMENT.md` (D-15, `ace9ae1`) records it as pending, as the human says; the effective purge is in its `Not measured` rows | Sprint 061 unit (human decision 2026-12-15, session 136): the agent writes the request text without host names into the sprint, the human sends it and gives the ticket reference, and the sprint log records the date and reference; done when the human confirms the send; whether GitHub purged is recorded as not measurable unless GitHub's reply states it |

### Measured state at the close of Sprint 061

Source: Work tables of `docs/sprints/061-core-pipeline/task_scope.md` (units R-01..R-07, C-01..C-04, G-01..G-16 with their commit SHAs) and the `## Out of scope` table of `docs/sprints/061-core-pipeline/IMPLEMENTATION_PLAN.md`. `v4.44.0` was deployed on 2026-12-21 (merge commit `a3afca1b`); the rows were written before it, on branch `ai-sprint/061`. Unit C-05 (this file) is the last unit of the sprint.

| # | State | Closed by (measured) |
| :--- | :--- | :--- |
| 1 | Moved to 062 | `IMPLEMENTATION_PLAN.md` Out of scope, row "Análisis de formato de artefactos" (reordered by D1); no 061 unit touches it |
| 2 | Moved to 062 | Out of scope, row "Fila 2"; no 061 unit touches it |
| 3 | Moved to 062 | Out of scope, row "Fila 3", with U1-U7; no 061 unit touches it |
| 4 | Moved to 063 | Out of scope, row "Filas 4-6"; no 061 unit touches it |
| 5 | Moved to 063 | Same Out of scope row as row 4 |
| 6 | Moved to 063 | Same Out of scope row as row 4 |
| 7 | Landed on the sprint branch | C-01 `641bcf0` (`skillopt[claude]` without `webui`, closure and hashes regenerated, D8); C-02 `044872f` and C-03 `c47f17b` (`config/advisory_exceptions.json` and its check, D9). The reinstall of `venv_skillopt` named in the row is not measured here: `skillopt` is not installed in `venv_skillopt` (D8) |
| 8 | Moved to 063 | Out of scope, row "Fila 8"; no 061 unit touches it |
| 9 | Landed on the sprint branch, no new broker operation | D14: the official MCP server carries `get_job_logs` (G-03 `f530f05` allowlist and toolsets; L1 measured in G-01 `0e7842f`); R-05 `c0d1820` adds the `get_job_logs` read to `pr_flow` in `workflows/deployment_workflow.md`. The `Actions: read` App permission as an `ADR-0025` amendment is not a 061 unit: the row's broker-operation route was replaced by D14 |
| 10 | Landed, then retired in Phase 7 | D13: R-03 `0f442d7` (`check_role_artifact.py --owner-commit seal`, test, `fix(` commit); R-05 `c0d1820` (`ledger_seal` step (1) with `--owner-commit seal`). Retired 2026-12-21 by human decision after Tester findings T61-01, T61-03 and T61-05 (each history resolution of the seal let the previous release's seal pass): QG5-1 `fe5e328` removes the `seal` form, QG5-2 `1293608` puts `ledger_seal` step (1) back on `--owner-commit HEAD` at the seal commit; the row 10 case (a commit after the seal fails step (1)) stays open and fails closed. Tester round 4 (`RECORD`, S3, T61-08): a later commit shaped like a seal still passes step (1); QG6-1 `0e83b62` narrows the workflow sentence to "a later commit that is not a ledger seal within the `owner_writes` bound makes the step exit non-zero" |
| 11 | Moved to 062 | Out of scope, row "Filas 11 y 12": human route documented with the broker retirement; no 061 unit touches `scripts/sync_agents_pin.py` or the 14-command step |
| 12 | Moved to 062 | Same Out of scope row as row 11; no 061 unit touches the `history_host_rewrite` (b1) command or `ADR-0036` |
| 13 | Landed on the sprint branch | D12: citation method decided as a merge commit instead of a squash (R-01 `47bf711`, `cfbbef1`: `RA-08` prohibits only squash in the merge); R-02 `8b95f42` (`check_changelog_tags.py` check 3, test, `fix(` commit); R-04 `6fe152a` (branch integrated by merge commit in `audit` and `prune`); R-05 `c0d1820` and R-06 `dfdedb4` (squash texts of `deployment_workflow.md` and `close_workflow.md`). Phase 8 tag steps: R-07 `28e76fa` (D15: `enforcement`, `actor_id`, `bypass_mode`, two stop rules). Squash texts of four other files remain: see the Sprint 062 appendix |
| 14 | Moved to 062, no code in 061 | Out of scope, row "Fila 14": `push_tag` retirement goes with the broker retirement; branch deletion is covered by `delete_branch_on_merge` (G-07 `50ccd7d`), a human step in the web with no automatic check (D6). Whether the setting is on is not measured |
| 15 | Ticket referenced; purge effect not measured | GitHub Support ticket `#5156914`, opened by the human on 2026-12-15 for H-010 (it asks the garbage collection of the unreferenced H-010 commits and of their cached views, not the `refs/pull/*` of pull requests #1 to #101 nor the pre-rewrite objects of Sprint 060). The human sent a reply with those two points in the same ticket on 2026-12-21 (`SPRINT_LOG.md` section "GitHub Support purge request"). Whether GitHub purged: not measured, not measurable unless GitHub's reply states it |

Remote branch `hotfix/H-010`: still present at `e3768f4` (measured by the human on 2026-12-20, `docs/hotfixes/H-010-broker.md`, C-04 `eec5c0d`). Its deletion is a human step that has not been done.

---

## Appendix — Sprint 062, deployed in `v4.45.0`

Items routed out of Sprint 061 by decision D1 (human decision 2026-12-15) and by the `## Out of scope` table of `docs/sprints/061-core-pipeline/IMPLEMENTATION_PLAN.md`. Order of the rows is the order of work as proposed; the order Sprint 062 followed is its decision D2 (blocks S, G, C). The State column is measured on branch `ai-sprint/062` on 2026-12-24, before the deployment; `v4.45.0` was deployed on 2026-12-26 (merge commit `6889f52f`). Unit IDs and SHAs come from `docs/sprints/062-core-pipeline/task_scope.md` (re-measure with `git log --oneline main..ai-sprint/062`); D-numbers in the State column are decisions of `docs/sprints/062-core-pipeline/IMPLEMENTATION_PLAN.md`. Block S (external skills, units S-01 to S-41) entered the sprint by human decision on 2026-12-22 and was not a row of this appendix.

| # | Item | Origin | State |
| :--- | :--- | :--- | :--- |
| 1 | G5: signed release from GitHub Actions and retirement of the broker (`scripts/github_broker.py`). First unit of the sprint | D1, D7, Out of scope row 1 | Signed release from GitHub Actions: landed on the sprint branch, G-08 `d2c3be43`, G-09 `b718aab8`, ADR-0040 G-07 `83ac27cc`, documents G-14 `a3164b51`, G-16 `ae42e459`; the workflow has not run on GitHub, its first use is the Sprint 062 deployment. Retirement of the broker: decided against (human, 2026-12-22, D10): the broker keeps `push_branch`, `open_pr`, `pr_status`, `merge_pr`, `dependabot_alert` and loses `push_tag`, `create_release` (G-11 `94977e29`); declared cost: the App private key stays on the machine |
| 2 | Update-policy ADR U1-U7, including the version update of the MCP binary pinned in `config/github_mcp.json` | Out of scope row 2; `docs/plans/061_PHASE1_DEBATE.md` | Moved to 063 (D1) |
| 3 | Artifact format analysis: which format is right for each artifact type (Markdown, JSON, HTML or other), measured and decided | Appendix 061 row 1 (human decision 2026-11-21), reordered by D1 | Moved to 065 (D1) |
| 4 | `KI-060-14`: cost of the rule audit loop and size of `task_scope.md` | Appendix 061 row 2; Out of scope row "Fila 2" | Moved to 065 (D1) |
| 5 | `KI-060-23`: trusted installer for `venv_skillopt`, which is in the sandbox `denyWrite` under `RA-19` (3) | Appendix 061 row 3; Out of scope row "Fila 3" | Moved to 065 (D1) |
| 6 | History rewrite: whether a one-shot broker operation replaces the human route (14 commands of `history_host_rewrite` step (b)), or the human route stays with its reason recorded; how a host learns that the nucleus history was rewritten (`scripts/sync_agents_pin.py` message when the tag fetch is refused for clobbering) | Appendix 061 row 11; Out of scope row "Filas 11 y 12" | Landed: human route kept (D13); G-21 `3a814fdb` explains a moved tag in `scripts/sync_agents_pin.py` |
| 7 | `history_host_rewrite` (b1) list command: `--paginate`, `?includes_parents=false`, filter on a target of `main` or tags, and `ADR-0036` aligned with the command | Appendix 061 row 12; Out of scope row "Filas 11 y 12" | Landed: G-15 `8d307cc1` (two paginated commands; the `gh` form was not run); `ADR-0040` (G-07 `83ac27cc`) amends the listing command of `ADR-0036` |
| 8 | `push_tag` of `scripts/github_broker.py` leaves the local tag after a refused push; it is retired with the broker (row 1), no separate fix | Appendix 061 row 14; Out of scope row "Fila 14" | Closed with G-11 `94977e29`: `push_tag` removed from the repository code; the installed copy keeps it until the human reinstalls the broker (D12) |
| 9 | Squash-merge texts outside units R-05 and R-06, restated to the merge commit of D12: `workflows/start_workflow.md` line 27; docstrings and comments of `scripts/detect_drift.py` (around line 142), `scripts/session_state.py` (around lines 486 to 504) and `scripts/branch_sovereignty.py` (docstring lines 7 to 12, line 58 and its help text) | Human decision 2026-12-20, `docs/sprints/061-core-pipeline/task_scope.md` section "Wave 2 execution decisions (2026-12-20)", row R-01 | Landed: C-01 `721d16e8`, C-02 `fa84cab2`, C-03 `24daef9f`, C-04 `4b47fb23`; the line numbers in the Item cell are those of the decision date |
| 10 | `scripts/check_gate_log.py` and `scripts/check_role_artifact.py` accept a Quality Gate table with missing rounds: Tester rounds 3 and 4 of 061 sat inside the template's HTML comment and both checks exited 0; require consecutive rounds per gate from 1 | Sprint 061 close, KI K1 (human decision 2026-12-21, `extract_handoff`); fixed by `9027b43` in the 061 log | Landed: C-05 `7312567c`, C-06 `0ff4a3ea`, from sprint 62 on |
| 11 | Phase 7 remediation row ids: `scripts/check_sprint_refs.py` reads any `X-NN` row of `task_scope.md` as a plan unit and any `R<n>-<n>` inside a finding id as a gate finding, so 061 used `QG<n>-<n>` rows and renamed a gate id; state the id convention in `workflows/pipeline_workflow.md` Phase 7 | Sprint 061 close, KI K2 (same decision) | Landed: C-07 `b5ff8df6` |
| 12 | `scripts/unit_cost.py` raises `ValueError: max() iterable argument is empty` (line 321) instead of exiting 2 when no unit resolves (`agents.md` §1 `exception_handling`); `fix(` with a paired test | Sprint 061 close, KI K3 (same decision); `unit_cost_compare` exit 1 | Landed: C-08 `ea1505a4` |
| 13 | `docs/guides/GITHUB_ACCESS_GUIDE.md` section 5 tells the human to run `claude mcp get github`, which prints the `GITHUB_OAUTH_CLIENT_SECRET` value of the registration; the secret reached the agent chat and the human rotated it. Replace the step with `claude mcp list`, which prints no environment, and state that `get` prints it | Host acceptance of `v4.44.0`, 2026-12-22 (human decision 2026-12-22) | Landed: G-01 `e7b8e3f8` |
| 14 | `scripts/install_github_mcp.py` line 230 overwrites the binary in place (`target.write_bytes`); macOS then kills the new binary with exit `137` (`--version` included) until a copy and rename gives it a new file. Write to a temporary file in the same directory and rename it; `fix(` with a paired test | Host acceptance of `v4.44.0`, 2026-12-22 (human decision 2026-12-22) | Landed: G-02 `c869b1e6`; not measured against a real signed binary on macOS |
| 15 | `scripts/install_github_mcp.py` reports `claude mcp add exited 1: MCP server github already exists in local config` and stops; detect an existing `github` registration and print the removal command (`claude mcp remove github -s local`) | Host acceptance of `v4.44.0`, 2026-12-22 (human decision 2026-12-22) | Landed: G-03 `32964086`; not measured against the real `claude mcp add` |
| 16 | `claude/mcp.json` still ships the remote `github` server (`https://api.githubcopilot.com/mcp/`), which `install.py` merges into the host `.mcp.json` and which conflicts with the pinned local server of `ADR-0038` (`claude mcp list`: "Conflicting scopes"); remove the entry from the template and from hosts on install | Host acceptance of `v4.44.0`, 2026-12-22 (human decision 2026-12-22) | Landed: template G-04 `9c521e4b`, hosts G-05 `eb087af8`; not measured in a real host |
| 17 | The broker MCP server `agents-broker` is registered at user scope, so it is listed as connected in host sessions although a host has no broker (`ADR-0038` D7); the `H-010` guard refuses other repositories. Register it at local scope in the nucleus only; closes with row 1 if the broker is retired first | Host acceptance of `v4.44.0`, 2026-12-22 (human decision 2026-12-22) | Local scope documented in G-17 `d932b71e`; no registration command at local scope was run, it is a human step of the reinstall |
| 18 | `docs/guides/GITHUB_ACCESS_GUIDE.md` troubleshooting table has no row for `SSL: CERTIFICATE_VERIFY_FAILED` from the python.org Python on macOS; fix: run `Install Certificates.command` of that Python version | Host acceptance of `v4.44.0`, 2026-12-22 (human decision 2026-12-22) | Landed: G-01 `e7b8e3f8` |

Mode set of Sprint 061: abort criterion 1 of the plan would have moved mode `app` to 062 if M1 failed, and the `builtin` mode out of 061 if M3 failed. Measured in G-01 (`0e7842f`, recorded in `docs/sprints/061-core-pipeline/task_scope.md`): M1 PASS and M3 PASS, so both modes stayed in 061 and no mode row enters this appendix.

---

## Appendix — Sprint 063, proposed

Items routed to this sprint by two decisions: D1 of Sprint 061 (with the `## Out of scope` table of `docs/sprints/061-core-pipeline/IMPLEMENTATION_PLAN.md`) and D1 of Sprint 062 (with the `## Out of scope` table of `docs/sprints/062-core-pipeline/IMPLEMENTATION_PLAN.md`). Order of the rows is the order of work. State measured on 2026-12-27: the units named in the State column have landed on branch `ai-sprint/063`. The gate verdicts are in `docs/sprints/063-core-pipeline/SPRINT_LOG.md`. `v4.46.0` was deployed on 2026-12-27 (merge commit `d8feaa60`).

| # | Item | Origin | State |
| :--- | :--- | :--- | :--- |
| 1 | Update-policy ADR U1-U7, including the version update of the MCP binary pinned in `config/github_mcp.json` | Appendix 062 row 2; 062 D1; `docs/plans/061_PHASE1_DEBATE.md` | Done: P-01 `e78405d3` (ADR-0041), P-02 `eafbc4ea` (binary `v2.4.1`). The ADR leaves U3 to U6 to appendix 064 |
| 2 | Executed cleanup of `agents.md`, with a size check in `make verify`. Measured size: 20155 bytes with `wc -c agents.md` on 2026-12-22 and again on 2026-12-24; target of Sprint 059: 20000. The cleanup covers the rows specific to one tool (`RA-09`, `RA-18`, `RA-19`) | 062 D1; 062 Out of scope row "Limpieza de `agents.md`" | Done: P-04 `1f3d27df`, P-05 `1d940c57` (19958 bytes), P-06 `4f4ecac4` (limit of 20000 bytes checked by `scripts/verify_references.py`) |
| 3 | Analysis of Claude Code, Codex and Cursor, and the plugin decision: portability analysis; plugin packaging; registration of the MCP server in Cursor and Codex (H11); the GitHub server in Cursor and Codex (G-04 `9c521e4b` leaves Cursor without it). `F-055-N1` (the MCP server runs outside the sandbox) stays open and plugin packaging is its candidate | 061 D1, Out of scope rows 4 and "F-055-N1"; 062 D1, Out of scope rows "Servidor de GitHub en Cursor y Codex" and "`F-055-N1`" | Done as analysis and decision: A-01 `719990a8`, A-02 `24526f75` (ADR-0042). The implementation is in appendix 064. `F-055-N1` stays open: a plugin alone does not close it, on derived evidence |
| 4 | Rotation of the signing key: possible from the version after `v4.45.0`, once hosts run `v4.45.0` | 062 Out of scope row "Rotación de la clave de firma" | Moved to appendix 064 (plan D1) |
| 5 | `KI-062-01`: `context_limits.haiku` in `config/model_tiers.json` does not match the Models overview page read on 2026-12-22; measure the alias, then correct the row | Human decision 2026-12-24; `docs/sprints/062-core-pipeline/SPRINT_LOG.md` KI table | Done: P-03 `bf9801a1` |
| 6 | `KI-062-30`: the `session_lock_check` row of `workflows/start_workflow.md` says to abort when another session holds the lock, while `claim` of `scripts/session_state.py` takes it over when the holder's transcript is 30 minutes old or more | Human decision 2026-12-24; `docs/sprints/062-core-pipeline/SPRINT_LOG.md` KI table | Done: I-07 `a1d6025f` |
| 7 | `KI-062-33`: the dependency gate of `hooks/on_commit.py` misses some additions in a `pyproject.toml`: a name with extras, a URL or a marker in an array, and a one-line `dependencies = [...]` | Human decision 2026-12-25; `docs/sprints/062-core-pipeline/SPRINT_LOG.md` KI table | Open, moved to appendix 066 row 15: I-05 `4860e3c9` is reverted by `ba06b7aa` (human decision 2026-12-27) |
| 8 | `KI-062-32`, first part: the dependency gate of `hooks/on_commit.py` does not see a name without a version operator right after it in a requirements file (`requests`, `requests[socks]>=2`). Starting point: the parser of `642da04c` and its table of lines compared with pip, withdrawn by QG5-1; findings R5-1 to R5-4 are its known defects | Human decision 2026-12-25; `docs/sprints/062-core-pipeline/SPRINT_LOG.md` KI table | Open, moved to appendix 066 row 15: I-06 `c8e8bfc4` is reverted by `e7a5bb17` (human decision 2026-12-27) |
| 9 | `KI-062-39` (`S0`, vector `V1`): in a host whose root is below the top of its repository, a planted `.git` file makes the commit hook run a program outside the sandbox. Decide whether `scripts/install.py` refuses that layout, and measure whether the sandbox lets the agent create the file | Human decision 2026-12-26, an exception to the rule that an `S0` blocks the deployment; `docs/sprints/062-core-pipeline/SANDBOX_ENUMERATION.md` section 3 | Open (`S0`), moved to appendix 066 (plan D2) |
| 10 | `KI-062-40` (`S0`): three commands that no hook runs write through a link: `install.py --target cursor` with a linked `.cursor/rules`, the nucleus boot with a linked bridge lock, and `loop_guard.py start` with a linked state anchor. Make them use `hooks/safe_write.py` or refuse the link | Human decision 2026-12-26, an exception to the rule that an `S0` blocks the deployment; `docs/sprints/062-core-pipeline/SANDBOX_ENUMERATION.md` section 5 | Done: S-03 `2dd3c643`, S-04 `efc13bb6`, S-11 `51e21a2c`, S-05 `8f02ec24`, S-06 `38e34738`. The writes of `scripts/install.py` through a link are other defects, open in appendix 066 (`KI-063-6` to `KI-063-8`) |
| 11 | `KI-062-45`, to do among the first rows: `scripts/install.py` does not prune the retired `SubagentStop` hook of a host first installed at v4.40.0. Call `prune_deprecated_hooks` in `merge_into`, with a test through the installer | Human decision 2026-12-26; Tester Gate 2 round 3 of `docs/sprints/062-core-pipeline/SPRINT_LOG.md` (T3-3) | Done: I-01 `5ff477b0`, in `scripts/merge_json.py` |
| 12 | `KI-062-43`: `scripts/install.py` glues the import to the last line of a `CLAUDE.md` with no final newline | Human decision 2026-12-26; Tester Gate 2 round 3 of `docs/sprints/062-core-pipeline/SPRINT_LOG.md` (T3-1) | Done: I-02 `26cdd87a` |
| 13 | `KI-062-44`: `scripts/check_remediation_chain.py` misreads file names with a space, an accent or a quote; the test covers the four name shapes | Human decision 2026-12-26; Tester Gate 2 round 3 of `docs/sprints/062-core-pipeline/SPRINT_LOG.md` (T3-2) | Done: I-03 `a40f17bf` |
| 14 | `KI-062-35`: `scripts/graph_first_guard.py` looks for the graph under the `cwd` of the payload, so its reminder does nothing in a subdirectory | Human decision 2026-12-26; reported during QG7-1 (`a65b607e`) | Done: I-04 `4dd90dc4` |

---

## Appendix — Sprint 066, proposed

This sprint runs after Sprint 063 and before Sprint 064 (plan D2 of `docs/sprints/063-core-pipeline/IMPLEMENTATION_PLAN.md`, confirmed by the human with the plan approval on 2026-12-27). Order of the rows is the order of work. The three waves of Sprint 066 passed both gates on 2026-12-30: the State column names the units and commits of branch `ai-sprint/066`. `v4.47.0` was deployed on 2026-12-30 (merge commit `8016fcb5`). Unit ids and limits come from `docs/sprints/066-core-pipeline/task_scope.md`, `SPRINT_LOG.md` and `IMPLEMENTATION_PLAN.md` of that sprint (D-numbers in the State column are decisions of that plan).

| # | Item | Origin | State |
| :--- | :--- | :--- | :--- |
| 1 | `KI-062-39` (`S0`), two scopes. Nested host: a planted `.git`. Ordinary host: a planted `.git/commondir`, or a bare repository at the root without `.git/HEAD`. Two sandboxed sessions measured on 2026-12-27 (section 3 of the enumeration): each route needed at least one file whose tried operation was denied; section 3.5 lists what is not measured. Design and prototype: [COMMIT_HOOK_ISOLATION_DRAFT.md](../../../sprints/063-core-pipeline/COMMIT_HOOK_ISOLATION_DRAFT.md). See [SANDBOX_ENUMERATION.md](../../../sprints/063-core-pipeline/SANDBOX_ENUMERATION.md) of Sprint 063 | Appendix 063 row 9; 063 plan D2 | Done on the branch (D2): S-02 `055d1d2e`, S-03 `6a80be88`; tests QG1-1 `0175b268`. Limits of the hooks accepted by the human (D15): `KI-066-8`, `KI-066-9`, `KI-066-11` |
| 2 | Git calls of `scripts/submodule_purity.py`: they query `.agents`. The template lists `./.agents` and `./.git/modules/.agents` in `denyWrite`. A write to that git directory in a live session is not measured | 063 `SANDBOX_ENUMERATION.md` section 4 | Done: S-05 `bba61068` (D3), which also corrects `KI-066-2` |
| 3 | `KI-063-3` (`S0`): the secret scan of `hooks/on_commit.py` passes literal secrets in common assignment forms, such as `const apiKey = "..."` and a JSON `"api_key"` key | 063 `SPRINT_LOG.md` KI table; plan D14 | Done: S-08 `8810f991`, S-17 `af55e0cf`. Remaining: in a `.json` file a secret shaped as a phrase passes (`KI-066-14`, `S0`, limit of D16 accepted by the human, no appendix row); `env_shielding_auditor.py` keeps its own patterns (`KI-066-4`, appendix 065 row 15) |
| 4 | `KI-063-4` (`S0`): the forbidden file names of `hooks/on_commit.py` are compared with case, so `server.PEM` passes | 063 `SPRINT_LOG.md` KI table; plan D14 | Done: S-07 `62b90f01`, S-15 `f5cde510` |
| 5 | `KI-063-5` (`S0`): after `git replace --graft`, or with a line in `.git/info/grafts`, the force-push guard of `hooks/on_push.py` passes a push that rewrites `main` | 063 `SPRINT_LOG.md` KI table; plan D14 | Done: S-06 `f3947b76`, S-13 `8227ab06`. Remaining: a loose commit object overwritten under its old name lets a rewrite pass (part 2 of `KI-066-8`, limit of D15 accepted by the human, no appendix row) |
| 6 | `KI-063-6`, `KI-063-7` and `KI-063-8` (`S0`): `scripts/install.py` writes and deletes outside the project through a link. The unit starts from an enumeration of every write, delete and link of `scripts/install.py`, not only the measured ones. Requirements and measurements: [INSTALLER_LINK_WRITES_DRAFT.md](../../../sprints/063-core-pipeline/INSTALLER_LINK_WRITES_DRAFT.md) | 063 `SPRINT_LOG.md` KI table; plan D15 | Done: I-01 `13f12c4f` (enumeration), I-02 `df56eb74`, I-03 `5809c9c5`, I-04 `2c5962fa`, I-05 `d3506279`, QG4-1 `74675a6b`, QG5-1 `b6d0e31a`. Remaining: `write_bridge_locks` follows a link when `.agents` is a link (part of `KI-066-31`, appendix 065 row 25); a FIFO or a directory at a git hook name (`KI-066-22`, appendix 065 row 22); a partial copy after a failed write where links cannot be created (`KI-066-23`, limit of D23 accepted by the human, no appendix row) |
| 7 | `KI-063-9` (`S2`): `test_a_child_process_past_the_time_limit_is_killed` of `tests/test_on_commit.py` fails at times in the whole suite, because the fake `git` has not written `git.pid` when its 0.5 s limit ends | 063 `SPRINT_LOG.md` KI table; plan D14 | Done: S-01 `8fc6fdd2` |
| 8 | `KI-063-10` (`S2`): `bridge_stale` of `scripts/bridge_state.py` raises `PermissionError` when a host `.cursor`, or the folder it links to, has no search permission, so the boot bridge step gives no advisory | 063 `SPRINT_LOG.md` KI table; plan D14 | Done in the boot: B-02 `06ae18c3`. Remaining: `scripts/bridge_state.py` run by itself keeps the traceback, and `hooks/on_init.py` does not catch the same error (`KI-066-24`, appendix 065 row 23) |
| 9 | `KI-063-11` (`S2`): in the nucleus, the boot prints `content fresh` without comparing `.claude/settings.json` with `claude/settings.hooks.json`. Workaround: run `python3 scripts/install.py --target claude` outside the sandbox after each release, then restart Claude Code | 063 `SPRINT_LOG.md` KI table; plan D14 | Done: B-03 `39e2588b` (D11) |
| 10 | `KI-063-12` (`S3`): four scripts of `scripts/` import a host `hooks/safe_write.py` in place of the framework module when the host root is in `PYTHONPATH` and the host `hooks/` holds an `__init__.py` | 063 `SPRINT_LOG.md` KI table; plan D14 | Done: S-12 `66eacc36`, I-07 `2207ab55`, B-01 `2d9952c5`, B-04 `09a1a062`, B-05 `853cb21b` |
| 11 | `KI-063-13` (`S2`): `scripts/check_graph_usage.py --current-sprint` reads the hook registration at audit time, so searches made before the registration stop the close | 063 `SPRINT_LOG.md` KI table; plan D14 | Done (D9): I-06 `1c745793`, B-08 `edb0c233`, QG3-1 `8f7d12e5`, B-21 `9c23b41e` |
| 12 | `KI-063-14` (`S3`): the two findings of `_probe_work_graph` in `scripts/session_probe.py` propose `graphify update .`, which `agents.md` row `graph_sync` prohibits | 063 `SPRINT_LOG.md` KI table; plan D14 | Done: B-06 `d5d8460f`, B-07 `e249b5ff` |
| 13 | `KI-063-15` (`S2`): `scripts/check_remediation_chain.py` exits `2` when a `fix(` commit of the range changes a submodule pin, so Gate 1 of a host judges nothing. It also exits `2` when run from a subdirectory | 063 `SPRINT_LOG.md` KI table (human, 2026-12-27) | Done: S-04 `bb487487` |
| 14 | `KI-063-16` (`S2`): the graph-first hook refuses a tree search of a subagent that already queried the graph, and lets a subagent search that did not query when the main session did. Likely cause: the hook reads the transcript of the main session. The unit first captures the payload of the live hook for a subagent | 063 `SPRINT_LOG.md` KI table (human, 2026-12-27) | Done in code (D10): B-09 `99f0af6e` (payload record), B-11 `adb2d476`. Remaining: the copy of the hook installed in `.claude/` is the old one until human step H3 of the plan, after the deployment |
| 15 | `KI-062-33` and `KI-062-32` (`S2`), with rows 3 and 4, which change the same file: the dependency gate of `hooks/on_commit.py` misses a name with extras, a URL or a marker and a one-line array in `pyproject.toml`, and a bare name or a name with extras in a requirements file. Starting point: `4860e3c9` and `c8e8bfc4` with their tests, reverted by `ba06b7aa` and `e7a5bb17`. Known defect of that code: a table of `pyproject.toml` outside its fixed list passes in silence (Hatch `extra-dependencies`, `tool.rye.dev-dependencies`, `tool.uv.constraint-dependencies`, `tool.flit.metadata.requires`), and the line rule of `v4.45.0` names those. Done: a test per table of that list and per form above names the package, and no table that `v4.45.0` names passes in silence | Appendix 063 rows 7 and 8; QA Gate 1 round 1 of 063 `SPRINT_LOG.md`; human decision 2026-12-27 | Open, moved to appendix 065 rows 12 and 13 (D21). S-09 `23dfa3cd` and S-10 `e0e8be14` were written and then reverted by `8dfe8c44` (S-23) and `630c1610` (S-22), after findings R1-1 and R1-2 of QA Gate 1 round 1 of Sprint 066 |

---

## Appendix — Sprint 064, proposed

The rows of this appendix, and every "appendix 064" reference to them, are now in [Appendix — Sprint 067, proposed](#appendix--sprint-067-proposed) (plan D1 of Sprint 064, 2026-12-30). Sprint 064 corrected host findings in their place: its four waves passed both gates on 2027-01-02, and the State column of appendix 065 rows 6 and 29 to 39 names its units and commits.

---

## Appendix — Sprint 067, proposed

Items routed by D1 and the `## Out of scope` table of `docs/sprints/062-core-pipeline/IMPLEMENTATION_PLAN.md`, by Sprint 063 (plan D1 and D8), and by ADR-0041 and ADR-0042. This sprint runs after Sprint 064 and before Sprint 065 (plan D1 of Sprint 064). Rows 1 to 8 are the units of ADR-0042 section 3.1, in its order. Rows 16 and 17 come from the close of Sprint 064. The order of rows 9 to 17 against rows 1 to 8 is not decided. No unit of Sprint 067 has started: the state of every row is "not started".

| # | Item | Origin | State |
| :--- | :--- | :--- | :--- |
| 1 | Codex measurements N1-N4, N13, N15, N17, N20. After: the Codex install that the human authorizes. Done: a dated record under `docs/audits/` gives one result per id, with the command or observation that produced it | ADR-0042 section 3.1 row 1; N17 and N20 from QA Gate 1 round 1 of 063 | Not started |
| 2 | Cursor measurements N6-N11, N13, N18, N21. After: a Cursor session. Done: a dated record under `docs/audits/` gives one result per id, with the command or observation that produced it | ADR-0042 section 3.1 row 2; N18 and N21 from QA Gate 1 round 1 of 063 | Not started |
| 3 | Codex target of `scripts/install.py`: `.codex/config.toml`, a root `AGENTS.md` route, hooks, and the notice of the trust step. The plan of Sprint 067 states how the on-demand rules and the commands reach Codex, from the result of N17, or records that they do not. After: row 1. Done: a test installs the target in a scratch host and finds the GitHub server in `.codex/config.toml` (the template ships no `graphify` server since `bfda98d6`, plan D5 of Sprint 064), a user key unchanged, the `AGENTS.md` route, the hooks, and a printed notice that the user must trust the project and the hooks | ADR-0042 section 3.1 row 3 | Not started |
| 4 | Cursor MCP merge and GitHub server (`KI-062-22`): `_write_mcp` of `scripts/cursor_adapter.py` overwrites `.cursor/mcp.json`. Done: a test installs over a `.cursor/mcp.json` that holds a user server; that server stays, and the GitHub server is present. Since `bfda98d6` (plan D5 of Sprint 064) the template ships no `graphify` server, so a Cursor host loses it at its next Cursor install, with no notice (`KI-064-3`) | ADR-0042 section 3.1 row 4; 062 Out of scope; 062 `SPRINT_LOG.md` KI table | Not started |
| 5 | Tool name `Shell` in `scripts/graph_first_guard.py` (audit `docs/audits/HARNESS_PORTABILITY_AUDIT.md` section 7, row 1). After: N7. Done: a test gives the guard a recursive search under the shell tool name that N7 records, and it exits `2` | ADR-0042 section 3.1 row 5 | Not started |
| 6 | Constitution text in the Cursor context, not a file mention (audit R7; section 7, row 2). After: row 2. Done: in a Cursor session, a string that only `agents.md` holds is visible without opening the file | ADR-0042 section 3.1 row 6 | Not started |
| 7 | Skill discovery: duplicates in Cursor, and exposure of `skills/graphify` through `.agents/skills` (audit section 7, rows 3-5). After: N4, N10. Done: the skill lists of a Codex session and of a Cursor session in a scratch host show each skill once and do not show `graphify` | ADR-0042 section 3.1 row 7 | Not started |
| 8 | Agent hooks for a host that installs only the Cursor target (ADR-0042 section 1.1), within its decision Q-C. After: N8. Done: a test installs that target in a scratch host and finds either the framework hooks in `.claude/settings.json` or a printed notice that no agent hooks are installed | ADR-0042 section 3.1 row 8 | Not started |
| 9 | `KI-062-20`: after a pin change, the Cursor copies of a host can stay old; detecting and refreshing them needs the host profile | 062 Out of scope; `docs/sprints/062-core-pipeline/SPRINT_LOG.md` KI table | Not started |
| 10 | `KI-062-31`: `commands/start.md` says that the Cursor copy omits `--session-id`, but `_rewrite_command_body` of `scripts/cursor_adapter.py` does not remove the sentence. With the Cursor implementation rows (4, 6 and 8) | Human decision 2026-12-24; `docs/sprints/062-core-pipeline/SPRINT_LOG.md` KI table | Not started |
| 11 | Rotation of the signing key: possible from the version after `v4.45.0`, once hosts run `v4.45.0` | Appendix 063 row 4; 062 Out of scope row "Rotación de la clave de firma"; 063 plan D1 | Not started |
| 12 | ADR-0041 U3: one executable contract per harness, a data file with what the framework needs from it, and one test per contract. Also takes audit items N19 and N22 | ADR-0041 section 2.1; 063 plan D8 | Not started |
| 13 | ADR-0041 U4: `session_start` compares the harness version with the last verified one; on a change it runs the contract tests once and opens one KI per broken contract | ADR-0041 section 2.1; 063 plan D8 | Not started |
| 14 | ADR-0041 U5: a deterministic script reads the changelogs on GitHub (`anthropics/claude-code`, `openai/codex`), filtered by the contract terms; only matches reach an agent. A changelog source for Cursor is not decided | ADR-0041 section 2.1; 063 plan D8 | Not started |
| 15 | ADR-0041 U6: each synchronisation asks whether the harness already does something that the framework reimplements, and removes the framework's copy. Also takes audit item N16 (ADR-0042 section 3.1) | ADR-0041 section 2.1; 063 plan D8 | Not started |
| 16 | T5-1 (`S3`), tests only: the classification test of `tests/test_conftest.py` fails with a git that prints `GIT_INTERNAL_SUPER_PREFIX` in `git rev-parse --local-env-vars`, which git before 2.40 may do (not confirmed). Done: the name is in `KEPT` and the test passes with a git that prints it | 064 `SPRINT_LOG.md` gate findings (human decision 2027-01-02) | Not started |
| 17 | Amending ADR for ADR-0042: its section 3.1 rows 3 and 4, and its decision Q-E, require the `graphify` MCP server that Sprint 064 removed from the template (`bfda98d6`). Before rows 3 and 4. Done: the new ADR says which servers the Codex and Cursor targets register | 064 `SPRINT_LOG.md`, Phase 8 (human decision 2027-01-02) | Not started |

---

## Appendix — Sprint 065, proposed

Items routed by D1 and the `## Out of scope` table of `docs/sprints/062-core-pipeline/IMPLEMENTATION_PLAN.md`: rows 3 to 5 of appendix 062, rows 2 to 6 of appendix 063 as proposed at the close of Sprint 061, and three known issues of Sprint 062 (rows 1 to 11). Rows 12 to 28 are known issues that Sprint 066 routed here (the `## Out of scope` table of `docs/sprints/066-core-pipeline/IMPLEMENTATION_PLAN.md`, its decision D21 and the KI table of its `SPRINT_LOG.md`). Rows 29 to 39 are host findings of the section `Reported by a host — Sprint 066 intake` of [UPSTREAM_FINDINGS_FROM_HOSTS.md](../../../audits/UPSTREAM_FINDINGS_FROM_HOSTS.md). Rows 40 to 44 come from the close of Sprint 066 (human decision 2026-12-30), and rows 45 to 49 from the close of Sprint 064 (human decision 2027-01-02). Rows 1 to 11 are in their order of work; the order of rows 12 to 49, among themselves and against rows 1 to 11, is not decided. No unit of Sprint 065 has started: the state of every row is "not started", except row 27, resolved on branch `ai-sprint/066` before this sprint, and rows 6 and 29 to 39, whose state was written on 2027-01-01 on branch `ai-sprint/064` (not deployed).

| # | Item | Origin | State |
| :--- | :--- | :--- | :--- |
| 1 | Artifact format analysis: which format is right for each artifact type (Markdown, JSON, HTML or other), measured and decided | Appendix 062 row 3; Appendix 061 row 1 (human decision 2026-11-21) | Not started |
| 2 | `KI-060-14`: cost of the rule audit loop and size of `task_scope.md` | Appendix 062 row 4; Appendix 061 row 2 | Not started; with row 1 |
| 3 | `KI-060-23`: trusted installer for `venv_skillopt`, which is in the sandbox `denyWrite` under `RA-19` (3) | Appendix 062 row 5; Appendix 061 row 3 | Not started; after the update policy (Sprint 063 row 1) |
| 4 | Measurement of the 57 rows of the queue, the state mechanism, `KI-060-41` and the status of the whole queue (H1, H5, H6) | 061 Out of scope row 5 | Not started |
| 5 | `KI-060-30`: user-scope registration of the `agents-graph` MCP server and the graph A/B (`GRAPH_AB_MEASUREMENT.md`, D14 criterion at least 30 % fewer `fresh` tokens) | Appendix 061 row 4; 061 Out of scope row "Filas 4-6" | Not started |
| 6 | `KI-060-33`: remove the project-scope `graphify` entry from `claude/mcp.json` after `claude mcp list` shows `agents-graph` | Appendix 061 row 5 | Done on the branch of Sprint 064 without waiting for row 5 (plan D5 replaces that condition): C-02 `bfda98d6` empties the template; C-01 `466053fe` retires from hosts the three entries that the framework made |
| 7 | `KI-060-44`: three measurements of `graph_first_guard.py` (registration line of `check_graph_usage.py`, subagent transcript, write protection of the installed copy) | Appendix 061 row 6 | Not started |
| 8 | `hooks/on_commit_msg.py` logs the failing audit code with each entry, and `skills/compliance-checker/scripts/distill.py` counts by code, with a test that two failures of different audits produce two rows | Appendix 061 row 8; 061 Out of scope row "Fila 8" | Not started; with the KI mechanism of row 4 |
| 9 | `KI-062-21`: in a host, `scripts/graph_mcp.py` (registered by `scripts/install_broker.py`) and `scripts/graph_battery.py` read the graph of `.agents`, while `scripts/graph_query.py` reads the graph of the project; `scripts/graph_first_guard.py` accepts either as the graph query, and Gate 1 certifies one graph and queries the other | 062 Out of scope; `SPRINT_LOG.md` KI table | Not started |
| 10 | `KI-062-23`: `log_error` of `hooks/telemetry.py` opens the log for writing before `json.dump` ends, so a failure part-way leaves the file truncated and each later entry is lost with a printed warning | 062 Out of scope (human decision 2026-12-23); `SPRINT_LOG.md` KI table | Not started |
| 11 | `KI-062-24`: the `path` and `explain` subcommands of `skills/graphify/SKILL.md` query by concept name, while `rules/graphify.md` asks for symbol or file through `scripts/graph_query.py`; the `Questions` section of `commands/graphify.md` does not decide them | 062 Out of scope (human decision 2026-12-23); `SPRINT_LOG.md` KI table | Not started |
| 12 | `KI-062-32` (`S2`): the dependency gate of `hooks/on_commit.py` does not see a name alone or a name with extras in a requirements file. S-10 `e0e8be14` corrected it and was reverted by `630c1610` (S-22) after QA Gate 1 round 1 of Sprint 066: R1-2 (`S1`, on S-09) and abort criterion 3, which names S-10. R1-1 (`S1`) is on S-18 `6ea50607`, written on the functions of S-10 and reverted by `fcfe937a` | 066 plan D21 and `## Out of scope`; 066 `SPRINT_LOG.md` gate tables; appendix 066 row 15 | Not started |
| 13 | `KI-062-33` (`S2`): the dependency gate of `hooks/on_commit.py` does not see a name with extras, a URL or a marker, or a one-line array, in `pyproject.toml`. S-09 `23dfa3cd` corrected it and was reverted by `8dfe8c44` (S-23) after finding R1-2 (`S1`) of QA Gate 1 round 1 of Sprint 066: a name in `[tool.uv] constraint-dependencies` of the base excuses the same name added to `[project] dependencies`. R1-1 (`S1`, S-18) is described in row 19 | 066 plan D21 and `## Out of scope`; 066 `SPRINT_LOG.md` gate tables; appendix 066 row 15 | Not started |
| 14 | `KI-066-3` (`S3`): the `Procedures` section of the `SKILL.md` of `python-quality-auditor`, `env-shielding-auditor` and `topology-monitor` holds only the two template items | 066 `SPRINT_LOG.md` KI table; 066 plan `## Out of scope` | Not started |
| 15 | `KI-066-4` (`S2`): `skills/env-shielding-auditor/scripts/env_shielding_auditor.py` scans with its own `SECRET_PATTERNS`, so the forms that S-08 `8810f991` adds to `hooks/on_commit.py` do not reach it | 066 `SPRINT_LOG.md` KI table; 066 plan `## Out of scope` | Not started |
| 16 | `KI-066-5` (`S2`): `git log` and `git show -s` run the `gpg.program` of the repository configuration when it sets `log.showSignature` and the commit is signed. The calls that no hook runs are listed in the KI table, with the other calls that B-12 `1e77de59` added | 066 `SPRINT_LOG.md` KI table; 066 plan D13 and `## Out of scope` | Not started |
| 17 | `KI-066-6` (`S2`): in a host, `scripts/sync_agents_pin.py` cannot check from the sandbox whether a newer version exists, and its message names neither the version nor the command. A fix keeps the signature check and the report of moved tags | 066 `SPRINT_LOG.md` KI table (human decision 2026-12-27); 066 plan `## Out of scope` | Not started |
| 18 | `KI-066-13` (`S3`): the patterns `SECRET_ASSIGNMENT` and `UNQUOTED_ASSIGNMENT` of `hooks/on_commit.py` take quadratic time in the length of a line. Where `SIGALRM` does not exist, the hook has no time limit | 066 `SPRINT_LOG.md` KI table; 066 plan `## Out of scope` | Not started |
| 19 | `KI-066-15` (`S1`): the dependency gate of `hooks/on_commit.py` does not read `constraints.txt`, `base.in`, `reqs/dev.txt` or `Requirements.txt`, and says nothing. S-18 `6ea50607` corrected it and was reverted by `fcfe937a` (S-21) after finding R1-1 (`S1`) of QA Gate 1 round 1 of Sprint 066: a line removed or changed in a newly read file excuses `leftpad>=1` added to `requirements.txt`. R1-2 (`S1`, S-09) is described in row 13 | 066 plan D21 (limit accepted by the human on 2026-12-28); 066 `SPRINT_LOG.md` gate tables | Not started |
| 20 | `KI-066-20` (`S1`): the dependency gate of `hooks/on_commit.py` accepts a `Dependency:` line with any name, so one line about another package lets every new package of the commit pass | 066 `SPRINT_LOG.md` KI table; 066 plan `## Out of scope` (human decision 2026-12-28) | Not started |
| 21 | `KI-066-21` (`S2`): in a linked worktree of the nucleus, `main()` of `scripts/install.py` installs as in a host and writes into the parent directory of the worktree | 066 `SPRINT_LOG.md` KI table; 066 plan `## Out of scope` (human decision 2026-12-28) | Not started |
| 22 | `KI-066-22` (`S3`): with a FIFO at the name of a git hook, `_install_git_hook` of `scripts/install.py` blocks; with a directory there it raises `IsADirectoryError` and the install ends before settings and agents are installed | 066 `SPRINT_LOG.md` KI table; 066 plan `## Out of scope` (human decision 2026-12-28) | Not started |
| 23 | `KI-066-24` (`S3`): `python3 scripts/bridge_state.py` ends in a `PermissionError` traceback when `.cursor` has no search permission, and `hooks/on_init.py` calls `mirror_missing` without a catch for that error (read in the code, not run) | 066 `SPRINT_LOG.md` KI table; 066 plan `## Out of scope` (human decision 2026-12-29) | Not started |
| 24 | `KI-066-29` (`S3`): the boot messages of `scripts/session_start.py` that propose an install command do not name the profile of the host (read in the code, not run) | 066 `SPRINT_LOG.md` KI table; 066 plan `## Out of scope` (human decision 2026-12-29) | Not started |
| 25 | `KI-066-31` (`S2`): writes follow a link out of the project in `main` of `scripts/merge_json.py`, `run_write` of `scripts/install_lock.py`, `cmd_export` of `scripts/upstream_outbox.py`, `write_record` of `scripts/verify_sandbox_cli.py`, `write_atomic` of `scripts/install_broker.py` (linked parent) and `write_bridge_locks` of `scripts/install.py` (only when `.agents` is a link) | 066 `SPRINT_LOG.md` KI table; 066 plan `## Out of scope` (human decision 2026-12-29) | Not started |
| 26 | `KI-066-32` (`S2`): `reached_modules()` of `tests/test_hook_writes.py` omits `scripts/session_probe.py` and counts `scripts/session_start.py`, which no hook starts; the census test passes all the same | 066 `SPRINT_LOG.md` KI table; 066 plan `## Out of scope` (human decision 2026-12-29) | Not started |
| 27 | `KI-066-34` (`S2`): a pin bump exits `0` while `.agents` differs from the signed commit: `core.sparseCheckout` leaves a file out, or `assume-unchanged` hides an edited file that the release does not change | 066 `SPRINT_LOG.md` KI table; 066 plan `## Out of scope` (human decision 2026-12-29) | Done on the branch of Sprint 066 (D26), not deployed: B-26 `934193b2` refuses `core.sparseCheckout`; B-30 `4c43b767` compares the installed files with the signed commit, so a file that differs exits `2`. Limits: the module docstring of `scripts/sync_agents_pin.py` |
| 28 | `KI-066-36` (`S3`): `docs/guides/GITHUB_BROKER_SETUP_GUIDE.md` says that the installer reads the files with `git show <tag>:`; since B-24 `c7847967` it reads them from the verified commit with `git cat-file blob` | 066 `SPRINT_LOG.md` KI table; 066 plan `## Out of scope` | Not started |
| 29 | `S117-gate-findings-id-tail-and-threshold`, part 2: `NOTES_FROM`, `FINDINGS_FROM` and `ROUNDS_FROM` of `scripts/check_gate_log.py` start their rules at a nucleus sprint number compared with the sprint id of the host | 066 host intake; part 1 is Sprint 066 unit B-14 `1f4e0ad9` | Part 2 done on the branch of Sprint 064: G-06 `360a0ebc`, G-11 `962a6842`. A host sets its start sprints in `.agents-gate-log.json`; without the file the nucleus numbers still apply, and a value below 31 acts as 31 |
| 30 | `S116-N2-R` and `S117-fails-at-commit-unrepairable`: in `scripts/check_fix_reproduces.py`, a `fix(` commit whose test a later commit repaired stays a violation, also when the commit is already pushed | 066 host intake (`merge-into:S116-N2-R`) | Open. Sprint 064 G-04 `1c96c796` was reverted by `b07215e9` (abort criterion 1, human decision 2026-12-30) |
| 31 | `S116-R6-vitest-root` and `S117-vitest-replay-subdir-package`: the vitest replay of `scripts/check_fix_reproduces.py` needs `node_modules` at the repository root, so a package in a subdirectory is not replayed with its own working directory | 066 host intake (`merge-into:S116-R6-vitest-root`) | Done on the branch of Sprint 064: G-03 `ca16cc20`, last changed by `e6155990` and `eebda901`. Limit: a JS/TS id with no `pnpm-lock.yaml` is `UNREPLAYED` (`rules/code_craft.md` section 6) |
| 32 | `S116-QA-T1b-R3-1`: `scripts/check_gate_log.py` does not check that the notes hold every command of the gate | 066 host intake | Done on the branch of Sprint 064: G-05 `7a2e98a0`. It requires the script names of `config/gate_commands.json` in the Remediation notes of a round; in a host, only when `.agents-gate-log.json` sets the `scripts` key |
| 33 | `S116-R7-scope`: the stop rule of `rules/qa_and_testing.md` counts labels per sprint and stops one block | 066 host intake | Done on the branch of Sprint 064: G-08 `bb271ecf`. Labels count per unit when the log uses the `Unit` column, per sprint when it does not |
| 34 | `S116-P5`: Phase 5 of `workflows/pipeline_workflow.md` does not say that an IDE completion or a generic continue phrase is not the approval | 066 host intake | Done on the branch of Sprint 064: W-01 `57089b03` |
| 35 | `S116-reconcile-ledger-only`: `workflows/reconciliation_workflow.md` does not say that the ledger commit may touch only the exempt files | 066 host intake | Done on the branch of Sprint 064: W-02 `a0912452` |
| 36 | `S117-merge-keeps-retired-key`: `scripts/merge_json.py` keeps in the host settings retired scalar keys that the template no longer ships | 066 host intake | Done on the branch of Sprint 064: C-03 `a59b44b3`, in `scripts/install.py`. Limit (plan D6): a host that already passed `v4.43.0` keeps `defaultMode: "auto"`; delete it by hand if the human did not choose it |
| 37 | `S117-mcp-create-pr-interactive-form` (`docs/guides/GITHUB_ACCESS_GUIDE.md`): the GitHub MCP tool shows a form in place of opening the pull request. Not measured: the nucleus uses the broker, not that server | 066 host intake (deferred by the human) | Open, not fixed. W-03 `90ceb9be` describes the form in section 6 of the guide, from the record of 2027-01-01 of the human. Not measured: the cause, the parameters of the call and the server version |
| 38 | `S117-quality-audit-tree-sitter-segfault`: `scripts/quality_audit.py` ends with `SIGSEGV` on JS/TS files. Not measured; the host did not reproduce it either | 066 host intake (deferred by the human) | Rejected by the Sprint 064 intake (`ea60c2bd`): no signal in 116 runs with the pinned `tree-sitter` 0.25.2. The host had 0.26.0, not pinned by the framework |
| 39 | `S118-readme-counts-pycache-skill-dirs`: `scripts/check_readme_counts.py` counts a directory of `skills/` that holds only ignored bytecode as a skill, so it exits `2` while `git status` shows nothing | 066 host intake | Done on the branch of Sprint 064: G-07 `eb0dcbab` |
| 40 | `KI-066-40` (`S3`): `docs/guides/RULE_PRECEDENTS_GUIDE.md:61` mandates `venv_skillopt/bin/python -m graphify update .` in place of `scripts/graph_update.py`, and `skills/graphify/SKILL.md:88`, `:665` and `:1060` give direct `graphify` commands | 066 `SPRINT_LOG.md` KI table (human decision 2026-12-30) | Not started |
| 41 | `KI-066-43` (`S3`): in `scripts/check_gate_log.py:103`, notes that cite `R1-1-2` are satisfied by a row `R1-1`. No log uses that form of id | 066 `SPRINT_LOG.md` KI table (human decision 2026-12-30) | Not started |
| 42 | R12-1, R12-2 and T5-1 (`S3`), tests only. `tests/test_check_gate_log.py` and `tests/test_sync_agents_pin.py` try two "any" conditions in one order; no test fails without `user.signingkey` in the allow list of the pin script; the fixture `real_mod` lets `GIT_CONFIG_COUNT` entries reach git | 066 `SPRINT_LOG.md` gate findings (human decision 2026-12-30) | Not started |
| 43 | T4-2 (`S3`): the allow list of `scripts/sync_agents_pin.py` does not hold `branch.<name>.rebase`, which git writes when the user sets `branch.autoSetupRebase=always`, so the version of `.agents` does not move, exit `0`; the script prints the setting and its removal | 066 `SPRINT_LOG.md` gate findings (human decision 2026-12-30) | Not started |
| 44 | `KI-066-47` (`S3`): the command of `bridge_lock_refresh` in `workflows/deployment_workflow.md` passes `Path('.')` to `bridge_stale`, which needs an absolute root, so in the nucleus it reports the `claude` bridge as stale when it is up to date. `python3 scripts/bridge_state.py` answers correctly | 066 `SPRINT_LOG.md` KI table (human decision 2026-12-30) | Not started |
| 45 | `KI-064-15` (`S3`): `scripts/check_task_scope.py` accepts a done unit whose SHA has no backticks; `scripts/check_sprint_refs.py` then asks no KI row for that SHA and `scripts/unit_cost.py` exits `2`. Done: a test gives it such a row and it exits `2` | 064 `SPRINT_LOG.md` KI table (human decision 2027-01-02) | Not started |
| 46 | A64-1, A64-3, A64-4 and A64-6 (`S2`), and A4 of the 059 report (`S3`): outdated or contradictory text in `agents.md`, `rules/project_topology.md`, `rules/code_craft.md`, `rules/qa_and_testing.md`, `agents/topology_mapper.md`, `skills/sprint-architect/SKILL.md` and `config/invocation_exceptions.json` | [PIPELINE_AUDIT_REPORT-064.md](../../../audits/PIPELINE_AUDIT_REPORT-064.md) (human decision 2027-01-02) | Not started |
| 47 | A64-2 (`S2`): `agents/devops_agent.md` gives the role GitHub operations through MCP tools, and its `tools:` line lists none. Read, not reproduced with a dispatch: the unit starts with that measurement | [PIPELINE_AUDIT_REPORT-064.md](../../../audits/PIPELINE_AUDIT_REPORT-064.md) (human decision 2027-01-02) | Not started |
| 48 | A64-5 (`S2`): 39 of 41 commit SHAs cited in the rules, workflows and profiles name no object of this repository. The history rewrite of Sprint 060 is a possible cause, not confirmed | [PIPELINE_AUDIT_REPORT-064.md](../../../audits/PIPELINE_AUDIT_REPORT-064.md) (human decision 2027-01-02) | Not started |
| 49 | A64-7, A64-8 and A64-9 (`S3`): name and language of `docs/plans/061_PHASE1_DEBATE.md`; the structural gate of `scripts/docs_freshness_check.py` compares absolute counts, so a graph that shrinks offsets later growth | [PIPELINE_AUDIT_REPORT-064.md](../../../audits/PIPELINE_AUDIT_REPORT-064.md) (human decision 2027-01-02) | Not started |

---

## Program risks

Six holes no individual sprint owned. Not defects of a sprint: properties of the whole queue.

| # | Risk | Posture |
| :--- | :--- | :--- |
| **J1** | **The plan grows `agents.md` without budgeting it.** Several sprints edit it (`C0`, `C6`, `P1`, `P5`, `P7`, `U3`) and it is the only file loaded in **every session of every subagent**. A program whose thesis is token economy adds lines to the always-loaded file without counting the cost | **Declared ceiling:** `agents.md` does not exceed **200 lines** at the close of 029. Whatever does not fit moves to a lazy `rules/*.md`. `session_cost.py` can measure the effect: it is fixed cost × every subagent × every session |
| **J2** | **No sprint declares an abort criterion.** If `C3`'s regex produces false positives in production, nothing says what reverts it | Every sprint with code names its `workflows/remediation_workflow.md` trigger. For `C3` it is concrete: **a false positive blocking a host reverts the commit**, it is not hot-patched — the hook already blocked a host once for this |
| **J3** | **Sprint 023 has thirteen units and 021 imposes a session bound.** The first drafting of this risk claimed the anchor was already the continuity mechanism — **false, and verified**: `session_state.py` has two states and neither means "session closed, sprint open" | **Resolved in `M6` of 021**, not declared. Without it, `release()` mid-sprint sets a false baseline for `detect_drift`, and the next session must declare itself crash recovery |
| **J4** | **`T5` requires declaring documentary impact per sprint, and the ones already written lack it** | The obligation applies from 029 onward. Retro-applying it is rewriting without signal; each adds it when extracting its Implementation Plan at Phase 1 |
| **J5** | **Counting `scripts/` generates churn.** That directory grows almost every sprint, so the README would need editing each time — the very drift-generating pattern this program fights | The row is added **generated**, not hand-written: same pattern as `manifest_skills.json`, which `generate_manifest.py` produces and `check_manifest_parity.py` verifies. A figure a script writes cannot drift |
| **J6** | **A figure produced by a transformation, cited as if it came from the source.** Four instances in the session that drafted this: (a) *"6 commits outside `main` = squash-merge remnants"* — they were remote branches; (b) *"`task_scope.md` is not in `.gitignore`"* — it was, line 38; (c) *"`#37` at `CHANGELOG.md:44`"* — the 44 was the line number **within the filtered section**, the real one is 51; (d) the first drafting of this very row claimed a line-range gate *"would have caught all three"* — **it would have caught none**, verified | **The mitigation is not a range gate.** That check (resolving `file:line` under `docs/`) is cheap and enters **029** inside `verify_references.py`, but it only catches citations **out of range** — none of the four were. What works, and worked twice in this document, is **every measured claim carrying the command that reproduces it**: that is how `14 → 18` was corrected in `C0.2` and how `44 → 51` was found. Adopted as a drafting requirement in `T5`: *a figure without its command is not evidence, it is memory* |
