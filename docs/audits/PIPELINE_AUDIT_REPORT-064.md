# Structural Audit Report: `.agents` nucleus (core / pipeline)
**Audit ID**: #A064-RVA
**Auditor**: `rule_validator`, nucleus mode
**Tree**: `0d25072a` on `ai-sprint/064`
**Base**: `19b9079f` (commit that added `PIPELINE_AUDIT_REPORT-059.md`); last audited sprint `59`

## Summary

Run because `docs_freshness_check.py` returned `[BLOCK] Structural change since last audit exceeds the p90 delta threshold`.
No `S0` and no `S1` finding. Six `S2`, three `S3`. No score is given. No finding has a fixing commit.

## Trigger measurement (main session, at `0d25072a`, recorded literally)

| Item | Value |
| :--- | :--- |
| `node_delta` 59 -> 64 (what the gate compares) | `7383` |
| p90 threshold | `7188` |
| 66 -> 64 (this sprint alone; it ran after 066) | `2281` |
| Window deltas | 54-55 `3280`, 55-56 `1415`, 56-57 `6100`, 57-58 `4931`, 58-59 `13862`, 59-60 `7188`, 60-61 `1989`, 61-62 `5142`, 62-63 `3717` |

## Sweep results

| Step | Command | Result |
| :--- | :--- | :--- |
| `skill_standard_check` | `python3 skills/topology-monitor/scripts/legacy_app_auditor.py` | exit `0`, `AUDIT PASSED` (main session) |
| `link_audit` | `python3 skills/slash-commander/scripts/verify_commands.py` | exit `0`, 13 commands (main session) |
| References, README counts, host terms | `verify_references.py`, `check_readme_counts.py`, `check_host_terms.py` | exit `0` (main session) |
| `agents.md` size | `wc -c agents.md` | `19958` bytes, under the 20000 cap |
| `precision_audit` | SkillOpt | `precision_audit skipped: skillopt stack absent` |
| `federation_audit` | n/a | Does not apply in the nucleus |

## Findings

Severity follows `rules/qa_and_testing.md` section 4. A false statement with no reproduced failure scenario is capped at `S2` there ("Downgrade").

| ID | Severity | File:line | Proof | Disposition |
| :--- | :--- | :--- | :--- | :--- |
| A64-1 | S2 | `agents.md:121`, `agents.md:157`, `rules/project_topology.md:79` vs `rules/project_topology.md:44`, `agents/devops_agent.md:16` | The three lines state, with no host limit, that GitHub operations use the GitHub MCP route of `ADR-0038`. The other two state that the nucleus uses the broker's MCP tools and that the GitHub MCP is not registered in the nucleus. An agent that follows `RA-09` in the nucleus looks for a server that is not there | open, for the human |
| A64-2 | S2 | `agents/devops_agent.md:4` vs `:3`, `:16` | `tools: Read, Glob, Grep, Bash` lists no `mcp__` tool. The same profile says it runs GitHub operations through the host GitHub MCP route and the nucleus broker's MCP tools. A `tools:` allowlist limits the subagent to the listed tools, so the claimed operations have no tool. The harness effect was not reproduced in this audit | open, for the human |
| A64-3 | S2 | `rules/project_topology.md:56`, `:84` vs `claude/settings.hooks.json:125-130` | Line 56 states `sandbox.filesystem.denyWrite` = three entries; line 84 names the same three. The template holds four: `~/.config/agents-github` was added by `fc0acef3` | open, for the human |
| A64-4 | S2 | `rules/project_topology.md:85`, `:88` vs `claude/settings.hooks.json` `sandbox.filesystem.denyRead` | Line 85 says "the settings files change in later implementation units"; line 88 says `.env*` files outside the project root "are readable by Bash and by Read today". The template already denies `~/**/.env*` and the other paths listed. Residue of A1 of the 059 report | open, for the human |
| A64-5 | S2 | `rules/code_craft.md`, `rules/qa_and_testing.md:68,71,82`, `rules/project_topology.md:9,31,34,44,56,57`, `rules/LEGACY_RULE_CONCORDANCE.md:3`, `workflows/deployment_workflow.md:15`, `agents/devops_agent.md:16` | Of 41 backticked commit SHA citations in `agents.md`, `rules/`, `workflows/`, `agents/`, `commands/` and the precedents guide, 39 name no object in this checkout (`git merge-base --is-ancestor <sha> HEAD` exits `128`; `git cat-file -t 6667e44` fails; the repository is not shallow). Only `1f4e0ad9` and `eebda901` resolve. `rules/frontend_modular_standard.md:11` (`5b31a17`) does not resolve either. The cause was not established | open, for the human |
| A64-6 | S2 | `agents/topology_mapper.md:21`, `skills/sprint-architect/SKILL.md:34`, `config/invocation_exceptions.json:61` vs `agents.md §5 mandatory_topology` | The canonical sprint path changed from `[Stack]-[Layer]` to `[Layer]-[App]` since the base. These three still name a `[Stack]/[Layer]` hierarchy; `SKILL.md:34` puts `[Sprint_ID]` inside it (`RA-14` propagation) | open, for the human |
| A64-7 | S3 | `docs/plans/061_PHASE1_DEBATE.md:1` | Name breaks `RA-06` Option B (numeric prefix; `DEBATE` as type). Rename candidate | open, for the human |
| A64-8 | S3 | `docs/plans/061_PHASE1_DEBATE.md:3-9` | A versioned artifact written in Spanish. Line 3 says it is not the plan, so the Implementation Plan exception of `agents.md §1 user_chat` does not cover it | open, for the human |
| A64-9 | S3 | `scripts/docs_freshness_check.py:424-429` (`node_delta`), `:545-562` | The gate compares absolute counts of the last audited sprint with the current one. Sprint 060's snapshot shrank (`17320` to `13105` nodes), so growth after it offset the shrink. Sprints 060, 061, 062, 063 and 066 have no audit report in `docs/audits/` | open, for the human |

## Dispositions of the 059 findings

| 059 ID | Disposition today | Evidence |
| :--- | :--- | :--- |
| A1 (template contents stated falsely) | Corrected in `99ad61a5` (the "template today holds only" sentence is gone). Residue filed as A64-4 | `git log -S'template today holds only'` |
| A2 (measuring CLI version) | Corrected in `99ad61a5`: `rules/project_topology.md:30` names `2.1.311` and states that rows naming another version keep it | `git log -S'Measuring CLI'` |
| A3 (`mass-standardizer` description) | Corrected in `99ad61a5`: `agents.md` and `rules/skills_and_integrations.md §4` now say it creates the missing files | `git log -S'creates missing'` |
| A4 (`fix(` pattern, case-insensitivity unstated) | Still open (`S3`). `rules/code_craft.md:80` and `rules/qa_and_testing.md:68` quote the pattern without saying so. `R33-4` was not found in `docs/roadmaps/` or the 059 `PHASE_REGISTER.md` | `grep` |
| A5 (nine rename candidates R1-R9) | Corrected in `99ad61a5`: all nine renamed. A `grep` of the old names over `agents.md`, `rules/`, `workflows/`, `agents/`, `commands/`, `claude/`, `scripts/`, `hooks/`, `config/`, `skills/`, `tests/`, `Makefile` returns nothing | `git log --name-status -M` |
| A6 (Info: sprint without audit; 051 without snapshot) | Recorded, not correctable retroactively. The pattern recurred (A64-9) | `ls docs/audits` |

## Nomenclature

Scope: files under `docs/`, outside `docs/sprints/`, added since the base, plus the 059 candidates. Listing only.

| Group | Files | Verdict |
| :--- | :--- | :--- |
| Rename candidate | `docs/plans/061_PHASE1_DEBATE.md` (proposal: `HARNESS_PHASE1_DEBATE_RECORD.md`; the human picks the module name) | A64-7 |
| 059 candidates | R1-R9 | Renamed; none open |
| Conform | `docs/architecture/GITHUB_ACCESS_BLUEPRINT.md`, `GITHUB_BROKER_BLUEPRINT.md`, `RELEASE_BLUEPRINT.md`; `docs/guides/GITHUB_ACCESS_GUIDE.md`, `GITHUB_BROKER_SETUP_GUIDE.md`; `docs/audits/HARNESS_PORTABILITY_AUDIT.md`, `THIRD_PARTY_PROVENANCE_REGISTER.md` | `[MODULE]_[TYPE].md` |
| Exempt | `docs/audits/*_REPORT-060.md` (numbered reports), `docs/decisions/ADR-0025` to `ADR-0042`, `docs/hotfixes/H-009` to `H-011` (`RA-03`) | Conventions of the 059 report |

## Rule cross-reference (`rule_introspection`)

| Subject | Result |
| :--- | :--- |
| GitHub route: `agents.md`, `rules/project_topology.md`, `agents/devops_agent.md`, deployment workflow | A64-1, A64-2 |
| Sandbox template vs `rules/project_topology.md` | A64-3, A64-4 |
| Commit citations in the ruleset | A64-5 |
| Sprint path naming | A64-6 |
| Skill ladder: `rules/skills_and_integrations.md §1`, pipeline Phase 4.2, `agents/skill_architect.md`, `scripts/check_forge_ladder.py` docstring | No contradiction found |
| Graph route: `rules/graphify.md`, `rules/token_economy.md §1`, `commands/graphify.md`, agent profiles | No contradiction found. `skills/graphify/SKILL.md` is third-party and is overridden by `commands/graphify.md` |
| `R-5` command: `rules/qa_and_testing.md` vs `config/blast_radius.json` | Match |
| Pins: `rules/code_craft.md` (`ruff 0.16.3`, `tree-sitter 0.25.2`) and `rules/graphify.md` (`graphifyy 0.9.121`) vs requirement files | Match |

## Not measured

| Limit | Effect |
| :--- | :--- |
| Changed files were read as diffs against the base; long table cells of `close`, `pipeline`, `start` and `deployment` workflows were read cut at 600-700 characters in at least one view | A contradiction past the cut can be missed |
| Changed `docs/guides/`, ADRs, templates and blueprints | Not cross-referenced; only their names were judged |
| No test, gate script (`graph_battery.py` included), workflow step or subagent dispatch was run | A64-2 rests on the `tools:` line; no behavior claim is verified by execution |
| Sandbox, broker, GitHub and harness claims | Not re-measured; no network |
| Trigger figures and the sweep commands marked "main session" | Quoted, not re-run |
| Coverage | The subjects above only; no claim over every rule pair (`agents.md §1 fail_closed_claims`) |

## Certification

No finding is `S0` or `S1`, so by the severity scale none blocks merge or deploy. The `S2` findings are, per that scale, fixed in the sprint when in scope, or take a `KI` entry naming a destination, or a discard with a reason (human decision). This audit edits nothing else.
This report is the artifact `workflows/audit_workflow.md` Phase 3 `report` requires; `session_state.py mark-audited` is run by the main session.
