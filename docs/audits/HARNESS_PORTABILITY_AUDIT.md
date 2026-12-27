# Structural Audit Report: Harness portability (Claude Code, Codex, Cursor)
**Audit ID**: #A063-A01
**Auditor**: `doc_orchestrator` (writer); evidence collected by the main session
**Date**: 2026-12-27
**Sprint**: 063, unit A-01 (plan decisions D11, D12)

---

## 1. Header and scope

A harness is the third-party tool that runs the agent. MCP means Model Context Protocol. ADR means Architecture Decision Record. CLI means command-line interface. KI means Known Issue. API means application programming interface. IDE means integrated development environment. SSH means Secure Shell.

This report is the evidence for ADR-0042, which the human decides. It states what each option covers and does not cover. It takes no decision. It makes no sandbox boundary claim (`RA-19`, ADR-0041 U2). The numeric scores and the three-file checklist of `AUDIT_REPORT_TEMPLATE.md` do not apply to this report.

### 1.1 Evidence labels

| Label | Meaning |
| :--- | :--- |
| `measured` | Run on this machine on 2026-12-27 |
| `documented` | A vendor page says so. Not run |
| `not measured` | Neither run nor stated by a page that was read. The id `N1` to `N23` on the same line names the row of section 6 that gives the criterion that closes it. `not measured (derived)` is an inference from other evidence |

A citation of a repository file (ids `L1` to `L11`) states what the file contains. It does not state how a harness behaves.

### 1.2 Versions

| Harness | Local state (`measured`) | Latest release | Ids |
| :--- | :--- | :--- | :--- |
| Claude Code | CLI `2.1.352` (`claude --version`) | `v2.1.358`, 2026-12-24 | E1 |
| Codex | `which codex` finds nothing | `rust-v0.180.0`, 2026-12-23 (public GitHub API) | E1 |
| Cursor | App `3.21.16` (`defaults read /Applications/Cursor.app/Contents/Info CFBundleShortVersionString`). No `cursor`, `cursor-agent` or `agent` in `PATH`. The bundle has its own `bin/cursor`, which prints the version | Not collected | E1 |

No agent session was run in Cursor or Codex (E1).

| Documentation move (E2) | Detail |
| :--- | :--- |
| Cursor | `https://cursor.com/docs/hooks`, `/docs/plugins`, `/docs/agent/security` and `/docs/reference/sandbox` redirect to `https://docs.grok.com/build/agents-window/...` (title "SpaceXSI Docs") |
| Cursor naming on those pages | The product is "Grok Build", with two surfaces: "Agents Window" (uses `.cursor/`) and "Terminal UI" (uses `.grok/`, command `grok`). `cursor-agent` is called "legacy CLI" |
| Effect on this report | Whether app `3.21.16` behaves as the "Agents Window" pages say is `not measured` (N6). This applies to every `documented` Cursor statement below |
| Codex | `developers.openai.com/codex/...` moved to `https://learn.chatgpt.com/docs/...` |
| Cursor changelog | ADR-0041 U5 leaves its source undecided |

---

## 2. Executive summary

| # | Finding, most consequential first | Label | Ids |
| :--- | :--- | :--- | :--- |
| 1 | On this evidence a plugin alone does not close `F-055-N1`: its hooks and MCP servers still run outside the sandbox | not measured (derived, N14) | C4, F1 |
| 2 | A Claude Code plugin carries no permissions, sandbox settings, `CLAUDE.md` import or git hooks. `scripts/install.py` would remain for them | documented | C4, L2 |
| 3 | The graph-first guard exits `0` on tool name `Shell`, which Cursor documents for shell calls. The name Cursor passes to a third-party hook is not measured (N7) | measured (guard); documented (Cursor) | R3, R2 |
| 4 | The Cursor constitution rule gives a file mention, and Cursor documents that a mention does not inline the file | documented | R7, L3 |
| 5 | Cursor documents that it loads the hooks of `.claude/settings.json`, so a host with the Claude bridge would already run them | documented | R2 |
| 6 | Codex hooks cover the 6 events of the template with the same exit `2` blocking form, but each hook needs a trust step and a changed hook is skipped until trusted again | documented | X1 |
| 7 | Codex and Cursor document discovery of `.agents/skills`, which would include `skills/graphify`, a skill the Claude bridge deliberately does not link | not measured (derived, N4, N10) | X3, R5, L2 |
| 8 | No agent session was run in Codex or Cursor, so their behaviour in this report is documented or derived | measured (absence) | E1 |

---

## 3. Control matrix

Ids resolve in section 3.2.

### 3.1 Matrix

| Control | What the framework needs | Claude Code | Codex | Cursor |
| :--- | :--- | :--- | :--- | :--- |
| Always-loaded instructions | `agents.md` in context every session (L2) | documented: `CLAUDE.md` `@` import works (C3) | documented: reads `AGENTS.md`, 32 KiB default cap (X2). `@` expansion not measured (N2) | documented: the rule gives a mention, content not inlined (R7). `AGENTS.md` supported (R7) |
| On-demand rules | Load a rule at its trigger (L5) | documented: `.claude/rules/*.md` with `paths` (C3). Framework uses its own table (L5) | not measured (N17) | `.mdc` files with `globs` are written (L3). documented: `.cursor/rules` (R7). Loading by glob not measured (N9) |
| Commands | The `commands/*.md` protocols invocable (L2) | Linked into `.claude/commands/agents/` (L2). documented: plugin command `/<plugin>:<file>` (C4) | not measured (X8 lists none; N17) | Rendered to `.cursor/commands` (L3). documented: plugins carry commands (R10). Execution not measured (N18) |
| Skills | The `skills/*/SKILL.md` set discoverable (L2) | Linked into `.claude/skills` (L2). documented: plugin skills (C4) | documented: `.agents/skills` scan (X3). Host path match not measured (derived, N4) | documented: `.agents/skills`, `.claude/skills` and others (R5). Adapter writes none (R4) |
| Subagents and read-only gates | Gate profiles that cannot write (L3) | documented: plugin agents ignore `permissionMode`, `hooks`, `mcpServers`, `initialPrompt` (C4). Effect of `tools:` not measured (N19) | documented: `.codex/agents/*.toml`; permissions inherited, no per-agent override (X5) | documented: `.cursor/agents` with `readonly` (R6). Adapter sets it (L3) |
| Blocking hook before a tool call | Exit `2` blocks (`RA-11`) | documented (C1). measured: `graph_first_guard.py` refused a recursive grep (C1) | documented: exit `2` plus stderr reason; `"ask"` unsupported (X1) | documented: exit `2` blocks; other failures proceed unless `failClosed: true` (R1) |
| Session and compaction hooks | `SessionStart`, `Stop`, `PreCompact`, `PostCompact`, `SessionEnd` (L1) | documented: all exist (C1) | documented: all exist; `SessionEnd` 1 s default, 3 s maximum (X1) | documented: no post-compact event (R1); `PostCompact` not mapped (R2) |
| Permission deny rules | The `permissions.deny` list (L1) | documented: permission rules limit Read/Edit/Write (C2) | documented: command rules, experimental, for Bash entries (X6). Other entries not measured (N20) | not measured (N21). `.cursorignore` blocks file access (R8). The adapter writes no permissions (R4) |
| Sandbox filesystem and network | The `sandbox` block, as defence additional to U1 (L1) | documented: the vendor states "Bash sandboxing isn't a security boundary." (C2) | documented: OS sandbox, network off by default, domain allowlist needs `features.network_proxy`, MCP not filtered (X4) | documented: `.cursor/sandbox.json`; run modes are "best-effort guardrails" (R8) |
| Protection of `.agents` | Agent cannot edit the framework copy (L1) | Template declares `Edit(/.agents/**)` and `denyWrite` `./.agents` (L1) | documented: `.agents` read-only in `workspace-write` (X4) | documented: `.agents` not in the protected list read (R8) |
| `.env` read block | No read of `.env` (`RA-09`) | Template declares `Read(/.env)`, `Read(/**/.env*)`, `denyRead` (L1); tool effect documented (C2) | documented: possible with permission profiles, beta (X4) | documented: `.cursorignore` (R8). No read-deny field in the sandbox fields read |
| MCP registration | `graphify` and GitHub servers registered (L4, L9) | `graphify` merged into `.mcp.json` (L2). GitHub not in the template (L4) | documented: `config.toml` `mcp_servers`, trusted project (X7). No installer target (L2) | documented: `.cursor/mcp.json` (R9). Adapter overwrites it (L3). GitHub not registered (R9) |
| Git hooks | `pre-commit`, `commit-msg`, `pre-push` (G1) | Installed by `install.py` (G1) | Harness-independent (G1). Commit may need approval outside the sandbox (X4, documented) | Installed for `--target cursor` (G1) |
| Plugin packaging | One versioned unit (C4) | documented (C4); measured: `plugin validate` exit `0` (C5) | documented (X8); IDE extension lacks plugins | documented (R10); individual install from a repository marketplace not measured (N12) |
| Hook trust step | Hooks active after install, with no silent skip (L1) | documented: plugin needs one install per clone (C4). Hook trust prompt not measured (N22) | documented: trusted project and per-hook hash trust (X1) | documented, two passages disagree (R1) |

### 3.2 Evidence table

| Id | Source |
| :--- | :--- |
| E1 | Commands and results of section 1.2, main session |
| E2 | Vendor pages opened in a browser, main session |
| C1 | `https://code.claude.com/docs/en/hooks`; refusal observed in the main session |
| C2 | `https://code.claude.com/docs/en/sandboxing` |
| C3 | `https://code.claude.com/docs/en/memory` |
| C4 | `https://code.claude.com/docs/en/plugins/components`, `/plugins/manifest-reference`, `/plugins/install`, `/plugins/security`, `/plugins/host-marketplace` |
| C5 | Prototype in a scratch copy, later deleted: `claude plugin validate <dir>` on CLI `2.1.352`, exit `0`, one warning. `grep -lE` over `agents/*.md` for the four ignored keys: no match |
| C6 | Sandbox configuration of the session; `claude/settings.hooks.json` |
| X1 | `https://learn.chatgpt.com/docs/hooks`; `docs/plans/061_PHASE1_DEBATE.md` section H8 (source reading); `hooks/on_commit.py` `block()`; `scripts/graph_first_guard.py` `decide()` |
| X2 | `https://learn.chatgpt.com/docs/agent-configuration/agents-md`; `wc -c agents.md` = 19958; limit 20000 in `scripts/verify_references.py:64` |
| X3 | `https://learn.chatgpt.com/docs/build-skills` |
| X4 | `https://learn.chatgpt.com/docs/agent-approvals-security`, `/docs/permissions`, `/docs/config-file/config-advanced` |
| X5 | `https://learn.chatgpt.com/docs/agent-configuration/subagents` |
| X6 | `https://learn.chatgpt.com/docs/agent-configuration/rules` |
| X7 | `https://learn.chatgpt.com/docs/extend/mcp` |
| X8 | `https://developers.openai.com/plugins/build/plugins`; `/docs/plugins` for the IDE statement |
| R1 | `https://docs.grok.com/build/agents-window/hooks` |
| R2 | `https://docs.grok.com/build/agents-window/reference/third-party-hooks` |
| R3 | `scripts/graph_first_guard.py` run with two payloads for `grep -rn foo docs`: `Bash` exit `2`, `Shell` exit `0`; `scripts/graph_first_guard.py:62` |
| R4 | `scripts/cursor_adapter.py` `install_cursor_bridge` |
| R5 | Cursor `/skills` page, same documentation site as R1 |
| R6 | Cursor subagents page, same site |
| R7 | Cursor rules page, same site: "A file mention ... The file's contents are not inlined into the prompt" |
| R8 | Cursor `/reference/sandbox` and `/agent/security` pages, same site |
| R9 | Cursor MCP page, same site; `KI-062-22`; appendix 063 row 3 (`9c521e4b`) in `docs/roadmaps/core/pipeline/021-030-program-queue.md` |
| R10 | Cursor plugins page, same site |
| G1 | `scripts/install.py` `install_host_git_hooks`; ADR-0041 section 3 |
| F1 | `F-055-N1` in `docs/audits/UPSTREAM_FINDINGS_FROM_HOSTS.md` |
| L1 | `claude/settings.hooks.json` |
| L2 | `scripts/install.py` |
| L3 | `scripts/cursor_adapter.py` |
| L4 | `claude/mcp.json` |
| L5 | `agents.md` section 0; `config/rule_triggers.json` |
| L6 | `scripts/sync_agents_pin.py` |
| L7 | `workflows/audit_workflow.md` |
| L8 | `scripts/verify_references.py` |
| L9 | `config/github_mcp.json`, as cited by ADR-0041 section 1 |
| L10 | `hooks/on_commit.py` |
| L11 | `docs/audits/PROMPT_AUDIT_REPORT-060.md` |

Open defects of the git hook layer (G1): `KI-062-39`, `KI-063-3`, `KI-063-4`, `KI-063-5`.

Claude Code hook events that exist and that the framework does not use include `UserPromptSubmit`, `SubagentStart`, `SubagentStop`, `PermissionRequest`, `InstructionsLoaded`, `ConfigChange` and `PreModelSwitch` (documented, C1).

---

## 4. U6 inventory: native functions against framework pieces

ADR-0041 U6 asks whether a harness already does what the framework implements itself. "Candidate" means the piece can be examined for removal. It is not a decision.

| Framework piece (file) | Native function (source) | What the framework piece does that the native one does not | State and reason |
| :--- | :--- | :--- | :--- |
| Rule lazy-load table (`agents.md` section 0, `config/rule_triggers.json`) | Path-scoped `.claude/rules/*.md` (documented, C3) | States activity triggers ("after 3 consecutive failures", "entering the Quality Gate") that a file path does not express. Feeds the Cursor `.mdc` rendering (L3) | keep: native loading is documented for file reads only |
| `CLAUDE.md` import (`add_claude_import`, `scripts/install.py:689`) | Direct `AGENTS.md` reading (documented, C3) | Works when a host already has a `CLAUDE.md`. Reaches a file under `.agents/`, which is not read as `AGENTS.md`. Also imports profile rules | keep: both conditions of native reading fail in such a host |
| Skill links (`scripts/install.py:1197`) | `.agents/skills` discovery in Codex and Cursor (documented, X3, R5) | Claude links: the installer states Claude Code does not read inside a submodule. Excludes `graphify` and removes retired links | keep: the links serve Claude Code; no Codex or Cursor skill copy exists to remove (R4) |
| `.cursor/agents` rendering (`scripts/cursor_adapter.py:454`) | `.claude/agents` compatibility (documented, R6) | Derives `readonly` from `tools:`. `tools:` is not in the Cursor field list | keep: read-only gates would be lost (derived) |
| No Cursor hook renderer (`scripts/cursor_adapter.py` writes none) | Third-party hook loading (documented, R2) | Nothing is implemented. Native loading leaves two gaps: `PostCompact` unmapped, guard ignores `Shell` (R3) | candidate: the native loading may replace a renderer that was never written; not measured (N7, N8) |
| Symlink install plus `scripts/sync_agents_pin.py` | Plugin install, marketplace `#<tag>` pin, `version` (documented, C4) | Verifies the SSH signature of a tag against the pinned `config/allowed_signers`, refuses a dirty tree, reports moved tags (L6) | keep: no signature check is stated on the pages read (not measured, N23) |
| Size limit on `agents.md` (`scripts/verify_references.py:64`) | `/doctor prompt-audit`, v2.1.283+ (documented, C3) | Fails a build on a byte count | keep: a deterministic exit code; the native command was not run |
| Manual prompt audit (`docs/audits/PROMPT_AUDIT_REPORT-060.md`) and `precision_audit` step (`workflows/audit_workflow.md`) | `/doctor prompt-audit` (documented, C3) | `precision_audit` runs a SkillOpt rules-consistency pass on human authorization | candidate: overlap in purpose; depth of the native audit not measured (N16) |

---

## 5. Plugin against injection

Injection means the current method: `scripts/install.py` links or writes files into the host project.

### 5.1 What each covers

| Component | Plugin (Claude Code) | Injection |
| :--- | :--- | :--- |
| Skills, commands, agents, hooks, MCP servers | documented (C4) | Skills, commands, agents linked; hooks and `graphify` MCP merged (L2) |
| LSP (Language Server Protocol) servers, output styles, workflows, monitors, `bin/` | documented (C4) | No installer step (L2) |
| Permissions and sandbox settings | No manifest field (documented, C4) | Merged into `.claude/settings.json` (L2) |
| `CLAUDE.md` | A plugin-root file is not loaded (documented, C4) | Import line appended (L2) |
| Git hooks and setting files | Not a component (documented, C4) | Installed (G1) |

### 5.2 Version pin

| Plugin | Injection |
| :--- | :--- |
| Marketplace pinned with `#<tag>`; `version` pins the plugin (documented, C4) | Submodule commit; updates go to signed `vX.Y.Z` tags only (L6) |

### 5.3 Update

| Plugin | Injection |
| :--- | :--- |
| Installed copy at `~/.claude/plugins/cache/<marketplace>/<plugin>/<version>/`; project scope writes `enabledPlugins`; each collaborator installs once per clone (documented, C4) | `sync_agents_pin.py` moves the pin; locks `.bridge_claude.lock` and `.bridge_cursor.lock` record the installed commit (L2, L6) |

### 5.4 Support per harness

| Harness | Plugin | Injection |
| :--- | :--- | :--- |
| Claude Code | documented (C4); prototype validated, not installed or run (C5) | `--target claude` (L2) |
| Codex | documented: root `plugin.json` or `.codex-plugin/plugin.json`; skills, `.mcp.json`, `hooks/hooks.json`; marketplace at `$REPO_ROOT/.agents/plugins/marketplace.json`, enabled in `.codex/config.toml`; `codex plugin marketplace add owner/repo --ref <ref>`; plugin hooks receive `CLAUDE_PLUGIN_ROOT` and need trust; no IDE extension support. Agents, commands and instruction files: not measured (X8, N5) | No target. `--target` takes `claude`, `cursor`, `both` (L2) |
| Cursor | documented: `.cursor-plugin/plugin.json` with rules, skills, agents, commands, MCP servers, hooks; the open "Agent Plugins" format carries skills and MCP only; team marketplaces need a paid plan (R10) | `--target cursor`: commands, rules, agents, `mcp.json` (R4) |

### 5.5 Naming change

| Name | With a Claude Code plugin | With injection |
| :--- | :--- | :--- |
| Command | `/<plugin>:<file>`. A plugin named `agents` would keep `/agents:audit` (not measured, derived, C5, N14) | `/agents:<file>` |
| Agent | `<plugin>:<name>`: `qa-agent` becomes `agents:qa-agent` (not measured, derived, C5, N14) | `qa-agent` |
| MCP tool | `mcp__plugin_<plugin>_<server>__<tool>` (documented, C4) | `mcp__<server>__<tool>` |

The prototype used the name `agents-framework` (C5).

### 5.6 What remains in `install.py` with a plugin

| Remaining item | Reason | Ids |
| :--- | :--- | :--- |
| `permissions.deny` and `sandbox` merge | No manifest field | C4, L2 |
| `CLAUDE.md` import | Not loaded from a plugin root | C4, L2 |
| Git hooks | Not a plugin component | C4, G1 |
| `.cursor/` rendering and any Codex setup | A Claude Code plugin does not produce them (not measured, derived, N14) | R4 |

### 5.7 Prototype result (C5, `measured`)

| Item | Result |
| :--- | :--- |
| Content | `agents/`, `commands/`, `skills/`, the `hooks` object as `hooks/hooks.json`, `claude/mcp.json` as `.mcp.json`, a `plugin.json` |
| Validation | Exit `0`, one warning: one component under `skills/` is a symlink and was not read |
| Listed | 7 hook entries, the `graphify` MCP server, skills, commands. Output was cut at 60 lines, so agents were not seen in it |
| Paths | Hook commands keep `.agents/...`, so as packaged they run the submodule copy. Moving them needs `${CLAUDE_PLUGIN_ROOT}` (C4, derived) |
| Agent keys | No `agents/*.md` declares `hooks`, `permissionMode`, `mcpServers` or `initialPrompt` |
| Not done | The plugin was not installed or run |

### 5.8 `F-055-N1` under a Claude Code plugin

Every cell in the last column is `not measured (derived)` (N14). The finding stays unticked in its register (F1).

| Row | Vector (short) | Recorded status (F1) | What a plugin would change |
| :--- | :--- | :--- | :--- |
| `Q1` | Agent-written `_mode.py` imported by hooks | Closed for the template by the whole-`.agents` write-deny | Hook code moves to the plugin cache; it still runs outside the sandbox (C4) |
| `Q2` | `core.fsmonitor` in the submodule gitdir | Closed by the gitdir write-deny | A plugin carries no write-deny. The submodule and its gitdir remain while the submodule remains |
| `Q3` | MCP servers from writable code; host-root `graphify/` shadow | Closed: `mcp_servers/` by the whole-`.agents` deny, the shadow by `-I` | Server code moves to the cache; still outside the sandbox. The `graphify` command points into `.agents/venv_skillopt` (L4) |
| `Q4` | Subagent `hooks:` | Closed by the whole-`.agents` deny | Plugin agents ignore `hooks` (documented, C4) |
| `Q5` | `make` recipe the agent can edit | Closed by the whole-`.agents` deny | No change: the `Makefile` is not a plugin component |
| `Q7` | Bare `python3` from `PATH` | Open | Unchanged |
| `Q11` | Instruction files | Closed inside `.agents`; open for host `CLAUDE.md` and `.claude/rules/` | Host `CLAUDE.md` unchanged: a plugin does not carry it |
| `E8` | Import shadowing through git hooks | Closed by the whole-`.agents` deny | Git hooks are not a plugin component |
| New | The cache directory itself | Not in the register | It needs its own write protection, for the Edit/Write tools too. The session configuration lists `~/.claude/plugins` under write-deny; the template declares neither that nor `Edit(~/.claude/plugins/**)`; the sandbox does not limit Edit/Write (C2, C6) |

**Statement on this evidence.** A plugin alone does not close `F-055-N1`. It moves code from the project tree to `~/.claude/plugins/cache`, and that code still runs outside the sandbox. Criterion to measure it: install the plugin in a scratch host and repeat the register reproduction for each row against the cache path.

---

## 6. `not measured` register

| Id | Statement | Criterion that closes it | Needs |
| :--- | :--- | :--- | :--- |
| N1 | Codex loads the 6 hook events and blocks on exit `2` | One contract test per event in a trusted project | Codex install (human decision) |
| N2 | Codex expands `@` imports | A session in which a marker string from an imported file is visible | Codex install |
| N3 | Codex reads `AGENTS.md` from a symlink to `.agents/agents.md`; nucleus lowercase `agents.md` is found | Same marker test, host and nucleus, on case-insensitive and case-sensitive filesystems | Codex install |
| N4 | Codex finds `.agents/skills` of a host submodule | Skill list of a session in a scratch host | Codex install, scratch host |
| N5 | A Codex plugin carries agents, commands or instructions | Vendor manifest reference or an install that lists them | Codex install |
| N6 | App `3.21.16` behaves as the "Agents Window" pages say | Each control of section 3 run in one session | Cursor session |
| N7 | Cursor passes `Shell` or `Bash` to a third-party hook, and sets `CLAUDE_PROJECT_DIR`, which the hook commands use | A hook that logs its payload and environment | Cursor session, scratch host |
| N8 | Cursor runs the framework hooks of `.claude/settings.json` | Observed block from `graph_first_guard.py` or `on_commit.py` | Cursor session, scratch host |
| N9 | Cursor loads `.mdc` rules by `globs` | Marker string visible after opening a matching file | Cursor session |
| N10 | Cursor lists a skill twice when `.claude/skills` links exist | Skill list of a session | Cursor session, scratch host |
| N11 | `.claude/agents` alone loses the read-only restriction in Cursor | A gate agent attempts an edit | Cursor session, scratch host |
| N12 | Individual install from a Cursor repository marketplace | One install by an individual account | Cursor session |
| N13 | The graph-first guard finds a prior query in a Codex or Cursor transcript. It parses `tool_use` blocks (`scripts/graph_first_guard.py:180`); another format would make each tree search denied (derived) | A query followed by a search is allowed | Codex install, Cursor session |
| N14 | Claude Code plugin: installed hooks run from the cache; agents and commands appear under the names of section 5.5; no `.cursor/` or `.codex/` file is written; `F-055-N1` rows | Criterion of section 5.8, plus the agent list, the command list and `git status` of that scratch host | Scratch host |
| N15 | `session_end_hook.py` finishes within the Codex `SessionEnd` limit of 3 s | Timed run under Codex | Codex install |
| N16 | Depth of `/doctor prompt-audit` | One run compared with the findings of the 060 audit (L11) | Claude Code session |
| N17 | Codex loads a rule at its trigger, and offers user commands, without a plugin | For each of the two: the vendor page that states the mechanism and one session that shows it (marker string of a rule visible after its trigger; a framework command run by name), or the record that no page read states one | Codex install |
| N18 | Cursor runs a file of `.cursor/commands` | One framework command run by name in a session | Cursor session, scratch host |
| N19 | `tools:` of a gate profile removes the write tools in Claude Code | A gate agent lists its tools and attempts an edit | Claude Code session |
| N20 | Codex has a counterpart for the `permissions.deny` entries that are not Bash entries | One attempt per entry type (`Read`, `Edit`, `mcp__`) in a trusted project | Codex install |
| N21 | Cursor has a counterpart for the `permissions.deny` entries | One attempt per entry type (`Read`, `Edit`, `Bash`, `mcp__`) in a session | Cursor session, scratch host |
| N22 | Claude Code asks for trust before it runs the hooks of a new clone | First session in a fresh clone of a scratch host | Claude Code session, scratch host |
| N23 | A Claude Code plugin install verifies the signature of the tag it pins | The vendor page that states it, or one install from a tag with no valid signature | Scratch marketplace |

---

## 7. Findings to route

| Found violation or gap | Root cause | Atomic rectification (destination) | Law applied |
| :--- | :--- | :--- | :--- |
| `graph_first_guard.py` exits `0` for tool name `Shell` (measured, R3) | `SHELL_TOOLS = ("Bash", "bash")` at `scripts/graph_first_guard.py:62`. `hooks/on_commit.py` reads only `tool_input.command`, so it does not depend on the name (L10) | destination: appendix 064, decided by ADR-0042 | ADR-0041 U3; `rules/graphify.md` query-first |
| The constitution is not guaranteed in context in Cursor (documented, R7) | `00-constitution.mdc` holds only a sentence with `@agents.md` or `@.agents/agents.md` (`scripts/cursor_adapter.py:399`) | destination: appendix 064, decided by ADR-0042 | ADR-0041 U3 |
| Skills may be discovered twice in Cursor when `.claude/skills` links exist (not measured, derived, R5, R6, N10) | Cursor documents both `.agents/skills/` and `.claude/skills/`. The `.cursor/agents` and `.claude/agents` pair resolves by name, `.cursor/` wins (documented, R6) | destination: appendix 064, decided by ADR-0042 | ADR-0041 U6 |
| Native `.agents/skills` discovery would expose `skills/graphify` (not measured, derived, X3, R5, N4, N10) | The exclusion is an installer link rule for Claude Code only (`scripts/install.py:92`) | destination: appendix 064, decided by ADR-0042 | ADR-0041 U1 |
| Host skills path for Codex is a layout coincidence (not measured, derived, X3, N4) | The submodule sits at `.agents/`, so `.agents/skills/<name>/SKILL.md` is the scanned path | destination: appendix 064, decided by ADR-0042 | ADR-0041 U6 |

---

## 8. Open decisions for ADR-0042

| # | Question | Options | Ids |
| :--- | :--- | :--- | :--- |
| Q-A | How is the framework distributed to Claude Code? | (a) injection with `install.py`; (b) plugin plus a reduced `install.py`; (c) both, chosen by the adopter | C4, C5, L2, L6 |
| Q-B | How is it distributed to Codex? | (a) a new `install.py` target; (b) a Codex plugin plus a reduced installer; (c) no Codex distribution until N1-N5 are closed | X1, X2, X3, X8 |
| Q-C | How is it distributed to Cursor? | (a) the current `.cursor/` rendering; (b) rendering plus native third-party hook loading; (c) a Cursor plugin | R1, R2, R4, R10 |
| Q-D | How are the MCP servers registered in Cursor? | (a) the adapter writes `.cursor/mcp.json`, with its overwrite (`KI-062-22`) and GitHub gap addressed; (b) the user-level `~/.cursor/mcp.json`; (c) inside a plugin; (d) by hand with a guide | R9, R10, L3 |
| Q-E | How are the MCP servers registered in Codex? | (a) `.codex/config.toml` written by the installer; (b) `~/.codex/config.toml` by the human; (c) `.mcp.json` inside a plugin | X7, X8 |
| Q-F | Does a plugin close `F-055-N1`, and what is recorded in the register? | (a) record that a plugin alone does not close it, on derived evidence; (b) defer the record until N14 is measured | C4, C6, F1 |
| Q-G | Which measurements are required before the distribution is decided? | (a) none; (b) a scratch host (N14); (c) also a Cursor session (N6-N12); (d) also a Codex install, a download the human decides (N1-N5) | E1, D11 |
