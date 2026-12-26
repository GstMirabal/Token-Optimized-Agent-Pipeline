"""Tests for hooks/telemetry.py: a failure of the error log is printed and never
leaves `log_error`, so it cannot change the exit code of the calling hook
(S-37, KI-062-14). Every test redirects TELEMETRY_PATH into tmp_path."""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))
from hooks import telemetry

FAILURE_MARK = "[TELEMETRY] Failed to log error"


@pytest.fixture
def log_path(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    return tmp_path / "memory" / "telemetry" / "raw_errors.json"


def test_append_creates_directory_and_file(log_path, capsys):
    telemetry.log_error("on_init", "SYNC_VIOLATION", "first")
    telemetry.log_error("on_commit", "SECRET_VIOLATION", "second")

    entries = json.loads(log_path.read_text())
    assert [(e["hook"], e["type"], e["details"]) for e in entries] == [
        ("on_init", "SYNC_VIOLATION", "first"),
        ("on_commit", "SECRET_VIOLATION", "second"),
    ]
    assert all(e["timestamp"] for e in entries)
    assert capsys.readouterr().out == ""


def test_directory_that_cannot_be_created_is_printed(log_path, capsys):
    log_path.parent.parent.write_text("a file where the directory must go")

    telemetry.log_error("hook", "TYPE", "details")

    assert FAILURE_MARK in capsys.readouterr().out


@pytest.mark.parametrize("content", ["{not json", '{"a": 1}', '"text"'])
def test_unusable_log_is_printed_and_left_unchanged(log_path, capsys, content):
    log_path.parent.mkdir(parents=True)
    log_path.write_text(content)

    telemetry.log_error("hook", "TYPE", "details")

    assert FAILURE_MARK in capsys.readouterr().out
    assert log_path.read_text() == content


def test_details_not_json_serialisable_are_printed(log_path, capsys):
    telemetry.log_error("hook", "TYPE", object())

    assert FAILURE_MARK in capsys.readouterr().out


def test_unenumerated_exception_type_is_printed(log_path, monkeypatch, capsys):
    class UnlistedError(Exception):
        pass

    def fail(*args, **kwargs):
        raise UnlistedError("boom")

    monkeypatch.setattr(telemetry.json, "dumps", fail)

    telemetry.log_error("hook", "TYPE", "details")

    assert f"{FAILURE_MARK}: boom" in capsys.readouterr().out


# --- R7-5 family: a planted link chooses no destination ---


@pytest.mark.parametrize("linked", [
    "memory", "memory/telemetry", "memory/telemetry/raw_errors.json"])
def test_a_linked_log_is_not_written_through(log_path, capsys, linked):
    outside = log_path.parents[2] / "outside"
    outside.mkdir()
    victim = outside / "raw_errors.json"
    victim.write_text('["untouched"]')
    link = log_path.parents[2] / linked
    link.parent.mkdir(parents=True, exist_ok=True)
    link.symlink_to(victim if link.name == "raw_errors.json" else outside)

    telemetry.log_error("hook", "TYPE", "details")

    assert FAILURE_MARK in capsys.readouterr().out
    assert victim.read_text() == '["untouched"]'
    assert sorted(p.name for p in outside.iterdir()) == ["raw_errors.json"]


def test_a_dangling_linked_log_creates_nothing(log_path, capsys):
    target = log_path.parents[2] / "new-file"
    log_path.parent.mkdir(parents=True)
    log_path.symlink_to(target)

    telemetry.log_error("hook", "TYPE", "details")

    assert FAILURE_MARK in capsys.readouterr().out
    assert not target.exists()
