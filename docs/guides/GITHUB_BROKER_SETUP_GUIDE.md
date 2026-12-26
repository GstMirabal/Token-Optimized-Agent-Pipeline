# How-to: Set up the GitHub App broker on a human machine
**File**: `docs/guides/GITHUB_BROKER_SETUP_GUIDE.md` (RA-06 Option B naming)
**Module**: GITHUB_BROKER

---

## 1. Goal
The human creates the GitHub App, places the App private key (and, until `v4.45.0` verifies, the signing key of section 3.3), writes `config.json`, installs the broker with `scripts/install_broker.py` and registers it at local scope for the nucleus checkout. Why the broker has this shape: `docs/decisions/ADR-0025-github-app-broker.md` and `docs/decisions/ADR-0040-release-in-actions.md`; module facts: `docs/architecture/GITHUB_BROKER_BLUEPRINT.md`.

The broker has five operations: `push_branch`, `open_pr`, `pr_status`, `merge_pr` and `dependabot_alert`. Signing and publishing a version belong to `.github/workflows/release.yml` (ADR-0040). An installed copy older than the reinstallation of section 3.8 still has `push_tag` and `create_release`. An existing installation goes to section 3.8.

Every step below is run by the human in a terminal outside the sandbox. The agent runs none of them (ADR-0025 section 3, last row). Record exit codes and fingerprints only; never paste key material, a token or a `config.json` value into a chat, a commit or a log (`RA-09`).

## 2. Prerequisites

| Item | Done-criterion |
| :--- | :--- |
| A GitHub account that owns the nucleus repository | The human can open the repository's Settings page |
| `python3`, `openssl`, `git`, `ssh-keygen` on `PATH` (the broker uses the Python standard library, `openssl` and `git`: `scripts/github_broker.py`: the module imports, `Broker.app_jwt` for `openssl`, `Broker.git` for `git`) | `command -v python3 openssl git ssh-keygen >/dev/null; echo $?` prints `0` |
| `claude` CLI on `PATH` | `command -v claude >/dev/null; echo $?` prints `0` |
| Current directory is the nucleus checkout root | `test -f scripts/github_broker.py; echo $?` prints `0` |
| The agent has not created `~/.config/agents-broker/` | `test ! -e ~/.config/agents-broker; echo $?` prints `0` on a first setup |
| Operating system: this guide covers macOS and Linux; Windows is out of scope because its commands are POSIX | `uname -s` prints `Darwin` or `Linux` |
| TLS of `python3`: the `python3` that the registration in section 3.6 runs verifies certificates of `api.github.com` | `python3 -I -c "import urllib.request; print(urllib.request.urlopen('https://api.github.com/zen', timeout=10).status)"` prints `200` and nothing else is needed. On `CERTIFICATE_VERIFY_FAILED`, pick `<bundle>` from the table below and repeat the command with `SSL_CERT_FILE=<bundle>` in front; it MUST print `200`. The criterion proves the `python3` of the human terminal, not the broker process, which unit A-10 measures (M4, with a call that reaches the API) |

CA bundle per system (the `<bundle>` of the TLS row):

| System | `<bundle>` path | Status | Done-criterion |
| :--- | :--- | :--- | :--- |
| macOS | `/etc/ssl/cert.pem` | Measured 2026-11-25: the file exists and the TLS row prints `200` with it | `test -f /etc/ssl/cert.pem; echo $?` prints `0` |
| Debian / Ubuntu | `/etc/ssl/certs/ca-certificates.crt` | Not measured on this machine | The TLS row prints `200` with this path in `SSL_CERT_FILE` |
| RHEL / Fedora | `/etc/pki/tls/certs/ca-bundle.crt` | Not measured on this machine | The TLS row prints `200` with this path in `SSL_CERT_FILE` |

A path that does not exist on the machine is never passed in `SSL_CERT_FILE`. Measured 2026-11-25 on macOS: a python.org framework `python3` (3.13 and 3.14) raises `CERTIFICATE_VERIFY_FAILED` without the variable because it has no `etc/openssl/cert.pem`; with `SSL_CERT_FILE=/etc/ssl/cert.pem` it prints `200`.

## 3. Steps

### 3.1 Create the GitHub App and install it on the nucleus only (ADR-0025 D4)

| # | Operation | Target | Done-criterion |
| :--- | :--- | :--- | :--- |
| 1 | Create a GitHub App under the owner account (GitHub Settings, Developer settings, GitHub Apps, New GitHub App) | The App named by the human | The App's settings page opens |
| 2 | Set Repository permissions: **Contents** = Read and write; **Pull requests** = Read and write; **Metadata** = Read-only; **Dependabot alerts** = Read-only (ADR-0031); **Workflows** = Read and write (ADR-0035) | App permissions | The permissions list shows exactly these five entries |
| 3 | Leave **Administration** (and every permission not listed in step 2) at "No access" | App permissions | `Administration` is absent from the permissions list |
| 4 | Install the App on the nucleus repository only (installation target "Only select repositories", one repository) | Nucleus repository | The installation page lists one repository, the nucleus |
| 5 | Copy the **App ID** from the App's settings page and the **installation ID** from the installation page URL | `app_id`, `installation_id` for step 3.4 | Both are numbers held by the human, not pasted into chat |

The **Workflows** permission stays for `push_branch`; `merge_pr` refuses a pull request that changes `.github/workflows/` (ADR-0040 sections 2.5 and 2.8).

For an App that already exists (created before ADR-0031), the human adds the new permission instead of creating the App:

| # | Operation | Target | Done-criterion |
| :--- | :--- | :--- | :--- |
| 1 | In the App's settings page, under Repository permissions, set **Dependabot alerts** = Read-only and save (ADR-0031 section 2.1, row "Permission") | App permissions | The App's permissions list shows **Dependabot alerts** = Read-only |
| 2 | Accept the permission request on the installation (the installation page of the nucleus repository; ADR-0031 section 3, negative consequences) | Installation | The installation's permission list shows **Dependabot alerts**: Read-only |

For an App that already exists (created before ADR-0035), the human adds the Workflows permission instead of creating the App:

| # | Operation | Target | Done-criterion |
| :--- | :--- | :--- | :--- |
| 1 | In the App's settings page, under Repository permissions, set **Workflows** = Read and write and save (ADR-0035 section 2.1, row "Permission") | App permissions | The App's permissions list shows **Workflows** = Read and write |
| 2 | Accept the permission request on the installation (the installation page of the nucleus repository; ADR-0035 section 3, negative consequences) | Installation | The installation's permission list shows **Workflows**: Read and write |

### 3.2 Place the App private key (path read by the broker: `keys/app_private_key.pem`, `scripts/github_broker.py`, `Broker.app_jwt`)

| # | Operation | Target | Done-criterion |
| :--- | :--- | :--- | :--- |
| 1 | Run `mkdir -p -m 700 ~/.config/agents-broker/keys` | Broker home and key directory | `stat -f '%Lp' ~/.config/agents-broker/keys` prints `700` (Linux: `stat -c '%a'`) |
| 2 | On the App's settings page, press "Generate a private key"; the browser downloads one `.pem` file | App private key | A `.pem` file exists in the downloads directory |
| 3 | Run `mv <downloaded-file>.pem ~/.config/agents-broker/keys/app_private_key.pem` | `keys/app_private_key.pem` | `test -f ~/.config/agents-broker/keys/app_private_key.pem; echo $?` prints `0`; `test ! -e <downloaded-file>.pem; echo $?` prints `0` |
| 4 | Run `chmod 600 ~/.config/agents-broker/keys/app_private_key.pem` | Key file mode | `stat -f '%Lp' ~/.config/agents-broker/keys/app_private_key.pem` prints `600` (Linux: `stat -c '%a' ~/.config/agents-broker/keys/app_private_key.pem`) |
| 5 | Run `openssl rsa -in ~/.config/agents-broker/keys/app_private_key.pem -noout >/dev/null 2>&1; echo $?` | Key parses as an RSA key | Prints `0` (no key content is printed) |

### 3.3 Generate the tag-signing key (ADR-0025 D6-detail; the human generates it, never the agent, RV-15)

This section holds only until `v4.45.0` verifies. After that, no step of this guide generates or keeps this key, so skip the section: the key lives only as the secret `RELEASE_SIGNING_KEY` of the environment `release` (`workflows/repository_hardening_workflow.md`, Phase 10 step (4)), and the human deletes the local copy in section 3.8.

| # | Operation | Target | Done-criterion |
| :--- | :--- | :--- | :--- |
| 1 | Run `ssh-keygen -t ed25519 -N "" -C agents-broker -f ~/.config/agents-broker/keys/tag_signing`. The passphrase is empty because neither the installed broker nor the job of `release.yml` can type one | `keys/tag_signing` and `keys/tag_signing.pub` | `test -f ~/.config/agents-broker/keys/tag_signing && test -f ~/.config/agents-broker/keys/tag_signing.pub; echo $?` prints `0` |
| 2 | Run `chmod 600 ~/.config/agents-broker/keys/tag_signing` | Private key mode | `stat -f '%Lp' ~/.config/agents-broker/keys/tag_signing` prints `600` (Linux: `stat -c '%a' ~/.config/agents-broker/keys/tag_signing`) |
| 3 | Print the public key fingerprint: `ssh-keygen -lf ~/.config/agents-broker/keys/tag_signing.pub` | Fingerprint A | One line `256 SHA256:... agents-broker (ED25519)`; the human notes the `SHA256:` value |
| 4 | Print the fingerprint of the key in the signer list: `cut -d' ' -f3- config/allowed_signers \| ssh-keygen -lf -` | Fingerprint B (line `agents-broker namespaces="git" <public key>`, landed by unit A-06) | One line; the `SHA256:` value equals fingerprint A |

**If fingerprint B differs from fingerprint A**: the line in `config/allowed_signers` holds another key. The human gives the agent only the **public** key value (the second and third fields of `keys/tag_signing.pub`); the agent replaces the key value in the line and keeps the prefix `agents-broker namespaces="git"`. Then step 4 is repeated until the fingerprints match. The private key `keys/tag_signing` is never pasted, printed or sent.

Check of the signer line: `grep -c "^agents-broker namespaces=\"git\"" config/allowed_signers` prints `1`.

### 3.4 Write `config.json`

The human creates `~/.config/agents-broker/config.json` as a JSON object with these fields. `scripts/github_broker.py` reads them as listed; the values are the human's.

| Field | Meaning | Read at |
| :--- | :--- | :--- |
| `app_id` | App ID from step 3.1.5; required, digits only (used as the JWT `iss`) | `load_config`, `Broker.app_jwt` |
| `installation_id` | Installation ID from step 3.1.5; required, digits only | `load_config`, `Broker.installation_token` |
| `repository` | The nucleus repository as `owner/name`; required; must match `[\w.-]+/[\w.-]+` | `load_config`, `Broker.__init__` |
| `required_checks` | JSON list with the names of the 3 required check runs that `merge_pr` requires in `success` (ADR-0025 D4); not validated at startup, but `merge_pr` is refused when it is not configured | `Broker._failing_checks` (called by `Broker.merge_pr`) |
| `root_commits` | Non-empty JSON list of 40-hex commit SHAs: the value of `git rev-list --max-parents=0 HEAD` run in a clone of the repository with `main` at the tip. NEVER use `--all`, which would also list roots of foreign refs fetched into the clone. Required by `push_branch` only; the other tools are unaffected | `Broker._assert_roots_known` (called by `Broker.push_branch`) |

Why `root_commits` exists: `push_branch` refuses a push whose history shares no root commit with the configured repository, which stops an accidental push of another project; it is not a boundary, because whoever writes the object store can build a commit on a known root. The broker has no source of the genuine roots other than this list, so the human writes it once.

| # | Operation | Target | Done-criterion |
| :--- | :--- | :--- | :--- |
| 1 | Create `~/.config/agents-broker/config.json` with the five fields | `config.json` | `test -f ~/.config/agents-broker/config.json; echo $?` prints `0` |
| 2 | Run `chmod 600 ~/.config/agents-broker/config.json` | File mode | `stat -f '%Lp' ~/.config/agents-broker/config.json` prints `600` (Linux: `stat -c '%a' ~/.config/agents-broker/config.json`) |
| 3 | Run `python3 -I -c 'import json,re,sys; c=json.load(open(sys.argv[1])); ok=all(c.get(k) for k in ("app_id","installation_id","repository")) and all(re.fullmatch(r"[0-9]+", str(c.get(k, ""))) for k in ("app_id","installation_id")) and isinstance(c.get("required_checks"),list) and len(c["required_checks"])==3 and isinstance(c.get("root_commits"),list) and len(c["root_commits"])>0 and all(isinstance(s,str) and re.fullmatch(r"[0-9a-fA-F]{40}", s) for s in c["root_commits"]); sys.exit(0 if ok else 2)' ~/.config/agents-broker/config.json; echo $?` | Field presence, numeric `app_id` and `installation_id`, shape, and `root_commits` as a non-empty list of 40-hex strings; no value printed | Prints `0` |

### 3.5 Install the broker with `scripts/install_broker.py`

**Contract this guide defines for unit A-04** (basis: ADR-0025 D5; `tests/test_install_broker.py` is A-04's check):

| Item | Contract |
| :--- | :--- |
| Run from | A fresh clone of the repository in a new directory that the sandbox cannot write (step 1), never the checkout an agent works in: a sandboxed process can write `scripts/install_broker.py` and the git configuration there, and this step runs outside the sandbox (`H-011`, `RA-19` (3)) |
| Flags | Exactly one of `--tag vX.Y.Z` or `--commit <40-hex SHA of an ancestor of the local main ref>`; neither or both is an error |
| `--tag vX.Y.Z` | Verifies the tag signature against `config/allowed_signers`, then copies `scripts/github_broker.py` from `git show <tag>:`, never from the working tree |
| `--commit <sha>` | First bootstrap, or a fix on `main` that has no signed tag yet: the human names an ancestor of the local `main` ref; copies `scripts/github_broker.py` from `git show <sha>:`, never from the working tree |
| Destination | `~/.config/agents-broker/` (file `github_broker.py`) |
| Exit `0` | The file was copied |
| Exit `2` | The tag has no valid signature or is invalid; or the commit is not an ancestor of the local `main` ref |
| Graph server (unit M-18) | The same invocation also installs `graph_mcp.py`, `graph_query.py`, `graph_battery.py`, `graph_first_guard.py` and `_root.py`, flat, into `$AGENTS_GRAPH_HOME` or `~/.config/agents-graph` (not `~/.config/agents-broker/`), read from the same validated ref with the same verification. After success it prints `[install_broker] register it (run this yourself):` and the `claude mcp add` line for `agents-graph`; it never runs that line |

| # | Operation | Target | Done-criterion |
| :--- | :--- | :--- | :--- |
| 1 | Run `mkdir ~/agents-broker-install` (it fails when the directory exists: remove that directory first), then `cd ~/agents-broker-install`, then `git clone https://github.com/<owner/name>.git nucleus`, then `cd nucleus`. For `--commit`, `<SHA>` is a commit of the clone's `main` | Fresh clone `~/agents-broker-install/nucleus`, with its own `main` ref and tags | `git status --porcelain` prints nothing; for `--commit`, `git merge-base --is-ancestor <SHA> refs/heads/main; echo $?` prints `0` |
| 2 | In that clone, run `python3 scripts/install_broker.py --tag vX.Y.Z`. For the first bootstrap, or for a fix that is on `main` and has no tag yet, run `python3 scripts/install_broker.py --commit <40-hex SHA of an ancestor of the clone's main ref>` | `~/.config/agents-broker/github_broker.py` | Exit `0`; `test -f ~/.config/agents-broker/github_broker.py; echo $?` prints `0` |
| 3 | Negative control: run `python3 scripts/install_broker.py --tag v0.0.0; echo $?` (a tag that does not exist and carries no valid signature) | Installer refusal | Prints `2` |
| 4 | Run `cd ~`, then `rm -r -f ~/agents-broker-install`. Restart Claude Code, because a running session keeps the broker process it started | The clone of step 1 | `test -e ~/agents-broker-install; echo $?` prints `1` |

### 3.6 Register the broker at local scope in the nucleus (ADR-0040 section 2.4, amending ADR-0025 D2)

Run every step of this section from the root of the nucleus checkout, never from the temporary clone of section 3.5: local scope belongs to the directory where the command runs, and the clone is deleted. A session opened in another project does not see the broker, which is the purpose. An existing user-scope registration is removed first, in section 3.8.

| # | Operation | Target | Done-criterion |
| :--- | :--- | :--- | :--- |
| 1 | Run `claude mcp add --scope local agents-broker --env AGENTS_BROKER_HOME="$HOME/.config/agents-broker" -- python3 "$HOME/.config/agents-broker/github_broker.py"` | Local-scope registration `agents-broker` (stdio server; `python3`; the variable `AGENTS_BROKER_HOME`, read by `broker_home` in `scripts/github_broker.py`). Only when the TLS row of section 2 needed the variable, the command carries `--env SSL_CERT_FILE=<bundle>` after `--env AGENTS_BROKER_HOME=...` and before `--`, and the server name stays before the first `--env`. Without the variable the command does not change. Neither form at local scope has been run (not measured) | Exit `0`, and `claude mcp get agents-broker` shows the local scope; when the variable was needed, it also lists `AGENTS_BROKER_HOME` and `SSL_CERT_FILE` under `Environment` |
| 2 | Run `claude mcp list` | Registered servers | The output contains a line for `agents-broker` |
| 3 | Run `grep -c agents-broker claude/mcp.json` | Project template stays free of the broker (ADR-0025 D2; never in the project `.mcp.json`) | Prints `0` |
| 4 | Run `AGENTS_BROKER_HOME="$HOME/.config/agents-broker" python3 "$HOME/.config/agents-broker/github_broker.py" </dev/null; echo $?` | Broker starts, reads `config.json`, exits when stdin closes | Prints `0` (`2` means `config.json` is missing or invalid, or `app_id` or `installation_id` is not digits only after Q-15; `main` in `scripts/github_broker.py` returns `2` when `load_config` refuses) |
| 5 | From the nucleus checkout root, run `python3 scripts/install.py` (host form: `python3 .agents/scripts/install.py`, `agents.md` section 0, Command paths). Then restart Claude Code; the restart is the installer's own request ("Restart the Claude Code session to load it", `scripts/install.py` line 625), not a measured requirement | The whole nucleus installer run: it merges the `sandbox` and `permissions` keys of `claude/settings.hooks.json` into `.claude/settings.json` (`denyRead` of `~/.config/agents-broker` and `~/.claude.json`; `permissions.deny` of `Read`, `Edit` and `Write` for both; ADR-0025 D3). It also rewrites `.bridge_claude.lock`, links commands and agents, installs git hooks and prints advisories | `python3 -I -c "import json,sys; s=json.load(open('.claude/settings.json')); d=s['sandbox']['filesystem']['denyRead']; p=s['permissions']['deny']; m=[e for e in ('~/.config/agents-broker','~/.claude.json') if e not in d]+[f'{o}({t})' for o in ('Read','Edit','Write') for t in ('~/.config/agents-broker/**','~/.claude.json') if f'{o}({t})' not in p]; print(len(m)); sys.exit(1 if m else 0)"` prints `0` and exits `0` (it exits `1` when any of the eight entries is missing). The criterion proves the file, not the loaded sandbox, which `docs/sprints/060-core-pipeline/BROKER_MEASUREMENT.md` M1 measures (unit A-10) |

### 3.7 Register the read-only graph MCP server at user scope (units M-04 and M-18, RV-28)

This section runs in Sprint 061, after installing from the signed 060 tag (section 3.5): `install_broker.py` refuses a commit that is not on `main`, and the graph server reaches `main` only with the 060 deployment. This guide states nothing about the server's behaviour beyond the plan rows M-04 and M-18.

| # | Operation | Target | Done-criterion |
| :--- | :--- | :--- | :--- |
| 1 | Run `test -f ~/.config/agents-graph/graph_mcp.py; echo $?` (or the same path under `$AGENTS_GRAPH_HOME` when set; precondition: the file installed by `install_broker.py` per M-18) | Installed server file | Prints `0`; if it prints `1`, stop: repeat section 3.5 steps 1 to 4 |
| 2 | Run the `claude mcp add --scope user agents-graph -- python3 <graph dir>/graph_mcp.py --root <repository root>` line that `install_broker.py` printed after `[install_broker] register it (run this yourself):`, with `--root` set to the checkout to query, because the printed line names the temporary clone of section 3.5 | User-scope registration `agents-graph` with `--root <repository root>` | Exit `0` |
| 3 | Run `claude mcp list` | Registered servers | The output contains a line for `agents-graph` |
| 4 | From the nucleus checkout root, run `python3 scripts/install.py` (host form: `python3 .agents/scripts/install.py`, `agents.md` section 0, Command paths). Then restart Claude Code, as in section 3.6 step 5 | Registration of the `graph_first_guard.py` hook in `.claude/settings.json`. In the nucleus, `install.py` writes the hook entry (`PreToolUse`, matcher `Grep\|Bash`) only when `graph_first_guard.py` exists under `$AGENTS_GRAPH_HOME` or `~/.config/agents-graph` at that moment (`nucleus_settings_block`), so step 1 comes first. In a host, the entry comes from the template `claude/settings.hooks.json` | `grep -c graph_first_guard .claude/settings.json` prints `1` |

Arguments and environment of this server are fixed by `scripts/graph_mcp.py` (unit M-04).

### 3.8 Reinstall the broker and delete the local signing key, after `v4.45.0` verifies (ADR-0040 sections 2.2 and 2.6; plan D8, D12)

Human only. Until then the installed broker is the fallback for publishing. After it, the new copy has no tag operation and refuses to merge a pull request that changes `.github/workflows/`, and the signing key no longer needs to be on this machine.

**Condition to start (both required).** The step `Push` of the `release.yml` run for `v4.45.0` succeeded, and the installed broker did not create that tag. When only the later step `Release` failed, the condition holds: the human first creates the Release on the web from that tag (`release_tagging` in `workflows/deployment_workflow.md`). `verify-tag` alone is not enough, because a tag signed by the fallback with the same key verifies too. If the fallback was used, stop: delete nothing and reinstall nothing (ADR-0040 section 2.6).

Steps (a) and (h) use `gh`, logged in, in the human terminal. Run the steps in this order.

| # | Operation | Target | Done-criterion |
| :--- | :--- | :--- | :--- |
| a | Run `gh run list --repo <owner/name> --workflow release.yml --limit 5`, then `gh run view <run-id> --repo <owner/name> --json jobs --jq '.jobs[].steps[] \| "\(.name) \(.conclusion)"'`; or open the run on the repository's Actions page | The run of `release.yml` for `v4.45.0` | The step `Push` shows `success`, and the Release `v4.45.0` exists on the repository's Releases page |
| b | From the nucleus checkout root, run `claude mcp get agents-broker` and note whether its environment has `SSL_CERT_FILE`, and its value | Current registration | The human holds the value, or knows there is none; the new registration must carry the same value |
| c | Run section 3.5 step 1 (fresh clone). In that clone, run `git -c gpg.format=ssh -c gpg.ssh.allowedSignersFile=config/allowed_signers verify-tag v4.45.0` | Tag `v4.45.0` | Exit `0`. When it fails, stop |
| d | In that clone, run section 3.5 step 2 with `--tag v4.45.0`, then step 3 (negative control). The run also updates the installed graph server files; do not run the `agents-graph` registration line it prints when that server is already registered | `~/.config/agents-broker/github_broker.py` | Step 2 exits `0`; step 3 prints `2` |
| e | Run the command of block (e) below | Installed copy | It prints exactly `['dependabot_alert', 'merge_pr', 'open_pr', 'pr_status', 'push_branch']` |
| f | From the nucleus checkout root, run `claude mcp remove agents-broker -s user`, then section 3.6 step 1, with the `SSL_CERT_FILE` value of (b) when there was one | Registration `agents-broker` | Both commands exit `0`; `claude mcp get agents-broker` shows the local scope |
| g | Run section 3.5 step 4 (remove the clone, restart Claude Code), then `claude mcp list` in the nucleus checkout | Clone and new session | The list contains `agents-broker`, and a new session lists the five tools |
| h | Last, because it cannot be undone and GitHub does not return the value of a secret. First run `gh secret list --env release --repo <owner/name>`. Only when it shows `RELEASE_SIGNING_KEY`, run `rm -f ~/.config/agents-broker/keys/tag_signing ~/.config/agents-broker/keys/tag_signing.pub` | The local signing key; delete nothing else in `keys/`, because the broker needs the App private key | `test ! -e ~/.config/agents-broker/keys/tag_signing` and `test ! -e ~/.config/agents-broker/keys/tag_signing.pub` both exit `0` |
| i | Continue with step (12) of Phase 10 of `workflows/repository_hardening_workflow.md` (remove the broker App from the bypass actors) | Ruleset `version-tags-create` | The done-criterion of that step (12) |

If the secret `RELEASE_SIGNING_KEY` is lost after step (h), a new key is needed, and hosts must first receive its public part in `config/allowed_signers`. This guide does not cover that rotation.

Block (e), the same on macOS and Linux:

```bash
printf '%s\n' '{"jsonrpc":"2.0","id":1,"method":"tools/list"}' | AGENTS_BROKER_HOME="$HOME/.config/agents-broker" python3 "$HOME/.config/agents-broker/github_broker.py" | python3 -I -c 'import json,sys; print(sorted(t["name"] for t in json.load(sys.stdin)["result"]["tools"]))'
```

## 4. Verify it worked

Run from the nucleus checkout root.

```bash
test "$(stat -f '%Lp' ~/.config/agents-broker/keys/app_private_key.pem)" = 600; echo $?  # Linux: stat -c '%a' ~/.config/agents-broker/keys/app_private_key.pem
grep -c "^agents-broker namespaces=\"git\"" config/allowed_signers
grep -c agents-broker claude/mcp.json
claude mcp list
```

Expected output: `0`, `1`, `0`, then a server list that contains `agents-broker`.

Only while `keys/tag_signing` exists (before section 3.8 step (h)), this command prints `0`:

```bash
test "$(stat -f '%Lp' ~/.config/agents-broker/keys/tag_signing)" = 600; echo $?  # Linux: stat -c '%a' ~/.config/agents-broker/keys/tag_signing
```

## 5. What the agent never does

Source: ADR-0025 section 3 (last row), D3, D5, D6-detail; ADR-0040 sections 2.2, 2.4 and 2.6.

| The agent never | Reason (source) |
| :--- | :--- |
| Creates or installs the GitHub App | Human step (ADR-0025 section 3, last row) |
| Generates, reads or prints the App private key or `keys/tag_signing` | D3; D6-detail (RV-15); `RA-09` |
| Reads `~/.config/agents-broker/**` or `~/.claude.json` | `permissions.deny` of D3 |
| Runs `scripts/install_broker.py` | Human step; D5 |
| Installs the broker from the working tree | D5 (install reads `git show <tag>:` or a named `main` commit) |
| Registers the broker in `claude/mcp.json` or the project `.mcp.json` | D2 |
| Writes anything into `config/allowed_signers` except the public-key value the human pastes | D6-detail |
| Receives the installation token | D1 (the token reaches only the broker process and its `git push` child) |
| Generates, reads, uploads or deletes the signing key or the deploy key | ADR-0040 section 2.2 (the agent does not read the signing key); section 3 (the human sets both secrets and deletes the local files); `RA-09` |
| Runs any step of section 3.8 | ADR-0040 sections 2.4, 2.6 and 3 (the human deletes the key, reinstalls and registers) |

## 6. Measurement handoff

After sections 3.1 to 3.6 are done, unit A-10 records `docs/sprints/060-core-pipeline/BROKER_MEASUREMENT.md` M1-M4. That file measures the Sprint 060 broker, not the five-operation broker or the local-scope registration. Boundary claims are limited to the set that file enumerates (`RA-19`). This guide makes no boundary claim.

## 7. If something goes wrong

| Symptom | Likely cause | Fix |
| :--- | :--- | :--- |
| Step 3.6.4 prints `2` | `config.json` missing, not valid JSON, lacks `app_id`, `installation_id` or `repository`, or holds an `app_id` or `installation_id` that is not digits only (after Q-15) (`scripts/github_broker.py`, `load_config`) | Repeat section 3.4 and its step 3 |
| `install_broker.py` exits `2` with `--tag` | The tag has no valid signature against `config/allowed_signers` | While `keys/tag_signing` exists, compare fingerprints (section 3.3 steps 3-4). After its deletion, stop and report the tag. Do not bypass with `--commit` for a tag |
| `install_broker.py` exits `2` with `--commit` | The commit is not an ancestor of the local `main` ref | Make a new clone (section 3.5 step 1), then name a 40-hex SHA that is an ancestor of its `main` ref |
| `merge_pr` is refused with "`required_checks` is not configured" | The field is absent or empty (`scripts/github_broker.py`, `Broker._failing_checks`) | Add the field (section 3.4) and restart Claude Code |
| `push_branch` is refused with "push refused: `root_commits` in config.json must be a non-empty list of 40-hex commit SHAs" | The `root_commits` field is absent, empty, not a list, or holds an entry that is not a string of exactly 40 hex characters (`scripts/github_broker.py`, `Broker._assert_roots_known`) | Add the field (section 3.4) with the output of `git rev-list --max-parents=0 HEAD` run in a clone with `main` at the tip, repeat section 3.4 step 3 (prints `0`) and restart Claude Code, because the broker reads `config.json` only at startup |
| `push_branch` is refused with a message containing "not listed in `root_commits` (a foreign history)" | The branch has a root commit that is not in `root_commits`: the branch shares no root with the configured repository, or the list is incomplete (`Broker._assert_roots_known`) | Compare the root SHAs named in the message with `git rev-list --max-parents=0 HEAD` on `main` of the repository. When the branch is a foreign history, do not push it. When a genuine root is missing, add it (never use `--all`), then restart Claude Code |
| `push_branch` is refused with "cannot read the tip of" the branch | The branch `refs/heads/<branch>` does not exist in the repository the broker runs in (`read_branch_tip`) | Create the branch locally with at least one commit, then repeat the push |
| `push_branch` is refused with "cannot list the root commits of" the branch | The commit or its history cannot be read, for example in a shallow clone (`Broker._assert_roots_known`) | Fetch the full history (`git fetch --unshallow` in a shallow clone), then repeat the push |
| A broker call returns `<operation> failed: URLError` | The `python3` of the registration does not verify TLS | Run the TLS row of section 2 and pick the `<bundle>`; for a registration made at local scope, run `claude mcp remove agents-broker -s local` from the nucleus checkout root; repeat section 3.6 step 1 with `--env SSL_CERT_FILE=<bundle>`; restart Claude Code, because the broker process keeps the environment the session launched it with |
| A broker call returns `installation token request failed: HTTP 401` | GitHub refuses the App JWT: `app_id` is not the App ID of the App settings page, or `keys/app_private_key.pem` is not one of the keys that page lists (`scripts/github_broker.py`, `Broker.installation_token`) | Run two checks in the human terminal and paste no value into chat. (1) `python3 -I -c 'import json,sys; print(json.load(open(sys.argv[1]))["app_id"])' ~/.config/agents-broker/config.json` prints the App ID of the App settings page. (2) `openssl rsa -in ~/.config/agents-broker/keys/app_private_key.pem -pubout -outform DER \| openssl sha256 -binary \| openssl base64` prints a 44-character base64 value equal to the text after `SHA256:` in one of the fingerprints listed under "Private keys" on that page. When either differs, correct `config.json` or place the key again (section 3.2), then restart Claude Code, because the broker reads `config.json` only at startup. Done when both match and the next broker call does not return `HTTP 401` |
| `claude mcp list` in the nucleus checkout root has no `agents-broker` line | The registration ran from another directory or failed | Re-run section 3.6 step 1 from the nucleus checkout root; done when `claude mcp list` there contains `agents-broker` |
| A session or `claude mcp list` in another directory shows no broker | Expected: the registration is at local scope (section 3.6) | None. To use the broker, open the session in the nucleus checkout root |
| `merge_pr` is refused with "merge_pr refused: the pull request changes `.github/workflows`" | The pull request changes a workflow, or its branch is behind a workflow change of `main` (ADR-0040 section 2.5) | For a changed workflow, the human merges the pull request on the web with a merge commit. When the branch is only behind `main`, update the branch first, then repeat `merge_pr` |
| `merge_pr` is refused with "merge_pr refused: cannot read the tree of `.github/workflows`" | A GitHub read of the tree at the pull request head or at the tip of `main` failed, or its reply was not usable; the text after the colon names the cause (`scripts/github_broker.py`, `Broker._assert_workflows_unchanged`) | Correct that cause, then repeat `merge_pr`; done when the call no longer returns this message |

---
*See also: `docs/architecture/GITHUB_BROKER_BLUEPRINT.md` (Reference), `docs/decisions/ADR-0025-github-app-broker.md` and `docs/decisions/ADR-0040-release-in-actions.md` (Explanation).*
