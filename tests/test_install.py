"""Tests for the transcript marker rendering of install.py (Sprint 060 N-03, ADR-0027).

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
