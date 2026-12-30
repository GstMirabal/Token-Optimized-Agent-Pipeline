# Rule Context: QA and Testing

This rule bounds deployment scopes, establishing testing thresholds and failsafe safety nets.

> **Citation convention** (framework-wide, stated once here because this is where the first violation was found): an artifact may be cited by **bare filename** when it lives in a single well-known directory — `workflows/`, `rules/`, `agents/`, `commands/`, or the repository root. It **must** carry its full path otherwise. Bare citation is the house style at scale (`agents.md` ×22, `active_state.json` ×16, `memory_index.json` ×13), so pinning a path onto one file while a hundred others stay bare is inconsistency, not rigour. The rule is about resolvability: `close_workflow.md` resolves; `train_runner.py`, buried in `skills/skillopt/scripts/`, does not.

## 1. The Coverage Mandate
- **100% Quality Acceptance Lock**: The implementation of any logical module or integration is deemed completely invalid and terminal if not shipped alongside a robust automated test suite guaranteeing **100% Code Coverage**.
- **DevOps Gatekeeper**: Pushing modules into the production root structure is strictly denied until the local testing CI scripts output a `PASSED` signature verifying the total coverage threshold and deterministic stability in sterile environments.

## 2. The Local Kill Switch
- **Three-Strikes Restitution**: The framework actively tracks agent-provoked syntax and logical failures. If the `lint`, formatting, or baseline compiling protocols collapse and throw errors for **3 sequential logic attempts**, an automated `git restore .` is authorized.
- The session execution will halt to enforce a complete code reset, averting infinite hallucination loops or technical debt stacking.

## 3. Code Rollback Safety
- **Tracking Deviations**: Any structural detour forced by environmental variables must be explicitly marked as `:tech-debt:` inside active implementation plans, immediately rendering the block a high-priority vulnerability for retroactive analysis.

## 3.1 What green cannot see (Sprint 042)

**A green build reports on the input it was given, never on the inputs it would
accept.** Measured, not argued: Sprint 042 ran `make verify` at exit `0`, a full
suite passing, `ruff` clean and its own abort criterion satisfied, through **two
rounds** in which the security boundary it had just built was open — because every
one of those instruments exercises what the shipped declaration *asks for*, and
both defects lived in what the checker *permits*.

| Obligation | Done-criterion |
| :--- | :--- |
| A unit that validates input is tested with input it must **refuse**, not only input it accepts | One test per constraint, each red when its guard is reverted |
| The refusal test uses the case that actually occurs, not the easy one | `../outside.py` passed while `../<root>-evil/x.py` — the documented `<host-root>/.agents-profile/` layout — did not. The easy fixture is why the defect survived its own test |
| Nothing is claimed green on the strength of an exit code alone when the change is a gate | Say which property the exit code demonstrates, and which it cannot |

Corollary for the Double-Gate below: this is why a gate runs in **fresh context**.
The author's tests encode the author's model of what the input can be, so the
author cannot test the assumption that produced the gap.

### Fixtures that expire (hotfix `H-006`)

A fixture written as an **absolute instant** and tested against a **relative**
predicate is true until it is not, and then it silently exercises the opposite
branch from the one it names. `tests/test_session_protocol.py` pinned
`"2026-08-25T12:00:00Z"` against a 7-day TTL; the suite and CI went red on
2026-09-01 with nothing committed.

- Derive time fixtures from the present (`now - N days`), never from a literal.
- Cover **both** sides of a boundary. Only the fresh side was covered, which is
  precisely why the expiry was silent — the surviving test drifted onto the other
  branch with nothing left to contradict it.
- Prove each side by mutation: forcing the predicate always-false must red one
  case, always-true the other. A test that passes under both is testing nothing.

## 4. The Double-Gate Review Protocol

Phase 7 emits exactly one of `APPROVED` | `REJECTED` | `RECORD` per gate
(QA, then Tester). The class is declared on the `SPRINT_LOG.md` row (`RA-17`).
C6's operational table lives here, not in a sprint log.

| Class | When | Verdict | After the verdict |
| :--- | :--- | :--- | :--- |
| *(none)* | No findings | `APPROVED` | Proceed |
| `charter` | Plan/ADR unmet, functional suite red, secret, or missing `task_scope.md` | `REJECTED` | Bounce. Counts toward consecutive rejections of the same block |
| `instructing` | A file that tells an agent what to do states a false procedure (`agents.md`, `rules/`, `workflows/`, skill `SKILL.md`) | `REJECTED` | Bounce. Counts toward consecutive rejections of the same block |
| `testifying` | Sprint logs, comments, Makefile observations, claims about a mechanism that already works | `RECORD` | instruct; annotate. Does **not** increment the consecutive-rejection count. Does **not** invoke `remediation_workflow.md` |

- **Structural Halt**: No execution block may proceed to functional testing without the explicit, documented sign-off from the `QA Agent`, guaranteeing absolute governance, linguistic, and syntactic compliance. A `RECORD` on Gate-1 is a documented sign-off, not a missing gate.
- **Functional Lock**: The `Tester Agent` operates downstream of QA. If functional integration tests or isolated `:memory:` tests fail (`charter`), it must forcefully trigger the global **Remediation Loop** — the protocol in `workflows/remediation_workflow.md`, named here rather than alluded to, because a transition nothing names is a transition no verifier can check (`RA-16`) — routing the exact failure trace back to the initiating node. Under no circumstances may functional gaps be presented to the Human User for resolution. A `RECORD` on Gate-2 is not a functional gap.
- **`remediation-regression` label** (`F-114-N1`, Sprint 054): when QA finds a blocker that an earlier remediation of the same sprint introduced, `QA Agent` writes the label `remediation-regression` in the Notes cell of that `REJECTED` row, whether its class is `charter` or `instructing` (a remediation can break an instruction as easily as code — Sprint 054 QA Gate 1 round 2 `R2-1` was the first such label, on an `instructing` row). The labels are counted per unit when the log uses the `Unit` column (below), and per sprint when it does not. At the **second** `remediation-regression` label of one count, execution of the logic block that carries it stops, and `principal_agent` re-plans that block with the human before any further patch is written. The label is text inside a `REJECTED` row (`charter` or `instructing`), not a new verdict and not a new class: `RA-17` is unchanged, and the row still counts toward the consecutive-rejection count of `workflows/remediation_workflow.md`.
- **A-1: remediation chain before the gate** (Sprint 058): a remediation chain stops work as a `remediation-regression` label above does, but chains are counted per sprint, with or without the `Unit` column, because the script below counts the chains of one commit range. The second chain recorded in one sprint stops execution of the logic block that carries it, and `principal_agent` re-plans that block with the human before a further patch is written. Definition: a `fix(` commit whose removed or modified lines were introduced, per `git blame` on its parent commit, by another `fix(` commit of the same range is a link; linked commits form one chain. Instrument: `scripts/check_remediation_chain.py --range <base>..HEAD` prints each chain and exits `2` from the second chain on; only commits inside the range count (commits `b24d8fc`, `b54b329`). Invokers: (1) `hooks/on_commit.py`, on each `fix(` commit, as a warning only (exit `0`), over the range `last_close_commit..HEAD` read from `docs/active_state.json`; a commit made outside the agent's Bash path, through `hooks/on_commit_msg.py`, gets no warning. (2) `QA Agent`, as the second check of QA Gate 1 after `scripts/check_fix_reproduces.py`, with the same `<base>`. An exit `2` with the line `chains: <n>` is the A-1 stop: the block is re-planned with the human, not remediated again. An exit `2` that prints `check_remediation_chain: error:` and no `chains:` line (a bad `--range`, no repository) judged no commit, so it is not the A-1 stop: fix the invocation and rerun. A fix commit is a subject matching `^fix(\([^)]*\))?!?:|^fix\(`, the breaking `fix!:` included; the hook and both scripts share that pattern.
- **Unsatisfiable plan rows** (`F-114-N7`, Sprint 054): a Tests or Verification row of an Implementation Plan whose expected result contradicts a deliverable that the same plan requires is an `instructing` finding at Phase 4. Example shape: a Verification row greps a deliverable for a term that the deliverable must define, and expects no output. `rule_validator` records it in `task_scope.md` at Phase 4.3 (Rule Audit), and the plan returns to Phase 1 before the Phase 5 Approval Gate, so the contradiction is found before approval and not at the Quality Gate. `QA Agent` does not run at Phase 4.
- **How "watch it fail" is verified** (Sprint 054): a `fix(` commit proves its test reproduces the defect by two mechanisms. (1) The `Repro:` trailer in the commit message, checked at commit time by `hooks/on_commit.py`. (2) `scripts/check_fix_reproduces.py`, which `QA Agent` runs first at QA Gate 1; its verdict is its per-commit lines: a line carrying a violation (`MISSING_TRAILER`, `UNREPLAYED`, `PASSES_ON_PARENT`, `WRONG_FAILURE`, `FAILS_AT_COMMIT`) is a `charter` `REJECTED`. `REPAIRED` is not a violation. It requires a later commit of the range whose subject starts `test(` or `test:`, with a line `Repro-repaired: <sha>` that names the `fix(`. With the test file of that commit, every `Repro:` id of the `fix(` must fail on the parent and pass at the `fix(`; the other conditions are in the script's docstring. An exit `2` that prints no per-commit violation line judged no commit — `RUNNER_UNAVAILABLE` (the interpreter cannot run pytest; default `<repo>/venv_skillopt/bin/python`, override `--python`) or `ERROR:` (a bad `--range`, no repository) — so it is not a verdict: fix the invocation and rerun before emitting anything.
- **R-4: the gate is never the first verifier** (Sprint 058): before re-sending work to a gate, the remediator runs each command of that gate and records its exit code in the `Remediation notes` table of the sprint's `SPRINT_LOG.md`. The exit code is read with `$?` on that command alone, never through a pipe (a pipe reports the last stage, not the command). Row shape: `| Gate | Round | Command | Exit |`, where Gate repeats the gate cell of the Quality Gate table (case-insensitive), Round is the `REJECTED` round being remediated, Command holds at least one backticked command, and Exit is a non-negative integer. Instrument: `scripts/check_gate_log.py` (commit `fa3e1e9`) exits `2` when a gate row with Round N >= 2 has no notes row for the same Gate (and unit, under the `Unit` column below) and Round N-1, or has a notes row lacking a backticked command or an integer Exit. It applies from the `notes` start sprint (see `Start sprints` below); this check does not examine an older sprint log. **Gate scripts**: the Command cells of the note rows of one gate (and unit) and round, taken together, must run every script that `config/gate_commands.json` lists for that gate; a missing script exits `2`. This applies from sprint 64 in the nucleus, and in a host only when the host sets the `scripts` key. The docstring of `scripts/check_gate_log.py` states how a command is matched and its limits.
- **`Unit` column** (Sprint 066): a gate table that holds `Gate` and `Verdict` MAY hold a `Unit` column, placed after `Verdict`. When it does, `Remediation notes` and `Gate findings` hold the column too, in any position; rounds and notes are judged per gate and unit, `Gate findings` rows per unit and round, and a cited finding id needs a row of the same unit. The number of a finding id is unique across the units of one gate round. A finding id is read whole, with or without the column. Without the column, no unit is judged. Instrument: `scripts/check_gate_log.py` (commit `1f4e0ad9`) exits `2` on `Unit` before `Verdict`, an empty or absent `Unit` cell, a row with fewer cells than its header, a table without the required column, and an id in more than one `Gate findings` row. Start sprints: gate table and `Remediation notes` use the `notes` key, `Gate findings` the `findings` key, and rounds 1 to n per gate and unit the `rounds` key.
- **Start sprints** (Sprint 064): each rule applies from a sprint id. A host changes it in `<host-root>/.agents-gate-log.json`, a JSON object with these keys; a key left out keeps its default. `scripts/check_gate_log.py` and `scripts/check_role_artifact.py` (key `rounds`) read it through the same function, `rule_starts`. A file that they read and cannot use exits `2`. The nucleus does not read the file.

  | Key | Rule | Default |
  | :--- | :--- | :--- |
  | `notes` | `Remediation notes`, `Unit` column | 58 |
  | `findings` | `Gate findings` rows | 60 |
  | `rounds` | Rounds 1 to n | 62 |
  | `scripts` | Gate scripts | 64 in the nucleus; none in a host |

- **R-5: blast radius** (Sprint 058): a change to a shared module runs the full suite of its stack before the gate. The shared modules are the `shared_globs` of `config/blast_radius.json`, and the command is its `full_suite_command` (`FILTER_REPO_BIN="$PWD/venv_skillopt/bin/git-filter-repo" venv_skillopt/bin/python -m pytest -q -p no:cacheprovider`). A host replaces that file wholesale with `<host-root>/.agents-blast-radius.json`; the two are never merged. Instrument: `skills/token-saver-auditor/scripts/audit_plan.py` exits `2` when the File cell of a plan `## Work` row matches a `shared_globs` pattern and no `## Verification` row contains `full_suite_command` (commits `829f37e`, `828af98`). The instrument checks the plan rows; it does not check that the suite was run.

### Severity scale (S0-S3)

Severity is a per-finding axis, orthogonal to the verdict class above: the class (`charter`, `instructing`, `testifying`) decides what the gate emits for the row (`RA-17`), and the severity ranks each finding inside it. Each finding on a `SPRINT_LOG.md` gate row carries one level in the `Severity` column (`docs/standards/templates/SPRINT_LOG_TEMPLATE.md`).

| Level | What it is | Proof required | Effect |
| :--- | :--- | :--- | :--- |
| S0 Security | Secret exposure, execution outside the sandbox, write into protected paths, bypass of a security gate, leak of host data (`RA-15`) | The vector: the entry point and what it reaches. A finding without reproduction stays S0 (`suspected`) and is measured before the sprint closes; lack of proof never downgrades it | Blocks merge and deploy. Never `RECORD`. When the vector touches the sandbox or execution outside it, remediation re-runs the `RA-19` enumeration. When a host reports it, the channel is private vulnerability reporting, never a public issue |
| S1 Blocking | Wrong behavior, data loss, a rule that states something false, a gate that passes silently | A concrete failure scenario (input and wrong output) reproducible by a command | `REJECTED`; fixed before merge |
| S2 Defect | Wrong but bounded: broken citation, contradiction, edge case without a test, misleading text | The exact line and the source it contradicts | In scope: fixed in the sprint. Out of scope: a `KI` entry that names its destination, or a discard with a one-line reason (a human decision) |
| S3 Observation | Style, wording | None | `RECORD`; never blocks and never reopens a gate |

- **Relation to `RECORD`**: `RECORD` is the verdict for S3 findings and for the `testifying` class. S0 can never be `RECORD`, whatever its class. S1 is always `REJECTED`.
- **Precedence**: when class and severity disagree, the stricter verdict wins. An S0 or S1 finding on a `testifying` row makes the row `REJECTED` and moves it to class `instructing` when the text tells an agent what to do, or `charter` otherwise; an S2 or S3 finding follows the class table above.
- **Downgrade**: a non-functional finding with no failure scenario is not S1; its maximum is S2. S0 is never downgraded.

Convergence rules, applied at every gate round:

| # | Rule |
| :--- | :--- |
| 1 | A round 2 or later reviews only the diff since the previous round and the fix of each S0, S1 and S2 finding. A new S3 is noted, nothing more |
| 2 | A new S0 or S1 in round 2 or later, on text or code a previous round already reviewed, is marked `escape` in the log row and states why the previous round let it pass |
| 3 | At the second occurrence of the same S0, S1 or S2 family, the mandatory fix is a deterministic check; the procedure is in `workflows/remediation_workflow.md` |
| 4 | "No findings" is a valid, explicit verdict; every finding states the reason for its level |
| 5 | A finding discarded with a reason does not reappear as new; a later round cites the discard |

Instruments: the `Severity` column and the `escape` mark in `docs/standards/templates/SPRINT_LOG_TEMPLATE.md`; `scripts/check_gate_log.py` prints the `escape` count (advisory, exit `0`).

## 5. Waiving a secret-scan finding

`hooks/on_commit.py` blocks a commit when it finds a credential assigned to a
secret-named identifier. Value shape cannot always separate a credential from a
**pointer** at one — the same string is either, depending on what reads it —
so the gate is deliberately imperfect and ships an escape rather than a fourth
round of heuristic tuning.

| Rule | Value |
| :--- | :--- |
| **Marker** | `# secret-scan: allow <reason>`, on the offending line; in a `.json` file, inside a string on that line |
| **Scope** | That line only. There is no file-level or blanket waiver |
| **Reason** | **Mandatory.** It starts with a letter or a digit. A marker without one suppresses nothing |
| **Visibility** | Every waiver that actually suppressed a finding is printed at commit time, naming the key, the file and the line number, not the reason |
| **Not waivable** | A forbidden file: `.env`; a name that starts with `.env.` and does not end in `.example`; a name that ends in `.env`, `.pem` or `.key`; `secrets.json`; `credentials.json`. Names are compared without case and without the dots and blanks at their end. The marker narrows a heuristic; it does not unlock the hard boundary |

A silent bypass is how `RA-09 SECRET_SOVEREIGNTY` gets defeated by the control
built to enforce it. A declared one is an audit trail. Precedent: the gate was
rejected four consecutive times in Sprint 023 for blocking legitimate pointers,
and the deciding argument each round was not the false positive but that **a
host had no way to comply except to disable the hook**.

The same pointer-versus-credential distinction governs how a command receives a
`.env` value: the human runs the command through `scripts/with_env.py` (only its
three allowlisted names; `rules/project_topology.md` section 4, row `S-3`), never
by the agent reading `.env` into context. This section waives a scan finding; it does not widen that path.

## 6. Human-run browser verification

Chromium, Playwright and Chrome for Testing cannot launch inside the Claude Code
sandbox (`rules/project_topology.md` section 4, row `Chromium, Playwright, Chrome for Testing`;
evidence `S-7a`, `S-7b`, measured on CLI 2.1.119). The sandbox-side switch that
looks like a fix, `sandbox.network.allowMachLookup: true`, disables the whole sandbox
without a warning and is **PROHIBITED**; the list form does not make the browser
launch. Browser verification is therefore run by the human, and the agent never
claims a browser case as passed without pasted output.

| Step | Actor | Operation | Done-criterion |
| :--- | :--- | :--- | :--- |
| 1 | Agent | For each browser case, write into the sprint log the exact command, the working directory, and the expected result (exit code and the output line or screenshot path that proves it) | One row per case in `SPRINT_LOG.md`, each naming command and expected result |
| 2 | Human | Run each command in their own unsandboxed shell and paste the output into the chat | Output pasted for every case |
| 3 | Agent | Record the pasted output verbatim as evidence in the sprint log row of that case, then compare it with the expected result | Row marked matching or differing; a differing row is a failure routed to `workflows/remediation_workflow.md` |
| 4 | Agent | Mark the unit blocked while any case has no pasted output | No browser case reported as passed without evidence |

Step 2 runs agent-written commands in the human's shell with the human's full environment: see the "After a sandboxed agent session" row in `rules/project_topology.md` section 4.

Redact any secret value in the pasted output before recording it (`RA-09`).

## 7. Test database rule of agents.md (detail)

`agents.md §3` keeps the rule in brief and this section keeps the full text, moved in Sprint 059 (D18).

### local_testing

Isolate the test database. Default: overwrite native URLs to instantiate in RAM (`sqlite:///:memory:`). A host whose fidelity requirement cannot be met by SQLite (engine-specific column types, extensions, or query behaviour) MUST declare the deviation in a host ADR naming the required engine and the isolation mechanism it substitutes (an ephemeral database/schema per test run, torn down after) — never a shared or persistent database. Running tests against a real, shared, or persistent database without that ADR is PROHIBITED (`ADR-0016`, closes upstream `ADR-0006`).

**Tests that need a real database engine are human-run** (`ADR-0029`, decisions D2 and D3). No route from the agent's sandbox to a local real database engine is approved, so for a host whose `ADR-0016` deviation requires one, the in-memory default above does not apply to those tests and the agent does not run them.

| Step | Actor | Operation | Done-criterion |
| :--- | :--- | :--- | :--- |
| 1 | Human | Start the disposable database that the host ADR names and run the host suite for those tests in their own shell, outside the agent's session | Test output pasted into the chat |
| 2 | Agent | Record the pasted output verbatim in the sprint log row of those tests, after redacting any secret value (`RA-09`) | Row names the command and the pasted result |
| 3 | `Tester Agent` | Emit `RECORD` of class `testifying` (`RA-17`) for those tests, never `APPROVED`: the suite was not run in the agent's session. The `RECORD` follows section 4, row `testifying`: it does not count toward consecutive rejections and does not invoke `workflows/remediation_workflow.md`. A pasted failing result is a `charter` `REJECTED` | Gate row carries class `testifying` and verdict `RECORD`; no `APPROVED` for those tests |

Tests that run on `sqlite:///:memory:` keep their normal verdict. The rule holds for the measured CLI version of `ADR-0029`; a new route needs a new ADR that supersedes it.
