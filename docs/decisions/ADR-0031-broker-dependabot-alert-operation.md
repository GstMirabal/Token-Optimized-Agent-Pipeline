# 📜 ADR-0031: Broker `dependabot_alert` operation (read-only Dependabot alert read, `Dependabot alerts` App permission)
**Status**: `Accepted`
**Date**: 2026-11-30
**Sprint**: 060
**Owner**: `principal_agent`
**Writer**: `doc_orchestrator`
**Amends**: `ADR-0025` (`docs/decisions/ADR-0025-github-app-broker.md`) on one item only: decision D4 of its section 2.1, by adding the operation `dependabot_alert` to the closed operation list and the App repository permission `Dependabot alerts` = Read-only. ADR-0025 stays `Accepted` and is not edited beyond the line `Amended by ADR-0031` in its D4 row; every part of it not named here is unchanged.
**Triggers**: 3 (`rules/documentation_standard.md §3.1`): the App repository permission and the broker operation list are a credential and security boundary. Trigger 3 alone requires the full MADR format of sections 4 and 5 (`rules/documentation_standard.md §3.2`).

---

## 1. Context

Abbreviations: plan = `docs/sprints/060-core-pipeline/IMPLEMENTATION_PLAN.md` (decision D21; units L-06 to L-11); log = `docs/sprints/060-core-pipeline/SPRINT_LOG.md` (entry `KI-060-35`). The facts below are quoted from those two sources; none was re-measured for this ADR.

| Item | Fact | Source |
| :--- | :--- | :--- |
| Unit L-06 | Unit L-06 closes on the message of Dependabot alert #28 | Plan D21; log `KI-060-35` |
| No instrument reads alerts | No instrument of the session reads a Dependabot alert (measured in session 115, 2026-11-30) | Plan D21; log `KI-060-35` |
| Broker operations | `scripts/github_broker.py` lines 10-11 list six operations (`push_branch`, `open_pr`, `merge_pr`, `push_tag`, `create_release`, `pr_status`); none reads alerts | Plan D21; log `KI-060-35` |
| `gh` under the sandbox | `gh` does not run under the sandbox: `~/.config/gh` is in `denyRead` | Plan D21; log `KI-060-35` |
| Human running `gh api` | The main session asked the human to run `gh api` for the message; the human refused, because the broker exists so that the human does not run GitHub commands | Log `KI-060-35` |
| Delivery path | A broker operation added on `ai-sprint/060` reaches `~/.config/agents-broker/` only from a signed tag or a commit on `main` (`scripts/install_broker.py`, the contract of A-09), so not before the 060 deployment | Plan D21; log `KI-060-35` |
| Not measured | Whether the REST response of `GET /repos/{repo}/dependabot/alerts/{number}` carries the message that L-06 reads is not measured: `docs.github.com` is refused by the sandbox | Plan D21; log `KI-060-35` |

## 2. Decision

Human decision of 2026-11-30 (`KI-060-35`, option A: "the broker must be able to measure it").

### 2.1 Decision text

| ID | Decision | Rejected alternative and why | Check |
| :--- | :--- | :--- | :--- |
| D4-add | Add to the closed list of `ADR-0025` D4 the read-only operation `dependabot_alert(number)`: `GET /repos/{repository}/dependabot/alerts/{number}` with the installation token; it returns the response JSON; it performs no write. Any other operation stays an error | A second read path outside the broker: the broker is the only GitHub path under the sandbox (`ADR-0025` D1) | `grep -c 'def dependabot_alert' scripts/github_broker.py` → `1`; `python3 -m pytest tests/test_github_broker.py -q` → exit `0` (unit L-08) |
| Permission | The App repository permission `Dependabot alerts` = Read-only is added to the permissions of `ADR-0025` D4 (Contents RW, Pull requests RW, Metadata R). The human sets it; the agent does not | The agent changing the App: the App is configured by the human only (`ADR-0025` section 3, A-09) | `grep -c 'Dependabot alerts' docs/guides/GITHUB_BROKER_SETUP_GUIDE.md` → at least `2` (unit L-11) |

### 2.2 Limit of this decision

| Statement | Basis |
| :--- | :--- |
| Whether the response of the endpoint carries the message that L-06 reads is not measured | Section 1, row "Not measured" |
| L-06 moves to Sprint 061 and rewrites its criterion over the fields of the response; if the response carries no such message, L-06 closes as not measurable with that criterion | Plan D21; log `KI-060-35` |

## 3. Consequences

| Consequence | Unit | Evidence or done-criterion |
| :--- | :--- | :--- |
| The broker has the MCP operation `dependabot_alert(number)` (a `number` that is not a positive integer is refused) and the exact-set test of the D4 list gains it | L-08 | `grep -c 'def dependabot_alert' scripts/github_broker.py` → `1`; `python3 -m pytest tests/test_github_broker.py -q` → exit `0` |
| The Blueprint lists the operation and the permission, citing this ADR | L-09 | `grep -c 'dependabot_alert' docs/architecture/GITHUB_BROKER_BLUEPRINT.md` → at least `3` |
| `mcp__agents-broker__dependabot_alert` is in `permissions.allow` of `claude/settings.hooks.json` | L-10 | `grep -c 'mcp__agents-broker__dependabot_alert' claude/settings.hooks.json` → `1`; `python3 -m pytest tests/test_template_sandbox.py -q` → exit `0` |
| The setup guide names the permission `Dependabot alerts` = Read-only for the human | L-11 | `grep -c 'Dependabot alerts' docs/guides/GITHUB_BROKER_SETUP_GUIDE.md` → at least `2` |
| L-06 moves to Sprint 061, after the 060 deployment installs the broker with L-08 | Sprint 061 (L-06) | The operation reaches `~/.config/agents-broker/` only from a signed tag or a `main` commit (`scripts/install_broker.py`) |

Negative consequences:

| Consequence | Source |
| :--- | :--- |
| The closed operation list of `ADR-0025` D4 grows from six to seven operations, and the App gains one repository permission | Section 2.1 |
| L-06 cannot close inside Sprint 060 | Section 1, row "Delivery path" |
| The human must set the App permission and accept the permission request on the installation before the operation can return data | Section 2.1, row "Permission" |
| The response content is not measured; L-06 may close as not measurable | Section 2.2 |

## 4. Deciders

| Role | Who | Part |
| :--- | :--- | :--- |
| Human | The repository owner | The decision of 2026-11-30 (`KI-060-35`, option A) and the setting of the App permission |
| `principal_agent` | Owner | Plan D21 |
| `doc_orchestrator` | Writer | This document |

## 5. Considered Options

| Option | Pros | Cons |
| :--- | :--- | :--- |
| **Option A: add the read-only `dependabot_alert` operation and the `Dependabot alerts` Read-only permission to the broker (chosen)** | The broker measures the alert without the human running GitHub commands; no write capability is added | L-06 waits for the 060 deployment; the human sets one permission; the response content is not measured |
| Option B: an `RA-03` hotfix that carries the operation to `main` inside Sprint 060 (the H-009 route) | The operation would reach `~/.config/agents-broker/` inside 060 | Far more expensive than option A |
| The human runs `gh api` for the message | No broker change | Rejected by the human: the broker exists so that the human does not run GitHub commands |

---
*Immutable once Accepted — a changed decision gets a new ADR that supersedes this one, never an in-place edit (`rules/documentation_standard.md §3`). File lives at `docs/decisions/ADR-0031-broker-dependabot-alert-operation.md`.*
