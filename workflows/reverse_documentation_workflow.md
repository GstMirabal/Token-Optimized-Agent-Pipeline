---
description: "Reverse Documentation Protocol (Keyword: revdoc)"
version: 1.0.0
invoked_by: human:/agents:revdoc
---

# 📐 Workflow: Reverse Documentation

Produce documentation for an existing codebase that is **true**, and provably
so. Runs before any remediation work on a repository the pipeline has not
documented, and before any sprint that will restructure one.

> [!IMPORTANT]
> Reverse engineering produces convincing documentation whether or not it is
> correct — that is its characteristic failure, not an occasional one. Every
> phase below exists because a confident, false document survived the phase
> before it.

## Why this runs first

Documenting after fixing produces text that justifies what was done. Fixing
before documenting means fixing against a model of the system rather than the
system. Both fail quietly.

The order is also load-bearing in a way that is easy to miss: **writing a
contract forces reading each entry point end to end**, and that is where
defects invisible to a module-level reading surface. In the sprint that
produced this workflow, both high-risk findings in a production service came out
of writing its API contract — neither was visible in a blueprint.

## Execution Flow

| Phase | Action | Gate |
| :--- | :--- | :--- |
| **1** | **Graph first.** From the root of the repository being documented: `.agents/venv_skillopt/bin/python -I .agents/scripts/graph_update.py --force` (nucleus: `venv_skillopt/bin/python -I scripts/graph_update.py --force`). | Node count and file coverage recorded. |
| **2 (measure_coverage)** | **Measure coverage.** Every source file present in the graph. | Uncovered files listed and explained, not ignored. |
| **3 (read_existing)** | **Read the existing documentation.** Every file under `docs/`, in full. | — |
| **4 (contrast)** | **Contrast each claim against the graph and the tree.** | Every path, symbol and route the documentation declares is confirmed to exist. |
| **4.5 (c4_layer)** | **C4 layer.** Levels 1-2 always; Level 3 only for the containers the eligibility formula selects (`rules/documentation_standard.md §2.1`). | Every selected container has a Level 3; every manual override cites its ADR. |
| **5 (correct_false)** | **Correct what is false**, in place, saying what it said before. **Stamp the metadata block** (`§4.1`) on every document touched. | — |
| **6 (write_contracts)** | **Write the missing contracts**, one per exposed interface, using the `contract-writer` skill. | Every endpoint and public interface has one. |
| **6.5 (blueprints)** | **Blueprints.** One `[MODULE]_BLUEPRINT.md` per module, from `BLUEPRINT_TEMPLATE.md`, with the metadata block stamped. | `agents.md §0` requires one per module; none may be missing without being named as absent. |
| **6.7 (adr_recovery)** | **ADR recovery.** Identify decisions that meet a trigger in `§3.1` and record one ADR each, with the metadata block stamped. **Rationale that is not evidenced in the code or its history is recorded as `unrecoverable at this audit` — never inferred.** | Every triggering decision has an ADR; every unrecoverable rationale says so. |
| **7 (diataxis)** | **Diátaxis classification.** Reference, Explanation, How-to, Tutorial. | No document does two jobs. |
| **8 (prose_gate)** | **Prose gate.** `vale docs/`. | Zero findings. |
| **9 (coverage_closure)** | **Coverage closure.** Re-run phase 4 against the finished set. | Zero stale references. |
| **9.5 (findings_handoff)** | <a id="findings-handoff"></a>**Findings handoff.** Write everything surfaced that this protocol does not fix to `docs/audits/REVDOC_FINDINGS-[slug].md`, from `AUDIT_REPORT_TEMPLATE.md`. | Every finding has a destination; none live only in the session transcript. |
| **10 (freshness_gate)** | **Freshness gate.** `docs_freshness_check.py . <sprint>` | Exit 0. |

> [!IMPORTANT]
> **Phases 4.5, 6.5, 6.7 and 9.5 were added in Phase 019, and the numbering is deliberately fractional.** Renumbering 1-10 would break every `Phase N` citation in `agents.md`, the README and this repository's own history — the `RA-14` failure mode, committed while fixing an `RA-14` finding.
>
> Until then this protocol produced **none of the three artifacts** `rules/documentation_standard.md` mandates: no C4 at any level, no Blueprints despite `agents.md §0` requiring one per module, and no ADRs despite `§3` defining seven triggers and a format-scaling rule. Worse, **Phase 10 verified metadata that no earlier phase wrote**: `docs_freshness_check.py` parses `Last Audit Sprint`/`Date`/`Commit SHA` (`§4.1`), so the gate ran against documents this very workflow had just created without those fields. Stamping now happens in the phases that touch each document.

## Phase 6.7 (adr_recovery) — Recovering decisions without inventing them

Reverse-documenting a system can recover **that** a decision was made, and often what it cost; it cannot recover why someone chose it, unless the code, the commit history or an existing document says so.

The triggers in `§3.1` are detectable from the code — a god node's blast radius, a security or privacy boundary, a data-loss risk. Detect them, write the ADR, and where the rationale is not evidenced, write `unrecoverable at this audit` in the Decision section rather than a plausible reconstruction.

A guessed rationale is worse than an absent one. An absent one is a gap anybody can see; a guessed one reads as evidence and gets cited as if it were.

## Phase 1 — Graph first, not graph afterwards

The graph is the **input** to reverse engineering, not a check applied to its
output. Writing first and validating later produces a document whose errors you
then go looking for, which is a worse method than not making them.

```bash
# --force is required after a refactor that deleted code
.agents/venv_skillopt/bin/python -I .agents/scripts/graph_update.py --force
# nucleus: venv_skillopt/bin/python -I scripts/graph_update.py --force
```

`graph_update.py` takes no path argument: it rebuilds the graph of the current
directory, so run it from the root of the repository being documented.

## Phase 4 (contrast) — What "contrast" means, concretely

Not reading the document and nodding. Extracting its claims and checking each
one:

```bash
# Every path the documentation declares, and whether it exists
grep -hoE '`[a-zA-Z0-9_/.-]+\.(py|toml|yml|sh|md)`' docs/**/*.md \
  | tr -d '`' | sort -u \
  | while read -r p; do [ -e "$p" ] || echo "STALE: $p"; done
```

Run this **for every path prefix the repository has ever used**, not only the
current one. A restructuring sprint leaves documentation citing the old tree,
and a grep scoped to the new prefix finds nothing wrong.

That is not hypothetical: a repository that moved `backend/apps/users/` to
`users/` shipped a customization guide whose first command was
`python backend/manage.py`. The check that would have caught it was scoped to
`users/` and reported clean.

## Phase 6 (write_contracts) — Contracts are where the defects are

A contract states, per interface: inputs with types and constraints, every
status code, what the caller can and cannot infer, and what the host must
supply. Writing one honestly is impossible without following a request through
to its effect, which is why this phase finds what module-level reading does
not.

Use the `contract-writer` skill (`skills/contract-writer/`) rather than
improvising the shape. It exists for this phase and, until Phase 019, this
workflow did not name it once — the skill was built for the job and left
unwired, which is the pattern `RA-16` now blocks.

Record what is **absent** as explicitly as what is present. A blueprint stating
"no contract exists for this interface at this audit" is doing its job; one
that omits the interface is not.

## Phase 8 (prose_gate) — Run the linter, do not merely configure it

`vale` requires `.vale.ini` and a styles directory. If a repository has the
configuration and no one has ever run the binary, the gate has never gated
anything.

Installing it globally is prohibited (`agents.md §2 no_globals`). Fetch the
binary into a scratch directory instead:

```bash
curl -sL "https://github.com/errata-ai/vale/releases/download/v${V}/vale_${V}_macOS_arm64.tar.gz" \
  | tar xz -C "$SCRATCH"
"$SCRATCH/vale" docs/
```

## What this protocol does not cover

- **Whether the documented behaviour is the wanted behaviour.** This verifies
  that the documentation matches the code. Whether the code should do that is
  the audit's question, and the human's.
- **Runtime behaviour.** A contract derived from reading is a claim about
  reading. `audit_workflow.md` is where claims get executed.

---
*Feeds `audit_workflow.md`: findings surfaced while writing contracts are audit
input, recorded in `docs/audits/REVDOC_FINDINGS-[slug].md` (Phase 9.5) and not
fixed in this phase. Until Phase 019 this line named no destination, so the
handoff had a sender and no address.*
