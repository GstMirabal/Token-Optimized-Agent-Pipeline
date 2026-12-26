# Installer writes through a link — design draft for `KI-063-6`, `KI-063-7` and `KI-063-8`

Status: draft, not implemented. It was unit S-08 of Sprint 063. Audit rounds 9 to 12 (`task_scope.md`) each opened an `S0`-`S2` in that unit, and the human's decision of 2026-12-26 moved it to appendix 066 of the program queue. The defects stay open.

## Defects

Measured by the audit at `6889f52f` in throwaway repositories, with `python3 .agents/scripts/install.py --target claude` in a host unless stated.

| KI | Linked path | At base |
| :--- | :--- | :--- |
| `KI-063-8` | `.mcp.json` or `.claude/settings.json`, existing or dangling | Exit 0; the outside file is created or changed |
| `KI-063-7` | `.claude`, to an existing directory | Exit 0; 62 entries outside; 31 in the nucleus |
| `KI-063-7` | `.claude/skills` | Exit 0; 30 entries outside, and `remove_retired_skills` deletes an outside link that has the installer's link text |
| `KI-063-6` | `.claude/agents`, `.claude/commands/agents`, or a dangling git hook link | Exit 0; 14 and 13 entries outside; the outside hook file is created |

`hooks/on_init.py` runs the installer at session start. Whether an agent in a sandboxed session can create one of these links is `not measured`.

## Why a change of the JSON writes alone is not enough

The unit changed how one file is written. Each round then found a wrong answer to a wider question: what the whole install does after it refuses a file.

| Behavior on a refused file | Result | Round |
| :--- | :--- | :--- |
| `root` is the folder of the file | A linked `.claude` is followed and `settings.json` is written outside | 9, RV-63-61 |
| Print a message and treat the file as absent | With `settings.local.json` linked, the check of `sandbox.excludedCommands` passes: exit 0, base 2 | 10, RV-63-64 |
| Stop at any refusal | With `.mcp.json` linked, the `with_env.py` exclusion stays and no git hook is installed | 11, RV-63-66 |
| Keep `exists()` in front of the read | With `.claude` linked to an empty directory, 61 entries are written outside before the refusal | 11, RV-63-68 |
| Stop only at a refusal before the first write | With `.claude/settings.json` linked, the exclusion stays and no git hook is installed, in a host and in the nucleus | 12, RV-63-69 |

## Requirements

| # | Requirement | Origin |
| :--- | :--- | :--- |
| 1 | The unit starts from an enumeration of every write, delete and link that `scripts/install.py` makes, not from the measured ones | `KI-063-6` |
| 2 | JSON writes and reads use `hooks/safe_write.py` with the project root as `root`, and no `exists()` runs before a read | RV-63-61, RV-63-68 |
| 3 | A destination without write permission is still refused: `safe_write.replace_bytes` replaces a read-only file | RV-63-25 |
| 4 | A refused read never counts as an absent file in the check of `sandbox.excludedCommands` | RV-63-64 |
| 5 | A refused file does not skip a protection that the base installs: the three git hooks, and the removal of the `with_env.py` exclusion from a `settings.local.json` that reads without following links | RV-63-66, RV-63-69 |
| 6 | The exit code is `HOST_FILE_REFUSED` and no bridge lock is written | RV-63-64 |
| 7 | The `Not written:` line names the component that is a link: `.claude`, not `.claude/settings.json` | RV-63-70 |
| 8 | The two `HOST_FILE_REFUSED` messages of `scripts/session_start.py` say that the install can be incomplete, if a step can be skipped | RV-63-67 |

A form that meets requirements 2 to 6 for the JSON files was measured in round 12 ("alt", RV-63-69): exit 4, nothing written outside, the three hooks installed. It still skips the `.gitignore` entries, the `CLAUDE.md` import and, with `--target both`, the Cursor bridge. Requirement 7 was not measured.

## Tests

- One test per linked path of "Defects", in a host, and `.claude` and `.claude/settings.json` also in the nucleus. `.claude` is linked to an empty directory.
- Each test asserts exit `HOST_FILE_REFUSED`, no file created, changed or deleted at the link target, and the three git hooks installed (not the linked one, when the link is a git hook file).
- The `.mcp.json` and `.claude/settings.json` tests also assert that the exclusion is removed.
- `tests/test_install_permission.py` and `tests/test_install_with_env_render.py` pass without edits (RV-63-36). The census of `tests/test_hook_writes.py` changes with the writes.
- Five tests of `tests/test_install.py` and `tests/test_install_nucleus_sandbox.py` use a project root that they never create; the measured form creates it before it writes (round 10).
