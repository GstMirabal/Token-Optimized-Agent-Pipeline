# Sandbox enumeration of the hook-reached modules — Sprint 066, unit B-12

The enumeration that `RA-19` requires after an `S0` (plan decision D13): the `git` calls and writes of the measured modules, each with its result or with the criterion for not measuring it. It is a record of measurement. It makes no claim that the sandbox is a boundary.

Measured at commit `57da2a2f`, git version 2.54.0 (Apple Git-157), macOS, inside the Claude Code Bash sandbox, throwaway repositories only. Every `file:line` citation in this document refers to that commit.

**Later change, not measured here.** `scripts/sync_agents_pin.py` changed after `57da2a2f`, in B-22 (`d30c7d2e`), B-23 (`209d532b`) and B-25 (`ac83da83`). The rows and the [forged-tag section](#verify-tag-accepts-a-forged-tag) that cite it describe the earlier version. The calls those units added are not measured here. It changed again in B-26 (`934193b2`) and B-30 (`4c43b767`), also not measured here: rows C54 (its `sync_agents_pin.py` site only) and C57-C65 no longer describe the script, because every `git` call now gets the commit-graph and multi-pack-index options and `GIT_ALLOW_PROTOCOL`, and several argv differ. C63 has no counterpart: `init_submodule` no longer exists, so the script runs no `submodule update` (also named in [Writes made by git itself](#writes-made-by-git-itself) and [Comparison](#comparison-with-ki-066-5)). B-23 also added one write: `signature_accepted` writes the signers in a file `allowed_signers` of a new `tempfile.TemporaryDirectory`, deleted after the check (read in the code; no hook starts it). `scripts/install_broker.py` changed too, in B-24 (`c7847967`): rows C66 and C67 describe its earlier version. No hook starts either script. See `KI-066-30` and `KI-066-33` in `SPRINT_LOG.md`.

## Result

| Object | Rows | Run a program or write outside | Condition |
| :--- | :--- | :--- | :--- |
| `git` calls a hook reaches (C01-C35, N01-N08) | 43 | 15 run `core.fsmonitor`: C13-C18, C21-C25, C27, C28, N07, N08 | `GIT_CONFIG_PARAMETERS` set in the environment of the call. No repository-file vector with a passing control ran a program in the 43 rows |
| `git` calls no hook reaches (C36-C71) | 36 | Per row, `Runs (files)` and `Runs (env)` | A planted repository file or a `GIT_*` variable |
| Write sites a hook reaches (15 writes, 1 copy) | 16 | 2 write outside: `scripts/install.py:1219`, `:1223` | Only when `.agents` is itself a link |
| Same, `hooks/git_data.py:235` | 1 of the 16 | Reads through a link: the content of the link target is copied into the destination | `.git/index` is a link |
| Write sites a hook reaches only on Windows (`hooks/safe_write.py` fallback) | 5 | Not measured | `os.name == "nt"` |
| Writes a hook reaches that `git` itself makes | 2 table rows | Private git directory and private index; no link case measured | - |
| Write sites no hook reaches | 7 | 5 write outside; `scripts/session_start.py:817` and `scripts/github_broker.py:410-415` do not | A link at the target or at its parent |
| Read through `os.open` that the test counts as a write, no hook reaches | 1 | Writes nothing; reads through a link | A link at the target or at its parent |
| Programs started by the modules, hook-reached | 4 rows | None takes its program name from repository configuration (static listing) | `PATH` resolution not measured |
| Programs started by the modules, `gh`, no hook reaches it | 1 row | Not measured | - |

## Findings and where they are recorded

Severities are those of `SPRINT_LOG.md` of this sprint.

| Entry | Severity | Subject | Rows of this record | Hook reaches it |
| :--- | :--- | :--- | :--- | :--- |
| `KI-066-30` | `S0`; brought into the sprint as unit B-22 (D13) | `verify_tag` of `scripts/sync_agents_pin.py` accepts a forged tag when the repository configuration sets `gpg.ssh.program` | C62; [verify-tag](#verify-tag-accepts-a-forged-tag) | no |
| `KI-066-33` | `S0`; units B-23 and B-24 (D24) | After B-22, a writer of the git directory of `.agents` can still make a pin bump install unsigned content or run a program | None: its cases are not measured by this record; related rows C61, C62 | - |
| `KI-066-31` | `S2` | Writes that follow a link out of the project | [Writes](#writes) | only `write_bridge_locks` |
| `KI-066-32` | `S2` | `reached_modules()` omits `scripts/session_probe.py` and counts `scripts/session_start.py` | [Module list](#completeness-of-the-module-list) | - |
| `KI-066-5` | `S2`; destination appendix 065 | `git` calls of operator and boot paths that run programs named by repository files | C37-C67 with a non-empty `Runs` cell; [Comparison](#comparison-with-ki-066-5) | no |

The 15 hook-reached calls that run `core.fsmonitor` run it only with `GIT_CONFIG_PARAMETERS` set, which needs control of the environment of the hook process. The module docstring of `hooks/git_data.py` states this behaviour. Confirmed by re-run: it does not run it in C01-C12, C19 (`cat-file blob`), C20 (`symbolic-ref`), C26 (`rev-list`), C29-C31 or N01-N06.

## Method

The scripts were throwaway and are not in the repository. The tables below name them so that each step can be repeated.

| Step | Instrument | What it does |
| :--- | :--- | :--- |
| Module list | `reached_modules()` of `tests/test_hook_writes.py`, corrected as in [Module list](#completeness-of-the-module-list) | Sets the modules in scope |
| Reach | `reach.py`: static, function level, `if __name__` blocks excluded | Records which hook reaches which function; the path column is callee < caller |
| Reach, cross-check | `run_hooks.sh` plus `b12trace.py` (audit hook loaded by a `.pth` file) | Runs H1-H6 and G1-G3 in a throwaway host; logs every `Popen` and write with its stack. Exercised paths only |
| Git vectors | `measure3.py`, `measure_sub.py`, then `more/measure4.py`, `more/c63.py`, `more/c89.py`; earlier drafts `measure.py`, `measure2.py` superseded | Runs each `git` argv in the environment of its call site against each planted vector; a marker program records execution |
| Writes | `links.py`, `more/links4.py` | Calls each write function with no link, a link at the target, a link at the parent; compares a directory outside the project before and after |
| Completeness | `more/closure.py`, `more/sites.py`, `more/wrap.py`, `more/cmp.py` | Lists the sites from the syntax tree and compares them with the rows |

| To repeat | Procedure |
| :--- | :--- |
| Isolation | Remove every `GIT_*` variable; set `HOME` and `GIT_CONFIG_GLOBAL` inside the throwaway directory; set `GIT_CONFIG_NOSYSTEM=1` |
| Marker | An executable script that appends its name and arguments to one file and exits 0. A vector "ran" when the file exists after the call |
| Templates | (1) and (2): a repository with three commits, the last carrying a junk PGP signature, or a junk SSH signature, written with `git hash-object`; a signed tag `v1.0.0`; a bare clone as `origin`; one staged, one unstaged (same size, old mtime) and one untracked change. (3): a repository with a submodule `.agents` whose recorded commit differs from its checkout. (4), for the submodule pass of argv that hold a commit id: three commits plus such a submodule |
| One measurement | Copy the template, plant one vector (configuration, attribute, hook, included file or `GIT_*` variable), build the environment of the call site, run the argv, read the marker |
| Control | For each vector, run an argv chosen to trigger it in the same template; a vector whose control does not run the marker gives no result |
| Call-site environments | Built with `isolated_environment` of `hooks/git_data.py` and `isolated_git_env` of `scripts/github_broker.py`, imported from a copy of the framework |
| Hook run | In a throwaway host with the framework as the `.agents` submodule, run each hook command with a minimal JSON payload, then a commit and two pushes |
| Links | One project copy per case; the link points into a sibling directory that is listed (mode and content) before and after |

| Hook | Event |
| :--- | :--- |
| H1 | SessionStart |
| H2 | PreToolUse `Bash` |
| H3 | PreToolUse `Grep\|Bash` |
| H4 | Stop |
| H5 | PreCompact |
| H6 | SessionEnd (`suspend` handlers only) |
| G1 | pre-commit |
| G2 | commit-msg |
| G3 | pre-push |

PostCompact is an `echo`. `claude/settings.hooks.json` holds no other command. `scripts/cursor_adapter.py` writes no hook file (search for `hooks.json`: no match).

## Completeness of the module list

`reached_modules()` returns 35 modules. The record uses 25.

| Set | Modules |
| :--- | :--- |
| `hooks/` (8) | `git_data`, `on_commit`, `on_commit_msg`, `on_init`, `on_push`, `safe_write`, `state_mirror`, `telemetry` |
| `scripts/` (17) | `_mode`, `_repro_grammar`, `_root`, `bridge_state`, `check_remediation_chain`, `cursor_adapter`, `graph_first_guard`, `install`, `install_broker`, `merge_json`, `persist_session_context`, `session_cost`, `session_end_hook`, `session_state`, `submodule_purity`, `sync_agents_pin`, `session_probe` |

| Item | Result |
| :--- | :--- |
| Hook commands | All 6 `.py` commands of the template match the regex of `reached_modules()` |
| Git hooks | `on_commit.py`, `on_commit_msg.py`, `on_push.py` are in the list (named as strings in `install.py`) |
| `sync_agents_pin` | In the set because `scripts/install_broker.py:52` imports it and `install.py` imports `install_broker` |
| Added: `scripts/session_probe.py` | Omitted by `reached_modules()` (`KI-066-32`): `scripts/session_start.py:1176` starts it as `"scripts/session_probe.py"`, and the regex `\w+\.py` does not match a path with `/`. No hook starts it; the boot does. Its writes: none found; its `git` calls are rows C42-C44 |
| Not in the list | `scripts/with_env.py` (a string in `scripts/merge_json.py:101`, a value written into MCP config, not started by a hook) |
| Left out (11 of the 35) | Reached only through strings no hook starts: `session_start.py` (named in a message at `scripts/session_state.py:342`) and what it alone starts, and the broker file list of `install_broker.py` |
| Test gap | `test_the_wired_modules_are_reached` does not fail on the missing module |

## Completeness proof

`more/sites.py` reads the syntax tree of all `hooks/*.py` and `scripts/*.py` and lists process starts, `git` argv literals and write calls (`safe_write.` included). `more/wrap.py` lists the calls of the `git` wrapper functions. `more/cmp.py` compares both with the record. The counts below are for the 25 modules.

| Class | Sites | Accounting |
| :--- | :--- | :--- |
| Process starts | 33 | 28 `git`; 5 other: `hooks/on_commit.py:1873`, `:1941`, `hooks/on_init.py:148`, `scripts/session_end_hook.py:46`, `scripts/session_probe.py:332`, each with a row in [Other programs](#other-programs-started-by-these-modules) |
| `git` argv (site and variant) | 67 | 64 rows (56 of C01-C71 inside the set, plus N01-N08). 3 rows serve two sites: C16 (`on_commit.py:215` and `:256`), C32 (`on_init.py:73` and `install.py:1204`), C44 (`session_probe.py:224` and `:258`) |
| Calls matched as writes | 57 | 32 write call sites, all with a row (`git_data.py:291` and `:327` in the temporary directory table); 10 `safe_write.read_bytes` reads; 15 inside `safe_write.py` (8 POSIX write lines that implement the helper rows, 2 reads, 5 Windows fallback lines) |
| Rows without a site | 0 | - |

| Outside the set | Accounting |
| :--- | :--- |
| `detect_drift`, `session_start`, `upstream_outbox`, `github_broker` | Rows exist for every `git` argv |
| `install_lock`, `verify_sandbox_cli`, `upstream_intake` | Have write or program rows |
| Writes of the other `scripts/` modules | Outside the scope of this record: no hook reaches them |

## Controls

A vector whose control is not `yes` gives no result for any call: not measured.

| Vector | Control ran the marker |
| :--- | :--- |
| `core.fsmonitor` | yes |
| `gpg.program`+`log.showSignature` | yes |
| `gpg.ssh.program`+`log.showSignature` | yes |
| `diff.external` | yes |
| textconv | yes |
| `diff.<driver>.command` | yes |
| `filter.clean` | yes |
| `filter.smudge` | yes |
| `filter.process` | yes |
| `core.hooksPath` | yes |
| `.git/hooks` files | yes |
| `core.pager`/`pager.<cmd>` | no control: the pager needs a terminal |
| `core.sshCommand` | yes |
| `ext::` remote url | yes |
| `remote.uploadpack` | yes |
| `remote.receivepack` | yes |
| `alias.<subcommand>` | yes |
| `include.path` -> fsmonitor | yes |
| `includeIf.onbranch` -> fsmonitor | yes |
| promisor lazy fetch (`core.sshCommand`) | yes |
| `core.alternateRefsCommand` | yes |
| env `GIT_CONFIG_COUNT` `core.fsmonitor` | yes |
| env `GIT_CONFIG_PARAMETERS` `core.fsmonitor` | yes |
| env `GIT_CONFIG_PARAMETERS` gpg | yes |
| env `GIT_EXTERNAL_DIFF` | yes |
| env `GIT_SSH_COMMAND` | yes |
| submodule config: `core.fsmonitor` | yes |
| submodule config: `filter.clean` | yes |
| `submodule.<name>.update=!cmd` | yes |
| submodule config: `core.hooksPath` | yes. In template (4) the control is `-C .agents update-ref`; its `submodule update` control fails there on the edited submodule file |
| submodule promisor lazy fetch (`core.sshCommand`): the submodule is a partial clone and lacks the blob of the recorded commit | yes |

## Git calls

| Term | Meaning |
| :--- | :--- |
| `[GC]` | `--no-replace-objects -c core.precomposeUnicode=false` |
| `[SP]` | `-c core.untrackedCache=false` |
| plain | Inherited environment |
| disc-sub | Environment of the queries on the real repository when `submodule=True` (`_discovery_environment` of `hooks/git_data.py`): inherited, without `GIT_*` except `GIT_CONFIG*` |
| iso | `hooks/git_data.isolated_environment` |
| iso-sub | Same with `submodule=True` |
| push | Inherited plus `GIT_GRAFT_FILE`, `GIT_NO_LAZY_FETCH` |
| sync, install-broker | Inherited plus prompt variables |
| broker | `isolated_git_env` of a private repository |
| Call site | The line that builds the argv; the runner of `hooks/git_data.py` is line 90 |
| `Runs (files)` | A planted repository configuration, attribute, hook or included file ran the marker |
| `Runs (env)` | A `GIT_*` variable set in the environment of the call ran it |
| `-` | The marker did not run for any vector with a passing control |

| Id | Call site | Argv | Env | Reach | Runs (files) | Runs (env) | rc base |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| C01 | `hooks/git_data.py:158 _locate` | `rev-parse --path-format=absolute --show-toplevel` | plain | G1,G2,H2 | - | - | 0 |
| C02 | `hooks/git_data.py:159 _locate` | `rev-parse --path-format=absolute --git-dir` | plain | G1,G2,H2 | - | - | 0 |
| C03 | `hooks/git_data.py:160 _locate` | `rev-parse --path-format=absolute --git-common-dir` | plain | G1,G2,H2 | - | - | 0 |
| C04 | `hooks/git_data.py:161 _locate` | `rev-parse --path-format=absolute --git-path index` | plain | G1,G2,H2 | - | - | 0 |
| C05 | `hooks/git_data.py:164 _locate` | `rev-parse --show-object-format` | plain | G1,G2,H2 | - | - | 0 |
| C06 | `hooks/git_data.py:165 _locate` | `rev-parse --verify --quiet HEAD` | plain | G1,G2,H2 | - | - | 0 |
| C07 | `hooks/git_data.py:166 _locate` | `symbolic-ref --quiet HEAD` | plain | G1,G2,H2 | - | - | 0 |
| C08 | `hooks/git_data.py:180 _worktree_settings` | `config --type=bool --get core.filemode` | disc-sub | G1,G2,H2 | - | - | 0 |
| C09 | `hooks/git_data.py:184 _worktree_settings` | `config --get core.autocrlf` | disc-sub | G1,G2,H2 | - | - | 1 |
| C10 | `hooks/git_data.py:246 _create` | `init -q --bare --template= --object-format=sha1 {TMP}` | plain | G1,G2,H2 | - | - | 0 |
| C11 | `hooks/git_data.py:268 _write_refs` | `symbolic-ref HEAD refs/heads/main` | iso | G1,G2,H2 | - | - | 0 |
| C12 | `hooks/git_data.py:271 _write_refs` | `update-ref --no-deref refs/heads/main {c2}` | iso | G1,G2,H2 | - | - | 0 |
| C13 | `hooks/on_commit.py:144 get_staged_files` | `[GC] -c diff.relative=false diff --cached --name-only -z --ignore-submodules=none --no-renames` | iso | G1,G2,H2 | - | `GIT_CONFIG_PARAMETERS` core.fsmonitor | 0 |
| C14 | `hooks/on_commit.py:144 get_staged_files` | `[GC] -c diff.relative=false diff --cached --name-only -z --ignore-submodules=none --diff-filter=d` | iso | G1,G2,H2 | - | `GIT_CONFIG_PARAMETERS` core.fsmonitor | 0 |
| C15 | `hooks/on_commit.py:188 _has_indexed_files` | `[GC] ls-files -- :(top,literal)docs` | iso | G1,H2 | - | `GIT_CONFIG_PARAMETERS` core.fsmonitor | 0 |
| C16 | `hooks/on_commit.py:215,256 _index_modes/_has_staged_blob` | `[GC] ls-files -s -z --full-name -- :(top,literal)a.py` | iso | G1,H2 | - | `GIT_CONFIG_PARAMETERS` core.fsmonitor | 0 |
| C17 | `hooks/on_commit.py:235 _staged_blob` | `[GC] show :0:a.py` | iso | G1,H2 | - | `GIT_CONFIG_PARAMETERS` core.fsmonitor | 0 |
| C18 | `hooks/on_commit.py:1580 _staged_manifest_sides` | `[GC] -c diff.relative=false diff --cached --raw -z --no-renames --no-abbrev` | iso | G1,G2,H2 | - | `GIT_CONFIG_PARAMETERS` core.fsmonitor | 0 |
| C19 | `hooks/on_commit.py:1613 _manifest_text` | `[GC] cat-file blob {c1}:a.py` | iso | G1,G2,H2 | - | - | 0 |
| C20 | `hooks/on_commit.py:1744 _current_branch` | `[GC] symbolic-ref --quiet --short HEAD` | iso | G1,G2,H2 | - | - | 0 |
| C21 | `scripts/submodule_purity.py:133 _compare_by_content` | `[SP] ls-files -v -z` | iso-sub | G1,G2,H2 | - | `GIT_CONFIG_PARAMETERS` core.fsmonitor | 0 |
| C22 | `scripts/submodule_purity.py:143 _compare_by_content` | `[SP] update-index --no-assume-unchanged -z --stdin` (re-run with a path on stdin) | iso-sub | G1,G2,H2 | - | `GIT_CONFIG_PARAMETERS` core.fsmonitor | 0 |
| C23 | `scripts/submodule_purity.py:155 _nested_checkouts` | `[SP] ls-files -s -z` | iso-sub | G1,G2,H2 | - | `GIT_CONFIG_PARAMETERS` core.fsmonitor | 0 |
| C24 | `scripts/submodule_purity.py:176 _status_lines` | `[SP] status --porcelain -uall --ignore-submodules=dirty` | iso-sub | G1,G2,H2 | - | `GIT_CONFIG_PARAMETERS` core.fsmonitor | 0 |
| C25 | `scripts/submodule_purity.py:222 ignored_anchors` | `[SP] status --porcelain --ignored=matching --ignore-submodules=dirty -- docs` | iso-sub | G1,G2,H2 | - | `GIT_CONFIG_PARAMETERS` core.fsmonitor | 0 |
| C26 | `scripts/check_remediation_chain.py:110 range_commits` | `[GC] rev-list --reverse --parents --format=%s --end-of-options {c0}..HEAD --` | iso | G2,H2 | - | - | 0 |
| C27 | `scripts/check_remediation_chain.py:146 removed_ranges` | `[GC] --no-literal-pathspecs diff-tree -r -p -U0 --no-renames {c1} {c2} -- :(top,literal)a.py` | iso | G2,H2 | - | `GIT_CONFIG_PARAMETERS` core.fsmonitor | 0 |
| C28 | `scripts/check_remediation_chain.py:168 _old_paths` | `[GC] diff-tree -r -z --raw --no-renames --diff-filter=a {c1} {c2}` | iso | G2,H2 | - | `GIT_CONFIG_PARAMETERS` core.fsmonitor | 0 |
| C29 | `scripts/check_remediation_chain.py:202 _path_to_root` | `[GC] rev-parse --show-prefix` | iso | G2,H2 | - | - | 0 |
| C30 | `scripts/check_remediation_chain.py:218 blamed_commits` | `[GC] blame --porcelain --no-textconv -L 1,1 {c1} -- a.py` | iso | G2,H2 | - | - | 0 |
| C31 | `hooks/on_push.py:50 ref_update_allowed` | `--no-replace-objects -c core.commitGraph=false merge-base --is-ancestor {c0} {c2}` | push | G3 | - | - | 0 |
| C32 | `hooks/on_init.py:73; scripts/install.py:1204 current_submodule_commit` | `-C {REPO} rev-parse HEAD` | plain | H1 | - | - | 0 |
| C33 | `scripts/install.py:1172 scaffold_identity_config` | `-C {REPO} remote get-url origin` | plain | H1 | - | - | 0 |
| C34 | `scripts/session_state.py:173 head_sha` | `rev-parse HEAD` | plain | H6 | - | - | 0 |
| C35 | `scripts/session_state.py:219 git_branch` | `rev-parse --abbrev-ref HEAD` | plain | H6 | - | - | 0 |
| N01 | `hooks/git_data.py:162 _locate` | `rev-parse --path-format=absolute --git-path objects` | plain | G1,G2,H2 | - | - | 0 |
| N02 | `hooks/git_data.py:163 _locate` | `rev-parse --path-format=absolute --git-path info/exclude` | plain | G1,G2,H2 | - | - | 0 |
| N03 | `hooks/git_data.py:180 _worktree_settings` | `config --type=bool --get core.ignorecase` | disc-sub | G1,G2,H2 | - | - | 0 |
| N04 | `hooks/git_data.py:180 _worktree_settings` | `config --type=bool --get core.symlinks` | disc-sub | G1,G2,H2 | - | - | 1 (key unset) |
| N05 | `hooks/git_data.py:189 _worktree_settings` | `config --type=bool --get core.autocrlf` (runs only when the key is set and is not `input`; measured with `true`) | disc-sub | G1,G2,H2 | - | - | 0 |
| N06 | `hooks/git_data.py:271 _write_refs` (detached HEAD) | `update-ref --no-deref HEAD {c2}` | iso | G1,G2,H2 | - | - | 0 |
| N07 | `hooks/on_commit.py:144 get_staged_files` (no flag; callers `hooks/on_commit.py:1979`, `hooks/on_commit_msg.py:61`) | `[GC] -c diff.relative=false diff --cached --name-only -z --ignore-submodules=none` | iso | G2,H2 | - | `GIT_CONFIG_PARAMETERS` core.fsmonitor | 0 |
| N08 | `scripts/submodule_purity.py:143 _compare_by_content` | `[SP] update-index --no-skip-worktree -z --stdin` | iso-sub | G1,G2,H2 | - | `GIT_CONFIG_PARAMETERS` core.fsmonitor | 0 |
| C36 | `scripts/session_state.py:555 rev_parse` | `rev-parse --verify HEAD` | plain | none | - | - | 0 |
| C37 | `scripts/session_state.py:574 _tip_has_hotfix_record` | `ls-tree --name-only {c2} docs/hotfixes/` | plain | none | promisor lazy fetch (core.sshCommand) | - | 0 |
| C38 | `scripts/session_state.py:604 _hotfix_refusal` | `log -1 --format=%s {c2}` | plain | none | gpg.program+log.showSignature; gpg.ssh.program+log.showSignature | `GIT_CONFIG_PARAMETERS` gpg | 0 |
| C39 | `scripts/session_state.py:614 _hotfix_refusal` | `merge-base --is-ancestor {c0} {c2}` | plain | none | - | - | 0 |
| C40 | `scripts/session_state.py:635 _non_hotfix_commit` | `log --format=%h%x09%s {c0}..{c2}` | plain | none | gpg.program+log.showSignature; gpg.ssh.program+log.showSignature | `GIT_CONFIG_PARAMETERS` gpg | 0 |
| C41 | `scripts/session_start.py:801; scripts/bridge_state.py:89` | `rev-parse HEAD` | plain | none | - | - | 0 |
| C42 | `scripts/session_probe.py:105 last_source_commit` | `log -1 --format=%H -- *.py` | plain | none | gpg.program+log.showSignature; gpg.ssh.program+log.showSignature; promisor lazy fetch (core.sshCommand) | `GIT_CONFIG_PARAMETERS` gpg | 0 |
| C43 | `scripts/session_probe.py:116 is_git_ancestor` | `merge-base --is-ancestor {c0} {c2}` | plain | none | - | - | 0 |
| C44 | `scripts/session_probe.py:224,258` | `rev-parse --abbrev-ref HEAD` | plain | none | - | - | 0 |
| C45 | `scripts/detect_drift.py:135 sealing_tags` | `tag` | plain | none | - | - | 0 |
| C46 | `scripts/detect_drift.py:153 resolve_baseline` | `cat-file -e {c0}^{commit}` | plain | none | - | - | 0 |
| C47 | `scripts/detect_drift.py:155,157,366,437` | `merge-base --is-ancestor {c0} HEAD` | plain | none | - | - | 0 |
| C48 | `scripts/detect_drift.py:157` | `merge-base {c0} HEAD` | plain | none | - | - | 0 |
| C49 | `scripts/detect_drift.py:169 commits_since` | `log --oneline HEAD ^{c0}` | plain | none | gpg.program+log.showSignature; gpg.ssh.program+log.showSignature | `GIT_CONFIG_PARAMETERS` gpg | 0 |
| C50 | `scripts/detect_drift.py:218 _routine_state_shas` | `log -1 --format=%s {c2}` | plain | none | gpg.program+log.showSignature; gpg.ssh.program+log.showSignature | `GIT_CONFIG_PARAMETERS` gpg | 0 |
| C51 | `scripts/detect_drift.py:221 _routine_state_shas` | `diff-tree --no-commit-id --name-only -r {c2}` | plain | none | core.fsmonitor; include.path -> fsmonitor; includeIf.onbranch -> fsmonitor; promisor lazy fetch (core.sshCommand) | `GIT_CONFIG_COUNT` core.fsmonitor; `GIT_CONFIG_PARAMETERS` core.fsmonitor | 0 |
| C52 | `scripts/detect_drift.py:285 _resolves` | `rev-parse --verify --quiet HEAD^{commit}` | plain | none | - | - | 0 |
| C53 | `scripts/detect_drift.py:325` | `rev-parse --abbrev-ref HEAD` | plain | none | - | - | 0 |
| C54 | `scripts/detect_drift.py:331; scripts/sync_agents_pin.py:142` | `remote` | sync | none | - | - | 0 |
| C55 | `scripts/upstream_outbox.py:730 sprints_since_drafted` | `-C {REPO} log --format=%H -G "id": *"x" -- outbox.md` | plain | none | gpg.program+log.showSignature; gpg.ssh.program+log.showSignature; textconv; promisor lazy fetch (core.sshCommand) | `GIT_CONFIG_PARAMETERS` gpg | 0 |
| C56 | `scripts/upstream_outbox.py:733 sprints_since_drafted` | `-C {REPO} log --format=%s {c0}..HEAD` | plain | none | gpg.program+log.showSignature; gpg.ssh.program+log.showSignature | `GIT_CONFIG_PARAMETERS` gpg | 0 |
| C57 | `scripts/sync_agents_pin.py:196 ping_fetch_tags` | `fetch --tags origin` | sync | none | core.fsmonitor; core.hooksPath; .git/hooks files; core.sshCommand; ext:: remote url; remote.uploadpack; include.path -> fsmonitor; includeIf.onbranch -> fsmonitor; promisor lazy fetch (core.sshCommand); core.alternateRefsCommand | `GIT_CONFIG_COUNT` core.fsmonitor; `GIT_CONFIG_PARAMETERS` core.fsmonitor; `GIT_SSH_COMMAND` | 0 |
| C58 | `scripts/sync_agents_pin.py:228 porcelain` | `status --porcelain -uall` | sync | none | core.fsmonitor; filter.clean; filter.process; core.hooksPath; .git/hooks files; include.path -> fsmonitor; includeIf.onbranch -> fsmonitor; submodule config: core.fsmonitor; submodule config: filter.clean; submodule config: core.hooksPath | `GIT_CONFIG_COUNT` core.fsmonitor; `GIT_CONFIG_PARAMETERS` core.fsmonitor | 0 |
| C59 | `scripts/sync_agents_pin.py:243 current_tag` | `describe --tags --abbrev=0` | sync | none | - | - | 0 |
| C60 | `scripts/sync_agents_pin.py:259 version_tags` | `tag --sort=-v:refname` | sync | none | - | - | 0 |
| C61 | `scripts/sync_agents_pin.py:273 checkout_tag` | `checkout --detach v1.0.0` | sync | none | core.fsmonitor; filter.clean; filter.process; core.hooksPath; .git/hooks files; include.path -> fsmonitor; includeIf.onbranch -> fsmonitor; promisor lazy fetch (core.sshCommand) | `GIT_CONFIG_COUNT` core.fsmonitor; `GIT_CONFIG_PARAMETERS` core.fsmonitor | 0 |
| C62 | `scripts/sync_agents_pin.py:309 verify_tag` | `-c gpg.format=ssh -c gpg.ssh.allowedSignersFile=/dev/null verify-tag v1.0.0` | sync | none | gpg.ssh.program+log.showSignature | - | 1 |
| C63 | `scripts/sync_agents_pin.py:329 init_submodule` | `submodule update --init -- .agents` | sync | none | core.fsmonitor; include.path -> fsmonitor; includeIf.onbranch -> fsmonitor; submodule config: core.fsmonitor; submodule config: filter.clean; submodule.<name>.update=!cmd; submodule config: core.hooksPath; submodule promisor lazy fetch (core.sshCommand) | `GIT_CONFIG_COUNT` core.fsmonitor; `GIT_CONFIG_PARAMETERS` core.fsmonitor | 0 |
| C64 | `scripts/sync_agents_pin.py:366 bump_if_behind` | `rev-parse HEAD` | sync | none | - | - | 0 |
| C65 | `scripts/sync_agents_pin.py:405 shipped_host_ids` | `diff --unified=0 {c1} {c2} -- CHANGELOG.md` | sync | none | diff.external; textconv; diff.<driver>.command; promisor lazy fetch (core.sshCommand) | `GIT_EXTERNAL_DIFF` | 0 |
| C66 | `scripts/install_broker.py:134 commit_on_main` | `merge-base --is-ancestor {c0} refs/heads/main` | install-broker | none | - | - | 0 |
| C67 | `scripts/install_broker.py:149 read_source` | `show v1.0.0:a.py` | install-broker | none | promisor lazy fetch (core.sshCommand) | - | 0 |
| C68 | `scripts/github_broker.py:471 _repository_common_dir` | `-C {HOME} config --file {REPO}/.git/config --no-includes --get remote.origin.url` | broker-none | none | - | - | 0 |
| C69 | `scripts/github_broker.py:412 private_repo (init)` | `-C {PRIV} init --quiet --bare --template= {PRIV}` | broker | none | - | - | 0 |
| C70 | `scripts/github_broker.py:523 _assert_roots_known` | `-C {PRIV} -c core.commitGraph=false rev-list --max-parents=0 {c2}` | broker | none | - | - | 0 |
| C71 | `scripts/github_broker.py:562 push_branch (remote replaced by a local bare path)` | `-C {PRIV} push {DEST} {c2}:refs/heads/z` | broker | none | - | - | 0 |

| Note | Text |
| :--- | :--- |
| C63 | The lazy fetch planted on the superproject did not run the marker; planted on the submodule it ran |
| Argv with a commit id | C12, C19, C26-C28, C30, C31, C37-C40, C43, C46-C51, C56, C65, C66, C70, C71 (23 rows): the submodule vectors ran on template (4); none ran the marker in any of them |

### Path per hook-reached call

C rows from `reach.py`. N rows read from the source; N05, N06 and N08 were not in the hook trace.

| Id | Path (callee < caller) |
| :--- | :--- |
| C01 | git_data._locate < git_data._build < git_data.isolated_environment < submodule_purity.ignored_anchors < submodule_purity.main |
| C02 | git_data._locate < git_data._build < git_data.isolated_environment < submodule_purity.ignored_anchors < submodule_purity.main |
| C03 | git_data._locate < git_data._build < git_data.isolated_environment < submodule_purity.ignored_anchors < submodule_purity.main |
| C04 | git_data._locate < git_data._build < git_data.isolated_environment < submodule_purity.ignored_anchors < submodule_purity.main |
| C05 | git_data._locate < git_data._build < git_data.isolated_environment < submodule_purity.ignored_anchors < submodule_purity.main |
| C06 | git_data._locate < git_data._build < git_data.isolated_environment < submodule_purity.ignored_anchors < submodule_purity.main |
| C07 | git_data._locate < git_data._build < git_data.isolated_environment < submodule_purity.ignored_anchors < submodule_purity.main |
| C08 | git_data._worktree_settings < git_data._build < git_data.isolated_environment < submodule_purity.ignored_anchors < submodule_purity.main |
| C09 | git_data._worktree_settings < git_data._build < git_data.isolated_environment < submodule_purity.ignored_anchors < submodule_purity.main |
| C10 | git_data._create < git_data._build < git_data.isolated_environment < submodule_purity.ignored_anchors < submodule_purity.main |
| C11 | git_data._write_refs < git_data._build < git_data.isolated_environment < submodule_purity.ignored_anchors < submodule_purity.main |
| C12 | git_data._write_refs < git_data._build < git_data.isolated_environment < submodule_purity.ignored_anchors < submodule_purity.main |
| C13 | on_commit.get_staged_files < on_commit._run_commit_message_guards < on_commit._run_index_gates < on_commit._run_gates < on_commit._run_gates_fail_closed < on_commit.main |
| C14 | on_commit.get_staged_files < on_commit._run_commit_message_guards < on_commit._run_index_gates < on_commit._run_gates < on_commit._run_gates_fail_closed < on_commit.main |
| C15 | on_commit._has_indexed_files < on_commit.audit_three_file_standard < on_commit._run_index_gates < on_commit._run_gates < on_commit._run_gates_fail_closed < on_commit.main |
| C16 | on_commit._index_modes < on_commit._audit_skill_structure < on_commit.audit_three_file_standard < on_commit._run_index_gates < on_commit._run_gates < on_commit._run_gates_fail_closed < on_commit.main |
| C17 | on_commit._staged_blob < on_commit._skill_md_violations < on_commit._audit_skill_structure < on_commit.audit_three_file_standard < on_commit._run_index_gates < on_commit._run_gates < on_commit._run_gates_fail_closed < on_commit.main |
| C18 | on_commit._staged_manifest_sides < on_commit.newly_added_dependencies < on_commit.audit_dependency_justification < on_commit.main |
| C19 | on_commit._manifest_text < on_commit.newly_added_dependencies < on_commit.audit_dependency_justification < on_commit.main |
| C20 | on_commit._current_branch < on_commit.audit_task_scope_precondition < on_commit.main |
| C21 | submodule_purity._compare_by_content < submodule_purity._status_lines < submodule_purity.porcelain < submodule_purity.main |
| C22 | submodule_purity._compare_by_content < submodule_purity._status_lines < submodule_purity.porcelain < submodule_purity.main |
| C23 | submodule_purity._nested_checkouts < submodule_purity._status_lines < submodule_purity.porcelain < submodule_purity.main |
| C24 | submodule_purity._status_lines < submodule_purity.porcelain < submodule_purity.main |
| C25 | submodule_purity.ignored_anchors < submodule_purity.main |
| C26 | check_remediation_chain.range_commits < check_remediation_chain.main |
| C27 | check_remediation_chain.removed_ranges < check_remediation_chain.find_links < check_remediation_chain.main |
| C28 | check_remediation_chain._old_paths < check_remediation_chain.removed_ranges < check_remediation_chain.find_links < check_remediation_chain.main |
| C29 | check_remediation_chain._path_to_root < check_remediation_chain.find_links < check_remediation_chain.main |
| C30 | check_remediation_chain.blamed_commits < check_remediation_chain.find_links < check_remediation_chain.main |
| C31 | on_push.ref_update_allowed < on_push.refusal < on_push.main |
| C32 | install.current_submodule_commit < install.write_bridge_locks < install.finish_install < install.main |
| C33 | install.scaffold_identity_config < install.install_host_claude_bridge < install.main |
| C34 | session_state.head_sha < session_state.resume_pointer < session_state.suspend < session_state._dispatch < session_state.main |
| C35 | session_state.git_branch < session_state.resume_pointer < session_state.suspend < session_state._dispatch < session_state.main |
| N01, N02 | git_data._locate < git_data._build < git_data.isolated_environment |
| N03, N04, N05 | git_data._worktree_settings < git_data._build (`submodule=True`) < submodule_purity |
| N06 | git_data._write_refs < git_data._build < git_data.isolated_environment |
| N07 | on_commit.get_staged_files < on_commit message guards; on_commit_msg |
| N08 | submodule_purity._compare_by_content < submodule_purity._status_lines |

### Git failed under a vector without running the marker

No conclusion beyond "did not run before the failure".

| Id | Vectors |
| :--- | :--- |
| C17 | promisor lazy fetch (core.sshCommand) |
| C19 | promisor lazy fetch (core.sshCommand) |
| C27 | promisor lazy fetch (core.sshCommand) |
| C28 | promisor lazy fetch (core.sshCommand) |
| C30 | promisor lazy fetch (core.sshCommand) |
| C71 | promisor lazy fetch (core.sshCommand) |

## Writes

`helper` = through `hooks/safe_write.py`. Result cells: `outside changed` or `outside unchanged`, for a link at the target and at the parent directory. `n/a` = the target sits directly in the root that the site trusts.

| Site | Function | Target measured | helper | Reach | Link at target | Link at parent |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `hooks/state_mirror.py:41` | `mirror_active_state` | `.agent_state/mirror.json` | yes | G1,H2,H4,H5,H6 | outside unchanged | outside unchanged |
| `hooks/telemetry.py:35` | `log_error` | `memory/telemetry/raw_errors.json` | yes | G1,G2,H1,H2 | outside unchanged | outside unchanged |
| `scripts/session_state.py:202` | `save_state` | `docs/active_state.json` | yes | H6 | outside unchanged | outside unchanged |
| `scripts/cursor_adapter.py:95,98` | `_put` | `.cursor/commands/x.md` | yes | H1 | outside unchanged | outside unchanged |
| `scripts/cursor_adapter.py:243` | `_delete` | `.cursor/commands/x.md` | yes | H1 | outside unchanged | outside unchanged |
| `scripts/install.py:252` | `_append_to_host_file` | `CLAUDE.md` | yes | H1 | outside unchanged | n/a |
| `scripts/install.py:326,331` | `_copy_below_root` | `.claude/agents/a.md` | yes | H1 | outside unchanged | outside unchanged |
| `scripts/install.py:354,359` | `link_one` | `.claude/agents/a.md` | yes | H1 | outside unchanged | outside unchanged |
| `scripts/install.py:418` | `_remove_retired_link` | `.claude/skills/old` | yes | H1 | outside unchanged | outside unchanged |
| `scripts/install.py:573,577` | `_write_json` | `.claude/settings.json` | yes | H1 | outside unchanged | outside unchanged |
| `scripts/install.py:797` | `_discard_guard_date` | `.agent_state/graph_guard_registered.json` | yes | H1 | outside unchanged | outside unchanged |
| `scripts/install.py:1184` | `scaffold_identity_config` | `identity.config.json` | yes | H1 | outside unchanged | n/a |
| `scripts/install.py:1219` | `write_bridge_locks` | `.agents/.claude_bridge.lock` | no | H1 | outside unchanged | **outside changed**: dir/.bridge_claude.lock, dir/.claude_bridge.lock |
| `scripts/install.py:1223` | `write_bridge_locks` | `.agents/.bridge_claude.lock` | yes | H1 | outside unchanged | **outside changed**: dir/.bridge_claude.lock |
| `scripts/install.py:1417,1420` | `_install_git_hook` | `.git/hooks/pre-commit` | yes | H1 | outside unchanged | outside unchanged |
| `scripts/install_broker.py:166-175` | `write_atomic` | `d/f.py` | no | none | outside unchanged | **outside changed**: dir/f.py |
| `scripts/install_lock.py:200` | `run_write` | `.agents/installed.lock` | no | none | **outside changed**: victim | **outside changed**: dir/installed.lock |
| `scripts/merge_json.py:468,469` | `main` | `.claude/settings.json` | no | none | **outside changed**: victim | **outside changed**: dir/settings.json |
| `scripts/session_start.py:817` | `_refresh_bridge_lock` | `.bridge_claude.lock` | yes | none | outside unchanged | n/a |
| `scripts/upstream_outbox.py:678` | `cmd_export` | `out/issue.md` | no | none | **outside changed**: victim | **outside changed**: dir/issue.md |
| `scripts/verify_sandbox_cli.py:183,184` | `write_record` | `.agent_state/cli.json` | no | none | **outside changed**: victim | **outside changed**: dir/cli.json |
| `scripts/github_broker.py:410-415` | `private_repo` | `bh/marker` | no | none | n/a | outside unchanged |
| `hooks/git_data.py:235,236` | `_copy_if_present` | `.git/index` | no | G1,G2,H2 | content of the link target is copied into the destination (read, nothing outside written) | same |
| `scripts/upstream_outbox.py:186` (`os.open` `O_RDONLY`, a read) | `read_regular_bytes` | `out/outbox.md` | no | none | outside unchanged; returns the content of the link target | outside unchanged; returns the content of the file in the linked directory |
| `hooks/safe_write.py:117,118` | `_plain_replace` | - | is the helper | Windows only | not measured | not measured |
| `hooks/safe_write.py:129` | `_plain_parents` | - | is the helper | Windows only | not measured | not measured |
| `hooks/safe_write.py:145` | `_plain_make_link` | - | is the helper | Windows only | not measured | not measured |
| `hooks/safe_write.py:155` | `_plain_delete` | - | is the helper | Windows only | not measured | not measured |

| Note | Text |
| :--- | :--- |
| `write_bridge_locks` | The two rows change outside only when `.agents` itself is a link (the root resolves through it). The host template sets a write deny on `./.agents`; that is a configuration, not a boundary (`RA-19`) |
| `cursor_adapter` | H1 by static reach only: `hooks/on_init.py:148` passes no `--target`, so the installer runs `claude` |
| Reach `none` | Runs from the boot, `make install`, operator commands or the MCP broker |

### Writes made by git itself

| Site | What git writes | Reach |
| :--- | :--- | :--- |
| `hooks/git_data.py:246,268,271` `init`, `symbolic-ref`, `update-ref` (C10-C12, N06) | The private git directory under `TemporaryDirectory` | H2, G1, G2 |
| `scripts/submodule_purity.py:143,176,222` `update-index`, `status` (C22, C24, C25, N08) | The private index (iso-sub `GIT_DIR`) | H2, G1, G2 |
| `scripts/github_broker.py:412,562` `init`, `push` | Private repository under the broker home; remote refs | none |
| `scripts/sync_agents_pin.py:196,228,273,329` `fetch`, `status`, `checkout`, `submodule update` | Submodule refs, objects, index, work tree; host submodule | none |

### Temporary directory of `hooks/git_data.py`

| Item | Result |
| :--- | :--- |
| Writes | `copyfile`, `utime`, `mkdir` at lines 235, 236, 291 and `TemporaryDirectory` at line 327 go to a directory created 0700 under `TMPDIR` |
| A link there | Not measured. Criterion: the directory name is random and created by the same call; a same-user process that races it was not built |

## Other programs started by these modules

Static listing. None takes its program name from repository configuration. `sys.executable` and `__file__`-relative script paths are fixed; `git`, `claude`, `openssl`, `curl`, `printenv`, `gh` and the `python3` of the hook commands resolve through the `PATH` of the process (not measured).

| Site | Program | Reach |
| :--- | :--- | :--- |
| `hooks/on_commit.py:1873` | python `scripts/submodule_purity.py` | H2, G1 |
| `hooks/on_commit.py:1941` | python `scripts/check_remediation_chain.py` | H2 |
| `hooks/on_init.py:148` | python `scripts/install.py` | H1 |
| `scripts/session_end_hook.py:46` | python `scripts/session_state.py suspend` | H6 |
| `scripts/session_probe.py:332 gh_call` | `gh` (`api`, `repo view`) | none. Not measured: needs a token and network (`RA-09`); whether `gh` runs `git` with the repository configuration was not tested |
| `scripts/session_start.py:176,358,378,503,732,842` | python: `detect_drift`, `session_state`, `session_probe`, `sync_agents_pin`, `install_lock`, `verify_sandbox_cli`, `check_dependency_advisories`, `install` | none (boot) |
| `scripts/session_start.py:434` | `claude --version` | none (boot) |
| `scripts/verify_sandbox_cli.py:133` | python `-I -c` probes, `printenv`, `curl` | none (boot) |
| `scripts/upstream_intake.py:316` | python `-I -B` child | none (boot) |
| `scripts/github_broker.py:346` | `openssl dgst` | none (MCP broker) |
| `scripts/sync_agents_pin.py:309` | `ssh-keygen`, started by `git verify-tag`; replaceable by `gpg.ssh.program` (row C62) | none |

Python children are started without `-I` except `graph_first_guard.py` and the `upstream_intake` child. In a nucleus checkout `hooks/` and `scripts/` are writable from the Bash sandbox (`ADR-0019`, `KI-059-23`; read, not measured again here), so the git hooks run agent-writable code when a commit is made outside the sandbox.

## Comparison with KI-066-5

| KI-066-5 caller | `git` call measured here | Runs `gpg.program` (repository config, signed commit) | Also runs (not in the first text of KI-066-5) | Hook reaches it |
| :--- | :--- | :--- | :--- | :--- |
| `session_state.py` | `log -1 --format=%s` (604), `log --format=%h%x09%s` (635) | yes, both | `ls-tree` (574): lazy fetch | no: H6 runs `suspend` only (static and trace) |
| `detect_drift.py` | `log --oneline` (169), `log -1 --format=%s` (218) | yes, both | `diff-tree` (221): `core.fsmonitor`, lazy fetch | no |
| `session_probe.py` | `log -1 --format=%H -- <patterns>` (105) | yes | lazy fetch | no |
| `upstream_outbox.py` | `log --format=%H -G` (730), `log --format=%s` (733) | yes, both | 730: `textconv`, lazy fetch | no |
| `sync_agents_pin.py` (not in the first text) | `diff`, `status`, `checkout`, `fetch`, `verify-tag`, `submodule update` | `verify-tag`: `gpg.ssh.program` | see rows C57 to C65 | no |
| `check_fix_reproduces.py`, `check_graph_usage.py`, `check_host_terms.py`, `unit_cost.py` | not in the module list | not measured (outside scope) | not measured | no: absent from the output of `reach.py` |

No hook runs a `git log` or `git show <commit>`. `hooks/on_commit.py:235` `show :0:<path>` and `scripts/install_broker.py:149` `show <ref>:<path>` print a blob.

## verify-tag accepts a forged tag

Recorded as `KI-066-30`. This section describes `scripts/sync_agents_pin.py` at `57da2a2f`; B-22 (`d30c7d2e`) and B-23 (`209d532b`) changed the file afterwards and are not measured here. The cases that remained after B-22 are `KI-066-33`.

Script `forge.py`: a throwaway repository with a `config/allowed_signers` file and a tag object written with `git hash-object`.

| Step | Result |
| :--- | :--- |
| Tag `v9.9.9` with a junk SSH signature; `sync_agents_pin.verify_tag(repo, "v9.9.9")` | `False` (control) |
| `git config gpg.ssh.program <fake>` in that repository; same call. The fake answers `find-principals` and `verify` as `ssh-keygen` does | `True`; the fake ran for `find-principals` and `verify` |

| Item | Detail |
| :--- | :--- |
| Cause at `57da2a2f` | The `-c gpg.format=ssh` and `-c gpg.ssh.allowedSignersFile=` options of `scripts/sync_agents_pin.py:303-307` do not pin the program |
| Caller 1 | `sync_agents_pin.bump_if_behind`: repository `.agents`; in a host its configuration is `.git/modules/.agents/config`, on which the template sets a write deny (a configuration, not a boundary, `RA-19`) |
| Caller 2 | `install_broker.validate_ref` (`--tag`); `GITHUB_BROKER_SETUP_GUIDE.md` 3.5 requires a fresh clone the sandbox cannot write (read, not measured) |
| Hook reach | None |

## Not measured

| Item | Criterion |
| :--- | :--- |
| Calls added to `scripts/sync_agents_pin.py` by B-22 and B-23 | Committed after `57da2a2f`, the commit measured (`KI-066-30`, `KI-066-33`) |
| Windows fallback writes of `hooks/safe_write.py` (lines 117, 118, 129, 145, 155) and Windows in general | Run only when `os.name == "nt"`; no Windows machine |
| The 8 POSIX write lines inside `hooks/safe_write.py`, line by line | They implement the helper rows; measured through those callers, not one by one |
| A link swapped in during the call (race), for any write | Not built |
| A linked project root, for any write | `safe_write` trusts `root` by design |
| Hard links, for any write | Not built |
| A link in the temporary directory of `hooks/git_data.py` | See [its table](#temporary-directory-of-hooksgit_datapy) |
| Link cases for the writes that `git` itself makes | No case built |
| `gh` of `scripts/session_probe.py:332` | Needs a token and network (`RA-09`) |
| `PATH` resolution of started programs | Not built |
| `credential.helper`, `core.askPass`, HTTP transport settings | Needs an HTTP server; the sandbox refuses a local bind. Affects only `fetch`, `ls-remote`, `push` (no hook runs them) |
| `core.pager`, `pager.<cmd>` | git starts a pager only on a terminal; every call captures output. No control without a terminal |
| Push of `scripts/github_broker.py:562` to GitHub | Measured against a local bare path instead |
| `GIT_*` variables other than `GIT_CONFIG_COUNT`, `GIT_CONFIG_PARAMETERS`, `GIT_EXTERNAL_DIFF`, `GIT_SSH_COMMAND` | Not enumerated |
| `gc.auto` maintenance, `merge` drivers, `core.editor`, `sendemail` | No call here merges, edits or mails; `pre-auto-gc` is covered by the hooks vectors only as far as git triggers it |
| Global and system configuration files | Not writable from the sandbox by the deny rules; not measured again. An `include` from the repository file is measured |
| Whether the Bash sandbox lets an agent write `.git/config` and `.git/hooks` of a real project | Not attempted on any real repository. Every result assumes the write is possible; `ADR-0019` records `.git/hooks` as denied (read) |
| Git versions and platforms other than the one above | Not available in the measurement run |
| Blind spot of the extractor: a call made through `getattr` or a rebound function name | `more/sites.py` reads names in the syntax tree. `getattr` on `os` occurs only for flag constants |
| Blind spot of the extractor: writes made by a started program | Not visible in the syntax tree of the caller; the writes of `git` are listed by hand above |
| Blind spot of the extractor: code outside `hooks/*.py` and `scripts/*.py` | Not read, shell scripts included |
| Writes of `scripts/` modules outside the set and not listed above | No hook reaches them |
