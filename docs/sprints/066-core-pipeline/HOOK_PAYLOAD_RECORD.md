# Hook Payload Record — Sprint 066 (B-09)

What a `PreToolUse` hook receives in the main session and in a subagent. Measured by human step H2 on 2026-12-29: two `claude -p` sessions in a disposable project outside this repository. The recorder stored field names, tool and event names, booleans and reason codes: no prompt, command, path or id. It judges a graph query with a copy of `scripts/graph_first_guard.py` (`classify`, `queried_before`).

## Fields

| Call | Top-level fields | `tool_input` fields |
| :--- | :--- | :--- |
| Main session, `Bash` | `context_window`, `cwd`, `effort`, `hook_event_name`, `model`, `permission_mode`, `prompt_id`, `session_id`, `tool_input`, `tool_name`, `tool_use_id`, `transcript_path` | `command`, `description` |
| Subagent, `Bash` | The same twelve, plus `agent_id` and `agent_type` | `command`, `description` |

## Booleans of the subagent

`Derived transcript` is `<transcript_path without .jsonl>/subagents/agent-<agent_id>.jsonl` (plan D10).

| Run | Call of the subagent | Derived transcript exists | It holds a graph query | `transcript_path` is the file of the main session |
| :--- | :--- | :--- | :--- | :--- |
| 1 | The graph query, then denied by permissions | true | false | true |
| 2 | The graph query | true | false | true |
| 2 | The next call, after the query returned | true | true | true |

Run 1 has no later call: the subagent stopped at the denial. For run 2 the prompt and the permission of the disposable project were corrected.

## Reading for D10

| Statement of D10 | Result |
| :--- | :--- |
| A hook inside a subagent receives `agent_id` | Confirmed |
| `transcript_path` is the one of the main session | Confirmed |
| The derived transcript exists when the hook runs | Confirmed in the three calls |
| It holds the query of the subagent at its next call | Confirmed in run 2, one call |

Not measured: a `Grep` call, a subagent in the background, a subagent of a subagent, two subagents at once, and other versions or systems than the one of the human's machine.
