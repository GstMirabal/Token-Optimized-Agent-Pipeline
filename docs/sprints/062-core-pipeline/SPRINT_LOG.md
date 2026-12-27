# 📝 Sprint Log: #062
**Session Tracker**: `52ac9376-8291-4c67-863b-a56852822800` (session 144), tool `claude-code`, delegation `native`
**Role Active**: Orchestrator

---

## 🚦 Session Metadata
| Parameter | Value |
| :--- | :--- |
| **Active Layer** | `core-pipeline` |
| **Strategic Goal** | `external-skill-intake-and-signed-release`, as defined in `IMPLEMENTATION_PLAN.md` of this directory |
| **Intelligence State** | Certified (`intelligence_certified: YES` in `docs/active_state.json`) |
| **Start Time** | 2026-12-22T04:44:27Z |
| **Branch** | `ai-sprint/062` |
| **Base Commit** | `a3afca1b` on `main` |

---

## 🏁 Sprint Progression
Tracking of atomic goals achieved during the session.

- [x] **Phase 1, Planning** (2026-12-22)
    - `[x]` Plan drafted.
    - `[x]` Human decisions of 2026-12-22 recorded in plan rows D1, D2, D5, D7, D8 and D10.
- [x] **Phase 2, Environment**
    - `[x]` `check_venv_relocatable.py` exit 0.
    - `[x]` `install_lock.py check` exit 0.
    - `[x]` No Docker container and no database touched.
- [x] **Phase 3, Roadmap Drafting** (2026-12-22)
    - `[x]` Branch `ai-sprint/062` created.
    - `[x]` Four `deploy-notes/061` commits cherry-picked as `cbc8f07b`, `644d50c4`, `37062c94` and `e0cfecac`; `git cherry ai-sprint/062 deploy-notes/061` marked all four `-`.
    - `[x]` `open-sprint --id 62` exit 0.
    - `[x]` Plan extracted to `IMPLEMENTATION_PLAN.md` and committed.
    - `[x]` Initial Roadmap recorded in this log; five plan inconsistencies it exposed fixed in the plan before approval (D3 check subset, D5, shared files, G-05 split into G-05 and G-22, abort criterion 3).
- [x] **Phase 4, Assignment and Rule Audit** (2026-12-22)
    - `[x]` `agent_assignment.md`, `skill_assignment.md` and `task_scope.md` written for the 60 units.
    - `[x]` Six audit rounds; round 3 stopped by clause (c), human re-plan of the release, round 6 without findings.
    - `[x]` Human decisions of 2026-12-22: option A of `RV-62-12` (plan D11) and the re-plan of `RV-62-16` (plan D9).
- [x] **Phase 5, Approval Gate** (2026-12-22): explicit Human OK for Sprint 062 on plan commit `7a9d0c67`.
- [ ] **Phase 6, Execution** (in progress)
    - `[x]` Second human re-plan (2026-12-22): the nucleus keeps the broker for push, pull request, status and merge; 56 units; audit round 7 opened `RV-62-23` to `RV-62-34`.
    - `[x]` Hotfix `H-011` (human, 2026-12-22) takes `RV-62-23` out of G-11: the broker runs `git` only in a private repository; branch `hotfix/H-011`, pull request 106, merged as `996723df` and brought into this branch. The human reinstalled the broker at `996723df` on 2026-12-22 (installed file equal to the commit by SHA-256). The human confirmed on 2026-12-22 (session 145) that Claude Code was restarted after the reinstall; `RV-62-23` is closed.
    - `[x]` S-02 landed as `36db3d27`.
    - `[x]` Audit round 9 opened `RV-62-41` to `RV-62-46`; the human approved the six fixes and the new unit S-26 (2026-12-22); 57 units.
    - `[x]` S-26 landed as `158c694a`; `make verify` exits 0 with it (2525 tests passed).
    - `[x]` Audit rounds 10 and 11: `RV-62-47` fixed, no `S0`-`S2` open; `RV-62-48` (S3) applied by human decision of 2026-12-22.
    - `[x]` S-03 landed as `073ddad3`; `make verify` exits 0 with it (2526 tests passed).
    - `[x]` P-02 measured in `RELEASE_MEASUREMENT.md`: A1 and A2 `PASS`. The human created the environment `release` on 2026-12-22. Open point for G-16: `can_admins_bypass` is `true`.
    - `[x]` S-04 (`0b9cd43a`), S-05 (`831b4bd8`), S-06 (`56eaef49`), S-07 (`b84ebbc7`) and S-09 (`9f84260f`) landed; every step of `make verify` exits 0 with them (2540 tests passed, steps run concurrently).
    - `[x]` The human approved the new unit S-27 and the extension of C-07 (2026-12-22); 58 units.
    - `[x]` Audit rounds 12 and 13: `RV-62-49` to `RV-62-52` opened and closed.
    - `[x]` S-27 landed as `0614090a` and S-08 as `e7279ea1`; every step of `make verify` exits 0 with them (2545 tests passed); 33 skills remain.
    - `[x]` S-11 landed as `7b17bd6d`: 17 external skills measured, no compromise indicator. Nine of the ten unmarked skills match an author commit; the main session repeated the nine tree comparisons with `git rev-parse`. The human confirmed the table on 2026-12-22 (session 146): 15 kept, `nodejs-best-practices` and `skills-samples-3rd` deleted.
    - `[x]` Unit S-28 deletes `skills/skills-samples-3rd`, which no unit covered; S-22 marks a kept skill without a match as a modified copy; 59 units.
    - `[x]` Audit rounds 14 and 15: `RV-62-53` opened and closed; human approval of 2026-12-22.
    - `[x]` S-10 (`208d94d1`), S-12 (`5f7b161f`), S-13 (`695a09a3`), S-14 (`48c09a55`), S-15 (`9ec2bbc2`), S-16 (`0450c395`), S-17 (`3425aab6`), S-18 (`00a8cf79`), S-19 (`374b2bf9`), S-20 (`d803a011`), S-21 (`fa2e360e`) and S-28 (`609549f0`) landed: nine skills renamed to `-3rd` with the tree ids of `SKILL_PROVENANCE.md`, two deleted, 31 skills remain. Every step of `make verify` exits 0 with them (2545 tests passed, steps and test files run in concurrent parts).
    - `[x]` `skills/graphify`, which S-11 left out, measured: its single file is identical to the author's at `461e346f`, full reading without indicators. The human approved keeping it and five units (2026-12-23); S-34 was added for the name exception; 65 units.
    - `[x]` Audit round 16 opened `RV-62-54` to `RV-62-61`; fixed in the plan: S-25 stops installing `skills/graphify` as a separate skill, S-34 edits the rule and not the ADR. Round 17 closed the eight and opened two S3; the human approved on 2026-12-23.
    - `[x]` S-29 (`8649d0d3`), S-30 (`2f95b481`), S-31 (`2595be75`), S-34 (`0ce46e6a`), S-32 (`78e7546f`) and S-33 (`ca725e28`) landed. `check_fix_reproduces.py` exits 0 on S-32. Every step of `make verify` exits 0 with them (2573 tests passed, steps and test files run in concurrent parts). The session is suspended after S-33, as planned; next S-22.
    - `[x]` S-22 (`adf1e3ed`), S-23 (`ccabf640`), S-24 (`702e8a4a`) and S-25 (`9a3fc304`) landed on 2026-12-23 (session 147); blocks P and S are complete. Each done-criterion was run by the main session. Every step of `make verify` exits 0 with them (2632 tests passed, steps and test files run in concurrent parts). S-24 also corrects one stale sentence in `NOTICE.md` and one in `README.md`. The session is suspended after S-25, as planned. The human decided on 2026-12-23 that KI-062-12 to KI-062-19 come before block G: next, a re-plan that gives them units, its audit and the human approval; then G-01.
    - `[x]` Session 148 (2026-12-23) wrote the re-plan of KI-062-12 to KI-062-19: units S-35 to S-40. KI-062-12 to KI-062-15 were reproduced in throwaway repositories. Audit round 18 opened `RV-62-65` to `RV-62-74`; fixed in the plan, with a new unit S-41 for the host graph; 72 units. Round 19 closed the ten and opened `RV-62-75` to `RV-62-79`; fixed: S-39 covers `claude` only, and KI-062-20 and KI-062-21 are recorded. Round 20 closed the five and opened `RV-62-80` to `RV-62-82`; it is the third round in a row with an S0-S2, so the loop stopped (clause c). The human decided on 2026-12-23 that S-39 also stops the boot from deleting the profile copies of Cursor; the three are fixed. Round 21 opened `RV-62-83` and `RV-62-84`, both fixed in S-39, and KI-062-22 was recorded. Round 22 opened `RV-62-85` and `RV-62-86`, both fixed in the text of the `CHANGELOG.md` row and of S-39. Round 23 closed both and opened two S3 (`RV-62-87`, `RV-62-88`), which closes the loop. The human approved S-35 to S-41 and their execution on 2026-12-23, with both S3 applied. S-35 (`9c107067`), S-36 (`73edb6fd`), S-37 (`a7c48a4f`), S-41 (`2e907e3e`), S-38 (`23971d56`), S-39 (`596953f0`) and S-40 (`9b28e918`) landed the same day; blocks P and S are complete again. The main session ran the done-criterion of each unit. At `9b28e918`, `make verify` exits 0 (2744 tests passed) and `check_fix_reproduces.py --range 946e72d0..HEAD` reports 6 `fix(` commits and 0 violations. KI-062-23 and KI-062-24 were recorded; the human sent both to appendix 065 on 2026-12-23. The session is suspended after S-40, as planned. Next: G-01.
    - `[x]` Session 149 (2026-12-23) landed G-01 (`e7b8e3f8`), G-02 (`c869b1e6`), G-03 (`32964086`), G-04 (`9c521e4b`) and G-05 (`eb087af8`). The main session ran the done-criterion of each unit. At `eb087af8`, `make verify` exits 0 (2763 tests passed) and `check_fix_reproduces.py --range 4dd5bcdf..HEAD` reports 2 `fix(` commits and 0 violations. Not measured: G-02 against a real signed binary on macOS, G-03 against the real `claude mcp add`, G-05 in a real host. The session is suspended after G-05, as planned. Next: G-06 and G-07 (group K-3).
    - `[x]` Session 150 (2026-12-23) landed G-06 (`5af6c80a`) and G-07 (`83ac27cc`), group K-3. The main session read both documents against D7 to D13 and ran the done-criteria. In G-06 it removed the claim that `scripts/install.py` checks tag signatures, which the code does not do, and added `actions/setup-python` for the preflight job. In G-07 it added the amendment of `ADR-0025` D3 and D6-detail (place of the tag-signing key, D8) and the text `Amended by ADR-0040` in the ten amended rows of five ADRs. At `83ac27cc` every step of `make verify` exits 0 (2763 tests passed, steps and test files run in concurrent parts). KI-062-25 and KI-062-26 were recorded. Next: G-08.
    - `[x]` Session 151 (2026-12-23) landed G-08 (`d2c3be43`), first unit of the segment that closes at G-21. The commit also updates the script count of `README.md`, which `check_readme_counts.py` requires. The main session read both files and ran the 22 static steps of `make verify`, `tests/test_installer.sh` and the 103 test files in concurrent parts: all exit 0, 2800 tests passed. Against the real `origin`, the script refused the sprint tip with exit 2, because it is not the tip of `main`; the pass case ran only against a local bare repository. G-09 must read the version and the body with the same rules: lines split on `\n` with a trailing `\r` removed, a section ends at the next line that starts with `## [`, and a heading is `## [X.Y.Z]` followed by nothing or by whitespace and text. `verify_references.py` exits 0 although `.github/workflows/release.yml` does not exist, so it does not prove the `invoked_by` target. The same session landed G-09 (`b718aab8`). The main session read the whole workflow against D7 to D9 and repeated the full verification: every step exits 0, 2857 tests passed. The pinned SSH host key equals the ed25519 key of `https://api.github.com/meta`, read on 2026-12-23. The secrets of the environment are named `RELEASE_SIGNING_KEY` and `RELEASE_DEPLOY_KEY`; G-16 must use these names. The Release body is the section text without its heading line, as in the Release of `v4.44.0`. The implementer ran the signing step by hand with a throwaway key (tag created and verified; existing tag, untrusted key and empty secret refused). Not run: the workflow on GitHub, the push with a deploy key, `gh release create`, and the two parsing steps under gawk or mawk, which CI on Ubuntu runs first in the pull request. The same session landed G-11 (`94977e29`). The implementer wrote the different-trees test first and it failed on the old code with `DID NOT RAISE BrokerRefusal`, which reproduces the defect that the plan marks `unverified`. The main session read the diff and repeated the full verification: every step exits 0, 2922 tests passed. On the real repository, `GET /git/trees/{commit}` for the tip of `main` returned the same `.github` tree SHA as `git rev-parse` (read on 2026-12-23). Not run: `merge_pr` against GitHub. The installed broker is unchanged, so D11 has no effect until the human reinstalls it (D12). Until G-12 and G-14 to G-19 land, the documents still name the two removed tools. The same session landed G-12 (`6eeaf9fe`). The profile of `doc_orchestrator` allows no check command, so the main session ran them: the 22 static steps of `make verify` exit 0, `tests/test_github_broker.py` passes and `rg -n push_tag` gives only the withdrawal line. The unit also corrected false Sprint 060 claims in the blueprint, among them that `scripts/install.py` checks tag signatures and that `BROKER_MEASUREMENT.md` does not exist. For KI-062-25 the main session measured, without credentials, on the failed run `50806897472`: the public API gives the failing job and step, and the log endpoint answers `403`. The human decided KI-062-25 and the same session landed G-14 (`a3164b51`). The step `github_release` no longer exists: `release_tagging` covers tag and Release and keeps its name because `ADR-0032` and `ADR-0037` cite it. The main session added two corrections to the unit: the seal calls (2) and (3) of `ledger_seal` run again after `origin/main` is merged into the branch, and `docs/architecture/RELEASE_BLUEPRINT.md` no longer names the removed step. Every step of `make verify` exits 0, 2922 tests passed. The new procedure has not been run: its first use is the Sprint 062 deployment. The same session landed G-15 (`8d307cc1`) with two commands instead of one, because the reply of `/rulesets` does not say which branches a ruleset applies to; `/rules/branches/main` does. Both filters were run with `curl` and `jq` on the real repository on 2026-12-23: 27970975 for `main`, 27267601 and 29565367 for tags. The `gh` form was not run. The static steps of `make verify` exit 0 and the test files that read the workflows pass (649 tests). The same session landed G-23 (`49cf6b6f`): option `--creation-bypass-actor`, `DeployKey` or `Integration:<actor_id>`, repeatable. `check_fix_reproduces.py` confirms that its test fails on the parent, which reproduces the defect the plan marks `unverified`. With the option the check also requires an active creation ruleset and another active tag ruleset that is not one. Every step of `make verify` exits 0, 2976 tests passed. Declared limits for G-16 and G-24: the check does not read `conditions.ref_name`, so the human step must confirm the pattern `refs/tags/v*`; the shape GitHub returns for a `DeployKey` actor is not measured, because no deploy key exists yet. On 2026-12-24 the human decided KI-062-26 and the same session landed G-16 (`ae42e459`): Phase 10 `release_environment` of the hardening workflow, with 12 human steps. The read filters for the environment, its branch policy and the ruleset pattern were run with `curl` and `jq` on the real repository; the `gh` options were checked in its help; a throwaway key kept its exact bytes through the `printf` form that `release.yml` uses. No human step was run. Not checked: whether GitHub offers required reviewers on a private repository in every plan, so step (3) stops when the rule is missing. The static steps of `make verify` exit 0 and the test files that read workflows pass (670 tests). The same session landed G-17 (`d932b71e`). Section 3.8 of the setup guide starts only when the step `Push` of `release.yml` created the tag, because `verify-tag` also accepts a tag that the installed broker signed with the same key. The tool-list command was run against the repository copy with a dummy configuration, not against an installed copy; no registration command at local scope was run. The four `rg` criteria of the plan row hold, the static steps of `make verify` exit 0 and the related test files pass (251 tests). The same session landed G-18 (`cde7e81e`): `rg -c release.yml` gives 1, `check_model_tiers.py` and the static steps of `make verify` exit 0, and the test files that name the profiles pass (1316 tests). The three prohibited acts are instructions to the profile, not a barrier. The same session landed G-19 (`70f42138`). The review limited the three prohibitions to the nucleus, because hosts load this rule and `ADR-0040` decides nothing about their workflows. `rg -n "until Sprint 062"` exits 1, the static steps of `make verify` exit 0 and the test files that name the rules pass (638 tests before that three-word correction, 209 after it). The same ambiguity in `agents/devops_agent.md` was corrected in `149f84e9` (KI-062-27). The same session landed G-24 (`8afff54c`). Its review found that Phase 9 step (5) of the hardening workflow read the rulesets only through the MCP server that `ADR-0040` withdraws from the nucleus; `3631ade2` adds a `gh api` export. The export was run with `curl` in place of `gh`, in bash and zsh: one JSON list with the 3 rulesets, and the check exits 2 because an anonymous read has no `bypass_actors`. The static steps of `make verify` exit 0 and the test files that read workflows or blueprints pass (890 tests). KI-062-28 recorded and closed. The same session landed G-21 (`3a814fdb`), which ends block G and the segment. `check_fix_reproduces.py` confirms that its test fails on the parent, which reproduces the defect the plan marks `unverified`. The exit code stays 0 and the pin is kept; the script never runs the forced fetch. With real signed tags, the printed step moves the pin only when the newest tag is signed by a listed key. Not checked: a git that prints translated messages, because this one has no translations. Every step of `make verify` exits 0, 2985 tests passed. Next: C-01.
    - `[x]` Session 152 (2026-12-24) landed C-01 (`721d16e8`), first unit of block C. The main session read both rows against `scripts/detect_drift.py` and `scripts/session_start.py`. Nine document checks of `make verify` exit 0 and the test files that read the workflows pass (713 tests); the whole `make verify` was not run. The `bridge_check` row is longer than before. KI-062-29 recorded. The same session landed C-02 (`fa84cab2`), C-03 (`24daef9f`) and C-04 (`4b47fb23`): text only, the code that recognises old squash merges is unchanged. C-05 (`7312567c`) and C-06 (`0ff4a3ea`) make both gate checks refuse, from sprint 62 on, missing or repeated rounds and a gate row inside an HTML comment. Run on the 061 log before `9027b43`, `round_findings` names the hidden Tester rounds 3 and 4; the current logs of 058 to 062 give no finding. Declared limit: a last round that was never written cannot be detected. C-07 (`b5ff8df6`) also describes those two checks in Phase 7, which C-05 and C-06 had left incomplete. C-08 (`ea1505a4`): the case is reachable from the command line, with a Status cell such as `✅ done`. `check_fix_reproduces.py` confirms the test of C-05, C-06 and C-08 on its parent. The human approved unit C-10 (`364dceb9`, KI-062-29). C-09 (`334cbab8`) wrote the measured state of appendix 062 and appendices 063 to 065. Audit round 24 of C-10 opened two `S2` and three `S3`; the human added C-11 and C-12, 75 units. Round 25 opened two `S2` and four `S3`, applied in the plan. Round 26 opened one `S2` and one `S3`, applied. Round 27 opened one `S2` (RV-62-102), the third round in a row, so clause (c) stops the loop. The human approved narrowing the C-10 criterion, the message change of C-12 and the execution of C-10 to C-12 if round 28 opens no `S0`-`S2`. Round 28 opened none. C-10 (`c1c6379d`), C-11 (`42cb3704`) and C-12 (`503db1eb`) landed: the 75 units have a commit. The main session read C-10 against `run_boot`, `_bridge_triage` and `scripts/sync_agents_pin.py`. C-12 also names in its docstring the missing-script exit `2`, which no plan row asked for. KI-062-30 and KI-062-31 recorded. The whole `make verify` exits 0 at `fc500089` (3015 tests), and `check_fix_reproduces.py` confirms the four `fix(` commits of block C. The human sent KI-062-01 and KI-062-30 to appendix 063 and KI-062-31 to appendix 064. QA round 1 rejects (R1-1 to R1-6). Three remediation chains reach the A-1 stop: hotfix H-011; S-27, S-32 and S-35 in `hooks/on_commit.py`; S-39 and C-12 in `scripts/session_start.py`. No code of those blocks changes until the human decides. R1-1 and R1-4 fixed (QG1-1 `0ecd4bea` to QG1-5 `2f6e1ef2`); R1-2 closed by rebuilding the local graph; the gate commands ran at `2f6e1ef2`. The human accepted the three chains as they are (`task_scope.md`, section `A-1 stop of QA round 1`), which closes R1-3. QA round 2 is `RECORD` (R2-1 `S3`). Tester round 1 is `RECORD` with two `S2` in `hooks/on_commit.py` (T1-1, T1-2), reproduced by the main session. That file carries an accepted A-1 chain, so a new fix needs a human decision: the human chose to fix T1-1 to T1-4 before the deployment (QG1-6). QG1-6 (`b67a584f`) and QG1-7 (`ae69c3ea`) landed, and the gate commands ran at `ae69c3ea` (`make verify` 0, 3036 tests). KI-062-32 recorded. QA round 3 is `RECORD` with one `S2` that QG1-6 introduced (R3-1), reproduced by the main session. The human chose to fix R3-1 and KI-062-32 before the deployment (QG3-1). QG3-1 (`a0805c47`) landed; over the seven commits of the history that touch a manifest, no verdict changes. The gate commands ran at `a0805c47` (`make verify` 0, 3064 tests). KI-062-33 recorded. QA round 4 is `RECORD` with two `S2` that QG3-1 introduced (R4-1, R4-2), reproduced by the main session. The human chose to fix R4-1 to R4-4 before the deployment (QG4-1) and sent KI-062-33 to appendix 063. QG4-1 (`642da04c`) landed. The main session compared its parser with pip 26.0.1 over generated requirements files: of 53514 that pip accepts, 60 differ, in meaningless lines or in limits that the docstrings state. A line with 20000 consecutive spaces takes 5 seconds to parse. The gate commands ran at `642da04c` (`make verify` 0, 3195 tests). QA round 5 is `RECORD` with three `S2` in the parser of requirements files (R5-1 to R5-3), reproduced by the main session. In a scratch copy, the name rule of `a3afca1b` applied to the blobs that QG1-6 reads gave the verdict of `a3afca1b` in 25 of 27 cases; the other two are additions in UTF-16 and behind a byte order mark, now refused. The human chose that rule (QG5-1) and sent the parser to appendix 063. QG5-1 (`676cbdd0`) and QG5-2 (`51f61ba5`) landed. Against `a3afca1b` the verdict is the same in the eight commits of the history that touch a manifest. In constructed cases it differs for additions hidden by an encoding or a git setting (now refused), a renamed manifest and a changed `--index-url=` line (now pass), and two mixed changes where the old diff text cancelled a new line (now refused). The gate commands ran at `51f61ba5` (`make verify` 0, 3077 tests). QA round 6 is `RECORD`: no `S0` to `S2` in the hook; R6-1, a sentence of the roadmap, is fixed by QG6-1 (`1c866369`) and R6-2 stays noted. Tester round 2 is `RECORD` with one `S2` that is also in `a3afca1b` (T2-1, KI-062-34). The human chose to fix it before the deployment (QG7-1). QG7-2 (`b7ed4d83`) and QG7-1 (`a65b607e`) landed. The commit hook now also judges a nested repository or another clone when the session is in it. The gate commands ran at `a65b607e` (`make verify` 0, 3115 tests). KI-062-35 recorded. A first dispatch of QA round 7 ended on a usage limit without a verdict. The second is `REJECTED` with `S0`: QG7-1 lets the commit hook run git inside a repository that the agent configures (R7-1). The main session reproduced R7-1, R7-5 and KI-062-36 in throwaway repositories, and there a command that always runs from the project root closes R7-1 and KI-062-36. The human chose to fix both `S0` before the deployment (QG8-1 to QG8-5). QG8-1 to QG8-4 landed (`c4b2bf13`, `91de1bbd`, `300b69e7`, `c8ae9ade`), and the enumeration of QG8-5 found five more vectors, `V1` to `V5` (KI-062-38, KI-062-39). The human chose to fix `V2` to `V5` (QG9-1 to QG9-5) and to send `V1` to appendix 063. QG9-1 to QG9-6 landed (`9261a995`, `eef54ae3`, `dc6ad017`, `9c182111`, `03d878a6`, `bdbe609a`). The gate commands ran at `9c182111` (`make verify` 0, 3238 tests, 2 skipped). KI-062-40 recorded. QA round 8 is `REJECTED`: R7-1 to R7-5 are fixed, and it found one more older vector in the commit hook (R8-1, KI-062-41). The human chose to fix R8-1, R8-3 and R8-5 (QG10-1 to QG10-4) and to send KI-062-40 to appendix 063. QG10-1 to QG10-4 landed (`16e4cb9b`, `2f6756e7`, `8e084522`, `e52a261b`). At `8e084522` the whole pytest suite passes, run in four parts (3288 passed, 2 skipped); `make verify` has not run since. KI-062-42 recorded. The human chose to fix KI-062-42 (QG11-1). QG11-1 landed (`8545c11d`). The gate commands ran there (`make verify` 0, 3293 tests, 2 skipped). QA round 9 is `RECORD`, with no new `S0` or `S1`; R9-1 fixed by QG12-1 (`53493761`). Tester round 3 is `RECORD`, with no new `S0` or `S1`; T3-1 to T3-3 recorded as KI-062-43 to KI-062-45. Next: human decision on them and on KI-062-35, then Phase 8.
- [x] **Phase 7, Quality Gate** (QA round 1 rejected, round 2 `RECORD`, 2026-12-24; Tester round 1 `RECORD`, two `S2` fixed; QA round 3 `RECORD`, one `S2` fixed; QA round 4 `RECORD`, two `S2` fixed; QA round 5 `RECORD`, three `S2` fixed; QA round 6 `RECORD`, one `S2` of text fixed; Tester round 2 `RECORD`, one `S2` fixed; QA round 7 `REJECTED`, two `S0` fixed, four older vectors fixed; QA round 8 `REJECTED`, R8-1 fixed, KI-062-40 sent to 063, KI-062-42 fixed; QA round 9 and Tester round 3 `RECORD`)
- [x] **Phase 8, Sprint Closeout** (session 152, 2026-12-26)
    - `[x]` Artifacts: `CHANGELOG.md` (`c9db497`), program queue (`7dfe236`), `MODEL_LEDGER.md` (`e176ab6`), `PHASE_REGISTER.md` (`c7d10a8`), `graph_stats.json` (`319d2d9`); blueprints written in Phase 6 (G-06, G-12, G-24).
    - `[x]` `noise_purge`: removed the empty `docs/sprints/062-core-pipeline/.claude/.cc-writes`; the root `.claude/worktrees` and `.claude/.cc-writes` belong to the harness and stay.
    - `[x]` `rules_optimization` skipped: skillopt stack absent (`ModuleNotFoundError: No module named 'scripts.train'`).
    - `[x]` `docs_freshness_gate`: `make docs-freshness-check SPRINT_ID=062` exit 0 (WARN: no `graph_stats.json` for 024, 025, 051; `code_containers` not declared).
    - `[x]` `readme_counts`: exit 0. `repo_docs_check`: the four documents exist; `NOTICE.md` follows the vendored skills since S-31 and S-24; `CONTRIBUTING.md`, `SECURITY.md` and `CODE_OF_CONDUCT.md` name nothing that the sprint changed.
    - `[x]` `host_term_scan`: `check_host_terms.py` exit 0, `ok` (0 findings in 970 files, 2 terms derived).
    - `[x]` `prompt_count_advisory`: exit 0 (1688 tool uses, 1681 decided by config, 2 other, 5 without decision).
    - `[x]` `double_gate_evidence`: the five required artifacts exist; QA round 9 and Tester round 3 `RECORD`; `check_task_scope.py` and `check_gate_log.py` exit 0.
    - `[x]` `plan_closure_gate`: `check_plan_closure.py` exit 0 with this record.
    - `[x]` `unit_cost_compare` (advisory): exit 0 (total fresh 8823146, overhead 7532175).
    - `[x]` `graph_usage_check`: exit 2, last line `guard: not registered`, so recorded and not blocking; the printed lines are in `PHASE_REGISTER.md`.
    - `[x]` `heuristic_pulse_gate`: the human confirmed on 2026-12-26 the routing: `nucleus` for the 16 open rows (KI-062-01, 30, 32, 33, 35, 39, 40, 43, 44, 45 in appendix 063; 20, 22, 31 in 064; 21, 23, 24 in 065), `discard` for the closed rows, KI-062-06, KI-062-09 and the two telemetry entries; no `host` survivor, so `memory_index.json` gets `last_update` and `sprint_id` only.
    - `[x]` `memory_wipe`: `memory/telemetry/raw_errors.json` and `proposals.md` deleted after that confirmation, `memory/` removed.
    - `[x]` `platform_recheck`: `session_probe.py --force-platform` exit 0.
    - `[x]` `branch_audit`, first run: exit 2 on `deploy-notes/061` only, because the sandbox denies the `gh` configuration; `git cherry -v ai-sprint/062 deploy-notes/061` marks its four commits `-`, so the deployment merge integrates it.
- [x] **Deployment `v4.45.0`** (`workflows/deployment_workflow.md`, session 152, 2026-12-26)
    - `[x]` `sprint_seal_gate` and `ledger_seal`: `[4.45.0] - 2026-12-26` sealed in `8afbac7`; `check_role_artifact.py --owner-commit HEAD`, `release` and `require-released --branch ai-sprint/062` exit 0, in separate invocations.
    - `[x]` `branch_push` and `pr_flow`: broker `push_branch` ok; PR `#107`. CodeQL failed with two alerts in `hooks/on_commit.py`: line 940 (prints the name of the variable; 12 invented secrets, no value printed, same message in `v4.44.0`) and line 1288 (`PACKAGE_NAME`, which filters no HTML). The human dismissed both as false positives; every required check `success`.
    - `[x]` Human merge of `#107` (it changes `.github/workflows/`): it landed as a squash, `19d050c`, against `RA-08`; 106 of the 118 commits cited by `[4.45.0]` were not on `main`. The content was equal to `8afbac7`.
    - `[x]` Repair approved by the human, without rewriting `main`: `d23e120` joins `8afbac7` to `19d050c` with no file change; PR `#108`, merged by the human as merge commit `6889f52` because the broker does not merge `deploy-notes/*`. All 118 cited commits are ancestors of `main`.
    - `[x]` `release_environment`, steps (1) to (11), by the human: `can_admins_bypass` `false`; both secrets stored; one write deploy key, `release-tags`, its local files deleted; `DeployKey` added to `version-tags-create`; `check_github_posture.py` with both actors exits 0.
    - `[x]` `history_host_rewrite`: not run: clean (0 findings in 712 commits).
    - `[x]` `release_tagging`: first run of `release.yml`, `https://github.com/GstMirabal/Token-Optimized-Agent-Pipeline/actions/runs/51941043000`, launched and approved by the human, every step `success`; `verify-tag v4.45.0` exits 0; the tag points at `6889f52`; Release id 498341105, `https://github.com/GstMirabal/Token-Optimized-Agent-Pipeline/releases/tag/v4.45.0`, neither draft nor prerelease. Abort criterion 2 is not met.
    - `[x]` `local_prune`: `ai-sprint/062`, `deploy-notes/061`, `deploy-notes/062` and `hotfix/H-011` deleted as integrated; `origin/deploy-notes/061` remains, because the sandbox holds no credential to delete it.
    - `[x]` `baseline_refresh`: `last_close_commit` `6889f52` equals `HEAD`; `topology_writeback`: `4.45.0-062-closed_successfully`; `bridge_lock_refresh`: Cursor bridge reinstalled, both targets not stale, both locks at `6889f52`.
    - `[x]` Human steps of section 3.8 of `docs/guides/GITHUB_BROKER_SETUP_GUIDE.md`, 2026-12-26: broker installed from the signed tag `v4.45.0` in a fresh clone (negative control `v0.0.0` exits 2), its five operations listed, registration moved from user to local scope (`claude mcp list`: Connected), clone removed, local signing key deleted after `gh secret list` showed `RELEASE_SIGNING_KEY`.
    - `[x]` Step (12) of Phase 10 of `workflows/repository_hardening_workflow.md`: `DeployKey` is the only bypass actor of `version-tags-create`; `check_github_posture.py --creation-bypass-actor DeployKey` exits 0.
    - `[x]` The human limited the ruleset `main` to the merge method `merge`, so GitHub enforces `RA-08` in this repository.

**Base condition**: `make verify` exits 2 at base in `detect_new_models.py --check` (installed CLI `2.1.352`, recorded snapshot `2.1.345`). Plan unit P-01 fixes it.

---

## 🗺️ Initial Roadmap

Unit text lives in the plan's `## Work` tables. Unit status lives in `task_scope.md`, written in Phase 4.3.

| Order | Block | Scope | Unit ids |
| :--- | :--- | :--- | :--- |
| 1 | P | Precondition | P-01, P-02 |
| 2 | S | External skills | S-01 to S-41 |
| 3 | G | Signed release, broker and GitHub access | G-01 to G-24, without G-10, G-13, G-20 and G-22 (re-plan of 2026-12-22) |
| 4 | C | Texts and checks | C-01 to C-12 |

| Ordering constraint | Source in the plan |
| :--- | :--- |
| P-01 runs first. | `### Precondición`, `## Verification` |
| P-02 runs before G-08, G-09, G-14 and G-16. | `## Abort criterion` item 1 |
| S-11 runs before S-12 to S-22. | S-11, S-12, S-22 |
| S-22 runs before S-23. | S-22, S-23 |
| S-28 runs after S-21 and before S-22. | S-28 |
| S-28 to S-34 run before S-22. | S-22 |
| S-29 runs before S-31 and S-34. | S-31, S-34 |
| S-30 runs before S-25. | S-25 |
| S-35 runs before S-36; S-41 runs before S-38; S-39 runs before S-40 and C-01. | S-36, S-38, S-40, C-01 |
| C-10 runs before C-11. | C-11 |
| S-35 to S-41 run before G-01. | G-01 |
| G-06 runs before G-08. | G-06 |
| G-07 runs before the code units G-08 to G-11. | G-07 |
| G-23 runs before G-16. | G-23 |
| S-21 runs before S-24 and S-25. | S-24, S-25 |
| S-26 runs after S-02 and before S-03. | S-26 |
| S-27 runs before S-08 and before S-12 to S-21. | S-27 |

---

## 🧠 Rule Amendments & Heuristic Harvest
Extraction of knowledge for the **Memory Purge Protocol**.

| Friction Point | Resolution / Workaround | KI ID |
| :--- | :--- | :--- |
| `config/model_tiers.json` `context_limits.haiku` says 200K, while the Models overview page read on 2026-12-22 gives Claude Haiku 5.5 a context window of 1M tokens. Not measured: which model the Claude Code alias `haiku` resolves to | Out of the scope of P-01 (`c773d6bd`), which the human confirmed for `catalog_snapshot` only. Closed in Sprint 063 by `bf9801a1`. Earlier: to measure the alias, then correct the row; appendix 063, row 5 (human decision, 2026-12-24) | KI-062-01 |
| `make verify` contacts `www.skills.sh`: `scripts/session_start.py` probes every domain of the template `allowedDomains`, and a test of the suite runs that probe against the network. The sandbox refused the connection | S-02 (`36db3d27`) removed the domain from the template | KI-062-02 |
| `tests/test_install.py::test_no_marker_and_no_home_path_in_output` fails when `~/.config/agents-graph/graph_first_guard.py` exists: the fixture `install` does not set `AGENTS_GRAPH_HOME`, so the test reads the real home. With the variable set to an absent directory it passes | Fixed by S-26 (`158c694a`) | KI-062-03 |
| Two texts outside the plan units name the ladder that S-04 (`0b9cd43a`) and S-07 (`b84ebbc7`) replaced: the `4.2 Skill Assignment` row of `workflows/pipeline_workflow.md` ("without a P3 trail") and a docstring of `hooks/on_commit.py` ("P4 rung") | The `hooks/on_commit.py` text is fixed by S-27 (`0614090a`); the `workflows/pipeline_workflow.md` text by C-07 (`b5ff8df6`) | KI-062-04 |
| The `pre-commit` hook refuses a commit that deletes a whole skill: `audit_three_file_standard` of `hooks/on_commit.py` reports `Missing SKILL.md` for the removed directory. It stopped the commit of S-08 | Fixed by S-27 (`0614090a`); S-08 (`e7279ea1`) was committed through the fixed hook | KI-062-05 |
| S-08 (`e7279ea1`) was dispatched to `implementer_agent`, while `agent_assignment.md` assigns it to `skill_architect` because `skills/` is outside the `write_scope` of the former | Dispatch error of the main session. The main session reviewed the diff and every `make verify` step exited 0; the work is kept | KI-062-06 |
| `_audit_skill_structure` of `hooks/on_commit.py` reads the disk, not the git index: after `git rm --cached skills/x/SKILL.md` the file stays on disk and the audit returns `True` (measured in audit round 13) | Fixed by S-32 (`78e7546f`) | KI-062-07 |
| `get_staged_files` of `hooks/on_commit.py` returns an empty list when `git diff --cached` fails, so `audit_three_file_standard` passes on a git error. `audit_secret_shielding` passes too: both returned `True` with `GIT_DIR` set to an absent directory (2026-12-23) | Fixed by S-32 (`78e7546f`) | KI-062-08 |
| S-08 (`e7279ea1`) landed before S-11 (`7b17bd6d`), while the ordering table of `task_scope.md` puts S-11 and the human confirmation of its table before S-08 | Ordering error of the main session. D6 decides the deletion of `skills/autoskills-3rd` without the S-11 result, and S-11 has no row for it; the work is kept | KI-062-09 |
| `config/quality_audit_exclusions.json` records `skills/skill-creator/scripts/improve_description.py` as `identical` to upstream commit `3d595115`; the blobs differ (`06bcec76` local, `a270777b` upstream). The local blob equals the one of upstream commit `2c7ec5e7` | Fixed by S-33 (`ca725e28`) | KI-062-10 |
| `NOTICE.md` line 3 says that each vendored skill carries its own licence file or attribution inside its directory. `SKILL_PROVENANCE.md` names the upstream root licence for most of them, and only `frontend-design-3rd` and `skill-creator` hold a `LICENSE.txt`; the MIT licence asks for its text in copies | Fixed by S-31 (`2595be75`) | KI-062-11 |
| `_scan_file_for_secrets` of `hooks/on_commit.py` reports no violation for a staged file when `git show` fails, so that file passes the secret scan. Reproduced on 2026-12-23 (session 148) | Fixed by S-35 (`9c107067`) | KI-062-12 |
| `newly_added_dependencies` of `hooks/on_commit.py` returns an empty set when `git diff` fails, so the dependency gate passes. Reproduced on 2026-12-23 (session 148) | Fixed by S-35 (`9c107067`) | KI-062-13 |
| `log_error` of `hooks/telemetry.py` creates its directory and file outside its `try`; an `OSError` there would end `hooks/on_commit.py` with exit 1, which only warns in `PreToolUse`, before `block()` gives exit 2. Reproduced on 2026-12-23 (session 148) | Fixed by S-37 (`a7c48a4f`) | KI-062-14 |
| `hooks/on_commit.py` recognises a commit by the text `git commit`, so `git -c key=value commit` skips the `PreToolUse` gates; the native git hooks still run where they are installed. Reproduced on 2026-12-23 (session 148) | Fixed by S-36 (`73edb6fd`) | KI-062-15 |
| `skills/graphify/SKILL.md` runs `$(cat graphify-out/.graphify_python)` without quotes, so those steps fail in a project whose path contains a space; `commands/graphify.md` does not replace them | Fixed by S-38 (`23971d56`) | KI-062-16 |
| The fast path of `skills/graphify/SKILL.md` answers natural-language questions with `graphify query`, while `rules/graphify.md` names `scripts/graph_query.py`; `commands/graphify.md` does not decide between them | Fixed by S-38 (`23971d56`) | KI-062-17 |
| When `session_start.py --boot` moves the `.agents` pin of a host and no agent or command is missing, `_bridge_triage` only refreshes `.bridge_claude.lock`; `hooks/on_init.py` then finds the lock current and does not run `scripts/install.py`, so new skill links and the S-25 (`9a3fc304`) cleanup wait for a later install. Read in the code; not reproduced | Fixed by S-39 (`596953f0`) | KI-062-18 |
| A removed skill directory that survives in the submodule of a host because it holds ignored or untracked files (for example `node_modules`) keeps its link: the link is not broken, and `install_host_claude_bridge` links every directory of `skills/`. Read in the code; no host was examined | Fixed by S-40 (`9b28e918`) | KI-062-19 |
| After a pin change, the Cursor copies of a host can stay old: `commands_stale` of `scripts/cursor_adapter.py` reads `commands/` under the host root, which a host does not have, and returns `False`. A reinstall without `--profile-path` removes the rules and agents of the host profile. The current boot already runs that reinstall when the mirror is incomplete, and at every boot of a host that has its own `commands/` directory: S-39 (`596953f0`) stops both (`RV-62-80`, `RV-62-83`). The old copies stay open. Measured in audit rounds 19 to 21; no real host was examined | Open: appendix 064, written by C-09 (`334cbab8`) | KI-062-20 |
| In a host, `scripts/graph_mcp.py` (registered by `scripts/install_broker.py`) and `scripts/graph_battery.py` read the graph of `.agents`; after S-41 (`2e907e3e`) `scripts/graph_query.py` reads the graph of the project. `scripts/graph_first_guard.py` accepts either as the graph query, and Gate 1 certifies one graph and queries the other. Read in audit round 19 | Open: appendix 065, written by C-09 (`334cbab8`) | KI-062-21 |
| `_write_mcp` of `scripts/cursor_adapter.py` overwrites `.cursor/mcp.json`: a server that the host added there is lost at every Cursor install, the ones of the boot included. Measured in audit round 21 in a throwaway host | Open: appendix 064, written by C-09 (`334cbab8`) | KI-062-22 |
| `log_error` of `hooks/telemetry.py` opens the log for writing before `json.dump` ends: a failure part-way leaves the file truncated, and each later entry is lost with a printed warning. Every current caller passes strings. Read in the code during S-37 (`a7c48a4f`) | Open: appendix 065, written by C-09 (`334cbab8`) | KI-062-23 |
| The `path` and `explain` subcommands of `skills/graphify/SKILL.md` query by concept name, while `rules/graphify.md` asks for symbol or file through `scripts/graph_query.py`; the `Questions` section of `commands/graphify.md` does not decide them. Read during S-38 (`23971d56`) | Open: appendix 065, written by C-09 (`334cbab8`) | KI-062-24 |
| `ADR-0040` (`83ac27cc`) withdraws the registration of the official MCP in the nucleus (`ADR-0038` D14), and the nucleus part of `pr_flow` in `workflows/deployment_workflow.md` still calls `get_job_logs` of that MCP when a required check fails. No plan row names a replacement route. Read during G-07 (`83ac27cc`) | Decided by the human on 2026-12-23: public API for the failing job and step, the same command run locally, and a log pasted by the human when the failure does not reproduce. No broker operation. Rejected: a log operation in the broker. Closed by G-14 (`a3164b51`) | KI-062-25 |
| The environment `release` has `can_admins_bypass: true` (`RELEASE_MEASUREMENT.md`, A2), so an administrator can skip the approval of a release. The plan does not decide the setting. Read again during G-06 (`5af6c80a`) | Decided by the human on 2026-12-24: the human turns the setting off in this repository, on the web, and the hardening workflow recommends the same to an adopter with its reason, without requiring it. Self-approval stays allowed; it is a separate setting. Rejected: keep the bypass for urgent releases, because an administrator can still change the setting on purpose. Declared limits: it does not stop someone who controls an administrator account, and it does not show how the setting was at a past release. Text closed by G-16 (`ae42e459`); the human change on the web is pending, and `can_admins_bypass` still read `true` on 2026-12-24 | KI-062-26 |
| In `agents/devops_agent.md` (G-18, `cde7e81e`) the sentence `PROHIBITED for this profile, with any tool and in any session` does not say that it covers only the nucleus; a host also loads the profile and could read it as a ban on merging its own workflow changes. Read during G-19 (`70f42138`) | Closed (`149f84e9`): `in the nucleus` added. The command sandbox refused the write of a shell script (`Operation not permitted`); the human authorized the edit tool on 2026-12-24 | KI-062-27 |
| `ADR-0040` (`83ac27cc`) withdraws the registration of the official GitHub MCP in the nucleus, and no plan row removes the existing one: on 2026-12-24 a nucleus session still listed its tools. Found during G-24 (`8afff54c`) | Closed by the human on 2026-12-24: `claude mcp remove github -s local` printed `Removed MCP server github from local config` for the project of the nucleus checkout; blueprint updated in `43c64309`. Session 152 lists no tool of that server | KI-062-28 |
| Three texts of `workflows/start_workflow.md` outside C-01 do not match the code. Operator path row 1 says `No network`, but the boot runs `git fetch --tags`, `gh` calls and a domain probe. Row 2 sends every exit `2` to `/agents:reconcile`, but a refused claim, a pin sync stop and a bridge failure also exit `2`. The `lightweight_sync` row omits the signature check, which also exits `2`, and the moved-tag case of G-21 (`3a814fdb`). Read during C-01 (`721d16e8`) | Decided by the human on 2026-12-24: fixed in this sprint by C-10. `commands/start.md` repeats the exit `2` text and the docstring of `scripts/session_start.py` repeats `No network`; the human added both on 2026-12-24 as C-11 and C-12. Closed by C-10 (`c1c6379d`), C-11 (`42cb3704`) and C-12 (`503db1eb`) | KI-062-29 |
| The `session_lock_check` row of `workflows/start_workflow.md` says to abort when another `session_id` holds the lock, while the `state_claim` row and `claim` of `scripts/session_state.py` take the lock over when the holder's transcript is 30 minutes old or more. Read during C-10 (`c1c6379d`) | Closed in Sprint 063 by `a1d6025f`. Earlier: appendix 063, row 6 (human decision, 2026-12-24) | KI-062-30 |
| `commands/start.md` says that the Cursor copy omits `--session-id`, but `_rewrite_command_body` of `scripts/cursor_adapter.py` only replaces the `--tool` value and the `@.agents/` paths, so the copy keeps the sentence. The sentence conditions the flag on a harness that exposes an id, so Cursor is not told to pass one. Read during C-11 (`42cb3704`) | Open: appendix 064, row 10 (human decision, 2026-12-24) | KI-062-31 |
| Two silent passes of the dependency gate of `hooks/on_commit.py`, both also before QG1-6: `PACKAGE_NAME` needs a version operator right after the name, so `requests` alone and `requests[socks]>=2` in a `requirements.txt` are not seen as dependencies; and with `diff.relative=true` in the git configuration, a commit started from a subdirectory lists only its files. Measured in throwaway repositories during QG1-6 (`b67a584f`) | The part on `diff.relative` is closed by QG3-1 (`a0805c47`). The part on names is open: Sprint 063 closed it with `c8e8bfc4` and reverted that commit with `e7a5bb17` in its Phase 7; destination appendix 066, row 15 (human decision, 2026-12-27). Earlier: it was open again, because QG5-1 withdraws its parser: appendix 063, row 8 (human decision, 2026-12-25) | KI-062-32 |
| The dependency gate of `hooks/on_commit.py` still misses some additions outside requirements files: in a `pyproject.toml` array, `"requests[socks]>=2",`, `"requests @ https://..."` and a name with a marker are not seen, and a one-line `dependencies = ["requests"]` reads as the name `dependencies`. The docstring of `newly_added_dependencies` states which lines are named. Also before Sprint 062. Reported during QG3-1 (`a0805c47`) | Open: Sprint 063 closed it with `4860e3c9` and reverted that commit with `ba06b7aa` in its Phase 7; destination appendix 066, row 15 (human decision, 2026-12-27). Earlier: appendix 063, row 7 (human decision, 2026-12-25) | KI-062-33 |
| T2-1: the hook commands of `claude/settings.hooks.json` test relative paths and skip the hook, with exit `0`, when the session is in a subdirectory. The hooks reference of Claude Code, read on 2026-12-25, says that handlers run in the current directory and offers `${CLAUDE_PROJECT_DIR}` for this. The main session reproduced the skipped push guard with the wired command, not in a live session. The native `pre-commit` and `commit-msg` hooks still run; no native hook refuses a fast-forward push to `main`. The Tester gave `S2` and left open whether the guard is a security gate, which would make it `S0` | Decided by the human on 2026-12-25: fixed before the deployment. Closed by QG7-2 (`b7ed4d83`) and QG7-1 (`a65b607e`); a host gets the new commands when it runs `install.py` again | KI-062-34 |
| `scripts/graph_first_guard.py` looks for `graphify-out/graph.json` under the `cwd` of the hook payload, so its reminder does nothing in a subdirectory, also after QG7-1 starts it there. It is a reminder, not a gate. Reported during QG7-1 (`a65b607e`) | Closed in Sprint 063 by `4dd90dc4`. Earlier: appendix 063, row 14 (human decision, 2026-12-26) | KI-062-35 |
| The hook commands of `a3afca1b` run a script planted at `<subdirectory>/.agents/hooks/on_commit.py`, outside the sandbox, when the session is in that subdirectory. Found by QA round 7 and reproduced by the main session; the command of QG7-1 (`a65b607e`) does not run it. A host stays exposed until it runs `install.py` of the next version | Closed for the template by QG7-1; the next fix of R7-1 keeps it closed | KI-062-36 |
| R7-5: `hooks/state_mirror.py` follows a symbolic link at `.agent_state/mirror.json` or at `.agent_state`, so the agent chooses the destination of a write made outside the sandbox. Also in the released version. Reproduced by the main session | Decided by the human on 2026-12-26: fixed before the deployment. Closed by QG8-3 (`91de1bbd`) and QG8-4 (`300b69e7`) with the helper of QG8-2 (`c4b2bf13`) | KI-062-37 |
| Vectors `V2` to `V5` of `SANDBOX_ENUMERATION.md` of this sprint: `scripts/install.py`, `scripts/persist_session_context.py`, `scripts/session_state.py` and `hooks/on_commit.py` follow a symbolic link that the agent can plant, and they run outside the sandbox. Same family as R7-5. Reproduced by the main session | Decided by the human on 2026-12-26: fixed before the deployment. Closed by QG9-1 (`9261a995`), QG9-2 (`eef54ae3`), QG9-3 (`dc6ad017`) and QG9-4 (`9c182111`) | KI-062-38 |
| Vector `V1` of `SANDBOX_ENUMERATION.md` of this sprint: in a host whose root is below the top of its repository, a planted `.git` file makes the commit hook run a program outside the sandbox. The `README.md` asks for the repository root, but `install.py` accepts the layout | Open: `S0`, destination now appendix 066, row 1 (Sprint 063 plan D2). Earlier: appendix 063, row 9 (human decision, 2026-12-26, an exception to the rule that an `S0` blocks the deployment) | KI-062-39 |
| Two writes through a link that no hook reaches, section 5 of `SANDBOX_ENUMERATION.md` of this sprint: `install.py --target cursor` with a linked `.cursor/rules` deletes and writes files outside the project, and the nucleus boot writes through a linked bridge lock. Both matter when the command runs outside the sandbox. The code is older than the sprint. Reproduced by the main session | Closed in Sprint 063 by `efc13bb6`, `51e21a2c`, `8f02ec24` and `38e34738`, with the helper of `2dd3c643`. Earlier: `S0`, appendix 063, row 10, with `loop_guard.py` (human decision, 2026-12-26, an exception to the rule that an `S0` blocks the deployment) | KI-062-40 |
| R8-1: `last_close_commit` of the agent-writable anchor reaches `git rev-list` without validation, so a value that starts with `--output=` makes the commit hook create or empty a file outside the sandbox. The name ends in `..HEAD` and the content is not controlled. Also in the released version. Reproduced by the main session | Decided by the human on 2026-12-26: closed by QG10-1 (`16e4cb9b`) and QG10-2 (`2f6756e7`). QG10-2 also closes `V7` of `SANDBOX_ENUMERATION.md`, a commit subject that made the hook overwrite an outside file with text of the agent, found during the fix and present in `a3afca1b` | KI-062-41 |
| Patterns of `hooks/on_commit.py` take time that grows with the square of the length of a line: `SECRET_ASSIGNMENT` 4.4 s and `HEREDOC_BODY` 2.7 s for 40,000 characters. The Claude Code documentation gives a command hook 600 s and then lets the command run, so a line of about 465,000 characters (extrapolated, not run) would skip the commit gate. `S0` (`suspected`). The secret patterns are the same in `a3afca1b`; `HEREDOC_BODY` is of this sprint (`73edb6fd`) | Decided by the human on 2026-12-26: closed by QG11-1 (`8545c11d`): the hook refuses after 120 s. Windows has no limit | KI-062-42 |
| T3-1: the import glued to the last line of a `CLAUDE.md` with no final newline. Older than the sprint | Closed in Sprint 063 by `26cdd87a`. Earlier: appendix 063, row 12 (human decision, 2026-12-26) | KI-062-43 |
| T3-2: `scripts/check_remediation_chain.py` misreads file names with a space, an accent or a quote. Same family as R9-1, so the fix needs a deterministic check. Older than the sprint | Closed in Sprint 063 by `a40f17bf`. Earlier: appendix 063, row 13 (human decision, 2026-12-26) | KI-062-44 |
| T3-3: the installer does not prune the retired `SubagentStop` hook of a host installed at v4.40.0; with an open sprint whose directory is missing that hook exits 2 for three gate agents. Older than the sprint | Closed in Sprint 063 by `5ff477b0`. Earlier: appendix 063, row 11 (human decision, 2026-12-26) | KI-062-45 |

---

## 🚦 Quality Gate

Transcribed here by `orchestrator` from the gate agents' emissions at **Phase 7**
(`workflows/pipeline_workflow.md`; gates emit, they do not write). Leave the table
with **no data rows until Phase 7** — `scripts/check_gate_log.py` (run by `make
verify` and `config/template_gates.json`) rejects any placeholder verdict token,
and a fabricated row would teach authors to invent verdicts
(`config/template_gates.json` `gate_exceptions`).

<!--
Verdict vocabulary (`rules/qa_and_testing.md §4`, `RA-17`):
  Verdict ∈ APPROVED | REJECTED | RECORD
  APPROVED  → Class cell empty
  REJECTED  → Class ∈ charter | instructing   (more than 3 consecutive REJECTED
              of one logic block → workflows/remediation_workflow.md Phase 0)
  RECORD    → Class = testifying               (does NOT count toward remediation)
Gate cell: Gate 1 row starts with "QA"; Gate 2 row starts with "Tester".
Severity cell ∈ S0 | S1 | S2 | S3 | none. Scale and definitions: `rules/qa_and_testing.md §4`
  (not restated here). Write the highest severity found in that round; write
  `none` for a round with no findings.
escape token: write the literal lowercase word `escape` in the Notes cell of a
  row when that round reports an S0 or S1 finding that is new in round 2 or later
  AND sits on material an earlier round of the same gate already reviewed
  (`rules/qa_and_testing.md §4` convergence rule 2; an S2 or S3 carries no token). Write it
  once per row, with no other use of the word `escape` in Notes. Rows without
  such a finding carry no token.
-->

| Gate | Round | Verdict | Class | Severity | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| QA Gate 1 | 1 | REJECTED | charter | S1 | `check_fix_reproduces.py` 0 (20 fix); `check_remediation_chain.py` 2, `chains: 3`, A-1 stop (R1-3); `graph_battery.py` 2, stale local graph (R1-2); `make verify` 0, 3015 passed. R1-1 S1, R1-4 S2, R1-5 S3, R1-6 S3 |
| QA Gate 1 | 2 | RECORD | testifying | S3 | `check_fix_reproduces.py` 0 (20 fix); `check_remediation_chain.py` 2, `chains: 3`, the same three, accepted by the human; `graph_battery.py` 0; `make verify` 0, 3015 passed. R1-1 to R1-4 and R1-6 closed; R1-5 S3 stays noted. R2-1 S3 |
| QA Gate 1 | 3 | RECORD | testifying | S2 | `check_fix_reproduces.py` 0 (21 fix); `check_remediation_chain.py` 2, `chains: 3`, accepted by the human, QG1-6 link covered; `graph_battery.py` 0; `make verify` 0, 3036 passed. T1-1 to T1-4 fixed. R3-1 S2, R3-2 S3, R3-3 S3 |
| QA Gate 1 | 4 | RECORD | testifying | S2 | `check_fix_reproduces.py` 0 (22 fix); `check_remediation_chain.py` 2, `chains: 3`, accepted by the human, QG3-1 link covered; `graph_battery.py` 0; `make verify` 0, 3064 passed. R3-1, R3-3 and KI-062-32 fixed. R4-1 S2, R4-2 S2, R4-3 S3, R4-4 S3 |
| QA Gate 1 | 5 | RECORD | testifying | S2 | `check_fix_reproduces.py` 0 (23 fix); `check_remediation_chain.py` 2, `chains: 3`, accepted by the human, QG4-1 link covered; `graph_battery.py` 0; `make verify` 0, 3195 passed. R4-1 and R4-4 fixed; R4-2 in part (R5-3); R4-3 texts fixed. R5-1 S2, R5-2 S2, R5-3 S2, R5-4 S3 |
| QA Gate 1 | 6 | RECORD | testifying | S2 | `check_fix_reproduces.py` 0 (24 fix, 0 violations); `check_remediation_chain.py` 2, `chains: 3`, accepted by the human, QG5-1 link covered; `graph_battery.py` 0; `make verify` 0, 3077 passed. R5-1 to R5-3 fixed; R5-4 moot (code withdrawn). R6-1 S2, R6-2 S3 |
| QA Gate 1 | 7 | REJECTED | charter | S0 | `remediation-regression`, introduced by QG7-1 (`a65b607e`). `check_fix_reproduces.py` 0 (26 fix); `check_remediation_chain.py` 2, `chains: 3`, accepted; `graph_battery.py` 0; `make verify` 0, 3115 passed. T2-1 and R6-1 fixed. R7-1 S0, R7-2 S2, R7-3 S2, R7-4 S3; R7-5 S0 is older than the sprint |
| QA Gate 1 | 8 | REJECTED | charter | S0 | `check_fix_reproduces.py` 0 (33 fix); `check_remediation_chain.py` 2, `chains: 4`, accepted by the human; `graph_battery.py` 0; `make verify` 0, 3238 passed. R7-1 to R7-5 fixed. R8-1 S0 `escape`, older than the sprint: earlier rounds read the anchor value as text that is shown, not as an argument of git. R8-2 S0, older, is KI-062-40; R8-3 S2, R8-4 S3, R8-5 S3 |
| QA Gate 1 | 9 | RECORD | testifying | S2 | `check_fix_reproduces.py` 0 (37 fix); `check_remediation_chain.py` 2, `chains: 4`, accepted by the human; `graph_battery.py` 0; `make verify` 0, 3293 passed. R8-1, R8-3, R8-5 and KI-062-42 fixed; R8-2 is KI-062-40, sent to 063; R8-4 stays noted. No new S0 or S1. R9-1 S2, older than the sprint; R9-2 S3, R9-3 S3 |
| Tester Gate 2 | 1 | RECORD | testifying | S2 | `make verify` 0, 3015 passed; 57 of 59 mutants killed; no regression found against `a3afca1b`. T1-1 S2, T1-2 S2 (both also at base), T1-3 S3, T1-4 S3 |
| Tester Gate 2 | 2 | RECORD | testifying | S2 | `make verify` 0, 3077 passed; `check_fix_reproduces.py` 0 (24 fix); `check_remediation_chain.py` 2, `chains: 3`, accepted by the human; 34 of 48 mutants killed; no regression against `db9f7e36` or `a3afca1b` in the dependency gate. T1-1 to T1-3 fixed; T1-4 fixed for its two mutants. T2-1 S2 (also at base), T2-2 S3, T2-3 S3 |
| Tester Gate 2 | 3 | RECORD | testifying | S2 | Suite 3294 passed, 2 skipped, in four parts; `make verify` steps run one by one, 0; `check_fix_reproduces.py` 0 (38 fix); `check_remediation_chain.py` 2, `chains: 4`, accepted by the human; `graph_battery.py` 0; 66 of 78 mutants caught. T2-1 fixed. No new S0 or S1. T3-1 S2, T3-2 S2, T3-3 S2 (all also at base), T3-4 S3, T3-5 S3 |

The Notes cell holds at most 400 characters: commands and exits, finding ids,
counts. Each S0-S2 finding gets one row below, whose `Check` is the command that
reproduces it; `scripts/check_sprint_refs.py` exits 2 on a longer Notes cell or a
cited finding id with no row.

### Gate findings

| Round | ID | Severity | File:line | Check |
| :--- | :--- | :--- | :--- | :--- |
| 1 | R1-1 | S1 | `workflows/deployment_workflow.md:18` | `ledger_seal` asks for a `[vX.Y.Z]` heading; `release_preflight.release_version` raises `PreflightError` on `## [v4.45.0] - 2026-12-24` |
| 1 | R1-2 | S2 | `graphify-out/graph.json` (local, not tracked) | `python3 scripts/graph_battery.py` exits 2 on a graph built before C-05 (`7312567c`) |
| 1 | R1-3 | S2 | `docs/sprints/062-core-pipeline/SPRINT_LOG.md` | `python3 scripts/check_remediation_chain.py --range a3afca1b..HEAD` exits 2, `chains: 3`; the log has no A-1 entry |
| 1 | R1-4 | S2 | `docs/architecture/RELEASE_BLUEPRINT.md:13` | `rg -n -e "to be created" -e "not created" -e "has been run" -e "does not state a value"` prints lines 13, 33, 45, 58, 60 and 104 |
| 1 | R1-5 | S3 | `hooks/on_commit.py`, `_pushes_protected_branch` | A command with 8000 `git push` strings takes 72.8 s in the hook |
| 1 | R1-6 | S3 | `docs/sprints/062-core-pipeline/SPRINT_LOG.md:254` | `Next Phase` names Phase 6 |
| 2 | R2-1 | S3 | `docs/architecture/RELEASE_BLUEPRINT.md:13` | `It can be launched only from main` is loose: `release.yml` has no branch filter; the preflight and the environment enforce it |
| 1 | T1-1 | S2 | `hooks/on_commit.py`, `_staged_text` | Stage a file of bytes `EF BB BF` followed by a hardcoded key on line 1: `audit_secret_shielding()` returns `True`; without the BOM it returns `False` |
| 1 | T1-2 | S2 | `hooks/on_commit.py`, `newly_added_dependencies` | Stage `requirements.txt` with `flask==1` and `requirements.txt -diff` in `.gitattributes`, or with a BOM: the function returns an empty set |
| 1 | T1-3 | S3 | `hooks/on_commit.py`, `is_blocked_push` docstring | `git push origin {HEAD:main,x}` and quoted command words pass and are not in its `Not covered` list |
| 1 | T1-4 | S3 | `tests/test_on_commit.py` | Two mutants survive: `positionals[1:]` with `--repo`, and `:(literal)` removed from `_index_modes` |
| 2 | T2-1 | S2 | `claude/settings.hooks.json:159` | Run the wired command with `git push origin main` on stdin: exit 2 from the root, exit 0 from `sub/`, because `.agents/hooks/on_commit.py` is a relative path. Same line at `a3afca1b` |
| 2 | T2-2 | S3 | `hooks/on_commit.py`, `TEXT_MANIFEST_SUFFIXES` | Stage a binary `requirements/.DS_Store`: exit 2 with the advice to save it as UTF-8 |
| 2 | T2-3 | S3 | `tests/test_on_commit.py` | 14 of 48 mutants survive, among them the manifest filter and the `VENDORED` exclusion of `audit_dependency_justification` |
| 3 | T3-1 | S2 | `scripts/install.py:157` | A host `CLAUDE.md` with no final newline gets the import glued to its last line, and the installer prints `Added import`. The next install adds the right line. Same at `a3afca1b` |
| 3 | T3-2 | S2 | `scripts/check_remediation_chain.py:39` and `:112` | With a file name that holds a space the check ends in an error; with an accent or a quote it prints `chains: 0`. Same at `a3afca1b` |
| 3 | T3-3 | S2 | `scripts/install.py:461`; `scripts/merge_json.py:304` | A host first installed at v4.40.0 keeps the retired `SubagentStop` hook after an update, against `CHANGELOG.md:192`: only `merge_json.main()` prunes it. Same when updating to `a3afca1b` |
| 3 | T3-4 | S3 | tests of the changed files | 12 of 78 mutants survive, among them a hook limit of 1200 s |
| 3 | T3-5 | S3 | `scripts/install.py`; `scripts/session_state.py` | Two layouts that worked are refused, as documented: `CLAUDE.md` linked to `AGENTS.md`, and a linked `docs/`, whose remedy names the wrong path. Release note needed |
| 7 | R7-1 | S0 | `claude/settings.hooks.json:159` | In a host, create `nested/` with `git init --separate-git-dir` and set its `core.fsmonitor` to a program; run the wired command from `nested/` with a `git commit` call: the program runs outside the sandbox. At `a3afca1b` it does not |
| 7 | R7-2 | S2 | `claude/settings.hooks.json:159` | Host root in a subdirectory of its git repository: a valid sprint commit is refused with "task_scope.md is absent"; at `a3afca1b` it passes |
| 7 | R7-3 | S2 | `docs/sprints/062-core-pipeline/task_scope.md`, row QG7-1 | The row says that every hook command runs from the project root; the one of `on_commit.py` runs from the top of the session's repository |
| 7 | R7-4 | S3 | `hooks/telemetry.py:14` | A refusal in a nested repository leaves `memory/telemetry/raw_errors.json` there |
| 7 | R7-5 | S0 | `hooks/state_mirror.py:32` | Link `.agent_state/mirror.json` to a file outside the host and run the `Stop` hook: that file receives the content of `docs/active_state.json`, written outside the sandbox. Same at `a3afca1b` |
| 8 | R8-1 | S0 | `hooks/on_commit.py`, `warn_remediation_chain`; `scripts/check_remediation_chain.py:71` | Set `last_close_commit` of `docs/active_state.json` to `--output=<directory with a space>/x` and send the hook a `fix(` commit: git empties or creates `x..HEAD` in that directory, outside the sandbox. Same at `a3afca1b` |
| 8 | R8-2 | S0 | `scripts/cursor_adapter.py`; `scripts/session_start.py:802` | KI-062-40: `install.py --target cursor` with a linked `.cursor/rules` deletes and writes files in the target; the nucleus boot writes through a linked bridge lock. Same at `a3afca1b` |
| 8 | R8-3 | S2 | `hooks/safe_write.py:156` | A directory at `docs/active_state.json`, `.gitignore` or `CLAUDE.md`: traceback and exit 1, while the docstrings say exit 2 or 4 |
| 8 | R8-4 | S3 | `scripts/session_start.py`; `hooks/on_init.py:151` | With installer exit 4 the boot advises to run the installer again, which refuses again; the `Not written:` line has the right remedy |
| 8 | R8-5 | S3 | `docs/sprints/062-core-pipeline/SANDBOX_ENUMERATION.md`, section 5 | `loop_guard.py start` also writes through a linked anchor and is not listed |
| 9 | R9-1 | S2 | `scripts/check_remediation_chain.py:39` | In a SHA-256 repository the check always prints `chains: 0`, because the blame pattern takes 40 digits only. Same at `a3afca1b`. Fixed by QG12-1 (`53493761`) |
| 9 | R9-2 | S3 | `docs/sprints/062-core-pipeline/SANDBOX_ENUMERATION.md`, row `V7` | It named five of the nine characters. Corrected |
| 9 | R9-3 | S3 | `hooks/on_commit.py:1780` | A commit of about 6,000 files or more (extrapolated) would pass the 120 s limit and be refused |
| 3 | R3-1 | S2 | `hooks/on_commit.py:1272` | Bump a hash-pinned package in `requirements.txt` from two `--hash=` lines to three: `newly_added_dependencies()` returns `{'--hash'}` and the commit is refused; at `b40e52eb` it returns an empty set |
| 3 | R3-2 | S3 | `hooks/on_commit.py:1382` | Splitting one requirement into two lines with markers is refused; a name moved between manifests by a rename passes. Both follow the docstring |
| 3 | R3-3 | S3 | `tests/test_on_commit.py` | Four of 11 mutants of the QG1-6 code survive: unmerged status, `GITLINK_MODE`, `.lower()` of the suffix, UTF-32-LE mark |
| 4 | R4-1 | S2 | `hooks/on_commit.py:1298` | Add `-e common` or `foo-1.0-py3-none-any.whl` to `requirements.txt`: refused as a new dependency, although both are local paths; at `f37a1f03` both pass |
| 4 | R4-2 | S2 | `hooks/on_commit.py:1298` | Add `numpy=1.26` (conda form) to `requirements.txt`: passes, and the docstring does not say so; at `f37a1f03` it is refused |
| 4 | R4-3 | S3 | `hooks/on_commit.py:1345` | Four texts narrower than the behaviour: prose lines, `--hash=` in `requirements.lock`, a trailing comment that ends in a backslash, the ref of `git+git@` URLs and `@scope` paths |
| 4 | R4-4 | S3 | `tests/test_on_commit.py` | Seven of 17 mutants of the QG3-1 code survive |
| 5 | R5-1 | S2 | `hooks/on_commit.py:1294` | Add `fi` on its own line to `bin/install-requirements`, or `venv` to `requirements/.gitignore`: refused as a new dependency; at `a3afca1b` both pass |
| 5 | R5-2 | S2 | `hooks/on_commit.py:1294` | Add a `[[package]]` named `flask` to `requirements/uv.lock`, or `"flask": {}` to `requirements/Pipfile.lock`: passes; at `a3afca1b` both are refused |
| 5 | R5-3 | S2 | `hooks/on_commit.py:1343` | Add `conda-forge::numpy=1.26`, `_libgcc_mutex=0.1=main` or `blas=*=openblas` to `requirements.txt`: passes, and the docstring says that the conda form counts; at `a3afca1b` they are refused |
| 5 | R5-4 | S3 | `tests/test_on_commit.py` | One of 27 mutants of the QG4-1 code survives: spaces after the `=` of the conda alternative |
| 6 | R6-1 | S2 | `docs/roadmaps/core/pipeline/021-030-program-queue.md`, appendix 063, row 8 | The row calls R4-1 to R5-4 known defects of the parser of `642da04c`, which had fixed R4-1 and R4-4: `_declared_names` of that commit names nothing for `-e common` |
| 6 | R6-2 | S3 | `tests/test_on_commit.py` | Six of 21 mutants survive: `<`, `~` or `^` removed from the operators of `PACKAGE_NAME`, or `.`, `@` or `/` from its name characters |

### Remediation notes

The remediator fills this table before re-sending a REJECTED round to its gate, one
row per command run; `scripts/check_gate_log.py` (sprint ids >= 58) exits 2 when a
Quality Gate row of Round N >= 2 has no row here for the same Gate and Round N-1.
Leave it with **no data rows** until a gate emits a REJECTED round.

<!--
Gate: repeats the Gate cell of the Quality Gate table (compared case-insensitively).
Round: the REJECTED round being remediated.
Command: at least one backticked command.
Exit: a non-negative integer, read with `$?` on that command alone, never through a pipe.
-->

| Gate | Round | Command | Exit |
| :--- | :--- | :--- | :--- |
| QA Gate 1 | 1 | `python3 scripts/check_fix_reproduces.py --range a3afca1b..HEAD` | 0 |
| QA Gate 1 | 1 | `python3 scripts/check_remediation_chain.py --range a3afca1b..HEAD` | 2 |
| QA Gate 1 | 1 | `python3 scripts/graph_battery.py` | 0 |
| QA Gate 1 | 1 | `make verify` | 0 |
| QA Gate 1 | 1 | `python3 scripts/check_external_skills.py` | 0 |
| QA Gate 1 | 2 | `python3 scripts/check_fix_reproduces.py --range a3afca1b..HEAD` | 0 |
| QA Gate 1 | 2 | `python3 scripts/check_remediation_chain.py --range a3afca1b..HEAD` | 2 |
| QA Gate 1 | 2 | `python3 scripts/graph_battery.py` | 0 |
| QA Gate 1 | 2 | `make verify` | 0 |
| QA Gate 1 | 2 | `python3 scripts/check_external_skills.py` | 0 |
| QA Gate 1 | 3 | `python3 scripts/check_fix_reproduces.py --range a3afca1b..HEAD` | 0 |
| QA Gate 1 | 3 | `python3 scripts/check_remediation_chain.py --range a3afca1b..HEAD` | 2 |
| QA Gate 1 | 3 | `python3 scripts/graph_battery.py` | 0 |
| QA Gate 1 | 3 | `make verify` | 0 |
| QA Gate 1 | 3 | `python3 scripts/check_external_skills.py` | 0 |
| QA Gate 1 | 4 | `python3 scripts/check_fix_reproduces.py --range a3afca1b..HEAD` | 0 |
| QA Gate 1 | 4 | `python3 scripts/check_remediation_chain.py --range a3afca1b..HEAD` | 2 |
| QA Gate 1 | 4 | `python3 scripts/graph_battery.py` | 0 |
| QA Gate 1 | 4 | `make verify` | 0 |
| QA Gate 1 | 4 | `python3 scripts/check_external_skills.py` | 0 |
| QA Gate 1 | 5 | `python3 scripts/check_fix_reproduces.py --range a3afca1b..HEAD` | 0 |
| QA Gate 1 | 5 | `python3 scripts/check_remediation_chain.py --range a3afca1b..HEAD` | 2 |
| QA Gate 1 | 5 | `python3 scripts/graph_battery.py` | 0 |
| QA Gate 1 | 5 | `make verify` | 0 |
| QA Gate 1 | 5 | `python3 scripts/check_external_skills.py` | 0 |
| QA Gate 1 | 6 | `python3 scripts/check_fix_reproduces.py --range a3afca1b..HEAD` | 0 |
| QA Gate 1 | 6 | `python3 scripts/check_remediation_chain.py --range a3afca1b..HEAD` | 2 |
| QA Gate 1 | 6 | `python3 scripts/graph_battery.py` | 0 |
| QA Gate 1 | 6 | `make verify` | 0 |
| QA Gate 1 | 6 | `python3 scripts/check_external_skills.py` | 0 |
| QA Gate 1 | 7 | `python3 scripts/check_fix_reproduces.py --range a3afca1b..HEAD` | 0 |
| QA Gate 1 | 7 | `python3 scripts/check_remediation_chain.py --range a3afca1b..HEAD` | 2 |
| QA Gate 1 | 7 | `python3 scripts/graph_battery.py` | 0 |
| QA Gate 1 | 7 | `make verify` | 0 |
| QA Gate 1 | 7 | `python3 scripts/check_external_skills.py` | 0 |
| QA Gate 1 | 8 | `python3 scripts/check_fix_reproduces.py --range a3afca1b..HEAD` | 0 |
| QA Gate 1 | 8 | `python3 scripts/check_remediation_chain.py --range a3afca1b..HEAD` | 2 |
| QA Gate 1 | 8 | `python3 scripts/graph_battery.py` | 0 |
| QA Gate 1 | 8 | `make verify` | 0 |
| QA Gate 1 | 8 | `python3 scripts/check_external_skills.py` | 0 |
| Tester Gate 2 | 1 | `python3 scripts/check_fix_reproduces.py --range a3afca1b..HEAD` | 0 |
| Tester Gate 2 | 1 | `python3 scripts/check_remediation_chain.py --range a3afca1b..HEAD` | 2 |
| Tester Gate 2 | 1 | `python3 scripts/graph_battery.py` | 0 |
| Tester Gate 2 | 1 | `make verify` | 0 |
| Tester Gate 2 | 1 | `python3 scripts/check_external_skills.py` | 0 |
| Tester Gate 2 | 2 | `python3 scripts/check_fix_reproduces.py --range a3afca1b..HEAD` | 0 |
| Tester Gate 2 | 2 | `python3 scripts/check_remediation_chain.py --range a3afca1b..HEAD` | 2 |
| Tester Gate 2 | 2 | `python3 scripts/graph_battery.py` | 0 |
| Tester Gate 2 | 2 | `make verify` | 0 |
| Tester Gate 2 | 2 | `python3 scripts/check_external_skills.py` | 0 |

---

## 🛑 Abort Criteria

`principal_agent` measures each numbered item of the plan's `## Abort criterion` at
every phase boundary and appends one row per measurement; `scripts/check_plan_closure.py`
reads it at close (`workflows/close_workflow.md` Phase 2.6) and requires at least one
row per criterion. Leave it with **no data rows** until the first measurement.

<!--
Criterion: the integer of a numbered item in the plan's `## Abort criterion`.
Command: at least one backticked command.
Exit: an integer.
Observation: what the command showed. A criterion closes only on the observation it
  names; "met by arithmetic" leaves it open.
-->

| Criterion | Command | Exit | Observation |
| :--- | :--- | :--- | :--- |
| 1 | `grep -cE "^\| A[12] .*PASS" docs/sprints/062-core-pipeline/RELEASE_MEASUREMENT.md` | 0 | Prints 2: A1 and A2 are `PASS`; the criterion is not met and G-08, G-09, G-14 and G-16 are not held by it |
| 2 | `git tag -l v4.45.0` | 0 | No output: the tag does not exist at close, so the criterion is not measurable before the deployment; `release_tagging` measures it with `verify-tag` |
| 3 | `rg -c "no indicator;" docs/sprints/062-core-pipeline/SKILL_PROVENANCE.md` | 0 | Prints 18 (17 skills of S-11 plus `skills/graphify`): the reading records no compromise indicator in any external skill; the criterion is not met. A reading does not certify that the content is benign |

---

## ✅ Plan Results

`principal_agent` fills this table at close; `scripts/check_plan_closure.py` reads it
and requires exactly one row per data row of the plan's Tests table and per data row
of its Verification table, each with a non-empty Result. Leave it with **no data rows**
until close.

<!--
Section: `Tests` or `Verification`.
Row: the 1-based index of a data row in that plan table.
Check: the check that row names.
Result: non-empty; the observed outcome.
-->

| Section | Row | Check | Result |
| :--- | :--- | :--- | :--- |
| Tests | 1 | `unit_cost.measure` without resolved units | `UnitCostError: no commit SHA in the Status cell of any committed unit`; `test_measure_without_a_resolved_unit_raises_unit_cost_error` passes |
| Tests | 2 | Pin stop message | `rg -n "stop until clean" scripts/session_start.py`: no output, exit 1; `test_boot_pin_sync_stop_message_covers_every_cause` passes |
| Tests | 3 | Guide does not order `claude mcp get github` | One match, line 131, the warning not to run it; no step orders it |
| Tests | 4 | Template without the remote server | `rg -n "api.githubcopilot.com" claude/mcp.json`: no output, exit 1 |
| Tests | 5 | Template without `skills.sh` | `rg -n "skills\.sh" claude/settings.hooks.json`: no output, exit 1 |
| Tests | 6 | `test_no_marker_and_no_home_path_in_output` | Passes in the full suite |
| Tests | 7 | Hook accepts the deletion of a whole skill | `test_deleting_a_whole_skill_passes` passes |
| Tests | 8 | Hook refuses the commit when git fails | The command of the plan now ends with exit 2 and `commit refused` |
| Tests | 9 | Hook judges the index | `test_skill_md_removed_from_the_index_but_on_disk_is_refused` passes |
| Tests | 10 | Exclusions cite the matching commit | `rg -c "3d595115"`: no output, exit 1; `2c7ec5e7` on 11 lines |
| Tests | 11 | `NOTICE.md` copyright lines | `rg -c "^Copyright \(c\)" NOTICE.md`: 7 |
| Tests | 12 | Host does not get `graphify` as a skill | `tests/test_installer.sh` line 57 requires the link to be absent; exit 0 |
| Tests | 13 | Unreadable blob refused, non UTF-8 file scanned | `test_a_staged_blob_git_cannot_read_is_refused` passes; suite green |
| Tests | 14 | `git diff` failure refuses the commit | `test_a_failing_dependency_diff_is_refused` passes |
| Tests | 15 | `git -c a.b=c commit` and `push` | `test_a_recognised_commit_reaches_the_gates` and `test_every_push_to_a_protected_branch_exits_2` pass |
| Tests | 16 | `git push origin HEAD:main` | `test_every_push_to_a_protected_branch_exits_2` passes |
| Tests | 17 | `color.ui=always` | Case `color_always` of `tests/test_on_commit.py` passes |
| Tests | 18 | `graph_query.py` in a host | `test_host_without_root_reads_the_host_graph` passes |
| Tests | 19 | `log_error` failure stays inside | `test_directory_that_cannot_be_created_is_printed` passes |
| Tests | 20 | Stale `claude` lock in a host | `test_host_claude_stale_lock_with_intact_mirror_installs` passes |
| Tests | 21 | Boot keeps the Cursor profile copies | `test_host_cursor_incomplete_mirror_keeps_profile_files` passes |
| Tests | 22 | Link to a directory without `SKILL.md` | `test_installed_link_to_directory_without_skill_md_is_removed` passes |
| Tests | 23 | Binary replaced by a new file | `test_reinstall_replaces_binary_with_new_inode` passes; not measured with a real signed binary |
| Tests | 24 | Existing `github` registration | `test_existing_registration_prints_removal_command` passes; not measured with the real `claude mcp add` |
| Tests | 25 | Missing gate rounds | `test_rounds_hidden_in_the_template_comment_fail` and `test_rounds_hidden_in_template_comment_fail_tester` pass |
| Tests | 26 | Creation ruleset with its actor | `test_creation_ruleset_with_named_actor_exits_0` passes |
| Tests | 27 | `merge_pr` refuses a workflow change | `test_merge_pr_refuses_a_changed_workflows_tree` and `test_merge_pr_refuses_an_unreadable_workflows_tree` pass |
| Tests | 28 | Rewritten tag message | `test_moved_tag_is_explained_with_the_host_step` passes |
| Tests | 29 | Affected test files | All pass in the full suite, `make verify` steps at `319d2d9` |
| Verification | 1 | `make verify` | Every step of the target exits 0 at `319d2d9`, run in concurrent parts (29 steps; 3294 passed, 2 skipped; tracked tree unchanged) |
| Verification | 2 | Full suite with `FILTER_REPO_BIN` | 3294 passed, 2 skipped in five parts, exit 0 in each |
| Verification | 3 | `rg -n "skills\.sh"` on the three files | No output, exit 1 |
| Verification | 4 | `rg -n "api.githubcopilot.com" claude/mcp.json` | No output, exit 1 |
| Verification | 5 | `rg` for `push_tag` and `create_release` in the broker | No output, exit 1 |
| Verification | 6 | `verify-tag v4.45.0` | Not measurable at close: `tag 'v4.45.0' not found`, exit 1. The tag is created at deployment; `release_tagging` runs this command |

---

## ⚓ Documentation Entry Point Seal
Closing the session state and certifying traceability.

**Strategic Lock**: CLOSED (`CLOSED_SUCCESSFULLY`, baseline `6889f52`)
**Next Phase**: Sprint 063 Phase 1 (the 063 appendix of `docs/roadmaps/core/pipeline/021-030-program-queue.md`).
Superseded: close and deployment of `v4.45.0`, by the Deployment item of Sprint Progression.
Superseded: Phase 7 and the decision on KI-062-35 and KI-062-43 to KI-062-45, by the Phase 7 and 8 entries of Sprint Progression.

<!-- A superseded Next Phase stays, reduced to one line naming what superseded it. -->

*Certified under conventional commit standard: feat(scope): message #062*
