# How to give a host project GitHub access through the GitHub MCP server

**Last Audit Sprint**: 061
**Last Audit Date**: 2026-12-20
**Last Audit Commit SHA**: e76028b

**File**: `docs/guides/GITHUB_ACCESS_GUIDE.md` (RA-06 Option B naming)
**Module**: GITHUB_ACCESS

---

## 1. Goal

Register the pinned GitHub MCP server for one host project so the agent opens pull requests, reads check status and merges through MCP tools, and so you know the one step the agent cannot do: the branch push. The decision and its alternatives are in `docs/decisions/ADR-0038-github-access.md`; the measurements quoted here are in `docs/sprints/061-core-pipeline/GITHUB_ACCESS_MEASUREMENT.md`.

## 2. Prerequisites

- The `claude` command-line client is installed and you can run it in your own terminal (the installer registers the server with `claude mcp add --scope local`).
- A GitHub account that owns, or can administer, the host repository.
- Command forms: in a host, `.agents/` is a git submodule, so run `python3 .agents/scripts/install_github_mcp.py`. In the nucleus the form is `python3 scripts/install_github_mcp.py`. The steps below use the host form.
- Run every command of this guide in your own terminal, outside the agent sandbox, because the agent must never see a secret (`RA-09`).

## 3. Choose a mode

You choose the mode. Neither is mandatory, and the installer has no default: it exits `2` without `--mode`. `app` is recommended because it limits the token to the repositories where you install your own App.

| Mode | Recommended | What the token reaches | Evidence |
| :--- | :--- | :--- | :--- |
| `app` | Yes | Only the repositories where your own GitHub App is installed. A private repository without the App answered `404` to the App token | M1 in `GITHUB_ACCESS_MEASUREMENT.md` |
| `builtin` | No (optional) | Every repository of your GitHub account, including private ones where no App exists. A read of a private repository without any App resolved the repository | M3 in `GITHUB_ACCESS_MEASUREMENT.md` |

| Step | Why it exists |
| :--- | :--- |
| `app` needs an App you create | The App is what limits the reach to the repositories you pick. The framework does not create it for you because it belongs to your GitHub account |
| `builtin` needs an explicit flag | The installer prints the reach and exits `2` until you pass `--accept-all-repositories`, so the wider reach is never accepted by accident |

## 4. Steps per operating system

Wherever a shell or a path differs, use the row for your system. `~` is your home directory; the installer places the server binary in `~/.config/agents-github/`.

| Item | macOS | Linux | Windows |
| :--- | :--- | :--- | :--- |
| Terminal | Terminal or iTerm2, outside the agent session | Any terminal, outside the agent session | PowerShell or Windows Terminal, outside the agent session |
| Python launcher | `python3` | `python3` | `py -3` (or `python3` if it is on your `PATH`) |
| Set a variable for one session | `export NAME=value` | `export NAME=value` | `$env:NAME = "value"` in PowerShell |
| Install directory | `~/.config/agents-github/` | `~/.config/agents-github/` | `~/.config/agents-github/` resolved against your user profile; the script's Windows behaviour is not measured in Sprint 061 |
| Open a URL | `open <url>` or paste it in a browser | `xdg-open <url>` or paste it in a browser | Paste it in a browser |

The Windows row is a derivation from the script's use of `~`, not a measurement: Sprint 061 measured on macOS only.

### 4.1 Mode `app` (recommended)

1. **Create the App from the pre-filled link.** Replace both placeholders, then open the link in your browser while signed in to GitHub:

   `https://github.com/settings/apps/new?name=<app-name>&url=https%3A%2F%2Fgithub.com%2F<owner>&callback_urls[]=http%3A%2F%2Flocalhost%2Fcallback&request_oauth_on_install=false&public=false&webhook_active=false&contents=write&pull_requests=write&actions=read&metadata=read&device_flow_enabled=true`

   | Placeholder | Replace with |
   | :--- | :--- |
   | `<app-name>` | A name you choose for the App |
   | `<owner>` | Your GitHub user or organization name |

   **Warning**: GitHub accepts `<` and `>` in an App name (R1). If you leave `<app-name>` unreplaced, GitHub creates an App whose name is literally `<app-name>`. Replace the placeholder before you open the link.

   Why a link: it sets every parameter the server needs in one step. In R1, 12 of 12 parameters applied: name, homepage, callback URL, `request_oauth_on_install` off, device flow on, user-token expiry on (GitHub default, no parameter), webhook off, Contents read and write, Pull requests read and write, Actions read, Metadata read, and installable only on this account.

2. **Finish the form.** R1 left no manual step for these fields. Click `Create GitHub App` and nothing else.
3. **Generate a client secret.** On the App page, section `Client secrets`, click `Generate a new client secret` and keep the value only in your own terminal. Do NOT click `Generate a private key`: the server does not use it, and a private key would let anyone holding it act as the App. Never paste the secret into the agent chat or into a file the agent reads.
4. **Copy the client id** shown at the top of the App page (it is not secret).
5. **Install the App on the repository.** On the App page, `Install App`, choose your account, `Only select repositories`, and pick the host repository only. Why: the reach of the token is exactly the set of repositories you pick here (M1).
6. **Run the installer in your terminal.** It downloads the pinned `github-mcp-server`, verifies its sha256 against `config/github_mcp.json`, installs it and registers it for the current project:

   | System | Command |
   | :--- | :--- |
   | macOS, Linux | `python3 .agents/scripts/install_github_mcp.py --mode app --client-id <client-id>` |
   | Windows (PowerShell) | `py -3 .agents/scripts/install_github_mcp.py --mode app --client-id <client-id>` |

   The installer takes the secret from the `GITHUB_OAUTH_CLIENT_SECRET` environment variable or, in a terminal, from a hidden prompt. Use the prompt: type the secret when asked and it is not echoed or written to your shell history. The installer never accepts the secret as an argument and never prints it. The secret is stored in the local registration of `~/.claude.json`; that is exposure reduction, not a boundary (`RA-19`, `KI-059-21`), and M1 enumerates the vectors.

### 4.2 Mode `builtin` (optional)

Read the reach before you run the command: the builtin OAuth client token reaches every repository of your GitHub account, including private ones where no App is installed (M3). Choose this mode only if that is acceptable to you.

1. Run the installer. Without `--accept-all-repositories` it prints the reach and exits `2`, registering nothing:

   | System | Command |
   | :--- | :--- |
   | macOS, Linux | `python3 .agents/scripts/install_github_mcp.py --mode builtin --accept-all-repositories` |
   | Windows (PowerShell) | `py -3 .agents/scripts/install_github_mcp.py --mode builtin --accept-all-repositories` |

2. No App, client id or secret is needed. The consent screen is titled "Authorize GitHub MCP Server - STDIO" (M3).

### 4.3 Both modes: restart and authorize

| Step | Action | Why |
| :--- | :--- | :--- |
| 1 | Restart the Claude Code session in the project | The registration runs in your terminal, outside the session; whether a running session picks it up without a restart was not measured in Sprint 061 |
| 2 | Call any GitHub MCP tool, for example ask the agent to read the repository, and complete the browser authorization when GitHub opens | The server logs in with OAuth in the browser and keeps the token in memory only |
| 3 | In M3 the `Authorize` button stayed disabled at first (a GitHub delay) and the login completed afterwards | Wait; do not repeat the registration |

### 4.4 Rulesets and repository settings

Applying a ruleset needs the `Administration` permission, which the MCP token does not hold, so these are web steps for you. Follow Phases 8 and 9 of `workflows/repository_hardening_workflow.md`, then run the read-only check it names, `scripts/check_github_posture.py` (host form `python3 .agents/scripts/check_github_posture.py --rulesets-json <file>`). That workflow owns the steps; this guide does not restate them.

| Item | Measured limit (D6) |
| :--- | :--- |
| Private repository on a GitHub Free account | The rulesets API answers `403`; the workflow lists the three ways out |
| `delete_branch_on_merge` | No tool of the server pinned in `config/github_mcp.json` names this setting in its schema (measured 2026-12-27); verify it in the web settings |

### 4.5 The branch push

The branch push is a human step. The agent prepares the command `git push origin <branch>`, and you run it in your own terminal, outside the sandbox, once per pull request. The agent then opens the pull request, reads the status and merges through the MCP tools.

Why the agent cannot do it (M2): inside the host sandbox `git push --dry-run origin HEAD` failed with `fatal: could not read Username for 'https://github.com': Device not configured` (exit 128). The credential helper is `osxkeychain`, started twice, and it returns no password in the sandbox, because the login keychain is in the sandbox `denyRead` list (`RA-09`, `KI-059-21`). The same credential lookup in a human terminal outside the sandbox returned a password. Opening the keychain to the sandbox would remove it from the `denyRead` list, which `RA-09` keeps, and a command excluded from the sandbox is prohibited by `RA-09` and `RA-19`. M2 was measured on macOS; on Linux and Windows the credential helper differs and is not measured, but the rule is the same: you push from your own terminal.

| System | Run in your terminal |
| :--- | :--- |
| macOS, Linux, Windows | `git push origin <branch>` (the same command in every shell) |

The deployment side of this step is in `workflows/deployment_workflow.md` (host route).

## 5. Verify it worked

In a new session, ask the agent to call the `get_me` tool. Expected: it returns your GitHub user (this exact call was not measured in Sprint 061; the measured reads are in M1 and M3). For `app` mode, ask for a read of a private repository where the App is not installed: expected a `404`, which shows the reach is limited (M1). For the registration, in your own terminal, from the project directory:

```bash
claude mcp list
```

Expected: a line for `github` whose command is the `github-mcp-server` binary under `~/.config/agents-github/`.

**Warning**: `claude mcp get github` prints the client secret (`GITHUB_OAUTH_CLIENT_SECRET`, mode `app`) in clear text. Do not run it where the agent can read the output, and never paste its output into the chat. If that happened: on the App page generate a new client secret and delete the exposed one, run `claude mcp remove github -s local`, then run the installer again (section 4.1, step 6).

## 6. If something goes wrong

| Symptom | Likely cause | Fix |
| :--- | :--- | :--- |
| Installer exits `2` printing the reach text | `--mode builtin` without `--accept-all-repositories` | Add the flag, or use `--mode app` |
| Installer exits `2` and says mode `app` needs the client secret | No `GITHUB_OAUTH_CLIENT_SECRET` and no terminal | Run it from a terminal and answer the prompt |
| Installer exits `2` without `--mode` | No default mode exists | Pass `--mode app` or `--mode builtin` |
| Installer download fails with `SSL: CERTIFICATE_VERIFY_FAILED` | The Python that runs the installer cannot verify the server certificate. Observed only on macOS with the python.org Python | Never disable TLS verification. **macOS**: run `python3 -c "import sys; print(sys.base_prefix)"`. A path under `/Library/Frameworks/Python.framework/` means python.org: run `Install Certificates.command` in the `Python <version>` folder of that version under Applications. For a Python from another source, update the CA certificates through that source. **Linux** (not observed): install or update the distribution's `ca-certificates` package. **Windows** (not observed): Python uses the system certificate store; update it, or add the root certificate of a corporate proxy if it is missing. Then run the installer again |
| The App appears with the name `<app-name>` | Placeholder left unreplaced in the link (R1) | Delete that App in GitHub settings and open the link again with a real name |
| Login fails with `incorrect_client_credentials` | `app` mode registered without the client secret | Re-run the installer and give the secret at the prompt |
| `create_pull_request` returns "An interactive form has been shown to the user for creating a new pull request ... The pull request has NOT been created yet; only the form was rendered" (measured in the desktop app only) | Not measured | The agent does not repeat the call and checks the branch with `list_pull_requests`. If the result is `[]` and you see no form to submit, open the pull request with `gh pr create` in your own terminal |
| `git push` from the agent fails with `could not read Username` | Sandbox keychain (M2) | Run `git push origin <branch>` in your own terminal |
| `check_github_posture.py` exits `2` with a `403` cause | Private repository on a Free account (D6) | Use one of the three exits in `workflows/repository_hardening_workflow.md` |

---
*See also: `docs/decisions/ADR-0038-github-access.md` (Decision) · `scripts/install_github_mcp.py` (installer) · `config/github_mcp.json` (pins and modes) · `workflows/repository_hardening_workflow.md` · `workflows/deployment_workflow.md` · `docs/sprints/061-core-pipeline/GITHUB_ACCESS_MEASUREMENT.md` (Measurements).*
