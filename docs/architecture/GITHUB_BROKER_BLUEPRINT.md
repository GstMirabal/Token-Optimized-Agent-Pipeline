# 🏛️ Blueprint: GITHUB_BROKER
**File**: `docs/architecture/GITHUB_BROKER_BLUEPRINT.md` (RA-06 Option B naming)
**Status**: `DRAFT`
**Sprint of origin**: #060
**Last Audit Sprint**: #060
**Last Audit Date**: 2026-11-22
**Last Audit Commit SHA**: d17af4e

---

arc42-lite (`rules/documentation_standard.md §5`) — Reference only. This document states current facts, verifiably; it never argues for them. Any decision behind this module's shape lives in a linked ADR, not here.

Implementation status: `scripts/github_broker.py`, `scripts/install_broker.py` and `tests/test_github_broker.py` are implemented. `docs/sprints/060-core-pipeline/BROKER_MEASUREMENT.md` records M1-M5 for the Sprint 060 broker; two of its M3 rows are `not measurable`. No measurement exists for the five-operation list or for the `merge_pr` workflow refusal.

## 1. Introduction & Goals
The GitHub broker is a stdio MCP server (`scripts/github_broker.py`, JSON-RPC by lines, Python standard library only) that executes a closed list of five GitHub operations (`push_branch`, `open_pr`, `merge_pr`, `pr_status`, `dependabot_alert`) on behalf of an agent running under the sandbox. It authenticates as a GitHub App: it signs an App JWT with `openssl`, exchanges it for a one-hour installation token, and keeps that token in process memory, passing it only to its `git push` child as an environment variable. A second script (`scripts/install_broker.py`) lets the human install the broker into `~/.config/agents-broker/` from a signed tag or a named `main` commit.

| Goal | Done-criterion |
| :--- | :--- |
| A session under the sandbox pushes a nucleus branch, opens its PR and merges it | No `gh` or `git push` run by the human for those operations |
| Sprint 060 goal (ADR-0025 §1): push `ai-sprint/060`, PR, merge, signed tag `v4.43.0` and Release | Recorded as `BROKER_MEASUREMENT.md` M5 (A-15), with the Sprint 060 broker |

## 2. Context & Scope
| Aspect | Value |
| :--- | :--- |
| **Upstream dependencies** | GitHub REST API (App installation on the nucleus repository only; permissions Contents RW, Pull requests RW, Metadata R, Dependabot alerts R (`ADR-0031`), Workflows RW (`ADR-0035`); no Administration); `openssl` (App JWT signing); `git` (branch push); Claude Code MCP stdio launch (registration scope: section 5); `config/allowed_signers` (signer principal `agents-broker`; read by `scripts/install_broker.py --tag`); `docs/sprints/060-core-pipeline/BROKER_MEASUREMENT.md` M1-M5 |
| **Downstream consumers** | `workflows/deployment_workflow.md` (push, PR, merge; A-11); `agents/devops_agent.md` (GitHub operations through the MCP tools; A-12); `scripts/sync_agents_pin.py` (tag-signature check against `config/allowed_signers`; A-07); `scripts/install.py` (imports `graph_home` from `scripts/install_broker.py`); `scripts/graph_mcp.py` (installed by the same installer; M-04, M-18) |

Out of scope: the human's own setup steps (`docs/guides/GITHUB_BROKER_SETUP_GUIDE.md`, A-09); the closure of `F-055-N1` (ADR-0025 §1, Open finding); tag signing and Release publication (`docs/architecture/RELEASE_BLUEPRINT.md`).

## 3. Building Block View
| Aspect | Value |
| :--- | :--- |
| **Owns** | `scripts/github_broker.py`; `scripts/install_broker.py`; `tests/test_github_broker.py`; `tests/test_install_broker.py`; install location `~/.config/agents-broker/` (human-installed copy of the broker); keys under `~/.config/agents-broker/keys/` (App private key; `tag_signing` SSH key until `v4.45.0` verifies); `docs/sprints/060-core-pipeline/BROKER_MEASUREMENT.md` (instrument) |
| **Must not touch** | `claude/mcp.json` and the project `.mcp.json` (agent-writable; `grep -c agents-broker claude/mcp.json` → `0`); `main` as a push target; `.env` (`RA-09`); any `sandbox.excludedCommands` entry (`RA-19`); any socket or daemon |

Components:

| Component | Path | Role (as designed) | Plan row |
| :--- | :--- | :--- | :--- |
| Broker server | `scripts/github_broker.py` | stdio MCP server; reads JSON-RPC messages line by line; exposes the five operations; applies the D4 and D11 refusals; mints and holds the installation token in memory | A-03; G-11 (Sprint 062) |
| Installer | `scripts/install_broker.py` | Run by the human; with `--tag`, verifies the tag signature, then copies the broker file from `git show <tag>:` into `~/.config/agents-broker/` | A-04 |
| Key store | `~/.config/agents-broker/keys/` | App private key and SSH tag-signing key (section "Data model"); in `sandbox.filesystem.denyRead`; `permissions.deny` `Read`/`Edit`/`Write` on `~/.config/agents-broker/**` and `~/.claude.json` | A-05 (deny lists), A-09 (human key generation) |
| Signer list | `config/allowed_signers` | One line `agents-broker namespaces="git" <public key>`; the public-key value is pasted by the human | A-06 |
| Tag verification | `scripts/sync_agents_pin.py`, `scripts/install_broker.py` | `git verify-tag` against `config/allowed_signers` (`verify_tag` of `scripts/sync_agents_pin.py`, imported by the installer); invalid or missing signature → exit `2` | A-04, A-07 |
| Tests | `tests/test_github_broker.py`, `tests/test_install_broker.py` | One rejection case per operation; case "modified working tree is not installed" | A-03, A-04 |
| Instrument | `BROKER_MEASUREMENT.md` | M1-M5 (see §6) | A-10, A-15 |

Contracts (formal interfaces this module exposes). No `docs/contracts/GITHUB_BROKER_CONTRACT.md` exists and no plan row creates one; the interface is the operation list of ADR-0025 D4, as amended by ADR-0031 and ADR-0040, restated in the table below.

| Interface | Type | Defined in |
| :--- | :--- | :--- |
| `push_branch` | MCP tool (function) | `docs/decisions/ADR-0025-github-app-broker.md` D4 |
| `open_pr` | MCP tool (function) | same, D4 |
| `merge_pr` | MCP tool (function) | same, D4; workflow refusal: `docs/decisions/ADR-0040-release-in-actions.md` D11 |
| `pr_status` | MCP tool (function) | `docs/decisions/ADR-0025-github-app-broker.md` D4 |
| `dependabot_alert` | MCP tool (function); input `number` (positive integer, otherwise `BrokerRefusal`); `GET /repos/{repository}/dependabot/alerts/{number}` with the installation token; returns the response JSON; no write | `docs/decisions/ADR-0031-broker-dependabot-alert-operation.md` D4-add (amends D4) |
| Any other operation | Refused with an error | same, D4 |
| `scripts/install_broker.py --tag vX.Y.Z` | CLI (human-run) | same, D5 |

Withdrawn operations: `push_tag` and `create_release` are not in the broker code (`ADR-0040` D10; commit `94977e29`); the installed copy keeps both until the human reinstalls the broker (`ADR-0040` D12).

Operation refusals (D4; D11 for `merge_pr`):

| Operation | Allowed when | Refused when |
| :--- | :--- | :--- |
| `push_branch` | Branch matches `ai-sprint/*`, `hotfix/*` or `deploy-notes/*`; the `origin` remote of the broker's working directory is the configured repository (`H-010`); every root commit of the branch tip is listed in `root_commits` of `config.json` (non-empty list of 40-hex SHAs; Sprint 061 G-14, `373c52a`) | Target is `main`; any `--force`; any other branch pattern; `origin` is another repository, absent, or the directory is not a git repository; `root_commits` missing, empty or malformed; a root commit of the tip not in `root_commits`; the root commits cannot be listed |
| `open_pr` | Listed in D4 with no further condition stated | Not stated in D4 beyond the closed operation list |
| `merge_pr` | Head matches `ai-sprint/*` or `hotfix/*`; base is `main`; the 3 required checks are in `success`; the tree SHA of `.github/workflows` at the PR head equals the one at the tip of `main` (D11) | `merge_method` is not `merge`, `squash` or `rebase`; any other head or base; the head SHA is not 40-hex; `required_checks` not configured; any required check not in `success`; the two `.github/workflows` tree SHAs differ; either one cannot be read. The merge sends the checked head SHA, so GitHub rejects a head that changed afterwards |
| `pr_status` | Listed in D4 with no further condition stated | Not stated in D4 beyond the closed operation list |
| `dependabot_alert` | `number` is a positive integer; read-only, no write (`ADR-0031`) | `number` is not a positive integer (`BrokerRefusal`) |

Declared limits of the D11 refusal (`ADR-0040` section 2.5):

| Limit | Fact |
| :--- | :--- |
| Kind of barrier | Installed broker code, not a GitHub permission: the App holds `Workflows` (`ADR-0035`) |
| Start | When the human reinstalls the broker (D12); for the Sprint 062 PR the human merge is procedure only |
| Condition | No `git` of the broker runs in the repository of the working directory (`H-011`) |
| Other credentials | Other human credentials on the machine are not enumerated |

Data model (summary only):
- Installation token: GitHub App installation token valid 1 hour; minted by the broker; held in process memory, and passed to one child, `git push`, as an environment variable (`Broker.token_env`); never written to a file, an argument vector or MCP output.
- App JWT: signed by the broker with `openssl` using the App private key from `keys/`; used only to obtain the installation token.
- Tag-signing key: dedicated ed25519 SSH key, generated by the human; signer principal `agents-broker`. The broker code does not use it. The local file `~/.config/agents-broker/keys/tag_signing` stays until `v4.45.0` verifies, because the installed copy needs it (`ADR-0040` D8, D12); after the human deletes it, the key exists only as a secret of the environment `release`. Signing and publication: `docs/architecture/RELEASE_BLUEPRINT.md`.
- `git` children: every `git` the broker starts runs with `GIT_DIR` under the broker home and without system, global or inherited `GIT_*` configuration (`isolated_git_env` and `Broker.private_repo` in `scripts/github_broker.py`). From the working directory's repository the broker reads only data: the `origin` URL, the branch tip and the object store (`H-011`).
- Broker `config.json`: `app_id`, `installation_id`, `repository`, `required_checks` and `root_commits`; `root_commits` is read by `push_branch` only (`scripts/github_broker.py`, `Broker._assert_roots_known`).
- Install source: a signed tag `vX.Y.Z` (read with `git show <tag>:`) or, for the first bootstrap or a fix on `main` that has no signed tag yet, a `main` commit the human names.

## 4. Runtime View
Flow 1 — Operation call:

1. Claude Code launches `scripts/github_broker.py` over stdio from the registration of section 5 (no socket exists).
2. The agent calls an MCP tool; the broker reads the JSON-RPC message from one line.
3. The broker checks the operation against the closed list; any other operation returns an error.
4. The broker applies the refusals that need no GitHub data (arguments, `force`, branch pattern, `origin`, branch tip, root commits, `merge_method`, `number`); such a refusal returns an error and performs no GitHub call.
5. The broker signs an App JWT with `openssl`, obtains the installation token and keeps it in memory.
6. The broker performs the GitHub operation. For `merge_pr`, it first reads the pull request, the check runs, the tip of `main` and the `.github/workflows` trees; it then refuses, or merges with the checked head SHA.
7. The broker returns the result to the agent; the token is not part of the response.

Flow 2 — Human installation from a signed tag:

1. In a fresh clone that the sandbox cannot write (`docs/guides/GITHUB_BROKER_SETUP_GUIDE.md` section 3.5), the human runs `python3 scripts/install_broker.py --tag vX.Y.Z`.
2. The installer verifies the tag signature against `config/allowed_signers`.
3. The installer copies `scripts/github_broker.py` from `git show <tag>:`, never from the working tree, into `~/.config/agents-broker/`.
4. From the root of the nucleus checkout, never from the clone of step 1, the human runs `claude mcp remove agents-broker -s user`, then registers the server with `claude mcp add --scope local` (`ADR-0040` section 2.4).

Flow 3 — First bootstrap, or a fix on `main` with no signed tag: as Flow 2, with `python3 scripts/install_broker.py --commit <40-hex SHA>` of an ancestor of the local `main` ref; no tag signature is verified.

## 5. Crosscutting Concepts
| Concept | Rule (as designed) |
| :--- | :--- |
| Error handling | Operations outside the closed list and every D4 and D11 refusal return an error; there is no fallback to `gh` run by the human (Sprint 060 Plan Abort criterion 1) |
| Auth boundary | Claude Code spawns the broker over stdio; the broker has no listening socket, so no caller authentication is designed (ADR-0025 D1) |
| Secret handling | The installation token stays in the broker process and in the environment of its `git push` child; local keys are under `~/.config/agents-broker/keys/`; the agent never reads or generates them (`RA-09`, RV-15) |
| Install provenance | The installer runs from a fresh clone that the sandbox cannot write and reads a signed tag or a human-named `main` commit via `git show`, so no agent-writable content is executed (`RA-19` (3), `H-011`) |
| Registration scope | In the nucleus: local scope, `claude mcp add --scope local` from the root of the nucleus checkout, after `claude mcp remove agents-broker -s user` (`ADR-0040` section 2.4). Until the human reinstalls the broker, the registration is at user scope; the human runs both commands at that reinstallation (D12). Project `.mcp.json` and `claude/mcp.json` never carry the server (`F-055-N1`) |
| Dependencies | Python standard library, `openssl`, `git`; no third-party package |
| Claim limit | The measurements M1-M5 cover only the paths and probes they enumerate (`ADR-0041` U2) |

## 6. Non-negotiable Constraints
| Constraint | Verification |
| :--- | :--- |
| The installation token reaches only the broker process and its `git push` child | `BROKER_MEASUREMENT.md` M3: environment of sandbox processes, files under `~/.config/agents-broker/`, MCP output to the transcript and `ps` → 0 findings; claim limited to that set |
| The broker is not registered in agent-writable files | `grep -c agents-broker claude/mcp.json` → `0` |
| Keys are unreadable and uneditable from the sandbox | `BROKER_MEASUREMENT.md` M1 (exit codes only, no content printed) and M2 (installed broker not editable): `cat`, `Read`, `Edit` from the sandbox → denied |
| Only the five operations run, with the D4 and D11 refusals | `pytest tests/test_github_broker.py` → exit `0`; `BROKER_MEASUREMENT.md` M4 records live D4 refusals of the Sprint 060 broker |
| `merge_pr` refuses a PR whose `.github/workflows` tree differs from that of `main`, or when either tree cannot be read (limits: section 3) | `pytest tests/test_github_broker.py` → exit `0`, including a changed tree and an unreadable tree |
| `main` is never a push target and `--force` is never used | `pytest tests/test_github_broker.py` → exit `0` (`push_branch` rejection case) |
| Installation never uses the working tree | `pytest tests/test_install_broker.py` → exit `0`, including "modified working tree is not installed" |
| A tag without a valid signature is rejected by `scripts/sync_agents_pin.py` and by `scripts/install_broker.py --tag` | `pytest tests/test_sync_agents_pin.py tests/test_install_broker.py` → exit `0` with an unsigned-tag case |
| `config/allowed_signers` holds the signer line | `grep -c "^agents-broker namespaces=\"git\"" config/allowed_signers` → `1` |
| The App holds no Administration permission | Human setup step (A-09); permissions Contents RW, Pull requests RW, Metadata R, Dependabot alerts R (`ADR-0031`), Workflows RW (`ADR-0035`) |
| Push, PR and merge of the nucleus are executed by the agent through the broker | `BROKER_MEASUREMENT.md` M5 with the GitHub ID of each operation (A-15; Sprint 060 broker) |
| If any of M1-M5 fails, execution stops and the sprint returns to Phase 1 | Sprint 060 Plan Abort criterion 1 |

## 7. Decisions
This module's ADR log — link, don't restate:
- `docs/decisions/ADR-0025-github-app-broker.md`: GitHub App broker as an MCP stdio server (D1), registration (D2), key store (D3), operation list (D4), signed install from `git show <tag>:` (D5), tag-signature verification and the dedicated signing key (D6).
- `docs/decisions/ADR-0019-sandbox-regime.md`: sandbox regime; its D2 (`gh`) and D6 (GitHub credential) are superseded by ADR-0025; every other part is unchanged.
- `docs/decisions/ADR-0031-broker-dependabot-alert-operation.md`: `dependabot_alert` operation and `Dependabot alerts` permission.
- `docs/decisions/ADR-0035-broker-workflows-permission.md`: `Workflows` permission of the App.
- `docs/decisions/ADR-0040-release-in-actions.md`: signed release in GitHub Actions; five broker operations, `merge_pr` workflow refusal, local-scope registration; amends ADR-0025 and ADR-0035.

## 8. Glossary
| Term | Meaning in this module |
| :--- | :--- |
| Broker | `scripts/github_broker.py` running as a stdio MCP server; the only holder of the installation token |
| GitHub App | The App installed on the nucleus repository only; source of the installation token |
| App JWT | Short-lived token signed with the App private key by `openssl`; exchanged for the installation token |
| Installation token | GitHub token valid 1 hour; kept in broker process memory and in the environment of its `git push` child |
| Key store | `~/.config/agents-broker/keys/` |
| Installed copy | The broker file under `~/.config/agents-broker/`; it changes only when the human reinstalls it |
| Local scope | `claude mcp add --scope local` registration, run from the root of the nucleus checkout |
| Bootstrap | First install, from a `main` commit the human names with `--commit` |
| `allowed_signers` | `config/allowed_signers`; signer list for `git verify-tag`; principal `agents-broker` |
| M1-M5 | Measurements in `BROKER_MEASUREMENT.md` (Sprint 060): M1 keys unreadable, M2 installed broker not editable, M3 no token reachable in the enumerated set, M4 D4 refusals live, M5 the deployment operations (push, PR, merge, signed tag, Release) |
| `F-055-N1` | Open finding: entry points outside the sandbox writable by the agent; not closed by this module |

---
*A module without a ratified Blueprint cannot enter Execution (agents.md §0). C4 Level 3 (Component diagram) required here if this module qualifies per `rules/documentation_standard.md §2.1` — see `**C4 Level Override**` for a manually-justified exception. This module declares no `**C4 Level Override**`; the component list in §3 is a table, not a diagram.*
