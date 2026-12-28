"""Shadow-copy the state anchor, so a corrupt or lost one is recoverable.

**Host-scoped**: the root is the project being worked, which is the directory
this hook fires in. Both paths below are deliberately relative and MUST NOT be
anchored to `scripts/_root.py` — the anchor and its mirror belong to the host,
and pointing them at the framework would mirror the wrong repository's state
(Sprint 023 `C0.3`).

Both paths are agent-writable and the hook runs outside the sandbox, so both go
through `hooks/safe_write.py`: a symbolic link in either is refused, never
followed.

invoked_by: claude/settings.hooks.json Stop hook, close_workflow.md#state_sync.
"""
import json
import sys
from pathlib import Path

# Ahead of every other entry, so a `hooks` package on PYTHONPATH, the host's
# included, is not imported instead.
sys.path[:0] = [str(Path(__file__).resolve().parent.parent)]
from hooks import safe_write

ACTIVE_STATE = Path("docs/active_state.json")
MIRROR_STATE = Path(".agent_state/mirror.json")

def mirror_active_state() -> bool:
    """State redundancy (agents.md §5 state_anchor, Sprint #031): shadow copy of the active state to prevent data loss.

    Returns:
        False when the mirror was skipped and one line on stderr says why;
        True otherwise, an absent anchor included.
    """
    # A failure is not fatal: the Stop hook must not interrupt the session. One
    # stderr line satisfies agents.md §1 exception_handling without happy-path noise.
    try:
        content = safe_write.read_bytes(ACTIVE_STATE)
        if content is None:
            return True
        json.loads(content)  # Verify valid JSON before mirroring
        safe_write.replace_bytes(MIRROR_STATE, content)
    except ValueError:
        print(
            "[state_mirror] active_state.json is not valid JSON; mirror skipped",
            file=sys.stderr,
        )
        return False
    except OSError as exc:
        print(f"[state_mirror] mirror skipped: {exc}", file=sys.stderr)
        return False
    return True


if __name__ == "__main__":
    # Invoked directly as a Claude Code Stop hook (see claude/settings.hooks.json).
    mirror_active_state()
