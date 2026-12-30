---
description: "Turn any folder of files into a navigable knowledge graph"
---

Follow the graphify skill installed at @.agents/skills/graphify/SKILL.md (nucleus: `skills/graphify/SKILL.md`) to run the full pipeline.

If no path argument is given, use `.` (current directory).

## Command rules (they win over the skill)

Where the skill and this section differ, follow this section.

### Interpreter

This block replaces the skill's Step 1 and its `Interpreter guard` for subcommands. Run it from the project root before any graphify command.

| Mode | Interpreter (`PY`) |
| :--- | :--- |
| Nucleus | `"$(pwd)/venv_skillopt/bin/python"` |
| Host | `"$(pwd)/.agents/venv_skillopt/bin/python"` |

1. Set `PY` to the value of the table for the mode, then check the import:

```bash
"$PY" -I -c "import graphify"
```

2. If the check fails: STOP, install nothing, report the failure to the human and point to the `pip_setup` step of `workflows/start_workflow.md` (host: `.agents/workflows/start_workflow.md`).
3. If the check passes, write the two files that the later steps of the skill read. Set `PY` as in step 1, and replace `INPUT_PATH` with the scan root:

```bash
mkdir -p graphify-out
printf '%s\n' "$PY" > graphify-out/.graphify_python
(cd INPUT_PATH && pwd) > graphify-out/.graphify_root
```

`.graphify_python` holds the venv path itself, never a resolved system interpreter (do not derive it from `sys.executable`). A subcommand with no scan path does not write `.graphify_root`.

### Prohibited

Run none of the following, even when the skill asks for it:

| Prohibited | Includes |
| :--- | :--- |
| `uv tool` installs | `uv tool install`, `uv tool run` |
| `pip install` | With or without `--break-system-packages`; the `[gemini]` and `[video]` extras |
| `graphify hook install` | The git hook |
| `graphify claude install` | The section written into `CLAUDE.md` |
| Any other install the skill asks for | Packages and tools |

Report an unavailable extra to the human; do not install it.

### Invocation form

The console script is not used (`rules/graphify.md`). `-I` stops a `graphify/` folder of the project from replacing the package. `PY` is the interpreter above; in a new shell block, set `PY="$(cat graphify-out/.graphify_python)"`.

| The skill writes | Run |
| :--- | :--- |
| `graphify <cmd>` | `"$PY" -I -m graphify <cmd>` |
| `python3 -m graphify <cmd>` | `"$PY" -I -m graphify <cmd>` |
| `python3 -m graphify.<module>` | `"$PY" -I -m graphify.<module>` |
| `"command": "python3"` in the MCP configuration example | The absolute path of the interpreter above. Add `-I` as the first element of `args`, and use a server name other than `graphify`, because the installer retired that name. |
| `$(cat graphify-out/.graphify_python)` | `"$PY" -I` |

Keep the quotes around `"$PY"`. A project path with a space then stays one word.

### Questions

This section replaces the skill's `Fast path` and its `/graphify query` subcommand. Run no step of either one.

Answer questions about the code with `scripts/graph_query.py`:

| Mode | Command |
| :--- | :--- |
| Nucleus | `python3 scripts/graph_query.py <subcommand> ...` |
| Host | `python3 .agents/scripts/graph_query.py <subcommand> ...` |

In a host, the command reads the graph of the project.

| Subcommand | Operands |
| :--- | :--- |
| `callers` | `<file> <symbol>` |
| `callees` | `<file> <symbol>` |
| `dependents` | `<file>` |
| `impact` | `<file>` |
| `path` | `<file> <from_symbol> <to_symbol>` |

Natural-language queries are not used (`rules/graphify.md`, "Rules" list).

For a corpus that is not code, read `graphify-out/GRAPH_REPORT.md`. Read `graphify-out/wiki/index.md` too, if it exists.

When the skill offers to run `/graphify query` after a build, do not run it. Answer the question as this section says.
