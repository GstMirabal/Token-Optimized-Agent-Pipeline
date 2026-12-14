---
name: compliance-checker
description: Telemetry skill with two commands: scripts/distill.py counts recurring pipeline errors in memory/telemetry/raw_errors.json and writes memory/telemetry/proposals.md, and scripts/apply_rule_amendments.py appends the promoted clauses of that file to agents.md. It accepts no file argument.
---

# 🛠️ Local Skill: Compliance Checker (v1.0.0)

## Domain
- **Category:** Governance / Quality Assurance / Compliance
- **Origin:** Custom synthesis for automated governance rule auditing.
- **Status:** `ACTIVE_LOCAL`
- **Sovereignty:** `local` (Project-Specific)

## Technical Logic
This skill provides two telemetry commands and nothing else. `scripts/distill.py` counts recurring errors recorded by pipeline hooks; `scripts/apply_rule_amendments.py` appends the clauses promoted by `distill.py` to `agents.md`. Both ignore `argv`: the skill accepts no file and emits no compliance verdict.

## Procedures

### 1. Telemetry Distillation (`scripts/distill.py`)
- **Input**: reads `memory/telemetry/raw_errors.json` at the host root; if the file is absent or empty it prints a message and writes nothing.
- **Output**: counts each (hook, error type) pair and rewrites `memory/telemetry/proposals.md` with a frequency table; a pair seen 5 or more times becomes a promoted clause, a pair seen 3 or 4 times becomes a proposal.

### 2. Pattern Synthesis (`scripts/apply_rule_amendments.py`)
- **Input**: reads the `### Clause RA-NN` blocks of `memory/telemetry/proposals.md`.
- **Output**: appends each clause not already in `agents.md` to the end of `agents.md`, then clears `raw_errors.json` and `proposals.md`. The script asks for no confirmation: run it only after the human has approved the clauses.

### 3. Invocation
- **No file argument**: both scripts ignore `argv`; the skill cannot be pointed at a plan, roadmap, source file or state file.

## Governance Audit
- **Language Guard:** All audit reports and amendment proposals MUST be in Technical English.
