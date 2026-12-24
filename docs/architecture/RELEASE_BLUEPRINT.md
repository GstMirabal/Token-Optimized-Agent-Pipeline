# 🏛️ Blueprint: RELEASE
**File**: `docs/architecture/RELEASE_BLUEPRINT.md` (RA-06 Option B naming)
**Status**: `DRAFT`
**Sprint of origin**: #062
**Last Audit Sprint**: #062
**Last Audit Date**: 2026-12-24
**Last Audit Commit SHA**: 909dbfe4

---

arc42-lite (`rules/documentation_standard.md §5`) — Reference only. This document states current facts, verifiably; it never argues for them. Any decision behind this module's shape lives in a linked ADR, not here.

Implementation status: the four module files exist at the audit commit (units G-08 `d2c3be43` and G-09 `b718aab8`). `release.yml` has not run: it can be launched only from `main`. No test runs the `Sign`, `Push` or `Release` steps.

## 1. Introduction & Goals
The release module signs and publishes a nucleus version in GitHub Actions. The human launches `.github/workflows/release.yml` and approves its deployment to the environment `release`. The workflow creates the signed annotated tag `vX.Y.Z`, pushes it, and publishes the GitHub Release of that tag.

| Goal | Done-criterion |
| :--- | :--- |
| `v4.45.0` is signed and published by `release.yml` | At deployment, `git -c gpg.format=ssh -c gpg.ssh.allowedSignersFile=config/allowed_signers verify-tag v4.45.0` → exit `0` |

## 2. Context & Scope
| Aspect | Value |
| :--- | :--- |
| **Upstream dependencies** | GitHub Actions; the environment `release` (required reviewer: the human; deployment from `main` only; self-approval allowed); two secrets of that environment (the private part of the current tag-signing key, the private part of a deploy key with write access); the ruleset `version-tags-create`; `CHANGELOG.md`; `config/allowed_signers`; `actions/checkout`; `actions/setup-python` (preflight job only); `git`, `ssh-keygen` and `gh` on the runner |
| **Downstream consumers** | `workflows/deployment_workflow.md` step `release_tagging`; `scripts/sync_agents_pin.py` (tag-signature check against `config/allowed_signers`) |

State of the dependencies (`docs/sprints/062-core-pipeline/RELEASE_MEASUREMENT.md`, reads of 2026-12-22, unless a row gives another date):

| Item | State |
| :--- | :--- |
| Environment `release` | Exists, with the required reviewer, the `main` branch policy and `prevent_self_review: false`; holds no secret (A2, configuration only) |
| `can_admins_bypass` of the environment | `true` (public API read of 2026-12-24): an administrator can skip the approval. The human decided `false` (`KI-062-26`); the web change is pending |
| Deploy key | No deploy key exists; the ruleset page offers "Deploy keys" as a bypass actor (A1). A tag push with a deploy key is not measured |
| Environment secrets, deploy key, bypass actor, administrator bypass | Human steps of Phase 10 of `workflows/repository_hardening_workflow.md` |

Out of scope: push, pull request, pull request status and merge of the nucleus, which stay in the broker (`docs/architecture/GITHUB_BROKER_BLUEPRINT.md`); releases of host projects.

## 3. Building Block View
| Aspect | Value |
| :--- | :--- |
| **Owns** | `.github/workflows/release.yml`; `scripts/release_preflight.py`; `tests/test_release_preflight.py`; `tests/test_release_workflow.py` |
| **Must not touch** | `CHANGELOG.md` and `config/allowed_signers` (the workflow reads both as data files); `main` and every branch (the workflow pushes one tag); `.env` (`RA-09`); the local key files under `~/.config/agents-broker/keys/` |

Components:

| Component | Path | Unit | Responsibility |
| :--- | :--- | :--- | :--- |
| Workflow | `.github/workflows/release.yml` | G-09 | `workflow_dispatch` without inputs; preflight job and signing job; no outputs between jobs; `contents: write` on the signing job only |
| Preflight script | `scripts/release_preflight.py` | G-08 | Pass or fail; writes no job output; `invoked_by: .github/workflows/release.yml` |
| Preflight test | `tests/test_release_preflight.py` | G-08 | Tests the preflight conditions |
| Workflow test | `tests/test_release_workflow.py` | G-09 | Compares the whole `release.yml` with a reviewed copy held in the test file; runs with `bash` the version step and the body step, read from the YAML, on temporary `CHANGELOG.md` files |

Contracts (formal interfaces this module exposes). No `docs/contracts/RELEASE_CONTRACT.md` exists and no plan unit creates one.

| Interface | Type | Defined in |
| :--- | :--- | :--- |
| `release.yml` launch: `gh workflow run release.yml --ref main`, or the run button of the Actions page | `workflow_dispatch` event, human only | `.github/workflows/release.yml` |
| Signed annotated tag `vX.Y.Z`, signer principal `agents-broker` | Git tag | `config/allowed_signers` |
| GitHub Release `vX.Y.Z`, not a prerelease, body = the text of the `## [X.Y.Z]` section of `CHANGELOG.md` | GitHub Release | `.github/workflows/release.yml` |

Data model (summary only):
- Version: `X.Y.Z` of the first `## [X.Y.Z]` section of `CHANGELOG.md`; `## [Unreleased]` is not a version.
- Signing key: the current tag-signing key; the human copies its private part into an environment secret and deletes the local copy after `v4.45.0` verifies.
- Deploy key: SSH key with write access; its private part is the second environment secret; it pushes the tag.

## 4. Runtime View
Flow 1 — Release:

1. The human launches `release.yml` from `main`.
2. The preflight job, with no environment and no secrets, runs `scripts/release_preflight.py`. The job fails when the first version heading of `CHANGELOG.md` is not `## [X.Y.Z]` or its section is empty, when the commit is not the checked-out `HEAD` and the tip of `main`, or when the tag exists. It passes no value to the signing job.
3. The signing job targets the environment `release`; the human approves the deployment on the GitHub web page.
4. The signing job runs `actions/checkout`, pinned by SHA with `persist-credentials: false`.
5. Step `Version` reads the first version heading of `CHANGELOG.md`; step `Body` writes the text of that section to a file. A heading that is not `## [X.Y.Z]`, no heading or an empty section ends the job with a non-zero exit.
6. Step `Sign` writes the signing key to a temporary file with mode `600`, creates the signed annotated tag `vX.Y.Z` on `github.sha`, runs `git verify-tag` against `config/allowed_signers` and deletes the file.
7. Step `Push` writes the deploy key the same way, pushes the tag without force with a pinned GitHub host key and deletes the file. A later step removes both key files whatever the result of the job.
8. Step `Release` creates the Release from the tag that exists on the remote, with name `vX.Y.Z`.
9. The agent runs `git fetch --tags origin` and verifies the tag (`release_tagging` in `workflows/deployment_workflow.md`).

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
| Constraint | Enforced by | Verification |
| :--- | :--- | :--- |
| `release.yml` declares no inputs and no job outputs; no `${{ }}` inside `run:`; `actions/checkout`, pinned by SHA with `persist-credentials: false`, is the only action of the signing job | File content, merged by the human | `venv_skillopt/bin/python -m pytest -q tests/test_release_workflow.py` → exit `0` (G-09; whole-file comparison, which warns of a change and does not block a merge) |
| The preflight job has no environment and no secrets, and only passes or fails | File content, merged by the human | `venv_skillopt/bin/python -m pytest -q tests/test_release_workflow.py tests/test_release_preflight.py` → exit `0` |
| The version and the Release body come from the first `## [X.Y.Z]` section only | File content | `tests/test_release_workflow.py`: the two extraction steps run on temporary `CHANGELOG.md` files |
| The tag is annotated, signed, placed on `github.sha` and pushed without force | File content | At deployment: `verify-tag` of section 1 → exit `0`; `git rev-parse v4.45.0^{commit}` equals the commit of the workflow run |
| The signing job runs only from `main` and after approval by the required reviewer | GitHub environment `release`; an administrator can skip the approval while `can_admins_bypass` is `true` | Human: `gh api repos/{owner}/{repo}/environments/release` and `gh api repos/{owner}/{repo}/environments/release/deployment-branch-policies` |
| After `v4.45.0` verifies, the deploy key is the only bypass actor that creates a `v*` tag | GitHub ruleset `version-tags-create`. The actor type `DeployKey` admits any deploy key of the repository | Human: `gh api repos/{owner}/{repo}/rulesets/29565367` and `gh api repos/{owner}/{repo}/keys` (one write deploy key); `scripts/check_github_posture.py --creation-bypass-actor DeployKey` |
| The human merges every pull request that changes `.github/workflows/` | Installed broker code in `merge_pr`, not a GitHub permission: the App holds `Workflows` (`ADR-0035`). The barrier starts when the human reinstalls the broker; for the Sprint 062 pull request it is procedure only. Other human credentials on the machine are not enumerated | `venv_skillopt/bin/python -m pytest -q tests/test_github_broker.py` → exit `0`, with a rejected workflow pull request (G-11) |
| The agent does not merge a workflow pull request, launch `release.yml` or approve its deployment | Procedure only (units G-14 and G-19) | `rg -n "release.yml" workflows/deployment_workflow.md rules/project_topology.md` shows the prohibition; no instrument observes the conduct |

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
