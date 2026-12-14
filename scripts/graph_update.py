"""Rebuild the graphify code graph of the current directory and exit non-zero on failure.

History: through graphifyy 0.8.30, `graphify.extract.extract` called `_extract_parallel`
when `len(uncached_work) >= _PARALLEL_THRESHOLD` (20) and `ProcessPoolExecutor.__init__`
raised `PermissionError` under the Claude Code sandbox (`os.sysconf("SC_SEM_NSEMS_MAX")`),
so `graphify update .` printed `[graphify watch] Rebuild failed: [Errno 1] Operation not
permitted`; this script raised `_PARALLEL_THRESHOLD` to keep the extraction in-process.
Measured on graphifyy 0.9.121 under the sandbox (Sprint 060 K-01): `_extract_parallel`
catches `OSError` and returns False, so the caller falls back to sequential extraction
(`warning: parallel extraction unavailable ([Errno 1] Operation not permitted); falling
back to sequential.`) and `graphify update .` exits 0. The override was therefore removed;
this script no longer touches `graphify.extract`.

Remaining purpose: one sanctioned entry point (`agents.md` `graph_sync`) that calls
`graphify.watch._rebuild_code` and fails closed: exit 1 with one stderr line when graphify
cannot be imported, when `graphify.watch` lacks `_rebuild_code`, or when `_rebuild_code`
returns False or raises. Exit 0 only when it returns True.

invoked_by: Makefile targets graphify-update and graphify-rebuild, rules/graphify.md.

Usage:
    venv_skillopt/bin/python -I scripts/graph_update.py [--force]
    .agents/venv_skillopt/bin/python -I .agents/scripts/graph_update.py [--force]
"""

from __future__ import annotations

import argparse
import importlib
import sys
from pathlib import Path
from typing import Any


def _fail(message: str) -> int:
    """Print one stderr line and return the failure exit code.

    Args:
        message: Reason for the failure.

    Returns:
        int: Always 1.
    """
    print(f"graph_update: {message}", file=sys.stderr)
    return 1


def _load() -> Any | str:
    """Import `graphify.watch` and check the attribute the rebuild needs.

    Returns:
        Any | str: The `graphify.watch` module, or the failure reason.
    """
    try:
        watch = importlib.import_module("graphify.watch")
    except Exception as exc:  # noqa: BLE001 - any import failure is a refusal
        return f"cannot import graphify: {exc!r}"
    if not hasattr(watch, "_rebuild_code"):
        return "graphify.watch has no _rebuild_code"
    return watch


def main(argv: list[str] | None = None) -> int:
    """Rebuild the graph of the current working directory.

    Args:
        argv: Command-line arguments; `None` reads `sys.argv`.

    Returns:
        int: 0 when `_rebuild_code` returned True, otherwise 1.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--force", action="store_true", help="rebuild even if unchanged")
    args = parser.parse_args(argv)
    loaded = _load()
    if isinstance(loaded, str):
        return _fail(loaded)
    watch = loaded
    try:
        ok = watch._rebuild_code(Path("."), force=args.force)
    except Exception as exc:  # noqa: BLE001 - fault boundary: report and exit non-zero
        return _fail(f"_rebuild_code raised {exc!r}")
    if ok is not True:
        return _fail("_rebuild_code returned False")
    return 0


if __name__ == "__main__":
    sys.exit(main())
