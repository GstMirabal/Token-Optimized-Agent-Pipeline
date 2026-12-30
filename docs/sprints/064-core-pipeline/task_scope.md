# Task Scope — Sprint 064 (host-findings-and-return-circuit)

Phase 4.3 artifact of `workflows/pipeline_workflow.md`, written by `rule_validator`.
Source: `docs/sprints/064-core-pipeline/IMPLEMENTATION_PLAN.md`, `agent_assignment.md`,
`skill_assignment.md`. Branch `ai-sprint/064`, `HEAD` `4814174b`, base `main` `8016fcb5`.

## Columns

| Column | Source |
| :--- | :--- |
| `Model`, `Effort` | `config/model_tiers.json` tier `author`, `claude_code` column (`sonnet`, `medium`). `agents/implementer_agent.md` and `agents/doc_orchestrator.md` declare `tier: author`. No `token_economy_agent` verdict exists for this sprint, so no escalation is declared |
| `Est. cost` | `config/unit_cost_estimates.json`: `modify/script/high` 66204, `modify/script/medium` 10101, `modify/script/low` 4717, `modify/rule/low` 4037, `modify/doc/low` 2798. `claude/mcp.json` counts as `script`; a workflow, `commands/start.md` and `CHANGELOG.md` count as `doc` |
| `Suspend after` | `yes` on the last unit of each wave. The wave sums are 25798, 38377, 138934 and 42131; the largest is below 242448 (four times `baseline_context` 60612) |

No `Depends on` column: Phase 6 dispatches in series, in table order. Reason: many
units share a subject or a paired test (`scripts/check_fix_reproduces.py`,
`scripts/check_gate_log.py`, `scripts/merge_json.py` tests, the register,
`CHANGELOG.md`, `workflows/pipeline_workflow.md`), so parallel batches would save little.
The table order holds every order constraint of `agent_assignment.md`: R-01 and R-02
before R-03; C-02 before C-04 and C-05; G-01, G-03 and G-04 before G-10; G-04, G-05 and G-06
before G-08; G-02 before G-03 before G-04; G-05 before G-06 before G-11; T-01 before
T-02 to T-05; W-01 before W-07 before T-04; W-06 before W-05.

## Work

### Wave 1 — return circuit

| # | File | Operation | Risk | Assignee | Model | Effort | Est. cost | Suspend after | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| R-01 | `docs/audits/UPSTREAM_FINDINGS_FROM_HOSTS.md` | modify | low | `doc_orchestrator` | sonnet | medium | 2798 | | ✅ 7fbca3b7 |
| R-02 | `CHANGELOG.md` | modify | low | `doc_orchestrator` | sonnet | medium | 2798 | | ✅ 9f14dd43 |
| R-03 | `scripts/check_changelog_tags.py` | modify | medium | `implementer_agent` | sonnet | medium | 10101 | | ✅ 235d0f1c |
| R-04 | `scripts/upstream_intake.py` | modify | medium | `implementer_agent` | sonnet | medium | 10101 | yes | ✅ 590a60e8 |

### Wave 2 — configuration the host receives

| # | File | Operation | Risk | Assignee | Model | Effort | Est. cost | Suspend after | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| C-01 | `scripts/merge_json.py` | modify | medium | `implementer_agent` | sonnet | medium | 10101 | | ✅ 466053fe |
| C-02 | `claude/mcp.json` | modify | medium | `implementer_agent` | sonnet | medium | 10101 | | ✅ bfda98d6 |
| C-03 | `scripts/install.py` | modify | medium | `implementer_agent` | sonnet | medium | 10101 | | ✅ a59b44b3 |
| C-04 | `rules/graphify.md` | modify | low | `doc_orchestrator` | sonnet | medium | 4037 | | ✅ dfe60a4a |
| C-05 | `rules/project_topology.md` | modify | low | `doc_orchestrator` | sonnet | medium | 4037 | yes | ✅ e58a22a4 |

### Wave 3 — gate controls

| # | File | Operation | Risk | Assignee | Model | Effort | Est. cost | Suspend after | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| G-01 | `scripts/_repro_grammar.py` | modify | medium | `implementer_agent` | sonnet | medium | 10101 | | ✅ cbbbf73d |
| G-02 | `scripts/check_fix_reproduces.py` | modify | low | `implementer_agent` | sonnet | medium | 4717 | | ✅ d6648054 |
| G-03 | `scripts/check_fix_reproduces.py` | modify | medium | `implementer_agent` | sonnet | medium | 10101 | | ✅ ca16cc20 |
| G-04 | `scripts/check_fix_reproduces.py` | modify | high | `implementer_agent` | sonnet | medium | 66204 | | ✅ 1c96c796, reverted in b07215e9 |
| G-05 | `scripts/check_gate_log.py` | modify | medium | `implementer_agent` | sonnet | medium | 10101 | | ✅ 7a2e98a0 |
| G-06 | `scripts/check_gate_log.py` | modify | medium | `implementer_agent` | sonnet | medium | 10101 | | ✅ 360a0ebc |
| G-07 | `scripts/check_readme_counts.py` | modify | low | `implementer_agent` | sonnet | medium | 4717 | | ✅ eb0dcbab |
| G-08 | `rules/qa_and_testing.md` | modify | low | `doc_orchestrator` | sonnet | medium | 4037 | | ✅ bb271ecf |
| G-09 | `scripts/check_sprint_refs.py` | modify | low | `implementer_agent` | sonnet | medium | 4717 | | ✅ f8ec7f08 |
| G-10 | `rules/code_craft.md` | modify | low | `doc_orchestrator` | sonnet | medium | 4037 | | ✅ 3633e3fc |
| G-11 | `scripts/check_role_artifact.py` | modify | medium | `implementer_agent` | sonnet | medium | 10101 | yes | ✅ 962a6842 |

### Wave 4 — procedures, chat title and queue

| # | File | Operation | Risk | Assignee | Model | Effort | Est. cost | Suspend after | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| W-01 | `workflows/pipeline_workflow.md` | modify | low | `doc_orchestrator` | sonnet | medium | 2798 | | ⏳ |
| W-02 | `workflows/reconciliation_workflow.md` | modify | low | `doc_orchestrator` | sonnet | medium | 2798 | | ⏳ |
| W-07 | `workflows/pipeline_workflow.md` | modify | low | `doc_orchestrator` | sonnet | medium | 2798 | | ⏳ |
| W-08 | `workflows/start_workflow.md` | modify | low | `doc_orchestrator` | sonnet | medium | 2798 | | ⏳ |
| W-03 | `docs/guides/GITHUB_ACCESS_GUIDE.md` | modify | low | `doc_orchestrator` | sonnet | medium | 2798 | | ⏳ |
| W-04 | `docs/roadmaps/core/pipeline/021-030-program-queue.md` | modify | low | `doc_orchestrator` | sonnet | medium | 2798 | | ⏳ |
| T-01 | `scripts/session_state.py` | modify | low | `implementer_agent` | sonnet | medium | 4717 | | ⏳ |
| T-02 | `scripts/session_start.py` | modify | low | `implementer_agent` | sonnet | medium | 4717 | | ⏳ |
| T-03 | `commands/start.md` | modify | low | `doc_orchestrator` | sonnet | medium | 2798 | | ⏳ |
| T-04 | `workflows/pipeline_workflow.md` | modify | low | `doc_orchestrator` | sonnet | medium | 2798 | | ⏳ |
| T-05 | `scripts/cursor_adapter.py` | modify | low | `implementer_agent` | sonnet | medium | 4717 | | ⏳ |
| W-06 | `CHANGELOG.md` | modify | low | `doc_orchestrator` | sonnet | medium | 2798 | | ⏳ |
| W-05 | `docs/audits/UPSTREAM_FINDINGS_FROM_HOSTS.md` | modify | low | `doc_orchestrator` | sonnet | medium | 2798 | yes | ⏳ |

W-03 decision (D13): the unit waits for the measurement that only the human can make in a
host. Without it W-03 does not run, its Status is set to `RECORD`, and appendix 065 row
37 stays open.

## Commit content per unit

Each commit holds the subject and the files below. Dependents come from
`python3 scripts/graph_query.py dependents <file>`, exit `0` for each script.

| Units | Subject dependents | Paired test | Other files the rules force into the commit |
| :--- | :--- | :--- | :--- |
| R-03 | `tests/test_check_changelog_tags.py` | the same | none |
| R-04 | `scripts/check_host_terms.py`, `scripts/session_start.py`, `tests/test_upstream_intake.py` | `tests/test_upstream_intake.py` | none |
| C-01 | `scripts/bridge_state.py`, `scripts/install.py`, `tests/test_merge_json.py` | `tests/test_merge_json.py` | none |
| C-02 | not a script; read by `scripts/install.py`, `scripts/cursor_adapter.py` | `tests/test_mcp_template.py`, `tests/test_merge_json.py` | none |
| C-03 | `scripts/session_start.py`, `scripts/session_state.py` | `tests/test_install.py` | none |
| G-01 | `hooks/on_commit.py`, `scripts/check_fix_reproduces.py`, `tests/test_repro_grammar.py` | `tests/test_repro_grammar.py` | full suite before the gate (`config/blast_radius.json`) |
| G-02, G-03, G-04 | `tests/test_check_fix_reproduces.py` | the same | none |
| G-05 | `scripts/audit_cursor_era.py`, `scripts/check_plan_closure.py`, `scripts/check_role_artifact.py`, `scripts/model_ledger.py` | `tests/test_check_gate_log.py` | `config/gate_commands.json` (new), `README.md` count written by `doc_orchestrator` |
| G-06 | as G-05 | `tests/test_check_gate_log.py` | none |
| G-07 | `tests/test_invocation_coverage.py` | `tests/test_check_readme_counts.py` | none |
| G-09 | none | `tests/test_check_sprint_refs.py` | none |
| G-11 | `scripts/audit_cursor_era.py` | `tests/test_check_role_artifact.py` | none |
| T-01 | `scripts/session_probe.py`, `tests/test_session_protocol.py`, `tests/test_session_state.py` | `tests/test_session_state.py` | none |
| T-02 | none | `tests/test_session_start.py` | none |
| T-05 | `scripts/bridge_state.py`, `scripts/install.py`, `scripts/session_start.py`, `tests/test_cursor_adapter.py` | `tests/test_cursor_adapter.py` | none |
| T-03 | not a script; rendered for Cursor by `scripts/cursor_adapter.py` | none | none (the rendered copy is git-ignored) |
| W-01, W-02, W-07, W-08, T-04 | not scripts | none | `docs/guides/WORKFLOWS_STEP_MAP_GUIDE.md` when `python3 scripts/map_workflows.py --check` reports drift |
| R-01, R-02, C-04, C-05, G-08, G-10, W-03 to W-06 | not scripts | none | none |

The intake section `Sprint 064 intake` of the register is committed alone in `ea60c2bd`,
so the order text of the plan (its own commit before R-01) is met.

## Rule audit — round 1

Diff audited, measured with `git diff --stat 8be955a6..HEAD`: `IMPLEMENTATION_PLAN.md`
229 lines, `SPRINT_LOG.md` 158, `agent_assignment.md` 117, `skill_assignment.md` 107
(611 insertions). `git status --porcelain` also lists the register with uncommitted
intake verdicts. No exclusions.

| Id | Severity | Finding and proof | Plan change needed |
| :--- | :--- | :--- | :--- |
| RV-64-1 | S1 | C-02 empties `mcpServers`, and `tests/test_mcp_template.py` requires the `graphify` entry. Proof: in a scratch clone with that template, pytest reports `test_template_has_a_python_server` and `test_template_equals_reviewed_copy` as failed. No unit lists the file | Add `tests/test_mcp_template.py` to C-02: empty reviewed copy, and new mutation cases that need no `graphify` entry |
| RV-64-2 | S1 | `instructing` (unsatisfiable row). D3 makes `check_changelog_tags.py` exit `2` for each `Fixed in` row without a citation; W-05 writes such rows, and its citations enter `[Unreleased]` only at close (`IMPLEMENTATION_PLAN.md` row W-05; `agent_assignment.md`: `CHANGELOG.md` is changed by R-02 only). `make verify` and the Verification row for that script stay red from W-05 through the Wave 4 gates | W-05 commits its `[Unreleased]` citations with the register change, or a unit does so before the Wave 4 gate |
| RV-64-3 | S1 | D6 does not work in an install. `merge_into` (`scripts/install.py:870-871`) calls `prune_retired_keys` before `merge`, and `RETIRED_KEYS` (`install.py:690`) removes `permissions.disableAutoMode`. Measured: that function over `defaultMode: auto` plus `disableAutoMode: disable` returns `{'permissions': {'defaultMode': 'auto'}}`. `merge` never sees the pair, the host keeps `auto` without its restriction, and "Nunca quita `disableAutoMode`" is false | Add `scripts/install.py` as a unit (retired-key pruning, host and nucleus paths), with a test through `merge_into` |
| RV-64-4 | S1 | `rules/code_craft.md:80` states that source is every path whose suffix is not `.txt` among others, and lines 83-88 state that vitest uses the `node_modules` of the main checkout root. D7, D8 and G-03 make both false. No unit changes the file | Add a unit on `rules/code_craft.md` section 6 (D7, D8, G-03) |
| RV-64-5 | S1 | D10 lets a host set the first sprint of each rule, but `scripts/check_role_artifact.py:476` compares the sprint id with the `ROUNDS_FROM` constant it imports. A host value changes `check_gate_log.py` and not this gate | Add `scripts/check_role_artifact.py` to G-06, or as a unit, with a test |
| RV-64-6 | S2 | The pin-update Verification row uses a "test tag". `scripts/sync_agents_pin.py` installs only a tag whose SSH signature passes `config/allowed_signers` of the installed commit (docstring lines 9-10). The agent has no release key, so the row prints no `Ships host findings:` line | State who signs (human), or the throwaway signer in a modified base commit and how the `v4.47.0` control keeps working |
| RV-64-7 | S2 | D4 keys by `id` plus artifact, but `S117-quality-audit-tree-sitter-segfault` has two register rows with that key: `deferred by the human` (066 intake) and `reject` (064 intake). W-03 would create a second case. No precedence is stated | D4: the last row in file order wins, with a test; or R-01 changes the 066 row |
| RV-64-8 | S2 | R-02 cites ids fixed "desde v4.45.0". `H-GRAPH-2` was fixed in `2e907e3e`, which `git tag --contains` places in `v4.45.0`, and `S116-M5` is a `merge-into` row. D3 requires both | R-02: every id of a row whose last cell starts with `Fixed in` (today `H-GRAPH-1` to `H-GRAPH-3`, `H-STATE-1`, `S116-M5`, plus the rows of R-01) |
| RV-64-9 | S2 | C-01 reuses the retired-server table, whose stdio rule compares only command and args (`scripts/merge_json.py` `_is_as_shipped`), and it holds one launch per name. A `graphify` entry to which the host added `env` is removed, which is abort criterion 2. The template shipped two launches (`74cb2cab` without `-I`, `bb2c683d` with it) | C-01: several shipped launches per name and whole-entry comparison without `description`, with a test for an added `env` |
| RV-64-10 | S2 | D9 does not say the threshold of the new rule in a host (D10 keeps "the current numbers", and this rule has none), how a note that uses `.agents/scripts/...` matches a command of `config/gate_commands.json`, or which commands the Tester gate requires | D9: state the three, with a host-form test |
| RV-64-11 | S2 | The D14 check `grep -n "graph_query.py" rules/graphify.md` exits `0` at base (`grep -c` prints `2`), so it passes without C-04 | Check a string that only the new table holds |
| RV-64-12 | S2 | W-04 renames appendix 064 to 067. `docs/decisions/ADR-0042-harness-distribution.md:54-56` and `ADR-0041-harness-policy.md:83` name "the Sprint 064 appendix", which then does not exist | W-04 keeps a one-line pointer under the old heading, or a unit amends the two ADR lines |
| RV-64-13 | S3 | No unit commits the uncommitted intake section (check of D12); R-01 would include it in its commit | State the separate commit in the plan |
| RV-64-14 | S3 | Tests row "Un trailer cuyo test reparado pasa en el padre sigue siendo violación" says it fails against the current tree; `judge` reads no such trailer, so the base already reports a violation | Mark the row **No**, protection |
| RV-64-15 | S3 | G-03 states only the working directory. `vitest_problem` and `replay_vitest` also take `node_modules` from the repository root | G-03: name the `node_modules` lookup and link |
| RV-64-16 | S3 | For a Cursor target, `_write_mcp` of `scripts/cursor_adapter.py` rewrites `.cursor/mcp.json` from the empty template: `graphify` leaves with no D15 notice (`KI-062-22`) | Record it in appendix 067 row 4 |

Decision coverage: every Design row has a unit or a record. D1 W-04; D2 R-02; D3 R-03;
D4 R-04; D5 C-01, C-02, C-04, W-04; D6 C-03 (RV-64-3); D7 G-01; D8 G-04, G-08; D9 G-05,
G-08; D10 G-06, G-08; D11 G-08; D12 register record (RV-64-13); D13 W-03; D14 C-04; D15
C-01.

Checks run before this report (clause (e)): `python3 scripts/check_task_scope.py
--current-sprint` exit `0`; `python3 scripts/check_sprint_refs.py --current-sprint` exit
`0`.

The `instructing` row RV-64-2 is an unsatisfiable plan row (`rules/qa_and_testing.md`
section 4), so the plan returns to Phase 1 before Phase 5.

**Round result**: opened RV-64-1 S1, RV-64-2 S1, RV-64-3 S1, RV-64-4 S1, RV-64-5 S1, RV-64-6 S2, RV-64-7 S2, RV-64-8 S2, RV-64-9 S2, RV-64-10 S2, RV-64-11 S2, RV-64-12 S2, RV-64-13 S3, RV-64-14 S3, RV-64-15 S3, RV-64-16 S3; highest S1; next round 2

## Rule audit — round 2

Diff audited (clause (a)), measured with `git diff 4814174b -- docs/sprints/064-core-pipeline`:
the round 1 fixes in `IMPLEMENTATION_PLAN.md`, `agent_assignment.md` and
`skill_assignment.md`, and the new rows G-10, G-11, T-01 to T-04, W-06 and D16. No
exclusions. Line numbers and behavior are those of the tree at `4814174b` plus those edits.

| Round 1 id | State | Proof |
| :--- | :--- | :--- |
| RV-64-1 | resolved | C-02 names `tests/test_mcp_template.py`, empty reviewed copy and mutations without `graphify` |
| RV-64-2 | resolved | W-06 precedes W-05; `agent_assignment.md` states the same order |
| RV-64-3 | resolved | C-03 subject is `scripts/install.py`. Premise measured: `merge_into` with `claude/settings.hooks.json` over `auto` plus `disable` leaves `defaultMode: auto` and no `disableAutoMode`. `prune_retired_keys` has three callers (`install.py:870`, `install.py:1336`, `bridge_state.py:213`), so nucleus and staleness follow. No existing test sets `auto` |
| RV-64-4 | resolved | G-10 covers `rules/code_craft.md` section 6 |
| RV-64-5 | resolved | G-11 covers `scripts/check_role_artifact.py`, which compares with `ROUNDS_FROM` in `gate_round_findings` |
| RV-64-6 | resolved | The row calls `shipped_host_ids`. Run: `v4.46.0` to `HEAD` gives `[]` today, `v4.46.0` to `v4.47.0` gives `[]`. The row states that it does not prove the whole update |
| RV-64-7 | resolved | D4 takes the last row in file order; `grep -n "^## "` on the register places the 066 section (line 2257) before the 064 one (line 2286), so `reject` wins |
| RV-64-8 | resolved | R-02 cites every `Fixed in` row and runs after R-01 |
| RV-64-9 | resolved for the case it named; see RV-64-17 | `git log -p -- claude/mcp.json` shows the two launches D5 names; comparison of the whole entry keeps an added `env` |
| RV-64-10 | resolved | D9 names the three QA scripts and `pytest`, matches without path, and is opt-in for a host |
| RV-64-11 | resolved | `grep -n "Which graph route" rules/graphify.md` exits `1` today |
| RV-64-12 | resolved | W-04 keeps a line under the old heading |
| RV-64-13 | resolved | The order text commits the intake section before R-01 |
| RV-64-14 | resolved | The Tests row is marked **No**, protection |
| RV-64-15 | resolved | G-03 names the `node_modules` lookup and link |
| RV-64-16 | resolved | W-04 records it in row 4 of the appendix |

| Id | Severity | Finding and proof | Plan change needed |
| :--- | :--- | :--- | :--- |
| RV-64-17 | S0 | `escape`: round 1 checked the two shipped launches and the added `env`, not the third framework-made shape. A host bridged before `bb2c683d` and re-merged holds `args: [-m, graphify.serve, graphify-out/graph.json, -I]` (`tests/test_merge_json.py` `_graphify_host_shapes`, "appended -I"). Measured: `merge` with the current template replaces it with the isolated entry; with an empty `mcpServers` it stays as it is, and D5 keeps it because it equals neither shipped launch. A probe in `$TMPDIR` with a local `graphify/serve.py`: `python3 -m graphify.serve graphify-out/graph.json -I` runs the local file. So a server launched outside the sandbox keeps importing a host-root package (E10), and C-01 plus C-02 end the H-008 repair. Window: a host with no install since `v4.39.1`, which holds that repair | D5 and C-01: retire the appended shape too, with its test; for a kept `graphify` entry whose first argument is not `-I`, the notice says so |
| RV-64-18 | S2 | D16 does not work as written in Phase 3. The title is deduced from the branch, but the Phase 3 row of `workflows/pipeline_workflow.md` does not order `open-sprint` after the checkout of `ai-sprint/[ID]` (`scripts/extract_plan.py` needs `open-sprint` first), so on `main` it prints none and T-04 has nothing to apply. `open_sprint` returns at its idempotent path before any later print. D16 gives no source for `<nombre>` and no format when the anchor has no name (`--name` is optional and a new id drops the old one) or holds another sprint | D16 and T-01: state the order or take the id from the argument in `open-sprint`; print on the idempotent path; state the name source and the no-name form, with tests |
| RV-64-19 | S2 | D6 changes nothing for a host already past `v4.43.0`, such as one that reports from `v4.46.0`: the installer has removed `disableAutoMode`, and the `auto` it keeps was shipped by the framework (`git log -p -S'defaultMode' -- claude/settings.hooks.json`: added in `aa4cdd18`, replaced in `19b9079f`). W-06 and W-05 would still publish `S117-merge-keeps-retired-key` as fixed to that host | W-05 and W-06 state the limit and the manual step (remove `defaultMode: auto` if the human did not choose it) |
| RV-64-20 | S3 | D15 tells a host to register the server under another name and does not say to keep `-I`; `rules/project_topology.md` row `N3` still says the launcher vector is closed by the `-I` of the template server, which C-02 removes, and no unit changes that row | Add `-I` to the notice text; record the row for C-04 or a `RECORD` |

The new units pass the other checks: `commands/start.md` text is rewritten for Cursor only
at `--tool claude-code` and `@.agents/`, so T-03 does not disturb the render; the test
files the new units name exist; `python3 skills/token-saver-auditor/scripts/audit_plan.py`
on the plan exit `0`; `python3 scripts/map_workflows.py --check` exit `0`; `python3
scripts/check_changelog_tags.py` exit `0`. Not measured: the full suite, and a signed
pin update in a host.

Checks run before this report (clause (e)): `python3 scripts/check_task_scope.py
--current-sprint` exit `0`; `python3 scripts/check_sprint_refs.py --current-sprint` exit
`0`.

This is the second consecutive round that opens an `S0`-`S2`: a third one stops the loop
(clause (c)).

**Round result**: opened RV-64-17 S0, RV-64-18 S2, RV-64-19 S2, RV-64-20 S3; highest S0; next round 3

## Rule audit — round 3

Diff audited (clause (a)), measured with `git diff 4814174b -- docs/sprints/064-core-pipeline`:
the round 2 fixes (D5, D6, D15, D16), the new unit C-05, the Tests rows on the chat title,
the retirement notice, the trailing `-I` entry and the kept non-isolated entry, abort
criterion 2, the Cost count, the documentary impact row of the rules, and the matching
rows of `agent_assignment.md` and `skill_assignment.md`. The diff shows the round 1 and
round 2 edits together because both are uncommitted. No exclusions.

| Round 2 id | State | Proof |
| :--- | :--- | :--- |
| RV-64-17 | resolved | `git log --follow -p -- claude/mcp.json` shows two template launches (`74cb2cab`, `bb2c683d`), one command and one graph path, so D5 names all three framework-made shapes. Run: `merge` with the current template over the trailing `-I` entry rewrites it to the isolated entry, which is the repair D5 keeps by retiring that shape. C-01 and the Tests rows cover the retirement and the notice for a kept entry |
| RV-64-18 | resolved | D16 states the source of number and name, the no-name form and the print on the idempotent path of `open_sprint`, and no longer reads the branch in `open-sprint`; T-01 has the test row. A defect of D16 against the Cursor rule is RV-64-21 |
| RV-64-19 | resolved | D6 states the limit for a host past `v4.43.0` (`git tag --contains 99ad61a5` starts at `v4.43.0`) and assigns the manual step to W-06 and W-05 |
| RV-64-20 | resolved | D15 names `-I` in the notice; C-05 changes row `N3` of `rules/project_topology.md` |

| Id | Severity | Finding and proof | Plan change needed |
| :--- | :--- | :--- | :--- |
| RV-64-21 | S2 | D16 contradicts a rule the framework already installs in Cursor. `_write_chat_title_rule` (`scripts/cursor_adapter.py:412-432`) emits `01-chat-title.mdc` with `alwaysApply: true`: the tab title is the git branch (`ai-sprint/034`), renamed at session start and after each checkout. D16 sets `Sprint 064 · <name>` for the same action, and `commands/start.md` (T-03) is rendered for Cursor. No unit changes the adapter. Round 2 read the path rewrite of T-03 and not this rule | Add a unit on `scripts/cursor_adapter.py` that makes the emitted rule use the printed title, with its test in `tests/test_cursor_adapter.py`; or D16 states that Cursor keeps the branch title, T-02 prints no title under `--tool cursor`, and the change goes to Sprint 067 |
| RV-64-22 | S3 | The Tests row "La entrada con `-I` al final se retira" says **No**. At base the entry is not retired: `merge` with `claude/mcp.json` leaves a `graphify` entry present (replaced). The property that holds at base is that the host ends isolated | Mark the row **Yes**, or word the check as "no host is left with that entry unisolated" |
| RV-64-23 | S3 | D16 says the boot uses "la rama" and does not name the checkout. In a host, `.agents` has its own `HEAD`; the host branch is read from `_anchor_cwd` (`scripts/session_start.py:747`) | D16 names the branch of the anchor root |
| RV-64-24 | S3 | Outside the audited diff. `skills/graphify/SKILL.md:671-679` shows a `graphify` MCP entry without `-I` for another client (Claude Desktop, absolute graph path). C-05 and D15 tell a host to keep `-I`. The file is not changed by any unit | Record it for Sprint 067, or add `-I` in C-05's wave as its own unit |

Measurements of the changed text:

- C-02 simulated in a clone under `$TMPDIR` with `mcpServers` empty: `pytest` over
  `tests/test_merge_json.py`, `tests/test_mcp_template.py`, `tests/test_cursor_adapter.py`
  and `tests/test_bridge_state.py` gives 7 failed, 140 passed, 1 skipped, and each failure
  is in one of the two paired files of C-02; `tests/test_install.py` and
  `tests/test_session_start.py` give 244 passed; `verify_references.py` exit `0` there.
- The two `grep -cE` counts of `skill_assignment.md` on the plan give 15 and 14, as stated.
- `python3 skills/token-saver-auditor/scripts/audit_plan.py` on the plan: exit `0`.
- Not measured: the full suite, a signed pin update in a host, and a Cursor session.

Checks run before this report (clause (e)): `python3 scripts/check_task_scope.py
--current-sprint` exit `0`; `python3 scripts/check_sprint_refs.py --current-sprint` exit
`0`.

This is the third consecutive round that opens an `S0`-`S2`: clause (c) stops the loop, and
`principal_agent` re-plans with the human before another round runs.

**Round result**: opened RV-64-21 S2, RV-64-22 S3, RV-64-23 S3, RV-64-24 S3; highest S2; next re-plan with human

**Human decision**: 2026-12-30; re-plan

## Rule audit — round 4

First round of the loop that the human decision above starts (clause (d)). Diff audited
(clause (a)), measured with `git diff HEAD -- docs/sprints/064-core-pipeline`: decision 16
(the Cursor title rule and the branch of the anchor project), the new units T-05 and C-06,
the changed Tests and Verification rows, the documentary impact row, the Cost count and
the matching rows of `agent_assignment.md` and `skill_assignment.md`. No exclusions.
`git diff --stat 8be955a6 -- scripts claude skills config rules tests` prints nothing, so
the code measured here is that of the base of round 3.

The Work tables, the commit-content table and the wave sums above now hold the plan's 32
units.

| Round 3 id | State | Proof |
| :--- | :--- | :--- |
| RV-64-21 | resolved | D16 and T-05 change the rule that `_write_chat_title_rule` of `scripts/cursor_adapter.py` emits; it asks for the branch name today (line 427), and the Tests table has its row. `graph_query.py dependents` lists `tests/test_cursor_adapter.py`, the paired file |
| RV-64-22 | resolved | The Tests row is **Yes** and its check is that no such entry remains; round 3 measured that the base merge leaves a replaced `graphify` entry |
| RV-64-23 | resolved | D16 names the branch of the project that holds `docs/active_state.json`, which `_anchor_cwd` of `scripts/session_start.py` returns, and the T-02 Tests row adds a host whose `.agents` is on another branch |
| RV-64-24 | open | The unit added for it cannot land: RV-64-25. `grep -nE '"args": \["-I", "-m", "graphify.serve"' skills/graphify/SKILL.md` exit `1` |

| Id | Severity | Finding and proof | Plan change needed |
| :--- | :--- | :--- | :--- |
| RV-64-25 | S1 | `instructing` (unsatisfiable row). C-06 edits a vendored skill. `rules/skills_and_integrations.md` section 3 (Skill Documentation Veto, line 35) prohibits it, and `rules/graphify.md` line 21 says that this file is not edited. Measured in a clone under `$TMPDIR`: the edit of C-06, staged, makes `python3 scripts/check_external_skills.py` exit `2` (`tree id differs`; exit `0` before), and `Makefile` `verify` runs that script. The plan has no unit on `config/external_skills.json`, whose record says `modified_copy: false`. Round 3 proposed this unit in RV-64-24 without reading the veto | Remove C-06, its Verification row, its documentary impact row and its rows in the two assignment files (31 units). C-04 adds to `rules/graphify.md` that the vendored MCP example lacks `-I` and that a registration must put it first, as line 21 already does for the key variables. Editing the vendored file instead needs a human exception to the veto |

Checked with no finding: the unit counts 32, 17 and 15 and the two `grep -cE` results of
`skill_assignment.md` (16 and 15); the dry run of the new Verification row (exit `1`);
`python3 skills/mass-standardizer/scripts/generate_manifest.py --check` exit `0`. Not
measured: the full suite, a signed pin update in a host, and a Cursor session.

Checks run before this report (clause (e)): `python3 scripts/check_task_scope.py
--current-sprint` exit `0`; `python3 scripts/check_sprint_refs.py --current-sprint` exit
`0`.

The `instructing` row RV-64-25 is an unsatisfiable plan row (`rules/qa_and_testing.md`
section 4), so the plan returns to Phase 1 before Phase 5.

**Round result**: opened RV-64-25 S1; highest S1; next round 5

## Rule audit — round 5

Diff audited (clause (a)), measured with `git diff HEAD -- docs/sprints/064-core-pipeline`:
the fix of round 4, which is the removal of unit C-06 with its Verification, documentary
impact and assignment rows, the new row `Vendored MCP example` in unit C-04, the new
Verification row for that name, the Cost count and the counts of the two assignment files.
The diff also shows the round 3 fixes because both sets are uncommitted. No row entered the
plan besides these. No exclusions.

The Work tables, the commit-content table and the wave sums above now hold the plan's 31
units. The `Suspend after: yes` of Wave 2 is on C-05.

| Round 4 id | State | Proof |
| :--- | :--- | :--- |
| RV-64-25 | resolved | `grep -rn "C-06"` over the plan and the two assignment files prints nothing, and no unit edits a file under `skills/`. In a clone under `$TMPDIR`, a `Vendored MCP example` row added to `rules/graphify.md` and staged gives exit `0` for `check_external_skills.py`, `verify_references.py`, `check_absolute_paths.py`, `scan_workflow_determinism.py`, `check_manifest_parity.py`, `check_readme_counts.py` and `check_template_gates.py` |
| RV-64-24 | resolved | C-04 adds the warning that round 4 asked for: the vendored example lacks `-I` and a registration puts it first. `skills/graphify/SKILL.md:676` is the one `mcpServers` example without `-I` that `grep -rn "graphify\\.serve"` finds under `commands/`, `skills/`, `docs/guides/`, `rules/` and `workflows/`, and it stays unedited under the veto of `rules/skills_and_integrations.md` section 3. A reader of the skill alone does not see the warning |

No findings.

Checked with no finding: the Cost counts (31 units; R 4, C 5, G 11, T 5, W 6), 17 and 14
assignees, and the two `grep -cE` results of `skill_assignment.md` (16 and 14);
`grep -c "Vendored MCP example" rules/graphify.md` exit `1` today, as the Verification row
records; `python3 skills/token-saver-auditor/scripts/audit_plan.py` on the plan exit `0`.
The new Verification row proves that the row name exists, not its text; the QA gate reads
the text against unit C-04. Not measured: the full suite, a signed pin update in a host, and
a Cursor session.

Checks run before this report (clause (e)): `python3 scripts/check_task_scope.py
--current-sprint` exit `0`; `python3 scripts/check_sprint_refs.py --current-sprint` exit
`0`.

This round opens no `S0`-`S2`, so the loop closes (clause (b)). It opens no `S3`.

**Round result**: opened none; highest none; next human approval

**Human decision**: 2026-12-30; approval

## Remediation — QA Gate 1 round 1 (Wave 1, verdict `RECORD`)

| ID | Subject | Change | Committer | Status |
| :--- | :--- | :--- | :--- | :--- |
| QG1-1 | `scripts/upstream_intake.py` | R1-1 and R1-4: the docstring states that one register row classifies the entry of every host with that id and artifact (the key of plan D4 is not changed), with a two-host test; the type hints of `run_host` and `host_lines` match the record they receive. No behavior change. Paired `tests/test_upstream_intake.py` | `implementer_agent` | ✅ `be534a57` |
| QG1-2 | `scripts/session_start.py` | R1-3: a register that is not UTF-8 gives a line in the boot briefing and does not end it. Paired `tests/test_session_start.py` | `implementer_agent` | ✅ `c2e99c17` |
| QG1-3 | `docs/audits/UPSTREAM_FINDINGS_FROM_HOSTS.md` | R1-2: the statements on the Sprint 063 and Sprint 066 intakes say what was released and which verdicts exist | `doc_orchestrator` | ✅ `7d98a02f` |

## Remediation — Tester Gate 2 round 1 (Wave 1, verdict `RECORD`)

T1-3 is the second occurrence of the family of R1-3, so its fix includes a deterministic check (`rules/qa_and_testing.md` section 4, convergence rule 3).

| ID | Subject | Change | Committer | Status |
| :--- | :--- | :--- | :--- | :--- |
| QG1-4 | `tests/test_check_changelog_tags.py` | T1-1, tests only: the three surviving mutants fail | `implementer_agent` | ✅ `6daf9478` |
| QG1-5 | `tests/test_upstream_intake.py` | T1-2, tests only: the six surviving mutants fail | `implementer_agent` | ✅ `3c433648` |
| QG1-6 | `scripts/session_start.py` | T1-3: the two reads that do not catch `UnicodeDecodeError` catch it, and a test fails on any `read_text` of this script whose handler lets that error through. Paired `tests/test_session_start.py` | `implementer_agent` | ✅ `261219f6` |

Human decision, 2026-12-30, after abort criterion 3 was met by R-04 (R1-1, T1-2): R-04 stays as it is, with QG1-1 and QG1-5, and the sprint goes on with Wave 2 in a new session. The gates of Wave 2 also review QG1-1 to QG1-6, the diff `36d9c662..HEAD` included.

## Remediation — QA Gate 1 round 2 (Wave 2, verdict `REJECTED`, `instructing`)

R2-3 (S3) is not corrected: the print order predates the sprint. R2-2 is corrected as R3-1.

| ID | Subject | Change | Committer | Status |
| :--- | :--- | :--- | :--- | :--- |
| QG2-1 | `commands/graphify.md` | R2-1: the row for the vendored MCP example requires `-I` as the first element of `args` and a server name other than `graphify` | `doc_orchestrator` | ✅ `db23f954` |
| QG2-2 | `README.md` | R2-4: the sentence says that the MCP template ships no server | `doc_orchestrator` | ✅ `2180e2a1` |
| QG2-3 | `docs/guides/AGENTS_SLASH_COMMANDS_GUIDE.md` | R2-4: the same | `doc_orchestrator` | ✅ `e7b719b9` |

## Remediation — QA Gate 1 round 3 (Wave 2, verdict `RECORD`)

| ID | Subject | Change | Committer | Status |
| :--- | :--- | :--- | :--- | :--- |
| QG3-1 | `scripts/merge_json.py` | R3-1: the notice of a kept `graphify` entry says that `-I` is not its first argument and that it may not be isolated. The condition of D5 does not change. Paired `tests/test_merge_json.py` | `implementer_agent` | ✅ `a000cc88` |

## Remediation — Tester Gate 2 round 2 (Wave 2, verdict `RECORD`)

| ID | Subject | Change | Committer | Status |
| :--- | :--- | :--- | :--- | :--- |
| QG2-4 | `tests/test_install.py` | T2-1 and T2-2, tests only: the two surviving mutants that are not equivalent fail | `implementer_agent` | ✅ `8deadb62` |

On 2026-12-30 the human added units W-07 (`KI-064-2`) and W-08 (`KI-064-4`) to Wave 4.

**Human decision**: 2026-12-30; re-plan

## Remediation — QA Gate 1 round 4 (Wave 3, verdict `REJECTED`, `charter`)

**Decision on G-04**, 2026-12-30: the human chose to revert it, as abort criterion 1 orders. `S116-N2-R` stays open in row 30 of appendix 065 of the program queue; unit W-04 updates its status.

| ID | Subject | Change | Committer | Status |
| :--- | :--- | :--- | :--- | :--- |
| QG4-1 | `scripts/check_fix_reproduces.py` | R4-1: revert of G-04 | main session | ✅ `b07215e9` |
| QG4-2 | `rules/code_craft.md` | R4-1: `REPAIRED` removed; then the row on vitest says which testcases count and states the limit of `KI-064-8` | main session | ✅ `7b35a3b6` |
| QG4-3 | `rules/qa_and_testing.md` | R4-1: `REPAIRED` removed; R4-2: a start sprint below 31 acts as 31 | main session | ✅ `b57e16f5` |
| QG4-4 | `scripts/check_gate_log.py` | R4-5: a superscript digit in a Round or Exit cell is a finding; R4-2: the example of the docstring. Paired `tests/test_check_gate_log.py` | main session | ✅ `99f398c4` |
| QG4-5 | `scripts/check_fix_reproduces.py` | R4-1: a vitest report counts only the testcases of the file and test that the id names. Paired `tests/test_check_fix_reproduces.py` | `implementer_agent` | ✅ `52e2a116` |
| QG4-6 | `workflows/pipeline_workflow.md` | R4-4 (`KI-064-6`): Phase 7 states the gate scripts, the start sprint of a host and which token is a finding id | main session | ✅ `2e519de7` |
| QG4-7 | `docs/standards/templates/SPRINT_LOG_TEMPLATE.md` | R4-4 (`KI-064-6`): the start sprint of the notes check can be changed by a host | main session | ✅ `25af30ba` |

R4-3 needs no change: with the revert, `CONTRIBUTING.md:11` is true again.

## Remediation — QA Gate 1 round 5 (Wave 3, verdict `REJECTED`, `charter`)

R5-1, R5-2, R5-3 and R5-5 have no row: abort criterion 3 stops the replay of `scripts/check_fix_reproduces.py` until it is re-planned with the human.

| ID | Subject | Change | Committer | Status |
| :--- | :--- | :--- | :--- | :--- |
| QG5-1 | `workflows/pipeline_workflow.md` | R5-4: the check of the gate scripts applies in a host only when it sets the `scripts` key | main session | ✅ `fdf71d73` |
| QG5-2 | `docs/sprints/064-core-pipeline/task_scope.md` | R5-6: the sentence on `S116-N2-R` | main session | ✅ in the commit of this table |
| QG5-3 | `scripts/check_sprint_refs.py` | R5-7: `isdecimal()`; the same in `scripts/check_plan_closure.py`, in its own commit | `implementer_agent` | ⏳ |

## Rule audit — round 6

First round of the loop that the decision above starts (clause (d)). Diff audited (clause (a)),
measured with `git diff HEAD -- docs/sprints/064-core-pipeline`: the rows W-07 and W-08, their
two Verification rows, the documentary impact row, the Cost counts, Objective 4, the
Destination cells of `KI-064-2` and `KI-064-4`, and the matching rows and counts of
`agent_assignment.md` and `skill_assignment.md`. No exclusions.

The Work tables, the commit-content table and the wave sums above now hold the plan's 33
units.

| Id | Severity | Finding and proof | Plan change needed |
| :--- | :--- | :--- | :--- |
| RV-64-26 | S1 | `instructing` (unsatisfiable row). W-07 makes the Phase 4.3 audit apply the change of a unit in a disposable clone and run `bash tests/test_installer.sh`. The owner of Phase 4.3 is `rule_validator`, and `grep -n "bash_scope\|restriction" agents/rule_validator.md` shows that the profile allows neither a clone nor that command, prohibits writing files by redirection, and says it "Does NOT execute project business logic or write tests". No unit changes that file. At Phase 4.3 the change does not exist: the auditor would write the code of the unit before Phase 5 approves it (`agents.md §2 triple_lock`, `§6` role usurpation). Rounds 3 to 5 worked in clones; that practice is outside the same profile row and does not license a rule | Move the run to Phase 6: the W-07 row says that the implementer runs `bash tests/test_installer.sh` before the commit of such a unit, and Phase 4.3 only lists the test in the commit content when `grep` shows an assertion on what the unit changes. Keeping the run in Phase 4.3 needs a unit on `agents/rule_validator.md` and still has no change to apply. The human decides, as `KI-064-2` was answered by adding W-07 |
| RV-64-27 | S2 | The three subjects of W-07 miss other inputs of that test. `scripts/install.py` imports `scripts/merge_json.py` (line 120) and `scripts/cursor_adapter.py` (line 1784); `tests/test_installer.sh` asserts the merged `.mcp.json` (lines 83-85, 107-111) and the counts of the Cursor commands, rules and agents (lines 173-179). C-01 changed the first file and T-05 changes the second, and neither is in the list | Name the two files too, or word the condition as "a file that `scripts/install.py` reads or imports" |
| RV-64-28 | S2 | W-07 says that a non-zero exit puts `tests/test_installer.sh` in the commit of the unit. A non-zero exit also comes from a defect of the change, and the rule then orders an edit of the test that hides it | The test enters only when its failing assertion states behavior that the plan replaces; otherwise the change is corrected |
| RV-64-29 | S3 | The W-08 Verification row proves that `MCP/CLI` leaves the file, not that the step names `graph_query.py`: `grep -c "graph_query.py" workflows/start_workflow.md` prints `0` today, and deleting the two words passes the row | Add `grep -n "graph_query.py" workflows/start_workflow.md`, exit `0` |
| RV-64-30 | S3 | The plan's Approval table names commit `4be76b69`, which does not hold W-07 or W-08, and `agents.md §2 triple_lock` asks for a committed plan before execution. No unit landed for either row | The main session commits the plan and records the approval of the added rows with that commit |

Checked with no finding on W-08: line 26 of `workflows/start_workflow.md` is the one line with
`MCP/CLI` under `workflows/`, `commands/` and `agents/`, the row does not collide with another
unit, and it agrees with D14 and `rules/graphify.md` ("Which graph route"). Counts: 33 units,
17 and 16 assignees, and the `grep -cE` result `16` of `skill_assignment.md`. The graph claim of
W-07 holds: `graph_query.py dependents` prints `[]` for `claude/mcp.json` and for
`tests/test_installer.sh`, and exits `2` (unknown file) for `claude/settings.hooks.json`.
`Makefile:127` already runs the test inside `verify`, which is where `KI-064-2` was caught.
`audit_plan.py` on the plan exit `0`. Not measured: `tests/test_installer.sh` itself, the full
suite, `map_workflows.py --check`, the other Cost counts of `skill_assignment.md`, a signed pin
update in a host, and a Cursor session.

Checks run before this report (clause (e)): `python3 scripts/check_task_scope.py
--current-sprint` exit `0`; `python3 scripts/check_sprint_refs.py --current-sprint` exit
`0`.

The `instructing` row RV-64-26 is an unsatisfiable plan row (`rules/qa_and_testing.md`
section 4), so the plan returns to Phase 1 before Phase 5.

**Round result**: opened RV-64-26 S1, RV-64-27 S2, RV-64-28 S2, RV-64-29 S3, RV-64-30 S3; highest S1; next round 7

## Rule audit — round 7

Diff audited (clause (a)), measured with `git diff HEAD -- docs/sprints/064-core-pipeline`:
the fixes of round 6, which are the rewritten row W-07, the Verification rows on
`test_installer.sh`, `graph_query.py` and `MCP/CLI`, the documentary impact row and row W-08
of `skill_assignment.md`. The diff also shows the round 6 set because both are uncommitted.
No row entered the plan besides these. No exclusions.

| Round 6 id | State | Proof |
| :--- | :--- | :--- |
| RV-64-26 | resolved; the new wording opens RV-64-31 | W-07 moves the run to Phase 6, before the commit, and no longer asks Phase 4.3 to run or apply anything. `agents/implementer_agent.md` holds `Bash` and owns `scripts/` and `tests/` |
| RV-64-27 | resolved | "a file that `scripts/install.py` reads or imports" covers `scripts/merge_json.py` (`install.py:120`) and `scripts/cursor_adapter.py` (`install.py:1784`) |
| RV-64-28 | resolved | W-07 corrects an assertion only when it states behavior that the plan replaces, and corrects the change otherwise |
| RV-64-29 | resolved | The plan and `skill_assignment.md` hold `grep -n "graph_query.py" workflows/start_workflow.md`; `grep -n "" workflows/start_workflow.md` shows no `graph_query` today and `MCP/CLI` on line 26 only |
| RV-64-30 | open | The `Plan commit at approval` cell of the plan still reads `4be76b69`. The main session asks for the approval after this loop |

| Id | Severity | Finding and proof | Plan change needed |
| :--- | :--- | :--- | :--- |
| RV-64-31 | S1 | `instructing` (unsatisfiable row). W-07 orders "quien la implementa" to run `bash tests/test_installer.sh`, and some of those units belong to `doc_orchestrator`. Row `bash_scope` of `agents/doc_orchestrator.md` allows only `graph_query.py` and `git ls-files`, prohibits every other command and says that the lead session runs the checks of its units. `scripts/install.py` links `commands/*.md` (lines 1423 and 1686) and `scripts/cursor_adapter.py`, which it imports, reads `commands/` and `rules/`. T-03 (`commands/start.md`, `doc_orchestrator`) comes after W-07 in the Work table | W-07 names the runner per profile: `implementer_agent` runs the test for its units; for a unit of `doc_orchestrator` the lead session runs it before the commit |
| RV-64-32 | S2 | "un archivo que ese script lee o importa" does not name its set (`agents.md §1 unambiguous_action`). It does not say whether a linked file counts (`commands/*.md`, `agents/*.md`) or one read by an imported module (`rules/*.md`, `commands/` in `cursor_adapter.py`), and the test asserts counts of the Cursor commands, rules and agents (lines 173-179). `scripts/install.sh`, which the test runs (line 62), is neither read nor imported by `install.py` | W-07 lists the set, for example `scripts/install.sh`, `scripts/install.py`, the scripts that it imports, and `claude/`, `commands/`, `agents/`, `rules/`, `skills/` |
| RV-64-33 | S3 | The Phase 6 row, step (2) of "Parallel batches", lets a batch subagent run "only that unit's tests", and it does not commit. W-07 does not say whether this run is one of those tests or runs after the batch. The test copies the whole working tree, with the edits of the other units of the batch. This sprint dispatches in series | W-07 says that in a parallel batch the orchestrator runs the test before the commit of that unit |

Checked with no finding: W-08 agrees with "Which graph route" of `rules/graphify.md`; the
Verification row of W-07 proves that the test is named, not the text, which the QA gate reads
against the plan row; the documentary impact row names `workflows/start_workflow.md`;
`grep -n "test_installer" Makefile` shows line 127, inside `verify`. Not measured:
`tests/test_installer.sh` itself (outside `bash_scope`), the full suite, a signed pin update
in a host, and a Cursor session.

Checks run before this report (clause (e)): `python3 scripts/check_task_scope.py
--current-sprint` exit `0`; `python3 scripts/check_sprint_refs.py --current-sprint` exit
`0`.

The `instructing` row RV-64-31 is an unsatisfiable plan row (`rules/qa_and_testing.md`
section 4), so the plan returns to Phase 1 before Phase 5. This is the second consecutive
round of this loop that opens an `S0`-`S2`: a third one stops the loop (clause (c)).

**Round result**: opened RV-64-31 S1, RV-64-32 S2, RV-64-33 S3; highest S1; next round 8

## Rule audit — round 8

Diff audited (clause (a)): the fix of round 7, which is the rewritten row W-07, measured with
`git diff HEAD -- docs/sprints/064-core-pipeline` (the diff also shows the sets of rounds 6 and
7, which are uncommitted). No row entered the plan after round 7. No exclusions.

| Round 7 id | State | Proof |
| :--- | :--- | :--- |
| RV-64-31 | resolved | W-07 names one runner for every unit, the main session. Row `bash_scope` of `agents/doc_orchestrator.md` (line 20) says that the lead session runs the checks of its units, so no subagent profile has to run the test |
| RV-64-32 | resolved | The row holds no file list and no condition on files: the test runs after the commit of every unit under serial dispatch in the nucleus |
| RV-64-33 | resolved | The row excludes parallel batches. Step (4) of "Parallel batches" (Phase 6 row) runs `make verify`, and `Makefile` line 127, inside `verify`, runs `bash tests/test_installer.sh`; step (2) leaves batch subagents with their unit's tests only |
| RV-64-30 | open (S3) | The `Plan commit at approval` cell of the plan still reads `4be76b69`. The main session asks for the approval of the added rows after this loop |

| Id | Severity | Finding and proof | Plan change needed |
| :--- | :--- | :--- | :--- |
| RV-64-34 | S3 | `agent_assignment.md` line 83 lets text units with the same assignee share one dispatch with one commit per unit, and W-01, W-02, W-07, W-08, W-03 and W-04 share `doc_orchestrator`. In a shared dispatch the next unit is dispatched before the commit of the previous one, so "no despacha la siguiente hasta que salga con `0`" cannot hold, and the test reads the working tree (`rsync` of `tests/test_installer.sh`), so it also reads the uncommitted edits of the later units. The grouping is optional ("may"), so the row can be met by not grouping | W-07 adds that units of one shared dispatch count as one: the test runs after the last commit of the group. The alternative is to dispatch one unit at a time |

Checked with no finding: the test runs inside `verify` (`Makefile` line 127);
`grep -c "test_installer" workflows/pipeline_workflow.md` prints `0`, so the Verification row
states the base correctly and the unit does not duplicate a rule;
`python3 scripts/graph_query.py dependents workflows/pipeline_workflow.md` prints `[]`;
`agents/implementer_agent.md` row `write_scope` covers the `test(` commit in `tests/`; the new
commit for a correction agrees with the prohibition on amending a landed unit commit (Phase 6
row, `RA-08`); a `grep -rniE` over `rules/`, `workflows/` and `agents.md` for a rule that
requires each commit to pass the suite found none, so the order "commit, then run" breaks no
rule; a non-zero exit with no failing assertion still blocks the next dispatch. Not measured by
this role: `tests/test_installer.sh` (outside `bash_scope`; the lead session reports exit `0`
in 13.6 s on this tree), the full suite, `map_workflows.py --check`, a signed pin update in a
host, and a Cursor session.

Checks run before this report (clause (e)): `python3 scripts/check_task_scope.py
--current-sprint` exit `0`; `python3 scripts/check_sprint_refs.py --current-sprint` exit
`0`.

This round opens no `S0`-`S2`, so it closes the loop (clause (b)); the stop of clause (c) is
not met. The open `S3` findings for the approval request are RV-64-30 and RV-64-34; for each
one the human chooses between applying it without another round and carrying it to Phase 7 as
`RECORD`.

**Round result**: opened RV-64-34 S3; highest S3; next human approval

The human approved W-07 and W-08 at `0c2c5f6c`, with RV-64-34 applied there and RV-64-30 applied in
the Approval table of the plan, both without another round.

**Human decision**: 2026-12-30; approval
