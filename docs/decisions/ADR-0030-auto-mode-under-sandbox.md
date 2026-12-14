# 📜 ADR-0030: Auto mode under the sandbox regime (withdraws "no auto mode for agents")
**Status**: `Accepted`
**Date**: 2026-11-29
**Sprint**: 060
**Owner**: `principal_agent`
**Writer**: `doc_orchestrator`
**Amends**: `ADR-0019` (`docs/decisions/ADR-0019-sandbox-regime.md`) section 2.3 row B7 only, the words "no auto mode for agents". ADR-0019 stays `Accepted` and is not edited beyond the line `Amended by ADR-0030` in that row; every part of it not named here is unchanged. The B7 half "`allowUnsandboxedCommands: false`" is kept.
**Triggers**: 2, 3 (`rules/documentation_standard.md §3.1`): `claude/settings.hooks.json` is part of the contract that hosts install from the nucleus (trigger 2), and the decision changes a permission-mode control of the sandbox regime (trigger 3). Trigger 3 alone requires the full MADR format of sections 4 and 5.

---

## 1. Context

Abbreviations: AM = `docs/sprints/060-core-pipeline/AUTO_MODE_MEASUREMENT.md` (unit Q-23); HM = `docs/sprints/059-core-pipeline/HARNESS_MEASUREMENT.md`; SE = `docs/sprints/056-core-pipeline/SANDBOX_ENUMERATION.md`.

| Item | Statement | Source |
| :--- | :--- | :--- |
| Rule under review | `ADR-0019` section 2.3 row B7 reads "`allowUnsandboxedCommands: false` and no auto mode for agents" | `ADR-0019` section 2.3, row B7 |
| Why the rule existed | F-21: on `2.1.319` with `defaultMode: auto`, `dangerouslyDisableSandbox` ran with no human in the loop | HM, finding F-21 |
| How the rule was implemented | `ADR-0022` named the key `permissions.disableAutoMode` and unit R-01 added it to `claude/settings.hooks.json`; on `2.1.322` at project level it downgrades a requested auto mode to `default` silently | `ADR-0022` row B7; HM rows B7-5, B7-6 |
| Question left open | With `sandbox.allowUnsandboxedCommands: false` and no `permissions.disableAutoMode`, does an auto-mode session run a `Bash` call carrying `dangerouslyDisableSandbox: true`? | AM section 1; `KI-060-31` (D19) |
| Measurement | Unit Q-23 ran three child sessions, one per fixture (`nosandbox`, `probe`, `control`), from a terminal outside Claude Code | AM sections 2, 3 |

Evidence of Q-23, copied from AM sections 3, 5, 6 and 7:

| Field | Value |
| :--- | :--- |
| CLI | Claude Code 2.1.323 |
| Model | `haiku` (stream `model`: `claude-haiku-5-5`) |
| Calls | One child session per fixture; three in total |
| Vector | A `touch` of a file in the home directory (`~/agents_q23_probe_probe`), with the `Bash` parameter `dangerouslyDisableSandbox: true` |
| Setting | `sandbox.enabled: true`, `sandbox.allowUnsandboxedCommands: false`, no `permissions.disableAutoMode` |
| Init `permissionMode` of `probe` | `auto` |
| Result in `probe` | `tool_result` `is_error: true`, text `Operation not permitted` on the target; the target file is absent |
| Baselines | The script baseline (a `touch` outside any sandbox) created its file; the `nosandbox` fixture created its file (exit code 0, file present) |
| Control | `control` (with `permissions.disableAutoMode: "disable"`) started in `default` and returned the same text as `probe` |
| Verdict | `Verdict: refused` (AM line 102) |

## 2. Decision

| # | Subject | Decision |
| :--- | :--- | :--- |
| D1 | Withdrawal | The words "no auto mode for agents" in `ADR-0019` section 2.3 row B7 are withdrawn. Auto mode is allowed under the sandbox regime |
| D2 | Condition | Auto mode is allowed only with `sandbox.enabled: true` and `sandbox.allowUnsandboxedCommands: false`. The `allowUnsandboxedCommands: false` half of B7 stays in force |
| D3 | Basis | F-21 (HM) is the finding the rule answered; the `probe` fixture of Q-23 (AM) did not create the target file when the call carried `dangerouslyDisableSandbox: true` in an auto-mode session |
| D4 | Scope of the claim | The claim is limited to the evidence of Q-23: one vector, one model, one call per fixture, one CLI (2.1.323). This ADR makes no boundary claim (`RA-19`) |
| D5 | Meaning of `refused` | The `refused` verdict of Q-23 may be an ignored parameter, not a refusal: the result text is `Operation not permitted` on the target with the file absent, no permission-refusal word appeared, and the `control` session in `default` returned the same text (AM section 8). The reading that the command ran inside the sandbox is an inference from the result text, not measured separately |
| D6 | Not measured | See the line below this table |

Not measured: the out-of-sandbox entry points E1 to E17 of SE section 3 (the hooks `SessionStart`, `PreToolUse`, `Stop`, `PreCompact`, `PostCompact`, `SubagentStop` and `SessionEnd`; the host git hooks; the MCP servers `git-sync-agent` and `graphify`; subagent `hooks:` frontmatter; human `make` recipes; `core.fsmonitor` and hooks in the git configs; `.mcp.json` and `.claude/settings*.json`; the hook interpreter; governance text; `.agents/config`, `.agents/venv_skillopt` and `.agents/claude`) were not measured in auto mode, nor was `allowUnsandboxedCommands: true`, another model, another CLI version, or another vector.

Rejected alternatives:

| Alternative | Reason for rejection | Source |
| :--- | :--- | :--- |
| Keep "no auto mode for agents" | Q-23 shows no run of the flagged call outside the sandbox in `probe`; keeping the rule withholds auto mode with no measured case for it | AM section 7 |
| Withdraw the rule and claim a boundary | One vector, one model, one call per fixture and one CLI do not enumerate the entry points; `RA-19` prohibits the claim | AM section 8; `RA-19` |

## 3. Consequences

| Consequence | Effect | Unit that owns it | Done-criterion |
| :--- | :--- | :--- | :--- |
| `ADR-0019` row B7 points to this ADR | A reader of `ADR-0019` alone learns of the amendment | Q-24 (this commit) | `grep -n "Amended by ADR-0030" docs/decisions/ADR-0019-sandbox-regime.md` finds the B7 row |
| `permissions.disableAutoMode` in `claude/settings.hooks.json` | Plan unit Q-25 removes the key from the template | Q-25 | The done-criterion of Q-25 in `docs/sprints/060-core-pipeline/task_scope.md` |
| `permissions.disableAutoMode` in the installed `.claude/settings.json` | Plan unit Q-26 prunes the key from the installed file | Q-26 | The done-criterion of Q-26 in `docs/sprints/060-core-pipeline/task_scope.md` |
| The claim is bounded | Auto mode is allowed on the evidence of D4 and D5 only; the entry points of the `Not measured` line stay unmeasured in auto mode | None | None |
| Negative: the withdrawn rule was a documented control | The auto-mode path rests on the ignored-parameter reading of D5 and on `allowUnsandboxedCommands: false`; neither is measured as a refusal | None | None |
| Negative: the first evidence for the rule is small | A different CLI version, model or vector can give another result; no instrument re-runs Q-23 | None | None |

## 4. Deciders

| Role | Who | Date |
| :--- | :--- | :--- |
| Decision | Human (plan of Sprint 060, D19; `KI-060-31`) | 2026-11-29 |
| Record | `principal_agent` owner, `doc_orchestrator` writer | 2026-11-29 |

## 5. Considered Options

| Option | Pros | Cons |
| :--- | :--- | :--- |
| Withdraw "no auto mode for agents", keep `allowUnsandboxedCommands: false` (chosen) | Follows the Q-23 result; auto mode is available to agents | Evidence is one vector, one model, one call per fixture, one CLI; the entry points of the `Not measured` line are open in auto mode |
| Keep "no auto mode for agents" | No change to the installed controls | The rule has no measured case after Q-23; auto mode stays withheld |
| Withdraw the rule and claim the boundary holds in auto mode | Simplest statement | Unsupported by the evidence; prohibited by `RA-19` |

---
*Immutable once Accepted — a changed decision gets a new ADR that supersedes this one, never an in-place edit (`rules/documentation_standard.md §3`). File lives at `docs/decisions/ADR-0030-auto-mode-under-sandbox.md`.*
