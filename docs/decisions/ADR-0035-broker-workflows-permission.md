# 📜 ADR-0035: Broker App permission `Workflows` = Read and write (push and merge of branches that change `.github/workflows/`)
**Status**: `Accepted`
**Date**: 2026-12-13
**Sprint**: 060
**Owner**: `principal_agent`
**Writer**: `doc_orchestrator`
**Amends**: `ADR-0025` (`docs/decisions/ADR-0025-github-app-broker.md`) on one item only: decision D4 of its section 2.1, by adding the App repository permission `Workflows` = Read and write. ADR-0025 stays `Accepted` and is not edited beyond the text `Amended by ADR-0031 and ADR-0035` in its D4 row; every part of it not named here is unchanged.
**Triggers**: 3 (`rules/documentation_standard.md §3.1`): the App repository permission is a credential and security boundary. Trigger 3 alone requires the full MADR format of sections 4 and 5 (`rules/documentation_standard.md §3.2`).

---

## 1. Context

Abbreviations: plan = `docs/sprints/060-core-pipeline/IMPLEMENTATION_PLAN.md` (decision D35); log = `docs/sprints/060-core-pipeline/SPRINT_LOG.md` (entry `KI-060-49`). The facts below are quoted from those two sources; all but the row "Deployment path" were measured in session 136 (2026-12-13).

| Item | Fact | Source |
| :--- | :--- | :--- |
| Refused push | `mcp__agents-broker__push_branch` of `ai-sprint/060` on 2026-12-13 at HEAD `134513e` failed: GitHub answered "refusing to allow a GitHub App to create or update workflow .github/workflows/ci.yml without workflows permission" | Plan D35; log `KI-060-49` |
| Workflow changes on the branch | The branch changes `.github/workflows/ci.yml` in `1919fe0` (unit L-02) and `66afce4` (unit X-02) | Plan D35; log `KI-060-49` |
| Permissions granted today | `ADR-0025` D4 grants Contents RW, Pull requests RW, Metadata R; `ADR-0031` adds Dependabot alerts R; the setup guide section 3.1 step 2 lists those four. None grants Workflows | Plan D35; log `KI-060-49` |
| Deployment path | The deployment's `merge_pr` writes the same workflow change to `main`; that it hits the same refusal is expected from the push refusal, not measured | Plan D35; log `KI-060-49` |
| Workflow secrets | No file in `.github/workflows/` reads `secrets.` or uses `pull_request_target` (grep measured in session 136) | Plan D35; log `KI-060-49` |

## 2. Decision

Human decision of 2026-12-13 (`KI-060-49`).

### 2.1 Decision text

| ID | Decision | Rejected alternative and why | Check |
| :--- | :--- | :--- | :--- |
| Permission | The App repository permission `Workflows` = Read and write is added to the permissions of `ADR-0025` D4 (Contents RW, Pull requests RW, Metadata R) and `ADR-0031` (Dependabot alerts R). The human sets it on the App and accepts the permission request on the installation; the agent does not | Reverting the workflow changes, or the human pushing from a terminal: see section 5 | `grep -c 'Workflows' docs/guides/GITHUB_BROKER_SETUP_GUIDE.md` → at least `3` (unit Z-10); `grep -c 'Workflows RW' docs/architecture/GITHUB_BROKER_BLUEPRINT.md` → `2` (unit Z-11). Amended by ADR-0040 |

### 2.2 Limit of this decision

| Statement | Basis |
| :--- | :--- |
| No broker code changes: the closed operation list of `ADR-0025` D4 is unchanged; only the App permission grows | Section 2.1 |
| The permission does not let the agent set itself: the human sets it and accepts the request, and until then `push_branch` of `ai-sprint/060` stays refused | Section 2.1; section 3, last row |
| The measure of section 1, row "Workflow secrets", covers the files present on 2026-12-13; a later workflow that reads `secrets.` or uses `pull_request_target` is not covered by it | Section 1 |

## 3. Consequences

| Consequence | Unit | Evidence or done-criterion |
| :--- | :--- | :--- |
| This ADR records the decision and `ADR-0025` D4 points to it | Z-09 | `grep -c 'Amended by ADR-0031 and ADR-0035' docs/decisions/ADR-0025-github-app-broker.md` → `1` |
| The setup guide names the permission `Workflows` = Read and write for the human | Z-10 | `grep -c 'Workflows' docs/guides/GITHUB_BROKER_SETUP_GUIDE.md` → at least `3` |
| The Blueprint lists the permission, citing this ADR | Z-11 | `grep -c 'Workflows RW' docs/architecture/GITHUB_BROKER_BLUEPRINT.md` → `2` |
| The CHANGELOG records the permission | Z-12 | Entry under `[Unreleased]` naming the commit by short SHA |
| After the human grants the permission and accepts the request, `push_branch` of `ai-sprint/060` succeeds | Close of Sprint 060 | `push_branch` of `ai-sprint/060` returns success |

Negative consequences:

| Consequence | Source |
| :--- | :--- |
| The agent, through the broker, can change CI job definitions on an `ai-sprint/*` or `hotfix/*` branch, and `merge_pr` carries them to `main` when the 3 required checks are in `success`, so a changed job can change what those checks verify | Section 2.1 |
| The marginal power over Contents RW is limited, because Contents RW already lets the agent change the `Makefile` and the scripts the jobs run, but it is not zero | Section 2.1 |
| The human must set the permission and accept the permission request on the installation before `push_branch` can succeed | Section 2.1 |

## 4. Deciders

| Role | Who | Part |
| :--- | :--- | :--- |
| Human | The repository owner | The decision of 2026-12-13 (`KI-060-49`) and the setting of the App permission |
| `principal_agent` | Owner | Plan D35 |
| `doc_orchestrator` | Writer | This document |

## 5. Considered Options

| Option | Pros | Cons |
| :--- | :--- | :--- |
| **Option A: add the App permission `Workflows` = Read and write (chosen)** | `push_branch` and `merge_pr` carry workflow changes without the human running GitHub operations; no broker code changes | The agent can change CI job definitions through the broker; the human sets one permission |
| Option B: revert `1919fe0` and `66afce4` | The permission set stays unchanged | Reopens units L-02 and X-02 and their gates |
| The human pushes and merges from a terminal for branches that touch `.github/workflows/` | No permission change | Rejected: the broker exists so that the human does not run GitHub operations |

---
*Immutable once Accepted — a changed decision gets a new ADR that supersedes this one, never an in-place edit (`rules/documentation_standard.md §3`). File lives at `docs/decisions/ADR-0035-broker-workflows-permission.md`.*
