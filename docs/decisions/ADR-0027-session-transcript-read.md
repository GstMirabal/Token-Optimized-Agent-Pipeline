# 📜 ADR-0027: Session transcript read (`allowRead` for the current project's transcript directory only)
**Status**: `Accepted`
**Date**: 2026-11-28
**Sprint**: 060
**Owner**: `principal_agent`
**Writer**: `doc_orchestrator`
**Amends**: `ADR-0019` (`docs/decisions/ADR-0019-sandbox-regime.md`) the `~/.claude/projects` entry of the D8 `denyRead` list (section 2.3, group "Existing, five") only. ADR-0019 stays `Accepted` and is not edited beyond the line `Amended by ADR-0027` in that row; every part of it not named here is unchanged.
**Triggers**: 2, 3 (`rules/documentation_standard.md §3.1`): `claude/settings.hooks.json` is part of the contract that hosts install from the nucleus (trigger 2), and the change moves a filesystem read boundary of the sandbox (trigger 3). Trigger 3 alone requires the full MADR format of sections 4 and 5.

---

## 1. Context

Abbreviations: plan = `docs/sprints/060-core-pipeline/IMPLEMENTATION_PLAN.md` (design row D16); TM = `docs/sprints/060-core-pipeline/TRANSCRIPT_READ_MEASUREMENT.md` (the instrument of this ADR, unit N-04; it does not exist when this ADR is written, so no result of it is claimed here).

| Item | Statement | Source |
| :--- | :--- | :--- |
| Current state | `~/.claude/projects` is in `sandbox.filesystem.denyRead` of `claude/settings.hooks.json` (line 88 at `a55af69`; line 81 when D16 was written). The session transcript of the current project lives under that path | plan D16; `ADR-0019` section 2.3 |
| Instruments | `scripts/session_cost.py` and `scripts/prompt_count.py` read the session transcript. Both are framework base instruments | Human decision, 2026-11-21 (plan D16) |
| Observed fact | Under the sandbox with the current deny, `session_cost.py --from-anchor` returns `measurable: false` and `prompt_count.py` exits `2` | plan D16; reproduce with `python3 scripts/session_cost.py --from-anchor --json` and `python3 scripts/prompt_count.py` |
| Dependent work | The Cost section of the sprint record and the graph A/B of unit M-16 need `fresh` tokens from `session_cost.py` | plan D16; `task_scope.md` row M-16 |
| Human decision | 2026-11-21 (D16): the session reads its own transcript under the sandbox; the barrier between projects stays | plan D16 |

## 2. Decision

| # | Subject | Decision |
| :--- | :--- | :--- |
| D1 | `denyRead` | `~/.claude/projects` stays in `sandbox.filesystem.denyRead`. No entry is removed |
| D2 | `allowRead` | One `sandbox.filesystem.allowRead` entry opens the current project's own transcript directory, a subdirectory of `~/.claude/projects`, and nothing else |
| D3 | Marker | `claude/settings.hooks.json` writes the entry as the marker `{{PROJECT_TRANSCRIPT_DIR}}`. The nucleus file holds no host path (`RA-15`) |
| D4 | Rendering | `scripts/install.py` replaces the marker with the directory of the project being installed, using Claude Code's project-path encoding, for the nucleus and for a host |
| D5 | Barrier between projects | The directories of other projects and the listing of `~/.claude/projects` stay denied. `~/.claude.json` stays denied |
| D6 | Scope of the claim | The claim is limited to the enumerated set of TM: the listing of `~/.claude/projects`, one other project's directory, and `~/.claude.json`. Nothing is claimed beyond that set (`RA-19`) |

Rejected alternatives:

| Alternative | Reason for rejection | Source |
| :--- | :--- | :--- |
| Open all of `~/.claude/projects` | Exposes the transcripts of other projects to the session | plan D16 |
| Leave the computation to the human | Breaks the Cost section and the A/B of M-16 | plan D16 |

## 3. Consequences

| Consequence | Effect | Unit that owns it | Done-criterion |
| :--- | :--- | :--- | :--- |
| `claude/settings.hooks.json` carries the `allowRead` marker | The template holds `{{PROJECT_TRANSCRIPT_DIR}}`, no host path | N-02 | `grep -n 'PROJECT_TRANSCRIPT_DIR' claude/settings.hooks.json` finds the entry in `allowRead` |
| `install.py` renders the marker | A nucleus install and a host install each write their own project's directory, with Claude Code's path encoding; a rendered file holds no marker | N-03 (with `tests/test_install.py`) | The test asserts the rendered path for a nucleus and for a host and asserts no `{{PROJECT_TRANSCRIPT_DIR}}` remains |
| The decision takes effect only after the human applies it | The human runs `install.py` and opens a new session; the running session keeps the old settings | N-04 | TM records the run from a new session |
| The measurement of the decision | From the sandbox: `session_cost.py --from-anchor` gives `measurable: true`; `prompt_count.py` exits `0`; reading each member of the enumerated set (listing of `~/.claude/projects`, one other project's directory, `~/.claude.json`) fails with `EPERM` | N-04 | TM records exit codes only |
| The claim is bounded | The barrier is measured for the enumerated set only. This ADR makes no claim for a path outside it, and not that `allowRead` is the only read entry point. The projects directory of the current project is readable, including any content of that session | N-04 (the set), `RA-19` | TM states the set and the limit |
| `prompt_count.py` on `EPERM` | G-02 makes the script print the human command and exit `2` on `EPERM` (`KI-059-34`), for a path that stays denied; under the rendered entry the current transcript is readable and the script exits `0` | G-02 (the `EPERM` path), N-04 (the exit `0` run) | G-02: `tests/test_prompt_count.py::test_eperm_prints_human_command` passes; N-04: `prompt_count.py` exits `0` under the sandbox |
| The A/B runs under the agent | The agent, not the human, computes `fresh` tokens for the graph A/B | M-16 (after N-04) | `GRAPH_AB_MEASUREMENT.md` carries `session_cost.py` output from the sandbox |
| Negative: a wider read surface | The session can read its own full transcript, which holds every prompt and tool result of the session | None (accepted by the human decision of 2026-11-21) | None |
| Negative: dependence on the encoding | A wrong encoding makes the entry open the wrong directory or none; the failure shows as `measurable: false` | N-03, N-04 | The N-03 test and the N-04 run |

## 4. Deciders

| Role | Who | Date |
| :--- | :--- | :--- |
| Decision | Human | 2026-11-21 (plan D16) |
| Record | `principal_agent` owner, `doc_orchestrator` writer | 2026-11-28 |

## 5. Considered Options

| Option | Pros | Cons |
| :--- | :--- | :--- |
| `allowRead` for the current project's directory only (chosen) | The base instruments run under the sandbox; other projects' transcripts stay denied | The session reads its own transcript; correctness depends on the path encoding |
| Open all of `~/.claude/projects` | One static entry, no rendering | Exposes the transcripts of other projects |
| Leave the computation to the human | No change to the deny list | Breaks the Cost section and the A/B of M-16 |

---
*Immutable once Accepted — a changed decision gets a new ADR that supersedes this one, never an in-place edit (`rules/documentation_standard.md §3`). File lives at `docs/decisions/ADR-0027-session-transcript-read.md`.*
