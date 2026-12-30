# Rule Context: Graphify Sovereignty

Consult the graphify knowledge graph at `graphify-out/` for codebase and architecture questions (rung 1 of `rules/token_economy.md`).

## graphify

This project has a graphify knowledge graph at graphify-out/.

**Invocation form — always the module, never the console-script.** Run
`<checkout>/venv_skillopt/bin/python -m graphify <cmd>` (host: `.agents/venv_skillopt/bin/python -m graphify …`). The `venv_skillopt/bin/graphify` console-script carries an absolute shebang to the venv's build path and fails with `bad interpreter` whenever `.agents` sits at a path other than where the venv was created (submodule checkout, copied tree, renamed nucleus). `venv_skillopt/bin/python` is a symlink to the system interpreter and resolves under any path, so the `-m graphify` form works where the bare `graphify` command does not. `scripts/check_venv_relocatable.py` (run by `start_workflow.md` `pip_setup`) exits `2` when the venv itself is stale and must be rebuilt.

## Which graph route

The base route is `scripts/graph_query.py` (host: `.agents/scripts/graph_query.py`), with no MCP server.

| Need | Route |
| :--- | :--- |
| Relations between symbols or files | `python3 scripts/graph_query.py <subcommand>`; subcommands and exit codes: the Structural-first protocol rule below. `[]` for a `.md` file is not proof that no file names it. |
| File content | A partial read of the file (`offset`/`limit`). |
| Literal text | `grep -n <pattern> <file>` on a named file. A recursive search comes after a graph query (Structural-first protocol rule below). |
| An open question | Ask it as `graph_query.py` queries on named symbols or files. For broad architecture review, read `graphify-out/GRAPH_REPORT.md`. |
| MCP servers | None is part of the base route. `claude/mcp.json` ships no server. `agents-graph` (`scripts/graph_mcp.py`) is not part of the base. |

| Item | Fact |
| :--- | :--- |
| **Vendored MCP example** | The MCP example in `skills/graphify/SKILL.md` lacks `-I`. A registration MUST put `-I` as the first argument: without it, a `graphify/` package in the host root is imported in place of the installed one, outside the sandbox. That file is third-party and is not edited (`rules/skills_and_integrations.md` section 3). |

## Deep mode and the provider key (Sprint 055)

The AST-only rebuild (`scripts/graph_update.py`, agent form in Rules below) needs no key. `graphify extract . --mode deep` calls an LLM provider and needs a key in the process environment. Sandbox behaviour for every command below is in the single table `rules/project_topology.md` section 4; this section does not restate it.

| Item | Fact |
| :--- | :--- |
| **Variables read** | graphifyy 0.9.121 reads 8 provider key variables, from the environment only: `ANTHROPIC_API_KEY`, `AZURE_OPENAI_API_KEY` (with `AZURE_OPENAI_ENDPOINT`), `DEEPSEEK_API_KEY`, `GEMINI_API_KEY`, `GOOGLE_API_KEY`, `MOONSHOT_API_KEY`, `OLLAMA_API_KEY`, `OPENAI_API_KEY`. The reproducer below also prints `GRAPHIFY_API_KEY`: it is the key `graphify serve` requires on its HTTP transport, not a provider key. The Bedrock backend selects credentials through `AWS_PROFILE`, `AWS_REGION` and `AWS_DEFAULT_REGION`. |
| **Reproduce the list** | `grep -rhoE '[A-Z_]+_API_KEY' <venv site-packages>/graphify` |
| **`.env` loader** | None. graphify never opens `.env`; a key that lives only in `.env` is invisible to it (`GKEY` = 0 variables visible). |
| **Vendored claim superseded** | `skills/graphify/SKILL.md` states that only `GEMINI_API_KEY` / `GOOGLE_API_KEY` are read. The measured list above supersedes it. That file is vendored and is not edited (`rules/skills_and_integrations.md` section 3). |
| **Agent form (inside the sandbox)** | No sanctioned agent form. Under the sandbox the agent prepares the command and the human runs it (human form below); the agent records the output. Masking of exact `.env` values of length >= 4 in the child's output is NOT a security boundary (`rules/project_topology.md` section 4). |
| **Human form (unsandboxed shell)** | Nucleus: `make graphify-deep` (the only form there). Host: `make -f .agents/Makefile graphify-deep`. The target runs `graphify extract . --mode deep` through `with_env.py`; the human runs it, not the agent. Residual risk: the "After a sandboxed agent session" row in `rules/project_topology.md` section 4. |
| **Allowlist** | `config/with_env_allowlist.json` lists `graphify-extract`, `graphify-extract-deep` and `graphify-label`. `with_env.py` covers only these three names; any other command that needs a secret is run by the human directly. It is nucleus-only: a host does not extend it (`rules/project_topology.md` section 4). The write-denied set is in `rules/project_topology.md` section 4. |
| **`.env` stat (`S-4`)** | The sandbox `.env` deny also refuses `stat()`. `graphify update .` succeeded in the nucleus because graphify skips names equal to `.env`; a host with other `.env*` names, or any full-tree walker, can fail. Sanctioned form: run the walker unsandboxed (human) or scope it. |

Rules:
- Structural-first protocol. For codebase or architecture questions, when `graphify-out/graph.json` exists, query the graph by symbol or file through `python3 scripts/graph_query.py` (host: `python3 .agents/scripts/graph_query.py`) before any recursive grep. Subcommands: `callers <file> <symbol>`, `callees <file> <symbol>`, `dependents <file>`, `impact <file>` and `path <file> <from_symbol> <to_symbol>`. Output is JSON on stdout and exit `2` means `graph.json` is missing, oversized or unparsable, the file or symbol is unknown to the graph, or the arguments are bad. Natural-language queries are not used. A symbol is a function name; methods are not queryable. `scripts/graph_first_guard.py` enforces this protocol as a `PreToolUse` hook (host template `claude/settings.hooks.json`; installed copy in the nucleus, `ADR-0034`) only when `graphify-out/graph.json` exists: it exits `2` on a `Grep` whose `path` is not an existing file, or on a `Bash` command that starts with a search token (`grep` or `egrep` with a recursive flag, `rg`, `git grep`) and does not end on an existing file, when the session transcript holds no earlier graph query. The class of a shell command is decided by its first token only (first-token limit): `cd scripts && grep -r foo .` is not denied. The first token also decides the query, so a query behind `cd ... &&`, a variable assignment or a pipe (`cd /x && python3 scripts/graph_query.py impact a.py`) does not count as a query, and the query runs as the first token. Its `classify()` defines recursive search and query; `scripts/check_graph_usage.py` measures it.
- The `graphify` MCP server was retired from the template `claude/mcp.json`; its MCP tools are not a graph query route. On a host `.mcp.json`, the install removes a `graphify` entry that, `description` aside, equals one the framework created. It keeps a changed entry and prints a notice, which also warns when that entry runs `graphify.serve` without `-I` as the first argument (`scripts/merge_json.py`). Someone who wants the server registers it under another name, with `-I` as the first argument.
- If graphify-out/wiki/index.md exists, navigate it instead of reading raw files
- Read graphify-out/GRAPH_REPORT.md only for broad architecture review or when `scripts/graph_query.py` does not surface enough context
- After modifying code files in this session, run `venv_skillopt/bin/python -I scripts/graph_update.py` (host: `.agents/venv_skillopt/bin/python -I .agents/scripts/graph_update.py`; add `--force` for a full rebuild) to keep the graph current (AST-only, no API cost). If that script exits non-zero, report `⚠️ graph unavailable (sandbox/venv)` to the human and proceed without graph sovereignty for the session — do not silently fall back to recursive grep as though the graph were current.
- **Known coverage gaps.** Observed on graphify 0.9.121 after the K-01 rebuild (`graph_update.py --force`, 11706 nodes): of the tracked `.md` files, only `rules/graphify.md` and `skills/graphify/SKILL.md` have no node (`graphify.detect` lists `.agents/rules/graphify.md` among the install artifacts of graphify itself that it skips); `.yaml`/`.yml` files are indexed and `rules/token_economy.md` is indexed. Observed on graphify 0.8.30, AST-only mode, and not re-measured on 0.9.121: isolated `.md`/empty-`__init__.py` nodes are normal (no cross-file link extraction for prose/empty files); on 0.8.30 `.yaml`/`.yml` files were never indexed and `rules/token_economy.md` was silently skipped even after a full cache-less rebuild, while every sibling `rules/*.md` indexed. Treat "absent from the graph" as inconclusive for these cases, not as "doesn't exist" — cross-check with `grep`/`git ls-files` before concluding a file is orphaned.
