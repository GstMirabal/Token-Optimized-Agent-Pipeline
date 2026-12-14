# Skill Dependency Report: Sprint 060 (S-04)

**Unit**: S-04 · **Agent**: `skill_architect` · **Input commit**: `f6053b4` (S-03) for `skill_assignment.md` and `task_scope.md`; measured on the working tree of branch `ai-sprint/060`, whose only differences from `f6053b4` are under `docs/sprints/` (`git diff --name-only f6053b4..HEAD | grep -v '^docs/sprints/'` prints nothing).
**Template**: none matches. `docs/standards/templates/` has no dependency-report template (`AUDIT_REPORT_TEMPLATE.md` is a structural audit of one module), so this report is built from the S-04 row. Consumers: S-05 (section 4, alias table) and the re-plan (section 7, findings).

## 1. Scope, count and method

| Item | Value | Command |
| :--- | :--- | :--- |
| Skills with a `scripts/` directory | **23** (the S-04 row says 23; measured equal) | `ls -d skills/*/scripts \| wc -l` |
| Skill directories in total | 34 | `ls -d skills/*/ \| wc -l` |
| Skills without `scripts/` | 11: `accessibility`, `frontend-design`, `graphify`, `nodejs-backend-patterns`, `nodejs-best-practices`, `seo`, `tailwind-css-patterns`, `typescript-advanced-types`, `vercel-composition-patterns`, `vercel-react-best-practices`, `vite` | `for d in skills/*/; do [ -d ${d}scripts ] \|\| basename $d; done` |
| Interpreter named by the row | `venv_skillopt/bin/python` (Python 3.13.13) | `venv_skillopt/bin/python -c 'import sys; print(sys.version)'` |
| Other interpreters measured | `/Library/Frameworks/Python.framework/Versions/3.13/bin/python3` (3.13.13) and `/usr/bin/python3` (3.9.6); neither has any module of section 3 installed | same `find_spec` command per interpreter |
| Stdlib test | `sys.stdlib_module_names` (Python 3.13); a name that is a `.py` stem or directory inside the skill is local | `venv_skillopt/bin/python -I <scan>` where `<scan>` walks `skills/*/scripts/**/*.py` with `ast` and keeps `Import` and `ImportFrom` (level 0) top-level names outside `sys.stdlib_module_names` and outside the local stems |
| Binary test | `grep -rnE 'subprocess\|shutil\.which\|os\.system\|os\.popen\|Popen' skills/*/scripts/` plus the non-`.py` files under `scripts/` (one: `skills/compliance-checker/scripts/kill_switch.sh`) | the grep in this cell |
| Written requirements | `grep -nEi 'pip \|requirements\|install\|node\|pnpm\|npm\|ruff\|mypy\|bandit\|radon\|pytest\|graphify' skills/<skill>/SKILL.md skills/<skill>/README.md` for each of the 23 | the grep in this cell |
| Installed (module) | `venv_skillopt/bin/python -c 'import importlib.util,sys; print(importlib.util.find_spec(sys.argv[1]) is not None)' <module>` | `ModuleNotFoundError` for a dotted name whose parent is absent is read as `False` |
| Installed (binary) | `command -v <binary>` | `MISSING` means no output |
| Installed (distribution version) | `venv_skillopt/bin/python -m pip list \| grep -iE '^(pytest\|PyYAML\|ruff\|graphifyy\|tree-sitter) '` | |
| Pinned | `grep -nE '^<distribution>(\[[a-z,]+\])?==' requirements-*.txt` | line number given as `file:line` |
| Behaviour when absent | run the script in the interpreter that lacks the dependency and record exit and last output line | per row of section 3 |

Nothing was installed. No file was written outside the S-04 report, the sandbox temporary directory and the session scratchpad (`git status --porcelain` is empty apart from this report).

## 2. Difference between the instruction and the row

| Source | Says | Resolution |
| :--- | :--- | :--- |
| Lead instruction | three columns: declared (where), installed, pinned | all three are given in section 3 |
| `task_scope.md` S-04 row and `IMPLEMENTATION_PLAN.md` S-04 row (identical in substance) | three columns: declared in a `requirements-*.txt`, installed in `venv_skillopt`, **behaviour when absent (exit and output)**; plus assigned capability against real invocations; plus the alias table | the row wins: section 3 carries the behaviour column; "declared in" is split in two cells (where written, and which `requirements-*.txt` line pins it) |
| Plan row, Spanish | the verdict rule names RV-66, RV-67 and RV-69; the `task_scope.md` row omits them | no effect on the measurement; the verdict rule is applied as the plan states it |

## 3. Dependencies per skill (23 skills)

Legend: `declared` is where a human-readable requirement is written (`SKILL.md`, `README.md`, `package.json`); `pinned` is a `requirements-*.txt` line; `installed` is measured in `venv_skillopt`.

| Skill | Dependency | Kind | Declared | Installed in `venv_skillopt` | Pinned | Behaviour when absent (measured) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `python-quality-auditor` | `ruff` | module via `sys.executable -m` | `README.md:38`, `README.md:6` | yes (`ruff 0.16.3`, `venv_skillopt/bin/ruff`) | `requirements-quality.txt:80` (`ruff==0.16.3`) | present: `Linting (Ruff): PASS` |
| `python-quality-auditor` | `mypy` | module via `-m` | `README.md:38` | **no** (`find_spec` False) | `requirements-quality.txt:296` (`mypy==2.4.1`) | exit `1`; `Type Safety (Mypy): tool 'mypy' is not installed in <interpreter>.` then `Type Safety (Mypy): MISSING` |
| `python-quality-auditor` | `bandit` | module via `-m` | `README.md:38` | **no** | `requirements-quality.txt:157` (`bandit==1.9.4`) | exit `1`; same message form, `Security (Bandit): MISSING` |
| `python-quality-auditor` | `radon` | module via `-m` | **not declared** (`README.md:38` lists ruff, mypy, bandit only; KI-060-21) | **no** | `requirements-quality.txt:434` (`radon==6.0.1`) | exit `1`; `Complexity (Radon): MISSING` |
| `skillopt` | `dotenv` (`python-dotenv`) | import `scripts/train_runner.py:13` | **not declared** in `SKILL.md`, `README.md` or any `requirements-*.txt` | **no** | **not pinned** (`grep -ciE '^python-dotenv' requirements-skillopt.txt` prints `0`; only `docs/audits/SKILLOPT_TRANSITIVE_CLOSURE.md:128` lists `python-dotenv==1.2.2`) | `train_runner.py` exit `1`, `ModuleNotFoundError: No module named 'dotenv'` |
| `skillopt` | `google.generativeai` (`google-generativeai`) | import `scripts/gemini_backend.py:13` | `SKILL.md:17-19` (install the heavy stack on first run) | no (on demand) | `requirements-skillopt.txt:14` (`==0.8.6`) | `gemini_backend.py` exit `1`, `ModuleNotFoundError: No module named 'google.generativeai'` |
| `skillopt` | `skillopt` (`skillopt[webui,claude]`) | import `scripts/env.py:14-16`, `dataloader.py:13` | `SKILL.md:14,17-19` | no (on demand) | `requirements-skillopt.txt:11` (`==0.1.0`) | `env.py` and `dataloader.py` exit `1`, `ModuleNotFoundError: No module named 'skillopt'` |
| `skillopt` | `claude_agent_sdk` (`claude-agent-sdk`) | not imported by any script of the skill | none | no | `requirements-skillopt.txt:16` (`==0.2.175`) | no script imports it; pinned without a consumer in `skills/skillopt/scripts/` |
| `skillopt` | local `skills.skillopt.scripts.*`, `scripts` | import with `sys.path` insert of the repo root (`train_runner.py:25-26`) | n/a | n/a | n/a | local, not a distribution |
| `skill-creator` | `yaml` (`PyYAML`) | import `scripts/quick_validate.py:7` | **not declared** in `SKILL.md` or `README.md` | yes (`PyYAML 6.0.3`) | `requirements-quality.txt:358` (`==6.0.4`) and `requirements-skillopt.txt:1480` (`==6.0.3`): two files pin two versions | with `/usr/bin/python3` (no `yaml`): `quick_validate.py` exit `1`, `ModuleNotFoundError: No module named 'yaml'`; with the venv: `Skill is valid!`, exit `0` |
| `skill-creator` | `claude` CLI | binary run by `scripts/run_eval.py:85` and `scripts/improve_description.py:35` | `SKILL.md:432` | yes (`command -v claude` prints a path outside the repo) | not pinnable (binary) | with `PATH=/usr/bin:/bin`, `run_single_query(...)` raises `FileNotFoundError: [Errno 2] No such file or directory: 'claude'`, process exit `1`; `improve_description._call_claude` raises the same error |
| `skill-creator` | local package `scripts` | `from scripts.utils import ...` in 4 of 9 scripts | `SKILL.md:229,382,413` (`python -m scripts.<name>` from the skill directory) | n/a | n/a | run as a file path from the repo root or the skill directory: exit `1`, `ModuleNotFoundError: No module named 'scripts'` for `package_skill`, `run_eval`, `improve_description`, `run_loop`; `python -m scripts.run_eval --help` from `skills/skill-creator` exits `0` (documented form works) |
| `compliance-checker` | `git` | binary run by `scripts/kill_switch.sh:10` (`git restore .`) | none | yes (`/usr/bin/git`) | not pinnable | not run: the script discards uncommitted work and ends `exit 1` by design (line 16) |
| `autoskills-3rd` | npm package `autoskills ^0.2.3` | `package.json`, `package-lock.json` | `SKILL.md:19,25,30` (`pnpm install --dir ...`) | **no** (`skills/autoskills-3rd/node_modules` absent) | not a `requirements-*.txt` (npm lockfile only) | `scripts/` holds one 0-byte `__init__.py` and no runnable script; the command at `SKILL.md:25` points at the absent `node_modules/.bin/autoskills` |
| `autoskills-3rd` | `pnpm`, `node` | binaries | `SKILL.md:19,30` | yes (`command -v pnpm node` print paths) | not pinnable | n/a (no script) |
| `js-standardizer` | `node` | binary | `README.md:24` ("required to run the linters") | yes | not pinnable | the script runs no subprocess (`grep -n subprocess skills/js-standardizer/scripts/js_standardizer.py` prints nothing); it only tests for config file names (`js_standardizer.py:89-90`), so the declared requirement has no consumer |
| `django-verification-3rd` | `mypy`, `bandit` | commands in `SKILL.md:39,129,435,439` | `SKILL.md:39,129` | no | `requirements-quality.txt:296`, `:157` | not executed by the skill's script; commands fail with `command not found` when `mypy` or `bandit` is absent (`command -v mypy bandit` prints nothing) |
| `django-verification-3rd` | `ruff`, `pytest` | commands in `SKILL.md:42,90` | `SKILL.md:42,90` | yes (`ruff 0.16.3`, `pytest 9.1.1`) | `requirements-quality.txt:80`; `requirements-test.txt:11` (`pytest==9.2.0`, installed 9.1.1) | n/a |
| `django-verification-3rd` | `black`, `pytest-django`, `pytest-cov`, `safety`, `gitleaks`, `django` | commands in `SKILL.md:131,428,448` | `SKILL.md:131,428` | `black` no, `pytest_django` no, `pytest_cov` no, `safety` no, `gitleaks` no, `django` no | not pinned | not executed by the skill's script; `command -v black safety gitleaks` prints nothing |
| `django-verification-3rd` | `pip-audit` | command at `SKILL.md:428,464` | `SKILL.md:428` | not in the venv; `command -v pip-audit` resolves to the Python.org 3.13 framework `bin/` | not pinned | n/a |
| `django-expert-3rd` | `django-ai-boost` MCP server | MCP | `README.md:31` ("if installed") | not measurable offline (criterion: `.mcp.json` entry) | not pinnable | optional |
| `mcp-registry` | `pnpm dlx` | binary | `README.md:30` | yes | not pinnable | stdlib-only script |
| `mass-standardizer` | local `_root` | `scripts/mass_standardizer.py:38-39`, `sys.path` insert of the repo `scripts/` | n/a | n/a | n/a | `--help` exit `0`; depends on `scripts/_root.py` existing |
| `token-saver-auditor` | local `_current_sprint` | `scripts/audit_plan.py:37-38`, `sys.path` insert of the repo `scripts/` | n/a | n/a | n/a | `--current-sprint` exit `0` |
| `contract-writer`, `django-expert-3rd`, `django-patterns-3rd`, `django-security-3rd`, `django-tdd-3rd`, `env-shielding-auditor`, `omni-context-minimizer`, `readme-standardizer`, `skills-samples-3rd`, `slash-commander`, `sprint-architect`, `topology-monitor`, `topology-scaffolder` | none | stdlib only (scan prints no external name) | `env-shielding-auditor/README.md:33` and `omni-context-minimizer/README.md:37` state "no heavy external dependencies": true | n/a | n/a | n/a |

All 23 skills are accounted for by the rows above: `autoskills-3rd`, `compliance-checker`, `contract-writer`, `django-expert-3rd`, `django-patterns-3rd`, `django-security-3rd`, `django-tdd-3rd`, `django-verification-3rd`, `env-shielding-auditor`, `js-standardizer`, `mass-standardizer`, `mcp-registry`, `omni-context-minimizer`, `python-quality-auditor`, `readme-standardizer`, `skill-creator`, `skillopt`, `skills-samples-3rd`, `slash-commander`, `sprint-architect`, `token-saver-auditor`, `topology-monitor`, `topology-scaffolder`.

## 4. Import to distribution alias table (read by S-05)

Every module name below was found by the scan of section 1 or by the `-m` launches of `python-quality-auditor`. The distribution is the name in `requirements-*.txt`.

| Import or `-m` name | Distribution | Pinned at | Used by |
| :--- | :--- | :--- | :--- |
| `yaml` | `PyYAML` | `requirements-quality.txt:358` (6.0.4), `requirements-skillopt.txt:1480` (6.0.3) | `skill-creator` |
| `dotenv` | `python-dotenv` | none | `skillopt` |
| `google.generativeai` | `google-generativeai` | `requirements-skillopt.txt:14` | `skillopt` |
| `skillopt` | `skillopt` (extras `webui`, `claude`) | `requirements-skillopt.txt:11` | `skillopt` |
| `claude_agent_sdk` | `claude-agent-sdk` | `requirements-skillopt.txt:16` | none in `skills/*/scripts/` |
| `ruff` | `ruff` | `requirements-quality.txt:80` | `python-quality-auditor` |
| `mypy` | `mypy` | `requirements-quality.txt:296` | `python-quality-auditor` |
| `bandit` | `bandit` | `requirements-quality.txt:157` | `python-quality-auditor` |
| `radon` | `radon` | `requirements-quality.txt:434` | `python-quality-auditor` |
| `pytest` | `pytest` | `requirements-test.txt:11` | `django-verification-3rd` (documented command) |
| `graphify` | `graphifyy` (two `y`) | `requirements-core.txt:11` | `graphify` skill (`venv_skillopt/bin/graphify`) |
| `tree_sitter` | `tree-sitter` | `requirements-quality.txt:19` | not imported by a skill script |

Reproduce the alias for one name: `venv_skillopt/bin/python -c 'import importlib.metadata as m; print(m.packages_distributions().get("yaml"))'` prints `['PyYAML']` for an installed module; for a module that is not installed the alias comes from the `pip` name in the pin line.

## 5. Gap summary

| Gap class | Count | Members |
| :--- | :--- | :--- |
| declared-but-unpinned (text requirement, no `requirements-*.txt` line) | 12 | binaries cannot be pinned: `node`, `pnpm`, `claude`, `git`, `pip-audit`; Python packages that could be: `black`, `pytest-django`, `pytest-cov`, `safety` (all `django-verification-3rd` `SKILL.md`); `gitleaks` (binary); npm `autoskills` (pinned by `package-lock.json` only); `django-ai-boost` (MCP server, `django-expert-3rd/README.md:31`) |
| imported-but-undeclared (a script imports it, no `SKILL.md` or `README.md` says so) | 2 | `yaml` (`skill-creator`), `dotenv` (`skillopt`; also unpinned) |
| used-but-undeclared in prose | 1 | `radon` (`python-quality-auditor/README.md:38`, KI-060-21) |
| imported-but-unpinned | 1 | `dotenv` |
| pinned-but-not-installed in `venv_skillopt` | 6 | `mypy`, `bandit`, `radon` (`requirements-quality.txt`); `skillopt`, `google-generativeai`, `claude-agent-sdk` (`requirements-skillopt.txt`, on demand by `skills/skillopt/SKILL.md:17-19`) |
| installed at a version other than the pin | 2 | `pytest` 9.1.1 against `requirements-test.txt:11` 9.2.0; `PyYAML` 6.0.3 against `requirements-quality.txt:358` 6.0.4 |
| one distribution pinned at two versions in two files | 1 | `PyYAML` (6.0.4 and 6.0.3) |
| pinned without a consumer in the skill's scripts | 1 | `claude-agent-sdk` |
| declared dependency with no consumer in the script | 1 | `node` for `js-standardizer` |

Reproduce the counts: each member is a row of section 3 whose column values come from the commands of section 1.

## 6. Assigned capability against real invocations (`skill_assignment.md` at `f6053b4`)

Input: `git show f6053b4:docs/sprints/060-core-pipeline/skill_assignment.md`. The file assigns six skills to 50 of 126 units (72 unit-skill pairs); 78 units say `none`. Command to recount: `git show f6053b4:docs/sprints/060-core-pipeline/skill_assignment.md \| awk -F'\|' '/^\| [A-Z]-[0-9]+ \|/{gsub(/ /,"",$3);print $3}' \| sort \| uniq -c`.

Real invocations read from `SKILL.md` and the scripts:

| Skill | Real invocation | Accepts a unit's file | Exit contract |
| :--- | :--- | :--- | :--- |
| `python-quality-auditor` | `venv_skillopt/bin/python skills/python-quality-auditor/scripts/python_quality_auditor.py <path>...` (`python_quality_auditor.py:81-108`; accepts paths after S-03) | yes, `.py` paths | `0` all four tools present and clean, `1` a tool missing or a finding; the contract is in the docstring only, `README.md` and `SKILL.md` document no exit code |
| `omni-context-minimizer` | `python skills/omni-context-minimizer/scripts/omni_minimizer.py <absolute_file_path>` (`SKILL.md:22`) | yes, one file | `1` without an argument; `0` after an `[ERROR]` line for a missing file (measured: `/nonexistent/x.py` prints `[ERROR]: Failed to process file ...` and exits `0`) |
| `env-shielding-auditor` | `python skills/env-shielding-auditor/scripts/env_shielding_auditor.py` (no argument; `main()` scans `.`) | **no**: the file is reachable only by copying it into a temporary directory and running from there | always `0` (`main()` has no `sys.exit`): measured exit `0` with `Certified` on 15 fixtures and exit `0` with `FAIL: Secrets detected` on a fixture with one fake key |
| `token-saver-auditor` | `python3 skills/token-saver-auditor/scripts/audit_plan.py <IMPLEMENTATION_PLAN.md>` or `--current-sprint` (`SKILL.md:16-21`) | one plan file only | `2` reject, `0` pass (`SKILL.md:25`, `README.md:7`) |
| `compliance-checker` | `scripts/distill.py` and `scripts/apply_rule_amendments.py`, no arguments; paths fixed to `memory/telemetry/raw_errors.json`, `memory/telemetry/proposals.md` and `agents.md` (`distill.py:15-17`, `apply_rule_amendments.py:5,52`) | **no**: `SKILL.md` section 1 describes a plan scan that no script implements | `0` |
| `graphify` | `skills/graphify/SKILL.md` only (`/graphify <path> ...`); no `scripts/` | not applicable | `read-only`, no `can execute` verdict (RV-53) |

Method for each pair: a skill with a script was run on the unit's file when that file exists at `f6053b4` (`git cat-file -e f6053b4:<file>`), otherwise on an existing file with the same extension of the unit's `File` cell. Fixtures used for `create` rows that are absent at `f6053b4`: `scripts/_root.py` (`.py`, 80 lines, units M-01, M-03, M-04, M-13, M-15, O-08, S-05, L-01, D-01) and `docs/audits/SKILLOPT_TRANSITIVE_CLOSURE.md` (`.md`, for J-01). `compliance-checker` was run only in a copy under the sandbox temporary directory (a root without `.git`) because `apply_rule_amendments.py` writes `agents.md`; both scripts exit `0` and print `No telemetry found. Pipeline is silent.` / `No clauses found for promotion.` for any argument. The verdict is `can execute` when the exit is `0` or the documented findings code; a script that starts and exits otherwise, and a capability the script has no entry for, is a finding.

| Unit | Skill | Unit file (operation) | Fixture run | Exit | Verdict |
| :--- | :--- | :--- | :--- | :--- | :--- |
| A-03 | `python-quality-auditor` | `scripts/github_broker.py` (create) | `scripts/github_broker.py` | `0` | can execute (exit 0, ruff, mypy, bandit and radon PASS) |
| A-03 | `env-shielding-auditor` | `scripts/github_broker.py` (create) | `scripts/github_broker.py` | `0` | can execute (exit 0); gate cannot fail, scans cwd (F-04) |
| A-04 | `python-quality-auditor` | `scripts/install_broker.py` (create) | `scripts/install_broker.py` | `1` | finding: exit 1, failing tools: bandit (bandit: [B404:blacklist] x1; [B603:subprocess_without_shell_equals_true] x1; [B607:start_process_with_partial_path] x1); ruff PASS; not corrected here |
| A-04 | `env-shielding-auditor` | `scripts/install_broker.py` (create) | `scripts/install_broker.py` | `0` | can execute (exit 0); gate cannot fail, scans cwd (F-04) |
| A-05 | `env-shielding-auditor` | `claude/settings.hooks.json` (modify) | `claude/settings.hooks.json` | `0` | can execute (exit 0); gate cannot fail, scans cwd (F-04) |
| A-07 | `omni-context-minimizer` | `scripts/sync_agents_pin.py` (modify) | `scripts/sync_agents_pin.py` | `0` | can execute |
| A-07 | `python-quality-auditor` | `scripts/sync_agents_pin.py` (modify) | `scripts/sync_agents_pin.py` | `1` | finding: exit 1, failing tools: bandit (bandit: [B404:blacklist] x1; [B603:subprocess_without_shell_equals_true] x1; [B607:start_process_with_partial_path] x1); ruff PASS; not corrected here |
| B-01 | `omni-context-minimizer` | `scripts/detect_new_models.py` (modify) | `scripts/detect_new_models.py` | `0` | can execute |
| B-01 | `python-quality-auditor` | `scripts/detect_new_models.py` (modify) | `scripts/detect_new_models.py` | `1` | finding: exit 1, failing tools: bandit, radon (bandit: [B108:hardcoded_tmp_directory] x1); ruff PASS; not corrected here |
| K-01 | `graphify` | `requirements-core.txt` (modify) | none | not run | `read-only` (SKILL.md only, no `scripts/`) |
| N-02 | `env-shielding-auditor` | `claude/settings.hooks.json` (modify) | `claude/settings.hooks.json` | `0` | can execute (exit 0); gate cannot fail, scans cwd (F-04) |
| N-03 | `python-quality-auditor` | `scripts/install.py` (modify) | `scripts/install.py` | `1` | finding: exit 1, failing tools: mypy, bandit (bandit: [B404:blacklist] x1; [B603:subprocess_without_shell_equals_true] x2; [B607:start_process_with_partial_path] x2); ruff PASS; not corrected here |
| N-03 | `omni-context-minimizer` | `scripts/install.py` (modify) | `scripts/install.py` | `0` | can execute |
| N-03 | `env-shielding-auditor` | `scripts/install.py` (modify) | `scripts/install.py` | `0` | can execute (exit 0); gate cannot fail, scans cwd (F-04) |
| M-01 | `python-quality-auditor` | `scripts/graph_battery.py` (create) | `scripts/_root.py` | `0` | can execute (exit 0, ruff, mypy, bandit and radon PASS) |
| M-01 | `graphify` | `scripts/graph_battery.py` (create) | none | not run | `read-only` (SKILL.md only, no `scripts/`) |
| M-02 | `graphify` | `docs/audits/GRAPH_USAGE_AUDIT_REPORT-060.md` (create) | none | not run | `read-only` (SKILL.md only, no `scripts/`) |
| M-03 | `python-quality-auditor` | `scripts/graph_query.py` (create) | `scripts/_root.py` | `0` | can execute (exit 0, ruff, mypy, bandit and radon PASS) |
| M-03 | `graphify` | `scripts/graph_query.py` (create) | none | not run | `read-only` (SKILL.md only, no `scripts/`) |
| M-04 | `python-quality-auditor` | `scripts/graph_mcp.py` (create) | `scripts/_root.py` | `0` | can execute (exit 0, ruff, mypy, bandit and radon PASS) |
| M-04 | `env-shielding-auditor` | `scripts/graph_mcp.py` (create) | `scripts/_root.py` | `0` | can execute (exit 0); gate cannot fail, scans cwd (F-04) |
| M-04 | `graphify` | `scripts/graph_mcp.py` (create) | none | not run | `read-only` (SKILL.md only, no `scripts/`) |
| M-05 | `env-shielding-auditor` | `claude/mcp.json` (modify) | `claude/mcp.json` | `0` | can execute (exit 0); gate cannot fail, scans cwd (F-04) |
| M-06 | `graphify` | `rules/graphify.md` (modify) | none | not run | `read-only` (SKILL.md only, no `scripts/`) |
| M-06 | `compliance-checker` | `rules/graphify.md` (modify) | `rules/graphify.md` | `0` (sandbox copy, argument ignored) | finding: no single-file invocation (F-05) |
| M-12 | `compliance-checker` | `workflows/pipeline_workflow.md` (modify) | `workflows/pipeline_workflow.md` | `0` (sandbox copy, argument ignored) | finding: no single-file invocation (F-05) |
| M-13 | `python-quality-auditor` | `hooks/graph_usage_log.py` (create) | `scripts/_root.py` | `0` | can execute (exit 0, ruff, mypy, bandit and radon PASS) |
| M-13 | `env-shielding-auditor` | `hooks/graph_usage_log.py` (create) | `scripts/_root.py` | `0` | can execute (exit 0); gate cannot fail, scans cwd (F-04) |
| M-14 | `env-shielding-auditor` | `claude/settings.hooks.json` (modify) | `claude/settings.hooks.json` | `0` | can execute (exit 0); gate cannot fail, scans cwd (F-04) |
| M-15 | `python-quality-auditor` | `scripts/check_graph_usage.py` (create) | `scripts/_root.py` | `0` | can execute (exit 0, ruff, mypy, bandit and radon PASS) |
| M-17 | `compliance-checker` | `workflows/close_workflow.md` (modify) | `workflows/close_workflow.md` | `0` (sandbox copy, argument ignored) | finding: no single-file invocation (F-05) |
| M-18 | `python-quality-auditor` | `scripts/install_broker.py` (modify) | `scripts/install_broker.py` | `1` | finding: exit 1, failing tools: bandit (bandit: [B404:blacklist] x1; [B603:subprocess_without_shell_equals_true] x1; [B607:start_process_with_partial_path] x1); ruff PASS; not corrected here |
| M-18 | `omni-context-minimizer` | `scripts/install_broker.py` (modify) | `scripts/install_broker.py` | `0` | can execute |
| M-18 | `env-shielding-auditor` | `scripts/install_broker.py` (modify) | `scripts/install_broker.py` | `0` | can execute (exit 0); gate cannot fail, scans cwd (F-04) |
| O-02 | `compliance-checker` | `rules/skills_and_integrations.md` (modify) | `rules/skills_and_integrations.md` | `0` (sandbox copy, argument ignored) | finding: no single-file invocation (F-05) |
| O-07 | `python-quality-auditor` | `scripts/check_forge_ladder.py` (modify) | `scripts/check_forge_ladder.py` | `1` | finding: exit 1, failing tools: radon; ruff PASS; not corrected here |
| O-07 | `omni-context-minimizer` | `scripts/check_forge_ladder.py` (modify) | `scripts/check_forge_ladder.py` | `0` | can execute |
| O-08 | `python-quality-auditor` | `scripts/capability_usage.py` (create) | `scripts/_root.py` | `0` | can execute (exit 0, ruff, mypy, bandit and radon PASS) |
| O-08 | `env-shielding-auditor` | `scripts/capability_usage.py` (create) | `scripts/_root.py` | `0` | can execute (exit 0); gate cannot fail, scans cwd (F-04) |
| O-10 | `compliance-checker` | `workflows/pipeline_workflow.md` (modify) | `workflows/pipeline_workflow.md` | `0` (sandbox copy, argument ignored) | finding: no single-file invocation (F-05) |
| O-11 | `env-shielding-auditor` | `claude/settings.hooks.json` (modify) | `claude/settings.hooks.json` | `0` | can execute (exit 0); gate cannot fail, scans cwd (F-04) |
| Q-01 | `compliance-checker` | `workflows/pipeline_workflow.md` (modify) | `workflows/pipeline_workflow.md` | `0` (sandbox copy, argument ignored) | finding: no single-file invocation (F-05) |
| Q-03 | `python-quality-auditor` | `scripts/_current_sprint.py` (modify) | `scripts/_current_sprint.py` | `1` | finding: exit 1, failing tools: bandit (bandit: [B404:blacklist] x1; [B603:subprocess_without_shell_equals_true] x1; [B607:start_process_with_partial_path] x1); ruff PASS; not corrected here |
| Q-06 | `python-quality-auditor` | `scripts/check_task_scope.py` (modify) | `scripts/check_task_scope.py` | `1` | finding: exit 1, failing tools: mypy, radon; ruff PASS; not corrected here |
| Q-06 | `omni-context-minimizer` | `scripts/check_task_scope.py` (modify) | `scripts/check_task_scope.py` | `0` | can execute |
| Q-08 | `python-quality-auditor` | `tests/test_github_broker.py` (modify) | `tests/test_github_broker.py` | `1` | finding: exit 1, failing tools: mypy, bandit (bandit: [B101:assert_used] x56; [B105:hardcoded_password_string] x1; [B404:blacklist] x1; [B603:subprocess_without_shell_equals_true] x1; [B607:start_process_with_partial_path] x1); ruff PASS; not corrected here |
| Q-08 | `omni-context-minimizer` | `tests/test_github_broker.py` (modify) | `tests/test_github_broker.py` | `0` | can execute |
| Q-14 | `python-quality-auditor` | `scripts/github_broker.py` (modify) | `scripts/github_broker.py` | `0` | can execute (exit 0, ruff, mypy, bandit and radon PASS) |
| Q-14 | `omni-context-minimizer` | `scripts/github_broker.py` (modify) | `scripts/github_broker.py` | `0` | can execute |
| Q-15 | `python-quality-auditor` | `scripts/github_broker.py` (modify) | `scripts/github_broker.py` | `0` | can execute (exit 0, ruff, mypy, bandit and radon PASS) |
| Q-15 | `omni-context-minimizer` | `scripts/github_broker.py` (modify) | `scripts/github_broker.py` | `0` | can execute |
| S-01 | `compliance-checker` | `docs/sprints/060-core-pipeline/skill_assignment.md` (modify) | `docs/sprints/060-core-pipeline/skill_assignment.md` | `0` (sandbox copy, argument ignored) | finding: no single-file invocation (F-05) |
| S-03 | `python-quality-auditor` | `skills/python-quality-auditor/scripts/python_quality_auditor.py` (modify) | `skills/python-quality-auditor/scripts/python_quality_auditor.py` | `1` | finding: exit 1, failing tools: bandit (bandit: [B105:hardcoded_password_string] x1; [B404:blacklist] x1; [B603:subprocess_without_shell_equals_true] x1); ruff PASS; not corrected here |
| S-05 | `python-quality-auditor` | `scripts/check_skill_dependencies.py` (create) | `scripts/_root.py` | `0` | can execute (exit 0, ruff, mypy, bandit and radon PASS) |
| L-01 | `python-quality-auditor` | `scripts/check_dependency_advisories.py` (create) | `scripts/_root.py` | `0` | can execute (exit 0, ruff, mypy, bandit and radon PASS) |
| L-01 | `env-shielding-auditor` | `scripts/check_dependency_advisories.py` (create) | `scripts/_root.py` | `0` | can execute (exit 0); gate cannot fail, scans cwd (F-04) |
| L-03 | `python-quality-auditor` | `scripts/session_start.py` (modify) | `scripts/session_start.py` | `1` | finding: exit 1, failing tools: mypy, bandit (bandit: [B404:blacklist] x1; [B603:subprocess_without_shell_equals_true] x6; [B607:start_process_with_partial_path] x2); ruff PASS; not corrected here |
| L-03 | `omni-context-minimizer` | `scripts/session_start.py` (modify) | `scripts/session_start.py` | `0` | can execute |
| L-04 | `env-shielding-auditor` | `claude/settings.hooks.json` (modify) | `claude/settings.hooks.json` | `0` | can execute (exit 0); gate cannot fail, scans cwd (F-04) |
| P-01 | `python-quality-auditor` | `scripts/check_task_scope.py` (modify) | `scripts/check_task_scope.py` | `1` | finding: exit 1, failing tools: mypy, radon; ruff PASS; not corrected here |
| D-01 | `python-quality-auditor` | `scripts/check_host_terms.py` (create) | `scripts/_root.py` | `0` | can execute (exit 0, ruff, mypy, bandit and radon PASS) |
| D-01 | `env-shielding-auditor` | `scripts/check_host_terms.py` (create) | `scripts/_root.py` | `0` | can execute (exit 0); gate cannot fail, scans cwd (F-04) |
| D-03 | `python-quality-auditor` | `tests/test_profile_references.py` (modify) | `tests/test_profile_references.py` | `1` | finding: exit 1, failing tools: bandit (bandit: [B101:assert_used] x9; [B404:blacklist] x1; [B603:subprocess_without_shell_equals_true] x1; [B607:start_process_with_partial_path] x1); ruff PASS; not corrected here |
| E-01 | `omni-context-minimizer` | `scripts/check_gate_log.py` (modify) | `scripts/check_gate_log.py` | `0` | can execute |
| E-01 | `python-quality-auditor` | `scripts/check_gate_log.py` (modify) | `scripts/check_gate_log.py` | `1` | finding: exit 1, failing tools: mypy; ruff PASS; not corrected here |
| F-01 | `compliance-checker` | `agents.md` (modify) | `agents.md` | `0` (sandbox copy, argument ignored) | finding: no single-file invocation (F-05) |
| F-02 | `compliance-checker` | `rules/skills_and_integrations.md` (modify) | `rules/skills_and_integrations.md` | `0` (sandbox copy, argument ignored) | finding: no single-file invocation (F-05) |
| G-01 | `python-quality-auditor` | `scripts/unit_cost.py` (modify) | `scripts/unit_cost.py` | `1` | finding: exit 1, failing tools: mypy, bandit, radon (bandit: [B404:blacklist] x1; [B603:subprocess_without_shell_equals_true] x1; [B607:start_process_with_partial_path] x1); ruff PASS; not corrected here |
| G-02 | `python-quality-auditor` | `scripts/prompt_count.py` (modify) | `scripts/prompt_count.py` | `0` | can execute (exit 0, ruff, mypy, bandit and radon PASS) |
| J-01 | `token-saver-auditor` | `docs/audits/PROMPT_AUDIT_REPORT-060.md` (create) | `docs/audits/SKILLOPT_TRANSITIVE_CLOSURE.md` | `2` | finding: audits plans only (F-06) |
| J-02 | `compliance-checker` | `docs/audits/PROSE_MOTIVES_AUDIT_REPORT-060.md` (create) | `n/a` | `0` (sandbox copy, argument ignored) | finding: no single-file invocation (F-05) |
| Z-02 | `graphify` | `docs/sprints/060-core-pipeline/task_scope.md` (create) | none | not run | `read-only` (SKILL.md only, no `scripts/`) |

Totals of the table: 72 unit-skill pairs = `python-quality-auditor` 28, `env-shielding-auditor` 15, `omni-context-minimizer` 11, `compliance-checker` 10, `graphify` 7, `token-saver-auditor` 1. Recount: `awk -F'|' '{print $3}' <this table> | sort | uniq -c`. Exits: `python-quality-auditor` `1` in 28 of 28 runs (`grep -c 'Linting (Ruff): PASS'` over the 28 captured outputs prints `28`; `Mypy`, `Bandit` and `Radon` print `MISSING` in 28 of 28); `omni-context-minimizer` `0` in 11 of 11; `env-shielding-auditor` `0` in 15 of 15.

## 7. Findings (each enters the re-plan as a row `S-NN`; numbers are assigned by the plan owner)

Severity scale: `S0` blocks the sprint, `S1` makes a planned check vacuous or impossible, `S2` breaks a documented path, `S3` record or tidy.

| ID | Sev | Skill | Finding and reproducing command | Proposed re-plan row |
| :--- | :--- | :--- | :--- | :--- |
| F-01 | S1 | `python-quality-auditor` | In `venv_skillopt`, `mypy`, `bandit` and `radon` are not installed, so the S-03 launcher exits `1` on every file: `venv_skillopt/bin/python skills/python-quality-auditor/scripts/python_quality_auditor.py scripts/_root.py; echo $?` prints `1` and three `MISSING` lines (28 of 28 assigned pairs). The three are pinned (`requirements-quality.txt:296,157,434`). `README.md:38` omits `radon` (KI-060-21), names no requirements file and no exit contract; `SKILL.md` is the unfilled scaffold (`Define step-by-step logic here`). | `skills/python-quality-auditor/README.md`: list the four tools, name `requirements-quality.txt`, document exit `0` and `1`; plus a devops-prepared human step `venv_skillopt/bin/pip install --require-hashes -r requirements-quality.txt` (not run here). Done when the command above exits `0` on `scripts/_root.py` |
| F-02 | S2 | `skillopt` | `train_runner.py:13` imports `dotenv`; no `requirements-*.txt` line names `python-dotenv` (`grep -ciE '^python-dotenv' requirements-skillopt.txt` prints `0`), no document declares it, and it is not installed: `venv_skillopt/bin/python -I skills/skillopt/scripts/train_runner.py; echo $?` prints `ModuleNotFoundError: No module named 'dotenv'` and `1`. Following `SKILL.md:19` therefore leaves the entry script failing unless a transitive wheel supplies it; that last point is not measurable offline (criterion: `pip install --dry-run --require-hashes -r requirements-skillopt.txt` names `python-dotenv`). `docs/audits/SKILLOPT_TRANSITIVE_CLOSURE.md:128` lists it from the Sprint 023 freeze, which the 2026-11-14 pin file no longer matches. | `requirements-skillopt.txt`: pin `python-dotenv` with hashes, or delete the import. Done when `grep -ciE '^python-dotenv' requirements-skillopt.txt` prints `1` or `train_runner.py` has no `dotenv` import |
| F-03 | S2 | `skill-creator` | `quick_validate.py:7` imports `yaml`; `SKILL.md` and `README.md` do not declare it. `PyYAML` is pinned at two versions: `requirements-quality.txt:358` (`6.0.4`) and `requirements-skillopt.txt:1480` (`6.0.3`); the venv has `6.0.3`. Installing both files into one venv with `--require-hashes` cannot satisfy both pins. Reproduce: `grep -nE '^PyYAML==' requirements-quality.txt requirements-skillopt.txt`. It is the only distribution pinned at two versions among the 8 shared by the four files. | one pin across both files; one `SKILL.md` line declaring `PyYAML`. Done when the grep prints equal versions |
| F-04 | S1 | `env-shielding-auditor` | The script takes no path and `main()` has no `sys.exit`: a directory holding one fake key prints `FAIL: Secrets detected or environment is vulnerable.` and the process exits `0` (`cd <dir containing .env with API_KEY=<16+ chars>>; venv_skillopt/bin/python skills/env-shielding-auditor/scripts/env_shielding_auditor.py; echo $?` prints `0`). Any plan check that reads its exit is vacuous, and it cannot be aimed at one unit's file. The 15 assigned units ran only through a copy of the file in a temporary directory. `SKILL.md` is the unfilled scaffold. Run from the repo root it also scans `.env*` files (suffix `.env` is in `SCANNED_SUFFIXES`); the report prints path and line, not the value. | `skills/env-shielding-auditor/scripts/env_shielding_auditor.py`: accept paths and exit non-zero when `leaks` is non-empty, with a paired test. Done when the fake-key directory run exits `1` |
| F-05 | S1 | `compliance-checker` | No single-file invocation (KI-060-06): `distill.py` and `apply_rule_amendments.py` ignore `argv` and read fixed telemetry paths; both exit `0` with `No telemetry found` for any argument. `SKILL.md` section 1 describes a plan scan that no script implements. `kill_switch.sh:10` runs `git restore .`. 10 pairs assigned at `f6053b4` (M-06, M-12, M-17, O-02, O-10, Q-01, S-01, F-01, F-02, J-02). Reproduce: `grep -nE 'argv\|argparse' skills/compliance-checker/scripts/*.py` prints nothing. | either add a `scan <file>` entry point with exit `0`/non-zero, or narrow `SKILL.md` section 1 to the two telemetry commands and delete the assignment from the 10 rows. Done when the assignments and the invocations agree |
| F-06 | S2 | `token-saver-auditor` | J-01's file is an audit report; the script audits an `IMPLEMENTATION_PLAN.md` (Mechanisms and Cost sections). On a non-plan file it exits `2` with `Mechanisms section is missing.`: `venv_skillopt/bin/python skills/token-saver-auditor/scripts/audit_plan.py docs/audits/SKILLOPT_TRANSITIVE_CLOSURE.md; echo $?` prints `2`. The exit is the documented reject, but it rejects the file type, not a violation. `--current-sprint` exits `0`. | delete the `token-saver-auditor` assignment from J-01. Done when `skill_assignment.md` J-01 row says `none` or names the plan |
| F-07 | S3 | `omni-context-minimizer` | Exit `0` after `[ERROR]: Failed to process file` for a missing file: `venv_skillopt/bin/python skills/omni-context-minimizer/scripts/omni_minimizer.py /nonexistent/x.py; echo $?` prints `0`. Fail-open on bad input (`fail_closed_claims`). | `parse_file` returns a failure flag; `__main__` exits `1`. Done when the command prints `1` |
| F-08 | S3 | `autoskills-3rd` | `scripts/` contains only a 0-byte `__init__.py` (`wc -c skills/autoskills-3rd/scripts/__init__.py` prints `0`): padding under `three_file_standard`; the tool itself is absent (`skills/autoskills-3rd/node_modules` does not exist), so the P2 rung of the forge ladder cannot execute without `pnpm install --dir skills/autoskills-3rd`. | decide: remove `scripts/` or record the install as a devops step. Done when `ls skills/autoskills-3rd` matches the decision |
| F-09 | S3 | `django-verification-3rd` | `SKILL.md` procedures name `mypy`, `bandit`, `black`, `safety`, `gitleaks`, `pytest-django`, `pytest-cov`, `pip-audit`, `npm`; of these only `ruff` and `pytest` exist in `venv_skillopt` (`command -v mypy bandit black safety gitleaks` prints nothing). Third-party skill; the claim cannot run in this environment. | record only, or add a `compatibility` line to `SKILL.md` |
| F-10 | S3 | `js-standardizer` | `README.md:24` says Node.js is required to run the linters; the script runs no process (`grep -n subprocess skills/js-standardizer/scripts/js_standardizer.py` prints nothing). | delete the sentence or add the consumer |
| F-11 | S3 | `pytest` | Installed `9.1.1`, pinned `requirements-test.txt:11` `9.2.0`: `venv_skillopt/bin/python -m pip list \| grep -i '^pytest '`. The `pytest` half is not closed: `venv_skillopt`, the interpreter of `make verify`, keeps `pytest 9.1.1` against the `9.2.0` pin (it is in `sandbox.filesystem.denyWrite`, so the install there exited `1`, KI-060-23); its update moves to Sprint 061 with a trusted installer (human decision 2026-11-26, RV-210). `"$TMPDIR/venv_quality"` has `pytest 9.2.0` (S-11) but is not the `make verify` interpreter. | included in the F-01 install step or a pin follow-up |
| F-12 | S3 | `skillopt` | `claude-agent-sdk` is pinned at `requirements-skillopt.txt:16` and imported by no script of the skill (`grep -rn claude_agent_sdk skills/skillopt/scripts` prints nothing). | record only |

`graphify` is `read-only` on its 7 units (K-01, M-01, M-02, M-03, M-04, M-06, Z-02): the skill is `SKILL.md` only; the CLI it names, `venv_skillopt/bin/graphify`, comes from `graphifyy==0.8.30` (`requirements-core.txt:11`, installed `0.8.30`). It carries no `can execute` verdict. It was not run (a graph build writes `graphify-out/`).

## 8. Not satisfied or not measurable

| Item | Reason | Criterion to finish |
| :--- | :--- | :--- |
| `run_eval.py` and `improve_description.py` as whole scripts with `claude` absent | the sandbox denies `os.sysconf("SC_SEM_NSEMS_MAX")` (`ProcessPoolExecutor`), so `run_eval.py` stops with `PermissionError` before it reaches `claude`; the `claude` absence was measured on `run_single_query` and `_call_claude` instead | run `run_eval.py` outside the sandbox with `PATH` lacking `claude` |
| `compliance-checker` on a unit file | no invocation accepts a file (F-05); run only in a sandbox copy | an entry point that takes a file |
| `kill_switch.sh` | runs `git restore .`; not executed | none: destructive by design |
| `skillopt` transitive supply of `python-dotenv` | needs the package index | `pip install --dry-run --require-hashes -r requirements-skillopt.txt` |
| `django-expert-3rd` MCP `django-ai-boost` | depends on the host `.mcp.json` | read the host `.mcp.json` |
| `python-quality-auditor` verdict `can execute` | Measured in S-11 with `"$TMPDIR/venv_quality/bin/python"` (outside the repository; Python 3.13.13; created by `devops_agent` with `python3 -m venv "$TMPDIR/venv_quality"` and `"$TMPDIR/venv_quality/bin/python" -m pip install --require-hashes --no-deps -r requirements-quality.txt -r requirements-test.txt`, exit `0`; the plan text writes `bin/pip install --require-hashes` without `--no-deps`). `pip list`: `mypy 2.4.1`, `bandit 1.9.4`, `radon 6.0.1`, `pytest 9.2.0`. Verdict `can execute`: 28 of 28 runs start and reach the four tools, no tool is MISSING; 13 pairs exit `0` and 15 exit `1` with real findings (mypy, bandit or radon FAIL, ruff PASS in all), recorded in section 6 and not corrected here. Measurement limit: the verdict holds for `venv_quality`, not for `venv_skillopt` (F-01 still holds there) | none for `venv_quality`; for `venv_skillopt` the install is blocked by `denyWrite` and moves to Sprint 061 |
| Template | none matches (section header) | n/a |

## 9. Reproduction

| Step | Command |
| :--- | :--- |
| Skill count | `ls -d skills/*/scripts \| wc -l` |
| Imports | the `ast` scan of section 1, run with `venv_skillopt/bin/python -I` |
| Installed (module) | `venv_skillopt/bin/python -c 'import importlib.util,sys; print(importlib.util.find_spec(sys.argv[1]) is not None)' yaml dotenv skillopt mypy bandit radon` (one module per call) |
| Installed (binary) | `command -v node pnpm claude git pip-audit mypy bandit radon gitleaks` |
| Pins | `grep -nE '^(skillopt\|google-generativeai\|PyYAML\|ruff\|mypy\|bandit\|radon\|pytest\|graphifyy\|tree-sitter\|claude-agent-sdk)(\[[a-z,]+\])?==' requirements-*.txt` |
| Per-pair runs | section 6: `python_quality_auditor.py <file>`, `omni_minimizer.py <absolute file>`, and for `env_shielding_auditor.py` `cp <file> "$TMPDIR/d/" && (cd "$TMPDIR/d" && <venv python> <repo>/skills/env-shielding-auditor/scripts/env_shielding_auditor.py)` |
| Assignment input | `git show f6053b4:docs/sprints/060-core-pipeline/skill_assignment.md` and `git show f6053b4:docs/sprints/060-core-pipeline/task_scope.md` |
