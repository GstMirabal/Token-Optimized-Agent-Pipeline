# 📜 ADR-0028: Forge trigger (candidate criterion, forge or reuse decision, A/B threshold, `skills.sh` egress)
**Status**: `Accepted`
**Date**: 2026-11-29
**Sprint**: 060
**Owner**: `principal_agent`
**Writer**: `doc_orchestrator`
**Amends**: `ADR-0024` (`docs/decisions/ADR-0024-sandbox-egress-amendment.md`) on one item only: the row "3. D8" of its section 2.2, by adding the host `skills.sh` to `sandbox.network.allowedDomains` of `claude/settings.hooks.json`. ADR-0024 stays `Accepted` and is not edited beyond the line `Amended by ADR-0028` in that row; every part of it not named here is unchanged.
**Triggers**: 2, 3 (`rules/documentation_standard.md §3.1`): the agent and skill assignment templates, the exit codes of `scripts/check_forge_ladder.py` and the `allowedDomains` list in `claude/settings.hooks.json` are part of the contract that hosts install from the nucleus (trigger 2), and the egress list is a network security boundary (trigger 3). Trigger 3 alone requires the full MADR format of sections 4 and 5.

---

## 1. Context

Abbreviations: plan = `docs/sprints/060-core-pipeline/IMPLEMENTATION_PLAN.md`; D17 and D14 = the decision rows of that plan with those ids (D17 is on line 73 of the plan).

### 1.1 Measured state before this decision

| Fact | Value | Source |
| :--- | :--- | :--- |
| Agent profiles | 14; the last was created on 2026-08-25 (sprint 033), born from finding F-021-A2 and not from Phase 4.1 | Count: `git ls-files agents` lists 14 files (re-measured for this ADR). Date and origin: plan D17 |
| Skills | 34; none created since 2026-07 | Count: `git ls-files skills/*/SKILL.md` lists 34 files (re-measured for this ADR). Date: plan D17 |
| `skill_assignment.md` reaching ladder step P4 | 0 of 39 | File count: `git ls-files docs/sprints/*/skill_assignment.md` lists 39 files (re-measured for this ADR). The P4 count: plan D17, not re-measured for this ADR |
| Opening of the ladder | `rules/skills_and_integrations.md` line 6 opens the ladder only for "functions not natively available in standard language libraries", so step P1 (manifest check) always hits | Line number re-read for this ADR; consequence stated by plan D17 |
| Meaning of "suitable profile" | `agents/agent_orchestrator.md` line 24 (`agent_creation`) says "If a step lacks a suitable profile" and no document defines "suitable" | Line number re-read for this ADR |
| What `scripts/check_forge_ladder.py` checks | The shape of the ladder record, never whether something should have been forged. Sprint 059 passes with exit `0` and no candidates | Plan D17 |
| Usage telemetry | No usage telemetry and no evaluation of existing profiles and skills exists | Plan D17 |

### 1.2 Ladder step P3 under the sandbox

| Item | Fact | Source |
| :--- | :--- | :--- |
| Measurement | Phase 4.2 of Sprint 060 measured ladder step P3 (external discovery at `skills.sh`) as unreachable under the sandbox: `deny network-outbound skills.sh:443`, HTTP `403` | Plan D17 |
| Change | `skills.sh` was added to `sandbox.network.allowedDomains` in `claude/settings.hooks.json` by unit O-11 (commit `1a1970c`), on the human decision of 2026-11-22 | Plan D17; the entry is present at line 92 of `claude/settings.hooks.json` (re-read for this ADR) |
| Governing ADR | `ADR-0024` governs the sandbox egress lists. Its row "3. D8" states that `allowedDomains` in the project file is not the egress control, that the user-scope list is, and that "any other domain only after it is measured" stands | `docs/decisions/ADR-0024-sandbox-egress-amendment.md` section 2.2 |

## 2. Decision

Human decision of 2026-11-22 (plan D17). Forging agents and skills becomes a decision with a criterion, evidence and an evaluation.

### 2.1 Candidate criterion

A candidate is mandatory when either condition holds:

| Condition | Text |
| :--- | :--- |
| (a) Repetition | The same operation on the same class of subject appears in 3 or more plan units, or in 2 or more of the previous 5 sprints |
| (b) Uncited rule | The unit's subject is governed by a `rules/` file that the assigned profile does not cite |

### 2.2 Decision per candidate

| Rule | Text |
| :--- | :--- |
| Verdict | Each candidate is decided `forge` or `reuse`, with evidence |
| No packaging skill | A decision for which no skill packages the operation is written `none`. It is never written as `reuse` of the closest skill |
| A/B threshold | A candidate is forged only if its A/B measures 30 % or more fewer `fresh` tokens over its units. The threshold is the one of plan D14 |

### 2.3 Where the criterion applies

| Phase | Application |
| :--- | :--- |
| Phases 4.1 and 4.2 of Sprint 060 | Apply the criterion from the text of the plan |
| `scripts/check_forge_ladder.py` | Unit O-07 turns the criterion into a control (section 3) |

### 2.4 `skills.sh` egress

Amended by ADR-0039, which withdraws the entry and the external rung it served.

`skills.sh` is on `sandbox.network.allowedDomains` of `claude/settings.hooks.json` (unit O-11, commit `1a1970c`, human decision of 2026-11-22). The entry changes the egress list governed by `ADR-0024`; this is why `ADR-0024` carries the line `Amended by ADR-0028`.

Limits: this ADR does not record a measurement of `skills.sh` reachability after the entry. Under `ADR-0024` section 2.2 row "1. Egress row", the project list is an allowlist that skips the approval prompt, and it is not honored where `strictAllowlist: true` is set at user scope; the user-scope list of each host is set by its human.

## 3. Consequences

Each row names a unit of the plan. This ADR states no unit as done; the verification command of a unit passes only after that unit lands.

| Consequence | Unit | Done-criterion |
| :--- | :--- | :--- |
| `rules/skills_and_integrations.md` section 1 carries the criterion of section 2 | O-02 | Text of the unit, per the plan |
| `agents/agent_orchestrator.md` carries the criterion for agent profiles | O-03 | Text of the unit, per the plan |
| `agents/skill_architect.md` reaches ladder step P3 through `curl` under `Bash` | O-04 | Text of the unit, per the plan |
| The assignment templates gain a `Candidates` table | O-05, O-06 | Template text of the units, per the plan |
| `scripts/check_forge_ladder.py` exits `2` for a sprint numbered 60 or higher whose assignment has no `Candidates` table | O-07 | `venv_skillopt/bin/python -m pytest tests/test_check_forge_ladder.py::test_missing_candidates_table_fails; echo $?` prints `0` after O-07 |
| `scripts/capability_usage.py` produces usage evidence for profiles and skills | O-08 | Output of the script, per the plan |
| `docs/audits/CAPABILITY_EVALUATION_REPORT-060.md` decides each candidate with the command that measures it | O-09 | Report text, per the plan |
| `workflows/pipeline_workflow.md` Phases 4.1 and 4.2 state the criterion in their done-criterion | O-10 | Workflow text, per the plan |
| `skills.sh` is on the egress list of `claude/settings.hooks.json` | O-11 | Entry present at line 92 of the file |

Negative consequences:

| Consequence | Source |
| :--- | :--- |
| A plan with a candidate that has no skill packaging it records `none`, and a sprint 60 or later plan with no `Candidates` table fails `scripts/check_forge_ladder.py` | Sections 2.2 and 3, unit O-07 |
| A forge needs an A/B over its units before it lands; a candidate whose A/B is below 30 % fewer `fresh` tokens is not forged | Section 2.2 |
| The egress list of the nucleus template gains one host; a host whose user-scope list is the effective one needs its human to add the entry | Section 2.4 |

## 4. Deciders

| Role | Who | Part |
| :--- | :--- | :--- |
| Human | The repository owner | The forge-trigger decision of plan D17 (2026-11-22); the `skills.sh` entry of unit O-11 (2026-11-22) |
| `principal_agent` | Owner | Plan D17 |
| `doc_orchestrator` | Writer | This document |

## 5. Considered Options

| Option | Pros | Cons |
| :--- | :--- | :--- |
| **Criterion, per-candidate `forge`/`reuse` decision, A/B threshold of 30 % `fresh` tokens, enforced by `scripts/check_forge_ladder.py` (chosen)** | A forge or a reuse is justified by evidence; the control can tell "not needed" from "not asked" | Adds a `Candidates` table to each assignment and an A/B measurement per forged candidate |
| Keep the current ladder | No new work | 39 sprints with nothing created show the control cannot tell "not needed" from "not asked" (plan D17) |
| Forge by judgment, without A/B | No measurement cost | Adds framework cost with no measured benefit (plan D17) |

---
*Immutable once Accepted — a changed decision gets a new ADR that supersedes this one, never an in-place edit (`rules/documentation_standard.md §3`). File lives at `docs/decisions/ADR-0028-forge-trigger.md`.*
