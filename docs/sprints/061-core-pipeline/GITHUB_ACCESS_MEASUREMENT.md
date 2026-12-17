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

G-01 sections follow.
