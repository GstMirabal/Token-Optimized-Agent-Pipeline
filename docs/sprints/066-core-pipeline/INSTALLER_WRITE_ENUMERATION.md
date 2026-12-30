# Write enumeration of `scripts/install.py` — Sprint 066, unit I-01

Every write, delete and link of the installer, with the unit that covers it (plan decision D8). Line numbers are those of commit `19291884`.

## Method

| Item | Value |
| :--- | :--- |
| Measured commit | `19291884` |
| Census command (from the repository root) | `venv_skillopt/bin/python -B -c "import sys; sys.path.insert(0,'tests'); from pathlib import Path; from test_hook_writes import writes_of; [print(f,c,n) for (f,c),n in sorted(writes_of(Path('scripts/install.py').read_text()).items())]"` |
| Census result | 17 (function, call) entries, 17 calls, equal to the `REVIEWED` entries of `scripts/install.py` |
| Helper calls | AST listing of `safe_write.*` calls: `replace_bytes` at lines 177, 780, 819; `read_bytes` at 174; no `delete_file` |
| Started programs | AST listing of `subprocess.*` calls: lines 768 and 800; no `os.system`, `os.exec*`, `os.spawn*` or `os.popen` call |
| "measured" | A throwaway script called the installer function on temporary directories with a planted link, on macOS |
| "code" | Read in the source; not run |

| Short name | Run that reaches the row |
| :--- | :--- |
| `HC` | Host, `--target claude` or `both` |
| `HU` | Host, `--target cursor` or `both` |
| `NC` | Nucleus, `--target claude` or `both` |
| `NA` | Nucleus, every target |

Project root: the host root in a host, the framework root in the nucleus. In a host, `.agents/` paths are the submodule.

## Writes, deletes and links

"Last" is the last component of the destination; "Dir" is an intermediate directory below the project root.

| # | Function (file:line) | Call | Destination path | Operation | Follows a link today (last / Dir) | Reached in | Covering unit |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| W1 | `link_one` (`scripts/install.py:186`) | `dest.parent.mkdir` | Parent of each bridge link (table "Callers") | mkdir | Last: yes, a linked parent that is a directory is accepted; a dangling one raises (code). Dir: yes (measured) | HC, NC | I-05 |
| W2 | `link_one` (`scripts/install.py:196`) | `dest.symlink_to` | Each bridge link (table "Callers") | link | Last: no, an existing link returns first (measured). Dir: yes, the link is created outside (measured) | HC, NC | I-05 |
| W3 | `link_one` (`scripts/install.py:202`) | `shutil.copytree` | Same as W2, directory source; only after `symlink_to` raises `OSError` | create | Last: no, the `is_symlink` and `exists` checks return first (code). Dir: yes (measured with `symlink_to` forced to fail) | HC, NC | I-05 |
| W4 | `link_one` (`scripts/install.py:204`) | `shutil.copy2` | Same as W2, file source; only after `symlink_to` raises `OSError` | create, chmod | Last: no (code). Dir: yes (measured with `symlink_to` forced to fail) | HC, NC | I-05 |
| W5 | `_remove_retired_link` (`scripts/install.py:242`) | `entry.unlink` | `.claude/skills/<name>` | delete | Last: no, the link itself is removed. Dir: yes, a link with the installer's text is deleted below a linked `.claude/skills` (measured) | HC | I-05 |
| W6 | `_write_json` (`scripts/install.py:329`) | `dest.parent.mkdir` | `.claude/` (and the project root for `.mcp.json`, which exists) | mkdir | Last: yes, a linked `.claude` directory is accepted (measured through W7); a dangling one raises `FileExistsError` (measured). Dir: none | HC, NC | I-03 |
| W7 | `_write_json` (`scripts/install.py:330`) | `dest.write_text` | `.claude/settings.json`, `.mcp.json`, `.claude/settings.local.json` | create, replace | Last: yes, existing and dangling (measured). Dir: yes (measured) | HC, NC | I-03 |
| W8 | `write_bridge_locks` (`scripts/install.py:815`) | `legacy_lock.unlink` | `.agents/.claude_bridge.lock` (nucleus: `.claude_bridge.lock`) | delete | Last: no, the link is removed and its target stays (measured); a dangling link stays, because `exists` is false (measured). Dir: none | HC, HU, NA | None: justified in F1 |
| W9 | `install_git_commit_msg` (`scripts/install.py:986`) | `hooks_dir.mkdir` | `.git/hooks/` | mkdir | Last: yes, a linked directory is accepted (measured through W10). Dir: yes, `.git` (measured) | HC, HU, NA | I-04 |
| W10 | `install_git_commit_msg` (`scripts/install.py:1012`) | `hook_path.write_text` | `.git/hooks/commit-msg` | create | Last: yes if dangling; a link to an existing file is not written (measured). Dir: yes, `.git` and `.git/hooks` (measured) | HC, HU, NA | I-04 |
| W11 | `install_git_commit_msg` (`scripts/install.py:1013`) | `hook_path.chmod` | `.git/hooks/commit-msg` | chmod | Last: yes if dangling (measured, `0755` on the outside file). Dir: yes (code) | HC, HU, NA | I-04 |
| W12 | `install_git_pre_commit` (`scripts/install.py:1036`) | `hooks_dir.mkdir` | `.git/hooks/` | mkdir | Last: yes (measured through W13). Dir: yes (measured) | HC, HU, NA | I-04 |
| W13 | `install_git_pre_commit` (`scripts/install.py:1061`) | `hook_path.write_text` | `.git/hooks/pre-commit` | create | Last: yes if dangling; a link to an existing file is not written (measured). Dir: yes (measured) | HC, HU, NA | I-04 |
| W14 | `install_git_pre_commit` (`scripts/install.py:1062`) | `hook_path.chmod` | `.git/hooks/pre-commit` | chmod | Last: yes if dangling (measured). Dir: yes (code) | HC, HU, NA | I-04 |
| W15 | `install_git_pre_push` (`scripts/install.py:1076`) | `hooks_dir.mkdir` | `.git/hooks/` | mkdir | Last: yes (measured through W16). Dir: yes (measured) | HC, HU, NA | I-04 |
| W16 | `install_git_pre_push` (`scripts/install.py:1101`) | `hook_path.write_text` | `.git/hooks/pre-push` | create | Last: yes if dangling; a link to an existing file is not written (measured). Dir: yes (measured) | HC, HU, NA | I-04 |
| W17 | `install_git_pre_push` (`scripts/install.py:1102`) | `hook_path.chmod` | `.git/hooks/pre-push` | chmod | Last: yes if dangling (measured). Dir: yes (code) | HC, HU, NA | I-04 |
| H1 | `add_claude_import` (`scripts/install.py:699`) | `_append_to_host_file` (`replace_bytes` at line 177) | `CLAUDE.md` | create, replace | Last: no, refused and recorded (measured). Dir: none | HC | No change: already through `safe_write`, refusal recorded |
| H2 | `ensure_gitignore_entries` (`scripts/install.py:745`) | `_append_to_host_file` (`replace_bytes` at line 177) | `.gitignore` | create, replace | Last: no, refused and recorded (measured). Dir: none | HC, HU | No change: already through `safe_write`, refusal recorded |
| H3 | `install_nucleus_bridge` (`scripts/install.py:960`) | `_append_to_host_file` (`replace_bytes` at line 177) | `CLAUDE.md` (nucleus) | create, replace | Last: no (code, same function as H1). Dir: none | NC | No change: already through `safe_write`, refusal recorded |
| H4 | `scaffold_identity_config` (`scripts/install.py:780`) | `safe_write.replace_bytes` | `identity.config.json` | create | Last: no; a dangling link is refused and recorded; a link to an existing file is skipped with no record, because of `dest.exists` at line 762 (both measured). Dir: none | HC | I-03 (JSON write; the write call needs no change: already through `safe_write`) |
| H5 | `write_bridge_locks` (`scripts/install.py:819`) | `safe_write.replace_bytes` | `.agents/.bridge_claude.lock`, `.agents/.bridge_cursor.lock` (nucleus: without `.agents/`) | create, replace | Last: no, refused and recorded (measured). Dir: none | HC, HU, NA | No change: already through `safe_write`, refusal recorded |
| P1 | Not yet in the code (plan D9) | To be written | A file under `.agent_state/`; the plan does not name it | create | Not applicable | The plan does not state it | I-06 |

## Callers of the functions that write more than one destination

| Function | Call site | Destination | Reached in |
| :--- | :--- | :--- | :--- |
| `link_one` | `scripts/install.py:953` | `.claude/commands/agents/<file>.md` | NC |
| `link_one` | `scripts/install.py:956` | `.claude/agents/<file>.md` | NC |
| `link_one` | `scripts/install.py:1128` | `.claude/agents/<file>.md` (profile) | HC, with a profile |
| `link_one` | `scripts/install.py:1133` | `.claude/skills/<dir>` (profile) | HC, with a profile |
| `link_one` | `scripts/install.py:1191` | `.claude/agents/<file>.md` | HC |
| `link_one` | `scripts/install.py:1194` | `.claude/commands/agents/<file>.md` | HC |
| `link_one` | `scripts/install.py:1199` | `.claude/skills/<dir>` | HC |
| `_write_json` | `scripts/install.py:484` (`merge_into`, called at 1201) | `.claude/settings.json` | HC |
| `_write_json` | `scripts/install.py:484` (`merge_into`, called at 1204) | `.mcp.json` | HC |
| `_write_json` | `scripts/install.py:872` (`merge_platform_env`, macOS only) | `.claude/settings.json` | HC |
| `_write_json` | `scripts/install.py:938` (`merge_nucleus_sandbox`) | `.claude/settings.json` | NC |
| `_write_json` | `scripts/install.py:526` (`prune_rendered_exclusions`, called at 940 and 1205) | `.claude/settings.local.json` | HC, NC |
| `add_claude_import` | `scripts/install.py:1138` (profile rules) | `CLAUDE.md` | HC, with a profile |
| `ensure_gitignore_entries` | `scripts/install.py:1208`, `1305` | `.gitignore` | HC, HU |

## Started programs

No program that `scripts/install.py` starts writes a file.

| Function (file:line) | Command | Reason it does not write |
| :--- | :--- | :--- |
| `scaffold_identity_config` (`scripts/install.py:768`) | `git -C <host root> remote get-url origin` | Reads the remote address from the git configuration (code) |
| `current_submodule_commit` (`scripts/install.py:800`) | `git -C <framework root> rev-parse HEAD` | Resolves a ref and prints it (code) |

## Writes made by imported functions

| Imported from | Function called by `install.py` | What it writes | Link handling | Reached in |
| :--- | :--- | :--- | :--- | :--- |
| `scripts/cursor_adapter.py` | `install_cursor_bridge` (lines 1266 and 1304), through `_put` (`cursor_adapter.py:80-98`) | Creates or replaces `.cursor/commands/*.md`, `.cursor/rules/*.mdc`, `.cursor/agents/*.md`, `.cursor/mcp.json`; creates their directories; `root.mkdir` at line 93 names the project root itself | `safe_write.replace_bytes`: a linked `.cursor` or `.cursor/commands` is refused and returned, nothing written outside (measured) | HU, nucleus with `--target cursor` or `both` |
| `scripts/cursor_adapter.py` | Same call, through `_prune_dir` and `_delete` (`cursor_adapter.py:207-243`) | Deletes files of `.cursor/commands`, `.cursor/rules`, `.cursor/agents` that the mirror does not expect | `safe_write.delete_file`: with `.cursor` or `.cursor/commands` linked, an outside file was not deleted (measured) | HU, nucleus with `--target cursor` or `both` |
| `scripts/merge_json.py` | `merge` (lines 481, 870, 895, 899, 934) and `RETIRED_VALUES` | Nothing on disk; it changes the dictionary it receives (code). The writes of `merge_json.main` are not imported | Not applicable | HC, NC |
| `scripts/_mode.py` | `is_nucleus` (line 312) | Nothing (code) | Not applicable | Only in the message of a denied write |
| `scripts/install_broker.py` | `graph_home` (line 900) | Nothing (code). `write_atomic` of that module is not imported | Not applicable | NC |

## Checks before a write that follow a link

Requirement 2 of `docs/sprints/063-core-pipeline/INSTALLER_LINK_WRITES_DRAFT.md` forbids an `exists()` in front of a read. "Follows" is the behavior of the Python call on a linked path (code).

| Function (file:line) | Call | Path | Write it precedes | Follows | Covering unit |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `_lines_of` (155) | `is_file`, `read_text` | `CLAUDE.md`, `.gitignore` | H1, H2, H3 | Yes. A link that already holds the lines is left alone, by the docstring of the module | No change: it reads only, and the write refuses a link |
| `remove_retired_skills` (276-281) | `is_dir`, `resolve`, `samefile`, `iterdir` | `.claude/skills` | W5 | Yes; only a target inside the framework checkout stops it | I-05 |
| `_is_retired_link` (227) | `is_file` | `.claude/skills/<name>/SKILL.md` | W5 | Yes; the link target is what it judges | I-05 |
| `_clean_skill_entry` (259) | `is_dir` | `.claude/skills/<name>` | None (message only) | Only through a linked parent; a linked entry returns at line 256 | I-05 |
| `link_one` (192) | `dest.exists` | Each bridge link | W2, W3, W4 | Dir only; a linked last component returns at line 187 | I-05 |
| `link_one` (200-201) | `resolve`, `is_dir` | Source of the copy | W3, W4 | Yes, and from a linked parent the source resolves beside the link target (measured) | I-05 |
| `merge_into` (479) | `dest.exists`, `read_text` | `.claude/settings.json`, `.mcp.json` | W7 | Yes | I-03 |
| `prune_rendered_exclusions` (509, 511) | `dest.exists`, `read_text` | `.claude/settings.local.json` | W7 | Yes | I-03 |
| `_excluded_commands` (540, 542) | `dest.exists`, `read_text` | `.claude/settings.json`, `.claude/settings.local.json` | Every write of the host Claude bridge | Yes | I-03 (requirement 4) |
| `scaffold_identity_config` (762) | `dest.exists` | `identity.config.json` | H4 | Yes | I-03 |
| `merge_platform_env` (869) | `dest.exists`, `read_text` | `.claude/settings.json` | W7 | Yes | I-03 |
| `merge_nucleus_sandbox` (925, 937) | `dest.exists`, `read_text` | `.claude/settings.json` | W7 | Yes | I-03 |
| `write_bridge_locks` (814) | `legacy_lock.exists` | `.claude_bridge.lock` | W8 | Yes | None: justified in F1 |
| `install_git_*` (984, 1034, 1074) | `hooks_dir.parent.is_dir` | `.git` | W9 to W17 | Yes | I-04 |
| `install_git_*` (1001-1002, 1050-1051, 1090-1091) | `hook_path.exists`, `read_text` | The three hook files | W10, W13, W16 | Yes | I-04 |
| `install_profile_from_dir` (1125, 1130, 1135) | `is_dir`, `glob`, `iterdir` | Source folders of the profile | Profile rows of "Callers" | Yes; they are sources, not destinations | No change |
| `main` (1292) | `is_dir` | `<framework root>/.git` | Selects the nucleus or the host branch | Yes | No change: it selects a branch and writes nothing |
| `_prune_dir` (`cursor_adapter.py:221-224`) | `is_dir`, `iterdir`, `is_file` | `.cursor/<sub>` | Deletes of the mirror | Yes; `delete_file` then refuses the linked directory | No change |

## Findings

| # | Row | Location | Why no unit covers it | Justification (plan D8) |
| :--- | :--- | :--- | :--- | :--- |
| F1 | W8 and its check | `scripts/install.py:814-815` | The delete of the legacy lock `.claude_bridge.lock` is not a JSON access (I-03), a git hook (I-04), a bridge link or a retired skill (I-05), or the registration date (I-06) | The delete stays outside `hooks/safe_write.py`, and its entry stays in `REVIEWED` of `tests/test_hook_writes.py`. It removes one fixed name directly below the framework root: a link there is removed and its target stays (measured), and no intermediate directory lies below the root. No path outside the root can be deleted through it |
| F2 | W6, the part that stays at `b142f7a3` | `scripts/install.py:505` | I-03 moved the creation of `.claude/` to `hooks/safe_write.py`; the `mkdir` of `_write_json` now names only `root`, the project root (code) | The call stays outside `hooks/safe_write.py`, and its entry stays in `REVIEWED` of `tests/test_hook_writes.py`. The project root is the folder from which `safe_write` starts its walk, so it must exist first, and no component below it is created by this call (code) |

## Operations added after `19291884`

Line numbers of this table are those of commit `b142f7a3`.

| Function (file:line) | Call | Path | Operation | Reached in | Unit |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `_record_guard_date` (`scripts/install.py:714`) | `_write_json`, which writes with `safe_write.replace_bytes` | `.agent_state/graph_guard_registered.json` | create | HC, NC with the guard installed | I-06, QG3-1 |
| `_discard_guard_date` (`scripts/install.py:729`) | `safe_write.delete_file` | `.agent_state/graph_guard_registered.json` | delete, only of the file that the same run created | HC, NC with the guard installed | QG3-1 |

## Facts measured for the covering units

| Unit | Fact |
| :--- | :--- |
| I-03 | A dangling `.claude` link makes `_write_json` raise `FileExistsError`, which `_write_json` does not translate into a refusal (measured) |
| I-03 | A linked `identity.config.json` whose target exists produces no refusal line and no record (measured) |
| I-05 | The copy fallback (W3, W4) writes a tree and copies permission bits. `hooks/safe_write.py` at this commit has no tree copy, and `replace_bytes` does not take the permission bits of a source (code) |

## Limits of this enumeration

| Limit | State |
| :--- | :--- |
| The census does not recognise a call through `getattr` or an alias, or a write by a started program (docstring of `tests/test_hook_writes.py`) | Started programs are listed above; `getattr` and aliases were not searched by an instrument |
| Python writes bytecode caches when it imports the modules above | An interpreter write with no call in the source; not measured |
| Windows behavior of `safe_write` (follows links, by its docstring) | Not measured |
