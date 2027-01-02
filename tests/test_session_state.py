"""Tests for scripts/session_state.py.

First dedicated test file for this module (Sprint 050 `U6`): `grep -rln
'session_state' tests/` previously found three files that import it as a
fixture dependency for other mechanisms, none exercising it directly. This
file adds direct coverage, and pairs it with `set-topology` (Sprint 050
`D7`) — the writer that replaces the hand-edited `topology_version` defect.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
import session_state as ss

# --- fixtures ------------------------------------------------------------

@pytest.fixture
def repo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A cwd with `docs/` present, matching the `ACTIVE_STATE`/`CHANGELOG`
    module constants, which are both relative paths resolved against cwd."""
    (tmp_path / "docs").mkdir()
    monkeypatch.chdir(tmp_path)
    return tmp_path


@pytest.fixture(autouse=True)
def nucleus_mode(monkeypatch: pytest.MonkeyPatch) -> None:
    """Pin the mode to the nucleus: operator hints are mode-aware (D11), so
    assertions on their text must not depend on where the suite runs."""
    monkeypatch.setattr(ss, "is_nucleus", lambda: True, raising=False)


MULTI_SECTION_CHANGELOG = """# Changelog

## [Unreleased]

### Added
- something not yet released

## [4.32.0] - 2026-09-20

### Fixed
- newest sealed release

## [4.31.0] - 2026-09-18

### Fixed
- older sealed release

## [4.30.0] - 2026-09-15

### Fixed
- oldest sealed release
"""


def _write_changelog(root: Path, body: str) -> None:
    (root / "CHANGELOG.md").write_text(body, encoding="utf-8")


def _write_anchor(root: Path, extra: dict | None = None) -> None:
    state = {
        "active_layer": "core",
        "session_id": "keep-me",
        "topology_version": "4.31.0-049-closed",
        "current_sprint": {"id": 50, "status": "IN_PROGRESS"},
    }
    if extra:
        state.update(extra)
    (root / "docs" / "active_state.json").write_text(json.dumps(state), encoding="utf-8")


# --- the anchor is never followed (QG9-1, V4) --------------------------------

SCRIPT = SCRIPTS / "session_state.py"
PLANTED = '{"session_id": "S1", "current_sprint": {"id": 50, "status": "OPEN"}}'
COMMANDS = [
    ["claim", "--session-id", "S2"],
    ["release"],
    ["suspend"],
    ["block", "--reason", "x"],
    ["require-released"],
    ["refresh-baseline", "--sha", "HEAD"],
    ["open-sprint", "--id", "51"],
]


def _project(tmp_path: Path, shape: str) -> tuple[Path, Path]:
    """A git project whose anchor is `shape`, and the file the shape names."""
    project = tmp_path / "project"
    (project / "docs").mkdir(parents=True)
    git = ["git", "-C", str(project), "-c", "user.name=t", "-c", "user.email=t@example.com",
           "-c", "commit.gpgsign=false", "-c", "core.hooksPath=/dev/null"]
    subprocess.run([*git, "init", "-q"], check=True)
    subprocess.run([*git, "commit", "-qm", "x", "--allow-empty"], check=True)
    hidden = tmp_path / "hidden.json"
    hidden.write_text(PLANTED)
    anchor = project / "docs" / "active_state.json"
    plant = {
        "link": lambda: anchor.symlink_to(hidden),
        "dangling": lambda: anchor.symlink_to(tmp_path / "created.json"),
        "hardlink": lambda: anchor.hardlink_to(hidden),
        "fifo": lambda: os.mkfifo(anchor),
        "directory": anchor.mkdir,
    }
    plant[shape]()
    return project, hidden


def _cli(project: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run([sys.executable, "-B", str(SCRIPT), *args], cwd=project,
                          capture_output=True, text=True, check=False, timeout=10)


@pytest.mark.parametrize("shape", ["link", "dangling", "hardlink", "fifo", "directory"])
@pytest.mark.parametrize("command", COMMANDS, ids=lambda c: c[0])
def test_a_refused_anchor_stops_the_command(
    tmp_path: Path, command: list[str], shape: str
) -> None:
    project, hidden = _project(tmp_path, shape)

    result = _cli(project, *command)

    assert result.returncode == 2, result.stdout + result.stderr
    assert result.stdout == ""
    assert "Session anchor refused" in result.stderr
    assert hidden.read_text() == PLANTED
    assert not (tmp_path / "created.json").exists()
    assert not (project / ".agent_state").exists()


@pytest.mark.parametrize("shape", ["link", "fifo", "directory"])
def test_session_end_warns_about_a_refused_anchor_without_blocking(
    tmp_path: Path, shape: str
) -> None:
    project, hidden = _project(tmp_path, shape)

    result = _cli(project, "suspend", "--hook-session-id=S1")

    assert result.returncode == 1, result.stdout + result.stderr
    assert "Session anchor refused" in result.stderr
    assert hidden.read_text() == PLANTED


def test_a_saved_anchor_keeps_its_permission_bits(repo: Path) -> None:
    _write_anchor(repo)
    anchor = repo / "docs" / "active_state.json"
    anchor.chmod(0o600)

    ss.save_state(ss.load_state())

    assert anchor.stat().st_mode & 0o777 == 0o600


def test_on_windows_the_anchor_is_still_saved_and_loaded(
    repo: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(ss.safe_write, "SUPPORTED", False)
    monkeypatch.setattr(ss.safe_write, "WINDOWS", True)

    ss.save_state({"session_id": "w"})

    assert ss.load_state() == {"session_id": "w"}
    assert (repo / ".agent_state" / "mirror.json").is_file()


def test_the_platform_probe_stamp_skips_a_refused_anchor(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    import session_probe

    project, hidden = _project(tmp_path, "link")
    monkeypatch.chdir(project)

    session_probe.stamp_last_platform_probe()

    assert "stamp skipped" in capsys.readouterr().err
    assert hidden.read_text() == PLANTED


# --- newest_sealed_version -------------------------------------------------

def test_newest_sealed_version_skips_unreleased_and_older_sections():
    version = ss.newest_sealed_version(MULTI_SECTION_CHANGELOG)
    assert version == "4.32.0"


def test_newest_sealed_version_none_when_only_unreleased_exists():
    body = "# Changelog\n\n## [Unreleased]\n\n### Added\n- pending\n"
    assert ss.newest_sealed_version(body) is None


# --- set-topology: format and derivation -----------------------------------

def test_set_topology_derives_expected_format(repo: Path):
    _write_changelog(repo, MULTI_SECTION_CHANGELOG)
    _write_anchor(repo)

    assert ss.set_topology() == 0

    state = json.loads((repo / "docs" / "active_state.json").read_text())
    assert state["topology_version"] == "4.32.0-050-in_progress"


def test_set_topology_lowercases_status(repo: Path):
    _write_changelog(repo, MULTI_SECTION_CHANGELOG)
    _write_anchor(repo, {"current_sprint": {"id": 50, "status": "CLOSED_SUCCESSFULLY"}})

    assert ss.set_topology() == 0

    state = json.loads((repo / "docs" / "active_state.json").read_text())
    assert state["topology_version"] == "4.32.0-050-closed_successfully"


def test_set_topology_zero_pads_sprint_id(repo: Path):
    _write_changelog(repo, MULTI_SECTION_CHANGELOG)
    _write_anchor(repo, {"current_sprint": {"id": 7, "status": "IN_PROGRESS"}})

    assert ss.set_topology() == 0

    state = json.loads((repo / "docs" / "active_state.json").read_text())
    assert state["topology_version"] == "4.32.0-007-in_progress"


DIFFERENT_VERSION_CHANGELOG = """# Changelog

## [Unreleased]

### Added
- something not yet released

## [7.1.4] - 2027-01-05

### Fixed
- newest sealed release, deliberately not 4.32.0

## [7.1.3] - 2026-12-20

### Fixed
- older sealed release
"""


def test_set_topology_writes_the_derived_version_not_a_fixed_one(repo: Path):
    """Every other fixture's newest sealed section is `4.32.0`, so a mutant
    that hardcodes that literal instead of using `newest_sealed_version`'s
    result passes them all undetected. This fixture's newest sealed section
    is `7.1.4` — distinguishing "derived" from "hardcoded to 4.32.0"."""
    _write_changelog(repo, DIFFERENT_VERSION_CHANGELOG)
    _write_anchor(repo, {"current_sprint": {"id": 12, "status": "IN_PROGRESS"}})

    assert ss.set_topology() == 0

    state = json.loads((repo / "docs" / "active_state.json").read_text())
    assert state["topology_version"] == "7.1.4-012-in_progress"


# --- set-topology: write-back preserves the rest of the anchor -------------

def test_set_topology_does_not_disturb_other_fields(repo: Path):
    _write_changelog(repo, MULTI_SECTION_CHANGELOG)
    _write_anchor(repo)

    assert ss.set_topology() == 0

    state = json.loads((repo / "docs" / "active_state.json").read_text())
    assert state["active_layer"] == "core"
    assert state["session_id"] == "keep-me"
    assert state["current_sprint"] == {"id": 50, "status": "IN_PROGRESS"}


def test_set_topology_corrects_the_known_stale_value(repo: Path):
    """Reproduces the live defect this unit fixes: `4.31.0-049-closed` is
    exactly one sprint and one CHANGELOG release behind."""
    _write_changelog(repo, MULTI_SECTION_CHANGELOG)
    _write_anchor(repo)
    before = json.loads((repo / "docs" / "active_state.json").read_text())["topology_version"]
    assert before == "4.31.0-049-closed"

    assert ss.set_topology() == 0

    after = json.loads((repo / "docs" / "active_state.json").read_text())["topology_version"]
    assert after != before
    assert after == "4.32.0-050-in_progress"


# --- set-topology: exit codes -----------------------------------------------

def test_set_topology_exits_0_and_prints_the_value(repo: Path, capsys: pytest.CaptureFixture):
    _write_changelog(repo, MULTI_SECTION_CHANGELOG)
    _write_anchor(repo)

    assert ss.set_topology() == 0

    out = capsys.readouterr().out
    assert "4.32.0-050-in_progress" in out


def test_set_topology_refuses_without_a_changelog(repo: Path, capsys: pytest.CaptureFixture):
    _write_anchor(repo)

    assert ss.set_topology() == 2
    assert "CHANGELOG.md" in capsys.readouterr().err


def test_set_topology_refuses_without_a_sealed_section(repo: Path, capsys: pytest.CaptureFixture):
    _write_changelog(repo, "# Changelog\n\n## [Unreleased]\n\n### Added\n- pending\n")
    _write_anchor(repo)

    assert ss.set_topology() == 2
    assert "sealed" in capsys.readouterr().err


def test_set_topology_refuses_without_current_sprint(repo: Path, capsys: pytest.CaptureFixture):
    _write_changelog(repo, MULTI_SECTION_CHANGELOG)
    _write_anchor(repo, {"current_sprint": {}})

    assert ss.set_topology() == 2
    assert "current_sprint" in capsys.readouterr().err


# --- claim: entry-point-aware refusal message (S052-2) ---------------------

def _write_locked_anchor(root: Path) -> None:
    """An anchor already IN_PROGRESS under a different session, so a
    same-process `claim()` call is refused (the collision this guard
    exists to prevent)."""
    state = {
        "session_id": "other-session",
        "status": ss.IN_PROGRESS,
        "current_sprint": {"id": 52, "status": "IN_PROGRESS"},
    }
    (root / "docs" / "active_state.json").write_text(json.dumps(state), encoding="utf-8")


def test_retry_hint_for_boot_entry_point():
    assert ss.retry_hint("boot") == "python3 scripts/session_start.py --boot --takeover"


def test_retry_hint_for_boot_entry_point_in_host_mode(monkeypatch: pytest.MonkeyPatch):
    """At a host root `scripts/session_start.py` does not resolve (D11)."""
    monkeypatch.setattr(ss, "is_nucleus", lambda: False)

    assert ss.retry_hint("boot") == "python3 .agents/scripts/session_start.py --boot --takeover"


def test_retry_hint_for_claim_entry_point_in_host_mode(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setattr(ss, "is_nucleus", lambda: False)

    assert ss.retry_hint("claim") == "python3 .agents/scripts/session_state.py claim --takeover"


def test_open_sprint_refusal_names_release_with_host_path_in_host_mode(
    repo: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture
):
    monkeypatch.setattr(ss, "is_nucleus", lambda: False)
    _write_anchor(repo, {"current_sprint": {"id": 51, "status": "OPEN"}})

    assert ss.open_sprint(52) == 2

    assert "`python3 .agents/scripts/session_state.py release`" in capsys.readouterr().err


def test_retry_hint_for_claim_entry_point():
    assert ss.retry_hint("claim") == "python3 scripts/session_state.py claim --takeover"


def test_retry_hint_defaults_to_claim_wording_for_unknown_values():
    assert ss.retry_hint("anything-else") == "python3 scripts/session_state.py claim --takeover"


def test_claim_refusal_names_boot_invocation_when_entry_point_is_boot(
    repo: Path, capsys: pytest.CaptureFixture
):
    _write_locked_anchor(repo)

    rc = ss.claim("me", False, "terminal", entry_point="boot")

    assert rc == 2
    err = capsys.readouterr().err
    assert "python3 scripts/session_start.py --boot --takeover" in err
    assert "session_state.py claim --takeover" not in err


def test_claim_refusal_names_claim_invocation_by_default(
    repo: Path, capsys: pytest.CaptureFixture
):
    _write_locked_anchor(repo)

    rc = ss.claim("me", False, "terminal")

    assert rc == 2
    err = capsys.readouterr().err
    assert "python3 scripts/session_state.py claim --takeover" in err
    assert "session_start.py --boot" not in err


def test_claim_refusal_names_claim_invocation_when_entry_point_is_claim(
    repo: Path, capsys: pytest.CaptureFixture
):
    _write_locked_anchor(repo)

    rc = ss.claim("me", False, "terminal", entry_point="claim")

    assert rc == 2
    err = capsys.readouterr().err
    assert "python3 scripts/session_state.py claim --takeover" in err


def test_claim_succeeds_with_takeover_regardless_of_entry_point(repo: Path):
    _write_locked_anchor(repo)

    rc = ss.claim("me", True, "terminal", entry_point="boot")

    assert rc == 0
    state = json.loads((repo / "docs" / "active_state.json").read_text())
    assert state["session_id"] == "me"
    assert state["status"] == ss.IN_PROGRESS


def test_main_claim_passes_entry_point_boot_into_refusal_message(
    repo: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture
):
    _write_locked_anchor(repo)
    monkeypatch.setattr(
        sys, "argv",
        ["session_state.py", "claim", "--session-id", "me", "--entry-point", "boot"],
    )

    assert ss.main() == 2
    assert "session_start.py --boot --takeover" in capsys.readouterr().err


def test_main_claim_defaults_entry_point_to_claim(
    repo: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture
):
    _write_locked_anchor(repo)
    monkeypatch.setattr(
        sys, "argv", ["session_state.py", "claim", "--session-id", "me"],
    )

    assert ss.main() == 2
    assert "session_state.py claim --takeover" in capsys.readouterr().err


# --- open-sprint (S052-4) ---------------------------------------------------

def test_open_sprint_writes_id_and_status_preserving_siblings(repo: Path):
    _write_anchor(repo, {
        "current_sprint": {"id": 51, "status": "CLOSED_SUCCESSFULLY",
                            "layer": "core", "app": "pipeline", "last_audit_sprint": 49},
    })

    assert ss.open_sprint(52) == 0

    state = json.loads((repo / "docs" / "active_state.json").read_text())
    assert state["current_sprint"] == {
        "id": 52, "status": "OPEN",
        "layer": "core", "app": "pipeline", "last_audit_sprint": 49,
        "path": "docs/sprints/052-core-pipeline", "branch": "ai-sprint/052",
    }


def test_open_sprint_creates_current_sprint_when_absent(repo: Path):
    _write_anchor(repo, {"current_sprint": {}})

    assert ss.open_sprint(52) == 0

    state = json.loads((repo / "docs" / "active_state.json").read_text())
    assert state["current_sprint"] == {
        "id": 52, "status": "OPEN", "layer": "core", "app": "pipeline",
        "path": "docs/sprints/052-core-pipeline", "branch": "ai-sprint/052",
    }


def test_open_sprint_refuses_in_progress_other_sprint(repo: Path, capsys: pytest.CaptureFixture):
    _write_anchor(repo, {
        "current_sprint": {"id": 51, "status": "IN_PROGRESS", "layer": "core"},
    })
    before = json.loads((repo / "docs" / "active_state.json").read_text())

    rc = ss.open_sprint(52)

    assert rc == 2
    err = capsys.readouterr().err
    assert "51" in err and "IN_PROGRESS" in err
    after = json.loads((repo / "docs" / "active_state.json").read_text())
    assert after == before


def test_open_sprint_same_id_is_idempotent(repo: Path):
    _write_anchor(repo, {
        "current_sprint": {"id": 52, "status": "OPEN", "layer": "core"},
    })
    before = json.loads((repo / "docs" / "active_state.json").read_text())

    rc = ss.open_sprint(52)

    assert rc == 0
    after = json.loads((repo / "docs" / "active_state.json").read_text())
    assert after == before


def test_open_sprint_same_id_is_idempotent_even_when_in_progress(repo: Path):
    """Same id never refuses — the `IN_PROGRESS` guard applies only to
    a *different* id (S052-4: "same id → idempotent exit 0")."""
    _write_anchor(repo, {
        "current_sprint": {"id": 52, "status": "IN_PROGRESS", "layer": "core"},
    })
    before = json.loads((repo / "docs" / "active_state.json").read_text())

    rc = ss.open_sprint(52)

    assert rc == 0
    after = json.loads((repo / "docs" / "active_state.json").read_text())
    assert after == before


def test_open_sprint_exits_0_and_prints_confirmation(repo: Path, capsys: pytest.CaptureFixture):
    _write_anchor(repo, {"current_sprint": {"id": 51, "status": "CLOSED_SUCCESSFULLY"}})

    assert ss.open_sprint(52) == 0
    assert "52" in capsys.readouterr().out


def _read_sprint(repo: Path) -> dict:
    return json.loads((repo / "docs" / "active_state.json").read_text())["current_sprint"]


def test_open_sprint_rewrites_path_branch_and_drops_stale_name(repo: Path):
    """F-114-N2/N3 base observation: a sealed sprint 7 carrying `name` and
    `path`; opening 8 must not leave sprint 7's path or name behind."""
    _write_anchor(repo, {"current_sprint": {
        "id": 7, "status": "CLOSED_SUCCESSFULLY", "layer": "core",
        "app": "pipeline", "name": "old-name",
        "path": "docs/sprints/007-core-pipeline", "last_audit_sprint": 5,
    }})

    assert ss.open_sprint(8) == 0

    sprint = _read_sprint(repo)
    assert sprint["path"] == "docs/sprints/008-core-pipeline"
    assert sprint["branch"] == "ai-sprint/008"
    assert "name" not in sprint
    assert sprint["last_audit_sprint"] == 5
    assert sprint["id"] == 8 and sprint["status"] == "OPEN"


def test_open_sprint_honours_layer_app_and_name(repo: Path):
    _write_anchor(repo, {"current_sprint": {
        "id": 7, "status": "CLOSED_SUCCESSFULLY", "layer": "core", "app": "pipeline",
    }})

    assert ss.open_sprint(8, layer="api", app="billing", name="invoices") == 0

    sprint = _read_sprint(repo)
    assert sprint["layer"] == "api" and sprint["app"] == "billing"
    assert sprint["name"] == "invoices"
    assert sprint["path"] == "docs/sprints/008-api-billing"
    assert sprint["branch"] == "ai-sprint/008"


def test_open_sprint_same_id_with_flags_refreshes_path_and_branch(repo: Path):
    _write_anchor(repo, {"current_sprint": {
        "id": 8, "status": "OPEN", "layer": "core", "app": "pipeline",
        "name": "keep", "path": "stale",
    }})

    assert ss.open_sprint(8, layer="api") == 0

    sprint = _read_sprint(repo)
    assert sprint["path"] == "docs/sprints/008-api-pipeline"
    assert sprint["branch"] == "ai-sprint/008"
    assert sprint["status"] == "OPEN"
    assert sprint["name"] == "keep"


def test_open_sprint_drops_stale_slug_when_the_sprint_changes(repo: Path):
    """A hand-written `slug` belongs to the sprint that is being replaced, so
    opening another one removes it and keeps the unrelated keys."""
    _write_anchor(repo, {"current_sprint": {
        "id": 7, "status": "CLOSED_SUCCESSFULLY", "slug": "old-slug",
        "last_audit_sprint": 5, "host_note": "keep",
    }})

    assert ss.open_sprint(8) == 0

    sprint = _read_sprint(repo)
    assert "slug" not in sprint
    assert sprint["last_audit_sprint"] == 5
    assert sprint["host_note"] == "keep"


def test_open_sprint_same_id_with_flags_keeps_slug(repo: Path):
    _write_anchor(repo, {"current_sprint": {
        "id": 8, "status": "OPEN", "slug": "keep-slug",
    }})

    assert ss.open_sprint(8, layer="api") == 0

    assert _read_sprint(repo)["slug"] == "keep-slug"


def test_main_open_sprint_parses_layer_app_name(
    repo: Path, monkeypatch: pytest.MonkeyPatch
):
    _write_anchor(repo, {"current_sprint": {"id": 7, "status": "CLOSED_SUCCESSFULLY"}})
    monkeypatch.setattr(sys, "argv", [
        "session_state.py", "open-sprint", "--id", "8",
        "--layer", "api", "--app", "billing", "--name", "invoices",
    ])

    assert ss.main() == 0

    sprint = _read_sprint(repo)
    assert sprint["path"] == "docs/sprints/008-api-billing"
    assert sprint["name"] == "invoices"


def test_main_dispatches_open_sprint(repo: Path, monkeypatch: pytest.MonkeyPatch):
    _write_anchor(repo, {"current_sprint": {"id": 51, "status": "CLOSED_SUCCESSFULLY"}})
    monkeypatch.setattr(sys, "argv", ["session_state.py", "open-sprint", "--id", "52"])

    assert ss.main() == 0

    state = json.loads((repo / "docs" / "active_state.json").read_text())
    assert state["current_sprint"]["id"] == 52
    assert state["current_sprint"]["status"] == "OPEN"


def test_main_open_sprint_propagates_refusal_exit_code(
    repo: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture
):
    _write_anchor(repo, {"current_sprint": {"id": 51, "status": "IN_PROGRESS"}})
    monkeypatch.setattr(sys, "argv", ["session_state.py", "open-sprint", "--id", "52"])

    assert ss.main() == 2
    assert "IN_PROGRESS" in capsys.readouterr().err


# --- open-sprint: sealed-vs-unsealed refusal (F-3, S052 QA Gate 1) ----------

def test_open_sprint_refuses_a_second_call_over_its_own_unsealed_open(
    repo: Path, capsys: pytest.CaptureFixture
):
    """Reproduces the live defect: nothing writes `current_sprint.status`
    to `IN_PROGRESS`, so `open_sprint()` itself is the only real writer —
    and its own output (`status: "OPEN"`) must not read as sealed. Fails on
    HEAD: the old guard (`current_status == IN_PROGRESS`) never matches
    `"OPEN"`, so `open_sprint(53)` used to succeed silently over an
    unclosed sprint 52 that `open_sprint(52)` itself opened."""
    assert ss.open_sprint(52) == 0
    before = json.loads((repo / "docs" / "active_state.json").read_text())

    rc = ss.open_sprint(53)

    assert rc == 2
    err = capsys.readouterr().err
    assert "52" in err
    after = json.loads((repo / "docs" / "active_state.json").read_text())
    assert after == before


def test_release_writes_current_sprint_status_closed_preserving_siblings(repo: Path):
    """The SPRINT fact `_sprint_is_sealed` reads — a `current_sprint` sibling
    key (`layer`), not a field `open_sprint()` owns, must survive untouched."""
    _write_anchor(repo, {"current_sprint": {"id": 52, "status": "OPEN", "layer": "core"}})

    assert ss.release() == 0

    state = json.loads((repo / "docs" / "active_state.json").read_text())
    assert state["current_sprint"] == {"id": 52, "status": "CLOSED_SUCCESSFULLY", "layer": "core"}


def test_release_does_not_add_current_sprint_when_absent(repo: Path):
    """`release()` must not invent a `current_sprint` the anchor never had."""
    (repo / "docs" / "active_state.json").write_text(
        json.dumps({"session_id": "keep-me"}), encoding="utf-8"
    )

    assert ss.release() == 0

    state = json.loads((repo / "docs" / "active_state.json").read_text())
    assert "current_sprint" not in state


def test_open_sprint_succeeds_after_release_then_a_new_session_claims(repo: Path):
    """The exact flow this fix protects: sprint 52 opened, released — sealed
    as a SPRINT fact — then a *new* session `claim`s (which resets the
    top-level SESSION status back to `IN_PROGRESS`) before Phase 3 opens
    sprint 53. Regression guard for the round-1 fix, which keyed sealed-ness
    on that top-level field and would have refused this exact call."""
    assert ss.open_sprint(52) == 0
    assert ss.release() == 0
    assert ss.claim("next-session", False, "terminal") == 0

    rc = ss.open_sprint(53)

    assert rc == 0
    state = json.loads((repo / "docs" / "active_state.json").read_text())
    assert state["status"] == ss.IN_PROGRESS  # claim() reset it; must not matter
    assert state["current_sprint"]["id"] == 53
    assert state["current_sprint"]["status"] == "OPEN"


def test_open_sprint_refuses_after_claim_without_a_release_between(
    repo: Path, capsys: pytest.CaptureFixture
):
    """A new session claiming the lock must not, by itself, read as a seal:
    sprint 52 was opened but never released before `open_sprint(53)` runs."""
    assert ss.open_sprint(52) == 0
    assert ss.claim("some-session", False, "terminal") == 0
    before = json.loads((repo / "docs" / "active_state.json").read_text())

    rc = ss.open_sprint(53)

    assert rc == 2
    err = capsys.readouterr().err
    assert "52" in err
    after = json.loads((repo / "docs" / "active_state.json").read_text())
    assert after == before


# --- CLI wiring --------------------------------------------------------------

# --- open-sprint: legacy seal alias (KI-052-2, Sprint 053 A1) ---------------

def test_sealed_statuses_contains_both_the_canonical_and_legacy_literal():
    assert {"CLOSED_SUCCESSFULLY", "CLOSED"} <= ss.SEALED_STATUSES


def test_sealed_statuses_contains_the_host_written_deployed_status():
    """`DEPLOYED` is written by a host after merge and tag (F-114-N2, D9)."""
    assert "DEPLOYED" in ss.SEALED_STATUSES


def test_open_sprint_accepts_a_host_written_deployed_status(repo: Path):
    """A host's deployment step moves `current_sprint.status` past
    `CLOSED_SUCCESSFULLY` to `DEPLOYED`; refusing it blocks every later sprint."""
    _write_anchor(repo, {"current_sprint": {"id": 7, "status": "DEPLOYED"}})

    rc = ss.open_sprint(8)

    assert rc == 0
    state = json.loads((repo / "docs" / "active_state.json").read_text())
    assert state["current_sprint"]["id"] == 8
    assert state["current_sprint"]["status"] == "OPEN"


def test_open_sprint_still_refuses_an_open_sprint(
    repo: Path, capsys: pytest.CaptureFixture
):
    """Regression guard: widening the sealed set must not admit `OPEN`."""
    _write_anchor(repo, {"current_sprint": {"id": 7, "status": "OPEN"}})

    rc = ss.open_sprint(8)

    assert rc == 2
    assert "7" in capsys.readouterr().err


def test_open_sprint_accepts_a_legacy_closed_alias(repo: Path):
    """`release()` wrote the bare `"CLOSED"` literal before Sprint 050;
    every host that sealed a sprint under that pin carries it in its anchor.
    Fails on HEAD: `_sprint_is_sealed` compares only against
    `CLOSED_SUCCESSFULLY`, so a legacy anchor refuses forever."""
    _write_anchor(repo, {"current_sprint": {"id": 51, "status": "CLOSED"}})

    rc = ss.open_sprint(52)

    assert rc == 0
    state = json.loads((repo / "docs" / "active_state.json").read_text())
    assert state["current_sprint"]["id"] == 52
    assert state["current_sprint"]["status"] == "OPEN"


def test_open_sprint_refuses_missing_status_and_names_release(
    repo: Path, capsys: pytest.CaptureFixture
):
    """A `current_sprint` with an `id` but no `status` key is genuinely
    unknown — possibly live — and must stay refused, naming the one-command
    remediation."""
    _write_anchor(repo, {"current_sprint": {"id": 51}})

    rc = ss.open_sprint(52)

    assert rc == 2
    err = capsys.readouterr().err
    assert "python3 scripts/session_state.py release" in err


def test_main_dispatches_set_topology(repo: Path, monkeypatch: pytest.MonkeyPatch):
    _write_changelog(repo, MULTI_SECTION_CHANGELOG)
    _write_anchor(repo)
    monkeypatch.setattr(sys, "argv", ["session_state.py", "set-topology"])

    assert ss.main() == 0

    state = json.loads((repo / "docs" / "active_state.json").read_text())
    assert state["topology_version"] == "4.32.0-050-in_progress"


# --- mark-audited ----------------------------------------------------------

def _audit_anchor(root: Path) -> None:
    _write_anchor(root, {
        "current_sprint": {"id": 56, "status": "OPEN", "last_audit_sprint": 55, "layer": "core"},
    })


def _report(root: Path, name: str) -> Path:
    path = root / name
    path.write_text("# report\n", encoding="utf-8")
    return path


def test_mark_audited_refuses_missing_report(repo: Path, capsys: pytest.CaptureFixture):
    _audit_anchor(repo)

    assert ss.mark_audited(str(repo / "PIPELINE_AUDIT_REPORT-056.md")) == 2
    assert "does not exist" in capsys.readouterr().err


def test_mark_audited_refuses_number_above_current_sprint(repo: Path, capsys: pytest.CaptureFixture):
    _audit_anchor(repo)
    report = _report(repo, "PIPELINE_AUDIT_REPORT-057.md")

    assert ss.mark_audited(str(report)) == 2
    assert "057" in capsys.readouterr().err
    state = json.loads((repo / "docs" / "active_state.json").read_text())
    assert state["current_sprint"]["last_audit_sprint"] == 55


def test_mark_audited_refuses_malformed_name(repo: Path, capsys: pytest.CaptureFixture):
    _audit_anchor(repo)
    report = _report(repo, "AUDIT-056.md")

    assert ss.mark_audited(str(report)) == 2
    assert "PIPELINE_AUDIT_REPORT-" in capsys.readouterr().err


def test_mark_audited_writes_field_and_keeps_other_keys(repo: Path):
    _audit_anchor(repo)
    report = _report(repo, "PIPELINE_AUDIT_REPORT-056.md")

    assert ss.mark_audited(str(report)) == 0

    state = json.loads((repo / "docs" / "active_state.json").read_text())
    assert state["current_sprint"] == {
        "id": 56, "status": "OPEN", "last_audit_sprint": 56, "layer": "core",
    }
    assert state["session_id"] == "keep-me"
    assert state["active_layer"] == "core"


# --- require-released --hotfix (Sprint 057 D4) ------------------------------

def _git(root: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", "-c", "user.name=t", "-c", "user.email=t@t", *args],
        cwd=root, capture_output=True, text=True, check=True,
    )
    return result.stdout.strip()


def _hotfix_repo(root: Path, status: str = "IN_PROGRESS") -> str:
    """A repo whose anchor seals commit one, then a second commit on `hotfix/H-009`
    that carries the hotfix record. Returns the sealed SHA."""
    _git(root, "init", "-q", "-b", "main")
    (root / "docs" / "hotfixes").mkdir()
    (root / "seed.txt").write_text("seed", encoding="utf-8")
    _git(root, "add", "seed.txt")
    _git(root, "commit", "-q", "-m", "chore: seed #057")
    seal = _git(root, "rev-parse", "HEAD")
    _write_anchor(root, {"status": status, "last_close_commit": seal})
    _git(root, "checkout", "-q", "-b", "hotfix/H-009")
    (root / "docs" / "hotfixes" / "H-009-bridge.md").write_text("# H-009", encoding="utf-8")
    (root / "fix.txt").write_text("fix", encoding="utf-8")
    _git(root, "add", "fix.txt", "docs/hotfixes/H-009-bridge.md")
    _git(root, "commit", "-q", "-m", "fix(bridge): repair the thing (H-009) #H009")
    return seal


def _require(root: Path, *extra: str) -> int:
    script = SCRIPTS / "session_state.py"
    return subprocess.run(
        [sys.executable, str(script), "require-released", *extra],
        cwd=root, capture_output=True, text=True, check=False,
    ).returncode


def test_require_released_hotfix_with_all_four_conditions_passes(repo: Path):
    _hotfix_repo(repo)
    assert _require(repo, "--hotfix", "H-009") == 0


def test_require_released_hotfix_accepts_squash_subject_on_main(repo: Path):
    _hotfix_repo(repo)
    _git(repo, "checkout", "-q", "main")
    _git(repo, "merge", "-q", "--squash", "hotfix/H-009")
    _git(repo, "commit", "-q", "-m", "fix(bridge): repair the thing (H-009) (#92)")
    assert _require(repo, "--hotfix", "H-009") == 0


def test_require_released_hotfix_refuses_without_hotfix_record(repo: Path):
    _hotfix_repo(repo)
    (repo / "docs" / "hotfixes" / "H-009-bridge.md").unlink()
    _git(repo, "commit", "-q", "-a", "--amend", "--no-edit")
    assert _require(repo, "--hotfix", "H-009") == 2


def test_require_released_hotfix_refuses_record_only_in_the_working_tree(repo: Path):
    _hotfix_repo(repo)
    _git(repo, "rm", "-q", "--cached", "docs/hotfixes/H-009-bridge.md")
    _git(repo, "commit", "-q", "--amend", "--no-edit")
    assert (repo / "docs" / "hotfixes" / "H-009-bridge.md").is_file()
    assert _require(repo, "--hotfix", "H-009") == 2


def test_require_released_hotfix_judges_the_branch_ref_not_head(repo: Path):
    seal = _hotfix_repo(repo)
    _git(repo, "checkout", "-q", "-b", "ai-sprint/058", seal)
    (repo / "work.txt").write_text("work", encoding="utf-8")
    _git(repo, "add", "work.txt")
    _git(repo, "commit", "-q", "-m", "feat(x): unsealed sprint work #058")
    _git(repo, "checkout", "-q", "hotfix/H-009")
    assert _require(repo, "--branch", "ai-sprint/058", "--hotfix", "H-009") == 2


def test_require_released_hotfix_refuses_a_sprint_commit_inside_the_range(repo: Path) -> None:
    """KI-057-6: a hotfix branch carrying an unsealed `#058` commit under a committed
    record must be refused, not deployed with the hotfix."""
    _hotfix_repo(repo)
    (repo / "work.txt").write_text("work", encoding="utf-8")
    _git(repo, "add", "work.txt")
    _git(repo, "commit", "-q", "-m", "feat(x): unsealed sprint work #058")
    (repo / "fix2.txt").write_text("fix2", encoding="utf-8")
    _git(repo, "add", "fix2.txt")
    _git(repo, "commit", "-q", "-m", "fix(bridge): finish the thing (H-009) #H009")
    assert _require(repo, "--hotfix", "H-009") == 2


def test_require_released_hotfix_accepts_a_range_of_only_hotfix_commits(repo: Path) -> None:
    _hotfix_repo(repo)
    (repo / "fix2.txt").write_text("fix2", encoding="utf-8")
    _git(repo, "add", "fix2.txt")
    _git(repo, "commit", "-q", "-m", "fix(bridge): finish the thing #H009")
    assert _require(repo, "--hotfix", "H-009") == 0


def test_require_released_hotfix_branch_condition_reads_the_branch_ref(repo: Path) -> None:
    """The tip tracks the record and its subject does not name the hotfix, so only
    the branch condition decides; it must read `--branch`, not `HEAD` (QA2-1)."""
    seal = _hotfix_repo(repo)
    _git(repo, "checkout", "-q", "-b", "ai-sprint/059", seal)
    (repo / "docs" / "hotfixes").mkdir(parents=True, exist_ok=True)
    (repo / "docs" / "hotfixes" / "H-009-bridge.md").write_text("# H-009", encoding="utf-8")
    _git(repo, "add", "docs/hotfixes/H-009-bridge.md")
    _git(repo, "commit", "-q", "-m", "feat(x): unsealed sprint work #059")
    _git(repo, "checkout", "-q", "hotfix/H-009")
    assert _require(repo, "--branch", "ai-sprint/059", "--hotfix", "H-009") == 2


def test_require_released_hotfix_accepts_hotfix_branch_ref_from_main(repo: Path):
    _hotfix_repo(repo)
    _git(repo, "checkout", "-q", "main")
    assert _require(repo, "--branch", "hotfix/H-009", "--hotfix", "H-009") == 0


def test_require_released_hotfix_refuses_wrong_branch_and_subject(repo: Path):
    _hotfix_repo(repo)
    _git(repo, "checkout", "-q", "-b", "other")
    _git(repo, "commit", "-q", "--amend", "-m", "fix(bridge): unrelated #057")
    assert _require(repo, "--hotfix", "H-009") == 2


def test_require_released_hotfix_refuses_when_seal_is_not_an_ancestor(repo: Path):
    _hotfix_repo(repo)
    _write_anchor(repo, {"last_close_commit": _git(repo, "hash-object", "-w", "seed.txt")})
    assert _require(repo, "--hotfix", "H-009") == 2


def test_require_released_hotfix_refuses_suspended(repo: Path):
    _hotfix_repo(repo, status="SUSPENDED")
    assert _require(repo, "--hotfix", "H-009") == 2


def test_require_released_without_hotfix_flag_refuses_the_same_tip(repo: Path):
    _hotfix_repo(repo)
    assert _require(repo) == 2


@pytest.mark.parametrize("bad", ["H-9", "009", "h-009", "H-009x", "H-"])
def test_require_released_hotfix_refuses_malformed_id(repo: Path, bad: str):
    _hotfix_repo(repo)
    assert _require(repo, "--hotfix", bad) == 2


# --- suspend: a sealed sprint is not suspended (B-9) ------------------------

@pytest.mark.parametrize("sealed", sorted(ss.SEALED_STATUSES))
def test_suspend_leaves_a_sealed_sprint_untouched(
    repo: Path, capsys: pytest.CaptureFixture, sealed: str
):
    """SessionEnd calls `suspend()` after `release()`; writing SUSPENDED over a
    sealed sprint makes the sealed tip undeployable (`require-released`)."""
    _write_anchor(repo, {
        "status": sealed,
        "current_sprint": {"id": 7, "status": sealed},
    })
    anchor = repo / "docs" / "active_state.json"
    before = anchor.read_text(encoding="utf-8")

    rc = ss.suspend()

    assert rc == 0
    assert anchor.read_text(encoding="utf-8") == before
    assert json.loads(before)["status"] != ss.SUSPENDED
    out = capsys.readouterr().out.strip().splitlines()
    assert len(out) == 1
    assert "sealed" in out[0] and "nothing was suspended" in out[0]


def test_suspend_still_suspends_an_open_sprint(repo: Path):
    """Regression guard: unsealed sprints keep the pre-B-9 behaviour."""
    _write_anchor(repo, {"current_sprint": {"id": 7, "status": "OPEN"}})

    rc = ss.suspend()

    assert rc == 0
    state = json.loads((repo / "docs" / "active_state.json").read_text())
    assert state["status"] == ss.SUSPENDED
    assert "resume_pointer" in state
    assert "end_time" in state
    assert "last_close_commit" not in state


# --- block (W28) --------------------------------------------------------------

def test_block_writes_status_and_reason_preserving_other_keys(repo: Path):
    _write_anchor(repo, {"current_sprint": {"id": 7, "status": "OPEN", "layer": "core"}})

    assert ss.block("terminal remediation loop") == 0

    state = json.loads((repo / "docs" / "active_state.json").read_text())
    assert state["current_sprint"] == {
        "id": 7, "status": ss.BLOCKED, "layer": "core",
        "blocked_reason": "terminal remediation loop",
    }
    assert state["session_id"] == "keep-me"
    assert "status" not in state


@pytest.mark.parametrize("reason", ["", "   \t"])
def test_block_refuses_empty_reason_and_leaves_anchor_unchanged(repo: Path, reason: str):
    _write_anchor(repo, {"current_sprint": {"id": 7, "status": "OPEN"}})
    before = (repo / "docs" / "active_state.json").read_text()

    assert ss.block(reason) == 2

    assert (repo / "docs" / "active_state.json").read_text() == before


def test_block_refuses_sealed_sprint_and_leaves_anchor_unchanged(repo: Path):
    _write_anchor(repo, {"current_sprint": {"id": 7, "status": ss.CLOSED}})
    before = (repo / "docs" / "active_state.json").read_text()

    assert ss.block("why") == 2

    assert (repo / "docs" / "active_state.json").read_text() == before


def test_block_refuses_without_current_sprint(repo: Path):
    _write_anchor(repo)
    state = json.loads((repo / "docs" / "active_state.json").read_text())
    del state["current_sprint"]
    (repo / "docs" / "active_state.json").write_text(json.dumps(state))
    before = (repo / "docs" / "active_state.json").read_text()

    assert ss.block("why") == 2

    assert (repo / "docs" / "active_state.json").read_text() == before


def test_block_again_overwrites_the_reason(repo: Path, capsys: pytest.CaptureFixture):
    _write_anchor(repo, {"current_sprint": {"id": 7, "status": "OPEN"}})
    assert ss.block("first") == 0

    assert ss.block("second") == 0

    assert _read_sprint(repo)["blocked_reason"] == "second"
    assert "re-blocked" in capsys.readouterr().out


def test_open_sprint_same_id_does_not_lift_a_block(repo: Path):
    """open-sprint is idempotent on the same id: BLOCKED and the reason survive."""
    _write_anchor(repo, {"current_sprint": {"id": 7, "status": "OPEN"}})
    assert ss.block("why") == 0

    assert ss.open_sprint(7) == 0

    sprint = _read_sprint(repo)
    assert sprint["status"] == ss.BLOCKED
    assert sprint["blocked_reason"] == "why"


def test_main_dispatches_block(repo: Path, monkeypatch: pytest.MonkeyPatch):
    _write_anchor(repo, {"current_sprint": {"id": 7, "status": "OPEN"}})
    monkeypatch.setattr(sys, "argv", ["session_state.py", "block", "--reason", "x"])

    assert ss.main() == 0
    assert _read_sprint(repo)["status"] == ss.BLOCKED


# --- unblock (W38) ------------------------------------------------------------

def test_unblock_restores_open_and_drops_reason_keeping_other_keys(
    repo: Path, capsys: pytest.CaptureFixture
):
    _write_anchor(repo, {"current_sprint": {"id": 7, "status": "OPEN", "layer": "core"}})
    assert ss.block("terminal loop") == 0
    capsys.readouterr()

    assert ss.unblock() == 0

    state = json.loads((repo / "docs" / "active_state.json").read_text())
    assert state["current_sprint"] == {"id": 7, "status": "OPEN", "layer": "core"}
    assert state["session_id"] == "keep-me"
    assert "terminal loop" in capsys.readouterr().out


def test_unblock_refuses_an_open_sprint_and_leaves_anchor_unchanged(repo: Path):
    _write_anchor(repo, {"current_sprint": {"id": 7, "status": "OPEN"}})
    before = (repo / "docs" / "active_state.json").read_text()

    assert ss.unblock() == 2

    assert (repo / "docs" / "active_state.json").read_text() == before


def test_unblock_refuses_without_current_sprint(repo: Path):
    _write_anchor(repo)
    state = json.loads((repo / "docs" / "active_state.json").read_text())
    del state["current_sprint"]
    (repo / "docs" / "active_state.json").write_text(json.dumps(state))
    before = (repo / "docs" / "active_state.json").read_text()

    assert ss.unblock() == 2

    assert (repo / "docs" / "active_state.json").read_text() == before


def test_unblock_refuses_a_sealed_sprint_and_leaves_anchor_unchanged(
    repo: Path, capsys: pytest.CaptureFixture
):
    _write_anchor(repo, {"current_sprint": {"id": 7, "status": ss.CLOSED}})
    before = (repo / "docs" / "active_state.json").read_text()

    assert ss.unblock() == 2

    assert (repo / "docs" / "active_state.json").read_text() == before
    assert ss.CLOSED in capsys.readouterr().err


def test_main_dispatches_unblock(repo: Path, monkeypatch: pytest.MonkeyPatch):
    _write_anchor(repo, {"current_sprint": {"id": 7, "status": "OPEN"}})
    assert ss.block("x") == 0
    monkeypatch.setattr(sys, "argv", ["session_state.py", "unblock"])

    assert ss.main() == 0
    assert _read_sprint(repo)["status"] == "OPEN"


# --- suspend between sprints: sealed sprint, session still IN_PROGRESS -----

def _sealed_in_progress(root: Path) -> dict:
    state = {
        "session_id": "session-A",
        "status": ss.IN_PROGRESS,
        "last_close_commit": "abc123deadbeef00000000000000000000000000",
        "current_sprint": {"id": 58, "status": ss.CLOSED},
    }
    (root / "docs" / "active_state.json").write_text(json.dumps(state), encoding="utf-8")
    return state


def test_suspend_over_a_sealed_sprint_releases_the_session_lock(
    repo: Path, monkeypatch: pytest.MonkeyPatch
):
    before = _sealed_in_progress(repo)
    monkeypatch.setattr(ss, "mirror_active_state", lambda: None)
    assert ss.suspend() == 0
    after = _read_anchor(repo)
    assert after["status"] != ss.IN_PROGRESS
    assert after["current_sprint"] == before["current_sprint"]
    assert after["last_close_commit"] == before["last_close_commit"]
    # The next boot, from any session, is no longer refused.
    assert ss.claim("session-B", takeover=False, tool="terminal") == 0


def test_suspend_over_a_sealed_sprint_leaves_another_sessions_lock(
    repo: Path, monkeypatch: pytest.MonkeyPatch
):
    before = _sealed_in_progress(repo)
    monkeypatch.setattr(ss, "mirror_active_state", lambda: None)
    assert ss.suspend("session-B") == 0
    assert _read_anchor(repo) == before


def _read_anchor(root: Path) -> dict:
    return json.loads((root / "docs" / "active_state.json").read_text(encoding="utf-8"))


# --- chat title (D16, T-01) -------------------------------------------------


def _sprint(number: object = 64, name: object = "core pipeline") -> dict:
    return {"current_sprint": {"id": number, "name": name}}


@pytest.mark.parametrize(("branch", "expected"), [
    ("ai-sprint/064", "Sprint 064 · core pipeline"),
    ("ai-sprint/64", "Sprint 064 · core pipeline"),
    ("ai-sprint/065", "Sprint 065"),
    ("hotfix/H-007", "Hotfix H-007"),
    ("hotfix/H-1234", "Hotfix H-1234"),
    ("ai-sprint/064-x", None),
    ("x/ai-sprint/064", None),
    ("ai-sprint/064\n", None),
    ("ai-sprint/", None),
    ("hotfix/007", None),
    ("hotfix/H-07", None),
    ("hotfix/H-007-x", None),
    ("x/hotfix/H-007", None),
    ("H-007", None),
    ("main", None),
    ("HEAD", None),
    ("", None),
    (None, None),
])
def test_chat_title_of_each_branch_form(branch: str | None, expected: str | None):
    assert ss.chat_title(branch, _sprint()) == expected


@pytest.mark.parametrize("current_sprint", [
    None, "064", [], 64, {},
    {"id": 64},
    {"id": 64, "name": ""},
    {"id": 64, "name": "   "},
    {"id": 64, "name": 12},
    {"id": 64, "name": ["core"]},
    {"id": 63, "name": "another sprint"},
    {"id": "64", "name": "id is a string"},
])
def test_sprint_title_without_a_usable_name_is_the_number_alone(current_sprint: object):
    assert ss.sprint_title(64, current_sprint) == "Sprint 064"


def test_sprint_title_pads_to_three_digits_and_keeps_longer_numbers():
    assert ss.sprint_title(7, None) == "Sprint 007"
    assert ss.sprint_title(1001, {"id": 1001, "name": "n"}) == "Sprint 1001 · n"
    assert ss.chat_title("ai-sprint/1001", {}) == "Sprint 1001"


def test_sprint_title_keeps_a_name_on_one_line():
    title = ss.sprint_title(64, {"id": 64, "name": "  core\n pipeline  "})

    assert title == "Sprint 064 · core pipeline"


@pytest.mark.parametrize("state", [None, [], "state", {}])
def test_chat_title_survives_an_unusable_state(state: object):
    assert ss.chat_title("ai-sprint/064", state) == "Sprint 064"


def _title_lines(capsys: pytest.CaptureFixture) -> list[str]:
    out = capsys.readouterr().out
    return [line for line in out.splitlines() if line.startswith("Chat title:")]


@pytest.fixture
def no_branch_read(monkeypatch: pytest.MonkeyPatch) -> None:
    """D16: `open-sprint` forms the title without looking at the branch."""
    def refuse() -> str:
        raise AssertionError("open-sprint read the branch")

    monkeypatch.setattr(ss, "git_branch", refuse)


def test_open_sprint_prints_the_title_of_the_sprint_it_opens(
    repo: Path, capsys: pytest.CaptureFixture, no_branch_read: None
):
    _write_anchor(repo, {"current_sprint": {"id": 7, "status": "CLOSED_SUCCESSFULLY",
                                            "name": "old"}})

    assert ss.open_sprint(8, name="invoices") == 0

    assert _title_lines(capsys) == ["Chat title: Sprint 008 · invoices"]


def test_open_sprint_drops_the_previous_name_from_the_title(
    repo: Path, capsys: pytest.CaptureFixture, no_branch_read: None
):
    _write_anchor(repo, {"current_sprint": {"id": 7, "status": "CLOSED_SUCCESSFULLY",
                                            "name": "old"}})

    assert ss.open_sprint(8) == 0

    assert _title_lines(capsys) == ["Chat title: Sprint 008"]


def test_open_sprint_prints_the_title_on_the_idempotent_path(
    repo: Path, capsys: pytest.CaptureFixture, no_branch_read: None
):
    _write_anchor(repo, {"current_sprint": {"id": 8, "status": "OPEN", "name": "invoices"}})

    assert ss.open_sprint(8) == 0

    assert _title_lines(capsys) == ["Chat title: Sprint 008 · invoices"]


def test_open_sprint_refresh_prints_the_name_left_in_the_state(
    repo: Path, capsys: pytest.CaptureFixture, no_branch_read: None
):
    _write_anchor(repo, {"current_sprint": {"id": 8, "status": "OPEN", "name": "keep"}})

    assert ss.open_sprint(8, layer="api") == 0

    assert _title_lines(capsys) == ["Chat title: Sprint 008 · keep"]


def test_open_sprint_prints_no_title_when_it_refuses(
    repo: Path, capsys: pytest.CaptureFixture
):
    _write_anchor(repo, {"current_sprint": {"id": 7, "status": "OPEN", "name": "live"}})

    assert ss.open_sprint(8) == 2

    assert _title_lines(capsys) == []


def test_open_sprint_prints_the_title_without_a_current_sprint(
    repo: Path, capsys: pytest.CaptureFixture
):
    _write_anchor(repo, {"current_sprint": None})

    assert ss.open_sprint(8) == 0

    assert _title_lines(capsys) == ["Chat title: Sprint 008"]
