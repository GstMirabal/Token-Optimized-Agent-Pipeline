# 🚑 Hotfix: H-010-broker
**File**: `docs/hotfixes/H-010-broker.md` (RA-03 emergency naming — sanctioned exception to RA-06)
**Severity**: `HIGH`
**Detected**: 2026-12-15 · **Resolved**: 2026-12-20 (Resolved by PR #104, landed on `main` as `ee672119`)

---

## 1. Symptom

The GitHub App broker (`scripts/github_broker.py`, an MCP stdio server; decision `ADR-0025`) is
registered at user scope, so one broker process serves every project on the machine. Its tool
`push_branch` runs `git push https://github.com/<configured repository>.git
refs/heads/<b>:refs/heads/<b>` through `Broker.git`, and `Broker.git` runs `git` in the broker
process's working directory, which is the directory of whatever agent session started the broker.

On 2026-12-15, `push_branch` was called from a session inside a host project (a private host
repository). It pushed that project's local `ai-sprint/<n>` branch, with the project's full
private history, to the public framework repository configured in the broker, and returned
`{"pushed": ...}`. The host project's own `origin` was untouched. `push_tag` uses the same
`git push` path and has the same exposure.

## 2. Root Cause

Nothing checks that the repository the `git` command runs in is the configured repository.
`push_branch` and `push_tag` build the push URL from `self.repository` (`GIT_REMOTE_TEMPLATE`),
but the refs they push are resolved in the working directory, which can be any repository. The
refusal rules of `ADR-0025` D4 constrain the branch name and the tag name, not the source
repository of the refs.

## 3. Fix Applied

| File | Change |
| :--- | :--- |
| `scripts/github_broker.py` | One helper, `_assert_cwd_is_repository`, reads `git remote get-url origin` in the working directory, normalizes the URL to `owner/name` (https, `git@host:` and `ssh://` forms, case-insensitive, optional `.git`), and raises `BrokerRefusal` naming both repositories when it differs from the configured one, when there is no `origin` remote, or when the directory is not a git repository. `push_branch` and `push_tag` call it before any `git` command that creates or pushes a ref |
| `tests/test_github_broker.py` | Tests for refusal on a foreign origin, a missing origin and a non-matching URL, for the refusal message, and for success on every accepted URL form, each for `push_branch` and `push_tag` |

Branch/commit: `hotfix/H-010`; the commits are the output of `git log --oneline 7eed553..hotfix/H-010`.

Landing (measured 2026-12-20): `git log --oneline -1 ee672119` prints `ee672119 fix(broker): refuse push_branch and push_tag unless the working directory is the configured repository #H010 (#104)`; `git merge-base --is-ancestor ee672119 main` exits `0`, so the commit is an ancestor of `main`.

Remote branch (measured by the human on 2026-12-20): `git ls-remote --heads origin hotfix/H-010` printed `e3768f425e8456c18e4a926a2fd3005c46f7f23a    refs/heads/hotfix/H-010`. The remote branch `hotfix/H-010` still exists, with tip `e3768f4`.

## 4. Verification

- Before the fix, the new refusal tests fail with exit `1` (assertion failure, not an import
  error): `python3 -m pytest -q tests/test_github_broker.py`.
- After the fix, `python3 -m pytest -q tests/test_github_broker.py` exits `0` and
  `python3 scripts/check_fix_reproduces.py --range 7eed553..HEAD` exits `0`.
- The pinning tests are in `tests/test_github_broker.py` (`test_push_refuses_*`,
  `test_push_proceeds_when_origin_matches`).

## 5. Rule Amendment Check
- [ ] Is this failure class systemic? A tool that acts on the process working directory while its
  target is configured elsewhere: no escalation; recorded here: N/A
- [ ] Does the root cause reveal a design decision worth recording? The check is a precondition of
  D4, not a new decision: N/A
- [ ] Master Ledger entry added under `[Unreleased]`: yes, in the third commit of this branch.
