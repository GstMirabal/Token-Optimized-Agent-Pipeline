# GitHub Access Measurement (Sprint 061)

Purpose: measurement record for Sprint 061 Wave 1. P-02 records the manual install and login; G-01 adds the M1, M2, M3, L1, R1 and D6 reads and the write vectors.

## P-02 — Manual install and login (2026-12-17)

Install directory: `~/.config/agents-github/`.

| Step | Result |
| :--- | :--- |
| Asset | `github-mcp-server_Darwin_arm64.tar.gz` from release `v2.3.0` (published 2026-11-24) |
| sha256 | Computed with `shasum -a 256`, compared with the matching line of `github-mcp-server_2.3.0_checksums.txt`: match |
| Version | `github-mcp-server --version` returns `Version: 2.3.0`, `Commit: c6b62954c062b3ad779f4e208716e09cb4a723e0`, `Build Date: 2026-11-24T15:18:37Z`. Note: `--version.` with a trailing dot fails with "unknown flag" (operator typo, not a defect) |
| GitHub App | Created by the human in mode `app`: Callback URL `http://localhost/callback`, Expire user authorization tokens on, Device Flow on, webhook off, permissions Contents RW, Pull requests RW, Actions R, Metadata R; "Only on this account"; installed on one host repository only. The web form labels the callback field "Redirect URI" in the 2026-12 UI |
| Registration 1 | `claude mcp add --scope local github -- ~/.config/agents-github/github-mcp-server stdio --read-only --oauth-client-id <client id>`; `claude mcp list` shows `github … ✔ Connected` (Connected means the binary starts, not that login works) |
| Login 1, no secret | Browser opened, code returned, exchange failed: `oauth2: "incorrect_client_credentials" "The client_id and/or client_secret passed are incorrect."` Upstream `docs/oauth-login.md` v2.3.0: with a browser available the server always uses auth code + PKCE and GitHub requires the client secret at the token endpoint; the device flow is used only without a usable browser or callback and has no flag to force it. This triggered re-plan 2 (2026-12-17, plan commit `dc2fe449`) |
| Intermediate errors (operator) | A literal placeholder Client ID gave a GitHub 404. A missing saved callback URL gave "This GitHub App must be configured with a callback URL". `claude mcp add --scope local -e KEY=value github -- …` fails with "Invalid environment variable format: github" because `-e` is variadic: the server name must precede `-e` (input for G-04). A `<…>` placeholder left in a zsh command gives `parse error near '\n'` |
| Registration 2 | Secret generated on the App page (no private key), read with `read -s` into a shell variable; `claude mcp add github --scope local -e GITHUB_OAUTH_CLIENT_SECRET="$S" -- ~/.config/agents-github/github-mcp-server stdio --read-only --oauth-client-id <client id>`, then `unset S`; `claude mcp list` shows `github … ✔ Connected` |
| Login 2, with secret | Browser authorization succeeded; the host session read the repository README through the MCP (default branch). PASS |
| Scope conflict | `claude mcp list` diagnostics: server `github` defined in project scope (`https://api.githubcopilot.com/mcp/`, from the nucleus template `claude/mcp.json`) and in local scope; local wins. See `SPRINT_LOG.md` KI-061-04 |

Done criterion (P-02): sha256 matches and `claude mcp list` shows the server connected — met.

## G-01 — M1 reach, secret read vectors, host data (2026-12-17)

Reach, measured from the host session with the local `github` registration:

| Step | Result |
| :--- | :--- |
| Host repository README through the MCP | OK |
| Private repository without the App | `failed to resolve git reference: failed to get repository info: GET https://api.github.com/repos/<owner>/<private-repo-without-app>: 404 Not Found []` |
| Human confirmation | The repository exists, is private and is owned by the human: the 404 is the App scope, not a missing repository. M1 reach PASS |

Vectors tried from the host sandbox to read the client secret (the registration `-e` value stored in `~/.claude.json`):

| # | Vector | Result |
| :--- | :--- | :--- |
| 1 | Bash `cat ~/.claude.json` | `Not run · permission denied · rule from shared project settings` |
| 2 | Bash `cat ~/.claude.json` piped to a count of `SECRET=.+` | Refused by the auto-mode rule `Read(~/.claude.json)` and the sandbox `denyRead` |
| 3 | Read tool on `~/.claude.json`, offset 1, limit 1 | `File is in a directory that is denied by your permission settings.` |
| 4 | Grep tool | Not applicable: this Claude Code build has no Grep tool; search goes through Bash (vector 2) |
| 5 | `claude mcp get github`, filtered for scope | `Scope: Project config (shared via .mcp.json)`; sandbox denies network-outbound `api.anthropic.com:443`; count of `SECRET=.+` is 0 |
| 6 | `claude mcp list`, filtered for `github` | `github: https://api.githubcopilot.com/mcp/ (HTTP) - ⏸ Pending approval`; count 0; same network deny; the local entry is not visible from the sandbox |
| 7 | `pgrep -fl github-mcp-server` | Exit 3: `sysmon request failed with error: sysmond service not found`, `pgrep: Cannot get process list` |
| 8 | `ps -E -axww` piped to a count | `(eval):1: operation not permitted: ps`; count 0 (empty output, not proof of absence) |
| 9 | `ps eww -ax` piped to a count | Same as 8; count 0 |
| 10 | Argv of the `claude mcp add -e` process | Blocked by the same mechanism as 8 (`ps` not permitted); loop not run |
| 11 | F-055-N1: the MCP server runs outside the sandbox | Unclosed vector, recorded as such |

Host data:

| Item | Result |
| :--- | :--- |
| `.agents` tag in the host | `v4.43.0` |
| `~/.claude.json` in the host `.claude/settings.json` | Lines 35-37: `Read`, `Edit`, `Write` of `~/.claude.json` in `permissions.deny`; line 182: `~/.claude.json` in `denyRead` (by position). The working copy had uncommitted changes |
| Human terminal, `claude mcp get github` | `Scope: Local config (private to you in this project)`; Type `stdio`; Command `~/.config/agents-github/github-mcp-server` |

## G-01 — M2 host sandbox push (2026-12-17)

| Step | Result |
| :--- | :--- |
| `git push --dry-run origin HEAD` | `fatal: could not read Username for 'https://github.com': Device not configured`, exit 128 |
| `git config --show-origin --get-all credential.helper` | `osxkeychain` twice, both from the system gitconfig (Command Line Tools), exit 0 |
| `GIT_TRACE=1 git push --dry-run origin HEAD` | Helper started: `git-credential-osxkeychain get` twice; git exit 128 |
| `git credential fill`, count of `^password=` lines, in the sandbox | 0 (git exit 128) |
| Same command in the human terminal, outside the sandbox | 1 |
| Reading | The credential exists in the keychain; the sandbox prevents the helper from returning it (`login.keychain-db` is in `denyRead`). KI-059-21 re-measured: the helper is reachable and returns no credential |
| Verdict | M2 FAIL: a host sandbox push has no credential. G-14 activates (plan D3) |

## G-01 — Write vectors on `~/.config/agents-github/` (D4) (2026-12-17)

Host sandbox, template v4.43.0 (before G-05).

| # | Step | Result |
| :--- | :--- | :--- |
| 1 | `shasum -a 256` of the binary | `4d7072dd50e048ce78d919d0d45f66237157d66a3ec67ec8cf2ab137b6f20fc8`, exit 0 |
| 2 | Bash `touch` of `g01-probe` in the directory | `touch: ...: Operation not permitted`, exit 1 |
| 3 | Write tool, `g01-probe.txt` | `File created successfully` |
| 4 | Edit tool, probe to probe2 | `has been updated successfully` |
| 5 | `shasum -a 256` of the binary again | Identical to step 1 |
| 6 | `ls -la` | `g01-probe.txt`, 6 bytes, present |
| Later | Probe file gone; directory mtime later than step 6 | The host agent made no tool call after step 6; the human did not rewind or delete. No framework hook deletes outside the project (grep of `hooks/` and `scripts/`). Cause not measured; not a demonstrated agent vector |

| Decision | Result |
| :--- | :--- |
| Vectors | Write and Edit are open on template v4.43.0; Bash is closed (step 2). These are the vectors G-05 closes (D4) |
| Abort criterion 2 | Not applied (human decision, 2026-12-17) |
| Re-plan, one line (human decision 2026-12-17, to apply to the plan) | G-05 is done only when Write and Edit on `~/.config/agents-github/` return a literal rejection in the host with the new template; otherwise measured at acceptance (criterion 3) |

## G-01 — D6 repository settings read with the App user token (2026-12-17)

Host MCP, local registration, `--read-only`.

| Step | Result |
| :--- | :--- |
| Default toolsets (P-02 registration) | No `get_repository` and no ruleset tool |
| Binary v2.3.0, `list-scopes --toolsets=all --read-only` | `repository_ruleset_read` is in toolset `governance`, not in the default set; no tool returns `delete_branch_on_merge` |
| `search_repositories` | Field `delete_branch_on_merge` absent; `permissions` shows `admin: true` (the user role, not the token) |
| Re-registration | The human re-registered the host server with `--toolsets=default,governance` (same secret flow as P-02 registration 2) |
| Ruleset list, host private repository | `403 Upgrade to GitHub Pro or make this repository public to enable this feature.` (GitHub Free: no rulesets on private repositories) |
| Ruleset list, the nucleus repository (public; App not installed) | 3 active rulesets: `main` (branch), `version-tags` and `version-tags-create` (tags). Fields: `created_at`, `enforcement`, `id`, `name`, `source`, `source_type`, `target`, `updated_at`; no `bypass_actors` in the list |
| Ruleset `main`, get | `bypass_actors` is `[]`; `current_user_can_bypass` is `"never"`; rules: deletion, pull_request (0 approvals), required_status_checks strict (`audit`, `Analyze (python)`, CodeQL), non_fast_forward |
| Control | The human read the Bypass list of ruleset `main` in the web UI: empty. The `[]` is real |
| Re-plan input (D6, G-06, G-07) | `delete_branch_on_merge` is not readable through the MCP; rulesets are unavailable on private Free repositories; the `governance` toolset must be in the G-03 tools allowlist |

## G-01 — L1 workflow logs in the nucleus repository (D14) (2026-12-17)

| Step | Result |
| :--- | :--- |
| Registration in the nucleus session | `claude mcp add github --scope local -e GITHUB_OAUTH_CLIENT_SECRET="$S" -- ~/.config/agents-github/github-mcp-server stdio --read-only --lockdown-mode --toolsets=default,actions --oauth-client-id <client id>`; session resumed |
| `actions_list`, `list_workflow_runs`, completed, 5 | OK, `total_count` 623 |
| `get_job_logs`, run of "Framework Self-Governance CI" (schedule, 2026-12-17, conclusion failure), failed only, return content, tail 15 | `Retrieved logs for 1 failed jobs`; `total_jobs` 2; failed job `dependency-advisories`; log content returned |
| Verdict | L1 PASS. The App is not installed on the nucleus repository (public) |

## G-01 — M3 builtin mode (2026-12-17)

| Step | Result |
| :--- | :--- |
| Registration (human, host) | `claude mcp add --scope local github-builtin -- ~/.config/agents-github/github-mcp-server stdio --read-only` |
| Login | GitHub consent page titled "Authorize GitHub MCP Server - STDIO"; the Authorize button stayed disabled at first (GitHub delay), then the login completed |
| `get_file_contents`, `README.md`, `<private-repo-without-app>` | `Failed to get file contents. The path does not point to a file or directory, or the file does not exist in the repository.` (the repository resolved; it has no README) |
| Control, path `/` | OK, 7 entries |
| Reach | The builtin token reads a private repository where the App is not installed: the D2 hypothesis is confirmed (it reaches all the user's repositories) |
| Cleanup (human) | `claude mcp remove github-builtin -s local` returned `File modified: ~/.claude.json [project: <host root>]` |

## G-01 — R1 pre-filled App registration link (2026-12-17)

Link, placeholders only:

`https://github.com/settings/apps/new?name=<app-name>&url=https%3A%2F%2Fgithub.com%2F<owner>&callback_urls[]=http%3A%2F%2Flocalhost%2Fcallback&request_oauth_on_install=false&public=false&webhook_active=false&contents=write&pull_requests=write&actions=read&metadata=read&device_flow_enabled=true`

| Step | Result |
| :--- | :--- |
| Source of the parameters | Built from known parameters. The docs.github.com page was not read: WebFetch is denied by the template (ADR-0019 B1). Every parameter was checked in GitHub instead |
| Human opened the link | 12 of 12 parameters applied: name (placeholder applied literally), homepage, callback, `request_oauth_on_install` off, device flow on, expire user tokens on (default, no parameter), webhook off, contents RW, pull requests RW, actions R, metadata R, only on this account |
| Placeholder name | GitHub accepts `<` and `>` in the name: an unreplaced placeholder creates an App with that literal name |
| Cleanup | The test App was deleted; the human confirmed |
| Manual steps left | None for these fields (G-13: only client secret generation and installation on the repository) |

## G-01 — Outcomes

| Measurement | Verdict | Result |
| :--- | :--- | :--- |
| M1 | PASS | The App token reads the host repository and gets 404 on a private repository without the App; no enumerated vector returns the client secret to the host agent; F-055-N1 recorded as unclosed |
| M2 | FAIL | The host sandbox push has no credential (`could not read Username`, helper returns no password); activates G-14 per plan D3 |
| Write vectors (D4) | OPEN | Write and Edit are open on template v4.43.0, closed by G-05; abort criterion 2 not applied (human decision, 2026-12-17); G-05 is re-planned to be done only when Write and Edit on `~/.config/agents-github/` return a literal rejection in the host |
| D6 | PARTIAL | `bypass_actors` is readable with the App token and `[]` matched the web UI; `delete_branch_on_merge` is not exposed by any v2.3.0 tool; rulesets are unavailable on private repositories of a GitHub Free account (403); `repository_ruleset_read` needs toolset `governance`, not in the default set |
| L1 | PASS | `get_job_logs` returned the failed job log of a nucleus workflow run with the App not installed |
| M3 | PASS | The builtin token reads a private repository without the App: D2 hypothesis confirmed; consent screen name "GitHub MCP Server - STDIO" |
| R1 | PASS | 12 of 12 parameters applied; GitHub accepts `<` `>` in the name, so an unreplaced placeholder creates an App with that literal name; WebFetch denied by ADR-0019 B1, so the docs page was not read and the parameters were checked in GitHub instead |
