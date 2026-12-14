# Agent Assignment — Sprint 060 (core-pipeline)

Source: `docs/sprints/060-core-pipeline/IMPLEMENTATION_PLAN.md` (`## Work`).
Phase 4.1 of `workflows/pipeline_workflow.md`. This file is the staffing
authority: it may overwrite the plan's `Assignee (proposed)` column. A Work row
is not closed until it appears here.

Mode: **claude-code**, `delegation_mode: native` — the
`Assignee` column names which profile's ruleset governs each write.

## Scope of this artifact (Phase 4.1 only)

| Owns | Does **not** own |
| :--- | :--- |
| Which ruleset governs each unit | Cursor model / effort (`task_scope.md`) |
| Agent-forge destination on units that create agents | `tier_escalation` proposals |

`Destination` is **required** on every unit that **creates** an agent profile.
Values: `host:.claude/agents/` (default), `profile:<path>`, `nucleus:PR`.
Units that do not create a profile use `N/A`.

No agent profile is authored in Phase 4.1: all 238 Work rows are staffed from the 14 existing profiles in `agents/`, and O-13 decided every `## Candidates` row from the O-09 evidence under D17 (RV-20): all are `reuse`, none is `forge`. Every `Destination` is `N/A`. The `fix` operations of the plan (B-01, G-01, G-02) are recorded as `modify`; the `rename` operations of I-01…I-09 (`git mv`) are recorded as `modify` with the pre-rename path as Target.

---

## Staffing

### Wave A — GitHub App broker

| # | Target | Operation | Mode | Assignee | Destination | Ruleset file |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| A-01 | `docs/decisions/ADR-0025-github-app-broker.md` | create | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| A-02 | `docs/architecture/GITHUB_BROKER_BLUEPRINT.md` | create | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| A-03 | `scripts/github_broker.py` | create | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| A-09 | `docs/guides/GITHUB_BROKER_SETUP_GUIDE.md` | create | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| A-04 | `scripts/install_broker.py` | create | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| A-05 | `claude/settings.hooks.json` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| A-06 | `config/allowed_signers` | create | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| A-07 | `scripts/sync_agents_pin.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| A-08 | `scripts/install.py` | close | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| R-01 | `docs/hotfixes/H-009-broker.md` | create | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| R-02 | `docs/decisions/ADR-0025-github-app-broker.md` | create | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| R-03 | `docs/architecture/GITHUB_BROKER_BLUEPRINT.md` | create | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| R-04 | `docs/guides/GITHUB_BROKER_SETUP_GUIDE.md` | create | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| R-05 | `scripts/github_broker.py` | create | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| A-10 | `docs/sprints/060-core-pipeline/BROKER_MEASUREMENT.md` | create | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| A-11 | `workflows/deployment_workflow.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| A-12 | `agents/devops_agent.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| A-13 | `rules/project_topology.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| A-14 | `workflows/repository_hardening_workflow.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| A-15 | `docs/sprints/060-core-pipeline/BROKER_MEASUREMENT.md` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |

### Wave B — Model detector

| # | Target | Operation | Mode | Assignee | Destination | Ruleset file |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| B-02 | `config/model_tiers.json` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| B-01 | `scripts/detect_new_models.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| B-03 | `docs/guides/MODEL_TIER_TRIAL_GUIDE.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| B-04 | `agents/token_economy_agent.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |

Ordering: B-02 runs before B-01 (KI-060-26: the detector compares `catalog_snapshot.cli_version`, so the snapshot is renewed first), then B-03 and B-04, in that order. B-03 is a `docs/guides/` file, the documentation-author class. B-04 deviates from the plan proposal (see `## Disagreements with the plan`).

### Wave K — graphifyy pin

| # | Target | Operation | Mode | Assignee | Destination | Ruleset file |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| K-00 | `requirements-quality.txt` | modify | sequential | `skill_architect` | N/A | `agents/skill_architect.md` |
| K-01 | `requirements-core.txt` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| K-02 | `rules/project_topology.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |

### Wave N — Session transcript read (D16)

| # | Target | Operation | Mode | Assignee | Destination | Ruleset file |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| N-01 | `docs/decisions/ADR-0027-session-transcript-read.md` | create | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| N-02 | `claude/settings.hooks.json` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| N-03 | `scripts/install.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| N-04 | `docs/sprints/060-core-pipeline/TRANSCRIPT_READ_MEASUREMENT.md` | create | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |

Ordering: N-02 runs after A-05 and before L-04 and O-11 (same file; M-14 retired by KI-060-29, RV-277). A-08 is closed without change (`3519189`, human decision 2026-11-22): `scripts/install.py` has no tag path and D6 is covered by A-07 `b91cb82`, so the row keeps its assignee `implementer_agent` for the record and no later row waits on it. N-02 is a `claude/` file on the same code-adjacent basis as A-05; the plan proposal stands for all four rows.

### Wave M — Graph as brain (D14)

| # | Target | Operation | Mode | Assignee | Destination | Ruleset file |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| M-01 | `scripts/graph_battery.py` | create | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| M-02 | `docs/audits/GRAPH_USAGE_AUDIT_REPORT-060.md` | create | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| M-03 | `scripts/graph_query.py` | create | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| M-04 | `scripts/graph_mcp.py` | create | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| M-06 | `rules/graphify.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| M-07 | `agents/principal_agent.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| M-08 | `agents/rule_validator.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| M-09 | `agents/qa_agent.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| M-10 | `agents/implementer_agent.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| M-11 | `agents/doc_orchestrator.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| M-12 | `workflows/pipeline_workflow.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| M-15 | `scripts/check_graph_usage.py` | create | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| M-17 | `workflows/close_workflow.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| M-20 | `agents/principal_agent.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| M-21 | `agents/doc_orchestrator.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| M-18 | `scripts/install_broker.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| M-19 | `docs/guides/GITHUB_BROKER_SETUP_GUIDE.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| Q-20 | `rules/project_topology.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| Q-21 | `claude/settings.hooks.json` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| Q-22 | `scripts/session_state.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| Q-27 | `workflows/start_workflow.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| Q-23 | `docs/sprints/060-core-pipeline/AUTO_MODE_MEASUREMENT.md` | create | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| Q-24 | `docs/decisions/ADR-0030-auto-mode-under-sandbox.md` | create | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| Q-25 | `claude/settings.hooks.json` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| Q-26 | `scripts/install.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |

Ordering: M-17 adds the step that invokes `scripts/check_graph_usage.py` (M-15) and its commit includes the regenerated `docs/guides/WORKFLOWS_STEP_MAP_GUIDE.md` (RV-19, RV-29); M-18 runs after A-04 and M-04 (same file as A-04; RV-28). M-19 (round 60 fixes, RV-283) edits the setup guide after M-18 in the same session; `doc_orchestrator` authored the guide (A-09) and every later guide row, so the guide edit stays with it. KI-060-31 (human decision 2026-11-29, D19): Q-20, Q-21, Q-22, Q-27, Q-23, Q-24, Q-25 and Q-26 run after M-19 and before M-06 in that order (M-05 moved to Sprint 061 by KI-060-33) (Q-26 added by the round 62 fixes, RV-292; Q-27 by the round 63 fixes, RV-305, a workflow edit for `doc_orchestrator`, as M-17); Q-20 (a `rules/` file) and Q-24 (an ADR) go to `doc_orchestrator`, as S-20 and N-01; Q-21 and Q-25 (`claude/settings.hooks.json`, code-adjacent configuration with a paired test) and Q-22 (`scripts/session_state.py`) and Q-26 (`scripts/install.py`) go to `implementer_agent`, as A-05 and N-03; Q-23 (a sandbox probe report) goes to `implementer_agent`, as A-10 and H-01. KI-060-29 re-plan (human decision 2026-11-28, RV-32): M-13 and M-14 are retired and their rows removed; M-15 keeps `implementer_agent` and now depends on M-03 and M-04 instead of M-13.

### Wave O — Forge trigger and capability evaluation (D17)

| # | Target | Operation | Mode | Assignee | Destination | Ruleset file |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| O-01 | `docs/decisions/ADR-0028-forge-trigger.md` | create | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| O-02 | `rules/skills_and_integrations.md` | modify | sequential | `rule_validator` | N/A | `agents/rule_validator.md` |
| O-03 | `agents/agent_orchestrator.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| O-04 | `agents/skill_architect.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| O-05 | `docs/standards/templates/AGENT_ASSIGNMENT_TEMPLATE.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| O-06 | `docs/standards/templates/SKILL_ASSIGNMENT_TEMPLATE.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| O-07 | `scripts/check_forge_ladder.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| O-08 | `scripts/capability_usage.py` | create | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| O-09 | `docs/audits/CAPABILITY_EVALUATION_REPORT-060.md` | create | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| O-10 | `workflows/pipeline_workflow.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| O-11 | `claude/settings.hooks.json` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| O-12 | `agents/implementer_agent.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| O-13 | `docs/sprints/060-core-pipeline/agent_assignment.md` | modify | sequential | `agent_orchestrator` | N/A | `agents/agent_orchestrator.md` |
| O-14 | `docs/sprints/060-core-pipeline/skill_assignment.md` | modify | sequential | `skill_architect` | N/A | `agents/skill_architect.md` |

Ordering O-09 → O-13 → O-14: O-13 writes the forge/reuse decision per agent candidate from the O-09 evidence, and O-14 does the same for skill candidates; the two are reconciled on `claude/settings.hooks.json` (RV-39). M-18 runs before M-06 (RV-35; M-16 moved to Sprint 061 by KI-060-30, RV-286; M-05 by KI-060-33).

### Wave Q — Phase 6 parallel batches without worktrees (KI-060-04)

| # | Target | Operation | Mode | Assignee | Destination | Ruleset file |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Q-01 | `workflows/pipeline_workflow.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| Q-02 | `workflows/pipeline_workflow.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| Q-03 | `scripts/_current_sprint.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| Q-04 | `tests/test_installer.sh` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| Q-05 | `workflows/pipeline_workflow.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| Q-06 | `scripts/check_task_scope.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| Q-07 | `agents/rule_validator.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| Q-08 | `tests/test_github_broker.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| Q-09 | `docs/architecture/GITHUB_BROKER_BLUEPRINT.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| Q-10 | `docs/hotfixes/H-009-broker.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| Q-11 | `docs/guides/GITHUB_BROKER_SETUP_GUIDE.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| Q-12 | `docs/guides/GITHUB_BROKER_SETUP_GUIDE.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| Q-13 | `docs/guides/GITHUB_BROKER_SETUP_GUIDE.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| Q-14 | `scripts/github_broker.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| Q-15 | `scripts/github_broker.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| Q-16 | `docs/guides/GITHUB_BROKER_SETUP_GUIDE.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| Q-17 | `docs/sprints/060-core-pipeline/BROKER_MEASUREMENT.md` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| Q-18 | `scripts/github_broker.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| Q-19 | `docs/guides/GITHUB_BROKER_SETUP_GUIDE.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |

Ordering O-12 → Q-01 → S-01 → Q-02 → Wave A: Q-01 runs after O-12 and before batch 2; Q-01 runs before M-12 and before O-10 (same file). Q-02 runs after S-01 and before Wave A batch 2 (A-11 regenerates the same `docs/guides/WORKFLOWS_STEP_MAP_GUIDE.md` that the Q-02 commit includes regenerated), and before M-12 and O-10 (same file `workflows/pipeline_workflow.md`, also Q-01's). Q-01 and Q-02 edit Phase 6 text of a workflow (Q-02 adds the `check_readme_counts.py --write` step), which is documentation authoring, so `doc_orchestrator` stays as proposed for both. Q-04 runs on `hotfix/H009` after the R-01 step (5) README commit and before R-01 step (6); Q-03 runs on `ai-sprint/060` after R-01 step (9) and before A-10 (KI-060-13, KI-060-12). Q-03's subject `scripts/_current_sprint.py` is under framework-root `scripts/` and Q-04's subject `tests/test_installer.sh` is under framework-root `tests/`, so `ADR-0009` assigns both to `implementer_agent` (`write_scope` covers `scripts/` and `tests/`), as proposed; neither is a disagreement. Q-03 names `tests/test_current_sprint.py` as the companion test of its `fix(` commit, and Q-04's subject is the test itself; both stay with `implementer_agent` under `ADR-0009`, so neither changes the staffing conclusion (RV-108). Q-05, Q-06 and Q-07 (KI-060-14) run on `ai-sprint/060` right after approval of the re-plan, Q-05 then Q-06 then Q-07, before the human runs R-01 step (3) again and before Q-04 (and so before Q-03); Q-06 reads the `**Round result**` line that Q-05 defines, so Q-06 never runs before Q-05. Q-05 edits the Phase 4.3 text of `workflows/pipeline_workflow.md` (same file as Q-01 and Q-02, so it runs as a separate sequential commit, regenerating `docs/guides/WORKFLOWS_STEP_MAP_GUIDE.md`), which is documentation authoring, so `doc_orchestrator` stays as proposed. Q-06's subject `scripts/check_task_scope.py` is under framework-root `scripts/`, so `ADR-0009` assigns it to `implementer_agent`, as proposed; its paired `tests/test_check_task_scope.py` is a companion of the `fix(` commit and not a second subject. Neither is a disagreement. Q-07 (KI-060-14, D18) runs on `ai-sprint/060` right after Q-06 and before the human runs R-01 step (3) again and before Q-04. It edits the `tools:` frontmatter line and adds a `bash_scope` row to `agents/rule_validator.md`, which is the profile's rules text, so it is documentation authoring on the A-12 basis (precedents A-12 on `agents/devops_agent.md`, O-12 on `agents/implementer_agent.md`): `doc_orchestrator` stays as proposed and `agent_orchestrator` staffs agents and does not author profile content (`restriction`, `agents/agent_orchestrator.md:18`: "Exclusive jurisdiction is agent staffing"; RV-253). Q-07's subject is under `agents/`, not under framework-root `scripts/`, `hooks/` or `tests/`, so `ADR-0009` does not apply; `tests/test_agent_profile_census.py` is a check Q-07 runs, not a subject it edits. Q-07 is not a disagreement. Q-08, Q-09 and Q-10 (KI-060-15, H-009 Gate 1 round 1 `REJECTED`, QA1-1..QA1-3) run on `hotfix/H009` after the human runs R-01 step (3) again (Gate 1 round 1 of step (7) having returned `REJECTED`) and before R-01 step (6) is repeated, in the order Q-08, Q-09, Q-10, one commit each. Q-08's subject `tests/test_github_broker.py` is under framework-root `tests/`, so `ADR-0009` assigns it to `implementer_agent` (`write_scope` covers `tests/`), as proposed; `scripts/github_broker.py` does not change, and the clone-under-`$TMPDIR` check (the two `except Exception` swapped to narrower types) is run by the lead session. Q-09's subject `docs/architecture/GITHUB_BROKER_BLUEPRINT.md` and Q-10's subject `docs/hotfixes/H-009-broker.md` are documents under `docs/`, so they are documentation authoring and `doc_orchestrator` stays as proposed for both; neither is under `scripts/`, `hooks/` or `tests/`, so `ADR-0009` does not apply. Q-09 runs after Q-08 and Q-10 after Q-09 (Q-10 names Q-08 and Q-09 in the section 3 table of the hotfix record). No row of Q-08, Q-09 or Q-10 is a disagreement. Q-11 (KI-060-17) corrects two steps of `docs/guides/GITHUB_BROKER_SETUP_GUIDE.md` (3.5.1 local `main`, 3.6.1 `-e` order) and runs on `ai-sprint/060` before A-10. Its subject is a guide under `docs/guides/`, so it is documentation authoring and `doc_orchestrator` stays as proposed (`tools:` Write, Edit); it is not under `scripts/`, `hooks/` or `tests/`, so `ADR-0009` does not apply. Q-11 is not a disagreement. Q-12 (KI-060-18) adds to section 3.6 of the same guide a step where the human runs `python3 scripts/install.py` and restarts Claude Code, and runs on `ai-sprint/060` after Q-11 and before A-10 (same file as Q-11, so it is a separate sequential commit). Its subject is a guide under `docs/guides/`, so it is documentation authoring and `doc_orchestrator` stays as proposed (`tools:` Write, Edit); the step is text for the human to run, and Q-12 edits no file under `scripts/`, `hooks/` or `tests/`, so `ADR-0009` does not apply. Q-12 is not a disagreement. Q-14 and then Q-13 (KI-060-19) run on `ai-sprint/060` after Q-12 and before A-10. Q-14's subject `scripts/github_broker.py` is under framework-root `scripts/`, so `ADR-0009` assigns it to `implementer_agent` (`write_scope` covers `scripts/` and `tests/`, including the paired `tests/test_github_broker.py` of its `fix(` commit), as proposed. Q-13 edits the same guide as Q-11 and Q-12 (a separate sequential commit after them), which is documentation authoring, so `doc_orchestrator` stays as proposed. Neither is a disagreement. Q-15, Q-16 and Q-17 (KI-060-20) run on `ai-sprint/060` after A-10 and before S-02 (Wave A is closed except A-15 since A-14 `aad27e4`, RV-152), Q-15 and Q-17 in one parallel batch (Q-01; different files, the only `scripts/github_broker.py` line Q-17 cites, 566 in its part (b), is measured at HEAD `3e30de0`, so the +3 shift of Q-15 does not invalidate it, RV-163), then Q-16, which cites the lines Q-15 shifts; one commit each. Same-file order: Q-14 → Q-15 on `scripts/github_broker.py`; Q-13 → Q-16 on `docs/guides/GITHUB_BROKER_SETUP_GUIDE.md`; A-10 → Q-17 → A-15 on `docs/sprints/060-core-pipeline/BROKER_MEASUREMENT.md`. Q-15's subject `scripts/github_broker.py` is under framework-root `scripts/`, so `ADR-0009` assigns it to `implementer_agent` (`write_scope` covers `scripts/` and `tests/`, including the paired `tests/test_github_broker.py` of its `fix(` commit, which is a companion and not a second subject), as proposed. Q-16 edits a guide under `docs/guides/`, which is documentation authoring, so `doc_orchestrator` stays as proposed (`tools:` Write, Edit); it is not under `scripts/`, `hooks/` or `tests/`, so `ADR-0009` does not apply. Q-17's subject `docs/sprints/060-core-pipeline/BROKER_MEASUREMENT.md` matches the `*_MEASUREMENT.md` entry of `agents/implementer_agent.md` `write_scope` (measurement files inside the current sprint directory, each only when a plan Work row assigns that file to it, as for A-10), and the profile holds `Bash` to run the corrected M3 commands, so it stays as proposed. None of Q-15, Q-16 or Q-17 is a disagreement. Q-18 and Q-19 (KI-060-21) run on `ai-sprint/060` after S-04 and before S-05 (plan `a07c134`: S-04 started before the re-plan approval and shares no file or dependency with them), Q-18 then Q-19 (Q-19 moves the guide's line citations by the +5 lines Q-18 inserts into `scripts/github_broker.py`), one commit each. Same-file order: Q-15 → Q-18 on `scripts/github_broker.py` (and `tests/test_github_broker.py` as its companion); Q-16 → Q-19 on `docs/guides/GITHUB_BROKER_SETUP_GUIDE.md`. Q-18's subject `scripts/github_broker.py` is under framework-root `scripts/`, so `ADR-0009` assigns it to `implementer_agent` (`write_scope` covers `scripts/` and `tests/`, including the paired `tests/test_github_broker.py` of its `fix(` commit, which is a companion and not a second subject; `tools:` includes `Bash` for the `bandit`, `pytest` and `check_fix_reproduces.py` checks), as proposed. Q-19 edits a guide under `docs/guides/` (citation numbers only, no guide text), which is documentation authoring, so `doc_orchestrator` stays as proposed (`tools:` Write, Edit); it is not under `scripts/`, `hooks/` or `tests/`, so `ADR-0009` does not apply. Neither Q-18 nor Q-19 is a disagreement.

### Wave S — skill dependencies declared and fail-closed (KI-060-05)

| # | Target | Operation | Mode | Assignee | Destination | Ruleset file |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| S-01 | `docs/sprints/060-core-pipeline/skill_assignment.md` | modify | sequential | `skill_architect` | N/A | `agents/skill_architect.md` |
| S-02 | `requirements-quality.txt` | modify | sequential | `skill_architect` | N/A | `agents/skill_architect.md` |
| S-03 | `skills/python-quality-auditor/scripts/python_quality_auditor.py` | modify | sequential | `skill_architect` | N/A | `agents/skill_architect.md` |
| S-04 | `docs/sprints/060-core-pipeline/SKILL_DEPENDENCY_REPORT.md` | create | sequential | `skill_architect` | N/A | `agents/skill_architect.md` |
| S-06 | `skills/skillopt/scripts/train_runner.py` | modify | sequential | `skill_architect` | N/A | `agents/skill_architect.md` |
| S-07 | `skills/skillopt/SKILL.md` | modify | sequential | `skill_architect` | N/A | `agents/skill_architect.md` |
| S-08 | `requirements-skillopt.txt` | modify | sequential | `skill_architect` | N/A | `agents/skill_architect.md` |
| S-09 | `skills/skill-creator/SKILL.md` | modify | sequential | `skill_architect` | N/A | `agents/skill_architect.md` |
| S-05 | `scripts/check_skill_dependencies.py` | create | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| S-10 | `skills/python-quality-auditor/README.md` | modify | sequential | `skill_architect` | N/A | `agents/skill_architect.md` |
| S-11 | `docs/sprints/060-core-pipeline/SKILL_DEPENDENCY_REPORT.md` | modify | sequential | `skill_architect` | N/A | `agents/skill_architect.md` |
| S-12 | `skills/env-shielding-auditor/scripts/env_shielding_auditor.py` | modify | sequential | `skill_architect` | N/A | `agents/skill_architect.md` |
| S-23 | `hooks/on_commit.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| S-13 | `skills/compliance-checker/SKILL.md` | modify | sequential | `skill_architect` | N/A | `agents/skill_architect.md` |
| S-14 | `docs/sprints/060-core-pipeline/skill_assignment.md` | modify | sequential | `skill_architect` | N/A | `agents/skill_architect.md` |
| S-15 | `skills/omni-context-minimizer/scripts/omni_minimizer.py` | modify | sequential | `skill_architect` | N/A | `agents/skill_architect.md` |
| S-16 | `skills/autoskills-3rd/scripts/__init__.py` | modify | sequential | `skill_architect` | N/A | `agents/skill_architect.md` |
| S-17 | `skills/js-standardizer/README.md` | modify | sequential | `skill_architect` | N/A | `agents/skill_architect.md` |
| S-18 | `rules/code_craft.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| S-19 | `config/invocation_exceptions.json` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| S-20 | `rules/project_topology.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| S-22 | `tests/test_venv_roles.py` | create | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |

Ordering Q-01 → S-01 → Q-02 → Wave A batch 2; Wave A → S-02 → S-03 → S-04 → S-05 → Wave B: S-01 runs after Q-01 and before Wave A batch 2; S-02 to S-05 run after Wave A and before Wave B, in that order (S-03 needs the tools S-02 pins; S-04 measures the S-03 script; S-05 gates on what S-04 measures). S-01 is the same class of file as Z-07 (`skill_assignment.md`), so `skill_architect` stays. S-02 stays `skill_architect`: `agents/implementer_agent.md` `write_scope` names `requirements-core.txt` but not `requirements-quality.txt`, so `implementer_agent` has no listed claim on the file, while `skill_architect` has `Write`/`Edit`/`Bash` (`tools:` line) and no scope restriction; the regeneration of `requirements-core.txt` that S-02 allows is a same-commit companion write of the single structural subject `requirements-quality.txt`. Re-check after the 85e4420 reword (companions `README.md:91`, `Makefile:23` and `requirements-core.txt` line 5 edited in the same commit): the conclusion is unchanged, because each is a companion of the one subject `requirements-quality.txt` (not under `scripts/`, `hooks/` or `tests/`, so `ADR-0009` does not apply) and `skill_architect` has no scope restriction, so S-02 stays `skill_architect` with no disagreement. S-03 stays `skill_architect`: its subject is under `skills/[name]/scripts/`, which `implementer_agent` `write_scope` and `scope_boundaries` PROHIBIT; `tests/test_python_quality_auditor.py` is the paired test of a `fix(` commit (`agents.md §2 jurisdictional_lock`, `rules/code_craft.md §6`), a companion and not a second subject, so the `ADR-0009` rule (a unit whose structural subject is under `tests/` MUST go to `implementer_agent`) does not apply. S-04 is a sprint-directory report on skills and stays `skill_architect` (it holds `Bash` for the measurements). S-05 stays `implementer_agent` (`ADR-0009`: framework-root `scripts/`); its `tests/test_check_skill_dependencies.py` and `Makefile` (named in `write_scope`) are companions, and the `README.md` counted block is regenerated by `scripts/check_readme_counts.py --write` rather than hand-edited. No row is a disagreement.

Re-plan KI-060-22 (the twelve S-04 findings F-01..F-12, `7d86b2b`): S-06..S-17 are added, and the Wave S order becomes Wave A → S-02 → S-03 → S-04 → Q-18 → Q-19 → S-06 → S-07 → S-08 → S-09 → S-05 → S-10 → S-11 → S-12 → S-13 → S-14 → S-15 → S-16 → S-17 → Wave B (Q-19 → S-06 is the plan's execution-order line 81; S-05 now waits for S-09 because S-06 removes the `dotenv` import without which the S-05 gate would exit `2`). Same-file orders: S-06 → S-07 (S-07 documents what S-06 changes in `skills/skillopt/`); S-02 → S-08 on the PyYAML hash blocks (S-08 copies the `PyYAML==6.0.4` hashes S-02 pinned in `requirements-quality.txt`, so S-08 never runs before S-02); S-04 → S-11 on `SKILL_DEPENDENCY_REPORT.md`; S-01 → S-14 on `skill_assignment.md`, and every earlier unit whose Target is that file (Z-07 is also on it) → S-14 in plan table order, because S-14 re-measures the counts the file declares. Staffing by row. S-06, S-12, S-15 and S-16 have a structural subject under `skills/[name]/scripts/` (S-16 deletes the `__init__.py` and so the `scripts/` folder), which `agents/implementer_agent.md` `restriction`, `write_scope` and `scope_boundaries` PROHIBIT, so they are `skill_architect` (`tools:` Write, Edit, Bash; no scope restriction), as proposed. S-12 and S-15 each ship a new paired test (`tests/test_env_shielding_auditor.py`, `tests/test_omni_minimizer.py`) in the same `fix(` commit: `implementer_agent` holds `Write`/`Edit` on framework-root `tests/` and `ADR-0009` assigns to it a unit whose structural subject is under `tests/`, but here the subject is the skill script and the test is its same-commit companion (`agents.md` §2 `jurisdictional_lock`, `rules/code_craft.md` §6), exactly as S-03 and `tests/test_python_quality_auditor.py`, so `ADR-0009` does not apply, `skill_architect` writes both files, and a split into two assignees would put two authors on one atomic commit. S-08 stays `skill_architect` on the S-02 basis: `implementer_agent` `write_scope` names `requirements-core.txt` but not `requirements-skillopt.txt`, so it has no claim on the file, while `skill_architect` has `Write`/`Edit`/`Bash` and no scope restriction. S-07, S-09, S-10, S-13 and S-17 edit a skill's `SKILL.md` or `README.md` (not `scripts/`) and stay `skill_architect`, the skill owner. S-11 and S-14 are sprint-directory files: `SKILL_DEPENDENCY_REPORT.md` matches `*_REPORT.md` in `implementer_agent` `write_scope` only when a plan row assigns the file to it, and the plan assigns it to `skill_architect` (as S-04 did, which holds `Bash` for the measurements); `skill_assignment.md` is the same class of file as S-01 and Z-07, so `skill_architect` stays. S-11 split, stated as the A-15 note does: the row has one assignee, `skill_architect`, who writes the report and re-runs the 28 pairs; the install step (`venv_quality/bin/pip install --require-hashes -r requirements-quality.txt -r requirements-test.txt`) is a venv operation, which is `devops_agent` jurisdiction (`Bash`, no `Write`/`Edit`), so `devops_agent` runs the command in the project venv and returns its exit, and `skill_architect` records that exit in the report; `devops_agent` writes no file and holds no row. S-16 also touches `skills/autoskills-3rd/README.md` and `skills/manifest_skills.json` as same-commit companions of the one subject (the `mass-standardizer` regeneration runs through `Bash`, and `pnpm install` is named in the README text and not executed). S-05 keeps `implementer_agent` (framework-root `scripts/`, `ADR-0009`); its row changes only in order. None of S-06..S-17 is a disagreement with the plan proposal.

S-18 (RV-183, round 43 of the rule audit on the S-04 re-plan): the structural subject is `rules/code_craft.md` lines 118-119, a `rules/` file and not code under `scripts/`, `hooks/` or `tests/`, so `ADR-0009` does not apply and `implementer_agent` (`write_scope` and `scope_boundaries` limited to framework-root code) is not a candidate. The unit rewrites normative text that describes the exit contract of `skills/python-quality-auditor` after S-03 and S-02, which is documentation authoring under `rules/documentation_standard.md`, so `doc_orchestrator` (`tools:` Write, Edit) is assigned, as for the other `rules/` modify units A-13, M-06, H-02, T-03 and U-03. `rule_validator` (O-02, F-02) is not applied: those units set new normative text on the skills rules, whereas S-18 only corrects a sentence that S-02 and S-03 made false and sets no new rule. It runs after S-17 and before Wave B. No disagreement with the plan proposal.

S-19 (RV-194, round 44 of the rule audit): the structural subject is `config/invocation_exceptions.json`, the `note` of the `python-quality-auditor` entry, which repeats that its script "never exits non-zero" although S-03 made it exit `1`. The file is `config/` JSON, not documentation under `docs/` or `rules/`, so `doc_orchestrator` is not applied; `implementer_agent` staffs the other `config/` units A-06, B-02 and D-02 (`agents/implementer_agent.md` `scope_boundaries`: changes requested through `implementer_agent`; B-02 deviates from the plan's `token_economy_agent`, see the B-02 row of the deviation table), and `token_economy_agent` is not applicable because the subject is not the model-tier map. The unit edits one `note` string and no other field. It runs after S-18 and before Wave B. No disagreement with the plan proposal.

Re-plan KI-060-23 (`d32a194`): S-11 is re-planned to an agent-writable `venv_quality`, and S-20, S-21 and S-22 are added; the Wave S order becomes S-12..S-19 → S-20 → S-21 → S-22 → S-11 → Wave B. S-11 keeps `skill_architect` with the `devops_agent` install step as in the S-11 split above, and only the install target changes from `venv_skillopt` to `venv_quality`; `devops_agent` still writes no file and holds no row.

Round 46 re-plan of KI-060-23 (`09b13c3`): S-21 (`.gitignore`) is retired, because the quality venv now lives at `$TMPDIR/venv_quality`, outside the repository, so no ignore line is needed; its row and justification are removed, which also resolves RV-209 (`.gitignore` is outside the `write_scope` of `implementer_agent`). The S-11 install target is `"$TMPDIR/venv_quality"` (`"$TMPDIR/venv_quality/bin/pip" install --require-hashes -r requirements-quality.txt -r requirements-test.txt`), run by `devops_agent` as above. S-22 now runs after S-11 and before Wave B. The Wave S order becomes S-12..S-19 → S-20 → S-11 → S-22 → Wave B, and the Work row count is 144.

S-23 (KI-060-24, commit `612279b`): the structural subject is `hooks/on_commit.py`, which treats a file directly under `skills/` (such as `skills/manifest_skills.json`) as a skill root. It is under framework-root `hooks/`, which is in the `write_scope` of `implementer_agent`, so `ADR-0009` assigns it to `implementer_agent`; `devops_agent` and `skill_architect` are not candidates. The paired test `tests/test_on_commit.py` is a same-commit companion of the `fix(` commit, not a second subject. It runs after S-12 and before S-13, so the Wave S order becomes S-12 → S-23 → S-13 and the Work row count is 145. The plan operation `fix` is recorded as `modify`. No disagreement with the plan proposal.

S-20 (KI-060-23): the structural subject is `rules/project_topology.md`, the rule text for the `venv_quality` role. It is a `rules/` file and not code under `scripts/`, `hooks/` or `tests/`, so `ADR-0009` does not apply and `implementer_agent` is not a candidate; it is documentation authoring under `rules/documentation_standard.md`, so `doc_orchestrator` (`tools:` Write, Edit) is assigned, as for the other `rules/` modify units (A-13, M-06, H-02, T-03, U-03, S-18). It runs after S-19 and before S-11. No disagreement with the plan proposal.

S-22 (KI-060-23): the structural subject is `tests/test_venv_roles.py`, a new file under framework-root `tests/`, so `ADR-0009` assigns it to `implementer_agent` (`Write`/`Edit` on `tests/`); `devops_agent` is PROHIBITED from `Write`/`Edit` there. It runs after S-11 and before Wave B. No disagreement with the plan proposal.

Ordering (plan execution order: O-12 → Q-01 → S-01 → Q-02 → A → S-02 → S-03 → S-04 → Q-18 → Q-19 → S-06 → S-07 → S-08 → S-09 → S-05 → S-10 → S-12 → S-23 → S-13 → S-14 → S-15 → S-16 → S-17 → S-18 → S-19 → S-20 → S-11 → S-22 → B → K → N → L-04 → O-11 → M → O without O-02, O-09, O-11, O-12 → L without L-04 → C → D → E → P → F → O-02 → G → H → T → I → J → O-09 → O-13 → O-14 → Z): T-01 runs after H-01, T-02 after T-01, T-03 after T-02 and T-04 after T-03 (Wave T, KI-060-07); O-12 runs first in the sprint, widening the `write_scope` of `implementer_agent` before M-10 (same file) and before O-09; O-02 runs after F-02 (same file); O-08 runs after N-04; O-09 runs after O-12 and H-01; O-10 runs after M-12 (same file); Q-02 runs before M-12 and O-10 (same file) and before A-11 (same generated guide); Q-05, then Q-06, then Q-07 run on `ai-sprint/060` right after approval of the re-plan, before the human runs R-01 step (3) again and Q-04 (KI-060-14; Q-06 after Q-05 because it reads the `**Round result**` line Q-05 defines, Q-07 after Q-06 as the plan orders it, and Q-05 shares `workflows/pipeline_workflow.md` with Q-01 and Q-02 and runs after both); Q-04 runs on `hotfix/H009` after the R-01 step (5) README commit and before R-01 step (6), Q-08, then Q-09, then Q-10 run on `hotfix/H009` after Gate 1 round 1 of R-01 step (7) (`REJECTED`, KI-060-15) and before R-01 step (6) is repeated, and Q-03 runs on `ai-sprint/060` after R-01 step (9) and before A-10; L-04 runs before O-11 and O-11 before M-14 (same file). O-12 edits a profile's `write_scope` and amends `ADR-0009` in the same commit, which is documentation authoring on the A-12 basis, so `doc_orchestrator` stays as proposed. O-03 edits `agents/agent_orchestrator.md` and O-04 edits `agents/skill_architect.md`, both profile rules text, which is documentation authoring on the A-12 basis.

### Wave L — Dependency advisories

| # | Target | Operation | Mode | Assignee | Destination | Ruleset file |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| L-01 | `scripts/check_dependency_advisories.py` | create | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| L-02 | `.github/workflows/ci.yml` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| L-03 | `scripts/session_start.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| L-04 | `claude/settings.hooks.json` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| L-05 | `docs/decisions/ADR-0026-dependency-advisory-check.md` | create | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| L-07 | `docs/decisions/ADR-0031-broker-dependabot-alert-operation.md` | create | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| L-08 | `scripts/github_broker.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| L-09 | `docs/architecture/GITHUB_BROKER_BLUEPRINT.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| L-10 | `claude/settings.hooks.json` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| L-11 | `docs/guides/GITHUB_BROKER_SETUP_GUIDE.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |

### Wave C — Ledger seal

| # | Target | Operation | Mode | Assignee | Destination | Ruleset file |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| C-01 | `workflows/deployment_workflow.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |

### Wave D — Host-term scanner

| # | Target | Operation | Mode | Assignee | Destination | Ruleset file |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| D-01 | `scripts/check_host_terms.py` | create | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| D-05 | `workflows/close_workflow.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| D-06 | `scripts/check_host_terms.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| D-08 | `scripts/check_host_terms.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| D-07 | `docs/guides/SELF_IMPROVEMENT_GUIDE.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| D-03 | `tests/test_profile_references.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| D-09 | `scripts/check_host_terms.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| D-10 | `workflows/close_workflow.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| D-04 | `docs/sprints/060-core-pipeline/HISTORY_REVIEW_REPORT.md` | create | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| D-11 | `requirements-history.txt` | create | sequential | `skill_architect` | N/A | `agents/skill_architect.md` |
| D-12 | `scripts/check_host_terms.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| D-16 | `docs/decisions/ADR-0032-history-host-rewrite.md` | create | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| D-14 | `workflows/deployment_workflow.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| D-13 | `scripts/rewrite_host_terms.py` | create | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| D-15 | `docs/sprints/060-core-pipeline/HISTORY_REWRITE_MEASUREMENT.md` | create | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |

KI-060-36 re-plan (D22): D-02 is retired (no list in any repository); D-05 moves from `Makefile` (`implementer_agent`) to `workflows/close_workflow.md`, a workflow-text row staffed by `doc_orchestrator` as C-01; D-06 is a second `implementer_agent` row on the D-01 script, after D-05; D-08 (second human decision of KI-060-36) is a third `implementer_agent` row on the same script, after D-06; D-07 (round 72 fixes, RV-354) is a guide row staffed by `doc_orchestrator`, after D-08. Third human decision of KI-060-36 (session 118): D-09 is a fourth `implementer_agent` row on the same script (host discovery), after D-03; D-10 is a second `doc_orchestrator` row on `workflows/close_workflow.md`, after D-09; D-04 follows D-10. Fourth human decision of KI-060-36 (D23, session 118): D-12 and D-13 (scripts) and D-15 (a `*_MEASUREMENT.md` at the deployment, as A-15) are `implementer_agent`; D-14 (workflow text) is `doc_orchestrator`, as C-01 on the same file. Round 77 re-plan (RV-390, RV-391, RV-397): D-11 moves to `skill_architect`, which writes the `requirements-*.txt` files (S-02, K-00), because `requirements-history.txt` is outside the `implementer_agent` `write_scope` list; D-16 (`ADR-0032`) is `doc_orchestrator`, as the other ADR rows; D-14 precedes D-13.

### Wave E — Gate log

| # | Target | Operation | Mode | Assignee | Destination | Ruleset file |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| E-01 | `scripts/check_gate_log.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |

### Wave P — Task-scope parity check

| # | Target | Operation | Mode | Assignee | Destination | Ruleset file |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| P-01 | `scripts/check_task_scope.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| X-01 | `Makefile` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| X-03 | `tests/test_rewrite_host_terms.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| X-02 | `.github/workflows/ci.yml` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |

Ordering: P-01 runs after E-01 and before F-01. It is a `fix` (exit `2` when a plan Work id is missing from `task_scope.md` or the reverse; KI-060-02, RV-17), recorded as `modify`; `scripts/` falls under `ADR-0009`, so `implementer_agent`.

### Wave F — Normative text

| # | Target | Operation | Mode | Assignee | Destination | Ruleset file |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| F-01 | `agents.md` | modify | sequential | `rule_validator` | N/A | `agents/rule_validator.md` |
| F-02 | `rules/skills_and_integrations.md` | modify | sequential | `rule_validator` | N/A | `agents/rule_validator.md` |
| V-01 | `scripts/verify_sandbox_cli.py` | create | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| V-02 | `scripts/session_start.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| W-01 | `scripts/check_dependency_advisories.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| Y-01 | `scripts/check_dependency_advisories.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| Y-02 | `requirements-skillopt.txt` | modify | sequential | `skill_architect` | N/A | `agents/skill_architect.md` |
| W-02 | `scripts/session_start.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| W-03 | `docs/decisions/ADR-0033-advisory-source-fallback-and-domain-probe.md` | create | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |

### Wave G — Measurement scripts

| # | Target | Operation | Mode | Assignee | Destination | Ruleset file |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| G-01 | `scripts/unit_cost.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| G-02 | `scripts/prompt_count.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |

### Wave H — Sandbox re-measurement

| # | Target | Operation | Mode | Assignee | Destination | Ruleset file |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| H-01 | `docs/sprints/060-core-pipeline/SANDBOX_REMEASUREMENT.md` | create | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| H-02 | `rules/project_topology.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |

### Wave T — Local database route (KI-060-07)

| # | Target | Operation | Mode | Assignee | Destination | Ruleset file |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| T-01 | `docs/sprints/060-core-pipeline/DB_ROUTE_MEASUREMENT.md` | create | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| T-02 | `docs/decisions/ADR-0029-local-database-route.md` | create | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| T-03 | `rules/qa_and_testing.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| T-04 | `agents/tester_agent.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |

Ordering H-01 → T-01 → T-02 → T-03 → T-04 → Wave I: T-01 runs after H-01 (same sandbox surface; H-01 fixes the measuring CLI, `KI-059-31`); T-02 runs after T-01 (it needs the T-01 evidence); T-03 runs after T-02 (it transcribes the T-02 decision); T-04 runs after T-03 (its line 18 repeats `local_testing` and reflects what T-03 writes in `rules/qa_and_testing.md` §7, RV-60). Same-file check, Grep of `qa_and_testing\.md|ADR-0019|021-030-program-queue|tester_agent` over the plan Work rows: `rules/qa_and_testing.md` is the subject of T-03 only (M-10 cites it inside `agents/implementer_agent.md` and does not edit it). `agents/tester_agent.md` is the subject of T-04 only (1 matching Work row; no other row edits it), so no record order between rows is needed beyond T-03 → T-04. `docs/decisions/ADR-0019-sandbox-regime.md` is not a subject row; it receives one-line companion edits from A-01 (`Superseded by ADR-0025`) and N-01 (`Amended by ADR-0027`), both in Waves A and N, which run before Wave T, and from T-02 (`Amended by ADR-0029`) after them, so no two edits are concurrent. O-01 amends `ADR-0024` (`Amended by ADR-0028`, egress `skills.sh`), not `ADR-0019` (RV-61). `docs/roadmaps/core/pipeline/021-030-program-queue.md` is the subject of Z-06 (Wave Z, last) only; T-02 does not edit it, and Z-06 updates the `KI-057-1` row from the T-02 result (RV-62). The `Amended by ADR-0029` line is a companion of the single subject `ADR-0029-local-database-route.md` (`agents.md §2 jurisdictional_lock`); T-02 branch 1 spawns `T-NN` implementation rows for `claude/settings.hooks.json` and `scripts/sandbox_probe.py`, which are staffed here when they land. `doc_orchestrator` holds `Write`/`Edit` and no scope restriction (`tools:` line).

T-01 stays `implementer_agent`, the plan proposal. `agents/implementer_agent.md` `write_scope` names sprint-directory `*_MEASUREMENT.md` files when a Work row assigns them, and the profile holds `Bash` and `Write`, so one profile runs the per-route measurements and writes the result, as for H-01 and A-10. `devops_agent` is the profile for Docker health and `.env` but holds `Bash` only (`tools:` line; `write_scope`: no `Write`/`Edit`), so it cannot create the file. The profile `restriction` that `implementer_agent` does not own Docker or `.env` is respected: the Docker and `.env` steps are prepared as exact commands with the expected result, the human runs them and pastes the output (`RA-09`, same as A-10 and `A-09`), and `implementer_agent` records the pasted output in the report and never reads `.env`. T-04 edits profile rules text, which is documentation authoring on the A-12 basis, so `doc_orchestrator` stays as proposed. T-02 and T-03 are an ADR and a `rules/` section, which is documentation authoring; `rule_validator` (proposed for `rules/` rows O-02, F-01, F-02) is not applied because T-03 transcribes a decision already made in T-02 and does not set new normative text. No disagreement.

### Wave U — Retire the gh-based release and CI gate scripts (re-plan, plan commit c27cf0e)

| # | Target | Operation | Mode | Assignee | Destination | Ruleset file |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| U-01 | `scripts/publish_github_release.py` | delete | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| U-02 | `scripts/ci_gate.py` | delete | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| U-03 | `rules/project_topology.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| U-04 | `docs/decisions/ADR-0014-ci-gate-record-on-uninspectable-protection.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |

Ordering: U-01 and U-02 land in the same batch as A-11, because `tests/test_publish_github_release.py:148` pins the old `deployment_workflow.md` text and `make verify` must pass at the batch end; U-03 runs before H-02 (same file `rules/project_topology.md`); U-04 runs after U-02 (it names U-02). U-01 and U-02 stay `implementer_agent` as proposed (`ADR-0009`: framework-root `scripts/` and `tests/`); the deleted `tests/test_publish_github_release.py` and `tests/test_ci_gate.py` are paired deletions of the single structural subject of each row (`agents.md §2 jurisdictional_lock`), not second subjects. U-03 edits a `rules/` table and U-04 an ADR status line, both documentation authoring, so `doc_orchestrator` stays as proposed. No disagreement.

### Wave I — RA-06 renames (D10, audit 059 R1-R9)

| # | Target | Operation | Mode | Assignee | Destination | Ruleset file |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| I-01 | `docs/architecture/global_topology.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| I-02 | `docs/architecture/topology_map.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| I-03 | `docs/contracts/core/doc_orchestrator_contract.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| I-04 | `docs/contracts/core/topology_mapper_contract.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| I-05 | `docs/contracts/core/topology_scaffolder_contract.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| I-06 | `docs/audits/TOKEN_ECONOMY_AUDIT-documentation-standard.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| I-07 | `docs/audits/SKILLOPT_TRANSITIVE_CLOSURE.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| I-08 | `docs/audits/THIRD_PARTY_PROVENANCE_TODO.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| I-09 | `docs/plans/027-autonomy-posture-DRAFT.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |

New names (D10): I-01 `GLOBAL_TOPOLOGY_MAP.md`; I-02 `TOPOLOGY_MAP.md`; I-03 `DOC_ORCHESTRATOR_CONTRACT.md`; I-04 `TOPOLOGY_MAPPER_CONTRACT.md`; I-05 `TOPOLOGY_SCAFFOLDER_CONTRACT.md`; I-06 `TOKEN_ECONOMY_DOCUMENTATION_STANDARD_AUDIT.md`; I-07 `SKILLOPT_TRANSITIVE_CLOSURE_AUDIT.md`; I-08 `THIRD_PARTY_PROVENANCE_REGISTER.md`; I-09 `AUTONOMY_POSTURE_PLAN.md`.

### Wave J — Audits

| # | Target | Operation | Mode | Assignee | Destination | Ruleset file |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| J-01 | `docs/audits/PROMPT_AUDIT_REPORT-060.md` | create | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| J-02 | `docs/audits/PROSE_MOTIVES_AUDIT_REPORT-060.md` | create | sequential | `rule_validator` | N/A | `agents/rule_validator.md` |
| J-03 | `agents.md` | modify | parallel | `rule_validator` | N/A | `agents/rule_validator.md` |
| J-04 | `rules/token_economy.md` | modify | parallel | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| J-05 | `rules/project_topology.md` | modify | parallel | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| J-06 | `rules/code_craft.md` | modify | parallel | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| J-07 | `workflows/pipeline_workflow.md` | modify | parallel | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| J-08 | `workflows/close_workflow.md` | modify | parallel | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| J-09 | `workflows/start_workflow.md` | modify | parallel | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| J-10 | `workflows/deployment_workflow.md` | modify | parallel | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| J-11 | `workflows/audit_workflow.md` | modify | parallel | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| J-12 | `workflows/remediation_workflow.md` | modify | parallel | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| J-13 | `workflows/standardization_workflow.md` | modify | parallel | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| J-14 | `agents/implementer_agent.md` | modify | parallel | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| J-15 | `agents/governance_learner.md` | modify | parallel | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| J-16 | `agents/qa_agent.md` | modify | parallel | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| J-17 | `agents/tester_agent.md` | modify | parallel | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| J-18 | `agents/devops_agent.md` | modify | parallel | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| J-19 | `config/artifact_registry.json` | modify | parallel | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| J-20 | `scripts/check_role_artifact.py` | modify | parallel | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| J-21 | `scripts/loop_guard.py` | modify | parallel | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| J-22 | `scripts/submodule_purity.py` | modify | parallel | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| J-23 | `docs/guides/AUTONOMY_POSTURE_GUIDE.md` | modify | parallel | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| J-24 | `docs/guides/RULE_PRECEDENTS_GUIDE.md` | modify | parallel | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| J-26 | `docs/sprints/core/pipeline/README.md` | modify | parallel | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| J-27 | `docs/decisions/ADR-0009-implementer-role.md` | modify | parallel | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| J-28 | `agents/agent_orchestrator.md` | modify | parallel | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| J-29 | `agents/doc_orchestrator.md` | modify | parallel | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| J-30 | `agents/git_sync_agent.md` | modify | parallel | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| J-31 | `agents/orchestrator.md` | modify | parallel | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| J-32 | `agents/principal_agent.md` | modify | parallel | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| J-33 | `agents/rule_validator.md` | modify | parallel | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| J-34 | `agents/skill_architect.md` | modify | parallel | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| J-35 | `agents/token_economy_agent.md` | modify | parallel | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| J-36 | `agents/topology_mapper.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| J-25 | `docs/plans/README.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |

Staffing of J-03..J-36 (D11 re-plan; J-26 added by the round 90 fixes, RV-476; J-27..J-36 by the round 91 fixes, RV-484 and RV-485, all `doc_orchestrator`, as M-21 for its own profile, human decision 2026-12-05): the proposals of `PROMPT_AUDIT_REPORT-060.md` assign J-03..J-05 to `implementer_agent`, whose `write_scope` (`agents/implementer_agent.md` line 20) keeps `agents.md`, `rules/`, `workflows/` and `agents/` PROHIBITED, so those subjects go to `rule_validator` (`agents.md`, as F-01) and `doc_orchestrator` (`rules/`, `workflows/`, `agents/`, guides, as Q-20, T-04, M-17); `implementer_agent` keeps `config/` and `scripts/` (J-19..J-22). J-25 runs last because it carries the repository-wide closure grep of PA-03.

### Wave Z — Pipeline and closeout artifacts

| # | Target | Operation | Mode | Assignee | Destination | Ruleset file |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Z-01 | `docs/sprints/060-core-pipeline/SPRINT_LOG.md` | create | sequential | `orchestrator` | N/A | `agents/orchestrator.md` |
| Z-02 | `docs/sprints/060-core-pipeline/task_scope.md` | create | sequential | `rule_validator` | N/A | `agents/rule_validator.md` |
| Z-03 | `docs/sprints/060-core-pipeline/agent_assignment.md` | create | sequential | `agent_orchestrator` | N/A | `agents/agent_orchestrator.md` |
| Z-07 | `docs/sprints/060-core-pipeline/skill_assignment.md` | create | sequential | `skill_architect` | N/A | `agents/skill_architect.md` |
| Z-05 | `CHANGELOG.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| Z-06 | `docs/roadmaps/core/pipeline/021-030-program-queue.md` | modify | sequential | `orchestrator` | N/A | `agents/orchestrator.md` |
| Q-28 | `scripts/check_fix_reproduces.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| Q-29 | `agents/agent_orchestrator.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| Q-30 | `CHANGELOG.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| Q-31 | `config/blast_radius.json` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| Q-32 | `rules/qa_and_testing.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| Q-33 | `CHANGELOG.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| Q-34 | `scripts/graph_first_guard.py` | create | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| Q-35 | `scripts/check_graph_usage.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| Q-36 | `scripts/install_broker.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| Q-37 | `scripts/install.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| Q-38 | `claude/settings.hooks.json` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| Q-39 | `docs/decisions/ADR-0034-graph-first-guard-hook.md` | create | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| Q-40 | `rules/graphify.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| Q-41 | `docs/guides/GITHUB_BROKER_SETUP_GUIDE.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| Q-45 | `docs/guides/SANDBOX_SETUP_GUIDE.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| Q-46 | `docs/guides/AGENTS_SLASH_COMMANDS_GUIDE.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| Q-42 | `workflows/close_workflow.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| Q-43 | `docs/roadmaps/core/pipeline/021-030-program-queue.md` | modify | sequential | `orchestrator` | N/A | `agents/orchestrator.md` |
| Q-44 | `CHANGELOG.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| Q-47 | `scripts/install.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| Q-48 | `scripts/graph_first_guard.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| Q-49 | `scripts/check_graph_usage.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| Q-51 | `rules/graphify.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| Q-50 | `CHANGELOG.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| Q-52 | `scripts/graph_first_guard.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| Q-53 | `CHANGELOG.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| Z-08 | `docs/roadmaps/core/pipeline/021-030-program-queue.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| Z-09 | `docs/decisions/ADR-0035-broker-workflows-permission.md` | create | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| Z-10 | `docs/guides/GITHUB_BROKER_SETUP_GUIDE.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| Z-11 | `docs/architecture/GITHUB_BROKER_BLUEPRINT.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| Z-12 | `CHANGELOG.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| Z-13 | `scripts/branch_sovereignty.py` | fix | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| Z-14 | `workflows/close_workflow.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| Z-15 | `CHANGELOG.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| Z-16 | `scripts/branch_sovereignty.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| Z-17 | `workflows/close_workflow.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| Z-18 | `CHANGELOG.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| Z-19 | `tests/test_session_protocol.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| Z-20 | `tests/test_branch_sovereignty.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| Z-21 | `.github/workflows/ci.yml` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| Z-22 | `CHANGELOG.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| Z-23 | `scripts/rewrite_host_terms.py` | modify | sequential | `implementer_agent` | N/A | `agents/implementer_agent.md` |
| Z-24 | `CHANGELOG.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| Z-25 | `workflows/deployment_workflow.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| Z-26 | `docs/decisions/ADR-0036-history-rewrite-active-rulesets.md` | create | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| Z-27 | `CHANGELOG.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| Z-28 | `docs/decisions/ADR-0037-broker-tag-creation-ruleset.md` | create | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| Z-29 | `workflows/repository_hardening_workflow.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |
| Z-30 | `CHANGELOG.md` | modify | sequential | `doc_orchestrator` | N/A | `agents/doc_orchestrator.md` |

## Candidates

Decision D17 applied from the plan text (the template gains this table in O-05). Criterion (a): the same operation on the same class of subject appears in >= 3 plan units, or in >= 2 of the previous 5 sprints (`docs/sprints/055…059-core-pipeline/agent_assignment.md`). Criterion (b): the unit's subject is governed by a `rules/` file that the assigned profile in `agents/` does not cite. Decision values: `reuse` (the existing profile already holds the tools and scope; the gap, if any, is text in that profile) or `forge` (an A/B measured >= 30 % fewer `fresh` tokens). O-13 wrote the decision for every candidate from `docs/audits/CAPABILITY_EVALUATION_REPORT-060.md` (RV-37): 7 of 7 are `reuse`, 0 are `forge`, so no profile is authored and every `Destination` stays `N/A`. The `claude/settings.hooks.json` agent candidate is `reuse` of `implementer_agent` and skill candidate C6 in `skill_assignment.md` is `none` (RV-39). Counts below are Grep line counts run over the plan Work rows (`^\| [A-Z]-\d\d \|` + the stated pattern) and over `docs/sprints/055…059-core-pipeline/agent_assignment.md`.

| Candidate | Units | Criterion (a/b) | Evidence | Decision | Reason |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Sandbox/security measurement agent | A-10, A-15, H-01, N-04, T-01, Q-23 | a, b | (a) Work rows whose File matches `(MEASUREMENT\|REMEASUREMENT)\.md` under `docs/sprints/060-…`: 8, re-measured in O-13 (recorded 7); the 8 rows are A-10, A-15, D-15, N-04, Q-23, Q-17, H-01, T-01, of which 6 belong to this class (A-10, A-15, H-01, N-04, T-01, Q-23); Q-17 edits the A-10 report and runs no probe, and D-15 (added after the recorded count) measures a history rewrite and no sandbox boundary, so neither is counted in the class; lines matching `MEASUREMENT\|REMEASUREMENT` in prior assignments, re-measured: 055=4, 057=2, 058=1, 059=29, 056=0 (unchanged). (b) these units are governed by `rules/project_topology.md` (`RA-09`, `RA-19`); `agents/devops_agent.md` cites it but has no `Write`/`Edit`; `agents/implementer_agent.md` cites `rules/project_topology.md` 0 times and `rules/code_craft.md` and `rules/qa_and_testing.md` (Grep `rules/[a-z_]+\.md` over that file: `code_craft.md` x2, `qa_and_testing.md` x1; `qa_and_testing.md` was uncited when this row was written). A/B (`CAPABILITY_EVALUATION_REPORT-060.md` section 4.1): arm A `fresh` tokens A-10 46390, N-04 56482, H-01 83206 (lower bounds, sum 186078); arm B not measurable (no candidate profile exists). Criterion for arm B: the next unit of the class run once under the candidate and once under `implementer_agent`, both subagent transcripts read with `session_cost.measure`; arm B must be <= 0.70 x arm A (130254 over the three arm A units) | `reuse` | Reuse `implementer_agent`: the `forge` rule requires an A/B measuring >= 30 % fewer `fresh` tokens, and the report records arm B as not measurable for this candidate (section 4.1, "Measured result against the threshold: Not evaluable"), so no measured saving exists to justify authoring a profile. `implementer_agent` holds `Bash` and `Write` and its `write_scope` names the sprint-directory `*_MEASUREMENT.md` files. Criterion (b) holds for `rules/project_topology.md`, which the profile does not cite; no `forge` follows because the citation gap is profile text and not a missing tool or scope. |
| `claude/settings.hooks.json` sandbox-config editor | A-05, N-02, Q-21, Q-25, O-11, L-04, L-10, Q-38 (8 units after the KI-060-44 re-plan, D31, which adds Q-38, `implementer_agent`, the host `PreToolUse` entry of the guard; the same `grep -cE` printed 8 in session 132; 7 units, measured by `grep -cE '^\| [A-Z]-[0-9]{2} \| \`claude/settings.hooks.json\`' P` after the KI-060-35 re-plan; Q-21 and Q-25 by KI-060-31, L-10 by KI-060-35, RV-350; M-14 retired by KI-060-29) | a, b | (a) Work rows whose File is `claude/settings.hooks.json`: 8 after the KI-060-44 re-plan (Q-38; RV-493), 7 before; lines naming the file in prior assignments: 055=4, 056=2, 057=2, 058=1, 059=5 (5 of 5 sprints). (b) file content is the `denyRead`/`allowRead`/network regime governed by `rules/project_topology.md`, not cited by `implementer_agent` | `reuse` | Reuse `implementer_agent`. Re-measured in O-13: the (a) count of 7 File-column rows is unchanged (report section 4.1: `grep -cE '^\| [A-Z]-[0-9]{2} \| \`claude/settings.hooks.json\`' P` = 7; rows that name the file anywhere: 12) and the prior-sprint counts 055=4, 056=2, 057=2, 058=1, 059=5 are unchanged. Arm A is not measured (L-04 and O-11 subagent transcripts were not run through `session_cost.measure`; the other five units have no subagent description) and arm B is not measurable (no editor profile exists; criterion: the next unit that edits the file, run once under the candidate and once under `implementer_agent`, `fresh(candidate) <= 0.70 x fresh(implementer_agent)`), so the `forge` condition of >= 30 % fewer `fresh` tokens is not met. Skill candidate C6 in `skill_assignment.md` is `none` (no skill is forged for this file) and this row is `reuse` (no profile is forged for it), so both files assign the edit to the existing `implementer_agent` and forge nothing for `claude/settings.hooks.json` (RV-37, RV-39). |
| ADR author | A-01, R-02, N-01, Q-24, O-01, L-05, L-07, D-16, W-03, T-02, U-04, J-27, Q-39 | a | After the KI-060-44 re-plan (D31), which adds Q-39 (`ADR-0034`, `doc_orchestrator`), the File-column pattern prints 13 (session 132). Work rows whose File matches `docs/decisions/ADR-` (Grep `^\| [A-Z]-\d\d \| \`docs/decisions/ADR-` over the plan): 12, re-measured in O-13 (recorded 11; J-27 is the added row, a modify of `ADR-0009-implementer-role.md` assigned to `doc_orchestrator`); the pattern without the File-column anchor, `^\| [A-Z]-[0-9]{2} \|.*docs/decisions/ADR`, prints 13; lines naming `docs/decisions/ADR-` in prior assignments, re-measured: 059=8, others 0 (1 of 5 sprints) | `reuse` | Reuse `doc_orchestrator`: it already holds `Write`/`Edit` (`tools:` line of `agents/doc_orchestrator.md`), so no tool gap exists, and criterion (a) holds by plan-row count only (12 >= 3) with no A/B measured (report section 4.1, "Other agent candidates": no candidate profile proposed). |
| Documentation author under `rules/documentation_standard.md` | every `doc_orchestrator` row (A-01, A-02, A-09, A-11…A-14, B-03, K-02, Q-11, Q-12, Q-13, Q-16, Q-19, S-20, R-01…R-04, N-01, M-06…M-12, O-01, O-03…O-06, O-10, L-05, L-07, L-09, L-11, C-01, H-02, I-01…I-09, M-17, M-19, M-20, M-21, O-12, Q-01, Q-02, Q-20, Q-24, Q-27, Q-05, D-05, D-07, Q-07, Q-09, Q-10, T-02, T-03, T-04, U-03, U-04, Z-05, S-18, Q-30, Q-39, Q-40, Q-41, Q-45, Q-46, Q-42, Q-44, Q-51, Q-50, Q-53, Z-08, Z-09, Z-10, Z-11, Z-12, Z-14, Z-15, Z-17, Z-18, Z-22, Z-24, Z-25, Z-26, Z-27, Z-28, Z-29, Z-30) | b | `agents/doc_orchestrator.md` cites `rules/documentation_standard.md` (Grep `rules/\|documentation_standard` over that file, re-measured in O-13: 1; it was 0 when this row was written); `rules/documentation_standard.md` governs any document under `docs/` or `rules/`, so criterion (b) no longer holds | `reuse` | Reuse `doc_orchestrator`: the gap was a missing citation, not a missing capability, and M-11 closed it (RV-31; report section 3.2: `grep -c 'rules/documentation_standard' agents/doc_orchestrator.md` = 1). The profile already owns documentation authoring. |
| Agent-profile text editor | A-12, B-04, M-07, M-08, M-09, M-10, M-11, M-20, M-21, O-03, O-04, O-12, Q-07, T-04, J-14, J-15, J-16, J-17, J-18, J-28, J-29, J-30, J-31, J-32, J-33, J-34, J-35, J-36, Q-29 | a | Work rows whose File matches `agents/` (Grep `^\| [A-Z]-\d\d \| \`agents/` over the plan): 29 after the KI-060-42 re-plan (D29), which adds Q-29, `doc_orchestrator`; 28 when re-measured in O-13 (recorded 14; the 14 added rows are J-14..J-18 and J-28..J-36 from the D11 re-plan and the round 91 fixes, all `doc_orchestrator`) | `reuse` | Reuse `doc_orchestrator`: editing profile rules text is documentation authoring (A-12 basis); `agent_orchestrator` has jurisdiction over staffing only and does not author profile content (`restriction`, `agents/agent_orchestrator.md:18`: "Exclusive jurisdiction is agent staffing"; RV-253). |
| Workflow-text editor | A-11, A-14, C-01, M-12, M-17, O-10, Q-01, Q-02, Q-05, Q-27, D-05, D-10, D-14, J-07, J-08, J-09, J-10, J-11, J-12, J-13, Q-42 | a | After the KI-060-44 re-plan (D31), which adds Q-42 (`doc_orchestrator`), the pattern prints 21 (session 132). Work rows whose File matches `workflows/` (Grep `^\| [A-Z]-\d\d \| \`workflows/` over the plan): 20, re-measured in O-13 (recorded 11; the 9 added rows are D-10, D-14 and J-07..J-13, all `doc_orchestrator`) | `reuse` | Reuse `doc_orchestrator`: it holds the tools; no governing `rules/` file is outside its scope beyond the documentation-standard row above. |
| Test-bearing script author | A-03, A-04, A-07, R-05, B-01, N-03, M-01, M-03, M-04, M-15, M-18, Q-21, Q-22, Q-25, Q-26, L-01, L-03, D-01, E-01, P-01, G-01, G-02, O-07, O-08, S-03, S-05, U-01, U-02, V-01, V-02, W-01, W-02, Y-01, Q-28, Q-31, Q-34 | a | After the KI-060-44 re-plan (D31), which adds Q-34 (`implementer_agent`; its row says "test `tests/test_graph_first_guard.py`"), the pattern prints 36 and the class lists 36, 35 of them `implementer_agent` rows (session 132); Q-35, Q-36 and Q-37 also carry a paired test, as do Q-47 and Q-48 (KI-060-46, D32) and Q-52 (KI-060-47, D33), and Q-38 two (`tests/test_template_sandbox.py` and `tests/test_merge_json.py`, KI-060-45, RV-513), but name them as "acompañante `tests/…`", which the pattern does not match, so they are outside the counted class and staffed to `implementer_agent` by `ADR-0009` all the same. After the KI-060-43 re-plan (D30), which adds Q-31 (`implementer_agent`; its row says "test `tests/test_token_saver_auditor.py` como acompañante"), the pattern prints 35 and the class lists 35, 34 of them `implementer_agent` rows. After the KI-060-42 re-plan (D29), which adds Q-28 (`implementer_agent`; its row says "test `tests/test_check_fix_reproduces.py` como acompañante", so it matches the same pattern as R-05), so the pattern prints 34 and the class lists 34, 33 of them `implementer_agent` rows. Re-measured in O-13: `grep -cE '^\| [A-Z]-[0-9]{2} \|.*test \`tests/' P` = 33 (recorded 28; the 5 added rows are V-01, V-02, W-01, W-02 and Y-01 from the KI-060-37 and KI-060-39 re-plans, all `implementer_agent`; S-03 is `skill_architect`, so 32 of the 33 are `implementer_agent` rows); criterion (b) no longer holds, because `agents/implementer_agent.md` now cites `rules/qa_and_testing.md` (Grep `rules/[a-z_]+\.md` over that file: `code_craft.md` x2, `qa_and_testing.md` x1). Earlier count history: Work rows matching `test \`tests/` (Grep `^\| [A-Z]-\d\d \|.*test \`tests/` over the plan, count mode: 25 = the 23 earlier listed minus A-08, closed without change and no longer matching, plus U-01 and U-02, whose rows say "con su test `tests/…`" and so match the same pattern although their operation is `delete`; the class covers delete-with-test because the pattern and the one-unit script-plus-paired-test claim do not depend on the operation, and R-05, whose row says "con su test `tests/test_github_broker.py` como acompañante" and so matches the same pattern) (S-03 is staffed to `skill_architect`, its subject being under `skills/[name]/scripts/`, so 24 of the 25 are `implementer_agent` rows; KI-060-29: M-13 retired, so the class lists 24 and 23 of them are `implementer_agent` rows, RV-276; KI-060-31: Q-21, Q-22, Q-25 and Q-26 match the pattern (Q-21 and Q-25 edit a JSON template with a paired test; Q-26 added by the round 62 fixes), so the pattern prints 28 and the class lists 28, 27 of them `implementer_agent` rows); `rules/qa_and_testing.md` governs tests and was not cited by `agents/implementer_agent.md` when the count history above was written | `reuse` | Reuse `implementer_agent`: `ADR-0009` assigns `scripts/`, `hooks/`, `tests/` to `implementer_agent`; the citation gap was profile text, closed by M-10, which added the `rules/qa_and_testing.md` citation to `agents/implementer_agent.md` (RV-31; report section 3.2 and 4.1). Pairing a test with its script is one unit, so a second profile would split one claim. |

Not candidates (neither criterion met): the graph structural-query skill over M-03 named in O-09 (one unit on that subject, 1 < 3; skills are evaluated in `skill_assignment.md`); `config/` JSON (A-06, B-02: 2 units since D-02 was retired by KI-060-36, under the 3-unit threshold; the class also differs per file and no `rules/` file is uncited); renames I-01…I-09 (one operation, already `doc_orchestrator`, covered by the documentation-author row).

## Disagreements with the plan

S-06..S-17 (re-plan KI-060-22): no disagreement. Every proposed assignee was checked against `agents/skill_architect.md` and `agents/implementer_agent.md` `write_scope`, `scope_boundaries` and `tools:`; the checks that could have changed an assignee (tests under `tests/` in S-12 and S-15, `requirements-skillopt.txt` in S-08, the `devops_agent` install step in S-11, the sprint-directory files S-11 and S-14) are recorded in the Wave S ordering paragraph and each ends with the plan proposal.

No row of Q-05, Q-06 or Q-07 disagrees with the plan proposal (Q-07: `doc_orchestrator` edits `agents/rule_validator.md` on the A-12 and O-12 basis). One residual fact, no disagreement: `doc_orchestrator` held no `Bash` (`tools: Read, Glob, Grep, Write, Edit`) when Q-07 ran, so the Q-07 checks (`pytest tests/test_agent_profile_census.py`, `grep -c` on the `tools:` line) were run by the lead session or `implementer_agent`, which holds `Bash`, and not by the assignee. After M-21 (KI-060-34) `doc_orchestrator` holds `Bash` limited to `python3 scripts/graph_query.py` and `git ls-files` (D20), which still excludes `grep -c`, `pytest` and `make`, so the checks of M-20, M-21 and every later `doc_orchestrator` row stay with the lead session (RV-330). One recorded non-inclusion: Q-06 is not added to the "Test-bearing script author" candidate row. That row's count is the Grep `^\| [A-Z]-\d\d \|.*test \`tests/` over the plan, which returns 25 with Q-06 present (measured), because Q-06 names its test as "test emparejado `tests/test_check_task_scope.py`", the same wording as Q-03, which is also absent from the row. Adding Q-06 would make the listed ids (25) and the Grep-reproducible count (25) diverge (`RA-14`). Q-06 is still `implementer_agent` under `ADR-0009` and its paired test is a companion in the same commit. Q-07 is likewise absent from that row: its text cites `pytest tests/test_agent_profile_census.py` with no backtick after `test `, so it does not match the Grep and the count stays 25.

| Unit | Plan proposal | Assigned | Reason |
| :--- | :--- | :--- | :--- |
| A-10 | `devops_agent` | `implementer_agent` | `devops_agent` holds `Bash` but no `Write`/`Edit` (`agents/devops_agent.md` `write_scope`), so it cannot write the report. `implementer_agent` holds `Bash` and `Write`, so one profile runs M1-M5 and records the output. Steps that need the human (App creation, `install_broker.py`, `claude mcp add`) stay human-run per `A-09`. |
| D-04 | `devops_agent` | `implementer_agent` | Same tool gap. The scan runs `scripts/check_host_terms.py` (authored in D-01 by this profile) over `origin/main`; rewriting history stays a human decision (`KI-059-12`). |
| H-01 | `devops_agent` | `implementer_agent` | Same tool gap. The 055 and 056 matrices are Bash measurements whose result must be written to `SANDBOX_REMEASUREMENT.md`; a runner/writer split would need two assignees on one row. |
| J-01 | `token_economy_agent` | `implementer_agent` | `token_economy_agent` holds `Bash` but no `Write`/`Edit` (`agents/token_economy_agent.md`, `task_scope_model_proposal`), so it cannot create the report. `implementer_agent` runs the byte and token measurements and writes the report. `token_economy_agent` stays accountable for classifying each finding at the Phase 5 plan audit and for `J-NN` rows. |
| B-02 | `token_economy_agent` | `implementer_agent` | `token_economy_agent` owns `config/model_tiers.json` (`tier_ownership`) but has no `Write`/`Edit`; the same profile staffs `config/` JSON in A-06 (D-02 retired by KI-060-36) and `B-01` (its sibling `detect_new_models.py`), per `agents/implementer_agent.md` `scope_boundaries` (changes requested through `implementer_agent`). The value choices come from `token_economy_agent`. |
| B-04 | `agent_orchestrator` | `doc_orchestrator` | `agents/agent_orchestrator.md` line 18 (`restriction`) reads "Exclusive jurisdiction is agent staffing" (RV-249); B-04 is not staffing: it rewrites the `tier_ownership` rules row of `agents/token_economy_agent.md`, which is documentation authoring. The value choices stay with `token_economy_agent`. |
| A-12 | `agent_orchestrator` | `doc_orchestrator` | `agent_orchestrator` has exclusive jurisdiction over agent staffing and does not author profile content (`restriction`, `agents/agent_orchestrator.md:18`: "Exclusive jurisdiction is agent staffing"; RV-253); A-12 rewrites a profile's rules text, which is documentation authoring. `A-12` must also match the `A-11` deployment text. |

Adopted by the plan in ab35aab (no longer a disagreement): O-09 is now proposed as `implementer_agent` after O-12 widens its `write_scope`. `implementer_agent` runs `capability_usage.py` and the A/B `session_cost.py` runs under the sandbox after N-04 (D16, RV-24) and records evidence only; the `forge`/`reuse` decision for each candidate stays with this file and `skill_assignment.md` after O-09 (RV-20). `token_economy_agent` stays accountable for the threshold judgment at the Phase 5 plan audit.

Notes, no change (amendment: O-12, P-01, M-17, M-18 added in ab35aab; A-15, D-05, M-01…M-16 added, Z-04 deleted per D15, A-09 moved before A-04): A-15 is a `modify` of the A-10 report; the push, PR, merge, tag and Release calls of M5 go through the broker MCP tools, which `implementer_agent` (`tools: Read, Glob, Grep, Write, Edit, Bash`) does not list, so the lead session issues those calls and `implementer_agent` records each GitHub ID in the report. M-07…M-11 edit other profiles' rules text, which is documentation authoring (same basis as the A-12 override), so `doc_orchestrator` stays; M-11 edits its own profile and M-10 edits the profile of the Wave M code author, with no concurrent claim on either file. M-14 and D-05 (`claude/settings.hooks.json`, `Makefile`; M-05, `claude/mcp.json`, moved to Sprint 061 by KI-060-33) sit outside the literal `scripts/`, `hooks/`, `tests/` scope on the same code-adjacent basis as A-05; `devops_agent` has no `Write`/`Edit`. M-16, moved to Sprint 061 by KI-060-30 (RV-286), needed `session_cost.py`, run by `implementer_agent` under the sandbox after N-04 (D16, RV-24), which writes the output into the report. Earlier note: A-05, A-06 and D-02 are `config/` or `claude/` files outside the literal `scripts/`, `hooks/`, `tests/` write scope of `implementer_agent`, but they are code-adjacent configuration with no other profile holding `Write` and a code role; the plan proposal stands. `A-06` and `D-02` content is supplied by the human. F-01, F-02 and J-02 stay with `rule_validator` as proposed.
