"""Fixed battery of structural queries: knowledge graph against the Python AST.

``graphify-out/graph.json`` is the structural index agents query by symbol and
file (``Sprint 060`` D14). An index that answers a structural question wrongly,
or holds an edge backwards, makes every agent that trusts it wrong at no cost.
This script asks the graph a fixed list of questions (``BATTERY``) and answers
the same questions from the stdlib ``ast`` module over the framework sources.
Both answers come from one query engine (``answer``) fed with two relation
sets, so a difference can only come from the relations, not from the query.

Query kinds: ``callers`` and ``callees`` (functions of one file calling or
called by a function), ``dependents`` (files importing a file), ``impact``
(transitive dependents) and ``path`` (a call path between two functions of one
file).

Coverage statement (``agents.md`` section 1 ``fail_closed_claims``): the
battery is a fixed list, not a coverage claim over the graph. The AST truth
holds only these relations over ``scripts/*.py`` and ``hooks/*.py``:
(1) a call is a ``Name`` call from a module-level function to another
module-level function of the same file; (2) an import is an ``import X`` or
``from X import ...`` whose module ``X`` resolves to one of those files.
Inverted edges are looked for over every such file, not only the battery.

invoked_by: agents/qa_agent.md Gate 1, workflows/pipeline_workflow.md Phase 7.

Usage:
    python3 scripts/graph_battery.py [--graph graphify-out/graph.json] [--root <framework root>]

Exit codes:
    0 - every battery query equals the AST answer and there are 0 inverted edges
    2 - a query differs, an edge is inverted, ``graph.json`` is missing or
        unparsable, or a battery symbol is missing from the source
"""

from __future__ import annotations

import argparse
import ast
import json
import sys
from pathlib import Path
from typing import NamedTuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _root import agents_root

GRAPH_DEFAULT = "graphify-out/graph.json"
MAX_GRAPH_BYTES = 64 * 1024 * 1024
SCAN_DIRS = ("scripts", "hooks")
IMPORT_RELATIONS = frozenset({"imports", "imports_from"})
FUNCTION_KINDS = frozenset({"callers", "callees", "path"})


class Case(NamedTuple):
    """One battery query.

    Attributes:
        kind: ``callers``, ``callees``, ``dependents``, ``impact`` or ``path``.
        file: Repository-relative path of the subject file.
        symbol: Subject function (empty for ``dependents`` and ``impact``).
        other: Target function of a ``path`` query (empty otherwise).
    """

    kind: str
    file: str
    symbol: str = ""
    other: str = ""


class Relations(NamedTuple):
    """Directed relations one source (the AST or the graph) holds.

    Attributes:
        calls: ``(file, caller, callee)`` triples within one file.
        imports: ``(importer file, imported file)`` pairs.
    """

    calls: frozenset[tuple[str, str, str]]
    imports: frozenset[tuple[str, str]]


class Truth(NamedTuple):
    """AST ground truth.

    Attributes:
        funcs: Module-level function names per scanned file.
        relations: Calls and imports computed from the syntax trees.
    """

    funcs: dict[str, frozenset[str]]
    relations: Relations


class BatteryError(Exception):
    """The battery cannot run: graph missing, unparsable or malformed."""


SESSION = "scripts/session_start.py"
COMMIT = "hooks/on_commit.py"

BATTERY: tuple[Case, ...] = (
    Case("callees", SESSION, "_install_lock_notes"),
    Case("callers", SESSION, "_run_install_lock"),
    Case("callees", SESSION, "build_briefing"),
    Case("callers", SESSION, "apply_line_cap"),
    Case("callees", COMMIT, "_credible_findings"),
    Case("callers", COMMIT, "_credible_findings"),
    Case("dependents", "scripts/_mode.py"),
    Case("dependents", "scripts/_root.py"),
    Case("dependents", "hooks/telemetry.py"),
    Case("impact", "scripts/bridge_state.py"),
    Case("impact", "scripts/_mode.py"),
    Case("path", SESSION, "run_boot", "_run_install_lock"),
    Case("path", SESSION, "_run_install_lock", "run_boot"),
    Case("path", COMMIT, "main", "_unquote"),
)


def scan_files(root: Path) -> list[str]:
    """List the scanned Python files, relative to ``root`` with ``/`` separators.

    Args:
        root: Framework root.

    Returns:
        list[str]: Sorted paths of ``scripts/*.py`` and ``hooks/*.py``.
    """
    found = [
        path.relative_to(root).as_posix()
        for name in SCAN_DIRS
        for path in (root / name).glob("*.py")
    ]
    return sorted(found)


def _module_functions(tree: ast.Module) -> dict[str, ast.AST]:
    """Map each module-level function name of ``tree`` to its node."""
    kinds = (ast.FunctionDef, ast.AsyncFunctionDef)
    return {node.name: node for node in tree.body if isinstance(node, kinds)}


def _called_names(node: ast.AST) -> set[str]:
    """Names called with a bare ``Name`` call anywhere under ``node``."""
    return {
        sub.func.id
        for sub in ast.walk(node)
        if isinstance(sub, ast.Call) and isinstance(sub.func, ast.Name)
    }


def _modules_of(node: ast.AST) -> list[str]:
    """Absolute module names one import statement refers to."""
    if isinstance(node, ast.Import):
        return [alias.name for alias in node.names]
    if isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
        return [node.module]
    return []


def _imported_modules(tree: ast.Module) -> set[str]:
    """Absolute module names imported anywhere in ``tree``."""
    return {module for sub in ast.walk(tree) for module in _modules_of(sub)}


def _resolve_module(module: str, files: set[str]) -> str | None:
    """Return the scanned file a module name refers to, or ``None``."""
    candidates = (
        module.replace(".", "/") + ".py",
        f"scripts/{module}.py",
        f"hooks/{module}.py",
    )
    return next((path for path in candidates if path in files), None)


def ast_truth(root: Path, files: list[str]) -> Truth:
    """Compute the call and import relations from the syntax trees.

    Args:
        root: Framework root.
        files: Scanned files from ``scan_files``.

    Returns:
        Truth: Function names per file and the AST relations.

    Raises:
        SyntaxError: A scanned file does not parse.
    """
    known = set(files)
    funcs: dict[str, frozenset[str]] = {}
    calls: set[tuple[str, str, str]] = set()
    imports: set[tuple[str, str]] = set()
    for rel in files:
        tree = ast.parse((root / rel).read_text(encoding="utf-8"), filename=rel)
        nodes = _module_functions(tree)
        funcs[rel] = frozenset(nodes)
        for name, node in nodes.items():
            calls.update((rel, name, callee) for callee in _called_names(node) if callee in nodes and callee != name)
        resolved = (_resolve_module(mod, known) for mod in _imported_modules(tree))
        imports.update((rel, target) for target in resolved if target and target != rel)
    return Truth(funcs, Relations(frozenset(calls), frozenset(imports)))


def load_graph(path: Path) -> dict[str, object]:
    """Read and shape-check ``graph.json``.

    Args:
        path: Location of the graph file.

    Returns:
        dict[str, object]: The parsed graph with list ``nodes`` and ``links``.

    Raises:
        BatteryError: Missing, oversized, unparsable or malformed graph.
    """
    if not path.is_file():
        raise BatteryError(f"graph missing: {path}")
    if path.stat().st_size > MAX_GRAPH_BYTES:
        raise BatteryError(f"graph larger than {MAX_GRAPH_BYTES} bytes: {path}")
    try:
        graph = json.loads(path.read_text(encoding="utf-8"))
    except ValueError as exc:
        raise BatteryError(f"graph unparsable: {path}: {exc}") from exc
    if not (isinstance(graph, dict) and isinstance(graph.get("nodes"), list) and isinstance(graph.get("links"), list)):
        raise BatteryError(f"graph malformed (needs list nodes and links): {path}")
    return graph


def _index_nodes(
    nodes: list[object], files: set[str]
) -> tuple[dict[str, str], set[str], dict[str, str]]:
    """Index graph nodes that belong to scanned files.

    Returns:
        tuple: ``(file of node id, module node ids, function name of node id)``.
    """
    file_of: dict[str, str] = {}
    modules: set[str] = set()
    names: dict[str, str] = {}
    for node in nodes:
        if not isinstance(node, dict) or node.get("source_file") not in files:
            continue
        file, label, ident = str(node["source_file"]), str(node.get("label", "")), str(node.get("id"))
        file_of[ident] = file
        if label == Path(file).name:
            modules.add(ident)
        if _is_function_node(node, label):
            names[ident] = label[:-2]
    return file_of, modules, names


def _is_function_node(node: dict[str, object], label: str) -> bool:
    """Whether a graph node is a module-level function node."""
    return bool(node.get("_callable")) and label.endswith("()") and not label.startswith(".")


def graph_relations(graph: dict[str, object], files: set[str]) -> Relations:
    """Extract the call and import relations the graph holds.

    Args:
        graph: Parsed graph from ``load_graph``.
        files: Scanned files; edges outside them are ignored.

    Returns:
        Relations: ``calls`` edges between functions of one file, and
            ``imports``/``imports_from`` edges from a module node to a node of
            another scanned file.
    """
    file_of, modules, names = _index_nodes(graph["nodes"], files)  # type: ignore[arg-type]
    calls: set[tuple[str, str, str]] = set()
    imports: set[tuple[str, str]] = set()
    for edge in graph["links"]:  # type: ignore[attr-defined]
        if isinstance(edge, dict):
            _add_edge(edge, (file_of, modules, names), calls, imports)
    return Relations(frozenset(calls), frozenset(imports))


def _add_edge(
    edge: dict[str, object],
    index: tuple[dict[str, str], set[str], dict[str, str]],
    calls: set[tuple[str, str, str]],
    imports: set[tuple[str, str]],
) -> None:
    """Add one graph edge to ``calls`` or ``imports`` when it is in scope."""
    file_of, modules, names = index
    src, dst, rel = str(edge.get("source")), str(edge.get("target")), edge.get("relation")
    if rel == "calls" and src in names and dst in names and src != dst and file_of[src] == file_of[dst]:
        calls.add((file_of[src], names[src], names[dst]))
    elif rel in IMPORT_RELATIONS and src in modules and dst in file_of and file_of[src] != file_of[dst]:
        imports.add((file_of[src], file_of[dst]))


def _reach(start: str, adjacency: dict[str, set[str]]) -> set[str]:
    """Nodes reachable from ``start`` by one or more steps."""
    seen: set[str] = set()
    pending = list(adjacency.get(start, ()))
    while pending:
        node = pending.pop()
        if node not in seen:
            seen.add(node)
            pending.extend(adjacency.get(node, ()))
    return seen


def _fmt(values: set[str]) -> str:
    """Canonical text of a set answer."""
    return "[" + ", ".join(sorted(values)) + "]"


def answer(relations: Relations, case: Case) -> str:
    """Answer one battery query from one relation set.

    Args:
        relations: The AST relations or the graph relations.
        case: The query.

    Returns:
        str: A canonical text; two sources agree when the texts are equal.
    """
    if case.kind in ("dependents", "impact"):
        return _import_answer(relations, case)
    calls = [(a, b) for file, a, b in relations.calls if file == case.file]
    if case.kind == "path":
        return _path_answer(calls, case)
    if case.kind == "callers":
        return _fmt({a for a, b in calls if b == case.symbol})
    return _fmt({b for a, b in calls if a == case.symbol})


def _path_answer(calls: list[tuple[str, str]], case: Case) -> str:
    """Answer a ``path`` query: whether ``other`` is reachable from ``symbol``."""
    forward: dict[str, set[str]] = {}
    for a, b in calls:
        forward.setdefault(a, set()).add(b)
    return "path" if case.other in _reach(case.symbol, forward) else "no-path"


def _import_answer(relations: Relations, case: Case) -> str:
    """Answer a ``dependents`` or ``impact`` query from the import relation."""
    importers: dict[str, set[str]] = {}
    for a, b in relations.imports:
        importers.setdefault(b, set()).add(a)
    if case.kind == "dependents":
        return _fmt(importers.get(case.file, set()))
    return _fmt(_reach(case.file, importers) - {case.file})


def missing_symbols(truth: Truth, case: Case) -> list[str]:
    """Name the battery symbols absent from the source.

    Args:
        truth: AST truth.
        case: The query.

    Returns:
        list[str]: Missing file or function names; empty when all exist.
    """
    funcs = truth.funcs.get(case.file)
    if funcs is None:
        return [case.file]
    if case.kind not in FUNCTION_KINDS:
        return []
    return [name for name in (case.symbol, case.other) if name and name not in funcs]


def _subject(case: Case) -> str:
    """One-line subject of a case."""
    text = f"{case.file}::{case.symbol}" if case.symbol else case.file
    return f"{text}->{case.other}" if case.other else text


def inverted_edges(truth: Relations, graph: Relations) -> list[str]:
    """List graph edges held backwards relative to the AST.

    An edge is inverted when the graph holds ``a -> b``, the AST does not, and
    the AST holds ``b -> a``.

    Args:
        truth: AST relations.
        graph: Graph relations.

    Returns:
        list[str]: One failure line per inverted edge, sorted.
    """
    lines = [
        f"FAIL inverted-edge {file}::{a}->{b} expected={file}::{b}->{a} found={file}::{a}->{b}"
        for file, a, b in graph.calls
        if (file, a, b) not in truth.calls and (file, b, a) in truth.calls
    ]
    lines += [
        f"FAIL inverted-edge {a}->{b} expected={b}->{a} found={a}->{b}"
        for a, b in graph.imports
        if (a, b) not in truth.imports and (b, a) in truth.imports
    ]
    return sorted(lines)


def run_battery(root: Path, graph_path: Path, battery: tuple[Case, ...]) -> list[str]:
    """Run every case and the inverted-edge check.

    Args:
        root: Framework root holding ``scripts/`` and ``hooks/``.
        graph_path: Path to ``graph.json``.
        battery: The queries to run.

    Returns:
        list[str]: One ``FAIL`` line per failing case; empty when all pass.

    Raises:
        BatteryError: The graph cannot be read.
        SyntaxError: A scanned source file does not parse.
    """
    files = scan_files(root)
    truth = ast_truth(root, files)
    graph = graph_relations(load_graph(graph_path), set(files))
    lines: list[str] = []
    for case in battery:
        absent = missing_symbols(truth, case)
        if absent:
            lines.append(f"FAIL {case.kind} {_subject(case)} expected=present found=missing({', '.join(absent)})")
            continue
        expected, found = answer(truth.relations, case), answer(graph, case)
        if expected != found:
            lines.append(f"FAIL {case.kind} {_subject(case)} expected={expected} found={found}")
    return lines + inverted_edges(truth.relations, graph)


def main(argv: list[str] | None = None) -> int:
    """Run ``BATTERY`` and print the verdict.

    Args:
        argv: Argument vector; ``None`` reads ``sys.argv``.

    Returns:
        int: ``0`` when every case passes, ``2`` otherwise.
    """
    parser = argparse.ArgumentParser(description="Compare graph.json structural answers with the Python AST.")
    parser.add_argument("--graph", default=GRAPH_DEFAULT, help="graph.json path, relative to --root")
    parser.add_argument("--root", default=None, help="framework root (default: this checkout)")
    args = parser.parse_args(argv)
    root = Path(args.root) if args.root else agents_root()
    try:
        lines = run_battery(root, root / args.graph, BATTERY)
    except Exception as exc:  # noqa: BLE001 - fault boundary: any failure is a refusal, never a silent pass
        print(f"FAIL battery-error {type(exc).__name__}: {exc}", file=sys.stderr)
        return 2
    for line in lines:
        print(line)
    if lines:
        return 2
    print(f"OK {len(BATTERY)} cases equal the AST, 0 inverted edges")
    return 0


if __name__ == "__main__":
    sys.exit(main())
