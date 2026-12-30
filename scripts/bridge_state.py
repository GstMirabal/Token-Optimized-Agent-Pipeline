"""Bridge mirror integrity and staleness, for every harness and every boot path.

The bridge is the mirror a harness reads: ``.claude/`` (symlinks) or
``.cursor/`` (rendered copies). Two independent things can be wrong with it,
and a lock file proves neither:

* the mirror is **missing or incomplete** — wiped by ``git clean``, a manual
  deletion, or simply never installed on a fresh checkout;
* the mirror is **present but divergent** — its content no longer matches
  ``commands/`` and ``agents/``, or, for ``claude`` in the nucleus, its
  ``.claude/settings.json`` lacks what the installer would write (D11).

Before Sprint 041 the portable boot asked only whether ``.bridge_<target>.lock``
matched ``HEAD``, and for every target but ``cursor`` it could not detect either
condition. ``scripts/session_start.py --boot --tool claude-code`` therefore
printed ``content fresh`` on a checkout with no ``.claude/`` directory at all,
exit ``0``, and then never retried, because refreshing the lock made it match
``HEAD`` from that point on. ``hooks/on_init.py`` already held the correct
predicate (``bridge_intact``) and its own docstring named the portable boot as
its counterpart; it was never wired in. This module is that wiring, so the two
callers cannot drift apart again.

**Targets are independent.** Asking about one never inspects, installs or
removes the other: a repository worked from both harnesses has each mirror
repaired by whichever boot arrives first, and neither boot damages the other's
tree.

invoked_by: scripts/session_start.py, hooks/on_init.py

Usage:
    from bridge_state import bridge_stale, lock_stale, mirror_missing

    if bridge_stale(root, "claude", nucleus=True):
        ...  # run python3 scripts/install.py --target claude
"""

from __future__ import annotations

import json
import logging
import subprocess
import sys
from pathlib import Path

LOGGER = logging.getLogger("bridge_state")
TARGETS: tuple[str, ...] = ("claude", "cursor")

# Relative to the directory that holds the mirror. A broken symlink fails
# `Path.exists()`, so these cover a link whose destination vanished too.
CLAUDE_ANCHORS: tuple[Path, ...] = (
    Path(".claude/commands/agents/start.md"),
    Path(".claude/agents/principal_agent.md"),
)


def lock_path(root: Path, target: str) -> Path:
    """Path of the bridge lock for one target.

    Args:
        root: Framework checkout that holds the lock files.
        target: ``claude`` or ``cursor``.

    Returns:
        Path: ``<root>/.bridge_<target>.lock``, whether or not it exists.
    """
    return root / f".bridge_{target}.lock"


def lock_stale(root: Path, target: str) -> bool:
    """True when the lock is absent or does not record the current ``HEAD``.

    A fresh lock is **not** proof the mirror is intact — that is the defect
    this module exists for. Callers pair this with `bridge_stale`.

    Args:
        root: Framework checkout, used both for the lock and for ``git``.
        target: ``claude`` or ``cursor``.

    Returns:
        bool: True when the lock is missing, unreadable, or behind ``HEAD``.
    """
    lock = lock_path(root, target)
    if not lock.is_file():
        return True
    try:
        recorded = lock.read_text(encoding="utf-8").strip()
    except OSError:
        return True
    proc = subprocess.run(
        ["git", "rev-parse", "HEAD"],
        cwd=str(root),
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        return True
    return recorded != proc.stdout.strip()


def _names(directory: Path, suffix: str = ".md") -> set[str]:
    """Filenames with ``suffix`` directly under ``directory`` (empty when absent)."""
    if not directory.is_dir():
        return set()
    return {path.name for path in directory.glob(f"*{suffix}")}


def _claude_mirror_missing(host_dir: Path, framework_root: Path) -> bool:
    """True when the Claude mirror is absent, incomplete, or broken."""
    if any(not (host_dir / anchor).exists() for anchor in CLAUDE_ANCHORS):
        return True
    commands_missing = _names(framework_root / "commands") - _names(
        host_dir / ".claude" / "commands" / "agents"
    )
    agents_missing = _names(framework_root / "agents") - _names(
        host_dir / ".claude" / "agents"
    )
    return bool(commands_missing or agents_missing)


def _cursor_mirror_missing(host_dir: Path, framework_root: Path) -> bool:
    """True when the Cursor mirror is absent, incomplete, or missing a member.

    Before `F-049-2` this only asked ``is_dir()`` of two directories: deleting
    every ``.cursor/rules/*.mdc`` (including ``00-constitution.mdc``, the only
    ``alwaysApply: true`` rule that imports the governance constitution) and
    13 of 14 agents left this returning ``False`` — a Cursor session could
    boot green with zero governance rules loaded. `D4` gives Cursor the same
    membership test the Claude side already had, extended to ``rules/`` (which
    Claude's symlink mirror does not carry) and ``mcp.json``.

    Args:
        host_dir: Directory that holds ``.cursor/``.
        framework_root: Checkout holding ``commands/``, ``agents/`` and
            ``rules/`` — the source of truth for what should be mirrored.

    Returns:
        bool: True when an install is needed.
    """
    cursor = host_dir / ".cursor"
    if (
        not (cursor / "commands").is_dir()
        or not (cursor / "agents").is_dir()
        or not (cursor / "rules").is_dir()
        or not (cursor / "mcp.json").is_file()
    ):
        return True
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from cursor_adapter import expected_cursor_agent_names, expected_cursor_rule_names

    commands_missing = _names(framework_root / "commands") - _names(cursor / "commands")
    agents_missing = expected_cursor_agent_names(framework_root / "agents") - _names(
        cursor / "agents"
    )
    rules_missing = expected_cursor_rule_names(framework_root / "rules") - _names(
        cursor / "rules", ".mdc"
    )
    return bool(commands_missing or agents_missing or rules_missing)


def mirror_missing(
    host_dir: Path, target: str, *, framework_root: Path | None = None
) -> bool:
    """True when this target's mirror is absent or incomplete on disk.

    Args:
        host_dir: Directory that holds ``.claude/`` / ``.cursor/``. In the
            nucleus this is the framework checkout; in a host it is the host
            project root.
        target: ``claude`` or ``cursor``.
        framework_root: Checkout holding ``commands/`` and ``agents/``.
            Defaults to ``host_dir`` (the nucleus case).

    Returns:
        bool: True when an install is needed. Unknown targets return False —
        this module never speaks for a bridge it does not implement.
    """
    root = framework_root if framework_root is not None else host_dir
    if target == "claude":
        return _claude_mirror_missing(host_dir, root)
    if target == "cursor":
        return _cursor_mirror_missing(host_dir, root)
    return False


def _nucleus_settings_stale(root: Path) -> bool:
    """True when the installer would change the nucleus `.claude/settings.json`.

    Applies the steps of ``install._write_nucleus_settings`` to a copy of the
    settings, without writing. Keys the installer does not own do not count.

    Args:
        root: Nucleus root holding ``.claude/`` and ``claude/``.

    Returns:
        bool: True when the merged copy differs from the file, or when the
        comparison cannot be made (fail-closed): the file or the template is
        unreadable or malformed, or ``sandbox``, ``permissions`` or ``env`` is
        not an object, which the installer refuses.
    """
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    try:
        import install
        from merge_json import merge

        raw = install.safe_write.read_bytes(".claude/settings.json", root=root)
        before = {} if raw is None else json.loads(raw)
        if any(not isinstance(before.get(k, {}), dict)
               for k in ("sandbox", "permissions", "env")):
            return True
        block = install.nucleus_settings_block(root)
        merged = json.loads(json.dumps(before))
        install.prune_retired_keys(merged, block)
        merged = merge(merged, block)
        install.prune_stale_transcript_entries(merged, install.transcript_dir(root))
    except Exception as exc:  # noqa: BLE001 - fault boundary: unknown means stale
        LOGGER.warning("cannot compare .claude/settings.json: %s: %s", type(exc).__name__, exc)
        return True
    return merged != before


def content_stale(host_dir: Path, target: str, *, nucleus: bool) -> bool:
    """True when a present mirror's content diverges from its source.

    Claude's mirror is built from symlinks, so their content cannot drift while
    the links resolve, and `mirror_missing` covers membership. Its merged
    ``settings.json`` can drift, and is compared in the nucleus only (D11).
    Cursor's mirror is rendered copies, which can drift after the lock was
    written (Sprint 039).

    Args:
        host_dir: Directory that holds the mirror.
        target: ``claude`` or ``cursor``.
        nucleus: Same flag the Cursor renderer uses for its path rewrite.

    Returns:
        bool: True when the rendered copies, or the nucleus Claude settings,
        no longer match their source.
    """
    if target == "claude":
        return nucleus and _nucleus_settings_stale(host_dir)
    if target != "cursor":
        return False
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from cursor_adapter import commands_stale

    return bool(commands_stale(host_dir, nucleus=nucleus))


def bridge_stale(
    host_dir: Path,
    target: str,
    *,
    nucleus: bool,
    framework_root: Path | None = None,
) -> bool:
    """True when this target's bridge needs reinstalling.

    The union of both failure modes, which is what `workflows/start_workflow.md`
    Phase 1.5 has always promised and what no code implemented before Sprint 041.

    Args:
        host_dir: Directory that holds ``.claude/`` / ``.cursor/``.
        target: ``claude`` or ``cursor``.
        nucleus: Same flag the Cursor renderer uses for its path rewrite.
        framework_root: Checkout holding ``commands/`` and ``agents/``.
            Defaults to ``host_dir``.

    Returns:
        bool: True when ``install.py --target <target>`` must run.
    """
    if mirror_missing(host_dir, target, framework_root=framework_root):
        return True
    return content_stale(host_dir, target, nucleus=nucleus)


def _repo_root() -> Path:
    """This checkout's root — the parent of ``scripts/`` (nucleus-friendly)."""
    return Path(__file__).resolve().parent.parent


def main() -> int:
    """CLI: report bridge staleness for every target, outside session boot.

    `F-049-2`'s second gap: even once `mirror_missing` could detect an
    incomplete mirror, nothing let an auditor ask "is the bridge intact?"
    without running a full session boot. Invoked by ``make bridge-state``.

    Returns:
        int: 2 when any target needs reinstalling, 0 when every target is
        fresh.
    """
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from _mode import is_nucleus

    nucleus = is_nucleus()
    root = _repo_root()
    host_dir = root if nucleus else root.parent
    exit_code = 0
    for target in TARGETS:
        stale = bridge_stale(host_dir, target, nucleus=nucleus, framework_root=root)
        print(f"{target}: {'STALE — reinstall needed' if stale else 'fresh'}")
        if stale:
            exit_code = 2
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
