# Sprint 062 - Enumeration of the wired hooks (`RA-19`)

| Field | Value |
| :--- | :--- |
| Unit | `QG8-5`, updated by `QG9-5` (`docs/sprints/062-core-pipeline/task_scope.md`) |
| Cause | `S0` findings R7-1 and R7-5 of QA round 7 (`SPRINT_LOG.md`) |
| Predecessors | `docs/sprints/056-core-pipeline/SANDBOX_ENUMERATION.md`, `docs/sprints/059-core-pipeline/SANDBOX_ENUMERATION.md` |
| Date | 2026-12-26 |
| Code measured | Section 2 and the vectors of section 3: `c8ae9ade` (QG8-1 to QG8-4). State column of section 3 and section 5: `9c182111` (QG9-1 to QG9-4) |
| Scope | Every hook command of `claude/settings.hooks.json` and the modules it reaches. Not in scope: Cursor hooks and the native `pre-push` hook |
| Method | Reading of the code, and reproductions run by hand on throwaway host fixtures with planted files, outside any live Claude Code session. That hooks run outside the sandbox is taken from row `N3` of `rules/project_topology.md` section 4 |

This file makes no boundary claim. It lists what was read and measured.

## 1. Common to every row

| Item | State |
| :--- | :--- |
| Working directory | `${CLAUDE_PROJECT_DIR:-.}` |
| Import path | `sys.path[0]` is inside `.agents`; the working directory is not on the path |
| Bare `python3` from `PATH` | Known, row `E15` |
| `.git/commondir`, gitfile in a subdirectory | Known, Sprint 059 enumeration and `KI-059-18` |
| `PYTHONPATH` of the user's environment | Not measured |

## 2. Entry points

| Entry point | Programs started and configuration obeyed | Files written (links followed) | Content that reaches the agent | Verdict |
| :--- | :--- | :--- | :--- | :--- |
| `SessionStart`: `hooks/on_init.py` | `git -C .agents rev-parse`; `install.py` when the bridge is stale | Telemetry (no) | Existence of `.env` and `.env.template` | Safe in itself |
| `SessionStart`: `scripts/install.py` | `git -C <host> remote get-url` | `CLAUDE.md`, `.gitignore`, `identity.config.json` (yes); `.claude/*`, `.mcp.json`, `.git/hooks` (yes, denied to the agent by the sandbox) | Settings entries and server names | Vulnerable: `V2` |
| `PreToolUse`: `hooks/on_commit.py` | `git` at the project root; `submodule_purity.py`; `check_remediation_chain.py` | Telemetry and mirror (no) | Staged index, names under `docs/sprints`, the state anchor on a `fix(` commit (link followed) | Vulnerable: `V1`, `V5`. Safe for a nested repository, a linked worktree and a script planted in a subdirectory |
| `PreToolUse`: `scripts/graph_first_guard.py` | None | None | Fixed message | Safe |
| `Stop`: `hooks/state_mirror.py` | None | `.agent_state/mirror.json` (no) | State anchor (link refused) | Safe |
| `PreCompact`: `scripts/persist_session_context.py` | None | Mirror (no) | State anchor (link followed) | Vulnerable: `V3` |
| `PostCompact`: `echo` | None | None | None | Safe |
| `SessionEnd`: `scripts/session_end_hook.py`, `scripts/session_state.py suspend` | `git rev-parse` | State anchor (yes); mirror (no) | State anchor (link followed) | Vulnerable: `V4` |
| `hooks/telemetry.py`, called by the others | None | `memory/telemetry/raw_errors.json` (no) | None | Safe |

## 3. Vectors found

Each was reproduced in a fixture by the implementer and again by the main session. None was introduced by Sprint 062: the code of `V2` to `V5` was read as older, and the exact released version was not run for them.

| Id | Vector | Condition | State at `9c182111` |
| :--- | :--- | :--- | :--- |
| `V1` | A planted `<root>/.git` file names a git directory of the agent, whose `core.fsmonitor` runs when the commit hook calls git | The host root is below the top of its repository, a layout that the `README.md` does not support. Whether the sandbox lets the agent create that file is not measured | Open: KI-062-39, appendix 063 row 9 |
| `V2` | `install.py` appends its lines to the target of a linked `CLAUDE.md` or `.gitignore`, and creates the target of a dangling `identity.config.json` link. The framework chooses the content, the agent the destination | The bridge is stale at session start | Does not reproduce: QG9-4 (`9c182111`) |
| `V3` | `persist_session_context.py` prints `session_id`, `status` and a non-numeric sprint id of the file that a linked anchor names | The target is JSON with those keys | Does not reproduce: QG9-2 (`eef54ae3`) |
| `V4` | `session_state.py suspend` rewrites the target of a linked anchor. A FIFO there blocks the hook | The target already holds the id of the ending session | Does not reproduce: QG9-1 (`9261a995`) |
| `V5` | `on_commit.py` shows the `last_close_commit` value of a linked anchor in a git error | A `fix(` commit, and a target with that key | Does not reproduce: QG9-3 (`dc6ad017`) |

## 4. Closed by this remediation

| Vector | Closed by |
| :--- | :--- |
| R7-1: configuration of a nested repository runs a program | QG8-1 (`c8ae9ade`) |
| `KI-062-36`: script planted at `<subdirectory>/.agents/hooks/on_commit.py` | QG7-1 (`a65b607e`), kept by QG8-1 |
| R7-5: write through a linked mirror; read through a linked anchor | QG8-3 (`91de1bbd`) |
| R7-5 family: write through a linked telemetry log | QG8-4 (`300b69e7`) |

`tests/test_hook_writes.py` fails when a module reached by the template gains a write call that is not in its reviewed list. Its docstring states the calls that it recognises.

## 5. Writes through a link that no hook reaches

Reproduced in fixtures at `9c182111`; KI-062-40.

| Command | Effect |
| :--- | :--- |
| `install.py --target cursor` or `both`, with `.cursor/rules` linked to an outside directory | Deletes `.mdc` files of that directory that the framework does not ship, and writes the framework rules there |
| `session_start.py --boot` in the nucleus, with `.bridge_claude.lock` linked | Overwrites the target with a commit id |

On native Windows `hooks/safe_write.py` follows links, because the Claude Code sandbox does not exist there. That rule was tested by simulation only.
