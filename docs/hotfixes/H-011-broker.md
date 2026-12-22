# 🚑 Hotfix: H-011-broker
**File**: `docs/hotfixes/H-011-broker.md` (RA-03 emergency naming — sanctioned exception to RA-06)
**Severity**: `CRITICAL`
**Detected**: 2026-12-22 · **Resolved**: pending the merge into `main` and the reinstallation of the broker by the human

---

## 1. Symptom

No incident was observed; the defect was found by reading the code in the Sprint 062 plan audit
(finding `RV-62-23`), and it was not executed against the installed broker. The GitHub App broker
(`scripts/github_broker.py`, `ADR-0025`) runs outside the command sandbox. Its `push_branch` and
`push_tag` run `git push` in the working directory of the agent session. In a repository where
`scripts/install.py` installed the native hooks, that `git push` runs `.git/hooks/pre-push`, which
runs `python3 hooks/on_push.py` from the working tree.

Blast radius: a process confined by the sandbox can write `hooks/on_push.py`, so code it writes
would run outside the sandbox, as the user, with the installation token in its environment and
with read access to the broker's `keys/` directory.

## 2. Root Cause

`Broker.git`, `Broker._assert_cwd_is_repository` and `Broker._assert_roots_known` start `git`
without disabling the hooks of the repository in the working directory. `ADR-0025` D5 keeps the
broker's own code out of the working tree, but a `git` hook brings working-tree code back into
the broker's process tree.

## 3. Fix Applied

| File | Change |
| :--- | :--- |
| `scripts/github_broker.py` | One constant, `GIT_COMMAND`, holds `git -c core.hooksPath=/dev/null`; the three places that start `git` use it. A `-c` option overrides the `core.hooksPath` of every configuration file |
| `tests/test_github_broker.py` | A real repository with marker hooks: `push_branch` pushes and no hook runs. A second test checks that every `git` argument vector of `push_branch` and `push_tag` carries the option |
| `docs/architecture/GITHUB_BROKER_BLUEPRINT.md` | States that the broker runs no repository hook |

The `pre-push` hook rejects non-fast-forward updates. The broker loses nothing by skipping it:
it never passes `--force` or a `+` refspec, so the remote rejects such an update itself.

**Scope limit**: the fix disables hooks only. `git` still reads `.git/config`, where other keys can
name a program. Measured 2026-12-22 inside the sandbox with `test -w`: `.git/config`, `.git/hooks`
and `.git/hooks/pre-push` are not writable; `hooks/on_push.py` is writable.

Branch/commit: `hotfix/H-011`; the commits are the output of `git log --oneline a3afca1b..hotfix/H-011`.

**The fix takes effect only when the human reinstalls the broker** from the `main` commit that
contains it (`docs/guides/GITHUB_BROKER_SETUP_GUIDE.md` section 3.5) and starts a new session.

## 4. Verification

- `python3 -m pytest -q tests/test_github_broker.py` exits `0`; pinning tests:
  `test_push_branch_runs_no_repository_hook` and `test_every_git_child_disables_hooks`.
- `python3 scripts/check_fix_reproduces.py --range a3afca1b..HEAD` exits `0`: both
  pinning tests fail on the parent commit `d1727175` and pass at the fix `8f8dbcdc`.

## 5. Rule Amendment Check
- [x] Is this failure class systemic? A program outside the sandbox that runs agent-writable
  content is already prohibited by `agents.md` RA-19 (3): N/A
- [x] Does the root cause reveal a design decision worth recording? The fix enforces `ADR-0025` D5,
  it does not change it: N/A
- [x] Master Ledger entry added under `[Unreleased]`: in this branch, after the fix commit.
