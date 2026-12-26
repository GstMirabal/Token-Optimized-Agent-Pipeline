"""Record hook errors as raw material for heuristic distillation.

**Host-scoped**: the root is the project being worked. `memory/` belongs to the
host and is purged at its sprint close, so this path MUST NOT be anchored to
`scripts/_root.py` — doing so would write a host's error log into the framework
submodule, which `agents.md §3 strict_rule` forbids outright (Sprint 023 `C0.3`).

The path is agent-writable and the hooks run outside the sandbox, so the file is
read and replaced through `hooks/safe_write.py`: a symbolic link is refused.

invoked_by: hooks/on_commit.py, hooks/on_init.py.
"""
import json
from datetime import datetime
from pathlib import Path

from hooks import safe_write

# Note: As these hooks are triggered from the root, we use relative paths from the root.
TELEMETRY_PATH = Path("memory/telemetry/raw_errors.json")

def log_error(hook_name: str, error_type: str, details: str):
    """Logs errors for heuristic distillation (Sprint #028 / #031)."""
    try:
        content = safe_write.read_bytes(TELEMETRY_PATH)
        data = [] if content is None else json.loads(content)

        data.append({
            "timestamp": datetime.now().isoformat(),  # noqa: DTZ005  # naive local time is the existing log format; tz-aware would change recorded values
            "hook": hook_name,
            "type": error_type,
            "details": details
        })

        safe_write.replace_bytes(TELEMETRY_PATH, json.dumps(data, indent=2).encode())
    except Exception as e:  # noqa: BLE001  # fault boundary: a logging failure must not change the hook exit code
        print(f"⚠️ [TELEMETRY] Failed to log error: {e}")
