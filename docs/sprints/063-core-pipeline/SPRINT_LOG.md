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
- [ ] **Phase 6, Execution**
- [ ] **Phase 7, Quality Gate**
- [ ] **Phase 8, Sprint Closeout**

---

## 🧠 Rule Amendments & Heuristic Harvest
Extraction of knowledge for the **Memory Purge Protocol**.

| Friction Point | Resolution / Workaround | KI ID |
| :--- | :--- | :--- |
| The secret scan of `hooks/on_commit.py` passes a staged secret in a file whose name is NFD when `core.precomposeUnicode` is `true` (audit findings RV-63-30 and RV-63-40) | Open; unit S-10 of the plan | KI-063-1 |
| The secret scan of `hooks/on_commit.py` reads the replacement that `git replace` sets for a staged blob, and the commit records the original (audit finding RV-63-45) | Open; unit S-10 of the plan | KI-063-2 |
| The secret scan of `hooks/on_commit.py` passes literal secrets in common assignment forms, such as `const apiKey = "..."` and a JSON `"api_key"` key (audit round 7) | Open; `S0`; destination appendix 066 (D14) | KI-063-3 |
| The forbidden file names of `hooks/on_commit.py` are compared with case, so `server.PEM` passes (audit round 7) | Open; `S0`; destination appendix 066 (D14) | KI-063-4 |
| After `git replace --graft`, or with a line in `.git/info/grafts`, the force-push guard of `hooks/on_push.py` passes a push that rewrites `main` (audit finding RV-63-51) | Open; `S0`; destination appendix 066 (D14; human decision 2026-12-26) | KI-063-5 |
| `scripts/install.py` writes outside the project through a linked `.claude/agents`, `.claude/commands/agents` or git hook file; `hooks/on_init.py` runs it at session start (audit finding RV-63-56) | Open; `S0`; destination appendix 066 (D15; human decision 2026-12-26) | KI-063-6 |
| `scripts/install.py` writes outside the project through a linked `.claude` or `.claude/skills`, and `remove_retired_skills` deletes through it (audit round 9) | Open; `S0`; destination appendix 066 (D15), with KI-063-6 | KI-063-7 |
| `scripts/install.py` writes outside the project through a linked `.mcp.json` or `.claude/settings.json` (audit finding RV-63-4; measured again in round 10) | Open; `S0`; destination appendix 066 (D15; human decision 2026-12-26: unit S-08 left the sprint), with KI-063-6 | KI-063-8 |
| `test_a_child_process_past_the_time_limit_is_killed` of `tests/test_on_commit.py` fails at times in the whole suite: the fake `git` has not written `git.pid` when its 0.5 s limit ends (audit round 17: 2 of 5 runs, one of them on the base) | Open; `S2`; destination appendix 066 (D14) | KI-063-9 |
| `bridge_stale` of `scripts/bridge_state.py` raises `PermissionError` when a host `.cursor`, or the folder it links to, has no search permission, so the boot bridge step gives no advisory; nothing is written (audit finding RV-63-90: measured on `_bridge_triage` at the base; the whole boot was not run) | Open; `S2`; destination appendix 066 (D14) | KI-063-10 |
| In the nucleus, the boot refreshes `.bridge_claude.lock` and prints `content fresh` without comparing `.claude/settings.json` with `claude/settings.hooks.json`: `bridge_stale` of `scripts/bridge_state.py` checks only the links of the `claude` target. Measured 2026-12-27, after such a boot: `.claude/settings.json` still allowed `skills.sh` and lacked seven `permissions.deny` entries of the template (two for `~/.config/agents-github`, five `mcp__github__` tools) until the human ran `python3 scripts/install.py --target claude` | Open; `S2`; destination appendix 066 (D14; human decision 2026-12-27); workaround: run that command outside the sandbox after each release, then restart Claude Code | KI-063-11 |
| `scripts/loop_guard.py`, `scripts/session_start.py`, `scripts/cursor_adapter.py` and `scripts/install.py` import a host module `hooks/safe_write.py` in place of the framework's when the host root is in `PYTHONPATH` and the host `hooks/` holds an `__init__.py`: they add the framework root at the end of `sys.path`. Measured 2026-12-27 in a throwaway host at `b44b1146`; with `PYTHONPATH` unset the framework module is used | Open; `S3`; destination appendix 066 (D14; human decision 2026-12-27) | KI-063-12 |
| `scripts/check_graph_usage.py --current-sprint` decides `guard: registered` from the settings at audit time, so searches made before the hook was registered stop the close (`workflows/close_workflow.md` row `graph_usage_check`). Measured 2026-12-27 at `7d1bfcb1`: exit 2, 17 transcripts of this sprint, the last search at 06:40:45Z; `.claude/settings.json` has mtime 06:47:43Z and the first refusal of the hook is at 06:48:06Z | Open; `S2`; destination appendix 066 (D14; human decision 2026-12-27). Human exception of the same date: these 17 transcripts, whose searches are earlier than 2026-12-27T06:47:43Z, do not stop the close of Sprint 063; any other violation does | KI-063-13 |
| The two findings of `_probe_work_graph` in `scripts/session_probe.py` propose `graphify update .`, which `agents.md` row `graph_sync` prohibits (noticed in H-01) | Open; `S3`; destination appendix 066 (D14; human decision 2026-12-27) | KI-063-14 |
| `scripts/check_remediation_chain.py` exits 2 with `git blame ... no such path` when a `fix(` commit of the range changes a submodule pin, so Gate 1 of a host judges nothing. Measured 2026-12-27 in a throwaway repository, before and after I-03. Run from a subdirectory of the repository it also exits 2 (reported by the I-03 implementer) | Open; `S2`, appendix 066 (human, 2026-12-27) | KI-063-15 |
| The graph-first hook refuses a tree search of a subagent that already queried the graph. Measured 2026-12-27 in the transcripts of session `d744c874`: two of 11 subagents were refused 53 s and 4 s after the result of their own `graph_query.py` call. The cause is not measured; the likely one is that the hook receives the transcript of the main session, which held no query then | Open; `S2`, appendix 066 (human, 2026-12-27) | KI-063-16 |
| `tests/test_on_commit.py::test_a_child_process_past_the_time_limit_is_killed` failed once in each of two implementer runs of 2026-12-27 (`git.pid` not written) and passed in the next run of each. The cause is not measured; the likely one is that the 0.5 s limit ends before the fake `git` writes its pid on a loaded computer | Open; severity and destination not decided (proposed: `S3`, appendix 066) | KI-063-17 |

---

## 🚦 Quality Gate

| Gate | Round | Verdict | Class | Severity | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |

### Gate findings

| Round | ID | Severity | File:line | Check |
| :--- | :--- | :--- | :--- | :--- |

### Remediation notes

| Gate | Round | Command | Exit |
| :--- | :--- | :--- | :--- |

---

## 🛑 Abort Criteria

| Criterion | Command | Exit | Observation |
| :--- | :--- | :--- | :--- |

---

## ✅ Plan Results

| Section | Row | Check | Result |
| :--- | :--- | :--- | :--- |

---

## ⚓ Documentation Entry Point Seal
Closing the session state and certifying traceability.

**Strategic Lock**: LOCKED
**Next Phase**: Phase 6, execution; next unit I-06

*Certified under conventional commit standard: feat(scope): message #063*
