"""Claim and release the session lock in docs/active_state.json.

Until Phase 019, `start_workflow.md` was the only workflow that wrote nothing:
all nine of its steps read or verified. `close_workflow.md` had `state_sync`;
`start` had no counterpart, so `session_id` in the anchor was always the *last
closed* session's, never the running one.

The consequence was not cosmetic. `start_workflow.md` Phase 1 promised to
"abort if IN_PROGRESS exists with a different session UID (crash forensics)",
but nothing anywhere ever wrote that state — `grep -rn IN_PROGRESS` over the
Python and workflow corpus returned zero writes. The collision guard could
never fire, and an abandoned session was indistinguishable from a clean one.

Claiming the lock and recording the session are the same act, so they are one
command rather than two steps that both rewrite the same file.

invoked_by: start_workflow.md#state_claim (claim), close_workflow.md#state_sync
(release, set-topology), rules/token_economy.md#3.1 (suspend, at the hard
threshold), deployment_workflow.md#sprint_seal_gate (require-released),
deployment_workflow.md#baseline_refresh (refresh-baseline),
deployment_workflow.md#topology_writeback (set-topology),
workflows/audit_workflow.md, final step (mark-audited; that step is added by a
separate Sprint 056 unit).

`set-topology` (Sprint 050 `D7`) is wired into both workflows as its own
`RA-13` invocation, never chained with the step before it: `close_workflow.md`
Phase 4 `state_sync` runs it as a separate call right after `release` (`U7`),
and `deployment_workflow.md` Phase 4 runs it as its own dedicated step
`topology_writeback`, after `baseline_refresh`, not folded into it (`U8`).

Usage:
    python3 scripts/session_state.py claim [--session-id <uid>] [--takeover]
        [--tool claude-code|cursor|terminal] [--delegation-mode native|sequential]
        [--entry-point boot|claim]
        # --session-id is generated (see generate_session_id()) when the
        # harness exposes none, e.g. Cursor.
        # --delegation-mode defaults: cursor→sequential, others→native.
        # --entry-point (default claim) words the refusal message's retry
        # hint for the caller that issued this claim: session_start.py
        # --boot passes --entry-point boot (S052-2).
    python3 scripts/session_state.py release   # seals the SPRINT (sprint-branch tip);
        # also writes current_sprint.status = CLOSED_SUCCESSFULLY when
        # current_sprint exists, preserving every other key — a SPRINT fact,
        # not a SESSION one, so the next session's `claim` (which resets
        # top-level status to IN_PROGRESS) does not un-seal it (S052 QA Gate 1
        # round 2). `open-sprint` also accepts the legacy `CLOSED` literal
        # written before Sprint 050 (SEALED_STATUSES, KI-052-2) and a
        # host-written `DEPLOYED` (F-114-N2, Sprint 054).
    python3 scripts/session_state.py suspend [--hook-session-id <uid>]
        # ends the SESSION only; with --hook-session-id (SessionEnd) acts
        # only when it equals the anchor's session_id (KI-057-2)
    python3 scripts/session_state.py require-released [--branch <ref>] [--hotfix H-NNN]
        # deployment preflight: refuse SUSPENDED; tip must equal last_close_commit
        # (--hotfix: or be an RA-03 hotfix tip descending from it; D4, Sprint 057)
    python3 scripts/session_state.py refresh-baseline [--sha HEX]
        # post-deploy: set last_close_commit to the integrated tip (default HEAD)
    python3 scripts/session_state.py set-topology
        # writes topology_version as X.Y.Z-NNN-<status>, derived from the
        # newest sealed `## [X.Y.Z]` section of CHANGELOG.md plus
        # current_sprint.id/current_sprint.status (Sprint 050 `D7`)
    python3 scripts/session_state.py open-sprint --id <N>
        # [--layer L] [--app A] [--name NAME]
        # writes current_sprint.{id: N, status: OPEN, layer, app, path:
        # docs/sprints/NNN-L-A, branch: ai-sprint/NNN} (layer/app: flag, else
        # the anchor's value, else core/pipeline), writes name only with
        # --name; a different id drops a stale name and slug, preserving
        # last_audit_sprint and any other current_sprint keys; idempotent
        # (nothing changed) when current_sprint.id already equals N and no
        # flag is given, a refresh of path/branch/layer/app/name from the
        # given flags otherwise; refuses (exit 2) for a
        # different id while that sprint is not sealed — sealed means
        # current_sprint.status is CLOSED_SUCCESSFULLY, the legacy CLOSED
        # literal, or a host-written DEPLOYED (SEALED_STATUSES), the SPRINT fact `release()` writes,
        # never the top-level SESSION status (which
        # `claim` resets to IN_PROGRESS at the start of every session,
        # including the one that opens the next sprint) and never
        # current_sprint.status == IN_PROGRESS, which no writer ever
        # produces (F-3, S052 QA Gate 1, both remediation rounds)
        # every call that does not refuse, the idempotent one included, prints
        # `Chat title: <title>` from N and the name left in the state (D16)
    python3 scripts/session_state.py block --reason <text>
        # writes current_sprint.status = BLOCKED and current_sprint.blocked_reason,
        # preserving every other key; exit 2, nothing written, on an empty
        # reason, a missing current_sprint or a sealed sprint; a second call
        # overwrites the reason. `unblock` lifts it; `open-sprint --id <same id>`
        # stays idempotent and does NOT. Top-level session fields are untouched.
    python3 scripts/session_state.py unblock
        # requires current_sprint.status == BLOCKED; writes status = OPEN and
        # removes blocked_reason, preserving every other key; exit 2, nothing
        # written, when there is no current_sprint or its status is not BLOCKED.
    python3 scripts/session_state.py mark-audited --report <path>
        # writes current_sprint.last_audit_sprint = NNN, preserving every
        # other key. <path> must exist and be named
        # PIPELINE_AUDIT_REPORT-<NNN>.md with NNN <= current_sprint.id;
        # otherwise exit 2 (Sprint 056 `D9`)

Exit codes:
    0 — lock claimed or released, deploy preflight passed, baseline refreshed,
        topology_version written, or a sprint opened (or already open)
    2 — a different session holds the lock, deploy refused, set-topology
        cannot derive a value, open-sprint would overwrite a sprint that
        has not been sealed by `release()`, or mark-audited got a missing,
        misnamed or future-numbered report (RA-11: only 2 blocks)
    2 — the anchor was refused: it is a symbolic link, a hard link or not a
        regular file, or a directory of it is a link. Nothing is read or
        written through it (`hooks/safe_write.py`, whose docstring states the
        Windows rule)
    1 — the same refusal under `suspend --hook-session-id` (SessionEnd): it
        warns and does not block the session's end
"""

import argparse
import json
import os
import re
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _mode import is_nucleus
from install import encode_project_dir
from session_cost import PROJECTS

from hooks import safe_write
from hooks.state_mirror import mirror_active_state

ACTIVE_STATE = Path("docs/active_state.json")
CHANGELOG = Path("CHANGELOG.md")
IN_PROGRESS = "IN_PROGRESS"
CLOSED = "CLOSED_SUCCESSFULLY"
SUSPENDED = "SUSPENDED"  # session ended, sprint still open (token_economy.md §3.1)
BLOCKED = "BLOCKED"  # sprint halted by a terminal remediation loop (remediation_workflow.md Phase 3)
# "CLOSED" is the legacy literal `release()` wrote before Sprint 050; anchors
# sealed under that pin still carry it, so `_sprint_is_sealed` must accept
# both (KI-052-2, Sprint 053 `D1`).
# "DEPLOYED" is a host-written post-seal status: the nucleus never writes it;
# a host's deployment step does after merge and tag. It is later in the
# lifecycle than CLOSED_SUCCESSFULLY, so it is sealed too (F-114-N2, D9).
SEALED_STATUSES = frozenset({CLOSED, "CLOSED", "DEPLOYED"})
HOTFIX_ID = re.compile(r"H-\d{3,}")  # RA-03 hotfix identifier
SPRINT_BRANCH = re.compile(r"ai-sprint/([0-9]+)")  # RA-12 sprint branch
HOTFIX_BRANCH_PREFIX = "hotfix/"
TITLE_PREFIX = "Chat title: "  # heads the line that the boot and open-sprint print
# A lock holder whose Claude Code transcript has not been written for this many
# minutes is treated as dead by `claim` (Q-22, KI-060-31).
STALE_HOLDER_MINUTES = 30
# Root of the per-project transcript directories; tests monkeypatch it so none
# reads the real `~/.claude/projects`.
TRANSCRIPT_ROOT = PROJECTS


def now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def generate_session_id() -> str:
    """Mint a UID for a caller that supplies none (`--session-id` omitted).

    Form: `<compact UTC ISO-8601>-<PID>`, e.g. `20260824T094910Z-48213`.
    The collision guard in `claim()` compares UIDs as opaque strings, never
    their provenance, so any unique string satisfies it — `uuid4()` was
    rejected in favor of this form because a timestamp with a PID is legible
    in forensics without a tool.

    Returns:
        str: the generated UID.
    """
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    return f"{stamp}-{os.getpid()}"


def head_sha() -> str | None:
    """Current commit, or None outside a repository."""
    result = subprocess.run(
        ["git", "rev-parse", "HEAD"], capture_output=True, text=True, check=False
    )
    return result.stdout.strip() if result.returncode == 0 else None


def load_state() -> dict:
    """Reads the anchor without following a link.

    Returns:
        dict: The anchor, or `{}` only when the file is absent.

    Raises:
        safe_write.Refused: The anchor is not a plain file of the project.
    """
    content = safe_write.read_bytes(ACTIVE_STATE)
    return {} if content is None else json.loads(content)


def save_state(state: dict) -> None:
    """Replaces the anchor without following a link, then mirrors it.

    Args:
        state: The whole anchor.

    Raises:
        safe_write.Refused: The anchor is not a plain file of the project.
    """
    text = json.dumps(state, indent=2) + "\n"
    safe_write.replace_bytes(ACTIVE_STATE, text.encode("utf-8"))
    mirror_active_state()


def resume_pointer() -> dict:
    """Where a resuming session picks up.

    Degraded on purpose, and declared: the durable form derives the last
    completed phase from `config/artifact_registry.json`, which Sprint 023
    `C0.2` builds. Until then this records the branch and its last commit, which
    is real but coarser. Faking the richer form would be worse than saying so.
    """
    return {"branch": git_branch(), "at": head_sha(), "derived_from": "git (registry pending C0.2)"}


def git_branch() -> str | None:
    """The checked-out branch, or None on a detached HEAD."""
    result = subprocess.run(["git", "rev-parse", "--abbrev-ref", "HEAD"],
                            capture_output=True, text=True, check=False)
    return result.stdout.strip() if result.returncode == 0 else None


def sprint_title(number: int, current_sprint: object) -> str:
    """Form the chat title of a sprint (D16).

    With `chat_title`, the single source of the title format.

    Args:
        number: Sprint number.
        current_sprint: The anchor's `current_sprint`, of any type.

    Returns:
        str: `Sprint 064 · <name>` when `current_sprint` is a dict whose `id`
            equals `number` and whose `name` is a non-blank string (line breaks
            and repeated spaces become one space); otherwise `Sprint 064`.
    """
    title = f"Sprint {number:03d}"
    if not isinstance(current_sprint, dict) or current_sprint.get("id") != number:
        return title
    name = current_sprint.get("name")
    words = name.split() if isinstance(name, str) else []
    return f"{title} · {' '.join(words)}" if words else title


def chat_title(branch: str | None, state: object) -> str | None:
    """Form the chat title of the work a branch carries (D16).

    Args:
        branch: Branch name, or None; the whole name must match a form.
        state: The anchor, of any type.

    Returns:
        str | None: `sprint_title` for `ai-sprint/NNN`, `Hotfix H-NNN` for
            `hotfix/H-NNN`, and None for any other branch.
    """
    if branch is None:
        return None
    sprint_match = SPRINT_BRANCH.fullmatch(branch)
    if sprint_match:
        current = state.get("current_sprint") if isinstance(state, dict) else None
        return sprint_title(int(sprint_match.group(1)), current)
    hotfix = branch.removeprefix(HOTFIX_BRANCH_PREFIX)
    if hotfix != branch and HOTFIX_ID.fullmatch(hotfix):
        return f"Hotfix {hotfix}"
    return None


def derive_delegation_mode(tool: str, explicit_mode: str | None) -> str:
    """Determine the delegation mode from tool and explicit argument.

    Args:
        tool: The tool claiming the lock (`claude-code`, `cursor`, or `terminal`).
        explicit_mode: Explicit `--delegation-mode` value, or None.

    Returns:
        str: `native` or `sequential`.
    """
    if explicit_mode is not None:
        return explicit_mode
    return "sequential" if tool == "cursor" else "native"


def suspend(hook_session_id: str | None = None) -> int:
    """End the session without sealing the sprint.

    The counterpart `release()` did not have. `rules/token_economy.md §3.1` makes
    the session bound binding per context cycle, so a sprint can now be cut
    mid-flight — and the protocol needs an exit for that which does not lie.

    **It deliberately does not write `last_close_commit`.** That field means "the
    commit where the last close sealed"; writing it here would set a false
    baseline and `detect_drift.py` would treat everything after as conformant,
    blinding the detector Sprint 024 repaired.

    A sprint already sealed by `release()` (``_sprint_is_sealed``) is left
    untouched: SessionEnd calls this after every session, and SUSPENDED over a
    sealed sprint makes it undeployable (`require-released`, B-9). The session
    lock it holds is released, though (`_release_between_sprints`).

    Args:
        hook_session_id: The `session_id` the SessionEnd payload names, as
            `session_end_hook.py` forwards it (`""` when the payload had no
            usable id). `None` is a manual call and keeps the unconditional
            behaviour. Otherwise the anchor is left untouched unless the id
            is non-empty and equals the anchor's `session_id`: a session that
            ends is not the holder of the lock when the ids differ, and an
            id that is absent proves nothing (KI-057-2).

    Returns:
        int: 0 — suspending is never refused; the work is preserved, not judged.
    """
    state = load_state()
    holder = state.get("session_id")
    if hook_session_id is not None and (not hook_session_id or hook_session_id != holder):
        print(f"SessionEnd of session {hook_session_id or '(no id in payload)'} is not the "
              f"lock holder {holder or '(none)'} — nothing was suspended; anchor left unchanged.")
        return 0
    if _sprint_is_sealed((state.get("current_sprint") or {}).get("status")):
        return _release_between_sprints(state)
    state.update({
        "status": SUSPENDED,
        "end_time": now(),
        "last_updated": now(),
        "resume_pointer": resume_pointer(),
    })
    save_state(state)
    pointer = state["resume_pointer"]
    print(f"⏸️  Session suspended — the sprint stays open. Resume on "
          f"{pointer['branch']} at {(pointer['at'] or '?')[:7]}.")
    print("   `last_close_commit` deliberately untouched: only a sprint close seals it.")
    return 0


def _release_between_sprints(state: dict) -> int:
    """Release the session lock over a sealed sprint, leaving the sprint alone.

    Between sprints the sprint is sealed while the session is still
    `IN_PROGRESS`; leaving that lock held makes the next boot exit 2 and
    demand `--takeover`. Only the SESSION fields change: `current_sprint`,
    `last_close_commit` and `resume_pointer` are not written.

    Args:
        state: The loaded anchor, whose `current_sprint` is sealed.

    Returns:
        int: 0 always.
    """
    if state.get("status") != IN_PROGRESS:
        print("Sprint is sealed — nothing was suspended; anchor left unchanged.")
        return 0
    state.update({"status": CLOSED, "end_time": now(), "last_updated": now()})
    save_state(state)
    print("Sprint is sealed — session lock released; the sealed sprint is unchanged.")
    return 0


def _operator_command(script: str, arguments: str) -> str:
    """Spell a framework script invocation so it resolves from the cwd.

    Args:
        script: Script file name under the framework's `scripts/`.
        arguments: Arguments following the script path.

    Returns:
        str: `python3 scripts/<script> ...` in the nucleus, where `scripts/`
            is at the root, or `python3 .agents/scripts/<script> ...` from a
            host root, where it is not (`F-115-N3` / `F-114-N4`, Sprint 054 `D11`).
    """
    prefix = "scripts" if is_nucleus() else ".agents/scripts"
    return f"python3 {prefix}/{script} {arguments}"


def retry_hint(entry_point: str) -> str:
    """The re-run invocation valid for the entry point that issued a claim.

    Args:
        entry_point: `"boot"` when `session_start.py --boot` issued the
            claim, `"claim"` when `session_state.py claim` was invoked
            directly.

    Returns:
        str: the exact command line to re-run with `--takeover`, spelled for
            the current mode (nucleus or host root; see `_operator_command`).
    """
    if entry_point == "boot":
        return _operator_command("session_start.py", "--boot --takeover")
    return _operator_command("session_state.py", "claim --takeover")


def _stale_holder_age(holder: str) -> int | None:
    """Measure how long the lock holder's transcript has been silent.

    The path is `TRANSCRIPT_ROOT / encode_project_dir(cwd) / <holder>.jsonl`.
    `encode_project_dir` is imported from `install` rather than re-implemented,
    so the encoding rule has one definition (`_` and `.` become `-`). The cwd is
    the repository root: `ACTIVE_STATE` is itself cwd-relative.

    Args:
        holder: `session_id` recorded in the anchor.

    Returns:
        int | None: whole minutes since the transcript was last written when
        that is `STALE_HOLDER_MINUTES` or more; None when the transcript is
        absent, unreadable or newer.
    """
    transcript = TRANSCRIPT_ROOT / encode_project_dir(Path.cwd()) / f"{holder}.jsonl"
    try:
        mtime = transcript.stat().st_mtime
    except OSError:
        return None
    minutes = int((time.time() - mtime) // 60)
    return minutes if minutes >= STALE_HOLDER_MINUTES else None


def _refuse_held_lock(holder: str, entry_point: str) -> int:
    """Print the exit-2 refusal for a lock held by a session not known dead.

    Args:
        holder: `session_id` recorded in the anchor.
        entry_point: `"boot"` or `"claim"`, as in `claim`.

    Returns:
        int: 2 always.
    """
    print(
        f"❌ Session lock held by {holder}, still IN_PROGRESS.\n"
        f"   If that session crashed, re-run with `{retry_hint(entry_point)}`.\n"
        f"   If it is still running, do not: two sessions writing one anchor "
        f"is the collision this guard exists to prevent.",
        file=sys.stderr,
    )
    return 2


def claim(
    session_id: str | None,
    takeover: bool,
    tool: str,
    delegation_mode: str | None = None,
    entry_point: str = "claim",
) -> int:
    """Record this session as the holder of the lock.

    Args:
        session_id: UID of the session claiming the lock. Some harnesses
            (Cursor) expose no session UID to the caller; when this arrives
            `None`, `generate_session_id()` mints one so the claim can still
            proceed.
        takeover: Seize a lock held by another session (crash recovery).
        tool: Which harness is claiming the lock — `claude-code`, `cursor`,
            or `terminal`. Recorded as `session_tool` alongside `session_id`
            so forensics can tell which tool left a session open.
        delegation_mode: Execution mode — `native` (8 roles) or `sequential`
            (manual). When None, derived from tool: `cursor` → `sequential`,
            others → `native`.
        entry_point: Which caller issued this claim — `"boot"` for
            `session_start.py --boot`, or `"claim"` for a direct invocation
            of `session_state.py claim` (the default). Used only to word the
            refusal message's retry hint with the invocation valid for that
            caller (S052-2): `session_start.py --boot --takeover` for boot,
            `session_state.py claim --takeover` otherwise.

    Returns:
        int: 0 when claimed, 2 when another session holds the lock and is not
        provably dead. A holder is dead when its Claude Code transcript
        exists and its mtime is `STALE_HOLDER_MINUTES` (30) minutes old or
        more: `claim` then suspends it, prints its `session_id` and the
        transcript age, and claims as `--takeover` would. A missing
        transcript (Cursor writes none) or a newer one keeps exit 2.
        Declared residual: a live session that has not written its
        transcript for 30 minutes or more loses the lock.
    """
    if session_id is None:
        session_id = generate_session_id()

    state = load_state()
    holder = state.get("session_id")

    if state.get("status") == IN_PROGRESS and holder and holder != session_id and not takeover:
        # Auto-seized only on evidence of death: the holder's Claude Code
        # transcript exists and has not been written for STALE_HOLDER_MINUTES.
        # With no transcript (Cursor writes none) or a newer one, a concurrent
        # agent and a crashed session look identical, so the human decides.
        # Declared residual: a live session that has not written its transcript
        # for STALE_HOLDER_MINUTES or more loses the lock.
        age = _stale_holder_age(holder)
        if age is None:
            return _refuse_held_lock(holder, entry_point)
        print(f"⚠️  Lock holder {holder} wrote no transcript for {age} min "
              f"(limit {STALE_HOLDER_MINUTES}); treating it as dead and taking over.")
        suspend()
        state = load_state()

    resuming = state.get("status") == SUSPENDED
    # The collision guard above already lets SUSPENDED through: it blocks only on
    # IN_PROGRESS. What was missing is that nothing ever wrote this state, and
    # that resuming left no trace — so a sprint spanning sessions was invisible.
    resolved_mode = derive_delegation_mode(tool, delegation_mode)
    state.update({
        "session_id": session_id,
        "session_tool": tool,
        "delegation_mode": resolved_mode,
        "status": IN_PROGRESS,
        "start_time": now(),
        "last_updated": now(),
        "session_count": state.get("session_count", 0) + 1,
    })
    state.pop("end_time", None)
    save_state(state)

    if resuming:
        pointer = state.get("resume_pointer") or {}
        print(f"▶️  Resuming a suspended sprint (session #{state['session_count']}) — "
              f"{pointer.get('branch', 'unknown branch')} at "
              f"{(pointer.get('at') or '?')[:7]}.")
        print("   Read the Implementation Plan and `task_scope.md` before new work: "
              "the conversation did not survive, the record did.")
    else:
        print(f"✅ Session lock claimed by {session_id}.")
    return 0


def release() -> int:
    """Release the lock and record the commit the close sealed at.

    Clears ``resume_pointer`` so the next ``/start`` on ``main`` does not
    advisory-flag a closed sprint's branch (Sprint 040 R1). Mid-sprint
    ``claim`` still must not auto-clear resume (Sprint 039 D-P1).

    Also writes ``current_sprint.status = CLOSED_SUCCESSFULLY`` when
    ``current_sprint`` exists, preserving every other key already there.
    This is the SPRINT fact ``open_sprint()``'s sealed-check reads
    (``_sprint_is_sealed``, ``SEALED_STATUSES``) — the
    top-level ``status`` this function also sets is a SESSION fact that
    ``claim()`` resets to ``IN_PROGRESS`` at the boot of every session,
    including the one that opens the next sprint, so it cannot be the
    sealed signal without refusing the very step it is meant to allow
    (S052 QA Gate 1 round 2).
    """
    state = load_state()
    state.update({
        "status": CLOSED,
        "end_time": now(),
        "last_updated": now(),
    })
    state["resume_pointer"] = {}
    sprint = state.get("current_sprint")
    if isinstance(sprint, dict):
        state["current_sprint"] = {**sprint, "status": CLOSED}
    sha = head_sha()
    if sha:
        # Sprint-branch tip for require-released. The RA-08 merge commit keeps it
        # an ancestor of main; deployment_workflow baseline_refresh moves it to
        # the integrated tip (Sprint 039). Without any baseline, drift is
        # undetectable — which is how five merged PRs reached main with no
        # ledger entry (Phase 018).
        state["last_close_commit"] = sha
    save_state(state)
    print(f"✅ Session lock released{f' at {sha[:7]}' if sha else ''}.")
    return 0


def refresh_baseline(sha: str | None = None) -> int:
    """Rewrite ``last_close_commit`` to the post-deploy integration tip.

    ``release`` seals the sprint-branch tip so ``require-released`` can gate
    deploy. The RA-08 merge commit keeps that SHA an ancestor of ``main``, so
    without a refresh drift measures from it, not the integrated tip. This
    command is the refresh ADR-0002 named: call it from ``deployment_workflow``
    after the integrated tip is checked out, with default SHA = ``HEAD``.

    Does **not** change ``status`` (deploy may run while a later session has
    already claimed).

    Args:
        sha: Full or abbreviated commit to record. Defaults to ``HEAD``.

    Returns:
        int: 0 on success; 2 when the SHA cannot be resolved (RA-11).
    """
    target = sha or head_sha()
    if not target:
        print("Refusing refresh-baseline: cannot resolve HEAD.")
        return 2
    resolved = rev_parse(target)
    if resolved is None:
        print(f"Refusing refresh-baseline: cannot resolve `{target}`.")
        return 2
    state = load_state()
    state["last_close_commit"] = resolved
    state["last_updated"] = now()
    save_state(state)
    print(f"✅ Baseline refreshed to {resolved[:7]} (integration tip).")
    return 0


def rev_parse(ref: str) -> str | None:
    """Resolve a git ref to a full SHA, or None if missing."""
    result = subprocess.run(
        ["git", "rev-parse", "--verify", ref],
        capture_output=True,
        text=True,
        check=False,
    )
    return result.stdout.strip() if result.returncode == 0 else None


def _tip_has_hotfix_record(hotfix: str, tip: str) -> bool:
    """Tell whether the tip's tree, not the working tree, holds the hotfix record.

    Args:
        hotfix: A validated hotfix id such as ``H-008``.
        tip: Full SHA of the ref being deployed.

    Returns:
        bool: True when ``docs/hotfixes/<hotfix>-*.md`` is tracked at ``tip``.
    """
    listed = subprocess.run(
        ["git", "ls-tree", "--name-only", tip, "docs/hotfixes/"],
        capture_output=True,
        text=True,
        check=False,
    ).stdout.splitlines()
    prefix = f"docs/hotfixes/{hotfix}-"
    return any(name.startswith(prefix) and name.endswith(".md") for name in listed)


def _hotfix_refusal(hotfix: str, tip: str, seal: str, branch: str | None) -> str | None:
    """Name the first RA-03 hotfix condition that does not hold, if any.

    Every condition is judged on the ref being deployed: the record must be
    tracked at ``tip``, and the branch condition reads ``branch`` when the
    caller named one, falling back to the checked-out branch only otherwise.

    Args:
        hotfix: A validated hotfix id such as ``H-008``.
        tip: Full SHA of the ref being deployed.
        seal: ``last_close_commit`` from the anchor.
        branch: The ``--branch`` ref, or None when the deployed ref is ``HEAD``.

    Returns:
        str | None: The failed condition, or None when all three hold. The
            fourth condition (status is not SUSPENDED) is checked by the caller
            before any tip comparison.
    """
    if not _tip_has_hotfix_record(hotfix, tip):
        return f"no hotfix record docs/hotfixes/{hotfix}-*.md is tracked at the tip"
    subject = subprocess.run(
        ["git", "log", "-1", "--format=%s", tip], capture_output=True, text=True, check=False
    ).stdout.strip()
    on_branch = (branch if branch is not None else git_branch()) == f"hotfix/{hotfix}"
    squash = f"({hotfix})" in subject or subject.endswith(f"#{hotfix.replace('-', '')}")
    if not (on_branch or squash):
        return (
            f"the branch is not hotfix/{hotfix} and the tip subject "
            f"does not contain ({hotfix}) or end with #{hotfix.replace('-', '')}"
        )
    ancestor = subprocess.run(
        ["git", "merge-base", "--is-ancestor", seal, tip], check=False
    )
    if ancestor.returncode != 0:
        return f"last_close_commit {seal[:7]} is not an ancestor of the tip"
    return _non_hotfix_commit(hotfix, tip, seal)


def _non_hotfix_commit(hotfix: str, tip: str, seal: str) -> str | None:
    """Name the first commit of ``seal..tip`` whose subject is not hotfix work.

    Args:
        hotfix: A validated hotfix id such as ``H-008``.
        tip: Full SHA of the ref being deployed.
        seal: ``last_close_commit`` from the anchor.

    Returns:
        str | None: A refusal naming the offending short SHA and subject, a
            refusal when the range cannot be listed (fail closed), or None when
            every subject contains ``(<hotfix>)`` or ends with ``#H<NNN>``.
    """
    listed = subprocess.run(
        ["git", "log", "--format=%h%x09%s", f"{seal}..{tip}"],
        capture_output=True,
        text=True,
        check=False,
    )
    if listed.returncode != 0:
        return f"the commits of {seal[:7]}..{tip[:7]} could not be listed"
    suffix = f"#{hotfix.replace('-', '')}"
    for line in listed.stdout.splitlines():
        short, _, subject = line.partition("\t")
        if f"({hotfix})" not in subject and not subject.endswith(suffix):
            return f"commit {short} is not work of {hotfix}: {subject!r}"
    return None


def require_released(branch: str | None = None, hotfix: str | None = None) -> int:
    """Refuse `/agents:deployment` unless the tip is exactly what close sealed.

    A session that ends in ``SUSPENDED`` leaves the sprint open — deploying
    that work would publish an unsealed sprint. ``IN_PROGRESS`` on a tip that
    is not ``last_close_commit`` is the same defect. After ``release``, the
    sealed SHA equals the sprint-branch tip; deployment merges that tip.
    Passing ``--branch ai-sprint/[ID]`` allows deploying a sealed branch while
    a later session has already ``claim``ed another tip.

    Args:
        branch: Git ref whose tip must equal ``last_close_commit``. Defaults
            to ``HEAD``.
        hotfix: An RA-03 hotfix id (``H-NNN``). Accepts a tip that is not
            ``last_close_commit`` only when the hotfix record is tracked at
            the tip, the deployed branch (``branch``, else the checked-out
            one) or the tip subject names the hotfix, ``last_close_commit`` is
            an ancestor of the tip, and status is not SUSPENDED.

    Returns:
        int: 0 when deployable; 2 when refused (RA-11).
    """
    if hotfix is not None and not HOTFIX_ID.fullmatch(hotfix):
        print(f"Refusing deploy: `--hotfix {hotfix}` is not an id of the form H-NNN.")
        return 2
    state = load_state()
    status = state.get("status")
    if status == SUSPENDED:
        print(
            "Refusing deploy: status is SUSPENDED — the sprint is still open. "
            "Resume with `session_state.py claim`, or finish and `/agents:close`. "
            "Never invoke `/agents:deployment` after a suspend."
        )
        return 2

    seal = state.get("last_close_commit")
    if not seal:
        print(
            "Refusing deploy: no `last_close_commit` — no sprint has been sealed "
            "with `release`. Run `/agents:close` first."
        )
        return 2

    ref = branch or "HEAD"
    tip = rev_parse(ref)
    if tip is None:
        print(f"Refusing deploy: cannot resolve ref `{ref}`.")
        return 2
    if tip != seal and hotfix is not None:
        reason = _hotfix_refusal(hotfix, tip, seal, branch)
        if reason is not None:
            print(f"Refusing deploy: hotfix path for {hotfix} failed: {reason}.")
            return 2
        print(
            f"✅ Deploy preflight passed — `{ref}` tip {tip[:7]} is hotfix {hotfix} "
            f"on top of sealed close {seal[:7]} (status={status})."
        )
        return 0
    if tip != seal:
        print(
            f"Refusing deploy: `{ref}` tip {tip[:7]} is not the sealed close "
            f"{seal[:7]}. Close seals HEAD; deployment merges that tip. "
            "If a newer session already claimed another branch, pass "
            "`--branch ai-sprint/[ID]` for the sealed sprint."
        )
        return 2

    print(
        f"✅ Deploy preflight passed — `{ref}` tip matches sealed close "
        f"{seal[:7]} (status={status})."
    )
    return 0


def newest_sealed_version(changelog_text: str) -> str | None:
    """The newest sealed `## [X.Y.Z]` section header in a Keep a Changelog file.

    Keep a Changelog format lists releases newest-first with `[Unreleased]`
    on top, so the first `## [...]` header that is not `Unreleased` is the
    newest sealed release.

    Args:
        changelog_text: Full content of `CHANGELOG.md`.

    Returns:
        str | None: e.g. `"4.32.0"`, or None when no sealed section exists.
    """
    for line in changelog_text.splitlines():
        match = re.match(r"##\s*\[([^\]]+)\]", line)
        if match and match.group(1).strip().lower() != "unreleased":
            return match.group(1).strip()
    return None


def set_topology() -> int:
    """Derive and write `topology_version` from CHANGELOG.md and the anchor.

    `docs/active_state.json` is gitignored, so a hand-edited `topology_version`
    is exactly the anti-pattern Sprint 050 `D7` replaces: this derives the
    value instead — `X.Y.Z` from the newest sealed CHANGELOG.md section,
    `NNN` from `current_sprint.id`, `<status>` (lowercased) from
    `current_sprint.status`.

    Returns:
        int: 0 on success; 2 when the CHANGELOG has no sealed section or the
            anchor has no usable `current_sprint` (RA-11: only 2 blocks).
    """
    if not CHANGELOG.exists():
        print(f"Refusing set-topology: {CHANGELOG} not found.", file=sys.stderr)
        return 2
    version = newest_sealed_version(CHANGELOG.read_text(encoding="utf-8"))
    if version is None:
        print(
            f"Refusing set-topology: no sealed `## [X.Y.Z]` section in "
            f"{CHANGELOG} (only `[Unreleased]`, or the file is empty).",
            file=sys.stderr,
        )
        return 2

    state = load_state()
    sprint = state.get("current_sprint") or {}
    sprint_id = sprint.get("id")
    status = sprint.get("status")
    if sprint_id is None or not status:
        print(
            "Refusing set-topology: `current_sprint.id`/`current_sprint.status` "
            "missing from docs/active_state.json.",
            file=sys.stderr,
        )
        return 2

    value = f"{version}-{int(sprint_id):03d}-{str(status).lower()}"
    state["topology_version"] = value
    state["last_updated"] = now()
    save_state(state)
    print(f"✅ topology_version set to {value}.")
    return 0


def _sprint_is_sealed(current_sprint_status: str | None) -> bool:
    """Whether the anchor's previous `current_sprint` was sealed by `release()`.

    Keys **only** on the SPRINT fact `release()` writes onto `current_sprint`
    itself (`current_sprint.status = CLOSED_SUCCESSFULLY`) — never on the
    top-level `status`. That field is a SESSION fact: `claim()` resets it to
    `IN_PROGRESS` at the boot of *every* session, including the one that
    opens the next sprint, so a check keyed on it would refuse the very
    `open-sprint` call it exists to allow (reported against this function's
    first version, S052 QA Gate 1 round 2). `current_sprint.status` is
    written only by `open_sprint()` (`"OPEN"`) and `release()`
    (`CLOSED_SUCCESSFULLY`), never `IN_PROGRESS` — the F-3 defect's original
    guard checked a value no writer ever produces. A `None` status (the key
    absent) is genuinely unknown, possibly a live sprint, and is never sealed.

    Args:
        current_sprint_status: `current_sprint.status` from the anchor.

    Returns:
        bool: True when it is in `SEALED_STATUSES` — `CLOSED_SUCCESSFULLY`
            or the legacy `CLOSED` literal `release()` wrote before
            Sprint 050 (`KI-052-2`, Sprint 053 `D1`), or `DEPLOYED`, a
            post-seal status a host's deployment step writes after merge and
            tag (the nucleus never writes it; `F-114-N2`, Sprint 054 `D9`).
    """
    return current_sprint_status in SEALED_STATUSES


def _open_fields(
    sprint: dict, sprint_id: int, layer: str | None, app: str | None
) -> dict:
    """Derive the identity fields an open (or flagged refresh) writes.

    Args:
        sprint: The anchor's current `current_sprint` dict.
        sprint_id: The sprint number being opened.
        layer: `--layer` value, or None.
        app: `--app` value, or None.

    Returns:
        dict: `layer`, `app`, `path` and `branch`. `layer`/`app` fall back to
            the anchor's value, then `core`/`pipeline` (the defaults of
            `scripts/check_role_artifact.py`); `path` never reads the cwd.
    """
    layer_value = layer or sprint.get("layer") or "core"
    app_value = app or sprint.get("app") or "pipeline"
    return {
        "layer": layer_value,
        "app": app_value,
        "path": f"docs/sprints/{sprint_id:03d}-{layer_value}-{app_value}",
        "branch": f"ai-sprint/{sprint_id:03d}",
    }


def open_sprint(
    sprint_id: int,
    layer: str | None = None,
    app: str | None = None,
    name: str | None = None,
) -> int:
    """Open a sprint in `current_sprint`, or confirm it is already open.

    Writes `current_sprint.id = sprint_id`, `status = "OPEN"`, `layer`,
    `app`, `path = docs/sprints/NNN-layer-app` and `branch =
    ai-sprint/NNN` on every successful open (`F-114-N2`/`F-114-N3`, Sprint
    054 `D10`), so the previous sprint's path never survives. `name` is
    written only when given. A different `sprint_id` drops the stale `name`
    (unless a new one is given) and the stale `slug`, which hosts write by
    hand. Every other key (`last_audit_sprint`, ...) is preserved. Until
    this command (`S052-4`), nothing wrote `current_sprint`: the anchor was
    a hand edit with no gate.

    Every successful call prints `Chat title: <title>` (`sprint_title`), from
    `sprint_id` and the name left in the state; the branch is not read.

    Idempotent path: when `sprint_id` is already current and no flag is
    given, nothing changes. When flags are given it refreshes
    `layer`/`app`/`path`/`branch` (and `name` if given), keeping `status`
    and any existing `name` and `slug` otherwise.

    Args:
        sprint_id: The sprint number to open.
        layer: Sprint layer; default the anchor's value, else `core`.
        app: Sprint app; default the anchor's value, else `pipeline`.
        name: Sprint name; written only when given.

    Returns:
        int: 0 when opened, when `sprint_id` already matches
            `current_sprint.id` (idempotent), or when a different current
            sprint is sealed (`_sprint_is_sealed`); 2 when a different
            current sprint is not sealed (RA-11: only 2 blocks; F-3, S052
            QA Gate 1).
    """
    state = load_state()
    sprint = state.get("current_sprint") or {}
    current_id = sprint.get("id")
    current_status = sprint.get("status")
    flagged = any(v is not None for v in (layer, app, name))

    if current_id == sprint_id and not flagged:
        print(f"✅ Sprint {sprint_id} already the current sprint — idempotent, nothing changed.")
        print(f"{TITLE_PREFIX}{sprint_title(sprint_id, sprint)}")
        return 0

    if (
        current_id is not None
        and current_id != sprint_id
        and not _sprint_is_sealed(current_status)
    ):
        print(
            f"Refusing open-sprint: sprint {current_id} is not sealed "
            f"(current_sprint.status={current_status!r}). Seal it with "
            f"`{_operator_command('session_state.py', 'release')}` before opening "
            f"sprint {sprint_id}.",
            file=sys.stderr,
        )
        return 2

    updated_sprint = dict(sprint)
    updated_sprint.update(_open_fields(sprint, sprint_id, layer, app))
    if current_id != sprint_id:
        updated_sprint["id"] = sprint_id
        updated_sprint["status"] = "OPEN"
        updated_sprint.pop("name", None)
        updated_sprint.pop("slug", None)
    if name is not None:
        updated_sprint["name"] = name
    state["current_sprint"] = updated_sprint
    state["last_updated"] = now()
    save_state(state)
    print(f"✅ Sprint {sprint_id} opened.")
    print(f"{TITLE_PREFIX}{sprint_title(sprint_id, updated_sprint)}")
    return 0


def _block_refusal(text: str, sprint: dict | None) -> str | None:
    """Name why `block` must refuse, or None when it may write.

    Args:
        text: The stripped `--reason` value.
        sprint: The anchor's `current_sprint`, or None.

    Returns:
        str | None: The refusal sentence, or None to proceed.
    """
    if not text:
        return "--reason must not be empty."
    if not sprint:
        return "the anchor has no current_sprint."
    if _sprint_is_sealed(sprint.get("status")):
        return f"sprint {sprint.get('id')} is sealed; its status is not overwritten."
    return None


def block(reason: str) -> int:
    """Mark the current sprint BLOCKED and record why.

    Writes `current_sprint.status = BLOCKED` and `current_sprint.blocked_reason`,
    preserving every other key. The top-level SESSION status and lock fields are
    not touched. Never overwrites a sealed sprint's status (B-9, `a1b7a99`).

    Args:
        reason: Why the sprint is blocked; must not be empty or whitespace.

    Returns:
        int: 0 when written (including a re-block that overwrites the reason);
            2, with nothing written, on an empty reason, a missing
            `current_sprint`, or a sealed sprint.
    """
    text = reason.strip()
    state = load_state()
    sprint = state.get("current_sprint")
    refusal = _block_refusal(text, sprint)
    if refusal:
        print(f"Refusing block: {refusal}", file=sys.stderr)
        return 2
    again = sprint.get("status") == BLOCKED
    sprint["status"] = BLOCKED
    sprint["blocked_reason"] = text
    state["last_updated"] = now()
    save_state(state)
    verb = "re-blocked" if again else "blocked"
    print(f"Sprint {sprint.get('id')} {verb}: current_sprint.status={BLOCKED}, "
          f"blocked_reason={text!r}.")
    return 0


def unblock() -> int:
    """Lift a BLOCKED sprint back to OPEN and drop its reason.

    Writes `current_sprint.status = "OPEN"` (the value `open_sprint()` writes)
    and removes `blocked_reason`, preserving every other key. The top-level
    SESSION status and lock fields are not touched.

    Returns:
        int: 0 when lifted; 2, with nothing written, when there is no
            `current_sprint` or its status is not BLOCKED.
    """
    state = load_state()
    sprint = state.get("current_sprint")
    if not sprint:
        print("Refusing unblock: the anchor has no current_sprint.", file=sys.stderr)
        return 2
    if sprint.get("status") != BLOCKED:
        print(f"Refusing unblock: sprint {sprint.get('id')} status is "
              f"{sprint.get('status')!r}, not {BLOCKED}.", file=sys.stderr)
        return 2
    reason = sprint.pop("blocked_reason", None)
    sprint["status"] = "OPEN"
    state["last_updated"] = now()
    save_state(state)
    print(f"Sprint {sprint.get('id')} unblocked: current_sprint.status=OPEN, "
          f"lifted blocked_reason={reason!r}.")
    return 0


AUDIT_REPORT_RE = re.compile(r"^PIPELINE_AUDIT_REPORT-(\d+)\.md$")


def mark_audited(report: str) -> int:
    """Record that the pipeline audit for a sprint was completed.

    Writes `current_sprint.last_audit_sprint = NNN`, where NNN comes from the
    report's file name, preserving every other key of the anchor.

    Args:
        report: Path to `PIPELINE_AUDIT_REPORT-<NNN>.md`; the file must
            exist and NNN must not exceed `current_sprint.id`.

    Returns:
        int: 0 when the field was written; 2 when the report is missing,
            misnamed, or numbered above the current sprint (RA-11).
    """
    path = Path(report)
    match = AUDIT_REPORT_RE.match(path.name)
    if not path.is_file():
        print(f"Refusing mark-audited: report {report} does not exist.", file=sys.stderr)
        return 2
    if match is None:
        print(
            f"Refusing mark-audited: {path.name} is not named PIPELINE_AUDIT_REPORT-<NNN>.md.",
            file=sys.stderr,
        )
        return 2
    audited = int(match.group(1))
    state = load_state()
    sprint = state.get("current_sprint") or {}
    current_id = sprint.get("id")
    if not isinstance(current_id, int) or audited > current_id:
        print(
            f"Refusing mark-audited: report number {match.group(1)} exceeds "
            f"current_sprint.id ({current_id!r}).",
            file=sys.stderr,
        )
        return 2
    state["current_sprint"] = {**sprint, "last_audit_sprint": audited}
    state["last_updated"] = now()
    save_state(state)
    print(f"✅ last_audit_sprint set to {audited}.")
    return 0


def _add_claim_subparser(sub: argparse._SubParsersAction) -> None:
    """Register the `claim` subcommand and its flags on `sub`.

    Args:
        sub: Subparsers action from `parser.add_subparsers()`.
    """
    claim_parser = sub.add_parser("claim", help="Record this session as lock holder.")
    claim_parser.add_argument(
        "--session-id", required=False, default=None,
        help="UID of the claiming session. Omit under harnesses (Cursor) "
             "that expose none; a UID is generated.",
    )
    claim_parser.add_argument(
        "--takeover", action="store_true",
        help="Seize a lock left behind by a crashed session.",
    )
    claim_parser.add_argument(
        "--tool", choices=["claude-code", "cursor", "terminal"], default="terminal",
        help="Harness claiming the lock, recorded as session_tool.",
    )
    claim_parser.add_argument(
        "--delegation-mode", choices=["native", "sequential"], default=None,
        help="Execution mode (native: 8 roles; sequential: manual). "
             "If omitted, derived from --tool: cursor→sequential, others→native.",
    )
    claim_parser.add_argument(
        "--entry-point", choices=["boot", "claim"], default="claim",
        help="Caller issuing this claim, used only to word the refusal "
             "message's retry hint (S052-2): `boot` for "
             "`session_start.py --boot`, `claim` (default) for a direct "
             "invocation of this command.",
    )


def _add_mark_audited_subparser(sub: argparse._SubParsersAction) -> None:
    """Register the `mark-audited` subcommand and its `--report` flag.

    Args:
        sub: Subparsers action of the top-level parser.
    """
    mark_parser = sub.add_parser(
        "mark-audited",
        help="Write current_sprint.last_audit_sprint from a PIPELINE_AUDIT_REPORT-<NNN>.md.",
    )
    mark_parser.add_argument(
        "--report", required=True,
        help="Path to an existing PIPELINE_AUDIT_REPORT-<NNN>.md with NNN <= current_sprint.id.",
    )


def _add_require_released_subparser(sub: argparse._SubParsersAction) -> None:
    """Register `require-released` and its `--branch` / `--hotfix` flags.

    Args:
        sub: Subparsers action from `parser.add_subparsers()`.
    """
    require_parser = sub.add_parser(
        "require-released",
        help="Deployment preflight: tip must equal last_close_commit; refuse SUSPENDED.",
    )
    require_parser.add_argument(
        "--branch",
        default=None,
        help="Ref to check (default: HEAD). Use ai-sprint/[ID] when HEAD moved on.",
    )
    require_parser.add_argument(
        "--hotfix",
        default=None,
        help="RA-03 hotfix id (H-NNN): accept a tip past last_close_commit when its record, "
        "branch or subject, and ancestry all hold.",
    )


def _add_suspend_subparser(sub: argparse._SubParsersAction) -> None:
    """Register `suspend` and its `--hook-session-id` flag.

    Args:
        sub: Subparsers action from `parser.add_subparsers()`.
    """
    suspend_parser = sub.add_parser("suspend", help="End the SESSION with the sprint still open.")
    suspend_parser.add_argument(
        "--hook-session-id", default=None,
        help="Set by session_end_hook.py: the SessionEnd payload's session_id ('' when "
             "absent). Suspends only when it equals the anchor's session_id.",
    )


def _add_other_subparsers(sub: argparse._SubParsersAction) -> None:
    """Register every subcommand but `claim` (which `_add_claim_subparser` owns).

    Args:
        sub: Subparsers action from `parser.add_subparsers()`.
    """
    sub.add_parser("release", help="Seal the SPRINT at close.")
    _add_suspend_subparser(sub)
    block_parser = sub.add_parser(
        "block",
        help="Write current_sprint.status BLOCKED and blocked_reason (terminal remediation).",
    )
    block_parser.add_argument(
        "--reason", required=True, help="Why the sprint is blocked (non-empty)."
    )
    sub.add_parser("unblock", help="Lift a BLOCKED sprint back to OPEN and drop blocked_reason.")
    _add_require_released_subparser(sub)
    refresh_parser = sub.add_parser(
        "refresh-baseline",
        help="Post-deploy: set last_close_commit to the integrated tip.",
    )
    refresh_parser.add_argument(
        "--sha",
        default=None,
        help="Commit to record (default: HEAD). Use after merge to main.",
    )
    sub.add_parser(
        "set-topology",
        help="Write topology_version, derived from CHANGELOG.md + current_sprint.",
    )
    open_sprint_parser = sub.add_parser(
        "open-sprint",
        help=(
            "Write current_sprint.{id, status: OPEN, layer, app, path, branch} "
            "(name only with --name); refuse over an unsealed sprint."
        ),
    )
    open_sprint_parser.add_argument(
        "--id", required=True, type=int, dest="sprint_id",
        help="Sprint number to open.",
    )
    open_sprint_parser.add_argument(
        "--layer", default=None,
        help="Sprint layer (default: the anchor's value, else core).",
    )
    open_sprint_parser.add_argument(
        "--app", default=None,
        help="Sprint app (default: the anchor's value, else pipeline).",
    )
    open_sprint_parser.add_argument(
        "--name", default=None,
        help="Sprint name; a new id drops a stale name and slug.",
    )
    _add_mark_audited_subparser(sub)


def _build_parser() -> argparse.ArgumentParser:
    """Construct the `session_state.py` CLI parser (all subcommands/flags).

    Returns:
        argparse.ArgumentParser: Parser with every subcommand (`claim`,
            `release`, `suspend`, `block`, `unblock`, `require-released`, `refresh-baseline`,
            `set-topology`, `open-sprint`, `mark-audited`) and their flags registered.
    """
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = parser.add_subparsers(dest="command", required=True)
    _add_claim_subparser(sub)
    _add_other_subparsers(sub)
    return parser


def _dispatch(args: argparse.Namespace) -> int:
    """Run the subcommand `args.command` names.

    Args:
        args: Parsed namespace from `_build_parser().parse_args()`.

    Returns:
        int: Exit code of the invoked subcommand.
    """
    if args.command == "claim":
        return claim(
            args.session_id, args.takeover, args.tool, args.delegation_mode,
            args.entry_point,
        )
    if args.command == "suspend":
        return suspend(args.hook_session_id)
    if args.command == "block":
        return block(args.reason)
    if args.command == "unblock":
        return unblock()
    if args.command == "require-released":
        return require_released(args.branch, args.hotfix)
    if args.command == "refresh-baseline":
        return refresh_baseline(args.sha)
    if args.command == "set-topology":
        return set_topology()
    if args.command == "open-sprint":
        return open_sprint(args.sprint_id, args.layer, args.app, args.name)
    if args.command == "mark-audited":
        return mark_audited(args.report)
    return release()


def main() -> int:
    """Parse CLI arguments and dispatch to the named subcommand."""
    args = _build_parser().parse_args()
    try:
        return _dispatch(args)
    except safe_write.Refused as exc:
        print(f"❌ Session anchor refused: {exc}. Nothing was read or written through it. "
              "Make docs/active_state.json a regular file (the last mirrored copy is "
              ".agent_state/mirror.json) and re-run.", file=sys.stderr)
        session_end = args.command == "suspend" and args.hook_session_id is not None
        return 1 if session_end else 2


if __name__ == "__main__":
    sys.exit(main())
