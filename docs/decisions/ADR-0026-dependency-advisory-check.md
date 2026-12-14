# 📜 ADR-0026: Dependency advisory check (OSV query, CI and boot placement, `api.osv.dev` egress)
**Status**: `Accepted`
**Date**: 2026-11-29
**Sprint**: 060
**Owner**: `principal_agent`
**Writer**: `doc_orchestrator`
**Amends**: `ADR-0024` (`docs/decisions/ADR-0024-sandbox-egress-amendment.md`) on one item only: the row "3. D8" of its section 2.2, by adding the host `api.osv.dev` to `sandbox.network.allowedDomains` of `claude/settings.hooks.json`. ADR-0024 stays `Accepted` and is not edited beyond the line `Amended by ADR-0026` in that row; every part of it not named here is unchanged.
**Amendment**: Amended by ADR-0033 (`docs/decisions/ADR-0033-advisory-source-fallback-and-domain-probe.md`) for the source of the check when OSV is unreachable: the rows "Check" and "Exit codes" of section 2.1, the first row of section 2.2 and the third negative-consequence row of section 3.
**Triggers**: 2, 3, 4 (`rules/documentation_standard.md §3.1`): the exit codes of `scripts/check_dependency_advisories.py`, the CI job and the boot warning are consumed by CI and by hosts (trigger 2); the egress list is a network security boundary (trigger 3); OSV becomes an external dependency of the check (trigger 4). Two or more triggers require the full MADR format of sections 4 and 5 (`rules/documentation_standard.md §3.2`).

---

## 1. Context

Abbreviations: plan = `docs/sprints/060-core-pipeline/IMPLEMENTATION_PLAN.md`; D13 = the decision row of that plan with that id (line 69 of the plan; the plan states it in Spanish and this ADR translates it).

### 1.1 Measured gaps before this decision

All facts are quoted from plan D13; none was re-measured for this ADR.

| Gap | Fact |
| :--- | :--- |
| Agent visibility | The agent does not see the vulnerability alerts: they exist only on GitHub, and `gh` is run by the human |
| Dependabot security updates | `dependabot_security_updates: enabled` was pasted by the human on 2026-11-21, and there were still 0 `dependabot/*` branches |
| Submodule scanning | Dependabot does not scan submodules, so a host does not receive the alert for the nucleus requirements |

### 1.2 Egress under the sandbox

| Item | Fact | Source |
| :--- | :--- | :--- |
| Governing ADR | `ADR-0024` governs the sandbox egress lists. Its row "3. D8" states that `allowedDomains` in the project file is not the egress control, that the user-scope list is, and that "any other domain only after it is measured" stands | `docs/decisions/ADR-0024-sandbox-egress-amendment.md` section 2.2 |
| Project list is not honored under `strictAllowlist` | Under `ADR-0024` section 2.2 row "1. Egress row", the project list skips the approval prompt and is not honored where `strictAllowlist: true` is set at user scope (P-12 of that ADR) | `ADR-0024` section 2.2; `ADR-0028` section 2.4 |
| Entry of this decision | `api.osv.dev` was added to `sandbox.network.allowedDomains` by unit L-04 (commit `ecc424a`), on the human decision of 2026-11-21; the entry is present at line 91 of `claude/settings.hooks.json` (re-read for this ADR) | Plan D13; `claude/settings.hooks.json` |

### 1.3 Measurement after the entry (Session #115, 2026-11-29)

| Item | Fact |
| :--- | :--- |
| Condition | `api.osv.dev` present in the effective `.claude/settings.json` |
| Command | `python3 scripts/check_dependency_advisories.py --check` inside the sandbox |
| Result | Refused: `deny network-outbound api.osv.dev:443 (host is not on the allow list)`; exit `2` |
| Where | Both in a subagent and in the main session |
| Reading | Consistent with the limit of `ADR-0028` section 2.4: a project `allowedDomains` entry is not honored under a user-scope `strictAllowlist`. This ADR does not record which user-scope list was in effect in that session, so the cause is stated as consistent, not proven |

## 2. Decision

Human decision of 2026-11-21 (plan D13, entry of `api.osv.dev`). Dependency advisories are checked without depending on GitHub.

### 2.1 Decision text

| Element | Text |
| :--- | :--- |
| Check | `scripts/check_dependency_advisories.py` queries OSV (`POST https://api.osv.dev/v1/querybatch`) for every exact pin of the nucleus `requirements*.txt` files (unit L-01, commit `83df9d0`) |
| Exit codes | `0`: every pin was queried and none has an advisory. `2`: an advisory exists, the request failed or returned malformed data, a file could not be read, or no pin was found (docstring of the script) |
| CI placement | The job `dependency-advisories` (permissions `contents: read`) of `.github/workflows/ci.yml` runs `python3 scripts/check_dependency_advisories.py --check` on `push` to `main` and `ai-sprint/**`, on `pull_request` targeting `main`, and on a daily `schedule` cron `17 5 * * *` (05:17 UTC; a schedule event runs on the default branch `main`); a non-zero exit fails the job (unit L-02, commit `1919fe0`) |
| Boot placement | The briefing and the boot run the check on the framework root (a host checks the `.agents/` framework pins) with a 60 s timeout (`ADVISORY_CHECK_TIMEOUT_SECONDS`). Exit `0` prints one line `Dependency advisories: none found for the framework pins.`. A non-zero exit, a timeout, a missing script or any exception prints a `Readiness finding (advisory)` line (with up to 5 output lines of the script on a non-zero exit) and does not change the boot exit code (unit L-03, commit `93215b4`, function `_dependency_advisory_notes` of `scripts/session_start.py`) |
| Egress | `api.osv.dev` is on `sandbox.network.allowedDomains` of `claude/settings.hooks.json` (unit L-04, commit `ecc424a`, human decision of 2026-11-21) |

### 2.2 Limit inside a sandbox

| Statement | Basis |
| :--- | :--- |
| Inside a sandbox whose effective list does not include `api.osv.dev` (the Session #115 case), the check exits `2` and the boot warning reports OSV unreachable | Section 1.3 |
| CI runs on unsandboxed GitHub runners, so it is the run that can return `0` | Section 1.3; plan D13 places the check in CI |
| This ADR does not record a measurement of `api.osv.dev` reachability in any sandbox where it is the effective list | Section 1.3 records only the refused case |

## 3. Consequences

Each row names a unit of the plan. This ADR states no unit as done beyond the commits cited in section 2.1.

| Consequence | Unit | Done-criterion |
| :--- | :--- | :--- |
| `scripts/check_dependency_advisories.py` exists with the exit codes of section 2.1 | L-01 (`83df9d0`) | Docstring of the script; `python3 scripts/check_dependency_advisories.py --check; echo $?` prints `2` with `graphifyy==0.8.30` and `0` after unit K-01 (plan D13) |
| CI runs the check on `push` to `main` and `ai-sprint/**`, on pull requests targeting `main` and on a daily cron, fail closed | L-02 (`1919fe0`) | Job `dependency-advisories` in `.github/workflows/ci.yml` runs `--check` with `contents: read`; `schedule` cron `17 5 * * *`; a non-zero exit fails the job |
| The briefing and the boot report the check result in the nucleus and in a host without changing the boot exit code | L-03 (`93215b4`) | `_dependency_advisory_notes` in `scripts/session_start.py` with `ADVISORY_CHECK_TIMEOUT_SECONDS = 60`: exit `0` prints one `Dependency advisories: none found for the framework pins.` line; any other outcome prints a `Readiness finding (advisory)` line |
| `api.osv.dev` is on the egress list of `claude/settings.hooks.json` | L-04 (`ecc424a`) | Entry present at line 91 of the file |

Negative consequences:

| Consequence | Source |
| :--- | :--- |
| Inside a sandbox where `api.osv.dev` is not the effective allowed host, the check exits `2` and the boot reports OSV unreachable; only CI can return `0` | Sections 1.3 and 2.2 |
| The egress list of the nucleus template gains one host; a host whose user-scope list is the effective one needs its human to add the entry | `ADR-0024` section 2.2 row "1. Egress row"; `ADR-0028` section 2.4 |
| The check depends on one external service (OSV); an OSV outage or a malformed answer is exit `2`, never a silent pass | Docstring of the script |
| The check covers exact pins of the nucleus `requirements*.txt` files only (`--root PATH` points it at another tree) | Docstring of the script |

## 4. Deciders

| Role | Who | Part |
| :--- | :--- | :--- |
| Human | The repository owner | The decision of plan D13; the entry of `api.osv.dev` in `allowedDomains` (2026-11-21) |
| `principal_agent` | Owner | Plan D13 |
| `doc_orchestrator` | Writer | This document |

## 5. Considered Options

| Option | Pros | Cons |
| :--- | :--- | :--- |
| **`check_dependency_advisories.py` against OSV, in CI (push to `main` and `ai-sprint/**`, pull requests targeting `main`, daily cron; fail closed) and in the boot (warning), nucleus and host (chosen)** | Does not depend on GitHub or on Dependabot scanning; reaches the session and the hosts | Needs `api.osv.dev` egress; inside a sandbox where it is not the effective allowed host the check exits `2` (section 1.3) |
| CI only | No egress entry | The session and the hosts learn nothing until a new tag (plan D13) |
| Read the alerts through the broker | Uses the GitHub alert data | Does not cover hosts and depends on Dependabot scanning (plan D13) |

---
*Immutable once Accepted — a changed decision gets a new ADR that supersedes this one, never an in-place edit (`rules/documentation_standard.md §3`). File lives at `docs/decisions/ADR-0026-dependency-advisory-check.md`.*
