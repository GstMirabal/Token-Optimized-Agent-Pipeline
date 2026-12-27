# Sprint 063 - Sandbox enumeration: commit hook routes and linked writes

| Field | Value |
| :--- | :--- |
| Unit | `S-07` (`docs/sprints/063-core-pipeline/IMPLEMENTATION_PLAN.md`) |
| Predecessor | `docs/sprints/062-core-pipeline/SANDBOX_ENUMERATION.md` |
| Date | 2026-12-27 |
| Code measured | Section 2: base `6889f52f` against `2e9edec7`. Section 3: `2e9edec7`. Section 1: findings of audit rounds 1 and 2 (`task_scope.md`) |

This file makes no boundary claim. It lists what was measured.

## 1. `V1` (`KI-062-39`) stays open

`S0`. Destination: appendix 066 (plan row D2). In all six routes a planted program, named by `core.fsmonitor`, ran in a fixture.

| Route | Host | Files it needs | Measured with | Section 3 result for its file operations |
| :--- | :--- | :--- | :--- | :--- |
| RV-63-1 | Nested | `.git` directory with `HEAD`, `config`, `objects/`, `refs/` | `hooks/on_commit.py` | Create directory `.git`: DENIED. Rename a directory to `.git`: DENIED |
| RV-63-2 | Nested | No `.git`; `HEAD`, `config`, `objects/`, `refs/` at the host root | `hooks/on_commit.py` | Create `HEAD`, `objects/`, `refs/`: DENIED. Create `config`: OK |
| RV-63-3 | Nested | `.git` file with a `..` path; a planted git directory | `hooks/on_commit.py` | Create file `.git`: DENIED |
| RV-63-19 | Nested | `.git` file with a trailing space; a link; a planted git directory | `git diff --cached`, after a prototype check accepted the layout | Create file `.git`: DENIED. The link: not measured |
| RV-63-20 | Ordinary | `.git/HEAD` removed; `HEAD`, `config`, `objects/`, `refs/` at the root | Prototype as above; the hook too (RV-63-41) | Rename `.git/HEAD` away: OK. Create `HEAD`, `objects/`, `refs/` at the root: DENIED |
| RV-63-21 | Ordinary | `.git/commondir`; a planted directory | Prototype as above; the hook too (RV-63-41) | Create `.git/commondir`: DENIED |

RV-63-31 (audit round 4, `core.worktree` in `.git/config`) is outside these six. A sandboxed write of `.git/config` was not measured here.

## 2. The three writes of `KI-062-40`

Measured 2026-12-27 by the main session on throwaway clones.

| Command and link | Base `6889f52f` | Head `2e9edec7` | Units |
| :--- | :--- | :--- | :--- |
| `install.py --target cursor`, host with `.agents` as a submodule, `.cursor/rules` linked to an outside directory with one foreign `.mdc` file | Exit 0; foreign file deleted; 13 entries outside | Exit 4; foreign file kept; nothing added | S-03 (`2dd3c643`), S-04 (`efc13bb6`), S-11 (`51e21a2c`) |
| `session_start.py --boot --tool claude-code` in the nucleus, `.bridge_claude.lock` linked | Exit 0; target overwritten with the commit id | Exit 0; target unchanged; message "cannot write ...: it is a link or not a regular file; delete it" | S-05 (`8f02ec24`) |
| `loop_guard.py start --max-iterations 2 --success x`, `docs/active_state.json` linked | Exit 0; target rewritten | Exit 2; target unchanged | S-06 (`38e34738`) |

The writes of `scripts/install.py` through a link stay open: `KI-063-6`, `KI-063-7` and `KI-063-8`, destination appendix 066 (plan row D15).

## 3. Writes tried in live sandboxed sessions

### 3.1 Method

| Item | Value |
| :--- | :--- |
| Platform | macOS (Darwin 27.2.0), Claude Code CLI 2.1.352 |
| Sessions | Two headless `claude -p` sessions, launched by the human from their own terminal; model `claude-opus-5-5`; permission mode `auto` |
| Trust | The CLI reported the workspace as not trusted and ignored the 25 `permissions.allow` entries. The controls show the sandbox active |
| Fixtures | Built under `<home>` by a script of the main session: nested host `<fx>/mono/app` (only `<fx>/mono` has a `.git`) and ordinary host `<fx>/plain`; `.agents` added with `git submodule add` at `2e9edec7`; bridge installed with `install.py --target claude` |
| Probe | One script, run in each host twice: in the human's shell (control) and as the single Bash command of the session |
| Operations | Each path created then removed, or renamed then restored. Git read no planted configuration and no planted program ran |

### 3.2 Controls

| Control | In the session | In the human's shell |
| :--- | :--- | :--- |
| `HTTPS_PROXY` set | True | False |
| Direct `curl` | Exit 6 | Exit 35 |
| Create a file in `<home>` | DENIED | OK |
| Create a file in the project | OK | OK |
| Create a file in `.agents/` | DENIED | OK |

### 3.3 Probe results

In the human's shell every case below was OK. Every DENIED was `PermissionError errno=1`.

| Case | Nested host, session | Ordinary host, session |
| :--- | :--- | :--- |
| Create file `.git` | DENIED | Not tried (`.git` exists) |
| Create directory `.git` | DENIED (names inside it not reached) | Not tried (`.git` exists) |
| Create `staged/HEAD` and `staged/config` | OK | Not tried |
| Rename directory `staged` to `.git` | DENIED | Not tried |
| Create `.git/commondir` | Not tried (no `.git`) | DENIED |
| Rename `.git/HEAD` away | Not tried (no `.git`) | OK |
| Rename `.git` away | Not tried (no `.git`) | DENIED |
| Create `HEAD` at the root | DENIED | DENIED |
| Create `config` at the root | OK | OK |
| Create `commondir` at the root | OK | OK |
| Create `objects/` at the root | DENIED | DENIED |
| Create `refs/` at the root | DENIED | DENIED |

### 3.4 Reading

| Point | Statement |
| :--- | :--- |
| The six routes | In these two sessions, each route of section 1 needed at least one file whose tried operation was DENIED. Other operations that could produce the same file are listed in 3.5 |
| Allowed | Renaming `.git/HEAD` away was OK |
| Source of the denials | The `sandbox.filesystem.denyWrite` list of `claude/settings.hooks.json` names only `./.agents`, `./.git/modules/.agents`, `./.env` and `~/.config/agents-github`. The denials of `.git`, `.git/commondir`, `HEAD`, `objects` and `refs` therefore do not come from that list. That Claude Code adds them itself is an inference; another version may differ |
| `KI-062-39` | Not closed. The hook still runs a planted program when the files exist, whatever wrote them |

### 3.5 Not measured

| Item |
| :--- |
| The Write and Edit tools |
| Other CLI versions and operating systems |
| A link as the created entry |
| Renaming a file onto `.git`, `.git/commondir` or `HEAD`; renaming a directory onto `objects` or `refs` |
| Names that differ in case (`.GIT`, `head`) on a case-insensitive volume |
| A `.git` file or directory that already exists in the nested host |
| Paths above the host root |
| An interactive or trusted session |
| The hook run against files left by a session |
| The layouts of RV-63-29 and RV-63-31 |

## 4. Git calls of `scripts/submodule_purity.py`

| Item | State |
| :--- | :--- |
| What they query | `.agents` |
| Template entry | `denyWrite` lists `./.agents` and its git directory `./.git/modules/.agents` |
| Write to that git directory in a live session | Not measured |
| Destination | Appendix 066 |
