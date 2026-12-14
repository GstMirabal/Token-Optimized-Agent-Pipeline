# Phase Register: Sprint 060

| Field | Value |
| :--- | :--- |
| **Sprint** | 060 |
| **Slug** | `github-broker-and-059-residue` |
| **Layer / App** | core / pipeline |
| **Branch** | `ai-sprint/060` |
| **Base** | `main` at `a6bddaa` (`v4.42.0`), plus `fb64486` and `0e08ee1` from `deploy-notes/059` |
| **Source record** | `docs/sprints/060-core-pipeline/SPRINT_LOG.md` |

## Phases

| Phase | Artifact(s) | Evidence |
| :--- | :--- | :--- |
| 1 Planning | `IMPLEMENTATION_PLAN.md` | Filed at `4cb4570`; Design rows D1-D11 at the filing and D1-D34 at close (re-plans added D12-D34); intake triage: channel A has no `.upstream_hosts.json` registered, channel B empty; Dependabot alert #28 (`graphifyy`, D12) accepted. |
| 2 Environment Readiness | none recorded | `SPRINT_LOG.md` Sprint Progression has no Phase 2 entry; no SHA to cite. |
| 3 Roadmap Drafting / Sprint Opening | `docs/active_state.json` `current_sprint`; `SPRINT_LOG.md` | Branch `ai-sprint/060` from `main` at `a6bddaa`; plan and log filed at `4cb4570`; `docs/active_state.json` is git-ignored, so no SHA for the anchor. |
| 4 Assignment and Scope (4.1-4.3) | `agent_assignment.md`, `skill_assignment.md`, `task_scope.md` | 4.1: agent assignment `024598e`. 4.2: skill assignment `466044e`; rung P3 unreachable (KI-060-01). 4.3: `rule_validator` rule audit in 108 round headings (105 distinct round numbers, highest 107), with 51 `**Human decision**:` lines at the start of a line; `task_scope.md` states 241 `## Work` rows and Design D1-D34. |
| 5 Approval Gate | Human OK on the plan | Plan `Status` is `APPROVED` (Phase 5, 2026-11-22); no commit SHA recorded for the approval. Later re-plans carry their own human decisions in `task_scope.md` (last: `**Human decision**: 2026-12-12; approval`, KI-060-48, `728ac3c`). |
| 6 Execution | Source and doc commits on `ai-sprint/060`; unit status in `task_scope.md` | Objectives 1-4 ticked: Wave A (broker), Wave B (model detector), Waves C-J (059 residue), Wave Z (closeout artifacts). Re-plan waves after gate rejections: Q-34 `f8c5fe3`, Q-35 `d163fd7`, Q-31 `e8642c5`, Q-52 `2d5d7a2`, Q-53 `e85f23d`; Z-06 `3bd345a`; Z-08 `843a4e5`. Status per unit in `task_scope.md`. |
| 7 Quality Gate | `SPRINT_LOG.md` `## 🚦 Quality Gate` table | QA Gate 1, rounds 1-5 (5 rows counted): 2 `REJECTED` (rounds 1, 3), 0 `RECORD`, 3 `APPROVED` (rounds 2, 4, 5); closing round 5 `APPROVED`, no class, `none`. Tester Gate 2, rounds 1-4 (4 rows counted): 1 `REJECTED` (round 1), 2 `RECORD` (rounds 2, 3, testifying, S3), 1 `APPROVED` (round 4); closing round 4 `APPROVED`, no class, `none`. Final `make verify` exit 0, 2387 passed (QA round 5). |
| 8 Sprint Closeout | See list below | Abort Criteria rows `25ff675`, `934e756`; `graph_stats.json` and MODEL_LEDGER `9b07eb5`; Plan Results `c5f499b`; program queue `13fe90b`, Z-08 `843a4e5`; extraction `a63c727` (`memory_index.json` S601, S602; one nucleus-class finding routed to Sprint 061 appendix row 8); progression item `dd4d709`; this file. |

## Surfaced to the human

| Item | Finding | Disposition |
| :--- | :--- | :--- |
| T3-01 (KI-060-47) | Tester Gate 2 round 3 `RECORD`, S3: `QUERY_FORM` in `scripts/graph_first_guard.py:60` ends in `(?:\x00\|$)`, which also matches before a trailing newline, so `graph_query.py "impact\n"` classifies as `query` while `graph_query.py` rejects it with exit 2. | Fixed by code at the human's decision of 2026-12-12: Q-52 `2d5d7a2` (end anchor `\Z`), Q-53 `e85f23d`; QA Gate 1 round 5 and Tester Gate 2 round 4 `APPROVED`. |
| `orjson` advisories | `orjson` <= 3.13.0 in `requirements-skillopt.txt` (PYSEC-2026-4403..4406); no fixed version on 2026-12-12; `check_dependency_advisories.py` exits 2 on it. | Routed to Sprint 061 appendix row 7 of `docs/roadmaps/core/pipeline/021-030-program-queue.md` (`13fe90b`). |
| KI-060-48 and Z-08 | 16 rows of the program queue routed to Sprint 060 had no unit updating them. | Re-plan D34 with Z-08 `843a4e5`: 8 rows Closed, 7 Routed to a later core-pipeline sprint, the broker row Closed for M1-M4 only; three-state greps print 12 and 4; 42 SHAs resolve (`42f208b`). |
| `rules_optimization` | Skipped: skillopt stack absent. | Recorded in the Phase 8 progression item (`dd4d709`); no unit routes it. |
| KI-060-49 | `push_branch` of `ai-sprint/060` refused at `72fcf3e`: the broker GitHub App had no `Workflows` permission and the branch changes `.github/workflows/ci.yml` (`f2f3cc8`, `466b55a`). | Re-plan D35, rounds 108 and 109, human approval 2026-12-13: ADR-0035 Z-09 `1decf06`, guide Z-10 `09a7127`, Blueprint Z-11 `1776c95`, CHANGELOG Z-12 `a9674a4`; the human granted the permission; `push_branch` succeeded at `08b0185` on the fourth call (the cause of the two refusals after the grant is not measured). |
| KI-060-50, KI-060-51, KI-060-52 | `branch_sovereignty.py audit` exit 2 at `a94db91` (Phase 5.5): `gh` refused with `operation not permitted` under the sandbox, so `deploy-notes/059` and `hotfix/H009` were undetermined. | Re-plans D36-D38, rule audit rounds 110-115, human approvals 2026-12-13: Z-13 `bca15f2` (equal-content signal, `carried`, no retry on the refusal), Z-14 `d2a05d4`, Z-15 `c17ee67`, Z-16 `6f69a9b`, Z-17 `ae3de39`, Z-18 `dd45d04`, Z-19 `a056792`, Z-20 `bc1e393`; QA Gate 1 round 8 `RECORD` S3 and Tester Gate 2 round 6 `APPROVED`; `audit` exits 0 (`hotfix/H009` integrated, `deploy-notes/059` carried). |
| `check_graph_usage.py --current-sprint` | Exit 2 at close, 76 violation lines, last line `guard: not registered`. | Recorded, not stopping the close (`close_workflow.md` `graph_usage_check`); the guard is registered by the human at A-15 (KI-060-44); exit 0 with `guard: registered` is measured in Sprint 061. |
