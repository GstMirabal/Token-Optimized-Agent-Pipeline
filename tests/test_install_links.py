"""The installer does not write, link or delete through a link.

Sprint 066: I-03 (KI-063-8) for the JSON files, I-04 (KI-063-6) for git hooks,
I-05 (KI-063-6, KI-063-7) for the bridge links and the retired skill links.

Each end-to-end case copies the framework into a temporary project and runs the
copied `scripts/install.py` there; the real checkout is never written.
"""

from __future__ import annotations

import importlib.util
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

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


LINKED_DIRECTORIES = (".claude", ".claude/agents", ".claude/commands",
                      ".claude/commands/agents", ".claude/skills")
RETIRED_TEXT = "../../.agents/skills/graphify"
# Runs the installer on a file system where no symbolic link can be created.
NO_SYMLINKS = """
import errno, os, pathlib, runpy, sys
script = pathlib.Path(sys.argv[1])
sys.path[:0] = [str(script.parent), str(script.parent.parent)]
from hooks import safe_write
def refuse(*args, **kwargs):
    raise OSError(errno.EPERM, "symbolic links are not supported")
os.symlink = refuse
pathlib.Path.symlink_to = refuse
os.supports_dir_fd.add(refuse)
sys.argv = [str(script), "--target", "claude"]
runpy.run_path(str(script), run_name="__main__")
"""


def _skill(framework: Path, name: str = "demo") -> Path:
    """Add a skill to the copied framework and return its directory."""
    skill = framework / "skills" / name
    skill.mkdir(parents=True)
    (skill / "SKILL.md").write_text(f"# {name}\n", encoding="utf-8")
    return skill


def _entries(directory: Path) -> dict[str, str]:
    """Map every entry below directory to its link text, content or kind."""
    found = {}
    for path in sorted(directory.rglob("*")):
        if path.is_symlink():
            value = f"link {os.readlink(path)}"
        else:
            value = path.read_text(errors="replace") if path.is_file() else "directory"
        found[str(path.relative_to(directory))] = value
    return found


def _link_directory(project: Path, name: str, target: Path, existing: bool) -> Path:
    """Plant a link at project/name to a directory outside the project."""
    link = project / name
    if name == ".claude":
        link.rmdir()
    link.parent.mkdir(parents=True, exist_ok=True)
    if existing:
        target.mkdir(parents=True, exist_ok=True)
    link.symlink_to(target)
    return link


def _plant_retired(name: str, target: Path) -> None:
    """Plant the installer's own retired link where a linked `name` leads."""
    places = {".claude": target / "skills", ".claude/skills": target}
    if name in places:
        places[name].mkdir(parents=True, exist_ok=True)
        (places[name] / "graphify").symlink_to(RETIRED_TEXT)


def _assert_directory_refused(result: subprocess.CompletedProcess[str], project: Path,
                              framework: Path, link: Path) -> None:
    """Check one line for the component and that the other steps ran."""
    assert result.returncode == REFUSED, result.stdout + result.stderr
    assert "Traceback" not in result.stderr
    assert result.stdout.count("Not written:") == 1, result.stdout
    assert f"Not written: {link} is" in result.stdout
    assert not (framework / ".bridge_claude.lock").exists()
    for hook in HOOKS:
        assert os.access(project / ".git" / "hooks" / hook, os.X_OK), hook
    assert (project / "CLAUDE.md").is_file()
    if framework != project:
        assert (project / ".mcp.json").is_file()
        assert (project / ".gitignore").is_file()
    if link != project / ".claude":
        assert (project / ".claude" / "settings.json").is_file()


@pytest.mark.parametrize("existing", [True, False], ids=["existing", "dangling"])
@pytest.mark.parametrize("name", LINKED_DIRECTORIES)
def test_linked_bridge_directory_is_refused(tmp_path: Path, name: str, existing: bool) -> None:
    project, framework = _project(tmp_path)
    _skill(framework)
    target = tmp_path / "outside" / "target"
    link = _link_directory(project, name, target, existing)
    if existing:
        _plant_retired(name, target)
    before = _entries(tmp_path / "outside")

    result = _run(tmp_path, framework)

    assert _entries(tmp_path / "outside") == before
    assert target.exists() is existing
    assert link.is_symlink()
    _assert_directory_refused(result, project, framework, link)


@pytest.mark.parametrize("existing", [True, False], ids=["existing", "dangling"])
def test_linked_claude_directory_takes_no_json(tmp_path: Path, existing: bool) -> None:
    project, framework = _project(tmp_path)
    target = tmp_path / "outside" / "target"
    link = _link_directory(project, ".claude", target, existing)

    result = _run(tmp_path, framework)

    assert _entries(tmp_path / "outside") == ({"target": "directory"} if existing else {})
    assert result.stdout.count("Not checked:") == 2
    _assert_directory_refused(result, project, framework, link)


@pytest.mark.parametrize("existing", [True, False], ids=["existing", "dangling"])
@pytest.mark.parametrize("name", [".claude", ".claude/agents", ".claude/commands/agents"])
def test_linked_nucleus_bridge_directory_is_refused(
        tmp_path: Path, name: str, existing: bool) -> None:
    project, framework = _project(tmp_path, nucleus=True)
    target = tmp_path / "outside" / "target"
    link = _link_directory(project, name, target, existing)
    before = _entries(tmp_path / "outside")

    result = _run(tmp_path, framework)

    assert _entries(tmp_path / "outside") == before
    _assert_directory_refused(result, project, framework, link)


@pytest.mark.parametrize("name", LINKED_DIRECTORIES)
def test_file_in_the_place_of_a_bridge_directory_is_refused(tmp_path: Path, name: str) -> None:
    project, framework = _project(tmp_path)
    _skill(framework)
    blocking = project / name
    if name == ".claude":
        blocking.rmdir()
    blocking.parent.mkdir(parents=True, exist_ok=True)
    blocking.write_text("mine\n", encoding="utf-8")

    result = _run(tmp_path, framework)

    _assert_directory_refused(result, project, framework, blocking)
    assert blocking.read_text(encoding="utf-8") == "mine\n"


def _profile(project: Path) -> Path:
    """Create a host profile with one agent and one skill."""
    profile = project / "profile"
    (profile / "agents").mkdir(parents=True)
    (profile / "agents" / "extra.md").write_text("# extra\n", encoding="utf-8")
    (profile / "skills" / "extra").mkdir(parents=True)
    (profile / "skills" / "extra" / "SKILL.md").write_text("# extra\n", encoding="utf-8")
    return profile


@pytest.mark.parametrize("name", [".claude/agents", ".claude/skills"])
def test_profile_takes_no_link_through_a_linked_directory(tmp_path: Path, name: str) -> None:
    project, framework = _project(tmp_path)
    profile = _profile(project)
    link = _link_directory(project, name, tmp_path / "outside" / "target", True)

    result = subprocess.run(
        [sys.executable, str(framework / "scripts" / "install.py"), "--profile-path", str(profile)],
        cwd=project, env=_env(tmp_path), capture_output=True, text=True, check=False)

    assert _entries(tmp_path / "outside") == {"target": "directory"}
    _assert_directory_refused(result, project, framework, link)
    other = "skills/extra" if name == ".claude/agents" else "agents/extra.md"
    assert (project / ".claude" / other).is_symlink()


def _run_without_symlinks(tmp_path: Path, framework: Path) -> subprocess.CompletedProcess[str]:
    """Run the copied installer where every symbolic link creation fails."""
    return subprocess.run(
        [sys.executable, "-c", NO_SYMLINKS, str(framework / "scripts" / "install.py")],
        cwd=tmp_path / "project", env=_env(tmp_path), capture_output=True, text=True,
        check=False)


def test_copy_fallback_copies_files_and_directories(tmp_path: Path) -> None:
    project, framework = _project(tmp_path)
    skill = _skill(framework)
    (skill / "scripts" / "empty").mkdir(parents=True)
    (skill / "scripts" / "run.sh").write_text("#!/bin/sh\n", encoding="utf-8")
    (skill / "scripts" / "run.sh").chmod(0o750)
    copied = project / ".claude" / "skills" / "demo"

    result = _run_without_symlinks(tmp_path, framework)

    assert result.returncode == 0, result.stdout + result.stderr
    assert not copied.is_symlink()
    assert _entries(copied) == _entries(skill)
    assert (copied / "scripts" / "run.sh").stat().st_mode & 0o777 == 0o750
    agent = next((framework / "agents").glob("*.md"))
    mirrored = project / ".claude" / "agents" / agent.name
    assert not mirrored.is_symlink()
    assert mirrored.read_bytes() == agent.read_bytes()

    again = _run_without_symlinks(tmp_path, framework)

    assert again.returncode == 0, again.stdout + again.stderr
    assert f"Skipping {copied}: already exists" in again.stdout
    assert "Copied" not in again.stdout


@pytest.mark.parametrize("name", LINKED_DIRECTORIES)
def test_copy_fallback_takes_nothing_through_a_linked_directory(
        tmp_path: Path, name: str) -> None:
    project, framework = _project(tmp_path)
    _skill(framework)
    link = _link_directory(project, name, tmp_path / "outside" / "target", True)

    result = _run_without_symlinks(tmp_path, framework)

    assert _entries(tmp_path / "outside") == {"target": "directory"}
    _assert_directory_refused(result, project, framework, link)


def test_partial_copy_is_not_reported_as_copied(tmp_path: Path) -> None:
    project, framework = _project(tmp_path)
    (_skill(framework) / "zz").symlink_to("absent")

    result = _run_without_symlinks(tmp_path, framework)

    assert result.returncode == 1, result.stdout + result.stderr
    assert "Traceback" in result.stderr
    assert f"Copied (no symlink support) {project / '.claude' / 'skills'}" not in result.stdout


def test_existing_entries_are_kept_and_a_correct_link_is_silent(tmp_path: Path) -> None:
    project, framework = _project(tmp_path)
    _skill(framework)
    agents = sorted((framework / "agents").glob("*.md"))
    (project / ".claude" / "agents").mkdir()
    own, other = (project / ".claude" / "agents" / a.name for a in agents[:2])
    own.write_text("mine\n", encoding="utf-8")
    other.symlink_to("elsewhere")

    first = _run(tmp_path, framework)
    second = _run(tmp_path, framework)

    assert (first.returncode, second.returncode) == (0, 0), first.stdout + second.stdout
    assert f"Skipping {own}: already exists and is not our symlink." in second.stdout
    assert f"Skipping {other}: exists as a different symlink." in second.stdout
    assert second.stdout.count("Skipping") == 2
    assert "Linked" not in second.stdout
    assert own.read_text(encoding="utf-8") == "mine\n"
    assert os.readlink(other) == "elsewhere"


@pytest.mark.parametrize("writable", [True, False], ids=["removed", "not-removable"])
def test_retired_link_removal(tmp_path: Path, writable: bool) -> None:
    if not writable and os.geteuid() == 0:
        pytest.skip("root removes from a read-only directory")
    project, framework = _project(tmp_path)
    _skill(framework)
    assert _run(tmp_path, framework).returncode == 0
    skills = project / ".claude" / "skills"
    (skills / "graphify").symlink_to(RETIRED_TEXT)
    (skills / "seo").mkdir()
    skills.chmod(0o755 if writable else 0o555)

    result = _run(tmp_path, framework)
    skills.chmod(0o755)

    assert result.returncode == 0, result.stdout + result.stderr
    assert (skills / "graphify").is_symlink() is not writable
    assert ("Could not remove retired skill link" in result.stderr) is not writable
    assert (skills / "seo").is_dir()
    assert f"{skills / 'seo'} has the name of a skill" in result.stdout


# --- what the installer says about the three git hooks (Sprint 066 D15) -------

TOTAL_COVERAGE_CLAIMS = (
    "every commit", "every other path", "any tool", "every tool", "must cover")


def _installer(monkeypatch: pytest.MonkeyPatch, host: Path):
    """Import the installer of the checkout with HOST_DIR redirected to host."""
    spec = importlib.util.spec_from_file_location("installer_texts", REPO / "scripts/install.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    monkeypatch.setattr(module, "HOST_DIR", host)
    (host / ".git").mkdir()
    return module


def test_git_hook_texts_claim_no_total_coverage(
        tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str]) -> None:
    installer = _installer(monkeypatch, tmp_path)
    functions = ("install_git_commit_msg", "install_git_pre_commit",
                 "install_git_pre_push", "install_host_git_hooks")
    texts = [getattr(installer, name).__doc__ for name in functions]

    installer.install_host_git_hooks()
    for hook in HOOKS:
        path = tmp_path / ".git" / "hooks" / hook
        texts.append(path.read_text(encoding="utf-8"))
        path.write_text("#!/bin/sh\n", encoding="utf-8")
    installer.install_host_git_hooks()
    printed = capsys.readouterr().out
    assert printed.count("Installed") == len(HOOKS)
    assert printed.count("already exists") == len(HOOKS)

    for text in [*texts, printed]:
        joined = " ".join(text.replace("#", " ").split()).lower()
        assert not [claim for claim in TOTAL_COVERAGE_CLAIMS if claim in joined], joined


def test_pre_push_advice_names_the_script_path(
        tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str]) -> None:
    installer = _installer(monkeypatch, tmp_path)
    hooks = tmp_path / ".git" / "hooks"
    hooks.mkdir()
    (hooks / "pre-push").write_text("#!/bin/sh\n", encoding="utf-8")

    installer.install_git_pre_push(hooks_dir=hooks, script_path="hooks/on_push.py")

    assert 'python3 hooks/on_push.py "$@"' in capsys.readouterr().out
