# 📜 ADR-0036: `history_host_rewrite` step (b) disables and restores every active ruleset on `main` or on tags
**Status**: `Accepted`
**Date**: 2026-12-14
**Sprint**: 060
**Owner**: `principal_agent`
**Writer**: `doc_orchestrator`
**Amends**: `ADR-0032` (`docs/decisions/ADR-0032-history-host-rewrite.md`) on its consequence rows 62 and 75 only (the human disables and restores the protection and the rulesets of `main` and of the tags). ADR-0032 stays `Accepted` and is not edited beyond the text `Amended by ADR-0036` in those two rows; every part of it not named here is unchanged.
**Triggers**: 3 (`rules/documentation_standard.md §3.1`): the protection of `main` and of the tags is a security boundary. Trigger 3 alone requires the full MADR format of sections 4 and 5 (`rules/documentation_standard.md §3.2`).

---

## 1. Context

Abbreviations: plan = `docs/sprints/060-core-pipeline/IMPLEMENTATION_PLAN.md` (decision D41); log = `docs/sprints/060-core-pipeline/SPRINT_LOG.md` (entry `KI-060-55`).

| Item | Fact | Source |
| :--- | :--- | :--- |
| Rejected push | At the Sprint 060 deployment (2026-12-14), step (b) of `history_host_rewrite` disabled the classic protection of `main` and the `version-tags` ruleset (27267601); `git push --force origin main` was rejected with `GH013: Repository rule violations` | Plan D41; log `KI-060-55` |
| Rejecting ruleset | The active branch ruleset `main` (27970975, created 2026-11-24) has the rules `deletion`, `non_fast_forward`, `required_status_checks` and `pull_request`, and no bypass actors | Plan D41; log `KI-060-55` |
| Basis of the step | The step and `ADR-0032` were based on the measurement B11-7 of Sprint 059 (2026-11-18), taken before the ruleset 27970975 existed | `ADR-0032`; log `KI-060-55` |
| State after the failure | Nothing was pushed; steps (b8) and (b9) restored both controls with `diff` `0` | Log `KI-060-55` |

## 2. Decision

### 2.1 Decision text

| ID | Decision | Rejected alternative and why | Check |
| :--- | :--- | :--- | :--- |
| Property | Step (b) of `history_host_rewrite` disables and restores, alongside the classic protection of `main`, every active ruleset on `main` or on tags. The human lists them at run time with `gh api repos/<repo>/rulesets` (filter: enabled rulesets only). The ids measured on 2026-12-14 (27970975 and 27267601) are evidence, not the definition | A fixed list of ids and repeating the step by hand: see section 5 | `grep -c 'select(.enforcement' workflows/deployment_workflow.md` → `1`. Amended by ADR-0040 |

### 2.2 Limit of this decision

| Statement | Basis |
| :--- | :--- |
| The ids 27970975 and 27267601 record what was measured on 2026-12-14; a ruleset created later is covered by the run-time listing, not by this text | Section 2.1 |
| `ADR-0032` stays `Accepted`; only its rows 62 and 75 point to this ADR | `**Amends**` header |

## 3. Consequences

| Consequence | Unit | Evidence or done-criterion |
| :--- | :--- | :--- |
| The protection and each ruleset are read before and after by the human (`protection-before.json`, `protection-after.json`, `ruleset-<id>-before.json`, `ruleset-<id>-after.json`), and each `diff` is `0` | Z-25 (`6ef6a33`) | `grep -c 'ruleset-<id>-before.json' workflows/deployment_workflow.md` → at least `1` |
| `workflows/deployment_workflow.md` step (b) lists the active rulesets at run time | Z-25 (`6ef6a33`) | `grep -c 'select(.enforcement' workflows/deployment_workflow.md` → `1` |
| This ADR records the decision and `ADR-0032` rows 62 and 75 point to it | Z-26 | `grep -c 'Amended by ADR-0036' docs/decisions/ADR-0032-history-host-rewrite.md` → `2` |

Negative consequences:

| Consequence | Source |
| :--- | :--- |
| The human runs one more read, disable, restore and compare per active ruleset outside the sandbox with their credentials | Section 2.1 |

## 4. Deciders

| Role | Who | Part |
| :--- | :--- | :--- |
| Human | The repository owner | The re-plan after the rejected force-push (`KI-060-55`) |
| `principal_agent` | Owner | Plan D41 |
| `doc_orchestrator` | Writer | This document |

## 5. Considered Options

| Option | Pros | Cons |
| :--- | :--- | :--- |
| **Option A: enumerate every active ruleset at run time (chosen)** | The step covers a ruleset created after the decision; no id is hard-coded | One extra listing command for the human |
| Option B: add 27970975 to a fixed list | One line changes | Rejected: the next ruleset would repeat the failure (`rules/documentation_standard.md`, "An enumeration in a decision record becomes the implementation's ceiling") |
| Option C: repeat the step by hand with the extra ruleset | No document change | Rejected: Q-01 precedent, the procedure as written must run |

---
*Immutable once Accepted — a changed decision gets a new ADR that supersedes this one, never an in-place edit (`rules/documentation_standard.md §3`). File lives at `docs/decisions/ADR-0036-history-rewrite-active-rulesets.md`.*
