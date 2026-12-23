"""Tests for install.py: transcript marker (Sprint 060 N-03, ADR-0027) and skill links (S-25, S-40).

Every case runs against a tmp_path root; the real home and checkout are never touched.
"""

from __future__ import annotations

import importlib
import json
import shutil
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
MARKER = "{{PROJECT_TRANSCRIPT_DIR}}"


@pytest.fixture()
def install(monkeypatch: pytest.MonkeyPatch, tmp_path: Path):
    """Import install with AGENTS_DIR and HOST_DIR redirected to tmp_path."""
    monkeypatch.syspath_prepend(str(REPO / "scripts"))
    sys.modules.pop("install", None)
    module = importlib.import_module("install")
    monkeypatch.setattr(module, "AGENTS_DIR", tmp_path)
    monkeypatch.setattr(module, "HOST_DIR", tmp_path)
    for name in ("commands", "agents", "claude"):
        (tmp_path / name).mkdir()
    shutil.copy(REPO / "claude" / "settings.hooks.json", tmp_path / "claude" / "settings.hooks.json")
    monkeypatch.setattr(module.sys, "platform", "linux")
    monkeypatch.setenv("AGENTS_GRAPH_HOME", str(tmp_path / "graph_home"))
    return module


def _allow_read(settings: Path) -> list[str]:
    return json.loads(settings.read_text())["sandbox"]["filesystem"]["allowRead"]


def test_encoding_example(install) -> None:
    assert install.encode_project_dir(Path("/srv/dev/.agents")) == "-srv-dev--agents"


def test_encoding_dot_underscore_space_and_non_ascii(install) -> None:
    assert install.encode_project_dir(Path("/a/b.c_d e/ñ")) == "-a-b-c-d-e--"
    assert install.encode_project_dir(Path("/a/\U0001F600")) == "-a---"


def test_rendered_path_for_nucleus_root(install, tmp_path: Path) -> None:
    assert install.install_nucleus_bridge() == 0
    expected = "~/.claude/projects/" + install.encode_project_dir(tmp_path)
    assert expected in _allow_read(tmp_path / ".claude" / "settings.json")


def test_rendered_path_for_host_root(install, tmp_path: Path) -> None:
    host = tmp_path / "my_host.app"
    dest = host / ".claude" / "settings.json"
    install.merge_into(tmp_path / "claude" / "settings.hooks.json", dest, host)
    assert "~/.claude/projects/" + install.encode_project_dir(host) in _allow_read(dest)


def test_merge_into_removes_retired_disable_auto_mode(install, tmp_path: Path) -> None:
    dest = tmp_path / "host" / ".claude" / "settings.json"
    dest.parent.mkdir(parents=True)
    dest.write_text(json.dumps(
        {"model": "x", "permissions": {"disableAutoMode": "disable", "deny": ["Y"]}}))
    install.merge_into(tmp_path / "claude" / "settings.hooks.json", dest, dest.parent.parent)
    data = json.loads(dest.read_text())
    assert "disableAutoMode" not in data["permissions"]
    assert data["permissions"]["disableBypassPermissionsMode"] == "disable"
    assert data["permissions"]["deny"][0] == "Y"
    assert data["model"] == "x"


def test_merge_into_without_retired_key_is_unchanged(install, tmp_path: Path) -> None:
    dest = tmp_path / "host" / ".claude" / "settings.json"
    template = tmp_path / "claude" / "settings.hooks.json"
    install.merge_into(template, dest, dest.parent.parent)
    first = dest.read_text()
    assert "disableAutoMode" not in json.loads(first)["permissions"]
    install.merge_into(template, dest, dest.parent.parent)
    assert dest.read_text() == first
    assert json.loads(first)["permissions"]["disableBypassPermissionsMode"] == "disable"


def test_merge_into_keeps_key_the_template_still_ships(install, tmp_path: Path) -> None:
    template = tmp_path / "claude" / "settings.hooks.json"
    data = json.loads(template.read_text())
    data["permissions"]["disableAutoMode"] = "disable"
    template.write_text(json.dumps(data))
    dest = tmp_path / "host" / ".claude" / "settings.json"
    dest.parent.mkdir(parents=True)
    dest.write_text(json.dumps({"permissions": {"disableAutoMode": "disable"}}))
    install.merge_into(template, dest, dest.parent.parent)
    assert json.loads(dest.read_text())["permissions"]["disableAutoMode"] == "disable"


def test_no_marker_and_no_home_path_in_output(install, tmp_path: Path) -> None:
    install.install_nucleus_bridge()
    text = (tmp_path / ".claude" / "settings.json").read_text()
    assert MARKER not in text
    assert str(Path.home()) not in text


def test_rerun_is_idempotent(install, tmp_path: Path) -> None:
    install.install_nucleus_bridge()
    settings = tmp_path / ".claude" / "settings.json"
    first = settings.read_text()
    install.install_nucleus_bridge()
    assert settings.read_text() == first
    assert len([e for e in _allow_read(settings) if e.startswith("~/.claude/projects/")]) == 1


def test_stale_entry_from_another_path_is_replaced(install, tmp_path: Path) -> None:
    settings = tmp_path / ".claude" / "settings.json"
    settings.parent.mkdir()
    settings.write_text(json.dumps({"sandbox": {"filesystem": {
        "allowRead": ["~/.claude/projects/-old-path", MARKER, "./keep"]}}}))
    install.install_nucleus_bridge()
    entries = _allow_read(settings)
    assert "~/.claude/projects/-old-path" not in entries
    assert MARKER not in entries
    assert "./keep" in entries


def test_unrendered_marker_fails_closed(install, tmp_path: Path) -> None:
    dest = tmp_path / ".claude" / "settings.json"
    dest.parent.mkdir()
    dest.write_text(json.dumps({"note": MARKER}))
    before = dest.read_text()
    with pytest.raises(SystemExit) as exc:
        install.merge_into(tmp_path / "claude" / "settings.hooks.json", dest, tmp_path)
    assert exc.value.code != 0
    assert dest.read_text() == before


@pytest.fixture()
def bridge(install, monkeypatch: pytest.MonkeyPatch, tmp_path: Path):
    """Arrange a tmp host with a framework checkout at `<host>/.agents`."""
    framework = tmp_path / ".agents"
    for name in ("agents", "commands", "claude", "skills/alpha", "skills/graphify",
                 "docs/standards/templates"):
        (framework / name).mkdir(parents=True)
    for name in ("alpha", "graphify"):
        (framework / "skills" / name / "SKILL.md").write_text("framework")
    for rel in ("claude/settings.hooks.json", "claude/mcp.json",
                "docs/standards/templates/IDENTITY_TEMPLATE.json"):
        shutil.copy(REPO / rel, framework / rel)
    monkeypatch.setattr(install, "AGENTS_DIR", framework)
    return install


def _host_link(host: Path, name: str, text: str) -> Path:
    link = host / ".claude" / "skills" / name
    link.parent.mkdir(parents=True, exist_ok=True)
    link.symlink_to(text)
    return link


def test_broken_framework_skill_link_is_removed(bridge, tmp_path: Path) -> None:
    link = _host_link(tmp_path, "seo", "../../.agents/skills/seo")
    assert bridge.install_host_claude_bridge(None) == 0
    assert not link.is_symlink()
    assert (tmp_path / ".claude" / "skills" / "alpha").is_symlink()


@pytest.mark.parametrize(("name", "text"), [
    ("mine", "../../elsewhere/mine"),
    ("seo", "../../.agents/profiles/example-project/skills/seo"),
    ("alias", "../../.agents/skills/seo"),
    ("deep", "../../.agents/skills/deep/inner"),
])
def test_other_broken_links_stay(bridge, tmp_path: Path, name: str, text: str) -> None:
    link = _host_link(tmp_path, name, text)
    bridge.install_host_claude_bridge(None)
    assert link.is_symlink()
    assert str(link.readlink()) == text


def test_working_links_and_own_directory_stay(bridge, tmp_path: Path) -> None:
    (tmp_path / "profile" / "skills" / "vite").mkdir(parents=True)
    profile = _host_link(tmp_path, "vite", "../../profile/skills/vite")
    current = _host_link(tmp_path, "alpha", "../../.agents/skills/alpha")
    own = tmp_path / ".claude" / "skills" / "my-skill"
    own.mkdir()
    bridge.install_host_claude_bridge(None)
    assert profile.is_symlink() and profile.is_dir()
    assert current.is_symlink() and current.is_dir()
    assert own.is_dir()


def test_graphify_is_not_linked_and_its_installed_link_is_removed(
        bridge, tmp_path: Path) -> None:
    link = _host_link(tmp_path, "graphify", "../../.agents/skills/graphify")
    assert link.is_dir()
    bridge.install_host_claude_bridge(None)
    assert not link.is_symlink() and not link.exists()
    assert (tmp_path / ".agents" / "skills" / "graphify").is_dir()


@pytest.mark.parametrize("text", ["../../own-graphify", "../../own-graphify-missing"])
def test_own_graphify_link_stays(bridge, tmp_path: Path, text: str) -> None:
    (tmp_path / "own-graphify").mkdir()
    link = _host_link(tmp_path, "graphify", text)
    bridge.install_host_claude_bridge(None)
    assert link.is_symlink()
    assert str(link.readlink()) == text


def test_retired_copies_are_named_and_not_deleted(bridge, tmp_path: Path, capsys) -> None:
    skills = tmp_path / ".claude" / "skills"
    for name in ("graphify", "seo", "my-skill"):
        (skills / name).mkdir(parents=True)
        (skills / name / "SKILL.md").write_text("host")
    bridge.install_host_claude_bridge(None)
    out = capsys.readouterr().out
    for name in ("graphify", "seo"):
        assert f"{skills / name} has the name" in out
    assert f"{skills / 'my-skill'} has the name" not in out
    assert all((skills / n / "SKILL.md").read_text() == "host"
               for n in ("graphify", "seo", "my-skill"))


def test_skill_cleanup_rerun_is_idempotent(bridge, tmp_path: Path, capsys) -> None:
    _host_link(tmp_path, "graphify", "../../.agents/skills/graphify")
    _host_link(tmp_path, "seo", "../../.agents/skills/seo")
    bridge.install_host_claude_bridge(None)
    skills = tmp_path / ".claude" / "skills"
    first = sorted(p.name for p in skills.iterdir())
    capsys.readouterr()
    assert bridge.install_host_claude_bridge(None) == 0
    assert sorted(p.name for p in skills.iterdir()) == first == ["alpha"]
    assert "retired skill link" not in capsys.readouterr().out


def test_unremovable_link_is_reported_and_install_completes(
        bridge, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys) -> None:
    stuck = _host_link(tmp_path, "seo", "../../.agents/skills/seo")
    other = _host_link(tmp_path, "vite", "../../.agents/skills/vite")
    real_unlink = Path.unlink

    def unlink(path: Path, *args, **kwargs) -> None:
        if path == stuck:
            raise PermissionError("denied")
        real_unlink(path, *args, **kwargs)

    monkeypatch.setattr(Path, "unlink", unlink)
    assert bridge.install_host_claude_bridge(None) == 0
    assert stuck.is_symlink()
    assert not other.is_symlink()
    assert f"Could not remove retired skill link {stuck}" in capsys.readouterr().err
    assert (tmp_path / ".claude" / "skills" / "alpha").is_symlink()


def test_skills_dir_leading_into_framework_is_not_cleaned(bridge, tmp_path: Path) -> None:
    inner = tmp_path / ".agents" / "skills" / "seo"
    inner.symlink_to("../../.agents/skills/seo")
    (tmp_path / ".claude").mkdir()
    (tmp_path / ".claude" / "skills").symlink_to("../.agents/skills")
    bridge.remove_retired_skills(tmp_path / ".claude" / "skills")
    assert inner.is_symlink()


def test_absent_skills_dir_is_a_noop(bridge, tmp_path: Path) -> None:
    bridge.remove_retired_skills(tmp_path / ".claude" / "skills")
    assert not (tmp_path / ".claude").exists()


def test_refused_install_removes_nothing(bridge, tmp_path: Path) -> None:
    link = _host_link(tmp_path, "seo", "../../.agents/skills/seo")
    (tmp_path / ".claude" / "settings.json").write_text(
        json.dumps({"sandbox": {"excludedCommands": ["host-tool"]}}))
    assert bridge.install_host_claude_bridge(None) == bridge.EXCLUSION_REFUSED
    assert link.is_symlink()


def test_retired_names_are_not_current_skills(install) -> None:
    current = {p.name for p in (REPO / "skills").iterdir() if (p / "SKILL.md").is_file()}
    assert install.RETIRED_SKILLS & current == {install.UNLINKED_SKILL}


def _leftover_skill(host: Path) -> Path:
    """Create a removed skill's directory that holds only untracked dependencies."""
    leftover = host / ".agents" / "skills" / "old-skill"
    (leftover / "node_modules").mkdir(parents=True)
    return leftover


def test_directory_without_skill_md_is_not_linked(bridge, tmp_path: Path) -> None:
    _leftover_skill(tmp_path)
    assert bridge.install_host_claude_bridge(None) == 0
    link = tmp_path / ".claude" / "skills" / "old-skill"
    assert not link.is_symlink() and not link.exists()


def test_installed_link_to_directory_without_skill_md_is_removed(
        bridge, tmp_path: Path) -> None:
    leftover = _leftover_skill(tmp_path)
    link = _host_link(tmp_path, "old-skill", "../../.agents/skills/old-skill")
    assert link.is_dir()
    assert bridge.install_host_claude_bridge(None) == 0
    assert not link.is_symlink() and not link.exists()
    assert (leftover / "node_modules").is_dir()


def test_own_link_named_like_a_leftover_stays(bridge, tmp_path: Path) -> None:
    _leftover_skill(tmp_path)
    (tmp_path / "own-skill").mkdir()
    link = _host_link(tmp_path, "old-skill", "../../own-skill")
    bridge.install_host_claude_bridge(None)
    assert link.is_symlink()
    assert str(link.readlink()) == "../../own-skill"


def test_every_current_skill_except_graphify_stays_linked(bridge, tmp_path: Path) -> None:
    framework_skills = tmp_path / ".agents" / "skills"
    shutil.rmtree(framework_skills)
    shutil.copytree(REPO / "skills", framework_skills, symlinks=True,
                    ignore=shutil.ignore_patterns("node_modules", "__pycache__"))
    expected = {p.name for p in (REPO / "skills").iterdir() if (p / "SKILL.md").is_file()}
    expected.remove("graphify")
    skills = tmp_path / ".claude" / "skills"
    for _ in range(2):
        assert bridge.install_host_claude_bridge(None) == 0
        assert {p.name for p in skills.iterdir()} == expected
