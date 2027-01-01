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
cannot be imported, when `graphify.watch` lacks `_rebuild_code`, when `graph.json` cannot be
rewritten, or when `_rebuild_code` returns False or raises. Exit 0 only when it returns True.

Graph of another checkout (`KI-064-13`): graphify 0.9.121 keeps the nodes and edges of files
with an absolute path outside the project, also with `--force`. Before the rebuild this script
removes them from `graph.json` when `_origin` is `ast`: their path is not of this project, and
the rebuild computes the AST items of the files that it scans at no cost. The removal does not
turn on `--force`, which would turn off the guards of graphify against a rebuild that loses
nodes. It does not remove semantic items, which an LLM provider was paid for, nor items without
`_origin`. graphify then
drops an edge or hyperedge, semantic ones included, when a node that it joins was removed and
the rebuild does not compute a node with the same id.
Limits: an item with a relative path is left to graphify, which can keep it when the path
leaves the project, when it is an edge of a file that does not exist, or when `.graphify_root`
names another checkout, as `graphify extract` writes it; the removal does not take the rebuild
lock of graphify; graphify does not scan a document that has semantic nodes, so the AST items of
such a document that are removed are not computed again.

invoked_by: Makefile targets graphify-update and graphify-rebuild, rules/graphify.md.

Usage:
    venv_skillopt/bin/python -I scripts/graph_update.py [--force]
    .agents/venv_skillopt/bin/python -I .agents/scripts/graph_update.py [--force]
"""

from __future__ import annotations

import argparse
import importlib
import json
import os
import shutil
import sys
import tempfile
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


def _is_foreign(item: object, root: Path) -> bool:
    """Tell whether an item of the graph is an AST item of a file outside the project.

    Args:
        item: Node or edge.
        root: The project directory.

    Returns:
        bool: True when `_origin` is `ast` and `source_file` is an absolute path
            outside `root`, as written and with its links resolved.
    """
    if not isinstance(item, dict) or item.get("_origin") != "ast":
        return False
    source = item.get("source_file")
    if not isinstance(source, str) or not os.path.isabs(source):
        return False
    paths = (Path(os.path.normpath(source)), Path(os.path.realpath(source)))
    return not any(path.is_relative_to(root) for path in paths)


def _replace(path: Path, text: str) -> None:
    """Replace a file in one step, with its permissions.

    Args:
        path: Existing file.
        text: New content.
    """
    handle, name = tempfile.mkstemp(dir=path.parent, suffix=".tmp")
    try:
        with os.fdopen(handle, "w", encoding="utf-8") as tmp:
            tmp.write(text)
        shutil.copymode(path, name)
        os.replace(name, path)
    except BaseException:
        os.unlink(name)
        raise


def _drop_foreign(graph_path: Path) -> int:
    """Remove from `graph.json` the AST items of files outside the current directory.

    Args:
        graph_path: The graph; one that is missing, unparsable or of another shape
            is left to graphify.

    Returns:
        int: Number of nodes and edges removed.
    """
    if not graph_path.is_file():
        return 0
    try:
        graph = json.loads(graph_path.read_text(encoding="utf-8"))
    except ValueError:
        return 0
    if not isinstance(graph, dict):
        return 0
    root = Path.cwd()
    removed = 0
    for bucket in ("nodes", "links", "edges"):
        items = graph.get(bucket)
        if isinstance(items, list):
            graph[bucket] = [item for item in items if not _is_foreign(item, root)]
            removed += len(items) - len(graph[bucket])
    if removed:
        _replace(graph_path, json.dumps(graph))
    return removed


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
        removed = _drop_foreign(Path(getattr(watch, "_GRAPHIFY_OUT", "graphify-out")) / "graph.json")
    except Exception as exc:  # noqa: BLE001 - fault boundary: report and exit non-zero
        return _fail(f"cannot check or rewrite graph.json: {exc!r}")
    if removed:
        print(f"graph_update: removed {removed} items of files outside this directory")
    try:
        ok = watch._rebuild_code(Path("."), force=args.force)
    except Exception as exc:  # noqa: BLE001 - fault boundary: report and exit non-zero
        return _fail(f"_rebuild_code raised {exc!r}")
    if ok is not True:
        return _fail("_rebuild_code returned False")
    return 0


if __name__ == "__main__":
    sys.exit(main())
