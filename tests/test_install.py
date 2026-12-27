"""Tests for install.py: transcript marker (Sprint 060 N-03, ADR-0027) and skill links (S-25, S-40).

Every case runs against a tmp_path root; the real home and checkout are never touched.
"""

from __future__ import annotations

import importlib
import json
import os
import shutil
import signal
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
    if shape in ("hardlink", "fifo") and name == "identity.config.json":
        pytest.skip("an existing identity.config.json is never written")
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
    if name == "identity.config.json" and shape in ("link", "directory"):
        assert refused == []  # an existing identity file is never written
    else:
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
