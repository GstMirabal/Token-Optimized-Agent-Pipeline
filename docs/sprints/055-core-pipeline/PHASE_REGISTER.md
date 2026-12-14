# Phase Register — Sprint 055 (`sandbox-restrictions-and-secret-path`)

No `PHASE_REGISTER_TEMPLATE.md` exists in `docs/standards/templates/` — still open as
`KI-052-8`, not invented for this file. Built from `config/artifact_registry.json`
(entry `PHASE_REGISTER.md`: Phase 8, writer `doc_orchestrator`, `required: false`) and
from `SPRINT_LOG.md`, `IMPLEMENTATION_PLAN.md`, `task_scope.md`, `SANDBOX_MEASUREMENT.md`
and `docs/audits/PIPELINE_AUDIT_REPORT-055.md`, following only the section shape of
`docs/sprints/054-core-pipeline/PHASE_REGISTER.md`.
Commit range of the sprint: `f0ecaa1..5fe3cac` (141 commits, branch `ai-sprint/055`) when this
register was written; the close commits that follow it are in `git log 5fe3cac..` on the branch.
The plan was first committed as `6bba377` (`SPRINT_LOG.md`, Phase 3). Written while Phase 8
is in progress, so the Phase 8 row lists only what has been done.

| Phase | Deliverable | Evidence (path / SHA) | Verdict / Status | Deviations |
| :--- | :--- | :--- | :--- | :--- |
| 1 · Planning | `IMPLEMENTATION_PLAN.md` (19 units `U01`..`U19`, decisions `D1`..`D9`) | `docs/sprints/055-core-pipeline/IMPLEMENTATION_PLAN.md`, committed `6bba377` before Phase 5; `audit_plan.py` exit `0`; base `f0ecaa1` with `make verify` exit `0`; scope: `F-115-N2` rows `S-1`..`S-8`, Chromium, graphify API key, `RA-09` secret path moved to `scripts/with_env.py` | Complete | `D1` named a human-launched interactive session; an agent Bash tool has no TTY and the human's attempt failed with `Input must be provided either through stdin or as a prompt argument when using --print`. U01 ran in headless `claude -p --settings <overlay>` sessions instead (`SANDBOX_MEASUREMENT.md` §1.1). Planning session reached session-cost ratio 5.0, so execution dispatched every unit to a subagent |
| 2 · Environment Readiness | none (precondition) | No dedicated `devops_agent` entry in `SPRINT_LOG.md`; evidenced by `make verify` exit `0` at `f0ecaa1` (Intelligence State) and by Phase 6 and 7 | Satisfied | No explicit Phase 2 line in `SPRINT_LOG.md` |
| 3 · Roadmap Drafting | `SPRINT_LOG.md` + branch `ai-sprint/055` | Branch `ai-sprint/055` cut from `main` (`RA-12`); anchor opened; plan committed `6bba377` | Complete | None recorded |
| 4.1 · Agent Assignment | `agent_assignment.md` | `docs/sprints/055-core-pipeline/agent_assignment.md`; `check_forge_ladder.py` exit `0`; added in `c14eb67` | Complete | None recorded |
| 4.2 · Skill Assignment | `skill_assignment.md` | `docs/sprints/055-core-pipeline/skill_assignment.md`; added in `c14eb67` | Complete | `U12` (`skills/graphify/SKILL.md`) omitted: judged vendored (bulk import `1d3e22d`, upstream sponsor line 747; `rules/skills_and_integrations.md §3`); the 7-key correction moved to `U11` |
| 4.3 · Rule Audit | `task_scope.md` | `docs/sprints/055-core-pipeline/task_scope.md`; `check_task_scope.py` exit `0`; amendment units `U22`..`U45` appended (24 rows) | Compliant | `U20` added: Phase 4.3 found `agents/devops_agent.md:16` still prescribing environment exports (`RA-14`). Escalation of `U02`, `U07`, `U13` to effort `high` declared as a Phase 4.3 proposal, not a `token_economy_agent` verdict |
| 5 · Approval Gate | none (human authorization) | Approved by GstMirabal on 2026-10-07 against plan commit `c14eb67` (Approval table) | `APPROVED` — `triple_lock` lock 1 | Single attended invocation. Later human decisions on five amendments (see Human decisions) |
| 6 · Execution | Atomic commits on `ai-sprint/055` | Measurement `ad03c2f` (U01). Wrapper and template: `004e6bd`, `7e4f245`, `6b66e3e`, `12e49b8`, `26b5903`, `62c4028`. Docs: `b78e9ef`, `a8ae5c9`, `b7fa8c1`, `264541b`, `3ab4234`, `092a67e`, `efc9cb7`, `b565abe`, `f2e6c22`, `dce20df` (`F-115-N2` closed), `eee45c8`. Gate 1 round 1 remediation `66328d7`, `db481bb`, `60ca895`, `3510677`, `d6fda06` (U22), docs `499a2a5`..`4098231`. Amendment 1: `9c939fe`, `8fdc0b6`, `c0b4d1b`, `2a4f921`, `bd3667e`, `58d7ed9`, then `U29` `ee6af35`..`f0358af`. Amendment 2: `a2c0ecc`, `0291e00`, `7ba9f68`, `903e6a2`, `2cca8b1`, then `U35` `7da227a`..`2274204`. Amendment 3: `2f395b7`, `0e95bc0`, `5019f89`, `2c6d057`, `98fa54b`, `78e4520`, `9449021`, `1cf5fb8`, `813cccb`, `ccc6b6b`. Amendment 3a: `071be43`, `6a25b3e`, `2871462`, `3eb05b3`, `be7128a`, `6554c66`, `b1629b8`, `78e6269`, `35f97d9`. Amendment 3b: `4c96ae5`, `5949634`, `2620d11`, `3ee77f0`, `7188fbb`, `b3f65d2`, `b99ab84`, `9a8eda0`, `aff8510`, `c2dd160`, `f15bf7b`, `c8109b8`. Outcome: `make verify` exit `0` (1081 passed) at the last gated head | Complete | See Deviations list below the table |
| 7 · Quality Gate | Eight rows in `SPRINT_LOG.md` (`Gate \| Round \| Verdict \| Class \| Notes`) | See Gate history below | QA Gate 1 `REJECTED` rounds 1-6 (classes: `charter` x5, `instructing` x1), then `RECORD` (`testifying`) at round 7; Tester Gate 2 `RECORD` (`testifying`) at round 1 | Fourth consecutive `REJECTED` triggered `remediation_workflow.md` (negative KI `RA-19`, `4bce799`); round 5 was treated as the first gate on the Amendment 3 scope (remediation not re-run, human decision); round 6 carried the second `remediation-regression` label of the sprint, so the block was stopped and re-planned (`rules/qa_and_testing.md` §4, Amendment 3b) |
| 8 · Sprint Closeout | `PHASE_REGISTER.md` (this file), `CHANGELOG.md` `[Unreleased]` (`eee45c8`, extended through `U45` `c8109b8`) | `close_workflow.md` so far: `docs_freshness_check` structural-delta BLOCK (053→055 `node_delta` 8883 > p90 5864) resolved via `docs/audits/PIPELINE_AUDIT_REPORT-055.md` (`94f6f82`); `graph_stats.json` 13240/18156/1059 (`cac0910`); model ledger regenerated (`3392999`); `readme_counts` exit `0`; `repo_docs_check` — `CONTRIBUTING.md`, `SECURITY.md`, `CODE_OF_CONDUCT.md` present and not invalidated, `NOTICE.md` applies (vendored skills) and unchanged; `rules_optimization` skipped: skillopt stack absent; extract candidates human-confirmed at Phase 2.5 and routed `KI-055-1`..`KI-055-7` (`ddf5f10`), `memory_index.json` `F-20261011-S551` (`5fe3cac`); Phase 2.6 `check_task_scope` 0, `check_gate_log` 0; `current_sprint.last_audit_sprint` advanced `53` → `55` in the local anchor (gitignored); `memory_wipe`, platform recheck, release, push and deployment follow | In progress | None recorded yet |

### Deviations (Phase 6 and amendments)

| ID | Deviation | Human decision / record |
| :--- | :--- | :--- |
| D1 | Headless measurement instead of a human-run interactive session (see Phase 1). Control runs `SBX0`/`SBX1` record that the sandbox was active; a relative `denyRead` in a `--settings` file resolved against that file's directory and left `.env` readable until the run was repeated with absolute paths; `sandbox.network.allowMachLookup: true` on CLI 2.1.119 silently disabled the whole sandbox, so `D6` resolved to Branch B (human-run browser verification) | `SANDBOX_MEASUREMENT.md` §1.1-§1.4, §4 |
| U04 | Omitted: `D4` revised after a sandboxed measurement — `./.env.*` stays in `denyRead` and a narrower `allowRead` reopens `.env.example`/`.env.sample`/`.env.template`, so no template value retires and no merge-prune is needed | `SPRINT_LOG.md` Sprint Progression |
| U12 | Omitted (vendored file, see Phase 4.2) | `SPRINT_LOG.md` |
| U17 | No change needed: the `Rule 66` concordance row stays accurate after `U13` | `SPRINT_LOG.md` |
| U20, U21, U22 | Added after approval: `U20` by Phase 4.3, `U21` because the new script and registry drifted the README At a Glance counts (`make verify` exit `2`; `f2e6c22`), `U22` (`RETIRED_VALUES` pruned inside `merge()`, `d6fda06`) by the human on 2026-10-07; `U22` deviates from the `prune_deprecated_hooks` idiom, which is called separately from `main()` | `SPRINT_LOG.md` resume pointer |
| Amendment 1 (`U23`..`U29`) | Plan *Enmienda* after Gate 1 round 2: absolute rendered exclusions (`D2-R`), `D2-N`, `D3-R`, `D10`, `D11`; Abort criterion 3 added | Approved by GstMirabal 2026-10-10, plan commit `be862ee`, approval `52edbc9` |
| Amendment 1 execution deviations (recorded at `U23`) | `D2-N` is moot: `install_nucleus_bridge` merges no sandbox template (`nucleus_neutrality`), so `U23` renders in host mode only. `D2-R` denies `.agents/{scripts,config,venv_skillopt}` instead of all of `.agents`, because the boot writes `.agents/.bridge_*.lock` from inside the sandbox; `SANDBOX_MEASUREMENT.md` §8 `R5` shows the subdirectory denies still block renaming `.agents` | `SPRINT_LOG.md`; `SANDBOX_MEASUREMENT.md` §7, §8 |
| `R2-6` | `db481bb` trailer names `ae60ad6` as the failing parent; the real parent is `66328d7`; history not rewritten | `SPRINT_LOG.md` |
| Amendment 2 (`U30`..`U35`) | Plan *Enmienda 2* after round 3: no `sandbox.excludedCommands` at all (`D12`, the Abort criterion 3 fallback), write-denies for hook trees (`D13`); `D2-N`, `D2-R`, `D10` withdrawn | Approved by GstMirabal 2026-10-10, plan commit `9dfc69a`, approval `6d30338` |
| Amendment 3 (`U36`..`U41`) | Plan *Enmienda 3* after the remediation lock: scope cut, no secret boundary claimed for the sandboxed agent (`D14`), `Q1`-`Q5`, `Q7`, `Q11` routed as `F-055-N1` (`D15`), `Makefile` comment (`D16`) | Option 1 chosen by GstMirabal 2026-10-11, plan commit `19d5809` |
| Amendment 3a (`U42`, `U43`) | `D17` no prescribed git pre-check, `D18` G5-2/R5-1/R5-2/R5-4; Verification grep narrowed in `df4c7ab` and dry-run before the units ran | Chosen by GstMirabal 2026-10-11, plan commit `d6ba2fa` |
| Amendment 3b (`U44`, `U45`) | `D19` one canonical warning and zero procedures, `D20` `with_env.py` covers only its three graphify names, `D21` round 6 records | Chosen by GstMirabal 2026-10-11, plan commit `023e33d` |
| Residue routed | `Q8`, `Q9` (= `N6`), `Q10`, `R5-4`, `R7-4`, `R7-5`, `T2-1` routed to Sprint 056; `F-055-N1` open | `KI-055-1`..`KI-055-7` below |

## Gate history (Phase 7)

| Gate | Round | Verdict | Class | Range | Evidence | What the round changed |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| QA Agent (Gate 1) | 1 | `REJECTED` | `charter` | `f0ecaa1..12af1b6` (last commit before the round 1 transcription `ae60ad6`) | `check_fix_reproduces` 0 (3 `fix(` OK), ruff 0, quality-audit 0, `make verify` 0. Blockers F1-F8, record F9 | `66328d7`, `db481bb`, `60ca895`, `3510677`; docs `499a2a5`..`4098231`; plan `D4`/`T1`/`T5`/row 3 amended (F7); `U22` `d6fda06` |
| QA Agent (Gate 1) | 2 | `REJECTED` | `charter` | `f0ecaa1..e079c24` | 5 `fix(` OK, `make verify` 0 (1047 passed). Blockers R2-1..R2-3 (`R2-3` carries `remediation-regression`), record R2-4..R2-9 | Amendment 1 (`U23`..`U29`) |
| QA Agent (Gate 1) | 3 | `REJECTED` | `charter` | `f0ecaa1..30eb6b2` | 8 `fix(` OK, `make verify` 0 (1073 passed), CHANGELOG 50/50 SHAs. Blockers N1-N5 measured on CLI 2.1.119; record N6, N7 | Amendment 2 (`U30`..`U35`) |
| QA Agent (Gate 1) | 4 | `REJECTED` | `charter` | `f0ecaa1..9b13dd7` | 10 `fix(` OK, `make verify` 0 (1081 passed), CHANGELOG 62/62. Blockers Q1-Q6, `N3` open, `N5` reopened. Fourth consecutive `REJECTED`: `RA-01` / `remediation_workflow.md` Phase 0 | Remediation run 2026-10-10 (Phases 1-3; negative KI `RA-19` `4bce799`; session locked); human option 1 on 2026-10-11 produced Amendment 3 |
| QA Agent (Gate 1) | 5 | `REJECTED` | `charter` | `f0ecaa1..8751898` | `make verify` 0 (1081 passed), CHANGELOG 73/73. Blockers G5-1 (`instructing`), G5-2 (`charter`); record R5-1..R5-5 | Amendment 3a (`U42`, `U43`); remediation not re-run (human decision) |
| QA Agent (Gate 1) | 6 | `REJECTED` | `instructing` | `f0ecaa1..d7fa890` | `make verify` 0 (1081 passed), CHANGELOG 81/81. Blockers H1 (second `remediation-regression`), H2; record R6-1..R6-8 | Block stopped and re-planned: Amendment 3b (`U44`, `U45`) |
| QA Agent (Gate 1) | 7 | `RECORD` | `testifying` | `f0ecaa1..d8e6046` | 10 `fix(` OK (3 JSON-only with manual `Repro`), `make verify` 0 (1081 passed), CHANGELOG 92/92. Record R7-1..R7-5 | `R7-1`..`R7-3` fixed in sprint artifacts after the verdict; `R7-4`, `R7-5` routed to Sprint 056 |
| Tester Agent (Gate 2) | 1 | `RECORD` | `testifying` | `f0ecaa1..0e7e4c2` | pytest 1081 passed / 0 failed / 0 skipped, `make verify` 0, seven sprint test files 99 passed; hands-on fixture checks of `with_env.py`, `merge()` and `prune_rendered_exclusions`. Record `T2-1` | `T2-1` routed to Sprint 056 (`KI-055-3`) |

## Human decisions

| Date | Decision | Where recorded |
| :--- | :--- | :--- |
| 2026-10-07 | Approval of the plan at commit `c14eb67`; wrapper `scripts/with_env.py` as the sanctioned secret path (`D2`); `U22` added | Approval table; `SPRINT_LOG.md` |
| 2026-10-10 | Gate 1 round 2: absolute rendered paths (`D2-R`, `D2-N`), remove `gh pr create *` and `gh release create *` (`D10`), allowlist nucleus-only (`D3-R`) | Amendment 1; `be862ee`, `52edbc9` |
| 2026-10-10 | Gate 1 round 3: no `excludedCommands` at all (`D12`); fix hook trees in this sprint (`D13`) | Amendment 2; `9dfc69a`, `6d30338` |
| 2026-10-11 | After the remediation lock: option 1, scope cut and close (`D14`..`D16`) | Amendment 3; `19d5809` |
| 2026-10-11 | Gate 1 round 5 treated as first gate on the Amendment 3 scope; no git pre-check prescribed (`D17`) | Amendment 3a; `d6ba2fa` |
| 2026-10-11 | Gate 1 round 6: one canonical warning, zero procedures (`D19`..`D21`) | Amendment 3b; `023e33d` |
| 2026-10-11 | Phase 2.5 extract candidates confirmed and routed | `ddf5f10`, `5fe3cac` |

## Known items opened (extract candidates)

All seven are transcribed in `docs/roadmaps/core/pipeline/021-030-program-queue.md`
(commit `ddf5f10`), each routed to Sprint 056.

| KI | Finding | `routing_class` | Opened by |
| :--- | :--- | :--- | :--- |
| `KI-055-1` | `F-055-N1`: unsandboxed execution entry points stay agent-writable (`Q1`-`Q5`, `Q7`, `Q11`); deliverable is the `RA-19` enumeration | `nucleus` | QA Gate 1 round 4 |
| `KI-055-2` | `Q8`: `install.py` keeps host-added `sandbox.excludedCommands` silently | `nucleus` | QA Gate 1 round 4 |
| `KI-055-3` | `prune_rendered_exclusions` residue: `Q9`, `Q10`, `T2-1` | `nucleus` | QA Gate 1 rounds 3-4 (`N6`, `Q10`), Tester Gate 2 round 1 (`T2-1`) |
| `KI-055-4` | `R5-4`: `branch_sovereignty.py`, `ci_gate.py`, `session_probe.py` call `gh` from agent-driven steps | `nucleus` | QA Gate 1 round 5 |
| `KI-055-5` | Documentation residue `R7-4`, `R7-5`, `PIPELINE_AUDIT_REPORT-055.md` F1-F4 | `nucleus` | QA Gate 1 round 7, close audit |
| `KI-055-6` | `RA-19` amendment proposal: extend the ban to prescribed safety procedures without the enumeration | `nucleus` | QA Gate 1 round 5 |
| `KI-055-7` | `current_sprint.last_audit_sprint` is written by no script | `nucleus` | `PIPELINE_AUDIT_REPORT-055.md` F5 |

Heuristic harvest without a KI (`SPRINT_LOG.md` table): two pre-existing mechanisms load
`.env` directly, bypassing `scripts/with_env.py` (`mcp_servers/github_mcp/scripts/check_health.sh:14`,
`skills/skillopt/scripts/train_runner.py:23`), left human-run and out of scope; an
`excludedCommands` pattern covering a working-tree script lets the agent rewrite the script and
run it unsandboxed.
