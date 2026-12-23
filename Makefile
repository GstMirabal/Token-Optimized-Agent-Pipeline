# Deterministic entrypoints for the .agents framework (agents.md §3 `dependencies`).
#
# Works from either location — every path below is derived from THIS Makefile's
# own location, never from the caller's working directory:
#   from a HOST project root:  make -f .agents/Makefile <target>
#   from inside the nucleus:   make <target>
#
# Two classes of target, deliberately different about working directory:
#   - `verify` checks the FRAMEWORK, so it runs with the .agents root as its
#     CWD: its scripts resolve `commands/`, `workflows/` and `skills/` relative
#     to the working directory, and silently find nothing if it is wrong.
#   - `graphify-*` and `docs-freshness-check` analyse the SUBJECT project, so
#     they keep the caller's CWD — that is the tree they are meant to inspect.

AGENTS_DIR := $(patsubst %/,%,$(dir $(abspath $(lastword $(MAKEFILE_LIST)))))
PY_EXCLUDES := -not -path "*/.git/*" -not -path "*/node_modules/*" -not -path "*/venv_skillopt/*"

# Prefer the framework venv when it exists (a local checkout, where pytest lives
# in venv_skillopt and not in the system interpreter), and fall back to the
# system python3 (CI, which installs pytest into it and creates no venv). Only
# the pytest step, the ruff step and the tree-sitter-backed quality audit (JS/TS
# path, fails closed with exit 2 without `tree_sitter`) need third-party
# packages (`requirements-quality.txt` pins ruff, tree-sitter, mypy, bandit and
# radon with their closure); every other step is stdlib-only.
VENV_PY := $(AGENTS_DIR)/venv_skillopt/bin/python3
PY := $(if $(wildcard $(VENV_PY)),$(VENV_PY),python3)

.PHONY: graphify-update graphify-rebuild graphify-deep verify docs-freshness-check session-start model-ledger cursor-tiers cursor-era-audit bridge-state role-artifacts quality-audit sandbox-probe


# Incremental AST sync after code changes (close_workflow Phase 1, no LLM cost).
graphify-update:
	$(AGENTS_DIR)/venv_skillopt/bin/python -I $(AGENTS_DIR)/scripts/graph_update.py
	python3 $(AGENTS_DIR)/scripts/graph_reconcile.py --root .

# Full AST rebuild — required when documentation changed (close_workflow Phase 1,
# pipeline_workflow Phase 8). Runs offline: `close_workflow` Phase 5 and every
# sprint closeout run with no network and no credentials, and `--mode deep`
# (semantic, needs GEMINI_API_KEY) failed there every time (C5, Sprint 044).
# Deep semantic rebuild stays available as a manual escalation:
#   make graphify-deep   # needs a provider key in .env
graphify-rebuild:
	$(AGENTS_DIR)/venv_skillopt/bin/python -I $(AGENTS_DIR)/scripts/graph_update.py --force
	python3 $(AGENTS_DIR)/scripts/graph_reconcile.py --root .

# Semantic rebuild that needs a provider key from `.env`. It runs the named
# command `graphify-extract-deep` of config/with_env_allowlist.json through
# scripts/with_env.py (`python3 -I`, mandatory), which loads `.env` and masks
# exact copies of its values in the output (best effort, not a security
# boundary). The earlier `graphify . --mode deep` form was not a valid
# graphifyy 0.8.30 subcommand; the CLI is `graphify extract <path> --mode deep`.
# This target is the human's form. Under the sandbox the agent prepares the
# command and the human runs it. The recipe is agent-writable (Q5, open in
# F-055-N1, docs/audits/UPSTREAM_FINDINGS_FROM_HOSTS.md); see the residual risk
# row in rules/project_topology.md section 4.
graphify-deep:
	python3 -I $(AGENTS_DIR)/scripts/with_env.py graphify-extract-deep

# Framework self-check. THIS is the full set: `.github/workflows/ci.yml` invokes
# this target rather than listing its own steps, so a green local run and a green
# CI run cannot disagree (Phase 019, I-1). Before that change each side ran 4-5
# checks the other did not, and `LEGACY_RULE_CONCORDANCE.md` claimed a CI-only
# guarantee that no local run could reproduce.
#
# The only CI step deliberately NOT here is the Vale prose lint: it is a GitHub
# Action, not a command. Anything requiring network or credentials stays out of
# this target by the same rule.
# FILTER_REPO_BIN (plan D26, KI-060-38): the D-13 tests need the hash-pinned
# git-filter-repo in venv_skillopt. `?=` lets an environment value (CI) win.
# PYTHONDONTWRITEBYTECODE keeps verify from writing .pyc files in the tree (plan D41).
verify: export PYTHONDONTWRITEBYTECODE := 1
verify: export FILTER_REPO_BIN ?= $(AGENTS_DIR)/venv_skillopt/bin/git-filter-repo
verify:
	cd $(AGENTS_DIR) && python3 skills/slash-commander/scripts/verify_commands.py
	cd $(AGENTS_DIR) && python3 scripts/py_compile_tree.py
	cd $(AGENTS_DIR) && python3 -c "import json, glob; \
	  [json.load(open(f)) for f in glob.glob('**/*.json', recursive=True) \
	   if not any(p in f for p in ('node_modules', '.git/', 'venv_skillopt'))]; print('JSON OK')"
	cd $(AGENTS_DIR) && python3 scripts/scan_workflow_determinism.py .
	cd $(AGENTS_DIR) && python3 skills/token-saver-auditor/scripts/audit_plan.py --current-sprint
	cd $(AGENTS_DIR) && python3 scripts/check_task_scope.py --current-sprint
	cd $(AGENTS_DIR) && python3 scripts/check_gate_log.py --current-sprint
	cd $(AGENTS_DIR) && python3 scripts/check_sprint_refs.py --current-sprint
	cd $(AGENTS_DIR) && python3 scripts/check_template_gates.py
	cd $(AGENTS_DIR) && python3 scripts/verify_references.py
	cd $(AGENTS_DIR) && $(PY) scripts/check_model_tiers.py
	cd $(AGENTS_DIR) && $(PY) scripts/detect_new_models.py --check
	cd $(AGENTS_DIR) && python3 scripts/map_workflows.py --check
	cd $(AGENTS_DIR) && python3 scripts/check_readme_counts.py
	cd $(AGENTS_DIR) && python3 scripts/check_skill_dependencies.py
	cd $(AGENTS_DIR) && python3 scripts/check_changelog_tags.py
	cd $(AGENTS_DIR) && python3 scripts/check_manifest_parity.py
	cd $(AGENTS_DIR) && python3 scripts/check_external_skills.py
	cd $(AGENTS_DIR) && python3 scripts/check_absolute_paths.py
	cd $(AGENTS_DIR) && python3 skills/topology-monitor/scripts/legacy_app_auditor.py
	cd $(AGENTS_DIR) && $(PY) -m ruff check --no-cache .
	cd $(AGENTS_DIR) && $(PY) scripts/quality_audit.py .
	cd $(AGENTS_DIR) && python3 skills/mass-standardizer/scripts/generate_manifest.py --check
# A test must not leave the tracked tree changed. Once `C0.3` anchored
# `branch_sovereignty.WAIVERS` to the framework root, a test that had been
# writing into its own tmp_path started overwriting the real
# `config/abandoned_branches.json`, destroying the three keys that document it —
# and the suite passed green throughout. The damage was found by reading a
# commit's diff. This is the assertion that was missing.
#
# Compared BEFORE against AFTER the suite, never against HEAD: uncommitted work
# in progress is the normal state of a development run, and a guard that fires
# on it is a guard that gets disabled rather than satisfied. Measured — the
# first version of this check compared against HEAD and failed on its own
# author's unstaged edits.
# D26 / KI-060-38: in the nucleus (exit 0 of is_nucleus) the binary must be
# executable before pytest; host (exit 3) skips it; any other exit fails closed.
# Nothing here downloads: the human installs requirements-history.txt once.
	@cd $(AGENTS_DIR) && python3 -I -c "import sys; sys.path.insert(0, 'scripts'); from _mode import is_nucleus; sys.exit(0 if is_nucleus() else 3)"; \
	  rc=$$?; \
	  if [ $$rc -eq 0 ]; then \
	    if [ ! -x "$$FILTER_REPO_BIN" ]; then \
	      echo "❌ FILTER_REPO_BIN not executable: install requirements-history.txt into venv_skillopt outside the sandbox: venv_skillopt/bin/python -m pip install --require-hashes --only-binary=:all: -r requirements-history.txt"; \
	      exit 1; \
	    fi; \
	  elif [ $$rc -ne 3 ]; then \
	    echo "❌ mode check failed"; \
	    exit 1; \
	  fi
	cd $(AGENTS_DIR) && before=$$(git diff -- config/ hooks/ scripts/); \
	  $(PY) -m pytest -p no:cacheprovider tests/ -q || exit 1; \
	  bash tests/test_installer.sh || exit 1; \
	  after=$$(git diff -- config/ hooks/ scripts/); \
	  if [ "$$before" != "$$after" ]; then \
	    echo "❌ The test suite modified tracked files under config/, hooks/ or scripts/:"; \
	    git diff -- config/ hooks/ scripts/; \
	    exit 1; \
	  fi

# Deterministic docs freshness + integrity gate (rules/documentation_standard.md §4).
# Inspects the CALLER's tree, so run it from the host project root.
# SPRINT_ID defaults to the anchor's current_sprint.id. It used to default to
# empty, so the script fell back to sprint 0 and check_phase_artifacts returned
# immediately: the phase-artifact check never ran from make, in any project.
SPRINT_ID ?= $(shell python3 -c "import json;print(json.load(open('docs/active_state.json')).get('current_sprint',{}).get('id',0))" 2>/dev/null || echo 0)
docs-freshness-check:
	python3 $(AGENTS_DIR)/scripts/docs_freshness_check.py . $(SPRINT_ID)

# Session briefing for the active sprint (Sprint 035).
session-start:
	cd $(AGENTS_DIR) && python3 scripts/session_start.py

# Model ledger report (Sprint 037). Regenerates docs/audits/MODEL_LEDGER.md.
model-ledger:
	cd $(AGENTS_DIR) && python3 scripts/model_ledger.py

# Propose Cursor model↔tier assignments from the on-disk catalogue (Sprint 026).
# Proposes only — never writes config/model_tiers.json. Design §D7: gate stays
# empty until proven history exists. --check (Sprint 035) fails if the gate is empty.
cursor-tiers:
	cd $(AGENTS_DIR) && python3 scripts/audit_cursor_models.py --check

# Cursor-era execution census 026–033 (Sprint 036). Derived audit only — never
# a dependency of `verify` (historical CE-1 would red the nucleus).
cursor-era-audit:
	cd $(AGENTS_DIR) && python3 scripts/audit_cursor_era.py

# Bridge mirror integrity for every target, outside the session-boot path
# (Sprint 049, F-049-2). Exit 2 if either .claude/ or .cursor/ needs
# reinstalling. Not a `verify` dependency: a stale bridge on the machine
# running `make verify` is a local-environment fact, not a code defect.
bridge-state:
	cd $(AGENTS_DIR) && python3 scripts/bridge_state.py

# Re-measures the closed sandbox cases (M7, M9, A1, B2) against the live
# sandbox (Sprint 059, S-15). Not a `verify` dependency: the result depends on
# the running CLI's sandbox and is environment-specific. Exit code propagates.
sandbox-probe:
	cd $(AGENTS_DIR) && python3 scripts/sandbox_probe.py

# Deterministic function-length/nesting-depth auditor (Sprint 050). A `verify`
# step since Sprint 052 (U66): Sprint 050 withheld the wiring (D5 branch B)
# because the baseline carried 87 non-compliant units, and Sprint 052's Wave 6
# refactors brought them to 0 (1638 units scanned, 0 violations). Provenance-
# verified vendored files are exempted per file in
# config/quality_audit_exclusions.json; a stale or malformed entry exits 2.
# Exit 2 on any violation; `--report` prints the full register and exits 0
# regardless.
quality-audit:
	cd $(AGENTS_DIR) && $(PY) scripts/quality_audit.py .

# Sprint 027: verify a role left its required sprint-scoped artifacts (portable
# SubagentStop counterpart). SPRINT_DIR must be the canonical sprint path.
# Example: make role-artifacts ROLE='Orchestrator' SPRINT_DIR=docs/sprints/027-core-pipeline
ROLE ?=
SPRINT_DIR ?=
role-artifacts:
	@test -n "$(ROLE)" || (echo "ROLE= is required (registry role display name)"; exit 2)
	@test -n "$(SPRINT_DIR)" || (echo "SPRINT_DIR= is required"; exit 2)
	cd $(AGENTS_DIR) && python3 scripts/check_role_artifact.py --role "$(ROLE)" --sprint-dir "$(SPRINT_DIR)"
