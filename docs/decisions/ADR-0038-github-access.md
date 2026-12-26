# 📜 ADR-0038: GitHub access for hosts through the official GitHub MCP server
**Status**: `Accepted`
**Date**: 2026-12-18
**Sprint**: 061
**Amends**: `ADR-0025` (for hosts only) and `ADR-0019` D2; both stay `Accepted` and are not edited (see section 2.3).
**Triggers**: 2, 3, 4 (`rules/documentation_standard.md §3.1`): the deny lists in `claude/settings.hooks.json` and `config/github_mcp.json` are part of the contract that hosts install from the nucleus (trigger 2); the MCP server holds an OAuth token behind a security boundary (trigger 3); the official server binary is a new external dependency (trigger 4). Trigger 3 alone requires the full MADR format of sections 4 and 5.

---

## 1. Context

Abbreviations: plan = `docs/sprints/061-core-pipeline/IMPLEMENTATION_PLAN.md` (Design D1-D15, Work G-01 to G-14); GM = `docs/sprints/061-core-pipeline/GITHUB_ACCESS_MEASUREMENT.md` (the instrument of this ADR; results are quoted from it); blueprint = `docs/architecture/GITHUB_ACCESS_BLUEPRINT.md`.

| Item | Statement | Source |
| :--- | :--- | :--- |
| Need | A host session must open and merge a PR and read CI job logs (the branch push is a human step, D3) without the human running `gh` and without sandboxed `gh` | plan Context |
| Current rule | `ADR-0025` D1-D5: GitHub operations run through a framework-owned broker (`scripts/github_broker.py`) installed by the human in `~/.config/agents-broker/`, with an App key store, a closed operation list and signed install | `ADR-0025` section 2.1 |
| Broker limit for hosts | The broker has one fixed destination (the nucleus), the cause of `H-010`; one broker per host would need a key store, an App and code per host | `docs/hotfixes/H-010-broker.md`; plan D3 |
| Observed fact | `gh` does not run under the sandbox (`ADR-0025` section 1) | `ADR-0025` section 1 |
| Open finding | `F-055-N1` (entry points outside the sandbox writable by the agent): the MCP server runs outside the sandbox. Not closed by this ADR | GM "M1 reach, secret read vectors" vector 11 |
| Measured: M1 | The App user token reads the host repository and gets `404` on a private repository without the App; no enumerated vector returned the client secret to the host agent. PASS | GM "Outcomes" M1 |
| Measured: M2 | `git push --dry-run origin` from the host sandbox: `could not read Username`; the credential helper returns no password because `login.keychain-db` is in `denyRead`. FAIL, so G-14 activates | GM "M2 host sandbox push" |
| Measured: M3 | The builtin OAuth token reads a private repository where no App is installed: reach is every repository of the user. PASS (hypothesis confirmed) | GM "M3 builtin mode" |
| Measured: L1 | `get_job_logs` returned the failed job log of a nucleus workflow run. PASS | GM "L1 workflow logs" |
| Measured: D6 | `bypass_actors` is readable with `repository_ruleset_read` (toolset `governance`); no `v2.3.0` tool exposes `delete_branch_on_merge`; rulesets answer `403` on a private repository of a GitHub Free account. PARTIAL | GM "D6 repository settings read" |
| Measured: P-02 | Login without a client secret fails with `incorrect_client_credentials`; with the secret it succeeds | GM "P-02" |
| Measured: write vectors | `Write` and `Edit` on `~/.config/agents-github/` were open on template `v4.43.0`; `Bash` was closed | GM "Write vectors" |

## 2. Decision

Human decisions of 2026-12-15, 2026-12-16 (re-plan) and 2026-12-17 (re-plans 2 and 3). Row identifiers D2-D7 and D14 are those of the plan. Every claim of limited reach or exposure is bounded by the set GM enumerates (`RA-19`): these are exposure reductions, not boundaries.

### 2.1 Decisions

| ID | Decision | Rejected alternative and why | Check |
| :--- | :--- | :--- | :--- |
| D2 | Hosts access GitHub with the official `github/github-mcp-server` local `stdio` binary and an OAuth login in the browser; the token stays in memory. The human registers it per project with `claude mcp add --scope local`, run by `scripts/install_github_mcp.py`. The script has **no default mode** (without `--mode` it exits `2`). Two modes, chosen by the user, neither forced (see 2.2) | See section 5 | GM M1 PASS; `venv_skillopt/bin/python -m pytest -q tests/test_install_github_mcp.py` → exit `0` |
| D2 `app` | Recommended. The user's own GitHub App (created from a pre-filled link, R1 measured 12 of 12 parameters applied), installed only on the repositories the user chooses. The token reaches only those repositories (M1 PASS). The client secret (never the private key) is read from `GITHUB_OAUTH_CLIENT_SECRET` in the environment or from `getpass`, never from a script argument, and registered with `-e GITHUB_OAUTH_CLIENT_SECRET=<value>`. It is stored in `~/.claude.json`, protected by `permissions.deny` and `denyRead` entries in `claude/settings.hooks.json`, and it travels in the argv of the `claude mcp add` child process while it runs. This is exposure reduction, not a boundary (`RA-19`); `F-055-N1` stays recorded as not closed | Without the secret the code exchange fails (`incorrect_client_credentials`, P-02); the device flow is used only without a browser | GM M1, P-02 |
| D2 `builtin` | No setup: the OAuth app built into the binary. Its token reaches every repository of the user (M3). The script registers it only with `--mode builtin --accept-all-repositories`; without the flag it prints the measured reach and exits `2` without registering, with no interactive question (works without a terminal) | Interactive confirmation: fails without a terminal | GM M3 PASS; `tests/test_install_github_mcp.py` |
| D3 | In a host, the branch push is a human step outside the sandbox (re-plan 4, human 2026-12-18, after M2 FAIL in G-01 `0e7842f`). M2 measured on macOS: in the host sandbox `git push --dry-run origin HEAD` fails with `could not read Username for 'https://github.com': Device not configured` (exit `128`); the `osxkeychain` helper starts and returns no password because `login.keychain-db` is in `denyRead` (`RA-09`, `KI-059-21`), while the same `git credential fill` in the human terminal returns one password line. The agent prepares `git push origin <branch>`; the human runs it in their own terminal, one step per PR. PR, status, merge and job logs go through the MCP of D2. The broker is not installed in hosts in 061. The nucleus keeps its broker (D7): G-14 (`373c52a`) makes the broker `push_branch` require every root commit of the branch tip in `root_commits` of the broker `config.json`. Other operating systems: not measured | One broker push for everything: fixed destination, the cause of `H-010`. Broker per host in 061: an App private key per host, against D2 and the B1-B4 option rejected in section 5. Opening the credential to the sandbox: against `RA-09` and `RA-19` | GM M2 FAIL; `venv_skillopt/bin/python -m pytest -q tests/test_github_broker.py` → exit `0` |
| D4 | Binary supply: pinned version and the sha256 of `github-mcp-server_<v>_checksums.txt` in `config/github_mcp.json` (`v2.3.0` at the date of this ADR; macOS, Linux, Windows). Install in `~/.config/agents-github/` with `sandbox.filesystem.denyWrite` plus `permissions.deny` `Edit` and `Write` in the template. Exposure reduction, not a boundary (`RA-19`): the server runs outside the sandbox (`F-055-N1`); the write vectors measured in GM are the set | `brew` or `docker` install: not portable, no verifiable pin | `venv_skillopt/bin/python -m pytest -q tests/test_install_github_mcp.py` → exit `0` |
| D5 | Tool allowlist (`--tools`, including `repository_ruleset_read` and `get_job_logs`; toolsets `governance` and `actions` added to the default set); `--lockdown-mode` on the public nucleus repository (a content filter, not a limit); `permissions.deny` of the MCP tools that write files or rulesets. The allowlist excludes `push_files`, `delete_file` and `create_repository` | Default toolsets: include `push_files`, `delete_file`, `create_repository` | `python3 -I -c "import json;t=json.load(open('config/github_mcp.json'))['tools'];print('push_files' in t, 'delete_file' in t)"` → `False False` |
| D6 | Policy lives in GitHub: rulesets of `main` (PR, required checks, no force, no deletion) and of tags, and `delete_branch_on_merge`. `scripts/check_github_posture.py` is read-only: exit `2` when a rule of `main` or of tags is missing or `bypass_actors` is not empty; it reads the saved `repository_ruleset_read` response. It does not check `delete_branch_on_merge` (no `v2.3.0` tool exposes it): that is a human web step. A private repository of a GitHub Free account answers `403` and the script exits `2` naming the plan as the cause; the host chooses one of three exits: GitHub Pro, a public repository, or an exception declared in its own ADR (`--accepted-risk-adr`). `dependency-advisories` becomes required after the 061 merge | Client-side check: bypassable; making `dependency-advisories` required before the CI fix: would block every PR while `main` is red | `venv_skillopt/bin/python -m pytest -q tests/test_check_github_posture.py` → exit `0`. Amended by ADR-0040 |
| D7 | The nucleus keeps deploying with the broker until 062 (its `origin` matches; `H-010` does not block it). Hosts update only by signed tag. Automatic release in Actions (G5) opens 062 | Retire the broker now: `v4.44.0` would have no signed tag | `venv_skillopt/bin/python -m pytest -q tests/test_github_broker.py` → exit `0`. Amended by ADR-0040 |
| D14 | The official MCP is also registered in the nucleus, with lockdown active (D5). `pr_flow` reads the log of a failing job with `get_job_logs`. No new broker operation | A broker operation with `Actions: read`: own code that 062 retires | GM L1 PASS. Amended by ADR-0040 |

### 2.2 Why `app` is recommended and neither mode is forced

| Question | Answer |
| :--- | :--- |
| Why `app` is recommended | Its token reaches only the repositories where the user installed the App (M1 PASS); `builtin` reaches every repository of the user (M3 PASS). The recommendation follows the measured reach |
| Why `app` is not mandatory | It makes every third party create a GitHub App and generate a client secret. The framework makes the step easy (pre-filled link, guide `docs/guides/GITHUB_ACCESS_GUIDE.md`) and does not require it (human decision 2026-12-16) |
| Why `builtin` is not forced out | It needs no setup; the user may accept the wider reach knowingly. The explicit flag `--accept-all-repositories` is the record of that choice |
| Cost of `app` | One secret in `~/.claude.json` and in the argv of the registration process; the exposure is reduced, not closed (`RA-19`, `F-055-N1`) |

### 2.3 Amended items

This ADR does not rewrite `ADR-0025` or `ADR-0019`. The identifiers below are quoted; the new text applies to hosts.

| Amended clause | Quoted text | Amendment |
| :--- | :--- | :--- |
| `ADR-0025` D1 and D2 (section 2.1) | "The broker is an MCP stdio server that **executes** a closed list of GitHub operations" and "The broker is installed in `~/.config/agents-broker/` and registered at user scope" | For hosts, GitHub operations (PR, status, merge, job logs) run through the project MCP of D2 of this ADR; the branch push is a human step outside the sandbox (D3, M2). The broker remains the path of the nucleus only, until 062 |
| `ADR-0025` section 2.2, "Superseded items" row D2 `gh` | "GitHub operations run through the broker's MCP tools" | For hosts, replaced by the project MCP server of D2 of this ADR. Still valid for the nucleus |
| `ADR-0019` D2 `gh` (already carrying `Superseded by ADR-0025`) | "`gh` stays with the human. No `sandbox.enableWeakerNetworkIsolation: true`, no `excludedCommands` entry" | The prohibition on widening the sandbox is kept. Hosts use the MCP of D2 of this ADR, not `gh`, and no `excludedCommands` entry is added (`RA-19`) |

## 3. Consequences

| Consequence | Unit | Evidence or done-criterion |
| :--- | :--- | :--- |
| Measurements M1, M2, M3, L1, R1, the write vectors and D6 are recorded as the instrument of this ADR | P-02, G-01 | `GITHUB_ACCESS_MEASUREMENT.md` "Outcomes" |
| The module has a blueprint before code | G-02 | `docs/architecture/GITHUB_ACCESS_BLUEPRINT.md` exists |
| `config/github_mcp.json` holds the pinned version, checksums digest, allowlist, toolsets, lockdown repositories, install directory and the modes | G-03 | the D5 check prints `False False`; the `modes` command prints the modes left in 061 |
| `install_github_mcp.py` downloads, verifies, installs and registers; no default mode; `builtin` needs the flag | G-04 | `tests/test_install_github_mcp.py` → exit `0` |
| `denyWrite` and the `Edit`/`Write` and MCP-tool denies of D4 and D5 are in the template. The nucleus `.claude/settings.json` is applied by the human with `install.py`. Negative: `Write` and `Edit` were open on `v4.43.0` until a host installs the new template; a host rejection is measured at acceptance if not before the deploy (abort criterion 3) | G-05 | `rg -n "agents-github" claude/settings.hooks.json` → exit `0`; host acceptance |
| `check_github_posture.py` validates rulesets and `bypass_actors`; `403` on private Free exits `2` unless an ADR names `rulesets` | G-06 | `tests/test_check_github_posture.py` → exit `0` |
| The hardening workflow carries the human web steps (rulesets, `delete_branch_on_merge`), the three Free exits, and the required `dependency-advisories` after the 061 merge | G-07 | `verify_references.py` and `map_workflows.py --check` → exit `0` |
| `RA-09` and the `devops_agent` row of `agents.md` are tool-neutral | G-09 | `wc -l agents.md` not increased |
| The `S-5` rows of `rules/project_topology.md` name the D2/D3 route | G-10 | `verify_references.py` and `make verify` → exit `0` |
| `agents/devops_agent.md` runs GitHub operations through the project MCP; broker only in the nucleus until 062 | G-11 | `check_model_tiers.py` and `make verify` → exit `0` |
| The deployment workflow, host branch: the branch push is a human step outside the sandbox (`git push origin <branch>` prepared by the agent, M2 cause) plus MCP for PR, status and merge; nucleus unchanged (D7) | G-12 | `map_workflows.py --check` and `verify_references.py` → exit `0` |
| The guide gives the OS-specific steps for both modes, with the measured reach of `builtin` before its command, and the R1 warning that an unreplaced placeholder creates an App with that literal name | G-13 | `verify_references.py` and `check_absolute_paths.py` → exit `0` |
| M2 failed: the nucleus broker `push_branch` requires each root commit of the tip in `root_commits` of the broker `config.json` | G-14 | `tests/test_github_broker.py` → exit `0`; commit `373c52a` |
| In a host the branch push is a human step outside the sandbox: the agent prepares `git push origin <branch>`, the human runs it in their terminal, one step per PR; the guide and the rules carry the M2 cause and the same sentence | G-10, G-11, G-12, G-13, G-15 | `rg -n "branch push is a human step"` → exit `0` on each of the five files |
| Negative: the host sandbox does not return the keychain credential (M2, `RA-09`, `KI-059-21`), so the push costs one human step per PR; a broker per host was rejected for 061. The measurement is macOS only; Linux and Windows are not measured | G-12, G-13, C-05 (appendix 062) | Acceptance measurement in a host (abort criterion 3) |
| Negative: the client secret of mode `app` is exposed in `~/.claude.json` and in process argv; `F-055-N1` stays open | G-01 (enumeration), G-05 | GM M1; upstream finding `F-055-N1` |
| Negative: `delete_branch_on_merge` cannot be read by any `v2.3.0` tool; it is a human web step | G-07 | hardening workflow text |
| The broker stays in the nucleus; its retirement and the automatic release (G5) are 062 work | C-05 (appendix 062) | `docs/roadmaps/core/pipeline/021-030-program-queue.md` appendix 062 |
| Negative: a pinned binary needs a new `config/github_mcp.json` pin to update; the checksum is of a checksums file taken from the release | G-03 | `tests/test_install_github_mcp.py` |

## 4. Deciders

| Role | Who | Part |
| :--- | :--- | :--- |
| Human | The repository owner | D1 and the Sprint 061 scope (2026-12-15); the two modes of D2 (re-plan, 2026-12-16); the client secret in the local registration (re-plan 2, 2026-12-17); the private Free exits of D6 and abort criterion 2 not applied (re-plan 3, 2026-12-17) |
| `principal_agent` | Owner | Plan D2 to D7, D14 |
| `doc_orchestrator` | Writer | This document |

## 5. Considered Options

| Item | Option | Pros | Cons |
| :--- | :--- | :--- | :--- |
| Access path | **Official `github/github-mcp-server` binary, `stdio`, per project (chosen)** | No framework-owned broker per host; token in memory; maintained upstream | Server runs outside the sandbox (`F-055-N1`); new external dependency |
| Access path | Multi-repository broker B1-B4 | Closed operation list | Own code per host; a key store and an App per host; code retired in 062 |
| Access path | Fine-grained PAT | Simple | Manual, on disk, with expiry |
| Mode | **`app`, recommended (chosen)** | Reach limited to installed repositories (M1) | The user creates an App and a client secret |
| Mode | **`builtin`, optional (chosen)** | No setup | Reach is every repository of the user (M3) |
| Mode | `app` only, mandatory | One reach rule | Forces every third party to create an App |
| Mode | `builtin` only | Simplest | Full reach with no limited alternative |
| Push | **Human push outside the sandbox (chosen)** | Destination is the repository's own `origin`; no credential opened to the sandbox (`RA-09`, `RA-19`) | One human step per PR |
| Push | `git push origin` from the session | No human step | Rejected: M2 measured no credential in the host sandbox (`could not read Username`, exit `128`) |
| Push | One broker push for everything | One path | Fixed destination, the cause of `H-010` |
| Push | Broker per host | Push without a human step | Rejected for 061: an App private key per host, against D2 and the B1-B4 option above |
| Supply | **Pinned version plus sha256 of the checksums file (chosen)** | Verifiable, portable | A pin to update per release |
| Supply | `brew` or `docker` | Convenient | Not portable; no verifiable pin |
| Tools | **Allowlist, lockdown on the public repository, MCP write-deny (chosen)** | Excludes `push_files`, `delete_file`, `create_repository` | Lockdown is a content filter, not a limit |
| Tools | Default toolsets | No list to maintain | Include file and repository write tools |
| Policy check | **Server-side GitHub rulesets plus a read-only script (chosen)** | Not bypassable from the client | Needs `Administration` for the human to apply; `403` on private Free |
| Policy check | Client-side check | No GitHub setting | Bypassable |
| Broker | **Kept in the nucleus until 062 (chosen)** | `v4.44.0` still gets a signed tag | Two paths coexist for one sprint |
| Broker | Retire now | One path | `v4.44.0` would have no signed tag |
| CI logs | **`get_job_logs` through the MCP (chosen)** | No new code | Needs the `actions` toolset |
| CI logs | Broker operation with `Actions: read` | Same token path as the broker | Own code retired in 062 |

---
*Immutable once Accepted — a changed decision gets a new ADR that supersedes this one, never an in-place edit (`rules/documentation_standard.md §3`).*
