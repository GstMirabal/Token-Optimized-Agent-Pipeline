# Release Measurement (Sprint 062)

Purpose: measurement record of unit P-02 of `IMPLEMENTATION_PLAN.md`, the input of abort criterion 1 and the check of D7. All reads are dated 2026-12-22: session 145, except the App reads and the earlier A1 read, which are of session 144. `{owner}` and `{repo}` stand for this repository.

Source terms: **human** = run or stated by the human; **agent GET** = anonymous GET run by the agent. **session 144** = read by the agent in the GitHub settings pages, in the human's browser, and reported in the chat of that session at 05:51 UTC; no document recorded it before this file.

## Results

| Row | Condition | Result |
| :--- | :--- | :--- |
| A1 | The ruleset `version-tags-create` offers a deploy key as bypass actor, and the repository has no other write deploy key | PASS |
| A2 | The environment `release` admits a required reviewer, a restriction to `main` and self-approval | PASS, configuration only |

## A1: ruleset bypass actor and deploy keys

| Read | Command or action | Source | Observed |
| :--- | :--- | :--- | :--- |
| Ruleset, before any change | GET `/repos/{owner}/{repo}/rulesets` | agent GET | Lists `version-tags-create` (id 29565367, target `tag`, enforcement `active`). This read does not show `bypass_actors` |
| Ruleset bypass list | Web: settings page of `version-tags-create` | session 144 | "Deploy keys" is offered; the broker App is the only bypass actor; the repository has no deploy key |
| Deploy keys | `gh api repos/{owner}/{repo}/keys --jq 'length, (.[] \| {id, title, read_only})'` | human, own terminal | Printed `0`: no deploy key exists |
| Bypass actor offered | Web: "Add bypass" list of `version-tags-create` | human statement | The list offers "Deploy keys". Nothing was added or saved |

Not measured: a tag push with a deploy key as bypass actor. No key exists; G-16 is the plan unit that generates it.

## A2: environment `release`

| Step | Command | Source | Observed |
| :--- | :--- | :--- | :--- |
| State before | GET `/repos/{owner}/{repo}/environments` | agent GET | `total_count` 0 |
| Create | `gh api -X PUT .../environments/release` with `wait_timer` 0, `prevent_self_review` false, `reviewers` = the owner account, `deployment_branch_policy` custom | human | Environment created |
| Restrict branch | `gh api -X POST .../environments/release/deployment-branch-policies -f name=main -f type=branch` | human | Policy created |
| Read back, protection rules | Anonymous GET of the environment | agent GET | `required_reviewers` with the owner as the only reviewer and `prevent_self_review: false`; `branch_policy` |
| Read back, branch policies | GET `.../environments/release/deployment-branch-policies` | agent GET | `total_count` 1: `main`, type `branch`. The first read after the POST returned 0 and a read 75 s later returned 1; the response carries `cache-control: public, max-age=60` |
| Secrets | None set at creation | human creation commands above | The environment holds no secret as created |
| Workflow references | `git ls-files .github`, then a full read of the two files under `.github/workflows/` (`ci.yml`, `host-finding-intake.yml`) | author of this file | No job has an `environment:` key |

Not measured: a deployment waiting for approval, and self-approval in practice. No workflow uses the environment.

## Open point for G-16 (proposed, not decided)

| Item | Value |
| :--- | :--- |
| Observed | `can_admins_bypass` is `true`, the value GitHub set at creation |
| Effect | While it is `true`, an administrator can skip the approval |
| Plan coverage | `IMPLEMENTATION_PLAN.md` does not mention the setting |
| Proposal | G-16 states whether the human sets it to `false` |

## App reads behind the re-plan

Row P-02 asks for the reads of 2026-12-22 that show where each App is installed and with which permissions.

| Item | What the record states | Source |
| :--- | :--- | :--- |
| Broker App, installation and permissions | Installed only on this repository. Read: Dependabot alerts. Read and write: code, pull requests, workflows | session 144 |
| Host App of the official MCP, installation and permissions | Installed only on one host repository, not on this one. Read: Actions. Read and write: code, pull requests | session 144 |
| Broker App, plan text | It holds `Workflows` (`ADR-0035`), to push branches | `IMPLEMENTATION_PLAN.md` D11 |
| Host App, plan text | Moving pull request, status and merge to the MCP needs a new App, or the extension of a host's App to this repository | `IMPLEMENTATION_PLAN.md` D10, rejected alternative |
| Re-plan decision | The nucleus keeps the broker for push, pull request, status and merge; no new GitHub App and no MCP registration in the nucleus | `task_scope.md`, "Human decision" of 2026-12-22 before Round 7; commit `e7ab7a86` (subject line) |

## Consequence

Abort criterion 1 of `IMPLEMENTATION_PLAN.md` is not met (A1 and A2 are `PASS`), so it does not hold G-08, G-09, G-14 or G-16.
