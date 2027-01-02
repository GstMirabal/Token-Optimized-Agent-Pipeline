"""Print a compact /start session briefing (≤80 lines), optionally boot.

Orchestrates existing local tools into a short English briefing for
`/agents:start`. Does not read `.env`. Does not dump
`docs/audits/UPSTREAM_FINDINGS_FROM_HOSTS.md`.

The line after the heading is `Chat title: <title>` when the branch of the
project holding the anchor carries one (D16; `session_state.chat_title`).

Network: the boot runs ``git fetch --tags`` (host only) and the ``gh`` calls of the
platform probe. The briefing, with or without ``--boot``, probes each template
``allowedDomains`` entry, queries the dependency advisories and, when the
installed Claude Code version is neither the measured one nor a recorded one,
runs ``verify_sandbox_cli.py``.

With ``--boot``: run drift → claim → probe → sync → bridge, then print the
briefing. A final advisory step runs ``install_lock.py check`` and, when the
venv's recorded requirement set is stale, adds a finding naming the reinstall
command; it never changes the exit code (``KI-053-1``, Sprint 054 ``D12``). A
second advisory step compares ``claude --version`` with the ``Measuring CLI``
row of ``rules/project_topology.md`` section 4 and, on mismatch, names the
sandbox matrices to re-measure; it never changes the exit code either (Sprint
056 ``D17``). Drift exit ``2`` propagates and skips claim (Sprint 039 B1). In
submodule mode the host-scoped sub-scripts (drift, claim, probe) run with cwd at
the host root, not the ``.agents`` checkout, so drift is measured against the
host's git history and the host anchor is the one claimed (``F-BOOT-2`` for
claim/probe, Sprint 044; ``D8`` for ``detect_drift.py``, Sprint 047).
``sync_agents_pin.py`` stays framework-scoped — it pins the ``.agents``
submodule. The briefing's own read of ``docs/active_state.json`` is scoped the
same way, through ``anchor_root()`` (``D8``, Sprint 047), so a briefing run
inside a host reports the host anchor rather than the framework one.

The bridge step asks ``scripts/bridge_state.py`` whether **this** target's
mirror is missing or diverged, for every target rather than for Cursor alone
(Sprint 041). It never inspects or touches the other harness's tree. In a host,
an intact ``claude`` mirror whose lock is behind ``HEAD`` is reinstalled, and a
``cursor`` install is withheld when it would delete files under ``.cursor/``, or
when ``.cursor`` or one of its ``rules``, ``commands`` or ``agents`` entries is a
link; each case ends in an advisory instead of a hard stop.

invoked_by: workflows/start_workflow.md, make session-start, commands/start.md

Usage:
    python3 .agents/scripts/session_start.py --boot --tool cursor   # from a host root
    python3 scripts/session_start.py --boot --tool cursor           # in the nucleus
    python3 scripts/session_start.py                                # briefing only

Exit codes:
    0 — briefing printed (no --boot), or boot completed (including bridge
        PermissionError advisory — Sprint 040 for `.cursor`, Sprint 044 for
        the `.claude` mirror too), or with an advisory for a host `claude`
        reinstall that failed or a host `cursor` install that was withheld
    2 — drift requires reconcile, claim refused, pin sync stop (exit 2 of
        ``sync_agents_pin.py``; its docstring lists the causes),
        non-permission install failure of a missing or diverged mirror,
        bridge lock refresh failure (``git rev-parse HEAD`` fails in
        ``_refresh_bridge_lock``; a denied or refused write does not stop the
        boot), or the drift, claim or pin sync script is missing (RA-11)
"""

from __future__ import annotations

import argparse
import json
import logging
import re
import ssl
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

# Ahead of every other entry, so a `hooks` package or a module of the same name
# on PYTHONPATH, the host's included, is not imported instead.
sys.path[:0] = [str(Path(__file__).resolve().parent.parent),
                str(Path(__file__).resolve().parent)]

from _mode import is_nucleus
from bridge_state import bridge_stale
from bridge_state import lock_stale as _bridge_lock_stale
from cursor_adapter import expected_cursor_agent_names, expected_cursor_rule_names
from install import (
    BRIDGE_WRITE_DENIED,
    EXCLUSION_REFUSED,
    HOST_FILE_REFUSED,
    install_command,
)
from session_state import TITLE_PREFIX, chat_title
from upstream_intake import intake_lines

from hooks import safe_write

LOGGER = logging.getLogger("session_start")
LINE_CAP = 80
DRIFT_OUTPUT_LINES = 15
TRUNCATION_MARK = "… truncated (session_start line cap)"
CLI_VERSION_TIMEOUT_SECONDS = 10
ADVISORY_CHECK_TIMEOUT_SECONDS = 60
ADVISORY_OUTPUT_LINES = 5
BRANCH_READ_TIMEOUT_SECONDS = 10
DOMAIN_PROBE_TIMEOUT_SECONDS = 5
REFUSAL_SIGNATURE = "Tunnel connection failed: 403"
CLI_VERIFIED_RECORD = ".agent_state/sandbox_cli_verified.json"
MEASURING_CLI_RE = re.compile(
    r"^\|\s*\*\*Measuring CLI\*\*\s*\|\s*Claude Code (\d+(?:\.\d+)+)\b", re.MULTILINE
)
SANDBOX_MATRICES = (
    "docs/sprints/056-core-pipeline/SANDBOX_ENUMERATION.md",
    "docs/sprints/055-core-pipeline/SANDBOX_MEASUREMENT.md",
)


def repo_root() -> Path:
    """Repository root as the parent of ``scripts/`` (nucleus-friendly)."""
    return Path(__file__).resolve().parent.parent


def anchor_root() -> Path:
    """Base directory the session anchor (``docs/active_state.json``) is read from.

    The briefing must read the same anchor the boot sequence writes. Boot's
    anchor-writing sub-scripts are host-scoped (``_anchor_cwd``): in submodule
    mode the live anchor is the superproject's at
    ``<host>/docs/active_state.json`` — one level above the ``.agents`` checkout —
    while the nucleus copy at that path is gitignored. In nucleus mode the
    framework *is* the work and its own anchor at ``repo_root()`` is correct.
    This mirrors the ``F-BOOT-2`` write scoping (Sprint 044) onto the read path,
    for the same reason ``scripts/detect_drift.py`` anchors on the cwd rather
    than ``scripts/_root.py``: the subject is the project being worked, not the
    framework.

    Returns:
        Path: ``repo_root()`` in nucleus mode, its parent (the host root) in
        submodule mode.
    """
    base = repo_root()
    return base if is_nucleus() else base.parent


def load_anchor(root: Path) -> dict[str, object] | None:
    path = root / "docs" / "active_state.json"
    if not path.is_file():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        return None
    return data if isinstance(data, dict) else None


def _anchor_branch() -> str | None:
    """Read the branch of the project that holds the anchor (`anchor_root`).

    Returns:
        str | None: The branch name; None on a detached HEAD or when git
            cannot answer, which is logged and never stops the boot.
    """
    try:
        proc = subprocess.run(
            ["git", "branch", "--show-current"],
            cwd=str(anchor_root()),
            capture_output=True,
            text=True,
            check=False,
            timeout=BRANCH_READ_TIMEOUT_SECONDS,
        )
    except Exception as exc:  # noqa: BLE001 - fault boundary: the title is advisory
        LOGGER.warning("chat title: cannot read the branch: %s", exc)
        return None
    if proc.returncode != 0:
        return None
    return proc.stdout.removesuffix("\n") or None


def _chat_title_lines(state: dict[str, object] | None) -> list[str]:
    """Format the `Chat title:` briefing line (D16).

    Args:
        state: The anchor, or None.

    Returns:
        list[str]: One line, or none when the branch carries no title.
    """
    title = chat_title(_anchor_branch(), state)
    return [] if title is None else [f"{TITLE_PREFIX}{title}"]


def section_anchor(state: dict[str, object] | None) -> list[str]:
    lines = ["## Session / anchor"]
    if state is None:
        lines.append("docs/active_state.json: absent or unreadable")
        return lines
    sprint = state.get("current_sprint")
    sprint_id: object = "(none)"
    if isinstance(sprint, dict):
        sprint_id = sprint.get("id", "(none)")
    lines.extend(
        [
            f"status: {state.get('status', '(none)')}",
            f"session_id: {state.get('session_id', '(none)')}",
            f"current_sprint.id: {sprint_id}",
            f"session_tool: {state.get('session_tool', '(none)')}",
            f"delegation_mode: {state.get('delegation_mode', '(none)')}",
        ]
    )
    return lines


def section_drift(root: Path) -> list[str]:
    lines = ["## Drift"]
    script = root / "scripts" / "detect_drift.py"
    if not script.is_file():
        lines.append("scripts/detect_drift.py: missing")
        return lines
    try:
        proc = subprocess.run(
            [sys.executable, str(script)],
            cwd=str(_anchor_cwd(root)),
            capture_output=True,
            text=True,
            check=False,
        )
    except OSError as exc:
        lines.append(f"detect_drift failed to spawn: {exc}")
        return lines
    lines.append(f"exit: {proc.returncode}")
    combined = (proc.stdout or "") + (proc.stderr or "")
    body = [ln for ln in combined.splitlines() if ln.strip()]
    if not body:
        lines.append("(no output)")
        return lines
    for ln in body[:DRIFT_OUTPUT_LINES]:
        lines.append(ln[:200])
    if len(body) > DRIFT_OUTPUT_LINES:
        lines.append(f"… ({len(body) - DRIFT_OUTPUT_LINES} more drift lines omitted)")
    return lines


def section_upstream(root: Path) -> list[str]:
    """Summarise the upstream register and, in the nucleus, the intake queue.

    The channel A queue (``upstream_intake.py``, Sprint 058 plan D2) prints
    only the fields that fully match its token grammar. A token can still
    carry words the host chose; the triage reads it as data. Any exception
    from the queue costs one ``unreadable (<ExcType>)`` line, never the boot;
    the type name is printed and the message, which can quote host text, is
    not.

    Args:
        root: Framework root.

    Returns:
        list[str]: Section lines.
    """
    lines = ["## Open upstream findings", *_findings_summary(root)]
    if is_nucleus():
        try:
            lines += intake_lines(root)[0]
        except Exception as exc:  # noqa: BLE001 - the boot must survive any intake fault
            lines.append(f"intake queue (channel A): unreadable ({type(exc).__name__})")
    return lines


def _findings_summary(root: Path) -> list[str]:
    lines: list[str] = []
    path = root / "docs" / "audits" / "UPSTREAM_FINDINGS_FROM_HOSTS.md"
    if not path.is_file():
        lines.append(
            "UPSTREAM_FINDINGS_FROM_HOSTS.md absent — "
            "see Status tables; open set empty as of last closed sprint"
        )
        return lines
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        lines.append(f"unreadable: {exc}")
        return lines
    except UnicodeDecodeError as exc:
        # The type name only: the message quotes a byte of the file.
        lines.append(f"unreadable: {type(exc).__name__}")
        return lines
    file_lines = text.count("\n") + (0 if text.endswith("\n") or not text else 1)
    open_entries = _open_entry_count(text)
    lines.append(f"file lines: {file_lines} — do not load full UPSTREAM at start")
    lines.append(f"open entries (### - [ ]): {open_entries}")
    return lines


_OPEN_ENTRY = re.compile(r"^### - \[ \]", re.MULTILINE)


def _open_entry_count(text: str) -> int:
    r"""Count open findings by their canonical per-entry marker.

    ``### - [ ]`` opens a finding's heading; ``### - [x]`` closes one. The
    prior counter summed ``| **Still open**`` table rows from the Status
    table with the highest sprint id — a snapshot that names several
    findings in one row, so Sprint 051 left it reporting `1` against `6`
    open entries (S052-3). Counting the heading marker directly matches
    ``grep -c '^### - \[ \]'``, the reproduce command this defect was filed
    against, and needs no Status table at all.

    Args:
        text: Full contents of UPSTREAM_FINDINGS_FROM_HOSTS.md.

    Returns:
        int: Number of lines matching ``^### - \[ \]``.
    """
    return len(_OPEN_ENTRY.findall(text))


def _cursor_author_model(data: object) -> object:
    """``tiers.author.cursor.model`` from a parsed ``model_tiers.json``.

    Args:
        data: Parsed JSON contents of ``config/model_tiers.json``.

    Returns:
        object: The model name, or ``"(unset)"`` when any step of the path
            is absent or not the expected shape.
    """
    tiers = data.get("tiers") if isinstance(data, dict) else None
    author = tiers.get("author") if isinstance(tiers, dict) else None
    cursor = author.get("cursor") if isinstance(author, dict) else None
    return cursor.get("model", "(unset)") if isinstance(cursor, dict) else "(unset)"


def section_chat_vs_map(root: Path) -> list[str]:
    lines = ["## Chat vs map (Cursor tiers)"]
    path = root / "config" / "model_tiers.json"
    if not path.is_file():
        lines.append("config/model_tiers.json: missing")
        return lines
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        lines.append(f"unreadable: {exc}")
        return lines
    except UnicodeDecodeError as exc:
        # The type name only: the message quotes bytes of the file.
        lines.append(f"unreadable: {type(exc).__name__}")
        return lines
    lines.append(f"map author (cursor): {_cursor_author_model(data)}")
    lines.append(
        "Applied chat model may differ from the map — run `make cursor-tiers`."
    )
    return lines


def build_briefing(root: Path, tool: str | None = None) -> list[str]:
    """Assemble the briefing, including only the sections this tool needs.

    Args:
        root: Framework checkout — locates the scripts, and the framework-owned
            paths the upstream-findings and model-tier sections read. The drift
            section also takes ``root`` to find ``detect_drift.py``, but runs it
            with cwd at ``_anchor_cwd(root)`` so a host briefing measures the
            host's git history (``D8``). The anchor section reads
            ``docs/active_state.json`` from ``anchor_root()`` instead, so a host
            briefing reports the host anchor.
        tool: Harness this session claimed. ``None`` falls back to the
            anchor's ``session_tool``, which is what a briefing-only run reads.

    Returns:
        list[str]: Briefing lines, before the line cap is applied.
    """
    state = load_anchor(anchor_root())
    effective = tool or (state or {}).get("session_tool")
    # Readiness lines go right after the title so `apply_line_cap` never cuts
    # them (RV-445); the W-02 domain probe lands in the same slot.
    parts: list[str] = [
        "# /start briefing",
        *_chat_title_lines(state),
        *_cli_version_notes(root),
        *_sandbox_domain_notes(root),
        "",
        *section_anchor(state),
        "",
        *section_drift(root),
        "",
        *section_upstream(root),
        "",
        *_dependency_advisory_notes(root),
    ]
    # `make cursor-tiers` is a Cursor instrument; proposing it to a session
    # that does not run Cursor is noise the briefing's line cap pays for.
    if effective == "cursor":
        parts.extend(["", *section_chat_vs_map(root)])
    return parts


def apply_line_cap(lines: list[str], cap: int = LINE_CAP) -> list[str]:
    if len(lines) <= cap:
        return lines
    kept = lines[: cap - 1]
    kept.append(TRUNCATION_MARK)
    return kept


def _run_script(
    root: Path, relative: str, *args: str, cwd: Path | None = None
) -> int:
    script = root / relative
    if not script.is_file():
        print(f"boot: missing {relative}", file=sys.stderr)
        return 2
    proc = subprocess.run(
        [sys.executable, str(script), *args],
        cwd=str(cwd if cwd is not None else root),
        check=False,
    )
    return int(proc.returncode)


def _run_install_lock(root: Path) -> int:
    """Exit code of ``install_lock.py check`` against ``root`` (output captured).

    Args:
        root: The ``.agents`` checkout.

    Returns:
        int: The script's exit code; ``2`` when the script is absent.
    """
    script = root / "scripts" / "install_lock.py"
    if not script.is_file():
        return 2
    proc = subprocess.run(
        [sys.executable, str(script), "check", "--root", str(root)],
        capture_output=True,
        text=True,
        check=False,
    )
    return int(proc.returncode)


def _install_lock_notes(root: Path) -> list[str]:
    """Advisory finding when the installed requirement set is stale.

    Args:
        root: The ``.agents`` checkout.

    Returns:
        list[str]: One advisory line naming the fix, or empty when current.
    """
    if _run_install_lock(root) == 0:
        return []
    prefix = "" if is_nucleus() else ".agents/"
    note = (
        "Readiness finding (advisory): installed.lock is stale or absent — run "
        f"`{prefix}venv_skillopt/bin/python -m pip install -r {prefix}requirements-core.txt` "
        f"then `python3 {prefix}scripts/install_lock.py write`."
    )
    return [note]


def _measured_cli_version(root: Path) -> tuple[str | None, str]:
    """Version in the ``Measuring CLI`` row of ``rules/project_topology.md`` section 4.

    Args:
        root: The ``.agents`` checkout (framework root).

    Returns:
        tuple[str | None, str]: The version (e.g. ``2.1.119``) and an empty
        reason, or None and the reason the file or the row is unreadable.
    """
    try:
        text = (root / "rules" / "project_topology.md").read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        return None, f"read failed: {exc}"
    match = MEASURING_CLI_RE.search(text)
    return (match.group(1), "") if match else (None, "row not found")


def _installed_cli_version() -> tuple[str | None, str]:
    """First token of ``claude --version``, run without a shell and with a timeout.

    Returns:
        tuple[str | None, str]: The version (e.g. ``2.1.119``) and an empty
        reason, or None and the reason when the binary is absent, times out,
        exits non-zero or prints nothing.
    """
    try:
        proc = subprocess.run(
            ["claude", "--version"],
            capture_output=True,
            text=True,
            check=False,
            timeout=CLI_VERSION_TIMEOUT_SECONDS,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        return None, str(exc)
    tokens = proc.stdout.split()
    if proc.returncode != 0 or not tokens:
        return None, f"exit {proc.returncode}, no version printed"
    return tokens[0], ""


def _cli_already_verified(root: Path, installed: str) -> bool:
    """Whether ``installed`` is a key of the per-machine verified record.

    Args:
        root: The ``.agents`` checkout (framework root).
        installed: Installed CLI version.

    Returns:
        bool: True only when the record parses to an object holding the version.
    """
    try:
        data = json.loads((_anchor_cwd(root) / CLI_VERIFIED_RECORD).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return False
    return isinstance(data, dict) and installed in data


def _cli_not_measurable(installed: str, measured: str, reason: str, prefix: str) -> list[str]:
    """Advisory line for a verification that could not produce a result.

    Args:
        installed: Installed CLI version.
        measured: Version in the ``Measuring CLI`` row.
        reason: Why the verification gave no result.
        prefix: ``""`` in the nucleus, ``.agents/`` in a host.

    Returns:
        list[str]: One advisory line carrying ``not measurable``.
    """
    return [(
        f"Readiness finding (advisory): Claude Code {installed} is not the measuring CLI "
        f"{measured} (`{prefix}rules/project_topology.md` section 4) — sandboxed column "
        f"not measurable ({reason})."
    )]


def _cli_verification_notes(root: Path, installed: str, measured: str, prefix: str) -> list[str]:
    """Run ``verify_sandbox_cli.py --record`` and turn its exit into briefing lines.

    Args:
        root: The ``.agents`` checkout (framework root).
        installed: Installed CLI version, different from ``measured``.
        measured: Version in the ``Measuring CLI`` row.
        prefix: ``""`` in the nucleus, ``.agents/`` in a host.

    Returns:
        list[str]: Exit 0 an info line; exit 1 an advisory naming the differing
        cases and both matrices; exit 2, a timeout or a launch failure an
        advisory with ``not measurable`` and the reason.
    """
    script = root / "scripts" / "verify_sandbox_cli.py"
    if not script.is_file():
        return _cli_not_measurable(installed, measured, f"`{prefix}scripts/verify_sandbox_cli.py` is missing", prefix)
    try:
        proc = subprocess.run(
            [sys.executable, str(script), "--record", CLI_VERIFIED_RECORD],
            cwd=str(_anchor_cwd(root)),
            capture_output=True,
            text=True,
            check=False,
            timeout=ADVISORY_CHECK_TIMEOUT_SECONDS,
        )
    except Exception as exc:  # noqa: BLE001 - fault boundary: the check is advisory
        LOGGER.warning("sandbox CLI verification failed: %s", exc)
        return _cli_not_measurable(installed, measured, f"{type(exc).__name__}", prefix)
    lines = [ln.strip() for ln in proc.stdout.splitlines() if ln.strip()]
    if proc.returncode == 0:
        return [(
            f"CLI re-measure: Claude Code {installed} sandboxed column verified by "
            f"`{prefix}scripts/verify_sandbox_cli.py`; unsandboxed column last measured on {measured}."
        )]
    if proc.returncode == 1:
        cases = ", ".join(ln.split(":", 1)[0] for ln in lines if "DIFFERS" in ln) or "unnamed case"
        matrices = " and ".join(f"`{prefix}{m}`" for m in SANDBOX_MATRICES)
        return [(
            f"Readiness finding (advisory): Claude Code {installed} is not the measuring CLI "
            f"{measured} (`{prefix}rules/project_topology.md` section 4) — sandboxed cases "
            f"differing: {cases}; re-measure {matrices}."
        )]
    reason = lines[-1].removeprefix("not measurable: ") if lines else f"exit {proc.returncode}"
    return _cli_not_measurable(installed, measured, reason, prefix)


def _cli_version_notes(root: Path) -> list[str]:
    """Advisory finding when the installed Claude Code is not the measuring CLI.

    The sandbox claims of ``rules/project_topology.md`` section 4 hold for the
    CLI version they were measured on (Sprint 056 ``D17``). A version that
    differs from the row and is absent from ``.agent_state/sandbox_cli_verified.json``
    is verified by ``verify_sandbox_cli.py`` (Sprint 060 ``D24``).

    Args:
        root: The ``.agents`` checkout (framework root).

    Returns:
        list[str]: Advisory or info lines; empty when the installed version
        equals the row or is already recorded.
    """
    prefix = "" if is_nucleus() else ".agents/"
    measured, reason = _measured_cli_version(root)
    if measured is None:
        return [(
            "Readiness finding (advisory): CLI re-measure check skipped — no readable "
            f"`Measuring CLI` row in `{prefix}rules/project_topology.md` section 4 ({reason})."
        )]
    installed, reason = _installed_cli_version()
    if installed is None:
        return [(
            "Readiness finding (advisory): CLI re-measure check skipped — "
            f"`claude --version` is unavailable ({reason})."
        )]
    if installed == measured or _cli_already_verified(root, installed):
        return []
    return _cli_verification_notes(root, installed, measured, prefix)


def _open_domain(domain: str) -> None:
    """Open ``https://<domain>/`` through the environment proxy and close it.

    Args:
        domain: Host name from the template ``allowedDomains`` list.

    Raises:
        OSError: On any connection, proxy, TLS or timeout failure (``URLError``,
            ``HTTPError``, ``ssl.SSLError`` and ``TimeoutError`` are subclasses).
    """
    with urllib.request.urlopen(
        f"https://{domain}/", timeout=DOMAIN_PROBE_TIMEOUT_SECONDS
    ):
        return


def _probe_domain(domain: str) -> str | None:
    """Classify one template domain as seen from this sandbox (Sprint 060 ``D25 b``).

    A domain is refused only when the proxy rejects the CONNECT: an ``OSError``
    whose text contains ``Tunnel connection failed: 403``. Any HTTP response
    (``HTTPError``, 4xx and 5xx included) and any TLS or certificate error
    after the tunnel opened mean reached, because an interpreter without a CA
    store fails verification on a domain the proxy allows. TLS verification is
    never disabled. A timeout or any other error is not measurable.

    Args:
        domain: Host name from the template ``allowedDomains`` list.

    Returns:
        str | None: ``None`` when reached, ``"refused"`` when the proxy
        rejected the tunnel, otherwise ``"not measurable: <reason>"``.
    """
    try:
        _open_domain(domain)
    except urllib.error.HTTPError:
        return None
    except Exception as exc:  # noqa: BLE001 - fault boundary: the probe is advisory
        if REFUSAL_SIGNATURE in str(exc):
            return "refused"
        reason = getattr(exc, "reason", exc)
        if isinstance(exc, ssl.SSLError) or isinstance(reason, ssl.SSLError):
            return None
        return f"not measurable: {type(exc).__name__}: {exc}"
    return None


def _user_scope_domains() -> tuple[list[str] | None, str | None]:
    """Read only ``sandbox.network.allowedDomains`` of ``~/.claude/settings.json``.

    Args:
        None.

    Returns:
        tuple[list[str] | None, str | None]: ``(list, None)`` when the file defines
        its own list; ``(None, None)`` when the file or the list is absent;
        ``(None, reason)`` when the file cannot be read or parsed.
    """
    path = Path.home() / ".claude" / "settings.json"
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        network = data.get("sandbox", {}).get("network", {})
        domains = network.get("allowedDomains")
    except FileNotFoundError:
        return None, None
    except Exception as exc:  # noqa: BLE001 - fault boundary: the check is advisory
        return None, f"{type(exc).__name__}: {exc}"
    if isinstance(domains, list):
        return [str(item) for item in domains], None
    return None, None


def _template_domains(root: Path) -> tuple[list[str], str | None]:
    """Read ``sandbox.network.allowedDomains`` of the template ``claude/settings.hooks.json``.

    Args:
        root: The ``.agents`` checkout (framework root).

    Returns:
        tuple[list[str], str | None]: The domains and ``None``, or ``[]`` and the reason.
    """
    try:
        data = json.loads((root / "claude" / "settings.hooks.json").read_text(encoding="utf-8"))
        domains = data["sandbox"]["network"]["allowedDomains"]
        if not isinstance(domains, list):
            raise TypeError("allowedDomains is not a list")
    except Exception as exc:  # noqa: BLE001 - fault boundary: the check is advisory
        return [], f"{type(exc).__name__}: {exc}"
    return [str(item) for item in domains], None


def _sandbox_domain_notes(root: Path) -> list[str]:
    """Advisory findings for template domains the sandbox proxy refuses (``D25 b``, KI-060-37).

    Opens each template domain in sequence (5 s timeout each) and reports the
    refused ones. When ``~/.claude/settings.json`` defines its own
    ``allowedDomains`` without a refused domain, the line says so. Makes no
    claim about which scope wins.

    Args:
        root: The ``.agents`` checkout (framework root).

    Returns:
        list[str]: One line per refused domain, plus one ``not measurable`` line
        per unmeasurable domain or unreadable settings file.
    """
    head = "Readiness finding (advisory): sandbox"
    prefix = "" if is_nucleus() else ".agents/"
    domains, reason = _template_domains(root)
    if reason is not None:
        return [f"{head} domain check not measurable — `{prefix}claude/settings.hooks.json` ({reason})."]
    results = [(domain, _probe_domain(domain)) for domain in domains]
    refused = [domain for domain, result in results if result == "refused"]
    lines = [
        f"{head} domain check not measurable for {domain} ({result.removeprefix('not measurable: ')})."
        for domain, result in results
        if result not in (None, "refused")
    ]
    if not refused:
        return lines
    user_list, user_reason = _user_scope_domains()
    if user_reason is not None:
        lines.append(f"{head} domain check not measurable for ~/.claude/settings.json ({user_reason}).")
    for domain in refused:
        line = f"{head} refuses template domain {domain}"
        if user_list is not None and domain not in user_list:
            line += " — absent from the user-scope allowedDomains in ~/.claude/settings.json"
        lines.append(f"{line}.")
    return lines


def _advisory_output_lines(text: str) -> list[str]:
    """Non-blank lines of ``text``, capped at ``ADVISORY_OUTPUT_LINES``.

    Args:
        text: Combined stdout and stderr of the advisory check.

    Returns:
        list[str]: Stripped lines, with a final ``...`` entry when cut.
    """
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    if len(lines) > ADVISORY_OUTPUT_LINES:
        return [*lines[:ADVISORY_OUTPUT_LINES], "..."]
    return lines


def _dependency_advisory_notes(root: Path) -> list[str]:
    """Advisory finding from ``check_dependency_advisories.py`` (Sprint 060 ``D13``).

    The script lives under the framework root (``scripts/`` in the nucleus,
    ``.agents/scripts/`` in a host), so a host checks the framework's own pins:
    Dependabot does not scan submodules. Every failure is a warning, never a
    boot stop.

    Args:
        root: The ``.agents`` checkout (framework root).

    Returns:
        list[str]: One line when no advisory exists; otherwise a warning line
        followed by the script's own output lines.
    """
    prefix = "" if is_nucleus() else ".agents/"
    script = root / "scripts" / "check_dependency_advisories.py"
    head = "Readiness finding (advisory): dependency advisories"
    try:
        if not script.is_file():
            return [f"{head} — `{prefix}scripts/check_dependency_advisories.py` is missing."]
        proc = subprocess.run(
            [sys.executable, str(script), "--check", "--root", str(root)],
            capture_output=True,
            text=True,
            check=False,
            timeout=ADVISORY_CHECK_TIMEOUT_SECONDS,
        )
    except Exception as exc:  # noqa: BLE001 - fault boundary: the check is advisory
        LOGGER.warning("dependency advisory check failed: %s", exc)
        return [f"{head} — check did not complete ({type(exc).__name__}: {exc})."]
    if proc.returncode == 0:
        return ["Dependency advisories: none found for the framework pins."]
    output = _advisory_output_lines(f"{proc.stdout}\n{proc.stderr}")
    return [f"{head} — exit {proc.returncode}:", *(f"  {line}" for line in output)]


def _anchor_cwd(root: Path) -> Path:
    """Directory the host-scoped boot sub-scripts must resolve their paths against.

    ``session_state.py``, ``session_probe.py`` and ``detect_drift.py`` are
    host-scoped: they resolve ``docs/active_state.json`` — and, for
    ``detect_drift.py``, the git history and ``CHANGELOG.md`` it compares —
    relative to the process cwd. In nucleus mode the framework *is* the work, so
    ``root`` (the ``.agents`` checkout) is correct. In submodule mode the work is
    the superproject and its anchor lives at ``<host>/docs/active_state.json`` —
    one level above ``root`` — so running them at ``root`` claimed the gitignored
    nucleus anchor and left the host session unclaimed (``F-BOOT-2`` for
    claim/probe, Sprint 044), and measured drift against the framework's git
    history instead of the host's (``D8``, Sprint 047). ``sync_agents_pin.py``
    alone stays at ``root``: it pins the ``.agents`` submodule and is
    framework-scoped by design.

    Args:
        root: The ``.agents`` checkout (``repo_root()``).

    Returns:
        Path: ``root`` in nucleus mode, ``root.parent`` in submodule mode.
    """
    return root if is_nucleus() else root.parent


def _bridge_target(tool: str) -> str | None:
    if tool == "cursor":
        return "cursor"
    if tool == "claude-code":
        return "claude"
    return None


def _lock_path(root: Path, target: str) -> Path:
    return root / f".bridge_{target}.lock"


def _lock_stale(root: Path, target: str) -> bool:
    """True when this target's lock is absent or behind ``HEAD``."""
    return _bridge_lock_stale(root, target)


def _refresh_bridge_lock(root: Path, target: str) -> int:
    """Write ``.bridge_<target>.lock`` to ``HEAD`` without reinstalling the mirror.

    Args:
        root: Framework checkout holding the lock.
        target: ``claude`` or ``cursor``.

    Returns:
        int: ``2`` when ``HEAD`` cannot be read; ``0`` otherwise, also when the
        write is denied or refused.
    """
    proc = subprocess.run(
        ["git", "rev-parse", "HEAD"],
        cwd=str(root),
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0 or not proc.stdout.strip():
        print(
            "boot: cannot refresh bridge lock (git rev-parse failed).",
            file=sys.stderr,
        )
        return 2
    commit = proc.stdout.strip()
    lock = _lock_path(root, target)
    try:
        safe_write.replace_bytes(lock.name, (commit + "\n").encode("utf-8"), root=root)
    except safe_write.Refused:
        print(
            f"boot: cannot write {lock}: it is a link or not a regular file; delete it.",
            file=sys.stderr,
        )
        return 0
    except PermissionError:
        refresher = (
            "the unsandboxed SessionStart hook refreshes it"
            if target == "claude"
            else f"run `{install_command(target, is_nucleus())}` outside the sandbox to refresh it"
        )
        print(f"boot: cannot write {lock} (permission denied); {refresher}.", file=sys.stderr)
        return 0
    print(f"boot: bridge lock refreshed to {commit[:12]} (content fresh).")
    return 0


def _run_bridge_install(root: Path, target: str) -> tuple[int, str]:
    installer = root / "scripts" / "install.py"
    if not installer.is_file():
        msg = "boot: scripts/install.py missing"
        print(msg, file=sys.stderr)
        return 2, msg
    proc = subprocess.run(
        [sys.executable, str(installer), "--target", target],
        cwd=str(root),
        capture_output=True,
        text=True,
        check=False,
    )
    combined = (proc.stdout or "") + (proc.stderr or "")
    if proc.stdout:
        sys.stdout.write(proc.stdout)
    if proc.stderr:
        sys.stderr.write(proc.stderr)
    return int(proc.returncode), combined


_MIRROR_MARKER = {"cursor": ".cursor", "claude": ".claude"}


def _bridge_permission_denied(output: str, target: str) -> bool:
    """True when ``target``'s bridge install failed only for lack of write access.

    Recognises both shapes the install path can produce: the rendered
    ``bridge: permission denied on .<mirror>`` line that ``cursor_adapter.py``
    raises, and a raw ``PermissionError`` traceback naming the mirror directory
    — which is what ``install.py`` yields when it cannot write
    ``<host>/.claude/settings.json`` under an agent sandbox. Until Sprint 044
    this matched ``.cursor`` alone, so a denied ``claude``-target install fell
    through to the hard-stop branch (``F-BOOT-1``); Sprint 041 had generalised
    ``bridge_stale`` to every target but left this predicate behind.

    Args:
        output: Combined stdout+stderr captured from the install attempt.
        target: ``claude`` or ``cursor`` — selects the mirror marker to match.

    Returns:
        bool: True when the failure is a permission denial on this target's
        mirror, False for any other failure (or an unknown target).
    """
    marker = _MIRROR_MARKER.get(target)
    if marker is None:
        return False
    lowered = output.lower()
    if f"bridge: permission denied on {marker}" in lowered:
        return True
    return "permissionerror" in lowered and marker in lowered


def _advise(note: str) -> tuple[int, list[str]]:
    """Print ``note`` to stderr and return it as a non-blocking triage result."""
    print(note, file=sys.stderr)
    return 0, [note]


def _install_failure_cause(code: int, output: str) -> str:
    """One-line cause of a failed ``claude`` bridge install, for the advisory."""
    if code == BRIDGE_WRITE_DENIED or _bridge_permission_denied(output, "claude"):
        return "permission denied on the `claude` mirror"
    if code == EXCLUSION_REFUSED and "excludedCommands" in output:
        return (
            "refused: the host's Claude Code settings carry sandbox.excludedCommands "
            "entries, remove them first"
        )
    if code == HOST_FILE_REFUSED:
        return (
            "the install can be incomplete: a path is a link, a hard link, not a regular "
            "file or directory, or denied by permissions, and what a refused directory such "
            "as `.claude` holds was not installed; the `Not written:` line above names it"
        )
    lines = [line.strip() for line in output.splitlines() if line.strip()]
    last = lines[-1][:200] if lines else "no output"
    return f"exit {code}: {last}"


def _reinstall_for_new_commit(root: Path) -> tuple[int, list[str]]:
    """Host ``claude`` bridge, intact mirror, lock behind ``HEAD``: run the installer.

    The installer writes the lock when it succeeds. Any failure leaves the lock
    unwritten, so the next session retries, and never stops the boot.

    Args:
        root: Framework checkout.

    Returns:
        tuple[int, list[str]]: ``0`` and the advisory naming the cause, if any.
    """
    try:
        code, output = _run_bridge_install(root, "claude")
        if code == 0:
            return 0, []
        cause = _install_failure_cause(code, output)
    except Exception as exc:  # noqa: BLE001 - fault boundary: the mirror is intact
        LOGGER.warning("claude bridge reinstall failed: %s: %s", type(exc).__name__, exc)
        cause = f"{type(exc).__name__}: {exc}"
    return _advise(
        f"⚠️  Bridge: `claude` reinstall for the new .agents commit failed ({cause}). "
        f"Run `{install_command('claude', False)}` outside the agent sandbox."
    )


def _cursor_prunable_files(root: Path, host_dir: Path) -> list[str]:
    """Files under ``.cursor/`` that an install without a profile would delete.

    Mirrors the filter of ``cursor_adapter._prune_dir``: regular files directly
    in each directory, with its suffix, named outside the framework's set.

    Args:
        root: Framework checkout the expected names come from.
        host_dir: Host root holding ``.cursor/``.

    Returns:
        list[str]: Host-relative paths, sorted within each directory.
    """
    expected = (
        ("commands", ".md", {src.name for src in (root / "commands").glob("*.md")}),
        ("rules", ".mdc", expected_cursor_rule_names(root / "rules")),
        ("agents", ".md", expected_cursor_agent_names(root / "agents")),
    )
    found: list[str] = []
    for sub, suffix, names in expected:
        directory = host_dir / ".cursor" / sub
        if not directory.is_dir():
            continue
        found.extend(
            f".cursor/{sub}/{path.name}"
            for path in sorted(directory.iterdir())
            if path.is_file() and path.suffix == suffix and path.name not in names
        )
    return found


def _cursor_link_note(host_dir: Path) -> str | None:
    """Advisory for a linked ``.cursor`` directory or mirror subdirectory.

    It only selects the advisory; ``hooks/safe_write.py`` is what refuses the
    writes through a link.

    Args:
        host_dir: Host root holding ``.cursor/``.

    Returns:
        str | None: None when none of the four entries is a link, whatever its
        target; else the advisory naming the first link found.
    """
    for name in (".cursor", ".cursor/rules", ".cursor/commands", ".cursor/agents"):
        if (host_dir / name).is_symlink():
            return (
                f"⚠️  Bridge: `cursor` install not run: `{name}` is a link. "
                f"Delete the link `{name}`, then start the session again."
            )
    return None


def _cursor_withheld_note(root: Path, host_dir: Path) -> str | None:
    """Advisory replacing a host ``cursor`` install that must not run.

    Args:
        root: Framework checkout.
        host_dir: Host root holding ``.cursor/``.

    Returns:
        str | None: None when the install may run; else the advisory: for a
        link (checked first, before any file is counted), for files the install
        would delete, or for a set of files that could not be computed.
    """
    link_note = _cursor_link_note(host_dir)
    if link_note:
        return link_note
    try:
        found = _cursor_prunable_files(root, host_dir)
    except Exception as exc:  # noqa: BLE001 - fault boundary: unknown set, no install
        LOGGER.warning("cursor prune check failed: %s: %s", type(exc).__name__, exc)
        reason = f"cannot compute what it would delete ({type(exc).__name__}: {exc})"
        files = "each file under .cursor/commands, rules and agents"
    else:
        if not found:
            return None
        reason = f"it would delete {', '.join(found)}"
        files = "each file named above"
    return (
        f"⚠️  Bridge: `cursor` install not run: {reason}. To install, run "
        f"`{install_command('cursor', False)}`, adding `--profile-path <path>` when "
        f"the host uses a profile. That command deletes {files} that the profile "
        "does not supply and overwrites .cursor/mcp.json."
    )


def _install_broken_mirror(root: Path, target: str) -> tuple[int, list[str]]:
    """Install a missing or diverged mirror; a denied write is advisory only.

    Args:
        root: Framework checkout.
        target: ``claude`` or ``cursor``.

    Returns:
        tuple[int, list[str]]: ``2`` on any other install failure.
    """
    install_rc, install_out = _run_bridge_install(root, target)
    if install_rc == 0:
        return 0, []
    if install_rc == HOST_FILE_REFUSED:
        return _advise(
            f"⚠️  Bridge: the `{target}` install can be incomplete: a path is a link, a hard "
            "link, not a regular file or directory, or denied by permissions, and what a "
            "refused directory such as `.claude` holds was not installed; the `Not written:` "
            "line above names it and the remedy."
        )
    denied = install_rc == BRIDGE_WRITE_DENIED or _bridge_permission_denied(
        install_out, target
    )
    if not denied:
        print(
            f"boot: bridge install --target {target} failed (exit {install_rc}).",
            file=sys.stderr,
        )
        return 2, []
    return _advise(
        f"⚠️  Bridge: PermissionError on the `{target}` mirror "
        f"(run `{install_command(target, is_nucleus())}` outside the agent sandbox)."
    )


def _bridge_triage(root: Path, target: str | None) -> tuple[int, list[str]]:
    """Repair this target's bridge, leaving every other target untouched.

    Mirror missing or diverged: incremental install, where a denied write is an
    advisory and any other failure stops the boot. A host ``cursor`` install is
    withheld, with an advisory, when it would delete files under ``.cursor/``,
    because an install without a profile prunes the host profile's files, or
    when ``.cursor`` or one of its mirror subdirectories is a link. A mirror
    that permissions keep from being checked gets an advisory and no install.

    Mirror intact and lock behind ``HEAD``: a host ``claude`` bridge runs the
    installer, which writes the lock when it succeeds (failure is advisory); a
    host ``cursor`` bridge and the nucleus only refresh the lock.

    Args:
        root: Framework checkout.
        target: ``claude``, ``cursor``, or None for a harness with no bridge.

    Returns:
        tuple[int, list[str]]: exit code (``2`` stops the boot) and any
        advisory notes to fold into the briefing.
    """
    if target is None:
        return 0, []
    nucleus = is_nucleus()
    host_dir = root if nucleus else root.parent
    try:
        stale = bridge_stale(host_dir, target, nucleus=nucleus, framework_root=root)
    except PermissionError as exc:
        LOGGER.warning("%s bridge check failed: %s: %s", target, type(exc).__name__, exc)
        return _advise(
            f"⚠️  Bridge: `{target}` install not run: permission denied ({exc}). Give your "
            f"user read and search permission on `.{target}` and on what it links to, then "
            "start the session again."
        )
    if stale:
        guarded = target == "cursor" and not nucleus
        note = _cursor_withheld_note(root, host_dir) if guarded else None
        return _advise(note) if note else _install_broken_mirror(root, target)
    if not _lock_stale(root, target):
        return 0, []
    if target == "claude" and not nucleus:
        return _reinstall_for_new_commit(root)
    if _refresh_bridge_lock(root, target) != 0:
        return 2, []
    return 0, []


def _claim_args(tool: str, session_id: str | None, takeover: bool) -> list[str]:
    """Build the argument list forwarded to ``session_state.py claim``.

    Always used from the boot path, so ``--entry-point boot`` is forwarded
    unconditionally: it words the refusal message's retry hint as
    ``session_start.py --boot --takeover`` rather than the direct-``claim``
    form (S052-2, `session_state.py` `retry_hint`).

    Args:
        tool: Harness claiming the lock (``--tool``).
        session_id: UID to claim with, or ``None`` to let ``claim`` mint one
            (unchanged default behaviour, S052-1).
        takeover: Whether to forward ``--takeover`` (S052-2).

    Returns:
        list[str]: Positional/flag arguments after the script path, starting
        with the ``claim`` subcommand.
    """
    args = ["claim", "--tool", tool, "--entry-point", "boot"]
    if session_id is not None:
        args.extend(["--session-id", session_id])
    if takeover:
        args.append("--takeover")
    return args


def run_boot(
    root: Path,
    tool: str,
    session_id: str | None = None,
    takeover: bool = False,
) -> int:
    """Execute binding steps; return 2 on hard stop, else 0 after briefing.

    Args:
        root: The ``.agents`` checkout (``repo_root()``).
        tool: Harness for claim/bridge (``--tool``).
        session_id: UID forwarded to ``claim --session-id`` so a second boot
            in the same session re-claims instead of refusing (S052-1). Omit
            to keep today's behaviour (a UID is minted by ``claim``).
        takeover: Forwarded to ``claim --takeover`` (S052-2).

    Returns:
        int: 0 on success (including advisory notes), 2 on hard stop.
    """
    anchor_cwd = _anchor_cwd(root)
    drift_rc = _run_script(root, "scripts/detect_drift.py", cwd=anchor_cwd)
    if drift_rc == 2:
        print(
            "boot: drift exit 2 — run /agents:reconcile before claim.",
            file=sys.stderr,
        )
        return 2

    claim_rc = _run_script(
        root,
        "scripts/session_state.py",
        *_claim_args(tool, session_id, takeover),
        cwd=anchor_cwd,
    )
    if claim_rc == 2:
        print("boot: claim refused (exit 2).", file=sys.stderr)
        return 2

    # advisory; ignore exit 1
    _run_script(root, "scripts/session_probe.py", cwd=anchor_cwd)

    sync_rc = _run_script(root, "scripts/sync_agents_pin.py")
    if sync_rc == 2:
        print(
            "boot: pin sync exit 2 — fix the cause printed above, then re-run "
            "the boot with --takeover or with the same --session-id.",
            file=sys.stderr,
        )
        return 2

    target = _bridge_target(tool)
    bridge_rc, bridge_notes = _bridge_triage(root, target)
    if bridge_rc != 0:
        return bridge_rc
    bridge_notes = [*bridge_notes, *_install_lock_notes(root)]

    briefing = apply_line_cap(build_briefing(root, tool))
    if bridge_notes:
        # Keep under LINE_CAP: insert after the heading and the chat title.
        insert_at = 1 if briefing and briefing[0].startswith("#") else 0
        if briefing[insert_at].startswith(TITLE_PREFIX):
            insert_at += 1
        merged = briefing[:insert_at] + bridge_notes + briefing[insert_at:]
        briefing = apply_line_cap(merged)
    sys.stdout.write("\n".join(briefing) + "\n")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument(
        "--boot",
        action="store_true",
        help="Run drift→claim→probe→sync→bridge before the briefing.",
    )
    parser.add_argument(
        "--tool",
        choices=["claude-code", "cursor", "terminal"],
        default="terminal",
        help="Harness for claim/bridge when --boot (default: terminal, "
             "matching session_state.py; naming an IDE here claims the anchor "
             "as that IDE).",
    )
    parser.add_argument(
        "--session-id",
        required=False,
        default=None,
        help="UID forwarded to `session_state.py claim --session-id` when "
             "--boot (S052-1). Omit to keep the minted-UID default.",
    )
    parser.add_argument(
        "--takeover",
        action="store_true",
        help="Forwarded to `session_state.py claim --takeover` when --boot "
             "(S052-2): the flag the refusal message recommends.",
    )
    args = parser.parse_args(argv)
    root = repo_root()
    if args.boot:
        return run_boot(root, args.tool, args.session_id, args.takeover)
    briefing = apply_line_cap(build_briefing(root))
    sys.stdout.write("\n".join(briefing) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
