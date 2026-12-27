# 📜 ADR-0042: Distribution of the framework to Claude Code, Codex and Cursor
**Status**: `Accepted`
**Date**: 2026-12-27
**Sprint**: 063
**Owner**: `principal_agent`
**Writer**: `doc_orchestrator`
**Triggers**: 2 and 3 (`rules/documentation_standard.md §3.1`). Trigger 2: the decision changes what the installer writes into a host project. Trigger 3: it sets how agent hooks and MCP (Model Context Protocol) servers reach each harness, and what is recorded on `F-055-N1`. Two triggers require the MADR (Markdown Architectural Decision Records) sections 4 and 5.

---

## 1. Context

A harness is the third-party tool that runs the agent, such as Claude Code, Codex or Cursor. ADR means Architecture Decision Record. KI means Known Issue. IDE means integrated development environment. Injection means the current method: `scripts/install.py` links or writes files into the host project.

The evidence is `docs/audits/HARNESS_PORTABILITY_AUDIT.md` (commit `719990a8`), cited below as "the audit". Ids such as C4, R2 or N14 are its ids.

| Fact | Source |
| :--- | :--- |
| Plan decision D12 asks this ADR to decide the distribution, the MCP registration in Cursor and Codex, and whether a plugin closes `F-055-N1` | `docs/sprints/063-core-pipeline/IMPLEMENTATION_PLAN.md` |
| No agent session was run in Codex or Cursor. Codex is not installed on the measuring machine | E1 |
| `scripts/install.py --target` takes `claude`, `cursor` or `both`. There is no Codex target | L2 |
| A Claude Code plugin carries no permissions, sandbox settings, `CLAUDE.md` import or git hooks | C4, audit 5.6 |
| Cursor documents that it loads the hooks of `.claude/settings.json` | R2 |

### 1.1 What the Cursor target writes

Read in the code on 2026-12-27, for a host project. Not run.

| Written by `--target cursor` | Source |
| :--- | :--- |
| `.cursor/commands/`, `.cursor/rules/`, `.cursor/agents/` and `.cursor/mcp.json`; orphan files in the first three are removed | `scripts/cursor_adapter.py:599`, `scripts/cursor_adapter.py:609` |
| Missing `.gitignore` entries | `scripts/install.py:1305` |
| Git hooks `pre-commit`, `commit-msg` and `pre-push`, when no hook of that name exists | `scripts/install.py:1306` |
| Bridge lock files, when no destination was refused | `scripts/install.py:1228` |

`.claude/settings.json` is merged only in `install_host_claude_bridge` (`scripts/install.py:1201`), which runs for `claude` and `both` (`scripts/install.py:1297`). A host that installs only the Cursor target gets no `.claude/settings.json` from the installer. Native hook loading then gives it no framework agent hooks.

## 2. Decision

The human approved these answers on 2026-12-27, as proposed by the main session.

| ID | Subject | Decision |
| :--- | :--- | :--- |
| Q-A | Claude Code | Distribution stays injection with `scripts/install.py`. No Claude Code plugin. A plugin would add a second mechanism without removing the first, because permissions, sandbox settings, the `CLAUDE.md` import and git hooks stay in `install.py` (C4, audit 5.6) |
| Q-B | Codex | A new target of `scripts/install.py`. No Codex plugin |
| Q-C | Cursor | The current `.cursor/` rendering, plus Cursor's native loading of the hooks of `.claude/settings.json` (R2). No renderer of `.cursor/hooks.json`. No Cursor plugin |
| Q-D | MCP in Cursor | The project file `.cursor/mcp.json`, merged and not overwritten (`KI-062-22`). It includes the GitHub server, which Cursor lacks today |
| Q-E | MCP in Codex | The project file `.codex/config.toml`, a TOML (Tom's Obvious Minimal Language) file written by the installer. It registers the `graphify` and GitHub servers. Codex loads it only in a trusted project (X7). User keys already in the file are kept |
| Q-F | `F-055-N1` | A plugin alone does not close it. This rests on derived evidence, not on a run (audit 5.8): the hook and MCP server code of a plugin would still run outside the sandbox. The finding stays open in its register. No plugin is planned as its fix |
| Q-G | Measurements | The distribution is decided now. The measurements run in the first units of Sprint 064, before the implementation units that depend on them. Codex needs an install, a download that the human authorizes when that unit runs. Cursor needs a session |

## 3. Consequences

### 3.1 Units for Sprint 064

Unit C-01 of Sprint 063 writes each row below in the Sprint 064 appendix of `docs/roadmaps/core/pipeline/021-030-program-queue.md`.

| Row | Unit | After | Done-criterion |
| :--- | :--- | :--- | :--- |
| 1 | Codex measurements N1-N4, N13, N15 | The authorized Codex install | A dated record under `docs/audits/` gives one result per id, with the command or observation that produced it |
| 2 | Cursor measurements N6-N11, N13 | A Cursor session | A dated record under `docs/audits/` gives one result per id, with the command or observation that produced it |
| 3 | Codex target of `scripts/install.py`: `.codex/config.toml`, a root `AGENTS.md` route, hooks, and the notice of the trust step | Row 1 | A test installs the target in a scratch host and finds the `graphify` and GitHub servers in `.codex/config.toml`, a user key unchanged, the `AGENTS.md` route, the hooks, and a printed notice that the user must trust the project and the hooks. The installer cannot perform that step (X1) |
| 4 | Cursor MCP merge and GitHub server (Q-D, `KI-062-22`) | - | A test installs over a `.cursor/mcp.json` that holds a user server: that server stays, and `graphify` and the GitHub server are present |
| 5 | Tool name `Shell` in `scripts/graph_first_guard.py` (audit section 7, row 1) | N7 | A test gives the guard a recursive search under the shell tool name that N7 records, and it exits `2` |
| 6 | Constitution text in the Cursor context, not a file mention (R7; audit section 7, row 2) | Row 2 | In a Cursor session, a string that only `agents.md` holds is visible without opening the file |
| 7 | Skill discovery: duplicates in Cursor and exposure of `skills/graphify` through `.agents/skills` (audit section 7, rows 3-5) | N4, N10 | The skill lists of a Codex session and of a Cursor session in a scratch host show each skill once and do not show `graphify` |
| 8 | Agent hooks for a host that installs only the Cursor target (section 1.1), within Q-C | N8 | A test installs that target in a scratch host and finds either the framework hooks in `.claude/settings.json` or a printed notice that no agent hooks are installed |

| Item with no row | Reason |
| :--- | :--- |
| Q-A | No change to the current method |
| Q-F | This ADR is the record. No fix is planned through a plugin |
| N5, N12, N14 | They concern plugins, which are not chosen |
| N16 | It belongs to ADR-0041 U6, which has its own row |

### 3.2 Negative consequences

| Consequence | Detail |
| :--- | :--- |
| Q-B, Q-C and Q-E rest on vendor documentation, not on a run | Rows 1 and 2 can contradict them. Whether the installed Cursor app behaves as the pages read say is not measured (N6) |
| One installer carries three harness paths | Its link-writing defects `KI-063-6`, `KI-063-7` and `KI-063-8` are open, with destination appendix 066 |
| Codex hooks are silent until trusted | A hook is skipped until trusted, and a changed hook is skipped until trusted again (X1) |
| `PostCompact` does not reach Cursor | Cursor documents no post-compact event, and the third-party loading does not map it (R1, R2) |
| A host with only the Cursor target has no agent hooks today | Section 1.1; row 8. Its git hooks are installed |
| Cursor support depends on the Claude Code settings format | Q-C relies on Cursor reading `.claude/settings.json` (R2) |
| `F-055-N1` stays open | This ADR plans no fix for it |

### 3.3 What changes this decision

A measurement that contradicts a decision of section 2 requires a new ADR that supersedes this one. An example is N8 showing that Cursor does not run the hooks of `.claude/settings.json`.

## 4. Deciders

| Role | Part | Date |
| :--- | :--- | :--- |
| Human | Approved the seven answers of section 2 | 2026-12-27 |
| Main session | Proposed the seven answers | 2026-12-27 |
| `principal_agent` | Owner | - |
| `doc_orchestrator` | Writer of this ADR | 2026-12-27 |

## 5. Considered Options

| Question | Option | Pros | Cons |
| :--- | :--- | :--- | :--- |
| Q-A | **Injection (chosen)** | One mechanism covers every component the framework installs today | No versioned plugin unit |
| Q-A | Plugin plus a reduced `install.py` | Version pin by marketplace tag (C4) | Rejected: two mechanisms (C4, audit 5.6) |
| Q-A | Both, chosen by the adopter | The adopter chooses | Rejected: two mechanisms to maintain (reason not measured) |
| Q-B | **New `install.py` target (chosen)** | Same mechanism as the other harnesses | Rests on documentation |
| Q-B | Codex plugin plus a reduced installer | Carries skills, MCP and hooks (X8) | Rejected: a second mechanism (reason not measured). The IDE extension has no plugin support, and plugin hooks still need trust (audit 5.4) |
| Q-B | No Codex distribution until N1-N5 are closed | No decision on unrun behaviour | Rejected: the human decides now and measures first in Sprint 064 |
| Q-C | **Rendering plus native hook loading (chosen)** | No hook renderer to maintain | `PostCompact` and the Cursor-only host gaps |
| Q-C | Rendering alone, without native hook loading | No dependence on R2 | Rejected: the rendering writes no hooks (R4) |
| Q-C | A renderer of `.cursor/hooks.json` | Independent of the Claude Code settings file | Rejected: Cursor documents native loading (R2). Adding a renderer for what the harness does runs against ADR-0041 U6 |
| Q-C | A Cursor plugin | Carries rules, skills, agents, commands, MCP and hooks (R10) | Rejected: individual install is not measured (N12), and team marketplaces need a paid plan (R10) |
| Q-D | **`.cursor/mcp.json`, merged (chosen)** | A user server survives a reinstall | The installer needs a merge step |
| Q-D | The user-level `~/.cursor/mcp.json` | One registration for all projects | Rejected: it writes outside the project (reason not measured) |
| Q-D | Inside a plugin | One unit | Rejected: no Cursor plugin (Q-C) |
| Q-D | By hand, with a guide | No installer change | Rejected: a manual step for each host (reason not measured) |
| Q-E | **`.codex/config.toml` written by the installer (chosen)** | Project scope; no manual edit | Loaded only in a trusted project (X7) |
| Q-E | `~/.codex/config.toml`, by the human | No installer change | Rejected: a manual step outside the project (reason not measured) |
| Q-E | `.mcp.json` inside a plugin | One unit | Rejected: no Codex plugin (Q-B) |
| Q-F | **Record now that a plugin alone does not close it (chosen)** | No plugin is planned on a false premise | The evidence is derived |
| Q-F | Defer the record until N14 is measured | Measured evidence | Rejected: N14 measures a plugin that is not chosen |
| Q-G | **Decide now, measure first in Sprint 064 (chosen)** | Sprint 064 starts from written decisions | A measurement can force a new ADR |
| Q-G | Decide with no measurement at all | No install and no session | Rejected: Q-B, Q-C and Q-E would stay unrun |
| Q-G | Measure before deciding (N1-N12, N14) | The decision rests on runs | Rejected: it needs a download and a session before any decision (reason not measured) |

---
*Immutable once Accepted — a changed decision gets a new ADR that supersedes this one, never an in-place edit (`rules/documentation_standard.md §3`). File lives at `docs/decisions/ADR-0042-harness-distribution.md`.*
