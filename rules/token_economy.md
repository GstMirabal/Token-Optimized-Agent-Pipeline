# Rule Context: Token Economy

Single reference for context-window economics. Consolidates the token-saving mandates previously scattered across `agents.md §2`, `token-saver-auditor`, `omni-context-minimizer`, and `graphify`. The `Token-Saver Auditor` skill enforces this rule when reviewing plans.

## 1. The Decision Ladder (cheapest first)
Before touching any source file, descend this ladder and stop at the first rung that answers the question:

| Rung | Tool | When | Approx. cost |
| :--- | :--- | :--- | :--- |
| **1. Graph query** | `python3 scripts/graph_query.py <subcommand> <file>` | Architecture, relationships, "where is X used" | Scoped subgraph, smallest |
| **2. AST skeleton** | `skills/omni-context-minimizer/scripts/omni_minimizer.py <file>` | Structure of one large file (classes, signatures) | ~10% of the file |
| **3. Targeted partial read** | `Read` with offset/limit, or `ripgrep` on the symbol | Inspecting one known function/range | Only the affected lines |
| **4. Full read** | `Read` entire file | Files **<200 lines only** | Full file |

Full-dumping a file >200 lines is PROHIBITED (`agents.md §2 token_saver`). Skipping rungs is only justified when a prior rung already returned the exact line range.

**Scope limit — the ladder governs discovery, never editing.** Rungs 1-3 answer *where* something is. They are not a substitute for reading the range you are about to modify: **the lines being edited are read first, every time**, and a graph query or a symbol grep does not discharge that. Without this limit the rule reads as licence to edit code nobody looked at, which is the most expensive kind of cheap.

## 2. Plan-level Economics (enforced by Token-Saver Auditor)
- **1-Agent : 1-File**: subagent prompts receive the exact filename and line range — never "review the whole system".
- **No raw data dumps**: CSV/JSON datasets are summarized via a throwaway script (`.head()`, `.info()`), never pasted into context.
- **Delegate search to heuristics**: `ripgrep`/graph queries over manual directory crawling; recursive `list_dir` over an indexed tree is rejected (`TOPOLOGY_MAP.md` Discovery Lock).

## 3. Session-level Economics
- **Constitution loads once**: `agents.md` auto-loads via the host `CLAUDE.md` import; re-read it only after context compaction (`agents.md §2 anti_amnesia`), not per execution step.
- **State over rediscovery**: `docs/active_state.json` and `graphify-out/graph.json` are the memory — re-deriving what they already record is a violation, not diligence.
- **Workflows are lazy-loaded**: protocols live behind `/agents:*` commands and are only pulled into context when invoked.

<a id="session_bound"></a>

### 3.1 The session bound — binding, and measured per context cycle

**Unit: a turn's context size (`cache_read + cache_creation + input`) in the current context cycle**, never of the session. The soft bound is the ratio of that size against the cycle's first turn, so it self-calibrates per project; the hard bound is the same size read as an absolute token count (`docs/decisions/ADR-0018-in-session-token-economy.md` §2, decisions 1 and 2). Nothing is configured per host.

| Threshold | Trigger | Action |
| :--- | :--- | :--- |
| **Soft** | latest turn's context size > **5×** the cycle's first turn (advisory) | Declare remaining cost in the plan's **Cost** section (work units left, delegation mode). `probe_cost` in `scripts/session_probe.py` reports only the hard bound, so no instrument surfaces a soft breach; the agent reads it with `python3 scripts/session_cost.py --bound` |
| **Hard** | latest turn's context size **≥ 550,000 tokens** (absolute, ADR-0018 decision 1) | No new work starts. Sprint complete → close it; sprint open → **suspend** (`session_state.py suspend`) and continue in a fresh session. Declare Cost before the next claim |

**In-session invoker.** The command `python3 scripts/session_cost.py --bound` prints `OK`, `SOFT` or `HARD` with the context size, the first turn and the ratio. It exits 0 for those three statuses; a non-zero exit means the session could not be measured. One exception: a first turn of 0 with context at or above 550,000 still reports `HARD`. The meter only warns (plan decision D3, ADR-0018 §2.1): `HARD` is never an exit-code block, and the Action column above is what the agent does on reading `HARD`.

**Per-unit budget with planned suspend points** (plan decision D14, ADR-0018 decision 3a). `task_scope.md` carries two columns:

| Column | Content |
| :--- | :--- |
| `Est. cost` | Estimated cost of the unit in `fresh` tokens (`input + output + cache_creation`), by unit type and risk. The four-field total (`+ cache_read`) is not used: it depends on the context size at execution time |
| `Suspend after` | `yes` on the unit after which the session is suspended with `session_state.py suspend`; empty otherwise |

The method: sum `Est. cost` in execution order, and place `Suspend after: yes` before the sum projects the cycle above the soft bound (5× the first turn). A wave larger than that is split at planning time, not mid-execution. The `--bound` reading in session checks the estimate.

**Portable Cost half (Cursor and Claude).** Every Implementation Plan from Sprint
030 onward carries a **Cost** section: work-unit count, `delegation_mode`, and —
when a Claude transcript exists for this tool — the prior cycle ratio from
`python3 scripts/session_cost.py --from-anchor`. Cursor sessions must not invent
`cache_read` from Claude jsonl files; the plan Cost section is the half that
always runs. Structural plan wastes are rejected by
`skills/token-saver-auditor/scripts/audit_plan.py` (exit `2`).

**Why the cycle and not the session.** A session is a **sawtooth**: compaction rebuilds the window from a summary and the context size collapses back to the start-up cost. Measured on `cache_read`, the unit of Sprint 021, over one full session of this repository — four cycles, `cache_read` peaks of 849K, 995K, 361K and 631K against `cache_read` reset points of **22,174 tokens, identical three times** — a ratio taken against the session's first turn would collapse at the first reset and never fire again.

**Compaction is not a cost control, and this rule exists because of that.** Those four resets happened and the session still spent 423M `cache_read`. Cycle 2 is the proof: **113 messages cost 99.5M**, nearly matching a 414-message cycle, because it climbed to 995K. **Cost tracks peak height, not message count** — cost is the area under the sawtooth, and compaction only resets the x axis.

**Break-even was observed, not estimated.** Restarting cost ~22K of `cache_read`, identical three times in that session; it is not a context-size figure.

**Provenance: n=1**, and of one kind — intensive planning, many reads, little code execution. A file-editing sprint will have a different curve. `scripts/session_cost.py --json` is the reproducing command for the context-size figures; a figure without a command is memory, not evidence. The Sprint 021 figures above are recorded in `docs/sprints/021-core-pipeline/IMPLEMENTATION_PLAN.md`, and their totals may overcount: the script of that date (`git show 1b3be58:scripts/session_cost.py`) has `read_turns` append one turn per transcript record, with no `message.id` deduplication, and only the shape of that date's transcripts stays unknown; no transcript on disk can re-measure them.

## 4. Tool-Result Economics

`§3` forbids re-deriving state that is already recorded. This section is about the other accumulation: tool call/response pairs piling up across a long session.

**The finding that reframes this whole rule.** Retaining full history is not expensive-but-safe; it is expensive **and less accurate**. Measured on a 50-task tool-using benchmark (*"Less Context, Better Agents"*, arXiv 2606.10209): full history completed **71.0%** of tasks using 1.48M tokens; pruning to the last 5 tool calls reached **79.0%** with 535K; pruning plus summarisation reached **91.6%** with 553K. Roughly **−63% tokens and +20 points of task completion**. Old tool results describe superseded states, and an agent reading them assigns values to fields that have already changed.

So token economy is not only about cost. It preserves accuracy, and that is the stronger argument for it.

**What is actually controllable here**, stated plainly because the alternative is a rule the framework cannot execute: Claude Code manages its own context window and compaction — this rule cannot prune it. It governs what the agent *adds back*:
- **Do not re-emit a tool result already in the session.** Re-running a command to re-read its output is re-derivation (`§3`).
- **Do not re-read a file already read this session** unless it changed.
- **What crosses a compaction boundary is the state anchor plus `task_scope.md`, never the raw log.** Those two are the summary; reconstructing from transcript is what the anchor exists to prevent.

## 5. Output Economics
- Markdown tables over prose for data (`agents.md §1 technical_clarity`); no redundant greetings; Mermaid/ASCII restricted to where a diagram genuinely replaces more text than it costs.
