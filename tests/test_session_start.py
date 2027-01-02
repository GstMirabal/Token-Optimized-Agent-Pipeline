"""Tests for scripts/session_start.py briefing caps (Sprint 035 C4)."""

from __future__ import annotations

import ast
import importlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
SCRIPTS = REPO / "scripts"


@pytest.fixture()
def session_start(monkeypatch: pytest.MonkeyPatch):
    """Import session_start with scripts/ on sys.path."""
    monkeypatch.syspath_prepend(str(SCRIPTS))
    sys.modules.pop("session_start", None)
    module = importlib.import_module("session_start")
    # No test reaches the network: the domain probe (W-02) is stubbed to "reached".
    monkeypatch.setattr(module, "_open_domain", lambda domain: None)
    # No test depends on the branch of this checkout, nor receives the git call
    # of the chat title in its `subprocess.run` stub; T-02 tests restore it.
    module.real_anchor_branch = module._anchor_branch
    monkeypatch.setattr(module, "_anchor_branch", lambda: None)
    return module


def _write_minimal_root(root: Path, *, upstream_body: str | None = None) -> Path:
    """Scaffold a fake repo root with anchor + optional UPSTREAM file."""
    docs = root / "docs"
    docs.mkdir(parents=True)
    (docs / "active_state.json").write_text(
        json.dumps(
            {
                "status": "IN_PROGRESS",
                "session_id": "test-sess-035",
                "current_sprint": {"id": 35, "layer": "core", "app": "pipeline"},
                "session_tool": "cursor",
                "delegation_mode": "sequential",
            }
        ),
        encoding="utf-8",
    )
    (root / "scripts").mkdir(exist_ok=True)
    (root / "config").mkdir(exist_ok=True)
    (root / "config" / "model_tiers.json").write_text(
        json.dumps({"tiers": {"author": {"cursor": {"model": "test-model"}}}}),
        encoding="utf-8",
    )
    if upstream_body is not None:
        audits = docs / "audits"
        audits.mkdir(parents=True)
        (audits / "UPSTREAM_FINDINGS_FROM_HOSTS.md").write_text(
            upstream_body, encoding="utf-8"
        )
    return root


def test_main_exits_zero_and_respects_line_cap(
    session_start, monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys
) -> None:
    root = _write_minimal_root(tmp_path / "repo")
    monkeypatch.setattr(session_start, "repo_root", lambda: root)
    monkeypatch.setattr(session_start, "is_nucleus", lambda: True)
    assert session_start.main([]) == 0
    out = capsys.readouterr().out
    lines = out.splitlines()
    assert len(lines) <= session_start.LINE_CAP
    assert lines[0] == "# /start briefing"
    assert "test-sess-035" in out


def test_upstream_section_reports_size_not_full_dump(
    session_start, tmp_path: Path
) -> None:
    marker = "UNIQUE_UPSTREAM_PAYLOAD_SHOULD_NOT_APPEAR"
    huge = "\n".join(
        [f"# dump line {i} {marker}" for i in range(500)]
        + [
            "### - [ ] `F-999` — a fixture finding",
            "",
            "| | |",
            "| :--- | :--- |",
            "| **Still open** | F-999 |",
        ]
    )
    root = _write_minimal_root(tmp_path / "repo", upstream_body=huge)
    briefing = session_start.apply_line_cap(session_start.build_briefing(root))
    text = "\n".join(briefing)
    assert len(briefing) <= session_start.LINE_CAP
    assert "file lines:" in text
    assert "do not load full UPSTREAM" in text
    assert "open entries (### - [ ]): 1" in text
    assert marker not in text


def test_upstream_open_entries_counts_the_canonical_marker(
    session_start, tmp_path: Path
) -> None:
    """S052-3: count `### - [ ]` headings, not `| **Still open**` table rows.

    Fixture: 6 open (`### - [ ]`) entries and one `| **Still open**` row that
    names all six in a single cell (Sprint 051's shape) → briefing must
    report `6`, not `1`. Fails against the pre-fix Still-open-row counter.
    """
    body = (
        "**Status at Sprint 051 (2026-09-23).**\n"
        "\n"
        "| | |\n"
        "| :--- | :--- |\n"
        "| **Still open** | Six, each with its own entry below: "
        "F-1, F-2, F-3, F-4, F-5, F-6 |\n"
        "\n"
        "### - [ ] `F-1` — open finding one\n"
        "### - [ ] `F-2` — open finding two\n"
        "### - [ ] `F-3` — open finding three\n"
        "### - [ ] `F-4` — open finding four\n"
        "### - [ ] `F-5` — open finding five\n"
        "### - [ ] `F-6` — open finding six"
    )
    root = _write_minimal_root(tmp_path / "repo", upstream_body=body)
    section = "\n".join(session_start.section_upstream(root))
    assert "open entries (### - [ ]): 6" in section


def test_upstream_open_entries_excludes_closed_markers(
    session_start, tmp_path: Path
) -> None:
    """`### - [x]` (closed) entries must not inflate the open count."""
    body = (
        "### - [ ] `F-1` — open finding\n"
        "### - [x] `F-2` — closed finding\n"
        "### - [x] `F-3` — closed finding"
    )
    root = _write_minimal_root(tmp_path / "repo", upstream_body=body)
    section = "\n".join(session_start.section_upstream(root))
    assert "open entries (### - [ ]): 1" in section


def test_upstream_lists_intake_queue_in_nucleus(
    session_start, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """Channel A: a registered host's pending entry reaches the briefing."""
    outbox = tmp_path / "outbox.json"
    entry = {
        "id": "H-7", "title": "Escaped pipe", "defect": "DEFECT-TEXT",
        "evidence": {"command": "c", "output": "o"}, "nucleus_artifact": "scripts/x.py",
        "proposed_change": "p", "pin": "v4.40.0", "genericized": True, "channel": "A",
        "recurs": None, "status": "drafted",
    }
    outbox.write_text(json.dumps({"entries": [entry]}), encoding="utf-8")
    root = _write_minimal_root(tmp_path / "repo", upstream_body="")
    hosts = {"hosts": [{"name": "h1", "outbox": str(outbox)}]}
    (root / ".upstream_hosts.json").write_text(json.dumps(hosts), encoding="utf-8")
    monkeypatch.setattr(session_start, "is_nucleus", lambda: True)
    section = "\n".join(session_start.section_upstream(root))
    assert "- h1: H-7 | drafted | A | scripts/x.py" in section
    assert "DEFECT-TEXT" not in section
    monkeypatch.setattr(session_start, "is_nucleus", lambda: False)
    assert "intake queue" not in "\n".join(session_start.section_upstream(root))


def test_upstream_reports_a_non_utf8_register_and_still_reads_the_queue(
    session_start, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    root = _write_minimal_root(tmp_path / "repo", upstream_body="")
    register = root / "docs" / "audits" / "UPSTREAM_FINDINGS_FROM_HOSTS.md"
    register.write_bytes(b"REGISTER-TEXT \xff")
    monkeypatch.setattr(session_start, "is_nucleus", lambda: True)
    lines = session_start.section_upstream(root)
    assert lines[1] == "unreadable: UnicodeDecodeError"
    assert lines[2].startswith("intake queue (channel A)")
    assert "REGISTER-TEXT" not in "\n".join(lines)


class FreshIntakeError(Exception):
    """An exception type no production code can know about."""


INTAKE_FAULTS = [RuntimeError, OSError, TypeError, KeyError, FreshIntakeError]


@pytest.mark.parametrize("fault", INTAKE_FAULTS, ids=[f.__name__ for f in INTAKE_FAULTS])
def test_upstream_survives_any_exception_from_the_intake_queue(
    session_start, monkeypatch: pytest.MonkeyPatch, tmp_path: Path, fault: type[Exception]
) -> None:
    """QA4-1 follow-up: an intake failure costs one line, never the boot."""
    root = _write_minimal_root(tmp_path / "repo", upstream_body="")

    def broken(_root: Path) -> tuple[list[str], bool]:
        raise fault("injected HOST-TEXT-MUST-NOT-PRINT")

    monkeypatch.setattr(session_start, "intake_lines", broken)
    monkeypatch.setattr(session_start, "is_nucleus", lambda: True)
    lines = session_start.section_upstream(root)
    assert lines[0] == "## Open upstream findings"
    assert lines[-1] == f"intake queue (channel A): unreadable ({fault.__name__})"
    assert "HOST-TEXT-MUST-NOT-PRINT" not in "\n".join(lines)


def test_cli_against_real_repo_stays_under_line_cap() -> None:
    """Integration: real checkout still exits 0 and never dumps UPSTREAM path body."""
    proc = subprocess.run(
        [sys.executable, str(SCRIPTS / "session_start.py")],
        cwd=str(REPO),
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0
    lines = proc.stdout.splitlines()
    assert len(lines) <= 80
    assert "UPSTREAM_FINDINGS_FROM_HOSTS.md" in proc.stdout or "file lines:" in proc.stdout
    # Full dump would be hundreds of lines; cap already enforces this.
    assert "Framework-class findings under" not in proc.stdout


def test_boot_returns_2_on_drift_and_skips_claim(
    session_start, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    root = _write_minimal_root(tmp_path / "repo")
    monkeypatch.setattr(session_start, "repo_root", lambda: root)
    claim_called: list[tuple[str, tuple[str, ...]]] = []

    def mock_run_script(
        root_path: Path, relative: str, *args: str, **kwargs: object
    ) -> int:
        if relative == "scripts/detect_drift.py":
            return 2
        if relative == "scripts/session_state.py" and args[:1] == ("claim",):
            claim_called.append((relative, args))
        return 0

    monkeypatch.setattr(session_start, "_run_script", mock_run_script)
    assert session_start.main(["--boot", "--tool", "cursor"]) == 2
    assert not claim_called


def test_boot_pin_sync_stop_message_covers_every_cause(
    session_start,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """A pin stop is not only a dirty tree, so the message must not say so."""
    root = _write_minimal_root(tmp_path / "repo")
    monkeypatch.setattr(session_start, "repo_root", lambda: root)

    def mock_run_script(
        root_path: Path, relative: str, *args: str, **kwargs: object
    ) -> int:
        return 2 if relative == "scripts/sync_agents_pin.py" else 0

    monkeypatch.setattr(session_start, "_run_script", mock_run_script)

    assert session_start.main(["--boot", "--tool", "terminal"]) == 2
    err = capsys.readouterr().err
    assert (
        "boot: pin sync exit 2 — fix the cause printed above, then re-run the "
        "boot with --takeover or with the same --session-id."
    ) in err
    assert "until clean" not in err


def test_boot_claims_when_drift_is_clean(
    session_start, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    root = _write_minimal_root(tmp_path / "repo")
    monkeypatch.setattr(session_start, "repo_root", lambda: root)
    calls: list[tuple[str, tuple[str, ...]]] = []

    def mock_run_script(
        root_path: Path, relative: str, *args: str, **kwargs: object
    ) -> int:
        calls.append((relative, args))
        return 0

    monkeypatch.setattr(session_start, "_run_script", mock_run_script)
    monkeypatch.setattr(session_start, "_lock_stale", lambda *a, **k: False)
    monkeypatch.setattr(session_start, "bridge_stale", lambda *a, **k: False)

    assert session_start.main(["--boot", "--tool", "cursor"]) == 0
    assert (
        "scripts/session_state.py",
        ("claim", "--tool", "cursor", "--entry-point", "boot"),
    ) in calls


def test_boot_lock_only_when_commands_fresh(
    session_start, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    root = _write_minimal_root(tmp_path / "repo")
    monkeypatch.setattr(session_start, "repo_root", lambda: root)
    monkeypatch.setattr(session_start, "_run_script", lambda *a, **k: 0)
    monkeypatch.setattr(session_start, "_lock_stale", lambda *a, **k: True)
    monkeypatch.setattr(session_start, "bridge_stale", lambda *a, **k: False)
    install_calls: list[str] = []

    def mock_install(root_path: Path, target: str) -> tuple[int, str]:
        install_calls.append(target)
        return 1, "should not run"

    refresh_calls: list[str] = []

    def mock_refresh(root_path: Path, target: str) -> int:
        refresh_calls.append(target)
        return 0

    monkeypatch.setattr(session_start, "_run_bridge_install", mock_install)
    monkeypatch.setattr(session_start, "_refresh_bridge_lock", mock_refresh)
    assert session_start.main(["--boot", "--tool", "cursor"]) == 0
    assert not install_calls
    assert refresh_calls == ["cursor"]


def test_boot_permission_error_is_advisory(
    session_start, monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys
) -> None:
    root = _write_minimal_root(tmp_path / "repo")
    monkeypatch.setattr(session_start, "repo_root", lambda: root)
    monkeypatch.setattr(session_start, "_run_script", lambda *a, **k: 0)
    monkeypatch.setattr(session_start, "_lock_stale", lambda *a, **k: True)
    monkeypatch.setattr(session_start, "bridge_stale", lambda *a, **k: True)

    def mock_install(root_path: Path, target: str) -> tuple[int, str]:
        return 1, "PermissionError: bridge: permission denied on .cursor (x)"

    monkeypatch.setattr(session_start, "_run_bridge_install", mock_install)
    assert session_start.main(["--boot", "--tool", "cursor"]) == 0
    out = capsys.readouterr().out
    assert "PermissionError on `.cursor/`" in out or "agent sandbox" in out


def test_boot_generic_install_failure_still_exits_2(
    session_start, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    root = _write_minimal_root(tmp_path / "repo")
    monkeypatch.setattr(session_start, "repo_root", lambda: root)
    monkeypatch.setattr(session_start, "_run_script", lambda *a, **k: 0)
    monkeypatch.setattr(session_start, "_lock_stale", lambda *a, **k: False)
    monkeypatch.setattr(session_start, "bridge_stale", lambda *a, **k: True)

    def mock_install(root_path: Path, target: str) -> tuple[int, str]:
        return 1, "some other install failure"

    monkeypatch.setattr(session_start, "_run_bridge_install", mock_install)
    assert session_start.main(["--boot", "--tool", "cursor"]) == 2


# ---------------------------------------------------------------------------
# Claude Code boot path (Sprint 041). Every case below fails against the tree
# before this sprint, where the removed _commands_body_stale returned False for every
# target but cursor, so the claude path could only ever refresh the lock.
# ---------------------------------------------------------------------------


def test_boot_claude_installs_when_the_mirror_is_missing(
    session_start, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """A wiped .claude/ reaches the install branch, not the lock-only branch.

    This is the defect: the boot printed 'content fresh' over a checkout with
    no mirror, exited 0, and never retried because the lock then matched HEAD.
    """
    root = _write_minimal_root(tmp_path / "repo")
    monkeypatch.setattr(session_start, "repo_root", lambda: root)
    monkeypatch.setattr(session_start, "_run_script", lambda *a, **k: 0)
    monkeypatch.setattr(session_start, "_lock_stale", lambda *a, **k: False)
    install_calls: list[str] = []
    refresh_calls: list[str] = []

    def mock_install(root_path: Path, target: str) -> tuple[int, str]:
        install_calls.append(target)
        return 0, ""

    monkeypatch.setattr(session_start, "_run_bridge_install", mock_install)
    monkeypatch.setattr(
        session_start,
        "_refresh_bridge_lock",
        lambda root_path, target: refresh_calls.append(target) or 0,
    )

    assert session_start.main(["--boot", "--tool", "claude-code"]) == 0
    assert install_calls == ["claude"]
    assert not refresh_calls


def test_boot_claude_is_lock_only_when_the_mirror_is_intact(
    session_start, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """Triage (a) stays reachable for Claude: no needless reinstall."""
    root = _write_minimal_root(tmp_path / "repo")
    monkeypatch.setattr(session_start, "repo_root", lambda: root)
    monkeypatch.setattr(session_start, "_run_script", lambda *a, **k: 0)
    monkeypatch.setattr(session_start, "_lock_stale", lambda *a, **k: True)
    monkeypatch.setattr(session_start, "bridge_stale", lambda *a, **k: False)
    install_calls: list[str] = []
    refresh_calls: list[str] = []
    monkeypatch.setattr(
        session_start,
        "_run_bridge_install",
        lambda root_path, target: (install_calls.append(target), (1, "no"))[1],
    )
    monkeypatch.setattr(
        session_start,
        "_refresh_bridge_lock",
        lambda root_path, target: refresh_calls.append(target) or 0,
    )

    assert session_start.main(["--boot", "--tool", "claude-code"]) == 0
    assert not install_calls
    assert refresh_calls == ["claude"]


def test_boot_claude_never_touches_the_cursor_bridge(
    session_start, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """The bi-harness guarantee: one boot repairs one target."""
    root = _write_minimal_root(tmp_path / "repo")
    monkeypatch.setattr(session_start, "repo_root", lambda: root)
    monkeypatch.setattr(session_start, "_run_script", lambda *a, **k: 0)
    monkeypatch.setattr(session_start, "_lock_stale", lambda *a, **k: True)
    monkeypatch.setattr(session_start, "bridge_stale", lambda *a, **k: True)
    targets: list[str] = []
    monkeypatch.setattr(
        session_start,
        "_run_bridge_install",
        lambda root_path, target: (targets.append(target), (0, ""))[1],
    )

    assert session_start.main(["--boot", "--tool", "claude-code"]) == 0
    assert targets == ["claude"]
    assert "cursor" not in targets


def test_bridge_permission_denied_recognizes_claude_mirror(session_start) -> None:
    """F-BOOT-1: a raw PermissionError naming .claude is a permission denial.

    Fails against the pre-Sprint-044 tree, where the predicate took no target
    and matched `.cursor` alone: a denied `claude`-target install then fell
    through to the hard-stop branch.
    """
    denied = (
        "PermissionError: [Errno 13] Permission denied: "
        "'/host/.claude/settings.json'"
    )
    assert session_start._bridge_permission_denied(denied, "claude") is True
    # The rendered line shape is recognised too.
    rendered = "bridge: permission denied on .claude (Errno 13)"
    assert session_start._bridge_permission_denied(rendered, "claude") is True
    # Marker isolation: a .cursor denial is not this target's, and an unknown
    # target never reports a denial.
    cursor_denied = "PermissionError: ... '/host/.cursor/mcp.json'"
    assert session_start._bridge_permission_denied(cursor_denied, "claude") is False
    assert session_start._bridge_permission_denied(denied, "terminal") is False
    # A non-permission failure is still not a denial.
    assert session_start._bridge_permission_denied("some other failure", "claude") is False


def test_boot_claude_permission_error_is_advisory(
    session_start, monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys
) -> None:
    """F-BOOT-1: a sandbox-denied `.claude` install is advisory, exit 0.

    Against the pre-Sprint-044 tree this exits 2 (`_bridge_permission_denied`
    returned False for the `.claude` string), so the host session was never
    claimed.
    """
    root = _write_minimal_root(tmp_path / "repo")
    monkeypatch.setattr(session_start, "repo_root", lambda: root)
    monkeypatch.setattr(session_start, "_run_script", lambda *a, **k: 0)
    monkeypatch.setattr(session_start, "_lock_stale", lambda *a, **k: True)
    monkeypatch.setattr(session_start, "bridge_stale", lambda *a, **k: True)

    def mock_install(root_path: Path, target: str) -> tuple[int, str]:
        return 1, (
            "PermissionError: [Errno 13] Permission denied: "
            "'/host/.claude/settings.json'"
        )

    monkeypatch.setattr(session_start, "_run_bridge_install", mock_install)
    assert session_start.main(["--boot", "--tool", "claude-code"]) == 0
    combined = capsys.readouterr()
    out = combined.out + combined.err
    assert "claude" in out and ("agent sandbox" in out or "PermissionError" in out)


def test_anchor_cwd_is_the_host_root_in_submodule_mode(
    session_start, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """F-BOOT-2: submodule mode → the anchor lives one level above .agents/."""
    root = tmp_path / "host" / ".agents"
    monkeypatch.setattr(session_start, "is_nucleus", lambda: False)
    assert session_start._anchor_cwd(root) == root.parent
    monkeypatch.setattr(session_start, "is_nucleus", lambda: True)
    assert session_start._anchor_cwd(root) == root


def test_boot_runs_claim_and_probe_from_the_host_root_in_submodule_mode(
    session_start, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """F-BOOT-2 / D8: claim, probe and drift resolve their paths against the host.

    Against the pre-Sprint-044 tree every sub-script ran with cwd = the .agents
    checkout, so `session_state.py claim` wrote the gitignored nucleus anchor and
    the host session was never claimed. Sprint 047 (D8) extends the same scoping
    to detect_drift.py, so it measures drift against the host's git history. Only
    sync_agents_pin stays at the framework checkout — it pins the .agents
    submodule.
    """
    root = _write_minimal_root(tmp_path / "host" / ".agents")
    monkeypatch.setattr(session_start, "repo_root", lambda: root)
    monkeypatch.setattr(session_start, "is_nucleus", lambda: False)
    monkeypatch.setattr(session_start, "_bridge_triage", lambda *a, **k: (0, []))
    seen: dict[str, Path | None] = {}

    def mock_run_script(
        root_path: Path, relative: str, *args: str, cwd: Path | None = None
    ) -> int:
        seen[relative] = cwd
        return 0

    monkeypatch.setattr(session_start, "_run_script", mock_run_script)
    assert session_start.main(["--boot", "--tool", "claude-code"]) == 0
    assert seen["scripts/session_state.py"] == root.parent
    assert seen["scripts/session_probe.py"] == root.parent
    assert seen["scripts/detect_drift.py"] == root.parent  # D8: host-scoped
    assert seen["scripts/detect_drift.py"] == seen["scripts/session_state.py"]
    assert seen["scripts/sync_agents_pin.py"] is None  # framework-scoped (pins .agents)


def test_boot_keeps_claim_at_root_in_nucleus_mode(
    session_start, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """F-BOOT-2 regression guard: nucleus mode is unchanged (this session's path)."""
    root = _write_minimal_root(tmp_path / "repo")
    monkeypatch.setattr(session_start, "repo_root", lambda: root)
    monkeypatch.setattr(session_start, "is_nucleus", lambda: True)
    monkeypatch.setattr(session_start, "_bridge_triage", lambda *a, **k: (0, []))
    seen: dict[str, Path | None] = {}

    def mock_run_script(
        root_path: Path, relative: str, *args: str, cwd: Path | None = None
    ) -> int:
        seen[relative] = cwd
        return 0

    monkeypatch.setattr(session_start, "_run_script", mock_run_script)
    assert session_start.main(["--boot", "--tool", "claude-code"]) == 0
    # nucleus: _anchor_cwd returns root itself, passed explicitly.
    assert seen["scripts/session_state.py"] == root
    assert seen["scripts/session_probe.py"] == root
    # D8: drift stays framework-scoped when is_nucleus() is True.
    assert seen["scripts/detect_drift.py"] == root


def test_boot_terminal_has_no_bridge_and_still_succeeds(
    session_start, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """A terminal session claims the anchor but owns no mirror."""
    root = _write_minimal_root(tmp_path / "repo")
    monkeypatch.setattr(session_start, "repo_root", lambda: root)
    monkeypatch.setattr(session_start, "_run_script", lambda *a, **k: 0)
    targets: list[str] = []
    monkeypatch.setattr(
        session_start,
        "_run_bridge_install",
        lambda root_path, target: (targets.append(target), (0, ""))[1],
    )

    assert session_start.main(["--boot", "--tool", "terminal"]) == 0
    assert not targets


def test_tool_defaults_to_terminal_not_an_ide(
    session_start, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """A bare --boot must not claim the anchor as an IDE nobody named."""
    root = _write_minimal_root(tmp_path / "repo")
    monkeypatch.setattr(session_start, "repo_root", lambda: root)
    calls: list[tuple[str, tuple[str, ...]]] = []
    monkeypatch.setattr(
        session_start,
        "_run_script",
        lambda root_path, relative, *args, **kwargs: calls.append(
            (relative, args)
        )
        or 0,
    )

    assert session_start.main(["--boot"]) == 0
    assert (
        "scripts/session_state.py",
        ("claim", "--tool", "terminal", "--entry-point", "boot"),
    ) in calls


def test_claim_args_defaults_omit_only_session_id_and_takeover(
    session_start,
) -> None:
    """S052-1/S052-2 (D10): omitting --session-id/--takeover leaves the rest
    of the boot claim invocation unchanged; --entry-point boot is always
    forwarded from the boot path so the refusal message names --boot
    (`session_state.py` `retry_hint`).
    """
    assert session_start._claim_args("cursor", None, False) == [
        "claim", "--tool", "cursor", "--entry-point", "boot",
    ]


def test_repeat_boot_with_same_session_id_reclaims_instead_of_refusing(
    session_start, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """S052-1: --boot must forward --session-id, so a second boot in the same
    session re-claims (exit 0) instead of minting a fresh UID and refusing
    itself against its own prior claim.
    """
    root = _write_minimal_root(tmp_path / "repo")
    monkeypatch.setattr(session_start, "repo_root", lambda: root)
    holder: dict[str, str | None] = {"session_id": None}
    seen_session_ids: list[str | None] = []

    def mock_run_script(
        root_path: Path, relative: str, *args: str, cwd: Path | None = None
    ) -> int:
        if relative != "scripts/session_state.py":
            return 0
        session_id = (
            args[args.index("--session-id") + 1]
            if "--session-id" in args
            else None
        )
        seen_session_ids.append(session_id)
        if holder["session_id"] in (None, session_id):
            holder["session_id"] = session_id
            return 0
        return 2

    monkeypatch.setattr(session_start, "_run_script", mock_run_script)
    assert session_start.main(["--boot", "--session-id", "SAME-UID"]) == 0
    assert session_start.main(["--boot", "--session-id", "SAME-UID"]) == 0
    assert seen_session_ids == ["SAME-UID", "SAME-UID"]


def test_boot_takeover_flag_parses_and_forwards_to_claim(
    session_start, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """S052-2: session_start.py must accept --takeover (the flag the claim
    refusal message recommends) and forward it to `session_state.py claim`.
    """
    root = _write_minimal_root(tmp_path / "repo")
    monkeypatch.setattr(session_start, "repo_root", lambda: root)
    calls: list[tuple[str, tuple[str, ...]]] = []
    monkeypatch.setattr(
        session_start,
        "_run_script",
        lambda root_path, relative, *args, **kwargs: calls.append(
            (relative, args)
        )
        or 0,
    )

    assert session_start.main(["--boot", "--takeover"]) == 0
    assert (
        "scripts/session_state.py",
        ("claim", "--tool", "terminal", "--entry-point", "boot", "--takeover"),
    ) in calls


def test_cursor_tiers_section_is_for_cursor_sessions_only(
    session_start, tmp_path: Path
) -> None:
    """`make cursor-tiers` is a Cursor instrument, not briefing furniture."""
    root = _write_minimal_root(tmp_path / "repo")
    claude = "\n".join(session_start.build_briefing(root, "claude-code"))
    cursor = "\n".join(session_start.build_briefing(root, "cursor"))
    assert "Chat vs map (Cursor tiers)" not in claude
    assert "Chat vs map (Cursor tiers)" in cursor


def test_briefing_without_a_tool_falls_back_to_the_anchor(
    session_start, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """A briefing-only run reads session_tool rather than guessing."""
    root = _write_minimal_root(tmp_path / "repo")  # anchor says cursor
    monkeypatch.setattr(session_start, "repo_root", lambda: root)
    monkeypatch.setattr(session_start, "is_nucleus", lambda: True)
    assert "Chat vs map (Cursor tiers)" in "\n".join(session_start.build_briefing(root))


def test_anchor_root_is_repo_root_in_nucleus_mode(
    session_start, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """D8: nucleus mode anchors the briefing read on the framework checkout."""
    root = tmp_path / "repo"
    monkeypatch.setattr(session_start, "repo_root", lambda: root)
    monkeypatch.setattr(session_start, "is_nucleus", lambda: True)
    assert session_start.anchor_root() == root


def test_anchor_root_is_the_host_root_in_submodule_mode(
    session_start, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """D8: submodule mode anchors one level above the .agents checkout."""
    root = tmp_path / "host" / ".agents"
    monkeypatch.setattr(session_start, "repo_root", lambda: root)
    monkeypatch.setattr(session_start, "is_nucleus", lambda: False)
    assert session_start.anchor_root() == root.parent


def test_briefing_reads_the_host_anchor_in_submodule_mode(
    session_start, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """D8: a host briefing reports ``<host>/docs/active_state.json``, not the copy.

    Fails against HEAD: there ``build_briefing`` calls ``load_anchor(root)`` with
    no ``anchor_root()`` seam, so it reports the framework-side anchor at
    ``root/docs/active_state.json`` — ``HOST-ANCHOR-SENTINEL`` never appears and
    ``test-sess-035`` does.
    """
    agents_root = _write_minimal_root(tmp_path / "host" / ".agents")
    host_docs = agents_root.parent / "docs"
    host_docs.mkdir(parents=True)
    (host_docs / "active_state.json").write_text(
        json.dumps(
            {
                "status": "IN_PROGRESS",
                "session_id": "HOST-ANCHOR-SENTINEL",
                "current_sprint": {"id": 47, "layer": "core", "app": "pipeline"},
                "session_tool": "claude-code",
                "delegation_mode": "native",
            }
        ),
        encoding="utf-8",
    )
    monkeypatch.setattr(session_start, "repo_root", lambda: agents_root)
    monkeypatch.setattr(session_start, "is_nucleus", lambda: False)

    briefing = "\n".join(session_start.build_briefing(agents_root))

    assert "HOST-ANCHOR-SENTINEL" in briefing
    assert "test-sess-035" not in briefing


def test_section_drift_spawns_detect_drift_from_the_anchor_cwd(
    session_start, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """D8: the briefing-only drift probe runs detect_drift.py at the anchor cwd.

    ``section_drift`` spawns ``scripts/detect_drift.py`` with cwd at
    ``_anchor_cwd(root)`` — the host root one level above ``.agents`` in
    submodule mode, the framework checkout in nucleus mode. The submodule case
    fails against HEAD, where ``section_drift`` passed ``cwd=str(root)`` and so
    measured drift against the framework's git history.
    """
    root = tmp_path / "host" / ".agents"
    (root / "scripts").mkdir(parents=True)
    (root / "scripts" / "detect_drift.py").write_text("", encoding="utf-8")
    seen: dict[str, str | None] = {}

    def mock_run(
        *args: object, cwd: str | None = None, **kwargs: object
    ) -> subprocess.CompletedProcess[str]:
        seen["cwd"] = cwd
        return subprocess.CompletedProcess(
            args=[], returncode=0, stdout="", stderr=""
        )

    monkeypatch.setattr(session_start.subprocess, "run", mock_run)
    monkeypatch.setattr(session_start, "repo_root", lambda: root)

    monkeypatch.setattr(session_start, "is_nucleus", lambda: False)
    session_start.section_drift(root)
    assert seen["cwd"] == str(root.parent)

    monkeypatch.setattr(session_start, "is_nucleus", lambda: True)
    session_start.section_drift(root)
    assert seen["cwd"] == str(root)


def _boot_with_install_lock(
    session_start, monkeypatch: pytest.MonkeyPatch, tmp_path: Path, lock_rc: int
) -> tuple[int, str]:
    root = _write_minimal_root(tmp_path / "repo")
    monkeypatch.setattr(session_start, "repo_root", lambda: root)
    monkeypatch.setattr(session_start, "_run_script", lambda *a, **k: 0)
    monkeypatch.setattr(session_start, "_run_install_lock", lambda r: lock_rc)
    rc = session_start.main(["--boot", "--tool", "terminal"])
    return rc, ""


def test_boot_stale_install_lock_is_advisory_and_keeps_exit_code(
    session_start, monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys
) -> None:
    """B05 (D12): a stale installed.lock adds a finding, never a hard stop."""
    rc, _ = _boot_with_install_lock(session_start, monkeypatch, tmp_path, 2)
    out = capsys.readouterr().out
    assert rc == 0
    assert "install_lock.py write" in out
    assert "pip install -r requirements-core.txt" in out


def test_boot_matching_install_lock_adds_no_advisory(
    session_start, monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys
) -> None:
    rc, _ = _boot_with_install_lock(session_start, monkeypatch, tmp_path, 0)
    out = capsys.readouterr().out
    assert rc == 0
    assert "install_lock" not in out


def test_install_lock_advisory_names_nucleus_forms_in_nucleus_mode(
    session_start, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """F3: the nucleus root resolves the bare paths."""
    monkeypatch.setattr(session_start, "_run_install_lock", lambda r: 2)
    monkeypatch.setattr(session_start, "is_nucleus", lambda: True)
    note = " ".join(session_start._install_lock_notes(tmp_path))
    assert "`venv_skillopt/bin/python -m pip install -r requirements-core.txt`" in note
    assert "`python3 scripts/install_lock.py write`" in note
    assert ".agents/" not in note


def test_install_lock_advisory_names_agents_forms_in_submodule_mode(
    session_start, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """F3: --boot runs from a host root, where only `.agents/` forms resolve."""
    monkeypatch.setattr(session_start, "_run_install_lock", lambda r: 2)
    monkeypatch.setattr(session_start, "is_nucleus", lambda: False)
    note = " ".join(session_start._install_lock_notes(tmp_path))
    assert (
        "`.agents/venv_skillopt/bin/python -m pip install -r .agents/requirements-core.txt`" in note
    )
    assert "`python3 .agents/scripts/install_lock.py write`" in note


def _denied_claude_boot(session_start, monkeypatch, tmp_path, nucleus: bool, output: str, rc: int):
    """Run a claude boot whose bridge install is denied; return the notes text."""
    root = _write_minimal_root(tmp_path / "repo")
    monkeypatch.setattr(session_start, "repo_root", lambda: root)
    monkeypatch.setattr(session_start, "is_nucleus", lambda: nucleus)
    monkeypatch.setattr(session_start, "bridge_stale", lambda *a, **k: True)
    monkeypatch.setattr(
        session_start, "_run_bridge_install", lambda *a, **k: (rc, output)
    )
    code, notes = session_start._bridge_triage(root, "claude")
    assert code == 0
    return "\n".join(notes)


def test_run_bridge_install_runs_install_py_with_the_running_interpreter(
    session_start, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """W40: the bridge installer is install.py under sys.executable, not bash."""
    (tmp_path / "scripts").mkdir()
    installer = tmp_path / "scripts" / "install.py"
    installer.write_text("")
    seen: list[list[str]] = []

    def fake_run(argv, **kwargs):
        seen.append(list(argv))
        return subprocess.CompletedProcess(argv, 0, stdout="", stderr="")

    monkeypatch.setattr(session_start.subprocess, "run", fake_run)
    code, _ = session_start._run_bridge_install(tmp_path, "claude")
    assert code == 0
    assert seen == [[sys.executable, str(installer), "--target", "claude"]]


def test_run_bridge_install_missing_names_install_py(
    session_start, tmp_path: Path
) -> None:
    code, msg = session_start._run_bridge_install(tmp_path, "claude")
    assert code == 2
    assert "scripts/install.py" in msg


def test_bridge_advisory_names_the_host_path_in_host_mode(
    session_start, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """Sprint 055 U06: a host has no `scripts/install.py`, only `.agents/scripts/`."""
    text = _denied_claude_boot(
        session_start, monkeypatch, tmp_path, False,
        "PermissionError: '/host/.claude/settings.json'", 1,
    )
    assert "python3 .agents/scripts/install.py --target claude" in text


def test_bridge_advisory_names_the_nucleus_path_in_nucleus_mode(
    session_start, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    text = _denied_claude_boot(
        session_start, monkeypatch, tmp_path, True,
        "PermissionError: '/x/.claude/settings.json'", 1,
    )
    assert "python3 scripts/install.py --target claude" in text
    assert ".agents/scripts/install.py" not in text


def test_install_exit_3_alone_is_a_permission_denial(
    session_start, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """install.py exit 3 (BRIDGE_WRITE_DENIED) is advisory even without the token."""
    text = _denied_claude_boot(
        session_start, monkeypatch, tmp_path, False, "unrelated wording", 3,
    )
    assert "install.py --target claude" in text


MEASURING_ROW = "| **Measuring CLI** | Claude Code 2.1.119, macOS (Seatbelt). |\n"


def _boot_with_cli(
    session_start, monkeypatch: pytest.MonkeyPatch, tmp_path: Path,
    rules_text: str | None, run,
) -> int:
    """Boot against a minimal root whose rules file and `claude` subprocess are stubbed.

    Args:
        session_start: The imported module.
        monkeypatch: Pytest fixture used for the stubs.
        tmp_path: Temporary directory holding the root.
        rules_text: Content of rules/project_topology.md, or None to omit the file.
        run: Replacement for subprocess.run.

    Returns:
        int: The boot exit code.
    """
    root = _write_minimal_root(tmp_path / "repo")
    (root / "scripts" / "verify_sandbox_cli.py").write_text("", encoding="utf-8")
    if rules_text is not None:
        (root / "rules").mkdir(exist_ok=True)
        (root / "rules" / "project_topology.md").write_text(rules_text, encoding="utf-8")
    monkeypatch.setattr(session_start, "repo_root", lambda: root)
    monkeypatch.setattr(session_start, "is_nucleus", lambda: True)
    monkeypatch.setattr(session_start, "_run_script", lambda *a, **k: 0)
    monkeypatch.setattr(session_start, "_run_install_lock", lambda r: 0)
    monkeypatch.setattr(session_start, "_sandbox_domain_notes", lambda r: [])
    monkeypatch.setattr(session_start.subprocess, "run", run)
    return session_start.main(["--boot", "--tool", "terminal"])


def _cli_and_verifier(version_line: str, verifier, calls: list[list[str]] | None = None):
    """Stub subprocess.run: `claude --version` prints a version, V-01 is `verifier`.

    Args:
        version_line: Stdout of the stubbed `claude --version`.
        verifier: Callable returning a CompletedProcess for the V-01 argv.
        calls: Optional list collecting (argv, kwargs) of each V-01 call.

    Returns:
        A callable standing in for subprocess.run.
    """
    def run(argv, **kwargs):
        if argv[0] == "claude":
            return subprocess.CompletedProcess(argv, 0, stdout=version_line, stderr="")
        if calls is not None:
            calls.append([argv, kwargs])
        return verifier(argv)
    return run


def _verifier_result(code: int, out: str):
    return lambda argv: subprocess.CompletedProcess(argv, code, stdout=out, stderr="")


def _claude_prints(version_line: str, calls: list[list[str]] | None = None):
    """Build a subprocess.run stub that answers `claude --version`.

    Args:
        version_line: Stdout the stub returns.
        calls: Optional list collecting (argv, kwargs) of each call.

    Returns:
        A callable standing in for subprocess.run.
    """
    def run(argv, **kwargs):
        if calls is not None:
            calls.append([argv, kwargs])
        return subprocess.CompletedProcess(argv, 0, stdout=version_line, stderr="")
    return run


def test_boot_matching_cli_version_adds_no_advisory(
    session_start, monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys
) -> None:
    """D17: the measuring CLI and the installed one agree, so nothing is said."""
    calls: list[list[str]] = []
    rc = _boot_with_cli(session_start, monkeypatch, tmp_path, MEASURING_ROW,
                        _claude_prints("2.1.119 (Claude Code)\n", calls))
    out = capsys.readouterr().out
    assert rc == 0
    assert "re-measure" not in out and "Measuring CLI" not in out
    assert calls[0][0] == ["claude", "--version"]
    assert calls[0][1].get("timeout") and not calls[0][1].get("shell")


def test_boot_mismatched_cli_version_names_both_matrices(
    session_start, monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys
) -> None:
    """D17: a different CLI version is advisory, names both versions and both matrices."""
    verifier = _verifier_result(1, "controls valid on Claude Code 2.2.0\nS-1: match\nS-3a: DIFFERS (exit 0)\nLOCAL: DIFFERS (exit 0)\n")
    rc = _boot_with_cli(session_start, monkeypatch, tmp_path, MEASURING_ROW,
                        _cli_and_verifier("2.2.0 (Claude Code)\n", verifier))
    out = capsys.readouterr().out
    assert rc == 0
    note = [line for line in out.splitlines() if "re-measure" in line]
    assert len(note) == 1
    assert "2.2.0" in note[0] and "2.1.119" in note[0]
    assert "differing: S-3a, LOCAL" in note[0]
    assert "docs/sprints/056-core-pipeline/SANDBOX_ENUMERATION.md" in note[0]
    assert "docs/sprints/055-core-pipeline/SANDBOX_MEASUREMENT.md" in note[0]


def test_cli_advisory_cleared_by_verified_record(
    session_start, monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys
) -> None:
    """D24 (RV-443): CLI differs from the row, V-01 exits 0: no advisory, one info line.

    The briefing without `--boot` runs the check too (RV-435).
    """
    calls: list[list[str]] = []
    run = _cli_and_verifier("2.2.0\n", _verifier_result(0, "recorded 2.2.0\n"), calls)
    root = _write_minimal_root(tmp_path / "repo")
    (root / "scripts" / "verify_sandbox_cli.py").write_text("", encoding="utf-8")
    (root / "rules").mkdir()
    (root / "rules" / "project_topology.md").write_text(MEASURING_ROW, encoding="utf-8")
    monkeypatch.setattr(session_start, "repo_root", lambda: root)
    monkeypatch.setattr(session_start, "is_nucleus", lambda: True)
    monkeypatch.setattr(session_start.subprocess, "run", run)
    assert session_start.main([]) == 0
    out = capsys.readouterr().out
    assert "is not the measuring CLI" not in out
    info = [ln for ln in out.splitlines() if "unsandboxed column last measured on 2.1.119" in ln]
    assert len(info) == 1 and "2.2.0" in info[0]
    assert calls[0][0][-2:] == ["--record", session_start.CLI_VERIFIED_RECORD]
    assert calls[0][1]["timeout"] == session_start.ADVISORY_CHECK_TIMEOUT_SECONDS


@pytest.mark.parametrize(
    ("code", "out", "reason"),
    [(2, "not measurable: invalid control SBX0\n", "invalid control SBX0")],
)
def test_cli_verifier_exit_2_is_not_measurable_with_reason(
    session_start, monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys,
    code: int, out: str, reason: str,
) -> None:
    """D24: V-01 exit 2 yields `not measurable` and its reason, not a pass."""
    rc = _boot_with_cli(session_start, monkeypatch, tmp_path, MEASURING_ROW,
                        _cli_and_verifier("2.2.0\n", _verifier_result(code, out)))
    text = capsys.readouterr().out
    assert rc == 0
    note = [ln for ln in text.splitlines() if "not measurable" in ln]
    assert len(note) == 1 and reason in note[0]


def test_cli_verifier_timeout_is_not_measurable(
    session_start, monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys
) -> None:
    """D24: a V-01 timeout is advisory `not measurable`; the boot still exits 0."""
    def verifier(argv):
        raise subprocess.TimeoutExpired(argv, 60)

    rc = _boot_with_cli(session_start, monkeypatch, tmp_path, MEASURING_ROW,
                        _cli_and_verifier("2.2.0\n", verifier))
    text = capsys.readouterr().out
    assert rc == 0
    note = [ln for ln in text.splitlines() if "not measurable" in ln]
    assert len(note) == 1 and "TimeoutExpired" in note[0]


def test_cli_version_already_recorded_skips_the_verifier(
    session_start, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """D24: a version in `.agent_state/sandbox_cli_verified.json` runs nothing and says nothing."""
    calls: list[list[str]] = []
    root = _write_minimal_root(tmp_path / "repo")
    (root / "rules").mkdir()
    (root / "rules" / "project_topology.md").write_text(MEASURING_ROW, encoding="utf-8")
    (root / ".agent_state").mkdir()
    (root / session_start.CLI_VERIFIED_RECORD).write_text(
        json.dumps({"2.2.0": {"date": "2026-12-05", "cases": ["S-1"]}}), encoding="utf-8"
    )
    monkeypatch.setattr(session_start, "is_nucleus", lambda: True)
    monkeypatch.setattr(
        session_start.subprocess, "run",
        _cli_and_verifier("2.2.0\n", _verifier_result(0, ""), calls),
    )
    assert session_start._cli_version_notes(root) == []
    assert calls == []


def test_briefing_over_the_cap_keeps_the_cli_line(
    session_start, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """D24 (RV-445): the line sits right after the title, so the line cap never cuts it."""
    root = _write_minimal_root(tmp_path / "repo", upstream_body="\n".join(f"line {i}" for i in range(300)))
    monkeypatch.setattr(session_start, "section_drift", lambda r: [f"drift {i}" for i in range(120)])
    monkeypatch.setattr(session_start, "_cli_version_notes", lambda r: ["CLI re-measure: kept"])
    full = session_start.build_briefing(root)
    assert len(full) > session_start.LINE_CAP
    capped = session_start.apply_line_cap(full)
    assert capped[:2] == ["# /start briefing", "CLI re-measure: kept"]
    assert capped[-1] == session_start.TRUNCATION_MARK


def test_boot_missing_claude_binary_says_so_once(
    session_start, monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys
) -> None:
    """D17: no `claude` on PATH yields one advisory line and the exit code is unchanged."""
    def run(argv, **kwargs):
        raise FileNotFoundError(2, "No such file or directory", "claude")

    rc = _boot_with_cli(session_start, monkeypatch, tmp_path, MEASURING_ROW, run)
    captured = capsys.readouterr()
    assert rc == 0
    lines = [line for line in captured.out.splitlines() if "claude --version" in line]
    assert len(lines) == 1 and "unavailable" in lines[0]
    assert "SANDBOX_ENUMERATION" not in captured.out
    assert "claude" not in captured.err


@pytest.mark.parametrize("rules_text", [None, "| **Measuring CLI** | unknown |\n"])
def test_boot_unreadable_measuring_row_says_so_once(
    session_start, monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys,
    rules_text: str | None,
) -> None:
    """D17: an absent file or row yields one advisory line and `claude` is never run."""
    calls: list[list[str]] = []
    rc = _boot_with_cli(session_start, monkeypatch, tmp_path, rules_text,
                        _claude_prints("2.2.0\n", calls))
    out = capsys.readouterr().out
    assert rc == 0
    lines = [line for line in out.splitlines() if "Measuring CLI" in line]
    assert len(lines) == 1 and "skipped" in lines[0]
    assert not calls


def _intact_host_mirror(tmp_path: Path) -> tuple[Path, Path]:
    """Host dir with a complete `.claude` mirror and a framework checkout at `.agents`."""
    host = tmp_path / "host"
    framework = host / ".agents"
    for rel in ("commands/start.md", "agents/principal_agent.md"):
        (framework / rel).parent.mkdir(parents=True, exist_ok=True)
        (framework / rel).write_text("x", encoding="utf-8")
    for rel in (
        ".claude/commands/agents/start.md",
        ".claude/agents/principal_agent.md",
    ):
        (host / rel).parent.mkdir(parents=True, exist_ok=True)
        (host / rel).write_text("x", encoding="utf-8")
    return host, framework


def test_triage_agrees_with_bridge_state_in_host_mode(
    session_start, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """C-4: the triage must ask `bridge_stale` about the host mirror, as the refresh path does."""
    from bridge_state import bridge_stale

    host, framework = _intact_host_mirror(tmp_path)
    monkeypatch.setattr(session_start, "is_nucleus", lambda: False)
    monkeypatch.setattr(session_start, "_lock_stale", lambda *a, **k: False)
    installs: list[str] = []
    monkeypatch.setattr(
        session_start,
        "_run_bridge_install",
        lambda root, target: (installs.append(target) or (0, "")),
    )
    assert bridge_stale(host, "claude", nucleus=False, framework_root=framework) is False
    code, notes = session_start._bridge_triage(framework, "claude")
    assert (code, notes) == (0, [])
    assert installs == []


def test_refresh_bridge_lock_survives_permission_error(
    session_start, monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys
) -> None:
    """KI-056-4: a denied lock write is logged and the boot continues."""
    monkeypatch.setattr(
        session_start.subprocess,
        "run",
        lambda *a, **k: subprocess.CompletedProcess(a, 0, stdout="abc123\n", stderr=""),
    )

    def deny(path: str, data: bytes, root: Path) -> None:
        raise PermissionError(13, "denied", str(path))

    monkeypatch.setattr(session_start.safe_write, "replace_bytes", deny)
    assert session_start._refresh_bridge_lock(tmp_path, "claude") == 0
    err = capsys.readouterr().err
    lock = tmp_path / ".bridge_claude.lock"
    assert f"boot: cannot write {lock}" in err
    assert "unsandboxed SessionStart hook refreshes it" in err


def test_refresh_bridge_lock_denied_for_cursor_names_the_installer(
    session_start, monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys
) -> None:
    """QA1-7: only the Claude lock is refreshed by the SessionStart hook."""
    monkeypatch.setattr(
        session_start.subprocess,
        "run",
        lambda *a, **k: subprocess.CompletedProcess(a, 0, stdout="abc123\n", stderr=""),
    )

    def deny(path: str, data: bytes, root: Path) -> None:
        raise PermissionError(13, "denied", str(path))

    monkeypatch.setattr(session_start.safe_write, "replace_bytes", deny)
    assert session_start._refresh_bridge_lock(tmp_path, "cursor") == 0
    err = capsys.readouterr().err
    assert "SessionStart hook" not in err
    assert "scripts/install.py --target cursor" in err


def test_refresh_bridge_lock_does_not_follow_a_linked_lock(
    session_start, monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys
) -> None:
    """D3: a linked lock is left as is and the message asks to delete it."""
    monkeypatch.setattr(
        session_start.subprocess,
        "run",
        lambda *a, **k: subprocess.CompletedProcess(a, 0, stdout="abc123\n", stderr=""),
    )
    target = tmp_path / "outside"
    target.write_text("keep", encoding="utf-8")
    root = tmp_path / "framework"
    root.mkdir()
    lock = root / ".bridge_claude.lock"
    lock.symlink_to(target)
    assert session_start._refresh_bridge_lock(root, "claude") == 0
    assert target.read_text(encoding="utf-8") == "keep"
    assert lock.is_symlink()
    err = capsys.readouterr().err
    assert str(lock) in err
    assert "a link or not a regular file" in err
    assert "delete it" in err


def _advisory_root(tmp_path: Path, *, with_script: bool = True) -> Path:
    """Minimal root, optionally holding a stub `check_dependency_advisories.py`."""
    root = _write_minimal_root(tmp_path / "repo")
    if with_script:
        (root / "scripts" / "check_dependency_advisories.py").write_text("", encoding="utf-8")
    return root


def _boot_with_advisories(session_start, monkeypatch: pytest.MonkeyPatch, root: Path, run) -> int:
    """Boot against `root` with only the advisory check's subprocess stubbed."""
    monkeypatch.setattr(session_start, "repo_root", lambda: root)
    monkeypatch.setattr(session_start, "_run_script", lambda *a, **k: 0)
    monkeypatch.setattr(session_start, "_run_install_lock", lambda r: 0)
    monkeypatch.setattr(session_start, "_cli_version_notes", lambda r: [])
    monkeypatch.setattr(session_start.subprocess, "run", run)
    return session_start.main(["--boot", "--tool", "terminal"])


def test_boot_advisory_check_exit_0_prints_the_ok_line(
    session_start, monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys
) -> None:
    """D13: exit 0 yields one ok line and a bounded subprocess timeout."""
    calls: list[tuple[list[str], dict]] = []

    def run(argv, **kwargs):
        calls.append((argv, kwargs))
        return subprocess.CompletedProcess(argv, 0, stdout="[OK] 3 pins\n", stderr="")

    root = _advisory_root(tmp_path)
    assert _boot_with_advisories(session_start, monkeypatch, root, run) == 0
    out = capsys.readouterr().out
    assert "Dependency advisories: none found" in out
    assert "(advisory): dependency advisories" not in out
    assert calls[0][1]["timeout"] == session_start.ADVISORY_CHECK_TIMEOUT_SECONDS
    assert calls[0][0][1:3] == [str(root / "scripts" / "check_dependency_advisories.py"), "--check"]


def test_boot_advisory_check_exit_2_warns_with_script_output_and_keeps_exit_code(
    session_start, monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys
) -> None:
    """D13: exit 2 is a warning carrying the script's lines; the boot still exits 0."""
    def run(argv, **kwargs):
        return subprocess.CompletedProcess(
            argv, 2, stdout="[FAIL] requests==1.0 GHSA-xxxx\n", stderr="osv unreachable\n"
        )

    root = _advisory_root(tmp_path)
    assert _boot_with_advisories(session_start, monkeypatch, root, run) == 0
    out = capsys.readouterr().out
    assert "Readiness finding (advisory): dependency advisories — exit 2:" in out
    assert "[FAIL] requests==1.0 GHSA-xxxx" in out
    assert "osv unreachable" in out


def test_boot_advisory_check_timeout_is_a_warning(
    session_start, monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys
) -> None:
    """D13: a timeout is a warning naming the failure; the boot still exits 0."""
    def run(argv, **kwargs):
        raise subprocess.TimeoutExpired(argv, kwargs["timeout"])

    root = _advisory_root(tmp_path)
    assert _boot_with_advisories(session_start, monkeypatch, root, run) == 0
    out = capsys.readouterr().out
    assert "check did not complete (TimeoutExpired" in out


def test_advisory_check_missing_script_is_a_warning(
    session_start, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """D13: an absent script is a warning, never an exception."""
    monkeypatch.setattr(session_start, "is_nucleus", lambda: True)
    note = " ".join(session_start._dependency_advisory_notes(tmp_path))
    assert "is missing" in note and "(advisory)" in note


def test_advisory_check_runs_the_framework_script_in_host_mode(
    session_start, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """D13: a host checks the framework's pins, so the script resolves under .agents/scripts/."""
    monkeypatch.setattr(session_start, "is_nucleus", lambda: False)
    agents = tmp_path / "host" / ".agents"
    (agents / "scripts").mkdir(parents=True)
    (agents / "scripts" / "check_dependency_advisories.py").write_text("", encoding="utf-8")
    seen: list[list[str]] = []

    def run(argv, **kwargs):
        seen.append(argv)
        return subprocess.CompletedProcess(argv, 0, stdout="", stderr="")

    monkeypatch.setattr(session_start.subprocess, "run", run)
    session_start._dependency_advisory_notes(agents)
    assert seen[0][1] == str(agents / "scripts" / "check_dependency_advisories.py")
    assert ".agents/scripts/check_dependency_advisories.py" in seen[0][1]
    assert seen[0][-1] == str(agents)


DOMAINS = ["api.github.com", "api.osv.dev", "skills.sh"]
REFUSAL = OSError("Tunnel connection failed: 403 host is not on the allow list")


def _domain_root(tmp_path: Path, domains: list[str] | object = None) -> Path:
    """Root holding `claude/settings.hooks.json` with the given `allowedDomains`."""
    root = _write_minimal_root(tmp_path / "repo")
    (root / "claude").mkdir()
    body = {"sandbox": {"network": {"allowedDomains": DOMAINS if domains is None else domains}}}
    (root / "claude" / "settings.hooks.json").write_text(json.dumps(body), encoding="utf-8")
    return root


def _user_settings(monkeypatch: pytest.MonkeyPatch, tmp_path: Path, text: str | None) -> None:
    """Point `Path.home()` at a temporary HOME, optionally holding `.claude/settings.json`."""
    home = tmp_path / "home"
    (home / ".claude").mkdir(parents=True)
    if text is not None:
        (home / ".claude" / "settings.json").write_text(text, encoding="utf-8")
    monkeypatch.setenv("HOME", str(home))


def _opener(monkeypatch: pytest.MonkeyPatch, session_start, outcomes: dict[str, Exception]) -> list[str]:
    """Stub `_open_domain`: raise the mapped exception, else succeed; returns the call log."""
    calls: list[str] = []

    def fake(domain: str) -> None:
        calls.append(domain)
        if domain in outcomes:
            raise outcomes[domain]

    monkeypatch.setattr(session_start, "_open_domain", fake)
    monkeypatch.setattr(session_start, "is_nucleus", lambda: True)
    return calls


def test_domain_refused_without_user_scope_list(
    session_start, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """D25 b: a proxy 403 on CONNECT yields the refusal line, in template order, no addendum."""
    _user_settings(monkeypatch, tmp_path, None)
    calls = _opener(monkeypatch, session_start, {"api.osv.dev": REFUSAL, "skills.sh": REFUSAL})
    lines = session_start._sandbox_domain_notes(_domain_root(tmp_path))
    assert calls == DOMAINS
    assert lines == [
        "Readiness finding (advisory): sandbox refuses template domain api.osv.dev.",
        "Readiness finding (advisory): sandbox refuses template domain skills.sh.",
    ]


def test_domain_refused_with_user_list_lacking_it_adds_the_addendum(
    session_start, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """D25 b: a user-scope list without the domain is named; one that has it is not."""
    own = {"sandbox": {"network": {"allowedDomains": ["api.github.com", "skills.sh"]}}}
    _user_settings(monkeypatch, tmp_path, json.dumps(own))
    _opener(monkeypatch, session_start, {"api.osv.dev": REFUSAL, "skills.sh": REFUSAL})
    lines = session_start._sandbox_domain_notes(_domain_root(tmp_path))
    assert len(lines) == 2
    assert "template domain api.osv.dev — absent from the user-scope allowedDomains in ~/.claude/settings.json" in lines[0]
    assert lines[1].endswith("template domain skills.sh.")
    assert "precedence" not in " ".join(lines)


def test_domain_all_reached_prints_nothing(
    session_start, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """D25 b: every domain reached means no line, and the user file is never read."""
    _user_settings(monkeypatch, tmp_path, "not json")
    _opener(monkeypatch, session_start, {})
    assert session_start._sandbox_domain_notes(_domain_root(tmp_path)) == []


def test_domain_http_and_tls_errors_count_as_reached(
    session_start, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """KI-060-39: HTTPError and a TLS verification error mean the tunnel opened."""
    import ssl
    import urllib.error

    _user_settings(monkeypatch, tmp_path, None)
    tls = urllib.error.URLError(ssl.SSLCertVerificationError("certificate verify failed"))
    http = urllib.error.HTTPError("https://x/", 403, "Forbidden", {}, None)  # type: ignore[arg-type]
    _opener(monkeypatch, session_start, {"api.github.com": tls, "api.osv.dev": http})
    assert session_start._sandbox_domain_notes(_domain_root(tmp_path)) == []


def test_domain_timeout_is_not_measurable(
    session_start, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """D25 b: a timeout names the domain and the reason, and is not a refusal."""
    _user_settings(monkeypatch, tmp_path, None)
    _opener(monkeypatch, session_start, {"skills.sh": TimeoutError("timed out")})
    lines = session_start._sandbox_domain_notes(_domain_root(tmp_path))
    assert len(lines) == 1
    assert "not measurable for skills.sh" in lines[0] and "timed out" in lines[0]
    assert "refuses" not in lines[0]


@pytest.mark.parametrize("template", ["{broken", '{"sandbox": {}}'])
def test_domain_invalid_template_is_not_measurable(
    session_start, monkeypatch: pytest.MonkeyPatch, tmp_path: Path, template: str
) -> None:
    """D25 b: unreadable or malformed template yields one not-measurable line, no probe."""
    _user_settings(monkeypatch, tmp_path, None)
    calls = _opener(monkeypatch, session_start, {})
    root = _domain_root(tmp_path)
    (root / "claude" / "settings.hooks.json").write_text(template, encoding="utf-8")
    lines = session_start._sandbox_domain_notes(root)
    assert len(lines) == 1 and "not measurable" in lines[0]
    assert calls == []


def test_domain_invalid_user_json_is_not_measurable(
    session_start, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """D25 b: a refusal plus an unparsable user file prints both, with no addendum."""
    _user_settings(monkeypatch, tmp_path, "{broken")
    _opener(monkeypatch, session_start, {"api.osv.dev": REFUSAL})
    lines = session_start._sandbox_domain_notes(_domain_root(tmp_path))
    assert any("not measurable for ~/.claude/settings.json" in ln for ln in lines)
    refusal = [ln for ln in lines if "refuses template domain api.osv.dev" in ln]
    assert len(refusal) == 1 and "absent from" not in refusal[0]


def test_briefing_over_the_cap_keeps_the_domain_line(
    session_start, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """D25 b (RV-445): the line sits right after the title, so the line cap never cuts it."""
    _user_settings(monkeypatch, tmp_path, None)
    _opener(monkeypatch, session_start, {"api.osv.dev": REFUSAL})
    root = _domain_root(tmp_path)
    monkeypatch.setattr(session_start, "section_drift", lambda r: [f"drift {i}" for i in range(120)])
    monkeypatch.setattr(session_start, "_cli_version_notes", lambda r: [])
    full = session_start.build_briefing(root)
    assert len(full) > session_start.LINE_CAP
    capped = session_start.apply_line_cap(full)
    assert capped[0] == "# /start briefing"
    assert capped[1] == "Readiness finding (advisory): sandbox refuses template domain api.osv.dev."


# ---------------------------------------------------------------------------
# S-39: a host whose bridge lock is behind HEAD (claude) and a Cursor install
# that would delete files of the host profile. Throwaway hosts under tmp_path,
# the real installer and a real git checkout for the framework.
# ---------------------------------------------------------------------------

PROFILE_FILES = (".cursor/rules/host-domain.mdc", ".cursor/agents/host-agent.md")


def _git(cwd: Path, *args: str) -> str:
    """Run git in ``cwd`` with a throwaway identity; return stripped stdout."""
    identity = ("-c", "user.name=t", "-c", "user.email=t@example.invalid")
    proc = subprocess.run(
        ["git", *identity, *args], cwd=str(cwd), capture_output=True, text=True, check=True
    )
    return proc.stdout.strip()


def _framework_checkout(tmp_path: Path) -> Path:
    """Copy the installer's inputs to ``host/.agents``, `.git` being a pointer file."""
    framework = tmp_path / "host" / ".agents"
    for rel in ("scripts", "hooks", "agents", "commands", "rules", "claude", "config",
                "docs/standards/templates"):
        shutil.copytree(REPO / rel, framework / rel,
                        ignore=shutil.ignore_patterns("__pycache__"))
    (framework / "skills").mkdir()
    (framework / ".gitignore").write_text(".bridge_*.lock\n__pycache__/\n", encoding="utf-8")
    _git(framework, "init", "-q", f"--separate-git-dir={tmp_path / 'gitdir'}")
    _git(framework, "add", "-A")
    _git(framework, "commit", "-q", "--no-verify", "-m", "fixture")
    return framework


@pytest.fixture()
def host_checkout(session_start, monkeypatch: pytest.MonkeyPatch, tmp_path: Path):
    """A host directory with the framework as its ``.agents`` submodule."""
    monkeypatch.setenv("HOME", str(tmp_path / "home"))
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", "/dev/null")
    monkeypatch.setenv("AGENTS_GRAPH_HOME", str(tmp_path / "graph_home"))
    monkeypatch.setattr(session_start, "is_nucleus", lambda: False)
    framework = _framework_checkout(tmp_path)
    return framework.parent, framework


def _install(framework: Path, *args: str) -> None:
    """Run the real installer of the throwaway checkout."""
    argv = [sys.executable, str(framework / "scripts" / "install.py"), *args]
    subprocess.run(argv, cwd=str(framework), capture_output=True, text=True, check=True)


def test_host_claude_stale_lock_with_intact_mirror_installs(
    session_start, host_checkout
) -> None:
    host, framework = host_checkout
    _install(framework, "--target", "claude")
    lock = framework / ".bridge_claude.lock"
    lock.write_text("0" * 40 + "\n", encoding="utf-8")
    (host / ".mcp.json").unlink()
    assert session_start._bridge_triage(framework, "claude") == (0, [])
    assert (host / ".mcp.json").is_file()
    assert lock.read_text(encoding="utf-8").strip() == _git(framework, "rev-parse", "HEAD")


def test_host_claude_install_refused_by_exclusion_is_advisory_without_lock(
    session_start, host_checkout
) -> None:
    host, framework = host_checkout
    _install(framework, "--target", "claude")
    lock = framework / ".bridge_claude.lock"
    lock.unlink()
    (host / ".claude" / "settings.local.json").write_text(
        json.dumps({"sandbox": {"excludedCommands": ["docker"]}}), encoding="utf-8"
    )
    code, notes = session_start._bridge_triage(framework, "claude")
    assert code == 0
    assert len(notes) == 1 and "excludedCommands" in notes[0]
    assert "python3 .agents/scripts/install.py --target claude" in notes[0]
    assert not lock.exists()


def test_host_claude_install_with_denied_write_is_advisory_without_lock(
    session_start, host_checkout
) -> None:
    host, framework = host_checkout
    _install(framework, "--target", "claude")
    lock = framework / ".bridge_claude.lock"
    lock.unlink()
    settings = host / ".claude" / "settings.json"
    settings.chmod(0o444)
    try:
        code, notes = session_start._bridge_triage(framework, "claude")
    finally:
        settings.chmod(0o644)
    assert code == 0
    assert len(notes) == 1 and "permission denied" in notes[0]
    assert not lock.exists()


class FreshInstallError(Exception):
    """An exception type the triage does not enumerate."""


@pytest.mark.parametrize("failure", ["exit", "raise"])
def test_host_claude_any_install_failure_is_advisory_with_its_cause(
    session_start, host_checkout, monkeypatch: pytest.MonkeyPatch, failure: str
) -> None:
    _, framework = host_checkout
    _install(framework, "--target", "claude")
    lock = framework / ".bridge_claude.lock"
    lock.unlink()

    def broken(root_path: Path, target: str) -> tuple[int, str]:
        if failure == "raise":
            raise FreshInstallError("unexpected-cause")
        return 2, "boot\nunexpected-cause\n"

    monkeypatch.setattr(session_start, "_run_bridge_install", broken)
    code, notes = session_start._bridge_triage(framework, "claude")
    assert code == 0
    assert len(notes) == 1 and "unexpected-cause" in notes[0]
    assert not lock.exists()


def _cursor_host_with_profile(host: Path, framework: Path) -> Path:
    """Install the Cursor bridge with a profile rule and agent; drop the lock."""
    profile = host / "profile"
    (profile / "rules").mkdir(parents=True)
    (profile / "agents").mkdir()
    (profile / "rules" / "host-domain.md").write_text(
        "---\ndescription: host rule\nglobs: src/**\n---\nbody\n", encoding="utf-8"
    )
    (profile / "agents" / "host_agent.md").write_text(
        "---\nname: host-agent\ndescription: host agent\n---\nbody\n", encoding="utf-8"
    )
    _install(framework, "--target", "cursor", "--profile-path", str(profile))
    assert all((host / rel).is_file() for rel in PROFILE_FILES)
    (framework / ".bridge_cursor.lock").unlink()
    return host / ".cursor" / "commands" / "start.md"


def _assert_cursor_install_withheld(session_start, host: Path, framework: Path) -> str:
    """Triage the cursor target; assert nothing was deleted or locked."""
    code, notes = session_start._bridge_triage(framework, "cursor")
    assert code == 0
    assert all((host / rel).is_file() for rel in PROFILE_FILES)
    assert not (framework / ".bridge_cursor.lock").exists()
    assert len(notes) == 1
    for expected in (
        *PROFILE_FILES,
        "python3 .agents/scripts/install.py --target cursor",
        "--profile-path <path>",
        "deletes",
        ".cursor/mcp.json",
    ):
        assert expected in notes[0]
    return notes[0]


def test_host_cursor_incomplete_mirror_keeps_profile_files(
    session_start, host_checkout
) -> None:
    host, framework = host_checkout
    _cursor_host_with_profile(host, framework).unlink()
    (host / ".cursor" / "commands" / "retired.md").write_text("x", encoding="utf-8")
    (host / ".cursor" / "rules" / "notes.txt").write_text("x", encoding="utf-8")
    note = _assert_cursor_install_withheld(session_start, host, framework)
    assert ".cursor/commands/retired.md" in note
    assert "notes.txt" not in note


def test_host_cursor_own_commands_dir_keeps_profile_files(
    session_start, host_checkout
) -> None:
    from bridge_state import bridge_stale, mirror_missing

    host, framework = host_checkout
    _cursor_host_with_profile(host, framework)
    (host / "commands").mkdir()
    (host / "commands" / "host-own.md").write_text("x", encoding="utf-8")
    assert not mirror_missing(host, "cursor", framework_root=framework)
    assert bridge_stale(host, "cursor", nucleus=False, framework_root=framework)
    _assert_cursor_install_withheld(session_start, host, framework)


def test_host_cursor_incomplete_mirror_without_extra_files_installs(
    session_start, host_checkout
) -> None:
    host, framework = host_checkout
    _install(framework, "--target", "cursor")
    lock = framework / ".bridge_cursor.lock"
    lock.unlink()
    command = host / ".cursor" / "commands" / "start.md"
    command.unlink()
    assert session_start._bridge_triage(framework, "cursor") == (0, [])
    assert command.is_file()
    assert lock.is_file()


def test_host_cursor_unknown_prune_set_does_not_install(
    session_start, host_checkout, monkeypatch: pytest.MonkeyPatch
) -> None:
    _, framework = host_checkout

    def broken(source: Path) -> set[str]:
        raise FreshInstallError("unreadable-profile")

    installs: list[str] = []
    monkeypatch.setattr(session_start, "bridge_stale", lambda *a, **k: True)
    monkeypatch.setattr(session_start, "expected_cursor_agent_names", broken, raising=False)
    monkeypatch.setattr(
        session_start,
        "_run_bridge_install",
        lambda root_path, target: (installs.append(target), (0, ""))[1],
    )
    code, notes = session_start._bridge_triage(framework, "cursor")
    assert (code, installs) == (0, [])
    assert len(notes) == 1 and "unreadable-profile" in notes[0]


FOREIGN_FILES = {
    ".cursor": ".cursor/commands/retired.md",
    ".cursor/rules": ".cursor/rules/retired.mdc",
    ".cursor/commands": ".cursor/commands/retired.md",
    ".cursor/agents": ".cursor/agents/retired.md",
}
LINK_KINDS = ("dangling", "file", "clean_dir", "foreign_dir")


def _link_mirror_entry(host: Path, link: str, kind: str) -> None:
    """Replace the installed ``link`` entry by a symlink of the given kind.

    A directory kind moves the installed directory outside the host and links
    to it; ``foreign_dir`` adds a file that an install would prune.
    """
    node = host / link
    outside = host.parent / "outside"
    if kind == "foreign_dir":
        (host / FOREIGN_FILES[link]).write_text("x", encoding="utf-8")
    if kind.endswith("_dir"):
        shutil.move(node, outside)
    else:
        shutil.rmtree(node)
    if kind == "file":
        outside.write_text("x", encoding="utf-8")
    node.symlink_to(outside)


def _spy_on_install(session_start, monkeypatch: pytest.MonkeyPatch) -> list[str]:
    """Record each bridge install and still run it."""
    installs: list[str] = []
    real = session_start._run_bridge_install

    def spy(root: Path, target: str) -> tuple[int, str]:
        installs.append(target)
        return real(root, target)

    monkeypatch.setattr(session_start, "_run_bridge_install", spy)
    return installs


@pytest.mark.parametrize("kind", LINK_KINDS)
@pytest.mark.parametrize("link", list(FOREIGN_FILES))
def test_host_cursor_linked_mirror_entry_asks_to_delete_the_link(
    session_start, host_checkout, monkeypatch: pytest.MonkeyPatch, link: str, kind: str
) -> None:
    from bridge_state import bridge_stale

    host, framework = host_checkout
    _install(framework, "--target", "cursor")
    (framework / ".bridge_cursor.lock").unlink()
    (host / ".cursor" / "commands" / "start.md").unlink()
    mcp = host / ".cursor" / "mcp.json"
    mcp.write_text('{"sentinel": true}', encoding="utf-8")
    _link_mirror_entry(host, link, kind)
    before = mcp.read_bytes() if mcp.is_file() else None
    assert bridge_stale(host, "cursor", nucleus=False, framework_root=framework)
    if kind.endswith("_dir"):
        listed = session_start._cursor_prunable_files(framework, host)
        assert listed == ([FOREIGN_FILES[link]] if kind == "foreign_dir" else [])
    installs = _spy_on_install(session_start, monkeypatch)

    code, notes = session_start._bridge_triage(framework, "cursor")

    assert code == 0
    assert len(notes) == 1
    assert f"`{link}` is a link" in notes[0]
    assert f"Delete the link `{link}`" in notes[0]
    # The request is the only mention of deletion: nothing is said to be deleted.
    assert re.findall(r"(?i)\bdelet\w*", notes[0]) == ["Delete"]
    assert "retired" not in notes[0]
    assert installs == []
    assert (mcp.read_bytes() if mcp.is_file() else None) == before
    assert not (framework / ".bridge_cursor.lock").exists()


@pytest.mark.parametrize("target", ["claude", "cursor"])
def test_nucleus_stale_lock_with_intact_mirror_only_refreshes(
    session_start, monkeypatch: pytest.MonkeyPatch, tmp_path: Path, target: str
) -> None:
    refreshed: list[str] = []
    monkeypatch.setattr(session_start, "is_nucleus", lambda: True)
    monkeypatch.setattr(session_start, "bridge_stale", lambda *a, **k: False)
    monkeypatch.setattr(session_start, "_lock_stale", lambda *a, **k: True)
    monkeypatch.setattr(session_start, "_run_bridge_install", lambda *a: pytest.fail("installed"))
    monkeypatch.setattr(
        session_start,
        "_refresh_bridge_lock",
        lambda root_path, name: refreshed.append(name) or 0,
    )
    assert session_start._bridge_triage(tmp_path, target) == (0, [])
    assert refreshed == [target]


def test_a_refused_host_file_does_not_stop_the_boot(session_start, monkeypatch, tmp_path):
    """QG9-4: installer exit 4 on a broken mirror is advisory."""
    monkeypatch.setattr(session_start, "_run_bridge_install", lambda root, target: (4, ""))

    code, notes = session_start._install_broken_mirror(tmp_path, "claude")

    assert code == 0
    assert "Not written" in notes[0]
    assert "Not written" in session_start._install_failure_cause(4, "")


# --- QG1-6: a file that is not UTF-8 must not end the boot briefing ---


def test_load_anchor_returns_none_for_a_non_utf8_anchor(
    session_start, tmp_path: Path
) -> None:
    root = _write_minimal_root(tmp_path / "repo")
    (root / "docs" / "active_state.json").write_bytes(b"\xff\xfe")
    assert session_start.load_anchor(root) is None


def test_chat_vs_map_names_only_the_error_type_for_a_non_utf8_map(
    session_start, tmp_path: Path
) -> None:
    root = _write_minimal_root(tmp_path / "repo")
    (root / "config" / "model_tiers.json").write_bytes(b"\xff\xfe")
    assert session_start.section_chat_vs_map(root) == [
        "## Chat vs map (Cursor tiers)",
        "unreadable: UnicodeDecodeError",
    ]


# Handler names that let no `UnicodeDecodeError` through.
DECODE_CATCHERS = frozenset(
    {"UnicodeDecodeError", "UnicodeError", "ValueError", "Exception", "BaseException"}
)


def _catches_decode_error(handler: ast.ExceptHandler) -> bool:
    """Tell whether one `except` clause catches `UnicodeDecodeError`.

    Args:
        handler: The clause.

    Returns:
        bool: True for a bare clause or one naming a member of `DECODE_CATCHERS`.
    """
    if handler.type is None:
        return True
    kinds = handler.type.elts if isinstance(handler.type, ast.Tuple) else [handler.type]
    return any(isinstance(k, ast.Name) and k.id in DECODE_CATCHERS for k in kinds)


def _read_text_calls(node: ast.AST, guarded: bool = False) -> list[tuple[int, bool]]:
    """List the `read_text` calls under a node and whether a `try` guards each.

    Args:
        node: Root of the walk.
        guarded: Whether an enclosing `try` of the same function guards `node`.

    Returns:
        list[tuple[int, bool]]: Line number and guarded flag of each call.
    """
    found: list[tuple[int, bool]] = []
    if isinstance(node, ast.Call) and getattr(node.func, "attr", "") == "read_text":
        found.append((node.lineno, guarded))
    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
        guarded = False
    inside: list[ast.stmt] = []
    if isinstance(node, ast.Try):
        inside = node.body
    covered = guarded or any(_catches_decode_error(h) for h in getattr(node, "handlers", []))
    for child in ast.iter_child_nodes(node):
        found += _read_text_calls(child, covered if child in inside else guarded)
    return found


def test_every_read_text_guards_against_a_non_utf8_file() -> None:
    """Every `.read_text(` call of `session_start.py` catches the decode error.

    Covers: each call spelled `<object>.read_text(...)` in that one file must
    sit in the body of a `try`, in the same function, with a handler that is
    bare or names a member of `DECODE_CATCHERS`. A guard in a caller does not
    count, and neither does `errors=` on the call.

    Does not cover: other files; `open`, `read_bytes().decode`, `subprocess`
    text mode or an aliased `read_text`; a handler naming its types through a
    variable or a dotted name (reported as unguarded); what a handler does
    after catching, including a re-raise.
    """
    source = (SCRIPTS / "session_start.py").read_text(encoding="utf-8")
    calls = _read_text_calls(ast.parse(source))
    assert calls, "no read_text call found: the check would be vacuous"
    assert [line for line, guarded in calls if not guarded] == []


# --- chat title (D16, T-02) -------------------------------------------------


@pytest.fixture()
def no_git_env(session_start, monkeypatch: pytest.MonkeyPatch) -> None:
    """Restore the real branch reader, free of the variables of a git hook.

    A hook exports GIT_DIR and friends, which would override the cwd.
    """
    monkeypatch.setattr(session_start, "_anchor_branch", session_start.real_anchor_branch)
    for variable in ("GIT_DIR", "GIT_WORK_TREE", "GIT_COMMON_DIR", "GIT_INDEX_FILE"):
        monkeypatch.delenv(variable, raising=False)


def _title_git(repo: Path, *args: str) -> None:
    subprocess.run(
        ["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid",
         "-c", "commit.gpgsign=false", "-c", f"core.hooksPath={repo / 'no-hooks'}", *args],
        cwd=repo, capture_output=True, check=True,
    )


def _on_branch(root: Path, branch: str) -> None:
    root.mkdir(parents=True, exist_ok=True)
    _title_git(root, "init", "-q")
    _title_git(root, "symbolic-ref", "HEAD", f"refs/heads/{branch}")


def _titled_root(
    session_start, monkeypatch: pytest.MonkeyPatch, tmp_path: Path, branch: str
) -> Path:
    root = _write_minimal_root(tmp_path / "repo")
    _on_branch(root, branch)
    monkeypatch.setattr(session_start, "repo_root", lambda: root)
    monkeypatch.setattr(session_start, "is_nucleus", lambda: True)
    # The briefing's other sections are not under test and shell out.
    monkeypatch.setattr(session_start, "_cli_version_notes", lambda r: [])
    monkeypatch.setattr(session_start, "_sandbox_domain_notes", lambda r: [])
    monkeypatch.setattr(session_start, "_dependency_advisory_notes", lambda r: [])
    return root


def _titles(lines: list[str]) -> list[str]:
    return [line for line in lines if line.startswith("Chat title:")]


@pytest.mark.parametrize(("branch", "expected"), [
    ("ai-sprint/035", "Chat title: Sprint 035"),
    ("ai-sprint/036", "Chat title: Sprint 036"),
    ("hotfix/H-007", "Chat title: Hotfix H-007"),
])
def test_briefing_prints_the_title_right_after_the_heading(
    session_start, monkeypatch: pytest.MonkeyPatch, tmp_path: Path,
    no_git_env: None, branch: str, expected: str,
) -> None:
    root = _titled_root(session_start, monkeypatch, tmp_path, branch)

    assert session_start.build_briefing(root)[:2] == ["# /start briefing", expected]


def test_briefing_title_carries_the_name_in_the_anchor(
    session_start, monkeypatch: pytest.MonkeyPatch, tmp_path: Path, no_git_env: None
) -> None:
    root = _titled_root(session_start, monkeypatch, tmp_path, "ai-sprint/035")
    anchor = root / "docs" / "active_state.json"
    state = json.loads(anchor.read_text(encoding="utf-8"))
    state["current_sprint"]["name"] = "titles"
    anchor.write_text(json.dumps(state), encoding="utf-8")

    assert session_start.build_briefing(root)[1] == "Chat title: Sprint 035 · titles"


@pytest.mark.parametrize("branch", ["main", "ai-sprint/035-x", "hotfix/007"])
def test_briefing_prints_no_title_on_another_branch(
    session_start, monkeypatch: pytest.MonkeyPatch, tmp_path: Path,
    no_git_env: None, branch: str,
) -> None:
    root = _titled_root(session_start, monkeypatch, tmp_path, branch)

    assert _titles(session_start.build_briefing(root)) == []


def test_briefing_prints_no_title_on_a_detached_head(
    session_start, monkeypatch: pytest.MonkeyPatch, tmp_path: Path, no_git_env: None
) -> None:
    root = _titled_root(session_start, monkeypatch, tmp_path, "ai-sprint/035")
    _title_git(root, "commit", "-q", "--allow-empty", "-m", "seed")
    _title_git(root, "checkout", "-q", "--detach")

    assert _titles(session_start.build_briefing(root)) == []


def test_briefing_title_follows_the_host_branch_not_the_framework_one(
    session_start, monkeypatch: pytest.MonkeyPatch, tmp_path: Path, no_git_env: None
) -> None:
    """D16: in a host the branch read is that of the project holding the anchor."""
    host = _write_minimal_root(tmp_path / "host")
    agents_root = _write_minimal_root(host / ".agents")
    _on_branch(host, "hotfix/H-007")
    _on_branch(agents_root, "ai-sprint/064")
    monkeypatch.setattr(session_start, "repo_root", lambda: agents_root)
    monkeypatch.setattr(session_start, "is_nucleus", lambda: False)
    monkeypatch.setattr(session_start, "_cli_version_notes", lambda r: [])
    monkeypatch.setattr(session_start, "_sandbox_domain_notes", lambda r: [])
    monkeypatch.setattr(session_start, "_dependency_advisory_notes", lambda r: [])

    assert _titles(session_start.build_briefing(agents_root)) == [
        "Chat title: Hotfix H-007"
    ]


@pytest.mark.parametrize("failure", [
    OSError("git is not installed"),
    subprocess.TimeoutExpired(cmd="git", timeout=1),
    UnicodeDecodeError("utf-8", b"\xff", 0, 1, "bad branch name"),
])
def test_a_git_failure_leaves_the_briefing_without_a_title(
    session_start, monkeypatch: pytest.MonkeyPatch, tmp_path: Path,
    no_git_env: None, failure: Exception,
) -> None:
    _titled_root(session_start, monkeypatch, tmp_path, "ai-sprint/035")
    real_run = subprocess.run

    def run(command: list[str], *args: object, **kwargs: object):
        if command[0] == "git":
            raise failure
        return real_run(command, *args, **kwargs)

    monkeypatch.setattr(session_start.subprocess, "run", run)

    assert session_start.main([]) == 0


def test_briefing_outside_a_repository_prints_no_title(
    session_start, monkeypatch: pytest.MonkeyPatch, tmp_path: Path, no_git_env: None
) -> None:
    root = _write_minimal_root(tmp_path / "repo")
    monkeypatch.setenv("GIT_CEILING_DIRECTORIES", str(tmp_path))
    monkeypatch.setattr(session_start, "repo_root", lambda: root)
    monkeypatch.setattr(session_start, "is_nucleus", lambda: True)

    assert _titles(session_start.build_briefing(root)) == []


def _boot_output(
    session_start, monkeypatch: pytest.MonkeyPatch, capsys, notes: list[str]
) -> list[str]:
    monkeypatch.setattr(session_start, "_run_script", lambda *a, **k: 0)
    monkeypatch.setattr(session_start, "_bridge_triage", lambda *a, **k: (0, notes))
    monkeypatch.setattr(session_start, "_install_lock_notes", lambda r: [])
    assert session_start.main(["--boot"]) == 0
    return capsys.readouterr().out.splitlines()


@pytest.mark.parametrize("count", [1, 200])
def test_boot_keeps_the_title_second_whatever_the_line_cap_cuts(
    session_start, monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys,
    no_git_env: None, count: int,
) -> None:
    _titled_root(session_start, monkeypatch, tmp_path, "ai-sprint/035")
    notes = [f"note {index}" for index in range(count)]

    lines = _boot_output(session_start, monkeypatch, capsys, notes)

    assert lines[:3] == ["# /start briefing", "Chat title: Sprint 035", "note 0"]
    assert len(lines) <= session_start.LINE_CAP


def test_boot_without_a_title_puts_the_notes_after_the_heading(
    session_start, monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys,
    no_git_env: None,
) -> None:
    _titled_root(session_start, monkeypatch, tmp_path, "main")

    lines = _boot_output(session_start, monkeypatch, capsys, ["note 0"])

    assert lines[:2] == ["# /start briefing", "note 0"]


def _stub_git(
    session_start, monkeypatch: pytest.MonkeyPatch, code: int, out: str
) -> list[dict]:
    calls: list[dict] = []

    def run(command: list[str], **kwargs: object) -> subprocess.CompletedProcess[str]:
        calls.append(kwargs)
        return subprocess.CompletedProcess(command, code, stdout=out, stderr="")

    monkeypatch.setattr(session_start.subprocess, "run", run)
    return calls


@pytest.mark.parametrize(("code", "out"), [
    (128, "ai-sprint/035\n"),  # a failed git is not believed, whatever it printed
    (0, ""),  # detached HEAD
])
def test_the_branch_is_unknown_when_git_fails_or_the_head_is_detached(
    session_start, monkeypatch: pytest.MonkeyPatch, no_git_env: None,
    code: int, out: str,
) -> None:
    _stub_git(session_start, monkeypatch, code, out)

    assert session_start._anchor_branch() is None


def test_the_branch_name_loses_only_the_newline_of_git(
    session_start, monkeypatch: pytest.MonkeyPatch, no_git_env: None
) -> None:
    """Git accepts a name ending in a no-break space; the whole name must match."""
    calls = _stub_git(session_start, monkeypatch, 0, "ai-sprint/035\u00a0\n")

    assert session_start._anchor_branch() == "ai-sprint/035\u00a0"
    assert calls[0]["timeout"] == session_start.BRANCH_READ_TIMEOUT_SECONDS
    assert session_start._chat_title_lines({}) == []


def test_the_title_precedes_the_readiness_findings(
    session_start, monkeypatch: pytest.MonkeyPatch, tmp_path: Path, no_git_env: None
) -> None:
    root = _titled_root(session_start, monkeypatch, tmp_path, "ai-sprint/035")
    monkeypatch.setattr(session_start, "_cli_version_notes", lambda r: ["cli finding"])
    monkeypatch.setattr(session_start, "_sandbox_domain_notes", lambda r: ["domain finding"])

    assert session_start.build_briefing(root)[:4] == [
        "# /start briefing", "Chat title: Sprint 035", "cli finding", "domain finding",
    ]
