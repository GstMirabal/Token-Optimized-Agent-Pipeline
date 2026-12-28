"""Reject force-push and non-fast-forward updates to existing refs.

The Claude Code ``permissions.deny`` list blocks ``git push --force`` only
inside Claude Code. Under Cursor there is no equivalent guard; this is the
native ``pre-push`` hook for that case.

This native git hook catches mistakes. It does not stop whoever writes the git
command, its environment or the files of .git/: --no-verify skips it. A deletion
of ``main`` is allowed, so deleting it and then creating it rewrites it (a limit
accepted by the human on 2026-12-28).

``rm -rf /`` is intentionally out of scope — that guard remains Claude Code
exclusive (roadmap line 984).

The query reads the stored history (`KI-063-5`): replace refs, graft files and
the commit-graph are not read, so none of them can show a rewrite as a
fast-forward. Their presence alone does not reject a push. It also fetches no
missing object (`KI-066-7`), so a partial clone runs no program for it.

Each input line is ``<source> <local id> <remote ref> <remote id>``. Only the
source can hold a space, so the line is split at its last three. A line that
does not give four fields with two object ids of one length is refused.

invoked_by: .git/hooks/pre-push, installed by scripts/install.py.

Exit codes:
    0 — push allowed
    1 — push rejected (any non-zero exit blocks ``git push``)
"""
from __future__ import annotations

import os
import re
import subprocess
import sys

OBJECT_ID = re.compile(rb"[0-9a-fA-F]{40}|[0-9a-fA-F]{64}")
# git reads history as stored; the two `GIT_` variables are set per call.
GIT_COMMAND = ("git", "--no-replace-objects", "-c", "core.commitGraph=false")


def ref_update_allowed(local_sha: str, remote_sha: str) -> bool:
    """Return True when the update creates, deletes or fast-forwards a ref.

    A query that git cannot answer gives False.
    """
    # An id of only zeros is the absent ref: a creation or a deletion.
    if not remote_sha.strip("0") or not local_sha.strip("0"):
        return True
    result = subprocess.run(
        [*GIT_COMMAND, "merge-base", "--is-ancestor", remote_sha, local_sha],
        env={**os.environ, "GIT_GRAFT_FILE": os.devnull, "GIT_NO_LAZY_FETCH": "1"},
        capture_output=True,
        text=True,
        check=False,
    )
    return result.returncode == 0


def parse_update(line: bytes) -> tuple[str, bytes, str] | None:
    """Return (local id, remote ref, remote id), or None if not understood."""
    fields = line.rsplit(b" ", 3)
    if len(fields) != 4 or not all(fields):
        return None
    _source, local_sha, remote_ref, remote_sha = fields
    ids = (local_sha, remote_sha)
    if not all(map(OBJECT_ID.fullmatch, ids)) or len(local_sha) != len(remote_sha):
        return None
    return local_sha.decode("ascii"), remote_ref, remote_sha.decode("ascii")


def printable(raw: bytes) -> str:
    """Return ``raw`` as text with every non-printable character escaped."""
    text = raw.decode("utf-8", "backslashreplace")
    return "".join(c if c.isprintable() else ascii(c)[1:-1] for c in text)


def refusal(line: bytes) -> str | None:
    """Return why the update on ``line`` is refused, or None if it is allowed."""
    update = parse_update(line)
    if update is None:
        return (
            "Rejected the push: an input line is not understood (expected "
            "'<source> <local id> <remote ref> <remote id>', each id 40 or 64 "
            f"hexadecimal digits): '{printable(line)}'"
        )
    local_sha, remote_ref, remote_sha = update
    if ref_update_allowed(local_sha, remote_sha):
        return None
    return (
        f"Rejected non-fast-forward update to {printable(remote_ref)}. "
        "Force-push and history rewrite are blocked."
    )


def main() -> int:
    """Judge each line git sends on stdin; the first refused one ends the run."""
    # Bytes: a source expression need not be UTF-8, and only LF ends a line.
    for raw in sys.stdin.buffer:
        reason = refusal(raw.removesuffix(b"\n"))
        if reason is not None:
            print(f"❌ [ON_PUSH] {reason}", file=sys.stderr)
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
