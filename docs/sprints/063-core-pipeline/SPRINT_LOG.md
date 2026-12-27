# 📝 Sprint Log: #063
**Session Tracker**: `4bd865d7-0692-46de-ba69-8ab04fdade2c` (session 153), tool `claude-code`, delegation `native`
**Role Active**: Orchestrator

---

## 🚦 Session Metadata
| Parameter | Value |
| :--- | :--- |
| **Active Layer** | `core-pipeline` |
| **Strategic Goal** | `host-findings-and-harness-policy`, as defined in `IMPLEMENTATION_PLAN.md` of this directory |
| **Intelligence State** | Certified (`intelligence_certified: YES` in `docs/active_state.json`) |
| **Start Time** | 2026-12-26T11:45:58Z |
| **Branch** | `ai-sprint/063` |
| **Base Commit** | `6889f52f` on `main` |

---

## 🏁 Sprint Progression
Tracking of atomic goals achieved during the session.

- [x] **Phase 1, Planning** (2026-12-26)
    - `[x]` Channel A read after the human gave the registry entry: four entries, each run against `6889f52f` in a throwaway host. Verdicts in plan row D4.
    - `[x]` Channel B: no issue in the repository (public API). Channel C: not checked, the public API does not show it.
    - `[x]` Plan drafted; `audit_plan.py` exit 0.
- [x] **Phase 2, Environment** (2026-12-26)
    - `[x]` `check_venv_relocatable.py` exit 0.
    - `[x]` `install_lock.py check` exit 0.
    - `[x]` No Docker container and no database touched.
- [x] **Phase 3, Roadmap Drafting** (2026-12-26)
    - `[x]` Branch `ai-sprint/063` created and sprint 63 opened with `session_state.py open-sprint`.
    - `[x]` Plan extracted with `extract_plan.py`.
- [x] **Phase 4, Assignment and rule audit** (2026-12-27)
    - `[x]` `agent_assignment.md` and `skill_assignment.md` written; `check_forge_ladder.py` exit 0.
    - `[x]` `task_scope.md` audited in 20 rounds; round 20 opened no `S0`-`S2` in the plan. RV-63-89 (`S3`) applied after the approval, by human decision.
- [x] **Phase 5, Approval Gate** (2026-12-27)
    - `[x]` The human approved the plan at `575331fb`; the decision is in `task_scope.md`, after audit round 20.
- [x] **Phase 6, Execution** (2026-12-27; the 36 units of `task_scope.md` have a commit; I-05 and I-06 are reverted in Phase 7)
- [x] **Phase 7, Quality Gate** (2026-12-27; Gate 1 round 2 and Gate 2 round 1, both `RECORD`)
- [x] **Phase 8, Sprint Closeout** (2026-12-27)
    - `[x]` Artifacts: `CHANGELOG.md` (`96cb9ac4`), `MODEL_LEDGER.md` (`658c2fdd`), `PHASE_REGISTER.md` (`71b0c462`), `graph_stats.json` (`6902b99a`), plan results (`da7883c8`).
    - `[x]` `noise_purge`: removed the empty `docs/sprints/063-core-pipeline/.claude/.cc-writes`; the root `.claude/worktrees` and `.claude/.cc-writes` belong to the harness and stay.
    - `[x]` `rules_optimization` skipped: skillopt stack absent (`ModuleNotFoundError: No module named 'scripts.train'`).
    - `[x]` `docs_freshness_gate`: exit 0 (WARN: no `graph_stats.json` for 024, 025, 051; `code_containers` not declared).
    - `[x]` `readme_counts`: exit 0. `repo_docs_check`: the four documents exist; the sprint adds no vendored content and changes no reporting channel or contribution gate.
    - `[x]` `host_term_scan`: `check_host_terms.py` exit 0, `ok` (0 findings in 983 files, 4 terms derived).
    - `[x]` `prompt_count_advisory`: exit 0 (277 tool uses, 269 decided by config, 5 other, 3 without decision, session `3603ecd9`).
    - `[x]` `double_gate_evidence`: the five required artifacts exist; QA round 2 and Tester round 1 `RECORD`; `check_task_scope.py` and `check_gate_log.py` exit 0.
    - `[x]` `plan_closure_gate`: `check_plan_closure.py` exit 0.
    - `[x]` `unit_cost_compare` (advisory): first run exit 2, the unit SHAs had no backticks (`84028401`); then exit 0 (total fresh 4028355, overhead 6802660).
    - `[x]` `graph_usage_check`: exit 2, `guard: registered`, 19 transcripts, all in the two human exceptions of KI-063-13; the lines are in `PHASE_REGISTER.md`.
    - `[x]` `heuristic_pulse_gate`: the human confirmed on 2026-12-27 the routing: `nucleus` for KI-063-3 to KI-063-16, KI-062-32 and KI-062-33 (appendix 066); `discard` for KI-063-1, KI-063-2 and the one telemetry entry; no `host` survivor, so `memory_index.json` gets `last_update` and `sprint_id` only.
    - `[x]` `memory_wipe`: `memory/telemetry/raw_errors.json` and `proposals.md` deleted after that confirmation, `memory/` removed.
    - `[x]` `platform_recheck`: `session_probe.py --force-platform` exit 0.
    - `[x]` `branch_audit`: exit 2 on `deploy-notes/062` only, because the sandbox denies the `gh` configuration; `git cherry -v ai-sprint/063 deploy-notes/062` marks its three commits `-`, so the deployment merge integrates it.
- [x] **Deployment `v4.46.0`** (`workflows/deployment_workflow.md`, session 160, 2026-12-27)
    - `[x]` `sprint_seal_gate` and `ledger_seal`: `[4.46.0] - 2026-12-27` sealed in `eb6aebb7`; `check_role_artifact.py --owner-commit HEAD`, `release` and `require-released --branch ai-sprint/063` exit 0, in separate invocations.
    - `[x]` `branch_push` and `pr_flow`: PR `#109`, five checks `success`; `.github/workflows` equal to `main`. After the human's yes, `merge_pr` with `merge` returned `d8feaa60`; `git merge-base --is-ancestor ai-sprint/063 origin/main` exits 0. Both pipelines of `d8feaa60` on `main` ended in `success`.
    - `[x]` `history_host_rewrite`: not run, by human decision of 2026-12-27. `check_host_terms.py --history origin/main` exits 2 with one finding, sha256 `cf2de4685d9a`, line 4 of `skills/readme-standardizer/README.md` in `2cee0ca8` (2026-03-29), already in `v4.45.0`. The human states that the project it names is their own Django template and holds nothing to hide. Later deployments that report only this finding cite this decision.
    - `[x]` `release_tagging`: `https://github.com/GstMirabal/Token-Optimized-Agent-Pipeline/actions/runs/52157073747`, launched and approved by the human, jobs `preflight` and `release` `success`; `verify-tag v4.46.0` exits 0; the tag points at `d8feaa60`, equal to `origin/main`; Release id 499905435, `https://github.com/GstMirabal/Token-Optimized-Agent-Pipeline/releases/tag/v4.46.0`, neither draft nor prerelease, body equal to the `[4.46.0]` section of `CHANGELOG.md`.
    - `[x]` `local_prune`: `ai-sprint/063` and `deploy-notes/062` deleted as integrated; `origin/deploy-notes/061` and `origin/deploy-notes/062` remain, because the sandbox holds no credential to delete them.
    - `[x]` `baseline_refresh`: `last_close_commit` `d8feaa60` equals `HEAD` of `main`; `topology_writeback`: `4.46.0-063-closed_successfully`; `bridge_lock_refresh`: both targets not stale, both locks at `d8feaa60`.
    - `[x]` Finding: `git switch main` with the local `main` at `6889f52f` left `agents/devops_agent.md` and `agents/qa_agent.md` unwritten, because the sandbox denies writes in `agents/`. Both files already equalled `origin/main`; staging them let `git merge --ff-only origin/main` finish with no write to them.
    - `[x]` Human step, 2026-12-27: `install_broker.py --tag v4.46.0` from a fresh clone; the five files in `~/.config/agents-graph` equal `git show v4.46.0:scripts/<file>` (`cmp` exits 0).
    - `[ ]` Human step, from a host after it raises its `.agents` pin: the GitHub MCP server binary (installed `v2.3.0`, pinned `v2.4.1`).

---

## 🧠 Rule Amendments & Heuristic Harvest
Extraction of knowledge for the **Memory Purge Protocol**.

| Friction Point | Resolution / Workaround | KI ID |
| :--- | :--- | :--- |
| The secret scan of `hooks/on_commit.py` passes a staged secret in a file whose name is NFD when `core.precomposeUnicode` is `true` (audit findings RV-63-30 and RV-63-40) | Closed by S-10 (`e6b96f8a`) | KI-063-1 |
| The secret scan of `hooks/on_commit.py` reads the replacement that `git replace` sets for a staged blob, and the commit records the original (audit finding RV-63-45) | Closed by S-10 (`e6b96f8a`) | KI-063-2 |
| The secret scan of `hooks/on_commit.py` passes literal secrets in common assignment forms, such as `const apiKey = "..."` and a JSON `"api_key"` key (audit round 7) | Open; `S0`; destination appendix 066 (D14) | KI-063-3 |
| The forbidden file names of `hooks/on_commit.py` are compared with case, so `server.PEM` passes (audit round 7) | Open; `S0`; destination appendix 066 (D14) | KI-063-4 |
| After `git replace --graft`, or with a line in `.git/info/grafts`, the force-push guard of `hooks/on_push.py` passes a push that rewrites `main` (audit finding RV-63-51) | Open; `S0`; destination appendix 066 (D14; human decision 2026-12-26) | KI-063-5 |
| `scripts/install.py` writes outside the project through a linked `.claude/agents`, `.claude/commands/agents` or git hook file; `hooks/on_init.py` runs it at session start (audit finding RV-63-56) | Open; `S0`; destination appendix 066 (D15; human decision 2026-12-26) | KI-063-6 |
| `scripts/install.py` writes outside the project through a linked `.claude` or `.claude/skills`, and `remove_retired_skills` deletes through it (audit round 9) | Open; `S0`; destination appendix 066 (D15), with KI-063-6 | KI-063-7 |
| `scripts/install.py` writes outside the project through a linked `.mcp.json` or `.claude/settings.json` (audit finding RV-63-4; measured again in round 10) | Open; `S0`; destination appendix 066 (D15; human decision 2026-12-26: unit S-08 left the sprint), with KI-063-6 | KI-063-8 |
| `test_a_child_process_past_the_time_limit_is_killed` of `tests/test_on_commit.py` fails at times in the whole suite: the fake `git` has not written `git.pid` when its 0.5 s limit ends (audit round 17: 2 of 5 runs, one of them on the base). Seen again 2026-12-27 at `a67f922c`: `make verify` exit 2 with this test alone red, then exit 0 on the next two runs | Open; `S2`; destination appendix 066 (D14) | KI-063-9 |
| `bridge_stale` of `scripts/bridge_state.py` raises `PermissionError` when a host `.cursor`, or the folder it links to, has no search permission, so the boot bridge step gives no advisory; nothing is written (audit finding RV-63-90: measured on `_bridge_triage` at the base). Gate 2 ran the whole boot with `.cursor` at mode 000: `session_start.py --boot --tool cursor` ends in a `PermissionError` traceback, exit 1, at the base and at `0a12afd3` | Open; `S2`; destination appendix 066 (D14) | KI-063-10 |
| In the nucleus, the boot refreshes `.bridge_claude.lock` and prints `content fresh` without comparing `.claude/settings.json` with `claude/settings.hooks.json`: `bridge_stale` of `scripts/bridge_state.py` checks only the links of the `claude` target. Measured 2026-12-27, after such a boot: `.claude/settings.json` still allowed `skills.sh` and lacked seven `permissions.deny` entries of the template (two for `~/.config/agents-github`, five `mcp__github__` tools) until the human ran `python3 scripts/install.py --target claude` | Open; `S2`; destination appendix 066 (D14; human decision 2026-12-27); workaround: run that command outside the sandbox after each release, then restart Claude Code | KI-063-11 |
| `scripts/loop_guard.py`, `scripts/session_start.py`, `scripts/cursor_adapter.py` and `scripts/install.py` import a host module `hooks/safe_write.py` in place of the framework's when the host root is in `PYTHONPATH` and the host `hooks/` holds an `__init__.py`: they add the framework root at the end of `sys.path`. Measured 2026-12-27 in a throwaway host at `b44b1146`; with `PYTHONPATH` unset the framework module is used | Open; `S3`; destination appendix 066 (D14; human decision 2026-12-27) | KI-063-12 |
| `scripts/check_graph_usage.py --current-sprint` decides `guard: registered` from the settings at audit time, so searches made before the hook was registered stop the close (`workflows/close_workflow.md` row `graph_usage_check`). Measured 2026-12-27 at `7d1bfcb1`: exit 2, 17 transcripts of this sprint, the last search at 06:40:45Z; `.claude/settings.json` has mtime 06:47:43Z and the first refusal of the hook is at 06:48:06Z | Open; `S2`; destination appendix 066 (D14; human decision 2026-12-27). Human exception of the same date: these 17 transcripts, whose searches are earlier than 2026-12-27T06:47:43Z, do not stop the close of Sprint 063; any other violation does. Second human exception, 2026-12-27, after Gate 2 (T1-1): it adds exactly two transcripts, `d744c874`/`agent-ab121e44a8632f020` and `3603ecd9`/`agent-abcd68c1ac8dcbba5` | KI-063-13 |
| The two findings of `_probe_work_graph` in `scripts/session_probe.py` propose `graphify update .`, which `agents.md` row `graph_sync` prohibits (noticed in H-01, `71127d31`) | Open; `S3`; destination appendix 066 (D14; human decision 2026-12-27) | KI-063-14 |
| `scripts/check_remediation_chain.py` exits 2 with `git blame ... no such path` when a `fix(` commit of the range changes a submodule pin, so Gate 1 of a host judges nothing. Measured 2026-12-27 in a throwaway repository, before and after I-03 (`a40f17bf`). Run from a subdirectory of the repository it also exits 2 (reported by the I-03 implementer) | Open; `S2`, appendix 066 (human, 2026-12-27) | KI-063-15 |
| The graph-first hook refuses a tree search of a subagent that already queried the graph. Measured 2026-12-27 in the transcripts of session `d744c874`: two of 11 subagents were refused 53 s and 4 s after the result of their own `graph_query.py` call. The cause is not measured; the likely one is that the hook receives the transcript of the main session, which held no query then. The reverse also happens (T1-1): the hook lets a subagent search that did not query, when the main session did. Gate 2 gave the guard both transcripts cut at the time of the search: exit 0 with the one of the main session, exit 2 with the one of the subagent. The payload of the live hook was not captured | Open; `S2`, appendix 066 (human, 2026-12-27) | KI-063-16 |

---

## 🚦 Quality Gate

| Gate | Round | Verdict | Class | Severity | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| QA Agent (Gate 1) | 1 | REJECTED | charter | S2 | Range `6889f52f..a67f922c`. Fix replay exit 0 (15 `fix(` commits), chains: 1, graph battery exit 0, `make verify` exit 0 (3618 passed). R1-1 and R1-3 charter, R1-2 instructing; R1-4 to R1-7 S3. R1-3 is in unit I-05: abort criterion 1 of the plan applies. |
| QA Agent (Gate 1) | 2 | RECORD | testifying | S2 | Judged `95e7d7fa`; diff since `a67f922c`. R1-1, R1-2 and R1-3 fixed. Fix replay exit 0, chains: 1, graph battery exit 0, `make verify` exit 0 (3444 passed, 2 skipped). New: R2-1 and R2-2 (S2), R2-3 to R2-8 (S3). |
| Tester Agent (Gate 2) | 1 | RECORD | testifying | S2 | Judged `0a12afd3`; code equal at `24423be7`. `make verify` exit 0 (3444 passed, 2 skipped); no regression; 21 mutations caught. `check_graph_usage.py --current-sprint` exit 2: T1-1 (S2). T1-2 and T1-3 are S3. |

### Gate findings

| Round | ID | Severity | File:line | Check |
| :--- | :--- | :--- | :--- | :--- |
| 1 | R1-1 | S2 | `docs/audits/HARNESS_PORTABILITY_AUDIT.md:21`, `:69`, `:70`, `:72`, `:75`, `:82` | `grep -n "not measured" docs/audits/HARNESS_PORTABILITY_AUDIT.md`: cells of section 2 with no closing criterion in section 6, against D11 |
| 1 | R1-2 | S2 | `rules/project_topology.md:44`, `agents/devops_agent.md:16`, `docs/architecture/GITHUB_BROKER_BLUEPRINT.md:119`, `docs/guides/GITHUB_BROKER_SETUP_GUIDE.md:222` | `grep -n "RA-19"` on the four files: they cite `RA-19` for claims limited to an enumeration; `rules/project_topology.md:113` says no enumeration lifts the prohibition |
| 1 | R1-3 | S2 | `hooks/on_commit.py:1306-1317` | `newly_added_dependencies` on a staged `pyproject.toml` that adds `requests>=2` to `extra-dependencies` of `tool.hatch.envs.test`, `tool.rye.dev-dependencies`, `tool.uv.constraint-dependencies` or `tool.flit.metadata.requires`: empty at HEAD, names `requests` with I-05 and I-06 reverted |
| 1 | R1-4 | S3 | `workflows/start_workflow.md`, row `bridge_check` | The row omits the third cause that withholds the host `cursor` install, a linked `.cursor` or mirror folder (S-05) |
| 1 | R1-5 | S3 | `workflows/start_workflow.md`, row `readiness_probe` | The row says that a stale `name` is dropped and omits `slug` (H-04) |
| 1 | R1-6 | S3 | `agents/qa_agent.md:22`; `workflows/pipeline_workflow.md`, Phase 7 row | `git diff --quiet <base>..HEAD -- .agents` exits 0 on a changed pin when `.gitmodules` sets `ignore = all` |
| 1 | R1-7 | S3 | `docs/sprints/063-core-pipeline/SPRINT_LOG.md:103` | The `Next Phase` line named Phase 6 as next while Phase 6 is ticked; corrected with this transcription |
| 2 | R2-1 | S2 | `docs/audits/HARNESS_PORTABILITY_AUDIT.md:96` | `sed -n 1828p hooks/on_commit.py` prints `def main() -> None:`; the row cited that line for `block()`, which the revert of I-05 and I-06 moved to 1628. Fixed in QG2-1 |
| 2 | R2-2 | S2 | `docs/decisions/ADR-0025-github-app-broker.md:28`, `:62`, `:87` | `grep -n "RA-19" docs/decisions/ADR-0025-github-app-broker.md`: boundary claims limited to an enumeration, against `rules/project_topology.md:113`. Fixed in QG2-2 to QG2-4: `ADR-0041` amends `ADR-0025` (human decision 2026-12-27) |
| 2 | R2-3 | S3 | `docs/roadmaps/core/pipeline/021-030-program-queue.md`, appendix 064 | Rows 1 to 3 hold more than ADR-0042 section 3.1 and the intro does not say so; N23 has no destination |
| 2 | R2-4 | S3 | `docs/audits/HARNESS_PORTABILITY_AUDIT.md`, rows N20 and N21 | The entry types omit `Write` and the bare tool names of `permissions.deny` |
| 2 | R2-5 | S3 | `docs/audits/HARNESS_PORTABILITY_AUDIT.md` section 8, Q-G | The id ranges omit N13, N15, N17, N18, N20 and N21 |
| 2 | R2-6 | S3 | `docs/roadmaps/core/pipeline/021-030-program-queue.md:1973` | Row order is work order, and row 15 is done with rows 3 and 4 |
| 2 | R2-7 | S3 | `workflows/repository_hardening_workflow.md:167` | A block dated 2026-11-24 says that the broker is not installed or measured |
| 2 | R2-8 | S3 | `docs/sprints/063-core-pipeline/SPRINT_LOG.md`, Remediation notes | No row for `check_gate_log.py`, `check_sprint_refs.py` and `graph_query.py impact` |
| 1 | T1-1 | S2 | `scripts/graph_first_guard.py:262` | `python3 scripts/check_graph_usage.py --current-sprint`: exit 2, 19 transcripts; 17 are in the exception of KI-063-13. The other two searched with the hook registered: `d744c874`/`agent-ab121e44a8632f020` (2026-12-27T11:05:27Z) and `3603ecd9`/`agent-abcd68c1ac8dcbba5` (2026-12-27T18:00:54Z). Also at the base. Recorded in KI-063-16; the human added the two to the exception of KI-063-13 on 2026-12-27 |
| 1 | T1-2 | S3 | `hooks/safe_write.py:256` | `install.py --target cursor` with `.cursor/rules` at mode 555: exit 1 as at the base, and the message names the temporary file without its directory |
| 1 | T1-3 | S3 | `docs/sprints/063-core-pipeline/SPRINT_LOG.md`, KI-063-10 | The whole boot was not run in that entry; corrected with this transcription |

### Remediation notes

| Gate | Round | Command | Exit |
| :--- | :--- | :--- | :--- |
| QA Agent (Gate 1) | 1 | `python3 scripts/check_fix_reproduces.py --range 6889f52f..HEAD` | 0 |
| QA Agent (Gate 1) | 1 | `python3 scripts/check_remediation_chain.py --range 6889f52f..HEAD` | 0 |
| QA Agent (Gate 1) | 1 | `python3 scripts/graph_battery.py` | 0 |
| QA Agent (Gate 1) | 1 | `venv_skillopt/bin/python -m ruff check --no-cache .` | 0 |
| QA Agent (Gate 1) | 1 | `venv_skillopt/bin/python scripts/quality_audit.py .` | 0 |
| QA Agent (Gate 1) | 1 | `python3 scripts/verify_references.py` | 0 |
| QA Agent (Gate 1) | 1 | `python3 scripts/check_host_terms.py` | 0 |
| QA Agent (Gate 1) | 1 | `python3 scripts/check_task_scope.py --current-sprint` | 0 |
| QA Agent (Gate 1) | 1 | `bash tests/test_installer.sh` | 0 |
| QA Agent (Gate 1) | 1 | `venv_skillopt/bin/python -m pytest -q -p no:cacheprovider <file>`, one job per test file, 5 at a time, `tests/test_on_commit.py` in 4 parts, in place of `make verify`: 109 jobs, 3444 passed, 2 skipped | 0 |

---

## 🛑 Abort Criteria

| Criterion | Command | Exit | Observation |
| :--- | :--- | :--- | :--- |
| 1 | `git diff --quiet e6b96f8a HEAD -- hooks/on_commit.py tests/test_on_commit.py` | 0 | Met: R1-3 (`S2`) is in I-05. I-06 (`e7a5bb17`) and I-05 (`ba06b7aa`) are reverted, and both files equal their state after S-10. Destination appendix 066 row 15 (human decision 2026-12-27) |
| 2 | `venv_skillopt/bin/python -m pytest -q -p no:cacheprovider tests/test_install_github_mcp.py tests/test_mcp_template.py` | 0 | Not met: P-02 landed (`eafbc4ea`), pin `v2.4.1`. Gate 2 compared the pinned checksum with the digest of the GitHub release API: equal. The binary was not downloaded in Phase 7 |
| 3 | `test -f docs/decisions/ADR-0042-harness-distribution.md` | 0 | Not met: A-01 allowed the decision and A-02 landed (`24526f75`) |

---

## ✅ Plan Results

| Section | Row | Check | Result |
| :--- | :--- | :--- | :--- |
| Tests | 1 | Secret in a file with an NFD name (S-10) | Refused, exit 2; the base lets the commit pass (Gate 2, real `git commit`) |
| Tests | 2 | Secret in a blob behind `git replace` (S-10) | Refused, exit 2; the base lets the commit pass (Gate 2) |
| Tests | 3 | Remediation chain through an NFD name (I-03) | Exit 0, `chains: 1`, on a set of 12 odd names (Gate 2) |
| Tests | 4 | Cursor install through a link in `.cursor/` (S-03, S-04, S-11) | Exit 4, target untouched, git hooks installed, no lock (Gate 2, host and nucleus) |
| Tests | 5 | Bridge lock through a link (S-05) | Boot exit 0, target kept, the message names the lock (Gate 2) |
| Tests | 6 | `loop_guard.py start` through a link (S-06) | Exit 2, target kept (Gate 2) |
| Tests | 7 | Boot reports the missing submodule graph (H-01) | Reported; the printed command creates the graph and the notice goes away (Gate 2) |
| Tests | 8 | A refused search is not a violation (H-03) | `tests/test_check_graph_usage.py` passes; the fix replay fails on the parent. Not run end to end on the base in Phase 7 |
| Tests | 9 | `open-sprint` drops the old `slug` (H-04) | Removed; it stays at the base (Gate 2) |
| Tests | 10 | `graph_query.py` reads the graph of the host (`H-GRAPH-2`) | Exit 0 in a host without `--root` (Gate 2) |
| Tests | 11 | Boot says that the queue was not read (H-06) | Prints `no host registered: host queue NOT read` (Gate 2) |
| Tests | 12 | Reinstall drops the old `SubagentStop` hook (I-01) | Removed on upgrade; the hooks of the host stay (Gate 2) |
| Tests | 13 | Import on its own line (I-02) | Own line; the base glues it to the last line (Gate 2) |
| Tests | 14 | File names are read correctly (I-03) | 12 of 12 names right (Gate 2) |
| Tests | 15 | Graph guard in a subdirectory (I-04) | Exit 2 in the subdirectory; exit 0 at the base (Gate 2) |
| Tests | 16 | Dependencies in `pyproject.toml` (I-05) | Not delivered: reverted by `ba06b7aa` under abort criterion 1. `KI-062-33` stays open, appendix 066 row 15 |
| Tests | 17 | Dependencies in requirements files (I-06) | Not delivered: reverted by `e7a5bb17` under abort criterion 1. `KI-062-32` stays open, appendix 066 row 15 |
| Tests | 18 | Size limit of `agents.md` (P-05, P-06) | 19958 bytes; `tests/test_verify_references.py` passes |
| Tests | 19 | Full suite | `make verify` exit 0; 3444 passed, 2 skipped (Gate 2, `0a12afd3`) |
| Verification | 1 | `make verify` | Exit 0 at `0a12afd3` (Gate 2). One earlier run at `a67f922c` exited 2 on KI-063-9 alone |
| Verification | 2 | Full suite with `FILTER_REPO_BIN` | 3444 passed, 2 skipped, exit 0 in each of 109 parallel jobs |
| Verification | 3 | `rg` for `write_text` and `.unlink(` in three scripts | No output, exit 1 |
| Verification | 4 | `rg -c "ADR-0041 U[3-6]"` on the program queue | 4 |
| Verification | 5 | `rg -n "SwitchMode" agents.md` | No output, exit 1 |
| Verification | 6 | `rg -n "v2\.3\.0"` on four directories | No output, exit 1 |
| Verification | 7 | `wc -c agents.md` | 19958 |
| Verification | 8 | `python3 scripts/graph_battery.py` | Exit 0, 14 cases, 0 inverted edges |

---

## ⚓ Documentation Entry Point Seal
Closing the session state and certifying traceability.

**Strategic Lock**: LOCKED
**Next Phase**: none; one human step of the Deployment item remains. Next sprint: 066, then 064

*Certified under conventional commit standard: feat(scope): message #063*
