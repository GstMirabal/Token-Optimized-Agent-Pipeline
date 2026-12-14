# Structural Audit Report: Prose motives in normative documents (Sprint 060, unit J-02)
**Audit ID**: #A060-J02
**Auditor**: rule_validator (measurement and findings only; no gate verdict is emitted by this profile)
**Date**: 2026-12-05

---

## Executive Summary

Scope: the normative documents of the nucleus (`agents.md`, `rules/*.md`, `workflows/*.md`, `agents/*.md`, `commands/*.md`), audited for prose motives under plan decision D11 (`docs/sprints/060-core-pipeline/IMPLEMENTATION_PLAN.md` line 80): measure first, then close each S0-S2 finding with code or deletion. Sibling report: `docs/audits/PROMPT_AUDIT_REPORT-060.md` (J-01, findings PA-01..PA-05, not repeated here).

| Metric | Result | Command |
| :--- | :--- | :--- |
| Bytes of the normative set | 343,518 | section 2 |
| Bytes of lines carrying a history marker (class A, upper bound) | 104,678 (30.5 %) | section 3 |
| Prose motives in `agents.md` (loaded every session) | 0 rationale markers; 2 history-marker lines (706 bytes) that carry binding rules, not removable | section 3 |
| Tokens per file | not measurable (no tokenizer instrument) | section 2 |
| Findings | S0: 0, S1: 0, S2: 1, S3: 8 | section 4 |
| Architectural Purity, Governance Compliance, Unit Coverage scores of the template | not measured | no instrument produces them for prose |

---

## 0. Definition used

"Prose motive" is the Sprint 060 translation of the roadmap item "Audit of prose motives in normative documents" (`docs/roadmaps/core/pipeline/021-030-program-queue.md` line 465: "Sprint 060, human decision 2026-11-09; needs a prior measurement"). That line gives the title only. The decision itself is recorded in two Sprint 059 records:

| Source (file:line) | Text (translated) |
| :--- | :--- |
| `docs/sprints/059-core-pipeline/IMPLEMENTATION_PLAN.md:573` | "Audit of prose motives in normative documents: each motive is verified with an instrument or eliminated" |
| `docs/sprints/059-core-pipeline/SPRINT_LOG.md:68` | Human decisions 2026-11-09: "a claim about system behaviour with no instrument is removed"; "the audit of prose reasons moved to Sprint 060" |

Definition applied, derived from those two records: a **prose motive** is a clause or sentence in a normative document that states why a rule exists or narrates how it came to be (rationale, "stated because", "until Sprint N this said", counts of past incidents, precedent narration) instead of stating what to do, with which command, with which done-criterion. Handling per the decision: the motive has an instrument (a command, script or test that reproduces the claim) or it is eliminated. Two limits taken from the unit brief: a motive that is the only statement of a binding constraint is not removable; a historical text may move to `docs/guides/RULE_PRECEDENTS_GUIDE.md` (`agents.md` line 3: "Rows keep the rule and a pointer; history and precedents: `docs/guides/RULE_PRECEDENTS_GUIDE.md`").

The word "prose motive" appears in no other record: `grep -rn "prose motive" docs rules workflows` printed only the roadmap line, `docs/sprints/060-core-pipeline/skill_assignment.md:238` and `docs/sprints/060-core-pipeline/task_scope.md:365`.

---

## 1. Scope: how the set was derived

| Set | Derivation | Loaded |
| :--- | :--- | :--- |
| `agents.md` | `CLAUDE.md` imports it (PROMPT_AUDIT_REPORT-060 section 1, row 2) | Every session |
| `rules/*.md` (11 files) | `agents.md` section 0 "Rule Contexts" index names the 11 files (`git ls-files rules`, J-01 section 4) | On demand, at the triggers of that index |
| `workflows/*.md` (12 files) | `git ls-files workflows` printed 12 files | On demand: when the matching `/agents:*` command runs |
| `agents/*.md` (14 files) | `git ls-files agents`; the `description:` line of each loads every session (J-01), the body when the agent is dispatched | Description every session; body on dispatch |
| `commands/*.md` (13 files) | J-01 section 1, row 4 | Description every session; body when the command runs |

Excluded, with reason: `docs/` records (history by design: Diataxis "Explanation" and sprint records, `rules/documentation_standard.md` section 1); `skills/*/SKILL.md` (not part of the D11 wording and not loaded every session); `README.md`, `CONTRIBUTING.md` (not normative).

---

## 2. Measurement of the set

### Bytes per file

Command per row: `wc -c <file>`. Group commands: `wc -c agents.md rules/<each of the 11>`, `wc -c workflows/<each of the 12>`, `wc -c agents/*.md`, `wc -c commands/*.md`.

| File | Bytes | Loaded |
| :--- | ---: | :--- |
| `agents.md` | 19,998 | every session |
| `rules/code_craft.md` | 19,646 | on demand |
| `rules/django_backend_standard.md` | 5,611 | on demand |
| `rules/documentation_standard.md` | 14,941 | on demand |
| `rules/frontend_modular_standard.md` | 1,837 | on demand |
| `rules/graphify.md` | 6,365 | on demand |
| `rules/LEGACY_RULE_CONCORDANCE.md` | 3,344 | on demand |
| `rules/loop_governance.md` | 3,345 | on demand |
| `rules/project_topology.md` | 40,613 | on demand |
| `rules/qa_and_testing.md` | 20,328 | on demand |
| `rules/skills_and_integrations.md` | 7,594 | on demand |
| `rules/token_economy.md` | 9,176 | on demand |
| Subtotal `rules/` (11 files) | 132,800 | `wc -c` total line of the 11-file call (152,798 with `agents.md`) |
| `workflows/audit_workflow.md` | 4,008 | on invocation |
| `workflows/close_workflow.md` | 27,023 | on invocation |
| `workflows/deployment_workflow.md` | 22,656 | on invocation |
| `workflows/extract_workflow.md` | 4,636 | on invocation |
| `workflows/pipeline_workflow.md` | 28,755 | on invocation |
| `workflows/reconciliation_workflow.md` | 3,792 | on invocation |
| `workflows/remediation_workflow.md` | 3,915 | on invocation |
| `workflows/repository_hardening_workflow.md` | 11,595 | on invocation |
| `workflows/reverse_documentation_workflow.md` | 8,706 | on invocation |
| `workflows/skill_forge_workflow.md` | 2,835 | on invocation |
| `workflows/standardization_workflow.md` | 10,032 | on invocation |
| `workflows/start_workflow.md` | 11,118 | on invocation |
| Subtotal `workflows/` (12 files) | 139,071 | 89,552 (4 files) + 49,519 (8 files), two `wc -c` calls |
| `agents/*.md` (14 files) | 47,814 | `wc -c agents/*.md` total line; per-file figures as in J-01 section 1 |
| `commands/*.md` (13 files) | 3,835 | `wc -c commands/*.md` total line |
| **Total** | **343,518** | 19,998 + 132,800 + 139,071 + 47,814 + 3,835 |

### Tokens

Not measurable, same criterion as J-01 section 2. Re-checked here: `grep -rln "tiktoken\|count_tokens" scripts requirements-core.txt` printed nothing, and `ls venv_skillopt/lib/python3.13/site-packages` lists no `tiktoken`, no `anthropic` and no `tokenizers` package. No bytes-to-tokens ratio is stated, because none was measured. Criterion that would make it measurable: an instrument that reports the model's own token count for a text (a count-tokens call, or a transcript record that separates the context layers).

---

## 3. Measurement of motives

Motives are prose, so the count depends on judgment. Three reproducible markers were used; each is a command, and each command's output is the list of matched lines. A matched line is counted whole, so the bytes are an **upper bound** (a matched row also holds binding text).

| Class | Marker (regular expression for `grep -E`) | What it finds |
| :--- | :--- | :--- |
| A, history marker | `Sprint [0-9]{3}\|KI-[0-9]\|F-[0-9]{3}\|F-20[0-9]{6}\|R[0-9]{2}-[0-9]\|RV-[0-9]` | A line that cites a sprint, a known issue, a finding or a review id: history or precedent narration, but also binding cross-references |
| B, explanation register | the Vale vocabulary of `rules/documentation_standard.md` line 18 plus `because`: `because\|we decided\|instead of\|alternative\|trade-off\|chose \|to avoid\|to prevent\|to ensure\|deferred\|rather than\|so that\|so as to` (case-insensitive) | Explanation-register wording; most hits are instructions ("instead of X, do Y"), so **class B was counted but not adjudicated line by line** |
| C, explicit motive introducer | `Rationale:\|Stated (here )?(because\|rather)\|which is why\|is why \|This (said\|was a sentence)\|until Sprint\|Until Sprint\|since Sprint\|Before Sprint\|before Sprint` | Sentences whose only function is to explain or narrate; measured on 8 files only (table below) |

Commands: class A and B lines: `grep -c -E "<A>" <files>` and `grep -c -i -E "<B>" <files>` (one call per group). Class A bytes: `grep -h -E "<A>" <file or group> | wc -c`. Class C: `grep -c -E "<C>" <8 files>` and the same with `| wc -c` (18,094 bytes over those 8 files, overlapping class A).

| File or group | Class A lines | Class A bytes (upper bound) | Class B lines |
| :--- | ---: | ---: | ---: |
| `agents.md` | 2 | 706 | 0 |
| `rules/project_topology.md` | 21 | 17,945 | 13 |
| `rules/code_craft.md` | 21 | 6,446 | 8 |
| `rules/qa_and_testing.md` | 10 | 5,818 | 4 |
| other 8 `rules/` files (django 3, documentation 4, frontend 0, graphify 2, LEGACY 2, loop 1, skills 2, token_economy 2 = 16 lines; bytes measured over the 7 files with matches) | 16 | 3,904 | 22 |
| `workflows/deployment_workflow.md` | 9 | 17,294 | 4 |
| `workflows/pipeline_workflow.md` | 7 | 17,664 | 3 |
| `workflows/close_workflow.md` | 7 | 10,249 | 10 |
| `workflows/start_workflow.md` | 5 | 4,782 | 1 |
| other 8 `workflows/` files (audit 1, remediation 1, hardening 2, skill_forge 1, others 0) | 5 | 2,930 (52,919 for 12 files minus 49,989 for the four above) | 14 |
| `agents/*.md` (devops 7, qa 5, agent_orchestrator 3, implementer 3, tester 3, rule_validator 2, token_economy 2, doc_orchestrator 1, principal 1, orchestrator 1, others 0) | 28 | 16,114 | 6 |
| `commands/*.md` (`start.md` 2, others 0) | 2 | 826 | not counted |
| **Total** | **133** | **104,678 (30.5 % of 343,518)** | 85 (without commands) |

The class B counts of the 12 workflows and the 11 rules are the `grep -c` output of the calls named above; the "other" rows sum the files not listed.

Per-session text (what loads without being asked): `agents.md` 706 bytes in 2 rows (`RA-04` "Retired Sprint 046", `agents.md:152`; `RA-09` "`KI-059-21`", `agents.md:157`), both carrying a binding rule (tombstone "never renumbered"; "keychain service and git credential helper stay open"); class B and class C hits in `agents.md`: 0. The 14 agent `description:` lines hold one history pointer, `agents/tester_agent.md:3` "(see F-026-A1)" (`grep -n -E "^description:.*(Sprint [0-9]{3}|KI-[0-9]|F-[0-9]{3}|F-20[0-9]{6})" agents/*.md`), a pointer and not a narrated motive. Conclusion: the per-session load carries no removable prose motive; the motive volume sits in on-demand files.

---

## 4. Structural Findings and Rule Amendments

Severity per `rules/qa_and_testing.md` section 4 (line 82 S2: exact line and the source it contradicts; line 83 S3: style, wording, no proof needed). Before a motive was classified S2, its claim was searched for a source or an instrument: a motive whose claim is recorded in a sprint record is S3 (placement), because the claim can be verified there. Closure rows are proposals for the plan (plan line 278), numbered from J-08 because J-01 proposed J-03..J-07; nothing was edited in the plan or `task_scope.md`. Each row closes by deletion; none rests on a promise. The S3 rows are not required by D11 (it closes S0-S2); they are listed so the human can accept or discard them.

| ID | Sev | File:line | Finding | Proposed closure row |
| :--- | :--- | :--- | :--- | :--- |
| PM-01 | S2 | `rules/project_topology.md:58` | The "Measurement" cell states "In session 110 of Sprint 060, 554 of about 780 manual permission approvals were `bashMiss:too-complex`. The figures come from a one-off script outside the repository and are not reproducible from it." The row itself declares the claim has no instrument. It contradicts `RA-14` (`agents.md:162`: "headline metrics MUST be `grep`-reproducible") and the human decision of `SPRINT_LOG.md` (059) line 68 (a claim with no instrument is removed). The binding content of the row (the PROHIBITED list) does not depend on the figures; the figures stay recorded in `docs/sprints/060-core-pipeline/SPRINT_LOG.md:62` | J-08 `doc_orchestrator`: modify `rules/project_topology.md` line 58, delete the two sentences quoted; done when `grep -c "bashMiss:too-complex" rules/project_topology.md` prints `0`, `grep -c "KI-060-31" rules/project_topology.md` still prints at least `1`, and `make verify` exits 0 (note: the done-criterion of landed unit Q-20 expected `1`; this row supersedes it, Q-20 stays landed) |
| PM-02 | S3 | `agents/qa_agent.md:24`, `agents/tester_agent.md:22` | Both rows carry "(`D12`, Sprint 052 — six gate runs across three sprints put the verdict where the caller never saw it)". The count is recorded in `docs/sprints/052-core-pipeline/IMPLEMENTATION_PLAN.md:71` ("Six runs across three sprints"), which also says the cause "stays unestablished"; no command reproduces it. The binding rule (the final message carries the register) is stated before the parenthesis | J-09 `doc_orchestrator`: delete " — six gate runs across three sprints put the verdict where the caller never saw it" from `agents/qa_agent.md` line 24, keeping "`D12`, Sprint 052"; done when `grep -c "six gate runs" agents/qa_agent.md` prints `0` and `make verify` exits 0. J-10: same edit in `agents/tester_agent.md` line 22, same done-criterion on that file |
| PM-03 | S3 | `rules/code_craft.md:117`, `:138` | Line 117 "The Sprint 053 Wave C baseline of 176 findings was brought to 0 before the gate was wired" and line 138 "the Sprint 050 baseline of 87 non-compliant units out of 1487 ... was brought to 0 by the Wave 6 refactors" narrate a past state; both counts exist only in sprint records (`docs/sprints/053-core-pipeline/` (`PHASE_REGISTER.md`, `SPRINT_LOG.md`, `IMPLEMENTATION_PLAN.md`) and `docs/sprints/052-core-pipeline/` (`SPRINT_LOG.md`, `IMPLEMENTATION_PLAN.md`), by `grep -rln "176 findings\|\b176\b" docs/sprints/053-core-pipeline`, `grep -rln 1487 docs/sprints/050-core-pipeline docs/sprints/052-core-pipeline`). The binding claim of line 138 (`make verify` runs the quality audit) is instrumented by `Makefile:96` (`cd $(AGENTS_DIR) && $(PY) scripts/quality_audit.py .` inside the `verify` recipe that starts at line 73) | J-11 `doc_orchestrator`: modify `rules/code_craft.md`: delete line 117 and cut line 138 after "(Sprint 052 `U66`)"; done when `grep -c "1487" rules/code_craft.md` prints `0`, `grep -c "176 findings" rules/code_craft.md` prints `0`, `grep -c "make quality-audit" rules/code_craft.md` prints at least `1`, and `make verify` exits 0 |
| PM-04 | S3 | `rules/code_craft.md:140`, `:148` | Two bullets "Delivered Sprint 050 (`F-049-7`, Sprint 049 correction; `docs/sprints/050-core-pipeline/IMPLEMENTATION_PLAN.md` `D2`/`D1`)" are provenance only; they state no constraint and no command. The limits they follow (`max_indentation`, `max_lines_per_func`) are stated in the preceding bullets and measured by `scripts/quality_audit.py` | J-12 `doc_orchestrator`: delete `rules/code_craft.md` lines 140 and 148; done when `grep -c "Delivered Sprint 050" rules/code_craft.md` prints `0` and `make verify` exits 0 |
| PM-05 | S3 | `workflows/pipeline_workflow.md:22`, `:23` | Line 22 narrates "This cell said ... until Sprint 041, when a Claude Code session wrote the short shape ... The script is the authority and the prose was corrected to match it"; line 23 ends with "Stated because nothing said otherwise and nothing refused it — a host opened the next sprint branch and began executing ... Sprint 051." The constraints (`MODEL_FROM_SPRINT = 28`, the hard abort for a second sprint) are stated before each narrative and instrumented by `scripts/check_task_scope.py`; the story has a record in sprint 041 and 051 files only | J-13 `doc_orchestrator`: modify `workflows/pipeline_workflow.md`, replace the narrative of line 22 from "This cell said" to "disagreement" with "`scripts/check_task_scope.py` is the authority for the table shape" and delete the sentence from "Stated because" to "Sprint 051." in line 23; done when `grep -c "This cell said" workflows/pipeline_workflow.md` and `grep -c "Stated because nothing said otherwise" workflows/pipeline_workflow.md` both print `0` and `make verify` exits 0 |
| PM-06 | S3 | `workflows/close_workflow.md:28`, `:34`, `:37` | Line 28 holds "Rationale: ... a host ran an entire sprint without Phases 4 and 7 and no gate detected it across twelve commits", "Stated here rather than left to be discovered, because ..." and "This said *host-only* because the nucleus had no `docs/sprints/` hierarchy — it does since Sprint `024`"; line 34 "the Sprint 027 design in the program roadmap did the latter and would have written a false seal"; line 37 "This was a sentence until Sprint 025 ... until Sprint 024 that command was blind". The "twelve commits" count appears in `docs/sprints/023-core-pipeline/PHASE_REGISTER.md` and `024-core-pipeline/PHASE_REGISTER.md` (`grep -rln "twelve commits" docs`), not reproducible by a command. The binding parts ("A phase that left no artifact did not run", "Applies in nucleus mode too", `release` seals and `suspend` ends the session, `submodule_purity.py --ignored`) are stated apart from the narratives | J-14 `doc_orchestrator`: modify `workflows/close_workflow.md`, delete the narrative sentences of lines 28, 34 and 37 quoted, keeping each binding sentence; done when `grep -c "Rationale:" workflows/close_workflow.md`, `grep -c "This was a sentence until Sprint 025" workflows/close_workflow.md` and `grep -c "twelve commits" workflows/close_workflow.md` print `0` and `make verify` exits 0 |
| PM-07 | S3 | `workflows/start_workflow.md:33`, `workflows/deployment_workflow.md:22`, `:29`, `:30`, `:31` | History sentences inside steps: "**Until Sprint 041 branch (b) was unreachable for every target but Cursor**, so `--boot --tool claude-code` refreshed the lock over a checkout with no `.claude/` directory ..." (`start_workflow.md:33`); "Before Sprint 053 (`KI-052-9`) the nucleus had no root path ..." (`deployment_workflow.md:22`); "(Sprint 039)" and "This is the refresh ADR-0002 named" (`:29`); "This is the write-back that never existed before Sprint 050 ..." (`:30`); "Until Sprint 041 this cell was conditioned on ..." and "the Sprint 041 defect reintroduced from the deploy path" (`:31`). The rules (separate invocation, done-criterion) are stated beside them | J-15 `doc_orchestrator`: delete the sentence beginning "**Until Sprint 041 branch (b)" in `workflows/start_workflow.md` line 33; done when `grep -c "Until Sprint 041" workflows/start_workflow.md` prints `0` and `make verify` exits 0. J-16: delete the history sentences of `workflows/deployment_workflow.md` lines 22, 30 and 31 quoted; done when `grep -c "Before Sprint 053" workflows/deployment_workflow.md`, `grep -c "never existed before Sprint 050" workflows/deployment_workflow.md` and `grep -c "Until Sprint 041" workflows/deployment_workflow.md` print `0` and `make verify` exits 0 |
| PM-08 | S3 | `agents/devops_agent.md:23-37` | A 15-line section "Why this profile no longer holds `Write`/`Edit`" (987 bytes, `tail -n +23 agents/devops_agent.md \| head -n 15 \| wc -c`) narrates "Sprint 023 unit `C5` closed `F-086-A1`" and holds a Q-and-A table ("Is `F-086-A1` reopened? No."). The binding constraint is already stated in the row at line 20 (`write_scope`: "Does **not** hold `Write`/`Edit`. Framework-root `scripts/`, `hooks/`, and `tests/` are authored by `implementer_agent` (`ADR-0009`, Sprint 033)") | J-17 `doc_orchestrator`: delete `agents/devops_agent.md` lines 23-37; done when `grep -c "Why this profile no longer holds" agents/devops_agent.md` prints `0`, `grep -c "implementer_agent" agents/devops_agent.md` prints at least `1` and `make verify` exits 0 |
| PM-09 | S3 | `rules/qa_and_testing.md:30`, `:33` and the R-4/R-5/A-1 bullets of section 4 | Motive text beside instrumented rules ("The easy fixture is why the defect survived its own test", "Corollary ...: this is why a gate runs in fresh context"); the instruments exist (`scripts/check_gate_log.py`, `scripts/check_remediation_chain.py`, `audit_plan.py`). The sentences are short, explain a rule that has a check, and removing them loses the reason a reader needs to apply "the case that actually occurs"; recorded as an observation, no row proposed | none (observation; discard with this reason is a human decision) |

### Examined and not removable (binding motive is the only statement of the constraint)

| Text | Why it stays | Command |
| :--- | :--- | :--- |
| `rules/project_topology.md:56` "Vector history ... `Q1`..`Q11`" and the `E13` correction (4,513 bytes in one row) | `RA-19` (1) requires "a measured enumeration of EVERY out-of-sandbox entry point"; this row is that enumeration, so its measured vectors are evidence, not a story. Cells marked "not measured" or "derived" already say so | `tail -n +56 rules/project_topology.md \| head -n 1 \| wc -c` printed `4513` |
| `rules/project_topology.md:44` "`gh` (Go TLS)" row, with the `ADR-0025`/`ADR-0019` supersession and the `KI-059-21/22/24` credential findings | It is the canonical statement of the `gh` condition (the row says so); the `KI` ids are pointers to records, and the supersession is the only place that binds `gh` outside the `ADR-0025` D4 set | `grep -n "Canonical statement of the" rules/project_topology.md` |
| `rules/project_topology.md:9` "51 files on 2026-11-26 at `f6d9ecf`" and its `Makefile` / `check_fix_reproduces.py` / `blast_radius.json` line citations | The count is dated and carries its instrument (`git grep -ln venv_skillopt -- . ':!docs'`); the cited lines still match (`Makefile:26` `PY := ...`, `scripts/check_fix_reproduces.py:251` `venv_python = ...`, `config/blast_radius.json:9` `full_suite_command`, `Makefile:68-72` and `:110-117` the `FILTER_REPO_BIN` text). Today the instrument prints 52 files, which does not falsify a count dated 2026-11-26 | `git grep -ln venv_skillopt -- . ':!docs'`; `Read` of the cited lines |
| `rules/code_craft.md:130` "History: Sprint 050 built and then withdrew a stdlib-only brace scanner" followed by the `Prohibition` at line 131 | Line 131 states the binding prohibition on its own ("a heuristic scanner MUST NOT be credited with a coverage claim ..."), so line 130 is removable in principle; it was not made a finding because `rules/code_craft.md` section 8 declares itself the place of "the history and the precedents moved here in Sprint 059 (D10)" (line 110), a plan decision that this unit does not reverse | `Read rules/code_craft.md offset 108 limit 4` |
| `agents.md:152` `RA-04` "Retired Sprint 046" and `agents.md:157` `RA-09` "`KI-059-21`" | Tombstone of a retired id and the pointer to the open exposure; each is the only statement in `agents.md` of that constraint | `grep -n "RA-04: FULL_DEPLOYMENT\|KI-059-21" agents.md` |

### Not found

| Check | Command | Result |
| :--- | :--- | :--- |
| Motive text in the loaded `agents.md` | `grep -c -i -E "<class B>" agents.md`; `grep -c -E "<class C>" agents.md` | `0` and `0` |
| The list of artifacts of `close_workflow.md:28` agrees with the registry | `grep -n "scope\|required" config/artifact_registry.json` | Five `scope: sprint` rows with `required: true` (`IMPLEMENTATION_PLAN.md`, `SPRINT_LOG.md`, `agent_assignment.md`, `skill_assignment.md`, `task_scope.md`), as the row states |
| The `Makefile` wiring behind `code_craft.md:138` | `grep -n "quality_audit" Makefile` | line 96 inside `verify`, line 184 in the `quality-audit` target |

---

## 5. Not measured, with the reason

| Item | Reason | What would measure it |
| :--- | :--- | :--- |
| Tokens per file and the token cost of the motive text | No tokenizer in the repository or the venv (section 2) | A count-tokens instrument, or a transcript record that separates context layers |
| Motive bytes at sentence level | The classes mark whole lines; separating a motive sentence from the binding sentence of the same row is a judgment, not a command | A sentence-level classifier with a human-labelled set |
| Class B (explanation register) per line | 85 lines counted, none adjudicated; most are instructions ("instead of X, run Y") | A line-by-line review whose result is recorded; none was done in this unit |
| Whether the 133 class A lines are all motive | A cross-reference such as `RA-19` or `ADR-0025` is a binding pointer, and the pattern also matches binding rows that name a sprint id | Same as above |
| `docs/` records, `skills/*/SKILL.md`, `README.md` | Outside the scope derived in section 1 | A second unit with its own scope |

---

## 6. Three-File Skill Standard Verification

Not applicable: this report audits prose, not a skill. No skill directory was created or changed.

---

## 7. Certification

No certification: Double-Gate verdicts are emitted by `qa_agent` and `tester_agent`. This file records measurement and findings only.
*Timestamp: 2026-12-05*
