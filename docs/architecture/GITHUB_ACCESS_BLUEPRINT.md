# 🏛️ Blueprint: GITHUB_ACCESS
**File**: `docs/architecture/GITHUB_ACCESS_BLUEPRINT.md` (RA-06 Option B naming)
**Status**: `DRAFT`
**Sprint of origin**: #061
**Last Audit Sprint**: #061
**Last Audit Date**: 2026-12-21
**Last Audit Commit SHA**: 8bfdfb3d

---

arc42-lite (`rules/documentation_standard.md §5`) — Reference only. This document states current facts, verifiably; it never argues for them. Any decision behind this module's shape lives in a linked ADR, not here.

Status of the files in the Sprint 061 file index (end of document): every one exists at Sprint 061 closeout (`git ls-files` lists each); the commit that landed it is named next to it (units G-02..G-16, Sprint 061 `IMPLEMENTATION_PLAN.md`). Changes of Sprint 062 are marked `Sprint 062`; its unit ids are separate from the Sprint 061 ids of the same number. Measured facts cite `docs/sprints/061-core-pipeline/GITHUB_ACCESS_MEASUREMENT.md`.

## 1. Introduction & Goals
This module gives a host project access to GitHub (read files, pull requests, workflow logs, merge) through the official `github/github-mcp-server` binary, pinned to the version in `config/github_mcp.json` and verified by sha256, installed in `~/.config/agents-github/` and registered per project with `claude mcp add --scope local`. The user chooses one of two modes: `app` (recommended) or `builtin`. In a host the branch push is a human step: the agent prepares `git push origin <branch>` and the human runs it outside the sandbox (D3). The neighbouring module `GITHUB_BROKER` (`docs/architecture/GITHUB_BROKER_BLUEPRINT.md`) is nucleus-only, with no end date (`ADR-0040` D10).

## 2. Context & Scope
| Aspect | Value |
| :--- | :--- |
| **Upstream dependencies** | Release archive and `github-mcp-server_<v>_checksums.txt` of `github/github-mcp-server`, at the version pinned in `config/github_mcp.json`; the `claude` CLI (`claude mcp add`); the user's GitHub account and, in mode `app`, the user's own GitHub App; `claude/settings.hooks.json` template installed by `scripts/install.py` |
| **Downstream consumers** | Host sessions (devops operations, `workflows/deployment_workflow.md` host branch); `agents/devops_agent.md`; `workflows/repository_hardening_workflow.md` (posture check invoker) |
| **Out of scope** | The broker (`scripts/github_broker.py`) as the host path; applying rulesets (needs `Administration`, human step in the web UI) |

### 2.1 Modes
| Mode | Who it is for | Reach | Secret | Registration condition |
| :--- | :--- | :--- | :--- | :--- |
| `app` (recommended) | A user who creates their own GitHub App from the pre-filled link (R1) | Only repositories where the App is installed (M1 PASS: a private repository without the App returns 404) | App client secret in the local registration environment variable `GITHUB_OAUTH_CLIENT_SECRET`; never the private key | `--mode app --client-id <id>` and the secret from the environment or `getpass` |
| `builtin` | A user who accepts every repository of the account | Every repository of the user (M3 PASS: the token read a private repository without the App) | None | `--mode builtin --accept-all-repositories` only; without that flag the installer prints the measured reach and exits `2` |

The framework creates no App; it offers the link. No mode is a default: `--mode` absent exits `2`.

## 3. Building Block View
| Aspect | Value |
| :--- | :--- |
| **Owns** | `config/github_mcp.json` (G-03, `f530f05`); `scripts/install_github_mcp.py` and `tests/test_install_github_mcp.py` (G-04, `cf90dfa`); GitHub-MCP entries of `claude/settings.hooks.json` (G-05, `fc0acef`); `scripts/check_github_posture.py` and `tests/test_check_github_posture.py` (G-06, `42381db`); `docs/guides/GITHUB_ACCESS_GUIDE.md` (G-13, `c947e63`); `~/.config/agents-github/` on the user machine |
| **Must not touch** | `scripts/github_broker.py` except unit G-14 of Sprint 061; the host `.claude/settings.json` (written only by `scripts/install.py`, `§3 federation`); `.env` files (`RA-09`); the GitHub App private key (never requested) |

Components:

| Component | Path | Unit and commit | Responsibility |
| :--- | :--- | :--- | :--- |
| Config | `config/github_mcp.json` | G-03 `f530f05` | Pinned version, sha256 of the checksums file, tool allowlist `tools`, `--toolsets` argument including `governance` and `actions`, lockdown repositories, install directory, `modes` `app` and `builtin` with their arguments |
| Installer | `scripts/install_github_mcp.py` | G-04 `cf90dfa` | Download, sha256 verification, install in `~/.config/agents-github/`, registration with `claude mcp add --scope local` |
| Template denies | `claude/settings.hooks.json` | G-05 `fc0acef` | `denyWrite` and `permissions.deny` `Edit`/`Write` of `~/.config/agents-github`; `permissions.deny` of MCP tools that write files or rulesets |
| Posture check | `scripts/check_github_posture.py` | G-06 `42381db`; Sprint 062 G-23 `49cf6b6f` | Read-only check of `main` and tag rules and of `bypass_actors`, with named actors admitted on creation-only tag rulesets (section 4) |
| Guide | `docs/guides/GITHUB_ACCESS_GUIDE.md` | G-13 `c947e63` | Per-OS human steps; `invoked_by` target of the installer (`RA-16`) |
| Broker patch | `scripts/github_broker.py` | G-14 `373c52a` | Active because M2 failed: `push_branch` requires every root commit of the tip to be in `root_commits` of the destination |

Contracts (formal interfaces this module exposes):

| Interface | Type | Defined in |
| :--- | :--- | :--- |
| `install_github_mcp.py --mode {app,builtin} [--client-id <id>] [--accept-all-repositories]` | CLI | `scripts/install_github_mcp.py` (G-04, `cf90dfa`) |
| `check_github_posture.py --rulesets-json <file> [--creation-bypass-actor <actor>]... \| --rulesets-error <file> [--accepted-risk-adr <path>]` (`<actor>`: section 4) | CLI, exit `0` or `2` | `scripts/check_github_posture.py` (G-06, `42381db`; Sprint 062 G-23, `49cf6b6f`) |
| `config/github_mcp.json` keys `version`, `checksums_sha256`, `tools`, `toolsets`, `lockdown_repositories`, `install_dir`, `modes` | JSON file | `config/github_mcp.json` (G-03, `f530f05`) |

No `docs/contracts/GITHUB_ACCESS_CONTRACT.md` exists; the three interfaces above are defined in their own files.

Data model (summary only):
- Pinned release: the version and the sha256 of its checksums file, both stored in `config/github_mcp.json`.
- Tool allowlist: names passed to `--tools`; excludes `push_files`, `delete_file`, `create_repository`. Includes `repository_ruleset_read` (D6) and `get_job_logs` (D14).
- Mode record: per mode, the arguments given to `claude mcp add`.
- Local registration: entry `github` in `~/.claude.json` (scope `Local config`), holding the client secret in mode `app`.

## 4. Runtime View
Install and registration (human runs the script, `RA-09`):

1. The human creates the App from the pre-filled link (`app`) or skips this step (`builtin`); `docs/guides/GITHUB_ACCESS_GUIDE.md` (G-13, `c947e63`) lists the steps.
2. `install_github_mcp.py` downloads the archive and the checksums file; it exits `2` if the sha256 differs from `config/github_mcp.json`, without installing.
3. The script installs the binary in `~/.config/agents-github/`.
4. The script runs `claude mcp add --scope local github ...` with `--tools`, `--toolsets`, and, in mode `app`, `-e GITHUB_OAUTH_CLIENT_SECRET=<value>` in the argv of the child process.
5. The user restarts the session and authorizes in the browser; the token stays in server memory.

Push, pull request and merge from a host:

1. The branch push is a human step outside the sandbox (D3, `ADR-0038`): the agent prepares `git push origin <branch>` and the human runs it in their terminal, once per pull request. M2 FAILED in a host sandbox (no credential: `could not read Username`), so unit G-14 (`373c52a`) is active in the nucleus broker; the host push path is re-measured at acceptance (abort criterion 3).
2. Pull request, status and merge go through the MCP server of the project.
3. A failing job of a host is read with `get_job_logs` (L1 PASS, measured in the nucleus in Sprint 061, D14); a failing nucleus check is diagnosed without this server (`workflows/deployment_workflow.md` `pr_flow`, `KI-062-25`).

Posture check:

1. A host session reads rulesets with `repository_ruleset_read` method `get` (toolset `governance`) and saves the JSON. In the nucleus, without this server, the human saves it with `gh api` (`workflows/repository_hardening_workflow.md`, Phase 9, block of step (5)).
2. `check_github_posture.py --rulesets-json <file>` exits `2` when a rule of `main` or of tags is absent from the active rulesets, or when the `bypass_actors` of any ruleset in the file is `null`, absent, or not the list admitted by the table below.
3. On a private repository of a GitHub Free account the API answers `403`; the error saved with `--rulesets-error <file>` exits `2` naming the plan as the cause, unless `--accepted-risk-adr <path>` names an existing file containing `rulesets`, then exit `0` with a warning.

Named bypass actors (Sprint 062, G-23 `49cf6b6f`; `ADR-0040`, amending `ADR-0038` D6). A creation-only tag ruleset is a tag ruleset whose every rule is `creation`.

| Aspect | Behaviour |
| :--- | :--- |
| Option | `--creation-bypass-actor <DeployKey\|Integration:<actor_id>>`, repeatable, valid only with `--rulesets-json` (with `--rulesets-error`: exit `2`) |
| Option absent | Any non-empty `bypass_actors` exits `2` |
| Creation-only tag ruleset, option given | `bypass_actors` lists exactly the named actors, each with `bypass_mode` `always`; `DeployKey` matches any deploy key of the repository |
| Every other ruleset, option given | `bypass_actors` is empty |
| Required rulesets, option given | An active creation-only tag ruleset exists, and another active tag ruleset holds a rule and is not creation-only |
| Limit | The check does not read `conditions.ref_name`; the human reads the pattern (`workflows/repository_hardening_workflow.md`, Phase 10 step (9)) |

Nucleus: this module's server is not part of the nucleus path (`ADR-0040`, amending `ADR-0038` D14). The broker (`docs/architecture/GITHUB_BROKER_BLUEPRINT.md`) runs push, PR, status, merge and the Dependabot alert read; the human merges on the web a pull request that changes `.github/workflows/`; the signed tag and the Release come from `.github/workflows/release.yml`. The human removed the Sprint 061 registration of the nucleus checkout on 2026-12-24 (`claude mcp remove github -s local`).

## 5. Crosscutting Concepts
| Concept | Statement |
| :--- | :--- |
| Exposure reduction, not a boundary | The template denies and the `~/.claude.json` read-denies reduce exposure. The MCP server runs outside the sandbox (`F-055-N1`, recorded as unclosed); no boundary is claimed (`RA-19`) |
| Lockdown | `--lockdown-mode` is a server-wide content filter, not a limit; `lockdown_repositories` in `config/github_mcp.json` names the public nucleus repository, and the installer passes the flag to every registration while that list is not empty |
| Measured vectors | Secret-read vectors, write vectors and settings reads are recorded as measured results in the measurement file; no vector is claimed that is not listed there |
| Fail closed | Installer and posture check exit `2` with the cause named on every unsupported input (`fail_closed_claims`) |
| Genericization | Documents, tests and the measurement file carry no host repository name, owner, remote URL, App name or Client ID (`RA-15`) |

## 6. Non-negotiable Constraints
| Constraint | Verification |
| :--- | :--- |
| Binary version pinned and sha256 verified before install | `venv_skillopt/bin/python -m pytest -q tests/test_install_github_mcp.py` exits `0` (G-04, `cf90dfa`) |
| Allowlist contains neither `push_files` nor `delete_file` | `python3 -I -c "import json;t=json.load(open('config/github_mcp.json'))['tools'];print('push_files' in t, 'delete_file' in t)"` prints `False False` (G-03, `f530f05`) |
| No default mode; `--mode` absent exits `2`; `builtin` without `--accept-all-repositories` registers nothing and exits `2` | `tests/test_install_github_mcp.py` (G-04, `cf90dfa`) |
| Client secret never a script argument; never written to disk by the installer | `tests/test_install_github_mcp.py` (G-04, `cf90dfa`) |
| Template denies Write and Edit on `~/.config/agents-github/` (G-01 measured both open on template `v4.43.0`; Bash closed) | `rg -n "agents-github" claude/settings.hooks.json` exits `0`; in a host with the new template Write and Edit return a literal rejection (G-05 done criterion; otherwise measured at acceptance) |
| Posture check exits `2` on a missing `main` or tag rule, `bypass_actors` not admitted (section 4, posture check), `403` plan error without a valid accepted-risk ADR, or any unparsable or missing input | `venv_skillopt/bin/python -m pytest -q tests/test_check_github_posture.py` exits `0` (G-06, `42381db`; Sprint 062 G-23, `49cf6b6f`) |
| `delete_branch_on_merge` is not checked by any script (no tool of the server pinned in `config/github_mcp.json` names this setting in its schema, measured 2026-12-27) | Human web step in `workflows/repository_hardening_workflow.md` (G-07) |

### 6.1 Measured vectors (Sprint 061, 2026-12-17)
| Measurement | Verdict | Consequence for this module |
| :--- | :--- | :--- |
| M1 | PASS | App token reads the host repository; a private repository without the App returns 404; no enumerated vector returned the client secret to the host agent. `F-055-N1` stays unclosed |
| M2 | FAIL | No credential in a host sandbox push (`git credential fill`: 0 password lines in the sandbox, 1 outside); G-14 activates (D3) |
| M3 | PASS | `builtin` token reads a private repository without the App; reach is every repository of the user, printed before registration |
| R1 | PASS | 12 of 12 link parameters applied; an unreplaced placeholder in the name creates an App with that literal name |
| L1 | PASS | `get_job_logs` returned a failed job log in the nucleus |
| D6 | PARTIAL | `bypass_actors` readable with the App token; `delete_branch_on_merge` not exposed; rulesets give `403` on private Free repositories; `governance` toolset is outside the default set |
| Write vectors on `~/.config/agents-github/` | OPEN on template `v4.43.0` | Write and Edit open, Bash closed; G-05 closes them |

Secret-read vectors still open or unmeasurable: the client secret travels in the argv of the `claude mcp add` child process, and the server process runs outside the sandbox (`F-055-N1`). Both are recorded; neither is claimed closed.

## 7. Decisions
- `docs/decisions/ADR-0038-github-access.md` (G-08, `0829d43`; G-15, `a5c4131`): D2-D7 and D14, both modes and why `app` is recommended; amends `ADR-0025` (hosts) and `ADR-0019` D2.
- `docs/decisions/ADR-0040-release-in-actions.md` (Sprint 062): amends `ADR-0038` D6 (named bypass actors in the posture check), D7 (the broker stays in the nucleus with no retirement date; `release.yml` signs and publishes) and D14 (the nucleus registration is withdrawn).
- `docs/decisions/ADR-0025-github-app-broker.md`: the broker this module replaces for hosts.
- `docs/decisions/ADR-0019-sandbox-regime.md`: sandbox regime and `RA-09` basis.

## 8. Glossary
| Term | Meaning in this module |
| :--- | :--- |
| `app` mode | Registration with the user's own GitHub App; reach limited to repositories where the App is installed |
| `builtin` mode | Registration with the OAuth App built into the binary; reach is every repository of the user |
| Lockdown | `--lockdown-mode` of the server; filters content, not a limit |
| `governance` toolset | Server toolset holding `repository_ruleset_read`; outside the default set |
| Posture | State of the repository rulesets and `bypass_actors` as read by `check_github_posture.py` |
| Creation-only tag ruleset | Tag ruleset whose every rule is `creation`; the only kind on which named bypass actors are admitted |
| `F-055-N1` | Recorded finding: the MCP server runs outside the sandbox |
| Exposure reduction | A denial that lowers the chance of a leak without claiming a boundary (`RA-19`) |

---
*File index by unit (all landed). Sprint 061: G-03 `config/github_mcp.json`; G-04 `scripts/install_github_mcp.py`, `tests/test_install_github_mcp.py`; G-05 `claude/settings.hooks.json`; G-06 `scripts/check_github_posture.py`, `tests/test_check_github_posture.py`; G-07 `workflows/repository_hardening_workflow.md`; G-08 `docs/decisions/ADR-0038-github-access.md`; G-09 `agents.md`; G-10 `rules/project_topology.md`; G-11 `agents/devops_agent.md`; G-12 `workflows/deployment_workflow.md`; G-13 `docs/guides/GITHUB_ACCESS_GUIDE.md`; G-14 `scripts/github_broker.py`, `tests/test_github_broker.py`. Sprint 062 (ids separate from the Sprint 061 ids above): G-23 `49cf6b6f`, posture check: `scripts/check_github_posture.py`, `tests/test_check_github_posture.py`.*
