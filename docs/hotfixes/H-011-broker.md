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

`Broker.git`, `Broker._assert_cwd_is_repository` and `Broker._assert_roots_known` started `git` in
the working directory's repository. `git` runs the hooks of that repository and the programs its
configuration names, and the agent can write part of it. `ADR-0025` D5 keeps the broker's own code
out of the working tree, but `git` brought working-tree code back into the broker's process tree.

Measured 2026-12-22 inside the sandbox with `test -w`: `hooks/on_push.py` is writable;
`.git/config`, `.git/hooks` and `.git/hooks/pre-push` are not. The directory `.git` is writable, so
`.git/commondir` can be created and can redirect `git` to another configuration.

## 3. Fix Applied

| File | Change |
| :--- | :--- |
| `scripts/github_broker.py` | The broker no longer runs `git` in the working directory's repository. It finds the repository and reads the branch tip by reading files, and reads the `origin` URL with `git config --file ... --no-includes`. It signs and pushes from a throwaway bare repository created under the broker home (`Broker.private_repo`), which borrows only the object store through `objects/info/alternates`. Its environment (`isolated_git_env`) drops every inherited `GIT_*` variable and disables system and global configuration files. Only `git push` receives the token |
| `tests/test_github_broker.py` | A real clone and a real bare remote with three plants: hooks, configuration keys that name a program, and a `.git/commondir` redirect. `push_branch` and `push_tag` succeed and no planted program runs |
| `docs/architecture/GITHUB_BROKER_BLUEPRINT.md`, `workflows/deployment_workflow.md` | State the private repository, and that a pushed tag reaches the local repository only through `git fetch --tags` |

A first fix (`8f8dbcdc`) only passed `core.hooksPath=/dev/null`. The review rejected it: the
configuration keys and the `.git/commondir` redirect still ran a planted program. `e0487a43` replaces it.

The skipped `pre-push` hook rejects non-fast-forward updates. The broker loses nothing: it never
passes `--force` or a `+` refspec, so the remote rejects such an update itself.

**Installation**: `scripts/install_broker.py` had the same defect when it ran from the checkout an
agent works in: the script itself is writable from the sandbox, and it starts `git` there. Its code
does not change; `docs/guides/GITHUB_BROKER_SETUP_GUIDE.md` section 3.5 now runs it from a fresh
clone in a directory the sandbox cannot write.

**Scope limit**: the fix covers the broker's operations and its installation. The human still runs
other repository scripts, such as `scripts/install.py`, from the checkout.

Branch/commit: `hotfix/H-011`; the commits are the output of `git log --oneline a3afca1b..hotfix/H-011`.

Pull request: `#106`. Review: four rounds of Gate 1 by a fresh `qa_agent` each. Rounds 1 to 3
rejected the change (highest severity `S1`, `S0`, `S2`); round 4 returned `RECORD` with three `S2`
documentation findings, fixed in `11e1d7d4` with no further round.

**The fix takes effect only when the human reinstalls the broker** from the `main` commit that
contains it, in a fresh clone (`docs/guides/GITHUB_BROKER_SETUP_GUIDE.md` section 3.5), and starts
a new session.

## 4. Verification

- `python3 -m pytest -q tests/test_github_broker.py` exits `0`; pinning tests:
  `test_push_branch_runs_nothing_of_the_repository`, `test_push_tag_runs_nothing_of_the_repository`
  and `test_every_git_child_has_an_isolated_environment`.
- With the `scripts/github_broker.py` of `8f8dbcdc`, the `config` and `commondir` cases of the first
  two tests fail; with `e0487a43` they pass.

## 5. Rule Amendment Check
- [x] Is this failure class systemic? A program outside the sandbox that runs agent-writable
  content is already prohibited by `agents.md` RA-19 (3): N/A
- [x] Does the root cause reveal a design decision worth recording? The fix enforces `ADR-0025` D5,
  it does not change it: N/A
- [x] Master Ledger entry added under `[Unreleased]`: in this branch, after the fix commit.
