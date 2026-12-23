# 📜 ADR-0037: the `creation` rule on `refs/tags/v*` lives in its own ruleset with the broker App as the only bypass actor
**Status**: `Accepted`
**Date**: 2026-12-14
**Sprint**: 060
**Owner**: `principal_agent`
**Writer**: `doc_orchestrator`
**Amends**: `ADR-0025` (`docs/decisions/ADR-0025-github-app-broker.md`) on its D4 row only (the `push_tag` operation). ADR-0025 stays `Accepted` and is not edited beyond the text `Amended by ADR-0031, ADR-0035 and ADR-0037` in that row; every part of it not named here is unchanged.
**Triggers**: 3 (`rules/documentation_standard.md §3.1`): who can create a version tag is a security boundary. Trigger 3 alone requires the full MADR format of sections 4 and 5 (`rules/documentation_standard.md §3.2`).

---

## 1. Context

Abbreviations: plan = `docs/sprints/060-core-pipeline/IMPLEMENTATION_PLAN.md` (decision D42); log = `docs/sprints/060-core-pipeline/SPRINT_LOG.md` (entry `KI-060-56`).

| Item | Fact | Source |
| :--- | :--- | :--- |
| Refused operation | At the Sprint 060 deployment (2026-12-14), `push_tag` with `tag` `v4.43.0` and `commit` `624bcc003737c6fc3698276aa441c31bca144f95` returned `GH013: Repository rule violations found for refs/tags/v4.43.0` ("Cannot create ref due to creations being restricted") | Plan D42; log `KI-060-56` |
| Rejecting ruleset | The tag ruleset `version-tags` (27267601) has `target: tag`, `include: refs/tags/v*`, the rules `deletion`, `non_fast_forward`, `creation` and `update`, and `bypass_actors: []`; it was read in Sprint 059 (B11-7, 2026-11-18); on 2026-12-14 the human saved its state before and after the third `history_host_rewrite` run and the `diff` was `0` | Plan D42 |
| Broker App | The broker App is not a bypass actor of 27267601, and its permissions are Contents RW, Pull requests RW and Metadata R, with no Administration | `ADR-0025` D4; plan D42 |
| Release rule | `release_tagging` in `workflows/deployment_workflow.md` prohibits replacing the push with `git tag`, `git push`, a ruleset change or a bypass run by the human | Plan D42 |
| Consequence of the failure | `ADR-0025` row 67 (M5 failed) returns the sprint to phase 1 | Plan D42 |

## 2. Decision

### 2.1 Decision text

| ID | Decision | Rejected alternative and why | Check |
| :--- | :--- | :--- | :--- |
| Property | The `creation` rule on `refs/tags/v*` moves into a new ruleset `version-tags-create` (`target: tag`, `include: refs/tags/v*`, only the rule `creation`). Its only bypass actor is the broker App (`actor_type: Integration`, `actor_id` = the `app_id` of the App, `bypass_mode: always`). The ruleset 27267601 loses `creation` and keeps `deletion`, `non_fast_forward` and `update` with no bypass actor. The human creates `version-tags-create` first and then removes `creation` from 27267601, so that no instant is without the rule | Options B to F: see section 5 | After the human steps of Z-29, a read shows 27267601 with `deletion`, `non_fast_forward`, `update` and `bypass_actors: []`, and `version-tags-create` with `creation` and one `Integration` actor. Amended by ADR-0040 |

### 2.2 Limit of this decision

| Statement | Basis |
| :--- | :--- |
| Whether GitHub accepts and honours an `Integration` bypass actor on a tag ruleset is not yet measured. The measurement is the human's step (4) read of the Z-29 steps and a `push_tag` that returns `pushed` | Plan D42 |
| The App still holds no `Administration` and cannot change a ruleset | `ADR-0025` D4 |
| The signature of `ADR-0025` D6 stays the host-side control over what a host checks out | `ADR-0025` D6 |
| `ADR-0025` stays `Accepted`; only its D4 row points to this ADR | `**Amends**` header |

## 3. Consequences

| Consequence | Unit | Evidence or done-criterion |
| :--- | :--- | :--- |
| 27267601 keeps `deletion`, `non_fast_forward` and `update` with no bypass actor, and the App is the only bypass actor of `creation`; a `v*` tag is moved or deleted only when the human disables the ruleset, as in `history_host_rewrite` step (b) (`ADR-0036`) | Z-29 | The read after the human steps shows `bypass_actors: []` on 27267601 and one `Integration` actor on `version-tags-create` |
| `history_host_rewrite` step (b) also disables and restores `version-tags-create`, because it lists every active ruleset at run time (`ADR-0036`) | Z-25 (`6ef6a33`) | `grep -c 'select(.enforcement' workflows/deployment_workflow.md` → `1` |
| The human steps that create `version-tags-create` and remove `creation` from 27267601 are written in phase 8 of `workflows/repository_hardening_workflow.md` | Z-29 | Phase 8 of that workflow names `version-tags-create` |
| This ADR records the decision and the D4 row of `ADR-0025` points to it | Z-28 | `grep -c 'Amended by ADR-0031, ADR-0035 and ADR-0037' docs/decisions/ADR-0025-github-app-broker.md` → `1` |

Negative consequences:

| Consequence | Source |
| :--- | :--- |
| The human runs the ruleset steps outside the sandbox with their credentials, and `history_host_rewrite` step (b) has one more ruleset to read, disable, restore and compare | Section 2.1 |
| The bypass of the App on `creation` is not yet measured on a tag ruleset (section 2.2); if GitHub refuses or ignores it, `push_tag` stays refused and the decision returns to the plan | Section 2.2 |

## 4. Deciders

| Role | Who | Part |
| :--- | :--- | :--- |
| Human | The repository owner | The decision of 2026-12-14 (session 136) after the refused `push_tag` (`KI-060-56`) |
| `principal_agent` | Owner | Plan D42 |
| `doc_orchestrator` | Writer | This document |

## 5. Considered Options

| Option | Pros | Cons |
| :--- | :--- | :--- |
| **Option A: move `creation` into `version-tags-create` with the App as the only bypass actor (chosen)** | Only `creation` is bypassed; 27267601 keeps `deletion`, `non_fast_forward` and `update` with no bypass actor; the App gains no `Administration` | The bypass is not yet measured on a tag ruleset (section 2.2); one more ruleset to maintain |
| Option B: add the App as a bypass actor of 27267601 | One ruleset | Rejected: the bypass covers every rule of the ruleset, so the App could move or delete a `v*` tag |
| Option C: remove `creation` from 27267601 with no bypass | `push_tag` would be accepted | Rejected: reopens `KI-059-26` on GitHub (anyone with write access could create a `v*` tag) |
| Option D: the human runs the bypass command | No ruleset change | Rejected: `release_tagging` prohibits it (R-24 of Sprint 059) |
| Option E: give the App `Administration` | The App could adjust the ruleset itself | Rejected: it could also change the protection of `main` |
| Option F: leave `v4.43.0` unpublished and carry it to Sprint 061 | No platform change | Rejected: `ADR-0025` row 67 returns the sprint to phase 1 and the release stays unpublished |

---
*Immutable once Accepted — a changed decision gets a new ADR that supersedes this one, never an in-place edit (`rules/documentation_standard.md §3`). File lives at `docs/decisions/ADR-0037-broker-tag-creation-ruleset.md`.*
