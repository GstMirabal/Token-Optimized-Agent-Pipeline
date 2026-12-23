"""Structural queries over ``graphify-out/graph.json`` by file and symbol.

Agents ask the graph for structure (a symbol, a file), never in natural
language (``Sprint 060`` D14). This module answers five query kinds from the
call and import edges of the graph:

* ``callers <file> <symbol>``: functions that call the symbol.
* ``callees <file> <symbol>``: functions the symbol calls.
* ``dependents <file>``: files that import the file directly.
* ``impact <file>``: the transitive closure of ``dependents``.
* ``path <file> <from_symbol> <to_symbol>``: a shortest call path between two
  functions of the file, or ``null`` when none exists.

Edge direction. Every relation is normalised to one convention, "source calls
or imports target", through ``RELATION_DIRECTION``, whatever direction the
relation type stores. graphify 0.9.121 stores ``calls``, ``imports`` and
``imports_from`` source to target (measured: 3810, 824 and 328 edges); the
reversed names in the table (``called_by``, ``imported_by``) are normalised
when present and do not occur in that graph.

Coverage statement (``agents.md`` section 1 ``fail_closed_claims``): a call is
a ``calls`` edge between two function nodes (``_callable`` nodes whose label
ends in ``()`` and does not start with ``.``), across files included; an import
is an ``imports``/``imports_from`` edge from a module node to a node of another
file. ``indirect_call`` and ``references`` edges are not calls and are ignored.
A symbol is a function node name; methods are not queryable. ``path`` follows
call edges only.

Output: JSON on stdout. A sorted list of ``file::symbol`` (call queries) or of
file paths (import queries); ``path`` prints ``{"path": [...]}`` or
``{"path": null}``. The graph is never printed.

Which graph. An explicit ``--root`` always wins. Without it, in a host the root
is the parent of the framework checkout, so the command reads the graph of the
project (``<host>/graphify-out/``); in the nucleus the root is this checkout
(``_mode.is_nucleus`` decides). A copy installed without ``_mode.py`` cannot
decide and exits 2 unless ``--root`` is given.

invoked_by: scripts/graph_mcp.py (M-04); agents/principal_agent.md, agents/rule_validator.md, agents/qa_agent.md, agents/implementer_agent.md, agents/doc_orchestrator.md (M-07..M-11).

Usage:
    python3 scripts/graph_query.py [--graph graphify-out/graph.json] [--root <dir holding graphify-out/>] <kind> <operands>

Exit codes:
    0 - an answer is printed, an empty list included
    2 - ``graph.json`` is missing, oversized or unparsable, the file or symbol
        is unknown to the graph, the arguments are bad, or ``--root`` is missing
        and ``_mode.py`` cannot be imported
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import deque
from collections.abc import Callable
from pathlib import Path
from typing import NamedTuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _root import agents_root
from graph_battery import GRAPH_DEFAULT, load_graph

# relation -> (edge kind, stored target to source). Normalised to source acts on target.
RELATION_DIRECTION: dict[str, tuple[str, bool]] = {
    "calls": ("call", False),
    "called_by": ("call", True),
    "imports": ("import", False),
    "imports_from": ("import", False),
    "imported_by": ("import", True),
}


class GraphQueryError(Exception):
    """A query cannot be answered: unknown file or symbol."""


class Index(NamedTuple):
    """Normalised relations of one graph.

    Attributes:
        files: Files that own at least one node.
        funcs: Function node id to ``file::symbol``.
        calls: ``(caller id, callee id)`` pairs.
        imports: ``(importer file, imported file)`` pairs.
    """

    files: frozenset[str]
    funcs: dict[str, str]
    calls: frozenset[tuple[str, str]]
    imports: frozenset[tuple[str, str]]


def _is_function_node(node: dict[str, object], label: str) -> bool:
    """Whether a graph node is a module-level function node."""
    return bool(node.get("_callable")) and label.endswith("()") and not label.startswith(".")


def _index_nodes(nodes: list[object]) -> tuple[dict[str, str], set[str], dict[str, str]]:
    """Index nodes that carry a source file.

    Returns:
        tuple: ``(file of node id, module node ids, ``file::symbol`` of function ids)``.
    """
    file_of: dict[str, str] = {}
    modules: set[str] = set()
    funcs: dict[str, str] = {}
    for node in nodes:
        if not isinstance(node, dict):
            continue
        file = node.get("source_file")
        if not isinstance(file, str) or not file:
            continue
        ident, label = str(node.get("id")), str(node.get("label", ""))
        file_of[ident] = file
        if label == Path(file).name:
            modules.add(ident)
        if _is_function_node(node, label):
            funcs[ident] = f"{file}::{label[:-2]}"
    return file_of, modules, funcs


def _oriented_edges(links: list[object]) -> list[tuple[str, str, str]]:
    """Return ``(kind, source, target)`` of every call or import edge, direction normalised."""
    edges: list[tuple[str, str, str]] = []
    for edge in links:
        if not isinstance(edge, dict) or edge.get("relation") not in RELATION_DIRECTION:
            continue
        kind, reverse = RELATION_DIRECTION[str(edge["relation"])]
        src, dst = str(edge.get("source")), str(edge.get("target"))
        edges.append((kind, dst, src) if reverse else (kind, src, dst))
    return edges


def build_index(graph: dict[str, object]) -> Index:
    """Build the normalised call and import relations of a graph.

    Args:
        graph: Parsed graph from ``graph_battery.load_graph``.

    Returns:
        Index: Files, function names, call pairs and import pairs.
    """
    file_of, modules, funcs = _index_nodes(graph["nodes"])  # type: ignore[arg-type]
    edges = _oriented_edges(graph["links"])  # type: ignore[arg-type]
    calls = {(s, d) for kind, s, d in edges if kind == "call" and s in funcs and d in funcs and s != d}
    imports = {
        (file_of[s], file_of[d])
        for kind, s, d in edges
        if kind == "import" and s in modules and d in file_of and file_of[s] != file_of[d]
    }
    return Index(frozenset(file_of.values()), funcs, frozenset(calls), frozenset(imports))


def _require_file(index: Index, file: str) -> None:
    """Raise ``GraphQueryError`` when no node of the graph belongs to ``file``."""
    if file not in index.files:
        raise GraphQueryError(f"unknown file: {file}")


def _function_ids(index: Index, file: str, symbol: str) -> set[str]:
    """Return the ids of function ``symbol`` in ``file``; raise when there is none."""
    _require_file(index, file)
    wanted = f"{file}::{symbol}"
    found = {ident for ident, name in index.funcs.items() if name == wanted}
    if not found:
        raise GraphQueryError(f"unknown symbol: {wanted}")
    return found


def callers(index: Index, file: str, symbol: str) -> list[str]:
    """List the functions that call ``symbol`` of ``file``.

    Args:
        index: Normalised graph relations.
        file: Repository-relative path of the file that defines the symbol.
        symbol: Function name.

    Returns:
        list[str]: Sorted ``file::symbol`` entries.

    Raises:
        GraphQueryError: Unknown file or symbol.
    """
    targets = _function_ids(index, file, symbol)
    return sorted({index.funcs[src] for src, dst in index.calls if dst in targets})


def callees(index: Index, file: str, symbol: str) -> list[str]:
    """List the functions that ``symbol`` of ``file`` calls.

    Args:
        index: Normalised graph relations.
        file: Repository-relative path of the file that defines the symbol.
        symbol: Function name.

    Returns:
        list[str]: Sorted ``file::symbol`` entries.

    Raises:
        GraphQueryError: Unknown file or symbol.
    """
    sources = _function_ids(index, file, symbol)
    return sorted({index.funcs[dst] for src, dst in index.calls if src in sources})


def dependents(index: Index, file: str) -> list[str]:
    """List the files that import ``file`` directly.

    Args:
        index: Normalised graph relations.
        file: Repository-relative path of the imported file.

    Returns:
        list[str]: Sorted file paths.

    Raises:
        GraphQueryError: Unknown file.
    """
    _require_file(index, file)
    return sorted({src for src, dst in index.imports if dst == file})


def impact(index: Index, file: str) -> list[str]:
    """List every file that depends on ``file``, directly or transitively.

    Args:
        index: Normalised graph relations.
        file: Repository-relative path of the changed file.

    Returns:
        list[str]: Sorted file paths, ``file`` itself excluded.

    Raises:
        GraphQueryError: Unknown file.
    """
    _require_file(index, file)
    importers: dict[str, set[str]] = {}
    for src, dst in index.imports:
        importers.setdefault(dst, set()).add(src)
    seen: set[str] = set()
    pending = [file]
    while pending:
        fresh = importers.get(pending.pop(), set()) - seen
        seen |= fresh
        pending.extend(fresh)
    return sorted(seen - {file})


def path(index: Index, file: str, source: str, target: str) -> list[str] | None:
    """Find a shortest call path from ``source`` to ``target`` of ``file``.

    Args:
        index: Normalised graph relations.
        file: Repository-relative path that defines both functions.
        source: Calling function name.
        target: Called function name.

    Returns:
        list[str] | None: ``file::symbol`` entries from source to target, or
            ``None`` when no call path exists.

    Raises:
        GraphQueryError: Unknown file or symbol.
    """
    starts = _function_ids(index, file, source)
    goals = _function_ids(index, file, target)
    forward: dict[str, set[str]] = {}
    for src, dst in index.calls:
        forward.setdefault(src, set()).add(dst)
    parent: dict[str, str | None] = {ident: None for ident in starts}
    queue = deque(sorted(starts))
    while queue:
        node = queue.popleft()
        if node in goals:
            return _unwind(index, parent, node)
        fresh = sorted(forward.get(node, set()) - parent.keys())
        parent.update({nxt: node for nxt in fresh})
        queue.extend(fresh)
    return None


def _unwind(index: Index, parent: dict[str, str | None], node: str | None) -> list[str]:
    """Walk ``parent`` links back from ``node`` and return the path in call order."""
    names: list[str] = []
    while node is not None:
        names.append(index.funcs[node])
        node = parent[node]
    return names[::-1]


def run_query(index: Index, kind: str, operands: list[str]) -> object:
    """Dispatch one query kind.

    Args:
        index: Normalised graph relations.
        kind: ``callers``, ``callees``, ``dependents``, ``impact`` or ``path``.
        operands: File first, then the symbols the kind needs.

    Returns:
        object: A list, or ``{"path": [...] | None}`` for ``path``.

    Raises:
        GraphQueryError: Unknown file or symbol.
    """
    if kind == "path":
        return {"path": path(index, *operands)}
    queries: dict[str, Callable[..., list[str]]] = {"callers": callers, "callees": callees, "dependents": dependents, "impact": impact}
    return queries[kind](index, *operands)


def _build_parser() -> argparse.ArgumentParser:
    """Build the command-line parser: global options plus one subcommand per kind."""
    parser = argparse.ArgumentParser(description="Structural queries over graph.json.")
    parser.add_argument("--graph", default=GRAPH_DEFAULT, help="graph.json path, relative to --root")
    root_help = "directory holding the graph (default: the host project; in the nucleus, this checkout)"
    parser.add_argument("--root", default=None, help=root_help)
    sub = parser.add_subparsers(dest="kind", required=True)
    shapes = {
        "callers": ("file", "symbol"),
        "callees": ("file", "symbol"),
        "dependents": ("file",),
        "impact": ("file",),
        "path": ("file", "from_symbol", "to_symbol"),
    }
    for kind, operands in shapes.items():
        command = sub.add_parser(kind)
        for operand in operands:
            command.add_argument(operand)
    return parser


def main(argv: list[str] | None = None) -> int:
    """Answer one query and print it as JSON.

    Args:
        argv: Argument vector; ``None`` reads ``sys.argv``.

    Returns:
        int: ``0`` when an answer is printed, ``2`` on a missing, oversized or
            unparsable graph, an unknown file or symbol, bad arguments, or a
            missing ``--root`` when ``_mode.py`` cannot be imported.
    """
    parser = _build_parser()
    args = vars(parser.parse_args(argv))
    root_arg, graph_arg, kind = args.pop("root"), args.pop("graph"), args.pop("kind")
    try:
        if root_arg:
            root = Path(root_arg)
        else:
            # Lazy: the installed graph-server copy has no _mode.py.
            from _mode import is_nucleus

            root = agents_root() if is_nucleus() else agents_root().parent
        index = build_index(load_graph(root / graph_arg))
        result = run_query(index, kind, list(args.values()))
    except Exception as exc:  # noqa: BLE001 - fault boundary: any failure is a refusal, never a silent empty answer
        print(f"graph_query: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
