"""Tests for install.py: transcript marker (Sprint 060 N-03, ADR-0027) and skill links (S-25, S-40).

Every case runs against a tmp_path root; the real home and checkout are never touched.
"""

from __future__ import annotations

import errno
import importlib
import json
import os
import re
import shlex
import shutil
import signal
import subprocess
import sys
import traceback
from datetime import datetime, timedelta, timezone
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


AUTO_REMOVED = 'Removed permissions.defaultMode "auto"'
BOTH_KEYS = {"disableAutoMode": "disable", "defaultMode": "auto"}


def _host_settings(tmp_path: Path, permissions: object) -> Path:
    dest = tmp_path / "host" / ".claude" / "settings.json"
    dest.parent.mkdir(parents=True)
    dest.write_text(json.dumps({"permissions": permissions}))
    return dest


def _merge_host(install, tmp_path: Path, dest: Path) -> dict:
    install.merge_into(tmp_path / "claude" / "settings.hooks.json", dest, dest.parent.parent)
    return json.loads(dest.read_text())["permissions"]


@pytest.mark.parametrize("disabled", ["disable", "enable", False, None],
                         ids=["disable", "enable", "false", "null"])
def test_merge_into_removes_auto_held_with_disable_auto_mode(
    install, tmp_path: Path, capsys: pytest.CaptureFixture[str], disabled: object
) -> None:
    dest = _host_settings(tmp_path, {**BOTH_KEYS, "disableAutoMode": disabled})
    permissions = _merge_host(install, tmp_path, dest)
    assert "defaultMode" not in permissions
    assert "disableAutoMode" not in permissions
    out = capsys.readouterr().out
    assert out.count(AUTO_REMOVED) == 1
    assert str(dest) in out.split(AUTO_REMOVED)[1]


def test_nucleus_install_removes_auto_and_says_so(
    install, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    settings = tmp_path / ".claude" / "settings.json"
    settings.parent.mkdir()
    settings.write_text(json.dumps({"permissions": BOTH_KEYS}))
    install.install_nucleus_bridge()
    assert "defaultMode" not in json.loads(settings.read_text())["permissions"]
    assert capsys.readouterr().out.count(AUTO_REMOVED) == 1
    first = settings.read_text()
    install.install_nucleus_bridge()
    assert settings.read_text() == first
    assert AUTO_REMOVED not in capsys.readouterr().out


def test_nucleus_install_keeps_auto_held_alone(
    install, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    settings = tmp_path / ".claude" / "settings.json"
    settings.parent.mkdir()
    settings.write_text(json.dumps({"permissions": {"defaultMode": "auto"}}))
    install.install_nucleus_bridge()
    out = capsys.readouterr().out
    assert "Merged the nucleus settings block" in out
    assert json.loads(settings.read_text())["permissions"]["defaultMode"] == "auto"
    assert AUTO_REMOVED not in out


@pytest.mark.parametrize("permissions", [
    {"defaultMode": "auto"},
    {"disableAutoMode": "disable", "defaultMode": "plan"},
], ids=["auto-alone", "both-keys-other-mode"])
def test_merge_into_keeps_default_mode(
    install, tmp_path: Path, capsys: pytest.CaptureFixture[str], permissions: dict
) -> None:
    dest = _host_settings(tmp_path, permissions)
    merged = _merge_host(install, tmp_path, dest)
    assert merged["defaultMode"] == permissions["defaultMode"]
    assert "disableAutoMode" not in merged
    assert AUTO_REMOVED not in capsys.readouterr().out


def test_auto_removal_second_run_changes_nothing(
    install, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    dest = _host_settings(tmp_path, BOTH_KEYS)
    _merge_host(install, tmp_path, dest)
    first = dest.read_text()
    capsys.readouterr()
    _merge_host(install, tmp_path, dest)
    assert dest.read_text() == first
    assert AUTO_REMOVED not in capsys.readouterr().out


def test_auto_removal_leaves_other_permissions(install, tmp_path: Path) -> None:
    own = {"ask": ["Bash(make:*)"], "additionalDirectories": ["../x"], "mine": "auto"}
    dest = _host_settings(tmp_path, {**BOTH_KEYS, **own, "deny": ["Y"], "allow": ["Z"]})
    permissions = _merge_host(install, tmp_path, dest)
    assert {key: permissions[key] for key in own} == own
    assert permissions["deny"][0] == "Y"
    assert permissions["allow"][0] == "Z"


@pytest.mark.parametrize("shipped", [
    {"disableAutoMode": "disable"},
    {"defaultMode": "auto"},
], ids=["ships-disable", "ships-default-mode"])
def test_auto_is_kept_when_the_template_ships_either_key(
    install, tmp_path: Path, capsys: pytest.CaptureFixture[str], shipped: dict
) -> None:
    template = tmp_path / "claude" / "settings.hooks.json"
    data = json.loads(template.read_text())
    data["permissions"].update(shipped)
    template.write_text(json.dumps(data))
    dest = _host_settings(tmp_path, BOTH_KEYS)
    assert _merge_host(install, tmp_path, dest)["defaultMode"] == "auto"
    assert AUTO_REMOVED not in capsys.readouterr().out


@pytest.mark.parametrize("parent", [None, "disableAutoMode", ["disableAutoMode"], 1],
                         ids=["null", "string", "list", "number"])
def test_malformed_permissions_parent_does_not_raise(install, parent: object) -> None:
    dest = {"permissions": parent}
    assert install.prune_retired_keys(dest, {"permissions": {}}) is False
    assert dest == {"permissions": parent}


def test_auto_removal_is_not_announced_when_nothing_is_written(
    install, tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str]
) -> None:
    dest = _host_settings(tmp_path, BOTH_KEYS)
    monkeypatch.setattr(install, "_write_settings", lambda *args, **kwargs: False)
    _merge_host(install, tmp_path, dest)
    install._write_nucleus_settings(tmp_path, dest, {"permissions": dict(BOTH_KEYS)})
    assert AUTO_REMOVED not in capsys.readouterr().out


def test_staleness_check_of_both_keys_prints_nothing(
    install, tmp_path: Path, capsys: pytest.CaptureFixture[str],
    caplog: pytest.LogCaptureFixture
) -> None:
    install.install_nucleus_bridge()
    settings = tmp_path / ".claude" / "settings.json"
    data = json.loads(settings.read_text())
    data["permissions"].update(BOTH_KEYS)
    settings.write_text(json.dumps(data))
    bridge_state = importlib.import_module("bridge_state")
    capsys.readouterr()
    assert bridge_state.content_stale(tmp_path, "claude", nucleus=True) is True
    assert capsys.readouterr() == ("", "")
    assert not caplog.records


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
    real_delete = bridge.safe_write.delete_file

    def delete(relative: Path, root: Path) -> bool:
        if Path(root) / relative == stuck:
            raise PermissionError("denied")
        return real_delete(relative, root=root)

    monkeypatch.setattr(bridge.safe_write, "delete_file", delete)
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


# --- no write through a link at a host file (QG9-4, V2) ----------------------

HOST_FILES = ["CLAUDE.md", ".gitignore", "identity.config.json"]


def _host_writes(install, tmp_path: Path) -> None:
    """Run the three host-file steps of the Claude bridge."""
    templates = tmp_path / "docs" / "standards" / "templates"
    templates.mkdir(parents=True, exist_ok=True)
    (templates / "IDENTITY_TEMPLATE.json").write_text('{"repo_slug": ""}')
    install.add_claude_import("@.agents/agents.md")
    install.ensure_gitignore_entries()
    install.scaffold_identity_config()


@pytest.fixture()
def no_hang():
    """Fail, instead of hanging, a step that blocks on a FIFO."""
    def fail(signum, frame):
        raise AssertionError("blocked on a host file")

    previous = signal.signal(signal.SIGALRM, fail)
    signal.alarm(10)
    yield
    signal.alarm(0)
    signal.signal(signal.SIGALRM, previous)


def _plant(dest: Path, shape: str, victim: Path) -> None:
    """Put something other than a plain file at `dest`."""
    {
        "link": lambda: dest.symlink_to(victim),
        "dangling": lambda: dest.symlink_to(victim),
        "hardlink": lambda: dest.hardlink_to(victim),
        "directory": dest.mkdir,
        "fifo": lambda: os.mkfifo(dest),
    }[shape]()


@pytest.mark.usefixtures("no_hang")
@pytest.mark.parametrize("name", HOST_FILES)
@pytest.mark.parametrize("shape", ["link", "dangling", "hardlink", "fifo", "directory"])
def test_a_host_file_that_is_no_plain_file_is_not_written(
    install, tmp_path: Path, capsys: pytest.CaptureFixture[str], name: str, shape: str
) -> None:
    victim = tmp_path / "victim"
    if shape != "dangling":
        victim.write_text("original\n")
    _plant(tmp_path / name, shape, victim)

    _host_writes(install, tmp_path)

    if shape == "dangling":
        assert not victim.exists()
    else:
        assert victim.read_text() == "original\n"
    refused = [ln for ln in capsys.readouterr().out.splitlines() if "Not written" in ln]
    assert len(refused) == 1 and name in refused[0]
    others = [f for f in HOST_FILES if f != name]
    assert all((tmp_path / f).is_file() for f in others)
    if shape == "directory":
        assert list((tmp_path / name).iterdir()) == []


def test_a_link_that_already_holds_the_lines_is_left_alone(
    install, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    shared = tmp_path / "AGENTS.md"
    shared.write_text("@.agents/agents.md\n")
    (tmp_path / "CLAUDE.md").symlink_to(shared)

    install.add_claude_import("@.agents/agents.md")

    assert install.REFUSED_HOST_FILES == []
    assert capsys.readouterr().out == ""
    assert (tmp_path / "CLAUDE.md").is_symlink()


def test_an_appended_host_file_keeps_its_content_and_mode(install, tmp_path: Path) -> None:
    claude_md = tmp_path / "CLAUDE.md"
    claude_md.write_text("# mine\n")
    claude_md.chmod(0o600)

    install.add_claude_import("@.agents/agents.md")

    assert claude_md.read_text() == "# mine\n@.agents/agents.md\n"
    assert claude_md.stat().st_mode & 0o777 == 0o600


@pytest.mark.parametrize("shape", ["link", "directory"])
def test_a_refusal_keeps_the_locks_unwritten_and_exits_4(
    install, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, shape: str
) -> None:
    (tmp_path / ".git").mkdir()
    if shape == "link":
        (tmp_path / "CLAUDE.md").symlink_to(tmp_path / "created")
    else:
        (tmp_path / "CLAUDE.md").mkdir()
    monkeypatch.setattr(install.sys, "argv", ["install.py"])
    monkeypatch.setattr(install, "advise_user_sandbox", lambda: None)

    assert install.main() == 4

    assert not (tmp_path / ".bridge_claude.lock").exists()
    assert not (tmp_path / "created").exists()


def test_a_linked_lock_is_not_written_through(install, tmp_path: Path) -> None:
    victim = tmp_path / "victim"
    victim.write_text("original\n")
    (tmp_path / ".bridge_claude.lock").symlink_to(victim)

    install.write_bridge_locks("claude")

    assert victim.read_text() == "original\n"
    assert install.REFUSED_HOST_FILES == [tmp_path / ".bridge_claude.lock"]


def _tree(root: Path) -> dict[str, bytes | None]:
    """Map every entry under `root` to its content (None for a directory)."""
    return {str(p.relative_to(root)): p.read_bytes() if p.is_file() else None
            for p in root.rglob("*")}


def _assert_linked_rules_are_refused(
    install, root: Path, outside: Path, monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Run `main --target cursor` over `root` with `.cursor/rules` linked to `outside`."""
    (outside / "foreign.mdc").write_text("not ours\n")
    before = _tree(outside)
    (root / ".git").mkdir()
    (root / ".cursor").mkdir()
    (root / ".cursor" / "rules").symlink_to(outside)
    monkeypatch.setattr(install.sys, "argv", ["install.py", "--target", "cursor"])
    monkeypatch.setattr(install, "advise_user_sandbox", lambda: None)

    assert install.main() == install.HOST_FILE_REFUSED

    hooks = root / ".git" / "hooks"
    assert all((hooks / name).is_file() for name in ("commit-msg", "pre-commit", "pre-push"))
    assert list(install.AGENTS_DIR.glob(".bridge_*.lock")) == []
    refused = [ln for ln in capsys.readouterr().out.splitlines() if "Not written" in ln]
    assert len(refused) == 1 and f"{root / '.cursor' / 'rules'} " in refused[0]
    assert _tree(outside) == before


def test_host_install_refuses_a_linked_cursor_rules_directory(
    bridge, tmp_path: Path, tmp_path_factory: pytest.TempPathFactory,
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str],
) -> None:
    _assert_linked_rules_are_refused(
        bridge, tmp_path, tmp_path_factory.mktemp("outside"), monkeypatch, capsys)


def test_nucleus_install_refuses_a_linked_cursor_rules_directory(
    install, tmp_path: Path, tmp_path_factory: pytest.TempPathFactory,
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str],
) -> None:
    _assert_linked_rules_are_refused(
        install, tmp_path, tmp_path_factory.mktemp("outside"), monkeypatch, capsys)


def test_on_windows_host_files_are_still_written(
    install, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(install.safe_write, "SUPPORTED", False)
    monkeypatch.setattr(install.safe_write, "WINDOWS", True)

    _host_writes(install, tmp_path)

    assert install.REFUSED_HOST_FILES == []
    assert all((tmp_path / f).is_file() for f in HOST_FILES)


def test_reinstall_removes_the_retired_hook_of_an_event_the_template_lacks(
    bridge, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """KI-062-45: a host installed at v4.40.0 loses the retired `SubagentStop` hook."""
    def entry(command: str) -> dict:
        return {"hooks": [{"type": "command", "command": command}]}

    retired = ("if [ -f .agents/scripts/check_role_artifact.py ]; then "
               "python3 .agents/scripts/check_role_artifact.py --from-hook; fi")
    (tmp_path / ".git").mkdir()
    settings = tmp_path / ".claude" / "settings.json"
    settings.parent.mkdir()
    settings.write_text(json.dumps({"hooks": {
        "SubagentStop": [entry(retired), entry("python3 my_stop.py")],
        "Notification": [entry("python3 my_notice.py")],
    }}))
    monkeypatch.setattr(bridge.sys, "argv", ["install.py", "--target", "claude"])
    monkeypatch.setattr(bridge, "advise_user_sandbox", lambda: None)

    assert bridge.main() == 0

    first = settings.read_text()
    hooks = json.loads(first)["hooks"]
    assert hooks["SubagentStop"] == [entry("python3 my_stop.py")]
    assert hooks["Notification"] == [entry("python3 my_notice.py")]

    assert bridge.main() == 0
    assert settings.read_text() == first


# --- appending to a host file that lacks its final line break (KI-062-43) ----

GITIGNORE_HEADER = (b"\n# .agents Claude/Cursor bridge + graphify output "
                    b"(regenerated locally, never commit)\n")


@pytest.mark.parametrize(("before", "after"), [
    (None, b"@.agents/agents.md\n"),
    (b"", b"@.agents/agents.md\n"),
    (b"# mine\nlast line", b"# mine\nlast line\n@.agents/agents.md\n"),
    (b"# mine\r\n", b"# mine\r\n@.agents/agents.md\n"),
    (b"# mine\r\nlast line", b"# mine\r\nlast line\n@.agents/agents.md\n"),
    (b"# mine\r", b"# mine\r@.agents/agents.md\n"),
], ids=["absent", "empty", "no-final-break", "crlf", "crlf-no-final-break", "cr"])
def test_the_host_import_starts_on_its_own_line(
    install, tmp_path: Path, before: bytes | None, after: bytes
) -> None:
    claude_md = tmp_path / "CLAUDE.md"
    if before is not None:
        claude_md.write_bytes(before)

    install.add_claude_import("@.agents/agents.md")

    assert claude_md.read_bytes() == after
    install.add_claude_import("@.agents/agents.md")
    assert claude_md.read_bytes() == after


def test_the_nucleus_import_starts_on_its_own_line(install, tmp_path: Path) -> None:
    claude_md = tmp_path / "CLAUDE.md"
    claude_md.write_bytes(b"last line")

    assert install.install_nucleus_bridge() == 0

    assert claude_md.read_bytes() == b"last line\n@agents.md\n"
    assert install.install_nucleus_bridge() == 0
    assert claude_md.read_bytes() == b"last line\n@agents.md\n"


@pytest.mark.parametrize(("before", "joint"), [
    (b"mine", b"mine\n"),
    (b"mine\n", b"mine\n\n"),
], ids=["no-final-break", "final-break"])
def test_the_gitignore_bytes_do_not_depend_on_the_import_fix(
    install, tmp_path: Path, before: bytes, joint: bytes
) -> None:
    gitignore = tmp_path / ".gitignore"
    gitignore.write_bytes(before)
    entries = "".join(f"{entry}\n" for entry in install.GITIGNORE_ENTRIES).encode()

    install.ensure_gitignore_entries()

    assert gitignore.read_bytes() == joint + GITIGNORE_HEADER + entries
    install.ensure_gitignore_entries()
    assert gitignore.read_bytes() == joint + GITIGNORE_HEADER + entries


# --- date of the first graph-first hook registration (Sprint 066, I-06, D9) ---

GUARD_DATE = Path(".agent_state") / "graph_guard_registered.json"


def _registered_at(project: Path) -> datetime:
    """Return the stored registration date; assert that the file exists."""
    path = project / GUARD_DATE
    assert path.is_file(), "no registration date file"
    value = datetime.fromisoformat(json.loads(path.read_text())["registered_at"])
    assert value.utcoffset() == timedelta(0)
    return value


def _nucleus_guard(tmp_path: Path) -> None:
    """Install the graph-first guard copy that the nucleus fragment looks for."""
    guard = tmp_path / "graph_home" / "graph_first_guard.py"
    guard.parent.mkdir(exist_ok=True)
    guard.write_text("")


def _install_status(install, monkeypatch: pytest.MonkeyPatch) -> int:
    """Run `main` of the installer for the Claude target."""
    monkeypatch.setattr(install.sys, "argv", ["install.py"])
    monkeypatch.setattr(install, "advise_user_sandbox", lambda: None)
    return install.main()


def test_the_guard_date_names_are_fixed(bridge) -> None:
    assert getattr(bridge, "GRAPH_GUARD_DATE_PATH", None) == GUARD_DATE.as_posix()
    assert getattr(bridge, "GRAPH_GUARD_DATE_KEY", None) == "registered_at"


def test_first_registration_stores_the_date(bridge, tmp_path: Path) -> None:
    start = datetime.now(timezone.utc)

    assert bridge.install_host_claude_bridge(None) == 0

    assert start <= _registered_at(tmp_path) <= datetime.now(timezone.utc)


def test_the_host_date_file_is_not_an_untracked_change(bridge, tmp_path: Path) -> None:
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)

    bridge.install_host_claude_bridge(None)

    _registered_at(tmp_path)
    found = subprocess.run(
        ["git", "-C", str(tmp_path), "status", "--porcelain", "-uall", "--", ".agent_state"],
        capture_output=True, text=True, check=True)
    assert found.stdout == ""


def test_reinstall_keeps_the_date_bytes(bridge, tmp_path: Path) -> None:
    bridge.install_host_claude_bridge(None)
    _registered_at(tmp_path)
    first = (tmp_path / GUARD_DATE).read_bytes()

    bridge.install_host_claude_bridge(None)

    assert (tmp_path / GUARD_DATE).read_bytes() == first


def test_removed_and_reinstalled_hook_keeps_the_first_date(bridge, tmp_path: Path) -> None:
    bridge.install_host_claude_bridge(None)
    _registered_at(tmp_path)
    first = (tmp_path / GUARD_DATE).read_bytes()
    (tmp_path / ".claude" / "settings.json").write_text("{}")

    bridge.install_host_claude_bridge(None)

    assert "graph_first_guard.py" in (tmp_path / ".claude" / "settings.json").read_text()
    assert (tmp_path / GUARD_DATE).read_bytes() == first


def test_a_hook_already_registered_gets_no_date(bridge, tmp_path: Path) -> None:
    bridge.install_host_claude_bridge(None)
    (tmp_path / GUARD_DATE).unlink(missing_ok=True)

    bridge.install_host_claude_bridge(None)

    assert not (tmp_path / GUARD_DATE).exists()


def test_an_existing_date_file_is_not_touched(bridge, tmp_path: Path) -> None:
    (tmp_path / ".agent_state").mkdir()
    (tmp_path / GUARD_DATE).write_bytes(b"not json")

    assert bridge.install_host_claude_bridge(None) == 0

    assert (tmp_path / GUARD_DATE).read_bytes() == b"not json"


def test_nucleus_with_the_guard_stores_the_date_once(install, tmp_path: Path) -> None:
    _nucleus_guard(tmp_path)
    assert install.install_nucleus_bridge() == 0
    _registered_at(tmp_path)
    first = (tmp_path / GUARD_DATE).read_bytes()

    install.install_nucleus_bridge()

    assert (tmp_path / GUARD_DATE).read_bytes() == first


def test_nucleus_without_the_guard_stores_no_date(install, tmp_path: Path) -> None:
    assert install.install_nucleus_bridge() == 0

    assert not (tmp_path / GUARD_DATE).exists()


@pytest.mark.parametrize("case", ["directory", "dangling-directory", "file", "dangling-file"])
def test_a_linked_date_path_is_refused_and_the_rest_runs(
        bridge, monkeypatch: pytest.MonkeyPatch, tmp_path: Path, case: str) -> None:
    outside = tmp_path / "outside"
    if not case.startswith("dangling"):
        outside.mkdir()
        (outside / "victim").write_bytes(b"victim")
    link = tmp_path / (".agent_state" if case.endswith("directory") else GUARD_DATE)
    link.parent.mkdir(exist_ok=True)
    link.symlink_to(outside if case.endswith("directory") else outside / "victim")

    assert _install_status(bridge, monkeypatch) == bridge.HOST_FILE_REFUSED

    assert bridge.REFUSED_HOST_FILES == [link]
    assert (tmp_path / "identity.config.json").is_file()
    assert not (tmp_path / ".agents" / ".bridge_claude.lock").exists()
    names = sorted(p.name for p in outside.iterdir()) if outside.exists() else []
    assert names == ([] if case.startswith("dangling") else ["victim"])
    assert case.startswith("dangling") or (outside / "victim").read_bytes() == b"victim"


def test_a_refused_settings_file_stores_no_date(bridge, tmp_path: Path) -> None:
    (tmp_path / ".claude").mkdir()
    (tmp_path / ".claude" / "settings.json").symlink_to(tmp_path / "elsewhere.json")

    bridge.install_host_claude_bridge(None)

    assert not (tmp_path / GUARD_DATE).exists()


def test_a_denied_settings_write_stores_no_date(
        bridge, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    real = bridge.safe_write.replace_bytes

    def deny(relative: Path, data: bytes, root: Path) -> None:
        if Path(relative).name == "settings.json":
            raise PermissionError("denied")
        real(relative, data, root=root)

    monkeypatch.setattr(bridge.safe_write, "replace_bytes", deny)

    with pytest.raises(SystemExit) as exc:
        bridge.install_host_claude_bridge(None)

    assert exc.value.code == bridge.BRIDGE_WRITE_DENIED
    assert not (tmp_path / GUARD_DATE).exists()


# Runs the installer's imports, not its install, and prints what `hooks` resolved to.
IMPORT_PROBE = """
import runpy, sys
runpy.run_path(sys.argv[1], run_name="probe")
print(sys.modules["hooks.safe_write"].__file__)
"""


@pytest.mark.parametrize("regular", [True, False], ids=["regular", "namespace"])
def test_installer_imports_its_own_hooks_over_a_host_package(
    tmp_path: Path, regular: bool
) -> None:
    framework, host = tmp_path / "framework", tmp_path / "host"
    for name in ("scripts", "hooks"):
        shutil.copytree(REPO / name, framework / name,
                        ignore=shutil.ignore_patterns("__pycache__"))
    (host / "hooks").mkdir(parents=True)
    ran = tmp_path / "host_module_ran"
    body = f"import pathlib\npathlib.Path({str(ran)!r}).touch()\n"
    for name in (("__init__.py", "safe_write.py") if regular else ("safe_write.py",)):
        (host / "hooks" / name).write_text(body)

    result = subprocess.run(
        [sys.executable, "-B", "-c", IMPORT_PROBE, str(framework / "scripts" / "install.py")],
        cwd=tmp_path, env={**os.environ, "PYTHONPATH": str(host)},
        capture_output=True, text=True, check=False)

    assert result.returncode == 0, result.stdout + result.stderr
    loaded = Path(result.stdout.strip())
    assert loaded == (framework / "hooks" / "safe_write.py").resolve()
    assert not ran.exists()

# --- the date cannot be stored: the hook waits for it (Sprint 066, QG3-1) ----

HOST_HOOK = {"matcher": "Bash", "hooks": [{"type": "command", "command": "python3 mine.py"}]}

needs_permissions = pytest.mark.skipif(
    os.name == "nt" or os.geteuid() == 0, reason="permission bits do not deny here")


def _block_date(project: Path, case: str):
    """Make the date impossible to store; return the step that corrects it."""
    state = project / ".agent_state"
    if case == "denied-directory":
        state.mkdir()
        state.chmod(0o555)
        return lambda: state.chmod(0o755)
    outside = project / "outside"
    outside.mkdir()
    (outside / "victim").write_bytes(b"victim")
    link = state if case == "linked-directory" else project / GUARD_DATE
    link.parent.mkdir(exist_ok=True)
    link.symlink_to(outside if case == "linked-directory" else outside / "victim")
    return link.unlink


@pytest.mark.parametrize("nucleus", [False, True], ids=["host", "nucleus"])
@pytest.mark.parametrize("case", [
    "linked-directory", "linked-file", pytest.param("denied-directory", marks=needs_permissions)])
def test_the_hook_is_registered_only_once_its_date_is_stored(
        request: pytest.FixtureRequest, monkeypatch: pytest.MonkeyPatch, tmp_path: Path,
        case: str, nucleus: bool) -> None:
    install = request.getfixturevalue("install" if nucleus else "bridge")
    if nucleus:
        (tmp_path / ".git").mkdir()
        _nucleus_guard(tmp_path)
    settings = tmp_path / ".claude" / "settings.json"
    settings.parent.mkdir()
    settings.write_text(json.dumps({"model": "mine", "hooks": {"PreToolUse": [HOST_HOOK]}}))
    lock = install.AGENTS_DIR / ".bridge_claude.lock"
    correct = _block_date(tmp_path, case)

    try:
        assert _install_status(install, monkeypatch) == install.HOST_FILE_REFUSED

        written = json.loads(settings.read_text())
        assert "graph_first_guard.py" not in settings.read_text()
        assert written["model"] == "mine" and HOST_HOOK in written["hooks"]["PreToolUse"]
        assert "sandbox" in written
        assert len(install.REFUSED_HOST_FILES) == 1
        assert not lock.exists()
    finally:
        correct()

    assert _install_status(install, monkeypatch) == 0

    assert "graph_first_guard.py" in settings.read_text()
    assert HOST_HOOK in json.loads(settings.read_text())["hooks"]["PreToolUse"]
    _registered_at(tmp_path)
    assert lock.is_file()


def test_a_denied_nucleus_settings_write_stores_no_date(
        install, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    _nucleus_guard(tmp_path)
    real = install.safe_write.replace_bytes

    def deny(relative: Path, data: bytes, root: Path) -> None:
        if Path(relative).name == "settings.json":
            raise PermissionError("denied")
        real(relative, data, root=root)

    monkeypatch.setattr(install.safe_write, "replace_bytes", deny)

    with pytest.raises(SystemExit) as exc:
        install.install_nucleus_bridge()

    assert exc.value.code == install.BRIDGE_WRITE_DENIED
    assert not (tmp_path / GUARD_DATE).exists()

# --- the git hooks come before the steps that can fail (Sprint 066, QG3-2) ----

GIT_HOOKS = ("commit-msg", "pre-commit", "pre-push")


def _hooks_present(project: Path) -> bool:
    return all((project / ".git" / "hooks" / name).is_file() for name in GIT_HOOKS)


def _run_target(install, monkeypatch: pytest.MonkeyPatch, target: str, *extra: str) -> int:
    """Run `main` of the installer for one target."""
    monkeypatch.setattr(install.sys, "argv", ["install.py", "--target", target, *extra])
    monkeypatch.setattr(install, "advise_user_sandbox", lambda: None)
    return install.main()


def _project_of(request: pytest.FixtureRequest, project: Path, nucleus: bool):
    """Return the installer over a host or the nucleus, with a `.git` directory."""
    install = request.getfixturevalue("install" if nucleus else "bridge")
    (project / ".git").mkdir()
    return install


@needs_permissions
def test_an_unreadable_identity_file_is_left_and_the_run_succeeds(
        bridge, monkeypatch: pytest.MonkeyPatch, tmp_path: Path,
        capsys: pytest.CaptureFixture[str]) -> None:
    (tmp_path / ".git").mkdir()
    identity = tmp_path / "identity.config.json"
    identity.write_text("mine\n")
    identity.chmod(0o000)

    try:
        assert _install_status(bridge, monkeypatch) == 0
    finally:
        identity.chmod(0o600)

    assert identity.read_text() == "mine\n"
    assert _hooks_present(tmp_path)
    assert bridge.REFUSED_HOST_FILES == []
    named = [ln for ln in capsys.readouterr().out.splitlines() if "identity.config.json" in ln]
    assert len(named) == 1 and "left as it is" in named[0]


@needs_permissions
@pytest.mark.parametrize("nucleus", [False, True], ids=["host", "nucleus"])
@pytest.mark.parametrize("target", ["claude", "both"])
def test_a_denied_settings_write_leaves_the_git_hooks(
        request: pytest.FixtureRequest, monkeypatch: pytest.MonkeyPatch, tmp_path: Path,
        target: str, nucleus: bool) -> None:
    install = _project_of(request, tmp_path, nucleus)
    settings = tmp_path / ".claude" / "settings.json"
    settings.parent.mkdir()
    settings.write_text("{}")
    settings.chmod(0o444)

    try:
        with pytest.raises(SystemExit) as exc:
            _run_target(install, monkeypatch, target)
    finally:
        settings.chmod(0o644)

    assert exc.value.code == install.BRIDGE_WRITE_DENIED
    assert _hooks_present(tmp_path)


@pytest.mark.parametrize("nucleus", [False, True], ids=["host", "nucleus"])
def test_a_failing_cursor_mirror_leaves_the_git_hooks(
        request: pytest.FixtureRequest, monkeypatch: pytest.MonkeyPatch, tmp_path: Path,
        nucleus: bool) -> None:
    install = _project_of(request, tmp_path, nucleus)

    def fail(*args, **kwargs):
        raise OSError("mirror failed")

    monkeypatch.setattr(importlib.import_module("cursor_adapter"), "install_cursor_bridge", fail)

    with pytest.raises(OSError, match="mirror failed"):
        _run_target(install, monkeypatch, "cursor")

    assert _hooks_present(tmp_path)


@pytest.mark.parametrize("nucleus", [False, True], ids=["host", "nucleus"])
@pytest.mark.parametrize("target", ["claude", "cursor", "both"])
def test_each_git_hook_is_installed_once(
        request: pytest.FixtureRequest, monkeypatch: pytest.MonkeyPatch, tmp_path: Path,
        target: str, nucleus: bool) -> None:
    install = _project_of(request, tmp_path, nucleus)
    real = install._install_git_hook
    seen: list[str] = []

    def count(hooks_dir, name, *rest) -> None:
        seen.append(name)
        real(hooks_dir, name, *rest)

    monkeypatch.setattr(install, "_install_git_hook", count)
    monkeypatch.setattr(importlib.import_module("cursor_adapter"), "install_cursor_bridge",
                        lambda *args, **kwargs: [])

    assert _run_target(install, monkeypatch, target) == 0

    assert sorted(seen) == sorted(GIT_HOOKS)


def test_a_nucleus_profile_is_refused_with_no_git_hook(
        install, monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    (tmp_path / ".git").mkdir()

    assert _run_target(install, monkeypatch, "both", "--profile", "any") == 1

    assert not (tmp_path / ".git" / "hooks").exists()


@needs_permissions
@pytest.mark.parametrize("nucleus", [False, True], ids=["host", "nucleus"])
def test_a_hooks_directory_that_denies_writes_does_not_stop_the_run(
        request: pytest.FixtureRequest, monkeypatch: pytest.MonkeyPatch, tmp_path: Path,
        nucleus: bool) -> None:
    install = _project_of(request, tmp_path, nucleus)
    hooks = tmp_path / ".git" / "hooks"
    hooks.mkdir()
    hooks.chmod(0o555)

    try:
        assert _install_status(install, monkeypatch) == install.HOST_FILE_REFUSED
    finally:
        hooks.chmod(0o755)

    assert (tmp_path / ".claude" / "settings.json").is_file()
    assert sorted(p.name for p in install.REFUSED_HOST_FILES) == sorted(GIT_HOOKS)


@needs_permissions
def test_an_unreadable_git_hook_is_left_alone(
        bridge, monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    hook = tmp_path / ".git" / "hooks" / "pre-commit"
    hook.parent.mkdir(parents=True)
    hook.write_text("mine\n")
    hook.chmod(0o000)

    try:
        assert _install_status(bridge, monkeypatch) == 0
    finally:
        hook.chmod(0o755)

    assert hook.read_text() == "mine\n"
    assert (tmp_path / ".claude" / "settings.json").is_file()

# --- a denied bridge link names its path (Sprint 066, QG4-1) ------------------

def _bridge_sources(framework: Path) -> None:
    """Give the framework checkout one agent and one command beside skill `alpha`."""
    (framework / "agents" / "one.md").write_text("agent")
    (framework / "commands" / "go.md").write_text("command")


def _run_as_process(install, monkeypatch: pytest.MonkeyPatch,
                    capsys: pytest.CaptureFixture[str]) -> tuple[int, str]:
    """Run the installer as the boot sees it, with no source line in a traceback.

    Returns:
        tuple[int, str]: Exit code, and stdout plus stderr; an uncaught OSError
            is rendered as its last traceback line only, with exit 1.
    """
    crash = ""
    try:
        code = _install_status(install, monkeypatch)
    except SystemExit as exc:
        code = exc.code
    except OSError as exc:
        code, crash = 1, "".join(traceback.format_exception_only(exc))
    printed = capsys.readouterr()
    return code, printed.out + printed.err + crash


def _boot_of(monkeypatch: pytest.MonkeyPatch, tmp_path: Path, result: tuple[int, str]) -> int:
    """Return the boot exit code for one installer result."""
    boot = importlib.import_module("session_start")
    monkeypatch.setattr(boot, "_run_bridge_install", lambda root, target: result)
    return boot._install_broken_mirror(tmp_path, "claude")[0]


def _refuse_links(*args, **kwargs) -> None:
    """Stand for a platform that denies symlink creation without a privilege."""
    raise OSError(errno.EINVAL, "symbolic link privilege not held")


# Directory below the host that is denied, the mode it gets, and the first
# bridge entry that the run then cannot write.
DENIED_LINKS = {
    "agents": (".claude/agents", 0o555, ".claude/agents/one.md"),
    "commands": (".claude/commands/agents", 0o555, ".claude/commands/agents/go.md"),
    "commands-closed": (".claude/commands/agents", 0o000, ".claude/commands/agents/go.md"),
    "skills": (".claude/skills", 0o555, ".claude/skills/alpha"),
    "no-subdirectory": (".claude", 0o555, ".claude/agents/one.md"),
}


@needs_permissions
@pytest.mark.parametrize("links", [True, False], ids=["symlinks", "copy-only"])
@pytest.mark.parametrize("case", list(DENIED_LINKS))
def test_a_denied_bridge_link_names_its_path_and_the_boot_goes_on(
        bridge, monkeypatch: pytest.MonkeyPatch, tmp_path: Path,
        capsys: pytest.CaptureFixture[str], case: str, links: bool) -> None:
    directory, mode, entry = DENIED_LINKS[case]
    _bridge_sources(bridge.AGENTS_DIR)
    denied = tmp_path / directory
    denied.mkdir(parents=True)
    if not links:
        monkeypatch.setattr(bridge.safe_write, "make_link", _refuse_links)
    denied.chmod(mode)

    try:
        code, output = _run_as_process(bridge, monkeypatch, capsys)
    finally:
        denied.chmod(0o755)

    assert _boot_of(monkeypatch, tmp_path, (code, output)) == 0, output
    assert code == bridge.BRIDGE_WRITE_DENIED
    assert f"PermissionError: cannot write {entry} " in output
    assert not (bridge.AGENTS_DIR / ".bridge_claude.lock").exists()


def test_without_symlink_support_the_bridge_is_copied(
        bridge, monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    _bridge_sources(bridge.AGENTS_DIR)
    monkeypatch.setattr(bridge.safe_write, "make_link", _refuse_links)

    assert bridge.install_host_claude_bridge(None) == 0

    assert (tmp_path / ".claude" / "commands" / "agents" / "go.md").read_text() == "command"
    assert (tmp_path / ".claude" / "skills" / "alpha" / "SKILL.md").read_text() == "framework"


def _skill_with_a_subdirectory(framework: Path) -> None:
    """Add the sources of `_bridge_sources` and a subdirectory to skill `alpha`."""
    _bridge_sources(framework)
    nested = framework / "skills" / "alpha" / "scripts"
    nested.mkdir()
    (nested / "first.py").write_text("first")
    (nested / "second.py").write_text("second")


@needs_permissions
@pytest.mark.parametrize(("source", "locked_mode", "entry"), [
    ("agents/one.md", 0o000, "agents/one.md"),
    ("skills/alpha/SKILL.md", 0o000, "skills/alpha"),
    ("skills/alpha", 0o300, "skills/alpha"),  # SKILL.md is found, the directory is not listed
    ("skills/alpha/scripts/second.py", 0o000, "skills/alpha"),
    ("skills/alpha/scripts", 0o000, "skills/alpha"),
])
def test_an_unreadable_copy_source_is_named_and_the_destination_is_not_blamed(
        bridge, monkeypatch: pytest.MonkeyPatch, tmp_path: Path,
        capsys: pytest.CaptureFixture[str], source: str, locked_mode: int, entry: str) -> None:
    """Nothing of the entry is left, so the run after the correction copies all of it."""
    _skill_with_a_subdirectory(bridge.AGENTS_DIR)
    monkeypatch.setattr(bridge.safe_write, "make_link", _refuse_links)
    locked = bridge.AGENTS_DIR / source
    mode = locked.stat().st_mode & 0o777
    locked.chmod(locked_mode)
    copy = tmp_path / ".claude" / entry
    lock = bridge.AGENTS_DIR / ".bridge_claude.lock"

    try:
        code, output = _run_as_process(bridge, monkeypatch, capsys)
    finally:
        locked.chmod(mode)

    assert code == bridge.HOST_FILE_REFUSED, output
    assert f"its source {locked} cannot be read (permission denied)" in output
    assert "Correct the permissions of the source and run the installer again." in output
    assert "cannot write" not in output
    assert (tmp_path / ".claude" / "settings.json").is_file()
    assert not os.path.lexists(copy)
    assert not lock.exists()

    bridge.REFUSED_HOST_FILES.clear()  # the second run is a new process
    code, output = _run_as_process(bridge, monkeypatch, capsys)

    assert code == 0, output
    assert lock.is_file()
    original = bridge.AGENTS_DIR / entry
    if original.is_dir():
        assert _tree(copy) == _tree(original)
    else:
        assert copy.read_bytes() == original.read_bytes()


def test_a_link_inside_a_copy_source_is_copied_as_its_target(
        bridge, monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """`skills/django-expert-3rd/SKILL.md` of this repository is such a link to a file."""
    skill = bridge.AGENTS_DIR / "skills" / "alpha"
    (skill / "skills").mkdir()
    (skill / "skills" / "SKILL.md").write_text("linked text")
    (skill / "SKILL.md").unlink()
    (skill / "SKILL.md").symlink_to("skills/SKILL.md")
    (skill / "also").symlink_to("skills", target_is_directory=True)
    monkeypatch.setattr(bridge.safe_write, "make_link", _refuse_links)

    assert bridge.install_host_claude_bridge(None) == 0

    copy = tmp_path / ".claude" / "skills" / "alpha"
    for rel in ("SKILL.md", "also", "also/SKILL.md"):
        assert not (copy / rel).is_symlink()
    assert (copy / "SKILL.md").read_text() == "linked text"
    assert (copy / "also" / "SKILL.md").read_text() == "linked text"


def test_a_fifo_in_a_copy_source_is_not_opened_and_leaves_no_partial_copy(
        bridge, monkeypatch: pytest.MonkeyPatch, tmp_path: Path, no_hang) -> None:
    _skill_with_a_subdirectory(bridge.AGENTS_DIR)
    os.mkfifo(bridge.AGENTS_DIR / "skills" / "alpha" / "scripts" / "third")
    monkeypatch.setattr(bridge.safe_write, "make_link", _refuse_links)

    with pytest.raises(OSError, match="not a regular file"):
        bridge.install_host_claude_bridge(None)

    assert not os.path.lexists(tmp_path / ".claude" / "skills" / "alpha")

# --- behaviors the gate found with no test (Sprint 066, QG4-4) ----------------

@pytest.mark.parametrize("kind", ["agents", "skills"])
def test_a_profile_link_is_not_created_through_a_linked_claude_directory(
        bridge, tmp_path: Path, kind: str) -> None:
    profile = tmp_path / "profile"
    if kind == "agents":
        (profile / "agents").mkdir(parents=True)
        (profile / "agents" / "extra.md").write_text("profile agent")
    else:
        (profile / "skills" / "extra").mkdir(parents=True)
    outside = tmp_path / "outside"
    outside.mkdir()
    (tmp_path / ".claude").symlink_to(outside)

    bridge.install_profile_from_dir(profile)

    assert list(outside.iterdir()) == []
    assert bridge.REFUSED_HOST_FILES == [tmp_path / ".claude"]


def test_the_host_git_hooks_are_installed_before_the_bridge_links(
        bridge, monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    (tmp_path / ".git").mkdir()

    def fail(*args, **kwargs) -> None:
        raise OSError("link failed")

    monkeypatch.setattr(bridge, "link_one", fail)

    with pytest.raises(OSError, match="link failed"):
        bridge.install_host_claude_bridge(None)

    assert _hooks_present(tmp_path)


def test_a_failed_settings_write_keeps_an_older_registration_date(
        bridge, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    older = b'{"registered_at": "2026-01-01T00:00:00+00:00"}\n'
    (tmp_path / ".agent_state").mkdir()
    (tmp_path / GUARD_DATE).write_bytes(older)
    real = bridge.safe_write.replace_bytes

    def deny(relative: Path, data: bytes, root: Path) -> None:
        if Path(relative).name == "settings.json":
            raise PermissionError("denied")
        real(relative, data, root=root)

    monkeypatch.setattr(bridge.safe_write, "replace_bytes", deny)

    with pytest.raises(SystemExit):
        bridge.install_host_claude_bridge(None)

    assert (tmp_path / GUARD_DATE).read_bytes() == older


@needs_permissions
def test_an_unreadable_date_file_is_recorded_and_the_run_goes_on(
        bridge, monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    date = tmp_path / GUARD_DATE
    date.parent.mkdir()
    date.write_text("{}")
    date.chmod(0o000)

    try:
        assert _install_status(bridge, monkeypatch) == bridge.HOST_FILE_REFUSED
    finally:
        date.chmod(0o600)

    assert bridge.REFUSED_HOST_FILES == [date]
    settings = (tmp_path / ".claude" / "settings.json").read_text()
    assert "graph_first_guard.py" not in settings
    assert (tmp_path / "identity.config.json").is_file()
    assert date.read_text() == "{}"


# --- the exit 3 line repeats the options of the denied run (QG6-1, T3-2) -------

PROPOSED = re.compile(r"Run `(.+)` outside the sandbox\.")
AWKWARD_NAME = "team profile $HOME;(x) 'q'"


def _throwaway_host(tmp_path: Path) -> Path:
    """Build a host whose `.agents` is a copy of this framework with a `.git` file."""
    host = tmp_path / "host"
    framework = host / ".agents"
    for name in ("scripts", "hooks", "claude", "commands", "agents", "rules", "config",
                 "docs/standards/templates"):
        shutil.copytree(REPO / name, framework / name,
                        ignore=shutil.ignore_patterns("__pycache__", ".env*"))
    (framework / "skills").mkdir()
    subprocess.run(["git", "init", "-q", str(host)], check=True)
    subprocess.run(["git", "init", "-q", "--separate-git-dir", str(tmp_path / "gitdir"),
                    str(framework)], check=True)
    assert (framework / ".git").is_file()
    return host


def _run_installer(host: Path, command: str) -> subprocess.CompletedProcess:
    """Run one command line in a shell at the host root, with a throwaway home."""
    home = host.parent / "home"
    home.mkdir(exist_ok=True)
    env = {**os.environ, "HOME": str(home), "AGENTS_GRAPH_HOME": str(home / "graph"),
           "PATH": f"{Path(sys.executable).parent}{os.pathsep}{os.environ['PATH']}",
           "PYTHONDONTWRITEBYTECODE": "1"}
    return subprocess.run(command, shell=True, cwd=host, env=env, capture_output=True,
                          text=True, check=False)


@needs_permissions
@pytest.mark.parametrize(("target", "option", "form"), [
    ("claude", "--profile-path", "relative"),
    ("claude", "--profile-path", "absolute"),
    ("claude", "--profile", "name"),
    ("both", "--profile-path", "relative"),
    ("both", None, None),
])
def test_the_command_proposed_on_exit_3_repeats_the_denied_run(
        tmp_path: Path, target: str, option: str | None, form: str | None) -> None:
    host = _throwaway_host(tmp_path)
    parent = {"relative": host, "absolute": tmp_path, "name": host / ".agents" / "profiles",
              None: tmp_path}[form]
    profile = parent / AWKWARD_NAME
    (profile / "agents").mkdir(parents=True)
    (profile / "agents" / "extra.md").write_text("---\nname: extra\ndescription: x\n---\nbody\n")
    value = {"relative": AWKWARD_NAME, "absolute": str(profile), "name": AWKWARD_NAME,
             None: None}[form]
    options = ["--target", target, *([option, value] if option else [])]
    settings = host / ".claude" / "settings.json"
    settings.parent.mkdir()
    settings.write_text("{}")
    settings.chmod(0o444)

    try:
        first = _run_installer(
            host, shlex.join(["python3", ".agents/scripts/install.py", *options]))
    finally:
        settings.chmod(0o644)

    assert first.returncode == 3, first.stdout + first.stderr
    proposed = PROPOSED.search(first.stderr).group(1)
    assert not (host / ".claude" / "agents" / "extra.md").exists()

    second = _run_installer(host, proposed)

    assert second.returncode == 0, proposed + second.stdout + second.stderr
    installed = host / ".claude" / "agents" / "extra.md"
    assert installed.is_file() == (option is not None), proposed
    assert (host / ".cursor").is_dir() == (target == "both"), proposed


@needs_permissions
@pytest.mark.parametrize("nucleus", [False, True], ids=["host", "nucleus"])
@pytest.mark.parametrize("target", ["claude", "both"])
def test_the_command_proposed_on_exit_3_names_the_target_of_the_run(
        request: pytest.FixtureRequest, monkeypatch: pytest.MonkeyPatch, tmp_path: Path,
        capsys: pytest.CaptureFixture[str], target: str, nucleus: bool) -> None:
    install = _project_of(request, tmp_path, nucleus)
    monkeypatch.setattr(install, "is_nucleus", lambda: nucleus)
    settings = tmp_path / ".claude" / "settings.json"
    settings.parent.mkdir()
    settings.write_text("{}")
    settings.chmod(0o444)

    try:
        with pytest.raises(SystemExit):
            _run_target(install, monkeypatch, target)
    finally:
        settings.chmod(0o644)

    prefix = "" if nucleus else ".agents/"
    assert PROPOSED.search(capsys.readouterr().err).group(1) == (
        f"python3 {prefix}scripts/install.py --target {target}")


# --- the exit 2 refusal repeats the options of the refused run (QG6-3, KI-066-26)

REFUSAL_PROPOSED = re.compile(r"then re-run `(.+)`\. Nothing was written\.")


@pytest.mark.parametrize(("target", "option", "form"), [
    ("claude", "--profile-path", "relative"),
    ("claude", "--profile-path", "absolute"),
    ("claude", "--profile", "name"),
    ("both", "--profile-path", "relative"),
    ("both", None, None),
    ("claude", None, None),
])
def test_the_command_proposed_on_exit_2_repeats_the_refused_run(
        tmp_path: Path, target: str, option: str | None, form: str | None) -> None:
    host = _throwaway_host(tmp_path)
    parent = {"relative": host, "absolute": tmp_path, "name": host / ".agents" / "profiles",
              None: tmp_path}[form]
    profile = parent / AWKWARD_NAME
    (profile / "agents").mkdir(parents=True)
    (profile / "agents" / "extra.md").write_text("---\nname: extra\ndescription: x\n---\nbody\n")
    value = {"relative": AWKWARD_NAME, "absolute": str(profile), "name": AWKWARD_NAME,
             None: None}[form]
    options = ["--target", target, *([option, value] if option else [])]
    local = host / ".claude" / "settings.local.json"
    local.parent.mkdir()
    local.write_text(json.dumps({"sandbox": {"excludedCommands": ["gh *"]}}))

    first = _run_installer(
        host, shlex.join(["python3", ".agents/scripts/install.py", *options]))

    assert first.returncode == 2, first.stdout + first.stderr
    proposed = REFUSAL_PROPOSED.search(first.stderr).group(1)
    assert not (host / ".claude" / "agents").exists()
    local.unlink()

    second = _run_installer(host, proposed)

    assert second.returncode == 0, proposed + second.stdout + second.stderr
    installed = host / ".claude" / "agents" / "extra.md"
    assert installed.is_file() == (option is not None), proposed
    assert (host / ".cursor").is_dir() == (target == "both"), proposed
    if option is None and target == "claude":
        assert proposed == "python3 .agents/scripts/install.py --target claude"
