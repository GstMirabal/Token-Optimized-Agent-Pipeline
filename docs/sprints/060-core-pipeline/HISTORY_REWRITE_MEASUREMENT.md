# Sprint 060 - History host rewrite measurement (D-15)

| Field | Value |
| :--- | :--- |
| Sprint | 060 (`docs/sprints/060-core-pipeline/`) |
| Unit | `D-15` (`task_scope.md`; `IMPLEMENTATION_PLAN.md` D23; `ADR-0032`, `ADR-0036`, `ADR-0037`) |
| Findings | `KI-060-36`, `KI-060-54`, `KI-060-55`, `KI-060-56` |
| Date | 2026-12-14 (steps (a), (b)); 2026-12-15 (steps (c), scan, (e)) |
| Source of rows | Section 1: output of the script, run by the main session (session 136). Section 2: the human's own reads, pasted in chat. Sections 3-5: commands run by the main session |
| Path notation | `<dir>` is the human's working directory; `<origin-url>` is the remote URL of `origin`; `$TMPDIR/d15/fresh` and `$TMPDIR/d15/control` are the temporary clones. No host name and no path outside `$TMPDIR` is recorded (`RA-15`) |
| Scope limit | Every row is limited to the command and the object it names. Nothing is claimed for any other object (`RA-19`, `RV-400`, `RV-402`) |

## 1. Step (a) - `rewrite_host_terms.py`, third run

Two earlier runs were stopped and re-planned: the first on `KI-060-54` (`make verify` ran without `FILTER_REPO_BIN`), the second on `KI-060-55` (the `main` ruleset rejected the force-push). Their directories were moved to `$TMPDIR/history-060-run1` and `$TMPDIR/history-060-run2`. The row below is the third run.

Command: `python3 scripts/rewrite_host_terms.py --repo $TMPDIR/history-060/mirror.git --filter-repo $TMPDIR/vh/bin/git-filter-repo --bundle-out $TMPDIR/history-060/rewritten.bundle --control-bundle $TMPDIR/history-060/backup.bundle --sprint-id 060` - exit `0`.

| # | Item printed by the script | Value |
| :--- | :--- | :--- |
| 1 | Host names | 2 derived, 0 listed digests not rewritable |
| 2 | Re-scan | 0 findings in 1 tip(s) of main and tags |
| 3 | `make verify` in the rewritten clone | exit 0 |
| 4 | `make verify` in the control clone | exit 0 |
| 5 | Rewritten commits | 3553 |
| 6 | Citations translated | 9918 |
| 7 | Citations left ambiguous | 0 |
| 8 | Translation commit | `624bcc003737c6fc3698276aa441c31bca144f95` |
| 9 | Changed lines checked | 4986 |
| 10 | Old commits that held a term | 11 |
| 11 | Changelog versions changed | none |
| 12 | Rewritten branches | 3 (`ai-sprint/060`, `dependabot/pip/claude-agent-sdk-0.2.121`, `hotfix/H009`) |
| 13 | Hidden rewritten branches | 0 |
| 14 | Bundle sha256 | `42f31ca3cde312d89fac0bbe3275c0380032a9e58c1bdb06f5f34eefaa4f09ed` |
| 15 | New `main` sha | `624bcc0...` (full sha in row 8) |

## 2. Step (b) - push by the human, 2026-12-14

Recorded in the `KI-060-56` row of `SPRINT_LOG.md`. The human ran each command from `<dir>`; the main session did not run them.

| # | Step | Result as the human reported |
| :--- | :--- | :--- |
| 1 | (b1) active rulesets before | `27970975` (branch `main`) and `27267601` (tag `version-tags`) |
| 2 | (b1) protection test `PUT`, diff | `0` |
| 3 | (b2) hash | equal |
| 4 | (b3) bundle verify | exit `0` |
| 5 | (b3) clone `HEAD` | `624bcc0` |
| 6 | (b5) branches | 4 |
| 7 | (b6)-(b7) `bloque1_exit` | `0`: `fa5caed...624bcc0 main -> main (forced update)`; every `v*` tag forced; 3 branches deleted |
| 8 | (b8)-(b9) `protection_diff` | `0` |
| 9 | (b8)-(b9) `ruleset_main_diff` | `0` |
| 10 | (b8)-(b9) `ruleset_tags_diff` | `0` |

### 2.1 Before and after contents, as pasted by the human (`RV-410`)

The human pasted these on 2026-12-15 as `jq -c` reads of the 2026-12-14 before (b1) and after (b9) states. In each pair the human's paste shows the before and the after equal.

| # | Object | Before = after, as pasted |
| :--- | :--- | :--- |
| 1 | `main` branch protection | `required_status_checks`: strict `true`, contexts `audit`, `Analyze (python)`, `CodeQL` (checks app ids 15368, 15368, 57789). `required_pull_request_reviews`: `dismiss_stale_reviews` `true`, `require_code_owner_reviews` `false`, `require_last_push_approval` `false`, `required_approving_review_count` `0`. `required_signatures` `false`; `enforce_admins` `true`; `required_linear_history` `false`; `allow_force_pushes` `false`; `allow_deletions` `false`; `block_creations` `false`; `required_conversation_resolution` `false`; `lock_branch` `false`; `allow_fork_syncing` `false` |
| 2 | Ruleset `27267601` | name `version-tags`, target `tag`, enforcement `active`, include `refs/tags/v*`, exclude `[]`, rules `deletion`, `non_fast_forward`, `creation`, `update`; `bypass_actors` `[]`; `current_user_can_bypass` `never`; `created_at` 2026-11-14T16:45:39.268+01:00 |
| 3 | Ruleset `27970975` | name `main`, target `branch`, enforcement `active`, include `refs/heads/main`, exclude `[]`, rules `deletion`, `non_fast_forward`, `required_status_checks` (`do_not_enforce_on_create` `true`; `audit` 15368, `Analyze (python)` 15368, `CodeQL` 57789; strict `true`), `pull_request` (`allowed_merge_methods` merge, squash, rebase; `dismiss_stale_reviews_on_push` `true`; `require_code_owner_review` `false`; `require_extra_approval_for_unattributed_changes` `true`; `require_last_push_approval` `false`; `required_approving_review_count` `0`; `required_review_thread_resolution` `false`; `required_reviewers` `[]`); `bypass_actors` `[]`; `current_user_can_bypass` `never`; `created_at` 2026-11-24T09:46:03.457+01:00 |

Later change, not part of the rewrite (`KI-060-56`, `ADR-0037`, 2026-12-15): ruleset `27267601` lost `creation`; a new ruleset `version-tags-create` `29565367` holds `creation` only, on `refs/tags/v*`, with bypass Integration `5898876` (always). Rows 1-3 above do not describe this later state.

## 3. Step (c) - checkout re-sync

| # | Step | Result |
| :--- | :--- | :--- |
| 1 | Checkout re-sync after the human's chat confirmation | done |

## 4. Scan after the push, 2026-12-15

The scan script is the nucleus `scripts/check_host_terms.py`, run from inside the clone named by `--root`.

| # | Command | Exit | Result |
| :--- | :--- | :--- | :--- |
| 1 | `git clone <origin-url> $TMPDIR/d15/fresh` | `0` (chained with `&&` before the `rev-parse` that printed the `HEAD`) | clone `HEAD` `7eed55364ff0c270b76a2f23ae9cd24b3e57c2a2` (after PR `#102`) |
| 2 | `git ls-remote --heads origin` | not recorded | 1 head: `refs/heads/main`; head count `1` |
| 3 | `python3 scripts/check_host_terms.py --history origin/main --root $TMPDIR/d15/fresh` | `0` | `host terms: 0 findings in 269 commits` |
| 4 | `git clone $TMPDIR/history-060/backup.bundle $TMPDIR/d15/control` | not recorded | control clone of the backup bundle (the history before the rewrite) |
| 5 | `python3 scripts/check_host_terms.py --history origin/main --root $TMPDIR/d15/control` | `2` | 24 finding lines (hash digests only) |

Scan coverage: row 3 covers `origin/main`, the only head printed by row 2 (1 of 1 heads). Row 5 is the control: the same scan on the pre-rewrite history exits `2`, so the scan detects what the rewrite removed.

## 5. Tags

| # | Command | Result |
| :--- | :--- | :--- |
| 1 | tag count in `$TMPDIR/d15/control` (before) | 59 |
| 2 | tag count in `$TMPDIR/d15/fresh` (after) | 60 (59 plus `v4.43.0`) |
| 3 | `git -c gpg.ssh.allowedSignersFile=config/allowed_signers verify-tag v4.43.0` (in `$TMPDIR/d15/fresh`) | `Good "git" signature for agents-broker with ED25519 key SHA256:pBu73cdpPSZX9l3ZiSyJsurn2cbGA3XCJelkvLrVSEk` |
| 4 | signed tags in `$TMPDIR/d15/fresh` | 1 |

## 6. Step (e) - as the human says, 2026-12-15

| # | Item | State as the human says |
| :--- | :--- | :--- |
| 1 | Releases edited | none needed (the script printed `changelog versions changed: none`) |
| 2 | GitHub Support purge request | pending: not yet sent; the agent wrote the text in chat |
| 3 | Hosts re-pointed | pending: not yet; the human will re-point each host when next working on it |

## 7. Not measured

| # | Not measured | Why it stays open |
| :--- | :--- | :--- |
| 1 | Not measured: the effective GitHub purge | The Support request is pending (section 6 row 2); no command read what GitHub still serves for the old objects |
| 2 | Not measured: earlier clones and forks | The scan covers `$TMPDIR/d15/fresh` only; clones and forks made before the push are not inspected |
| 3 | Not measured: binaries and encoded forms | The scan reports findings on text in the 269 commits it names; binary files and encoded forms of a host name are not claimed |
| 4 | Not measured: author names | Author and committer names and emails are not covered by any command in this report |
| 5 | Not measured: text outside git | Releases, issues and comments are not read; section 6 row 1 is the human's statement, not a measurement |
| 6 | Not measured: CI on the pushed tip beyond the checks listed | Only the checks named in section 2.1 row 1 and rows 1-5 of section 1 are recorded; no other CI result on the pushed tip is claimed |
