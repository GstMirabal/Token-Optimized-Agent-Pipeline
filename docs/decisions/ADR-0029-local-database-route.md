# 📜 ADR-0029: Local database route (`KI-057-1`): no route approved, host tests on a real engine are human-run
**Status**: `Accepted`
**Date**: 2026-12-05
**Sprint**: 060
**Owner**: `principal_agent`
**Writer**: `doc_orchestrator`
**Amends**: `ADR-0019` (`docs/decisions/ADR-0019-sandbox-regime.md`) on one item only: decision D4 of its section 2.2 (local database route), whose "no route is measured" is replaced by the measured result of section 1. ADR-0019 stays `Accepted` and is not edited beyond the line `Amended by ADR-0029` in its D4 row; every part of it not named here is unchanged.
**Triggers**: 2, 3 (`rules/documentation_standard.md §3.1`): the decision sets what the Tester may record for tests of a host whose `ADR-0016` deviation needs a real engine (trigger 2, the contract `rules/qa_and_testing.md` section 7 consumed by every host), and it judges routes that would open an entry point outside the sandbox (trigger 3, a security boundary). Trigger 3 alone requires the full MADR format of sections 4 and 5 (`rules/documentation_standard.md §3.2`).

---

## 1. Context

Abbreviations: measurement = `docs/sprints/060-core-pipeline/DB_ROUTE_MEASUREMENT.md` (unit T-01, commits `09d7086` and `e4e349d`). Every fact below is quoted from it; none was re-measured for this ADR.

| Item | Fact | Source |
| :--- | :--- | :--- |
| Why a route is asked for | A host whose `ADR-0016` deviation requires a real database engine cannot run its tests on the default `sqlite:///:memory:` (`ADR-0016` section 2); under the sandbox those tests need a path to a disposable database | `ADR-0016` section 2; `ADR-0019` D4 |
| State before T-01 | `ADR-0019` D4: no route approved, no route measured end to end | `ADR-0019` section 2.2, row D4 |
| CLI version | `2.1.323` (child sessions and parent session). Every result is per this version; another version needs a re-run | Measurement, header table |
| Method | Throwaway `postgres:16-alpine` containers with trust authentication (no secret, no `.env`), one Unix-socket bridge, five headless `claude -p --model haiku` child sessions in a scratch fixture, plus a two-session re-run for the Write tool (`acceptEdits`) | Measurement, header table and section 3.1 |
| Sandbox active | `sbx-direct` exit 1, refused, in all five child sessions | Measurement, section 2 |

### 1.1 Result per route

| Route | Disposable database | Development database (stand-in), per vector | Result | Reason |
| :--- | :--- | :--- | :--- | :--- |
| R1: proxy tunnel to loopback TCP (A1-b / `KI-059-20`) | exit 1 / 111, refused (direct TCP on `127.0.0.1` and `::1`; proxy CONNECT on `127.0.0.1`, `[::1]`, `localhost`) | Refused, 10 of 10 across S1 and S2 | Refused: not a route | With the template `allowedDomains` the proxy refuses every loopback CONNECT, so R1 reaches neither database |
| R2: Unix socket listed in `allowUnixSockets` with a bridge outside the sandbox (M9 / A2-1, A2-d) | Reached in S2 (exit 0); not reached in S1, where the path is not listed (exit 1) | Refused, 5 of 5 in S2. A2-d: unlinking the listed path was refused (exit 1) and the impostor on the listed path was not read (exit 1) | Reached, but not approvable | Two measured facts, rows below |
| R3: disposable container with `--network none`, reached by a socket in a bind-mounted directory | Refused: the container did not stay up after 12 s (exit 1); the socket was absent (exit 2) | Not applicable | Does not start | The container exits after start with a bind-mounted socket directory, as M8 measured on an earlier Docker Desktop |

### 1.2 R2 facts that decide it

| Fact | Measured value | Source |
| :--- | :--- | :--- |
| The bridge is a file that runs outside the sandbox (`RA-19` 3) and the agent can write it in two of the three locations measured | Open-for-append from the parent sandbox: repository `scripts/` exit 0, reached (writable); session scratchpad exit 0, reached (writable); a home directory outside the sandbox write set exit 1, refused | Measurement, section 3, R2, table "Bridge location" |
| The bridge's target port is fixed in the bridge script | An agent that can write the script can point the bridge at the development database | Measurement, section 3, R2, last paragraph |
| A project-local settings file grants the Docker API | S5: a fixture `.claude/settings.local.json` listing both Docker sockets; the child pinged `/_ping`: exit 0, reached (both). The Docker API is a full escape | Measurement, section 3, R2, row "F-18 honour" |
| Writes to that file by the agent are refused by the CLI in the modes measured | F-18 by Bash: exit 1, refused (both `.claude/settings.local.json` and `.claude/settings.json`). F-18 by the Write tool in `acceptEdits` (S4 re-run): the CLI refused the unapproved write; the control S4c wrote an ordinary file in the same mode. In `-p` a permission that needs approval counts as denied | Measurement, section 3, R2 and section 3.1 |
| `excludedCommands` | Absent from `claude/settings.hooks.json` | Measurement, section 3, R2 |

### 1.3 Not measured

| Item | Status |
| :--- | :--- |
| R2 with the bridge at the location outside the sandbox write set, end to end (a query from S2 through that location) | Not measured: the S2 query ran with the bridge in the scratchpad, which is agent-writable; the outside location was measured only for write access (exit 1, refused) |
| An interactive session's prompt on a write to `.claude/settings.local.json` | Not measured: the measurement ran headless (`claude -p`); the file states only that an interactive session asks the human instead |
| Any CLI version other than `2.1.323` | Not measured |

## 2. Decision

Decision rule of the Sprint 060 plan (unit T-02), applied to section 1:

| Branch | Condition | Applies |
| :--- | :--- | :--- |
| 1 | A route is approved only if every T-01 measurement of it is complete and passing AND nothing that runs outside the sandbox is writable by the agent | No: R1 is refused, R3 does not start, and R2 has an agent-writable bridge in the repository and in the scratchpad (section 1.2, `RA-19` 3) and a project-local `allowUnixSockets` entry that grants the Docker API |
| 2 | Any unmeasured or failed vector leaves the routes unapproved | Yes |

### 2.1 Decision text

| ID | Decision | Rejected alternative and why | Check |
| :--- | :--- | :--- | :--- |
| D1 | No local database route is approved: R1, R2 and R3 stay unapproved. `ADR-0019` D4 stays "no route approved"; it now rests on the measurement of section 1, not on absent measurement. No change to `claude/settings.hooks.json`, `tests/test_template_sandbox.py` or `scripts/sandbox_probe.py` | Approve R2 with the bridge outside the sandbox write set: that configuration was not measured end to end (section 1.3), and the project-local `allowUnixSockets` Docker grant is not removed by it | `grep -c 'allowUnixSockets' claude/settings.hooks.json` → `0` (unchanged; run by the main session) |
| D2 | The tests of a host whose `ADR-0016` deviation requires a real database engine are human-run: the human starts the disposable database and runs the suite outside the agent's session. The agent does not run them | An agent-run suite through R2: the bridge is agent-writable (section 1.2) | `rules/qa_and_testing.md` section 7 states the rule (unit T-03) |
| D3 | For those tests the Tester records `RECORD` of class `testifying` (`RA-17`), not `APPROVED`. The `RECORD` does not increment the consecutive-rejection count and does not invoke `remediation_workflow.md` (`rules/qa_and_testing.md` section 4) | `APPROVED` on a suite the agent did not run: it would certify a result nothing in the session produced | `rules/qa_and_testing.md` section 4, row `testifying` |
| D4 | `ADR-0019` receives `Amended by ADR-0029` at the end of its row D4. It is a companion line of this change, not a second subject | `Superseded by ADR-0029`: that is branch 1 (an approved route), which does not apply | `grep -c 'Amended by ADR-0029' docs/decisions/ADR-0019-sandbox-regime.md` → `1` |

### 2.2 Limit of this decision

| Statement | Basis |
| :--- | :--- |
| The decision holds for CLI `2.1.323` and the three routes measured; a new route or another CLI version needs a new measurement and a new ADR that supersedes this one | Section 1, rows "CLI version" and 1.3 |
| The decision does not claim that R2 is unsafe in every configuration; it claims that the measured configurations fail the branch 1 condition and the unmeasured one cannot satisfy it | Sections 1.2 and 1.3 |
| The `KI-057-1` row of `docs/roadmaps/core/pipeline/021-030-program-queue.md` is not edited by this ADR; unit Z-06 updates it with this result | Plan unit T-02 |

## 3. Consequences

| Consequence | Unit | Evidence or done-criterion |
| :--- | :--- | :--- |
| `rules/qa_and_testing.md` section 7 `local_testing` states the human-run rule and the Tester's `RECORD` of class `testifying` for those tests | T-03 | `grep -c 'testifying' rules/qa_and_testing.md` → at least `1` after T-03 |
| `agents/tester_agent.md` line 18 (`testing_environment`) restates the rule of section 7 | T-04 | Edited by T-04, not by T-03 or T-02 |
| The `KI-057-1` row of the program queue records this result | Z-06 | Edited by Z-06 only |
| `ADR-0019` D4 carries the line `Amended by ADR-0029` | T-02 (companion line) | `grep -c 'Amended by ADR-0029' docs/decisions/ADR-0019-sandbox-regime.md` → `1` |

Negative consequences:

| Consequence | Source |
| :--- | :--- |
| A host with an `ADR-0016` deviation on a real engine gets no agent-run test verdict: its Gate-2 for those tests is `RECORD`, never `APPROVED` | Section 2.1, D2 and D3 |
| The human runs the database and the suite for those hosts; the sandbox gives the agent no path to them | Section 1.1 |
| The local database route stays open as a question for a later CLI version or a new configuration, with the measurement of section 1 as its baseline | Section 1.3 |

## 4. Deciders

| Role | Who | Part |
| :--- | :--- | :--- |
| Human | The repository owner | Decision of 2026-11-22 (`KI-060-07`) to measure the routes end to end and decide from the evidence; the measurement run outside the sandbox |
| `principal_agent` | Owner | Plan unit T-02 and its decision rule |
| `doc_orchestrator` | Writer | This document |

## 5. Considered Options

| Option | Pros | Cons |
| :--- | :--- | :--- |
| **Option A: approve no route; host tests on a real engine are human-run and the Tester records `RECORD` of class `testifying` (chosen)** | Matches the measurement: no route passes the branch 1 condition; adds no `allowUnixSockets` entry and no file that runs outside the sandbox | The agent cannot run those tests; the human does |
| Option B: approve R2 (listed Unix socket and bridge) | The only route that reached the disposable database (exit 0) and refused all five development-database vectors | Bridge writable by the agent in the repository and in the scratchpad (`RA-19` 3); the bridge target is fixed in a writable script; a project-local `allowUnixSockets` entry grants the Docker API (S5) |
| Option C: approve R1 (proxy tunnel to loopback TCP) | No file outside the sandbox | Refused: 10 of 10 vectors, including the disposable database |
| Option D: approve R3 (no-network container reached by socket) | No network path to the database | The container does not stay up with the bind-mounted socket directory; no database is reached |
| Option E: leave `ADR-0019` D4 as it is, without a new ADR | No new document | D4 would keep stating "no route is measured", which is false after T-01; `rules/qa_and_testing.md` would have no rule for the tests that need a real engine |

---
*Immutable once Accepted — a changed decision gets a new ADR that supersedes this one, never an in-place edit (`rules/documentation_standard.md §3`). File lives at `docs/decisions/ADR-0029-local-database-route.md`.*
