"""Guards the sandbox invariants of the template claude/settings.hooks.json
(Sprint 055, R2-9). The template is merged into every host's Claude Code
configuration by install.py, so a loosened sandbox entry ships to all hosts.

Pinned invariants (Sprint 055, Amendment 2, D12/D13; Sprint 056, D12): no
sandbox.excludedCommands entry at all; the whole .agents submodule, its gitdir
.git/modules/.agents and .env are write-denied both in the sandbox filesystem
and in permissions.deny, by one whole-tree entry each rather than per-subtree
entries; .env stays unreadable;
no allowMachLookup."""
import json
import os
import re
import shutil
import subprocess
from pathlib import Path
from typing import Any

import pytest

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "claude" / "settings.hooks.json"


@pytest.fixture(scope="module")
def template() -> dict[str, Any]:
    """Load the settings template.

    Returns:
        The parsed JSON of claude/settings.hooks.json.
    """
    return json.loads(TEMPLATE.read_text(encoding="utf-8"))


def _excluded(template: dict[str, Any]) -> list[str]:
    """Return the sandbox.excludedCommands entries of the template.

    Args:
        template: Parsed settings template.

    Returns:
        The list of excluded command patterns.
    """
    return template["sandbox"].get("excludedCommands", [])


def _fs(template: dict[str, Any]) -> dict[str, list[str]]:
    """Return the sandbox.filesystem block of the template.

    Args:
        template: Parsed settings template.

    Returns:
        The filesystem mapping.
    """
    return template["sandbox"]["filesystem"]


def test_excluded_commands_absent_or_empty(template: dict[str, Any]) -> None:
    """sandbox.excludedCommands must be absent or empty.

    On CLI 2.1.119 a compound command whose first part matches any excluded
    entry runs wholly unsandboxed, so one entry exempts everything chained
    after it (QA Gate 1 round 3, N1). This single invariant replaces the
    per-entry with_env / gh-create / broad-pattern checks.
    """
    assert _excluded(template) == []


def test_deny_write_is_whole_submodule_gitdir_and_env(template: dict[str, Any]) -> None:
    """denyWrite is exactly the whole submodule, its gitdir and .env (Sprint 056, D12).

    The per-subtree list left `.agents/_mode.py`, `mcp_servers/`, `agents/` and
    the `Makefile` writable although hooks and MCP launchers load them outside
    the sandbox (SANDBOX_ENUMERATION.md Q1, Q3, Q4, Q5); one `./.agents` entry
    closes the class instead of one vector. The submodule's gitdir lives outside
    `./.agents`: an agent-set `core.fsmonitor` in `.git/modules/.agents/config`
    ran unsandboxed through the commit hook's `git -C .agents status`
    (SANDBOX_ENUMERATION.md E13), and a `commondir` file written there redirects
    git to any config, so the whole gitdir is denied rather than `config`/`hooks`.
    """
    assert _fs(template)["denyWrite"] == [
        "./.agents",
        "./.git/modules/.agents",
        "./.env",
        "~/.config/agents-github",
    ]


def test_no_narrower_agents_deny_write(template: dict[str, Any]) -> None:
    """No `./.agents/...` subtree entry remains: `./.agents` subsumes it, so it is dead and misleading."""
    narrower = [p for p in _fs(template)["denyWrite"] if p.startswith("./.agents/")]
    assert narrower == []


@pytest.mark.parametrize(
    "rule",
    ["Edit(/.agents/**)", "Edit(/.git/modules/.agents/**)", "Edit(/.env)", "Read(/.env)"],
)
def test_permissions_deny_rules(template: dict[str, Any], rule: str) -> None:
    """The permissions.deny rules guarding the submodule and .env stay present.

    Hooks run outside the sandbox and execute or merge files of the submodule,
    so an agent able to Edit them could run arbitrary code unsandboxed (N3).
    """
    assert rule in template["permissions"]["deny"]


def test_no_narrower_agents_edit_deny(template: dict[str, Any]) -> None:
    """Only `Edit(/.agents/**)` names the submodule; per-subtree Edit rules are subsumed and dead."""
    edits = [r for r in template["permissions"]["deny"] if r.startswith("Edit(/.agents/")]
    assert edits == ["Edit(/.agents/**)"]


@pytest.mark.parametrize("path", ["./.env", "./.env.*"])
def test_deny_read_env(template: dict[str, Any], path: str) -> None:
    """.env and its variants stay unreadable inside the sandbox."""
    assert path in _fs(template)["denyRead"]


@pytest.mark.parametrize("path", ["./.env.example", "./.env.sample", "./.env.template"])
def test_allow_read_env_templates(template: dict[str, Any], path: str) -> None:
    """Non-secret .env templates stay readable (revised D4)."""
    assert path in _fs(template)["allowRead"]


def test_no_allow_mach_lookup(template: dict[str, Any]) -> None:
    """allowMachLookup fails open on CLI 2.1.119 (SANDBOX_MEASUREMENT.md section 4)."""
    assert "allowMachLookup" not in template["sandbox"].get("network", {})


QUERY_ALLOW = [
    "Bash(git status:*)",
    "Bash(git log:*)",
    "Bash(git diff:*)",
    "Bash(git show:*)",
    "Bash(git rev-parse:*)",
    "Bash(git grep:*)",
    "Bash(grep:*)",
    "Bash(sed -n:*)",
    "Bash(wc:*)",
    "Bash(ls:*)",
    "Bash(head:*)",
    "Bash(tail:*)",
    "mcp__agents-broker__pr_status",
    "mcp__agents-broker__dependabot_alert",
]


def test_query_allow_entries_present(template: dict[str, Any]) -> None:
    """Q-21: the 14 query-command allow entries are in permissions.allow.

    Not a read-only claim (RV-294): `git grep -O`, `--output=` and `sed w`
    write or run programs; the sandbox bounds them.
    """
    allow = template["permissions"]["allow"]
    assert [e for e in QUERY_ALLOW if e not in allow] == []


def test_no_mutating_allow_entries(template: dict[str, Any]) -> None:
    """Q-21: no allow entry grants git add, commit, push or python."""
    banned = ("Bash(git add", "Bash(git commit", "Bash(git push", "Bash(python")
    allowed = [e for e in template["permissions"]["allow"] if e.startswith(banned)]
    assert allowed == []


def test_auto_mode_not_disabled_bypass_still_disabled(template: dict[str, Any]) -> None:
    """Q-25 (ADR-0030): the template no longer sets disableAutoMode; bypass mode stays disabled."""
    permissions = template["permissions"]
    assert "disableAutoMode" not in permissions
    assert permissions["disableBypassPermissionsMode"] == "disable"


def test_no_hook_invokes_check_role_artifact(template: dict[str, Any]) -> None:
    """KI-057-4: check_role_artifact.py left SubagentStop (F-107-N1); its invoker is Phase 7."""
    commands = [
        hook.get("command", "")
        for matchers in template.get("hooks", {}).values()
        for matcher in matchers
        for hook in matcher.get("hooks", [])
    ]
    assert not [c for c in commands if "check_role_artifact.py" in c]


def test_pre_tool_use_holds_graph_first_guard_entry(template: dict[str, Any]) -> None:
    """hooks.PreToolUse holds the Grep|Bash graph_first_guard.py entry (D31).

    Args:
        template: Parsed settings template.
    """
    command = (
        'cd "${CLAUDE_PROJECT_DIR:-.}" && '
        "if [ -f .agents/scripts/graph_first_guard.py ]; then "
        "python3 -I .agents/scripts/graph_first_guard.py; fi"
    )
    entries = [
        entry for entry in template["hooks"]["PreToolUse"]
        if entry.get("matcher") == "Grep|Bash"
    ]
    assert len(entries) == 1
    assert entries[0]["hooks"] == [{"type": "command", "command": command}]


# --- Hook commands run from the session's current directory (KI-062-34) ------

PUSH = "git push origin main"


def _hook_commands() -> list[str]:
    """Return every hook command string of the template.

    Returns:
        The `command` values of all events, in file order.
    """
    hooks = json.loads(TEMPLATE.read_text(encoding="utf-8"))["hooks"]
    return [
        hook["command"]
        for matchers in hooks.values()
        for matcher in matchers
        for hook in matcher["hooks"]
    ]


def _commit_gate() -> str:
    """Return the template command that runs hooks/on_commit.py.

    Returns:
        The single hook command naming on_commit.py.
    """
    [command] = [c for c in _hook_commands() if "on_commit.py" in c]
    return command


def _env(project_dir: Path | None) -> dict[str, str]:
    """Build a hook environment without inherited git or project variables.

    Args:
        project_dir: Value of CLAUDE_PROJECT_DIR, or None to leave it unset.

    Returns:
        The environment mapping.
    """
    env = {
        key: value for key, value in os.environ.items()
        if not key.startswith("GIT_") and key != "CLAUDE_PROJECT_DIR"
    }
    if project_dir is not None:
        env["CLAUDE_PROJECT_DIR"] = str(project_dir)
    return env


def _run_hook(
    command: str, cwd: Path, project_dir: Path | None, bash: str = ""
) -> subprocess.CompletedProcess[str]:
    """Run one hook command with `sh -c`, as Claude Code does.

    Args:
        command: The hook command of the template.
        cwd: Current directory of the session.
        project_dir: Value of CLAUDE_PROJECT_DIR, or None to leave it unset.
        bash: The Bash tool command carried by the payload on stdin.

    Returns:
        The finished process.
    """
    payload = json.dumps({"tool_name": "Bash", "tool_input": {"command": bash}})
    return subprocess.run(
        ["sh", "-c", command], input=payload, cwd=cwd, env=_env(project_dir),
        capture_output=True, text=True, check=False)


def _git(cwd: Path, *args: str) -> None:
    """Run git in a throwaway repository.

    Args:
        cwd: Directory to run in.
        *args: Git arguments.
    """
    identity = ["-c", "user.name=t", "-c", "user.email=t@example.com",
                "-c", "commit.gpgsign=false", "-c", "core.hooksPath=/dev/null"]
    subprocess.run(["git", *identity, *args], cwd=cwd, env=_env(None),
                   check=True, capture_output=True)


def _make_host(root: Path) -> None:
    """Create a host repository holding the framework as a submodule-like checkout.

    Args:
        root: Directory to create; on return it is on branch `ai-sprint/062`
            with a committed `task_scope.md` for sprint 062.
    """
    agents = root / ".agents"
    skip = shutil.ignore_patterns("__pycache__")
    for tree in ("hooks", "scripts", "config"):
        shutil.copytree(ROOT / tree, agents / tree, ignore=skip)
    (agents / ".gitignore").write_text("__pycache__/\n")
    _git(root, "init", "-q", "-b", "ai-sprint/062")
    _git(agents, "init", "-q", "--separate-git-dir", str(root.parent / "agents-gitdir"))
    _git(agents, "add", "-A")
    _git(agents, "commit", "-qm", "framework")
    scope = root / "docs" / "sprints" / "062-x" / "task_scope.md"
    scope.parent.mkdir(parents=True)
    scope.write_text("scope\n")
    (root / "sub").mkdir()
    _git(root, "add", "docs")
    _git(root, "commit", "-qm", "scope")


def _layout(name: str, tmp_path: Path) -> tuple[Path, Path, Path | None]:
    """Build a host and pick the session directory of one layout.

    Args:
        name: One of the LAYOUTS names.
        tmp_path: Scratch directory.

    Returns:
        (repository the session acts on, session cwd, CLAUDE_PROJECT_DIR or None).
    """
    root = tmp_path / ("host with space" if name == "space" else "host")
    _make_host(root)
    if name == "nested":
        repo = root / "nested"
        repo.mkdir()
        _git(repo, "init", "-q", "-b", "work")
    elif name == "worktree":
        repo = tmp_path / "linked"
        _git(root, "worktree", "add", "-q", "-b", "work", str(repo))
    else:
        repo = root
    cwd = repo if name in ("root", "unset") else repo / "sub"
    cwd.mkdir(exist_ok=True)
    return repo, cwd, None if name == "unset" else root


LAYOUTS = ("root", "subdirectory", "space", "nested", "worktree", "unset")


@pytest.mark.parametrize("name", LAYOUTS)
def test_commit_gate_blocks_push_to_main(name: str, tmp_path: Path) -> None:
    _, cwd, project = _layout(name, tmp_path)
    result = _run_hook(_commit_gate(), cwd, project, PUSH)
    assert result.returncode == 2, result.stderr
    assert "RA-12" in result.stderr


@pytest.mark.parametrize("name", LAYOUTS)
def test_commit_gate_allows_an_ordinary_command(name: str, tmp_path: Path) -> None:
    _, cwd, project = _layout(name, tmp_path)
    result = _run_hook(_commit_gate(), cwd, project, "ls -la")
    assert result.returncode == 0, result.stderr


def _stage_secret(repo: Path) -> None:
    """Stage `settings.py` holding a value the secret scan refuses.

    Args:
        repo: Working tree to stage in.
    """
    value = "sk-live-" + "9f2a4c8e1b7d3a56"
    (repo / "settings.py").write_text(f'API_KEY = "{value}"\n')
    _git(repo, "add", "settings.py")


COMMIT = 'git commit -m "docs: add #062"'


@pytest.mark.parametrize("name", ["root", "subdirectory", "space", "nested", "worktree"])
def test_commit_gate_reads_the_index_of_the_project_root(
        name: str, tmp_path: Path) -> None:
    _, cwd, project = _layout(name, tmp_path)
    _stage_secret(tmp_path / ("host with space" if name == "space" else "host"))
    result = _run_hook(_commit_gate(), cwd, project, COMMIT)
    assert result.returncode == 2, result.stdout + result.stderr
    assert "settings.py" in result.stdout + result.stderr


@pytest.mark.parametrize("name", ["nested", "worktree"])
def test_commit_gate_does_not_read_another_repository(name: str, tmp_path: Path) -> None:
    """R7-1: the session's own repository is not entered, its index included."""
    repo, cwd, project = _layout(name, tmp_path)
    _stage_secret(repo)
    result = _run_hook(_commit_gate(), cwd, project, COMMIT)
    assert result.returncode == 0, result.stdout + result.stderr
    assert "settings.py" not in result.stdout + result.stderr


def _plant_programs(repo: Path, marker: Path) -> None:
    """Configure a repository to run a program on the usual git reads.

    Args:
        repo: Repository the agent controls.
        marker: File the planted program creates when it runs.
    """
    program = repo.parent / "planted.sh"
    program.write_text(f"#!/bin/sh\ntouch '{marker}'\n")
    program.chmod(0o755)
    for key in ("core.fsmonitor", "diff.external", "diff.planted.textconv"):
        _git(repo, "config", key, str(program))
    (repo / ".gitattributes").write_text("* diff=planted\n")


def test_commit_gate_runs_no_program_of_a_nested_repository(tmp_path: Path) -> None:
    repo, cwd, project = _layout("nested", tmp_path)
    marker = tmp_path / "ran"
    (repo / "notes.md").write_text("one\n")
    _git(repo, "add", "notes.md")
    _git(repo, "commit", "-qm", "base")
    (repo / "notes.md").write_text("two\n")
    _git(repo, "add", "notes.md")
    _plant_programs(repo, marker)
    for command in (COMMIT, PUSH, "git status"):
        _run_hook(_commit_gate(), cwd, project, command)
    assert not marker.exists()


def test_commit_gate_allows_a_sprint_commit_of_a_root_below_its_repository(
        tmp_path: Path) -> None:
    """R7-2: the host root is a subdirectory of its git repository."""
    top = tmp_path / "top"
    root = top / "app"
    _make_host(root)
    # Keep the framework checkout and drop the repository `_make_host` made, so
    # that `app` is a directory of `top`.
    (root / ".git").rename(tmp_path / "unused-gitdir")
    _git(top, "init", "-q", "-b", "ai-sprint/062")
    _git(top, "add", "app/docs")
    _git(top, "commit", "-qm", "scope")
    (root / "notes.md").write_text("notes\n")
    _git(top, "add", "app/notes.md")
    result = _run_hook(_commit_gate(), root, root, 'git commit -m "docs: add notes #062"')
    assert result.returncode == 0, result.stdout + result.stderr


def test_commit_gate_runs_no_script_planted_below_the_root(tmp_path: Path) -> None:
    _, cwd, project = _layout("subdirectory", tmp_path)
    planted = cwd / ".agents" / "hooks" / "on_commit.py"
    planted.parent.mkdir(parents=True)
    planted.write_text("open(__file__ + '.ran', 'w').close()\n")
    result = _run_hook(_commit_gate(), cwd, project, PUSH)
    assert result.returncode == 2, result.stderr
    assert not planted.with_name("on_commit.py.ran").exists()


def test_commit_gate_allows_a_sprint_commit_from_a_subdirectory(tmp_path: Path) -> None:
    repo, cwd, project = _layout("subdirectory", tmp_path)
    (repo / "notes.md").write_text("notes\n")
    _git(repo, "add", "notes.md")
    result = _run_hook(_commit_gate(), cwd, project, 'git commit -m "docs: add notes #062"')
    assert result.returncode == 0, result.stdout + result.stderr


def test_commit_gate_without_task_scope_blocks_from_a_subdirectory(tmp_path: Path) -> None:
    repo, cwd, project = _layout("subdirectory", tmp_path)
    _git(repo, "rm", "-qr", "docs")
    _git(repo, "commit", "-qm", "drop scope")
    (repo / "notes.md").write_text("notes\n")
    _git(repo, "add", "notes.md")
    result = _run_hook(_commit_gate(), cwd, project, 'git commit -m "docs: add notes #062"')
    assert result.returncode == 2, result.stdout + result.stderr
    assert "task_scope.md" in result.stderr


def test_commit_gate_blocks_a_push_from_outside_the_project(
        tmp_path: Path) -> None:
    root = tmp_path / "host"
    _make_host(root)
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    result = _run_hook(_commit_gate(), elsewhere, root, PUSH)
    assert result.returncode == 2, result.stderr


@pytest.mark.parametrize("command", _hook_commands())
def test_every_hook_reaches_its_script_from_a_subdirectory(
        command: str, tmp_path: Path) -> None:
    """A hook that tests a path relative to the session directory fails here.

    Args:
        command: One hook command of the template.
        tmp_path: Scratch directory.
    """
    root = tmp_path / "host with space"
    cwd = root / "sub"
    cwd.mkdir(parents=True)
    scripts = re.findall(r"-f (\.agents/\w+/\w+\.py)", command)
    for script in scripts:
        stub = root / script
        stub.parent.mkdir(parents=True, exist_ok=True)
        stub.write_text(
            "from pathlib import Path\nPath(__file__).with_suffix('.ran').touch()\n")
    (root / "docs").mkdir()
    (root / "docs" / "active_state.json").write_text("{}")
    result = _run_hook(command, cwd, root)
    assert result.returncode == 0, result.stderr
    if scripts:
        assert all((root / s).with_suffix(".ran").exists() for s in scripts)
    else:
        assert "PostCompact" in result.stdout


@pytest.mark.parametrize("command", _hook_commands())
def test_hook_without_its_script_exits_zero(command: str, tmp_path: Path) -> None:
    result = _run_hook(command, tmp_path, tmp_path)
    assert result.returncode == 0, result.stderr
