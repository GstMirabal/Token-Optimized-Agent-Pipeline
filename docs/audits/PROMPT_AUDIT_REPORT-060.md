# Structural Audit Report: Prompt text loaded in a nucleus session (Sprint 060, unit J-01)
**Audit ID**: #A060-J01
**Auditor**: implementer_agent (measurement and findings only; no gate verdict is emitted by this profile)
**Date**: 2026-12-05
**Session**: 8f557f24-12e1-4cb3-b0bf-690231276a45 (`claude-code`, nucleus, branch `ai-sprint/060`)

---

## Executive Summary

Scope: the text the harness loads into a nucleus Claude Code session at start without the agent asking for it (plan decision D11, `docs/sprints/060-core-pipeline/IMPLEMENTATION_PLAN.md` line 80). Method: inventory, then bytes per file, then findings with proof.

| Metric | Result | Command |
| :--- | :--- | :--- |
| Repository-controlled bytes loaded per session | 25,830 | sum of the four rows marked "Per-session" in section 1 |
| User-level bytes loaded per session (outside the repository) | 4,911 | `wc -c ~/.claude/projects/<encoded nucleus root>/memory/MEMORY.md` |
| Measured first turn of this session | 45,893 tokens | `python3 scripts/session_cost.py --bound --session 8f557f24-12e1-4cb3-b0bf-690231276a45` printed `OK context=98400 first_turn=45893 ratio=2.1` |
| Tokens per file | not measurable in this session | section 2 |
| Findings | S0: 0, S1: 0, S2: 3, S3: 2 | section 3 |
| Architectural Purity, Governance Compliance, Unit Coverage scores of the template | not measured | no instrument produces them for prompt text |

---

## 1. Inventory

### Per-session (loaded without the agent asking)

| # | Item | Loaded as | How it was established | Bytes | Command |
| :--- | :--- | :--- | :--- | ---: | :--- |
| 1 | `CLAUDE.md` | Project instructions | The harness loads `CLAUDE.md` at the repository root; its single line is the import `@agents.md` (`CLAUDE.md` line 1). Both files appear as "Contents of ... CLAUDE.md" in this session's context | 11 | `wc -c CLAUDE.md` |
| 2 | `agents.md` | Imported by `CLAUDE.md` line 1 | Same evidence as row 1; `rules/token_economy.md` line 25 states "`agents.md` auto-loads via the host `CLAUDE.md` import" | 19,998 | `wc -c agents.md` |
| 3 | `description:` line of the 14 files in `agents/` | Subagent descriptions | Harness behaviour: Claude Code reads `.claude/agents/*.md` frontmatter into the subagent listing. The 14 entries of `.claude/agents/` are symlinks to `agents/*.md` (`ls -la .claude/agents`). The body of each file loads only when that agent is dispatched | 4,929 (lines include the `description: ` key and newline) | `grep -h "^description:" agents/*.md | wc -c` with the 14 file names written out |
| 4 | `description:` line of the 13 files in `commands/` | Slash-command descriptions (`/agents:*`) | Harness behaviour: Claude Code lists `.claude/commands/**` descriptions. The 13 entries of `.claude/commands/agents/` are symlinks to `commands/*.md` (`ls -la .claude/commands/agents`). The body loads only when the command runs | 892 | `grep -h "^description:" commands/*.md | wc -c` with the 13 file names written out |
| 5 | `MEMORY.md` (user auto-memory, outside the repository) | Auto-memory index | Listed as "user's auto-memory" in this session's context; harness behaviour. Not repository content, so not a target of any finding | 4,911 | `wc -c ~/.claude/projects/<encoded nucleus root>/memory/MEMORY.md` |

Per-session total: repository-controlled rows 1-4 = 11 + 19,998 + 4,929 + 892 = **25,830 bytes**; with row 5 = **30,741 bytes**.

### Per-session candidates that were checked and are NOT loaded in the nucleus

| Item | Why it is excluded | Command and result |
| :--- | :--- | :--- |
| Boot briefing of `python3 scripts/session_start.py` | The nucleus `.claude/settings.json` registers no `SessionStart` hook. The hook exists only in the host template `claude/settings.hooks.json` line 136 | `grep -c "SessionStart" .claude/settings.json` printed `0` |
| MCP registrations of `claude/mcp.json` (`graphify`, `github`) | The nucleus has no project `.mcp.json`; `claude/mcp.json` is a template that `scripts/install.py` merges into a host `.mcp.json` (`scripts/install.py` line 18) | `ls -la .mcp.json` exited 1 with `No such file or directory` |
| `.claude/settings.json`, `.claude/settings.local.json` | Harness configuration, not model-visible text | not measured as prompt |
| User-scope MCP server instructions (claude.ai Docs, Gmail, Drive, Shopify, easel) | Block "MCP Server Instructions" is present in this session's context; it is user configuration outside the repository | size not measured, see section 2 |

### On invocation only (not in the per-session total)

| Item | Loaded when | Bytes | Command |
| :--- | :--- | ---: | :--- |
| Boot briefing, briefing-only form (34 lines) | `/agents:start` runs the boot (`commands/start.md` lines 9-10); the `--boot` form was not run here because it claims the anchor | 3,485 | `python3 scripts/session_start.py | wc -c` |
| Bodies of the 13 `commands/*.md` | The command is invoked | 3,835 (all 13, descriptions included) | `wc -c` over the 13 files |
| Bodies of the 14 `agents/*.md` | The agent is dispatched | 47,814 (all 14, descriptions included) | `wc -c` over the 14 files |

### Lazy-loaded rule files (`agents.md` section 0 index; separate from the per-session total)

| File | Bytes | Command |
| :--- | ---: | :--- |
| `rules/code_craft.md` | 19,646 | `wc -c rules/code_craft.md` |
| `rules/django_backend_standard.md` | 5,611 | `wc -c rules/django_backend_standard.md` |
| `rules/documentation_standard.md` | 14,941 | `wc -c rules/documentation_standard.md` |
| `rules/frontend_modular_standard.md` | 1,837 | `wc -c rules/frontend_modular_standard.md` |
| `rules/graphify.md` | 6,365 | `wc -c rules/graphify.md` |
| `rules/LEGACY_RULE_CONCORDANCE.md` | 3,344 | `wc -c rules/LEGACY_RULE_CONCORDANCE.md` |
| `rules/loop_governance.md` | 3,345 | `wc -c rules/loop_governance.md` |
| `rules/project_topology.md` | 40,613 | `wc -c rules/project_topology.md` |
| `rules/qa_and_testing.md` | 20,328 | `wc -c rules/qa_and_testing.md` |
| `rules/skills_and_integrations.md` | 7,594 | `wc -c rules/skills_and_integrations.md` |
| `rules/token_economy.md` | 9,176 | `wc -c rules/token_economy.md` |
| Total (11 files) | 132,800 | one `wc -c` call over the 11 files |

Per-file bytes for the 14 agent files, in `wc -c` order: `agent_orchestrator.md` 4,182; `devops_agent.md` 4,647; `doc_orchestrator.md` 2,176; `git_sync_agent.md` 1,141; `governance_learner.md` 1,783; `implementer_agent.md` 3,544; `orchestrator.md` 1,745; `principal_agent.md` 3,853; `qa_agent.md` 5,628; `rule_validator.md` 4,427; `skill_architect.md` 2,846; `tester_agent.md` 3,639; `token_economy_agent.md` 6,790; `topology_mapper.md` 1,413 (command: one `wc -c` over the 14 files). Per-file bytes for the 13 command files: `audit.md` 154; `close.md` 521; `deployment.md` 159; `extract.md` 173; `graphify.md` 241; `harden.md` 156; `pipeline.md` 144; `reconcile.md` 155; `remediation.md` 166; `revdoc.md` 158; `skill-forge.md` 144; `standardization.md` 152; `start.md` 1,512 (command: one `wc -c` over the 13 files).

---

## 2. Measurement

| Quantity | Value | Command |
| :--- | :--- | :--- |
| Bytes per file | section 1 | `wc -c <file>`, one call per group |
| Tokens per file | **not measurable in this session** | see criterion below |
| Session first turn (measured) | 45,893 tokens | `python3 scripts/session_cost.py --bound --session 8f557f24-12e1-4cb3-b0bf-690231276a45` printed `OK context=98400 first_turn=45893 ratio=2.1` |

Why tokens per file are not measurable: no tokenizer instrument exists in the repository or in the venv. `grep -rln "tiktoken\|count_tokens\|anthropic" scripts requirements-core.txt` matched only `scripts/audit_cursor_models.py`, where the string is a vendor label (lines 68 and 173), and `ls venv_skillopt/lib/python3.13/site-packages` lists no `tiktoken`, no `anthropic` and no `tokenizers` package. No bytes-to-tokens ratio is stated here, because none was measured.

Criterion that would make it measurable: an instrument that reports the model's own token count for a text (a count-tokens call, or a transcript record that separates the context layers). With it, `first_turn` splits into harness system prompt, tool definitions, MCP instructions and repository text. Until then the only measured token figure is the total `first_turn`; the share of it that comes from the 25,830 repository bytes is unmeasured.

---

## 3. Structural Findings and Rule Amendments

Severity per `rules/qa_and_testing.md` section 4 (S2: exact line and the source it contradicts; S3: wording). No S0 and no S1 finding was proved. Closure rows are proposals for the plan (plan line 278); the number `J-03` onward is provisional.

| ID | Sev | File:line | Finding | Proposed closure row |
| :--- | :--- | :--- | :--- | :--- |
| PA-01 | S2 | `agents.md:67`, `rules/token_economy.md:10` | Loaded text sends the agent to the graph "via MCP or CLI" and to `graphify query "<question>"` / MCP `query_graph`; `rules/graphify.md:28-29` says the route is `python3 scripts/graph_query.py`, "Natural-language queries are not used", and the MCP tools "are not a graph query route" | J-03 `implementer_agent`: edit `agents.md` line 67 to name `python3 scripts/graph_query.py` (host: `python3 .agents/scripts/graph_query.py`) and edit `rules/token_economy.md` line 10 to the same command; done when `git grep -n "query_graph" -- rules agents.md` and `git grep -n "via MCP or CLI" -- agents.md` print nothing and `make verify` exits 0 |
| PA-02 | S2 | `agents.md:66`, `rules/token_economy.md:25` | Loaded row says re-read `agents.md` "at session start"; `rules/token_economy.md:25` says `agents.md` "auto-loads" and is re-read "only after context compaction (`agents.md section 2 anti_amnesia`)", citing the row it contradicts. A session-start re-read of `agents.md` repeats 19,998 bytes already loaded by row 2 of section 1 | J-04 `implementer_agent`: edit `agents.md` line 66 so `docs/active_state.json` is read at session start and `agents.md` only after compaction; done when `grep -n "anti_amnesia" agents.md` shows no "session start" next to `agents.md` and `make verify` exits 0 |
| PA-03 | S2 | `agents.md:106` | Loaded row names the sprint directory `docs/sprints/[Sprint_ID]-[Stack]-[Layer]/`; the code that creates it derives `NNN-layer-app` (`scripts/session_state.py:817`), and every directory is `NNN-core-pipeline`. The same placeholder text is in `agents/implementer_agent.md` (1 match) and `workflows/pipeline_workflow.md` (6 matches) | J-05 `implementer_agent`: replace `[Stack]-[Layer]` with `[Layer]-[App]` in `agents.md` line 106 (the two other files go to their owners); done when `git grep -c "Sprint_ID\]-\[Stack\]-\[Layer\]" -- agents.md` prints `0` and `make verify` exits 0 |
| PA-04 | S3 | `agents/governance_learner.md:3`, `agents/devops_agent.md:3` | Two loaded subagent descriptions each claim the forced `/memory/` purge at sprint close ("force-purge /memory/ afterward" and "run the forced memory purge"); `workflows/close_workflow.md:32` (Phase 3) names no owner; `agents/implementer_agent.md` (profile text) states the close purge stays with `devops_agent` | J-06 owner of `agents/`: delete "and force-purge /memory/ afterward (Zero Tolerance)" from `agents/governance_learner.md` line 3 and its `memory_purge` row at line 19; done when `git grep -n "memory_purge" -- agents` prints nothing and `make verify` exits 0 |
| PA-05 | S3 | `agents.md:151` | Loaded row `RA-03` prescribes `docs/hotfixes/[H-ID]-[Layer].md`; the eight tracked files end in a topic, not a layer: `-secrets`, `-deployment`, `-cursor`, `-pipeline`, `-tests`, `-mcp`, `-bridge`, `-broker` | J-07 `implementer_agent`: replace `[Layer]` with `[Topic]` in `agents.md` line 151; done when `git grep -n "H-ID\]-\[Layer\]" -- agents.md` prints nothing and `make verify` exits 0 |

### Proof commands

| ID | Command | Output that proves it |
| :--- | :--- | :--- |
| PA-01 | `grep -n "graph_sovereignty\|query_graph\|graphify query" agents.md rules/token_economy.md commands/graphify.md workflows/pipeline_workflow.md` | `agents.md:67` holds `graph_sovereignty` with "via MCP or CLI"; `rules/token_economy.md:10` holds `graphify query "<question>"` / MCP `query_graph` |
| PA-01 | `Read rules/graphify.md offset 28 limit 2` | line 28: "Natural-language queries are not used"; line 29: "its MCP tools are not a graph query route" |
| PA-02 | `grep -n "anti_amnesia" agents.md rules/token_economy.md agents/implementer_agent.md workflows/start_workflow.md` | `agents.md:66` "at session start and after any context compaction"; `rules/token_economy.md:25` "re-read it only after context compaction" |
| PA-03 | `git grep -n "docs/sprints/" -- scripts/session_state.py` | line 817: `f"docs/sprints/{sprint_id:03d}-{layer_value}-{app_value}"` |
| PA-03 | `ls docs/sprints` | 40 directories named `NNN-core-pipeline` (021 to 060) plus `core` |
| PA-03 | `grep -rn -c "Sprint_ID\]-\[Stack\]-\[Layer\]" agents.md agents/implementer_agent.md workflows/pipeline_workflow.md rules` | `agents.md:1`, `agents/implementer_agent.md:1`, `workflows/pipeline_workflow.md:6`, every `rules/` file `0` |
| PA-04 | `git grep -n "memory_purge\|memory_wipe" -- agents workflows config scripts hooks` | `agents/governance_learner.md:19` `memory_purge`; `workflows/close_workflow.md:27` and `:32` `memory_wipe`; no profile `memory_purge` row in `agents/devops_agent.md`, whose line 19 holds the forced purge under `close_workflow` |
| PA-04 | `grep -n -i "purge" agents/governance_learner.md agents/devops_agent.md` | `governance_learner.md:3` and `:19`, `devops_agent.md:3` and `:19` |
| PA-05 | `git ls-files docs/hotfixes` | `H-002-secrets.md`, `H-003-deployment.md`, `H-004-cursor.md`, `H-005-pipeline.md`, `H-006-tests.md`, `H-007-mcp.md`, `H-008-bridge.md`, `H-009-broker.md` |

---

## 4. Examined and not found

| Check | Command | Result |
| :--- | :--- | :--- |
| Every path named by `agents.md` that is a file or script exists | `git ls-files docs/0_SYSTEM_OVERVIEW.md docs/guides/WORKFLOWS_STEP_MAP_GUIDE.md docs/guides/RULE_PRECEDENTS_GUIDE.md docs/standards/templates/BLUEPRINT_TEMPLATE.md docs/audits/UPSTREAM_FINDINGS_FROM_HOSTS.md config/rule_triggers.json scripts/graph_update.py skills/omni-context-minimizer/scripts/omni_minimizer.py skills/topology-monitor/scripts/legacy_app_auditor.py docs/guides/SELF_IMPROVEMENT_GUIDE.md rules/LEGACY_RULE_CONCORDANCE.md scripts/_mode.py scripts/install.py scripts/verify_references.py` and the five `workflows/` files and the ADR files `ADR-0009`, `0016`, `0018`, `0019`, `0025` | All printed except `docs/0_SYSTEM_OVERVIEW.md`, which `agents.md` section 0 marks "(host-only)"; not stale |
| Section anchors cited by `agents.md` rows exist | `grep -n -E "^#{1,3} " rules/code_craft.md rules/qa_and_testing.md rules/project_topology.md rules/skills_and_integrations.md rules/django_backend_standard.md docs/guides/RULE_PRECEDENTS_GUIDE.md` | `code_craft.md` sections 6 and 8, `qa_and_testing.md` sections 4 and 7, `project_topology.md` sections 5 and 6, `skills_and_integrations.md` section 4, `django_backend_standard.md` section 2 and the precedents headings for every `(precedents)` row all exist |
| Symlink parity of commands and agents | `ls -la .claude/commands/agents` and `ls -la .claude/agents` | 13 of 13 command files and 14 of 14 agent files are linked; no broken entry |
| Rule index of `agents.md` section 0 names 11 existing rule files | `git ls-files rules` | 11 files, all named in the index |
| Duplicated supply-chain text | `Read rules/project_topology.md offset 118 limit 20` and `Read docs/guides/RULE_PRECEDENTS_GUIDE.md offset 177 limit 20` | `agents.md` section 8 keeps the brief row, `rules/project_topology.md` section 6 keeps the detail (moved in Sprint 059, D18); the precedents file holds only pointers. No redundancy finding |
| `topology_mapper` description names `topology_map` in `docs/active_state.json` | `grep -c "topology_map" docs/active_state.json` | `0` in the nucleus anchor; the key belongs to hosts (`agents.md` `nucleus_neutrality`), so it is recorded as scope, not as a finding |

---

## 5. Not measured, with the reason

| Item | Reason | What would measure it |
| :--- | :--- | :--- |
| Tokens per file and the token share of the 25,830 repository bytes | No tokenizer in repository or venv (section 2) | A count-tokens instrument, or a transcript record that separates context layers |
| Size of the user-scope MCP server instructions in this session | The text is not a file; no command in this session returns its length | The same instrument, or the transcript of the first turn |
| Whether the harness loads `description:` only, or the full body, of `.claude/agents/*.md` and `.claude/commands/**` | Cited as harness behaviour; the repository cannot show it | A transcript of a fresh session and the same instrument |
| Boot briefing in its `--boot` form | `--boot` claims the anchor (`scripts/session_start.py` lines 985-995); the briefing-only form (3,485 bytes) was measured instead | Run at the next session start by the main session |
| Prose-motives audit | Separate unit of D11, not part of J-01 | Its own report |

---

## 6. Three-File Skill Standard Verification

Not applicable: this report audits prompt text, not a skill. No skill directory was created or changed.

---

## 7. Certification

No certification: Double-Gate verdicts are emitted by `qa_agent` and `tester_agent` (`agents/implementer_agent.md`). This file records measurement and findings only.
*Timestamp: 2026-12-05*
