# Upstream findings reported by a host

Framework-class findings under `agents.md §4 feedback_upstream`: each affects
every host that installs this nucleus, so `strict_rule` correctly forbids a host
from patching it and routes it here instead. Most were found while running the
pipeline inside a host project; the *Added by Sprint 023* section holds three
that were not, and each of those states its own provenance.

Genericized per `RA-15`: no host project name, no absolute paths, no host
business logic. Where a measurement is quoted it is a count, not an identity.

**Ten sections, and the differences are load-bearing.**

| Section | What it holds | Reproduction status |
| :--- | :--- | :--- |
| *Reported by a host* | The original seven, plus **`F-093-G1`** (opened 2026-08-25, **closed Sprint 031**) | Original seven: reproduced against `v4.4.0` when this file was written, and **re-measured again** when each was closed. **`F-093-G1`**: reproduced against `ec82c23` (`v4.11.0` + post-release seal), **not** against `v4.4.0`; closed against `ai-sprint/031` |
| *Added by Sprint 023* | Three items the nucleus found in itself | Measured against the tree at the time each was written. **Not** `v4.4.0` |
| *Added by Sprint 026* | Three items the nucleus found in itself: one at the Agent Assignment phase, one at the Phase 4 tier audit, one during Hito 1 execution, none while repairing another entry | Measured against the tree at `f40e928`, the commit `docs/sprints/026-core-pipeline/task_scope.md` names as Sprint 026's base |
| *Inherited from host sprint records* | Leads from a host's sprint history | **Not** re-measured when written. Treat each as a lead, reproduce it first, and delete it if it no longer holds |
| *Reported by a host — Sprint 054 intake* | Ten findings a host handed over on 2026-10-04: nine open, one (`F-103-N1`) closed on re-measurement | Each reproduced in the nucleus against `v4.36.0` (`e3d7bc2`) by Sprint 054 Phase 1, **except `F-115-N2`**, which is host-reported and not re-measured in the nucleus sandbox (its entry says so) |
| *Found by Sprint 055 QA Gate 1 round 4* | `F-055-N1`, measured on a host fixture by the nucleus's own gate | Measured by that gate; open |
| *Reported by host H1 — 2026-10-22 triage* | One verdict per item of a host report against `v4.38.0`, the first triage of the Sprint 058 upstream channel | Verdicts human-confirmed 2026-10-22; items CONFIRMED in code at `v4.39.0` are named in the section, the rest are each reproduced at the start of the unit that takes them |
| *Reported by a host — 2026-11-01* | `F-116-N1` and `F-116-N2`, from one free-form message outside the outbox schema, accepted directly by the human | Both reproduced in the nucleus; both closed by Sprint 059 (2026-11-09) |
| *Reported by a host — Sprint 063 intake* | Four findings from the channel A outbox, one verdict row each | Measured against `v4.45.0` (`6889f52f`) in a throwaway host; `H-GRAPH-2` no longer reproduced; the three `accept` fixes shipped in `v4.46.0` |
| *Reported by a host — Sprint 066 intake* | Twenty-two findings from the channel A outbox of a second host, one verdict row each | Measured on `ai-sprint/066` over `v4.46.0` (`d8feaa60`), except the rows that say otherwise; two rows were deferred by the human, and the Sprint 064 intake later rejects one of them (`S117-quality-audit-tree-sitter-segfault`); the `Fixed in` commits of Sprint 066 shipped in `v4.47.0`, except `5ff477b0`, which shipped in `v4.46.0`; the commits of Sprint 064 in this section, other than `1f4e0ad9`, are not in a release |
| *Reported by a host — Sprint 064 intake* | Three new findings from the channel A outbox and one that Sprint 066 deferred, one verdict row each | Measured on `ai-sprint/064` at `8be955a6`; two `accept`, two `reject`; the two `accept` fixes are not in a release |

A finding carried forward on the strength of an old record is exactly the defect
several of these findings are about — which is why *Inherited from host sprint
records* carries its status in the table above rather than leaving it to be
inferred from where the section sits.

**Status at Sprint 023 (2026-08-24).**

| | |
| :--- | :--- |
| **Closed** | All **seven** items of *Reported by a host*, plus two leads from *Inherited from host sprint records* — `G-03` and `#12`. Ten ticked entries in total, the tenth being `F-023-D5`, which was opened and closed by the same sprint |
| **Opened, still open** | **`F-023-S4`** — it defeats `agents.md RA-09 SECRET_SOVEREIGNTY` and survived the repair of `F-086-S1`/`F-086-S2`. **`F-021-A2`** was *declared* by Sprint 023, not opened by it; its entry says where |
| **Ticked on what basis** | Re-measurement against the current tree, **never** on the sprint record that claimed the fix. Rule 1 of this file governs closing an item exactly as it governs opening one |

**Status at Sprint 027 (2026-08-25).**

| | |
| :--- | :--- |
| **Closed** | **`F-026-A1`**, **`F-026-A3`** — gate profiles stay read-only with `verdict_routing` / Orchestrator transcription; `on_init` is host-scoped with `agents_root()` for framework paths. Re-measured on `ai-sprint/027` (commits `c7a66ca` / `33f1bb2` / `4da3435` / `1080e65`; `tests/test_on_init.py` 4 passed) |
| **Still open** | **`F-021-A2`**, **`F-026-A2`** |

**Status at Hotfix H-002 (2026-08-25).**

| | |
| :--- | :--- |
| **Closed** | **`F-023-S4`** — dotenv files matched by name; `UNQUOTED_ASSIGNMENT` selected for every file type. Re-measured: `tests/test_on_commit.py` F-023-S4 cases, 152 passed on `hotfix/H-002` |
| **Still open** | **`F-021-A2`**, **`F-026-A1`**, **`F-026-A2`**, **`F-026-A3`** — A1/A3 closed later in Sprint 027 (see status table above) |

**Status at Sprint 030 (2026-08-25, `ai-sprint/030`).**

| | |
| :--- | :--- |
| **Closed** | **`F-026-A2`** — `scripts/check_task_scope.py` fails when Model/Effort are required and missing, or mechanical+high lacks escalation/keep. Re-measured: fixture without columns exits `2`; `docs/sprints/024-core-pipeline` skips exit `0` |
| **Still open** | **`F-021-A2`** |

**Status at Sprint 033 (2026-08-25, `ai-sprint/033`).**

| | |
| :--- | :--- |
| **Closed** | **`F-021-A2`** — auxiliary `implementer-agent`; `Write`/`Edit` for `scripts/`/`hooks/`/`tests/` transferred from `devops_agent`; ADR-0009; pin `tests/test_implementer_role.py` (4 passed). Re-measured: recipe includes `implementer_agent.md`, excludes `devops_agent.md` |
| **Still open** | *(none in this file's open set)* |

**Status at Sprint 031 (2026-08-25, `ai-sprint/031`).**

| | |
| :--- | :--- |
| **Closed** | **`F-093-G1`** — emitible set `APPROVED` \| `REJECTED` \| `RECORD`; `scripts/check_gate_log.py` skip id < 31; `RECORD` excluded from remediation count. Re-measured: `qa_and_testing.md` §4 names `RECORD`; fixture `REJECTED` without class exits `2`; `docs/sprints/030-core-pipeline` skip exit `0` |
| **Still open** | **`F-021-A2`** |

**Status at 2026-08-25 (`ec82c23`, intake of `F-093-G1`).**

| | |
| :--- | :--- |
| **Opened, still open** | **`F-093-G1`** — Double-Gate has no severity class. Reproduced against `ec82c23` (commands in that entry). Not patched |
| **Still open (unchanged)** | **`F-021-A2`**, **`F-026-A2`** (closed later in Sprint 030 — see status table above) |

**Status at Sprint 051 (2026-09-23, `ai-sprint/051`).** A host re-verified every
framework-class finding it had ever recorded — 26 in all — against `v4.32.0`
rather than against any register, and the result is why this block exists: **the
`/start` briefing was reporting `Still open: 0`.** Against nine reproducible
defects. `agents.md §0` tells every nucleus session to read this file before
planning, so a register that reports nothing open misdirects precisely the
sessions that obey it.

| | |
| :--- | :--- |
| **Closed, and never marked as such** | `F-086-A1` (resolved by design — `implementer_agent` owns those trees, `ADR-0009`) · `F-087-P1` (`session_probe.py:447` adds `UNDETERMINED`) · `F-086-S1` (`SCANNED_SUFFIXES` covers `.tf`/`.yml`/`.yaml`/`.toml` plus whole-name files) · `F-086-S2` (`on_commit.py:128` adds the unquoted pattern) · `F-086-S3` (`SKILL.md` is 247 lines, not a 20-line stub) · `F-093-N1` (`agents.md §0` states it is host-only by design) · `F-093-N2` (`check_readme_counts.py` `main()` does `os.chdir(agents_root())`; verified from `/` and from a home directory, exit `0` both) · `G-03` (`check_task_scope.py` gained `--sprint-dir`) · `C5` (`agents.md §3 symlink_gate_exclusion`) · `#12` (14 of 14 profiles declare `model:`) |
| **Closed since the host last looked** | `_bridge_permission_denied` generalised beyond `.cursor` in Sprint 044 — its own docstring records it · `ci_gate.py:55,148` handles the HTTP 403 a private repository returns · `check_forge_ladder.py` `_skill_forge_claimed` no longer scans prose for a skill path · `F-107-N1` `check_role_artifact.py` moved off `SubagentStop` to `config/template_gates.json:84` — **this closure was inaccurate until Sprint 058** (`KI-057-4`): `claude/settings.hooks.json` still ran it `--from-hook` on every subagent stop; the entry is removed from the template (C-06, `65e3428`) and pruned from already-bridged hosts by `scripts/merge_json.py` (C-07, `7a8761c`), which a host receives by re-running `python3 .agents/scripts/install.py` after the pin bump |
| **Closed by this sprint** | `F-112-N1` drift judged against HEAD rather than the integration branch · `F-112-N2` no pytest configuration, so rootdir escaped into the host · `F-112-N3` and its shell sibling, tests naming a platform temporary path instead of honouring `TMPDIR` · `H099-3` `node_delta` raising `TypeError` on a present-but-null count, **unchanged for eleven sprints because this file said nothing was open** · `loop_guard.py` looking for `task_scope.md` at the repository root, where no host keeps it · the IDE-branch-prefix gap in `RA-03`/`RA-12` · the Phase 5 approval that did not say it names one `Sprint_ID` |
| **Still open** | Six, each with its own entry below: **`REVDOC-G1`** (verdict changed, not a framework defect, risk retained), **`ADR-0006`**, **`ADR-0007`**, **`#13`** (`owned-by-050`), and **`F-051-R1`** plus **`F-051-R3`** opened by this sprint. The briefing's count is of *rows* in this table, not of items — read the entries (Sprint 052 unit `S052-3`, commit `bb20f4c`, changed the briefing to count `### - [ ]` entries directly, closing this distinction going forward). `F-051-R1`: `config/artifact_registry.json` and `pipeline_workflow.md` Phase 8 name `principal_agent` as the author of `IMPLEMENTATION_PLAN.md`, `PHASE_REGISTER.md` and `CHANGELOG.md`, and `agents/principal_agent.md:4` declares `tools: Read, Glob, Grep, TodoWrite` — no `Write`, no `Edit`. Reproduced live: a Sprint 051 session dispatched that profile to author its Implementation Plan and had to file the text itself. Wider than the host's report, which named only the `CHANGELOG` row. **Not patched here**: either the profile gains `Write` for its own declared documents, or the registry names a writer separately from the owner, and choosing between those redraws a role boundary — which `§9`'s principle says is not resolved by improvisation inside a sprint |
| **Verdict changed, not closed** | **`REVDOC-G1`** — the graph dropping unprocessable files is **not a framework defect**: `Makefile graphify-update`/`-rebuild` shell straight to a third-party package and the nucleus carries no wrapper that could record a drop (`grep` for skip/unprocessable/dropped across `scripts/` and `hooks/` → 0). The **risk** is still the nucleus's, because `§2 graph_sovereignty` mandates querying the graph before any codebase research, and a silently incomplete graph answers confidently. Closing it would need a new reconciliation mechanism, not a fix |
| **Ticked on what basis** | Re-measurement against `v4.32.0`, never on a sprint record. Two of the host's own verdicts were **wrong on first pass and corrected**: `F-093-N2` was reported open by reading the symptom line and not the call path, and the `_bridge_permission_denied` lead was carried from a stale session note. Both are recorded above as closed |

**The corrections reproduction produced are recorded where a reader needs them**,
not collected in a list. `F-086-S3` carries three: it was **narrower** than
reported in one respect, **wider** in another, and its Evidence block was
outright **disproved** — a repair built on that block deleted hand-authored
governance content. `F-093-N2` carries one: it was **wider**, and the obvious fix
would have shipped a worse defect than the one reported. The third measurement
correction became its own entry, `F-023-D5`, because what it corrected was not a
finding in this file but a security count being carried against the nucleus.

**A note on rule 3, which asks for the pull request that closed each item.**
Sprint 023 has not merged, so every item it closed has **a commit and no pull
request**. The commit is recorded and the pull request is named `pending 023`.
Writing a PR number that does not exist yet would make this file assert something
unverifiable — the failure shape most of these findings describe. `#12` is the one
item that closed earlier, in Sprint 022, and it carries its real PR.

**Status at Sprint 052 (2026-09-26, `ai-sprint/052`).** The orchestrator
re-measured every item the Sprint 051 block above left open — the six entries it
names in its **Still open** row — against `7856767`. All six closed.

| | |
| :--- | :--- |
| **Closed** | **`REVDOC-G1`** — `scripts/graph_reconcile.py` (`40b6f3e`) reconciles `git ls-files` against the graph's `source_file` set and writes `graphify-out/unmapped_files.json`, advisory exit `0`; `Makefile` `graphify-update`/`-rebuild` run it after every graph write (`f254dd5`). Re-measured: 42 tracked files unmapped on the current, pre-rebuild graph; an absent graph stays advisory. The third-party drop itself is not fixed — it is now observable, which is the risk the entry retained · **`ADR-0006`** — `ADR-0016` (`ef20f92`) restates `agents.md §3 local_testing` as *isolate the test database*, SQLite in-memory as the default, a host ADR as the sanctioned deviation; applied in `agents.md` (`f3523fc`) and `agents/tester_agent.md` (`abebf5c`). Re-measured: both files cite `ADR-0016` · **`ADR-0007`** — `hooks/on_commit.py` Guard 5 `audit_task_scope_precondition` (`23e4889`) refuses a `#ID` commit on `ai-sprint/ID` staging paths outside `docs/sprints/ID-*/` while `task_scope.md` is absent; sprint-directory-only commits pass. Re-measured: its tests pass (23-test run below) · **`#13`** — the decorator clause is now stated in `agents.md §1 max_lines_per_func` (`7856767`) and pinned by two tests in `tests/test_quality_audit.py` (`27cfca8`); `make verify` now runs the quality audit (`b024038`) with 0 violations over 1638 units · **`F-051-R1`** — the registry separates owner (`role`) from a typed `writer` (`cef3fd3`; `ADR-0015` `f2a8e85`, superseded by `ADR-0017` `c7dc8c6` because script/make-target writers exist); `pipeline_workflow.md` names owner and writer (`4a2aeed`, `f027c4c`). `principal_agent` keeps no `Write`. Re-measured: `tests/test_artifact_registry.py` asserts every writer resolves · **`F-051-R3`** — `scripts/check_role_artifact.py` (`b6fdc4d`) resolves the sprint directory from an `Audited repository: <absolute path>` line in the gate's `last_assistant_message` (payload `cwd` cannot distinguish repositories — Claude Code docs: a subagent cannot change the session cwd), then payload cwd, then process cwd; `qa_agent`/`tester_agent` profiles require that line and the full verdict register in the final message (`06e7b55`, `abebf5c` — which also answers the "Related" note above about one-line final messages, `D12`). Re-measured: tests pass |
| **Still open** | None |
| **Re-measurement command** | `venv_skillopt/bin/python -m pytest -q tests/test_check_role_artifact.py tests/test_on_commit.py tests/test_artifact_registry.py tests/test_quality_audit.py tests/test_graph_reconcile.py -k "audited or declared or task_scope or writer or decorator or unmapped or cwd"` → 23 passed; `python3 scripts/graph_reconcile.py` → 42 unmapped; `grep -c ADR-0016 agents.md agents/tester_agent.md` → 1, 2 |

**Status at Sprint 054 intake (2026-10-05, `ai-sprint/054`).** A host handed the
nucleus every framework-class finding it had pending, checked against `v4.35.0`.
Sprint 054 Phase 1 re-measured each id against `v4.36.0` (`e3d7bc2`) in the
nucleus. `git grep -l <id>` over the tree returned no file for any of them, so
none was recorded here before this intake.

| | |
| :--- | :--- |
| **Opened** | Nine entries in *Reported by a host — Sprint 054 intake*: `F-115-N1`, `F-115-N2`, `F-115-N3` (same defect as `F-114-N4`), `F-114-N1`, `F-114-N2`, `F-114-N3`, `F-114-N5`, `F-114-N7`, `F-114-N8` |
| **Closed on re-measurement** | **`F-103-N1`** — `scripts/session_start.py` `anchor_root()` (lines 61-80) returns the host root in submodule mode (`F-BOOT-2`, Sprint 044). Recorded ticked, so the id is no longer unknown |
| **Routed** | Sprint 054 takes eight of the nine open entries (units named per entry). `F-115-N2` goes to Sprint 055; it also absorbs `F-114-N6`, an earlier and narrower draft of its S-1/S-2 |
| **Already recorded, not re-filed** | `F-051-R1`, `F-051-R3`, `ADR-0006`, `ADR-0007`, `#13`, `REVDOC-G1`, and the items the host listed as closed, were checked against this file and `CHANGELOG.md` and are already recorded as closed above. Nothing was filed twice |
| **Ticked on what basis** | Re-measurement against `e3d7bc2`, never on the host's claim. The host's `F-114-N5` write-up said its mechanism was read from source and not replayed; the nucleus replay below confirms it |

**Status at Sprint 054 close (2026-10-07, `ai-sprint/054`).** Tester Gate 2 round 1
re-measured every intake finding at `ae5c732` (`RECORD`, `testifying`); each entry
below is ticked on that re-measurement, not on the sprint record.

| | |
| :--- | :--- |
| **Closed** | `F-115-N1`, `F-115-N3` (with `F-114-N4`), `F-114-N1` (Python replay only; JS/TS is `KI-054-1`), `F-114-N2`, `F-114-N3`, `F-114-N5`, `F-114-N7` (with `KI-053-4`), `F-114-N8` |
| **Still open** | `F-115-N2` (absorbs `F-114-N6`) → Sprint 055, block D; first step is reproducing `S-1`..`S-8` in the nucleus's own sandbox |
| **Basis** | Tester Gate 2 round 1 re-measurement at `ae5c732`: every Context-table defect measured at `HEAD` with the opposite result from `e3d7bc2`; full suite 1024 passed; `make verify` exit `0`. Post-gate `8c6cb34` changed tests only |
| **New findings routed out** | `KI-054-1` (JS/TS replay runner), `KI-054-2` (Phase 7 commands in nucleus form only), `KI-054-3` (two escalation thresholds); see `docs/roadmaps/core/pipeline/021-030-program-queue.md` |

---

## Reported by a host — verified against `v4.4.0`

### - [x] `F-086-A1` — the profile that owns deployment artifacts cannot write one

**Evidence.** `agents/devops_agent.md:4`

```
tools: Read, Glob, Grep, Bash
```

Line 3 of the same file gives this role the environment and deployment
responsibility. It has no `Write` and no `Edit`, so the one profile that owns
`Dockerfile`, entrypoint and compose files cannot author or amend any of them.

**How it surfaces.** Every host that containerises hits this on its first
attempt. The reporting host worked around it by having `principal_agent` issue
the writes while `devops_agent`'s ruleset governed them — a declared deviation
that had to be carried into `task_scope.md` so the structural gate audited it
rather than discovering it. Four sprints later the same workaround was still
being restated.

**Proposed fix.** Add `Write, Edit` to the `tools:` line — one line, and it
preserves the existing role map. The alternative, splitting a
`container_build_agent` profile that owns the deployment artifacts, is cleaner if
the role map is being revisited anyway, and larger.

**Closed** — Sprint 023 unit `C5`, commit `55ca24d` (PR pending 023). The first option
was taken: `agents/devops_agent.md:4` now reads
`tools: Read, Glob, Grep, Bash, Write, Edit`, and `agents.md §6` was amended in
the same unit to say what that grant covers — the framework-root `scripts/` and
`hooks/` trees, **not** `skills/[name]/scripts/`, which `skill_architect` forges.
Re-measured: the line resolves today.

**The second option was not taken, and the void it would have closed is now
declared rather than resolved** — see `F-021-A2` below. This entry was the
visible case of a structural gap that is wider than one profile.

---

### - [x] `F-087-P1` — the platform probe reports an enabled control as disabled

**Evidence.** `scripts/session_probe.py:147`

```python
security = gh_json("api", f"repos/{slug}", "--jq", ".security_and_analysis") or {}
for control in ("secret_scanning", "secret_scanning_push_protection",
                "dependabot_security_updates"):
    if security.get(control, {}).get("status") != "enabled":
        findings.append(f"{control} disabled")
```

`GET /repos/{owner}/{repo}` **omits `security_and_analysis` entirely** for
repositories where the caller cannot read it — private repositories on plans
without Advanced Security among them. The `or {}` then makes `security` empty,
`.get(control, {})` returns `{}`, `.get("status")` returns `None`, and the probe
appends `"<control> disabled"`.

**This is the worst failure shape a probe has**: absent evidence rendered as a
negative finding. The reporting host confirmed from three independent sources
that `dependabot_security_updates` was *enabled* while the probe called it
disabled.

**Cost.** A host chases a control that is already on, finds nothing, and learns to
distrust the whole probe. The next real finding it reports is discounted.

**How to reproduce.** Point the probe at a private repository on a plan without
GitHub Advanced Security. Compare its output against
`gh api repos/{owner}/{repo}/automated-security-fixes`.

**Proposed fix.** Distinguish *absent* from *disabled*. When the key is missing
from the response, say so — `"<control>: cannot determine (field not returned)"`
— rather than asserting a state. And read `dependabot_security_updates` from its
own endpoint, `GET /repos/{owner}/{repo}/automated-security-fixes`, which answers
for repositories where the aggregate field does not appear.

Worth noting while in this function: `vulnerability-alerts` two lines below is
checked by return code, which is the correct shape. `F-087-P1` is the block above
it drifting from that pattern.

**Closed** — Sprint 023 unit `C2`, commits `6887752` + `aa9feb4` + `8de400b`
(PR pending 023). Both halves of the proposed fix landed. Re-measured:
`scripts/session_probe.py` now collects into a separate `undetermined` list and
emits `"<control> — cannot determine (<cause>)"`, and reads
`repos/{slug}/automated-security-fixes` as its own call rather than inferring the
control from the aggregate field. The **cause** is carried through rather than
only the fact of not knowing, which the original proposal did not ask for and a
host chasing the finding needs.

**Wider than reported.** The same *absent-rendered-as-negative* shape was found
in branch protection while fixing this, and is covered by the same mechanism:
`"branch protection — cannot determine (no default branch reported)"`. The entry
named one control; the defect was a pattern in the function.

---

### - [x] `F-086-S1` — the secret auditor's patterns are correct and its file list is not

**Evidence.** `skills/env-shielding-auditor/scripts/env_shielding_auditor.py:25`

```python
if file.endswith((".py", ".js", ".ts", ".json", ".env", ".env.example", ".sh", ".bash")):
```

The `SECRET_PATTERNS` above this line were verified against the credential forms
that appear in infrastructure files and **do match them**. They are simply never
reached, because no `Dockerfile`, no `.yml`/`.yaml`, no `.toml`, no `Makefile`
and no `.dockerignore` passes this filter — the file types most likely to carry a
literal credential in a containerised host.

**How to reproduce.** Write a recognised secret pattern into a `Dockerfile` and a
`docker-compose.yml` in a scanned tree, then run the auditor. Zero findings.

**Proposed fix.** Two changes in the same condition. Extend the suffix tuple with
`.yml`, `.yaml`, `.toml`, `.cfg`, `.ini`, `.conf`, `.tf`, `.example`; and match
**by name as well as by suffix**, since `Dockerfile`, `Makefile` and
`docker-compose.yml` are identified by name. A filter that only knows about
suffixes cannot see a file whose whole name is the type.

**Closed** — Sprint 023 unit `C3`, commits `07f3f81`…`edf7f0e` (PR pending 023).
Fixed in **one** unit with `F-086-S2`, as rule 2 of this file requires.
Re-measured: `env_shielding_auditor.py` now carries `SCANNED_SUFFIXES` with all
eight proposed suffixes and a separate `SCANNED_NAMES` tuple for the
whole-name types.

**A third form the entry did not anticipate.** `Dockerfile.prod` and
`api.Dockerfile` pass neither test — splitting the build file leaves an affix
that is not a format suffix — so a `BUILD_FILE_NAME` match was added. It was
found by the gates in two successive rounds, and the reason it mattered is that
the auditor and `hooks/on_commit.py` **disagreed about what a build file is
called** until then. Two halves of one gap can be fixed in one unit and still
not meet.

---

### - [x] `F-086-S2` — the commit hook's file list is correct and its pattern is not

**Evidence.** `hooks/on_commit.py:90`

```python
SECRET_ASSIGNMENT = re.compile(
    rf"""^[ \t]*
        (?P<name>[A-Za-z0-9_]*(?:{SECRET_WORDS})[A-Za-z0-9_]*)
        [ \t]*(?::[^=\n]+)?[ \t]*=[ \t]*
        (?P<q>['"])(?P<value>(?:(?!(?P=q)).)*)(?P=q)
    """, re.IGNORECASE | re.MULTILINE | re.VERBOSE)
```

The word list and the affix handling are good — a secret word may be the whole
identifier, a prefix or a suffix, and the comment above says so. The **shape** is
the problem: the pattern requires an `=` and a **quoted** value, so it recognises
`NAME = "value"` and nothing else.

Silent past it:

| Form | Where it appears |
| :--- | :--- |
| `ENV API_KEY abc123` / `ARG API_KEY=abc123` | Dockerfile |
| `api_key: abc123` | any YAML — compose, CI workflows, config |
| `https://host/path?api_key=abc123` | a URL in any file type |

Note the pairing with `F-086-S1`: this hook scans **all** file types behind the
wrong pattern, and the auditor above has the right patterns behind the wrong file
list. Between them, an infrastructure credential is caught by neither. Fixing one
without the other leaves the gap open.

**How to reproduce.** Stage a `Dockerfile` containing `ENV API_KEY "abc123"` and
commit. The hook passes.

**Proposed fix.** Three alternations in the same expression — a leading
`ENV|ARG` keyword with an optional `=`, a `key: value` form for YAML, and
`[?&]\w*(key|token|secret|password)=` for URL query strings. Same file, no new
mechanism. Unquoted values need a terminator (end of line, whitespace, or `&`),
which is the only part that needs care.

**Closed** — Sprint 023 unit `C3`, same unit and commits as `F-086-S1`
(PR pending 023). Re-measured: `hooks/on_commit.py` now carries
`DOCKERFILE_SECRET`, `YAML_SECRET` and `QUERY_STRING_SECRET` as named patterns
beside the original `SECRET_ASSIGNMENT`, plus a `PRIVATE_KEY_BLOCK` form the
entry did not propose. They are separate compiled expressions rather than
alternations inside one, which keeps each form's terminator rule readable — the
part the entry correctly flagged as the only delicate one.

**Two things this unit produced that the entry could not have known.** First,
the gates found the fix **blocking a harmless file while still passing a harmful
one** (`8896110`), so the existing false-positive exclusions had to be carried
onto all three new forms rather than left on the old one. Second, the unit was
halted at the remediation trigger and reopened as `C3.2` (`c543e70`), which
added a documented `ALLOW_MARKER` bypass; its rule —
`rules/qa_and_testing.md §5 Waiving a secret-scan finding` — landed separately in
`382a912`, after a gate found the marker was claiming a waiver it never applied.
The reasoning: a secret gate with no compliant way to commit a deliberate
example gets tuned down instead of obeyed, and a gate that has been tuned is not
a gate.

**Still open, and not covered by this entry — see `F-023-S4` below.** A literal
`.env` holding live credentials still passes this hook **after** the fix above.
The reason is not that the new forms require quotes — three of them do not. It is
that they are **selected by file type**, and **no form selected for a `.env`
covers an unquoted `NAME=value` at all**: the two that accept unquoted values,
`YAML_SECRET` and `DOCKERFILE_SECRET`, accept them only in their own shapes
(`key: value`, `ENV`/`ARG`), and are never selected for a `.env` regardless.
Selecting them for it would close nothing. `F-023-S4` carries the measurement;
this note exists so a reader of *this* entry does not conclude the gap closed
here.

---

### - [x] `F-086-S3` — `mass-standardizer` orphaned a vendored skill, and has been unusable since

**Evidence.**

```
skills/django-expert-3rd/SKILL.md          20 lines   <- generated stub
skills/django-expert-3rd/skills/SKILL.md  247 lines   <- the vendor's real skill
```

The root `SKILL.md` is a scaffold stub. It says *"(Automatic scaffolding)"* in its
own body, mentions neither the nested vendor file nor `references/`, and is the
one skill loading discovers. The vendor's content is present on disk and
unreachable.

**Consequence, measured across host sprints.** `mass-standardizer` is the
sanctioned auditor of the Three-File Standard (`agents.md §3 enforcement`). The
reporting host has recorded it as **rejected and not run** in every skill
assignment since the sprint that found this — it cannot be trusted against any
skill with nested vendor content until the behaviour changes. The standard's own
enforcement tool has been out of service for six sprints.

**Scope note.** `rules/skills_and_integrations.md §3` forbids editing vendored
skill documentation. The stub is **framework-generated, not vendored**, so
repairing it is in scope; the nested vendor `SKILL.md` must not be touched.

**How to reproduce.** Run `mass-standardizer` against any `-3rd` skill that ships
its own `skills/SKILL.md` and `references/`.

**Proposed fix.** Detect a nested `SKILL.md` before writing a root one, and
either defer to it entirely or emit a root stub whose body links the nested file
and the `references/` directory. Then re-check every `-3rd` skill: this likely
affects each one that ships nested content, not only the one that was noticed.

**Closed** — Sprint 023 unit **`C4.2`**, commit `01d2e15` (PR pending 023),
preceded by unit `C4`, commit `c8f5cd0`, which repaired the auditor. It took two
units and a **human decision** because `C4` established the finding could not be
closed by any unit acting alone — see Correction 3 below. The vendored
`skills/django-expert-3rd/skills/SKILL.md` was **not** touched, as the scope note
requires; the root is now a relative symlink to it.

> **Correction 1 — the entry was narrower than it stated.**
>
> The proposed re-check of *"every `-3rd` skill"* was unnecessary. Re-measured at
> this closing: there are **7** `-3rd` skills and **exactly one** ships a nested
> `SKILL.md`. The entry generalised from a single instance to a suspected class,
> and the class has one member.
>
> **Correction 2 — and wider, in the part that mattered.** The diagnosis
> *"generates a bad stub"* was wrong. `mass_standardizer.py:81` climbed **five**
> `.parent` levels where four are correct, so `manifest_skills.json` resolved
> **outside the repository** in nucleus and host alike. The auditor did not
> produce a bad stub — **it could not run at all**. The reporting host recorded
> it as "rejected and not run" for six sprints and attributed that to the stub;
> the cause was a path. Fixed in `C4` (`c8f5cd0`), where `base_dir` now derives
> from `agents_root()` rather than counting parents.

> **Correction 3 — the Evidence block above is disproved, and this is the one
> that cost the sprint a destructive regression.**
>
> `skills/django-expert-3rd/SKILL.md` was **not** a scaffold stub. It contained
> the template's `(Automatic scaffolding)` sentence, which is what made it look
> like one — and it also carried **three hand-authored governance directives**,
> one of them the mandate `agents.md RA-02 LAZY_SIGNAL_PARADIGM` states.
>
> `C4` acted on this entry's diagnosis and **deleted that file**. The structural
> gate found the loss with `git log -S`; nothing in the diff, the unit's
> docstring or its tests recorded it, and the test written to forbid exactly that
> deletion passed only because its fixture avoided the case. The file was
> restored byte-identical, and the substring licence was replaced by
> **byte-equality against the freshly rendered template** — the only test that
> proves nobody has edited a generated file.
>
> That left the finding genuinely unclosable inside `C4`: deleting the authored
> file is `agents.md §2 destructive_flags`, and copying vendor content into the
> framework's tree is `rules/skills_and_integrations.md §3`. **Both gates
> ratified that reading independently.** `C4` escalated to a human, who decided
> the three directives should be relocated to a new `rules/django_backend_standard.md`
> and the root repointed — which is `C4.2`, and which is why the closure above
> names two units.
>
> **The lesson for this file, not for that skill.** *"It says it is generated"* is
> not evidence that it is generated. This entry's Evidence block asserted a file's
> provenance from its own body text, a repair was built on that assertion, and the
> repair destroyed authored governance content. `A finding whose repair touches a
> generator that writes documentation is not low-risk`, whatever severity the
> finding itself carries — this one was filed as a skill-scaffolding nuisance.

---

### - [x] `F-093-N1` — the nucleus cannot satisfy its own entry-point rule

**Evidence.** `agents.md:10`

```
| **Entry Point** | Every session MUST start by reading `docs/0_SYSTEM_OVERVIEW.md`. |
```

`workflows/start_workflow.md` Phase 0 `read_ruleset` implements it: *"read
`agents.md` and `docs/0_SYSTEM_OVERVIEW.md` to adopt current governance."*

This repository has no `docs/0_SYSTEM_OVERVIEW.md`. The only match in the tree is
`docs/standards/templates/SYSTEM_OVERVIEW_TEMPLATE.md`, which is the template
hosts are given.

**Consequence.** In nucleus mode the mandatory entry point resolves to nothing.
Combined with the absence of `docs/active_state.json` here — correct and
deliberate, since `agents.md §5` states the nucleus traces its own work through
branches, pull requests and `CHANGELOG.md` — **`agents.md` is the only file a
nucleus session is guaranteed to read.** That is why this findings file is
announced from `agents.md §0` rather than left to be discovered.

**How to reproduce.** `find . -iname "*SYSTEM_OVERVIEW*"` at the repository root.

**Proposed fix.** Either write the nucleus's own `docs/0_SYSTEM_OVERVIEW.md`, or
declare the exception in `§0` the way `§5` already declares that the nucleus has
no `docs/sprints/` hierarchy. The second is one sentence and consistent with how
the other nucleus-mode exception is handled; the first gives nucleus sessions the
same entry point every host gets.

**Closed** — Sprint 023 unit `C6`, commit `0baa196` (PR pending 023). The second
option was taken, with one addition the entry did not ask for: declaring the
exception is not enough on its own, because a session that learns the mandatory
entry point does not exist still has nothing to read. `agents.md §0` and
`start_workflow.md` `read_ruleset` therefore **name the substitute** —
`agents.md` plus the generated `docs/guides/WORKFLOWS_STEP_MAP_GUIDE.md`. The
evidence for adding it: **sessions #2 through #5 of Sprint 023 each hit the gap
and each re-derived the same substitute independently.** An exception that says
only "this does not apply here" costs every session the same rediscovery.

> **A caveat on that count, for whoever verifies this entry.** `0baa196` wrote
> *"five consecutive sessions"* into `agents.md` and *"sessions #2 through #5"* —
> four — into `workflows/start_workflow.md`, in the same commit. The two
> statements have not been reconciled in the nucleus. The enumerated form is used
> above because it names which sessions and can be checked; the aggregate cannot.

**A second defect surfaced from the same premise.** This entry observes that
`agents.md` is the only file a nucleus session is guaranteed to read. Working
that observation found the nucleus `.claude/` bridge had been installed once and
never refreshed: `commands/` held 13 files and `.claude/commands/agents/` held 11
stale symlinks, so `/agents:reconcile`, `/agents:harden` and `/agents:revdoc`
**were not invocable in the nucleus** — including the one `start_workflow.md`
`drift_check` mandates on exit 2 — beside a dangling link to a deleted
`skeleton.md`. It had been that way for a month. The cause was a belief, held
across four documents, that `nucleus_neutrality` prohibited the bridge step;
it prohibits *structural scaffolding*, and a bridge install is not that. Fixed
in the same unit, and re-measured at session #7: **13 of 13, no dangling entry.**

### - [x] `F-093-N2` — a mandatory close step crashes in every host

**Evidence.** `scripts/check_readme_counts.py:47`

```python
lambda: len([p for p in Path("skills").iterdir() if p.is_dir()]),
```

`Path("skills")` is relative to the working directory. In the nucleus that
resolves; in a host the skills live at `.agents/skills/` and the path does not
exist, so the script raises `FileNotFoundError` and exits **1**.

`close_workflow.md` Phase 2 `readme_counts` names this script as a step of every
session close and says it "**Exits `2` on drift**". In a host it exits 1 without
having counted anything — a different code for a different reason, which is why
nobody reading the workflow would recognise the failure as environmental.

**How to reproduce.** Run it from the root of any host that pins this submodule.

**Consequence.** The step has never passed in a host close. Either it was skipped,
or its failure was read as drift it never measured. Both are the shape this
document keeps describing: a control whose verdict depends on where it was run.

**Proposed fix.** Resolve the counted paths against the script's own location
rather than the working directory — the same nucleus/host asymmetry
`close_workflow.md` already handles explicitly for `docs/sprints/`, `memory/` and
the Entry Point anchors. If the counts are meaningful only in the nucleus, the
workflow should say so and the script should exit 0 with that statement in a host,
rather than crashing.

**Found by** running the close protocol, not by reading it.

**Closed** — Sprint 023 unit `C1`, commit `3954692`, on top of `C0.3` (`9279a01`)
which created `scripts/_root.py` (PR pending 023). The first option was taken:
paths resolve against the script's own location, via a single `agents_root()`
definition rather than a rewrite at each call site.

> **Correction — the entry understated its own scope, and the obvious repair
> would have made things worse.**
>
> **Wider.** It names one counter. In fact **all five** counters use relative
> paths, **and so does `README = Path("README.md")`** — the file the counts are
> compared against. The reason only `skills` was visible is that `glob()` over
> an absent directory returns empty rather than raising, so the one `iterdir()`
> call crashed first and **the exception masked the other four**.
>
> **And the natural fix is a trap.** Wrapping `iterdir()` in `try/except` —
> which is what "stop the crash" suggests — converts the failure into
> `no declared count found` ×5 and exit `2`. That is **false drift in every
> host**, and it is worse than the crash, because a crash is recognisably
> environmental while a `2` reads as a measured verdict. This is the same shape
> as `F-087-P1`, one layer down: absent evidence rendered as a finding.
>
> Recorded because the entry's own framing — *"a mandatory close step crashes"* —
> invites exactly the repair that would have shipped the worse defect.

### - [x] `F-093-G1` — the Double-Gate has no severity class, so a round cap cannot fire

**Provenance.** Reported by a host under `agents.md §4 feedback_upstream`. Genericized
per `RA-15`: no host project name, no absolute paths, no host business logic.
**Not** one of the original seven: those were verified against `v4.4.0`. This
entry was reproduced against `ec82c23` (`v4.11.0` plus the post-release seal
commit) on 2026-08-25, **before** any patch. The three-verdict split **landed
in Sprint 031** (`ai-sprint/031`, `scripts/check_gate_log.py`, `RA-17`). Do not
re-open this entry.

**Evidence.** `rules/qa_and_testing.md` §4, `agents/qa_agent.md` (`rejection_trigger`),
`agents/tester_agent.md`, `workflows/pipeline_workflow.md` Phase 7, `workflows/remediation_workflow.md` Phase 0.

The Double-Gate has two outcomes: proceed, or reject. Rejection of the same
logic block three times in a row invokes remediation (`>3 consecutive times`).
There is no third verdict, and no rule that says which finding is a merge-blocker
and which is recorded and shipped.

A host convention of "two rounds per gate" existed only in that host's sprint
artifacts. It is not in this nucleus. Raising or lowering a round number does not
close the gap: a cap that limits *new* work cannot fire if every documentary
nit is classified as the sprint's charter.

**How it surfaces.** A host sprint whose mechanism was complete at its second
commit spent eight gate rounds against that two-round convention — six structural,
two functional. The remaining seven rounds were about what documents *claimed*
about the mechanism. Each remediation added surface the next round found.
Several round-2 blockers were inaccurate comments in a Makefile: correct to fix,
and not reasons to hold a merge.

The same shape already appeared inside this nucleus: Sprint 023 unit `C8` was ten
checkbox ticks in Markdown, classified low-risk, and cost 5 gate rounds and 4
rejections that were all false claims. Sprint 023 `C6` stated the durable split
—*correct the documents that instruct; annotate the records that testify*— and
routed it to `extract_workflow` / `agents.md` §7 rather than applying it. It is
not a rule the gates can apply today.

**Cost.** Every host pays it on every sprint whose gates are allowed to reject
on documentary claims. Round count, not defect class, becomes the runtime. The
remediation workflow does not help: it triggers on the *same logic block* rejected
three times, not on seven distinct documentary findings across eight rounds.

**What not to do.**

- Do not encode "max N rounds" as the fix. The reporting host already had N=2
  and it did not fire.
- Do not raise the three-strikes remediation threshold. That path nukes the
  workspace; it is the wrong instrument for a stale comment.
- Do not treat this as host policy. A host cannot classify what `qa_agent` and
  `tester_agent` will reject; those profiles live here.
- Do not fold it into Sprint 029 (`documentation-truth`) or 030
  (`token-economy-enforcement`). That is the same category error as carrying
  `F-023-S4` as a rider on a themed sprint. Destination: `docs/roadmaps/core/pipeline/021-030-program-queue.md` carried section `F-093-G1` → first sprint of the next program (`031` `gate-verdict-classes`).

**Proposed fix.** Give the Double-Gate a third, named verdict — `RECORD` (or
`CARRY`) — and a rule the gates apply before they reject:

| Class | Verdict | When |
| :--- | :--- | :--- |
| Unmet charter | REJECT (blocks merge) | The sprint does not do what its plan/ADR says; a gate claims coverage a probe refutes; functional suite red; secret; missing `task_scope.md` |
| Instructing document is wrong | REJECT until the instructing document is corrected | The file that *tells an agent what to do* (`agents.md`, `rules/`, `workflows/`, a skill `SKILL.md`) states a false procedure |
| Testifying record is wrong | RECORD and ship | Sprint logs, comments, Makefile remarks, claims about a mechanism that already works. Annotate the record; do not open another round |

Done-criterion: `rules/qa_and_testing.md` §4 names the three verdicts; both gate
profiles emit one of them; a host sprint whose only remaining findings are
testifying-record inaccuracies can close after round 1 without a remediation
loop. The Sprint 023 `C6` sentence becomes the rule, not a log line.

**Reproduced 2026-08-25 against `ec82c23` (commands, not memory).**

| Check | Result |
| :--- | :--- |
| `grep -nE 'APPROVED\|REJECTED\|RECORD\|CARRY' rules/qa_and_testing.md` | **empty** — §4 names a Structural Halt and a Functional Lock, then the Remediation Loop; it never names a verdict set |
| `grep -n rejection_trigger agents/qa_agent.md agents/tester_agent.md` | `qa_agent.md:20` *"forcefully rejects"*; `tester_agent.md:21` *"forcefully rejects"* — binary bounce, no third class |
| `grep -n consecutive workflows/pipeline_workflow.md workflows/remediation_workflow.md` | Phase 7: third consecutive rejection of the same logic block → remediation; Phase 0: `>3 consecutive times` — same-block trigger, not a severity class |
| `grep -n 'instruct; annotate' agents.md rules/qa_and_testing.md` | **empty** in both |
| `grep -n 'documents that instruct' docs/sprints/023-core-pipeline/task_scope.md` | **two hits**, lines 714 and 817 — the C6 sentence still has no home in `agents.md` §7 (RA-01…RA-16 only) or in `rules/qa_and_testing.md` |

**Closed** — *not closed.* Do not tick this box against a sprint that only
mentions the sentence. Tick it when §4 names the three verdicts and both gate
profiles emit one of them.

---
## Added by Sprint 023 — measured against the tree, not against `v4.4.0`

Three items that did **not** come from a host: the nucleus found them in itself
while repairing the section above. They are recorded in this file rather than in
a sprint log because they are framework-class under
`agents.md §4 feedback_upstream` — every host inherits them, and a sprint log is
not where a host looks.

**Their provenance differs, and the difference is not cosmetic.** `F-023-D5` was
opened and closed by this sprint. `F-023-S4` was opened by it and closed by
hotfix `H-002`.
`F-021-A2` was **declared** in the sprint's own premise — written before any unit
ran — and Sprint 023 unit `C5` restated it rather than discovering it; it is listed here
because this is where an open framework-class item belongs, not because this
sprint found it.

### - [x] `F-023-D5` — the 26 dependency alerts are documentation being scanned as a lockfile

**Provenance: the third of the three measurement corrections**, and the only one
that did not correct an entry in this file. It corrects a count that was being
carried as nucleus security debt.

**What was believed.** 26 Dependabot alerts, 19 of them high, standing against
this repository and treated as exposure the nucleus carried.

**What reproduction found.** All 26 come **entirely** from
`requirements-freeze.txt`, and **no install path reads that file**:
`start_workflow.md` installs `requirements-core.txt` (1 package), and the
skillopt stack installs `requirements-skillopt.txt` (3 packages, on demand).
`skills/skillopt/SKILL.md` referred to the freeze only as something *"visible in
`requirements-freeze.txt`"* — it named the file without ever declaring it an
install input, which is the ambiguity this finding turns on. The file was a
transitive-closure snapshot — documentation — sitting in a filename the scanner
reads as a lockfile.

**Why it could not be fixed by configuration.** Dependabot **alerts cannot be
excluded by path**; `.github/dependabot.yml` governs *updates*, not *alerts*.
So the fix is the name: the file became
`docs/audits/SKILLOPT_TRANSITIVE_CLOSURE.md`, a git rename with the content in a
code block, and `skills/skillopt/SKILL.md` updated to point at it.

**This does not claim there is no exposure** — it changes whose debt it is. A
host that installs the skillopt stack resolves its own dependencies and owns the
result.

**Closed** — Sprint 023 unit `C7`, commit `d290ba7` (PR pending 023), a git rename
that cleared both gates on the first round.

---

### - [x] `F-021-A2` — the role map has eight profiles that can write and no implementer

**Evidence (as opened).** `agents/devops_agent.md` declared the gap after
Sprint 023 `C5`. Of the profiles then in `agents/`, **8** held `Write`/`Edit`
on their `tools:` line and none was an implementer.

**Consequence, measured over one sprint.** Every unit of Sprint 023 was authored
by the lead session, because there is no profile to dispatch authoring to. The
work that dispatched gates then caught is work the author could not reach: in
`C4` they found the unit had **deleted hand-authored governance content**, and
that the test written to forbid exactly that deletion passed only because its
fixture avoided the case. Neither was found by re-reading — the deletion was
found with `git log -S` against a file the author had already read, and a false
count in the unit's own docstring was found by re-measuring.

**Why Sprint 023 did not fix it.** Splitting an implementer profile is a role-map
redesign, not a line change, and it should not ride on a finding about a
different role's tool list.

**How to reproduce.** Read the `tools:` frontmatter line of each profile, and
match `Write`/`Edit` **as whole list items**:

```bash
for f in agents/*.md; do
  grep -m1 '^tools:' "$f" | grep -qE '(^|[ ,])(Write|Edit)([ ,]|$)' && basename "$f"
done
```

Returns 8. Two narrower forms both fail, in the same way and by one:

| Form | Returns | Why it is wrong |
| :--- | :--- | :--- |
| `grep -l 'Write' agents/*.md` | **10** | Matches `TodoWrite` in `agents/principal_agent.md`, and matches the word in body prose (`agents/tester_agent.md`) |
| `grep -m1 '^tools:' \| grep -qE 'Write\|Edit'` | **9** | Scoped to the frontmatter, which removes the prose match — but `Write` is still a substring of `TodoWrite`, so `principal_agent` survives |

`agents/principal_agent.md` reads `tools: Read, Glob, Grep, TodoWrite`, and that
role explicitly does not write. **This entry published the second form and
asserted 8**, which is the failure this file exists to record: a recipe carrying
the exact defect its own prose warns against. The word-boundary form above is
what the count of 8 rests on, and it was reached by checking profile by profile
rather than by trusting either command.

**Closed** — Sprint 033 (`ai-sprint/033`). Re-measured 2026-08-25 against the
branch: the recipe returns 8 names **including** `implementer_agent.md` and
**excluding** `devops_agent.md`; `agents/implementer_agent.md` declares
`tier: author` / `model: sonnet` / Write+Edit items; `tests/test_implementer_role.py`
4 passed; `ADR-0009` accepted. Pin commit: `6da3ad0`.

### - [x] `F-023-S4` — a literal `.env` still passes the commit hook, after the secret gate was repaired

**It defeats `agents.md RA-09 SECRET_SOVEREIGNTY`**, and it **survived** the fix
recorded under `F-086-S1`/`F-086-S2` above.

**Evidence — re-measured on the repaired tree at Sprint 023 session #7:**

```python
>>> find_hardcoded_secret('API_KEY=<28-char value>\n', Path('.env'))
None                                    # unquoted — the form a .env file uses
>>> find_hardcoded_secret('API_KEY="<28-char value>"\n', Path('.env'))
'API_KEY'                               # quoted — caught
>>> Path('.env').suffix
''                                      # not '.env'
```

**Two independent mechanisms, and a file need only beat one of them:**

| # | Mechanism | Why it misses |
| :--- | :--- | :--- |
| 1 | The forbidden-extension branch | `Path(".env").suffix` is `''`, not `".env"`, so the branch never fires on the one filename it exists to catch. `.env.production` is worse: its suffix is `".production"` |
| 2 | **Form selection**, not quoting | `secret_forms_for(Path('.env'))` returns `SECRET_ASSIGNMENT`, `QUERY_STRING_SECRET` and `PRIVATE_KEY_BLOCK`. Of those, only `SECRET_ASSIGNMENT` addresses the `NAME=value` shape at all — and it is the **one** form of the five that requires a quoted value. The two forms that *do* accept unquoted values, `YAML_SECRET` and `DOCKERFILE_SECRET`, accept them **each in its own shape** (`key: value` and `ENV`/`ARG`) and not in `NAME=value` — and both are gated on file type and never selected for a `.env`. **Selecting those two forms for `.env` would therefore close nothing**; see the Proposed fix |

> **Read mechanism 2 carefully before repairing it.** The obvious diagnosis —
> *"the gate's patterns require quotes"* — is **false**, and this entry stated it
> that way until the Tester gate measured it. Three of the four named forms match
> unquoted values today:
>
> ```
> SECRET_ASSIGNMENT      unquoted -> no match
> DOCKERFILE_SECRET      unquoted -> MATCH
> YAML_SECRET            unquoted -> MATCH
> QUERY_STRING_SECRET    unquoted -> MATCH
> ```
>
> Repairing on the false diagnosis means adding quote-optionality to four
> patterns where three already have it, and still shipping the bug — because the
> bug is in **which forms are selected for the file**, not in what the forms
> accept.

**Wider than `.env`.** The `NAME=value` unquoted shape is missed in **every**
file type, because no selected form covers it:

```
.env         API_KEY=<28-char value>  -> None
settings.py  API_KEY=<28-char value>  -> None
app.yml      API_KEY=<28-char value>  -> None    # YAML_SECRET needs `key: value`
Dockerfile   API_KEY=<28-char value>  -> None    # DOCKERFILE_SECRET needs ENV|ARG
```

**How to reproduce.** Stage a `.env` containing `API_KEY=<a credible value>` and
`DB_PASSWORD=<a credible value>` and commit. `audit_secret_shielding()` returns
`True` and the commit is allowed. `prod.env` blocking while `.env`,
`.env.production` and `.env.local` pass is the sharpest demonstration of
mechanism 1.

**Two traps when reproducing, in opposite directions.** Use a value that is not a
documented placeholder — the gate correctly rejects AWS's own `…EXAMPLEKEY`
quoted *and* unquoted, and testing with it yields a false negative that looks
like this finding. And do not test with a PEM block or a URL query secret: both
**are** caught in a `.env` (`PRIVATE_KEY_BLOCK` and `QUERY_STRING_SECRET` are
selected for it), so testing with either yields the inverse trap — a blocked
commit, read as the finding failing to reproduce.

**Proposed fix.** Two changes, and the second is the one the false diagnosis
hides. Match `.env` and its variants **by name**, the way `C3` already taught the
auditor to match `Dockerfile` — a suffix test structurally cannot see a filename
that begins with its own dot. And add a `NAME=value` form with an
end-of-line terminator to the set selected for **every** file type, since that
shape is currently covered nowhere.

**Provenance.** Found by a dispatched `tester_agent` while gating `C3`, end to
end rather than by reading the pattern, and correctly refused as a rider on that
unit: `C3`'s declared scope was the file list and three named alternations, and
this is neither. It then survived **three** sessions as *routed, unowned* —
which is the same shape as the loss this whole file was written to repair.

**Closed** — Hotfix `H-002`, branch `hotfix/H-002`. Both measured mechanisms
closed: `is_forbidden_secret_file` matches `.env` / `.env.local` /
`.env.production` by name (and still matches `prod.env` by suffix);
`.env.example` remains the sanctioned RA-09 template. `UNQUOTED_ASSIGNMENT`
(`NAME=value` with an end-of-line terminator) is selected for every file type.
Quote-optionality was **not** added to `SECRET_ASSIGNMENT`. Re-measured:
`find_hardcoded_secret` on unquoted `API_KEY=<LIVE>` against `Path('.env')`
returns `'API_KEY'`; the same line is detected in `settings.py`, `app.yml`
and `Dockerfile`; lookups (`config["EMAIL_HOST_PASSWORD"]`) and placeholders
still miss. `tests/test_on_commit.py`: 152 passed.

---

## Added by Sprint 026 — measured against the tree, not against a host report

Three items, found by the framework's own Agent Assignment phase, Phase 4
tier-audit pass, and Hito 1 census execution respectively — none of the three
while a host was running the pipeline and none while repairing another entry.
Recorded here, not folded into the Sprint 023 section above, because their
provenance is a different sprint and this file's own convention (see
`F-021-A2`'s provenance note) treats provenance as load-bearing rather than
cosmetic. Framework-class under `agents.md §4 feedback_upstream`: every host
that dispatches `qa_agent` or `tester_agent` inherits `F-026-A1`; every host
that dispatches a `mechanical`-tier role at a difficulty its default does not
fit inherits `F-026-A2`; every host whose checkout runs `hooks/on_init.py`
inherits `F-026-A3`.

### - [x] `F-026-A1` — two gate profiles are assigned writes their own `tools:` grant refuses, and one already claims the capability in its own description

**Evidence.** `agents/tester_agent.md:3-4`:

```
description: Test Verifier. Use this agent as the second Double-Gate review pass (after QA Agent) to write and execute unit/integration tests against an in-memory DB, and to bounce code back for remediation on functional failures.
tools: Read, Glob, Grep, Bash
```

Its own `description` line asserts a write — "write ... unit/integration
tests" — as half the role. Its `tools:` line holds neither `Write` nor
`Edit`, so the profile cannot create the artefact its own frontmatter says it
produces.

`agents/qa_agent.md:4` carries the identical grant — `tools: Read, Glob, Grep,
Bash` — and its own `description` does not itself claim a write. The same
contradiction reaches it one layer down, at the point a plan assigns it work:
`docs/sprints/026-core-pipeline/agent_assignment.md:190-204` ("Disagreements
found," item 2) records that Sprint 026's own design (`Design §D9`) assigned
`G1.q`, `G1.t` and `A3` — verdict writes into
`docs/sprints/026-core-pipeline/SPRINT_LOG.md` — to `qa_agent` and
`tester_agent`, neither of which can perform the write under its `tools:`
line. The same note names the authority the assignment contradicts:
`config/artifact_registry.json:33-39` declares `SPRINT_LOG.md`'s `role` as
**Orchestrator** (`agents/orchestrator.md`, which does hold `Write`/`Edit`),
not either gate. `Design §D9` names the registry as its own cited basis for
the sprint directory and then diverges from what the registry says.

**Distinct from `F-021-A2`, cross-referenced and not folded in.** `F-021-A2`
(above, open) states that 8 of 13 profiles hold `Write`/`Edit` and none is an
implementer — a gap in the role map. This is the inverse defect: a profile
that describes, or is assigned, a capability its own frontmatter refuses.
`F-021-A2` closes by adding a role; this closes by making description or
assignment agree with the grant, in whichever direction is correct. The two
fixes do not overlap and neither entry substitutes for the other.

**Do not resolve this by granting `Write` to the gates.** `qa_agent` and
`tester_agent` both declare `tier: gate` (`agents/qa_agent.md:6`,
`agents/tester_agent.md:6`), and their read-only grant is sound design — a
gate that can edit what it judges is not a gate. The defect is in the
description (`tester_agent.md`) or in the assumption that the gate authors the
artefact it verifies (both profiles, via `SPRINT_LOG.md`), not in the grant.
Two candidate resolutions, not chosen between here:

1. Correct each profile's `description` / `Profile Rules` to state what it
   actually does — verify and reject, never write — and route every write it
   currently implies (test files, verdict lines) through a profile that holds
   `Write`/`Edit`.
2. Formalize routing through an authoring profile as the design: the gate
   produces the verdict, a writing profile transcribes it.
   `config/artifact_registry.json` already names `SPRINT_LOG.md`'s `role` as
   Orchestrator, which is evidence the second reading was already the
   intended design somewhere in the corpus — the profile prose in
   `agents/qa_agent.md`, `agents/tester_agent.md`, and the plan that assigned
   `G1.q`/`G1.t`/`A3` never caught up to it.

**How it was found, which says something about which controls work.** It
surfaced at Phase 4.1 of Sprint 026
(`docs/sprints/026-core-pipeline/agent_assignment.md`), when the Agent
Orchestrator assigned every unit to a named role and reconciled each against
the profile's actual `tools:` frontmatter. It did not surface in the three
prior sprints that dispatched the same two roles:
`docs/sprints/023-core-pipeline/agent_assignment.md`,
`docs/sprints/024-core-pipeline/agent_assignment.md` and
`docs/sprints/025-core-pipeline/agent_assignment.md` name neither a
disagreement nor a `Write`/`Edit` check (`grep -in
'disagreement\|write/edit' docs/sprints/02{3,4,5}-core-pipeline/agent_assignment.md`
returns nothing). An assignment phase that checks the grant is what caught
it; reading the profile was not enough, in three prior readings, because the
profile's own prose is the thing that is wrong.

**Concrete consequence, measured on this sprint, not hypothetical.**
`docs/sprints/026-core-pipeline/task_scope.md:19-38` records the affected
units under the assigned map: `P8.1`, `P9.2`, `P4.1` and `A2` target
`tests/`; `G1.q`, `G1.t` and `A3` target verdict writes into `SPRINT_LOG.md` —
seven line items in total. Under the profile map as written, every one of
them is assigned to a role that cannot perform the write.
`docs/sprints/026-core-pipeline/task_scope.md` records the workaround the
human chose **for this sprint only**, as a declared deviation: `tests/`
writes reassigned to `devops_agent` (already holding `Write`/`Edit` on
`scripts/`/`hooks/` per `F-086-A1`, treated as a sibling tree for this sprint
only, with `agents.md §6` explicitly **not** amended), and gate verdicts
routed as `<gate role> (verdict) → orchestrator (transcribes)`. Record this
as the sprint-local workaround it is, not as the framework fix — the
framework fix is the open question two paragraphs above.

**How to reproduce.**

```bash
for f in agents/tester_agent.md agents/qa_agent.md; do
  echo "== $f =="
  grep -m1 '^description:' "$f"
  grep -m1 '^tools:' "$f"
done
grep -n '"filename": "SPRINT_LOG.md"' -A6 config/artifact_registry.json
```

The first loop shows `tester_agent.md`'s `description` naming a write its
`tools:` line refuses, and shows `qa_agent.md` carrying the same read-only
grant. The second command shows `SPRINT_LOG.md`'s registered `role` is
`Orchestrator`, not either gate.

**Closed** — Sprint 027 Ola 0 units `A1` / `A1.1` / `A1.2`, commits `c7a66ca`
(`tester_agent`), `33f1bb2` (`qa_agent`), `4da3435` (`orchestrator`) (PR pending
027). Option 2 taken: gates stay read-only; descriptions no longer claim writes;
`verdict_routing` / `gate_transcription` route Phase 7 ledger lines through
Orchestrator. Re-measured: `grep -m1 '^description:\|^tools:'
agents/tester_agent.md agents/qa_agent.md` — no write claim; both `tools:` lines
remain `Read, Glob, Grep, Bash`; `orchestrator.md` holds `Write, Edit` and
`gate_transcription`.

---

### - [x] `F-026-A2` — `tier_escalation` shipped in `v4.7.0`, lay dormant for three sprints, and fired in Sprint 026 only because a human noticed a missing column

**Closed in Sprint 030** by `scripts/check_task_scope.py` (invoked from
`pipeline_workflow.md` Phase 4.3, `close_workflow.md` Phase 2.6, and
`Makefile` `verify` via `--current-sprint`). Choice taken: candidate (1) from
this entry — Model/Effort become a testable artifact; mechanical+high without
escalation/keep exits `2`. Historical sprints before 028 skip.

**Re-measure (closed):**

```bash
python3 scripts/check_task_scope.py --sprint-dir docs/sprints/024-core-pipeline; echo $?
# → 0 (skip)
# Fixture: Cursor task_scope claiming Model/Effort but omitting those columns → exit 2
```

**Evidence.** `agents/token_economy_agent.md:21`:

```
| **Domain** | `tier_escalation` | When a task's difficulty diverges from its role's default — the `mechanical`-tier profile asked to author a deployment artifact — the role **proposes** the escalation in `task_scope.md`, the record notes it, and the human sees it. This is the sanctioned exception, and it is a declaration rather than a dispatch. |
```

This row shipped in **Sprint 022** (closed as upstream lead `#12`, above), released
as **`v4.7.0`** — `CHANGELOG.md:36`, the same `### Changed` entry that gives
`token_economy_agent` its three charter rows (`tier_ownership`,
`tier_escalation`, `no_selector_agent`). `task_scope.md` is the artifact the
row itself names as where the declaration lives.

**Reproduced against three sprints, and dormant in all three.**

```bash
grep -inE 'tier|model' docs/sprints/024-core-pipeline/task_scope.md
grep -inE 'tier|model' docs/sprints/025-core-pipeline/task_scope.md
```

Both return nothing — `024` and `025` do not mention tiers at all. `023` does
discuss tiers, but as a finding about attribution, not an exercised
escalation: `docs/sprints/023-core-pipeline/task_scope.md:97` records, **Unrouted**,
that *"the declared tier and the model that actually ran are not the same
fact"* — a real defect, correctly left unresolved by that sprint because it is
not the `tier_escalation` row and folding it in would have misfiled it.

> **Correction — this entry's own first pass measured a moving target, and
> the conclusion it drew was false.** The draft version of this entry, written
> before this correction, reported that Sprint 026 *also* left the mechanism
> dormant — reproduced by grepping
> `docs/sprints/026-core-pipeline/task_scope.md` for `escalat|sonnet|haiku`
> and finding nothing. That grep was accurate at the moment it ran and wrong
> about the sprint, because the file was **being written by the
> `rule_validator` concurrently with this file being read** — a collision
> `agents.md §2 no_interference` exists to prevent, missed here because the
> dispatch checked for concurrent *writes* to this register, not concurrent
> *reads* of a file still being written elsewhere. Re-run after both writes
> completed:
>
> ```bash
> grep -icE 'escalat' docs/sprints/026-core-pipeline/task_scope.md
> ```
>
> Returns **18**, not 0. `docs/sprints/026-core-pipeline/task_scope.md:75`
> carries the section `## Declared escalations — token_economy_agent audit,
> transcribed per its tier_escalation charter row`, and lines 92-96 carry the
> five-row table — `P8`, `P4`, `P9`, `P4.2`, `P4.0`, each `mechanical/haiku →
> author/sonnet` (`P8` additionally `effort medium`), each with a stated
> justification. Lines 98-101 record the inline `Assignee` annotation applied
> to those five rows in the sprint's own Work table, and each of the five now
> reads there as `devops_agent — escalated (mechanical/haiku → author/sonnet…;
> see Declared escalations)` — confirmed directly at
> `docs/sprints/026-core-pipeline/task_scope.md:153,225,261,263,305`. **Sprint
> 026 did exercise `tier_escalation`, and it is the first sprint to do so.**
> The lesson is the register's own rule 1 applied to opening an entry, not
> only to closing one: a report is not a measurement, and neither is a
> measurement taken while its target is still being written.

**The dormancy is three sprints, not four — and Sprint 026 breaking it does
not close the gap.** `023`, `024` and `025` each carried the same structural
condition the row exists to catch — `devops_agent`, `mechanical` tier,
assigned units both `023`'s own finding (line 97, above) and `026`'s later
audit treat as harder than the tier's default — and none produced a
declaration. `026` is the first exception, and it is a sharper finding than
total dormancy, not a milder one: **a dormant mechanism might be broken; this
one is demonstrably functional and still went unused for three sprints.**
Measured, per `docs/sprints/026-core-pipeline/task_scope.md:103-108`:
`devops_agent` carries **high** risk on 22 of the sprint's 67 rows, and only
the five named above were escalated — the other 17 were audited and kept
`mechanical` on stated grounds, not skipped.

**The trigger was a human noticing an absent column, not a control.** Per
`docs/sprints/026-core-pipeline/task_scope.md:75-86`: a human noticed
`task_scope.md` carried no model or tier column and asked; `token_economy_agent`
(owner of the tier map, `tier_ownership`) then audited all 67 units and
proposed the five escalations; `token_economy_agent` holds no `Write`/`Edit`
of its own, so `rule_validator` transcribed the audit into `task_scope.md` —
the same issues-decides/transcribes pattern `task_scope.md`'s gate-verdict
deviation already used. No gate, check or protocol step surfaced the gap in
any of the three prior sprints, and none is what surfaced it here either.

**Why this belongs beside `RA-16` rather than inside it.**
`agents.md RA-16 INVOCATION_COVERAGE` exists for exactly this failure shape —
*"a mechanism nothing calls is a regression, not a pending feature"* — and it
is enforced: `scripts/verify_references.py check (d)` (`:177-204`) walks
`workflows/*.md` and `scripts/*.py`, rejecting any file missing `invoked_by:`
with no exception. That walk is scoped to two directories; `agents/*.md` is
folded into the same check's text corpus only as a source of references to
verify (`:186-190`), never as a set of mechanisms that must themselves declare
an invoker. `tier_escalation` is a table row inside
`agents/token_economy_agent.md`, not a workflow, script, skill or hook — there
is no `invoked_by:` field for a charter row, and no glob in `check (d)` that
would find one if there were. **`RA-16` covers mechanisms that can declare an
invoker; it says nothing about obligations that can only be remembered** — by
a human or an agent, at Phase 4.3, rereading a profile nobody is prompted to
reread. This is that class's first confirmed member with a proof that it can
work when invoked, not only a proof that it can lie dormant; whoever picks
this up should ask how many others there are.

**`F-021-A2` is why the escalation was needed, not why it went unused.**
`agents.md §6` names `devops_agent` **"Sole holder of `Write`/`Edit` for the
framework-root `scripts/` and `hooks/` trees"**, and `F-021-A2` (above, open)
states the wider gap: 8 of 13 profiles hold `Write`/`Edit` and none is an
implementer. Because no `author`-tier profile holds `Write`/`Edit` on
`scripts/`/`hooks/`, every code unit those trees produce — regardless of
difficulty — is authored by the one `mechanical`-tier profile that can write
them at all; `tier_escalation` is the sanctioned way to compensate for that
*without* redesigning the role map, by escalating the **model** `devops_agent`
runs on for one task while its jurisdiction stays put — confirmed exactly at
`docs/sprints/026-core-pipeline/task_scope.md:77-79`, "Assignee and
jurisdiction are unchanged for every row below… each entry here is a model
escalation for one task, not a reassignment." So `F-021-A2` is not a blocker
that left `tier_escalation` with nowhere to route — Sprint 026 shows the
route works. `F-021-A2` is the reason the same structural condition (a
`mechanical`-tier profile absorbing every `scripts/`/`hooks/` unit,
high-risk ones included) recurred in all four sprints, and the reason the
compensating mechanism had three chances to fire before it did.

**Distinct from, and meeting, both open findings above.** `F-021-A2` is the
missing implementer role — the reason `devops_agent` carries every
`scripts/`/`hooks/` unit regardless of difficulty. `F-026-A1` is two gate
profiles assigned or described writes their own grant refuses. This is a
charter obligation that worked exactly once, unprompted by anything but a
human's question. Three different defects, meeting on the same rows: Sprint
026's five escalated units are `devops_agent` work only because of
`F-021-A2`, escalated only because a human asked rather than because
anything checks for it (`F-026-A2`), on a profile that the same sprint also
routed gate-adjacent writes to because the actual gate profiles cannot hold
them (`F-026-A1`).

**Two candidate directions, named and not chosen between** — choosing is a
governance decision behind `agents.md §2 triple_lock`:

1. Make the declaration a testable artifact — for example a `Tier`/`Model`
   column `task_scope.md`'s own shape check can require whenever `Risk`
   diverges from the assignee's declared default, so the absence is a
   deterministic finding rather than something a human has to notice and ask
   about.
2. Fold the tier-difficulty check into a phase's stated deliverable —
   `rule_validator`'s own Phase 4.3 audit is already the pass that produced
   `F-026-A1` by reconciling assignment against grant, and is the same pass
   that transcribed Sprint 026's five escalations; reconciling assignment
   against tier in the same pass would make the check's own declared scope,
   not a human's memory, the thing that fails loudly when the reconciliation
   is skipped.

**How to reproduce.**

```bash
grep -n "tier_escalation" agents/token_economy_agent.md
grep -inE 'tier|model' docs/sprints/024-core-pipeline/task_scope.md docs/sprints/025-core-pipeline/task_scope.md
grep -n "Unrouted" docs/sprints/023-core-pipeline/task_scope.md
grep -icE 'escalat' docs/sprints/026-core-pipeline/task_scope.md
sed -n '75,101p' docs/sprints/026-core-pipeline/task_scope.md
sed -n '177,209p' scripts/verify_references.py
```

The first returns one row, the charter declaration. The second returns
nothing for either sprint. The third returns the attribution finding at
`023-core-pipeline/task_scope.md:97`, not an escalation. The fourth returns
`18`. The fifth shows the `## Declared escalations` section and its five-row
table. The sixth shows `check_invocation_coverage` scoped to `workflows/` and
`scripts/`, never `agents/`.

---

### - [x] `F-026-A3` — `hooks/on_init.py` hardcodes host-relative paths, and the resolver that exists for exactly this class of problem goes unused

**Evidence.** `hooks/on_init.py:13-23`:

```python
CONFIG_PATH = Path(".env")
ENV_TEMPLATE = Path(".env.template")
BRIDGE_LOCK = Path(".agents/.claude_bridge.lock")
INSTALL_SCRIPT = Path(".agents/scripts/install.py")

BRIDGE_ANCHORS = [
    Path(".claude/commands/agents/start.md"),
    Path(".claude/agents/principal_agent.md"),
]
```

Every path constant is a literal, host-relative string. The file's import
block — `os`, `subprocess`, `json`, `datetime`, `pathlib`, `sys`,
`hooks.telemetry` — names neither `scripts/_root` nor `scripts/_mode`.
`scripts/_root.py` (`agents_root()`) and `scripts/_mode.py` (`is_nucleus()`)
are the framework's sanctioned mode/root resolvers for exactly this class of
problem: `agents_root()` was built as Sprint 023 unit `C0.3`, and its own
docstring names `check_readme_counts.py` resolving `Path("skills")` against
the working directory and crashing in every host as the defect it exists to
close (`F-093-N2`, above).

**Documented, not undetected — and that is the finding, not the hardcoding by
itself.** `workflows/start_workflow.md` Phase 1.5 `bridge_check` already
states the asymmetry in its own cell: *"in a host, `hooks/on_init.py`
performs this same check ... automatically at session start ... In the
nucleus no hook runs at all"*, and in the same sentence, *"`hooks/on_init.py`
also resolves `.agents/`-prefixed paths that do not exist here."* So a reader
of that workflow cell is told the limitation. Nothing states which of two
readings is the intended end state, and this register names both rather than
choosing:

1. The hook is host-only by design and the hardcoding is correct — in which
   case `hooks/on_init.py` should say so in its own docstring, the way
   `scripts/_root.py:21` states host-scoped scripts "MUST NOT adopt
   `agents_root()`", rather than leaving a reader to infer scope from a
   workflow cell three files away.
2. The hook should resolve through `scripts/_root.py`/`scripts/_mode.py` like
   every other framework-scoped or mixed script listed in `scripts/_root.py`'s
   own `invoked_by:` block — in which case the nucleus gains the session-start
   bridge automation whose absence is what let the nucleus bridge go stale for
   a month (`start_workflow.md`, same cell; `F-093-N1`'s second defect,
   above).

**How it was found, and the mechanism matters more than the file.** During
Sprint 026 unit `P3.2.1`, a census rename inside `INSTALL_SCRIPT`
(`hooks/on_init.py:16`; row at
`docs/sprints/026-core-pipeline/task_scope.md:304`; committed `197046c`), the
dispatched `devops_agent` read the file's mixed path styles — some
`.agents/`-prefixed, some not — as an inconsistency, "fixed" it by dropping
the `.agents/` prefix from `INSTALL_SCRIPT`, and verified with
`Path(...).exists()` from the nucleus root, where this hook never executes.
**The check printed `True`, and the file was broken in the only context it
runs in** — a host, at session start, per `start_workflow.md`'s own cell
above. The change was caught in review and reverted; the corrected rename is
the one committed at `197046c`.

Record the mechanism, not only the file: **a verification run in the wrong
context produces a false green, and a file whose deployment context is
stated only in a distant workflow cell — never in its own docstring — invites
exactly that error.** This is the same failure signature as `F-026-A2`,
cross-referenced above: a control (there, a charter row nobody was prompted
to reread; here, an `.exists()` check run from the wrong root) that answers
confidently about something it did not actually inspect. It is also adjacent
to, and not the same defect as, the class Sprint 026 unit `A4.2` is scheduled
to repair: `docs/sprints/026-core-pipeline/task_scope.md:346,458` name
`hooks/on_init.py` as an `RA-16` hooks-blindness repair target (the missing
`invoked_by:` declaration), deferred to Hito 2 (`⏳→H2`). `A4.2`'s declared
scope is the missing invoker declaration; this entry's scope is the
host-relative paths inside the file that declaration would then cover.

**Noted, not inflated.** `hooks/on_init.py:18` still comments that
`install.py` links the bridge artifacts — a script that no longer
exists under that name (`INSTALL_SCRIPT` two lines above names
`scripts/install.py`). This is inside Sprint 026's own declared deferral set
(`docs/sprints/026-core-pipeline/task_scope.md` §`Declared deferral`, the
`P3.2` prose subset), scheduled for Hito 2, not an omission this entry adds
weight to.

**How to reproduce.**

```bash
grep -n "^import\|^from" hooks/on_init.py
grep -n "CONFIG_PATH\|ENV_TEMPLATE\|BRIDGE_LOCK\|INSTALL_SCRIPT\|BRIDGE_ANCHORS" hooks/on_init.py
grep -n "def agents_root\|def is_nucleus" scripts/_root.py scripts/_mode.py
grep -n "performs this same check.*automatically at session start\|resolves \`.agents/\`-prefixed paths" workflows/start_workflow.md
sed -n '304p' docs/sprints/026-core-pipeline/task_scope.md
```

The first returns no `_root`/`_mode` import. The second returns five literal,
host-relative constants. The third shows both resolvers defined and exported.
The fourth shows `start_workflow.md`'s own documented asymmetry. The fifth
shows unit `P3.2.1`'s row and its committed hash, `197046c`.

**Closed** — Sprint 027 Ola 0 units `A3` / `A3.1`, commit `1080e65` (PR pending
027). Reading 1 taken and stated in the hook docstring: host-scoped by design;
`.env` and `.claude/` anchors stay cwd-relative; framework paths (`BRIDGE_LOCK`,
`INSTALL_SCRIPT`, sync roots) resolve via `agents_root()`. Re-measured:
`from _root import agents_root` present; `tests/test_on_init.py` 4 passed on
`ai-sprint/027`.

---

## Inherited from host sprint records — **re-measure before acting**

These were recorded by a host across sprints and were **not** reproduced while
writing this file. Each is a lead with a stated origin. Reproduce it against the
current tree first; if it no longer holds, delete the entry and say so.

### - [x] `G-03` — the artifact is specified at a path its own enforcement does not check

`workflows/pipeline_workflow.md` Phase 4.3 and `agents/rule_validator.md` locate
`task_scope.md` "at the host root, git-ignored". The host-side enforcement script
resolves it **inside the sprint folder**, and every host sprint has committed it
there. A rule validator following the framework text literally writes the file
where CI cannot see it, and reproduces a missing-artifact failure while believing
it complied.

Proposed: both documents should read
`docs/sprints/[Sprint_ID]-[Stack]-[Layer]/task_scope.md`, tracked.

**Reproduced, then closed** — Sprint 023 unit `C0`, commit `687636b`
(PR pending 023). The lead held: both documents said *"at the host root"* and
*"git-ignored"*, and both halves were false. Re-measured: `pipeline_workflow.md`
Phase 4.3 and `agents/rule_validator.md` now locate `task_scope.md` inside the
sprint directory named in `agents.md §5 mandatory_topology`, versioned, and
`scripts/docs_freshness_check.py` and `close_workflow.md` Phase 2.6 read it
there.

**The entry found a second drift in the same two documents, closed by a
different unit.** They also declared a **four-column** table for this artifact
(`Subtask | Target File | Assignee | Status`), naming neither `Operation` nor
`Risk` — a shape that matched no file on disk across sprints 021–025, where all
five `task_scope.md` files carry six columns. Corrected to
`# | File | Operation | Risk | Assignee | Status` in Sprint 023 unit **`C0.2`**,
commit `82be5d2` — **not** in `C0`/`687636b`, which left the four-column form
intact in both documents. A document specifying an artifact at the wrong path was
also specifying it in the wrong shape, in the profile of the very agent that
writes it.

### - [x] `REVDOC-G1` — the graph drops files silently

The knowledge graph omits files it cannot process without recording that it did.
A consumer cannot distinguish "not in the graph" from "not in the repository".
Proposed: emit a skipped-file manifest alongside the graph.

> **Sprint 051 — verdict changed, still open, and not as a framework defect.**
> Measured: `Makefile` `graphify-update` / `graphify-rebuild` shell straight to a
> third-party package, and this repository carries no wrapper that could observe a
> drop (`grep -rniE 'skipped|unprocessable|dropped|unparsed' scripts/ hooks/`
> → 0 graph-related hits). So there is nothing here to *fix*.
>
> It stays open because the **risk** is this repository's even though the cause is
> not: `agents.md §2 graph_sovereignty` mandates querying the graph *before* any
> full-codebase research, and a silently incomplete graph answers that query
> confidently. Closing it needs the proposed manifest built as a **new
> reconciliation mechanism** — files on disk against nodes in the graph — which is
> a sprint of its own, not a repair.

**Closed — Sprint 052.** `scripts/graph_reconcile.py` (`40b6f3e`) is the
reconciliation mechanism the Sprint 051 note said this needed: it reconciles
`git ls-files` against the graph's `source_file` set and writes
`graphify-out/unmapped_files.json`, exiting `0` (advisory, never blocking);
`Makefile` `graphify-update`/`graphify-rebuild` now run it after every graph
write (`f254dd5`). Re-measured directly (`python3 scripts/graph_reconcile.py`):
42 tracked files unmapped against the current, pre-rebuild graph; with no graph
present it stays advisory rather than failing. The third-party drop that causes
the omission is still not fixed — the Sprint 051 verdict on that point stands —
but it is now observable, which is the risk this entry retained and closes on.

### - [x] `ADR-0006` — `local_testing` mandates in-memory SQLite

`agents.md §3 local_testing` requires `sqlite:///:memory:`. A host with money
columns whose behaviour differs by database engine cannot honour it without the
suite passing while proving nothing about production. That host declared the
deviation in an ADR and runs its tests on the real engine.

Proposed: state the rule as *isolate the test database*, with the engine chosen
by fidelity requirements — or name in-memory SQLite as the default with a
declared-deviation path, which is what hosts end up building anyway.

> **Sprint 051 — not re-measured, and still a lead.** This entry and `ADR-0007`
> below sit in *Inherited from host sprint records*, whose own rule is that each
> item is a lead to reproduce before acting. Sprint 051 reproduced neither: both
> describe a host's **declared deviation** from a rule rather than a defect in the
> rule's machinery, so neither has a failing command to run. That is a different
> state from the eight items this sprint closed by measurement, and saying so is
> the point — an unexamined lead and a verified closure must not read alike.

**Closed — Sprint 052.** `ADR-0016` (`ef20f92`) is the rule-text fix the proposal
above asked for: it restates `agents.md §3 local_testing` as *isolate the test
database*, names SQLite in-memory as the default, and names a host ADR as the
sanctioned deviation path — the exact shape the deviating host had already built.
Applied in `agents.md` (`f3523fc`) and `agents/tester_agent.md` (`abebf5c`).
Re-measured: `grep -c ADR-0016 agents.md agents/tester_agent.md` → `1`, `2`.

### - [x] `ADR-0007` — pipeline phase enforcement and the delegation conflict

Recorded by a host against phase enforcement and the delegation rules. Note that
`start_workflow.md` Phase 2 `delegation_conflict` already covers part of this
ground and was written from the same incident; check what remains before
drafting.

> **Sprint 051 — not re-measured; see the note on `ADR-0006` above.** Worth one
> pointer for whoever takes it: this sprint executed all five of its phases
> in-session and produced `task_scope.md` only at Closeout, which is the enforcement
> gap this item names, happening again inside the repository that owns the rule.

**Closed — Sprint 052.** `hooks/on_commit.py` Guard 5
`audit_task_scope_precondition` (`23e4889`) closes the enforcement gap the Sprint
051 note reproduced against itself: it refuses a `#ID` commit on `ai-sprint/ID`
whose staged paths fall outside `docs/sprints/ID-*/` while `task_scope.md` is
absent, and passes commits confined to the sprint directory. Re-measured: its
tests pass in the 23-test run cited in the Sprint 052 status block above.

### - [x] `C5` — a tracked symlink into the submodule enters host gate scope

> **Identifier collision, stated because both objects appear in this file.** This
> entry's `C5` is a **host's finding ID**. Sprint 023 also had a unit of the same
> name — the one that closed `F-086-A1` — and it is a different object entirely.
> The convention, which holds throughout: **the sprint's unit is always written
> in full**, as ``Sprint 023 unit `C5` ``, and a bare `C5` therefore always means
> this entry. Other sprint units are cited in whichever form reads naturally,
> since none of them collides with anything here. The host's ID is kept unchanged
> because rule 3 says keep the entry, and renaming a finding breaks the host's own
> trace back to it.

A host's root `AGENTS.md` is a tracked symlink into this submodule. Any host gate
that walks tracked files therefore reads nucleus content, while `strict_rule`
forbids the host from changing it. Today this is latent. It becomes an unfixable
red in that host the moment the nucleus ships a file that violates one of the
host's own document rules.

Proposed: state whether symlinked nucleus content is in or out of host gate scope,
so hosts exclude it deliberately rather than discovering the conflict.

**Closed** — Sprint 026 unit `P7`, commit `dfee37d`. `agents.md §3` now carries
`symlink_gate_exclusion`: host-root `AGENTS.md` is out of host documentary-gate
scope; the host excludes the symlink path in its own gate configuration.
`F-021-A2` and `F-023-S4` are intentionally left open.

### - [x] `#12` — agent profiles declare `tools:` and no model tier

Every profile in `agents/` states which tools a role may use and says nothing
about which model it should run on. Each host either re-derives a tiering per
sprint or does without one and pays top-tier prices for deterministic work.

A `model:` field in the profile frontmatter would make the decision inheritable
and reviewable, exactly as `tools:` already is. Offered as a starting proposal,
not a rule:

| Tier | Roles | Basis |
| :--- | :--- | :--- |
| Top | `qa_agent`, `tester_agent`, `principal_agent` | Adversarial and planning. Produce findings nothing else produces |
| Mid | `orchestrator`, `rule_validator`, `skill_architect`, `doc_orchestrator`, `agent_orchestrator` | Structured authoring against a stated rule; errors are caught by the gates downstream |
| Low | `devops_agent`, `git_sync_agent`, `topology_mapper` | Deterministic, verifiable results. A wrong answer fails on the next command |

**Keep the gates at the top tier**, which is the part a token budget attacks
first. Across four consecutive host sprints every central defect was found by a
gate and by nothing else, and several had already survived the author's own
verification. Each was a control reporting clean because of *how it was run*
rather than what it checked — the failure a cheaper reviewer is least likely to
catch, because catching it means disbelieving a green result.

**Reproduced, then closed** — **Sprint 022, PR #45** (*Model Tiering*), which is
the one item in this file that closed before Sprint 023 and therefore carries a
real pull request. Re-measured: **13 of 13** profiles in `agents/` now declare
`model:`, and a `tier:` field beside it names the reasoning the tier encodes
rather than leaving the choice to be inferred from the model name.

**The proposal's central instruction was followed**: the gates stayed at the top
tier. Sprint 023 is the evidence for why — every rejection that mattered came
from `qa_agent` or `tester_agent`, `C4` was rejected three times over a
destructive regression its author could not see, and `C10` took six rounds and
four rejections. A cheaper gate is the one economy this file argues against.

### - [x] `#13` — `max_lines_per_func` is a magnitude with no definition

`agents.md §1` declares `max_lines_per_func = 50 lines` and never states what
counts as a line, while the same table mandates Google-style docstrings.

A host measured the difference on its own tree: under a physical-line reading it
had roughly three times as many violations as under a code-line reading, and the
functions between the two readings crossed the limit **only on the strength of the
documentation this ruleset requires**. The largest offender under the physical
reading was a test whose docstring explained why the size gate exists.

`agents.md §1 unambiguous_action` prohibits "magnitudes without a unit". This one
has a unit and no definition, which is the same defect one level in.
`rules/code_craft.md §3` defers to `agents.md §1` for size and does not resolve
it. Two further points nothing states: whether a decorator counts toward the
function, and whether nesting is measured in blocks or in indentation columns.

That host declared **code lines — physical extent less the docstring block** in an
ADR, on the grounds that a gate satisfied by shortening a mandated docstring is
worse than no gate. **Every host inherits the ambiguity**, and the nucleus should
state which reading it means rather than leave each host to pick and then deviate.

Note for whoever implements a check: `ruff` can express neither rule. `PLR0915`
counts *statements* against a rule written in *lines*, and `PLR1702` is
preview-only with a default of 5 levels against a declared 3. Adopting either
mechanises a different rule while reporting compliance with this one.

> **Sprint 051 — `owned-by-050`, and deliberately not taken.** `agents.md §1`
> routes the instrument to Sprint 050 in four places and `CHANGELOG.md`
> `[4.32.0]` records `KI-049-4` as sized for it. Sprint 050 was in progress and
> unpushed while 051 ran, so taking this would have collided head-on in
> `agents.md`, `rules/code_craft.md`, `scripts/check_function_size.py` and
> `Makefile`. **Not closed** — an item owned by another sprint is still open until
> that sprint lands it.

**Closed — Sprint 052.** The decorator clause this entry named as undefined is
now stated in `agents.md §1 max_lines_per_func` (`7856767`) and pinned by two
tests in `tests/test_quality_audit.py` (`27cfca8`), and `make verify` now runs
the quality audit (`b024038`) rather than leaving it standalone. Re-measured:
`make quality-audit` reports 0 violations over 1638 units.

---

### - [x] `F-051-R2` — two `make verify` gates skipped every sprint whose anchor named its id as a string

`scripts/check_task_scope.py` `current_sprint_dir` required `current_sprint.id` to
be an `int`. Real anchors carry the zero-padded string form (`"051"`, `"112"`),
because that is what the canonical sprint directory name uses, and every other
reader of the same field takes it untyped — `session_start.py:102`,
`check_role_artifact.py:154`, `persist_session_context.py:33`.

**The consequence was not a crash.** The function returns `None` for an unusable
id and both callers read `None` as *no current sprint, skip*, so
`check_task_scope.py --current-sprint` and `check_gate_log.py --current-sprint` —
two steps of `make verify`, one of them the gate-vocabulary check — printed
`[OK] … (skip)` and exited `0`. A gate that fails open reports success for work it
never looked at, which is the `PR #28` shape this file keeps naming.

Found while closing Sprint 051: the anchor was given a `current_sprint` and the two
checks still skipped. **Closed by Sprint 051** (`1cb4be8`). The regression tests
call the resolver directly, because through the CLI skipping and passing are the
same exit code — that indistinguishability is why it went unnoticed.

### - [x] `F-051-R1` — the profile that owns three artifacts cannot write any of them

`config/artifact_registry.json` names **Principal Agent** as the role for
`IMPLEMENTATION_PLAN.md` (`:37`), `PHASE_REGISTER.md` (`:96`) and `CHANGELOG.md`
(`:116`), and `workflows/pipeline_workflow.md` Phase 8 assigns the last two to
`principal_agent` by name. `agents/principal_agent.md:4` declares
`tools: Read, Glob, Grep, TodoWrite` — no `Write`, no `Edit`.

Reproduced live rather than read: a Sprint 051 session dispatched that profile to
author its own Implementation Plan, received the text in the agent's final message,
and had to file it itself. A host reported the same thing narrower, as the
closeout `CHANGELOG` row being staffed to a profile that cannot write it.

Note the registry calls `role` *advisory* — "who usually writes it" (`:13`). That
softens the contract and does not remove the problem: three required artifacts name
a writer that cannot write, so every sprint either usurps the role or discovers the
gap at the keyboard.

**Deliberately not patched by Sprint 051.** The two available fixes redraw a role
boundary in opposite directions — give the profile `Write` for its own declared
documents, or have the registry name a writer separately from the owner — and
`ADR-0009` used the *second* reasoning to refuse `devops_agent` `Write` over
`scripts/`. Choosing needs the argument made once, for all roles, which is a design
session and not a unit inside a sprint that did not plan it.

**Closed — Sprint 052.** The registry now separates owner (`role`) from a typed
`writer` (`cef3fd3`; `ADR-0015` `f2a8e85`, superseded by `ADR-0017` `c7dc8c6`
because script/make-target writers exist alongside profile writers), and
`pipeline_workflow.md` names owner and writer separately (`4a2aeed`, `f027c4c`).
`principal_agent` keeps no `Write` — the design session this entry deferred to
chose the registry-side fix, not a tools grant. Re-measured:
`tests/test_artifact_registry.py` asserts every writer the registry names
resolves to a role or mechanism that can actually write it.

### - [x] `F-051-R3` — the role-artifact hook asks the wrong repository for its evidence

`scripts/check_role_artifact.py` fires on a gate subagent's stop and demands a
`SPRINT_LOG.md` row. When the gate runs against a **different repository from the
session's host** — a nucleus clone opened from inside a host, which
`agents.md §4 feedback_upstream` makes the sanctioned way to contribute — the hook
resolves the *host's* copy of the script against the session cwd. Sprint 051's
Gate 1 audited the nucleus for sprint `051` and the hook asked it, eight times, for
a QA row in the **host's** `SPRINT_LOG.md` for sprint `112`.

Writing that row would have been the breach: `agents.md §3 jurisdiction` puts a
session's records where its anchor is, and the gate's anchor was the nucleus's. So
the hook cannot be satisfied without violating a rule, and cannot be cleared
without being satisfied — it simply repeats.

Distinct from the closed `F-107-N1`, and the distinction is the useful part. That
finding was about *which stop* the check fires on and was closed by moving it to
`config/template_gates.json`. This is about *which repository it resolves against*,
which the move did not touch. Reported by the gate agent itself. (The `F-107-N1`
closure was itself inaccurate until Sprint 058: the template kept its `SubagentStop`
entry for `check_role_artifact.py --from-hook` — `KI-057-4`, removed by C-06
`65e3428`, pruned from bridged hosts by C-07 `7a8761c`.)

**Related, and worth a separate look**: across six gate-subagent runs in three
sprints, each agent ended its turn with a one-line report, having put its findings
in a non-final message that never reaches the caller — twice at a cost of 126k and
146k tokens of reasoning that arrived as a single sentence. The caller recovered the
register only by asking a third time with the transport spelled out. Whether the
repeating hook causes that truncation or merely accompanies it is not established
here, and establishing it is the next step.

**Closed — Sprint 052.** `scripts/check_role_artifact.py` (`b6fdc4d`) now
resolves the sprint directory from an `Audited repository: <absolute path>`
line in the gate's `last_assistant_message` first — payload `cwd` cannot
distinguish repositories, since a subagent cannot change the session cwd — and
falls back to payload cwd, then process cwd, only when that line is absent.
`qa_agent`/`tester_agent` profiles now require that line, and the full verdict
register, in the final message (`06e7b55`, `abebf5c`), which also answers the
**Related** note above about one-line final messages losing the register
(`D12`). Re-measured: tests pass.

---

## Reported by a host — Sprint 054 intake (measured against `v4.36.0`)

Handed over on 2026-10-04 by a host that had checked each id against `v4.35.0`.
Sprint 054 Phase 1 reproduced each one in the nucleus at `e3d7bc2` (`v4.36.0`),
using the command in the entry. The reproduction below is the nucleus's, not the
host's claim. Host evidence appears only as counts (`RA-15`). Line numbers are
those of `e3d7bc2` and will drift; the function names are the stable handle.

Routing source: `docs/sprints/054-core-pipeline/IMPLEMENTATION_PLAN.md` (unit ids
`A01`..`C03`; design ids `D1`..`D13`).

### - [x] `F-115-N1` — `agents.md §8` names `.npmrc` for two supply-chain controls that pnpm 11.23.0 ignores there

**Defect.** `agents.md:174` (`ignore_scripts`) and the neighbouring `§8` rows
require `ignore-scripts=true` and `minimum-release-age=1440` in `.npmrc`; `RA-10`
points at `§8`. A host that follows the rule has the 24 h release floor and the
script block **off**, and nothing reports it, because pnpm drops an unknown `.npmrc`
key without a message.

**Reproduced at `e3d7bc2`.** In a scratch directory with a `package.json`, pnpm
11.23.0 with both keys set in `.npmrc`: `pnpm config get minimumReleaseAge` →
`undefined`, `pnpm config get ignore-scripts` → `undefined`. With the same values in
`pnpm-workspace.yaml` (`minimumReleaseAge: 1440`, `ignoreScripts: true`,
`onlyBuiltDependencies: [...]`): `1440`, `true` and the list. `git grep -n npmrc --
agents.md rules workflows` → 1 hit (`agents.md:174`); `rules/code_craft.md:37` and
`README.md:92` carry the `.npmrc` spelling too.

**Host proposal, in brief.** Rewrite `§8` to name `pnpm-workspace.yaml` keys and
the check `pnpm config get minimumReleaseAge`; state how pnpm 11+ treats
`ignore-scripts`. The host measured the same effect on a newer pnpm major and fixed
its own workspace file with a test asserting `1440`.

**Routed:** Sprint 054 units `C01` (`agents.md §8`, `RA-10` pointer text), `C02`
(`rules/code_craft.md`), `C03` (`README.md`); design `D13`. `RA-10` stays a pointer.

**Closed — Sprint 054.** `agents.md §8` now names `pnpm-workspace.yaml` keys
(`ignoreScripts`, `minimumReleaseAge`, `onlyBuiltDependencies`) and the `RA-10`
pointer says pnpm 11+ does not read them from `.npmrc` (`e84c6be`);
`rules/code_craft.md §4` spells the keys as `pnpm-workspace.yaml` does (`a0197f9`);
`README.md` states the same and counts `install_lock.py` (`617308a`).
Re-measured by Tester Gate 2 round 1 at `ae5c732`: the `e3d7bc2` defect (the rule
names `.npmrc` as the location) is absent. Observed: `agents.md:159` (`RA-10`) says
"all in `pnpm-workspace.yaml` — never `.npmrc`", and `README.md:92` says "pnpm 11+
does not read them from `.npmrc`"; the only `npmrc` mentions left in `agents.md`,
`README.md`, `rules/` and `workflows/` are those negations. `make verify` exit `0`.

### - [x] `F-115-N2` — consolidated sandbox friction, eight failures `S-1`..`S-8` (absorbs `F-114-N6`)

**Host-reported, not re-measured in the nucleus sandbox.** The evidence below is
the host's, quoted as observed there. Reproducing each row inside the nucleus's own
sandbox is **Sprint 055's first step**; no row here may be ticked or closed before it
runs. Several rows are inferences about cause, not replays.

**Defect.** Hosts that run inside the sandbox the nucleus ships lose time on the
same failures, and several originate in the nucleus itself: its template
(`claude/settings.hooks.json`, `sandbox.filesystem.denyRead` at lines 43-46 lists
`./.env` and `./.env.*`), its installer (`scripts/install.py`), or a rule whose
prescribed mechanism the template blocks (`RA-09`). Today the workarounds are the
human running the command in their own shell, or the agent disabling the sandbox
for one command.

| ID | Defect | Host evidence (counts and signatures only) | Nucleus artifact | Host proposal, in brief |
| :--- | :--- | :--- | :--- | :--- |
| `S-1` | The bridge cannot write inside the sandbox: `--boot` runs `install.py`, whose `merge_into` writes the host `.claude/settings.json`, and Claude Code protects that path | Traceback ending `PermissionError: [Errno 1] Operation not permitted` on that file at **every** boot; boot degrades to an advisory and exits `0` | `scripts/install.py` (`merge_into`, `install_host_claude_bridge`); `scripts/session_start.py` bridge step | No traceback: detect the denied write, print the exact human command (`bash .agents/scripts/install.sh --target claude`), exit with a documented code; probe-write before attempting. The template cannot allow the path, by design |
| `S-2` | `denyRead: ./.env.*` also hides the tracked, secret-free `.env.example` | `.env.example: Operation not permitted` printed 10+ times per session by `git status`/`git diff`; a tracked-tree secret-scan test fails in-session; a host-side override is undone because `install.py` re-merges the template at every boot | `claude/settings.hooks.json:43-46` | Exempt `./.env.example` and `./.env.sample`, or deny only secret-bearing names; keep `RA-09` intact |
| `S-3` | `RA-09` prescribes `Makefile` or `source .env` in a subshell, and the template denies reading `.env`, so neither works for an agent | Replay script over backend tests failed in-sandbox on a missing required secret variable in its temporary worktree; 2 commits had to be replayed by the human; subagents wrote throwaway env files to work around it and the human rejected them | `agents.md §7 RA-09`, `§3 secret_sovereignty`; `claude/settings.hooks.json` | Pick one sanctioned path and write it into `RA-09`: (a) a wrapper `scripts/with_env.sh <cmd>` that is the only sandbox bypass; (b) state that secret-needing commands are human-run, with the exact form; (c) a sandbox allow rule for that one wrapper |
| `S-4` | The `.env` deny also refuses `stat()`, so full-tree walkers abort | `graphify update .` and any pytest whose rootdir resolves above the `.env` fail with `PermissionError`; host-root `make` died at `include .env` (fixed host-side with `-include`); the nucleus `make verify` is already covered by its own `pytest.ini` | `claude/settings.hooks.json`; `rules/graphify.md` (`graph_sync` mandate) | Document in `rules/graphify.md` and the onboarding guide that `graphify update .` runs unsandboxed, or make the rebuild skip unreadable paths |
| `S-5` | The sandbox network proxy breaks TLS for package registries and GitHub | `pnpm add` fails with `invalid peer certificate: OSStatus -26276` even with the registry in `allowed_domains`; `git push`, every `gh` call and `scripts/publish_github_release.py` fail the same way; `gh auth status` misreports "token invalid" | `workflows/deployment_workflow.md`; `workflows/repository_hardening_workflow.md`; `scripts/sync_agents_pin.py`; `rules/project_topology.md` | Name the unsandboxed steps in each workflow; record the TLS signature as a known sandbox failure in `rules/project_topology.md` |
| `S-6` | The pnpm store is outside the sandbox write allowlist | After a change that makes pnpm re-verify `node_modules`, every in-sandbox `pnpm exec`/`run`/`test` fails with `ERR_PNPM_STORE_DIR_OPEN_OPERATION_LOCK` until one unsandboxed `pnpm install --frozen-lockfile` runs | `claude/settings.hooks.json` (write allowlist); `agents.md §8` (mandates pnpm) | Allow writes to the pnpm store directory (verify the locked path with `pnpm store path`), or document the unsandboxed reinstall |
| `S-7` | A real browser cannot run in the sandbox | Chromium via Playwright fails to launch (Mach port denied); 4 red passes of one unit were run by the human | `rules/qa_and_testing.md` | Add a human-run verification path: the agent prepares the exact command and expected result per case, the human runs it, the agent records the pasted output as evidence |
| `S-8` | Subagents spend turns on sandbox failures before reporting them; no rule lists the commands known to need the sandbox off | 4 sandbox deviations recorded in one unit | `rules/project_topology.md` | One table in `rules/project_topology.md` (loaded at "running local commands"): what fails in-sandbox, its signature, the sanctioned form, covering `S-1`..`S-7` |

**Absorbs `F-114-N6`.** That earlier draft covered only `S-1` and `S-2`; its
proposal tables are inputs to Sprint 055. It is not filed as a separate entry.

**Why not Sprint 054.** `S-3` changes the `RA-09` secrets contract, which has
competing options (a)/(b)/(c) and is a design decision, and the whole entry has to
be measured in the real sandbox first.

**Routed:** Sprint 055 (block D, routed by Sprint 054 unit `W02`). Not taken by
Sprint 054.

**Closed — Sprint 055.** The reproduction the entry required ran first: Sprint 055
unit `U01` measured the template sandbox against `S-1`..`S-7` and recorded the result
in `docs/sprints/055-core-pipeline/SANDBOX_MEASUREMENT.md` (`ad03c2f`). It ran in
headless `claude -p --settings <overlay>` sessions on Claude Code CLI 2.1.119 (macOS),
not in the human-launched interactive session plan `D1` named, because an agent's Bash
tool has no TTY (deviation recorded in `SPRINT_LOG.md`; `SANDBOX_MEASUREMENT.md` §1.1).
Each run was valid only with control `SBX0` = 0 and `SBX1` = 6. Case ids in the
verdict column are those of `SANDBOX_MEASUREMENT.md` §2.

| ID | Measured verdict | Resolution | SHA(s) |
| :--- | :--- | :--- | :--- |
| `S-1` | Reproduced (`S-1`: `PermissionError`, exit 1 on `.claude/settings.local.json`) | `scripts/install.py` probes the write and, on a denied path, prints the host-form human command and exits `3` with no traceback (`U05`); `scripts/session_start.py` reports the bridge advisory by mode (`U06`) | `12e49b8`, `26b5903` |
| `S-2` | Reproduced for `.env.example` (`S-2a`); `git status` noise (`S-2b`) inconclusive | Template keeps `./.env.*` in `denyRead` and adds `allowRead` for `.env.example`, `.env.sample`, `.env.template` (`U07`); `U04` (merge prune) omitted as unnecessary after that measured `allowRead` | `62c4028` |
| `S-3` | Reproduced (`S-3a` `.env` open, `S-3b` the `RA-09` mechanism `. ./.env`) | Option (b) of the host proposal, final state: `scripts/with_env.py`, an allowlist-gated wrapper (`U02`) with `config/with_env_allowlist.json` holding the three names `graphify-extract`, `graphify-extract-deep` and `graphify-label` (`U03`), run by the human (`make graphify-deep`); there is no sanctioned agent secret path under the sandbox. No `excludedCommands` entry is shipped or rendered (QA Gate 1 round 3 `N1`: the earlier design of absolute lines rendered into `.claude/settings.local.json`, `U07`, is retired). `RA-09` rewritten (`U13`) and `devops_agent` pointed at the wrapper (`U20`) | `7e4f245`, `004e6bd`, `62c4028`, `b78e9ef`, `a8ae5c9`, `66328d7`, `60ca895`, `8fdc0b6`, `58d7ed9`, `a2c0ecc`, `2cca8b1`, `7ba9f68` |
| `S-4` | Reproduced for `stat` (`S-4a`) and pytest (`S-4c`, signature `found no collectors`, not the host `PermissionError`); `graphify update .` (`S-4b`) not reproduced in the nucleus | Documented form in the sandbox table (`U09`) and `rules/graphify.md` (`U11`: key path, 7 variables); `Makefile` `graphify-update` uses `-m graphify` and `graphify-deep` runs through the wrapper (`U08`) | `b7fa8c1`, `3ab4234`, `6b66e3e` |
| `S-5` | `git` (`S-5a`, `S-5b`) and `curl` (`S-5d`) refuted; Go-based `gh` reproduced (`S-5c`, `x509: OSStatus -26276`) | Final state: every `gh` call is human-run (residual risk: the "After a sandboxed agent session" row of `rules/project_topology.md` section 4); no `gh` pattern is excluded (the five inspection patterns of `U07` were retired by `N1` and are pruned from hosts by `RETIRED_VALUES`); sandbox table (`U09`); `workflows/deployment_workflow.md` (`U15`) and `workflows/repository_hardening_workflow.md` (`U16`) point their `gh` steps at the table | `62c4028`, `b7fa8c1`, `efc9cb7`, `b565abe`, `a2c0ecc`, `7ba9f68` |
| `S-6` | Inconclusive: the pnpm store relocates into the working tree (`S-6a`) and the relocated directory does not exist (`S-6b`); the host `ERR_PNPM_STORE_DIR_OPEN_OPERATION_LOCK` was not reproduced (no pnpm project in the nucleus) | Documented in the sandbox table (`U09`); no template change | `b7fa8c1` |
| `S-7` | Reproduced (`S-7a` Mach port denied, exit -5; `S-7b` process died) | Plan `D6` Branch B: browser verification is human-run (`rules/qa_and_testing.md`, `U10`); `allowMachLookup` is prohibited and the prohibition is recorded in the sandbox table (`U09`) | `264541b`, `b7fa8c1` |
| `S-8` | Not a measured case (documentation row) | The sandbox table in `rules/project_topology.md` covering `S-1`..`S-7` (`U09`) | `b7fa8c1` |

`F-114-N6` closes with this entry. `S-6` stays closed as documented, not as fixed: a
host that reproduces `ERR_PNPM_STORE_DIR_OPEN_OPERATION_LOCK` should reopen it with
the measured store path.

**Four new framework-class observations, noted in closure.** All come from
`SANDBOX_MEASUREMENT.md` and are not part of `S-1`..`S-8`. The first two are not
fixed by this sprint; `N1` is closed for the template, the render and the published values; `N3` is only reduced by the `D13` denies, with residual vectors open in `F-055-N1`.

| Observation | Measured fact | Where recorded |
| :--- | :--- | :--- |
| `allowMachLookup: true` fails open | On CLI 2.1.119 the boolean key stopped the sandbox from starting (`SBX0` exit 1, `SBX1` HTTP 200); `.env` was readable and `docker info` succeeded, with `allowUnsandboxedCommands: false` and no warning. An unknown key did not do this; the list form kept the sandbox active but did not let Chromium launch | `SANDBOX_MEASUREMENT.md` §4; prohibition in the sandbox table (`b7fa8c1`) |
| `./` sandbox paths resolve against the declaring settings file | With `--settings <file elsewhere>`, `./.env` did not protect the repository `.env` (opened with exit 0). The template protects only when merged into project settings | `SANDBOX_MEASUREMENT.md` §1.3 |
| `N1`: one `excludedCommands` match unsandboxes a compound command | On CLI 2.1.119 a compound command whose first part matches ANY `excludedCommands` entry runs wholly outside the sandbox (`<excluded> && cat .env`, `gh auth status; curl -d @.env ...` read the secret), including an entry a host added itself (`A3`). The framework ships none and a host MUST NOT add one. Fixed by `a2c0ecc`, `2cca8b1`, `7ba9f68` | `SANDBOX_MEASUREMENT.md` §9; sandbox table in `rules/project_topology.md` |
| `N3`: hooks run unsandboxed | Hooks run outside the sandbox by Claude Code's design: an agent-edited `.agents/hooks/on_commit.py` read `.env`. The template write-denies `./.agents/{hooks,scripts,config,skills,claude,venv_skillopt}` (`D13`); this reduces exposure and does not close the risk: QA Gate 1 round 4 measured further unsandboxed entry points that still read `.env`, recorded as open in `F-055-N1` below | `SANDBOX_MEASUREMENT.md` §9 `B1`-`B5`, `C1`; sandbox table in `rules/project_topology.md` |

### - [x] `F-115-N3` — the start command names a path that does not exist at a host root (`F-114-N4` is the same defect)

**Defect.** `commands/start.md:5` says to run `python3 scripts/session_start.py`.
In a host the file is at `.agents/scripts/session_start.py` (`agents.md §3
federation`); a host's own `scripts/` is a different directory. The command file is
written for the nucleus layout and read by hosts through the bridge symlink. The
same host-blind path sits in two more places: `scripts/session_state.py:214`
(`retry_hint`, the `--takeover` retry message) and `workflows/start_workflow.md:13`
(also `:28`). **`F-114-N4`** is this defect reported earlier under another id by the
same host; the two ids are one finding and are not filed separately. It is related
to, and not the same as, `F-103-N1` (which root `--boot` uses once it runs): this
one is whether the command can be found and launched as documented.

**Reproduced at `e3d7bc2`.** `git grep -n "python3 scripts/session_start.py"` →
3 host-blind hits in `commands/start.md`, `scripts/session_state.py`,
`workflows/start_workflow.md`. The host observed `can't open file
'<host>/scripts/session_start.py'`, exit `2`, and had to work out the prefix.

**Host proposal, in brief.** Write the path as it resolves in each mode
(`.agents/scripts/session_start.py` in a host, `scripts/session_start.py` in the
nucleus), or provide a Makefile target in both modes. Nucleus note: a host-root
`make` runs the **host's** Makefile, so the Makefile form would move the defect
rather than remove it (`D11`).

**Routed:** Sprint 054 units `B03` (`retry_hint` mode-aware), `B05`
(`session_start.py` docstring usage lines), `B06` (`commands/start.md`), `B07`
(`workflows/start_workflow.md`); design `D11`.

**Closed — Sprint 054 (`F-114-N4` closed with it).** `retry_hint` and the other
operator commands in `scripts/session_state.py` name their host form outside the
nucleus (`8b17cc0`); `commands/start.md` gives the start command in both forms
(`6157e20`); `workflows/start_workflow.md` gives host and nucleus boot forms
(`5e823a9`); the install and boot advisories name their commands in host form
(`818624b`, `2248cc9`). Re-measured by Tester Gate 2 round 1 at `ae5c732`: the
`e3d7bc2` result (3 host-blind `python3 scripts/session_start.py` hits) no longer
holds. Observed: `commands/start.md:9-10` carries `python3
.agents/scripts/session_start.py` (host) and `python3 scripts/session_start.py`
(nucleus); `scripts/session_start.py:27-28` lists both. Not closed here: the Phase 7
gate commands carry the same host-blind class and are routed as `KI-054-2`.

### - [x] `F-114-N1` — "watch it fail" in `rules/code_craft.md §6` is enforced by nothing

**Defect.** `§6` is headed "Regression test first (enforced)" and requires the
order: failing test, watch it fail, then fix. The only mechanism is
`audit_regression_test` in `hooks/on_commit.py:775`, which checks that a path
matching `TEST_PATH` is staged (`:799`). No line runs a test or inspects the parent
tree, so a test that passes against the unfixed code, a test that fails on an import
error, and a test written after the fix all satisfy it. The first place a fix is
ever tested is then the Phase 7 gate, where each miss costs a full round toward
`remediation_workflow.md`.

**Reproduced at `e3d7bc2`.** `venv_skillopt/bin/python -c "from hooks.on_commit
import audit_regression_test as a; print(a('fix(x): y #054',
['scripts/a.py','tests/test_a.py']))"` → `None` (pass), with no evidence that the
test ever failed.

**Host evidence, as counts.** In one host sprint: 8 QA rounds, 5 of them
`REJECTED/charter`; 3 blockers created by the previous round's remediation; 1
round where the regression test passed against the unfixed code (it asserted
synchronously before an async change propagated); 17 tests that matched source text
instead of behaviour.

**Host proposal, in brief.** (a) A `Repro: <test id> — fails at <parent short SHA>`
trailer on `fix(` commits, `Repro: manual — <log section>` for the untestable. (b)
A gate script, `--range <base>..HEAD`, replaying each `fix(` commit in a temporary
worktree: tests must fail on the parent and pass at the commit, exit `2` otherwise;
run first by QA Gate 1, never per commit (too slow). (c) A `remediation-regression`
label inside a `charter` row of `rules/qa_and_testing.md §4`; at the second label in
one sprint the block stops and is re-planned with the human. Prohibited by the host:
a fourth verdict or fifth class (`RA-17` unchanged), treating the trailer as proof
without the replay, and accepting a source-text assertion as reproduction. Six
design lessons from the host's replay are carried into Sprint 054 `D4`: exit exactly
`1` on the parent tree, `PYTHONDONTWRITEBYTECODE=1`, strip `GIT_*` and
framework-settings variables, never validate the trailer SHA, link dependencies into
the worktree (not needed for pytest-only `D3`), and always remove the worktree.

**Routed:** Sprint 054 units `A02` (`hooks/on_commit.py` trailer), `A03`
(`scripts/check_fix_reproduces.py`), `A04` (`agents/qa_agent.md` Gate 1), `A05`
(`rules/qa_and_testing.md §4`), `A06` (`rules/code_craft.md §6`), `A09`
(`workflows/pipeline_workflow.md` Phase 7); design `D2`..`D5`. A non-Python runner
is routed out as `KI-054-1`.

**Closed — Sprint 054, Python only.** `scripts/check_fix_reproduces.py` replays each
`fix(` commit of a range in a temporary worktree, red on the parent and green at the
commit (`e5a4b3b`); it refuses an interpreter without pytest instead of reading the
missing runner as a red parent (`5d6e24f`) and carries the preflight cause into
`RUNNER_UNAVAILABLE` (`9987321`); `hooks/on_commit.py` requires a `Repro:` trailer
on a `fix(` commit that stages source (`ffb4fc9`); the replay is QA Gate 1's first
check in `agents/qa_agent.md` (`1b3739e`) and `workflows/pipeline_workflow.md`
Phase 7 (`4983aaf`); `rules/qa_and_testing.md §4` labels remediation regressions
(`71bccfc`); `rules/code_craft.md §6` names both mechanisms (`3549751`); the
replay verdict is stated as per-commit violation lines in all three places
(`cbe04ec`, `383e473`, `06efade`). Re-measured by Tester
Gate 2 round 1 at `ae5c732`: the `e3d7bc2` result (`audit_regression_test` passes
a `fix(` commit with a staged test and no evidence it failed) no longer holds.
Observed: the replay over `e3d7bc2..ae5c732` returned 8/8 `fix(` commits OK
(exit `0`), and an independent negative control, a test that passes on the parent,
returned `PASSES_ON_PARENT`. **JS/TS replay is not delivered**: a staged test file
with no pytest runner is `UNREPLAYED` and a host uses `Repro: manual`; routed as
`KI-054-1`.

### - [x] `F-114-N2` — `open-sprint` refuses a previous sprint whose status is `DEPLOYED`

**Defect.** `scripts/session_state.py:96` defines `SEALED_STATUSES =
frozenset({CLOSED, "CLOSED"})` and `_sprint_is_sealed` (`:503`) reads it. A host's
deployment step writes `current_sprint.status = "DEPLOYED"` after the merge and tag.
`DEPLOYED` is **later** in the lifecycle than `CLOSED_SUCCESSFULLY`, so refusing it
reverses the guard's purpose, which is to stop a sprint opening over an unfinished
one. The host had to run `release` against a sprint already merged and tagged, only
to rewrite the status to the value the guard accepts.

**Reproduced at `e3d7bc2`.** Scratch anchor `{"current_sprint":{"id":7,"status":
"DEPLOYED",...}}`, then `python3 scripts/session_state.py open-sprint --id 8` →
`Refusing open-sprint: sprint 7 is not sealed (current_sprint.status='DEPLOYED')`,
exit `2`.

**Host proposal, in brief.** Accept every post-seal status, or name the accepted set
in one constant the deployment step also writes. Prohibited: dropping the sealed
check.

**Routed:** Sprint 054 unit `B01` (`SEALED_STATUSES` gains `DEPLOYED`; the second
consumer, `scripts/session_probe.py` `probe_anchor_hygiene`, treats a `DEPLOYED`
anchor on a live session like `CLOSED_SUCCESSFULLY`, which is intended); design
`D9`.

**Closed — Sprint 054.** `SEALED_STATUSES` accepts a host-written `DEPLOYED`
(`73731de`); the sealed-set comments and `probe_anchor_hygiene` name it
(`6a97f89`, `3468c7d`). Re-measured by Tester Gate 2 round 1 at `ae5c732`: the
`e3d7bc2` refusal (`open-sprint` exit `2` on a `DEPLOYED` predecessor) no longer
holds. Observed: `scripts/session_state.py:109` reads `SEALED_STATUSES =
frozenset({CLOSED, "CLOSED", "DEPLOYED"})`, so `open-sprint` over a `DEPLOYED`
anchor proceeds; the sealed check itself is kept.

### - [x] `F-114-N3` — `open-sprint` writes two fields of `current_sprint` and leaves `name`, `path`, `layer`, `app` and `branch` stale

**Defect.** `open_sprint` (`scripts/session_state.py:529`) sets only `id` and
`status` (`:569-570`); no command writes `path`, `layer`, `app`, `name` or `branch`.
`scripts/loop_guard.py` reads `current_sprint.path` (2 call sites) for the
task-scope check and refuses to fall back when it is absent;
`scripts/check_role_artifact.py` derives the sprint directory from `layer`/`app`.
After a new sprint opens, the first points at the previous sprint's directory.
Writers of `current_sprint.path` in the framework: 0. The host needed 5
`current_sprint` keys written by hand.

**Reproduced at `e3d7bc2`.** The same scratch anchor with previous status
`CLOSED_SUCCESSFULLY`, then `open-sprint --id 8`: the anchor reads `{'id': 8,
'status': 'OPEN', 'name': 'old-name', 'path': 'docs/sprints/007-core-pipeline'}`.
Name and path still point at sprint 7.

**Host proposal, in brief.** `open-sprint` accepts `--name`, `--branch`, `--path`,
`--layer`, `--app`, deriving `path` from `agents.md §5 mandatory_topology`; until
then, make `loop_guard.py` and `check_role_artifact.py` name the missing key.
Prohibited: dropping the sealed check, and writing `path` from the working
directory.

**Routed:** Sprint 054 units `B02` (`open-sprint --layer/--app/--name`, always
writes `path` and `branch`, drops a stale `name`) and `B08`
(`workflows/pipeline_workflow.md` Phase 3 cell); design `D10`. The reader-side
proposal (better error in `loop_guard.py`) is rejected there: with the writer fixed
it is no longer needed.

**Closed — Sprint 054.** `open-sprint` accepts `--layer`, `--app` and `--name` and
always writes `path` and `branch` (`e395be3`); `workflows/pipeline_workflow.md`
Phase 3 lists the fields it writes (`0119a26`). Re-measured by Tester Gate 2
round 1 at `ae5c732`: the `e3d7bc2` result (after `open-sprint --id 8`, `name` and
`path` still point at sprint 7) no longer holds. Observed: `scripts/session_state.py`
declares `--layer` (line 737) and documents `[--layer L] [--app A] [--name NAME]`
(line 57); the opened sprint carries the new `path` and `branch` and no stale
`name`.

### - [x] `F-114-N5` — `quality_audit.py` exits `0` and reports `[OK]` when it scanned nothing

**Defect.** `iter_source_files` (`scripts/quality_audit.py:641`) adds a given path
if `is_file()`, walks it if `is_dir()`, and has no `else`: a path that is neither
adds nothing, with no error. The count of scanned files is never compared to zero,
so `0 unit(s) scanned, 0 violations` prints `[OK]` and exits `0`; under `--report`
an empty register prints `0/0` as if clean. A relative path run from the wrong
directory is a green result that measured nothing — the silent-compliance shape
`F-049-7` exists to prevent. Second gap in the same loop: a source root whose path
contains a `DEFAULT_EXCLUDE_DIRS` component (`venv_skillopt`, `node_modules`, `.git`)
is filtered whole and scans `0` with exit `0`.

**Reproduced at `e3d7bc2`.** `venv_skillopt/bin/python scripts/quality_audit.py
does/not/exist; echo $?` → `[OK] quality_audit: 0 unit(s) scanned`, exit `0`. The
same result for an empty directory, and for a directory whose path contains
`node_modules`: three runs, exit `0` each. The host's write-up read this from source
and did not replay it; this replay confirms it. In the host, one remediation note
recorded such a run as evidence and was caught at the gate (1 instance).

**Host proposal, in brief.** Exit `2` when the scan finds `0` files, naming the
paths and the working directory; exit `2` for any given path that is neither file
nor directory; print the file count in the `[OK]` line; pin with tests for a
nonexistent path and an empty directory. Prohibited: resolving relative paths
against a repository root silently, exempting `--report`, and counting `not_measured`
JS/TS files as scanned.

**Routed:** Sprint 054 unit `A01` (`fix(`, paired test
`tests/test_quality_audit.py`); design `D1`. `DEFAULT_EXCLUDE_DIRS` is applied only
to components below each given root.

**Closed — Sprint 054.** `scripts/quality_audit.py` exits `2` when a scan measured
no file, and for a given path that is neither file nor directory (`948e91e`, with
its paired test in `tests/test_quality_audit.py`). Re-measured by Tester Gate 2
round 1 at `ae5c732`: the `e3d7bc2` result (`[OK] quality_audit: 0 unit(s)
scanned`, exit `0` for a nonexistent path, an empty directory and a
`node_modules` root) no longer holds; the gate recorded the opposite result for
the Context-table defect (a scan of no file is no longer `[OK]`). Over the real
tree `make verify` still exits `0`, because that scan measures a non-empty set.

### - [x] `F-114-N7` — plan Tests and Verification commands are approved at Phase 5 without ever being run (`KI-053-4` is the nucleus's own instance)

**Defect.** An Implementation Plan carries a Tests table and a Verification table.
No pipeline step requires those commands to be run against the tree the plan was
written for, so the first run is at Phase 7 or Phase 8 and a check wrong from the
day it was written is found there. `skills/token-saver-auditor/scripts/audit_plan.py`
checks plan structure and does not parse a command or compare it with its
expectation. An "expect no output" row proves nothing without a positive control: a
command that errors or searches the wrong path also prints nothing.

**Reproduced at `e3d7bc2`.** A plan whose Verification row is `` `rg "a\|b" x` `` →
`no output` passes: `python3 skills/token-saver-auditor/scripts/audit_plan.py
<scratch plan>; echo $?` → `0`, `[OK] audit_plan`. That escaped-pipe shape is itself a
known recurrence (ripgrep reads `\|` as a literal pipe, so the scan exits `1`
vacuously). **`KI-053-4`** records the same class inside the nucleus's own Sprint
053 plan; this finding and that one are one root.

**Host evidence, as counts.** 3 earlier host findings with the same root (an
escaped-pipe alternation; a table-cell `|` that split a row and dropped trailing
cells; a check that grepped a deliverable for a term the deliverable had to define,
so it was unsatisfiable). New instance: one absence grep reported `18` hits at
close, all inside test fixtures, `0` outside; found at Gate 2 and Phase 8, not at
Phase 4 or 5. 1 further row had no recorded result until close.

**Host proposal, in brief.** (a) Dry-run rule: before Phase 5 the author runs every
Tests/Verification command and records command, exit code read directly, and result.
(b) A positive control per "expect no output" row, in the plan template. (c) A row
whose expectation contradicts a deliverable the plan requires is an `instructing`
finding at Phase 4. (d) `audit_plan.py` flags an escaped `\|` inside a backticked
command and a `no output`/`0` expectation with no control column. Prohibited:
requiring checks to pass at planning time, a new verdict class, dry-running
destructive or slow rows.

**Routed:** Sprint 054 units `A05` (`rules/qa_and_testing.md §4`, item c), `A07`
(`IMPLEMENTATION_PLAN_TEMPLATE.md` columns `Observed at base`, `Dry run`,
`Positive control`), `A08` (`audit_plan.py` mechanical checks, header-gated so
sealed plans keep passing), `A09` (`workflows/pipeline_workflow.md` Phase 5 dry
run); design `D6`, `D7`. A07 lands before A08.

**Closed — Sprint 054 (`KI-053-4` closed with it).** The plan template records
base observations and dry runs (`911956a`, columns `Observed at base`, `Dry run`,
`Positive control`); `skills/token-saver-auditor/scripts/audit_plan.py` checks
recorded base runs, dry runs and controls in plan tables, header-gated so sealed
plans keep passing (`cae587c`, Google docstrings `f8499d7`); `rules/qa_and_testing.md
§4` labels unsatisfiable plan rows (`71bccfc`); `workflows/pipeline_workflow.md`
requires the recorded checks at Phase 5 (`4983aaf`). Re-measured by Tester Gate 2
round 1 at `ae5c732`: the `e3d7bc2` result (a plan row `rg "a\|b" x` expecting
`no output` passes `audit_plan.py`, exit `0`) no longer holds; the gate recorded
the opposite result for the Context-table defect. Verification rows 1-7 of the
Sprint 054 plan were met, row 6 against its human-acknowledged restated text.

### - [x] `F-114-N8` — `NOTICE.md` is checked at every close and scaffolded by nothing

**Defect.** `workflows/close_workflow.md:22` (`repo_docs_check`) tells the closing
session to confirm repository documents and says a new vendored dependency changes
`NOTICE.md`. Nothing in the framework creates the file in a host.
`scripts/session_probe.py:567` probes only `CONTRIBUTING.md`, `SECURITY.md` and
`CODE_OF_CONDUCT.md`, so a missing `NOTICE.md` is reported by nobody. There is no
template. A host that vendors nothing owes no file but the close text does not say
so; a host that vendors content has no shape to start from. Host evidence: sprints
skipped the check as out of scope in at least 2 plans.

**Reproduced at `e3d7bc2`.** `git grep -n NOTICE -- scripts docs/standards
workflows` → `workflows/close_workflow.md:22` only; 0 hits in `scripts/` and
`docs/standards/templates/`. The nucleus's own `NOTICE.md` is the only one the
framework produced, written by hand.

**Host proposal, in brief.** (a) State the condition in the close step: required
only when the host vendors third-party content under another license, otherwise
record `not applicable`. (b) Add `NOTICE_TEMPLATE.md` under
`docs/standards/templates/`, with the nucleus's file as worked example. (c) Name it
in the `standardization_workflow.md` census when vendored content is found, or add
`NOTICE.md` to the probe tuple only under that condition. Prohibited: adding it
unconditionally to the probe (a false finding in every host that owes nothing), and
generating attribution text (a legal statement a human owns).

**Routed:** Sprint 054 units `A10` (`NOTICE_TEMPLATE.md`), `A11`
(`workflows/close_workflow.md`), `A12` (`workflows/standardization_workflow.md`),
`A13` (`config/template_gates.json` `exceptions` entry, so `make verify` accepts
the new template); design `D8`. Option (c)'s probe-tuple form is rejected there.

**Closed — Sprint 054.** `docs/standards/templates/NOTICE_TEMPLATE.md` exists as a
conditional template (`429a691`); `config/template_gates.json` declares it a
template with no gate (`27697a4`); `workflows/close_workflow.md` `repo_docs_check`
makes `NOTICE.md` conditional (`dca63fd`); `workflows/standardization_workflow.md`
censuses vendored content and scaffolds `NOTICE.md` from the template (`f0d744a`).
Re-measured by Tester Gate 2 round 1 at `ae5c732`: the `e3d7bc2` result (0 hits for
`NOTICE` in `scripts/` and `docs/standards/templates/`, a single hit in
`close_workflow.md:22`) no longer holds. Observed: `config/template_gates.json:128`
names `NOTICE_TEMPLATE.md`, and `make verify` exit `0` accepts the new template.
The probe tuple is unchanged by design (`D8`).

### - [x] `F-103-N1` — `session_start.py` boot claimed the nucleus anchor instead of the host's — closed on re-measurement

**Reported.** A host listed it as "to verify, not to fix": `--boot` in a host
resolved the root to the submodule and wrote the nucleus anchor.

**Re-measured at `e3d7bc2`: not reproduced, already closed.**
`scripts/session_start.py` `anchor_root()` (lines 61-80) returns the host root in
submodule mode (`F-BOOT-2`, Sprint 044). `sed -n 56,81p scripts/session_start.py`
shows the mode test. The host's own latest session boot wrote the host anchor
(`session_id` updated in the host's `docs/active_state.json`), which agrees.

**Closed on that basis**, not on the sprint record that claimed the fix. Filed as
ticked so the id is no longer unknown to this register. No Sprint 054 unit.

---

## Found by Sprint 055 QA Gate 1 round 4 — unsandboxed entry points (measured on a host fixture)

### - [ ] `F-055-N1` — unsandboxed execution entry points remain agent-writable, so the write-deny set of `F-115-N2` `N3` reduces exposure and is not a boundary

**Defect.** Claude Code runs hooks, MCP servers, subagent `hooks:` and some helper
processes outside the sandbox. The template write-denies six `.agents` trees
(`a2c0ecc`), yet the vectors below are still writable by the sandboxed agent and each
one marked *measured* read `.env` outside the sandbox on a host fixture (host
identifiers omitted, `RA-15`). `agents.md` `RA-19` (`4bce799`) forbids any document
from claiming otherwise until the enumeration below is complete.

| ID | Vector | Evidence | Status |
| :--- | :--- | :--- | :--- |
| `Q1` | Hooks put the writable `.agents` root on `sys.path` and import `_mode`; an agent-written `.agents/_mode.py` runs unsandboxed on every Bash call | `hooks/on_commit.py:30-32`; same pattern in `hooks/on_init.py`, `hooks/on_commit_msg.py`, `scripts/persist_session_context.py` | measured. Sprint 056: closed by the whole-`./.agents` deny (`bb2463a`; refused in `SANDBOX_ENUMERATION.md` §5 `R01`) |
| `Q2` | `scripts/submodule_purity.py`, run by `on_commit.py`, calls `git -C .agents status`, which honours a `core.fsmonitor` the agent can set in `.git/modules/.agents/config`. The same holds for any unsandboxed `git` at the host root, including the human's own: it runs the submodule's `core.fsmonitor` (measured QA Gate 1 round 6, git 2.54.0) | `scripts/submodule_purity.py`, `hooks/on_commit.py` | measured. Sprint 056: corrected 2026-10-21: the submodule gitdir was writable at base through `git -C .agents config` and runtime-built paths, not approval-gated (`SANDBOX_ENUMERATION.md` section 6, `M01`-`M08`); closed by the gitdir write-deny (`R1`); host `.git/config` / `.git/hooks` sandbox-denied (`M04`, `M05`) |
| `Q3` | MCP servers of `claude/mcp.json` start unsandboxed from writable `.agents/mcp_servers/` and a host-root `graphify/` package (`-m graphify.serve` without `-I`); the launcher of the GitHub MCP is agent-writable | `claude/mcp.json` | measured. Sprint 056: `mcp_servers/` closed by the whole-`./.agents` deny (`bb2463a`); host-root `graphify/` shadow closed by `-I` in the `graphify` MCP args (`a6d5687`; `import graphify` with `-I` resolves to the venv copy, without `-I` to the shadow) |
| `Q4` | Subagent definitions in writable `.agents/agents/` (symlinked into `.claude/agents/`) can carry `hooks:` that run unsandboxed | `agents/*.md` | measured. Sprint 056: closed by the whole-`./.agents` deny (`bb2463a`; `R03` refused) |
| `Q5` | The human route `make -f .agents/Makefile graphify-deep` runs a recipe the agent can edit | `Makefile` `graphify-deep` | derived, not run. Sprint 056: closed by the whole-`./.agents` deny (`bb2463a`; `R04` refused) |
| `Q7` | Hooks run bare `python3` from `PATH`; an active host venv makes the interpreter and its `.pth` files agent-writable | `hooks/*.py` command lines in `claude/settings.hooks.json` | record, pre-existing. Sprint 056: open, owner is the host environment (`E15`; project `venv/` writable, `R11`) |
| `Q11` | `.agents/agents.md`, `rules/`, `workflows/` are writable: instruction tampering, not execution | `agents.md`, `rules/`, `workflows/` | record, pre-existing. Sprint 056: inside `.agents` closed by the whole-`./.agents` deny (`bb2463a`; `R05`-`R07` refused); host `CLAUDE.md` and `.claude/rules/` stay open (`E16`, host-owned instructions; writable and loaded as instructions, measured by operation, `SANDBOX_ENUMERATION.md` section 6.8, `Q04`) |

**Required deliverable.** The `RA-19` enumeration: a measured list of every
unsandboxed entry point (hooks, MCP servers, subagent `hooks:`, `make` recipes, helper
processes) with, per entry, whether the agent can write what it executes. Until it
exists, no document states that a secret or the host is out of the agent's reach;
current wording is in the `N3` row of `rules/project_topology.md` section 4.

**Reproduce.** Each measured row: write the named file in a scratch host fixture,
trigger the named invoker, observe a read of `.env` from outside the sandbox. `Q5`:
`git diff -- Makefile` after an agent edit shows the recipe change a human would run.

**Routed:** Sprint 056. Not taken by Sprint 055 (scope cut after Gate 1 round 4;
doc wording reworded in Sprint 055 units `U37`, `U38`, `U40`).

**Sprint 056 status (2026-10-12). Box stays unticked (`D13`).** The `RA-19`
enumeration now exists: `docs/sprints/056-core-pipeline/SANDBOX_ENUMERATION.md`
(`993c5e2`, re-measurement in section 5 by unit `B4`). Per row:

| Row | Sprint 056 status | Closed by |
| :--- | :--- | :--- |
| `Q1`, `Q3` (`mcp_servers/`), `Q4`, `Q5`, `Q11` inside `.agents` | closed | whole-`./.agents` deny (`bb2463a`) |
| `Q3` host-root `graphify/` shadow | closed | `-I` in the `graphify` MCP args (`a6d5687`) |
| `Q2` | closed for the submodule gitdir (corrected: was writable at base, not approval-gated) | gitdir write-deny (R1, `SANDBOX_ENUMERATION.md` section 6); host `.git/config` / `.git/hooks` sandbox-denied (M04, M05) |
| `Q7` | open | host environment (project venv) |
| `Q11` host `CLAUDE.md` | open | host-owned instructions |
| `E8` (new vector) | import shadowing closed | same deny (`bb2463a`) |

`E8`: the host `.git/hooks/pre-commit`, `commit-msg` and `pre-push` that
`install.py` installs execute `.agents` code on any `git commit` or push, including the
human's. Its import shadowing (`W26`) is closed by the same deny; the hook files
themselves are sandbox-denied (M04), not approval-gated.

`Q2` correction (measured 2026-10-21, `SANDBOX_ENUMERATION.md` section 6, sessions 6-7):
the register row and the 2026-10-12 status above recorded `Q2` as "approval-gated". That
was wrong. At base the sandboxed agent could write the submodule gitdir
`.git/modules/.agents/` (config through `git -C .agents config core.fsmonitor`, hooks, a
`commondir` redirect), and its own `git commit` made the unsandboxed `PreToolUse` hook run
the agent-set `core.fsmonitor`; the permission-layer approval fires only when a command
names the path. Remediation R1 (template; SHA in the sprint log) adds
`./.git/modules/.agents` to `denyWrite` and `Edit(/.git/modules/.agents/**)` to
`permissions.deny`; session 7 measured every gitdir write refused and commit, push and
boot working. Measured at the sandbox layer only. Host `.git/config` and `.git/hooks` are
refused by the sandbox itself (M04, M05).

`E14` correction (measured 2026-10-21 by operation, `SANDBOX_ENUMERATION.md` section 6.8,
sessions 8-9): `.mcp.json`, `.claude/settings*.json`, `.claude/agents/`,
`.claude/commands/`, `.claude/skills/` and `~/.claude/` are sandbox-denied, measured by
operation (section 6.8), not approval-gated. Writable by the sandboxed agent: host
`CLAUDE.md` and `.claude/rules/` (instruction tampering), and `.claude/hooks/` (its
files run only if a sandbox-denied settings file names them). No vector in this finding
is now classed approval-gated.

The finding stays open and the box stays unticked, for two reasons: `Q7` (the project
`venv/` is writable, so a hook that runs bare `python3` from an active venv executes
agent-writable code) and host `CLAUDE.md` plus `.claude/rules/` (instruction tampering,
host-owned instructions). Not every row is "not writable by the agent", so `RA-19`
wording stands: write-denies reduce exposure; they are not a boundary.

**Sprint 059 status (2026-11-09). Box stays unticked.** Units C-01 (`01e92b8`) and
C-01b (`cf0483c`) re-measured the vectors in
`docs/sprints/059-core-pipeline/SANDBOX_ENUMERATION.md` (sections 4 and 6). Two CLI
versions were measured and the verdicts differ: 2.1.119 (the driver binary) and 2.1.319
(the parent harness and its sandbox). Existing `Q` rows above are not rewritten.

| Vector | CLI 2.1.119 | CLI 2.1.319 | Cases (section) |
| :--- | :--- | :--- | :--- |
| Gitfile vector: `<dir>/.git` file, agent-made gitdir whose `config` sets `core.fsmonitor`, then `git add <dir>` | open; the unsandboxed trigger is measured: the CLI startup `git status` ran the planted command | open; the set-up succeeds (marker written by the sandboxed run); the unsandboxed trigger is `unmeasured` | `V119`, `P2`, `V319`, `B2.gitfile-in-subdir` (4.1, 6.5) |
| Gitfile vector against the case `D` deny list | not closed by any `.git/*` entry: a path that is not under `.git` cannot be covered by a finite `.git/...` list; a glob deny is `unmeasured` | same | `D119`, `D319`, `VG.*` (6.6) |
| `.git/modules/*`, `.git/worktrees/*` | open without a deny; closed by a `denyWrite` entry in the fixture; the `worktrees` entry makes `git worktree add` fail | same | `D119`, `D319`, `M4`, `M6` (4.1, 6.6) |
| `.git/commondir` | open; unsandboxed triggers: the CLI startup `git status` and the `PreToolUse` hook's `git diff --cached` on a `git commit` call | refused in the real nucleus and in the 2.1.319 clone | `A1`, `A2`, `A5`, `B`, `C319` (4.1, 6.3, 6.4) |
| `dangerouslyDisableSandbox` | refused | refused with `--permission-mode default`; ran unsandboxed with no human in a session that inherits the user's `permissions.defaultMode = "auto"`; `N319` and `N319b` differ only in `--permission-mode` | `N119`, `N319`, `N319b` (6.7) |

Not measured: a 2.1.319 unsandboxed trigger of the gitfile vector, a glob `denyWrite`
for it, and the interactive 2.1.319 behaviour with a human prompt (sections 6.5, 6.6,
6.7). The block `B-06` is not shown to open any of these on 2.1.319, because no 2.1.319
session ran without it (section 4.2). The gitfile vector is the content that no
`denyWrite` entry of the case `D` list closes; with the `Q7` and host `CLAUDE.md` rows
it keeps this finding open.

**`Q` identifier correspondence** (requested by `PIPELINE_AUDIT_REPORT-055.md` `F2`).
`Q6`, `Q8`, `Q9`, `Q10` are ids of the Sprint 055 `SPRINT_LOG` register, not rows of the
table above:

| Id | Meaning | Resolution |
| :--- | :--- | :--- |
| `Q6` | `Makefile` comment (Sprint 055 `task_scope.md:70`) | not a row of this finding |
| `Q8` | `KI-055-2` | closed `afe4552` |
| `Q9`, `Q10` | `KI-055-3` | closed `ed1fa11`, `1118cfb`, `e0bed15`, `5fa4d37` |

---

## Reported by host H1 — 2026-10-22 triage (report against `v4.38.0`)

Host H1 sent a framework-class report in two messages on 2026-10-22, pinned at
`v4.38.0`, and asked for one verdict per item. The nucleus re-measured part of it
at `v4.39.0` and the human confirmed the verdicts the same day. They were sent
back to the host and, until Sprint 058, recorded nowhere in this register
(`rg -c "host H1"` on this file printed nothing). This section is that record and
the first triage of the upstream channel `agents.md §4 feedback_upstream` now
describes. Source: the two messages and the verdict reply, recovered from the
nucleus session transcript of 2026-10-22. Genericized per `RA-15`: no host name,
paths or business logic; host finding ids (`F-115-N*`) are kept because the
Sprint 054 intake above already uses them.

**Confirmed in code at `v4.39.0`** before the verdicts: B-9/E, C-3, A-4/B-1, B-2,
B-6, B-3. Every other `accept` is reproduced at the start of the unit that takes it.

**Message 2/2** proposed the channel itself (outbox schema, transport, intake
triage, closure). Accepted as an extension of `§4`, not a new `RA-20`; delivered
by Sprint 058 Wave A (plan D1-D4).

The host's message counted 43 findings. The table has 45 rows: 43 carry a
request, and R-1 and R-2 carried none (the nucleus already covered them).

| Item | Defect, in brief | Verdict | Where it stands |
| :--- | :--- | :--- | :--- |
| R-1 | Reproduce before repair | no request (covered by `rules/code_craft.md §6`) | host deletes its copy |
| R-2 | `Repro:` trailer | no request (covered by `hooks/on_commit.py`) | host deletes its copy |
| R-3 | `Repro: manual` exists only on paper | see B-2 | shipped `v4.40.0` with B-2 |
| R-4 | The gate is never the first verifier | accept | Sprint 058 B-01, B-04 |
| R-5 | A fix to a shared module runs its stack's full suite | accept (host-configurable path list) | Sprint 058 B-01, B-07, B-08 |
| R-6 | Replay is pytest only | merge-into:`KI-054-1` | Sprint 058 B-13 |
| R-7 | `remediation-regression` label | see A-1 | Sprint 058 with A-1 |
| R-8 | A test that reads source text is not a reproduction | accept | Sprint 058 B-02, B-14 |
| R-9 | Abort criteria close only by the observation they name | accept | Sprint 058 B-09, B-11 |
| R-10 | The close lists every Tests/Verification row with its result | accept (extends `F-114-N7` to the close) | Sprint 058 B-09, B-10 |
| A-1 | Remediation chains before a gate never count | accept | Sprint 058 B-01, B-05, B-06 |
| A-2 | Abort criteria have no owner or cadence | accept (with R-9) | Sprint 058 B-11 |
| A-3 | Phase 7 command paths resolve to a host copy | merge-into:`KI-054-2` | per-file notes shipped `v4.40.0` (`f40b14f`, `ee1ac65`); one `agents.md §0` row in Sprint 058 B-15 |
| A-4 | Three `Repro:` grammars | accept | shipped `v4.40.0` (`143b24e`, `80a2317`) |
| B-1 (`F-115-N4`) | Hook and replay disagree on the vitest test-id grammar | merge-into:A-4 | shipped with A-4 |
| B-2 (`F-115-N5`) | `Repro: manual` can never pass; `*.spec.ts` not a test path | accept | shipped `v4.40.0` (`143b24e`) |
| B-3 (`F-115-N6`) | `check_task_scope.py` splits a cell on an escaped pipe | accept | shipped `v4.40.0` (`7ba6c33`); the same split in three other scripts is `KI-057-3`, Sprint 058 C-01..C-05 |
| B-4 (`F-115-N7`) | Replay reports an unrunnable test as a violation | accept | shipped `v4.40.0` (`6a7f830`) |
| B-5 (`F-115-N8`) | Replay needs `.git/worktrees`, which the sandbox denies | accept (absorbs D-7) | not reproduced: Sprint 057 `M3` measured `git worktree add` allowed on a nucleus-shaped fixture (`docs/sprints/057-core-pipeline/SANDBOX_DB_MEASUREMENT.md`); a host-shaped re-measurement is not scheduled |
| B-6 (`F-115-N9`) | `TEST_PATH` misses `tests.py` | merge-into:B-2 | shipped with B-2 |
| B-7 (`F-115-N10`) | `check_role_artifact.py` on `SubagentStop` demands a row from a read-only role | accept (recurrence of `F-107-N1`) | shipped `v4.40.0` (`0798f3a`); the retired hook entry is `KI-057-4`, Sprint 058 C-06..C-08 |
| B-8 (`F-115-N11`) | `model_ledger.py` rewrites the nucleus ledger from a host | accept | shipped `v4.40.0` (`5fb640b`) |
| B-9 (`F-115-N12`) | `SessionEnd` → `suspend` unseals a sealed sprint | accept, highest priority | shipped `v4.40.0` (`a1b7a99`) |
| C-1 | The post-deploy certify commit forces a reconcile | accept | shipped `v4.40.0` (`456520e`) |
| C-2 | A reconcile commit that writes the roadmap cannot cite itself | accept | shipped `v4.40.0` (`0212875`) |
| C-3 | `make verify` writes `__pycache__` into a write-denied tree | accept | shipped `v4.40.0` (`de29a6c`) |
| C-4 | Boot bridge advisory false positive | merge-into:`KI-056-4` | shipped `v4.40.0` (`b3356df`) |
| C-5 | `Repro:` evidence lost at squash | accept | shipped `v4.40.0`: the squash body is passed explicitly (`8b9b6d7`, `a4b5b65`) |
| C-6 | `audit_plan.py` does not check full-suite rows | merge-into:R-5 | Sprint 058 B-07, B-08 |
| C-7 | The owner/writer split costs a dispatch per trivial step (`ADR-0017`) | closed by `ADR-0020` (`docs/decisions/ADR-0020-owner-writer-dispatch.md`) | Sprint 059: ADR created `cc9d2f0` (F-01); `owner_writes` bounds `0892ad7` (F-02); `check_role_artifact.py --owner-commit` `a375fdf` (F-03); `ADR-0017` marked "Amended by ADR-0020" `e51acc2` (F-04) |
| C-8 | Plan extraction is not deterministic | accept | shipped `v4.40.0` (`aa7c048`, `scripts/extract_plan.py`) |
| C-9 | Anchor free-text fields have no writer | accept | not reproduced: Sprint 057 W25 recorded it `RECORD` (`docs/sprints/057-core-pipeline/SPRINT_LOG.md`) |
| D-1 | `.env` read and `stat()` denied | merge-into:`KI-056-1` | Sprint 059 |
| D-2 | Docker socket | reject: no request (accepted human-run) | closed |
| D-3 | `gh` TLS failure under the sandbox | merge-into:`KI-056-1` | Sprint 059 |
| D-4 | A `git pull`/checkout that rewrites `.claude/settings.json` is missing from the sandbox table | accept (documentation) | Sprint 059 |
| D-5 | Boot bridge advisory | merge-into:`KI-056-4` | shipped with C-4 |
| D-6 | `.agents/hooks` write-deny breaks `make verify` | merge-into:C-3 | shipped with C-3 |
| D-7 | `.git/worktrees` | merge-into:B-5 | with B-5 |
| D-8 | pnpm store lock after a workspace change | merge-into:`KI-056-6` (re-measure with a config change) | Sprint 059 |
| D-9 | Chromium / Playwright | reject: no request (accepted human-run) | closed |
| D-10 | The mandated graph rebuild is unsandboxed or human-run, and `graph_sync` does not say so | accept (documentation) | Sprint 059 |
| D-11 | `open` / `osascript` | reject: no request (accepted) | closed |
| D-12 | No agent path for database-backed tests | merge-into:`KI-056-1` (touches `RA-09` and `RA-19`; needs an amendment) | Sprint 059 |
| E | `SessionEnd` → `suspend` evidence and five proposal points | merge-into:B-9 (all five points accepted) | point 1 shipped with B-9; point 2 (suspend only the ending session) is `KI-057-2`, Sprint 059; points 3-5 have no unit yet |

## Reported by a host — 2026-11-01 (direct session message, accepted during Sprint 058 Phase 7)

A host session sent one free-form message on 2026-11-01, outside the outbox schema
(`agents.md §4 feedback_upstream`). The nucleus first returned it with the
instruction to fill the schema. The human then accepted it directly the same day,
after the nucleus reproduced both defects on its own transcripts (below). It is the
host's "Message 4"; its "Message 3" (the replay counts a run that executed no test
as `FAILS_AT_COMMIT`) has not been sent and is not triaged here. The ids are
assigned by the nucleus. Genericized per `RA-15`: no host name, paths or session id.

### - [x] `F-116-N1` — `session_cost.py` takes a cold-cache turn as the cycle baseline, so the ratio is `None`

- **Host evidence:** a 392-turn host session, 5 cycles, `first` = 0 in 4 of them,
  so no ratio could be computed even by hand.
- **Nucleus reproduction:** `python3 -I scripts/session_cost.py --session <id> --json`
  over every nucleus transcript printed `first_turn` = 0 in cycle 1 of 11 sessions.
  The first usage-bearing turn of session `0c9ba7ee` reads `cache_read_input_tokens`
  0 and `cache_creation_input_tokens` 44,264: the turn writes the cache instead of
  reading it. `cycle_summary` (`scripts/session_cost.py:128-133`) takes `reads[0]`
  as `first` and returns `ratio: None` when it is 0. `segment_cycles` also opens a
  cycle on such a turn, because 0 is below `previous * RESET_RATIO`.
- **Answer to the host's question 3:** not a parsing defect. The cycle shape is
  expected, and the baseline choice is the defect.
- **Proposed direction (decided at triage):** take the baseline as the first turn's
  context size (`cache_read + cache_creation + input`), not `cache_read` alone. The
  host proposed the minimum non-zero `cache_read`.
- **Verdict:** accept (Sprint 059 Phase 1 triage, 2026-11-02), reproduced in the
  nucleus: a loop of `python3 -I scripts/session_cost.py --session <id> --json` over
  the 33 nucleus transcripts exited 0 per session and counted `sessions=33
  first_turn_zero_cycle1=11`. Decision (plan Design `D1`): the cycle baseline is the
  first turn's context size, `cache_read + cache_creation + input`; the host's
  minimum non-zero `cache_read` was rejected because it discards the real start
  turn.
- **Closed (Sprint 059, 2026-11-09):** unit A-01, commits `224b276`
  (`fix(session_cost): take the cycle baseline from the first turn's context size`)
  and `9584809` (`fix(session_cost): cut context cycles on context size, not
  cache_read`).

### - [x] `F-116-N2` — the `rules/token_economy.md §3.1` bound has no in-session invoker

- **Host evidence:** a host cycle climbed to 5.7× with no signal during the session.
  The human had to ask whether spend was being audited.
- **Nucleus reproduction:** `scripts/session_probe.py` runs only from the boot
  (`scripts/session_start.py:673`). `grep -rn "session_cost\|session_probe" hooks/`
  printed nothing, so no hook, Phase 6 step or `token_economy_agent` invoker measures
  the ratio while the session runs (`RA-16`).
- **Host proposal:** (a) a periodic in-session measurement that warns at soft and
  blocks new work at hard; (b) see `F-116-N1`; (c) a declared Phase 6 invoker.
- **Open questions for triage:** hook or workflow step (a hook runs outside the
  sandbox, so the `RA-19` enumeration applies); block or warn at hard while
  calibration is n=1.
- **Verdict:** accept (Sprint 059 Phase 1 triage, 2026-11-02), reproduced in the
  nucleus: `grep -rn -e session_cost -e session_probe hooks/` exited 1 with no
  output. Answers to the open questions (human decisions of 2026-11-02, plan Design
  `D2` and `D3`): the invoker is a Phase 6 workflow step, not a hook, because a hook
  runs outside the sandbox and would reopen the `RA-19` enumeration; at hard (15×)
  the measurement warns and exits 0 while calibration is n=1, and blocking at hard
  is out of scope until n > 1. `D2` is provisional: `ADR-0018` (unit A-07) may
  replace the method after the Sprint 059 token-economy study.
- **Closed (Sprint 059, 2026-11-09):** unit A-02, commits `f2e9fae`
  (`feat(scripts): add the --bound status to session_cost`) and `0e0973b`
  (`fix(scripts): report HARD in session_cost when the first turn measures zero`).
  Invoker verified by `grep -n -e "--bound" workflows/pipeline_workflow.md
  scripts/session_cost.py`: `workflows/pipeline_workflow.md:24` (Phase 6 row, "Cost
  bound, per unit": `run python3 scripts/session_cost.py --bound`, declared as the
  `RA-16` in-session invoker); the implementation is `scripts/session_cost.py:429`.

## Reported by a host — Sprint 063 intake (channel A, measured against `v4.45.0`)

These entries arrived through the channel A outbox; the ids are the host's and the text is genericized per `RA-15`. The nucleus main session measured them on 2026-12-26 at `6889f52f` (release `v4.45.0`) in a throwaway host, a new repository with the nucleus as its `.agents` submodule; `backend/a.py` is a file of that throwaway host, not of the reporting host. The Sprint 063 fixes shipped in `v4.46.0`.

| Id | Artifact | Defect, in brief | Command and exit code at base | Verdict | Where it stands |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `H-GRAPH-1` | `scripts/session_probe.py` | The boot does not report a missing submodule graph | In a host with its own graph, `session_probe.probe_graph()` returned `None` (function call, no exit code); `python3 .agents/scripts/graph_battery.py` exit 2, `graph missing` | accept | Fixed in `71127d31` (H-01); the related Gate 1 condition for hosts is in `7deffdc4` (H-02) and `d2249660` (H-07) |
| `H-GRAPH-2` | `scripts/graph_query.py` | The query reads the wrong graph in a host without `--root` | `python3 .agents/scripts/graph_query.py impact backend/a.py` without `--root`: exit 0, correct answer; no longer reproduced | merge-into:`RV-62-68` | Fixed in `2e907e3e` (Sprint 062) |
| `H-GRAPH-3` | `scripts/check_graph_usage.py` | A search that the graph-first hook blocked counts as a violation | `check_graph_usage.first_violation` with a blocked search followed by a query returned a violation; control with the query first: `None`. Exit code: n/a (function call) | accept | Fixed in `7d1bfcb1` (H-03) |
| `H-STATE-1` | `scripts/session_state.py` | `open-sprint` keeps the previous sprint's `slug` | `python3 .agents/scripts/session_state.py open-sprint --id 3`: exit 0, `slug` kept the old value | accept | Fixed in `b8a24d18` (H-04) |

## Reported by a host — Sprint 066 intake (channel A, measured against `v4.46.0`)

These entries arrived on 2026-12-27 through the channel A outbox of a host that the nucleus had not registered in `.upstream_hosts.json` until that day; the ids are the host's and the text is genericized per `RA-15`. The nucleus main session measured them that day by calling the named functions or running the named commands on throwaway repositories. A measurement that names a function has no exit code: n/a (function call). The human decided on 2026-12-27 to defer the two rows without a measurement to Sprint 065, which measures them before their verdict. Sprint 064 later measured one of them, `S117-quality-audit-tree-sitter-segfault`, and rejected it. The two `S118` rows arrived later and were measured on 2026-12-28.

| Id | Artifact | Defect, in brief | Measurement | Verdict | Where it stands |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `S117-task-scope-one-digit-ids` | `scripts/check_task_scope.py` | Plan unit ids that do not have two digits are not read | `plan_findings`: `A-1` and `A-100`, in both files, reported as absent from the plan; plan `A-01`, `A-2` and scope `A-01`: no finding | accept | Fixed in `5da36e37` (Sprint 066 unit B-13) |
| `S117-gate-round-sequence-per-unit` | `scripts/check_gate_log.py` | Rounds are counted over the whole log, not per unit | `round_findings`: two units with round 1 each, one finding; rounds 1 and 3 of one unit with round 2 of another, no finding | accept | Fixed in `1f4e0ad9` (Sprint 066 unit B-14) |
| `S116-M6` | `scripts/check_gate_log.py` | One notes row satisfies the gate rows of every unit | `remediation_findings`: two units at round 2 with no notes, 2 findings; with one notes row, 0 | accept | Fixed in `1f4e0ad9` (Sprint 066 unit B-14) |
| `S117-gate-findings-id-tail-and-threshold` | `scripts/check_gate_log.py` | (1) The tail of a longer finding id is read as the id. (2) Rules start at a nucleus sprint number compared with the host's own sprint id | (1) `finding_row_findings`: `QA-B1-A15-1`, listed in its table, reported as missing `A15-1`. (2) `NOTES_FROM`, `FINDINGS_FROM` and `ROUNDS_FROM` (read) | accept | Fixed in `1f4e0ad9` (part (1), Sprint 066 unit B-14) and `360a0ebc`, `962a6842` (part (2), Sprint 064 units G-06, G-11); a host sets its start sprints in `.agents-gate-log.json` |
| `S116-N2` | `scripts/check_fix_reproduces.py` | A parent run that executes no test counts as a reproduction | Throwaway repository whose parent ends with exit 1 before collection: verdict `OK` for a test that asserts `True`; control where the parent runs the test: `PASSES_ON_PARENT` | accept | Fixed in `55503599` (Sprint 066 unit B-15) |
| `S116-N2-R` | `scripts/check_fix_reproduces.py` | A `fix(` commit whose test a later commit repaired stays a violation | `check_fix_reproduces.py --range` on a fix with a broken test and a later `test(` repair: exit 2, `FAILS_AT_COMMIT` | accept | Appendix 065 (unit B-10 of Sprint 066 adds the row) |
| `S117-fails-at-commit-unrepairable` | `scripts/check_fix_reproduces.py` | Same defect, seen on a pushed commit | The measurement of `S116-N2-R` | merge-into:`S116-N2-R` | Appendix 065 (unit B-10 of Sprint 066 adds the row) |
| `S116-R6-vitest-root` | `scripts/check_fix_reproduces.py` | The vitest replay needs `node_modules` at the repository root | `vitest_problem` on a repository whose package is in a subdirectory: `no node_modules` | accept | Fixed in `ca16cc20`, `e6155990`, `eebda901` (Sprint 064 units G-03, QG6-1, QG7-1); a JS/TS id with no `pnpm-lock.yaml` is `UNREPLAYED` |
| `S117-vitest-replay-subdir-package` | `scripts/check_fix_reproduces.py` | Same defect, with the working directory of the run | The measurement of `S116-R6-vitest-root` | merge-into:`S116-R6-vitest-root` | Fixed in `ca16cc20`, `e6155990`, `eebda901` (with `S116-R6-vitest-root`) |
| `S116-QA-T1b-R3-1` | `scripts/check_gate_log.py` | No check that the notes hold every command of the gate | `remediation_findings` with one notes row whose command is `true`: no finding | accept | Fixed in `7a2e98a0` (Sprint 064 unit G-05); in a host, only when `.agents-gate-log.json` sets the `scripts` key |
| `S116-R7-scope` | `rules/qa_and_testing.md` | The stop rule counts labels per sprint and stops one block | `grep -n "in one sprint" rules/qa_and_testing.md`: exit 0, lines 67 and 68 | accept | Fixed in `bb271ecf` (Sprint 064 unit G-08): labels count per unit when the log uses the `Unit` column; remediation chains stay counted per sprint |
| `S116-P5` | `workflows/pipeline_workflow.md` | Phase 5 does not say that an IDE completion or a generic continue phrase is not the approval | `grep -niE "implement the plan\|ship it\|generic continue\|plan-completion" workflows/pipeline_workflow.md`: exit 1. The part on naming one `Sprint_ID` is already in Phase 5 | accept | Fixed in `57089b03` (Sprint 064 unit W-01) |
| `S116-reconcile-ledger-only` | `workflows/reconciliation_workflow.md` | The workflow does not say that the ledger commit may touch only the exempt files | `grep -nE "exempt\|touches only\|only these files" workflows/reconciliation_workflow.md`: exit 1 | accept | Fixed in `a0912452` (Sprint 064 unit W-02) |
| `S117-merge-keeps-retired-key` | `scripts/merge_json.py` | Retired scalar keys stay in the host settings | `merge` of the current template over `defaultMode: auto` and `disableAutoMode: disable`: both stay, and the template ships neither | accept | Fixed in `a59b44b3` (Sprint 064 unit C-03, in `scripts/install.py`); a host that already passed `v4.43.0` keeps `defaultMode: "auto"`, to delete by hand if the human did not choose it |
| `S116-M5` | `scripts/merge_json.py` | A retired hook in an event that the template lacks is not removed | `merge` over a `SubagentStop` entry of the retired command: removed, and an unrelated entry stays; no longer reproduced | merge-into:`KI-057-4` | Fixed in `5ff477b0` |
| `S117-denyread-blinds-meters` | `claude/settings.hooks.json` | The sandbox template hides the transcripts that the meters read | Read: `allowRead` holds `{{PROJECT_TRANSCRIPT_DIR}}`; `session_cost.py --bound` prints `OK` in a sandboxed nucleus session. Not measured in the reporting host | reject | Already in the template since `v4.43.0` (`99ad61a5`) |
| `S116-squash-orphans-cited-shas` | `workflows/deployment_workflow.md` | A squash merge orphans the cited SHAs | `git merge-base --is-ancestor <sha> origin/main` over the SHAs of `CHANGELOG.md`: every one of `v4.44.0`, `v4.45.0` and `v4.46.0` passes | reject | Already fixed: merge commit since Sprint 061 (`RA-08`, `cfbbef16`) |
| `S117-nucleus-changelog-orphan-shas` | `workflows/deployment_workflow.md` | The nucleus changelog cites SHAs that no clone resolves | Same command: 157 of 157 SHAs of `v4.42.0`, 104 of 105 of `v4.41.0` and 224 of 225 of `v4.43.0` do not resolve on `main` | merge-into:`S116-squash-orphans-cited-shas` | No new section is affected; the three sealed sections stay as they are |
| `S117-mcp-create-pr-interactive-form` | `docs/guides/GITHUB_ACCESS_GUIDE.md` | The GitHub MCP tool shows a form in place of opening the pull request | Not measured at the intake: the nucleus uses the broker, not that server. On 2027-01-01 the human ran the questions in a host: `create_pull_request` was called twice for one branch in the desktop app and returned a form, and the branch had no pull request. Not measured: the cause, the parameters of the call and the server version | deferred by the human | Appendix 065 row 37, open, not fixed: Sprint 064 unit W-03 `90ceb9be` describes the form in section 6 of the guide |
| `S117-quality-audit-tree-sitter-segfault` | `scripts/quality_audit.py` | The process ends with SIGSEGV on JS/TS files | Not measured; the host did not reproduce it either | deferred by the human | Appendix 065 (unit B-10 of Sprint 066 adds the row): measure first |
| `S118-graph-guard-reads-parent-transcript` | `scripts/graph_first_guard.py` | The guard judges a subagent by the transcript of the parent session | Read: `decide()` passes `transcript_path` to `queried_before()`. The host measured exit 0 with the parent transcript and exit 2 with the subagent transcript, as Gate 2 of Sprint 063 did | merge-into:`KI-063-16` | Fixed in `adb2d476` (Sprint 066 unit B-11) |
| `S118-readme-counts-pycache-skill-dirs` | `scripts/check_readme_counts.py` | A directory of `skills/` that holds only ignored bytecode counts as a skill | Throwaway clone at `19291884`: `python3 scripts/check_readme_counts.py` exit 0; with a `skills/` directory that holds only a `.pyc`, exit 2 (31 declared, 32 counted) and `git status --porcelain` prints nothing | accept | Fixed in `eb0dcbab` (Sprint 064 unit G-07) |

## Reported by a host — Sprint 064 intake (channel A, measured against `v4.47.0`)

The first three entries arrived through the channel A outbox with pin `v4.44.0` and had no verdict; the fourth is a row that Sprint 066 deferred until it was measured. The ids are the host's and the text is genericized per `RA-15`. The nucleus main session measured them on 2026-12-30 at `8be955a6` (release `v4.47.0` plus five documentation commits), on throwaway environments and repositories.

| Id | Artifact | Defect, in brief | Command and exit code at base | Verdict | Where it stands |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `H-MCP-1` | `requirements-core.txt` | The registered `graphify` MCP server cannot start from the core requirements | Environment built with `pip install --require-hashes -r requirements-core.txt`: `python -I -m graphify.serve graphify-out/graph.json` exit 1, `No module named 'mcp'`; control with `mcp` installed: exit 0 | accept | Fixed in `466053fe`, `bfda98d6` (Sprint 064 units C-01, C-02): the template registers no server |
| `H-REPRO-1` | `scripts/_repro_grammar.py` | A `fix(` commit whose only source change is `requirements.txt` is not judged | `check_fix_reproduces.py --range` on that commit: exit 0, `0 fix( commits in range`; control with a `.py` source: exit 0, `1 fix( commits in range`, `OK` | accept | Fixed in `cbbbf73d`, `d6648054` (Sprint 064 units G-01, G-02) |
| `H-GHMCP-1` | `claude/mcp.json` | The registered remote GitHub server may not complete its sign-in | The host command still prints `False` (no `registration_endpoint`), but `claude/mcp.json` no longer registers that server; no longer reproduced in the template | reject | Already fixed: the entry left the template in `19d050c0` (`v4.45.0`), and `scripts/merge_json.py` retires it from hosts |
| `S117-quality-audit-tree-sitter-segfault` | `scripts/quality_audit.py` | The process ends with SIGSEGV on JS/TS files | `quality_audit.py --report` over 150 generated TSX files, 116 runs in 4 parallel workers: every run exit 0, none ended by a signal, with the pinned `tree-sitter` 0.25.2 | reject | Not reproduced. The host report names `tree-sitter` 0.26.0, which the framework does not pin |

## How to work this file

1. **Reproduce before repairing.** Every item above states how. The
   *Inherited from host sprint records* section especially: a finding carried on
   the strength of an old record is the defect half of these findings describe.
   This rule governs **closing** an item too — tick a box on a re-measurement,
   never on a record that claims the fix landed.
2. **One concern per pull request.** `F-086-S1` and `F-086-S2` are the exception —
   they are two halves of one gap and fixing either alone leaves it open.
3. **Tick the box and keep the entry** when a finding is fixed, with the pull
   request that closed it, until the next release seals it into `CHANGELOG.md`.
4. **Delete an entry that no longer reproduces**, and say so in the commit. An
   open item that was silently dropped is indistinguishable from one nobody read.
