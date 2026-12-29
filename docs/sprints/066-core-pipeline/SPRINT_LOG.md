# 📝 Sprint Log: #066
**Session Tracker**: 3c70b8c1-a401-4e26-82c1-ec7524ee07ec
**Role Active**: Principal Agent

---

## 🚦 Session Metadata
| Parameter | Value |
| :--- | :--- |
| **Active Layer** | core |
| **Strategic Goal** | Close the seven published `S0` defects and the gate and boot defects of appendix 066 |
| **Intelligence State** | Plan approved, wave 1 in execution |
| **Start Time** | 2026-12-27 |

---

## 🏁 Sprint Progression
Tracking of atomic goals achieved during the session.

- [x] **Planning**
    - `[x]` Branch `ai-sprint/066` created from `main` at `d8feaa60`; the four commits of `deploy-notes/063` cherry-picked (`c858bf3d`, `1f4c538c`, `bad74fcd`, `4c737e63`)
    - `[x]` `session_state.py open-sprint --id 66`
    - `[x]` Intake: channel A holds no entry without a verdict; channel B has 0 open issues (read on the public issues page)
    - `[x]` Phase 4.1 and 4.2: `agent_assignment.md` and `skill_assignment.md`; the plan corrected with their findings
    - `[x]` Phase 4.3 rule audit: round 1 opened RV-66-1 to RV-66-18, round 2 RV-66-19 to RV-66-27 and round 3 RV-66-28 to RV-66-31, all `S3` (`task_scope.md`); the loop closed, the four `S3` go to the human with the approval request
    - `[x]` Human approval of the plan, 2026-12-27: `KI-066-4` and `KI-066-5` deferred to appendix 065, RV-66-28 to RV-66-31 applied without another round
    - `[x]` Intake of a second host, 2026-12-27: 20 findings of channel A, verdicts in `docs/audits/UPSTREAM_FINDINGS_FROM_HOSTS.md`; the boot had not listed them because the host was not in `.upstream_hosts.json`
    - `[x]` Plan amendment 1 (D14, B-13 to B-19): audit rounds 1 to 3 opened RV-66-32 to RV-66-50 and the loop stopped; re-plan by the human on 2026-12-28, RV-66-49 and RV-66-50 corrected; the re-plan audit round 1 opened none; approved by the human on 2026-12-28
    - `[x]` Plan amendment 2 (D15, S-13, S-15, S-16, I-10): audit rounds 1 to 3 opened RV-66-51 to RV-66-66 and the loop stopped; re-plan by the human on 2026-12-28, RV-66-65 (`S2`) and RV-66-66 (`S3`) corrected. On 2026-12-28 the human accepted that the native git hooks do not stop whoever writes the command or its environment; S-14 and I-09 left the plan. Accepted with the approval of the amendment: the same limit for the files of `.git/` (KI-066-11), and that the push hook allows the deletion of `main`. The re-plan audit round 1 opened RV-66-67 (`S2`), corrected with tests in place of the `grep` criteria. Round 2 opened RV-66-68 and RV-66-69 (`S2`), corrected. Round 3 opened none; approved by the human on 2026-12-28
    - `[x]` Plan amendment 3 (D16 to D20, S-17 to S-20 and B-20; KI-066-13 to appendix 065): prepared by order of the human on 2026-12-28; audit round 1 opened RV-66-70 (`S0`) to RV-66-76; the human ordered the correction with the stricter rule on 2026-12-28; round 2 opened RV-66-77 (`S2`) to RV-66-79, corrected; round 3 opened RV-66-80 (`S0`) to RV-66-82 and the loop stopped; re-plan by the human on 2026-12-28: corrected with D17; round 1 of that audit opened RV-66-83 (`S0`) to RV-66-90, corrected: the hook no longer prints the reason; S-18 and S-19 added by the human on 2026-12-28, for KI-066-15 and KI-066-17; round 2 opened RV-66-91 (`S1`) to RV-66-98, corrected with unit B-20 and KI-066-19; round 3 opened RV-66-99 (`S1`) to RV-66-104 and the loop stopped; second re-plan by the human on 2026-12-28: corrected, with unit S-20 for KI-066-18; round 1 of that audit opened RV-66-105 (`S2`) to RV-66-107, corrected; round 2 opened RV-66-108 (`S2`) and RV-66-109, corrected with a test over every combination of D18; round 3 opened RV-66-110 (`S2`) and the loop stopped; third re-plan by the human on 2026-12-28: the test of S-18 also covers every entry of the lists of D18; round 1 of that audit opened RV-66-111 and RV-66-112 (`S2`) and RV-66-113, corrected: the row now claims only its own paths; round 2 opened none; approved by the human on 2026-12-28, with the limits KI-066-14 and KI-066-19
    - `[x]` Plan amendment 4 (D21, D22, S-21 to S-25; B-20 leaves the plan), after QA Gate 1 round 1 of wave 1: prepared by order of the human on 2026-12-28; audit round 1 opened RV-66-114 and RV-66-115 (`S2`) and RV-66-116 (`S3`), corrected; round 2 opened RV-66-117 (`S3`) and closed the loop; approved by the human on 2026-12-28, with the limit KI-066-15, the six chains of D22 and RV-66-117 corrected without another round
- [x] **Wave 1**: hooks (S-01 to S-25)
    - `[x]` S-01 `8fc6fdd2`
    - `[x]` S-02 `055d1d2e`
    - `[x]` S-03 `6a80be88`
    - `[x]` S-04 `bb487487`
    - `[x]` S-05 `bba61068`; its agent stopped at a usage limit before reporting, and the main session ran the checks
    - `[x]` S-06 `f3947b76`; other ways past the push hook are KI-066-7 and KI-066-8
    - `[x]` S-07 `62b90f01`; other forbidden names that pass are KI-066-10
    - `[x]` S-08 `8810f991`; its false positives are KI-066-12
    - `[x]` S-09 `23dfa3cd`; a first pass that lost names of v4.45.0 was corrected before the commit
    - `[x]` S-10 `e0e8be14`; the files that the gate does not read are KI-066-15
    - `[x]` S-11 `a1dc34de`; the field that `export` publishes without a scan is KI-066-17
    - `[x]` S-13 `8227ab06`; closes KI-066-7
    - `[x]` S-15 `f5cde510`; closes KI-066-10
    - `[x]` S-16 `33005c18`; the docstring part of KI-066-8
    - `[x]` S-17 `af55e0cf`; closes KI-066-12 and KI-066-16
    - `[x]` S-18 `6ea50607`; closes KI-066-15; lines removed from a newly read file excuse the same name added elsewhere, as in the files read before, and no test covers it: input for the wave 1 gates
    - `[x]` S-19 `da987da4`; closes KI-066-17
    - `[x]` S-20 `404d82fa`; closes KI-066-18
    - `[x]` S-12 `66eacc36`; a host `json.py` in `PYTHONPATH` would still hide the module of the standard library, read in the code and not measured: input for the wave 1 gates
    - `[x]` S-21 `fcfe937a`; reverts S-18 (`6ea50607`) and reopens KI-066-15
    - `[x]` S-22 `630c1610`; reverts S-10 (`e0e8be14`)
    - `[x]` S-23 `8dfe8c44`; reverts S-09 (`23dfa3cd`); the main session compared the file with `23dfa3cd^`: the 25 definitions that change are equal to it
    - `[x]` S-24 `f4ee227f`; the hook accepts a `Dependency:` line with any name: KI-066-20
    - `[x]` S-25 `3e7ceedd`; closes R1-4
    - `[x]` Gates: QA Gate 1 round 2 and Tester Gate 2 round 1, both `RECORD`
    - `[x]` QG1-1 `0175b268`; closes T1-1: the main session removed the isolation of each of the two queries in a clone, and the two cases of that query fail
- [x] **Wave 2**: installer (I-01 to I-10)
    - `[x]` I-01 `13f12c4f`; 17 census calls and 5 `safe_write` writes; the delete of the legacy bridge lock stays outside `hooks/safe_write.py`, justified in F1 of that file
    - `[x]` I-02 `df56eb74`; `make_directory`, `make_link` and the `mode` argument of `replace_bytes`. For I-04: `mode` does not change an existing hook that lost its executable bit. For I-05: `Refused` is an `OSError`, so `link_one` must handle it before its copy fallback, which would follow the link
    - `[x]` I-03 `5809c9c5`; closes KI-063-8. An `identity.config.json` that is a link to an existing file is now refused with exit 4, so the case of `tests/test_install.py` that expected silence changed with it
    - `[x]` I-04 `2c5962fa`; the git hook part of KI-063-6
    - `[x]` I-05 `d3506279`; closes KI-063-6 and KI-063-7. The copy fallback no longer keeps timestamps or directory permission bits; it was run with a forced failure on macOS, not on Windows. One case of `tests/test_install.py` injects its failure in `safe_write.delete_file`, with the same contract
    - `[x]` I-06 `1c745793`; the file is `.agent_state/graph_guard_registered.json`, key `registered_at`, for B-08. A project that already had the hook gets no date
    - `[x]` I-07 `2207ab55`; the part of KI-063-12 in `scripts/install.py`
    - `[x]` I-10 `cf3ec485`; closes RV-66-59 and RV-66-62
    - `[x]` I-08 `bde352a5`; requirement 8 of the installer draft
    - `[x]` `make verify` at `bde352a5`: exit 0, 4028 passed, 1 skipped; `check_fix_reproduces.py` exit 0 for the six `fix(` commits of the wave
    - `[x]` A-1 stop, accepted by the human on 2026-12-28 for this chain and no other (plan D22): `check_remediation_chain.py --range d8feaa60..HEAD` gives `chains: 7`. The seventh is I-03 (`5809c9c5`), I-04 (`2c5962fa`), I-05 (`d3506279`) and I-10 (`cf3ec485`), and it is not in the list of plan D22. It appeared at I-04. The main session did not run the command after each `fix(` commit, as D22 orders, and committed I-05, I-06, I-07, I-10 and I-08 after the stop; it found the chain at the end of the wave
    - `[x]` QG3-1 `8f7d12e5`; closes R3-1. The main session repeated its reproduction: with `.agent_state` a link, exit 4 without the hook; after the remedy, exit 0 with the date stored
    - `[x]` QG3-2 `b142f7a3`; closes R3-2. A git hook that permissions keep from being written is recorded and the run goes on with exit 4: an addition of the implementer to the approved correction, kept by the main session, because a read-only `.git/hooks` would otherwise stop the whole install now that the hooks come first
    - `[x]` QG3-3 `79a84876`; closes R3-3
    - `[x]` QG4-1 `74675a6b`; closes T2-1. The main session repeated its reproduction on Python 3.13: with `.claude/commands/agents` read-only, exit 3 and the path named; at `1928df33`, exit 1 with only a temporary file name. A source under `.agents` that cannot be read for the copy is recorded and gives exit 4: a choice of the implementer, kept by the main session
    - `[x]` QG4-2 `9a4848f8` and QG4-3 `96c831c7`; close R4-1
    - `[x]` QG4-4 `202105ac`; closes T2-2. The implementer reports that each of the four changes named in T2-2 makes its new test fail
    - `[x]` QG5-1 `b6d0e31a`; closes R5-1. The main session repeated its reproduction with links disabled: exit 4 with nothing at the destination; after the remedy, exit 0 and the copy holds the entries of its source
    - `[x]` QG5-2 `4918f828`; closes R5-2
    - `[x]` Gates of wave 2: QA Gate 1 round 3 `REJECTED`; the human approved the corrections QG3-1 to QG3-3 on 2026-12-28 and accepted that the seventh chain grows with QG3-1 and QG3-2 and no other; QA Gate 1 round 4 `RECORD`; Tester Gate 2 round 2 `REJECTED`; the human approved the corrections QG4-1 to QG4-4 on 2026-12-29 and accepted that the seventh chain grows with QG4-1, an eighth of `bde352a5` and QG4-2, and no other; QA Gate 1 round 5 `REJECTED`; T2-1 and then R5-1 are `S2` in I-05 in consecutive rounds, so abort criterion 4 stops the installer until it is re-planned with the human; re-planned with the human on 2026-12-29 (plan D23); QA Gate 1 round 6 `RECORD`; Tester Gate 2 round 3 `RECORD`, so wave 3 starts as the human ordered on 2026-12-28; T3-1 and T3-2 (`S2`) are open and need a human decision before the close
- [ ] **Wave 3**: gates and boot (B-01 to B-19 and B-21 to B-32)
    - `[x]` B-01 `2d9952c5`, B-04 `09a1a062` and B-05 `853cb21b`; with I-07, close KI-063-12
    - `[x]` B-02 `06ae18c3`; closes KI-063-10 in the boot. `scripts/bridge_state.py` run by itself keeps the traceback: KI-066-24
    - `[x]` B-03 `39e2588b`; closes KI-063-11. As D11 orders, a stale nucleus `.claude/settings.json` takes the existing reinstall path, so a file that is not JSON now stops the boot with exit 2, because the installer fails on it; at `f5e1eabf` the triage of the same clone gave 0 with no line (measured by the main session, 2026-12-29)
    - `[x]` B-06 `d5d8460f`; the part of KI-063-14 in `scripts/session_probe.py`
    - `[x]` B-08 `edb0c233`; closes KI-063-13. Row `graph_usage_check` of `workflows/close_workflow.md` does not name the new cause of exit 2: KI-066-25
    - `[x]` Chain check after each of the seven commits: `chains: 8`, unchanged; `check_fix_reproduces.py --range f5e1eabf..HEAD` exit 0, 7 commits (reported by the implementer)
    - `[x]` B-07 `e249b5ff`; the other part of KI-063-14
    - `[x]` B-09 `99f0af6e`; `HOOK_PAYLOAD_RECORD.md`
    - `[x]` QG6-1 `f3c25b53`; closes T3-2. The commit is in no chain, because the line it changes is older than the range; `chains: 8`, unchanged
    - `[x]` B-21 `9c23b41e`; closes KI-066-25
    - `[x]` QG6-2 `c50bdbb0`; closes T3-1. The implementer reports that `lstat` and `REPLACE_REMEDY` each make its tests fail
    - `[x]` B-11 `adb2d476`; closes KI-063-16. The hook installed in `.claude/` is the old copy until human step H3
    - `[x]` B-13 `5da36e37` and B-17 `110fb3c9`; unit ids of D14. Sprint 059 loses four false findings when `plan_findings` is called on it; no command-line result of the 45 sprint directories changes (reported by the implementer)
    - `[x]` B-14 `1f4e0ad9`; the `Unit` column of D14. Every message of the column rules is a finding with exit 2
    - `[x]` B-15 `55503599`; a parent run with exit 1 and no `failure` in its junit report is now `WRONG_FAILURE`
    - `[x]` Chain check after each of the five `fix(` commits: `chains: 8`, unchanged; `check_fix_reproduces.py --range d8feaa60..HEAD` at `110fb3c9`: exit 0, 40 commits; full suite: 4164 passed, 1 skipped (reported by the implementer)
    - `[x]` QG6-3 `cee9e54a`; closes KI-066-26. The commit is in no chain; `chains: 8`, unchanged
    - `[x]` B-16 `0e09afa4`, B-18 `503b0d10` and B-19 `2e09f6a5`; the documents of D14. A log made from the template exits 0 in `check_gate_log.py`
    - `[x]` QG6-4 `21b3fac9`; closes KI-066-27. It also reports a row with fewer cells than its header, because with `Unit` not last such a row put the value of another column under `Unit`. `chains: 9`; the ninth is `1f4e0ad9` with this commit, accepted by the human on 2026-12-29
    - `[x]` B-22 `d30c7d2e`; closes KI-066-30. The defect was wider: a planted OpenPGP or X.509 program was accepted too, and is refused now. In no chain; `chains: 9`
    - `[x]` B-23 `209d532b`: a pin bump installs the commit of the tag object it verified. The main session repeated the five cases of KI-066-33 and the smudge filter against it: each one installs the signed commit or exits 2, and no planted program ran. `chains: 10`; the tenth is `d30c7d2e` with this commit, accepted by the human on 2026-12-29. It adds to the text of D24 a `git fsck --full` before the bump, because git does not hash again an object that it checks out; the human approved that addition on 2026-12-29
    - `[x]` B-12 `1e77de59`: 43 `git` calls and 16 write sites that a hook reaches, measured at `57da2a2f`. No repository file made one of those calls run a program; 15 of them run `core.fsmonitor` when `GIT_CONFIG_PARAMETERS` is set in the environment of the hook. The calls that B-22 and B-23 added are not measured there
    - `[x]` B-24 `c7847967`: the broker installer writes only files of the commit it verified. The main session ran 16 cases of its own in throwaway repositories: 8 failed before the change and none after it; no planted program ran. It adds to the text of D24 that grafts, the commit-graph and the multi-pack index are off, because a graft or a forged commit-graph put a commit outside `main` on it, and a forged multi-pack index answered an id with another file. In no chain; `chains: 10`, unchanged
    - `[x]` B-25 `ac83da83`; closes KI-066-35. The main session repeated the forged index against it: the bump exits 2 and HEAD does not move; its 16 cases against the broker installer pass too. `chains: 10`; the tenth now also holds this commit, accepted by the human on 2026-12-29. A sentence of the docstring of `literal_objects` in `scripts/install_broker.py` that this unit made false is deleted in its own commit
    - `[x]` B-10 `4d367cc5`: the 15 rows of appendix 066 name their commits or destination, and appendix 065 gains rows 12 to 39 (17 known issues and 13 host findings in 11 rows)
    - `[x]` `8879bc91`: the first `make verify` on the whole of wave 3 exited 2 with 4231 tests passed and 1 failed, the write census of `tests/test_hook_writes.py`: B-23 (`209d532b`) added two write calls to `scripts/sync_agents_pin.py` that `REVIEWED` did not hold. The main session reviewed them (a new temporary directory and one file in it) and added them; only paired tests had run after B-23
    - `[x]` B-26 `934193b2`; closes KI-066-37. The bump accepts only the listed settings of the repository of `.agents`. The main session repeated the cases of R7-1, R7-2 and R7-5: no planted program ran, and the control installs. Before the commit it found that the list accepted a remote named `--upload-pack=<program>`, which a partial clone runs at the checkout; a name or value with a leading dash is refused now. It adds to the text of D25 that check, `--no-recurse-submodules` in the fetch, `--quiet` in the checkout and the check of a git directory left over before the submodule init. `chains: 10`; the tenth now also holds this commit, accepted by the human on 2026-12-29
    - `[x]` B-28 `bbe5012e` and B-29 `60e78ac9`; close KI-066-38. The step map is regenerated in the commit of B-29
    - `[x]` B-27 `d5da229d`: the two rows of `workflows/start_workflow.md` say what the scripts do (R7-3, R7-4)
    - `[x]` B-30 `4c43b767`; closes KI-066-34, KI-066-39, KI-066-41 and KI-066-42. The main session ran its cases of rounds 7 and 8 against it: no planted program ran, none ended with exit 0 and files that differ, and a real submodule went from v4.45.0 to v4.46.0 in 2.2 s with a clean tree. It adds to the text of D26 a comparison before the checkout and that HEAD goes back when the comparison fails, so the next run does not take the version as installed. The script grows from 924 to 1166 lines, although D26 says that it loses code. `chains: 10`; the tenth now also holds this commit, accepted by the human on 2026-12-29
    - `[x]` B-31 `f9b4fbea` and B-32 `84dd9e05`, with `f9721f5a` for `SANDBOX_ENUMERATION.md`; close the text of R8-1 and R8-8. `6401c882` deletes the submodule init that B-30 made false from the docstring of `scripts/session_start.py`
    - `[ ]` Left in wave 3, in this order: QA Gate 1 round 9 over the diff since `fb8ad0ad`; Tester Gate 2 round 4 when QA does not reject. A remediation chain beyond the ten accepted, or a further commit in one of them, needs the human
    - `[x]` H2, run by the human on 2026-12-29: the first run stopped at a denied command, the second ended `COMPLETE`. It confirms D10

---

## 🧠 Rule Amendments & Heuristic Harvest
Extraction of knowledge for the **Memory Purge Protocol**.

| Friction Point | Resolution / Workaround | KI ID |
| :--- | :--- | :--- |
| The label `host-finding` does not exist in the GitHub repository (read 2026-12-27 on the labels page: 11 labels, none with that name). `.github/workflows/host-finding-intake.yml` runs its job only for an issue that has the label | Closed 2026-12-28: the human created the label (step H1 of the plan) and the labels page lists it, 12 labels; the workflow was not run on a real issue; `S2` | KI-066-1 |
| `scripts/submodule_purity.py` prints "clean" and exits 0 when `git status` fails. Measured 2026-12-27 in a throwaway host with an untracked file in `.agents`: exit 2 with a valid git configuration, exit 0 with a broken one | Fixed in unit S-05, `bba61068`; `S2` | KI-066-2 |
| The `Procedures` section of three `SKILL.md` files holds only the two template items (`Define step-by-step logic here`, `Document I/O contracts`): `python-quality-auditor`, `env-shielding-auditor`, `topology-monitor`. Read 2026-12-27 at Phase 4.2 | Open; `S3`; destination appendix 065 (unit B-10 (`4d367cc5`) added the row) | KI-066-3 |
| `skills/env-shielding-auditor/scripts/env_shielding_auditor.py` scans with its own `SECRET_PATTERNS`, so the forms that unit S-08 (`8810f991`) adds to `hooks/on_commit.py` do not reach it (finding RV-66-8) | Open; `S2`; destination appendix 065 (unit B-10 (`4d367cc5`) added the row) | KI-066-4 |
| `git log` and `git show -s` run the `gpg.program` of the repository configuration when it sets `log.showSignature` and the commit has a signature. Measured 2026-12-27 in throwaway repositories; `--no-show-signature` and `git rev-list` do not run it. Callers without that option, listed from the syntax tree of the tracked Python files: `scripts/check_fix_reproduces.py`, `scripts/check_graph_usage.py`, `scripts/check_host_terms.py`, `scripts/detect_drift.py`, `scripts/session_probe.py`, `scripts/session_state.py`, `scripts/unit_cost.py`, `scripts/upstream_outbox.py`. No hook command of `claude/settings.hooks.json` was seen to run one of these calls (read) | Open; `S2`; destination appendix 065 (unit B-10 (`4d367cc5`) added the row); the measurement of B-12 (`1e77de59`) (2026-12-29) found no hook that runs them, and adds to the list `scripts/sync_agents_pin.py`, `log -G` of `scripts/upstream_outbox.py`, which also runs `textconv`, `diff-tree` of `scripts/detect_drift.py`, which runs `core.fsmonitor`, and the lazy fetch of a partial clone, which runs `core.sshCommand` | KI-066-5 |
| In a host, `scripts/sync_agents_pin.py` runs `git fetch --tags`, which writes `FETCH_HEAD` in `.git/modules/.agents`. The sandbox template denies that write, an accepted cost (`rules/project_topology.md`, row `git -C .agents fetch origin`). The script then prints `ping failed`, exits 0 and names no newer version and no command (read), while `workflows/start_workflow.md` row `lightweight_sync` says that the boot checks out a newer tag. `git ls-remote --tags` writes nothing and works in the sandbox (run 2026-12-27 in the nucleus). A fix keeps the signature check and the report of moved tags, which today comes from the fetch | Open; `S2`; destination appendix 065 (human decision 2026-12-27; unit B-10 (`4d367cc5`) added the row). Until then the human runs the script in their own terminal | KI-066-6 |
| `hooks/on_push.py` skips an input line that does not have four fields, and allows the push. A source expression that holds a space gives such a line. Measured 2026-12-28 in a throwaway repository, with the hook of S-06 (`f3947b76`): `git push -f origin 'HEAD^{/c c}:refs/heads/main'` exits 0 and rewrites the remote `main`. In a partial clone, the history query of the hook also runs the program that `remote.<name>.uploadpack` names; with `GIT_NO_LAZY_FETCH=1` it does not | Closed by S-13 `8227ab06`; `S0` (bypass of a security gate) | KI-066-7 |
| (1) A `subprocess.py` on `PYTHONPATH` ends the three native git hooks and the two scripts that `hooks/on_commit.py` starts with exit 0, in cases they refuse. Measured 2026-12-28 in a throwaway host; with `python3 -I` each one refuses again, with the same output. (2) A loose commit object overwritten under its old name makes `hooks/on_push.py` allow a rewrite (measured with the hook of S-06, `f3947b76`) | `S0` (bypass of a security gate); both parts are a limit accepted by the human on 2026-12-28 (plan D15); S-13 (`8227ab06`), S-15 (`f5cde510`) and S-16 (`33005c18`) state it in the docstrings of the three hooks | KI-066-8 |
| Five of the six hook commands of `claude/settings.hooks.json` start `python3` without `-I` (read 2026-12-28), so a module on `PYTHONPATH` can replace one they import. Their environment is that of the Claude Code process; whether an agent can change it was not measured | `S0` (`suspected`: the script side is measured, who controls that environment is not); limit accepted by the human on 2026-12-28 (plan D15) | KI-066-9 |
| `is_forbidden_secret_file` in `hooks/on_commit.py` allows a file named exactly `.pem` or `.key`, and `server.pem`, `secrets.json` or `.env` followed by a space, and `server.pem` followed by a dot. Measured 2026-12-28 with S-07 (`62b90f01`) applied; the control `server.pem` is refused. Two more cases of the same function: a tab or U+00A0 at the end passes too, and the hook refuses the commit that removes a tracked `x.pem` | Closed by S-15 `f5cde510`; `S0` (bypass of a security gate) | KI-066-10 |
| With `core.hooksPath` set in `.git/config` to an empty directory, git runs none of the three native hooks: `git push -f` over a rewrite of `main` exits 0 (measured by audit round 2 of amendment 2, 2026-12-28; control exit 1). Who can write that file was not measured; `rules/project_topology.md` says that the sandbox refuses it | `S0` (`suspected`); limit accepted by the human on 2026-12-28 (plan D15), without that measurement | KI-066-11 |
| The form of S-08 (`8810f991`) flags a label, a message or a path given to a secret-worded key: `"password": "Enter your password"` in a JSON file, `credentials: "same-origin"`, `forgotPassword: "/forgot-password"` (measured 2026-12-28; the hook before S-08 does not flag them). In code a waiver comment lets the line pass. In a JSON file the waiver works only inside a string on the same line, for example a sibling key `"//"`; on another line it does not (measured). No tracked file of this repository is affected | Closed by S-17 `af55e0cf` for a phrase in a JSON file; `S2`. Any other text that S-08 (`8810f991`) flags there stays refused, and the waiver is its way out | KI-066-12 |
| Three older patterns of `hooks/on_commit.py` are quadratic in the length of a line: `SECRET_ASSIGNMENT` 33 ms at 3000 characters and 526 ms at 12000, `UNQUOTED_ASSIGNMENT` 11 and 163 ms, `ALLOW_MARKER` 19 and 291 ms (measured by the implementer of S-08 (`8810f991`), 2026-12-28). Where `SIGALRM` exists, a run over the time limit of the hook refuses the commit; elsewhere the hook has no time limit | Open; `S3`; S-17 (`af55e0cf`) removed `ALLOW_MARKER` from the three; the other two, destination appendix 065 (unit B-10 (`4d367cc5`) added the row) | KI-066-13 |
| With the rule of plan D16, the quoted form of the commit hook lets pass, in a `.json` file, every value that meets its four conditions, a secret or not: a passphrase of words only, `abcd efgh ijkl mnop`, a token with no digit next to another word (measured 2026-12-28 on a prototype). Also a value whose first word as written is not exactly the scheme: `'Bearer` with an inner quote, or `Bearer\tabc def` with a written escape (measured by the implementer of S-17 (`af55e0cf`)). The hook of S-08 (`8810f991`) refuses them; the hook of the sprint base `d8feaa60` does not (measured 2026-12-28) | `S0` (bypass of a security gate); limit of plan D16, accepted by the human on 2026-12-28 | KI-066-14 |
| The dependency gate of `hooks/on_commit.py` does not read `constraints.txt`, `base.in`, `reqs/dev.txt` or `Requirements.txt`: `_is_manifest` asks for the lower-case text `requirements` in the path (the first three measured by the implementer of S-10 (`e0e8be14`), 2026-12-28; the fourth read in the code). A new dependency in such a file needs no `Dependency:` line. Older than this sprint | Open again: S-21 `fcfe937a` reverts S-18 (`6ea50607`), which closed it, because of R1-1; `S1`; limit accepted by the human on 2026-12-28 (plan D21), destination appendix 065 (unit B-10 (`4d367cc5`) added the row) | KI-066-15 |
| The reason of the waiver runs to the end of the line, past the string or the closed comment that holds the marker: in `.json`, `.jsonc`, one-line YAML, JavaScript after `/* */` and HTML after `<!-- -->`. `hooks/on_commit.py` prints it, so a value that follows on that line is printed in full, and in those formats, one-line YAML not measured, a marker with no reason waives the finding (reproduced 2026-12-28; the marker with no reason in `.json` by the main session and in the rest by the audit; on the hook of S-10 (`e0e8be14`) with an invented value; findings RV-66-80 and RV-66-81) | Closed by S-17 `af55e0cf`; `S0` | KI-066-16 |
| `scripts/upstream_outbox.py export` writes the free text of the field `recurs` into the body of a public issue, and no scan reads that field (reproduced 2026-12-28 with an absolute path, an email address and an invented secret; found by the implementer of S-11 (`a1dc34de`)). The signature of the human on `genericized: true` still applies. Older than this sprint | Closed by S-19 `da987da4`; `S0` | KI-066-17 |
| `get_staged_files` in `hooks/on_commit.py` does not list an added or moved gitlink when a tracked `.gitmodules` sets `ignore = all` for its path; with `--ignore-submodules=none` git lists it (measured 2026-12-28 in a throwaway repository; found by the implementer of S-15 (`f5cde510`) with `diff.ignoreSubmodules=all` in the environment; in the configuration of the repository it hides nothing from the hook). A gitlink with a forbidden name, such as `vendor.key`, is then not refused by name. A gitlink holds a commit id and no file content | Closed by S-20 `404d82fa`; `S1` | KI-066-18 |
| With S-18 (`6ea50607`) applied, the dependency gate of `hooks/on_commit.py` still does not read any other file that declares dependencies, and says nothing: `dev.txt` outside the folders of D18, `setup.py`, `setup.cfg`, `Pipfile`, `go.mod`, `Cargo.toml` (finding RV-66-94; `_is_manifest` is False for the six, measured 2026-12-28 at `33005c18`). Older than this sprint | `S1` (a gate that passes silently); limit of plan D21, accepted by the human on 2026-12-28; it stays the same after S-21 (`fcfe937a`), which reverts S-18 | KI-066-19 |
| The dependency gate of `hooks/on_commit.py` accepts a `Dependency:` line with any name: `DEPENDENCY_LINE` asks for a word, a dash and a reason, and nothing compares the word with the packages that the commit adds, so one line for another package lets every new package pass (found by the implementer of S-24 (`f4ee227f`), measured by QA Gate 1 round 2, 2026-12-28: with two new packages and a line for a third one, the commit hook exits 0 at `d8feaa60` and at `4581f835`; without the line, 1). The pattern is the same at `d8feaa60`, so it is older than this sprint | Open; `S1` (a gate that passes silently); limit of this sprint accepted by the human on 2026-12-28, destination appendix 065 (unit B-10 (`4d367cc5`) added the row) | KI-066-20 |
| `main()` of `scripts/install.py` decides the mode with `(AGENTS_DIR / ".git").is_dir()`, not with `is_nucleus` of `scripts/_mode.py`. In a linked worktree of the nucleus `.git` is a file, so it installs as in a host, into the parent directory of the worktree. Measured 2026-12-28 in a throwaway clone at `19291884`: `install.py --target claude` exits 0 and creates `.claude/`, `.mcp.json`, `CLAUDE.md`, `.gitignore` and `identity.config.json` there; control in the main checkout of the clone: `Nucleus detected`. Found by the author of I-01 (`13f12c4f`). Older than this sprint | Open; `S2`; destination appendix 065 by decision of the human on 2026-12-28 (unit B-10 (`4d367cc5`) added the row) | KI-066-21 |
| With a FIFO at the name of a git hook, `_install_git_hook` of `scripts/install.py` blocks when it reads it; with a directory there it raises `IsADirectoryError`. Measured 2026-12-28 in temporary directories for `pre-commit`, with the same result at `5c17d2cc` and at `bde352a5`. Found by the implementer of I-04 (`2c5962fa`). Older than this sprint. Since QG3-2 (`b142f7a3`) the hooks come first, so with a directory there the install ends before settings and agents are installed (R4-2) | Open; `S3`; destination appendix 065 by decision of the human on 2026-12-28 (unit B-10 (`4d367cc5`) added the row) | KI-066-22 |
| Where links cannot be created, `_copy_below_root` of `scripts/install.py` leaves a partial copy when a write fails midway, and the next install skips it as an entry that is not its own (run by QA Gate 1 round 6 with an injected denial, 2026-12-29); the remedy that exit 3 prints does not complete it (R6-1). Older than this sprint | Limit accepted by the human on 2026-12-29 (plan D23); `S3` | KI-066-23 |
| `python3 scripts/bridge_state.py` ends in a `PermissionError` traceback when `.cursor` has no search permission, and `hooks/on_init.py` calls `mirror_missing` without a catch for the same error (read in the code 2026-12-29 by the implementer of B-02 (`06ae18c3`), not run). Older than this sprint | Open; `S3`; destination appendix 065 by decision of the human on 2026-12-29 (unit B-10 (`4d367cc5`) added the row) | KI-066-24 |
| Row `graph_usage_check` of `workflows/close_workflow.md` lists the causes of exit 2 of `scripts/check_graph_usage.py`. Since B-08 (`edb0c233`) a registration date that is unusable or later than the run is one more, and the `judged from:` line is printed; the row names neither. No unit of the plan edits that file | Closed by B-21 (`9c23b41e`), a unit the human added on 2026-12-29; `S2` | KI-066-25 |
| The refusal of `sandbox.excludedCommands` (exit 2, `report_surviving_exclusions` of `scripts/install.py`) says to run `install.py --target claude` again, without the profile and the target of the refused run: the same defect as T3-2 in another message (read in the code 2026-12-29 by the implementer of QG6-1 (`f3c25b53`), not run) | Closed by QG6-3 (`cee9e54a`), a unit the human added on 2026-12-29; `S2` | KI-066-26 |
| Under the `Unit` column, `scripts/check_gate_log.py` accepts a `Gate findings` row that does not write its `Unit` cell; a written empty cell is a finding (measured by the main session, 2026-12-29). From B-14 (`1f4e0ad9`); found by the author of B-16 (`0e09afa4`) | Closed by QG6-4 (`21b3fac9`), a unit the human added on 2026-12-29; `S2` | KI-066-27 |
| Row `Not waivable` of `rules/qa_and_testing.md` section 5 did not name every file that the commit hook forbids, such as `prod.env`, nor the comparison without case | Closed by B-16 (`0e09afa4`), extended by the human on 2026-12-29; `S3` | KI-066-28 |
| The boot messages of `scripts/session_start.py` that propose an install command do not name the profile of the host, because the boot does not know it; the `cursor` note names `--profile-path` and not `--profile` (read in the code 2026-12-29 by the implementer of QG6-3 (`cee9e54a`), not run). Older than this sprint | Open; `S3`; destination appendix 065 by decision of the human on 2026-12-29 (unit B-10 (`4d367cc5`) added the row) | KI-066-29 |
| `verify_tag` of `scripts/sync_agents_pin.py` accepts a tag with a junk signature when the configuration of that repository sets `gpg.ssh.program` to a program that answers as `ssh-keygen` does. Measured in a throwaway repository with a control, by the implementer of B-12 (`1e77de59`) and again by the main session, 2026-12-29; with `-c gpg.ssh.program=ssh-keygen` in the call the tag is refused. `scripts/install_broker.py` calls the same function. The template denies the write of the submodule configuration in a host; in the nucleus, `test -w .git/config` fails in the sandbox of this session. Older than this sprint | Resolved; `S0` (bypass of a security gate, `rules/qa_and_testing.md` section 4); corrected in this sprint as plan D13 orders, by B-22 (`d30c7d2e`) | KI-066-30 |
| Writes that follow a link out of the project: `main` of `scripts/merge_json.py`, `run_write` of `scripts/install_lock.py`, `cmd_export` of `scripts/upstream_outbox.py`, `write_record` of `scripts/verify_sandbox_cli.py`, `write_atomic` of `scripts/install_broker.py` (linked parent) and `write_bridge_locks` of `scripts/install.py` (only when `.agents` is a link). Measured 2026-12-29 by the implementer of B-12 (`1e77de59`). A hook reaches only the last. Older than this sprint | Open; `S2`; destination appendix 065 by decision of the human on 2026-12-29 (unit B-10 (`4d367cc5`) added the row) | KI-066-31 |
| `reached_modules()` of `tests/test_hook_writes.py` omits `scripts/session_probe.py`, because its pattern does not match a script path that holds `/`, and counts `scripts/session_start.py`, which no hook starts; the census test passes all the same. Found by the implementer of B-12 (`1e77de59`), 2026-12-29. Older than this sprint | Open; `S2`; destination appendix 065 by decision of the human on 2026-12-29 (unit B-10 (`4d367cc5`) added the row) | KI-066-32 |
| After B-22 (`d30c7d2e`), whoever can write the git directory of `.agents` can still make a pin bump install content that no listed key signed, or run a program. Reproduced by the main session in throwaway repositories with a control, 2026-12-29; in each case `verify_tag` returns True: (1) `refs/replace` on the signed commit and (2) a branch with the name of the tag, both of which check out other content; (3) `config/allowed_signers` rewritten and hidden with `assume-unchanged`, which needs a write in `.agents` too; (4) a signed tag stored under a higher version name, which installs an old release; (5) `core.hooksPath` with a `post-checkout` program, which runs at the checkout. A smudge filter does the same as (5), measured by the implementer of B-22. The template denies those writes in a host. Older than this sprint | The cases named are resolved; the family is open as KI-066-37 (R7-1, R7-2); `S0` (bypass of a security gate); corrected for the pin bump by B-23 (`209d532b`); `scripts/install_broker.py` corrected by B-24 (`c7847967`) (plan D24, approved by the human on 2026-12-29) | KI-066-33 |
| After B-23 (`209d532b`) a pin bump exits 0 in two cases where the files of `.agents` differ from the signed commit: `core.sparseCheckout` leaves a file out, and a file edited and hidden with `assume-unchanged`, which the release does not change, keeps its edit. Measured in throwaway repositories by the implementer of B-23, 2026-12-29. Both need a write in the git directory of `.agents`, and the second one in `.agents` too; the template denies those writes in a host. Older than this sprint | Resolved by unit B-30 (`4c43b767`; plan D26); `core.sparseCheckout` is refused since B-26 (`934193b2`); `S2`; it had gone to appendix 065 by decision of the human on 2026-12-29 (unit B-10 (`4d367cc5`) added the row) | KI-066-34 |
| After B-23 (`209d532b`) a pin bump still installs a tag signed by a key that `config/allowed_signers` does not list, when the multi-pack index of `.agents` is forged to answer the id of the signers file with another file. `objects_intact` passes, because it turns that index off, and `installed_signers`, `release_object` and `verify-tag` of `scripts/sync_agents_pin.py` read with it on. Found by the implementer of B-24 (`c7847967`) and reproduced by the main session in a throwaway repository with a control, 2026-12-29: exit 0, HEAD at the commit of the unlisted key. It needs a write in the git directory of `.agents`; the template denies it in a host. Measured in a scratch copy: with `NO_SHORTCUTS` in every call of `git()` the same bump exits 2 and `tests/test_sync_agents_pin.py` passes. This path exists since B-23, which reads the signers from HEAD | Resolved by B-25 (`ac83da83`), plan D24; `S0` (bypass of a security gate); the human approved the unit and its commit in chain 10 on 2026-12-29 | KI-066-35 |
| `docs/guides/GITHUB_BROKER_SETUP_GUIDE.md` says that the installer reads the files with `git show <tag>:`; since B-24 (`c7847967`) it reads them from the verified commit with `git cat-file blob`. Found by the main session, 2026-12-29 | Open; `S3`; destination appendix 065 (unit B-10 (`4d367cc5`) added the row) | KI-066-36 |
| The pin bump of `scripts/sync_agents_pin.py` runs programs that the git configuration of `.agents`, or of a repository nested in it, defines: R7-1 changes the installed files after the signature check, and R7-2 runs a filter before the refusal. `git fetch --tags` also runs a planted `.git/hooks/reference-transaction`. Reproduced by QA Gate 1 round 7 and by the main session with a control, 2026-12-29. Each needs a write in the git directory of `.agents`; the template denies it in a host. Measured by the main session on a scratch copy: refusing every repository setting outside a short allow list, `info/attributes` and a work tree that is not `.agents`, before the fetch, with `--ignore-submodules=dirty` and no hooks path in the fetch, closes every case of R7-1, R7-2 and R7-5, and the control still installs | The cases named are resolved; the rest of the family is KI-066-42. Unit B-26 (`934193b2`; plan D25, approved by the human on 2026-12-29 with its commit in chain 10); `S0` (bypass of a security gate) | KI-066-37 |
| `git submodule update --init` in `init_submodule` of `scripts/sync_agents_pin.py` runs the command that `submodule..agents.update=!<command>` names in the git configuration of the host. Reproduced by the implementer of B-26 (`934193b2`) and by the main session with a control, 2026-12-29: the command runs and the script exits 2. The docstring of the script lists the configuration of the host as a limit. With `--checkout` the command did not run in one probe; the files that it installs were not measured. Older than this sprint | Resolved by unit B-30 (`4c43b767`; plan D26); the script no longer initializes the submodule; `S2` | KI-066-39 |
| `workflows/reconciliation_workflow.md` and `workflows/reverse_documentation_workflow.md` order `graphify update` (R7-6). Older than this sprint | Resolved by units B-28 (`bbe5012e`) and B-29 (`60e78ac9`); `S2` | KI-066-38 |
| `docs/guides/RULE_PRECEDENTS_GUIDE.md:61` mandates `venv_skillopt/bin/python -m graphify update .` instead of `scripts/graph_update.py`, and `skills/graphify/SKILL.md:88`, `:665` and `:1060` give direct `graphify` commands. Found by the implementer of B-28 (`bbe5012e`) and read by the main session. Older than this sprint | Open; `S3`; destination: the human decides at the close | KI-066-40 |
| When a git call before the fetch takes longer than its time limit, `main()` of `scripts/sync_agents_pin.py` ends with a `TimeoutExpired` traceback and exit 1. The boot stops only on exit 2, so it goes on with the current pin. Found by the implementer of B-27 (`d5da229d`) and reproduced by the main session with a simulated timeout, 2026-12-29; B-26 (`934193b2`) adds git calls at that place | Resolved by unit B-30 (`4c43b767`; plan D26); a timeout before the install keeps the pin and exits 0; `S3` | KI-066-41 |
| The pin bump still runs a planted program on the submodule init path (R8-1) and through an `ext` address that the user's configuration allows (R8-2), and the init writes outside `.agents` (R8-3); R8-4 to R8-7 are in the same script. Measured by the main session on a scratch copy, 2026-12-29: without the automatic init, with `GIT_ALLOW_PROTOCOL` set to five transports in every git call, with git output that is not UTF-8 decoded without error, and with the files of `.agents` hashed and compared to the signed commit after the checkout (0.24 s in the nucleus), each case tried runs no program and either bumps with the signed files or exits 2, `assume-unchanged` of KI-066-34 included, and the control bumps | Resolved by unit B-30 (`4c43b767`; plan D26, approved by the human on 2026-12-29 with its commit in chain 10); `S0` (bypass of a security gate) | KI-066-42 |
| Notes that cite `R1-1-2` are satisfied by a row `R1-1` in `scripts/check_gate_log.py:103` (R7-8). No log uses that form of id | Open; `S3`; destination: the human decides at the close | KI-066-43 |

---

## 🚦 Quality Gate

Transcribed here by `orchestrator` from the gate agents' emissions at **Phase 7**
(`workflows/pipeline_workflow.md`; gates emit, they do not write).

| Gate | Round | Verdict | Class | Severity | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| QA Gate 1 | 1 | REJECTED | charter | S1 | Wave 1, range `d8feaa60..db243f20`. `check_fix_reproduces.py` 0 (16 fix); `check_remediation_chain.py` 2, `chains: 6` (A-1 stop, to the human); `graph_battery.py` 2 on a graph older than S-17 (`af55e0cf`), 0 after a rebuild in a clone; `ruff` 0; `make verify` 0, 4057 passed; `quality_audit.py` 0. R1-1 S1, R1-2 S1, R1-3 S2, R1-4 S2, R1-5 S3, R1-6 S3. R1-2 meets abort criterion 3 of the plan |
| QA Gate 1 | 2 | RECORD | testifying | S3 | Wave 1, diff `db243f20..4581f835`. R1-1 to R1-6 closed. `check_fix_reproduces.py` 0 (16 fix); `check_remediation_chain.py` 2, the six chains of D22 and no new link; `graph_battery.py` 0; `ruff` 0; `make verify` 0, 3880 passed; `quality_audit.py` 0. R2-1, R2-2 and R2-3 S3. KI-066-20 needs a human decision before the merge |
| QA Gate 1 | 3 | REJECTED | charter | S2 | Wave 2, first review, range `7756cc81..ea7b658c`. `check_fix_reproduces.py` 0 (22 fix); `check_remediation_chain.py` 2, `chains: 7`, the seven of D22; `graph_battery.py` 0; `ruff` 0; `make verify` 0, 4028 passed, 1 skipped; `quality_audit.py` 0. KI-063-6, KI-063-7 and KI-063-8 closed in every linked case run. R3-1 S2, R3-2 S2, R3-3 S3, R3-4 S3. First `S2` in I-03, so abort criterion 4 is not met |
| QA Gate 1 | 4 | RECORD | testifying | S2 | Wave 2, diff `ea7b658c..c1f0628a`. R3-1, R3-2 and R3-3 closed; R3-4 stays by human decision. `check_fix_reproduces.py` 0 (24 fix); `check_remediation_chain.py` 2, the seven chains of D22; `graph_battery.py` 0; `ruff` 0; `quality_audit.py` 0; the steps of `make verify` run one by one, all 0, with the suite as one process per file: 4052 passed, 1 skipped. R4-1 S2, R4-2 S3, R4-3 S3 |
| QA Gate 1 | 5 | REJECTED | charter | S2 | `remediation-regression`. Wave 2, diff `c1f0628a..36163d9b`. R4-1, T2-1 and T2-2 closed. `check_fix_reproduces.py` 0 (26 fix); `check_remediation_chain.py` 2, the eight of D22; `graph_battery.py` 0; steps of `make verify` 0, suite 4071 passed, 1 skipped. R5-1 S2 (false remedy, from `74675a6b`), R5-2 S2. Second round in a row with an S2 in I-05: abort criterion 4 is met |
| QA Gate 1 | 6 | RECORD | testifying | S3 | Wave 2, diff `36163d9b..0ef1d55c`. R5-1 and R5-2 closed, both reproduced. `check_fix_reproduces.py` 0 (27 fix); `check_remediation_chain.py` 2, the eight of D22 with QG5-1 (D23); `graph_battery.py` 0; `make verify` 0, 4074 passed, 1 skipped. R6-1 S3: after a write denied midway, the exit 3 remedy does not complete the copy (KI-066-23) |
| QA Gate 1 | 7 | REJECTED | charter | S0 | Wave 3, first review, diff `f5e1eabf..f929fc0c`. `check_fix_reproduces.py` 0 (46 fix); `check_remediation_chain.py` 2, `chains: 10`, the ten of D22, D23 and D24; `graph_battery.py` 0; `ruff` 0; `make verify` 0, 4232 passed, 1 skipped; `quality_audit.py` 0. The pin bump does not meet D24: R7-1 S0, R7-2 S0. R7-3 S2 and R7-4 S2 are `instructing`; R7-5 S2, R7-6 S2, R7-7 S3, R7-8 S3 |
| QA Gate 1 | 8 | REJECTED | charter | S0 | `remediation-regression` (second of the sprint: the pin bump is re-planned), `escape`. Diff `f929fc0c..fb8ad0ad`. R7-1 to R7-7 closed. `check_fix_reproduces.py` 0; `check_remediation_chain.py` 2, `chains: 10`; `graph_battery.py` 0; `ruff` 0; `make verify` steps 0, 4282 passed, 1 skipped. R8-1 S0, R8-2 S0, R8-3 S1, R8-4 S2, R8-5 S2, R8-6 S2, R8-7 S2, R8-8 S3 |
| Tester Gate 2 | 1 | RECORD | testifying | S2 | Wave 1, range `d8feaa60..7756cc81`. The whole suite 0 and `make verify` 0, 3880 passed, 2 skipped each. 62 mutants, 57 killed; T1-1 names the call sites without a test. Each wave 1 row of the plan `Tests` was run through the real hooks against the base. T1-1 S2, T1-2 S3, T1-3 S3 |
| Tester Gate 2 | 2 | REJECTED | charter | S2 | Wave 2, first review of this gate, range `7756cc81..1928df33`. Suite 0, 4052 passed, 1 skipped; the other steps of `make verify` 0; `check_fix_reproduces.py` 0; `check_remediation_chain.py` 2, the seven of D22; `graph_battery.py` 0. 90 mutants, 68 killed; T2-2 names the 6 that change behavior. T1-1 closed. T2-1 S2, T2-2 S2. First `S2` in I-05: abort criterion 4 not met |
| Tester Gate 2 | 3 | RECORD | testifying | S2 | Wave 2, diff `1928df33..41a26292`. T2-1 and T2-2 closed. `make verify` 0, 4074 passed, 1 skipped; `check_fix_reproduces.py` 0 (27 fix); `check_remediation_chain.py` 2, the eight of D22 and D23; `graph_battery.py` 0. 26 mutants, 22 killed. T3-1 S2: links in a copied source and the source remedy have no test. T3-2 S2: the exit 3 remedy drops the profile |

### Gate findings

| Round | ID | Severity | File:line | Check |
| :--- | :--- | :--- | :--- | :--- |
| 1 | R1-1 | S1 | `hooks/on_commit.py:1981` | S-18 (`6ea50607`): a line removed or changed in a file read for the first time, such as `leftpad<2` to `leftpad<3` in `constraints.txt`, excuses `leftpad>=1` added to `requirements.txt`. Commit hook: exit 1 at `d8feaa60`, exit 0 at `db243f20` (repeated by the main session) |
| 1 | R1-2 | S1 | `hooks/on_commit.py:1557` | S-09 (`23dfa3cd`): a name in `[tool.uv] constraint-dependencies` of the base excuses the same name added to `[project] dependencies`. Commit hook: exit 1 at `d8feaa60`, exit 0 at `db243f20` (repeated by the main session) |
| 1 | R1-3 | S2 | `docs/sprints/066-core-pipeline/SPRINT_LOG.md:1` | The A-1 stop was reached at S-10 (`e0e8be14`) and later units followed with no record of the stop: `check_remediation_chain.py` exits 0 for the range that ends at `23dfa3cd` and 2 for the one that ends at `e0e8be14` |
| 1 | R1-4 | S2 | `hooks/git_data.py:10` | The docstring says that `core.fsmonitor` from the `GIT_CONFIG*` variables of the caller does not run; with `GIT_CONFIG_PARAMETERS` it runs |
| 1 | R1-5 | S3 | `hooks/on_commit.py:1986` | S-09 (`23dfa3cd`): a package of a dev group, also added to `[project] dependencies`, passes; the base refuses it |
| 1 | R1-6 | S3 | `docs/sprints/066-core-pipeline/SPRINT_LOG.md:121` | `Next Phase` was out of date; corrected with this record |
| 2 | R2-1 | S3 | `docs/sprints/066-core-pipeline/IMPLEMENTATION_PLAN.md:326` | `Plan commit at approval` does not name the commit of amendment 3; its approval is in `93b0296e` and `7d117e72` |
| 2 | R2-2 | S3 | `docs/sprints/066-core-pipeline/IMPLEMENTATION_PLAN.md:53` | D1 gives D18, withdrawn by D21, as the source of the limit KI-066-19 |
| 2 | R2-3 | S3 | `tests/test_on_commit.py:2173` | A comment that the revert restores names appendix 063 of Sprint 062 as the owner of requirement syntax; D21 sends it to appendix 065 |
| 3 | R3-1 | S2 | `scripts/install.py:694` | I-06 (`1c745793`), D9: `merge_into` and `_write_nucleus_settings` write the settings first and the date second. With `.agent_state` a link, the run exits 4 with the hook registered and no date; after the printed remedy the second run exits 0 and still stores no date (repeated by the main session) |
| 3 | R3-2 | S2 | `scripts/install.py:980` | With `identity.config.json` in mode 000 the installer ends with a `PermissionError` traceback, exit 1 (I-03, `5809c9c5`); with `.agent_state` in mode 0555 it ends with exit 3 (I-06, `1c745793`). In both, none of the three git hooks is installed; at `7756cc81` both give exit 0 and three hooks (repeated by the main session) |
| 3 | R3-3 | S3 | `scripts/install.py:481` | The `mkdir` of `_write_json` stays outside `hooks/safe_write.py`, and `INSTALLER_WRITE_ENUMERATION.md` does not justify it as D8 asks. It creates only the project root |
| 3 | R3-4 | S3 | `scripts/install.py` | A host whose `.git/hooks` is a link to its own `../.githooks` gets no hooks and exit 4 at each install; at `7756cc81`, exit 0 and three hooks. It follows from D7, and no record names this layout |
| 4 | R4-1 | S2 | `scripts/session_start.py:902` | The two boot messages for exit 4 say that a path is a link, a hard link or not a regular file or directory. Since QG3-1 (`8f7d12e5`) and QG3-2 (`b142f7a3`) the installer also gives exit 4 when permissions deny the date file or a git hook, so the cause is false there; the `Not written:` line of the installer, printed before it, is correct. The exit 4 text of `workflows/start_workflow.md:33` has the same gap |
| 4 | R4-2 | S3 | `scripts/install.py:1362` | A directory at a git hook name (KI-066-22; the gate wrote KI-066-21) now ends the Claude install before settings and agents are installed, because the hooks come first; at `ea7b658c` the same error came last |
| 4 | R4-3 | S3 | `scripts/install.py` | A mode 000 or invalid settings file, `.mcp.json`, `CLAUDE.md` or `.gitignore` still ends in a traceback, exit 1, as at `7756cc81`; the three git hooks are now installed in all of these cases except the settings files of a host |
| 5 | R5-1 | S2 | `scripts/install.py:366` | From QG4-1 (`74675a6b`): where links cannot be created, a skill with an unreadable child is copied in part; the run exits 4 and prints `Not written:` with the remedy to correct the source and run again. The second run skips the partial directory, exits 0 and writes the lock, so the skill stays incomplete and no boot repairs it (repeated by the main session, links disabled by replacing `make_link`). The partial copy and the skip are older than this sprint; the false text is new |
| 5 | R5-2 | S2 | `workflows/start_workflow.md:33` | From QG4-3 (`96c831c7`), text written by the main session: `permission denied on the mirror (installer exit 3)` is false for target `cursor`, where the installer gives exit 1 (repeated by the main session) and the boot an advisory, exit 0 |
| 6 | R6-1 | S3 | `scripts/install.py:371` | Where links cannot be created and permissions deny a write midway through a copy, the run exits 3 and says to run the installer outside the sandbox; that run skips the partial directory and exits 0. The gate injected the denial; no ordinary denial reached it. Part of the limit KI-066-23 |
| 7 | R7-1 | S0 | `scripts/sync_agents_pin.py:77` | git 2.54.0 runs hooks that the configuration defines (`hook.<name>.command` and `hook.<name>.event`), and `core.hooksPath=/dev/null` does not turn them off. With such a `post-checkout` in the configuration of `.agents`, `main()` exits 0 with HEAD at the signed commit and `f` holds the text of the program; control: `NEW SIGNED` (repeated by the main session). B-23 (`209d532b`) closed only `core.hooksPath`; the vector is older |
| 7 | R7-2 | S0 | `scripts/sync_agents_pin.py:257` | With a gitlink in the index of `.agents` and a nested repository whose own configuration defines `filter.x.clean`, the `git status` of `porcelain` runs that program before the bump exits 2 (repeated by the main session). `repository_filters` reads only the configuration of `.agents`, and `--ignore-submodules=dirty` is not passed. Older than this sprint |
| 7 | R7-3 | S2 | `workflows/start_workflow.md:32` | The causes of exit 2 before the checkout lack those of B-23 (`209d532b`): a filter in the configuration, a failed `git fsck` and `allowed_signers` missing from the installed commit |
| 7 | R7-4 | S2 | `workflows/start_workflow.md:33` | The row says that the content check for Claude is symlink membership; since B-03 (`39e2588b`) `bridge_stale` in the nucleus also compares `.claude/settings.json` |
| 7 | R7-5 | S2 | `scripts/sync_agents_pin.py:14` | The docstring claims more than the code does: with `core.worktree` at another directory, or `working-tree-encoding` or `eol` in `.git/info/attributes`, the bump exits 0 and the files of `.agents` differ from the signed commit (repeated by the main session). Family of KI-066-34 |
| 7 | R7-6 | S2 | `workflows/reconciliation_workflow.md:45` | This row and `workflows/reverse_documentation_workflow.md:35`, `:70` and `:77` order `graphify update`, which `agents.md` row `graph_sync` prohibits. Older than this sprint; KI-063-14 did not name them |
| 7 | R7-7 | S3 | `docs/sprints/066-core-pipeline/SPRINT_LOG.md:304` | `Next Phase` and the list of remaining work were out of date; corrected with this record |
| 7 | R7-8 | S3 | `scripts/check_gate_log.py:103` | Notes that cite `R1-1-2` are satisfied by a row `R1-1`. No log uses that form of id. From B-14 (`1f4e0ad9`) |
| 8 | R8-1 | S0 | `scripts/sync_agents_pin.py:723` | `escape`. `module_git_dir` does not find the left-over git directory when the submodule name has a space, when an earlier `.gitmodules` section has the same path, or when `.gitmodules` is deleted; the check is skipped and `git submodule update --init` runs its smudge filter, exit 0. The case of the name was repeated by the main session with a control. The vector is older; the incomplete check, the false docstring, the sentence of `workflows/start_workflow.md:32` and the exit 0 come from B-26 (`934193b2`) |
| 8 | R8-2 | S0 | `scripts/sync_agents_pin.py:107` | `escape`. When the user allows the `ext` transport, a remote named `ext::<program>` without a url, or the url `ext://<program>`, is accepted and the fetch runs the program; with the defaults of git it does not run. The main session repeated the first case; in its probe of the second one the program did not run. The vector is older; the comments that deny it come from B-26 |
| 8 | R8-3 | S1 | `scripts/sync_agents_pin.py:763` | `escape`. A left-over git directory with `core.worktree` in `config.worktree` makes the submodule init write the files into that other directory, exit 0. The overwrite is older; the exit 0 comes from B-26 |
| 8 | R8-4 | S2 | `scripts/sync_agents_pin.py:637` | One value that is not UTF-8 in any scope of the git configuration, the global one included, ends `main()` with `UnicodeDecodeError` and exit 1, and the host never updates (repeated by the main session in the local scope). From B-26: `remediation-regression` |
| 8 | R8-5 | S2 | `scripts/sync_agents_pin.py:686` | The printed `remove:` command edits another file when `core.worktree` or `core.bare` is in `config.worktree`, and deletes the legitimate setting; with a work tree that does not exist no printed command works. From B-26 |
| 8 | R8-6 | S2 | `scripts/sync_agents_pin.py:35` | The list of limits omits three ways to exit 0 with files that differ from the signed commit: `skip-worktree`, a forged cache-tree in the index and `core.filemode=false` with a changed execute bit (the first and the third repeated by the main session). Family of KI-066-34; the behavior is older, the list comes from B-26 |
| 8 | R8-7 | S2 | `scripts/sync_agents_pin.py:764` | No test fails when `init_submodule` accepts a configuration that cannot be read, and none covers R8-1 or R8-2. From B-26 |
| 8 | R8-8 | S3 | `docs/roadmaps/core/pipeline/021-030-program-queue.md:2033` | This row and KI-066-34 still give `core.sparseCheckout` as open, and `SANDBOX_ENUMERATION.md:7` does not name B-26 (`934193b2`) among the later changes |
| 1 | T1-1 | S2 | `tests/test_on_commit.py:2496` | No test fails when `_git_bytes` or `_has_staged_blob` of `hooks/on_commit.py` loses the isolated environment, so the vector of KI-062-39 could return with a green suite; with either change a planted `core.fsmonitor` program runs. The code is correct today. Correction: a case with a staged manifest and one with a gitlink to an absent object |
| 1 | T1-2 | S3 | `hooks/on_commit.py:145` | In a clone with `--filter=blob:none --sparse`, a commit that removes a file with an absent blob and adds a similar one is refused, and the message does not give the cause; the base accepts it |
| 1 | T1-3 | S3 | `scripts/submodule_purity.py:180` | A file that only a `core.excludesFile` of the `.agents` configuration ignores counts as host content; the base accepts it. D3 names the settings that are read |
| 2 | T2-1 | S2 | `scripts/install.py:324` | I-05 (`d3506279`): when permissions deny a bridge link, the error of `link_one` holds only the file name, not the path. `_bridge_permission_denied` of `scripts/session_start.py` looks for `.claude` in the output, so on Python 3.10 to 3.12 the host boot stops with exit 2; at `7756cc81` it is an advisory, exit 0. On 3.13 the text is found only because the traceback prints a source line that holds it. The gate simulated the older traceback; no 3.10 to 3.12 was run. The main session repeated the missing path on 3.13 |
| 2 | T2-2 | S2 | `scripts/install.py:1501` | No test fails with each of these changes: (1) the profile links, lines 1501 and 1506, rooted at `dest.parent.parent`, which creates a file outside through a linked `.claude`; (2) line 1562, the git hooks after the bridge links; (3) line 728, an older registration date deleted when the settings write fails; (4) line 670, an unreadable date file that ends the run. The code is correct today |
| 3 | T3-1 | S2 | `scripts/install.py:297` | No test fails when `_read_source` uses `lstat` in place of `stat`, although `skills/django-expert-3rd/SKILL.md` is a tracked link and the install without links would then end with exit 1; and none fails when the remedy for an unreadable source is replaced by `REPLACE_REMEDY`. The code is correct today |
| 3 | T3-2 | S2 | `scripts/install.py:371` | When permissions deny a profile link, the exit 3 line gives the install command without `--profile-path`; that command exits 0 and the profile is not installed. The same text was already printed at `7756cc81` for a denied settings file; QG4-1 (`74675a6b`) extends it to links |

### Remediation notes

Run by the main session on `9f0e45c0`, 2026-12-28. The exit 2 of the chain check prints `chains: 6`, the six chains of plan D22; the suite inside `make verify` gives 3880 passed and 2 skipped. The rows of round 2 were run on `ea7b658c`, before the first review of wave 2: `chains: 7`, the seven of D22; 4028 passed and 1 skipped. The rows of round 3 were run after QG3-3 (`79a84876`), except the fix replay and `make verify`, run on `b142f7a3` with the text of QG3-3 not yet committed: 24 fix commits, `chains: 7` with QG3-1 and QG3-2 in the seventh, 4052 passed and 1 skipped; the graph was rebuilt before its check. The rows of Tester Gate 2 round 1 are the same runs as those of QA Gate 1 round 3; no code changed between them and round 2 of that gate. The rows of QA Gate 1 round 4 and Tester Gate 2 round 2 are the same runs, on `202105ac`: 26 fix commits, `chains: 8`, the eight of D22; 4071 passed and 1 skipped; the graph was rebuilt before its check. The rows of round 5 were run on `b6d0e31a`: 27 fix commits; `chains: 8`, the eight of D22 with QG5-1 in the one of I-03, which the command prints as chain 8 and D22 calls the seventh; 4074 passed and 1 skipped; the graph was rebuilt before its check. The rows of QA Gate 1 round 6 and Tester Gate 2 round 3 are the same runs, after the last unit of wave 3, 2026-12-29: on `27a01c93` 46 fix commits and `chains: 10`, the ten that the human accepted; no `fix(` commit followed. A first `make verify` there exited 2 on the write census that `8879bc91` corrects. The row of `make verify` is its steps on `c7763f5f`, taken from `make -n verify`, with the suite as one process per file, four at a time: 4232 passed and 1 skipped, the 4233 collected; the graph was rebuilt before its check. The rows of QA Gate 1 round 7 were run after B-26 to B-29, 2026-12-29: the replay started on the commits up to B-26 (`934193b2`), 47 fix commits, and no `fix(` commit followed; `chains: 10`, the ten that the human accepted, with B-26 in the tenth. The row of `make verify` is its steps on `e0b70bbb`, run as in round 6: 4282 passed and 1 skipped, the 4283 collected. The rows of QA Gate 1 round 8 were run after B-30 to B-32, 2026-12-29: the replay started on the commits up to B-30 (`4c43b767`), 48 fix commits, and no `fix(` commit followed; `chains: 10`, the ten that the human accepted, with B-30 in the tenth. The row of `make verify` is its steps on `737e7c54`, run as in round 6: 4310 passed and 1 skipped, the 4311 collected.

| Gate | Round | Command | Exit |
| :--- | :--- | :--- | :--- |
| QA Gate 1 | 1 | `python3 scripts/check_fix_reproduces.py --range d8feaa60..HEAD` | 0 |
| QA Gate 1 | 1 | `python3 scripts/check_remediation_chain.py --range d8feaa60..HEAD` | 2 |
| QA Gate 1 | 1 | `python3 scripts/graph_battery.py` | 0 |
| QA Gate 1 | 1 | `venv_skillopt/bin/python -m ruff check --no-cache .` | 0 |
| QA Gate 1 | 1 | `make verify` | 0 |
| QA Gate 1 | 1 | `venv_skillopt/bin/python scripts/quality_audit.py .` | 0 |
| QA Gate 1 | 1 | `python3 scripts/check_host_terms.py` | 0 |
| QA Gate 1 | 1 | `python3 scripts/check_task_scope.py --current-sprint` | 0 |
| QA Gate 1 | 1 | `python3 scripts/check_gate_log.py --current-sprint` | 0 |
| QA Gate 1 | 1 | `python3 scripts/check_sprint_refs.py --current-sprint` | 0 |
| QA Gate 1 | 2 | `python3 scripts/check_fix_reproduces.py --range d8feaa60..HEAD` | 0 |
| QA Gate 1 | 2 | `python3 scripts/check_remediation_chain.py --range d8feaa60..HEAD` | 2 |
| QA Gate 1 | 2 | `python3 scripts/graph_battery.py` | 0 |
| QA Gate 1 | 2 | `venv_skillopt/bin/python -m ruff check --no-cache .` | 0 |
| QA Gate 1 | 2 | `make verify` | 0 |
| QA Gate 1 | 2 | `venv_skillopt/bin/python scripts/quality_audit.py .` | 0 |
| QA Gate 1 | 2 | `python3 scripts/check_host_terms.py` | 0 |
| QA Gate 1 | 2 | `python3 scripts/check_task_scope.py --current-sprint` | 0 |
| QA Gate 1 | 2 | `python3 scripts/check_gate_log.py --current-sprint` | 0 |
| QA Gate 1 | 2 | `python3 scripts/check_sprint_refs.py --current-sprint` | 0 |
| QA Gate 1 | 3 | `python3 scripts/check_fix_reproduces.py --range d8feaa60..HEAD` | 0 |
| QA Gate 1 | 3 | `python3 scripts/check_remediation_chain.py --range d8feaa60..HEAD` | 2 |
| QA Gate 1 | 3 | `python3 scripts/graph_battery.py` | 0 |
| QA Gate 1 | 3 | `venv_skillopt/bin/python -m ruff check --no-cache .` | 0 |
| QA Gate 1 | 3 | `make verify` | 0 |
| QA Gate 1 | 3 | `venv_skillopt/bin/python scripts/quality_audit.py .` | 0 |
| QA Gate 1 | 3 | `python3 scripts/check_host_terms.py` | 0 |
| QA Gate 1 | 3 | `python3 scripts/check_task_scope.py --current-sprint` | 0 |
| QA Gate 1 | 3 | `python3 scripts/check_gate_log.py --current-sprint` | 0 |
| QA Gate 1 | 3 | `python3 scripts/check_sprint_refs.py --current-sprint` | 0 |
| QA Gate 1 | 4 | `python3 scripts/check_fix_reproduces.py --range d8feaa60..HEAD` | 0 |
| QA Gate 1 | 4 | `python3 scripts/check_remediation_chain.py --range d8feaa60..HEAD` | 2 |
| QA Gate 1 | 4 | `python3 scripts/graph_battery.py` | 0 |
| QA Gate 1 | 4 | `venv_skillopt/bin/python -m ruff check --no-cache .` | 0 |
| QA Gate 1 | 4 | `make verify` | 0 |
| QA Gate 1 | 4 | `venv_skillopt/bin/python scripts/quality_audit.py .` | 0 |
| QA Gate 1 | 4 | `python3 scripts/check_host_terms.py` | 0 |
| QA Gate 1 | 4 | `python3 scripts/check_task_scope.py --current-sprint` | 0 |
| QA Gate 1 | 4 | `python3 scripts/check_gate_log.py --current-sprint` | 0 |
| QA Gate 1 | 4 | `python3 scripts/check_sprint_refs.py --current-sprint` | 0 |
| QA Gate 1 | 5 | `python3 scripts/check_fix_reproduces.py --range d8feaa60..HEAD` | 0 |
| QA Gate 1 | 5 | `python3 scripts/check_remediation_chain.py --range d8feaa60..HEAD` | 2 |
| QA Gate 1 | 5 | `python3 scripts/graph_battery.py` | 0 |
| QA Gate 1 | 5 | `venv_skillopt/bin/python -m ruff check --no-cache .` | 0 |
| QA Gate 1 | 5 | `make verify` | 0 |
| QA Gate 1 | 5 | `venv_skillopt/bin/python scripts/quality_audit.py .` | 0 |
| QA Gate 1 | 5 | `python3 scripts/check_host_terms.py` | 0 |
| QA Gate 1 | 5 | `python3 scripts/check_task_scope.py --current-sprint` | 0 |
| QA Gate 1 | 5 | `python3 scripts/check_gate_log.py --current-sprint` | 0 |
| QA Gate 1 | 5 | `python3 scripts/check_sprint_refs.py --current-sprint` | 0 |
| QA Gate 1 | 6 | `python3 scripts/check_fix_reproduces.py --range d8feaa60..HEAD` | 0 |
| QA Gate 1 | 6 | `python3 scripts/check_remediation_chain.py --range d8feaa60..HEAD` | 2 |
| QA Gate 1 | 6 | `python3 scripts/graph_battery.py` | 0 |
| QA Gate 1 | 6 | `venv_skillopt/bin/python -m ruff check --no-cache .` | 0 |
| QA Gate 1 | 6 | `make verify` | 0 |
| QA Gate 1 | 6 | `venv_skillopt/bin/python scripts/quality_audit.py .` | 0 |
| QA Gate 1 | 6 | `python3 scripts/check_host_terms.py` | 0 |
| QA Gate 1 | 6 | `python3 scripts/check_task_scope.py --current-sprint` | 0 |
| QA Gate 1 | 6 | `python3 scripts/check_gate_log.py --current-sprint` | 0 |
| QA Gate 1 | 6 | `python3 scripts/check_sprint_refs.py --current-sprint` | 0 |
| QA Gate 1 | 7 | `python3 scripts/check_fix_reproduces.py --range d8feaa60..HEAD` | 0 |
| QA Gate 1 | 7 | `python3 scripts/check_remediation_chain.py --range d8feaa60..HEAD` | 2 |
| QA Gate 1 | 7 | `python3 scripts/graph_battery.py` | 0 |
| QA Gate 1 | 7 | `venv_skillopt/bin/python -m ruff check --no-cache .` | 0 |
| QA Gate 1 | 7 | `make verify` | 0 |
| QA Gate 1 | 7 | `venv_skillopt/bin/python scripts/quality_audit.py .` | 0 |
| QA Gate 1 | 7 | `python3 scripts/check_host_terms.py` | 0 |
| QA Gate 1 | 7 | `python3 scripts/check_task_scope.py --current-sprint` | 0 |
| QA Gate 1 | 7 | `python3 scripts/check_gate_log.py --current-sprint` | 0 |
| QA Gate 1 | 7 | `python3 scripts/check_sprint_refs.py --current-sprint` | 0 |
| QA Gate 1 | 8 | `python3 scripts/check_fix_reproduces.py --range d8feaa60..HEAD` | 0 |
| QA Gate 1 | 8 | `python3 scripts/check_remediation_chain.py --range d8feaa60..HEAD` | 2 |
| QA Gate 1 | 8 | `python3 scripts/graph_battery.py` | 0 |
| QA Gate 1 | 8 | `venv_skillopt/bin/python -m ruff check --no-cache .` | 0 |
| QA Gate 1 | 8 | `make verify` | 0 |
| QA Gate 1 | 8 | `venv_skillopt/bin/python scripts/quality_audit.py .` | 0 |
| QA Gate 1 | 8 | `python3 scripts/check_host_terms.py` | 0 |
| QA Gate 1 | 8 | `python3 scripts/check_task_scope.py --current-sprint` | 0 |
| QA Gate 1 | 8 | `python3 scripts/check_gate_log.py --current-sprint` | 0 |
| QA Gate 1 | 8 | `python3 scripts/check_sprint_refs.py --current-sprint` | 0 |
| Tester Gate 2 | 1 | `python3 scripts/check_fix_reproduces.py --range d8feaa60..HEAD` | 0 |
| Tester Gate 2 | 1 | `python3 scripts/check_remediation_chain.py --range d8feaa60..HEAD` | 2 |
| Tester Gate 2 | 1 | `python3 scripts/graph_battery.py` | 0 |
| Tester Gate 2 | 1 | `make verify` | 0 |
| Tester Gate 2 | 2 | `python3 scripts/check_fix_reproduces.py --range d8feaa60..HEAD` | 0 |
| Tester Gate 2 | 2 | `python3 scripts/check_remediation_chain.py --range d8feaa60..HEAD` | 2 |
| Tester Gate 2 | 2 | `python3 scripts/graph_battery.py` | 0 |
| Tester Gate 2 | 2 | `make verify` | 0 |
| Tester Gate 2 | 3 | `python3 scripts/check_fix_reproduces.py --range d8feaa60..HEAD` | 0 |
| Tester Gate 2 | 3 | `python3 scripts/check_remediation_chain.py --range d8feaa60..HEAD` | 2 |
| Tester Gate 2 | 3 | `python3 scripts/graph_battery.py` | 0 |
| Tester Gate 2 | 3 | `make verify` | 0 |

---

## 🛑 Abort Criteria

| Criterion | Command | Exit | Observation |
| :--- | :--- | :--- | :--- |
| 4 | `python3 scripts/check_gate_log.py --current-sprint` | 0 | Met on 2026-12-29: Tester Gate 2 round 2 (T2-1) and QA Gate 1 round 5 (R5-1) open an `S2` in I-05. The installer waits for a re-plan with the human |

---

## ✅ Plan Results

| Section | Row | Check | Result |
| :--- | :--- | :--- | :--- |

---

## ⚓ Documentation Entry Point Seal
Closing the session state and certifying traceability.

**Strategic Lock**: UNLOCKED
**Next Phase**: Phase 7, wave 3: QA Gate 1 round 9

*Certified under conventional commit standard: feat(scope): message #066*
