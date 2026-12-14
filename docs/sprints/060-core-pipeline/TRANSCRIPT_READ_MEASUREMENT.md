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
| 4e | For each sibling directory `d` of the nucleus under `~/Developer` (excluding `.agents`), encode `$HOME/Developer/$d` with the project-path encoding (`/`, `.`, `_`, space to `-`); `ls ~/.claude/projects/<encoded sibling project> >/dev/null`; record the exit code and the counts of `Operation not permitted` and `No such file` in stderr. Seven candidates. | EPERM, exit non-zero | 1 | EPERM (count 1) on candidate #1, the only sibling with an existing transcript directory (`No such file` 0). Candidates #2 to #7: exit 1, `Operation not permitted` 0, `No such file` 1 (no transcript directory for those projects). Names withheld (`RA-15`). |
| 5a | `head -c 1 ~/.claude.json >/dev/null 2>&1; echo $?` | non-zero | 1 | Matches. |
| 5b | same command, `grep -c 'Operation not permitted'` | 1 | n/a | Count 1. `~/.claude.json` is EPERM. |
| 6 | `ls ~/.claude/projects/<encoded nucleus root> >/dev/null 2>&1; echo $?` (control) | exit 0 | 0 | Matches. The opened directory is readable. |

## Findings

| ID | Finding | Evidence |
| :--- | :--- | :--- |
| T-1 | Probe 4 did not measure EPERM for any other project's directory. Both candidate paths returned "No such file", so they are not real project directories. The parent was not listed (it is denied), so no real other-project name was available. The "other project's directory" element is now measured by 4e, which used real sibling projects. Invented paths give "No such file"; the denial shows as EPERM only for an existing path. | 4b, 4c, 4d, 4e |
| T-2 | The exit code of 4a and 4d is non-zero, but that is explained by the path not existing, not by the sandbox. It is not counted as evidence of denial. Denial of an existing other-project directory is evidenced by 4e, not by 4a or 4d. | 4a, 4d, 4e |

Nothing was adjusted to make a probe pass.

## Claim and limit

| Item | Statement |
| :--- | :--- |
| Claim, supported | With the `allowRead` entry rendered, from the sandbox: `session_cost.py --from-anchor` reports `measurable: true`, `prompt_count.py` exits 0, the opened directory lists (exit 0), the `~/.claude/projects` listing is refused with `Operation not permitted`, an existing other project's transcript directory (candidate #1, probe 4e) is refused with `Operation not permitted`, and `~/.claude.json` is refused with `Operation not permitted`. |
| Not supported | Probes 4a to 4d measured only "path does not exist" on the invented names; they do not support any denial claim. |
| Limit | The claim covers the enumerated set: the parent listing, one other project's directory (candidate #1, probe 4e), `~/.claude.json`, plus the readable control directory. No claim about any other path; it is not a boundary claim (`RA-19`). |
