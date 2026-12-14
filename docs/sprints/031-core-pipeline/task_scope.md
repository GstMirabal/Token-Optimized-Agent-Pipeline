# Task Scope — Sprint 031 (`gate-verdict-classes`)

**Branch**: `ai-sprint/031` · **Base**: `main` at `fdab013` (`v4.13.1`)
**Plan**: `docs/sprints/031-core-pipeline/IMPLEMENTATION_PLAN.md` (committed `8833b6f`)
**Phase**: 4.3 (Rule Audit) — after `agent_assignment.md` (4.1) and
`skill_assignment.md` (4.2).

**Table shape (Work units).** `# | File | Operation | Risk | Assignee | Model | Effort | Status`

**Status legend.** `⏳` pending Phase 6; `✅ <sha>` after execution.

**Mode.** Cursor `delegation_mode: sequential`.

---

## Ownership map (who does what)

| Concern | Decides | Writes the artifact | Source of truth |
| :--- | :--- | :--- | :--- |
| Profile per unit | `agent_orchestrator` | `agent_assignment.md` | Phase 4.1 |
| File lock / risk / status | `rule_validator` | this file (Work tables) | Phase 4.3 |
| Tier escalation + Cursor model/effort | `token_economy_agent` | transcribed here by `rule_validator` | `tier_escalation` + **`make cursor-tiers` run this session** |
| Accept Cursor model into `config/model_tiers.json` | **Human** | `config/model_tiers.json` (separate unit if approved) | Sprint 027 Design §D7 — script proposes only |

---

## Measured Cursor state (this session, 2026-08-25)

```text
make cursor-tiers   # → python3 scripts/audit_cursor_models.py ; echo exit=$?
exit=0
Proposed author (≤1, cold start): grok-4.6 (depth_lever yes)
Proposed mechanical (no depth lever): composer-2.5, gemini-3.1-pro, gemini-3-flash,
  gemini-3.5-flash, gpt-5-mini
Proposed gate: (none) — Design §D7, not proven history
Proposals only — config/model_tiers.json was not modified
```

Config human-accepted Sprint 027 (unchanged by this run): `cursor.mechanical=composer-2.5`,
`cursor.author=grok-4.6` (effort `high`). `cursor.gate.model` stays **`null`**.

## Cursor tier map — **ACCEPTED** (Sprint 027, confirmed by catalogue above)

| Intent (phase) | Claude Code (reference only) | Cursor (accepted) | Effort / depth |
| :--- | :--- | :--- | :--- |
| `mechanical` | `haiku` / `low` | **`composer-2.5`** | **N/A** |
| `author` | `sonnet` / `medium` | **`grok-4.6`** | **`high`** |
| `gate` | `opus` / `high` | **`null` in config** | Operational: log applied model from disk at gate time |

---

## Declared escalations — `token_economy_agent` audit, transcribed per `tier_escalation`

Assignee and jurisdiction unchanged. Each entry is a **model** escalation for one
task (`F-026-A2` / Sprint 026 pattern).

| Unit | Default | Escalation | Justification |
| :--- | :--- | :--- | :--- |
| M1 | mechanical / `composer-2.5` | author / `grok-4.6` / `high` | New governance gate script (`check_gate_log.py`); high blast radius on every Phase 7 / close |

All other mechanical rows stay at `composer-2.5` (medium/low risk). Author-tier
profiles use `grok-4.6` / `high`. Gate-tier rows use log-from-disk / N/A.

---

## Ola 0 — Tests

| # | File | Operation | Risk | Assignee | Model | Effort | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| T1 | `tests/test_check_gate_log.py` | create | medium | `devops_agent` — deviation (tests/) | `composer-2.5` | N/A | ✅ `c415258` |

## Ola 1 — Documents that instruct

| # | File | Operation | Risk | Assignee | Model | Effort | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| R1 | `rules/qa_and_testing.md` | modify | high | `governance_learner` | `grok-4.6` | `high` | ✅ `fb438ed` |
| R2 | `agents/qa_agent.md` | modify | high | `qa_agent` | `grok-4.6` | `high` | ✅ `2a7cc27` |
| R3 | `agents/tester_agent.md` | modify | high | `tester_agent` | `grok-4.6` | `high` | ✅ `1790f1d` |
| R4 | `workflows/pipeline_workflow.md` | modify | high | `governance_learner` | `grok-4.6` | `high` | ✅ `c07e253` |
| R5 | `workflows/remediation_workflow.md` | modify | high | `governance_learner` | `grok-4.6` | `high` | ✅ `8c194e0` |
| R6 | `agents/orchestrator.md` | modify | medium | `orchestrator` | `grok-4.6` | `high` | ✅ `835dd40` |
| R7 | `agents.md` | modify | high | `governance_learner` | `grok-4.6` | `high` | ✅ `fda7da8` |

## Ola 2 — Mechanism

| # | File | Operation | Risk | Assignee | Model | Effort | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| M1 | `scripts/check_gate_log.py` | create | high | `devops_agent` — escalated (mechanical → author; see Declared escalations) | `grok-4.6` | `high` | ✅ `a48beaa` |
| M2 | `Makefile` | modify | medium | `devops_agent` | `composer-2.5` | N/A | ✅ `3672300` |
| M3 | `workflows/close_workflow.md` | modify | high | `governance_learner` | `grok-4.6` | `high` | ✅ `ec3f612` |

## Ola 3 — Documentary (not closeout ledger)

| # | File | Operation | Risk | Assignee | Model | Effort | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| D1 | `docs/decisions/ADR-0008-gate-verdict-classes.md` | create | medium | `doc_orchestrator` | `grok-4.6` | `high` | ✅ `8d1d571` |
| D2 | `docs/guides/MODEL_TIER_TRIAL_GUIDE.md` | modify | medium | `doc_orchestrator` | `grok-4.6` | `high` | ✅ `8c7b542` |
| D3 | `docs/roadmaps/core/pipeline/021-030-program-queue.md` | modify | low | `doc_orchestrator` | `grok-4.6` | `high` | ✅ `9bb97c6` |
