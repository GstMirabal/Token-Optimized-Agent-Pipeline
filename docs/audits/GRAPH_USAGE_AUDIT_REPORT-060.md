# Graph Usage Audit Report - Sprint 060

**Sprint**: 060
**Unit**: M-02 (decision D14, `docs/sprints/060-core-pipeline/IMPLEMENTATION_PLAN.md`)
**Measured on**: 2026-11-29, branch `ai-sprint/060`, working tree at `7086e2b` plus untracked files of other units
**Type**: Reference (measured facts, no rationale). Every row names its command and its result; `$TMPDIR` is the session scratch directory.

## 1. Battery baseline

Battery: `scripts/graph_battery.py` (created by M-01 at `b92d9de`): 14 fixed cases compared with the Python AST, plus a scan for inverted edges. Exit 0 means every case equals the AST and 0 edges are inverted; exit 2 means a case differs or an edge is inverted.

| Run | Graph | Command | Exit | Result |
| :--- | :--- | :--- | :--- | :--- |
| (a) current | `graphify-out/graph.json`, graphifyy 0.9.121, rebuilt after `b92d9de` (file mtime 2026-11-28 15:26; `git log -1 --format=%cI b92d9de` = 2026-11-28T15:26:06+01:00) | `python3 scripts/graph_battery.py; echo $?` | 0 | `OK 14 cases equal the AST, 0 inverted edges` |
| (b) pre-K-01 | graphifyy 0.8.30 built in a scratch export of `HEAD` | `python3 scripts/graph_battery.py --root $TMPDIR/x830 --graph $TMPDIR/x830/graphify-out/graph.json; echo $?` | 2 | 12 `FAIL` lines, 0 `OK` line (14 cases; the 2 cases without a `FAIL` line print nothing) |
| control | graphifyy 0.9.121 built the same way in a second scratch export of `HEAD` | same command with `--root $TMPDIR/x9121` | 0 | `OK 14 cases equal the AST, 0 inverted edges` |

Failing lines of (b), from `grep -c '^FAIL'` = 12 (the `expected=` lists are cut here; the full lines are the output of the command above):

| # | Kind | Subject | `found` |
| :--- | :--- | :--- | :--- |
| 1 | callees | `scripts/session_start.py::_install_lock_notes` (expected `_run_install_lock`) | `[]` |
| 2 | callers | `scripts/session_start.py::_run_install_lock` (expected `_install_lock_notes`) | `[]` |
| 3 | callees | `scripts/session_start.py::build_briefing` (expected 6 functions) | `[]` |
| 4 | callers | `scripts/session_start.py::apply_line_cap` (expected `main`, `run_boot`) | `[]` |
| 5 | callees | `hooks/on_commit.py::_credible_findings` (expected 5 functions) | `[]` |
| 6 | callers | `hooks/on_commit.py::_credible_findings` (expected `announce_waivers`, `find_hardcoded_secret`) | `[]` |
| 7 | dependents | `scripts/_mode.py` (expected 12 files) | `[]` |
| 8 | dependents | `scripts/_root.py` (expected 28 files) | `[]` |
| 9 | impact | `scripts/bridge_state.py` (expected `hooks/on_init.py`, `scripts/session_start.py`) | `[]` |
| 10 | impact | `scripts/_mode.py` (expected 17 files) | `[]` |
| 11 | path | `scripts/session_start.py::run_boot->_run_install_lock` | `no-path` |
| 12 | path | `hooks/on_commit.py::main->_unquote` | `no-path` |

Relation counts that accompany the failures:

| Figure | Command | 0.9.121 (`graphify-out/graph.json`) | 0.8.30 (scratch export) |
| :--- | :--- | :--- | :--- |
| nodes | `python3 -I` script: `len(graph["nodes"])` | 11829 | 12413 |
| edges | `len(graph["links"])` | 18976 | 18098 |
| `imports` edges | `Counter(link["relation"])` | 824 | 19 |
| `imports_from` edges | same | 328 | 15 |
| `calls` edges | same | 3810 | 3243 |

Not diagnosed: why the 0.8.30 `calls` edges (3243) produce `found=[]` for the six callers/callees cases. The battery output states the symptom only.

### How (b) was built

| Step | Command | Result |
| :--- | :--- | :--- |
| Requirements of the K-01 parent | `git show 9105bbd^:requirements-core.txt > $TMPDIR/req_old.txt`; `git show 9105bbd^:requirements-quality.txt > $TMPDIR/requirements-quality.txt` (the core file holds `-r requirements-quality.txt`, line 474; the first `pip` call without the second file failed with `Could not open requirements file`) | 474 lines; pins `graphifyy==0.8.30` |
| Venv | `python3 -m venv $TMPDIR/g830/venv` | created |
| Install | `$TMPDIR/g830/venv/bin/pip install --require-hashes --no-deps -r $TMPDIR/req_old.txt` | exit 0, `graphifyy-0.8.30` among 49 packages, 13.4 s wall |
| Version check | `importlib.metadata.version("graphifyy")` in that venv and in `venv_skillopt` | `0.8.30` and `0.9.121` |
| Export | `git archive HEAD \| tar -x -C $TMPDIR/x830` (and `$TMPDIR/x9121`) | tracked tree of `HEAD`; no `graphify-out/` |
| Build with the `HEAD` `scripts/graph_update.py` | `cd $TMPDIR/x830 && $TMPDIR/g830/venv/bin/python -I scripts/graph_update.py` | exit 1; `graph_update: _rebuild_code returned False` and `[graphify watch] Rebuild failed: [Errno 1] Operation not permitted` (1.553 s). Cause stated in the `scripts/graph_update.py` docstring: 0.8.30 `_extract_parallel` raises under the sandbox |
| Build with the pre-K-01 `scripts/graph_update.py` | `git show 9105bbd^:scripts/graph_update.py > $TMPDIR/x830/scripts/graph_update.py`, then the same command | exit 0; `[graphify watch] Rebuilt: 12413 nodes, 18098 edges, 1047 communities` |

(b) is measurable. The graph of (b) is built from the tracked tree of `HEAD`, the graph of (a) from the working directory, so node counts differ by files outside the export; the control row (0.9.121 on the same export: 11865 nodes, 19016 edges, 917 communities) isolates the version.

## 2. Real consumers of `graph.json`

Command: `grep -rlnE "graph\.json|graphify" scripts hooks agents workflows rules skills Makefile | sort | wc -l` = 28 files; `hooks/` = 0 files. Each file was read at its matching lines (`grep -nE "graph\.json|graphify" <file>`). Files that only name `graphify-out/` in an ignore list, a sandbox table, an allowlist, or a description are listed as "names only".

### Files that open `graph.json` or run graphify

| File | Use | What it does with the graph |
| :--- | :--- | :--- |
| `scripts/session_probe.py` | freshness check | Reads the first 64 KiB of `graphify-out/graph.json` for `built_at_commit`, compares it with the last source commit (`probe_graph`, `graph_built_commit`); existence check when absent |
| `scripts/docs_freshness_check.py` | query | `load_graph` parses `graphify-out/graph.json`; `compute_degrees` and `compute_container_density` compute container density from `links` and `nodes` (Level 3 eligibility) |
| `scripts/graph_reconcile.py` | query | Reads `nodes` of `graph.json` and writes `graphify-out/unmapped_files.json` (tracked files absent from the graph) |
| `scripts/graph_update.py` | rebuild | Calls `graphify.watch._rebuild_code`; writes the graph, reads none |
| `scripts/graph_battery.py` | query | Reads `graph.json` and compares fixed structural queries with the AST (M-01) |
| `scripts/graph_query.py` | query | Structural queries by file and symbol over `graph.json`. Untracked at measurement time (`git status --porcelain` shows `?? scripts/graph_query.py` and `?? tests/test_graph_query.py`); it belongs to another unit and is not counted in the totals below |
| `Makefile` | rebuild | Targets `graphify-update`, `graphify-rebuild` (run `graph_update.py` then `graph_reconcile.py --root .`), `graphify-deep` (`with_env.py graphify-extract-deep`) |
| `rules/graphify.md` | prose instruction | Tells agents to run `graphify query`/`path`/`explain` or `query_graph` when `graph.json` exists |
| `rules/token_economy.md` | prose instruction | Rung 1 of the ladder: `graphify query "<question>"` / MCP `query_graph`; "state over rediscovery" line names `graph.json` |
| `workflows/pipeline_workflow.md` | prose instruction | "Graph Sovereignty": query `graphify-out/graph.json` via MCP or CLI before any recursive grep |
| `workflows/start_workflow.md` | prose instruction | Phase 0 `read_graph`: build or query `graphify-out/graph.json` |
| `workflows/close_workflow.md` | rebuild and snapshot | Phase 1 persists `graph_stats.json`; Phase 5 runs `graphify-update` and `graphify-rebuild` |
| `workflows/reconciliation_workflow.md` | rebuild | Step 6 `graphify update .` |
| `workflows/reverse_documentation_workflow.md` | rebuild | Step 1 `graphify update <path> --force` |
| `skills/graphify/SKILL.md` | query (vendored) | 235 matching lines; defines the `graphify query`/`path`/`explain` commands |
| `skills/token-saver-auditor/SKILL.md` | prose | Lists `graphify-out/graph.json` among files not to re-derive |
| `rules/documentation_standard.md` | prose | Names `graphify graph_stats` and `graph_stats.json` for the structural-change condition |

### Files that name the graph without opening it ("names only")

`agents/devops_agent.md` (the only profile of 14 that matches; the match is the `.env` rule), `rules/project_topology.md`, `rules/skills_and_integrations.md`, `scripts/install.py` (ignore-list entries `/graphify-out/`), `scripts/merge_json.py` (allowlist entries), `scripts/with_env.py` (allowlisted command names), `scripts/submodule_purity.py`, `scripts/verify_references.py` (excluded directory), `scripts/check_venv_relocatable.py`, `skills/manifest_skills.json`, `skills/slash-commander/scripts/verify_commands.py`.

### Totals

| Figure | Command | Result |
| :--- | :--- | :--- |
| Files matching in the seven trees | `grep -rlnE "graph\.json\|graphify" scripts hooks agents workflows rules skills Makefile \| wc -l` | 28 |
| Scripts that read `graph.json` content (`session_probe`, `docs_freshness_check`, `graph_reconcile`, `graph_battery`; `graph_query` untracked) | `grep -nE "graph\.json" scripts/*.py` then reading each hit | 4 tracked (+1 untracked) |
| Scripts that run a graph query a human or agent chooses (symbol or file) before M-01 | same reading | 0 |
| Agent profiles naming the graph | `grep -ilE "graphify\|graph\.json\|knowledge graph\|query_graph" agents/*.md` | 1 of 14 (`devops_agent.md`, `.env` rule only) |
| `.mcp.json` at the nucleus root | `ls .mcp.json` | `No such file or directory` |
| Hooks that read or name the graph | same `grep` on `hooks/` | 0 |

## 3. Rebuild cost

Each rebuild runs in a scratch export of `HEAD` under `$TMPDIR`, with an empty AST cache (`AST cache: 0/<n> files served from cache`), and never in the repository's `graphify-out/`. Wall time is the `time` total of `python -I scripts/graph_update.py`.

| Version | Command (cwd = scratch export) | Wall time | User + system CPU | `graph.json` bytes (`wc -c graphify-out/graph.json`) | Files extracted | Nodes / edges / communities |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 0.9.121 | `venv_skillopt/bin/python -I scripts/graph_update.py` (with `time`) | 8.091 s | 7.30 s + 0.60 s | 10365845 | 874 | 11865 / 19016 / 917 |
| 0.8.30 | `$TMPDIR/g830/venv/bin/python -I scripts/graph_update.py` with the pre-K-01 `graph_update.py` (with `time`) | 8.719 s | 6.09 s + 1.00 s | 10804293 | 858 | 12413 / 18098 / 1047 |
| 0.8.30 with the `HEAD` `graph_update.py` | same, without the pre-K-01 script | refused after 1.553 s, exit 1 | - | no file written | - | - |
| Current repository graph (not rebuilt here) | `wc -c graphify-out/graph.json` | - | - | 10340151 | - | 11829 / 18976 (`python3 -I` count) |

One run per version; no repetition, so no spread is stated. 0.9.121 reports `warning: parallel extraction unavailable ([Errno 1] Operation not permitted); falling back to sequential.` and exits 0. 0.8.30 writes no `graph.html` (`Skipped graph.html: Graph has 12413 nodes - too large for HTML viz`); 0.9.121 writes `graph.html` in aggregated mode (800097 bytes).

## 4. Graph queries versus text search in 060 Phases 1-4

### Window

| Bound | Command | Result |
| :--- | :--- | :--- |
| Start: first sprint-060 commit | `git log --reverse --format='%h %cI %s' --grep='#060' \| head -1` | `2bbb4dd 2026-11-21T22:51:22+01:00` |
| End: Phase 5 approval commit of the plan | `git log --reverse --format='%h %cI %s' --grep='#060' \| grep -i 'phase 5'` | `c775429 2026-11-22T02:09:03+01:00` ("record the Phase 5 approval of the Sprint 060 plan") |
| Window used | start and end above, timestamps compared as instants | 2026-11-21T21:51:22Z to 2026-11-22T01:09:03Z |

Work before `2bbb4dd` (the previous commit is `cb556a3`, 2026-11-21T22:29:28+01:00, a `#059` commit) is outside the window.

### Sources

Location: `~/.claude/projects/<project>/`. Command: `python3 -I count.py` (a read-only counter kept outside the repository; it parses each line as JSON, keeps lines whose `timestamp` is inside the window, and counts `tool_use` entries by `name`, de-duplicated by `id`). The counter prints counts only.

| Figure | Result |
| :--- | :--- |
| Top-level `*.jsonl` files scanned | 71 |
| `<session>/subagents/*.jsonl` files scanned | 539 |
| Unparsable lines | 0 |
| Files with at least one `tool_use` inside the window | 24 (2 top-level, 22 subagent) |
| `tool_use` entries inside the window (unique ids) | 522 |

### All `tool_use` entries in the window, by name

| Tool | Top-level | Subagent | Total |
| :--- | :--- | :--- | :--- |
| `Grep` | 0 | 131 | 131 |
| `Edit` | 18 | 115 | 133 |
| `Read` | 5 | 97 | 102 |
| `Bash` | 72 | 42 | 114 |
| `Agent` | 22 | 0 | 22 |
| `Glob` | 0 | 9 | 9 |
| `Write` | 1 | 3 | 4 |
| `TaskStop` | 3 | 0 | 3 |
| `AskUserQuestion` | 2 | 0 | 2 |
| `ToolSearch` | 2 | 0 | 2 |
| Any `mcp__graphify*` tool | 0 | 0 | 0 |
| **Sum** | | | **522** |

### Graph queries and text searches

Classification rules: graph query = a tool named `mcp__graphify*`, or a `Bash` command that matches `graphify ... (query|path|explain)`, or names `graph.json`, `graph_query.py` or `graph_battery.py`; text search = `Grep`, `Glob`, or a `Bash` command whose first word is `grep`, `rg` or `find` (a command matching both counts as a graph query; measured overlap: 0).

| Category | Top-level | Subagent | Total |
| :--- | :--- | :--- | :--- |
| Graph: `graphify query/path/explain` through the CLI | 2 | 0 | **2** |
| Graph: `Bash` commands naming `graph.json` (first word `ls`, `echo` or `cd`) | 3 | 2 | 5 |
| Graph: `Bash` commands naming `graph_query.py` or `graph_battery.py` (first word `cd`) | 3 | 0 | 3 |
| Graph: `mcp__graphify*` | 0 | 0 | 0 |
| **Graph, upper bound (sum of the four rows)** | 8 | 2 | **10** |
| Text: `Grep` | 0 | 131 | 131 |
| Text: `Glob` | 0 | 9 | 9 |
| Text: `Bash` starting with `grep` | 4 | 0 | 4 |
| Text: `Bash` starting with `rg` or `find` | 0 | 0 | 0 |
| **Text search** | 4 | 140 | **144** |
| Files with at least one graph entry | | | 4 |
| Files with at least one text-search entry | | | 15 |

Reading of the figures: the strict count of graph queries (CLI `query`/`path`/`explain`, MCP) is 2; the upper bound counts every command that merely names the graph or its scripts (existence checks and directory changes among them) and is 10. Text search is 144. The ratio of text-search entries to strict graph queries is 144 : 2; to the upper bound, 144 : 10. The subagent files contain 0 strict graph queries.

Limits of the measurement: only the `tool_use` name and the first word of a `Bash` command were classified; a `Bash` pipeline that starts with another word and contains `grep` is not counted as text search. `rule_validator` and other roles are not separated in this table: subagent files are not mapped to roles by this counter.

## 5. Measured items not obtained

| Item | Status |
| :--- | :--- |
| Cause of the `found=[]` call cases with 0.8.30 | Not measured (section 1) |
| 0.8.30 rebuild timing repeated | Not measured; one run per version (section 3) |
| Per-role split of subagent tool use | Not measured (section 4) |
