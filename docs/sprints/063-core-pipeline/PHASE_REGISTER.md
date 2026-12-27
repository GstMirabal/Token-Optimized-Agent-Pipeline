# Phase Register: Sprint 063

No template exists for this artifact. Its content follows `config/artifact_registry.json` and the register of Sprint 062: one row per pipeline phase with its artifact and evidence.

| Field | Value |
| :--- | :--- |
| **Sprint** | 063 |
| **Slug** | `host-findings-and-harness-policy` |
| **Layer / App** | core / pipeline |
| **Branch** | `ai-sprint/063` |
| **Base** | `main` at `6889f52f` (`v4.45.0`) |
| **Source record** | `docs/sprints/063-core-pipeline/SPRINT_LOG.md` |

## Phases

| Phase | Artifact(s) | Evidence |
| :--- | :--- | :--- |
| 1 Planning | `IMPLEMENTATION_PLAN.md` | Approved at `575331fb` |
| 2 Environment Readiness | none | `check_venv_relocatable.py` and `install_lock.py check` exit 0 |
| 3 Roadmap Drafting | `SPRINT_LOG.md` | Branch and `deploy-notes/062` cherry-picks `1ff0b9bf`, `0f9792ae`, `71cb47ec` |
| 4 Assignment and Scope | `agent_assignment.md`, `skill_assignment.md`, `task_scope.md` | Rule audit, 20 rounds, in `task_scope.md` |
| 5 Approval Gate | Human OK | 2026-12-27, in chat, with the exception for seven open `S0` |
| 6 Execution | 36 units | Commit of each unit in `task_scope.md` |
| 7 Quality Gate | `SPRINT_LOG.md` | QA round 1 `REJECTED`, round 2 `RECORD`; Tester round 1 `RECORD`. I-05 and I-06 reverted under abort criterion 1. The amendment of ADR-0025 (`0ecb87d1`, `f92b4581`) is later than QA round 2 |
| 8 Sprint Closeout | This file, `CHANGELOG.md`, `graph_stats.json` | `SPRINT_LOG.md`, Phase 8 item |

No Walkthrough is due: the nucleus keeps no `docs/walkthroughs/` (`docs/active_state.json` `acknowledged_gaps.walkthroughs`).

## Graph usage lines

Output of `python3 scripts/check_graph_usage.py --current-sprint` at the close (exit 2). The two human exceptions of KI-063-13 cover the 19 transcripts: 17 with searches before 2026-12-27T06:47:43Z, and the two of finding T1-1.

```text
3603ecd9-846a-492c-8fa6-20ce5ef06cfc/subagents/agent-abcd68c1ac8dcbba5.jsonl Bash 2026-12-27T18:00:54.380Z
40ae4e0a-b3fc-4efa-b031-e9e99c42956b/subagents/agent-a1ab972c40b7918b0.jsonl Bash 2026-12-26T21:30:05.657Z
40ae4e0a-b3fc-4efa-b031-e9e99c42956b/subagents/agent-a37105963d3dfbd17.jsonl Bash 2026-12-26T21:23:09.166Z
40ae4e0a-b3fc-4efa-b031-e9e99c42956b/subagents/agent-a3b2688faabedaa0f.jsonl Bash 2026-12-27T06:08:19.287Z
40ae4e0a-b3fc-4efa-b031-e9e99c42956b/subagents/agent-a3e0e7bec6030526b.jsonl Bash 2026-12-26T23:02:07.099Z
40ae4e0a-b3fc-4efa-b031-e9e99c42956b/subagents/agent-ab0eb18d50ebd0735.jsonl Bash 2026-12-26T22:52:40.692Z
40ae4e0a-b3fc-4efa-b031-e9e99c42956b/subagents/agent-ac178e1a34ea08187.jsonl Bash 2026-12-27T06:06:14.600Z
40ae4e0a-b3fc-4efa-b031-e9e99c42956b.jsonl Bash 2026-12-26T21:21:30.957Z
4bd865d7-0692-46de-ba69-8ab04fdade2c/subagents/agent-a18663105b53279b0.jsonl Bash 2026-12-26T13:30:12.729Z
4bd865d7-0692-46de-ba69-8ab04fdade2c/subagents/agent-a3f0416c4b3491d59.jsonl Bash 2026-12-26T13:42:26.204Z
4bd865d7-0692-46de-ba69-8ab04fdade2c/subagents/agent-aa05f8cb89452c2a9.jsonl Grep 2026-12-26T12:08:11.219Z
4bd865d7-0692-46de-ba69-8ab04fdade2c/subagents/agent-ab287dc4ec7b127d2.jsonl Bash 2026-12-26T12:30:02.595Z
4bd865d7-0692-46de-ba69-8ab04fdade2c/subagents/agent-abfd90d5ed86bd4e7.jsonl Bash 2026-12-26T12:11:30.547Z
4bd865d7-0692-46de-ba69-8ab04fdade2c/subagents/agent-acf6b46d198e901f4.jsonl Bash 2026-12-26T13:48:34.223Z
4bd865d7-0692-46de-ba69-8ab04fdade2c/subagents/agent-af32e19e98880f0ae.jsonl Bash 2026-12-26T12:14:47.425Z
4bd865d7-0692-46de-ba69-8ab04fdade2c.jsonl Bash 2026-12-26T11:46:16.821Z
7ca373d6-4d90-4b8e-bafe-0cc44ab1b95d/subagents/agent-a0ede17b1e98c0635.jsonl Bash 2026-12-27T06:40:45.328Z
7ca373d6-4d90-4b8e-bafe-0cc44ab1b95d.jsonl Bash 2026-12-27T06:27:37.470Z
d744c874-26b1-4c54-a445-64e585f4618a/subagents/agent-ab121e44a8632f020.jsonl Bash 2026-12-27T11:05:27.143Z
guard: registered
```
