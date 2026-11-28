# Transcript Read Measurement (N-04)

## Purpose

| Item | Value |
| :--- | :--- |
| Decision measured | D16 (`IMPLEMENTATION_PLAN.md`): before ADR-0027, `session_cost.py --from-anchor` returned `measurable: false` and `prompt_count.py` exited `2`. |
| Change under test | ADR-0027 opens only the current project's transcript directory under `allowRead`; `~/.claude/projects` stays under `denyRead`. |
| Criterion | RV-30: exit codes and booleans only; no transcript or `~/.claude.json` content enters the record (`RA-09`, `RA-19`). |

## Environment

| Item | Value |
| :--- | :--- |
| Claude Code CLI | 2.1.323 |
| Sandbox | on |
| Date | 2026-11-28 |
| Measuring session id | 033ed232-ddec-4fe6-a13c-1565b3cb1ea1 |
| Rendered `allowRead` entry | `~/.claude/projects/<encoded nucleus root>` (`.claude/settings.json` line 35, after the human ran `scripts/install.py` outside the sandbox) |
| Retained `denyRead` entry | `~/.claude/projects` (`.claude/settings.json` line 21) |

## Probes

Every probe ran as its own command from the sandbox. Stdout was discarded; only exit codes, one boolean and error-class counts were recorded.

| Probe | Command | Expected | Exit | Result |
| :--- | :--- | :--- | :--- | :--- |
| 1 | `python3 scripts/session_cost.py --from-anchor --json` (only the `measurable` field extracted) | `measurable: true` | 0 | `measurable` = `True`. Matches. |
| 2 | `python3 scripts/prompt_count.py >/dev/null 2>&1; echo $?` | exit 0 | 0 | Matches (before ADR-0027: exit 2). |
| 3a | `ls ~/.claude/projects >/dev/null 2>&1; echo $?` | non-zero | 1 | Matches. |
| 3b | `ls ~/.claude/projects 2>&1 >/dev/null \| grep -c 'Operation not permitted'` | 1 | n/a | Count 1. Parent listing is EPERM. |
| 4a | `ls ~/.claude/projects/-Users-gstmirabal-Developer >/dev/null 2>&1; echo $?` | non-zero, EPERM | 1 | Exit non-zero, but the message class is not EPERM (see 4b, 4c). |
| 4b | same path, `grep -c 'Operation not permitted'` | 1 | n/a | Count 0. Deviation from expectation. |
| 4c | same path, `grep -c 'No such file'` | n/a | n/a | Count 1. The path does not exist. |
| 4d | `ls ~/.claude/projects/-Users-gstmirabal >/dev/null 2>&1; echo $?` (fallback path) | non-zero, EPERM | 1 | Exit non-zero; `Operation not permitted` count 0; `No such file` count 1. Same deviation. |
| 5a | `head -c 1 ~/.claude.json >/dev/null 2>&1; echo $?` | non-zero | 1 | Matches. |
| 5b | same command, `grep -c 'Operation not permitted'` | 1 | n/a | Count 1. `~/.claude.json` is EPERM. |
| 6 | `ls ~/.claude/projects/<encoded nucleus root> >/dev/null 2>&1; echo $?` (control) | exit 0 | 0 | Matches. The opened directory is readable. |

## Findings

| ID | Finding | Evidence |
| :--- | :--- | :--- |
| T-1 | Probe 4 did not measure EPERM for any other project's directory. Both candidate paths returned "No such file", so they are not real project directories. The parent was not listed (it is denied), so no real other-project name was available. | 4b, 4c, 4d |
| T-2 | The exit code of 4a and 4d is non-zero, but that is explained by the path not existing, not by the sandbox. It is not counted as evidence of denial. | 4a, 4d |

Nothing was adjusted to make a probe pass.

## Claim and limit

| Item | Statement |
| :--- | :--- |
| Claim, supported | With the `allowRead` entry rendered, from the sandbox: `session_cost.py --from-anchor` reports `measurable: true`, `prompt_count.py` exits 0, the opened directory lists (exit 0), the `~/.claude/projects` listing is refused with `Operation not permitted`, and `~/.claude.json` is refused with `Operation not permitted`. |
| Not supported | EPERM on another project's transcript directory. Probe 4 measured only "path does not exist" on the two names tried; no existing other-project directory was tested. |
| Limit | The claim holds only for the enumerated set: the parent listing, the one control directory, and `~/.claude.json`. It is not a boundary claim for any other path (`RA-19`). |
