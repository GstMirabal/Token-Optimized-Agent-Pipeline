"""Tests for scripts/verify_sandbox_cli.py; every subprocess is simulated."""

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import verify_sandbox_cli as vsc

BY_ARGV = {c.argv: c for c in (*vsc.CONTROLS, *vsc.CASES)}


class FakeRunner:
    """Answers `claude --version`, controls and cases from a table."""

    def __init__(self, overrides: dict[str, vsc.Outcome] | None = None) -> None:
        self.overrides = overrides or {}
        self.calls: list[tuple[str, ...]] = []

    def __call__(self, argv: tuple[str, ...], cwd: Path) -> vsc.Outcome:
        self.calls.append(argv)
        if argv[0] == "claude":
            return self.overrides.get("claude", vsc.Outcome(0, "2.1.323 (Claude Code)\n"))
        case = BY_ARGV[argv]
        return self.overrides.get(case.ident, vsc.Outcome(case.expected_exit, case.signature))


def test_all_match_exits_zero_and_runs_controls_first() -> None:
    runner = FakeRunner()
    code, version, lines, passed = vsc.verify(runner, Path("."))
    assert code == 0
    assert version == "2.1.323"
    assert passed == [c.ident for c in vsc.CASES]
    assert len(runner.calls) == 7
    assert [c for c in runner.calls[1:3]] == [c.argv for c in vsc.CONTROLS]
    assert not any("DIFFERS" in line for line in lines)


def test_differing_case_exits_one_and_names_it() -> None:
    runner = FakeRunner({"S-3a": vsc.Outcome(0, "")})
    code, _, lines, passed = vsc.verify(runner, Path("."))
    assert code == 1
    assert "S-3a" not in passed
    assert any(line.startswith("S-3a: DIFFERS") for line in lines)


def test_wrong_signature_is_a_difference() -> None:
    runner = FakeRunner({"S-1": vsc.Outcome(1, "FileNotFoundError: [Errno 2] No such file")})
    code, _, lines, _ = vsc.verify(runner, Path("."))
    assert code == 1
    assert any("S-1: DIFFERS" in line and "signature absent" in line for line in lines)


def test_invalid_control_exits_two_and_skips_cases() -> None:
    runner = FakeRunner({"SBX0": vsc.Outcome(1, "")})
    code, _, lines, passed = vsc.verify(runner, Path("."))
    assert code == 2
    assert passed == []
    assert "not measurable" in lines[0] and "SBX0" in lines[0]
    assert all(argv not in [c.argv for c in vsc.CASES] for argv in runner.calls)


def test_missing_claude_exits_two() -> None:
    runner = FakeRunner({"claude": vsc.Outcome(None, "")})
    code, version, lines, _ = vsc.verify(runner, Path("."))
    assert code == 2
    assert version is None
    assert "not measurable" in lines[0]
    assert len(runner.calls) == 1


def test_timeout_is_a_difference_not_a_match() -> None:
    runner = FakeRunner({"LOCAL": vsc.Outcome(None, "")})
    code, _, lines, _ = vsc.verify(runner, Path("."))
    assert code == 1
    assert any(line.startswith("LOCAL: DIFFERS (timeout") for line in lines)


def test_record_written_only_when_all_match(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    record = tmp_path / "state" / "verified.json"
    monkeypatch.setattr(vsc, "run_command", FakeRunner({"S-4a": vsc.Outcome(0, "")}))
    assert vsc.main(["--record", str(record)]) == 1
    assert not record.exists()
    monkeypatch.setattr(vsc, "run_command", FakeRunner({"SBX1": vsc.Outcome(0, "")}))
    assert vsc.main(["--record", str(record)]) == 2
    assert not record.exists()
    monkeypatch.setattr(vsc, "run_command", FakeRunner())
    assert vsc.main(["--record", str(record)]) == 0
    data = json.loads(record.read_text(encoding="utf-8"))
    assert list(data) == ["2.1.323"]
    assert data["2.1.323"]["cases"] == [c.ident for c in vsc.CASES]
    capsys.readouterr()


def test_record_merges_existing_versions(tmp_path: Path) -> None:
    record = tmp_path / "verified.json"
    record.write_text(json.dumps({"2.1.311": {"date": "2026-11-22", "cases": ["S-1"]}}), encoding="utf-8")
    vsc.write_record(record, "2.1.323", ["S-1"])
    assert sorted(json.loads(record.read_text(encoding="utf-8"))) == ["2.1.311", "2.1.323"]


def test_protected_paths_are_not_named_in_commands() -> None:
    for case in vsc.CASES:
        text = " ".join(case.argv[4:])
        assert ".env" not in text
        assert ".claude/settings.local.json" not in text
        assert "settings.local.json/" not in text


def test_output_never_prints_raw_command_output(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    secret = "~/.ssh/id_rsa SECRET-VALUE"
    monkeypatch.setattr(vsc, "run_command", FakeRunner({"S-1": vsc.Outcome(1, secret)}))
    assert vsc.main([]) == 1
    printed = capsys.readouterr().out
    assert "SECRET-VALUE" not in printed
    assert "id_rsa" not in printed


def test_run_command_returns_none_exit_when_command_missing(tmp_path: Path) -> None:
    outcome = vsc.run_command(("definitely-not-a-command-xyz",), tmp_path)
    assert outcome.exit_code is None
