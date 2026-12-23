# 🏛️ Blueprint: RELEASE
**File**: `docs/architecture/RELEASE_BLUEPRINT.md` (RA-06 Option B naming)
**Status**: `DRAFT`
**Sprint of origin**: #062
**Last Audit Sprint**: #062
**Last Audit Date**: 2026-12-23
**Last Audit Commit SHA**: 2c9e2905

---

arc42-lite (`rules/documentation_standard.md §5`) — Reference only. This document states current facts, verifiably; it never argues for them. Any decision behind this module's shape lives in a linked ADR, not here.

Implementation status: none of the four module files exists at the audit commit. Unit G-08 of the Sprint 062 `IMPLEMENTATION_PLAN.md` creates `scripts/release_preflight.py` and `tests/test_release_preflight.py`. Unit G-09 creates `.github/workflows/release.yml` and `tests/test_release_workflow.py`. Sections 1 to 6 state the design; no flow and no test below has been run.

## 1. Introduction & Goals
The release module signs and publishes a nucleus version in GitHub Actions. The human launches `.github/workflows/release.yml` and approves its deployment to the environment `release`. The workflow creates the signed annotated tag `vX.Y.Z`, pushes it, and publishes the GitHub Release of that tag.

| Goal | Done-criterion |
| :--- | :--- |
| `v4.45.0` is signed and published by `release.yml` | At deployment, `git -c gpg.format=ssh -c gpg.ssh.allowedSignersFile=config/allowed_signers verify-tag v4.45.0` → exit `0` |

## 2. Context & Scope
| Aspect | Value |
| :--- | :--- |
| **Upstream dependencies** | GitHub Actions; the environment `release` (required reviewer: the human; deployment from `main` only; self-approval allowed); two secrets of that environment (the private part of the current tag-signing key, the private part of a deploy key with write access); the ruleset `version-tags-create`; `CHANGELOG.md`; `config/allowed_signers`; `actions/checkout`; `actions/setup-python` (preflight job only); `git`, `ssh-keygen` and `gh` on the runner |
| **Downstream consumers** | `workflows/deployment_workflow.md` steps `release_tagging` and `github_release` (unit G-14 changes them); `scripts/sync_agents_pin.py` (tag-signature check against `config/allowed_signers`) |

State of the dependencies, as recorded in `docs/sprints/062-core-pipeline/RELEASE_MEASUREMENT.md` (reads of 2026-12-22):

| Item | State |
| :--- | :--- |
| Environment `release` | Exists, with the required reviewer, the `main` branch policy and `prevent_self_review: false`; holds no secret (A2, configuration only) |
| `can_admins_bypass` of the environment | `true`: an administrator can skip the approval. The plan does not state a value for this setting |
| Deploy key | No deploy key exists; the ruleset page offers "Deploy keys" as a bypass actor (A1). A tag push with a deploy key is not measured |
| Environment secrets, deploy key, bypass actor | Human steps that unit G-16 writes into `workflows/repository_hardening_workflow.md` |

Out of scope: push, pull request, pull request status and merge of the nucleus, which stay in the broker (`docs/architecture/GITHUB_BROKER_BLUEPRINT.md`); releases of host projects.

## 3. Building Block View
| Aspect | Value |
| :--- | :--- |
| **Owns** | `.github/workflows/release.yml`; `scripts/release_preflight.py`; `tests/test_release_preflight.py`; `tests/test_release_workflow.py` |
| **Must not touch** | `CHANGELOG.md` and `config/allowed_signers` (the workflow reads both as data files); `main` and every branch (the workflow pushes one tag); `.env` (`RA-09`); the local key files under `~/.config/agents-broker/keys/` |

Components (all to be created):

| Component | Path | Unit | Responsibility |
| :--- | :--- | :--- | :--- |
| Workflow | `.github/workflows/release.yml` | G-09 | `workflow_dispatch` without inputs; preflight job and signing job; no outputs between jobs; `contents: write` on the signing job only |
| Preflight script | `scripts/release_preflight.py` | G-08 | Pass or fail; writes no job output; `invoked_by: .github/workflows/release.yml` |
| Preflight test | `tests/test_release_preflight.py` | G-08 | Tests the preflight conditions |
| Workflow test | `tests/test_release_workflow.py` | G-09 | Compares the whole `release.yml` with a reviewed copy held in the test file; runs with `bash` the version step and the body step, read from the YAML, on temporary `CHANGELOG.md` files |

Contracts (formal interfaces this module exposes). No `docs/contracts/RELEASE_CONTRACT.md` exists and no plan unit creates one.

| Interface | Type | Defined in |
| :--- | :--- | :--- |
| `release.yml` launch: `gh workflow run release.yml --ref main`, or the run button of the Actions page | `workflow_dispatch` event, human only | `.github/workflows/release.yml` (G-09, not created) |
| Signed annotated tag `vX.Y.Z`, signer principal `agents-broker` | Git tag | `config/allowed_signers` |
| GitHub Release `vX.Y.Z`, not a prerelease, body = the text of the `## [X.Y.Z]` section of `CHANGELOG.md` | GitHub Release | `.github/workflows/release.yml` (G-09, not created) |

Data model (summary only):
- Version: `X.Y.Z` of the first `## [X.Y.Z]` section of `CHANGELOG.md`; `## [Unreleased]` is not a version.
- Signing key: the current tag-signing key; the human copies its private part into an environment secret and deletes the local copy after `v4.45.0` verifies.
- Deploy key: SSH key with write access; its private part is the second environment secret; it pushes the tag.

## 4. Runtime View
Flow 1 — Release:

1. The human launches `release.yml` from `main`.
2. The preflight job, with no environment and no secrets, runs `scripts/release_preflight.py`. The job fails when `CHANGELOG.md` has no `## [X.Y.Z]` section to read, when the commit is not the tip of `main`, or when the tag exists. It passes no value to the signing job.
3. The signing job targets the environment `release`; the human approves the deployment on the GitHub web page.
4. The signing job runs `actions/checkout`, pinned by SHA with `persist-credentials: false`.
5. The job reads the version from the first `## [X.Y.Z]` section of `CHANGELOG.md` and requires the complete form `X.Y.Z`. A heading that does not match, a multi-line value, no version or an empty section ends the step with a non-zero exit.
6. The job writes the two keys to temporary files with mode `600`, and deletes both files whatever the result of the job.
7. The job creates the annotated tag `vX.Y.Z` on `github.sha`, signed with the signing key.
8. The job runs `git verify-tag` against `config/allowed_signers`.
9. The job pushes the tag without force, with the deploy key and a pinned GitHub host key.
10. In a later step, the job creates the Release from the tag that exists on the remote, with name `vX.Y.Z`.
11. The agent runs `git fetch --tags origin` and verifies the tag (unit G-14).

Flow 2 — The tag was pushed and the Release failed:

1. The human creates the Release on the GitHub web page from that tag, with the same `CHANGELOG.md` section as body.
2. A new launch of `release.yml` does not replace this step: its preflight fails because the tag exists.

Flow 3 — `release.yml` produces no tag that `verify-tag` accepts at deployment:

1. `release.yml` can be launched only when the file is on `main`, so its first real run is after the merge.
2. `v4.45.0` is published with the installed broker in `~/.config/agents-broker/`, a copy that keeps `push_tag` and `create_release` until the human reinstalls it.
3. The local signing key is not deleted, the broker App stays a bypass actor of `version-tags-create`, and the sprint records G5 as not closed.

## 5. Crosscutting Concepts
| Concept | Rule (as designed) |
| :--- | :--- |
| Untrusted data | No agent-controlled data reaches the signing job as code: no inputs, no outputs between jobs, no `${{ }}` inside `run:`; values enter through `env:` and are used quoted; no interpreter loads files of the checkout |
| Error handling | A failed check ends the job with a non-zero exit; a missing or empty `## [X.Y.Z]` section produces no tag and no Release |
| Secret handling | The two private keys are environment secrets; the agent reads neither key in any step (`RA-09`) |
| Human gates | Three human actions: merge of a pull request that changes `.github/workflows/`, launch of `release.yml`, approval of its deployment |
| Change detection | `tests/test_release_workflow.py` warns of a change to `release.yml`; the barrier is the human merge |
| Transition | The broker App stays a bypass actor of `version-tags-create` until `v4.45.0` verifies; the human then removes it, deletes the local signing key and reinstalls the broker |

## 6. Non-negotiable Constraints
Every test named below is to be created or extended; none has been run for this module.

| Constraint | Enforced by | Verification |
| :--- | :--- | :--- |
| `release.yml` declares no inputs and no job outputs; no `${{ }}` inside `run:`; `actions/checkout`, pinned by SHA with `persist-credentials: false`, is the only action of the signing job | File content, merged by the human | `venv_skillopt/bin/python -m pytest -q tests/test_release_workflow.py` → exit `0` (G-09; whole-file comparison, which warns of a change and does not block a merge) |
| The preflight job has no environment and no secrets, and only passes or fails | File content, merged by the human | `tests/test_release_workflow.py` (G-09) and `tests/test_release_preflight.py` (G-08) → exit `0` |
| The version and the Release body come from the first `## [X.Y.Z]` section only | File content | `tests/test_release_workflow.py` (G-09): the two extraction steps run on temporary `CHANGELOG.md` files. The other steps do not run before the deployment |
| The tag is annotated, signed, placed on `github.sha` and pushed without force | File content | At deployment: `verify-tag` of section 1 → exit `0`; `git rev-parse v4.45.0^{commit}` equals the commit of the workflow run |
| The signing job runs only from `main` and after approval by the required reviewer | GitHub environment `release`; an administrator can skip the approval while `can_admins_bypass` is `true` | Human: `gh api repos/{owner}/{repo}/environments/release` and `gh api repos/{owner}/{repo}/environments/release/deployment-branch-policies` |
| After `v4.45.0` verifies, the deploy key is the only bypass actor that creates a `v*` tag | GitHub ruleset `version-tags-create`. The actor type `DeployKey` admits any deploy key of the repository | Human: `gh api repos/{owner}/{repo}/rulesets/29565367` and `gh api repos/{owner}/{repo}/keys` (one write deploy key); `scripts/check_github_posture.py` with the option unit G-23 adds |
| The human merges every pull request that changes `.github/workflows/` | Installed broker code in `merge_pr`, not a GitHub permission: the App holds `Workflows` (`ADR-0035`). The barrier starts when the human reinstalls the broker; for the Sprint 062 pull request it is procedure only. Other human credentials on the machine are not enumerated | `venv_skillopt/bin/python -m pytest -q tests/test_github_broker.py` → exit `0`, with a rejected workflow pull request (G-11) |
| The agent does not merge a workflow pull request, launch `release.yml` or approve its deployment | Procedure only (units G-14 and G-19) | `rg -n "release.yml" workflows/deployment_workflow.md rules/project_topology.md` shows the prohibition after G-14 and G-19; no instrument observes the conduct |

## 7. Decisions
This module's ADR log — link, don't restate:
- `docs/decisions/ADR-0040-release-in-actions.md`: signing and publication in GitHub Actions; broker without tag signing and Release publication.
- `docs/decisions/ADR-0035-broker-workflows-permission.md`: the broker App holds the `Workflows` permission.

## 8. Glossary
| Term | Meaning in this module |
| :--- | :--- |
| Preflight job | The `release.yml` job without environment or secrets that runs `scripts/release_preflight.py` |
| Signing job | The `release.yml` job in the environment `release` that signs, pushes the tag and creates the Release |
| Environment `release` | GitHub deployment environment that holds the two secrets and the approval rule |
| Deploy key | Repository SSH key with write access that pushes the tag |
| Installed broker | The human-installed copy of the broker under `~/.config/agents-broker/`, independent of the repository |
| G5 | Plan label for the signed release from GitHub Actions |

---
*A module without a ratified Blueprint cannot enter Execution (agents.md §0). C4 Level 3 (Component diagram) required here if this module qualifies per `rules/documentation_standard.md §2.1` — see `**C4 Level Override**` for a manually-justified exception. This module declares no `**C4 Level Override**`.*
