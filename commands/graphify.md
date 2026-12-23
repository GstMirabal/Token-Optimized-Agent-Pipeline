---
description: "Turn any folder of files into a navigable knowledge graph"
---

Follow the graphify skill installed at @.agents/skills/graphify/SKILL.md (nucleus: `skills/graphify/SKILL.md`) to run the full pipeline.

If no path argument is given, use `.` (current directory).

## Command rules (they win over the skill)

Where the skill and this section differ, follow this section.

### Interpreter

This block replaces the skill's Step 1 and its `Interpreter guard` for subcommands. Run it from the project root before any graphify command, the skill's fast path included.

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
| `"command": "python3"` in the MCP configuration example | The absolute path of the interpreter above |
