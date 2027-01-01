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
| R-01 | `docs/audits/UPSTREAM_FINDINGS_FROM_HOSTS.md` | modify | low | `doc_orchestrator` | sonnet | medium | 2798 | | ✅ `7fbca3b7` |
| R-02 | `CHANGELOG.md` | modify | low | `doc_orchestrator` | sonnet | medium | 2798 | | ✅ `9f14dd43` |
| R-03 | `scripts/check_changelog_tags.py` | modify | medium | `implementer_agent` | sonnet | medium | 10101 | | ✅ `235d0f1c` |
| R-04 | `scripts/upstream_intake.py` | modify | medium | `implementer_agent` | sonnet | medium | 10101 | yes | ✅ `590a60e8` |

### Wave 2 — configuration the host receives

| # | File | Operation | Risk | Assignee | Model | Effort | Est. cost | Suspend after | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| C-01 | `scripts/merge_json.py` | modify | medium | `implementer_agent` | sonnet | medium | 10101 | | ✅ `466053fe` |
| C-02 | `claude/mcp.json` | modify | medium | `implementer_agent` | sonnet | medium | 10101 | | ✅ `bfda98d6` |
| C-03 | `scripts/install.py` | modify | medium | `implementer_agent` | sonnet | medium | 10101 | | ✅ `a59b44b3` |
| C-04 | `rules/graphify.md` | modify | low | `doc_orchestrator` | sonnet | medium | 4037 | | ✅ `dfe60a4a` |
| C-05 | `rules/project_topology.md` | modify | low | `doc_orchestrator` | sonnet | medium | 4037 | yes | ✅ `e58a22a4` |

### Wave 3 — gate controls

| # | File | Operation | Risk | Assignee | Model | Effort | Est. cost | Suspend after | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| G-01 | `scripts/_repro_grammar.py` | modify | medium | `implementer_agent` | sonnet | medium | 10101 | | ✅ `cbbbf73d` |
| G-02 | `scripts/check_fix_reproduces.py` | modify | low | `implementer_agent` | sonnet | medium | 4717 | | ✅ `d6648054` |
| G-03 | `scripts/check_fix_reproduces.py` | modify | medium | `implementer_agent` | sonnet | medium | 10101 | | ✅ `ca16cc20` |
| G-04 | `scripts/check_fix_reproduces.py` | modify | high | `implementer_agent` | sonnet | medium | 66204 | | ✅ `1c96c796`, reverted in b07215e9 |
| G-05 | `scripts/check_gate_log.py` | modify | medium | `implementer_agent` | sonnet | medium | 10101 | | ✅ `7a2e98a0` |
| G-06 | `scripts/check_gate_log.py` | modify | medium | `implementer_agent` | sonnet | medium | 10101 | | ✅ `360a0ebc` |
| G-07 | `scripts/check_readme_counts.py` | modify | low | `implementer_agent` | sonnet | medium | 4717 | | ✅ `eb0dcbab` |
| G-08 | `rules/qa_and_testing.md` | modify | low | `doc_orchestrator` | sonnet | medium | 4037 | | ✅ `bb271ecf` |
| G-09 | `scripts/check_sprint_refs.py` | modify | low | `implementer_agent` | sonnet | medium | 4717 | | ✅ `f8ec7f08` |
| G-10 | `rules/code_craft.md` | modify | low | `doc_orchestrator` | sonnet | medium | 4037 | | ✅ `3633e3fc` |
| G-11 | `scripts/check_role_artifact.py` | modify | medium | `implementer_agent` | sonnet | medium | 10101 | yes | ✅ `962a6842` |

### Wave 4 — procedures, chat title and queue

| # | File | Operation | Risk | Assignee | Model | Effort | Est. cost | Suspend after | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| W-01 | `workflows/pipeline_workflow.md` | modify | low | `doc_orchestrator` | sonnet | medium | 2798 | | ✅ `57089b03` |
| W-02 | `workflows/reconciliation_workflow.md` | modify | low | `doc_orchestrator` | sonnet | medium | 2798 | | ✅ `a0912452` |
| W-07 | `workflows/pipeline_workflow.md` | modify | low | `doc_orchestrator` | sonnet | medium | 2798 | | ✅ `9d7bc97c` |
| W-08 | `workflows/start_workflow.md` | modify | low | `doc_orchestrator` | sonnet | medium | 2798 | | ✅ `546b46d1` |
| W-03 | `docs/guides/GITHUB_ACCESS_GUIDE.md` | modify | low | `doc_orchestrator` | sonnet | medium | 2798 | | ✅ `90ceb9be` |
| W-04 | `docs/roadmaps/core/pipeline/021-030-program-queue.md` | modify | low | `doc_orchestrator` | sonnet | medium | 2798 | | ✅ `d965f1c8` |
| T-01 | `scripts/session_state.py` | modify | low | `implementer_agent` | sonnet | medium | 4717 | | ✅ `c20732d0` |
| T-02 | `scripts/session_start.py` | modify | low | `implementer_agent` | sonnet | medium | 4717 | | ✅ `eae980fa` |
| T-03 | `commands/start.md` | modify | low | `doc_orchestrator` | sonnet | medium | 2798 | | ✅ `48bbc473` |
| T-04 | `workflows/pipeline_workflow.md` | modify | low | `doc_orchestrator` | sonnet | medium | 2798 | | ✅ `2756420b` |
| T-05 | `scripts/cursor_adapter.py` | modify | low | `implementer_agent` | sonnet | medium | 4717 | | ✅ `32d6969f` |
| W-06 | `CHANGELOG.md` | modify | low | `doc_orchestrator` | sonnet | medium | 2798 | | ✅ `b8f91d84` |
| W-05 | `docs/audits/UPSTREAM_FINDINGS_FROM_HOSTS.md` | modify | low | `doc_orchestrator` | sonnet | medium | 2798 | yes | ✅ `9e2f24ff` |

W-03 decision (D13): the unit waits for the measurement that only the human can make in a
host. Without it W-03 does not run, its Status is set to `RECORD`, and appendix 065 row
37 stays open.

On 2027-01-01 the human ran the questions in a host and returned its record: `create_pull_request`
was called twice for one branch in the desktop app and returned a form, and the branch had no
pull request. W-03 runs with that record. The cause, the parameters of the call and the server
version were not measured, so the guide states the cause as not measured and the finding is not
counted as fixed.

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

R5-1, R5-2, R5-3 and R5-5 stopped the replay of `scripts/check_fix_reproduces.py` (abort criterion 3). The rows QG5-4 and QG5-5 are its re-plan, which the human approved on 2026-12-31.

| ID | Subject | Change | Committer | Status |
| :--- | :--- | :--- | :--- | :--- |
| QG5-1 | `workflows/pipeline_workflow.md` | R5-4: the check of the gate scripts applies in a host only when it sets the `scripts` key | main session | ✅ `fdf71d73` |
| QG5-2 | `docs/sprints/064-core-pipeline/task_scope.md` | R5-6: the sentence on `S116-N2-R` | main session | ✅ in the commit of this table |
| QG5-3 | `scripts/check_sprint_refs.py` | R5-7: `isdecimal()`; the same in `scripts/check_plan_closure.py`, in its own commit | `implementer_agent` | ✅ `943ce47d`, `069fc56e` |
| QG5-4 | `scripts/check_fix_reproduces.py` | R5-1, R5-2, R5-3, R5-5, `KI-064-5`, `KI-064-8`: the conditions (1) to (5) of the re-plan below. Paired `tests/test_check_fix_reproduces.py` | `implementer_agent` | ✅ `b6cb9603` |
| QG5-5 | `rules/code_craft.md` | Section 6: the runner table states the conditions (1) to (5) and the limits of the re-plan; the limit of `KI-064-8` leaves. After QG5-4 | `doc_orchestrator` | ✅ `8aea684a` |
| QG5-6 | `workflows/pipeline_workflow.md` | Phase 7, Gate 1 first check: exit exactly `1` on the parent is the condition of pytest only; the replay does not read that exit code for vitest | main session | ✅ `612bff87` |
| QG5-7 | `agents/qa_agent.md` | `KI-064-10`: row `fix_replay_first`, exit exactly `1` on the parent is the condition of pytest only. Ordered by the human on 2026-12-31 | main session | ✅ `3ec51b42` |

### Re-plan of the replay (QG5-4)

1. Each `Repro:` id is run and judged by itself, for pytest and for vitest. The commit is `OK` only when every id is `OK`; otherwise the first id that is not `OK` gives the verdict, and the detail names that id.
2. An id is `OK` only when at least one of its tests fails on the parent and every test that failed there passes at the commit. The run at the commit must also exit 0, for pytest and for vitest. At the commit, every other result is `FAILS_AT_COMMIT`: a test that failed on the parent is skipped or absent, the file holds no test, or the report is absent or unreadable.
3. vitest runs with `pnpm --config.verify-deps-before-run=false exec vitest run`, so that pnpm does not start `pnpm install` in the clone (`KI-064-9`), and with `--coverage.enabled=false`. It is read from `--reporter=json`. A test fails only when its own `status` is `failed`. On the parent, `WRONG_FAILURE` is the verdict when the report is absent or unreadable, when it holds no test of the file, or when no selected test ran. When at least one selected test ran on the parent and none failed, the verdict is `PASSES_ON_PARENT`.
4. The file is given to vitest as a resolved absolute path and is recognised by the resolved absolute path in `testResults[].name`.
5. A vitest test is identified by its `ancestorTitles` and `title`. Entries of the report with the same two values are one test: it failed when one entry is `failed`, and it passed when every entry is `passed`. The name of an id selects the tests whose `title` equals it; when no title does, the tests whose `ancestorTitles` and `title`, joined by a space, contain it. When it selects more than one test on the parent, the verdict is `WRONG_FAILURE`, decided before the other verdicts, with a detail that says that the name selects more than one test and lists them. An id with no name selects every test of the file.

Limits, which the docstring and QG5-5 state:

- A failed `beforeEach` gives its test the `status` `failed`, so it counts as a failure.
- `-t` also runs other tests whose name contains the name of the id, and their failure at the commit gives `FAILS_AT_COMMIT`.
- The grammar of the trailer admits no space in a name. A title with spaces is named by a part of it that no other test of the file contains. The name of a `describe` with two or more tests, and a title that two `describe` blocks share, are refused; an id with no name is the way out.

Measured on 2026-12-31 with vitest 4.1.12 in a scratch directory outside the repository, with `root: 'src'` in its configuration: a file with a failed import has `status` `failed` and no test; a failed `beforeAll` leaves its test `skipped`; a failed `beforeEach` leaves it `failed`; a failed `afterAll` leaves it `passed` and the file `failed`; the file is found by its absolute path; `-t` with no match exits 0; a failed `afterAll` and an unhandled rejection both make vitest exit 1, and with the unhandled rejection the test and the file are `passed`. With the current script, the ids of the 14 `fix(` commits of `8016fcb5..fae05717` give `OK` when each is judged by itself; each commit has one id.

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

**Human decision**: 2026-12-31; re-plan

## Rule audit — round 9

First round of the loop that the re-plan of the replay starts (abort criterion 3; approved by the human on 2026-12-31; clause (d)). Diff audited (clause (a)), measured with `git diff HEAD -- docs/sprints/064-core-pipeline` (one file, `task_scope.md`): the sentence under "Remediation — QA Gate 1 round 5", the rows QG5-4 and QG5-5 and the section "Re-plan of the replay (QG5-4)". The working-tree state of `scripts/check_sprint_refs.py`, `scripts/check_plan_closure.py` and their tests was not read (QG5-3, in progress).

| Finding of QA Gate 1 round 5 or `KI` | Closed by the conditions | Basis |
| :--- | :--- | :--- |
| R5-1 | yes, (1) | Each id is judged by itself, so an id that passes on the parent is no longer covered by another that fails |
| R5-2 | yes, (3) | Only the `status` of a test counts; no suite entry is read, and `adds` passing on the parent gives no failed test |
| R5-3 | yes, (4) | Both sides are resolved absolute paths (measurement of the re-plan with `root: 'src'`; not repeated by this role) |
| R5-5 | yes, (5) | The test whose `title` is `adds` is selected, and `adds > two` is not |
| `KI-064-5` | yes, (2), with (5) for an id with no name | A test skipped or absent at the commit is `FAILS_AT_COMMIT` |
| `KI-064-8` | yes, (3) | A file with a failed import holds no test, so it is `WRONG_FAILURE` |

| Id | Severity | Finding and proof | Plan change needed |
| :--- | :--- | :--- | :--- |
| RV-64-35 | S1 | Condition (5) adds the verdict `AMBIGUOUS_ID`, "a violation", and three rule texts enumerate the violations as a closed list of five without it. `git grep -n "FAILS_AT_COMMIT" -- rules workflows agents` prints `agents/qa_agent.md:20`, `workflows/pipeline_workflow.md:25` and `rules/qa_and_testing.md:70`, and each says that a line carrying one of `MISSING_TRAILER`, `UNREPLAYED`, `PASSES_ON_PARENT`, `WRONG_FAILURE`, `FAILS_AT_COMMIT` is a `charter` `REJECTED`. Scenario: a range whose one violation is `AMBIGUOUS_ID` exits `2` and prints no line of that list; `qa_agent.md:20` calls an exit `2` with no per-commit violation line "not a verdict". No row changes these files: QG5-5 covers `rules/code_craft.md` only | Add one row per file, after QG5-4, that adds `AMBIGUOUS_ID` to the list. The alternative removes the need for them: (5) gives no new verdict and returns `WRONG_FAILURE` with a detail that says the name selects more than one test |
| RV-64-36 | S2 | Conditions (2) and (3) give two verdicts for one input. A selected test that fails on the parent and is skipped at the commit, when it is the only selected test: (2) says `FAILS_AT_COMMIT`; (3), "in which no selected test ran, is `WRONG_FAILURE`", has no limit to the parent run. The same holds for a file that fails to load at the commit, which the measurement gives as `failed` with no test | (3) states that `WRONG_FAILURE` applies to the parent run; at the commit, no test of the file or no selected test that ran is `FAILS_AT_COMMIT` |
| RV-64-37 | S2 | (5) says "more than one distinct test" and (2) says "every test that failed there passes at the commit", and neither names what makes two report entries the same test. Two tests with one title in one `describe`, or a `test.each` with a constant title, have equal `ancestorTitles` and `title`: by that key they are one test with two statuses, by entry they are two and give `AMBIGUOUS_ID`. The re-plan also does not say on which run `AMBIGUOUS_ID` is decided, or which verdict wins when (2) or (3) also applies | Name the key (`ancestorTitles` and `title`), say that a key passes only when every entry of it is `passed`, and say that `AMBIGUOUS_ID` is decided on the parent report before the other verdicts |
| RV-64-38 | S3 | The limits omit what (5) cannot name. `scripts/_repro_grammar.py` takes the id as `(?:::(?P<id>\S+))?`, so no name equals a `title` that holds a space, and no name separates two equal titles of different `describe` blocks; the way out is an id with no name. A name of a `describe` block with two or more tests becomes `AMBIGUOUS_ID`: `tests/test_check_fix_reproduces.py` expects `OK` today for `a.test.ts::math` over `math > adds` and `other math` | Add the limit to the list that the docstring and QG5-5 state |
| RV-64-39 | S3 | An absent or unreadable report has no condition. `_read_junit` returns a setup error for it today; (3) names only "a report with no test of the file" | (3): an absent or unreadable report is `WRONG_FAILURE` on the parent and `FAILS_AT_COMMIT` at the commit |
| RV-64-40 | S3 | Clause (d) asks for a `**Human decision**:` line for a re-plan that restarts the loop. `grep -n "^\*\*Human decision\*\*" docs/sprints/064-core-pipeline/task_scope.md` shows none dated 2026-12-31; the approval is stated in prose only | The main session writes `**Human decision**: 2026-12-31; re-plan` before the heading of this round |

Checked with no finding: (1) to (5) close the six listed items (table above). QG5-4 and QG5-5 claim one subject each and the paired test of QG5-4 is named; the order "After QG5-4" holds; `python3 scripts/graph_query.py dependents scripts/check_fix_reproduces.py` prints `["tests/test_check_fix_reproduces.py"]`. The limit on a failed `beforeEach` differs from pytest, where a setup error is `WRONG_FAILURE`, and the re-plan states it. `git log --format=%B 8016fcb5..fae05717` holds 14 `fix(` subjects and 14 `Repro:` lines, each a `tests/` id, as the measurement paragraph says. Not measured by this role: the vitest 4.1.12 behavior of that paragraph, the replay of the 14 commits, and the test suite.

Checks run before this report (clause (e)): `python3 scripts/check_task_scope.py --current-sprint` exit `0`; `python3 scripts/check_sprint_refs.py --current-sprint` exit `0`.

**Round result**: opened RV-64-35 S1, RV-64-36 S2, RV-64-37 S2, RV-64-38 S3, RV-64-39 S3, RV-64-40 S3; highest S1; next round 10

## Rule audit — round 10

Diff audited (clause (a)): the fix of round 9, measured with `git diff HEAD -- docs/sprints/064-core-pipeline` (one file, `task_scope.md`): the sentence under "Remediation — QA Gate 1 round 5", the rows QG5-4 and QG5-5, the section "Re-plan of the replay (QG5-4)" and the `**Human decision**: 2026-12-31; re-plan` line. The diff also shows the record of round 9. No exclusions.

| Round 9 id | State | Proof |
| :--- | :--- | :--- |
| RV-64-35 | resolved | `AMBIGUOUS_ID` is gone from conditions (1) to (5) and from the limits; (5) returns `WRONG_FAILURE` with a detail that lists the tests. The closed list of five violations in `agents/qa_agent.md:20`, `rules/qa_and_testing.md:70` and `workflows/pipeline_workflow.md:25` covers it, so no row for those files is needed |
| RV-64-36 | resolved | (3) limits its `WRONG_FAILURE` cases with "On the parent", and (2) sends every other result at the commit to `FAILS_AT_COMMIT`, with the skipped test, the file with no test and the absent report named. The two inputs of the finding now have one verdict each |
| RV-64-37 | resolved | (5) names the key (`ancestorTitles` and `title`), says when a key with several entries failed or passed, limits the ambiguity to the parent and puts it before the other verdicts |
| RV-64-38 | resolved | The third limit states the grammar with no space, the `describe` with two or more tests, the shared title and the way out. It agrees with (5): the name is matched against `title` first, then against the joined string, and `scripts/_repro_grammar.py` takes the id as `\S+` |
| RV-64-39 | resolved | Absent or unreadable report: `WRONG_FAILURE` on the parent in (3), `FAILS_AT_COMMIT` at the commit in (2) |
| RV-64-40 | resolved | `grep -n` shows `**Human decision**: 2026-12-31; re-plan` at line 535, at the start of the line and before the heading of round 9 at line 537 |

| Id | Severity | Finding and proof | Plan change needed |
| :--- | :--- | :--- | :--- |
| RV-64-41 | S3 | The conditions name no verdict for an id whose selected tests ran on the parent and none failed. (2) says such an id is not `OK`; (3) lists three `WRONG_FAILURE` cases and this is none of them; `PASSES_ON_PARENT` appears nowhere in (1) to (5). The current script returns it (`judge_pytest`, `_judge_package`) and the three rule texts above list it, so the omission can be read as "unchanged", but the re-plan does not say that. It is also the verdict for a failed `afterAll` on the parent (test `passed`, file `failed`, per the measurement paragraph) | (3) adds: on the parent, when at least one selected test ran and none failed, the verdict is `PASSES_ON_PARENT` |

Checked with no finding: conditions (1) to (5) do not contradict each other. (1) and (5) agree on order: ambiguity decides the verdict of its id, and (1) then takes the first id that is not `OK`. The exit 0 and file `status` of (2) agree with the second limit (`-t` also running other tests). The "no selected test ran" of (3) covers a failed `beforeAll` and a name that matches nothing. (2) is satisfiable for pytest, but the script reads only the exit code at the commit today (`judge_pytest`), so it now has to read the junit report of that run too; QG5-4 claims that file. `python3 scripts/graph_query.py dependents scripts/check_fix_reproduces.py` prints `["tests/test_check_fix_reproduces.py"]`, and for `rules/code_craft.md` it prints `[]`. `rules/code_craft.md:88` is the one match in `rules/`, `workflows/`, `agents/`, `hooks/`, `config/` and `README.md` for `junit`, and QG5-5 rewrites it.

Not measured by this role: the vitest 4.1.12 behavior of the measurement paragraph, the replay of the 14 commits and the test suite. That includes an error that vitest raises outside any test at the commit (for example an unhandled rejection): the current script counts an `<error>` under the root of the report, while (2) reads for vitest only the statuses of the tests and of the file. Whether the file `status` shows such an error is unmeasured.

Checks run before this report (clause (e)): `python3 scripts/check_task_scope.py --current-sprint` exit `0`; `python3 scripts/check_sprint_refs.py --current-sprint` exit `0`.

The report of `rule_validator` for this round ended here, with RV-64-41 S3 as its only finding and the human approval as the next step. After it, the main session measured the case that the report left unmeasured and added one finding:

| Id | Severity | Finding and proof | Plan change needed |
| :--- | :--- | :--- | :--- |
| RV-64-43 | S2 | Found by the main session, not by `rule_validator`. With an unhandled rejection in a test that passes, vitest 4.1.12 exits 1, and the report gives `passed` for the test and for the file. Condition (2) read only that `status`, so a commit whose vitest run fails would be `OK` | (2) requires exit 0 for vitest too |

Condition (2) now requires exit 0 for vitest, and (3) states `PASSES_ON_PARENT` (RV-64-41). Round 11 audits both changes.

**Round result**: opened RV-64-41 S3, RV-64-43 S2; highest S2; next round 11

## Rule audit — round 11

Diff audited (clause (a)): the changes made after round 10, measured with `git diff HEAD -- docs/sprints/064-core-pipeline` (one file, `task_scope.md`): in "Re-plan of the replay (QG5-4)", the sentence of condition (2) that requires exit 0, the `PASSES_ON_PARENT` sentence of condition (3), the two facts added to the measurement paragraph, and the paragraph after the round 10 result that states why. The diff also shows the records of rounds 9 and 10, which are uncommitted. No row entered the plan after round 10. No exclusions.

| Round 10 id | State | Proof |
| :--- | :--- | :--- |
| RV-64-41 | resolved | (3) states that the verdict is `PASSES_ON_PARENT` when at least one selected test ran on the parent and none failed. Its three `WRONG_FAILURE` cases, this case and the case of a failed test, which goes on to (2), do not overlap and leave no parent result without a verdict. (5) still decides the ambiguity first |

| Id | Severity | Finding and proof | Plan change needed |
| :--- | :--- | :--- | :--- |
| RV-64-42 | S3 | The exit 0 that (2) now requires of vitest covers every file that vitest runs, and the limits name only the `-t` case. (4) gives vitest the absolute path of the file, and the docstring of `scripts/check_fix_reproduces.py` (lines 25-26) states that vitest takes the file argument as a substring filter. So the argument for `a.test.ts` also runs `a.test.tsx`, and a failure that `-t` does not exclude (a failed load of that file, or any of its tests for an id with no name) gives `FAILS_AT_COMMIT` for an id whose own tests pass. (4) reads only the results of the named file, so the detail would rest on the exit code alone. This verdict rejects a correct commit and accepts no wrong one. Not measured with vitest 4.1.12 by this role | The first limit about `-t` gains the file case: vitest also runs other files whose path contains the path of the id, and their failure at the commit gives `FAILS_AT_COMMIT` |

Checked with no finding: (2) is satisfiable and agrees with the current script for pytest, where `judge_pytest` already returns `FAILS_AT_COMMIT` for a non-zero exit at the commit; for vitest it is a new read of the exit code, in the file that QG5-4 claims (`python3 scripts/graph_query.py dependents scripts/check_fix_reproduces.py` prints `["tests/test_check_fix_reproduces.py"]`). (2) agrees with the two facts added to the measurement paragraph: a failed `afterAll` or an unhandled rejection at the commit exits 1 and gives `FAILS_AT_COMMIT`. On the parent, either one with no failed test gives `PASSES_ON_PARENT` by (3), which is one determinate verdict and a violation, although vitest exits 1. (2) agrees with the second limit (`-t` also running other tests). No condition adds a verdict: `git grep -nE "PASSES_ON_PARENT|WRONG_FAILURE|FAILS_AT_COMMIT" -- rules workflows agents` finds the lists in `agents/qa_agent.md:20`, `rules/qa_and_testing.md:70` and `workflows/pipeline_workflow.md:25`, and each holds all three. `rules/code_craft.md:81` requires exit `0` at the commit, which (2) now makes true for vitest; lines 83-88 are the text that QG5-5 rewrites.

The report of round 10 closed the loop with RV-64-41 open, and no `**Human decision**:` line follows it yet (the main session added RV-64-43 to round 10 after this report). The approval request states that RV-64-41 was applied, together with the exit 0 of condition (2), and the line of clause (d) records the decision.

Not measured by this role: the vitest 4.1.12 behavior of the measurement paragraph and of the paragraph after the round 10 result, the replay of the 14 commits, the test suite, and a host whose vitest configuration makes a one-file run exit non-zero (for example a coverage threshold).

Checks run before this report (clause (e)): `python3 scripts/check_task_scope.py --current-sprint` exit `0`; `python3 scripts/check_sprint_refs.py --current-sprint` exit `0`.

This round opens no `S0`-`S2`, so it closes the loop (clause (b)). The open `S3` finding for the approval request is RV-64-42; the human chooses between applying it without another round and carrying it to Phase 7 as `RECORD`.

**Round result**: opened RV-64-42 S3; highest S3; next human approval

Measured by the main session after this round with vitest 4.1.12: the absolute path of `b.test.ts` also runs `b.test.tsx`, as RV-64-42 says. A configuration that enables coverage, with the coverage package absent, makes vitest exit 1 before any test; with `--coverage.enabled=false` the same run exits 0. The approval request asks for two additions: the limit of RV-64-42, and that option in the vitest command of condition (3).

On 2026-12-31 the human ordered QG5-4 to go on once the audit ended. The order names neither addition, so the text of `463a4d79` is implemented as it is: RV-64-42 goes to Phase 7 as `RECORD`, and the option `--coverage.enabled=false` is not applied.

**Human decision**: 2026-12-31; approval

### Decision on the A-1 stop and the two options (QG5-4)

In a disposable clone with QG5-4 committed as a `fix(`, `python3 scripts/check_remediation_chain.py --range 8016fcb5..HEAD` exits 2: `ca16cc20`, `52e2a116` and that commit form chain 2. On 2026-12-31 the human saw this result and decided that:

1. QG5-4 is committed as a `fix(`. The re-plan that A-1 orders is the section "Re-plan of the replay (QG5-4)". That script exits 2 for the range of this sprint from that commit on.
2. The vitest command takes `--config.verify-deps-before-run=false` and `--coverage.enabled=false`. Condition (3) states both. They had no rule audit round.

## Remediation — QA Gate 1 round 6 (Wave 3, verdict `REJECTED`, `charter`)

R6-1 and R6-2 stopped the replay of `scripts/check_fix_reproduces.py` (abort criterion 3, second `remediation-regression` label). The rows QG6-1 and QG6-2 are its re-plan, which the human approved on 2026-12-31 after rejecting the alternative of refusing workspaces as `UNREPLAYED`.

| ID | Subject | Change | Committer | Status |
| :--- | :--- | :--- | :--- | :--- |
| QG6-1 | `scripts/check_fix_reproduces.py` | R6-1, R6-2, R6-4, R6-5: the conditions (6) to (10) of the re-plan below. Paired `tests/test_check_fix_reproduces.py`, with one test per surviving mutant of R6-2, listed under the re-plan | main session | ✅ `e6155990` |
| QG6-2 | `rules/code_craft.md` | Section 6: the runner table, the vitest table, the limits and the requirements state the conditions (6) to (10); R6-3 and the two docstring limits of R6-4 enter the limits. After QG6-1 | main session | ✅ `db6def0b` |
| QG6-3 | `scripts/_current_sprint.py` | R6-6: `isdecimal()` in place of `isdigit()` before `int()`. Paired `tests/test_current_sprint.py` | main session | ✅ `10982315` |
| QG6-4 | `scripts/session_probe.py` | R6-6: the same change in the read of the branch suffix. Paired `tests/test_session_probe.py` | main session | ✅ `d4d3b49a` |
| QG6-5 | `scripts/docs_freshness_check.py` | R6-6: the same change in the read of the sprint number of a directory. Paired `tests/test_docs_freshness_check.py` | main session | ✅ `7a95b356` |
| QG6-6 | `CONTRIBUTING.md` | The sentence that says that JS/TS ids run with `pnpm exec vitest run` names the vitest installed in the package instead. After QG6-1 | main session | ✅ `8683062c` |
| QG6-7 | `rules/project_topology.md` | `KI-064-11`: two line citations of `scripts/check_fix_reproduces.py` that no longer match name the function and the message. Added by the main session after the approval | main session | ✅ `5bd3f0c3` |

### Re-plan of the replay (QG6-1)

Conditions (1), (2), (4) and (5) of "Re-plan of the replay (QG5-4)" stay. In (3), the reading of the report and `--coverage.enabled=false` stay; the command is replaced by (7). The verdict list does not change.

6. The clones hold a copy of the installed packages, not a symlink to them. The directories copied are the `node_modules` of the repository root and of each directory that holds a `package.json` at the `fix(` commit, when the main checkout has them; the content of each goes to a real directory in the same place of the clone, also when the `node_modules` of the main checkout is itself a symlink. Symlinks inside are copied as symlinks, so a relative link of a workspace points to the package of the clone. The copy uses copy-on-write where the file system has it. One copy serves the two clones of a commit: it is moved to the clone that runs next. Nothing is written to the `node_modules` of the main checkout.
7. vitest runs as `node <vitest> run`, in the package directory of the test file. `<vitest>` is the file that `bin.vitest` names in the `package.json` of the nearest `node_modules/vitest`, searched from the package directory up to the root of the clone. pnpm does not take part, so neither its version pinned in `packageManager` nor its dependency check can stop the run.
8. The verdict is `UNREPLAYED`, with the reason, when `node` is absent from the `PATH`, when (7) finds no vitest, when the copy fails, or when the copy would give the tests source that is not of the revision. That is the case when a symlink of the copy resolves inside the main checkout; when it resolves outside the clone to a path with no `node_modules` component (a shared store of installed packages has one); when a `pnpm-lock.yaml` of the main checkout, in the repository root or in a directory whose `node_modules` is copied, holds `type: directory` or `tarball: file:` (the value with or without a quote before it), which pnpm writes for a `file:` dependency and for an injected workspace package, whose installed copy is not of the revision; or when none of those directories holds a `pnpm-lock.yaml`, because then nothing tells whether such a copy exists. The reason names the link, the line of the lockfile or the missing lockfile.
9. An id whose file does not exist at the `fix(` commit is `UNREPLAYED`, and the detail names the file. The other commits of the range are judged.
10. pytest runs with `--rootdir=<resolved path of the clone>`, so a `pytest.ini` that the commit adds below the root does not change the `classname` between the two runs.

Limits, which the docstring and QG6-2 state beside those of QG5-4:

- The absolute path of `a.test.ts` also runs `a.test.tsx`, because vitest reads it as a substring; a failure there at the commit gives `FAILS_AT_COMMIT` (R6-3).
- The packages are those installed in the main checkout now, for both revisions; the replay installs none (D7).
- The refusal by lockfile holds for the whole workspace, also when the test does not load the `file:` dependency. A host that installs with npm or yarn has no `pnpm-lock.yaml`, so its JS/TS ids are `UNREPLAYED`; `agents.md` section 8 prohibits both.
- The lockfile is taken as the description of what is installed: a `node_modules` installed from another version of it is not detected.
- A package that is used compiled, with the compiled files outside git, is absent from the clone.
- `node_modules/.bin` is not on the `PATH` of the tests, as it is under `pnpm exec`.
- The two runs of a commit share the copy, so a file that a test writes in `node_modules` is visible to the next run.
- The ids of one commit share the clone of a revision, and a test whose name differs between the two runs counts as absent (both already in the docstring; R6-4).

Surviving mutants of R6-2, each of which one test of QG6-1 kills:

1. pytest: only the first test that failed on the parent is checked at the commit.
2. pytest: a setup error on the parent is ignored when another test fails.
3. vitest: a test whose entries on the parent are one `passed` and one `failed` is not checked at the commit.
4. vitest: the name goes to `-t` without `re.escape`.
5. pytest: exit 2 on the parent is accepted beside exit 1.
6. vitest: the failed tests of the parent are taken from the whole file, not from the tests that the id selects.

Measured on 2026-12-31 with a prototype outside the repository:

| Case | Script of `b6cb9603` | Prototype of (6) and (7) |
| :--- | :--- | :--- |
| The 18 `fix(` commits of a host with a JS/TS `Repro:` id | 0 `OK`, 18 `WRONG_FAILURE`: no readable report on the parent | 18 `OK` |
| R6-1 (a), false on the parent | `OK` | `PASSES_ON_PARENT` |
| R6-1 (b), red to green | `PASSES_ON_PARENT` | `OK` |
| 10 cases with vitest 4.1.12, 7 of them defective | 10 as expected | 10 as expected |

Two causes of the 18, both measured on commit `240c6737` of that host: pnpm tried to switch to the version of `packageManager` and failed before vitest started; and vitest writes in `node_modules/.vite-temp`, which through the symlink is the main checkout, where the sandbox refuses it. Links that pnpm 11.23.0 writes for `workspace:*` are relative. Cost: 20 to 40 s per commit with four at a time and 737 MB of `node_modules`; one copy takes 9 s. Not measured: Linux.

The copy with `cp -Rc` is the one of macOS; on other systems it is `cp -R --reflink=auto`, and `cp -R` when that option is refused.

A-1: QG6-1 is committed as a `fix(`, which extends chain 2 (`ca16cc20`, `52e2a116`, `b6cb9603`) of `check_remediation_chain.py`. The human approved it on 2026-12-31 with this re-plan.

**Human decision**: 2026-12-31; re-plan

## Rule audit — round 12

First round of the loop that the re-plan of the replay starts (clause (d); `**Human decision**: 2026-12-31; re-plan`). Diff audited (clause (a)), measured with `git diff HEAD -- docs/sprints/064-core-pipeline` (one file, `task_scope.md`): the section "Remediation — QA Gate 1 round 6", rows QG6-1 to QG6-6, "Re-plan of the replay (QG6-1)" with conditions (6) to (10), its limits, measurements, A-1 paragraph and the human decision line. No exclusions.

| R6 id | Closed by | Proof |
| :--- | :--- | :--- |
| R6-1 | in part, (6) and (8) | For `workspace:*` it is closed: pnpm 11.23.0 writes `lib -> ../../lib`, and in a copy made with `cp -R` it resolved to the clone's source. It stays open for a `file:` dependency (RV-64-44) and for a `node_modules` that is a symlink (RV-64-45) |
| R6-2 | in part, the paired tests of QG6-1 | The finding counts six surviving mutants and describes four (RV-64-47) |
| R6-3 | yes, the first limit and QG6-2 | The limit states the substring case and its verdict |
| R6-4 | yes, (10), the last limit and QG6-2 | With `tests/pytest.ini` and `--rootdir`, `classname` no longer depends on that file (measured with pytest 9.1.1; see RV-64-46 for the path form). The two docstring limits are listed |
| R6-5 | yes, (9) | A missing file gets a verdict, and (1) still picks the first id that is not `OK` in trailer order |
| R6-6 | yes, QG6-3 to QG6-5 | `git grep -n "isdigit()" -- scripts hooks skills`: the three named sites convert the value with `int()`. `scripts/docs_freshness_check.py:502` compares text only, so it needs no change to meet the finding |

| Id | Severity | Finding and proof | Proposed fix |
| :--- | :--- | :--- | :--- |
| RV-64-44 | S1 | (6) and (8) accept a `file:` dependency on a directory of the repository, and the clone then loads the main checkout's code. Measured with pnpm 11.23.0: for `"f": "file:../f"`, pnpm hard-links the files into `node_modules/.pnpm/f@file+packages+f/` (same inode as `packages/f/i.js`, link count 2). In a clone whose `packages/f/i.js` held another value, with `node_modules` copied as (6) says, `require("f")` returned the main checkout's value. No symlink of that copy resolves into the main checkout (count 0), so (8) lets it run. This is R6-1 (a) and (b) again, a false `OK` included. The limit "The packages are those installed in the main checkout now" speaks of installed packages, not of source of the revision under test. Injected workspace packages are the same mechanism by pnpm's design, not measured: `injectWorkspacePackages: true` left my `lib` as a symlink | (8) adds: `UNREPLAYED` when the `node_modules/.pnpm` of a copied directory holds an entry whose name contains `@file+`, with the entry named in the reason. It also refuses a `file:` tarball, which the limits then state. QG6-1 takes one test for it. npm and yarn layouts were not measured |
| RV-64-45 | S2 | (6) does not say what happens when a `node_modules` to copy is itself a symlink, for example one shared between checkouts. Measured on macOS: `cp -R` and `cp -Rc` copy that top link as a link. The clone then holds no copy: writes go to the directory the main checkout uses, against "Nothing is written to the `node_modules` of the main checkout", and the relative workspace links inside it resolve from its real location. When that location is outside the main checkout, (8) does not fire, and the packages can come from another checkout | (8) adds: `UNREPLAYED` when a `node_modules` to be copied is a symlink |
| RV-64-46 | S3 | (10) does not say that `<clone>` is the resolved path. `temp_clone` uses `tempfile.mkdtemp`, whose result here lies under a symlink (`/tmp` to `/private/tmp`; the macOS default is under `/var`, also a link). Measured with pytest 9.1.1: `--rootdir` with the unresolved path gives `classname=""` for a module function and `".TestK"` for a method; the resolved path gives `tests.test_a` and `tests.test_a.TestK`. Both runs lose the same text and ids run one file at a time, so I found no changed verdict (fixtures of nested `conftest.py` files also passed). The key still no longer names the module, and a test that expects the `classname` would depend on `TMPDIR` | (10): `--rootdir=<resolved path of the clone>` |
| RV-64-47 | S3 | QG6-1 requires "one test per surviving mutant of R6-2", and R6-2 counts six but describes four: three with a false `OK` and the `re.escape` one (`SPRINT_LOG.md:134`). `grep -n -i mutant SPRINT_LOG.md` finds no description of the other two, so the next gate cannot check this part of the row | QG6-1 names the four mutants, or the sprint log gains the other two |

Checked with no finding: (6) to (10) do not contradict each other. They agree with (1), (2), (4), (5) and with the parts of (3) that stay; (7) replaces the command whose two options the earlier A-1 decision named, and the newer human decision approves that. They agree with D7: nothing is installed. No verdict is added, so the lists in `agents/qa_agent.md`, `rules/qa_and_testing.md` and `workflows/pipeline_workflow.md` stay true. `git grep` for `vitest` and `check_fix_reproduces` outside `docs/sprints` and `tests` found no other live text made false beyond what QG6-1, QG6-2 and QG6-6 cover. The line citations of the script in `rules/project_topology.md:11` (251 and 620) already do not match the present file, before this re-plan. Dependents from `graph_query.py`: `check_fix_reproduces.py` has only its paired test; each of the three scripts of QG6-3 to QG6-5 has its paired test among its dependents. Each row has one structural subject, the order "After QG6-1" holds, and the main session is a valid committer. `git log 8016fcb5..HEAD` shows no commit on the files of QG6-3 to QG6-5 or their tests, so they extend no remediation chain; the A-1 paragraph names the chain that QG6-1 extends.

Not measured by this role: vitest (so the rows of the measurement table, the `bin.vitest` route of (7) and the `.vite-temp` cause); the 18 host commits; the cost figures; Linux and `cp --reflink`; npm, yarn and injected layouts; `check_remediation_chain.py` on a tree with QG6-1 committed; the test suite.

Checks run before this report (clause (e)): `python3 scripts/check_task_scope.py --current-sprint` exit `0`; `python3 scripts/check_sprint_refs.py --current-sprint` exit `0`.

**Round result**: opened RV-64-44 S1, RV-64-45 S2, RV-64-46 S3, RV-64-47 S3; highest S1; next round 13

## Rule audit — round 13

Diff audited (clause (a)): the fix of round 12, measured with `git diff HEAD -- docs/sprints/064-core-pipeline` (one file, `task_scope.md`, HEAD `c61143af`): row QG6-1, conditions (6), (8) and (10), the limit on `file:` tarballs and npm/yarn copies, and the list "Surviving mutants of R6-2". The diff also shows the section "Remediation — QA Gate 1 round 6" and the record of round 12. No exclusions.

| Round 12 id | State | Proof |
| :--- | :--- | :--- |
| RV-64-44 | resolved for the default pnpm layout; open for other layouts as RV-64-48 | pnpm 11.23.0: a `file:` directory, a `file:` tarball and an injected workspace package with `dedupeInjectedDeps: false` each leave one `@file+` entry in `node_modules/.pnpm`, and each copied clone loaded the value installed from the main checkout, so the refusal of (8) is needed and fires |
| RV-64-45 | resolved | (6) requires the content in a real directory also when the source `node_modules` is a symlink, so the clone no longer holds a link to the directory the main checkout uses. The fix differs from the one proposed and meets the finding. A link inside that resolves outside the clone to a path with no `node_modules` component is refused by (8). The symlinked case itself was not run |
| RV-64-46 | resolved | (10) reads `--rootdir=<resolved path of the clone>` |
| RV-64-47 | resolved | The re-plan lists six mutants. 1 to 4 match the four described in the R6-2 row of `SPRINT_LOG.md`. 5 (`if code not in (1, 2)`) and 6 (`failed` taken from all of `cases`) were applied to copies of the script under `$TMPDIR`, and `tests/test_check_fix_reproduces.py` gave `132 passed` for each, so both survive |

| Id | Severity | Finding and proof | Proposed fix |
| :--- | :--- | :--- | :--- |
| RV-64-48 | S1 | (8) detects a copied `file:` or injected package only by the name `@file+` under `node_modules/.pnpm`, and three pnpm layouts give no such entry. The clone then runs and loads the copy installed from the main checkout, which can give a false `OK` (the R6-1 class), and no limit states it. Measured with pnpm 11.23.0, `packages/app` depending on `file:../f`, `node_modules` copied as (6) says and the clone's `packages/f/i.js` changed to `CLONE`: in all three `require("f")` returned `MAIN`. (a) `nodeLinker: hoisted`: `f` is a real directory `node_modules/f`, with no symlink and no `.pnpm` entry. (b) `enableGlobalVirtualStore: true`: the link resolves to `<store>/v11/links/@/f/directory/<hash>/node_modules/f`; the path has a `node_modules` component, so the second case of (8) does not fire, and `.pnpm` holds no `@file+` entry. (c) `virtualStoreDir: node_modules/.store`: the entry is `node_modules/.store/f@file+packages+f` and the links stay inside the clone. The new limit speaks only of the copies of npm or yarn. The claim that a tarball "is refused like one on a directory" holds in the default layout (measured), not where the entry is absent | Read the declaration instead of the layout: (8) gives `UNREPLAYED` when the `pnpm-lock.yaml` of a copied directory holds `type: directory` or `tarball: file:`, with the line in the reason. It replaces the `@file+` test. Measured: the lockfile holds one of the two in the default, hoisted, global-store, custom-`virtualStoreDir`, tarball and both injected cases run with `dedupeInjectedDeps: false`, and neither in a plain `workspace:*` install. The limits then state that only the `pnpm-lock.yaml` of the main checkout is read, so npm and yarn copies are not detected. QG6-1 takes one test with a fixture that has no `.pnpm` entry |

Checked with no finding: (6) does not contradict (7) to (10) or the limit on the shared copy. In the default layout the links of the copied tree all resolved inside the clone. Plain `workspace:*` loaded `CLONE` in the default and in the injected-with-default-dedupe layouts (one of them `nodeLinker: hoisted`), so R6-1 stays closed there. Row QG6-1 and the mutant list agree. No verdict is added by the changes. `graph_query.py dependents scripts/check_fix_reproduces.py` returns only `tests/test_check_fix_reproduces.py`.

Not measured by this role: vitest and the measurement table (the prototype of (6) predates the change to (6)); the 18 host commits and cost figures; mutants 1 to 4; a `node_modules` that is itself a symlink; Linux and `cp --reflink`; npm and yarn layouts; `node_modules/.pnpm/lock.yaml` as an alternative source for the fix; the whole test suite. The `file:` cases were judged by applying the conditions of (8) by hand to real installs, since the re-planned script does not exist yet.

Checks run before this report (clause (e)): `python3 scripts/check_task_scope.py --current-sprint` exit `0`; `python3 scripts/check_sprint_refs.py --current-sprint` exit `0`.

**Round result**: opened RV-64-48 S1; highest S1; next round 14

## Rule audit — round 14

Diff audited (clause (a)): the fix of round 13, measured with `git diff HEAD -- docs/sprints/064-core-pipeline` (one file, `task_scope.md`, HEAD `c61143af`): in "Re-plan of the replay (QG6-1)", the two cases of (8) that read `pnpm-lock.yaml`, which replace the `@file+` case, and the two limits that replace the limit on tarballs and npm/yarn copies. The diff also shows the rest of the re-plan and the records of rounds 12 and 13. No exclusions.

| Round 13 id | State | Proof |
| :--- | :--- | :--- |
| RV-64-48 | resolved; one residual quoting case as RV-64-49 | pnpm 11.23.0, `packages/app` depending on `file:../f`: the root `pnpm-lock.yaml` holds `type: directory` in the default, `nodeLinker: hoisted`, `enableGlobalVirtualStore: true` and `virtualStoreDir: node_modules/.store` layouts. With `sharedWorkspaceLockfile: false` the line is in `packages/app/pnpm-lock.yaml`, and that directory has a `node_modules`, so (8) reads it. A `file:` override and an injected package with `dedupeInjectedDeps: false` also give the line; a plain `workspace:*` install does not. A directory path of more than 600 characters is not wrapped. A tarball with a plain path or a space in it gives `tarball: file:` |

| Id | Severity | Finding and proof | Proposed fix |
| :--- | :--- | :--- | :--- |
| RV-64-49 | S3 | (8) looks for the text `tarball: file:`, and pnpm quotes the value when the path needs it in a YAML flow mapping. Measured with pnpm 11.23.0: for `file:../../vendor/a,b/f.tgz` the lockfile line ends `tarball: 'file:vendor/a,b/f.tgz'}`, and for `vendor/[id]/f.tgz` it ends `tarball: 'file:vendor/[id]/f.tgz'}`. Neither holds `tarball: file:` or `type: directory`, and no symlink rule of (8) concerns an installed tarball copy, so the clone runs with the copy installed from the main checkout. No limit states this case. It needs such a character in the path of a tarball dependency, so it is unlikely | (8) reads `tarball: file:` with or without a quote before `file:`. QG6-1 covers the quoted form in the test of the refusal |

Checked with no finding: the two new cases do not contradict (6), (7), (9), (10), the other limits or `rules/code_craft.md` section 6, which QG6-2 updates. A repository with no `pnpm-lock.yaml` in the listed directories is refused, which agrees with the limit on npm and yarn hosts and with `agents.md` section 8. A stale lockfile is stated as a limit. No verdict is added. `graph_query.py dependents scripts/check_fix_reproduces.py` returns only `tests/test_check_fix_reproduces.py`.

Not measured by this role: vitest and the measurement table; whether the 18 host commits still give `OK` under (8), since the table measured a prototype of (6) and (7) only and the lockfile of that host was not read; the cost figures; a clone run for each layout (the lockfile text was measured, and round 13 measured the wrong load); generated files written into `node_modules`; a `node_modules` that is itself a symlink; `gitBranchLockfile`; npm and yarn layouts; Linux and `cp --reflink`; the test suite.

Checks run before this report (clause (e)): `python3 scripts/check_task_scope.py --current-sprint` exit `0`; `python3 scripts/check_sprint_refs.py --current-sprint` exit `0`.

**Round result**: opened RV-64-49 S3; highest S3; next human approval

After this round the main session applied RV-64-49 to condition (8), as the approval request stated. The human approved the audited text with that correction.

**Human decision**: 2026-12-31; approval

Measured with the script of `e6155990` on 2026-12-31: the 18 `fix(` commits of the host give 18 `OK`, its `git status` and its `node_modules` are unchanged, the 10 cases with vitest 4.1.12 and R6-1 (a) and (b) end as expected. Each of the six mutants of R6-2, and 16 more on the conditions (6) to (10), is killed by `tests/test_check_fix_reproduces.py`.

## Remediation — QA Gate 1 round 7 (Wave 3, verdict `REJECTED`, `charter`)

Fourth consecutive `REJECTED` of `scripts/check_fix_reproduces.py`: `workflows/remediation_workflow.md` applied. The working tree held no uncommitted change, so nothing was stashed or restored, and the sprint was blocked. On 2026-12-31 the human ordered to unblock it and to apply the correction below, after seeing its measurement.

Origin (`error_mining`): in `scripts/check_fix_reproduces.py`, QG6-1 made the two runs report equal test names by changing the rootdir of pytest, which the tests can read. Route of the banned pattern (`negative_ki`): a test, which is the destination of a pattern that a machine can check.

`family_check`: two families occur for the second time. (a) A remediation of the replay changes a verdict that was right (R6-1, R7-1). For pytest the check is one test per layout of the table below: each states the verdict that the layout must give. For vitest it is the tests of R6-1 in the paired file. (b) A mutant that gives a false `OK` survives the tests (R6-2, R7-2). The check is one test per mutant recorded in R6-2 and R7-2. The claim is limited to the layouts and mutants listed; other ones are not covered.

| ID | Subject | Change | Committer | Status |
| :--- | :--- | :--- | :--- | :--- |
| QG7-1 | `scripts/check_fix_reproduces.py` | R7-1 and R7-5: condition (11) below replaces (10). `KI-064-12`: condition (12). R7-3, R7-4: the docstring states both bullets of (11) in place of the clone as rootdir, the refusal of (12), and the four limits below. Paired `tests/test_check_fix_reproduces.py`: one test per layout of the table below, one for a chained link (R7-2), one for `PYTHONPATH` (RV-64-63), one for each write of (12), one for an id whose file is absent after a good id and one for the copy of the named file only (RV-64-68) | main session | ✅ `eebda901` |
| QG7-2 | `rules/code_craft.md` | Section 6: the commit of the present replay, the pytest command without `--rootdir`, both bullets of (11), the refusal of (12), and the four limits below. After QG7-1 | main session | ✅ `8fef856c` |

### Correction of the re-plan (QG7-1)

Text of the second re-plan, after round 17. It describes code that exists outside the repository with its tests.

11. pytest runs without `--rootdir`, so each run takes the rootdir that the configuration of the revision gives.
    - **Identity**: a pytest test is identified by `<file>::<name>`. `<file>` is its path relative to the clone. `<name>` is the text of its node id after the first `::`, for example `tests/test_a.py::TestK::test_add[1]`. A plugin of the replay (`-p fix_replay_id`, from a temporary directory placed first in `PYTHONPATH`, so that a replay inside another replay loads its own) adds that text to the `user_properties` of each collected test, and pytest writes it in the junit report as a `property` of the `testcase`. Neither `classname` nor the path of the node id is read, because both depend on the rootdir. The hook of the plugin is `tryfirst`, so it reads the name before a plain hook of a `conftest.py` changes it.
    - **Tests of an id**: only a `failure` of a test that the id names reproduces. The id names the tests of its file and, when it has a name, the test of that name, those below it (`TestK::...`) and its parameters (`test_add[...]`). A `testcase` without identity is named by no id.
12. Two writes of the replay into a clone do not leave it through a symlink that the revision holds (`KI-064-12`). What the tests write is not covered.
    - **Test files**: the files that the ids name are put there with `git checkout <fix commit> -- <file>`, run in the clone. git replaces a symlink that is in the way instead of writing through it. A test file that is itself a symlink stays one.
    - **Packages**: when the place of a `node_modules`, or a symlink that the revision tracks in one, resolves outside the clone, nothing is written there and the verdict is `UNREPLAYED` with that reason.

Limits, which the docstring and QG7-2 state:

- When the `fix(` commit tracks files in a `node_modules` that the replay copies, a JS/TS id whose test fails on the parent is `UNREPLAYED`: the second placement finds the directory occupied (R7-3).
- The tests see the plugin: one more entry in `PYTHONPATH` and one more item in `user_properties`. A `conftest.py` that replaces `user_properties` removes the identity, and the verdict is `WRONG_FAILURE`. A hook that renames the tests before the plugin runs (`tryfirst`, a wrapper, or an earlier collection hook) changes what the ids are compared with. pytest must be 7 or later; an older one gives `WRONG_FAILURE`.
- A test that `addopts` adds to the run and that fails there makes pytest exit non-zero: at the commit the verdict is `FAILS_AT_COMMIT`.
- Only the test files that the ids name are copied to the parent. A test that needs another file changed by the `fix(`, a snapshot for example, runs there with the version of the parent (R7-4).

Measured on 2026-12-31 with a prototype outside the repository, one test of the paired file per row:

| Layout | Expected and prototype | Script of `e6155990` |
| :--- | :--- | :--- |
| No configuration file | `OK` | `OK` |
| Configuration in the root | `OK` | `OK` |
| Configuration in a package, the test reads `rootpath` | `OK` | `FAILS_AT_COMMIT` |
| Configuration in a package, a `conftest.py` skips by `rootpath` | `OK` | `PASSES_ON_PARENT` |
| Configuration in a package, the test passes on the parent | `PASSES_ON_PARENT` | `PASSES_ON_PARENT` |
| Folder with the name of the module, `pytest.ini` added in it | `OK` | `OK` |
| `tests/pytest.ini` added by the `fix(`, with `--junit-prefix` | `OK` | `FAILS_AT_COMMIT` |
| Folder, file and class of one name, the `fix(` moves the configuration to the root, a method fails on the parent and is skipped at the commit beside a function of its name that passes (RV-64-50) | `FAILS_AT_COMMIT` | `FAILS_AT_COMMIT` |
| `addopts` adds a folder; the test of the id fails on the parent and does not exist at the commit, where a test of its name in another file passes (RV-64-55) | `FAILS_AT_COMMIT` | `FAILS_AT_COMMIT` |
| `addopts` adds a folder; the test of the id passes on the parent, where a test of another file fails | `WRONG_FAILURE` | `OK` |
| The same, and the id is the file with no name (RV-64-69) | `WRONG_FAILURE` | `OK` |
| `addopts` adds a folder; the test of the id is skipped on the parent, where a test of another file fails (RV-64-73) | `WRONG_FAILURE` | `OK` |
| `addopts` adds a folder; the test of the id passes on the parent, where a test of the same file with a longer name fails (RV-64-59) | `WRONG_FAILURE` | `OK` |
| Id of a class (RV-64-59) | `OK` | `OK` |
| Id of a parametrized function (RV-64-59) | `OK` | `OK` |
| Id of one parameter case that holds `::` | `OK` | `OK` |
| A `conftest.py` replaces the node ids by one text (RV-64-58) | `OK` | `OK` |
| The same, and the test of the id does not exist at the commit (RV-64-58) | `FAILS_AT_COMMIT` | `OK` |
| A `conftest.py` replaces the names of the tests by one text (RV-64-61) | `OK` | `OK` |
| The same, and the test of the id does not exist at the commit (RV-64-61) | `FAILS_AT_COMMIT` | `FAILS_AT_COMMIT` |
| Id that begins with `./` (RV-64-64) | `OK` | `OK` |
| A `conftest.py` replaces `user_properties` (RV-64-57) | `WRONG_FAILURE` | `OK` |

`R6-4` and the configuration file above the clone (RV-64-51) keep their tests of the paired file. The paired file of the prototype has 197 tests, 33 of them new, and all pass; 17 of the 33 fail with the script of `e6155990`. Mutants measured and killed: file only, no delimiter, exact name only, whole node id as identity, no file in the identity, `--rootdir` back, one hop in a link, no filter by id, a file id that names every test, plain write, no `tryfirst`, no `normpath`, `PYTHONPATH` replaced, no check of the place of the packages, a check of its parent only, no check of the links in it. A generator of mutants (inverted comparison, removed operand, argument or statement) over `run_pytest`, `_is_named`, `_copy_tests`, `_symlinks`, `_check_place`, `_place` and `judge_pytest` gives 190; the paired file kills 172. The other 18 change an annotation, the encoding of a write, the `timeout`, an option of `subprocess` or git whose default is the same or that only sets output, a log line, a default for a value that the report always holds, or the order of the copies. The 10 cases with vitest 4.1.12 end as expected. The prototype gives `OK` to the 18 JS/TS `fix(` commits of a host, whose `git status` does not change, and to the 21 `fix(` commits of this sprint.

A-1: QG7-1 is committed as a `fix(`, which extends chain 2 of `check_remediation_chain.py`. The human was told so before the order of 2026-12-31.

**Human decision**: 2026-12-31; re-plan

## Rule audit — round 15

First round of the loop that the re-plan of round 7's remediation starts (clause (d); `**Human decision**: 2026-12-31; re-plan`). Diff audited (clause (a)), measured with `git diff HEAD -- docs/sprints/064-core-pipeline` (HEAD `aad27643`; two files): in `task_scope.md` the section "Remediation — QA Gate 1 round 7", with rows QG7-1 and QG7-2, condition (11), its two limits, the measurement table, the A-1 paragraph and the human decision line; in `SPRINT_LOG.md` the `**Next Phase**` line. No exclusions.

| R7 id | Closed by | Proof |
| :--- | :--- | :--- |
| R7-1 | yes, (11) | The seven rows of the table, run again with `layouts.py`, give the stated verdicts for both scripts. (11) opens a false `OK` in another layout (RV-64-50) |
| R7-2 | yes, the chained-link test of QG7-1 | The row names the test. The test does not exist yet |
| R7-3 | yes, the first limit and QG7-2 | The limit states the case; its wording is wider than the code (RV-64-53) |
| R7-4 | yes, the second limit and QG7-2 | `_copy_tests` writes only the files that the ids name |
| R7-5 | yes, (11) | (11) removes `--rootdir`, so the mutant `--rootdir={cwd}` no longer exists |

| Id | Severity | Finding and proof | Proposed fix |
| :--- | :--- | :--- | :--- |
| RV-64-50 | S1 | "Longest tail" can take a class name as part of the module, so (11) makes two tests of one report equal and can give a false `OK`. Measured with the prototype. Parent: `test_a/pytest.ini` (`python_classes = test_a`); the `fix(` deletes it, adds the same settings in a root `pytest.ini`, and adds `test_a/test_a.py` with a module function `test_x` (passes) and a method `test_a.test_x` that fails on the parent and calls `pytest.skip` at the commit. On the parent (rootdir `test_a/`) the method's `classname` `test_a.test_a` equals the longest tail, so its key is `("", "test_x")`, the same as the function's. At the commit the method's key is `.test_a`, and the function alone holds `("", "test_x")` as passed. Prototype: `OK 1 test id(s) fail on the parent and pass at the commit`. Script of `e6155990`: `FAILS_AT_COMMIT`. This breaks condition (2), and the sentence "two tests of a report differ in class or in name" is false. The layout needs a folder, a file and a class of one name, so it is unlikely; the severity follows the table (a gate that passes, reproducible by command). Reproduction: `$TMPDIR/r15/a/edge2.py` | Do not guess the module: take the rootdir that each run reports (the `rootdir:` header line, which `-q` hides, or a `-p` plugin that records `config.rootpath`) and remove exactly the dotted path of the test file relative to it. That also replaces the removal of the clone directory. QG7-1 takes a test for this layout. Neither way of reading the rootdir was measured. "Longest tail becomes shortest tail" or "several matches: take whole" is not a fix: the second makes the parent method and the commit function share `test_a.test_a` |
| RV-64-51 | S2 | The sentence of (11) "the directory of the clone is first removed from the `classname`" has no layout in the table and no test in QG7-1 ("one test per layout of the table below, and one for a chained link"). Measured: with a `pytest.ini` above the clone (`TMPDIR` inside its folder), the prototype and `e6155990` give `OK`; the prototype without `.split(clone)[-1]` gives `FAILS_AT_COMMIT` (`fix-repro-cu9zj_3p.wt.tests.test_a.TestK`). None of the seven layouts has a configuration above the clone. This is the family of R7-2 again: correct code that no test holds | QG7-1 adds the test of a configuration file above the clone, or the fix of RV-64-50 removes the sentence |
| RV-64-52 | S2 | The section states `error_mining` and `negative_ki` but no `family_check` (`workflows/remediation_workflow.md`, Phase 2; `rules/qa_and_testing.md` section 4, convergence rule 3). R7-1 repeats the family of R6-1 (a remediation of the replay changes a verdict), and R7-2 that of R6-2 (a mutant that gives a false `OK` survives the tests). For a second occurrence the workflow requires a check that fails on each recorded instance, and that replaces the enumeration or narrows the claim. The `negative_ki` sentence speaks of the listed layouts, and does not say which family it answers | Add one `family_check` sentence: the two families, the check for each (the replay tests and the mutant tests), and the narrowed claim (the listed layouts and mutants only). The `negative_ki` destination itself (a test, "can be checked by a machine", `agents/governance_learner.md`) is correct |
| RV-64-53 | S3 | The first limit says that with tracked files in a `node_modules` "the JS/TS ids are `UNREPLAYED`". By reading `judge_vitest` and `_place`: the second placement happens only after the parent run reproduces, so an id whose parent run does not reproduce gets `PASSES_ON_PARENT` or `WRONG_FAILURE`, run after the main checkout's content was copied over the tracked files. `rename` also succeeds when the commit revision no longer tracks them. No false `OK` follows from the first case | Word the limit: "an id whose test fails on the parent is `UNREPLAYED` when the commit also tracks files there" |
| RV-64-54 | S3 | Two texts that become false are not named by the rows. `rules/code_craft.md:83` says "present replay in commit `e6155990`", and QG7-2 lists the command, the identity and two limits only. The docstring of the script says "pytest takes the clone as its rootdir ... a test being its `classname` and `name`", and QG7-1 asks the docstring for the two limits only | QG7-2 adds the commit of the replay; QG7-1 adds the rewrite of the `.py` paragraph of the docstring |

Checked with no finding: the layout table (7 of 7 rows as stated); "the 164 paired tests of `e6155990` pass with it" (`164 passed`, run on a copy with the prototype in place; `git diff --stat e6155990 HEAD` shows no change to the script or its test). (11) replaces (10) only, and contradicts none of (1), (3) to (9) or an RA rule; its contradiction with (2) is RV-64-50. `./` ids, parametrized names holding `.` and `::`, and a package configuration with a parametrized test give `OK` in both scripts. A directory id is `UNREPLAYED` (no runner), so it does not break "an id names one file". A symlinked test directory (`UNREPLAYED`), a directory with `[` in its name (`WRONG_FAILURE`) and a `--junit-prefix` added by the `fix(` (`FAILS_AT_COMMIT`) give the same verdict under `e6155990` and the prototype, so (11) changes none of them; none gives a false `OK`. `git grep rootdir|classname` outside `docs/sprints`, `tests` and the script finds no other live text made false beyond `rules/code_craft.md` section 6. `graph_query.py dependents scripts/check_fix_reproduces.py` returns only `tests/test_check_fix_reproduces.py`. Each row has one structural subject, the order "After QG7-1" holds, and the main session is a valid committer. The anchor shows `current_sprint.status` `OPEN`, which agrees with the unblock the section reports. The `**Next Phase**` line agrees with the section.

Not measured by this role: vitest, and so R7-2's chain and R7-3 in a run (R7-3 judged by reading); the 18 host commits; doctest names under `--import-mode=importlib` with a rootdir that changes between runs (the existing limit on a test whose name differs would cover it); Linux; a case-insensitive spelling of an id; `check_remediation_chain.py` with QG7-1 committed; the whole test suite.

Checks run before this report (clause (e)): `python3 scripts/check_task_scope.py --current-sprint` exit `0`; `python3 scripts/check_sprint_refs.py --current-sprint` exit `0`. The tree is unchanged by this role (`git status --porcelain` shows the two audited files only).

**Round result**: opened RV-64-50 S1, RV-64-51 S2, RV-64-52 S2, RV-64-53 S3, RV-64-54 S3; highest S1; next round 16

## Rule audit — round 16

Second round of the loop that the re-plan of round 7's remediation starts. Diff audited, measured with `git diff HEAD -- docs/sprints/064-core-pipeline` (two files): in `task_scope.md` the section "Remediation — QA Gate 1 round 7" (rows QG7-1 and QG7-2, condition (11), `family_check`, three limits, the measurement table) and the record of round 15; in `SPRINT_LOG.md` the `**Next Phase**` line. No exclusions.

| Round 15 id | State | Proof |
| :--- | :--- | :--- |
| RV-64-50 | Resolved for its layout; (11) still gives a false `OK` in another one (RV-64-55) | `edge2.py` run on the present prototype: `FAILS_AT_COMMIT` (`test_a::test_x`), the same verdict as `e6155990` |
| RV-64-51 | Resolved | (11) no longer reads `classname`, so the clone-removal sentence is gone. The table has the row "Configuration file above the clone"; run with a `pytest.ini` above `TMPDIR`: `OK` under both scripts |
| RV-64-52 | Resolved | The `family_check` paragraph names both families, the check for each, and narrows the claim to the listed layouts and mutants |
| RV-64-53 | Resolved | The limit now reads "a JS/TS id whose test fails on the parent is `UNREPLAYED`", which matches `_place` (`(source / name).rename(wt / name)`, reached only at the second placement). Judged by reading |
| RV-64-54 | Resolved | QG7-2 names "the commit of the present replay"; QG7-1 asks the docstring to state the identity under (11) "in place of the clone as rootdir" |

| Id | Severity | Finding and proof | Proposed fix |
| :--- | :--- | :--- | :--- |
| RV-64-55 | S1 | (11) drops the file from the identity, and "An id names one file, so the text differs between two tests of a report" is false. A path in `addopts` is added to the run of every id, so two files of one report can share the text after `::`. Measured: `pytest.ini` with `addopts = tests/test_b.py` (`def test_x(): pass`); `tests/test_a.py` defines `test_x` only `if not calc.FIXED`, else `test_z`; the id is `tests/test_a.py`. On the parent `test_a::test_x` fails; at the commit it does not exist and the `test_x` of `test_b` passes. Prototype: `OK 1 test id(s) fail on the parent and pass at the commit`. `e6155990`: `FAILS_AT_COMMIT` (`tests.test_a > test_x`). `addopts = tests` gives the same two verdicts. This is a regression against the present script and breaks condition (2). The case needs a test that fails on the parent and is not collected at the commit, so it is narrow; a gate that passes, reproducible by command, is S1. A test skipped at the commit is still caught. Script: `$TMPDIR/r16/run.py` | Keep the file in the identity, without depending on the rootdir. The plugin writes `os.path.relpath(realpath(item.path), realpath(item.config.invocation_params.dir)) + "::" + item.nodeid.partition("::")[2]`. Measured on a copy (`$TMPDIR/r16/fixed`): the three `addopts` cases give `FAILS_AT_COMMIT`; the 7 layouts of `layouts.py`, `--junit-prefix`, the configuration above the clone and the RV-64-50 layout give the verdicts of the table. The paired tests were not run on it. Rewrite (11) and the sentence, and add this layout as a table row, so that QG7-1 takes its test |
| RV-64-56 | S3 | The section lists three limits under "which the docstring and QG7-2 state", but QG7-1 asks for "R7-3, R7-4 ... and the two limits below" and QG7-2 for "the limits of R7-3 and R7-4". By the rows, the plugin limit is written in neither place | Say "the three limits below" in both rows |
| RV-64-57 | S3 | A `conftest.py` that assigns `item.user_properties = []` instead of appending removes the property. Measured: a correct `fix(` gives `OK` under `e6155990` and `WRONG_FAILURE`, "hit a setup error on the parent", under the prototype. (11) states that a `testcase` without the property counts as a setup error; the limit that the docstring and QG7-2 state says only that the tests see the plugin, not that they can break it, and the printed reason names the wrong cause | Add to the third limit: "a `conftest.py` that replaces `user_properties` gives `WRONG_FAILURE`" |

**Checked with no finding**
- The 10 rows of the layout table give the stated verdicts for both columns.
- "The 164 paired tests of `e6155990` pass with it": `164 passed` on a copy with the prototype.
- These give the same verdict under `e6155990` and the prototype, with no false `OK`: teardown error after a failed call (`WRONG_FAILURE`), teardown error at the commit only (`FAILS_AT_COMMIT`), pytest 9.1.1 `subtests` and `unittest` `subTest` failing on the parent, a module-level skip in a second file, `junit_family` `xunit1` and `legacy`, `record_property`, `filterwarnings = error` with `--strict-config --strict-markers`, a `conftest.py` that rewrites `_nodeid` after collection.
- (11) contradicts no other condition than (2), through RV-64-55.
- `family_check`: the two instances of family (a) have a check (the R6-1 tests; layout rows 4 and 5, which `e6155990` fails).
- The `**Next Phase**` line agrees with the section.

**Not measured**: vitest (so R7-2 and R7-3 in a run); the 18 host commits; `pytest-xdist` and `pytest-rerunfailures` (`pip list` shows no pytest plugin installed); a pre-set relative `PYTHONPATH`; Linux; `check_remediation_chain.py` with QG7-1 committed; the whole test suite.

**Checks run**: `python3 scripts/check_task_scope.py --current-sprint` exit `0`; `python3 scripts/check_sprint_refs.py --current-sprint` exit `0`. No repository file was edited by this role (`git status --porcelain` shows the two audited files only). Experiments are in `/private/tmp/claude-501/s/536404082486/scratchpad` inputs copied to `$TMPDIR/r16`.

**Round result**: opened RV-64-55 S1, RV-64-56 S3, RV-64-57 S3; highest S1; next round 17

After this round the main session also measured an id whose test passes on the parent while another test of the run fails: `e6155990` gives `OK`, a false one that predates this section. (11) now names the tests of an id.

## Rule audit — round 17

Third round of the loop that the re-plan of round 7's remediation starts. Diff audited (clause (a)), measured with `git diff HEAD -- docs/sprints/064-core-pipeline` (HEAD `aad27643`; two files): in `task_scope.md` the section "Remediation — QA Gate 1 round 7" (condition (11), the four limits, rows QG7-1 and QG7-2, the two new layout rows) and the records of rounds 15 and 16; in `SPRINT_LOG.md` the `**Next Phase**` line. No exclusions.

| Round 16 id | State | Proof |
| :--- | :--- | :--- |
| RV-64-55 | Resolved for its layouts; (11) still gives a false `OK` by another route (RV-64-58) | `addopts` rows run on the present prototype: test gone (file or folder added) `FAILS_AT_COMMIT`; id passes while another test fails, `WRONG_FAILURE` |
| RV-64-56 | Resolved | QG7-1 and QG7-2 both read "the four limits below", and the section lists four |
| RV-64-57 | Resolved | The second limit states it. Measured with a `conftest.py` that assigns `item.user_properties = []`: `e6155990` `OK`, prototype `WRONG_FAILURE` |

| Id | Severity | Finding and proof | Proposed fix |
| :--- | :--- | :--- | :--- |
| RV-64-58 | S1 | (11) takes `<name>` from the node id, and a `conftest.py` can rewrite the node id in `pytest_itemcollected` (the usual way to show docstrings as test names). The `conftest.py` hook runs before the `-p` plugin, so the plugin reads the rewritten text. (a) False `OK`: with `item._nodeid = item.obj.__doc__ or item.nodeid` no `::` is left, `<name>` is empty, and all tests of a file share one identity. The parent defines `test_x`, which fails; the commit does not define it, and `test_z` passes; the id is `tests/test_a.py`. Prototype: `OK`. `e6155990`: `FAILS_AT_COMMIT`. (b) Wrong refusal: a correct `fix(` with a name id gives `WRONG_FAILURE`, "no failed test of the id", with that rewrite and with `item._nodeid = item.nodeid + "_[doc]"`; `e6155990` gives `OK` for both. No limit states either case. (b) is the third occurrence of family (a) (R6-1, R7-1). This breaks condition (2). Reproduction: `/private/tmp/claude-501/r17/e/run.py` | Build `<name>` from the names of the collector chain, not from the node id: `chain = item.listchain()`; `at` = index of the last node that is a `pytest.File`; `name = "::".join(n.name for n in chain[at + 1:])`. Measured on a copy (`/private/tmp/claude-501/r17/fix_chain`): the three rewrite cases give `OK`, `OK`, `FAILS_AT_COMMIT`; the 164 paired tests pass; the `layouts.py`, `addopts.py`, `edge.py` rows give the same verdicts as the prototype. Change the Identity bullet and add this layout to the table, so that QG7-1 takes its test |
| RV-64-59 | S2 | Parts of (11) are held by no test of QG7-1. Four mutants of the prototype each pass the 164 paired tests: (1) `_is_named` compares the file only; (2) `reported.startswith(wanted)` with no delimiter; (3) exact name only, without `::` and `[`; (4) no conversion of a `testcase` without identity to `error`. (1) gives a false `OK` when the id test passes and another test of the same file fails; the table row says "another test fails" and does not say the file, and the variant with another file does not kill (1). (2), measured: `test_x` passes, `test_xy` fails on the parent, `addopts = tests`: `OK`; the prototype gives `WRONG_FAILURE`. (3), measured: a correct `fix(` with the class id `tests/test_a.py::TestK` gives `WRONG_FAILURE`. No table row uses a class id or a parametrized id. No row covers the "No identity" bullet or the second limit. This is the family of R7-2 and RV-64-51 | Table rows: id `test_x` passes and `test_xy` of the same file fails (`WRONG_FAILURE`; it kills (1) and (2)); a class id and a parametrized function id without the case (`OK`); a `conftest.py` that replaces `user_properties` (`WRONG_FAILURE`, detail "setup error", which kills (4)) |
| RV-64-60 | S3 | QG7-1 asks the docstring for the identity and the four limits, not for "Tests of an id" or "No identity", so its sentence on the parent verdict would not say that only a `failure` of a named test counts. QG7-2 names the tests of an id and not "No identity" | QG7-1 and QG7-2: "the three bullets of (11)" |

**Checked with no finding**
- The layout table: the rows run again give the stated verdicts in both columns (`layouts.py`, `edge.py` junit prefix, `edge2.py`, a configuration file above the clone, the `addopts` rows).
- "The 164 paired tests of `e6155990` pass with it": `164 passed` on a copy; `git diff --stat e6155990 HEAD` shows no change to the script or its test.
- The first, third and fourth limits agree with the code (the first judged by reading). The second is true as measured.
- With `-x` in `addopts` and an added test that fails first, the prototype gives `WRONG_FAILURE` on the parent and `e6155990` gives `OK`. The test of the id never ran, so the refusal is right under "only the tests that the id names can reproduce".
- Class ids and `test_x[a::b]` give `OK` under the prototype.
- I found no contradiction of (11) with another condition or rule other than (2), through RV-64-58. QG7-2 covers the command and the verdict table of `rules/code_craft.md` section 6, subject to RV-64-60.
- `graph_query.py dependents scripts/check_fix_reproduces.py` returns only `tests/test_check_fix_reproduces.py`.
- The `**Next Phase**` line agrees with the section.

**Not measured**: vitest (so the chained link of R7-2 and the first limit in a run); the 18 host commits; doctest identities under the prototype or the proposed fix (the doctest case tried exits 5 under both scripts); a `conftest.py` that renames `item.name`; `pytest-xdist` and `pytest-rerunfailures`; Linux; `check_remediation_chain.py` with QG7-1 committed; the whole test suite.

**Outside the audited diff (clause (a); not counted in the round result, for the main session to route)**: S1, present in `e6155990` and unchanged by (11). `_copy_tests` writes with `target.write_text`, which follows a symlink. With a committed test file that is an absolute symlink, the replay overwrote a file outside the clone with the text of the link target (measured in `$TMPDIR`: the victim then held only its own path). A relative symlink test file gets a false refusal (`WRONG_FAILURE`, setup error), and no limit states it. I grade it S1 (data loss) and not S0: it needs a committed symlink, and the author of one already runs code through the tests. Reproduction: `/private/tmp/claude-501/r17/e/s.py`. Proposed destination: a `KI` entry, or a unit that unlinks the target before the write.

**Checks run**: `python3 scripts/check_task_scope.py --current-sprint` exit `0`; `python3 scripts/check_sprint_refs.py --current-sprint` exit `0`. `round_findings` of `check_task_scope.py`, applied in memory to `task_scope.md` plus a result line with `highest S1; next re-plan with human`, returns no finding. No repository file was edited by this role (`git status --porcelain` shows the two audited files only). Experiments are in `/private/tmp/claude-501/r17`.

**Round result**: opened RV-64-58 S1, RV-64-59 S2, RV-64-60 S3; highest S1; next re-plan with human

The loop stops here (clause (c)): the third consecutive round with an `S0`-`S2`. No round 18 runs before the human decides a re-plan.

On 2026-12-31 the human approved the second re-plan of QG7-1: conditions (11) and (12), the correction of `KI-064-12` included, the extension of chain 2, and to apply it when the audit opens no `S0`-`S2`.

**Human decision**: 2026-12-31; re-plan

## Rule audit — round 18

First round of a new loop, after the human decision of 2026-12-31 on the second re-plan of QG7-1. Diff audited (clause (a)), measured with `git diff HEAD -- docs/sprints/064-core-pipeline` (one file): in `task_scope.md` the section "Remediation — QA Gate 1 round 7" (rows QG7-1 and QG7-2, conditions (11) and (12), the four limits, the layout table, the human decision line). Audited with it: the script and paired test of the prototype `proto_r7`, compared with the repository's. No exclusions.

| Id | State | Proof |
| :--- | :--- | :--- |
| R7-1 | Closed | The two package-configuration layouts pass with the prototype and fail with the present script. The mutant "`--rootdir` back" fails both |
| R7-2 | Closed | The mutant "one hop in a link" fails `test_link_that_reaches_the_main_checkout_in_two_steps_is_refused` |
| R7-3 | Closed in the docstring; `rules/code_craft.md` waits for QG7-2 | The limit is in the docstring; judged against `_place` by reading |
| R7-4 | Closed in the docstring; `rules/code_craft.md` waits for QG7-2 | `_copy_tests` checks out only the files that the ids name |
| R7-5 | Closed | The prototype passes no `--rootdir` |
| KI-064-12 | Closed for the test files | A symlink at the directory, at the file, one level higher (`a/b`) and spelled `Tests` on this file system: the outside file kept its text. The mutant "plain write" fails 3 tests. The same class stays open in the package copy (RV-64-62) |
| RV-64-58 | Closed for the node id; the same defect returns through `name` (RV-64-61) | The two node-id rows pass; the mutant "node id for name" fails both |
| RV-64-59 | Closed | The mutants "file only", "no delimiter" and "exact only" are killed; the no-identity conversion no longer exists |
| RV-64-60 | Closed | The QG7-1 and QG7-2 rows read "both bullets of (11)"; the docstring states them |

| Id | Severity | Finding and proof | Proposed fix |
| :--- | :--- | :--- | :--- |
| RV-64-61 | S1 | (11) builds `<name>` from `node.name`, and a `conftest.py` can assign `item.name` in `pytest_itemcollected`, as it can the node id (RV-64-58). (a) False `OK`: with `item.name = 'a title'` and a file id, the parent's `test_x` fails, the commit has no `test_x`, and `test_z` passes. Prototype: `OK`. Present script: `FAILS_AT_COMMIT` (`tests.test_a > test_x`). (b) Wrong refusal that no limit states: a correct `fix(` with a name id gives `WRONG_FAILURE` ("no failed test of the id") with `item.name` set to `'a title'`, to `item.name + ' [doc]'` or to the docstring. Present script: `OK` in all three. Both are regressions of the prototype, and break condition (2). The sentence "Neither `classname` nor the node id is read" holds, but the name that replaces them is as rewritable. Script: `$TMPDIR/r18/probe/a.py` | Decorate the plugin hook with `@pytest.hookimpl(tryfirst=True)`, so it reads the names before a `conftest.py` hook without `tryfirst` rewrites them. Measured on a copy (`$TMPDIR/r18/fixp`): (a) `FAILS_AT_COMMIT`, (b) `OK` three times. Add the two layouts to the table and the paired file. State as a limit what stays: a hook that renames earlier (another `tryfirst`, or a collector renamed before its items) |
| RV-64-62 | S1 | (12) says "nothing outside the clone is written (`KI-064-12`)", and the script still writes and deletes outside it through a symlink of the parent. Layout: the parent tracks `lib` as an absolute symlink to an outside folder that holds `node_modules`; the `fix(` replaces it with a directory that has `lib/package.json`; the main checkout has `lib/node_modules`. `_place` copies the main checkout's packages through the link into the outside `node_modules`, and the second placement renames that directory into the commit clone, which is then removed. Measured with a simulated vitest: verdict `OK`, and the outside folder holds no file afterwards (before: `node_modules/dep/index.js`, `node_modules/only-outside`). The present script does the same, so this predates the sprint. S1 by data loss, the grade that round 17 gave `KI-064-12`; it needs a committed absolute symlink. Script: `$TMPDIR/r18/probe/b.py` | In `_place`, before the `mkdir`: raise `PackagesError` when `realpath(wt / name)` is not below `realpath(wt)`. Measured on a copy (`$TMPDIR/r18/fix2`): `UNREPLAYED`, "lib/node_modules leads outside the clone", both outside files kept. Add the test, and widen (12) to say which writes it covers |
| RV-64-63 | S2 | (11) says the plugin's directory is "appended to `PYTHONPATH`", and no test holds it. The mutant `env["PYTHONPATH"] = tmp` passes the 23 layout, link and copy tests, and the paired file never names `PYTHONPATH`. With that mutant a host that needs its own `PYTHONPATH` would lose it and get a wrong refusal. This is the family of R7-2 | One test: set `PYTHONPATH` with `monkeypatch` to a folder that the replayed test imports from; verdict `OK` |
| RV-64-64 | S3 | No pytest id spelled `./tests/...` is tested (line 859 of the paired file is a vitest id). The mutant without `os.path.normpath` in `_is_named` passes the same 23 tests, and would refuse such an id | One layout with a `./` id |

**Checked with no finding**
- The paired file of the prototype: `185 passed`. With the present script, 10 of the 21 new tests fail, as stated.
- The layout table has 17 rows, one per entry of `LAYOUTS`; the failures of the present script match its column.
- The nine mutants that the text lists are killed (`mut3.py`). Its entry "RV-59 (4) no identity ok" is stale (`NOTFOUND`) and is not in the text.
- Also killed: the identity built from `config.rootpath` (10 failures), the unresolved clone path (17), and a fallback that accepts a key without `::` (1).
- These give `OK` under both scripts for a correct `fix(`: pytest `subtests`, `unittest` `subTest`, `--doctest-modules`, a `./` id, `--keep-duplicates` with `addopts`.
- With RV-64-61 and RV-64-62 fixed together on `$TMPDIR/r18/fixp`, the 34 selected layout, link and copy tests pass. The whole paired file was not run on it.
- I found no contradiction of (11) or (12) with another condition or rule, other than (2) through RV-64-61.

**Not measured**
- Real vitest, so the "10 cases with vitest 4.1.12", and R7-3 and R7-4 in a run.
- pytest below 7: its `Instance` node is named `()`, and I did not check what the name chain gives for a class method there.
- `pytest-xdist`, `pytest-rerunfailures`, custom collectors with no `pytest.File` in the chain, Linux.
- `check_remediation_chain.py` with QG7-1 committed; the whole test suite of the repository.

**Checks run**: `python3 scripts/check_task_scope.py --current-sprint` exit `0`; `python3 scripts/check_sprint_refs.py --current-sprint` exit `0`. `round_findings` of `check_task_scope.py`, applied in memory to `task_scope.md` plus the result line below, returns no finding. No repository file was edited by this role (`git status --porcelain` shows the audited file only). Experiments are in `$TMPDIR/r18`.

**Round result**: opened RV-64-61 S1, RV-64-62 S1, RV-64-63 S2, RV-64-64 S3; highest S1; next round 19

## Rule audit — round 19

Second round of the loop opened after the human decision of 2026-12-31. Diff audited (clause (a)), measured with `git diff HEAD -- docs/sprints/064-core-pipeline` (one file, `task_scope.md`): in "Remediation — QA Gate 1 round 7", rows QG7-1 and QG7-2, conditions (11) and (12), the limits and the layout table as changed after round 18, and the record of round 18. Audited with it: the script and paired test of `proto_r7`, compared with the repository's. No exclusions.

| Id | State | Proof |
| :--- | :--- | :--- |
| RV-64-61 | Closed | The name is read from the node id, so `item.name` is no longer read. The layouts `conftest-renames-the-tests` (`OK`) and `...-and-test-gone` (`FAILS_AT_COMMIT`) pass. The mutant "no tryfirst" fails both node-id layouts |
| RV-64-62 | Closed for a link in the path of `node_modules`; residuals are RV-64-65 and RV-64-66 | `test_packages_are_not_placed_through_a_symlink_of_the_parent` passes; the mutant "no place guard" fails it |
| RV-64-63 | Closed | `test_pytest_keeps_the_pythonpath_of_the_host` fails under the mutant "PYTHONPATH replaced" |
| RV-64-64 | Closed | The layout `id-with-a-leading-dot` fails under the mutant "no normpath" |

| Id | Severity | Finding and proof | Proposed fix |
| :--- | :--- | :--- | :--- |
| RV-64-65 | S2 | (12) refuses when "the place of a `node_modules` resolves outside the clone", and no test holds the case where the place is itself the link. The mutant `realpath((wt / name).parent)` passes the 27 layout, link and copy tests. With that mutant, and a parent that tracks `lib/node_modules` as a symlink to an outside folder, the verdict is `OK` and the outside folder gains `origin` and `vitest`. The prototype refuses it (`UNREPLAYED`, folder unchanged), so this is a test gap only | One test with that layout: the parent tracks `lib/node_modules` as a symlink to a folder outside; expected `UNREPLAYED` and the folder unchanged |
| RV-64-66 | S2 | (12) says that two writes of the replay "do not follow a symlink that the revision holds". The package copy follows one inside `node_modules`. Input: the parent tracks `node_modules/zz/file` as a symlink to an absent outside path, and the installed packages hold `zz/file`. Output: `cp` creates the file outside the clone, then `_check_links` gives `UNREPLAYED`. Measured through the prototype and with plain `cp -Rc`. On macOS an existing outside file kept its text (`Permission denied`), and a link to a directory gave `Not a directory`, so no overwrite was seen. The repository's script copies the same way | Narrow (12): it covers the test files and the place of each `node_modules`, not the links that the revision tracks inside one. Add that sentence to the limits. No code change |
| RV-64-67 | S3 | (11) says the `tryfirst` hook "reads the name before a hook of a `conftest.py` changes it". A `conftest.py` hook with `wrapper=True` runs before it. With `item._nodeid = 'a title'` in such a hook, a file id whose `test_x` fails on the parent and is absent at the commit gives `OK`. The limit "A hook that renames the tests before the plugin runs" covers the case, but its parenthesis "(another `tryfirst`)" and the docstring's "(``tryfirst``)" name one form only | In (11): "before a plain hook of a `conftest.py`". In the limit: "(`tryfirst`, a wrapper, or an earlier collection hook)". The wrapper form is the one measured |
| RV-64-68 | S3 | The new `RuntimeError` of `_copy_tests` is held by no test: the mutant that ignores the checkout's exit code passes the 27 tests. I found no input that makes the checkout fail after `cat-file -e` succeeds. It is not part of (11) or (12) | Record only |

**Checked with no finding**
- Paired file of the prototype: 190 tests, all pass (my run held 3 temporary tests more, 193 passed). With the repository's script, 11 fail and 179 pass, as the text states. The 26 new tests match the diff of the two paired files.
- `git diff e6155990 HEAD` is empty for the script and the paired test, so the column "Script of `e6155990`" is the repository's script.
- The layout table has 20 rows, one per entry of `LAYOUTS`.
- The 13 mutants that the text lists are killed. I re-ran `mut3.py` on the current prototype, because its script is one minute newer than `mut3.txt`.
- Dropping `::` or `[` from `_is_named` each fails one test.
- Source side of the second package placement: a refused id stops the ids of its commit (`_first_refused`), so the move does not go through a parent symlink. Two JS ids with the `lib` link left the outside folder unchanged.
- A failed checkout ends in the fault boundary of `main` (exit `2`), by reading.
- `ruff check` passes on both prototype files; no function of either exceeds 50 lines by a line count that skips blanks, comments and docstrings.
- I found no contradiction of (11) or (12) with another condition or rule, beyond the findings above.

**Not measured**
- Real vitest, so the "10 cases with vitest 4.1.12", and R7-3 and R7-4 in a run.
- pytest below 7, `pytest-xdist` (not installed in `venv_skillopt`), `pytest-rerunfailures`.
- Linux, and GNU `cp` through a tracked symlink inside `node_modules`.
- `make quality-audit`, `check_remediation_chain.py` with QG7-1 committed, and the whole test suite of the repository.

**Checks run**: `python3 scripts/check_task_scope.py --current-sprint` exit `0`; `python3 scripts/check_sprint_refs.py --current-sprint` exit `0`. `round_findings` of `check_task_scope.py`, applied in memory to `task_scope.md` plus a round 19 section with the result line below, returns no finding. No repository file was edited by this role (`git status --porcelain` shows the audited file only). Experiments are in `$TMPDIR/r19` and `$TMPDIR/mut3`.

**Round result**: opened RV-64-65 S2, RV-64-66 S2, RV-64-67 S3, RV-64-68 S3; highest S2; next round 20

RV-64-66 was closed by code, not by a narrower (12): the replay refuses such a link before it copies.

## Rule audit — round 20

Third round of the loop opened after the human decision of 2026-12-31. Diff audited (clause (a)), measured with `git diff HEAD -- docs/sprints/064-core-pipeline` (one file, `task_scope.md`): in "Remediation — QA Gate 1 round 7", conditions (11) and (12), the limits, the layout table, the measurements and rows QG7-1 and QG7-2 as changed after round 19, the record of round 19 and the sentence that follows it. Audited with it: the script and paired test of `proto_r7`, compared with the repository's. No exclusions.

| Id | State | Proof |
| :--- | :--- | :--- |
| RV-64-65 | Closed | The mutant `(place.parent, *_symlinks(place))` fails the `[lib]` and `[lib/node_modules]` cases of `test_packages_are_not_placed_through_a_symlink_of_the_parent`. `no place guard` fails all 3 cases (`mut3.txt`) |
| RV-64-66 | Closed by code | The `[lib/node_modules/origin]` case passes; the mutant "no inner links" fails it (`mut3.txt`) |
| RV-64-67 | Closed | (11) says "a plain hook of a `conftest.py`" and the limit names the three forms. The docstring says "a hook that runs before the plugin (``tryfirst``, a wrapper)", which covers the third form by its general words |
| RV-64-68 | Recorded only, unchanged | The mutant that ignores the checkout's exit code passes 27 selected tests (layout, symlink and packages) |

| Id | Severity | Finding and proof | Proposed fix |
| :--- | :--- | :--- | :--- |
| RV-64-69 | S2 | (11) says "The id names the tests of its file", and no test holds it for an id with no name. Mutant: in `_is_named`, `return reported.startswith(wanted)` under `if not name` replaced by `return True`. The whole paired file passes with it (`192 passed`). With the mutant, this input gives `OK`: `addopts` adds a folder, the id is `tests/test_a.py`, `test_a` passes on the parent and `tests/test_b.py` fails there. Expected `WRONG_FAILURE`; that is a false OK. The row "addopts adds a folder; the test of the id passes on the parent, where a test of another file fails" uses a name id (`tests/test_a.py::test_x`), and so does the longer-name row. The code is right; this is a test gap (same family as R7-2, RV-64-63, RV-64-65). The text was present in round 19, which did not try this mutant | One `LAYOUTS` entry: `({**ADDS, "tests/test_b.py": FAILING.format("y")}, {"tests/test_a.py": PASSING}, "tests/test_a.py", "WRONG_FAILURE")`, with its table row. Measured: passes on the prototype, fails under the mutant, and the repository's script gives `OK`. The counts become 193 tests, 29 new, 14 failing with the script of `e6155990` |
| RV-64-70 | S3 | The refusal of (12) for packages is in neither document that the sprint delivers. The QG7-1 row asks the docstring for "both bullets of (11)" and the four limits; QG7-2 asks `rules/code_craft.md` section 6 for the same; neither names (12). The finished docstring lists the causes of `UNREPLAYED` ("a link of the copy leads into the main checkout, or outside the clone to a path with no ``node_modules`` in it") and not this one. Input: a tracked `node_modules/zz` that links to an outside `.../node_modules/zz`. That sentence reads as accepting it; the prototype answers `UNREPLAYED`, "node_modules/zz leads outside the clone". S3 and not S2: the reason is printed, and the repository's script also answers `UNREPLAYED` for this input (`Directory not empty` at the second placement), so I traced no lost `OK` to it. Same grade as RV-64-60 | One clause in the docstring ("the place of a `node_modules`, or a link that the revision tracks in one, leads outside the clone"), and "(12)" in the QG7-1 and QG7-2 rows |
| RV-64-71 | S3 | The first sentence of (12) says that the two writes "do not follow a symlink that the revision holds". The package copy follows one that stays inside the clone. Measured with the commands of `COPY_COMMANDS`: `cp -Rc` onto a dangling link `dst/f -> calc` creates `dst/calc` with the installed text, and `cp -R` also writes through a link to an existing file. The second bullet is exact (outside the clone); only the lead sentence is too wide | "Two writes of the replay into a clone do not leave it through a symlink that the revision holds" |
| RV-64-72 | S3 | (12) covers "a symlink that the revision tracks in one"; the only tracked link tested inside a `node_modules` points to an absent file. The mutant that skips links to directories in `_check_place` passes the 32 selected tests. I saw no write outside the clone from it: `cp` replaced a directory link when the source entry was a link | Record only |

**Checked with no finding**
- `_check_place` against a correct fix: it refuses a tracked link that leads outside the clone, as (12) states. Where the revision tracks an entry in a `node_modules`, the repository's script already gave `UNREPLAYED` in the case I ran (RV-64-70). I did not run the case where the `fix(` removes such a link from tracking.
- The check on the move to the second clone is held by no test (the mutant that checks only before a copy passes the 32 tests). By reading, I found no input where it prevents an outside write: a tracked entry at the place makes the rename fail first. No finding.
- Paired file of the prototype: `192 passed`. With the repository's script: `13 failed, 179 passed`. Both as the text states, and 192 minus 164 is 28.
- `git log` over `8016fcb5..HEAD` gives 21 `fix(` commits; I replayed all 21 with the prototype: exit `0` each, all `OK`.
- `host_p.txt` holds 18 `OK` lines and is newer than the prototype script.
- The layout table has 20 rows, one per entry of `LAYOUTS`.
- Mutants "check on the root `node_modules` only" (3 failures) is killed. "`error` also reproduces" survives but is equivalent: a setup error returns before that line is used. "Plugin directory first in `PYTHONPATH`" survives and matters only for a host module named `fix_replay_id`.
- `addopts = --rootdir=other` with a name id and a file id gives `OK` with both scripts.
- `ruff check --config ruff.toml` passes on both prototype files.
- The record of round 19 and the sentence after it match the code.
- I found no contradiction of (11) or (12) with another condition or rule, beyond the findings above.

**Not measured**
- Real vitest, so the "10 cases with vitest 4.1.12", and R7-3 and R7-4 in a run.
- That the host's `git status` does not change: `host_p.py` does not record it. I did not replay the host's commits again.
- pytest below 7, `pytest-xdist`, `pytest-rerunfailures`, Linux and GNU `cp`.
- `make quality-audit`, `check_remediation_chain.py` with QG7-1 committed, and the whole test suite of the repository.

**Checks run**: `python3 scripts/check_task_scope.py --current-sprint` exit `0`; `python3 scripts/check_sprint_refs.py --current-sprint` exit `0`. `round_findings` of `check_task_scope.py`, applied in memory to `task_scope.md` plus a round 20 section with the result line below, returns no finding. No repository file was edited by this role (`git status --porcelain` shows the audited file only). Experiments are in `$TMPDIR/r20`.

**Round result**: opened RV-64-69 S2, RV-64-70 S3, RV-64-71 S3, RV-64-72 S3; highest S2; next re-plan with human

The loop stops here (clause (c)): the third consecutive round with an `S0`-`S2`. No round 21 runs before the human decides a re-plan.

On 2026-12-31 the human approved the third re-plan of QG7-1, after seeing the corrections of RV-64-69 to RV-64-71: one more round, and to apply the correction when it opens no `S0`-`S2`. RV-64-68 and RV-64-72 stay as records.

**Human decision**: 2026-12-31; re-plan

## Rule audit — round 21

First round of the loop opened after the human decision of 2026-12-31 (third re-plan). Diff audited (clause (a)), measured with `git diff HEAD -- docs/sprints/064-core-pipeline` (one file, `task_scope.md`): in "Remediation — QA Gate 1 round 7", rows QG7-1 and QG7-2, conditions (11) and (12), the limits, the layout table and the measurements, the record of round 20 and the human decision line. Audited with it: the script and paired test of `proto_r7`, compared with the repository's. No exclusions.

| Id | State | Proof |
| :--- | :--- | :--- |
| RV-64-69 | Closed | The layout `another-file-fails-and-the-id-has-no-name` fails under the mutant "file id names all" (`mut3.txt`) and under a narrower one of this round, the prefix cut to the folder of the file (1 failed, 29 passed of the selected tests). It fails with the repository's script (`OK` instead of `WRONG_FAILURE`). The table has its row |
| RV-64-70 | Closed | The docstring reads "when the place of a ``node_modules``, or a link that the revision tracks in one, leads outside the clone"; the QG7-1 and QG7-2 rows read "the refusal of (12)" |
| RV-64-71 | Closed | The lead sentence of (12) reads "do not leave it through a symlink that the revision holds" |

RV-64-68 and RV-64-72 stay as records, unchanged.

| Id | Severity | Finding and proof | Proposed fix |
| :--- | :--- | :--- | :--- |
| RV-64-73 | S2 | (11) says "only a `failure` of a test that the id names reproduces", and no test holds "only a failure" for a named test that is skipped on the parent. Mutant: `"failure" in found` replaced by `("failure" in found or "skipped" in found)`. The whole paired file passes with it (`193 passed`); the mutant `found != {"passed"}` also passes (`193 passed`). Input: `addopts = tests`, `tests/test_b.py` fails on the parent, the id `tests/test_a.py::test_x` calls `pytest.skip` on the parent and passes at the commit. Prototype: `WRONG_FAILURE`. Skip mutant: `OK`, a false OK. Repository script: `OK`. The code is right; this is a test gap, same family as RV-64-65 and RV-64-69 | One `LAYOUTS` entry: `({**ADDS, "tests/test_b.py": FAILING.format("y")}, {"tests/test_a.py": SKIP}, "tests/test_a.py::test_x", "WRONG_FAILURE")`, where `SKIP` skips when `calc.add(2, 3) != 5`, with its table row. The verdicts above are measured with `demo.py`; the entry was not added to the paired file. Expected counts: 194 tests, 30 new, 15 failing with the script of `e6155990` |
| RV-64-74 | S2 | (12) says "nothing is written there", and no test holds that `_check_place` runs before the `mkdir` when the link is higher than the parent of `node_modules`. Mutant: swap the two lines of `_place`. The whole paired file passes (`193 passed`), because in the `[lib]` case the parent is the link itself and `mkdir` does nothing. Input: clone with `a -> <outside>`, place `a/b/node_modules`. Prototype: refused, outside folder empty. Mutant: refused, and `<outside>/b` was created. The code is right; this is a test gap. The effect is one or more empty directories, and the layout is contrived; S2 by the table ("edge case without a test"), since unlike RV-64-72 a write outside the clone is observed | One more case of `test_packages_are_not_placed_through_a_symlink_of_the_parent` with the link two levels above the place (parent tracks `a` as a link, the `fix(` has `a/b/package.json`), asserting the outside folder is unchanged. Measured by a direct call of `_place` (`mk.py`), not as a paired test. The human may prefer to record it, as RV-64-72; the round result is S2 either way because of RV-64-73 |

**Checked with no finding**
- The logic of the script equals the prototype copy of round 20: same AST with docstrings removed (`ast_cmp.py`).
- Paired file of the prototype: `193 passed`. With the repository's script: `14 failed, 179 passed`. 193 minus 164 is 29. All as the text states.
- The layout table has 21 rows and `LAYOUTS` has 21 entries. The 8 rows where the two columns differ show the stated verdict with the repository's script.
- The mutants that the text lists are killed in `mut3.txt`.
- Also killed in this round: the path of the node id as `<file>` (10 failed), the last `::` segment as `<name>` (10), `trylast` in place of `tryfirst` (2), a place check that looks only at links (1).
- `cp -Rc` and `cp -R` refuse to copy a directory over a tracked link to a directory (`x -> ../other`, with `other/f` linking outside): "Not a directory", nothing written outside. So the two-step shape gives no outside write on macOS.
- `git log 8016fcb5..HEAD` holds 21 `fix(` commits.
- `ruff check --config ruff.toml` passes on both prototype files.
- I found no false OK in the code, and no wrong refusal that no limit states, in the inputs above.
- I found no contradiction of (11) or (12) with another condition or rule.

**Not measured**
- Real vitest, so the "10 cases with vitest 4.1.12", and R7-3 and R7-4 in a run.
- The replay of the host's 18 commits and of this sprint's 21: not run again. `host_p.txt` holds 18 `OK` lines, and the script logic has not changed since round 20. That the host's `git status` does not change rests on the main session's comparison.
- pytest below 7, `pytest-xdist`, `pytest-rerunfailures`, Linux and GNU `cp`.
- `make quality-audit`, `check_remediation_chain.py` with QG7-1 committed, and the whole test suite of the repository.

**Checks run**: `python3 scripts/check_task_scope.py --current-sprint` exit `0`; `python3 scripts/check_sprint_refs.py --current-sprint` exit `0` (both run with `venv_skillopt/bin/python`). `round_findings` of `check_task_scope.py`, applied in memory to `task_scope.md` plus a round 21 section with the result line below, returns no finding. No repository file was edited by this role (`git status --porcelain` shows the audited file only). Experiments are in `$TMPDIR/r21`.

**Round result**: opened RV-64-73 S2, RV-64-74 S2; highest S2; next round 22

After this round the main session ran the generator of mutants that the measurements describe. From its survivors it added two tests, which also close RV-64-68, made one assertion exact and removed a `mkdir` of `_place` that no layout needs: the parent of each `node_modules` holds a `package.json` at the `fix(` commit, and the first placement creates it at the parent.

## Rule audit — round 22

Second round of the loop opened after the human decision of 2026-12-31 (third re-plan). Diff audited (clause (a)), measured with `git diff HEAD -- docs/sprints/064-core-pipeline` (one file, `task_scope.md`): in "Remediation — QA Gate 1 round 7", conditions (11) and (12), the limits, the layout table, the measurements and rows QG7-1 and QG7-2 as changed after round 21, the record of round 21 and the paragraph after it. Audited with it: the script and paired test of `proto_r7`, compared with the repository's. No exclusions.

| Id | State | Proof |
| :--- | :--- | :--- |
| RV-64-73 | Closed | The layout `another-file-fails-and-the-test-is-skipped` fails under `("failure" in found or "skipped" in found)` and under `found != {"passed"}` (1 failed, 31 passed of the selected tests, each). It fails with the repository's script. The table has its row |
| RV-64-74 | Closed | `_place` has no `mkdir`, and the case `[lib-lib/b/node_modules]` puts the link two levels above the place. With the `mkdir` put back before `_check_place`, that case fails. With the check moved after the copy, the 4 cases fail |
| RV-64-68 | Closed | `test_only_the_named_test_file_is_copied` fails when the exit code of the checkout is ignored, and when `--literal-pathspecs` is removed |

The removal of the `mkdir` is safe in the orders that the code allows. The only caller of `install` is `replay_vitest`, and `judge_vitest` runs the parent first, so the first placement goes into the parent clone, where `_copy_packages` creates the missing directories (`target.mkdir(parents=True)`). They stay after the move to the commit clone, which has them from git. Measured with the simulated vitest: a package that the `fix(` adds (`pkg` and `deep/er/pkg`), two ids, with and without a pytest id first, and a parent that tracks the package's parent as a symlink inside the clone: 5 of 5 `OK`.

| Id | Severity | Finding and proof | Proposed fix |
| :--- | :--- | :--- | :--- |
| RV-64-75 | S3 | The measurements class the 18 survivors, and two do not fit the words "an option of `subprocess` or git whose default is the same or that only sets output". One is `-q` of pytest, not of `subprocess` or git. One is `--` of `git checkout`: without it, `git checkout --quiet HEAD -x.py` exits 129, "unknown switch", and with it exits 0. An id whose path begins with `-` would also be read as an option by the test runner, so I traced no verdict that changes | Record only |
| RV-64-76 | S3 | The paragraph after round 21 says "the parent of each `node_modules` holds a `package.json` at the `fix(` commit". `package_dirs` always includes the root (`{".", *manifests}`), with or without a `package.json`. The conclusion holds, because the parent of the root `node_modules` is the clone itself | Record only |

**Checked with no finding**
- Paired file of the prototype: 197 tests collected, all pass. With the repository's script, 17 fail and 180 pass. 197 minus 164 is 33. All as the text states.
- `LAYOUTS` has 22 entries and the table has 22 rows.
- The 10 cases with real vitest 4.1.12, run again on the present script (copy of `e2e_p.py` and `vt` under `$TMPDIR/r22e`): 10 of 10 `PASS`.
- `sprint_p.txt`: 21 commits, exit `0`, all `OK`. `host_p.txt`: 18 `OK` lines. Both are newer than the prototype script.
- The generator of `auto.py` gives 190 mutants, and `auto2.txt` holds 18 survivors, so 172 killed. I regenerated the 18 and read each one; apart from RV-64-75 they fit the classes of the text.
- The mutant that checks the place only before a copy still survives the 32 selected tests, as noted in round 20; no finding.
- The script logic that changed since round 21 is the removed `mkdir`. I found no false OK and no unstated wrong refusal from it.
- `ruff check --config ruff.toml` passes on both prototype files.
- I found no contradiction of (11) or (12) with another condition or rule. RV-64-68 was to stay as a record; closing it with a test contradicts nothing.

**Not measured**
- The full generator run: not repeated, and no sample of its killed mutants was run again.
- R7-3 and R7-4 in a run with real vitest.
- The replay of the 18 host commits and of the 21 sprint commits: not run again. That the host's `git status` does not change rests on the main session.
- pytest below 7, `pytest-xdist`, `pytest-rerunfailures`, Linux and GNU `cp`.
- `make quality-audit`, `check_remediation_chain.py` with QG7-1 committed, and the whole test suite of the repository.

**Checks run**: `python3 scripts/check_task_scope.py --current-sprint` exit `0`; `python3 scripts/check_sprint_refs.py --current-sprint` exit `0` (both with `venv_skillopt/bin/python`). `round_findings` of `check_task_scope.py`, applied in memory to `task_scope.md` plus a round 22 section with the result line below, returns no finding. No repository file was edited by this role (`git status --porcelain` shows the audited file only). Experiments are in `$TMPDIR/r22a`, `$TMPDIR/r22e` and `$TMPDIR/r22g`.

**Round result**: opened RV-64-75 S3, RV-64-76 S3; highest S3; next human approval

The human approved on 2026-12-31, before this round, to apply the correction when it opens no `S0`-`S2`. RV-64-75 and RV-64-76 are carried to Phase 7 as `RECORD`, as the round proposes; the human is told so.

**Human decision**: 2026-12-31; approval

After the approval, the replay of the QG7-1 commit (`c41ed9f8`, local) gave `FAILS_AT_COMMIT`: a replay that runs inside another one inherits its `PYTHONPATH`, and loaded the plugin of the outer replay, because its own directory came last. The directory now comes first, `test_pytest_keeps_the_pythonpath_of_the_host` holds it, and the commit is amended before anything is pushed. (11) changes in that one place, so round 23 audits it. With the extended test, 18 of the 33 new tests fail with the script of `e6155990` (RV-64-77).

## Rule audit — round 23

First round of the loop opened after the human decision of 2026-12-31 (approval). Diff audited (clause (a)), measured with `git diff HEAD` (three files): in `task_scope.md`, the changed clause of condition (11) and the paragraph after the round 22 human decision; in `scripts/check_fix_reproduces.py`, the `PYTHONPATH` order and its comment; in `tests/test_check_fix_reproduces.py`, `test_pytest_keeps_the_pythonpath_of_the_host`. No exclusions.

| Id | Severity | Finding and proof | Proposed fix |
| :--- | :--- | :--- | :--- |
| RV-64-77 | S3 | The measurement paragraph of "Correction of the re-plan (QG7-1)" says "17 of the 33 fail with the script of `e6155990`". With the paired file as amended, 18 fail and 179 pass (197 in total). The extra one is the extended test: it now reads `cfr.ID_PROPERTY`, which that script lacks (`AttributeError`, line 1396). The sentence names the prototype and is dated 2026-12-31, so it stays true of what it measured. It no longer reproduces from the repository (`RA-14`), and the new paragraph does not say so | Add to the new paragraph: "With the extended test, 18 of the 33 fail with the script of `e6155990`." Or record only |

**Checked with no finding**
- The cause is fixed. `scripts/check_fix_reproduces.py --range HEAD^..HEAD` on `c41ed9f8` gives `FAILS_AT_COMMIT` (exit `2`), on `...[package-config-read-by-the-test]`. On the amended form (disposable clone, `82763af6`) it gives `OK`, 11 test ids, 0 violations, exit `0`. So the first two statements of the paragraph hold.
- The test holds the change. With the old order it fails (`WRONG_FAILURE`). With the host's `PYTHONPATH` replaced instead of kept it also fails (`FAILS_AT_COMMIT`).
- Paired file of the amended form: 197 passed, exit `0`.
- Directory first: it holds only `fix_replay_id.py` and `report.xml`, so the only module it can shadow is `fix_replay_id`. A test that reads the first entry of `PYTHONPATH` now sees the replay's directory when the host sets the variable. The stated limit ("tests see the plugin: one more entry") covers that the variable changes, and I constructed no false `OK` from it.
- `python -m` puts the working directory before `PYTHONPATH` (probe: a `fix_replay_id.py` in the working directory wins over both entries). A revision that tracks such a file at its root would shadow the plugin. The old order behaved the same, so this diff does not change it, and the text claims "first in `PYTHONPATH`", not first on `sys.path`.
- The changed clause of (11) and the script comment say what the code does. I found no contradiction with another condition, limit or docstring sentence.
- "The commit is amended before anything is pushed": `git branch -r --contains c41ed9f8` prints nothing. The prohibition on amending a landed unit commit (`workflows/pipeline_workflow.md`, Phase 6) sits in the parallel-batch steps, which apply to a `task_scope.md` with a `Depends on` column. This one has none (line 15), and row QG7-1 is still `⏳`. After the amend, the SHA `c41ed9f8` in the paragraph is no longer on the branch; the text calls it local.
- `ruff check --config ruff.toml` passes on both code files.

**Not measured**
- The mutant generator (172 of 190 killed): not run again on the new line.
- Real vitest, and the replay of the 18 host commits and of the other sprint commits.
- pytest below 7, `pytest-xdist`, `pytest-rerunfailures`, Linux.
- `make quality-audit`, `check_remediation_chain.py` on the amended commit, and the whole test suite of the repository.

**Checks run**: `python3 scripts/check_task_scope.py --current-sprint` exit `0`; `python3 scripts/check_sprint_refs.py --current-sprint` exit `0` (both with `venv_skillopt/bin/python`). `round_findings` of `check_task_scope.py`, applied in memory to `task_scope.md` plus a round 23 section with the result line below, returns no finding. No repository file was edited by this role (`git status --porcelain` shows the three audited files only). Experiments are in `$TMPDIR/r23` (`/tmp/claude-501/r23`).

**Round result**: opened RV-64-77 S3; highest S3; next human approval

On 2027-01-01 the human approved to amend `c41ed9f8` with this change (now `eebda901`) and to apply RV-64-77.

**Human decision**: 2027-01-01; approval

## Remediation — QA Gate 1 round 8 and Tester Gate 2 round 3 (Wave 3, both verdict `RECORD`)

On 2027-01-01 the human chose to add the missing tests before Wave 4. Tests only: no script changes.

| ID | Subject | Change | Committer | Status |
| :--- | :--- | :--- | :--- | :--- |
| QG8-1 | `tests/test_check_fix_reproduces.py` | R8-1, T3-1 to T3-3 and two gaps that the main session found with generated mutants, one test or case per row of the table below | main session | ✅ `1675a2c9` |

| Gap | Input | Verdict that the test requires | Mutant that the test kills |
| :--- | :--- | :--- | :--- |
| T3-1 | The run of a file id ends with exit 3 at the commit | `FAILS_AT_COMMIT` | `_judge_commit` refuses exit 1 only |
| R8-1 | `--keep-duplicates` runs one test twice, and its fixture raises in one of the two runs on the parent, the first or the second | `WRONG_FAILURE` | `run_pytest` keeps only the last, or only the first, result of equal ids |
| T3-2 | A later commit removes the `package.json` of the package that holds vitest | `OK` | `package_dirs` lists `HEAD` |
| T3-3 | The `package.json` of vitest is `{`, `[]` or `{"bin": "x.mjs"}` | `UNREPLAYED`, with the reason | `vitest_entry` without `ValueError`, without `TypeError` |
| T3-3 | `ancestorTitles` of a vitest report holds a number | Report not readable: `WRONG_FAILURE` on the parent, `FAILS_AT_COMMIT` at the commit | `_vitest_case` without the type check of the ancestors |
| Generated | The directory of vitest has no `package.json` | `UNREPLAYED`, with the reason | `vitest_entry` without `OSError` |
| Generated | `GIT_INDEX_FILE` is set where the script runs | vitest runs without it, on both sides | `run_vitest` without `env` |

Measured on 2027-01-01 on a copy, with the script of `eebda901`: the new tests and cases pass, and each mutant fails only the cases of its row. The paired file has 208 tests.

## Rule audit — round 24

First round of the loop opened after the human decision of 2027-01-01 (approval). Diff audited (clause (a)), measured with `git diff HEAD` (two files): in `task_scope.md`, the section "Remediation — QA Gate 1 round 8 and Tester Gate 2 round 3" (unit QG8-1); in `tests/test_check_fix_reproduces.py`, its finished code. No exclusions.

| Id | Severity | Finding and proof | Proposed fix |
| :--- | :--- | :--- | :--- |
| RV-64-78 | S3 | The R8-1 case holds one direction of the join of equal ids. The mutant that keeps the first result (`cases.setdefault(key, found)` in place of `.setdefault(key, set()).update(found)`) passes all 207 tests. Input: the R8-1 layout with `len(RUNS) == 2` in place of `== 1`, so the first run on the parent fails by assertion and the second has a setup error. Script: `WRONG_FAILURE tests/test_a.py: 1 test(s) hit a setup error`; mutant: `OK`. The code is right, and row R8-1 is true: its mutant keeps the last result | Add that input as a third case of `test_pytest_run_that_is_not_clean_is_refused`, write "keeps the first or the last result" in the R8-1 row, and write 208 tests. Or record only |
| RV-64-79 | S3 | The docstring of `test_vitest_runs_without_the_stripped_variables` says "A variable of the caller, for example one of git, does not reach the tests". This is false: `_env()` copies `os.environ` and removes only the four names of `STRIPPED_ENV` (`scripts/check_fix_reproduces.py:161`), so every other variable reaches the tests. The test reads only `GIT_INDEX_FILE` | Write "`GIT_INDEX_FILE`, one of `STRIPPED_ENV`, does not reach vitest." |

**Checked with no finding**
- Paired file: 207 tests, all pass with the script of the tree, which is that of `eebda901`. The scratchpad copy `proto_r7` holds the same script and test file (`cmp`).
- Each row's mutant, run on the whole paired file, fails only the cases of its row:

| Mutant | Failed, of 207 | Cases |
| :--- | :--- | :--- |
| `_judge_commit` refuses exit 1 only | 1 | `another-exit-code-at-the-commit` |
| `run_pytest` keeps the last result | 1 | `one-test-run-twice` |
| `package_dirs` lists `HEAD` | 1 | `test_packages_are_those_of_the_judged_commit` |
| `vitest_entry` without `ValueError` | 1 | `[{]` |
| `vitest_entry` without `TypeError` | 2 | `[[]]`, `[{"bin": "x.mjs"}]` |
| `vitest_entry` without `OSError` | 1 | `[None]` |
| `_vitest_case` without the type check of the ancestors | 2 | `ancestor-not-a-string`, both sides |
| `run_vitest` without `env` | 1 | `test_vitest_runs_without_the_stripped_variables` |

- No false reason for passing found. The failure output under four mutants shows the expected cause: `OK` instead of `FAILS_AT_COMMIT` (T3-1), `OK` instead of `WRONG_FAILURE` (R8-1), `UNREPLAYED ... no vitest in the node_modules` (T3-2), and `[True, True] == [False, False]` (environment).
- The unit covers R8-1 and T3-1 to T3-3 as the findings of `SPRINT_LOG.md` state them, including both inputs of T3-3.
- "Tests only: no script changes": `git diff HEAD` holds no script.
- One subject (the test file), one unit. A tests-only change is not a `fix(`, so `rules/code_craft.md` section 6 asks no `Repro:` trailer. The unit row names no commit type.
- `ruff check --config ruff.toml` passes on the test file; `scripts/quality_audit.py .` reports 0 violations (it skips `.env`, refused by the OS). The four new or changed test functions are 6 to 15 lines long.

**Not measured**
- The mutant generator that produced the two "Generated" gaps: not run, so their origin rests on the main session.
- Mutants outside the table above, except the keep-first one.
- A mutant that removes only `GIT_INDEX_FILE` from the environment of vitest (it passes by reading the assertion; the other three names of `STRIPPED_ENV` have no vitest test).
- Real vitest, and the replay of host or sprint commits.
- pytest below 7, `pytest-xdist`, `pytest-rerunfailures`, Linux.
- The whole test suite of the repository.

**Checks run**: `python3 scripts/check_task_scope.py --current-sprint` exit `0`; `python3 scripts/check_sprint_refs.py --current-sprint` exit `0` (both with `venv_skillopt/bin/python`). `round_findings` of `check_task_scope.py`, applied in memory to `task_scope.md` plus a round 24 section with the result line below, returns no finding. No repository file was edited by this role (`git status --porcelain` shows the two audited files only). Experiments are in `$TMPDIR/r24` (`/tmp/claude-501/r24`).

**Round result**: opened RV-64-78 S3, RV-64-79 S3; highest S3; next human approval

The human ordered on 2027-01-01, before this round, to add the missing tests and to go on with Wave 4 after them. The main session applied RV-64-78 and RV-64-79, which are a missing test and a docstring of that order.

**Human decision**: 2027-01-01; approval

## Remediation — QA Gate 1 round 9 (Wave 4, verdict `REJECTED`, `charter`)

R9-1 needs no commit: the main session ran `venv_skillopt/bin/python -I scripts/graph_update.py`
(exit `0`), and `python3 scripts/graph_battery.py` exits `0`. R9-2 is recorded only. The two units
below correct one phrase each; no script changes.

| ID | Subject | Change | Committer | Status |
| :--- | :--- | :--- | :--- | :--- |
| QG9-1 | `workflows/start_workflow.md` | R9-3: step `read_graph` says "run the `graph_update.py` command with `--force`" in place of "run the same command with `--force`" | main session | ✅ `1b33f11a` |
| QG9-2 | `docs/audits/UPSTREAM_FINDINGS_FROM_HOSTS.md` | R9-4: the row of the Sprint 066 intake says "the commits of Sprint 064 in this section are not in a release", without "other than `1f4e0ad9`"; RV-64-80: it states that `5ff477b0` is of Sprint 063 | main session | ✅ `7fbde4b9` |

## Rule audit — round 25

First round of the loop opened after the human decision of 2027-01-01 (approval). Diff audited (clause (a)): commit `a50f5534`, measured with `git show a50f5534` (in `task_scope.md`, the section "Remediation — QA Gate 1 round 9" with units QG9-1 and QG9-2; in `SPRINT_LOG.md`, the record of QA Gate 1 round 9), and `git diff HEAD` (two files, one line each: `workflows/start_workflow.md`, `docs/audits/UPSTREAM_FINDINGS_FROM_HOSTS.md`), the finished text of both units. No exclusions.

| Id | Severity | Finding and proof | Proposed fix |
| :--- | :--- | :--- | :--- |
| RV-64-80 | S3 | The sentence that QG9-2 corrects keeps the defect of R9-4 in its other clause: "the `Fixed in` commits of Sprint 066 shipped in `v4.47.0`, except `5ff477b0`, which shipped in `v4.46.0`". It reads as if `5ff477b0` were a commit of Sprint 066. `git log -1 --format=%s 5ff477b0` ends `#063`; `git tag --contains 5ff477b0` gives `v4.46.0` first. It is the `Fixed in` cell of row `S116-M5` of that section | Write "the `Fixed in` commits of Sprint 066 in this section shipped in `v4.47.0`; `5ff477b0`, of Sprint 063, shipped in `v4.46.0`". Or record only |
| RV-64-81 | S3 | The `QA Gate 1 \| 9` note row for `check_fix_reproduces.py` records exit `0` as "run by the gate". R-4 (`rules/qa_and_testing.md:71`) requires the remediator to run each command of the gate before re-sending and to record its exit code. `check_gate_log.py --current-sprint` exits `0` with that row, so the instrument accepts it without that run. The round 9 notes also hold no row for the paired tests, ruff, `quality_audit.py` or `verify_references.py`, which the round 9 gate row names. The round is not re-sent yet, so the rule can still be met. The three `QA Gate 1 \| 8` rows state openly that R-4 was not met before round 9 | Before round 10 is dispatched, the main session runs each gate command, adds the missing rows and removes "run by the gate" from the row it then ran itself |

**Checked with no finding**
- Coverage: R9-1 is closed without a commit (`python3 scripts/graph_battery.py` exits `0`, "14 cases equal the AST"; `graphify-out/` is git-ignored by `.gitignore:86`; `graph_query.py dependents scripts/session_state.py` now lists `scripts/session_start.py`). R9-2 is record only. QG9-1 covers R9-3 and QG9-2 covers R9-4. Both units hold the text that their rows describe.
- R9-3 is true: `graph_query.py dependents scripts/session_state.py --force` exits `2` with `unrecognized arguments: --force`. `graph_update.py` declares `--force`. The new phrase "run the `graph_update.py` command with `--force`" points to one command, which the same cell gives in its host form and its nucleus form. `rules/graphify.md:48` agrees.
- R9-4 and the new text of QG9-2 are true: `1f4e0ad9` is `#066` and is in `v4.47.0`. The 12 commits of Sprint 064 that the section of the Sprint 066 intake cites (`360a0ebc`, `962a6842`, `ca16cc20`, `e6155990`, `eebda901`, `7a2e98a0`, `bb271ecf`, `57089b03`, `a0912452`, `a59b44b3`, `90ceb9be`, `eb0dcbab`) are not in `git rev-list v4.47.0`.
- R9-2 is true on its measurable parts: `git log` gives `c20732d0` at 12:05:25 and `32d6969f` at 12:05:27, and the installer test rule of Phase 6 says "after the commit of each unit".
- The record: `git log --format=%s 8016fcb5..3719a03e` holds 22 `fix(` commits, and there is none after `3719a03e`. `check_remediation_chain.py --range 8016fcb5..HEAD` exits `2` with two chains. The `Next Phase` line agrees with the tree. The done-criterion of the commit subject holds (`check_gate_log.py --current-sprint` exit `0`).
- `agents.md` section 1: each unit row names its file, its change and the two phrases. English only. One subject per unit. Neither unit is a `fix(` of code, so no `Repro:` trailer is due.

**Outside the audited diff (not counted in the result, clause (a))**
- The condition that precedes the corrected phrase in `workflows/start_workflow.md:26` does not work as written (estimate S2, misleading text). It says that if `graphify-out/.graphify_root` holds something other than this checkout's root, "the graph was built elsewhere". In this checkout the file holds `.`, because `graph_update.py` passes `Path(".")` and `_graphify_root_marker_value` in the installed `graphify/watch.py` keeps a relative value. A literal reader takes `.` as different from the root and forces a rebuild each time; a reader who resolves `.` can never detect a copied graph. The text dates from Sprint 043 (`git log -S'graphify_root'`, `7bf67318`). The scale gives an out-of-scope S2 a `KI` entry with its destination, or a discard by the human.

**Not measured**
- The gate results of round 9: 22 `OK` of `check_fix_reproduces.py`, the 12 mutants of the title, the paired tests, ruff, `quality_audit.py`, and the run of the battery in a clone.
- The claim that the main session ran `tests/test_installer.sh` once, after `32d6969f`; the 4942 passed of the note rows.
- The state of the graph before the rebuild (R9-1).
- A host run of `read_graph`.
- The whole test suite.

**Checks run**: `python3 scripts/check_task_scope.py --current-sprint` exit `0`; `python3 scripts/check_sprint_refs.py --current-sprint` exit `0` (both with `venv_skillopt/bin/python`). Also `check_gate_log.py --current-sprint`, `check_changelog_tags.py`, `verify_references.py`, `check_host_terms.py`, `upstream_intake.py` and `graph_battery.py`, each exit `0`; `check_remediation_chain.py --range 8016fcb5..HEAD` exit `2` (the two recorded chains). `round_findings` of `check_task_scope.py`, applied in memory to `task_scope.md` plus a round 25 section with the result line below, returns no finding. No repository file was edited by this role (`git status --porcelain` shows the two audited files only). The probe script is `/tmp/claude-501/r25.py` (`$TMPDIR/r25.py`).

**Round result**: opened RV-64-80 S3, RV-64-81 S3; highest S3; next human approval

A first run of this round ended with a network error and no report. The human approved on 2027-01-01 the commits of QG9-1 and QG9-2 and the dispatch of QA Gate 1 round 10, on condition that this round opened no S0 to S2. RV-64-80 enters QG9-2, because it is in the same sentence. RV-64-81 is met by the notes of round 9. The finding outside the audited diff is `KI-064-13`.

**Human decision**: 2027-01-01; approval

## Correction of `KI-064-13` and of QA Gate 1 round 10 (Wave 4, verdict `RECORD`)

The human ordered the correction of `KI-064-13` on 2027-01-01.

| ID | Subject | Change | Committer | Status |
| :--- | :--- | :--- | :--- | :--- |
| QG10-1 | `scripts/graph_update.py` | `KI-064-13`: before the rebuild, remove from `graph.json` the nodes and edges whose `_origin` is `ast` and whose `source_file` is an absolute path outside the current directory. The removal does not force the rebuild, so the guards of graphify against a loss of nodes stay on. The script removes no semantic item, no item without `_origin` and no hyperedge; graphify then drops an edge or hyperedge whose endpoint was removed and is not rebuilt under the same id. The file keeps its permissions; a failure to rewrite it exits `1` and leaves no temporary file. Paired `tests/test_graph_update.py` | main session | ✅ `c21cdc0b` |
| QG10-2 | `workflows/start_workflow.md` | `KI-064-13`: step `read_graph` loses the sentence on `graphify-out/.graphify_root` and `--force`. After QG10-1 | main session | ✅ `64b23244` |
| QG10-3 | `docs/roadmaps/core/pipeline/021-030-program-queue.md` | R10-1: the introduction of appendix 065 says "Rows 40 to 44" and "rows 12 to 44" | main session | ✅ `7fb93137`, approved by the human on 2027-01-01 |
| QG10-4 | `CHANGELOG.md` | `[Unreleased]`, `Fixed`: one entry for QG10-1, with its commit. After QG10-1 | main session | ✅ `e9fce1bc` |

Why the sentence is removed and not corrected. It compares `.graphify_root` with the root of the
checkout. With its default output directory, the rebuild that `graph_update.py` calls writes `.`
there, so the comparison tells nothing for a graph that it wrote. `graphify extract` writes the
absolute path, and there the comparison tells where the graph was built, but the command that the
sentence orders does not remove the nodes of the other checkout.
Measured on 2027-01-01 in clones, each with a `graphify-out/` of another origin, against a graph
built from nothing in another clone (the directory name that some ids hold is set equal first):

| `graphify-out/` copied into the clone | Script of `c21cdc0b^` | Script of QG10-1 |
| :--- | :--- | :--- |
| The graph of `8016fcb5`, relative paths | Equal to the built graph | No item to remove |
| The graph of a repository with other files, relative paths | Equal to the built graph | No item to remove |
| The graph of `8016fcb5`, its paths made absolute under `/elsewhere` | 601 nodes of `/elsewhere` stay, also with `--force` | Equal to the built graph |
| The graph of a host, which holds 2729 nodes of a directory that no longer exists; its marker is `.` | The 2729 nodes stay | None stays. 1 node without a path and 11 edges differ from the built graph; the edges are of 4 files that do not exist, by a relative path, and the script of `c21cdc0b^` keeps them too |

The items of that host graph with an absolute path are 2729 nodes and 850 edges, all with `_origin`
`ast`. Rows 1 and 2 have `.` in `.graphify_root`. With the absolute path of another checkout that is
still on disk, as `graphify extract` writes it, both scripts keep the nodes of a file that was
deleted here (RV-64-87); the docstring states it as a limit, and no host graph read has it. The paired
file has 26 tests: 9 fail with the script of `c21cdc0b^`, and each of the 28 mutants that the main session
wrote for the new lines fails at least one test. Not measured: a graph that graphifyy
0.8.30 wrote, Linux and Windows.

## Rule audit — round 26

First round of the loop opened after the human decision of 2027-01-01 (approval). Diff audited: the uncommitted `git diff HEAD` on `5897a747`, six files: `scripts/graph_update.py`, `tests/test_graph_update.py`, `workflows/start_workflow.md`, `docs/roadmaps/core/pipeline/021-030-program-queue.md`, `docs/sprints/064-core-pipeline/task_scope.md` (section "Correction of `KI-064-13` and of QA Gate 1 round 10") and `docs/sprints/064-core-pipeline/SPRINT_LOG.md` (QA Gate 1 round 10 and the KI row). QG10-4 is not written and is not audited. No exclusions.

| Id | Severity | Finding and proof | Proposed fix |
| :--- | :--- | :--- | :--- |
| RV-64-82 | S1 | `_drop_foreign` destroys semantic edges and hyperedges that the present script keeps. It removes every edge and hyperedge that touches a node with a foreign path (`gone`), also when the item's own `source_file` is relative and the rebuild recreates the same node id. `$TMPDIR/r26/exp3.py` builds a graph, makes the paths of `a.py` absolute under `/elsewhere`, and adds a semantic edge and a hyperedge from `doc.md`. With `HEAD` the run exits `0` and keeps both. With the new script it exits `0`, the same node id is rebuilt, and both are gone. No backup is written. Limits: the input is hand-built, and the four host graphs read hold 0 semantic edges and 0 hyperedges. In the one host graph with foreign paths, 0 of its 2729 ids are rebuilt. It is S1 by the scale (data loss, reproducible by a command). Related: a semantic node whose `source_file` is the absolute path of this project's old location is also removed, although the file exists here (`exp.py`, E4; `graphify-out` holds only `cache/` afterwards). | Delete the `gone` filter and drop an item only when `_is_foreign(item)`. graphify already drops an edge or hyperedge whose endpoint does not survive. Measured with that variant (`$TMPDIR/r26/variant.py`): `exp4.py` keeps the paid edge and hyperedge, and the 601-node `/elsewhere` clone rebuilds to 16859 nodes, 0 under `/elsewhere`, 0 dangling edges. Change the test expectations and the phrase "with the edges of those nodes" (docstring, QG10-1). If the rebuild fails, the edges stay dangling until the next run. For the semantic nodes, back up `graph.json` before a rewrite that removes a non-`ast` item, or state the loss in the docstring. |
| RV-64-83 | S2 | The temporary file is wrong in two ways, and no test holds either. (a) `NamedTemporaryFile` creates it with mode `0600` and `os.replace` keeps that mode. `graph.json` goes from `0644` to `0600` and stays so when graphify does not rewrite it: `exp.py` E3 ("No code-graph topology changes detected", mode `0o600`, and `0o600` after a second run) and E5 (rebuild refused). (b) `json.dump` runs outside the `try`, so a failed write leaves the file behind: `exp5.py`, with `ENOSPC` injected, gives exit `1` and `graphify-out` holding `graph.json` and `tmpmafstpqv.tmp`. On a large graph that is one file of that size per attempt. | Set the mode of the temporary file from `graph_path.stat().st_mode`. Put the dump inside the block that unlinks the file on any exception. Add one test for each. |
| RV-64-84 | S2 | Two statements are false. (a) "`.graphify_root` holds `.`, so it does not tell where a graph was built" (docstring) and "With graphifyy 0.9.121 the file holds `.`, so the comparison tells nothing" (section). `graphify extract` writes the resolved absolute path (`graphify/cli.py:5853` and `:6066`; `exp5.py`: marker `'/private/tmp/claude-501/r26/exp5'`). That is the command of `make graphify-deep`. (b) "A node with a relative path is left to graphify, which removes it when the file does not exist here" (docstring). It does not for a path that leaves the directory: `exp.py` E2, `../gone/x.py` survives `--force`. | (a) Say that `graphify update` writes `.` and that the removal does not depend on the marker. The removal of the sentence in `start_workflow.md` still holds on its other reason (the command does not remove absolute foreign nodes). (b) Say "a relative path inside the directory". |
| RV-64-85 | S3 | A wrong shape now fails with a message about another checkout, when there may be none. `"hyperedges": null`: `HEAD` exits `0` (graphify falls back to a fresh extraction), the new script exits `1` on every run, also with `--force`. `"edges": null` and a hyperedge with `"nodes": null`: exit `1` in both, with a different message (`$TMPDIR/r26/exp2.py`). graphify 0.9.121 writes lists, so the input is hand-made. | Treat a non-list bucket or member list as empty, or leave the graph to graphify. The fix of RV-64-82 removes the member-list case. |
| RV-64-86 | S3 | The read and the replace run outside graphify's `.rebuild.lock`. With the lock held by another process, the script still strips `graph.json`, then exits `1` (`exp.py` E5: 4 nodes to 2). The next run restores them, because the graph no longer matches the build stamp. By reading, not reproduced: a write by a concurrent rebuild between the read and `os.replace` is overwritten. It needs foreign items, so it can happen once per copied graph. | Record only, or do the removal under `graphify.watch._rebuild_lock`. |

**Checked with no finding**
- The defect and its correction: graphify keeps absolute sources outside the watch root (`_reconcile_existing_graph`, `in_watch_root`). In the main session's clones, `absforce` keeps 601 `/elsewhere` nodes and `abs2` none. `hostold` keeps 2729 absolute nodes; `hostc` and `hostc2` keep none and differ from `hostfresh` by 1 node without a path.
- No legitimate absolute path was removed in what was measured. The four host graphs hold no absolute `source_file` or `definition_file` except the 2729 of a directory that no longer exists. A synthetic project with relative and alias imports leaving the root and with file and directory symlinks yields no outside path, and the second and third runs do not force.
- A rebuild refused after the removal is repaired by the next run without `--force`: the stamp of size and mtime no longer matches.
- Tests: 16 pass; 4 fail against the script of `HEAD`; the main session's 25 mutants, rerun from a copy pointed at the current files, each exit `1`.
- Nucleus and host: the `graphify-update` and `graphify-rebuild` targets keep the caller's directory, which is the root the script compares against.
- The removed sentence: outside historical sprint documents, no rule, workflow, script, test or config relies on `graphify_root` (`commands/graphify.md:37` only says that a subcommand with no scan path does not write it). `verify_references.py` exits `0`.
- QG10-3: rows 40 to 44 carry a "human decision 2026-12-30" origin in the 066 log, so the new introduction is true.
- The record: the KI row names no host (`RA-15`).
- `agents.md` section 1 and `rules/code_craft.md`: English, type hints and docstrings present; `ruff check` on both files and `quality_audit.py` pass.

**Not measured**
- A graph written by graphifyy 0.8.30, Linux, Windows (a `C:\` path is not absolute for `os.path.isabs` on macOS), and a case-different spelling of the root on a case-insensitive file system.
- A real `extract --mode deep` graph (needs a provider key).
- The comparisons of rows 1 and 2 of the table with the present script: I read the main session's clones and did not rebuild them. They show 10 extra and 10 missing nodes against `fresh`; I did not verify that these are the directory-name ids.
- The marker value in Sprint 043.
- The gate results of QA Gate 1 round 10, and the whole test suite.

**Checks run**: `check_task_scope.py --current-sprint`, `check_sprint_refs.py --current-sprint`, `check_gate_log.py --current-sprint`, `verify_references.py`, `check_host_terms.py`, `ruff check` on the two files, `quality_audit.py`, each exit `0`. `pytest tests/test_graph_update.py`: 16 passed. `round_findings` of `check_task_scope.py`, applied in memory to `task_scope.md` plus this heading and the result line below, returns no finding. No repository file was edited (`git status --porcelain` shows the six audited files only). Probe scripts are in `/tmp/claude-501/r26/` (`$TMPDIR/r26/`); host graphs were read only.

**Round result**: opened RV-64-82 S1, RV-64-83 S2, RV-64-84 S2, RV-64-85 S3, RV-64-86 S3; highest S1; next round 27

Answer of the main session, before round 27:

| Id | Answer |
| :--- | :--- |
| RV-64-82 | Corrected by a narrower rule than the proposed one: only items with `_origin` `ast` are removed, by their own `source_file`. The experiment of the auditor (`exp3.py`) keeps the paid edge and hyperedge. A semantic node of the old location of the project stays |
| RV-64-83 | Corrected: permissions copied, the temporary file is removed on any failure; one test for each |
| RV-64-84 | Corrected in the docstring and in the section above |
| RV-64-85 | Corrected: a bucket that is not a list is left to graphify |
| RV-64-86 | Recorded: the docstring states that the removal does not take the lock of graphify |

## Rule audit — round 27

Diff audited: the uncommitted `git diff HEAD` on `5897a747`, six files: `scripts/graph_update.py`, `tests/test_graph_update.py`, `workflows/start_workflow.md`, `docs/roadmaps/core/pipeline/021-030-program-queue.md`, `docs/sprints/064-core-pipeline/task_scope.md` (section "Correction of `KI-064-13` and of QA Gate 1 round 10" and the answers after round 26) and `docs/sprints/064-core-pipeline/SPRINT_LOG.md` (QA Gate 1 round 10 and the KI row). QG10-4 is not written and is not audited. No exclusions.

Findings of round 26: RV-64-82, RV-64-83, RV-64-85 and RV-64-86 are closed and their answers are true. RV-64-84 is closed in the docstring; the rewritten sentence of the section keeps a narrower inaccuracy (RV-64-88).

| Id | Severity | Finding and proof | Proposed fix |
| :--- | :--- | :--- | :--- |
| RV-64-87 | S2 | Dead items with relative paths stay, and row 4 of the table says otherwise. (a) Row 4 says "None stays; 1 node without a path differs from the built graph". The corrected graph also holds 11 edges that the built graph does not hold: 1146 nodes and 1982 edges against 1145 and 1971. All 11 have `_origin` `ast` and a relative `.py` `source_file`, are in the input host graph, have both endpoints in the built graph, and name 4 files that do not exist in the host. Reproduced with two builds in temporary copies (`$TMPDIR/r27/h2.py`, `h3.py`, `h4.py`), with and without the copied AST cache, and read in the main session's `ki13/hostc` and `hostc2`. The script of `HEAD` keeps them too (849 extra edges = 838 + 11). So "The dead items of that host graph are 2729 nodes and 850 edges" counts only the absolute ones. (b) A copied graph with relative paths whose `.graphify_root` is the absolute path of the other checkout, still on disk, keeps the nodes of a file deleted here: with `HEAD` and with the new script, in two runs, also with `--force` (`$TMPDIR/r27/e1.py`). Without the marker they are removed (`e4.py`). The marker was set by hand, as `graphify extract` writes it. After an edit the marker becomes `.`, plain runs still keep them and `--force` removes them (`e1b.py`, `e1c.py`). Rows 1 and 2 were measured with a `.` marker, and neither case is in the docstring's Limits. Neither is a regression. | Correct row 4: "the 1 node without a path and 11 edges differ; the edges are of 4 files that do not exist, by a relative path, and the present script keeps them too". State both cases in the Limits of the docstring and in the section. A code correction of (b), removing an absolute marker that is not the current directory before the rebuild, needs its own test and is the human's choice. |
| RV-64-88 | S3 | "`graphify update`, which `graph_update.py` calls, writes `.` there, and only `graphify extract` writes the absolute path, so the comparison does not tell where a graph was built". With an absolute `GRAPHIFY_OUT`, `update` also writes the resolved absolute path (`graphify/watch.py`, `_graphify_root_marker_value`). A marker written by `extract` does name the checkout where the graph was built. The removal of the sentence in `start_workflow.md` still holds: with such a marker, its `--force` removed nothing (case (b) above, `HEAD`). | "with its default output directory, `graphify update` writes `.`; so the comparison tells nothing for a graph that `update` wrote, and where it does tell, `--force` does not remove the nodes (measured)". |
| RV-64-89 | S3 | The QG10-1 cell says "Semantic items, items without `_origin` and hyperedges stay". The script does not remove them, but graphify then drops a paid edge or hyperedge whose endpoint is a removed node that is not rebuilt under the same id. `$TMPDIR/r27/e4.py`: a semantic edge and a hyperedge from `doc.md` to an `ast` node with a foreign path and an id that the rebuild does not compute. `HEAD` keeps both; the new script exits `0` without them. With `.graphify_semantic_marker` present, the dated backup of graphify holds both. Such ids exist in real builds: 10 heading ids of one vendored `SKILL.md` hold the whole path of the checkout. The docstring states the drop, but calls it "as for any deleted file", although the file can be present under another id. | In the cell: "the script keeps them; graphify then drops an edge or hyperedge whose endpoint is not rebuilt". In the docstring, replace "as for any deleted file" with "also when the file is here and its node has another id". |

**Checked with no finding**
- `exp3.py` of round 26, rerun: the paid edge and hyperedge stay with `HEAD` and with the new script.
- Tests: 25 pass; against the script of `HEAD`, 8 fail and 17 pass. The 28 mutants of `mut2.py`, rerun from a copy that writes in `$TMPDIR/r27/`, each fail. Both counts of the section are true.
- Table rows 1 to 3, rebuilt in new clones: rows 1 and 2 equal the built graph (16859 nodes, 32082 edges) and have no absolute path; row 3 keeps 601 nodes with `HEAD` and equals the built graph with the new script. Row 2 was run with the new script only.
- Host graph counts: 2729 nodes and 850 edges with absolute paths, all `ast`; the 4 host graphs read give no other absolute path.
- A legacy graph without `_origin`: graphify stamps it at the first write and the second run removes the foreign nodes (`e2.py`). The docstring statement on the script is true.
- A symlinked `graph.json`: `_replace` replaces the link, as the rebuild of graphify does (`os_replace_with_fallback` in `watch.py`), so the change adds no new behaviour there.
- Permissions, removal of the temporary file, non-list buckets and the lock sentence: held by tests or stated in the docstring.
- QG10-3 and the QA Gate 1 round 10 and KI rows: consistent with the diff; no host is named.
- `agents.md` section 1 and `rules/code_craft.md`: `ruff check` and `quality_audit.py` pass on both files. No rule, workflow or Makefile target that I searched contradicts the new behaviour; `rules/graphify.md` does not describe the removal and does not contradict it.
- Round 26 follows a `**Human decision**:` line, so the next severe round after this one is the third consecutive one and stops the loop (clause (c)).

**Not measured**
- A graph written by graphifyy 0.8.30, Linux, Windows, a case-different spelling of the root.
- A real `extract --mode deep` graph (needs a provider key); the semantic items and the absolute marker were built by hand.
- Concurrent rebuilds, and a graph file over graphify's size cap.
- Whether the forced rebuild, which skips the shrink guard, loses AST nodes when an extractor fails in the same run.
- Row 2 with the present script, the marker value in Sprint 043, the QA Gate 1 round 10 results, and the whole test suite.

**Checks run**: `check_task_scope.py --current-sprint` exit `0` and `check_sprint_refs.py --current-sprint` exit `0`. `check_gate_log.py`, `verify_references.py`, `check_host_terms.py`, `quality_audit.py` and `ruff check` on the two files each reported OK. `pytest tests/test_graph_update.py`: 25 passed. Diff claims measured with `git diff HEAD` and `git status --porcelain`. `round_findings`, applied in memory to `task_scope.md` plus this heading and the result line below, returns no finding. No repository file was edited (the six audited files only). Probe scripts are in `/tmp/claude-501/r27/` (`$TMPDIR/r27/`); host projects were read only.

**Round result**: opened RV-64-87 S2, RV-64-88 S3, RV-64-89 S3; highest S2; next round 28

Answer of the main session, before round 28. Text only; the code of QG10-1 does not change.

| Id | Answer |
| :--- | :--- |
| RV-64-87 | Row 4 and the count corrected; both cases are limits in the docstring and in the section. The code correction of case (b) is not done |
| RV-64-88 | Corrected in the section |
| RV-64-89 | Corrected in the row of QG10-1 and in the docstring |

## Rule audit — round 28

Diff audited: the uncommitted `git diff HEAD` on `5897a747`, six files, measured with `git diff HEAD --stat` (372 insertions, 7 deletions) and `git status --porcelain`: `scripts/graph_update.py`, `tests/test_graph_update.py`, `workflows/start_workflow.md`, `docs/roadmaps/core/pipeline/021-030-program-queue.md`, `docs/sprints/064-core-pipeline/task_scope.md` (section "Correction of `KI-064-13` and of QA Gate 1 round 10" and the answers after rounds 26 and 27) and `docs/sprints/064-core-pipeline/SPRINT_LOG.md` (QA Gate 1 round 10, the KI row, Next Phase). QG10-4 is not written and is not audited. No exclusions.

Findings of rounds 26 and 27: RV-64-82 to RV-64-89 are closed and their answers are true.

| Id | Severity | Finding and proof | Proposed fix |
| :--- | :--- | :--- | :--- |
| RV-64-90 | S2 | `force=args.force or removed > 0` turns off graphify's shrink guard, and its guards for saved semantic nodes, for the whole rebuild (`_check_shrink`, `graphify/watch.py:1953`, returns `True` on `force`). `$TMPDIR/r28/force.py`: build a graph, make the paths of `a.py` absolute under `/elsewhere`, `chmod 000 b.py`, run. With the script of `HEAD`: exit `1`, "Refusing to overwrite", `b.py` keeps its 3 nodes. With the new script: exit `0`, `b.py` has 0 nodes, although the file is present, and no line names the failure (`full.py`). The force is not needed: the removed items are already off the disk before graphify compares, and the rewrite of `graph.json` makes the rebuild run. With `args.force` alone, the same case exits `1` and keeps `b.py`; rows 3 and 4 of the table give the same results with and without the force (`rows.py`: 16859 nodes and 32082 edges, equal to the built graph; host graph 1146 and 1982, the same 1 node and 11 edges); the semantic case keeps the paid node. Bounded, so not S1: it needs a graph with foreign items and an extraction failure in the same run, only `ast` nodes were measured as lost, and the next run with the file readable restores them (`rec.py`: 3 nodes). The loss of a semantic node under force is read from the code, not reproduced. The test `test_ast_items_of_another_checkout_are_removed_and_the_rebuild_is_full` asserts the forced call against a fake rebuild. | Pass `force=args.force`. Remove "then it rebuilds as with `--force`" from the docstring and "and rebuild as with `--force` when something was removed" from the QG10-1 row. Change "full rebuild" in the printed line if wanted (the rebuild is full without the force). In the paired test, assert `force is False` after a removal; that assertion then kills the mutant that restores the force. |

**Checked with no finding**
- RV-64-87: row 4 and the count are true. Rebuilt: 1146 nodes and 1982 edges against 1145 and 1971; the 1 extra node has no `source_file`; the run reports 3579 removed items, which is 2729 + 850. Both cases are in the Limits of the docstring and in the section.
- RV-64-88 and RV-64-89: the sentences of the section, the QG10-1 row and the docstring say what rounds 27 and the code show.
- "No host graph read has it": the 4 host graphs read have `.` in `.graphify_root`.
- A synthetic project with out-of-root references (shell `source`, `.csproj`, `.sln`, markdown and `@` links, C include, TypeScript paths, Terraform module, `package.json`, `.mcp.json`) gets no absolute `source_file` in three runs, and no run after the first rewrites the graph, so the removal does not fire on a graph that the project built itself (`ext.py`).
- Row 3 with the new script equals a graph built from nothing.
- Paired file: 25 passed.
- QG10-2: `verify_references.py` exits `0` without the sentence.
- QG10-3: rows 40 to 44 each carry "human decision 2026-12-30"; row 44 is `KI-066-47`, logged at the close of Sprint 066 (`d4ae15ca`).
- `SPRINT_LOG.md`: the QA round 10 row, R10-1 and the KI row agree with the diff; no host is named.
- `agents.md` section 1 and `rules/code_craft.md`: `ruff check` on the two files and `scripts/quality_audit.py .` exit `0`.

**Not measured**
- A graph written by graphifyy 0.8.30, Linux, Windows, a case-different spelling of the root.
- A real `extract --mode deep` graph, and a case in which the semantic guard refuses.
- Concurrent rebuilds, and a graph over graphify's size cap.
- The 28 mutants of `mut2.py` and the 8 failures against `HEAD` were not rerun; round 27 measured them, and the code has not changed since (only the docstring and the section did).
- Rows 1 and 2 of the table, the gate results of QA Gate 1 round 10 and the whole test suite.

**Checks run**: `check_task_scope.py --current-sprint` exit `0`, `check_sprint_refs.py --current-sprint` exit `0`, `check_gate_log.py --current-sprint` exit `0`, `verify_references.py` exit `0`, `check_host_terms.py` exit `0`, `ruff check` on the two files exit `0`, `quality_audit.py .` exit `0`, `pytest tests/test_graph_update.py` 25 passed. `round_findings`, applied in memory to `task_scope.md` plus this heading and a result line of the form below, returns no finding. No repository file was edited (`git status --porcelain` shows the six audited files only). Probe scripts are in `$TMPDIR/r28/` (`/tmp/claude-501/r28/`), which also holds copies of a host graph; host projects were read only.

This is the third consecutive round after the human decision that opens an `S0`-`S2` (26, 27, 28), so clause (c) of the audit loop stops it: no round 29 runs before a `**Human decision**:` line with `re-plan`.

**Round result**: opened RV-64-90 S2; highest S2; next re-plan with human

**Human decision**: 2027-01-01; re-plan

Re-plan of QG10-1, approved by the human that day with its measurement: the removal no longer turns
on `--force`. Measured in copies: with an unreadable `b.py` and a foreign item, the forced script
exits `0` and `b.py` loses its 3 nodes; the re-planned one exits `1` and keeps them, and the next run
with the file readable exits `0`. Rows 3 and 4 of the table give the same results without the force.
If round 29 opens no S0 to S2, the human approved the commits of QG10-1, QG10-2 and QG10-4 and the
dispatch of the gates.

## Rule audit — round 29

First round after the `**Human decision**:` line of 2027-01-01 (re-plan). Diff audited: the uncommitted `git diff HEAD` on `641314f7`, five files (`git diff HEAD --stat`: 256 insertions, 5 deletions; `git status --porcelain`): `scripts/graph_update.py` and `tests/test_graph_update.py` (QG10-1), `workflows/start_workflow.md` (QG10-2), `docs/sprints/064-core-pipeline/task_scope.md` and `SPRINT_LOG.md`, together with the section "Correction of `KI-064-13` and of QA Gate 1 round 10", committed in `641314f7`. QG10-3 is committed (`7fb93137`). QG10-4 is not written and is not audited.

Findings of rounds 26 to 28: RV-64-82 to RV-64-90 are closed. RV-64-90 is closed in the code (`force=args.force`), and the paired test asserts `force is False` after a removal.

| Id | Severity | Finding and proof | Proposed fix |
| :--- | :--- | :--- | :--- |
| RV-64-91 | S2 | The docstring says the script removes the foreign AST items "because the rebuild computes the AST items of this project again at no cost". That is false for a document that has semantic nodes. graphify does not run the AST scan on such a document (`graphify/watch.py`, `semantic_doc_files`, #1915), with or without `--force`. `$TMPDIR/r29/exp.py`, case `semdoc`: `doc.md` has its AST items under `/elsewhere/p/` and one semantic node with the relative path `doc.md`. The script of `HEAD` keeps the 3 AST nodes (11 nodes, 7 edges). The new script reports 5 items removed, exits `0` and leaves 8 nodes and 5 edges, and `--force` does not bring them back, although `doc.md` is present. No test holds this case. Limits: the input is hand-built (the mixed state would need, for example, a renamed project and then a semantic extraction); no host graph was shown to hold it; the removed nodes carried a dead path and the semantic node stays. | Add the case to the Limits of the docstring and narrow the "because" clause: the AST items of a document that has semantic nodes are removed and not computed again. Pin it with a test if wanted. A code change that keeps the AST items of a source that has semantic nodes would keep dead paths, so it is not proposed. |
| RV-64-92 | S3 | The QG10-1 row says "The rebuild that follows is not forced". With `--force` from the caller (`make graphify-rebuild`) the removal is followed by a forced rebuild: `exp.py`, `new ('--force',) unreadable` removes 3 items, exits `0`, and `b.py` loses its nodes. `HEAD` with `--force` does the same, so the code is not at fault. The docstring ("It does not turn on `--force`") and the re-plan text are exact. | "The removal does not force the rebuild". |

**Checked with no finding**
- The re-plan measurement is true. With an unreadable `b.py` and a foreign item, the new script exits `1` and keeps the 3 nodes of `b.py`; the next run with the file readable exits `0` with 10 nodes and 7 edges; a third run says "No relevant changes".
- After that exit `1`, `graph.json` stays rewritten: the removed items are absent (8 nodes against 10) and no edge dangles. The next successful run computes them again. A lasting refusal is lifted by the readable file or by `--force`, as with `HEAD`. The script prints the removal before the failure line.
- A removal that changes no topology (one dead item appended): the run exits `0` and the next two runs skip as unchanged.
- Rows 3 and 4 of the table, rebuilt in new copies (`$TMPDIR/r29/rows.py`): row 3 equals a graph built from nothing (16863 nodes, 32086 edges at `641314f7`, no absolute path); row 4 gives 1146 nodes and 1982 edges against 1145 and 1971, that is 1 node and 11 edges more, after 3579 items removed (2729 + 850).
- The counts of the section are true for the present code: 25 tests pass; against the script of `HEAD` 8 fail and 17 pass; the 28 mutants of `mut2.py`, rerun from a copy that writes in `$TMPDIR/r29/mut/`, each fail.
- The tests assert what their names say; the mutants that restore `force=args.force or removed > 0` and that pass `force=False` are both killed.
- QG10-2: outside sprint documents, no rule, workflow or script reads the removed sentence. The other hits of `graphify_root` are the vendored skill, `commands/graphify.md`, a `CHANGELOG.md` entry of Sprint 043 and row C-3 of the program queue, which are history.
- `SPRINT_LOG.md` "Next Phase" and the `**Human decision**:` line agree with the rounds recorded; no host is named.
- `agents.md` section 1 and `rules/code_craft.md`: `ruff check` on the two files and `quality_audit.py .` exit `0`.

**Not measured**
- A graph written by graphifyy 0.8.30, Linux, Windows, a case-different spelling of the root.
- A real `extract --mode deep` graph (needs a provider key); the semantic node was built by hand.
- Concurrent rebuilds, and a graph over graphify's size cap.
- Rows 1 and 2 of the table, the 601 nodes of row 3 with the script of `HEAD`, the marker values, the gate results of QA Gate 1 round 10, and the whole test suite.

**Checks run**: `check_task_scope.py --current-sprint` exit `0`, `check_sprint_refs.py --current-sprint` exit `0`, `check_gate_log.py --current-sprint` exit `0`, `verify_references.py` exit `0`, `check_host_terms.py` exit `0`, `quality_audit.py .` exit `0`, `ruff check` on the two files exit `0`, `pytest tests/test_graph_update.py` 25 passed. `round_findings` of `check_task_scope.py`, applied in memory to `task_scope.md` plus this heading and the result line below, returns no finding. No repository file was edited (`git status --porcelain` shows the five audited files only). Probe scripts are in `/tmp/claude-501/r29/`, which also holds copies of a host graph; host projects were read only.

**Round result**: opened RV-64-91 S2, RV-64-92 S3; highest S2; next round 30

Answer of the main session, before round 30, approved by the human on 2027-01-01. Text and one test;
the code of QG10-1 does not change.

| Id | Answer |
| :--- | :--- |
| RV-64-91 | The "because" clause is narrowed, the case is a limit in the docstring, and a test holds it |
| RV-64-92 | Corrected in the row of QG10-1 |

If round 30 opens no S0 to S2, the human approved the commits of QG10-1, QG10-2 and QG10-4 and the
dispatch of QA Gate 1 round 11.

## Rule audit — round 30

Diff audited: the uncommitted `git diff HEAD` on `641314f7`, five files (`git diff HEAD --stat`: 315 insertions, 6 deletions; `git status --porcelain`): `scripts/graph_update.py` and `tests/test_graph_update.py` (QG10-1), `workflows/start_workflow.md` (QG10-2), `docs/sprints/064-core-pipeline/task_scope.md` and `SPRINT_LOG.md`, together with the section "Correction of `KI-064-13` and of QA Gate 1 round 10", committed in `641314f7`. QG10-3 is committed (`7fb93137`). QG10-4 is not written and is not audited.

Findings of rounds 26 to 29: RV-64-82 to RV-64-92 are closed and their answers are true. RV-64-91 is closed: the "because" clause says "of the files that it scans", the Limits of the docstring state the case of a document with semantic nodes, and a test holds the removal of its AST items. RV-64-92 is closed: the QG10-1 row says "The removal does not force the rebuild".

| Id | Severity | Finding and proof | Proposed fix |
| :--- | :--- | :--- | :--- |
| — | — | No findings | — |

**Checked with no finding**
- The limit of RV-64-91 is true against graphify 0.9.121. `graphify/watch.py` leaves a document with semantic nodes out of `extract_targets` in the full and the incremental path. The experiment of round 29, rerun (`$TMPDIR/r30/exp.py`): the new script removes 5 items and leaves 8 nodes and 5 edges, and `--force` does not bring them back; the script of `HEAD` keeps 11 nodes and 7 edges.
- The new test `test_ast_items_of_a_document_with_semantic_nodes_are_removed_too` holds the part of the limit that belongs to the script: the AST item is removed and the semantic node stays. It fails against the script of `HEAD`. The part "not computed again" is behaviour of graphify; the test uses a fake rebuild, so it does not hold that part. The experiment above measures it.
- The docstring sentence on the drop of edges and hyperedges is true also when the removal is the only change in a document with semantic nodes: a semantic edge, and separately a hyperedge, on a removed heading node are gone after the run, no edge dangles, and the second run leaves the graph untouched (`$TMPDIR/r30/exp2.py`).
- The re-plan measurement holds on the present code: with an unreadable `b.py` and a foreign item the new script exits `1` and keeps the 3 nodes of `b.py`; the next run with the file readable exits `0` with 10 nodes and 7 edges; a third run says "No relevant changes". With `--force` from the caller, `b.py` loses its nodes with both scripts.
- The counts of the section are true: 26 tests pass; against the script of `HEAD` 9 fail and 17 pass; the 28 mutants, rerun from a copy that writes in `$TMPDIR/r30/mut/`, each fail.
- QG10-2: `verify_references.py` exits `0` without the removed sentence.
- `SPRINT_LOG.md` "Next Phase" agrees with the rounds recorded. `check_host_terms.py` exits `0`.
- `agents.md` section 1 and `rules/code_craft.md`: `ruff check` on the two files and `quality_audit.py .` exit `0`.

**Not measured**
- A graph written by graphifyy 0.8.30, Linux, Windows, a case-different spelling of the root.
- A real `extract --mode deep` graph (needs a provider key); the semantic items were built by hand.
- Concurrent rebuilds, and a graph over graphify's size cap.
- The rows of the table were not rebuilt in clones in this round. Rounds 27 to 29 measured rows 3 and 4, and the code has not changed since round 29; only the docstring, one test and the record did.
- The gate results of QA Gate 1 round 10 and the whole test suite.

**Checks run**: `check_task_scope.py --current-sprint` exit `0`, `check_sprint_refs.py --current-sprint` exit `0`, `check_gate_log.py --current-sprint` exit `0`, `verify_references.py` exit `0`, `check_host_terms.py` exit `0`, `quality_audit.py .` exit `0` (it reports that it skipped `.env`, access refused by the OS), `venv_skillopt/bin/ruff check` on the two files exit `0`, `pytest tests/test_graph_update.py` 26 passed. `round_findings` of `check_task_scope.py`, applied in memory to `task_scope.md` plus this heading and the result line below, returns no finding. No repository file was edited (`git status --porcelain` shows the five audited files only). Probe scripts are in `/tmp/claude-501/r30/` (`$TMPDIR/r30/`). No host project was read in this round.

**Round result**: opened none; highest none; next human approval

**Human decision**: 2027-01-01; approval

## Correction of QA Gate 1 round 11 (Wave 4, verdict `REJECTED`, `charter`, S2)

| ID | Subject | Change | Committer | Status |
| :--- | :--- | :--- | :--- | :--- |
| QG11-1 | `scripts/graph_update.py` | R11-1: rebuild first; after a rebuild that returned True, remove the foreign AST items; when something was removed, delete `GRAPH_REPORT.md` and `graph.html`, write `graph.json` on several lines, which makes graphify write again every output of a rebuild, and rebuild once more with the same `--force` value. A failure of either rebuild exits `1`; after a failure of the first one nothing is removed. The docstring follows the code. Paired tests in `tests/test_graph_update.py`, two with the installed graphify | main session | ✅ `6d77ee5c` |
| QG11-2 | `task_scope.md` | R11-2: the section of QG10-1 says "script of `c21cdc0b^`" in the three places that said "present script" | main session | ✅ in the commit of this record |
| QG11-3 | `CHANGELOG.md` | The entry of QG10-4 cites the commit of QG11-1 too. After QG11-1 | main session | ✅ `349d9d95` |

QG11-1 replaces the sentence of the QG10-1 row and of its re-plan that the guards of graphify stay
on: with the removal before the rebuild, the guard compared a lower number and did not act. The
measurement of the re-plan had one case, in which more nodes were lost than computed again.

Measured on 2027-01-01 in small projects with files `a.py`, `b.py` and `c.py`, 2 nodes each, one dead
foreign node, and `c.py` unreadable in the first run:

| Files with a foreign path | Script of `c21cdc0b^` | Script of QG10-1 | Script of QG11-1 |
| :--- | :--- | :--- | :--- |
| none | Exit `1`, `c.py` kept | Exit `1`, `c.py` kept | Exit `1`, `c.py` kept |
| `b.py` | Exit `1`, `c.py` kept | Exit `0`, `c.py` lost | Exit `1`, `c.py` kept |
| `a.py` and `b.py` | Exit `1`, `c.py` kept | Exit `0`, `c.py` lost | Exit `1`, `c.py` kept |

With `c.py` readable, the script of QG11-1 exits `0`, no foreign node stays, a semantic edge to a node
of `b.py` stays, and the next run leaves the graph as it is. Rows 3 and 4 of the table of QG10-1 give
the same nodes and edges with it. The paired file has 35 tests: 11 fail with the script of QG10-1, and
each of the 42 mutants of the main session fails at least one. The two tests with the installed
graphify are skipped where graphifyy is not installed, as in the CI of the nucleus; there, a test with
a fake rebuild that refuses fewer nodes holds the unreadable file, and another one the deletion of the
report and the page and the several lines of `graph.json`.

QG11-1 changes lines of `c21cdc0b`, so `check_remediation_chain.py` reports a third chain,
`c21cdc0b` and the commit of QG11-1. The human accepted it on 2027-01-01, before the change was written,
with the re-plan.

**Human decision**: 2027-01-01; approval

The approval covers this order, the third chain and, if the rule audit opens no S0 to S2, the commits
of QG11-1 to QG11-3 and the dispatch of QA Gate 1 round 12.

## Rule audit — round 31

Diff audited: the uncommitted `git diff HEAD` on `453176be`, four files (`git diff HEAD --stat`: 168 insertions, 25 deletions; `git status --porcelain`): `scripts/graph_update.py` and `tests/test_graph_update.py` (QG11-1), `docs/sprints/064-core-pipeline/task_scope.md` (section "Correction of QA Gate 1 round 11" and the wording of QG11-2) and `SPRINT_LOG.md`. QG11-3 (`CHANGELOG.md`) is not written and is not audited.

R11-1 is closed for `graph.json` in the cases of its finding. R11-2 is closed: the three places say "script of `c21cdc0b^`".

| Id | Severity | Finding and proof | Proposed fix |
| :--- | :--- | :--- | :--- |
| RV-64-93 | S2 | After the removal, `GRAPH_REPORT.md` and `graph.html` keep the nodes of the other checkout, with exit `0`, and later runs and `--force` do not repair them. The first rebuild writes all outputs with the foreign and the fresh nodes. The second finds that its topology equals the `graph.json` left by the removal, takes the branch "No code-graph topology changes detected; outputs left untouched" (`watch.py`, `same_topology and not report_missing`, which does not read `force`) and stamps the build state. `$TMPDIR/r31/rep2.py` (a copied graph with other ids and paths under `/elsewhere`): with the script of QG11-1, `graph.json` has 9 nodes, the report says "18 nodes · 18 edges · 6 communities" with 13 mentions of foreign labels and `graph.html` has 18; the same after a second run and after `--force`. With the script of `c21cdc0b`, report and HTML are clean (9 nodes), so in this case it is a regression of QG11-1. `rep4.py` (labels not renamed): 18 nodes, each god node listed twice. `rep5.py` (the script of `c21cdc0b^` had already rebuilt the copy): stale with the script of `c21cdc0b` too, so that path was also open in QG10-1 and rounds 26 to 30 did not report it. An interruption or a failure of the second rebuild leads to the same state on the next run. `rules/graphify.md` sends the reader to `GRAPH_REPORT.md` for architecture review. "Rows 3 and 4 of the table of QG10-1 give the same results with it" does not cover the report: `ki13/cmp.py` compares nodes, edges and the commit of `graph.json` only. | In `_drop_foreign`, write the file indented: `json.dumps(graph, indent=2)`. graphify takes a multi-line `graph.json` as a legacy layout and rewrites `graph.json`, report and HTML. Measured (`$TMPDIR/r31/fix.py`), on the copied graph and on the upgrade path: report 9 nodes, no foreign label in report or HTML, second run "No relevant changes", and the 33 tests pass. It also holds after an interrupted or failed second rebuild, because the file stays multi-line until graphify rewrites it (from the code, not measured). Add a test with the installed graphify that reads the report after a removal. The fix depends on a behaviour of graphify 0.9.121, so say so in the docstring. The community numbers still differ from a graph built from nothing (3, 4, 5 against 0, 1, 2), so a claim of equality must name what is compared. |
| RV-64-94 | S3 | The docstring says "graphify refuses a graph with fewer nodes than the file holds" and "graphify compares only the number of nodes". `_check_shrink` of 0.9.121 accepts a smaller graph when each lost node belongs to a rebuilt or deleted file or has no source (`_accounted`), and it also compares the ids and provenance of semantic nodes. | "graphify refuses a graph that loses nodes it cannot account for". In Limits: "the count is compared first, so new nodes in the same run can hide a loss". |
| RV-64-95 | S3 | No test holds that the second rebuild receives `--force`. The mutant `problem = _rebuild(watch, False)` in the second call passes the 33 tests (`$TMPDIR/r31/mut_extra.py`). The QG11-1 row says "with the same `--force` value". | Run the removal test with `--force` too and assert `[True, True]`. |

**Checked with no finding**
- The table of the section holds on the present code. `ki13/post/cases.py`, rerun with the current script in `$TMPDIR/r31/c/post/`: exit `1` with `c.py` kept in the three rows with `c.py` unreadable; with `c.py` readable exit `0`, no foreign node, the semantic edge stays, and the third run leaves the graph unchanged. The script of `c21cdc0b` loses `c.py` in rows 2 and 3. The `post.py` of `ki13` differed from the current script in the docstring only.
- With `c.py` unreadable and foreign ids that differ from the fresh ones, the new nodes can still hide the loss. The first rebuild is the same as that of `c21cdc0b^`, so the limit the docstring states covers it (from the code, not measured).
- The skip of the first rebuild ("No relevant changes") does not hide the removal: the removal runs after it and changes the mtime of `graph.json`, so the second rebuild does not skip.
- The counts of the section are true: 33 tests pass; with the script of `c21cdc0b` 10 fail and 23 pass; the 36 mutants of `mut2.py`, rerun from a copy that writes in `$TMPDIR/r31/mut/`, each fail.
- The test with the installed graphify is skipped without graphifyy, and `requirements-quality.txt` line 7 confirms the CI of the nucleus installs no graphifyy. The fake-rebuild test of the unreadable case fails against the script of `c21cdc0b`.
- The `CHANGELOG.md` entry of QG10-4 does not state the order, so citing the new commit keeps it true.
- `SPRINT_LOG.md` "Next Phase" agrees with the record. `check_host_terms.py`, `ruff check` on the two files and `quality_audit.py .` exit `0`.

**Not measured**
- RV-64-93 and its fix on a clone of this repository or on a host graph; the proof uses 3-file projects with hand-edited graphs.
- The effect of the fix on a graph with semantic nodes or curated labels, and the backup folder that graphify writes for such graphs.
- Rows 3 and 4 of the table of QG10-1 in clones.
- A graph written by graphifyy 0.8.30, Linux, Windows, concurrent rebuilds, a graph over the size cap, and the whole test suite.

**Checks run**: `check_task_scope.py --current-sprint` exit `0`, `check_sprint_refs.py --current-sprint` exit `0`, `check_gate_log.py --current-sprint` exit `0`, `verify_references.py` exit `0`, `check_host_terms.py` exit `0`, `quality_audit.py .` exit `0`, `venv_skillopt/bin/ruff check` on the two files exit `0`, `pytest tests/test_graph_update.py` 33 passed. `round_findings` of `check_task_scope.py`, applied in memory to `task_scope.md` plus this heading and the result line below, returns no finding. No repository file was edited (`git status --porcelain` shows the four audited files only). Probe scripts are in `/tmp/claude-501/r31/` (`$TMPDIR/r31/`). No host project was read.

**Round result**: opened RV-64-93 S2, RV-64-94 S3, RV-64-95 S3; highest S2; next round 32

Answer of the main session, before round 32. The human approved it on 2027-01-01, and approved that
the main session corrects later findings in these files without a new question, except an S0 or S1,
a new design, or the third consecutive round with an S0 to S2.

| Id | Answer |
| :--- | :--- |
| RV-64-93 | Corrected in another way than the proposed one: the removal deletes the report and the page, and the second rebuild writes them. Measured in copies: a graph of another checkout, one with a semantic node, one whose run stopped after the removal, and a host graph; the report gives the node count of `graph.json` and names no removed node. Both ways gave the same result for the report and `graph.html`, the two outputs measured then; RV-64-96 adds the callflow page |
| RV-64-94 | Corrected in the docstring |
| RV-64-95 | Corrected: the removal test runs with and without `--force` |

## Rule audit — round 32

Diff audited: the uncommitted `git diff HEAD` on `453176be`, four files (`git diff HEAD --stat`: 248 insertions, 27 deletions): `scripts/graph_update.py` and `tests/test_graph_update.py` (QG11-1), `docs/sprints/064-core-pipeline/task_scope.md` (section "Correction of QA Gate 1 round 11", the wording of QG11-2, round 31 and its answers) and `SPRINT_LOG.md`. QG11-3 (`CHANGELOG.md`) is not written and is not audited.

R11-1 is closed for `graph.json` in the cases of its finding, and R11-2 is closed. RV-64-93 is closed for `GRAPH_REPORT.md` and `graph.html`, but not for a third output of graphify (RV-64-96). RV-64-94 is closed except for one phrase (RV-64-97). RV-64-95 is closed.

| Id | Severity | Finding and proof | Proposed fix |
| :--- | :--- | :--- | :--- |
| RV-64-96 | S2 | A `*-callflow.html` in `graphify-out/` keeps the nodes of the other checkout, with exit `0`, and the next run does not repair it. The first rebuild regenerates the page with the foreign and the fresh nodes. In the second rebuild the report is missing and the graph is the same, so graphify takes `_keep_unchanged_clustered_graph` (`watch.py`, "GRAPH_REPORT.md restored"). That branch restores the report and `graph.html` only; callflow pages are regenerated under `if callflow_files and not keep_graph`. Measured (`$TMPDIR/r32/cf.py`: 6 files, a copied graph with other ids and `FAR` labels under `/elsewhere`, and a file `x-callflow.html`): with the script of QG11-1, `graph.json` has 24 nodes, report and `graph.html` 0 `FAR`, the callflow page 113 `FAR`, and 113 after a second run. With the script of `c21cdc0b`: 0. In this case it is a regression of QG11-1, of the class of RV-64-93. When the script of `c21cdc0b^` had already rebuilt the copy, the scripts of `c21cdc0b` and QG11-1 both leave 113. The answer to RV-64-93 says "Both ways gave the same result": that holds for the report and `graph.html` only. With the way that round 31 proposed (`indent=2`), the callflow page has 0 `FAR` on both paths. The docstring names only the report and the page as outputs that show the removed items. The page exists only where a user ran the callflow export. | In `_drop_foreign`, write `json.dumps(graph, indent=2)`: graphify takes the multi-line file as a legacy layout and rewrites every output. Measured (`$TMPDIR/r32/ind.py`, which keeps the deletion, and `indonly.py`, which does not): 0 `FAR` in callflow, report and `graph.html` on both paths, and the 35 tests pass with `ind.py`. Add a test with the installed graphify that puts a `x-callflow.html` in the output directory. Name in the docstring the dependence on the layout, and correct the sentence of the answer to RV-64-93. |
| RV-64-97 | S3 | The docstring says "graphify compares the number of nodes first". `_check_shrink` of 0.9.121 first refuses missing saved semantic ids and stripped semantic provenance, and compares the counts after that (`watch.py`, `_lost_saved_semantic_nodes` before `len(new_nodes) >= len(existing_nodes)`). New nodes can therefore hide the loss of AST nodes, not of saved semantic nodes. | "graphify compares the number of nodes before it looks at which AST nodes were lost, so ...". |

**Checked with no finding**
- The 35 tests pass. With the script of `c21cdc0b`, 11 fail and 24 pass. With `find_spec("graphify")` forced to None, 33 pass and 2 are skipped.
- The 40 mutants of `mut2.py`, rerun from a copy that writes in `$TMPDIR/r32/mut/`, each fail. Without graphifyy, the mutant that gives `False` to the second rebuild fails 1 test, and each mutant that deletes only one of the two files fails 2.
- Curated community names (`$TMPDIR/r32/lab.py`): with dead foreign nodes, on a fresh run and on the upgrade path, the 6 names stay with all three scripts. With a copy whose ids all differ, the names leave `graph.json` with the scripts of `c21cdc0b` and QG11-1 alike, and on the fresh run the dated backup of graphify keeps the original graph and names.
- The two rebuilds of one run: `backup_if_protected` keeps one folder per day. In the measured case the folder still held the original graph after the run.
- A failure or stop after the deletion leaves the report missing, so the next run rebuilds and does not take "No relevant changes" (from `watch.py`). Its effect on the callflow page is that of RV-64-96.
- A `graph.json` that cannot be rewritten leaves the run without report and page, with exit `1`; graphify writes a missing report on the next successful run.
- The graph of the nucleus holds no item with an absolute path (16851 nodes), so the script rebuilds once there.
- QG11-2: the three places are corrected. The QG11-1 row matches the code. The skip marks are right for the CI, which installs no graphifyy (`requirements-quality.txt` line 7).
- `SPRINT_LOG.md` "Next Phase" agrees with the record.

**Not measured**
- RV-64-96 on a clone of this repository, on a host graph, with a page made by `graphify export callflow-html` (the proof uses a placeholder file that graphify regenerates), or with semantic nodes.
- The effect of `indent=2` on a graph with semantic nodes, and its behaviour after an interrupted second rebuild.
- Rows 3 and 4 of the table of QG10-1, the host cases of `go1.py`, and the next-run claim of the section.
- A graph written by graphifyy 0.8.30, Linux, Windows, concurrent rebuilds, an absolute `GRAPHIFY_OUT`, a graph over the size cap, and the whole test suite.

**Checks run**: `check_task_scope.py --current-sprint`, `check_sprint_refs.py --current-sprint`, `check_gate_log.py --current-sprint`, `verify_references.py` and `check_host_terms.py` exit `0`; `quality_audit.py .` exit `0` (it reports that it skipped `.env`, which the sandbox refuses); `venv_skillopt/bin/ruff check` on the two files exit `0`; `pytest tests/test_graph_update.py` 35 passed. `round_findings` of `check_task_scope.py`, applied in memory to `task_scope.md` plus this heading and the result line below, returns no finding. No repository file was edited (`git status --porcelain` shows the four audited files only). Probe scripts are in `$TMPDIR/r32/` (`/tmp/claude-501/r32/`). No host project was read.

**Round result**: opened RV-64-96 S2, RV-64-97 S3; highest S2; next round 33

Answer of the main session, before round 33, under the approval written after round 31:

| Id | Answer |
| :--- | :--- |
| RV-64-96 | Corrected with the proposed way, `json.dumps(graph, indent=2)`; the deletion stays, so that a failure leaves the report and the page missing and not wrong. `_rebuild_code` was read for the outputs it writes: `graph.json`, the report, the labels and signatures, `graph.html` and the callflow pages, all in the branch that the several lines select. The docstring names the dependence, and the exports that no rebuild writes as a limit. Measured with a callflow page in the four copies of the answer to RV-64-93: no removed node in any output. The test with the installed graphify has a callflow page |
| RV-64-97 | Corrected in the docstring |

## Rule audit — round 33

Diff audited: the uncommitted `git diff HEAD` on `453176be`, four files (`git diff HEAD --shortstat`: 296 insertions, 28 deletions): `scripts/graph_update.py` and `tests/test_graph_update.py` (QG11-1), `docs/sprints/064-core-pipeline/task_scope.md` (section "Correction of QA Gate 1 round 11", the wording of QG11-2, rounds 31 and 32 and their answers) and `SPRINT_LOG.md`. QG11-3 (`CHANGELOG.md`) is not written and is not audited.

R11-1 is closed in the cases of its finding, and R11-2 is closed. RV-64-93 to RV-64-97 are closed, and the answers to them agree with what was measured here.

| Id | Severity | Finding and proof | Proposed fix |
| :--- | :--- | :--- | :--- |
| RV-64-98 | S3 | No test holds the order in `_drop_foreign`: the report and the page are deleted before `graph.json` is written. The function docstring says "it first deletes the report and the page". A mutant that moves the deletion after `_replace` passes the 35 tests (`$TMPDIR/r33/order.py`). The impact is small: a run stopped between the two steps would leave a stale report, and the next run writes the outputs again. | In `test_graph_that_cannot_be_rewritten_is_nonzero_and_leaves_no_file`, write a `GRAPH_REPORT.md` before `main([])`. The assertion that only `graph.json` stays then holds the order. |

**Checked with no finding**
- The 35 tests pass. With the script of `c21cdc0b`, 11 fail and 24 pass. With `find_spec("graphify")` forced to None, 33 pass and 2 are skipped. The 41 mutants of `mut2.py`, rerun from a copy that writes in `$TMPDIR/r33/mut/`, each fail.
- Row 3 of the table of QG10-1 on a clone of this repository, current script, all paths made absolute under another directory: exit `0`, two rebuilds, 16887 nodes and 32178 edges as in a fresh build. The only differences are the 10 ids and 11 edges that hold the clone directory name. No file directly in `graphify-out` names the foreign directory, and the next run reports no relevant changes.
- A page made by `graphify export callflow-html`, with foreign copies of all nodes and edges and a semantic marker, both on a fresh copy and after the script of `c21cdc0b^` had rebuilt it: no file directly in `graphify-out` keeps a removed label or id.
- A graph whose items are all foreign, in a project with no files and in one with only a Markdown file, with two runs and one `--force` run: exit `0`, no foreign node, report and page present.
- References that leave the project (shell `source`, `.csproj`, `.sln`, TypeScript import and path alias, Markdown link, Python path): no AST item with an absolute outside path, so the next run does not remove and rebuild again.
- Curated community names: with a signature sidecar, the live labels are the same with the scripts of `c21cdc0b` and QG11-1. Without a sidecar, and with all foreign ids different, QG11-1 drops names from the live file that `c21cdc0b` keeps by count; the dated backup of graphify holds them.
- The dated backup: the second rebuild can replace the `graph.json` of the day's backup with the graph after the removal, as the script of `c21cdc0b` does. The semantic edges are still in that copy, since the removal does not strip them.
- A second rebuild that loses the lock or fails leaves the report and `graph.html` missing with exit `1`, and `graph.json` on several lines, so the next successful run writes all outputs (from `watch.py`, not measured).
- The indented file is 1.27 times the compact size on the graph of the nucleus, far below the 512 MiB cap of graphify.
- `CHANGELOG.md` line 26 does not state the order, so it stays true. `SPRINT_LOG.md` "Next Phase" agrees with the record. The three places of QG11-2 say "script of `c21cdc0b^`".

**Not measured**
- Rows 1, 2 and 4 of the table of QG10-1, and any host graph.
- A graph with semantic nodes that an LLM provider made (only the semantic marker file was set).
- A run killed during the second rebuild, two concurrent rebuilds, a graph near the size cap, an absolute `GRAPHIFY_OUT`.
- A graph written by graphifyy 0.8.30, Linux, Windows, and the whole test suite.

**Checks run**: `check_task_scope.py --current-sprint`, `check_sprint_refs.py --current-sprint`, `check_gate_log.py --current-sprint`, `verify_references.py`, `check_host_terms.py` and `quality_audit.py .` exit `0`; `venv_skillopt/bin/ruff check` on the two files exit `0`; `pytest tests/test_graph_update.py` 35 passed. `round_findings` of `check_task_scope.py`, applied in memory to `task_scope.md` plus this heading and the result line below, returns no finding. No repository file was edited (`git status --porcelain` shows the four audited files only). Probe scripts are in `$TMPDIR/r33/` (`/tmp/claude-501/r33/`). No host project was read.

**Round result**: opened RV-64-98 S3; highest S3; next human approval

**Human decision**: 2027-01-01; approval

The approval was given before the round, for a round with no S0 to S2. RV-64-98: the test writes a
report before the run, and the mutant that moves the deletion fails it.

## Correction of Tester Gate 2 round 4 and of QA Gate 1 round 12 (Wave 4, both `RECORD`)

The human ordered the correction of the four points on 2027-01-01.

| ID | Subject | Change | Committer | Status |
| :--- | :--- | :--- | :--- | :--- |
| TG4-1 | `tests/conftest.py` | T4-2, T4-3, `KI-064-14`: new file. When pytest loads it, it removes the ten variables of `GIT_LOCATION`, which make git act on another repository or write its configuration, and every `GRAPHIFY_*` variable. `GIT_CONFIG_*` and identity variables stay. Paired tests in the new `tests/test_conftest.py` | main session | ✅ `bf6f9b62` |
| TG4-2 | `tests/test_graph_update.py` | T4-1: one test, with an `OSError` and with an exception that is not one, holds exit `1`, one stderr line and one rebuild call when `graph.json` cannot be read | main session | ✅ `f4b34d90` |
| TG4-3 | `scripts/graph_update.py` | R12-1: one more limit in the docstring. No code changes | main session | ✅ `560ffef3` |
| TG4-4 | `tests/test_installer.sh` | RV-64-101, `KI-064-14`: before it exports its own `GIT_CONFIG_COUNT`, the script unsets the variables that `git rev-parse --local-env-vars` prints | main session | ✅ `8aaa3ef2` |

A module-level removal, and not the autouse fixture that T4-3 proposed: fixtures of a module or session
scope and the import of a test module run before an autouse fixture of function scope. T4-2 is
corrected in the same place, so a later test that starts graphify is covered too.

`tests/test_conftest.py` starts pytest with `GIT_DIR` and `GIT_WORK_TREE`, `GIT_CONFIG` or
`GRAPHIFY_OUT` naming an outer directory, on tests of the files that T4-2, T4-3 and RV-64-99 name, and
compares that directory before and after: names and bytes for git, no file for graphify. Two more tests
hold the ten names, written in the test, and the class, removed or kept, of each name that
`git rev-parse --local-env-vars` prints. Each of 13 mutants of `conftest.py` (one per name, and three of
the conditions) fails a test. The two mutants of T4-1 that survived now fail a test, as do the 42 of the
main session.

Measured on 2027-01-01 in a clone with the ten variables and `GRAPHIFY_OUT` naming an outer repository
and directory: each of the 109 test files exits `0`, and nothing outside changes. With `GIT_DIR` set,
`tests/test_installer.sh` exits `0` and the outer repository does not change; without TG4-4 it exits `1`
and writes `user.email` and `user.name` there (round 34).
No test holds the line of TG4-4; it is measured by hand.

`conftest.py` holds for a run of pytest over `tests/`, not with `--noconftest`.

## Rule audit — round 34

Diff audited: the uncommitted `git diff HEAD` on `07d01747` and the untracked files: `tests/conftest.py` and `tests/test_conftest.py` (TG4-1), `tests/test_graph_update.py` (TG4-2), the docstring of `scripts/graph_update.py` (TG4-3), `docs/sprints/064-core-pipeline/task_scope.md` (section "Correction of Tester Gate 2 round 4 and of QA Gate 1 round 12") and `SPRINT_LOG.md`.

T4-1, T4-2 and R12-1 are closed. T4-3 is closed for the fixtures and the variable of its finding (`GIT_DIR`), but not for the claim made around it (RV-64-99 to RV-64-101).

| Id | Severity | Finding and proof | Proposed fix |
| :--- | :--- | :--- | :--- |
| RV-64-99 | S2 | `GIT_LOCATION` lacks `GIT_CONFIG`, which `git rev-parse --local-env-vars` lists and which is not one of the `GIT_CONFIG_*` names that the docstring keeps. With it set, every `git config` of a fixture writes into the file that it names. Measured in a clone with the audited files: `GIT_CONFIG=<outer>/.git/config pytest tests/test_bridge_state.py tests/test_check_host_terms.py` gives 12 failed, 96 passed, and the outer config gains `core.hooksPath = /dev/null`, `user.email`, `user.name` and `commit.gpgsign = false`, so the hooks of that repository stop running. The docstring says "no variable of the caller points a test at another repository", and the section calls the nine "the variables that make git act on another repository". Both are false for this one. No caller that sets it was looked for. | Add `"GIT_CONFIG"` to the tuple and say "ten" in the section. Measured in the clone: the same command gives 108 passed and the outer config does not change. |
| RV-64-100 | S2 | The tests hold 2 of the 9 names. Deleting any one of `GIT_ALTERNATE_OBJECT_DIRECTORIES`, `GIT_COMMON_DIR`, `GIT_INDEX_FILE`, `GIT_NAMESPACE`, `GIT_OBJECT_DIRECTORY`, `GIT_PREFIX` or `GIT_SHALLOW_FILE` from the tuple leaves `tests/test_conftest.py` at 4 passed (each measured alone). Only `GIT_DIR` and `GIT_WORK_TREE` fail it. `test_only_the_named_variables_are_removed` reads the expected names from `module.GIT_LOCATION`, the code under test. `GIT_INDEX_FILE` is a variable that git gives to its hooks. Also, `test_git_fixtures_do_not_write_in_the_repository_of_the_caller` compares path names only, so a write into an existing file, as in RV-64-99, would pass it; the section says that it "compares the files of that directory". | In `tests/test_conftest.py`, write the expected names as a literal list, and assert that each name of `git rev-parse --local-env-vars` is in `GIT_LOCATION` or in a literal list of the names kept on purpose (`GIT_CONFIG_PARAMETERS`, `GIT_CONFIG_COUNT`, `GIT_IMPLICIT_WORK_TREE`, `GIT_GRAFT_FILE`, `GIT_NO_REPLACE_OBJECTS`, `GIT_REPLACE_REF_BASE`). In the git test, compare the bytes of each file too. |
| RV-64-101 | S2 | `tests/test_installer.sh`, which `make verify` runs after pytest, has the defect of `KI-064-14` and gets no destination. Measured in a clone: `GIT_DIR=<outer>/.git bash tests/test_installer.sh` exits 1 ("cursor host: pre-push missing"), and `<outer>/.git/config` has gained `user.email = t@t` and `user.name = t`. The section says only that `conftest.py` does not hold for this script, not that the script writes into the outer repository. The `KI-064-14` row of `SPRINT_LOG.md` now gives TG4-1 as its destination, which covers pytest only. | Add `unset $(git rev-parse --local-env-vars)` before the `export GIT_CONFIG_COUNT=2` line (before it, because the list holds `GIT_CONFIG_COUNT`). Measured in the clone: the same command exits 0 and the outer config does not change. Otherwise, record this part with its own destination in the `KI-064-14` row, as a human decision. |

**Checked with no finding**
- T4-1: `tests/test_graph_update.py` gives 37 passed. The mutants `except (ValueError, OSError)`, `except (ValueError, RecursionError)` and `except OSError` at the boundary of `main` each fail 1 test.
- T4-2 and T4-3 as found: `tests/test_conftest.py` gives 4 passed; with a `conftest.py` that removes nothing, 4 fail.
- R12-1: the sentence of the docstring is true. With two files, the items of one made foreign and that file unreadable, the run exits 0 and drops them; with the file readable, the next run restores them; a build from nothing with an unreadable file exits 0 without it.
- Without graphifyy (`find_spec("graphify")` forced to None), the two test files give 38 passed, 3 skipped. The CI installs none. The two fixture tests of `test_conftest.py` need only git and pytest.
- `pytest.ini` has `testpaths = tests`, so `conftest.py` is loaded before any test module. The statement against an autouse fixture of function scope is right. Removing `GRAPHIFY_*` at load precedes the import of graphify.
- `GIT_CONFIG_COUNT` with `core.worktree` does not move the work tree (`rev-parse --show-toplevel` stays), so keeping the `GIT_CONFIG_*` names is sound for location.
- `scripts/check_fix_reproduces.py`: it strips its own three git variables, and its inner pytest loads the `conftest.py` of the clone, which removes more of the same kind. No break found by reading; no replay was run.
- `SPRINT_LOG.md` "Next Phase" agrees with the record.

**Not measured**
- The whole suite (the main session runs it), Linux, Windows, and the CI itself.
- A replay of `check_fix_reproduces.py` over a commit of TG4. The section does not state the commit type; `_copy_tests` copies only the test files that a trailer names, so a `fix(` replay on the parent would run without `tests/conftest.py`.
- The "42 mutants of the main session".
- The effect of the proposed `GIT_CONFIG` removal on the whole suite (two files only).
- Any caller or host that sets `GIT_CONFIG`.

**Checks run**: `check_task_scope.py --current-sprint`, `check_sprint_refs.py --current-sprint`, `check_gate_log.py --current-sprint`, `verify_references.py`, `check_host_terms.py`, `check_readme_counts.py`, `check_absolute_paths.py`, `check_changelog_tags.py` and `quality_audit.py .` exit `0`; `venv_skillopt/bin/ruff check` on the four Python files exit `0`. `round_findings` of `check_task_scope.py`, applied in memory to `task_scope.md` plus this heading and the result line below, returns no finding. No repository file was edited (`git status --porcelain` shows the six audited files only). Probes ran in clones under `$TMPDIR/r34/` (`/tmp/claude-501/r34/`). No host project was read.

**Round result**: opened RV-64-99 S2, RV-64-100 S2, RV-64-101 S2; highest S2; next round 35

Answer of the main session, before round 35. The human approved the three corrections on 2027-01-01,
with the subject `tests/test_installer.sh`, and approved that the main session corrects later findings
in the files of TG4-1 to TG4-4 without a new question, except an S0 or S1, a new design, or the third
consecutive round with an S0 to S2. If a round opens no S0 to S2, the commits of TG4-1 to TG4-4 and the
dispatch of QA Gate 1 round 13 and Tester Gate 2 round 5 are approved.

| Id | Answer |
| :--- | :--- |
| RV-64-99 | Corrected: `GIT_CONFIG` is in the tuple, and a test with it set holds it |
| RV-64-100 | Corrected as proposed: literal names, a class for each name that git prints, and the bytes of each file |
| RV-64-101 | Corrected by the new unit TG4-4 |

## Rule audit — round 35

Diff audited: the uncommitted `git diff HEAD` on `07d01747` and the untracked files: `tests/conftest.py` and `tests/test_conftest.py` (TG4-1), `tests/test_graph_update.py` (TG4-2), the docstring of `scripts/graph_update.py` (TG4-3), `tests/test_installer.sh` (TG4-4), `docs/sprints/064-core-pipeline/task_scope.md` (section "Correction of Tester Gate 2 round 4 and of QA Gate 1 round 12", with the answers after round 34) and `SPRINT_LOG.md`.

T4-1 to T4-3, R12-1 and RV-64-99 to RV-64-101 are closed, and the answers to round 34 are true. No S0, S1 or S2 was found.

| Id | Severity | Finding and proof | Proposed fix |
| :--- | :--- | :--- | :--- |
| RV-64-102 | S3 | `_pytest` of `tests/test_conftest.py` passes the `PYTEST_ADDOPTS` of the caller to the inner pytest. With `PYTEST_ADDOPTS=--basetemp=<dir>`, the inner run removes the basetemp of the outer run: 4 failed, 2 passed, with `FileNotFoundError` on `<dir>/test_graphify_does_not_write_i0/outer`; in a whole-suite run this would also remove the temporary directories of the session. With `PYTEST_ADDOPTS="-k caller"`, the 4 selected subprocess tests fail. With `--basetemp` on the command line, 6 passed. The default environment and the CI file set no such variable. | In `_pytest`, drop `PYTEST_ADDOPTS` from the copy of `os.environ`. Measured in a clone with the `--basetemp` case: 6 passed. |
| RV-64-103 | S3 | No test holds TG4-4. In a clone without the `unset` line, `bash tests/test_installer.sh` exits 0 in a clean environment, and nothing else under `tests/` runs the script with a `GIT_*` variable, so `make verify` would pass without the line. The section names tests for TG4-1 and TG4-2 and does not say that TG4-4 has none. | Add one sentence to the section: "No test holds the line of TG4-4; it is measured by hand (`Repro: manual`)." No code. |

**Checked with no finding**
- RV-64-99: `GIT_CONFIG` is in the tuple, and the `test_bridge_state.py` case fails with an empty `conftest.py`.
- RV-64-100: the names are literal; the 13 mutants of `$TMPDIR/ki13/m34.py`, run again in a new clone, all fail; with an empty `conftest.py`, 5 tests fail and 1 passes (the classification test, which does not depend on it).
- RV-64-101 and TG4-4: with `GIT_DIR`, `GIT_WORK_TREE`, `GIT_CONFIG`, `GIT_INDEX_FILE`, `GIT_COMMON_DIR`, `GIT_OBJECT_DIRECTORY` and `GIT_NAMESPACE` naming an outer repository, `tests/test_installer.sh` exits 0 under bash 3.2.57 and the files of that repository are byte-identical. `git rev-parse --local-env-vars` still prints its list with a broken `GIT_DIR`, `GIT_WORK_TREE`, `GIT_CONFIG_COUNT` or `GIT_CONFIG_PARAMETERS`.
- T4-1: the 44 mutants of `$TMPDIR/ki13/mut2.py`, run again, all fail; this includes the two of T4-1.
- R12-1: the sentence of the docstring states the case of the R12-1 row of `SPRINT_LOG.md`; no code line changes.
- `tests/test_conftest.py` with `tests/test_graph_update.py`: 43 passed in about 8 s; with `find_spec("graphify")` forced to None, 40 passed, 3 skipped. `tests/test_conftest.py` also gives 6 passed in a copy placed at `host/.agents`.
- No test under `tests/` runs `git config --global`, so keeping `GIT_CONFIG_GLOBAL` opens no write by that route. There is one `conftest.py` in the repository.
- `SPRINT_LOG.md` (`KI-064-14` row and "Next Phase") agrees with the record.

**Not measured**
- The whole suite, so the sentence "each of the 109 test files exits 0" was not run again. The count of 109 is right, and the five code files of the clone `$TMPDIR/ki13/cf` are byte-identical to the audited ones.
- The CI itself, Linux, Windows, and any git other than 2.54.0. The classification test fails by design if a newer git adds a name to `--local-env-vars`; whether the git of the CI runner does was not checked.
- A replay of `check_fix_reproduces.py` over a TG4 commit. The section states no commit type. The parametrized ids of the git test contain `::` inside the brackets; their matching by a `Repro:` trailer was not tried.
- `graph_query.py dependents tests/conftest.py` returns "unknown file" because the file is not yet in the graph; the cross-check was a grep.

**Checks run**: `check_task_scope.py --current-sprint`, `check_sprint_refs.py --current-sprint`, `check_gate_log.py --current-sprint`, `verify_references.py`, `check_host_terms.py`, `check_readme_counts.py`, `check_absolute_paths.py`, `check_changelog_tags.py`, `venv_skillopt/bin/ruff check --no-cache .` and `quality_audit.py .` exit `0` (the last one reports `.env` as skipped, access refused). `round_findings` of `check_task_scope.py`, applied in memory to `task_scope.md` plus this heading and the result line below, returns no finding. No repository file was edited (`git status --porcelain` shows the seven audited files only). Probes ran in `$TMPDIR/r35/` (`/tmp/claude-501/r35/`). No host project was read.

**Round result**: opened RV-64-102 S3, RV-64-103 S3; highest S3; next human approval

**Human decision**: 2027-01-01; approval

The approval was given before the round, for a round with no S0 to S2. RV-64-102: `_pytest` drops
`PYTEST_ADDOPTS`. RV-64-103: the sentence is in the section.
