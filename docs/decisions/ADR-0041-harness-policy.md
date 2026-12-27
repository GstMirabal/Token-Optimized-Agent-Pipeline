# 📜 ADR-0041: Harness policy and the version rule for a pinned binary
**Status**: `Accepted`
**Date**: 2026-12-27
**Sprint**: 063
**Owner**: `principal_agent`
**Writer**: `doc_orchestrator`
**Amends**: `ADR-0019` (`docs/decisions/ADR-0019-sandbox-regime.md`) section 2.1 and the section 3.1 rows "Per CLI version" and "Attack validation"; `ADR-0023` (`docs/decisions/ADR-0023-sandbox-boundary-result.md`) section 2.1, status RECORDED; `ADR-0025` (`docs/decisions/ADR-0025-github-app-broker.md`) the scope of its boundary claims, in section 2, the M1 to M4 row that names unit A-10, and the "Key store" option chosen. See section 2.2.
**Triggers**: 3 (`rules/documentation_standard.md §3.1`): the decision sets which layer carries a security claim. Trigger 3 alone requires the MADR (Markdown Architectural Decision Records) sections 4 and 5.

---

## 1. Context

A harness is the third-party tool that runs the agent, such as Claude Code, Codex or Cursor. CLI means command-line interface. KI means Known Issue. CI means continuous integration. MCP means Model Context Protocol.

| Fact | Value | Source |
| :--- | :--- | :--- |
| KI rows of Sprints 055-060 that mention a harness | 53 of 95 (keyword proxy, not a classification), measured 2026-12-15 | `docs/plans/061_PHASE1_DEBATE.md` |
| Distinct CLI versions cited in Sprints 055-060, ADRs and rules | 10 | Same |
| Lines of `rules/project_topology.md`, `ADR-0019` and `ADR-0023` together | 474 | Same |
| Drift instruments | 8, all for Claude Code or Cursor | Same |
| Root cause stated there | The framework certifies the internal behaviour of a third-party product, and each version of it invalidates the certification | Same |
| Size of `agents.md` | 20154 bytes on 2026-12-27 (`wc -c agents.md`); target 20000 | Plan D10 |
| Pinned GitHub MCP server | `v2.3.0` | `config/github_mcp.json` |

Releases of `github/github-mcp-server`, read from the public GitHub API on 2026-12-27. None of the three is a prerelease.

| Release | `published_at` |
| :--- | :--- |
| `v2.3.0` | 2026-11-24T15:31:54Z |
| `v2.4.1` | 2026-12-17T13:32:37Z |
| `v2.4.2` | 2026-12-22T14:34:40Z |

"Plan" in this document is `docs/sprints/063-core-pipeline/IMPLEMENTATION_PLAN.md`.

## 2. Decision

### 2.1 Harness policy

| ID | Decision |
| :--- | :--- |
| U1 | The framework enforces in layers that it controls and that do not change with the harness: git hooks (`commit-msg`, `pre-push`, and `pre-commit`, which `scripts/install.py` also installs), scripts, CI with required checks, GitHub rulesets, limited credentials. Harness controls are additional defence, never the claim |
| U2 | The framework does not certify the vendor's sandbox. Boundary claims about it are removed. What stays is what the framework measures about its own layers. The prohibition of any `sandbox.excludedCommands` entry (`RA-19`) stays, because it is the rule itself (plan D10) |
| U3 | One executable contract per harness: a data file with what the framework needs from it, and one test per contract. Examples of a need: a `PreToolUse` exit `2` blocks; the harness reads `AGENTS.md`; a `deny` removes the tool |
| U4 | Version detection: `session_start` compares the harness version with the last verified one. On a change it runs the contract tests once and opens one KI per broken contract |
| U5 | Changelog watch: a deterministic script reads the changelogs on GitHub (`anthropics/claude-code`, `openai/codex`), filtered by the contract terms. Only matches reach an agent. A changelog source for Cursor is not decided |
| U6 | Native replaces own: each synchronisation asks whether the harness already does something that the framework reimplements, and removes the framework's copy |
| U7 | Nothing specific to one harness stays in the context that is always loaded. `agents.md` is neutral. The detail per harness lives in the renderer and loads on demand |

In Sprint 063, plan D10 reduces the `agents.md` rows `RA-09`, `RA-18` and `RA-19` to the rule and a pointer. The detail that only `agents.md` holds for `RA-09` and `RA-19` moves to `rules/project_topology.md`, which loads on demand. The detail of `RA-18` is already in `workflows/pipeline_workflow.md` Phase 1.

### 2.2 Amendment of ADR-0019, ADR-0023 and ADR-0025

The human decided on 2026-12-27 to amend `ADR-0019` and `ADR-0023`, and later that day `ADR-0025` (finding R2-2 of QA Gate 1), because U2 contradicts the items below. The three stay `Accepted`. Everything not named here is unchanged.

| # | Amended item | New statement |
| :--- | :--- | :--- |
| 1 | `ADR-0019` section 2.1: the boundary claim is PROVISIONAL until attack validation | The framework makes no boundary claim about the vendor's sandbox, provisional or other |
| 2 | `ADR-0019` section 3.1, row "Attack validation" | A recorded result no longer turns into a boundary claim |
| 3 | `ADR-0019` section 3.1, row "Per CLI version" | `make sandbox-probe` is still re-run on every CLI version until U3 and U4 replace it. Its result reports a change of behaviour and certifies nothing |
| 4 | `ADR-0023` section 2.1, status RECORDED: "the boundary claim for that control is the recorded result" | The measured results stay as a dated record of what V-01 (the attack validation run of Sprint 059) found, with their caveats. They support no current boundary claim |
| 5 | `ADR-0025` section 2, the row of unit A-10 and the "Key store" option chosen: boundary claims are limited to the set that `BROKER_MEASUREMENT.md` enumerates | The measurements M1-M5 cover only the paths and probes they enumerate, and support no boundary claim. D1 to D6 of `ADR-0025` are unchanged |

The PROVISIONAL rows of `ADR-0023` follow item 1, because that status refers to `ADR-0019` section 2.1. The OPEN rows stay open. A sentence of `ADR-0019` or `ADR-0023` that repeats an amended item follows the amendment: `ADR-0019` section 3.3, row "The boundary claim stays provisional", and `ADR-0023` section 2.1, "The claim is per row".

### 2.3 Version rule for a pinned binary

| Item | Statement |
| :--- | :--- |
| Rule | Pin the most recent release that is not a prerelease and whose `published_at` is 7 days old or more (plan D9) |
| On 2026-12-27 | `v2.4.1` qualifies. `v2.4.2` qualifies from 2026-12-29T14:34:40Z |
| Check | `scripts/install_github_mcp.py` verifies the pinned checksum |
| Unchanged | The 1 day minimum of `agents.md` section 8 is for `pnpm` packages |

## 3. Consequences

| Decision | Unit or destination | Done-criterion |
| :--- | :--- | :--- |
| U1 | No new unit. It governs where later units place a control | None |
| U2 and U7, only for what touches `agents.md` | P-04 (`rules/project_topology.md`) | `rules/project_topology.md` holds the detail of `RA-09` and `RA-19` that only `agents.md` held |
| U2 and U7, only for what touches `agents.md` | P-05 (`agents.md`) | `wc -c agents.md` gives 20000 or less; `RA-09`, `RA-18` and `RA-19` keep number and pointer |
| U2 and U7, only for what touches `agents.md` | P-06 (`scripts/verify_references.py`) | The script checks the size limit; `python3 scripts/verify_references.py` exits `0` |
| U3, U4, U5, U6 | Not implemented in Sprint 063, because they depend on the analysis of unit A-01. Unit C-01 writes one row for each in the Sprint 064 appendix of `docs/roadmaps/core/pipeline/021-030-program-queue.md` | `rg -c "ADR-0041 U[3-6]" docs/roadmaps/core/pipeline/021-030-program-queue.md` gives `4` |
| Version rule | P-02 (`config/github_mcp.json`) | The pin holds a version that meets section 2.3 and its checksum, subject to the stop conditions below |
| Version rule | P-07, P-08, P-09: documents read the version from `config/github_mcp.json` | `rg -n "v2\.3\.0" docs/architecture docs/guides workflows config` finds nothing; if the pin stays, it finds only the line of `config/github_mcp.json` |
| Amendment | P-01 (this ADR and its companion lines) | `grep -c "Amended by ADR-0041"` gives `3` on `ADR-0019`, `1` on `ADR-0023` and `3` on `ADR-0025` |

| Stop condition of P-02 | Effect | Source |
| :--- | :--- | :--- |
| The checksum does not match, or a listed tool is missing | The pin stays at `v2.3.0` | Plan abort criterion 2 |
| The tool list or `permissions.deny` lets a new write tool through | P-02 stops | Plan row P-02 |

Negative consequences:

| Consequence | Detail |
| :--- | :--- |
| The git hook layer of U1 has open `S0` (highest severity) defects today | `KI-062-39`, `KI-063-3`, `KI-063-4`, `KI-063-5`; destination appendix 066 |
| A local hook can be skipped | `git commit --no-verify` skips `pre-commit` and `commit-msg`; `git push --no-verify` skips `pre-push`. Only CI and rulesets hold on the server side |
| An upstream fix reaches the pin later | At least 7 days after its release |
| No contract test exists until U3 and U4 do | No contract test reports that a harness version changed its behaviour. For the Claude Code sandbox, the existing sandbox probes report it for the cases they run |

## 4. Deciders

| Role | Part | Date |
| :--- | :--- | :--- |
| Human | Approved the plan (commit `575331fb`); decided the amendment of section 2.2 | 2026-12-27 |
| `principal_agent` | Plan | - |
| `doc_orchestrator` | Writer of this ADR | 2026-12-27 |

## 5. Considered Options

| Subject | Option | Pros | Cons |
| :--- | :--- | :--- | :--- |
| Policy | **U1-U7 (chosen)** | Claims rest on layers that the framework controls | The negative consequences of section 3 |
| Policy | Certify the behaviour of each harness version (current practice) | No change to current practice | Rejected on the measurements of section 1 |
| Scope of Sprint 063 | **U2 and U7 for `agents.md`; U3-U6 later (chosen)** | U3-U6 start from the analysis of A-01 | U3-U6 have no implementation yet |
| Scope of Sprint 063 | Implement U3-U6 in this sprint | Contract tests exist sooner | Rejected: they depend on A-01 |
| `RA` (Rule Amendment) rows | **Reduce to rule and pointer (chosen)** | Numbers and citations stay valid | A reader follows the pointer for the detail |
| `RA` rows | Delete the rows | Smaller `agents.md` | Rejected: `RA` numbers are never renumbered (`RA-04`), and documents cite them |
| Contradiction with the two ADRs | **Amend `ADR-0019` and `ADR-0023` (chosen)** | The policy and the ADRs say the same thing | Readers follow more than one document |
| Contradiction with the two ADRs | Narrow U2 to `agents.md` and `rules/` | No ADR is amended | Rejected by the human: the policy and the two ADRs would say different things |
| Version rule | **7 days or more (chosen)** | A release with less than 7 days is not pinned | Fixes arrive later |
| Version rule | Latest release with no wait | Fixes arrive at once | Rejected: a malicious release is usually found in its first days (reason given by the plan, not measured) |

---
*Immutable once Accepted — a changed decision gets a new ADR that supersedes this one, never an in-place edit (`rules/documentation_standard.md §3`). File lives at `docs/decisions/ADR-0041-harness-policy.md`.*
