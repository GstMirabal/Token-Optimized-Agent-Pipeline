# 📜 ADR-0032: Public history rewrite to remove host names (the one exception to `RA-12` and to force-push)
**Status**: `Accepted`
**Date**: 2026-11-30
**Sprint**: 060
**Owner**: `principal_agent`
**Writer**: `doc_orchestrator`
**Triggers**: 1 and 3 (`rules/documentation_standard.md §3.1`): a force-push of `main` and of every tag is an operation carrying risk of irreversible data loss (trigger 1), and the decision grants an exception to the branch-discipline rule `RA-12` and to the force-push prohibition, which are security boundaries (trigger 3). Triggers 1 and 3 each require the full MADR format of sections 4 and 5 (`rules/documentation_standard.md §3.2`).

---

## 1. Context

Abbreviations: plan = `docs/sprints/060-core-pipeline/IMPLEMENTATION_PLAN.md` (decision D23; units D-11 to D-16); log = `docs/sprints/060-core-pipeline/SPRINT_LOG.md` (entry `KI-060-36`). The facts below are quoted from those two sources; none was re-measured for this ADR.

| Item | Fact | Source |
| :--- | :--- | :--- |
| Host names in public history | Unit D-04 measured on `origin/main` 23 lines in 11 commits that contain a host name: 18 in files and 5 in commit messages. The first affected commit is at position 51 of 264 (2026-04-11). `python3 scripts/check_host_terms.py --history origin/main` exits `2` | Plan D23; log `KI-060-36` |
| Tags | Every tag (59) contains the first affected commit (round 78, RV-407, corrected the earlier count of 48) | Log `KI-060-36` |
| Signatures | `git for-each-ref refs/tags --format='%(contents:signature)' \| grep -c 'BEGIN SSH SIGNATURE'` → `0` of 59 annotated tags | Plan D23 |
| Open sprint | A rewrite during Sprint 060 would change the 476 SHAs of the open sprint and break their citations | Log `KI-060-36` |
| `RA-12` | Direct commits or pushes to `main` are PROHIBITED; only `deployment_workflow.md` Phase 1 merges (`agents.md §7`) | `agents.md §7` |
| Push credentials | A `git push` runs outside the sandbox with the human's credentials; a hook or a `.git/config` written by the agent in a repository would run with them (`RA-19` (3), `RA-09`, RV-386, RV-401) | Plan D23 |
| Broker | The App has no force-push and no `Administration` permission; granting either would let an agent rewrite `main` at any time | Plan D23 |
| Checkout re-sync | After the push the agent's checkout still holds the old history; a later commit would publish it again (RV-389) | Plan D23 |
| Human decisions | Fourth decision of `KI-060-36` (2026-11-30, session 118): rewrite the public history by replacement with a neutral label, at the 060 deployment, not as a hotfix. Decision on the corrected design (same day, after round 77): the rewrite runs after `ci_cd_handover` and before `release_tagging`, the human pushes from a clone their own git makes from a bundle, and this ADR records the one `RA-12` exception. Decision after round 79 (RV-389, option B): the agent runs the checkout re-sync only after the human's confirmation in chat at that moment | Log `KI-060-36` |

## 2. Decision

### 2.1 Decision text

| ID | Decision | Rejected alternative and why |
| :--- | :--- | :--- |
| H1 | One rewrite of the public history to remove host names, replacing each derived name with `host-<n>`, is the only exception to `RA-12` and to the prohibition of force-push. It applies to the nucleus only; in a host the step records `not run: host` | A general permission for force-push: no other rewrite is covered |
| H2 | The rewrite runs only when `python3 scripts/check_host_terms.py --history origin/main` exits `2` and the sprint log records the human's decision to rewrite (`KI-059-12`). With exit `0` the step records `not run: clean` | Rewriting without a recorded human decision |
| H3 | The agent never pushes. It rewrites a copy under `$TMPDIR` and writes a bundle; the human authorizes each operation | The agent pushing from the mirror it wrote |
| H4 | The human pushes from a clone that their own git creates from the bundle, in a new directory outside the repository, `$TMPDIR`, `/tmp` and every sandbox write path (`RA-19` (3), RV-401). The push is `--force` of `main` and of the tags. Commands are given one by one in the chat, never in a script written by the agent | Pushing from the agent's mirror or checkout: a `.git/config` or a hook written by the agent would run with the human's credentials (RV-386, RV-401) |
| H5 | The SHA translation commit (`docs: translate commit citations after the history rewrite #<sprint-id>`) is added on `main` in the mirror and rides the same push | A separate later push |
| H6 | The agent's checkout re-sync (`git checkout --detach <sha>`, `git branch -f main <sha>`, `git checkout main`) runs only after `git status --porcelain` is empty and after the human's confirmation in chat at that moment | Leaving the old history in the checkout (a later commit would publish it again) |
| H7 | The re-sync is not an exception to the `git reset --hard origin` entry of `permissions.deny`. That entry stays intact and does not cover these commands; with a clean tree they cannot discard changes (RV-389, option B, human decision after round 79) | Treating the re-sync as an exception to the deny entry; the human running the reset (it would run hooks, `core.fsmonitor` and `.gitattributes` filters that the agent can write, with the human's credentials) |
| H8 | The broker gains no force-push and no admin permission | `Administration: write` or a protection exemption for the App: an agent could rewrite `main` at any time |
| H9 | The rewrite runs after `ci_cd_handover` and before `release_tagging`, so the tag `v4.43.0` is created signed by the broker on the new history; `release_tagging` takes the commit from `git rev-parse origin/main` | Rewriting at the end of the deployment (would remove the signature of the first signed tag); rewriting now as a hotfix (changes the 476 SHAs of the open sprint) |

### 2.2 Limit of this decision

| Statement | Basis |
| :--- | :--- |
| The scan after the rewrite covers added lines, commit messages, tag messages and file paths; it does not cover binaries, encoded forms, author names or text outside git (Releases, issues, comments) | Plan D23 (RV-392) |
| If `rewrite_host_terms.py` does not exit `0`, the deployment stops before `release_tagging`; the human decides whether to fix and repeat or to continue without rewriting, and the sprint log records it | Plan D23 (RV-404) |
| The rewrite tool is `git-filter-repo` 2.47.0 from a disposable venv installed with `--require-hashes --only-binary=:all:` | Plan D-11 |

## 3. Consequences

| Consequence | Unit | Evidence or done-criterion |
| :--- | :--- | :--- |
| `git-filter-repo` 2.47.0 is pinned by wheel hash | D-11 | `grep -c '^git-filter-repo==2.47.0' requirements-history.txt` → `1` |
| The scanner splits `derive_names` from `derive_terms` and reads tag messages and commit paths | D-12 | `python3 -m pytest tests/test_check_host_terms.py -q` → exit `0` |
| `scripts/rewrite_host_terms.py` performs the rewrite, the SHA translation, the verification that every changed line differs only by a `host-<n>` replacement or a translated SHA prefix, the re-scan and the bundle | D-13 | `tests/test_rewrite_host_terms.py` → exit `0` with the real-tool test run |
| The step `history_host_rewrite` of `workflows/deployment_workflow.md` carries the human commands and the order of this ADR | D-14 | `grep -c 'ADR-0032' workflows/deployment_workflow.md` → at least `1` |
| The deployment measures the result: new-clone scan exit `0`, backup-bundle control exit `2`, tag counts, protection state before and after | D-15 | `docs/sprints/060-core-pipeline/HISTORY_REWRITE_MEASUREMENT.md` |
| A backup bundle with all references (`git bundle create ... --all`) is written in `$TMPDIR` before the rewrite and checked with `git bundle verify` | D-14 (a) | `bundle verify` → exit `0` |
| No tag signature is lost today: 0 of 59 annotated tags carry one | D-15 | `git cat-file -p v4.43.0 \| grep -c 'BEGIN SSH SIGNATURE'` → `1` after the broker signs the new tag |
| The human reads the state of `main` protection and of the `version-tags` ruleset, disables both, pushes, restores both and reads the state again; the two states must be identical (`diff` → `0`). Amended by ADR-0036 | D-14 (b), D-15 | `protection-before.json` and `protection-after.json` compared by the human |
| The human edits the Releases whose `CHANGELOG.md` sections contained a name, with the rewritten text the agent prepares (the broker only creates Releases) | D-14 (e) | The count is recorded in D-15 as stated by the human |
| The human asks GitHub Support to purge cached views and `refs/pull/*`, with a text without names that the agent prepares | D-14 (e) | Recorded in D-15 as stated by the human |
| The human re-points the `.agents` submodule of each host to the new SHA | D-14 (e) | The count is recorded in D-15 as stated by the human |

Negative consequences:

| Consequence | Source |
| :--- | :--- |
| The backup residual risk: `$TMPDIR` lasts as long as the session, and the deployment, the step and D-15 run in the same session, so the backup exists until D-15 records the control. If the session ends before D-15, the backup disappears. The human keeps no manual copy (human decision) | Plan D-14 (a), RV-412 |
| Earlier clones and forks keep the name; the plan does not reach them | Plan D23 |
| A host commit that points to an old nucleus SHA stops resolving its submodule in a new clone until the host re-points it | Plan D23 |
| GitHub may keep cached views and `refs/pull/*`; the purge depends on GitHub Support and its effect is not measured (`Not measured` row of D-15) | Plan D-15 |
| `main` protection and the `version-tags` ruleset are disabled for the span between steps (b6) and (b8) of D-14; a tag force-push is rejected while the ruleset is active. Amended by ADR-0036 | Plan D-14 (b), RV-395 |
| The human runs the steps (b1) to (b9) of D-14 outside the sandbox with their credentials, so the deployment cannot complete without the human | Section 2.1, rows H3 and H4 |
| Binaries, encoded forms, author names and text outside git are not scanned | Section 2.2 |

## 4. Deciders

| Role | Who | Part |
| :--- | :--- | :--- |
| Human | The repository owner | The fourth decision of `KI-060-36` (2026-11-30), the decision on the corrected design (same day), the RV-389 option B decision after round 79, and every push and platform setting in section 3 |
| `principal_agent` | Owner | Plan D23 and its units |
| `doc_orchestrator` | Writer | This document |

## 5. Considered Options

| Option | Pros | Cons |
| :--- | :--- | :--- |
| **Option A: rewrite once at the deployment, replace names with `host-<n>`, the human pushes from a bundle clone (chosen)** | The name leaves the public history; the open sprint keeps its SHAs until the deployment; `v4.43.0` is signed on the new history; no credential reaches an agent-written repository; the broker gains no permission | Earlier clones and forks keep the name; host submodules need re-pointing; protection is disabled during the human's push; the backup lives in `$TMPDIR` |
| Delete the text | No replacement label | Leaves broken sentences in 18 files and 5 messages |
| Rewrite now as a hotfix | The name leaves sooner | Changes the 476 SHAs of the open sprint and breaks its citations |
| Rewrite at the end of the deployment | One step later | Would remove the signature of the first signed tag, `v4.43.0` |
| Push from the agent's mirror | Fewer human steps | Hooks written by the agent would run outside the sandbox with the human's credentials (RV-386) |
| Give the broker force-push or `Administration: write` | No human push | Any agent could rewrite `main` at any time |
| `git filter-branch` | No extra dependency | Discouraged by git |
| Leave the history | No rewrite risk | The name stays public (human decision) |

---
*Immutable once Accepted — a changed decision gets a new ADR that supersedes this one, never an in-place edit (`rules/documentation_standard.md §3`). File lives at `docs/decisions/ADR-0032-history-host-rewrite.md`.*
