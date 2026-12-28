"""The installer does not write JSON or git hooks through a link.

Sprint 066: I-03 (KI-063-8) for the JSON files, I-04 (KI-063-6) for git hooks.

Each end-to-end case copies the framework into a temporary project and runs the
copied `scripts/install.py` there; the real checkout is never written. A linked
`.claude` directory is also followed by `link_one` (unit I-05), so those cases
replace `link_one` in an imported module and check the JSON route alone.
"""

from __future__ import annotations

import importlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from types import ModuleType

import pytest

REPO = Path(__file__).resolve().parents[1]
RENDERED = "/usr/bin/python3 -I /h/.agents/scripts/with_env.py gh_run"
HOST_ENTRY = "gh run list *"
REFUSED = 4
HOOKS = ("pre-commit", "commit-msg", "pre-push")
COPIED = ("scripts", "hooks", "agents", "commands", "claude", "docs/standards/templates")

pytestmark = pytest.mark.skipif(os.name == "nt", reason="the Windows rule follows links")


def _project(tmp_path: Path, nucleus: bool = False) -> tuple[Path, Path]:
    """Build a project that holds a copy of the framework.

    Args:
        tmp_path: Temporary directory of the test.
        nucleus: True when the project is the framework itself.

    Returns:
        tuple[Path, Path]: (project root, framework directory).
    """
    project = tmp_path / "project"
    framework = project if nucleus else project / ".agents"
    for name in COPIED:
        shutil.copytree(REPO / name, framework / name, ignore=shutil.ignore_patterns("__pycache__"))
    (framework / "skills").mkdir()
    (project / ".git").mkdir()
    (project / ".claude").mkdir()
    (tmp_path / "outside").mkdir()
    return project, framework


def _env(tmp_path: Path) -> dict[str, str]:
    """Return an environment with a temporary HOME and no git configuration."""
    base = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    return {**base, "HOME": str(tmp_path), "XDG_CONFIG_HOME": str(tmp_path),
            "AGENTS_GRAPH_HOME": str(tmp_path / "graph"),
            "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}


def _run(tmp_path: Path, framework: Path, umask: int = -1) -> subprocess.CompletedProcess[str]:
    """Run the copied installer for the Claude target with a temporary HOME."""
    return subprocess.run(
        [sys.executable, str(framework / "scripts" / "install.py"), "--target", "claude"],
        cwd=tmp_path / "project", env=_env(tmp_path), capture_output=True, text=True,
        check=False, umask=umask)


def _write(path: Path, data: dict) -> None:
    """Write data to path as JSON."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data) + "\n", encoding="utf-8")


def _exclusions(entry: str) -> dict:
    """Return settings that carry one sandbox.excludedCommands entry."""
    return {"sandbox": {"excludedCommands": [entry]}}


def _link(project: Path, name: str, outside: Path, existing: bool, data: dict) -> Path:
    """Plant a link at project/name to a file outside the project.

    Args:
        project: Project root.
        name: Relative path of the link.
        outside: Directory outside the project.
        existing: Whether the target file exists.
        data: Content of an existing target.

    Returns:
        Path: The link.
    """
    target = outside / "target.json"
    if existing:
        _write(target, data)
    link = project / name
    link.symlink_to(target)
    return link


def _snapshot(directory: Path) -> dict[str, bytes]:
    """Map every file below directory to its content."""
    return {str(p.relative_to(directory)): p.read_bytes()
            for p in sorted(directory.rglob("*")) if p.is_file()}


def _assert_refused(result: subprocess.CompletedProcess[str], project: Path,
                    framework: Path, link: Path) -> None:
    """Check the exit code, the line, the three git hooks and the absent lock."""
    assert result.returncode == REFUSED, result.stdout + result.stderr
    assert "Traceback" not in result.stderr
    assert f"Not written: {link} is" in result.stdout
    for hook in HOOKS:
        assert os.access(project / ".git" / "hooks" / hook, os.X_OK), hook
    assert not (framework / ".bridge_claude.lock").exists()


@pytest.mark.parametrize("existing", [True, False], ids=["existing", "dangling"])
@pytest.mark.parametrize("name", [".mcp.json", ".claude/settings.json"])
def test_linked_json_file_is_refused(tmp_path: Path, name: str, existing: bool) -> None:
    project, framework = _project(tmp_path)
    local = project / ".claude" / "settings.local.json"
    _write(local, _exclusions(RENDERED))
    link = _link(project, name, tmp_path / "outside", existing, {"model": "x"})
    before = _snapshot(tmp_path / "outside")

    result = _run(tmp_path, framework)

    _assert_refused(result, project, framework, link)
    assert _snapshot(tmp_path / "outside") == before
    assert link.is_symlink()
    assert "excludedCommands" not in json.loads(local.read_text(encoding="utf-8"))["sandbox"]


@pytest.mark.parametrize("existing", [True, False], ids=["existing", "dangling"])
def test_linked_local_settings_are_reported_as_not_checked(
        tmp_path: Path, existing: bool) -> None:
    project, framework = _project(tmp_path)
    link = _link(project, ".claude/settings.local.json", tmp_path / "outside", existing,
                 _exclusions(RENDERED))
    before = _snapshot(tmp_path / "outside")

    result = _run(tmp_path, framework)

    _assert_refused(result, project, framework, link)
    assert _snapshot(tmp_path / "outside") == before
    assert "Not checked: the sandbox.excludedCommands entries of" in result.stdout


def test_linked_identity_config_with_a_target_is_refused(tmp_path: Path) -> None:
    project, framework = _project(tmp_path)
    link = _link(project, "identity.config.json", tmp_path / "outside", True, {"a": 1})
    before = _snapshot(tmp_path / "outside")

    result = _run(tmp_path, framework)

    _assert_refused(result, project, framework, link)
    assert _snapshot(tmp_path / "outside") == before


def test_dangling_identity_config_stays_refused(tmp_path: Path) -> None:
    project, framework = _project(tmp_path)
    link = _link(project, "identity.config.json", tmp_path / "outside", False, {})

    result = _run(tmp_path, framework)

    _assert_refused(result, project, framework, link)
    assert _snapshot(tmp_path / "outside") == {}


@pytest.mark.parametrize("existing", [True, False], ids=["existing", "dangling"])
def test_linked_nucleus_settings_are_refused(tmp_path: Path, existing: bool) -> None:
    project, framework = _project(tmp_path, nucleus=True)
    local = project / ".claude" / "settings.local.json"
    _write(local, _exclusions(RENDERED))
    link = _link(project, ".claude/settings.json", tmp_path / "outside", existing, {"model": "x"})
    before = _snapshot(tmp_path / "outside")

    result = _run(tmp_path, framework)

    _assert_refused(result, project, framework, link)
    assert _snapshot(tmp_path / "outside") == before
    assert "excludedCommands" not in json.loads(local.read_text(encoding="utf-8"))["sandbox"]


@pytest.mark.parametrize("linked", [".mcp.json", ".claude/settings.local.json"])
def test_readable_host_exclusion_still_refuses_with_exit_2(tmp_path: Path, linked: str) -> None:
    project, framework = _project(tmp_path)
    _write(project / ".claude" / "settings.json", _exclusions(HOST_ENTRY))
    _link(project, linked, tmp_path / "outside", True, {"model": "x"})
    before = _snapshot(tmp_path)

    result = _run(tmp_path, framework)

    assert result.returncode == 2, result.stdout + result.stderr
    assert {k: v for k, v in _snapshot(tmp_path).items() if "__pycache__" not in k} == before


@pytest.fixture()
def install(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> ModuleType:
    """Import install with HOST_DIR redirected and `link_one` (unit I-05) replaced."""
    monkeypatch.syspath_prepend(str(REPO / "scripts"))
    sys.modules.pop("install", None)
    module = importlib.import_module("install")
    monkeypatch.setattr(module, "HOST_DIR", tmp_path / "project")
    monkeypatch.setattr(module, "link_one", lambda target, dest: None)
    monkeypatch.setattr(module, "user_settings_path", lambda: tmp_path / "user.json")
    return module


@pytest.mark.parametrize("existing", [True, False], ids=["existing", "dangling"])
def test_linked_claude_directory_takes_no_json(
        install: ModuleType, tmp_path: Path, capsys: pytest.CaptureFixture[str],
        existing: bool) -> None:
    project = tmp_path / "project"
    (project / ".git").mkdir(parents=True)
    target = tmp_path / "outside"
    if existing:
        target.mkdir()
    (project / ".claude").symlink_to(target)

    assert install.install_host_claude_bridge(None) == 0

    out = capsys.readouterr().out
    assert install.REFUSED_HOST_FILES == [project / ".claude"]
    assert f"Not written: {project / '.claude'} is" in out
    assert out.count("Not checked:") == 2
    assert list(target.glob("*")) == []
    assert target.exists() is existing
    assert (project / ".mcp.json").is_file()
    for hook in HOOKS:
        assert os.access(project / ".git" / "hooks" / hook, os.X_OK), hook


def _assert_hooks_refused(result: subprocess.CompletedProcess[str], project: Path,
                          framework: Path, link: Path) -> None:
    """Check the exit code, the line, the rest of the install and the absent lock."""
    assert result.returncode == REFUSED, result.stdout + result.stderr
    assert "Traceback" not in result.stderr
    assert result.stdout.count(f"Not written: {link} is") == 1
    assert (project / ".claude" / "settings.json").is_file()
    assert not (framework / ".bridge_claude.lock").exists()


def _modes(directory: Path) -> dict[str, int]:
    """Map every entry at or below directory to its permission bits."""
    entries = [directory, *sorted(directory.rglob("*"))] if directory.exists() else []
    return {str(p): p.stat().st_mode & 0o777 for p in entries}


@pytest.mark.parametrize("nucleus", [False, True], ids=["host", "nucleus"])
@pytest.mark.parametrize("existing", [True, False], ids=["existing", "dangling"])
@pytest.mark.parametrize("name", [".git", ".git/hooks"])
def test_linked_git_directory_takes_no_hook(
        tmp_path: Path, name: str, existing: bool, nucleus: bool) -> None:
    if nucleus and name == ".git" and not existing:
        pytest.skip("a dangling .git is not detected as the nucleus")
    project, framework = _project(tmp_path, nucleus=nucleus)
    link = project / name
    if name == ".git":
        link.rmdir()
    target = tmp_path / "outside" / "target"
    if existing:
        target.mkdir()
    link.symlink_to(target)
    before = _modes(target)

    result = _run(tmp_path, framework)

    _assert_hooks_refused(result, project, framework, link)
    assert _modes(target) == before
    assert _snapshot(tmp_path / "outside") == {}
    assert target.exists() is existing
    assert link.is_symlink()


@pytest.mark.parametrize("nucleus", [False, True], ids=["host", "nucleus"])
@pytest.mark.parametrize("linked", HOOKS)
def test_dangling_hook_link_is_refused_alone(
        tmp_path: Path, linked: str, nucleus: bool) -> None:
    project, framework = _project(tmp_path, nucleus=nucleus)
    (project / ".git" / "hooks").mkdir()
    link = _link(project, f".git/hooks/{linked}", tmp_path / "outside", False, {})

    result = _run(tmp_path, framework)

    _assert_hooks_refused(result, project, framework, link)
    assert _snapshot(tmp_path / "outside") == {}
    assert link.is_symlink()
    for hook in set(HOOKS) - {linked}:
        assert os.access(project / ".git" / "hooks" / hook, os.X_OK), hook


@pytest.mark.parametrize("content", ["#!/bin/sh\n", "python3 on_commit.py\n"],
                         ids=["foreign", "holds-the-line"])
def test_existing_linked_hook_is_left_alone(tmp_path: Path, content: str) -> None:
    project, framework = _project(tmp_path)
    (project / ".git" / "hooks").mkdir()
    target = tmp_path / "outside" / "hook"
    target.write_text(content, encoding="utf-8")
    target.chmod(0o644)
    link = project / ".git" / "hooks" / "pre-commit"
    link.symlink_to(target)

    result = _run(tmp_path, framework)

    assert result.returncode == 0, result.stdout + result.stderr
    assert link.is_symlink()
    assert target.read_text(encoding="utf-8") == content
    assert target.stat().st_mode & 0o777 == 0o644
    assert ("A pre-commit hook already exists" in result.stdout) is (content == "#!/bin/sh\n")


def test_installed_hooks_are_executable_under_a_restrictive_umask(tmp_path: Path) -> None:
    project, framework = _project(tmp_path)

    result = _run(tmp_path, framework, umask=0o077)

    assert result.returncode == 0, result.stdout + result.stderr
    for hook in HOOKS:
        assert (project / ".git" / "hooks" / hook).stat().st_mode & 0o777 == 0o755, hook


def _git(tmp_path: Path, directory: Path, *args: str) -> subprocess.CompletedProcess[str]:
    """Run git in directory with no global or system configuration."""
    return subprocess.run(
        ["git", "-c", "user.name=t", "-c", "user.email=t@test.local", *args],
        cwd=directory, env=_env(tmp_path), capture_output=True, text=True, check=False)


def _init(tmp_path: Path, directory: Path) -> None:
    """Make directory a repository with no hooks, on a branch that is not a sprint."""
    result = _git(tmp_path, directory, "init", "--template=", "-b", "work")
    assert result.returncode == 0, result.stderr


@pytest.mark.parametrize("nucleus", [False, True], ids=["host", "nucleus"])
def test_commit_with_a_secret_is_refused_by_the_installed_hook(
        tmp_path: Path, nucleus: bool) -> None:
    project, framework = _project(tmp_path, nucleus=nucleus)
    _init(tmp_path, project)
    assert _run(tmp_path, framework).returncode == 0
    if not nucleus:
        # The submodule purity check needs the framework to be a clean repository.
        _init(tmp_path, framework)
        (framework / ".git" / "info").mkdir(exist_ok=True)
        (framework / ".git" / "info" / "exclude").write_text(
            "__pycache__/\n.bridge_*.lock\n", encoding="utf-8")
        assert _git(tmp_path, framework, "add", "-A").returncode == 0
        assert _git(tmp_path, framework, "commit", "-m", "chore: framework").returncode == 0
    (project / "notes.txt").write_text("notes\n", encoding="utf-8")
    assert _git(tmp_path, project, "add", "notes.txt").returncode == 0
    clean = _git(tmp_path, project, "commit", "-m", "chore: add notes #001")
    assert clean.returncode == 0, clean.stdout + clean.stderr
    fake = "Q7x9" * 6
    (project / "settings.py").write_text(f'API_KEY = "{fake}"\n', encoding="utf-8")
    assert _git(tmp_path, project, "add", "settings.py").returncode == 0

    result = _git(tmp_path, project, "commit", "-m", "chore: add settings #001")

    assert result.returncode != 0, result.stdout + result.stderr
    assert "settings.py" in result.stdout + result.stderr, result.stdout + result.stderr
    assert _git(tmp_path, project, "log", "--format=%s").stdout.count("\n") == 1
