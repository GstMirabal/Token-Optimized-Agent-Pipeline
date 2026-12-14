# 📜 ADR-0033: Advisory source fallback, CA source and boot domain probe (GitHub advisory database, `certifi`, refused-domain advisory)
**Status**: `Accepted`
**Date**: 2026-12-05
**Sprint**: 060
**Owner**: `principal_agent`
**Writer**: `doc_orchestrator`
**Amends**: `ADR-0026` (`docs/decisions/ADR-0026-dependency-advisory-check.md`) on three items only: the rows "Check" and "Exit codes" of its section 2.1 (the request failure of OSV is no longer exit `2` when the GitHub fallback answers), the first row of its section 2.2 (the check exits `2` inside a sandbox that refuses `api.osv.dev`), and the third negative-consequence row of its section 3 (an OSV outage is exit `2`). ADR-0026 stays `Accepted` and is not edited beyond the line `Amended by ADR-0033` in its header; every part of it not named here is unchanged.
**Triggers**: 2, 3, 4 (`rules/documentation_standard.md §3.1`): the output lines (`ca:`, `source:`), the exit codes of `scripts/check_dependency_advisories.py` and the boot advisory lines are consumed by CI and by hosts (trigger 2); the TLS trust anchors of the check and the sandbox egress refusal are security boundaries (trigger 3); the GitHub advisory API becomes a second external dependency of the check (trigger 4). Two or more triggers require the full MADR format of sections 4 and 5 (`rules/documentation_standard.md §3.2`).

---

## 1. Context

Abbreviations: plan = `docs/sprints/060-core-pipeline/IMPLEMENTATION_PLAN.md`; log = `docs/sprints/060-core-pipeline/SPRINT_LOG.md`; D25, D27 and D28 = the decision rows of the plan with that id (the plan states them in Spanish and this ADR translates them); KI-060-37, KI-060-39 and KI-060-40 = the rows of the log with that id. The measurements below are quoted from those rows; none was re-measured for this ADR.

### 1.1 Measured before the decision (Session #119, 2026-11-30, sandboxed Bash tool)

| Item | Fact | Source |
| :--- | :--- | :--- |
| Reachability | `curl` to `pypi.org` returned HTTP `200`; `curl` to `skills.sh` and to `api.osv.dev` was refused (`host is not on the allow list`), although `.claude/settings.json` lists all three | D25; log KI-060-37 |
| User-scope list | `~/.claude/settings.json` defines its own `sandbox.network.allowedDomains` (`api.github.com`, `files.pythonhosted.org`, `github.com`, `pypi.org`, `registry.npmjs.org`) with neither refused domain. Every reachable domain is in the user-scope list and every refused one is only in the project list | log KI-060-37 |
| Precedence | Precedence between the project list and the user-scope list is not measured with a control | D25; log KI-060-37 |
| PyPI advisory field | The field `vulnerabilities` of `https://pypi.org/pypi/graphifyy/0.8.30/json` is `[]` while the pin has a published advisory | D25 |
| GitHub advisory API | `GET https://api.github.com/advisories?ecosystem=pip&per_page=100&affects=graphifyy@0.8.30`, unauthenticated, returns `GHSA-pcc4-rvhr-2pr8` (range `>= 0.7.2, < 0.9.70`); with `affects=graphifyy@0.9.70` it returns 0 advisories; with `affects=graphifyy@0.8.30,requests@2.0.0` it returns the advisories of both packages in one request; the header `x-ratelimit-limit` is `60` | D25 |
| Spelling | `affects` distinguishes case and GitHub records different advisories per spelling: `PyYAML@5.3` returns `GHSA-8q59-q68h-6hv4`, `pyyaml@5.3` returns `GHSA-6757-jp84-gxfx` | D25 (RV-436) |

### 1.2 Measured after the fallback landed (Session #120, 2026-12-05)

| Item | Fact | Source |
| :--- | :--- | :--- |
| Fallback blocked by TLS | After W-01 (`a93b26a`) `python3 scripts/check_dependency_advisories.py` exits `2` with OSV refused by the proxy (`403`) and the GitHub fallback failing with `CERTIFICATE_VERIFY_FAILED` | D27; log KI-060-39 |
| Not GitHub-specific | `urllib` against `https://pypi.org/simple/` fails the same way; `curl` to `https://api.github.com/advisories?per_page=1` returns HTTP `200` | D27 |
| Cause | `ssl.get_default_verify_paths()` gives `cafile=None` and the `etc/openssl/` directory of the python.org 3.13 framework build is empty | D27 |
| Control | With `SSL_CERT_FILE` set to the `cacert.pem` of `certifi` in `venv_skillopt` (`certifi==2026.10.23`, `requirements-skillopt.txt:236`) the fallback answers (2 requests, 100 and 54 entries) | D27; log KI-060-39 |
| First advisories named | The fallback named 30 advisories for `filelock==4.2.10` (`GHSA-jcqr-c9r9-vgjh`, range `< 4.3.0`, first patched `4.3.0`); Y-02 (`f316c8d`) moved the pin to `filelock==4.3.0` and the check then exited `0` (`[OK] 149 pins, no advisory`, source GitHub advisories only, OSV refused) | D28; log KI-060-40 |

## 2. Decision

Human decisions of 2026-11-30 (D25: options 2a and 2b, without the human precedence control 2c) and 2026-12-05 (D27).

### 2.1 Advisory source (D25 a, W-01 `a93b26a`)

| Element | Text |
| :--- | :--- |
| Order | `scripts/check_dependency_advisories.py` queries OSV first. When the OSV request fails by network (not a malformed answer) it queries the GitHub advisory database, `GET https://api.github.com/advisories`, unauthenticated |
| Batching | All pins in batches of 100 `affects` entries per request (comma-separated; further pages by the `Link` header); two versions of the same package are never in one request (RV-441); 10 s per request and 25 s in total (RV-444) |
| Spelling | Each pin is sent with its own spelling and with its PEP 503 normalized name, because `affects` is case-sensitive (section 1.1, RV-436) |
| Source line | Every run prints the source used, also when no advisory exists |
| Exit codes | Exit `2` with an advisory, with both sources failing, with a malformed answer, with a GitHub rate limit, at the 25 s deadline, with an unreadable file or with zero pins. Exit `0` only when every pin was queried and none has an advisory (module docstring of the script) |
| Coverage | GitHub's coverage against OSV is not measured (it is not measurable while OSV is refused: D25, RV-437). OSV stays the reference source: the CI job `dependency-advisories` of `ADR-0026` is unchanged and keeps querying OSV |

### 2.2 CA source (D27 and Y-01 `5f0ab20`)

The first output line of every run, before any request, is `ca: <source>`.

| Source | Chosen when (checked in this order) | Effect |
| :--- | :--- | :--- |
| `env` | `SSL_CERT_FILE` or `SSL_CERT_DIR` is set | OpenSSL reads them; the TLS context is unchanged |
| `system` | The default `cafile` exists, or the default `capath` has entries | urllib's default verifying context |
| `certifi` | Neither of the above holds and `certifi` imports | The context is built with `ssl.create_default_context(cafile=certifi.where())` |
| `none` | No store exists and `certifi` does not import | A TLS failure then names the missing store and the two exits (`SSL_CERT_FILE` or install `certifi`) |

Verification is never disabled. `certifi` is optional: the script stays runnable without it and imports it only when no store exists. Measured at Y-01 (session 120): without `SSL_CERT_FILE` the first line was `ca: certifi`, exit `2`, `source: github-advisories`, `github requests: 2 (entries per request: 100, 54)`; the control with `SSL_CERT_FILE` printed `ca: env`; pytest 31 passed. The `ca: none` branch on a real TLS failure is covered only by a simulated error.

### 2.3 Boot domain probe (D25 b, W-02 `b7374b7`)

`_sandbox_domain_notes` in `scripts/session_start.py` reads `sandbox.network.allowedDomains` of the template `claude/settings.hooks.json`, opens `https://<domain>/` through the environment proxy for each domain in sequence (5 s timeout each, `_probe_domain`), and prints one advisory line per refused domain right after the briefing title.

| Result of the probe | Classification | Line printed |
| :--- | :--- | :--- |
| `OSError` whose text contains `Tunnel connection failed: 403` (the proxy rejected the tunnel) | refused | `Readiness finding (advisory): sandbox refuses template domain <domain>` |
| An HTTP response of any status (`HTTPError`), or a TLS or certificate error after the tunnel opened | reached | none |
| Any other error, including a timeout | not measurable | `... domain check not measurable for <domain> (<reason>)` |

When `~/.claude/settings.json` defines its own `allowedDomains` without a refused domain, the line adds `absent from the user-scope allowedDomains in ~/.claude/settings.json`. The line does not state which list prevails: precedence is not measured with a control (section 1.1). A TLS error counts as reached because an interpreter without a CA store fails verification on a domain the proxy allows (section 1.2); the probe never disables verification. Measured at W-02 (session 120): lines 2 and 3 after the title name `api.osv.dev` and `skills.sh`; `api.github.com`, `github.com`, `pypi.org` and `files.pythonhosted.org` answered with `CERTIFICATE_VERIFY_FAILED` after the tunnel opened and counted as reached; briefing wall time 16.73 s with OSV refused and the GitHub fallback answering.

## 3. Consequences

Each row names a unit of the plan. This ADR states no unit as done beyond the commits cited.

| Consequence | Unit | Done-criterion |
| :--- | :--- | :--- |
| The check falls back to the GitHub advisory database when OSV is unreachable and prints its source | W-01 (`a93b26a`) | `grep -c 'GitHub advisory database'` → `4` (log KI-060-37); the real run met its criterion only under the `SSL_CERT_FILE` control |
| The check verifies TLS with `certifi` when the interpreter has no CA store and prints `ca: <source>` first | Y-01 (`5f0ab20`) | `grep -c '^ca: certifi'` over the output of a run without `SSL_CERT_FILE` → `1`; with the variable, `ca: env` (D27) |
| The first advisory the fallback named is closed by a pin move, not by silencing | Y-02 (`f316c8d`) | `grep -c '^filelock==4.3.0' requirements-skillopt.txt` → `1`; advisory check exit `0` (D28) |
| The briefing prints one line per template domain the proxy refuses | W-02 (`b7374b7`) | `grep -c 'refuses template domain api.osv.dev'` over the briefing → `1` while the domain is refused (D25) |
| `ADR-0026` is marked as amended by this ADR | W-03 | `grep -c 'Amended by ADR-0033' docs/decisions/ADR-0026-dependency-advisory-check.md` → `1` |

Negative consequences:

| Consequence | Source |
| :--- | :--- |
| GitHub's coverage against OSV is not measured; an exit `0` from the fallback means only that GitHub names no advisory for the pins, not that OSV would name none. OSV stays the CI reference | Section 2.1; D25 (RV-437) |
| The fallback is unauthenticated and the measured limit is 60 requests per hour (`x-ratelimit-limit: 60`); a rate limit is exit `2`, never a silent pass | Section 1.1; docstring of the script |
| A machine with no CA store and no importable `certifi` prints `ca: none` and a TLS failure is exit `2`; the fix is `SSL_CERT_FILE` or installing `certifi` | Section 2.2 |
| The probe adds one sequential request per template domain, 5 s timeout each; the real-briefing test `test_cli_against_real_repo_stays_under_line_cap` now probes the network and runs about 12 s longer | Section 2.3; log KI-060-37 |
| The probe reports refusal and the user-scope omission, not the cause: which list prevails is not measured, so the line gives the human no verified remedy | Section 1.1 |
| The ADR records 30 advisories only for `filelock==4.2.10`; no other pin's advisory result through GitHub is recorded here | Section 1.2 |

## 4. Deciders

| Role | Who | Part |
| :--- | :--- | :--- |
| Human | The repository owner | D25 (2026-11-30: options 2a and 2b, without the precedence control 2c) and D27 (2026-12-05) |
| `principal_agent` | Owner | Plan D25, D27 and D28 |
| `doc_orchestrator` | Writer | This document |

## 5. Considered Options

| Option | Pros | Cons |
| :--- | :--- | :--- |
| **OSV first, GitHub advisory database on an OSV network failure, source line printed (chosen)** | The check answers inside a sandbox that refuses `api.osv.dev`; one request carries up to 100 pins | Coverage against OSV not measured; 60 requests per hour unauthenticated |
| OSV only (`ADR-0026` as written) | One source | Exit `2` inside a sandbox that refuses `api.osv.dev` (`ADR-0026` section 1.3) |
| The `vulnerabilities` field of the PyPI JSON | No second host | Measured `[]` for a pin with a real advisory (D25) |
| One GitHub request per pin | Simpler request | Consumes the unauthenticated limit of 60 per hour (D25) |
| Ask each user to edit the user-scope list | Restores OSV | A human step the framework does not check (D25) |
| State that the user list replaces the project list | Short explanation | No control measured it (D25) |
| **Choose the CA store by order `env`, `system`, `certifi`, `none`, never unverified (chosen)** | Fixes direct and CI runs; verification stays on; `certifi` optional | Needs `certifi` importable where no store exists |
| `Install Certificates.command` as a manual step | Fixes the python.org build | macOS python.org builds only; does not serve other systems (D27) |
| Disable TLS verification | The request succeeds | Opens the query to an intermediary; prohibited (D27) |
| Set `SSL_CERT_FILE` in `session_start.py` | Fixes the boot | CI and direct runs stay unfixed (D27) |
| **Boot probe: one advisory line per refused template domain, no precedence claim (chosen)** | The human sees a refused domain at boot; no unmeasured claim | Adds sequential probe time; names no verified remedy |

---
*Immutable once Accepted — a changed decision gets a new ADR that supersedes this one, never an in-place edit (`rules/documentation_standard.md §3`). File lives at `docs/decisions/ADR-0033-advisory-source-fallback-and-domain-probe.md`.*
