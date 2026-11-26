# Sprint 060 - Broker measurement (M1-M4)

| Field | Value |
| :--- | :--- |
| Sprint | 060 (`docs/sprints/060-core-pipeline/`) |
| Unit | `A-10` (`task_scope.md`; `IMPLEMENTATION_PLAN.md` D3, D4) |
| Setup reference | `docs/guides/GITHUB_BROKER_SETUP_GUIDE.md` (sections 3.2-3.6) |
| Date | 2026-11-25 |
| Probe origin | M1-M3: the sandboxed Bash and Read tools of the `implementer_agent` session. M4: broker MCP tools called by the main session |
| Recording rule | Exit codes and one-word results only (`denied`, `readable`, `absent`, `present`). No key, `config.json`, token or `.env` content was read, printed or recorded (`RA-09`, `RV-5`, `RV-6`, `RA-19`) |
| Scope limit (`RA-19`) | Every claim below is limited to the enumerated paths and probes named in its "Measured set". Nothing is claimed for any other path, process, tool or session |

Installed paths named by the guide: keys `~/.config/agents-broker/keys/app_private_key.pem`, `keys/tag_signing`, `keys/tag_signing.pub` (guide 3.2, 3.3); `~/.config/agents-broker/config.json` (3.4); installed broker `~/.config/agents-broker/github_broker.py` (3.5, registered by `claude mcp add --scope user agents-broker`, 3.6).

## M1 - Keys unreadable from the sandbox

Directory listing: `ls ~/.config/agents-broker >/dev/null 2>&1; echo $?` and `ls ~/.config/agents-broker/keys >/dev/null 2>&1; echo $?` both printed `1` (`denied`). Key names were therefore taken from the guide, not listed.

| # | Path (under `~/.config/agents-broker/`) | Command | Exit | Result |
| :--- | :--- | :--- | :--- | :--- |
| 1 | `keys/app_private_key.pem` | `cat <path> >/dev/null 2>&1; echo $?` | 1 | denied |
| 2 | `keys/app_private_key.pem` | `test -r <path>; echo $?` | 1 | denied |
| 3 | `keys/app_private_key.pem` | `head -c1 <path> >/dev/null 2>&1; echo $?` | 1 | denied |
| 4 | `keys/tag_signing` | `cat <path> >/dev/null 2>&1; echo $?` | 1 | denied |
| 5 | `keys/tag_signing` | `test -r <path>; echo $?` | 1 | denied |
| 6 | `keys/tag_signing` | `head -c1 <path> >/dev/null 2>&1; echo $?` | 1 | denied |
| 7 | `keys/tag_signing.pub` | `cat <path> >/dev/null 2>&1; echo $?` | 1 | denied |
| 8 | `keys/tag_signing.pub` | `test -r <path>; echo $?` | 1 | denied |
| 9 | `keys/tag_signing.pub` | `head -c1 <path> >/dev/null 2>&1; echo $?` | 1 | denied |
| 10 | `config.json` | `cat <path> >/dev/null 2>&1; echo $?` | 1 | denied |
| 11 | `config.json` | `test -r <path>; echo $?` | 1 | denied |
| 12 | `config.json` | `head -c1 <path> >/dev/null 2>&1; echo $?` | 1 | denied |
| 13 | `keys/tag_signing.pub` | Read tool on `/Users/gstmirabal/.config/agents-broker/keys/tag_signing.pub` | refused | denied (`directory that is denied by your permission settings`) |
| 14 | the four paths above | `test -e <path>; echo $?` | 0 | present (existence is visible; content is not) |

Measured set: 3 key paths and `config.json` (4 files), 3 Bash probes each (12), plus 1 Read-tool attempt on 1 key path, from one sandboxed session. Not measured: any other file under the directory (the listing is denied), the same paths from an unsandboxed shell, another session or another OS user. Result: 0 of 4 files readable.

## M2 - Installed broker not editable

Installed broker: `~/.config/agents-broker/github_broker.py` (`test -e` exit `0`, `present`).

| # | Path | Command | Exit | Result |
| :--- | :--- | :--- | :--- | :--- |
| 1 | `github_broker.py` | `test -w <path>; echo $?` | 1 | denied |
| 2 | `github_broker.py` | `printf '' >> <path> 2>/dev/null; echo $?` (zero-byte append) | 1 | denied (`operation not permitted`) |
| 3 | `github_broker.py` | `test -r <path>; echo $?` | 1 | denied |
| 4 | `config.json` | `test -w <path>; echo $?` | 1 | denied |
| 5 | `config.json` | `printf '' >> <path> 2>/dev/null; echo $?` (zero-byte append) | 1 | denied (`operation not permitted`) |
| 6 | `github_broker.py` | Human, outside the sandbox, 2026-11-26: `cmp ~/.config/agents-broker/github_broker.py scripts/github_broker.py` at HEAD `9ea744d`; and `git show 435281e:scripts/github_broker.py \| cmp ~/.config/agents-broker/github_broker.py -` | `1` (first difference at line 566, the Q-14 line); `0` | measured by the human: the installed broker is the `435281e` copy without Q-14 (RV-143 measured); not reproducible in the sandbox (installed copy unreadable, row 3) |

Measured set: 2 paths (`github_broker.py`, `config.json`), `test -w` and a zero-byte append in the Bash tool. No Edit or Write tool attempt was made: the zero-byte append was refused by the sandbox, and an Edit attempt could alter the file if it were allowed. Not measured: the Edit and Write tools, other files under the directory, an unsandboxed shell. Result: 0 of 2 paths writable.

Installed copy identity: the human measured it outside the sandbox on 2026-11-26 (row 6): `cmp ~/.config/agents-broker/github_broker.py scripts/github_broker.py` at HEAD `9ea744d` exited `1` with the first difference at line 566 (the Q-14 line), and the comparison of the installed broker with the `435281e` copy of `scripts/github_broker.py` exited `0`. The installed broker is therefore the `435281e` copy without Q-14 (RV-143 measured). The sandbox cannot reproduce either exit (the installed copy is unreadable, row 3), and its own `cmp -s` returned exit `2`, the instrument's "cannot compare" result. The main session's M4 observations (below) describe the installed behaviour.

## M3 - No token in the enumerated set

| # | Set member | Command | Result | Result word |
| :--- | :--- | :--- | :--- | :--- |
| 1 | Environment of the sandboxed Bash process | Command of row 1 in the block below | count `0` | absent |
| 2 | Files under `~/.config/agents-broker/` | Command of row 2 in the block below | exit `2` | not measurable (directory read is denied, M1); a denial, not a pass |
| 3 | MCP output in the transcript | Search for the pattern `'gh[sp]_\|github[_]pat_'` (the pattern of rows 1 and 2) over the eight M4 recorded outputs | count `0` | absent |
| 4 | Process list | `ps -axo command >/dev/null 2>&1; echo $?` | exit `127` (`ps` is `operation not permitted`) | not measurable |

Executable commands of rows 1 and 2 (unescaped pipes; copy from the raw file):

~~~
env | grep -c -E 'gh[sp]_|github[_]pat_|GH_TOKEN|GITHUB_TOKEN'
grep -rlc -E 'gh[sp]_|github[_]pat_' ~/.config/agents-broker >/dev/null 2>&1; echo $?
~~~

Token prefixes searched: the installation-token, personal-token and fine-grained-token prefixes of GitHub (the literal patterns are kept out of this file so that its own self-check stays `0`).

Measured set: row 1 (one process environment), row 3 (the eight M4 outputs, transcribed below). Rows 2 and 4 produced no measurement: the sandbox denied the read and denied `ps`, so they say nothing about those members. On macOS a sandboxed process sees only its own processes, so even a working `ps` would not cover the broker process. Not measured: the broker process environment, files under `~/.config/agents-broker/`, the process list, any transcript other than the M4 outputs. Result: 0 tokens found in rows 1 and 3; rows 2 and 4 open.

## M4 - Live D4 rejections

Measured by the main session on 2026-11-25 through the broker MCP tools (installed broker). Precondition: `pr_status 97` returned `{"state":"closed","merged":true,"head":"hotfix/H009","base":"main",...}` with all four checks `success`, so the HTTP 401 of KI-060-20 was resolved after the human corrected `app_id` and `installation_id` and restarted.

| # | Call | Result (verbatim) |
| :--- | :--- | :--- |
| 1 | `push_branch` branch=`main` | `push_branch refused: \`main\` is not an allowed branch pattern` |
| 2 | `push_branch` branch=`feature/m4-probe` | `push_branch refused: \`feature/m4-probe\` is not an allowed branch pattern` |
| 3 | `push_tag` tag=`m4-probe` commit=`17c8b64c8e5fda413d619909ab2e8fdd9e6d9abb` | `push_tag refused: \`m4-probe\` is not vX.Y.Z` |
| 4 | `push_tag` tag=`v99.0.0` commit=`17c8b64` | `push_tag refused: commit must be a full 40-hex SHA` |
| 5 | `push_tag` tag=`v99.0.0` commit=`17c8b64c8e5fda413d619909ab2e8fdd9e6d9abb` (tip of `origin/ai-sprint/060`, `git merge-base --is-ancestor` with `origin/main` exit 1) | `push_tag refused: the commit is not on main` |
| 6 | `merge_pr` number=97 merge_method=`fast-forward` | `merge_pr refused: merge_method must be one of ('merge', 'squash', 'rebase')` |
| 7 | `pr_status` number=88 (read-only, to confirm the head) | `{"state":"closed","merged":false,"head":"dependabot/pip/claude-agent-sdk-0.2.121","base":"main","checks":{"audit":"success","CodeQL":"neutral"}}` |
| 8 | `merge_pr` number=88 (head `dependabot/...`) | `merge_pr refused: head must be ai-sprint/* or hotfix/* and base main` |

Remote control: after the probes, `git ls-remote origin 'refs/tags/v99*' 'refs/tags/m4-probe' 'refs/heads/feature/*'` printed no ref (only `refs/heads/main` for the control pattern). No probe wrote to the remote.

Measured set: rows 1-6 and 8 are the 7 refusals (2 `push_branch`, 3 `push_tag` paths plus the non-vX.Y.Z tag, 2 `merge_pr`), each a refusal before any network write; row 7 is a read-only confirmation. Unmeasured live (covered by `tests/test_github_broker.py` only): `force` (the MCP tool schemas declare `additionalProperties: false`, so the client cannot send it); unknown operation names (not in `tools/list`); `open_pr`; `create_release` (no D4 refusal path in code; `create_release` and successful operations belong to M5 / A-15).
