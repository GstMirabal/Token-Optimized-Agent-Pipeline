"""Read-only stdio MCP server that exposes the structural queries of ``graph_query.py``.

Agents ask the graph for structure (a file, a symbol), never in natural language
(``Sprint 060`` D14). This server answers the five query kinds of
``scripts/graph_query.py`` (M-03) over MCP: ``callers``, ``callees``,
``dependents``, ``impact`` and ``path``. It reads one JSON-RPC message per line on
stdin and writes one per line on stdout, as ``scripts/github_broker.py`` does; logs
go to stderr only, because stdout is the protocol channel.

Read-only: the server never writes a file, never runs a subprocess and never
rebuilds the graph. It reads ``graph.json`` from ``--graph`` (default
``graphify-out/graph.json``, resolved against ``--root``, default the framework
root) and builds the index once, lazily, on the first ``tools/call``. A graph that
is missing or unreadable at that moment is an error result for that call, and the
next call tries again; ``initialize`` and ``tools/list`` never need the graph.

Error contract:

| Situation | Reply |
| :--- | :--- |
| Unknown file or symbol, bad arguments, missing or unparsable graph | `tools/call` result with `isError: true` and a text message |
| Unknown tool name | JSON-RPC error `-32602` |
| Unknown method | JSON-RPC error `-32601` |
| Line that is not JSON | JSON-RPC error `-32700` (id `null`) |
| JSON that is not an object | JSON-RPC error `-32600` (id `null`) |
| Any other fault while handling a message | JSON-RPC error `-32603`; the server keeps serving |

Each tool returns, as the text of its result, the JSON that ``graph_query`` prints.

invoked_by: claude mcp add --scope user (human registration after M-18 installs it with scripts/install_broker.py).

Usage:
    python3 scripts/graph_mcp.py [--graph graphify-out/graph.json] [--root <framework root>]

Exit codes:
    0 - stdin closed
    2 - bad command-line arguments
"""

from __future__ import annotations

import argparse
import json
import logging
import sys
from pathlib import Path
from typing import Any, TextIO

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _root import agents_root
from graph_battery import GRAPH_DEFAULT, load_graph
from graph_query import GraphQueryError, Index, build_index, run_query

LOGGER = logging.getLogger("graph_mcp")

PROTOCOL_VERSION = "2024-11-05"
SERVER_NAME = "agents-graph"

# tool name -> (description, ordered argument names); the order is the operand order of run_query.
TOOLS: dict[str, tuple[str, tuple[str, ...]]] = {
    "callers": ("Functions that call the symbol defined in the file.", ("file", "symbol")),
    "callees": ("Functions the symbol defined in the file calls.", ("file", "symbol")),
    "dependents": ("Files that import the file directly.", ("file",)),
    "impact": ("Files that import the file, directly or transitively.", ("file",)),
    "path": (
        "A shortest call path between two functions of the file, or null when none exists.",
        ("file", "from_symbol", "to_symbol"),
    ),
}


class ToolRefusal(Exception):
    """A tool call was refused: bad arguments, unknown file or symbol, or no graph."""


class GraphSource:
    """Lazy holder of the query index; the graph file is only ever read."""

    def __init__(self, graph_path: Path) -> None:
        """Remember where the graph is without reading it.

        Args:
            graph_path: Location of ``graph.json``.
        """
        self.graph_path = graph_path
        self._index: Index | None = None

    def index(self) -> Index:
        """Return the index, building it on the first successful call.

        Returns:
            Index: Normalised graph relations.

        Raises:
            ToolRefusal: The graph is missing, oversized, unparsable or malformed.
        """
        if self._index is not None:
            return self._index
        try:
            self._index = build_index(load_graph(self.graph_path))
        except Exception as error:  # fault boundary: any load failure is a refusal, never a crash
            LOGGER.error("graph unavailable: %s: %s", type(error).__name__, error)
            raise ToolRefusal(f"graph unavailable: {error}") from error
        return self._index


def _schema(arguments: tuple[str, ...]) -> dict[str, Any]:
    """Build the closed JSON schema of one tool.

    Args:
        arguments: Required string argument names.

    Returns:
        dict[str, Any]: A schema with ``additionalProperties`` false.
    """
    return {
        "type": "object",
        "properties": {name: {"type": "string"} for name in arguments},
        "required": list(arguments),
        "additionalProperties": False,
    }


def tools_list() -> list[dict[str, Any]]:
    """List the closed tool set in MCP form.

    Returns:
        list[dict[str, Any]]: One entry per query kind.
    """
    return [
        {"name": name, "description": text, "inputSchema": _schema(arguments)}
        for name, (text, arguments) in TOOLS.items()
    ]


def rpc_result(request_id: Any, result: dict[str, Any]) -> dict[str, Any]:
    """Build a JSON-RPC success reply.

    Args:
        request_id: The request id.
        result: The result object.

    Returns:
        dict[str, Any]: The reply message.
    """
    return {"jsonrpc": "2.0", "id": request_id, "result": result}


def rpc_error(request_id: Any, code: int, message: str) -> dict[str, Any]:
    """Build a JSON-RPC error reply.

    Args:
        request_id: The request id (None when unknown).
        code: JSON-RPC error code.
        message: Error text.

    Returns:
        dict[str, Any]: The reply message.
    """
    return {"jsonrpc": "2.0", "id": request_id, "error": {"code": code, "message": message}}


def _operands(name: str, arguments: object) -> list[str]:
    """Validate tool arguments against the closed schema of the tool.

    Args:
        name: Tool name, a key of ``TOOLS``.
        arguments: The ``arguments`` value of the call.

    Returns:
        list[str]: The operands in ``run_query`` order.

    Raises:
        ToolRefusal: Not an object, a missing or extra key, or a non-string value.
    """
    expected = TOOLS[name][1]
    if not isinstance(arguments, dict):
        raise ToolRefusal("arguments must be an object")
    if set(arguments) != set(expected):
        raise ToolRefusal(f"{name} takes exactly: {', '.join(expected)}")
    if not all(isinstance(arguments[key], str) for key in expected):
        raise ToolRefusal("every argument must be a string")
    return [arguments[key] for key in expected]


def handle_tool_call(source: GraphSource, params: dict[str, Any]) -> dict[str, Any]:
    """Run a ``tools/call`` and wrap the outcome as an MCP tool result.

    Args:
        source: The lazy graph holder.
        params: The ``tools/call`` params; ``name`` is a key of ``TOOLS``.

    Returns:
        dict[str, Any]: A tool result with ``isError`` set on refusal or failure.
    """
    name = str(params.get("name", ""))
    try:
        operands = _operands(name, params.get("arguments") or {})
        text, is_error = json.dumps(run_query(source.index(), name, operands), sort_keys=True), False
    except (ToolRefusal, GraphQueryError) as refusal:
        text, is_error = str(refusal), True
    except Exception as error:  # fault boundary: no query failure may kill the server
        LOGGER.exception("query %s failed", name)
        text, is_error = f"{name} failed: {type(error).__name__}", True
    return {"content": [{"type": "text", "text": text}], "isError": is_error}


def handle_message(source: GraphSource, message: dict[str, Any]) -> dict[str, Any] | None:
    """Answer one JSON-RPC message.

    Args:
        source: The lazy graph holder.
        message: The decoded message.

    Returns:
        dict[str, Any] | None: The reply, or None for a notification.
    """
    method, request_id = message.get("method"), message.get("id")
    params = message.get("params")
    params = params if isinstance(params, dict) else {}
    if request_id is None:
        return None
    if method == "initialize":
        info = {"name": SERVER_NAME, "version": "1"}
        version = params.get("protocolVersion", PROTOCOL_VERSION)
        return rpc_result(request_id, {"protocolVersion": version, "capabilities": {"tools": {}}, "serverInfo": info})
    if method == "ping":
        return rpc_result(request_id, {})
    if method == "tools/list":
        return rpc_result(request_id, {"tools": tools_list()})
    if method == "tools/call":
        if params.get("name") not in TOOLS:
            return rpc_error(request_id, -32602, f"unknown tool `{params.get('name')}`")
        return rpc_result(request_id, handle_tool_call(source, params))
    return rpc_error(request_id, -32601, f"method not found: {method}")


def reply_for_line(source: GraphSource, line: str) -> dict[str, Any] | None:
    """Decode one input line and produce the reply for it.

    Args:
        source: The lazy graph holder.
        line: One non-empty input line.

    Returns:
        dict[str, Any] | None: The reply, or None for a notification.
    """
    try:
        message = json.loads(line)
        if not isinstance(message, dict):
            return rpc_error(None, -32600, "invalid request")
        return handle_message(source, message)
    except ValueError:
        return rpc_error(None, -32700, "parse error")
    except Exception as error:  # fault boundary: keep serving after any fault
        LOGGER.exception("message handling failed")
        return rpc_error(None, -32603, f"internal error: {type(error).__name__}")


def serve(source: GraphSource, stdin: TextIO, stdout: TextIO) -> None:
    """Read JSON-RPC messages by line until stdin closes.

    Args:
        source: The lazy graph holder.
        stdin: Input stream.
        stdout: Output stream.
    """
    for line in stdin:
        reply = reply_for_line(source, line) if line.strip() else None
        if reply is not None:
            stdout.write(json.dumps(reply) + "\n")
            stdout.flush()


def main(argv: list[str] | None = None) -> int:
    """Parse the arguments and serve MCP over stdio.

    Args:
        argv: Argument vector; ``None`` reads ``sys.argv``.

    Returns:
        int: ``0`` when stdin closes; argparse exits ``2`` on bad arguments.
    """
    parser = argparse.ArgumentParser(description="Read-only MCP server for structural graph queries.")
    parser.add_argument("--graph", default=GRAPH_DEFAULT, help="graph.json path, relative to --root")
    parser.add_argument("--root", default=None, help="framework root (default: this checkout)")
    args = parser.parse_args(argv)
    logging.basicConfig(stream=sys.stderr, level=logging.INFO)
    root = Path(args.root) if args.root else agents_root()
    serve(GraphSource(root / args.graph), sys.stdin, sys.stdout)
    return 0


if __name__ == "__main__":
    sys.exit(main())
