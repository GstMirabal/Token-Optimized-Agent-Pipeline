# Skill Assignment — Sprint 061 (core-pipeline)

Source: `docs/sprints/061-core-pipeline/IMPLEMENTATION_PLAN.md`.
Phase 4.2 of `workflows/pipeline_workflow.md`. Drafted from this template.

Mode: **claude_code**, `delegation_mode: native`.

After writing this file, run:
`python3 scripts/check_forge_ladder.py --sprint-dir docs/sprints/061-core-pipeline`
(exit `2` rejects an empty forge destination or submodule contamination).

---

## 1. Priority ladder (record every rung)

`rules/skills_and_integrations.md §1`:

State the outcome of each rung. A ladder that terminates at an early rung says
so and leaves the rest as `not reached`.

| Rung | Source | Result | Evidence |
| :--- | :--- | :--- | :--- |
| P1 | `skills/manifest_skills.json` | hit for every unit | The manifest lists 34 skills (`python3 -c` load of `skills/manifest_skills.json`: a dict whose `skills` entries were enumerated). Existing tools cover the 30 units (section 2): `python-quality-auditor`, `omni-context-minimizer`, `env-shielding-auditor`, `graphify`. |
| P2 | `autoskills-3rd` | not reached | P1 resolved every unit and every Candidates row is `none`; `capability_usage.py` lists `autoskills-3rd` under `unused_in_assignments`. |
| P3 | `https://skills.sh/` queried with `curl` | unresolved, not queried | The single `curl` call (generic term, one HTTP request to `skills.sh`) was refused by the session's permission check before it ran, so there is no exit code and no HTTP code. This is `P3 unresolved`, not `absent`. It was not retried by another route. P3 is only required when a skill is built, and this sprint builds none. |
| P4 | Three-File Standard at Destination | not reached | Every Candidates row below is `none`; nothing was written under `skills/` or the host skills destination. |

---

## 2. Per-unit tool resolution

Tools are read from the existing `skills/` set (manifest P1). `omni-context-minimizer`
applies to a unit whose target exceeds 200 lines (`agents.md §2 token_saver`); line
counts were measured with `wc -l` over the targets that exist at the start of
Phase 4.2: `scripts/github_broker.py` 724, `scripts/check_dependency_advisories.py` 520,
`scripts/check_changelog_tags.py` 265, `scripts/check_role_artifact.py` 717,
`tests/test_branch_sovereignty.py` 221, `workflows/repository_hardening_workflow.md` 218,
`claude/settings.hooks.json` 208, `requirements-skillopt.txt` 1743,
`docs/roadmaps/core/pipeline/021-030-program-queue.md` 1888. Files not listed are at or
below 179 lines or do not exist yet.

| Unit | Skill / tool | Destination | P1–P4 trail |
| :--- | :--- | :--- | :--- |
| P-01 | none (JSON edit of 122 lines; `make verify` is the check) | N/A | P1 hit: no skill needed |
| P-02 | none (the human installs and runs the checksum comparison; the file records the outputs as prose) | N/A | P1 hit: no skill needed |
| G-01 | none (measurement record; the main session measures, the file is prose) | N/A | P1 hit: no skill needed |
| G-02 | none (blueprint from `docs/standards/templates/BLUEPRINT_TEMPLATE.md`) | N/A | P1 hit: no skill needed |
| G-03 | `env-shielding-auditor` (config carries a checksum and an install directory, no secret) | N/A | P1 hit |
| G-04 | `python-quality-auditor`, `env-shielding-auditor` (installer handles a downloaded binary and, in mode `app`, the App client secret read from the environment or `getpass` and passed to `claude mcp add -e`; re-plan 2026-12-17) | N/A | P1 hit |
| G-05 | `omni-context-minimizer` (208 lines), `env-shielding-auditor` | N/A | P1 hit |
| G-06 | `python-quality-auditor` | N/A | P1 hit |
| G-07 | `omni-context-minimizer` (218 lines) | N/A | P1 hit |
| G-08 | none (ADR from `docs/standards/templates/`) | N/A | P1 hit: no skill needed |
| G-09 | none (179 lines; `wc -l agents.md` is the budget check named in the plan) | N/A | P1 hit: no skill needed |
| G-10 | none (134 lines) | N/A | P1 hit: no skill needed |
| G-11 | none (21 lines) | N/A | P1 hit: no skill needed |
| G-12 | none (37 lines) | N/A | P1 hit: no skill needed |
| G-13 | none (human guide; `rules/documentation_standard.md`) | N/A | P1 hit: no skill needed |
| G-14 | `omni-context-minimizer` (724 lines), `python-quality-auditor`; active, measurement M2 failed (G-01 `0e7842f`) | N/A | P1 hit |
| G-15 | none (122 lines; `rules/documentation_standard.md`) | N/A | P1 hit: no skill needed |
| G-16 | none (188 lines; `rules/documentation_standard.md`) | N/A | P1 hit: no skill needed |
| C-01 | none (generated lock file; `check_dependency_advisories.py --check` is the check; `omni-context-minimizer` is not used on a 1743-line hash list) | N/A | P1 hit: no skill needed |
| C-02 | none (JSON with an empty list) | N/A | P1 hit: no skill needed |
| C-03 | `omni-context-minimizer` (520 lines), `python-quality-auditor` | N/A | P1 hit |
| C-04 | none (53 lines) | N/A | P1 hit: no skill needed |
| R-01 | none (179 lines) | N/A | P1 hit: no skill needed |
| R-02 | `omni-context-minimizer` (265 lines), `python-quality-auditor` | N/A | P1 hit |
| R-03 | `omni-context-minimizer` (717 lines), `python-quality-auditor` | N/A | P1 hit |
| R-04 | `omni-context-minimizer` (221 lines) | N/A | P1 hit |
| R-05 | none (37 lines) | N/A | P1 hit: no skill needed |
| R-06 | none (44 lines) | N/A | P1 hit: no skill needed |
| R-07 | `omni-context-minimizer` (218 lines) | N/A | P1 hit |
| C-05 | `omni-context-minimizer` is not applicable to Markdown tables; partial reads with offset and limit (1888 lines) | N/A | P1 hit: no skill needed |

`Destination` for a forged skill: `host:.claude/skills/<name>/` (default),
`profile:<path>`, or `nucleus:PR`. Writing under `.agents/skills/` from a
host session is PROHIBITED (`strict_rule`). No unit has a forged skill, so every
destination is `N/A`.

---

## Candidates

Governing decision: `docs/decisions/ADR-0028-forge-trigger.md` (D17). One row per
candidate: an operation the plan units repeat, or a unit subject that no assigned
skill covers.

- Criterion (a): the same operation on the same class of subject appears in 3 or
  more plan units, or in 2 or more of the previous 5 sprints.
- Criterion (b): the unit's subject is governed by a `rules/` file that the
  assigned profile does not cite.
- Decision: `forge` or `none`. A decision with no skill that packages it is
  `none`, never `reuse` of the closest skill. `forge` requires an A/B that
  measures at least 30 % fewer `fresh` tokens over the candidate's units.

Measurement notes. `python3 scripts/capability_usage.py --sprints-dir docs/sprints` was
run with its default transcript source and again with `--transcripts-dir` set to the
nucleus project's Claude Code transcript directory; both runs printed identical
counts (676 transcript files, 0 malformed lines). The "2 of the previous 5 sprints"
half of criterion (a) was not measured: `capability_usage.py` reports
`files_without_rows` for 37 `skill_assignment.md` files, including those of sprints 056
and 055, so it holds no per-sprint skill-operation rows for the last five sprints.
No A/B of `fresh` tokens was run for any candidate, so no candidate can be `forge`.

| Candidate | Units | Criterion (a/b) | Evidence | Decision | Reason |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Python check-script and test author | G-04, G-06, G-14, C-03, R-02, R-03, R-04 | a | `grep -c "^| [PGCR]-[0-9]"` over the plan: 30 Work rows (G-15 by re-plan 4, G-16 by re-plan 5); `python3 scripts/capability_usage.py --sprints-dir docs/sprints`: `python-quality-auditor` 81 skill assignments, `implementer_agent` 146 invocations; 7 of the 30 units create or modify a `scripts/*.py` or `tests/` file | none | `python-quality-auditor` and `agents/implementer_agent.md` already cover this subject; no skill packages a distinct operation; no A/B of `fresh` tokens, so the 30 % threshold is not met |
| Workflow, rule and document editor | P-02, G-01, G-02, G-07, G-08, G-09, G-10, G-11, G-12, G-13, G-15, G-16, C-04, R-01, R-05, R-06, R-07 | a | `grep -c` of the plan Work rows: 17 units edit Markdown under `docs/`, `workflows/`, `rules/`, `agents/` or `agents.md`; `capability_usage.py`: `doc_orchestrator` 182 invocations, 365 assignments | none | `agents/doc_orchestrator.md` cites `rules/documentation_standard.md` (`grep -o "rules/[a-z_]*\.md"` over the profile); no skill packages the operation; no A/B measured |
| GitHub access installer and posture check | G-03, G-04, G-05, G-06, G-14 | b | `grep -c "rules/project_topology.md" agents/implementer_agent.md`: 0; the subject (GitHub access, `RA-09`, sandbox) is governed by `rules/project_topology.md §5` | none | Five units but five different operations (config, installer, settings, check, broker fix), so criterion (a) is not met; the uncited rule is handled by each unit's `task_scope.md` row and the QA gate; no skill packages it; no A/B measured |
| Sandbox settings editor | G-05 | b | `grep -c "rules/project_topology.md" agents/implementer_agent.md`: 0; `grep -o "rules/[a-z_]*\.md"` over the profile found only `rules/code_craft.md` and `rules/qa_and_testing.md` | none | One unit; no skill packages it; no A/B measured |
| Governance-rule editor | G-09, G-10, R-01 | b | `grep -c "rules/project_topology.md" agents/doc_orchestrator.md`: 0; G-10 edits `rules/project_topology.md`, which `doc_orchestrator` does not cite (it cites `rules/graphify.md` and `rules/documentation_standard.md`) | none | G-09 and R-01 edit `agents.md`, covered by `rules/documentation_standard.md`; only G-10 hits (b); no skill packages it; no A/B measured |
| Model-tier configuration editor | P-01 | b | `grep -o "rules/[a-z_]*\.md" agents/implementer_agent.md`: `rules/token_economy.md` absent; `agents.md §0 Rule Contexts` loads it when changing model tiers | none | One unit; plan D10 already routes it (`token_economy_agent` proposes, human confirms, `implementer_agent` edits); no A/B measured |
| Roadmap queue editor | C-05 | b | `grep -o "rules/[a-z_]*\.md" agents/orchestrator.md`: only `rules/qa_and_testing.md`; the target is under `docs/` and is governed by `rules/documentation_standard.md`, which the profile does not cite | none | One unit; no skill packages it; no A/B measured |

---

## 3. Skills used

| Skill | Why |
| :--- | :--- |
| `python-quality-auditor` | Ruff, Mypy and Bandit health check for the Python units: G-04, G-06, G-14, C-03, R-02, R-03. |
| `omni-context-minimizer` | Structural skeleton before any read of a target over 200 lines: G-05, G-07, G-14, C-03, R-02, R-03, R-04, R-07. |
| `env-shielding-auditor` | Secret scan on units that touch credentials or sandbox posture: G-03, G-04, G-05. |

## 4. Skills considered and rejected

| Candidate | Why rejected |
| :--- | :--- |
| `graphify` | Impact queries belong to `rule_validator` in Phase 4.3 (`task_scope.md`); no unit needs it as a write-time tool. |
| `mcp-registry` | Defines orchestrator routing of MCP servers; G-04 registers one server with `claude mcp add` under the plan's own design (D2), so the routing protocol does not apply. |
| `compliance-checker` | Telemetry distillation; no unit produces telemetry. |
| `token-saver-auditor` | Plan-level token audit already done in Phase 3; no unit executes it. |
| `topology-monitor`, `mass-standardizer`, `readme-standardizer` | No unit creates a skill, so no `README.md` or manifest regeneration is needed. |
| `skillopt`, `skill-creator`, `autoskills-3rd` | Skill building is not triggered: every Candidates row is `none`. |
| Django, frontend, Node, Vite, TypeScript, SEO, accessibility skills | The sprint touches no application code of those stacks. |

## 5. Gaps

- P3 was not queried: the `curl` call was refused by the permission check (no exit code, no HTTP code). It is recorded as `P3 unresolved`. It does not block this sprint because no skill is built.
- Criterion (a), "2 or more of the previous 5 sprints", is not measured (see the measurement notes under Candidates).
- No A/B of `fresh` tokens exists for any candidate.
