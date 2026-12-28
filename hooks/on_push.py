"""Reject force-push and non-fast-forward updates to existing refs.

The Claude Code ``permissions.deny`` list blocks ``git push --force`` only
inside Claude Code. Under Cursor there is no equivalent guard; this native
``pre-push`` hook covers every tool path into the repository.

``rm -rf /`` is intentionally out of scope — that guard remains Claude Code
exclusive (roadmap line 984).

The query reads the stored history (`KI-063-5`): replace refs, graft files and
the commit-graph are not read, so none of them can show a rewrite as a
fast-forward. Their presence alone does not reject a push.

invoked_by: .git/hooks/pre-push, installed by scripts/install.py.

Exit codes:
    0 — push allowed
    1 — push rejected (any non-zero exit blocks ``git push``)
"""
from __future__ import annotations

import os
import subprocess
import sys

ZERO_SHA = "0" * 40
# git reads history as stored; `GIT_GRAFT_FILE` is set per call.
GIT_COMMAND = ("git", "--no-replace-objects", "-c", "core.commitGraph=false")


def ref_update_allowed(local_sha: str, remote_sha: str) -> bool:
    """Return True when the update creates, deletes or fast-forwards a ref.

    A query that git cannot answer gives False.
    """
    if remote_sha == ZERO_SHA:
        return True
    if local_sha == ZERO_SHA:
        return True
    result = subprocess.run(
        [*GIT_COMMAND, "merge-base", "--is-ancestor", remote_sha, local_sha],
        env={**os.environ, "GIT_GRAFT_FILE": os.devnull},
        capture_output=True,
        text=True,
        check=False,
    )
    return result.returncode == 0


def main() -> int:
    for line in sys.stdin:
        stripped = line.strip()
        if not stripped:
            continue
        parts = stripped.split()
        if len(parts) != 4:
            continue
        _local_ref, local_sha, remote_ref, remote_sha = parts
        if ref_update_allowed(local_sha, remote_sha):
            continue
        print(
            f"❌ [ON_PUSH] Rejected non-fast-forward update to {remote_ref}. "
            "Force-push and history rewrite are blocked.",
            file=sys.stderr,
        )
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
