# Capability Evaluation Report: Agent Profiles and Skills (Sprint 060, unit O-09)
**Audit ID**: #A060-O09
**Auditor**: implementer_agent (evidence only; the `forge`/`reuse`/`none` decisions are written by O-13 and O-14)
**Date**: 2026-12-05
**Repository state**: branch `ai-sprint/060`, HEAD `0be1a27` (`git log -1 --format=%H` prints `0be1a27eee2cde6506d715019559a392fa944841`)

---

## Executive Summary

Evaluation of the 14 profiles in `agents/` and the 34 skills in `skills/` under D17 (`docs/sprints/060-core-pipeline/IMPLEMENTATION_PLAN.md` line 73): a candidate is forged only if its A/B measures >= 30 % fewer `fresh` tokens (`input + output + cache_creation`, `rules/token_economy.md` line 46) on the candidate's units. This report records evidence only. It states each measured result against the threshold and writes no decision.

| Metric | Result |
| :--- | :--- |
| Profiles with 0 invocations in transcripts and 0 assignment rows | 2 of 14: `git_sync_agent`, `topology_mapper` |
| Skills with 0 assignment rows in `agent_assignment.md`/`skill_assignment.md` files | 24 of 34 (list in section 2) |
| Skills with any transcript count | 0 of 34 (`skill_invocations` holds 3 slash-command names, none a `skills/` directory) |
| Candidates evaluated | 2 agent candidates plus 5 other agent rows, 8 skill candidates (C1..C8) |
| Arm A (units run without the candidate) measured | A-10, N-04, H-01 (per-subagent `fresh` tokens); partial for C1 (M-20, M-21 only) |
| Arm B (units run with the candidate) measured | 0 of 10 candidates: no candidate was built, so no arm B exists |
| Result against the 30 % threshold | Not evaluable for any candidate (arm B absent); the figure arm B must not exceed is given per candidate |

---

## 1. Method and attribution

`scripts/session_cost.py` measures one transcript (`<session-uid>.jsonl`), not one unit. The per-unit attribution used here:

| Rule | Detail |
| :--- | :--- |
| Unit identity | Each subagent writes `<session>/subagents/agent-<id>.jsonl` plus `agent-<id>.meta.json`; the meta `description` names the unit (`grep -r -o -E '"description":"[^"]*(A-10\|N-04\|H-01)[^"]*"' '--include=*.meta.json' <project transcript directory>`). |
| Unit cost | `session_cost.measure(<subagent .jsonl>)` totals (same function `session_cost.py --session` calls), `fresh` = `input_tokens + output_tokens + cache_creation_input_tokens`. `cache_read_input_tokens` is excluded (`rules/token_economy.md` line 46). |
| What a subagent figure leaves out | Probes run by the main session or by a human, and the main session's orchestration. A subagent figure is therefore a lower bound for the unit's cost, stated per unit below. |
| Session figure | `session_cost.py --session <UID> --json` totals of the main transcript. It includes every unit that session ran, so it is an upper bound for any single unit in it and is not used as the arm A figure. |
| Model | All measured transcripts report `claude-opus-5-5` in `by_model`; no model weighting is applied. |
| Session UIDs | A-10 session `a790ae0b-62db-43bf-ac24-94cfdd1f91af`, N-04 session `033ed232-ddec-4fe6-a13c-1565b3cb1ea1` (recorded in `TRANSCRIPT_READ_MEASUREMENT.md` line 18), H-01 session `6128fe4f-9c81-4a94-95e9-4c1d9bdc58d7`. A-10 and H-01 UIDs were found by the unit id in the subagent `description`; `SPRINT_LOG.md` records the UID of neither. |

### 1.1 Arm A: measured `fresh` tokens

| Unit | Transcript measured | input | output | cache_creation | `fresh` | cache_read (not in `fresh`) |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: |
| A-10 | subagent `ab9d4d98e27986e82`, "A-10 broker measurement report" | 18 | 8000 | 38372 | 46390 | 252447 |
| N-04 | subagent `aa89aeed3828e1050`, "N-04 transcript read measurement" | 8 | 4260 | 27020 | 31288 | 70335 |
| N-04 | subagent `a30de4985f4dac773`, "N-04 report: add probe 4c" | 8 | 3125 | 22061 | 25194 | 76474 |
| N-04 (sum of the two subagents) | | 16 | 7385 | 49081 | 56482 | 146809 |
| H-01 | subagent `a22adf86e3dc541bd`, "H-01 sandboxed half" | 36 | 17083 | 66087 | 83206 | 855649 |
| A-10, N-04, H-01 (sum of the four subagent rows above) | | 60 | 32468 | 153540 | 186078 | |

Session totals (upper bounds, not arm A):

| Session | Unit(s) of interest | input | output | cache_creation | `fresh` |
| :--- | :--- | ---: | ---: | ---: | ---: |
| `033ed232-ddec-4fe6-a13c-1565b3cb1ea1` | N-04 | 60 | 12744 | 80729 | 93533 |
| `a790ae0b-62db-43bf-ac24-94cfdd1f91af` | A-10 report subagent; the same session also ran Q-16, Q-17, Q-18 (subagent descriptions) | 1300 | 376688 | 1622612 | 2000600 |
| `6128fe4f-9c81-4a94-95e9-4c1d9bdc58d7` | H-01 sandboxed half; the same session also ran A-11 (subagent description) | 228 | 61881 | 211939 | 274048 |

Attribution limits, stated plainly:

| Unit | Limit |
| :--- | :--- |
| A-10 | The subagent covers only the report-writing step. The live probes M1-M4 ran in main sessions before (`SPRINT_LOG.md` lines 49-51 and 158 name sessions 104, 105 and 106); their cost is in those main transcripts together with other work and is not separable. Arm A for A-10 is 46390 as a lower bound. |
| N-04 | Both N-04 subagents are measured (their descriptions: "N-04 transcript read measurement", "N-04 report: add probe 4c"). Whether any probe ran in the main session instead is not shown by the transcripts read. Main-session orchestration is in the 93533 session figure and is not separable. Arm A is 56482 as a lower bound. |
| H-01 | The subagent is the sandboxed half only; the unsandboxed half ran in a separate human-run session (`SPRINT_LOG.md` line 158: "H-01 completed in an unsandboxed session (`d65865c`, KI-060-09)"). Arm A is 83206 as a lower bound for the sandboxed half; the unsandboxed half is not measurable by this method. |
| M-07..M-11 | No subagent `description` names M-07..M-11 (command: the `M-0[7-9]\|M-1[01]` grep in Reproduce, item 14, matched M-20 and M-21 only). Per-unit attribution for the five C1 consumer units is not possible. |

---

## 2. Usage

Source: `python3 scripts/capability_usage.py --json` (exit 0, `transcript_files` 732, `malformed_lines` 0) and the plain form (exit 0). "Invocations" counts subagent invocations in transcripts; "Assignment rows" counts rows of the sprints' `agent_assignment.md` / `skill_assignment.md` files. `files_without_rows` lists 8 `agent_assignment.md` and 32 `skill_assignment.md` files with no parseable rows (sprints 021-025, 045-047 for agents; 021-048, 050, 053, 055, 056 for skills; the full list is in the JSON), so assignment counts are a floor for those sprints.

### 2.1 Profiles (14 in `agents/`)

| Profile | Invocations (transcripts) | Assignment rows |
| :--- | ---: | ---: |
| `agent_orchestrator` | 34 | 24 |
| `devops_agent` | 21 | 25 |
| `doc_orchestrator` | 172 | 320 |
| `git_sync_agent` | 0 | 0 |
| `governance_learner` | 2 | 14 |
| `implementer_agent` | 163 | 494 |
| `orchestrator` | 33 | 54 |
| `principal_agent` | 1 | 5 |
| `qa_agent` | 36 | 2 |
| `rule_validator` | 118 | 79 |
| `skill_architect` | 58 | 63 |
| `tester_agent` | 11 | 2 |
| `token_economy_agent` | 3 | 4 |
| `topology_mapper` | 0 | 0 |

Subject names in the transcripts that are not files in `agents/`: `claude_code_guide` 1, `general_purpose` 2 (built-in subagent types). `ls agents` lists exactly the 14 files above.

### 2.2 Skills (34 in `skills/`)

`skill_invocations` in transcripts holds `agents:audit` 1, `agents:close` 9, `agents:reconcile` 4. None of the three equals a `skills/` directory name, so the transcript count is 0 for all 34 skills (`unused_in_transcripts.skills` lists all 34). The usage column is therefore the assignment-row count.

| Skill | Assignment rows | | Skill | Assignment rows |
| :--- | ---: | :--- | :--- | ---: |
| `accessibility` | 0 | | `readme-standardizer` | 2 |
| `autoskills-3rd` | 0 | | `seo` | 0 |
| `compliance-checker` | 27 | | `skill-creator` | 0 |
| `contract-writer` | 0 | | `skillopt` | 0 |
| `django-expert-3rd` | 0 | | `skills-samples-3rd` | 0 |
| `django-patterns-3rd` | 0 | | `slash-commander` | 0 |
| `django-security-3rd` | 0 | | `sprint-architect` | 0 |
| `django-tdd-3rd` | 0 | | `tailwind-css-patterns` | 0 |
| `django-verification-3rd` | 0 | | `token-saver-auditor` | 5 |
| `env-shielding-auditor` | 36 | | `topology-monitor` | 2 |
| `frontend-design` | 0 | | `topology-scaffolder` | 0 |
| `graphify` | 10 | | `typescript-advanced-types` | 0 |
| `js-standardizer` | 0 | | `vercel-composition-patterns` | 0 |
| `mass-standardizer` | 2 | | `vercel-react-best-practices` | 0 |
| `mcp-registry` | 1 | | `vite` | 0 |
| `nodejs-backend-patterns` | 0 | | `nodejs-best-practices` | 0 |
| `omni-context-minimizer` | 49 | | `python-quality-auditor` | 73 |

Headline: 10 skills have assignment rows (sum 207), 24 have none (`unused_in_assignments.skills`): `accessibility`, `autoskills-3rd`, `contract-writer`, the five `django-*-3rd`, `frontend-design`, `js-standardizer`, `nodejs-backend-patterns`, `nodejs-best-practices`, `seo`, `skill-creator`, `skillopt`, `skills-samples-3rd`, `slash-commander`, `sprint-architect`, `tailwind-css-patterns`, `topology-scaffolder`, `typescript-advanced-types`, `vercel-composition-patterns`, `vercel-react-best-practices`, `vite`.

---

## 3. Overlaps and gaps

### 3.1 Overlaps (two profiles or skills over one subject)

| Overlap | Evidence command | Observed |
| :--- | :--- | :--- |
| Commit and Conventional-Commits enforcement: `git_sync_agent` and `devops_agent` | `grep -m1 -H -E '^description:' agents/git_sync_agent.md agents/devops_agent.md` | `git_sync_agent` description: "enforce Conventional Commits with Sprint ID suffixes", "remote drift"; `devops_agent` description: "atomic git commit/push routine at sprint close". `git_sync_agent`: 0 invocations, 0 rows; `devops_agent`: 21 and 25. |
| Topology: `topology_mapper` and `doc_orchestrator`, with skills `topology-scaffolder` and `topology-monitor` | `grep -m1 -H -E '^description:' agents/topology_mapper.md skills/topology-scaffolder/SKILL.md skills/topology-monitor/SKILL.md` | `topology_mapper` (0, 0) scaffolds `[Stack]/[Layer]/` directories; `topology-scaffolder` (0 rows) states it is "the only skill authorized to physically write project topology, on behalf of the Topology Mapper agent"; `topology-monitor` (2 rows) monitors pipeline health. Two zero-use artifacts describe one pair. |
| Skill creation: `skill-creator`, `mass-standardizer`, `autoskills-3rd` and profile `skill_architect` | `grep -m1 -H -E '^description:' skills/skill-creator/SKILL.md skills/mass-standardizer/SKILL.md skills/autoskills-3rd/SKILL.md` | `skill-creator` "create new skills"; `mass-standardizer` "injects the missing artifacts from templates"; `autoskills-3rd` "scans ... before a new skill is forged"; `skill_architect` (58 invocations, 63 rows) is the profile that forges. Rows: `skill-creator` 0, `autoskills-3rd` 0, `mass-standardizer` 2. |
| Plan drafting: skill `sprint-architect` and profiles `principal_agent`, `orchestrator` | `grep -m1 -H -E '^description:' skills/sprint-architect/SKILL.md` | `sprint-architect` "drafts the Implementation Plan"; `agents.md` section 6 gives that role to `principal_agent` (5 rows) and the roadmap to `orchestrator` (54 rows). `sprint-architect`: 0 rows. |
| Cost classification: skill `token-saver-auditor` and profile `token_economy_agent` | `grep -m1 -H -E '^description:' agents/token_economy_agent.md` | `token_economy_agent` description: "Extends and maintains `token-saver-auditor`'s Filter 5". Documented ownership pair (5 rows and 4 rows); recorded, not a duplication. |

### 3.2 Gaps (subject classes with no profile or skill that covers them)

| Gap | Evidence command | Count |
| :--- | :--- | ---: |
| Sandbox or boundary measurement: no `SKILL.md` mentions the sandbox | `grep -rli sandbox skills --include=SKILL.md` | 0 files |
| Structural graph query (symbol or file to callers, callees, dependents): `skills/graphify/SKILL.md` names no `graph_query` | `grep -c 'graph_query' skills/graphify/SKILL.md` | 0 |
| `rules/graphify.md` cited by a skill | `grep -rlE 'rules/graphify' skills agents` | 0 skills; 4 profiles (`doc_orchestrator`, `principal_agent`, `rule_validator`, `qa_agent`) |
| `rules/project_topology.md` cited by a skill | `grep -rlE 'project_topology' skills --include=SKILL.md` | 0 skills |
| `rules/project_topology.md` cited by a profile | `grep -rlE 'rules/project_topology' agents` | 1 profile: `devops_agent` (no `Write`/`Edit`); `implementer_agent`: 0 (`grep -cE 'project_topology' agents/implementer_agent.md`) |
| `rules/qa_and_testing.md` cited by `implementer_agent` (closed by M-10) | `grep -ohE 'rules/[a-z_]+\.md' agents/implementer_agent.md` | `code_craft.md` x2, `qa_and_testing.md` x1 |
| `rules/documentation_standard.md` cited by `doc_orchestrator` (closed by M-11) | `grep -c 'rules/documentation_standard' agents/doc_orchestrator.md` | 1 |

### 3.3 Zero-use artifacts

| Class | Count | Names | Command |
| :--- | ---: | :--- | :--- |
| Profiles unused in transcripts and assignments | 2 | `git_sync_agent`, `topology_mapper` | `python3 scripts/capability_usage.py` (`unused_in_transcripts.agents`, `unused_in_assignments.agents`) |
| Skills unused in assignments | 24 | section 2.2 | same, `unused_in_assignments.skills` |

---

## 4. Candidate evidence

Plan file `P` = `docs/sprints/060-core-pipeline/IMPLEMENTATION_PLAN.md`; the plan has 214 Work rows (`grep -cE '^\| [A-Z]-[0-9]{2} \|' P` prints 214). Criterion (a): same operation on the same subject class in >= 3 plan units or >= 2 of the 5 previous sprints. Criterion (b): the unit's subject is governed by a `rules/` file the assigned profile or skill does not cite. Counts below are mine, from the commands shown; where a figure differs from the one recorded in `agent_assignment.md` or `skill_assignment.md`, the difference is shown, not reconciled (O-13 and O-14 own the reconciliation).

Threshold column: arm B `fresh` tokens must be <= 70 % of arm A (>= 30 % fewer) on the candidate's units.

### 4.1 Agent candidates

#### Sandbox/security measurement agent

| Item | Value |
| :--- | :--- |
| Units (assignment table) | A-10, A-15, H-01, N-04, T-01, Q-23 |
| (a) plan rows with a `MEASUREMENT`/`REMEASUREMENT` file | `grep -cE '^\| [A-Z]-[0-9]{2} \| \`[^\`]*(MEASUREMENT\|REMEASUREMENT)\.md\`' P` = 8: A-10, A-15, D-15, N-04, Q-23, Q-17, H-01, T-01 (assignment table recorded 7 and excluded Q-17; D-15 is a history-rewrite measurement, new since that table) |
| (a) prior sprints, lines matching `MEASUREMENT` in `agent_assignment.md` | 055=4, 056=0, 057=2, 058=1, 059=29 (`grep -c -E 'MEASUREMENT' docs/sprints/05[5-9]-core-pipeline/agent_assignment.md`, one file per argument): 4 of 5 sprints with >= 1 |
| (b) governing rule not cited by the assignee | `grep -cE 'project_topology' agents/implementer_agent.md` = 0; `grep -rlE 'rules/project_topology' agents` = `agents/devops_agent.md` only |
| Arm A measured | A-10 46390 (lower bound, report step only); N-04 56482 (lower bound); H-01 83206 (lower bound, sandboxed half). Sum 186078 over the three executed units. A-15 runs at deployment and is out (RV-25); T-01 and Q-23 have no subagent description naming them, so not attributed here |
| Arm B | Not measurable: no measurement agent exists, and A-10, N-04 and H-01 are executed and sealed. Criterion that would measure it: run a later unit of the same class (a probe unit writing a `*_MEASUREMENT.md`) once under the candidate and once under `implementer_agent`; read both subagent transcripts with `python3 -c "import sys;sys.path.insert(0,'scripts');import session_cost as s;print(s.measure(<path>)['totals'])"`; compute `fresh = input_tokens + output_tokens + cache_creation_input_tokens`. A-15 (deployment) is the first remaining unit of the class and is excluded from 060 evidence by RV-25 |
| Threshold | Arm B must be <= 130254 `fresh` on units equal in scope to the three arm A units (0.70 x 186078 = 130254.6), or <= 0.70 x the arm A figure of each unit pair measured |
| Measured result against the threshold | Not evaluable (arm B absent) |

Decision: written by O-13.

#### `claude/settings.hooks.json` sandbox-config editor

| Item | Value |
| :--- | :--- |
| Units (assignment table) | A-05, N-02, Q-21, Q-25, O-11, L-04, L-10 |
| (a) plan rows whose File is the settings file | `grep -cE '^\| [A-Z]-[0-9]{2} \| \`claude/settings.hooks.json\`' P` = 7 |
| (a) plan rows that name the file anywhere in the row | `grep -cE '^\| [A-Z]-[0-9]{2} \|.*settings.hooks.json' P` = 12 (the `skill_assignment.md` C6 row recorded 11) |
| (a) prior sprints, lines naming the file in `agent_assignment.md` | 055=4, 056=2, 057=2, 058=1, 059=5 (`grep -c -F 'settings.hooks.json' docs/sprints/05[5-9]-core-pipeline/agent_assignment.md`): 5 of 5 sprints |
| (b) | Same governing rule as above: `implementer_agent` cites no `project_topology` (count 0) |
| Arm A measured | L-04 and O-11 ran as subagents "L-04 add api.osv.dev egress" and "O-11 add skills.sh egress" in session `00cc8892-3cc0-4424-a238-4190b5100f73` (`grep -r -o -E '"description":"[^"]*"' '--include=*.meta.json' <that session>`); their `fresh` tokens were NOT run through `measure()` for this report. A-05, N-02, Q-21, Q-25, L-10: no subagent description names them. Arm A: not measured |
| Arm B | Not measurable: no editor profile exists. Criterion that would measure it: the next unit that edits `claude/settings.hooks.json` (Sprint 061 or later) run once under the candidate and once under `implementer_agent`, both read with `session_cost.measure` as above; threshold `fresh(candidate) <= 0.70 x fresh(implementer_agent)` |
| Measured result against the threshold | Not evaluable (arm A partial, arm B absent) |

Decision: written by O-13 (reconciled with C6 by O-14, RV-39).

#### Other agent candidates (criterion counts re-measured; no A/B recorded)

| Candidate | (a) command, count now | Count in `agent_assignment.md` | (b) |
| :--- | :--- | :--- | :--- |
| ADR author | `grep -cE '^\| [A-Z]-[0-9]{2} \|.*docs/decisions/ADR' P` = 13 | 11 | none recorded |
| Documentation author | not a row count; `grep -c -E 'rules/\|documentation_standard' agents/doc_orchestrator.md` = 1 | `rules/documentation_standard.md` citation | `grep -c 'rules/documentation_standard' agents/doc_orchestrator.md` = 1 |
| Agent-profile text editor | `grep -cE '^\| [A-Z]-[0-9]{2} \| \`agents/' P` = 28 | 14 | none recorded |
| Workflow-text editor | `grep -cE '^\| [A-Z]-[0-9]{2} \| \`workflows/' P` = 20 | 11 | none recorded |
| Test-bearing script author | `grep -cE '^\| [A-Z]-[0-9]{2} \|.*test \`tests/' P` = 33 | 28 | `rules/qa_and_testing.md` cited by `implementer_agent`: 1 (was 0 before M-10) |

Arm A, arm B: not measured for these five (no candidate profile was proposed to be built; the assignment file records each as `reuse`). Decision: written by O-13.

### 4.2 Skill candidates

All eight rows below end with the line "Decision: written by O-14". Arm B does not exist for any of them (no skill was built; `ls skills` lists 34 directories, none new). For C2 the units are the same as the measurement agent candidate, so the arm A figures are those of section 1.1.

| Candidate | Units (skill_assignment table) | (a) command and count now | (b) command and count now | Arm A measured | Arm B |
| :--- | :--- | :--- | :--- | :--- | :--- |
| C1 structural graph query | M-03, M-04 (build); M-07..M-11 (consume); M-20, M-21 | `grep -cE '^\| [A-Z]-[0-9]{2} \|.*(graph_query\|graph_mcp\|dependents\|callers\|impact)' P` = 17 (recorded 17) | `grep -c 'graph_query' skills/graphify/SKILL.md` = 0; `grep -rlE 'rules/graphify' skills agents` prints 4 agent profiles and 0 skills | M-07..M-11: not attributable (no subagent description names them). Neighbours measured: M-20 30571 (input 14, output 4229, cache_creation 26328), M-21 32907 (input 10, output 3613, cache_creation 29284); sum 63478; these two units grant `Bash` to profiles and do not consume the query | Not measurable. Criterion: a later unit that needs callers/callees/dependents of a symbol, run once with the candidate and once with `python3 scripts/graph_query.py` called directly, both transcripts read with `session_cost.measure`; threshold `fresh(with skill) <= 0.70 x fresh(without)`. The existing A/B unit (`GRAPH_AB_MEASUREMENT.md`, former M-16) is in Sprint 061 (D14 row, KI-060-30) |
| C2 sandbox boundary measurement | A-10, A-15, H-01, N-04, T-01, Q-23 | `grep -cE '^\| [A-Z]-[0-9]{2} \|.*MEASUREMENT' P` = 12 (recorded 9); `ls docs/sprints/05[5-9]-core-pipeline` filtered with `grep -c SANDBOX` = 4 | `grep -rli sandbox skills --include=SKILL.md` prints no file (0); `grep -rlE 'project_topology' skills --include=SKILL.md` prints no file (0) | A-10 46390, N-04 56482, H-01 83206 (lower bounds, section 1.1); sum 186078 | Not measurable. Criterion: same as the measurement agent candidate; arm B <= 130254 over units equal in scope |
| C3 rename plus old-path grep sweep | I-01..I-09 | `grep -cE '^\| [A-Z]-[0-9]{2} \|.*git mv' P` = 9 (recorded 9) | `grep -ciE 'rename\|git mv' skills/manifest_skills.json` = 0 | Not measured: no subagent description names I-01..I-09 | Not measurable: no skill; I-01..I-09 are executed. Criterion: a future rename batch run with and without the skill, `fresh` compared at 0.70 |
| C4 OSV advisory check of pins | L-01, W-01, Y-01, L-04, L-05, W-03 | `grep -ciE '^\| [A-Z]-[0-9]{2} \|.*(osv\|advisor)' P` = 11 (recorded 9) | `grep -rliE 'osv\|advisor' skills --include=SKILL.md` prints no file (0) | Not measured | Not measurable: no skill. Criterion: next advisory-check unit, with and without, 0.70 |
| C5 stdlib script plus paired test | 43 units listed in `skill_assignment.md` | `grep -E '^\| [A-Z]-[0-9]{2} \|' P \| grep -E '\| \`(scripts\|hooks)/[a-z_]+\.py\`' \| grep -cvE '\| (close\|delete) '` = 43 (recorded 43) | `rules/code_craft.md` covered by `python-quality-auditor` (73 rows) | Not measured per unit; M-03/M-04 subagent transcripts exist (session `00cc8892-3cc0-4424-a238-4190b5100f73`) but were not run through `measure()` | Not measurable: no skill. Criterion: next script-plus-test unit, with and without, 0.70 |
| C6 sandbox settings edit | A-05, N-02, Q-21, Q-25, O-11, L-04, L-10 | `grep -cE '^\| [A-Z]-[0-9]{2} \|.*settings.hooks.json' P` = 12 (recorded 11); File-column match 7 | `grep -rlE 'project_topology' skills --include=SKILL.md` prints no file (0), `grep -c 'project_topology' skills/env-shielding-auditor/SKILL.md` = 0 | Not measured | Not measurable: same criterion as the settings-editor agent candidate |
| C7 normative prose edit | 62 rows listed | `grep -cE '^\| [A-Z]-[0-9]{2} \| \`(agents\|workflows\|rules)/' P` = 62 (recorded 62) | `rules/documentation_standard.md`: cited by `doc_orchestrator` (count 1) | Not measured | Not measurable: no skill. Criterion: next normative prose unit, with and without, 0.70 |
| C8 ADR and document authoring from a template | A-01, A-02, N-01, Q-24, O-01, L-05, L-07, T-02 | `grep -cE '^\| [A-Z]-[0-9]{2} \|.*docs/decisions/ADR' P` = 13 (recorded 10) | `grep -c 'rules/documentation_standard' agents/doc_orchestrator.md` = 1 | Not measured | Not measurable: no skill. Criterion: next ADR unit, with and without, 0.70 |

Threshold figures for the arm A values that were measured:

| Candidate | Arm A `fresh` | Arm B must be <= (0.70 x arm A) |
| :--- | ---: | ---: |
| C2, A-10 | 46390 | 32473 |
| C2, N-04 | 56482 | 39537 |
| C2, H-01 | 83206 | 58244 |
| C2, three units | 186078 | 130254 |
| C1 neighbours M-20 + M-21 (not the consumer units) | 63478 | 44434 |

Arithmetic check: `python3 -c "print(46390*0.7, 56482*0.7, 83206*0.7, 186078*0.7, 63478*0.7)"` prints `32472.999999999996 39537.399999999994 58244.2 130254.59999999999 44434.6`; the table rounds the first to 32473 and truncates the others to integers.

Result for C1..C8 against the 30 % threshold: not evaluable, because arm B does not exist. This report does not state `forge`, `reuse` or `none`.

Decision: written by O-14.

---

## 5. Findings

| Found | Evidence | Rule |
| :--- | :--- | :--- |
| Skill usage has no transcript signal | `skill_invocations` holds only three `agents:*` slash commands; every skill count comes from assignment rows | `agents.md` section 1 `fail_closed_claims` (a transcript-usage claim for skills is not supported) |
| `skill_assignment.md` states that `rules/graphify.md` is covered by `graphify`; the skill cites it 0 times | `grep -rlE 'rules/graphify' skills agents` prints 4 profiles, 0 skills | D17 criterion (b); input to O-14 |
| No arm B can exist in Sprint 060 for any candidate | no new directory in `skills/`, no new file in `agents/` | D17 |
| Subagent figures are lower bounds for A-10 and H-01 | section 1.1 limits | `agents.md` section 1 `fail_closed_claims` |
| 2 profiles and 24 skills have 0 use | section 3.3 | D17 |

## 6. Three-File Skill Standard verification

Not applicable: no skill was created or edited. `ls skills` lists the same 34 directories as at the start of the unit.

---

## 7. Reproduce

Run from the repository root. Items 1-2 print the usage tables, items 3-9 the candidate counts, items 10-15 the arm A measurement. A command that prints no output prints 0 matches (the harness showed no exit code for zero-match `grep -c` and `grep -rl` commands).

| # | Command | Result |
| ---: | :--- | :--- |
| 1 | `python3 scripts/capability_usage.py --json` | exit 0 |
| 2 | `python3 scripts/capability_usage.py` | exit 0 |
| 3 | `grep -cE '^\| [A-Z]-[0-9]{2} \|' docs/sprints/060-core-pipeline/IMPLEMENTATION_PLAN.md` | 214 |
| 4 | `grep -cE '^\| [A-Z]-[0-9]{2} \| \`[^\`]*(MEASUREMENT\|REMEASUREMENT)\.md\`' docs/sprints/060-core-pipeline/IMPLEMENTATION_PLAN.md` and the same with `-oE` | 8 |
| 5 | `grep -cE '^\| [A-Z]-[0-9]{2} \| \`claude/settings.hooks.json\`' docs/sprints/060-core-pipeline/IMPLEMENTATION_PLAN.md` | 7 |
| 6 | the plan-row counts of section 4 (`MEASUREMENT` 12, `git mv` 9, `osv\|advisor` 11, `settings.hooks.json` 12, `docs/decisions/ADR` 13, `(agents\|workflows\|rules)/` 62, `agents/` 28, `workflows/` 20, `test \`tests/` 33, graph pattern 17, scripts pattern 43) | as listed |
| 7 | `grep -c -E 'MEASUREMENT' docs/sprints/05[5-9]-core-pipeline/agent_assignment.md` (five file arguments) and the same with `-F 'settings.hooks.json'` | 4/0/2/1/29 and 4/2/2/1/5 |
| 8 | `grep -rli sandbox skills --include=SKILL.md`; `grep -rliE 'osv\|advisor' skills --include=SKILL.md`; `grep -rlE 'project_topology' skills --include=SKILL.md`; `grep -ciE 'rename\|git mv' skills/manifest_skills.json` | 0 each |
| 9 | `grep -rlE 'rules/graphify' skills agents`; `grep -rlE 'rules/project_topology' agents`; `grep -ohE 'rules/[a-z_]+\.md' agents/implementer_agent.md`; `grep -c 'graph_query' skills/graphify/SKILL.md`; `grep -c 'project_topology' skills/env-shielding-auditor/SKILL.md`; `grep -c 'rules/documentation_standard' agents/doc_orchestrator.md` | as stated in sections 3.2 and 4 |
| 10 | `python3 scripts/session_cost.py --session 033ed232-ddec-4fe6-a13c-1565b3cb1ea1 --json` | exit 0, `measurable` true |
| 11 | `python3 scripts/session_cost.py --session a790ae0b-62db-43bf-ac24-94cfdd1f91af --json` | exit 0, `measurable` true |
| 12 | `python3 scripts/session_cost.py --session 6128fe4f-9c81-4a94-95e9-4c1d9bdc58d7 --json` | exit 0, `measurable` true |
| 13 | `python3 -c "import sys,json;sys.path.insert(0,'scripts');import session_cost as s;from pathlib import Path;b=Path('<project transcript directory>');print(json.dumps(s.measure(b/'<session>/subagents/agent-<id>.jsonl')['totals']))"` for `a790ae0b-.../agent-ab9d4d98e27986e82`, `033ed232-.../agent-aa89aeed3828e1050`, `033ed232-.../agent-a30de4985f4dac773`, `6128fe4f-.../agent-a22adf86e3dc541bd`, `ea0f7781-db67-4755-bf99-99925541e04b/.../agent-af1cb32ce0d3cf910` (M-20), `.../agent-a70e73bca5c9b57e1` (M-21) | exit 0 each; totals in section 1.1 |
| 14 | `grep -r -o -E '"agentType":"[^"]*","isBuiltIn":false,"description":"[^"]*(A-10\|N-04\|H-01)[^"]*"' '--include=*.meta.json' <project transcript directory>`, and the same with `(M-0[7-9]\|M-1[01]\|M-20\|M-21)` | A-10, H-01, N-04 matches; M-20 and M-21 only for the second |
| 15 | `grep -m1 -H -E '^tools:' agents/*.md` and `grep -m1 -H -E '^description:' <profile or skill files named in section 3.1>` | as quoted in section 3.1 |

Failed attempts, recorded for fail-closed completeness: three `grep -n -o -E '.{0,N}A-10.{0,N}'` calls on `SPRINT_LOG.md` exited 2 with `ugrep: error ... exceeds complexity limits` (regex class, no content read); `ls -1 <project directory> --sort=time --time=birth` exited 1 (flag unsupported by BSD `ls`); the `Grep` tool is unavailable in this session. No `.env*` file and no `~/.claude.json` content was read.

---

## Certification

Authored by `implementer_agent` for unit O-09 (evidence only). No gate verdict is emitted here (`RA-17`).
*Timestamp: 2026-12-05*
