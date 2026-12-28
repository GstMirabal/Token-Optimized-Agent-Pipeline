"""The installer does not read or write JSON through a link (Sprint 066 I-03, KI-063-8).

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


def _run(tmp_path: Path, framework: Path) -> subprocess.CompletedProcess[str]:
    """Run the copied installer for the Claude target with a temporary HOME."""
    env = {**os.environ, "HOME": str(tmp_path), "AGENTS_GRAPH_HOME": str(tmp_path / "graph")}
    return subprocess.run(
        [sys.executable, str(framework / "scripts" / "install.py"), "--target", "claude"],
        cwd=tmp_path / "project", env=env, capture_output=True, text=True, check=False)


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
