# 🧭 How to use the Token-Optimized Agent Pipeline slash commands
**File**: `docs/guides/AGENTS_SLASH_COMMANDS_GUIDE.md` (RA-06 Option B naming)
**Module**: AGENTS

---

## 1. Goal
Discover and invoke the `/agents:*` slash commands that map every `workflows/*.md`
protocol to a real command in **Claude Code** and **Cursor**, in both a fresh host
and an already-established (retrofit) repository.

## 2. Prerequisites
- `.agents` added as a Git submodule at the host project root
  (`git submodule add https://github.com/GstMirabal/Token-Optimized-Agent-Pipeline .agents`).
- The bridge installed at least once via `.agents/scripts/install.py --target {claude,cursor,both}`
  (legacy shim: `.agents/scripts/install.sh`, which forwards to `install.py`).
  - **Claude Code:** symlinks `.agents/commands/*.md` into `.claude/commands/agents/`,
    exposing the `/agents:*` namespace so host-defined commands never collide with
    framework ones.
  - **Cursor:** materializes `.cursor/commands/`, `.cursor/rules/*.mdc`, `.cursor/agents/*.md` (https://cursor.com/docs/subagents), and MCP from the same sources.
- A restarted harness session after installation — commands are discovered at
  session start, not live.

## 3. Steps

### 3.1 Retrofitting an already-established repository
If you are adding the framework to an **already established repository**, follow
this sequence to align your architectural roadmap:

1. **Submodule Insertion:** In your root folder:
   `git submodule add https://github.com/GstMirabal/Token-Optimized-Agent-Pipeline .agents`
2. **Bridge Installation:** `.agents/scripts/install.py --target both`
   (or `--target claude` / `--target cursor` alone). Creates Claude Code targets
   under `.claude/` and Cursor targets under `.cursor/`; merges hooks/MCP where
   the target supports them. `install.sh` remains only as a deprecation shim.
3. **AI Session Trigger:** Tell the AI: *"Initialize session using governance
   protocols in `.agents/` and execute `/agents:start`."*
4. **Roadmap Discovery:** The topology mapper will map `docs/active_state.json`
   (scaffolding it on first run — see `start_workflow.md`).
5. **Then follow the canonical onboarding order**, defined once in `agents.md §6`
   and referenced rather than repeated (`RA-14`): **`/agents:harden`** →
   **`/agents:standardization`** → **`/agents:revdoc`** → **`/agents:pipeline`**.
   Each owns a different object — platform controls, artifacts and topology,
   documentation of the code, and change itself — and running them out of order
   produces documentation of a layout that is about to move.

The Orchestrator will automatically scan your source code, identify your
project's current Phase, initialize your local context, and generate persistent
architectural tracking in `docs/roadmaps/`.

### 3.2 Core commands reference
Every `workflows/*.md` protocol maps to a real slash command in `commands/*.md`.
Under Claude Code they install as `/agents:*`; under Cursor they appear as the
matching `.cursor/commands/` entries produced by `install.py --target cursor`.

| Command | Purpose |
| :--- | :--- |
| **`/agents:start`** | **Entry Gate**: Initializes Zero-Memory, installs the bridge on first run, syncs the DevOps/Git Sync agents, and prepares execution limits. |
| **`/agents:pipeline`** | **Orchestration**: The Double-Gate execution pipeline. Distributes tasks across subagents (or sequential ruleset adoption under Cursor). |
| **`/agents:close`** | **Exit Gate**: Extracts heuristics, updates roadmaps, mirrors state, and seals the repo securely. |
| **`/agents:audit`** | **Standards Sweep**: Proactive structural maintenance to purge logic drifts and missing `.md` rules. |
| **`/agents:skill-forge`** | **Tool Registration**: Creates, tests, and natively registers new pipeline tools without mutating production logic. |
| **`/agents:remediation`** | **Rollback & Recovery**: Halts infinite hallucination loops, nukes git to pristine state, and logs negative knowledge. |
| **`/agents:reconcile`** | **Protocol-Failure Recovery**: Restores traceability for commits made without `start` or `close` — rebuilds the Master Ledger entry and phase record from commit bodies and diffs. **Reverts nothing**: the work is good, its record is missing. Not to be confused with `remediation`, which revokes bad work. |
| **`/agents:standardization`** | **Structural**: Enforces the `[layer]/[app]/` dictionary and Technical English purity. |
| **`/agents:extract`** | **Distillation**: Memory indexer handling the "Rule Amendment Loop" (see `agents.md §4`). |
| **`/agents:deployment`** | **Deployment**: Merges the sprint branch to upstream branches and operates CI/CD boundaries. |
| **`/agents:graphify`** | **Knowledge Graph**: Runs the graphify pipeline over the current project into `graphify-out/`. |

Two more sit outside the sprint pipeline and apply to a repository the framework
has not handled before:

| Command | Purpose |
| :--- | :--- |
| **`/agents:harden`** | **Platform Controls**: Turns on secret scanning, private vulnerability reporting, Dependabot, code scanning, and branch protection, in an order that does not lock you out of your own repository. |
| **`/agents:revdoc`** | **Reverse Documentation**: Produces documentation for an existing codebase that is true, and provably so — graph first, every declared path verified, contracts written for every exposed interface. Runs before any remediation on an undocumented repository. |

> [!TIP]
> **Documentation Sovereignty:** All technical docs, implementation plans
> (`docs/sprints/`), and local roadmaps (`docs/roadmaps/`) are tightly bound
> directly to Pipeline tracking under `/docs/`.

### 3.3 Reading the Skills Manifest
The Orchestrator statically routes external tools using
**`.agents/skills/manifest_skills.json`**, drastically reducing token
consumption and discovery time during sessions:

```json
// Example: The Orchestrator statically routes external tools using the Skills Manifest
{
  "name": "omni-context-minimizer",
  "category": "Efficiency",
  "tags": ["token-saver", "ast", "scan"]
}
```

Check the `/workflows/` directory for automated protocols like project
scaffolding. The MCP template merged into the host `.mcp.json` is
`claude/mcp.json`. It ships no server.

If there's more than one valid path:
- **If working inside the `.agents` repo itself (Nucleus Mode)**: the full host
  bridge is refused (`agents.md §5 nucleus_neutrality`); run the installer's
  minimal self-bridge instead — `python3 scripts/install.py` — which links only
  `.claude/commands/agents/*` and `.claude/agents/*` (it links no hooks, skills,
  MCP, or scaffolding) and writes `.claude/settings.json` with the `sandbox` block
  plus only the `PreToolUse` entry of `graph_first_guard.py`, registered when its
  installed copy exists in `$AGENTS_GRAPH_HOME` (default `~/.config/agents-graph`;
  `scripts/install.py`, `ADR-0034`), then restart the session.

## 4. Verify it worked

**Claude Code:**
```bash
ls .claude/commands/agents/
```
Expected: one `.md` file per command listed in §3.2 (`start.md`, `pipeline.md`,
`close.md`, `audit.md`, `skill-forge.md`, `remediation.md`, `reconcile.md`,
`standardization.md`, `extract.md`, `deployment.md`, `graphify.md`, `harden.md`,
`revdoc.md`), and the `/agents:` prefix autocompletes to the same 13 commands.

**Cursor:**
```bash
ls .cursor/commands/
```
Expected: the same 13 stems as `.md` (or harness-equivalent) entries produced by
`install.py --target cursor`.

**Both tools (drift check):**
```bash
python3 .agents/skills/slash-commander/scripts/verify_commands.py
```
Expected: exit `0`; every `commands/*.md` reference resolves and §3.2 of this
guide names every command stem.

## 5. If something goes wrong
| Symptom | Likely cause | Fix |
| :--- | :--- | :--- |
| `/agents:*` commands don't autocomplete in Claude Code | Session started before the bridge was installed | Re-run `.agents/scripts/install.py --target claude` (or `both`), then restart the Claude Code session — commands are discovered at session start, not live. |
| Cursor shows no framework commands under `.cursor/commands/` | Cursor bridge never installed or submodule pin moved | Re-run `.agents/scripts/install.py --target cursor` (or `both`), then restart Cursor. |
| `/agents:pipeline` fails to find project context | `docs/active_state.json` not yet scaffolded | Run `/agents:start` first; it scaffolds `docs/active_state.json` on first run per `start_workflow.md`. |
| Commands collide with host-defined commands of the same name | Bridge installed outside the `/agents:*` / `.cursor/commands/` namespace, or a non-sanctioned mechanism was used | Reinstall exclusively via `.agents/scripts/install.py` — it is the only sanctioned bridge (`agents.md §3 federation`) and never overwrites non-symlinked host content. Legacy `install.sh` only forwards. |
| Orchestrator ignores a new skill | `manifest_skills.json` not updated | Register the skill's `name`/`category`/`tags` entry in `.agents/skills/manifest_skills.json` (see §3.3). |
| `verify_commands.py` fails on this guide | §3.2 missing a `commands/*.md` stem | Add the `/agents:<stem>` row, or remove an orphaned command file — do not weaken the check. |

---
*See also: `.agents/README.md` (Tutorial) · related guides in `docs/guides/`.*
