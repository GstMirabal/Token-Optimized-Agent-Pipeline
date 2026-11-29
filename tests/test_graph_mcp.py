"""Tests for scripts/graph_mcp.py on fixture graphs written under tmp_path."""

from __future__ import annotations

import io
import json
import subprocess
import sys
from pathlib import Path
from typing import Any

import pytest

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"
sys.path.insert(0, str(SCRIPTS))
import graph_mcp as gm

A, B, C, D = "scripts/a.py", "scripts/b.py", "scripts/c.py", "scripts/d.py"


def _func(file: str, name: str) -> dict[str, object]:
    return {"id": f"{file}:{name}", "label": f"{name}()", "_callable": True, "source_file": file}


def _module(file: str) -> dict[str, object]:
    return {"id": f"mod:{file}", "label": Path(file).name, "source_file": file}


def _edge(relation: str, source: str, target: str) -> dict[str, str]:
    return {"relation": relation, "source": source, "target": target}


def _graph() -> dict[str, object]:
    """a.main -> a.mid -> a.leaf; b.use -> a.leaf; imports c->b->a; d isolated."""
    nodes = [_module(f) for f in (A, B, C, D)]
    nodes += [_func(A, "main"), _func(A, "mid"), _func(A, "leaf"), _func(B, "use")]
    links = [
        _edge("calls", f"{A}:main", f"{A}:mid"),
        _edge("calls", f"{A}:mid", f"{A}:leaf"),
        _edge("calls", f"{B}:use", f"{A}:leaf"),
        _edge("imports_from", f"mod:{B}", f"mod:{A}"),
        _edge("imports", f"mod:{C}", f"mod:{B}"),
    ]
    return {"nodes": nodes, "links": links}


@pytest.fixture
def root(tmp_path: Path) -> Path:
    (tmp_path / "graphify-out").mkdir()
    (tmp_path / "graphify-out" / "graph.json").write_text(json.dumps(_graph()), encoding="utf-8")
    return tmp_path


@pytest.fixture
def source(root: Path) -> gm.GraphSource:
    return gm.GraphSource(root / "graphify-out" / "graph.json")


def _ask(source: gm.GraphSource, method: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
    reply = gm.reply_for_line(source, json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params or {}}))
    assert reply is not None
    return reply


def _call(source: gm.GraphSource, name: str, arguments: object) -> dict[str, Any]:
    return _ask(source, "tools/call", {"name": name, "arguments": arguments})


def test_server_name_constant() -> None:
    assert gm.SERVER_NAME == "agents-graph"


def test_initialize_reports_name_and_tools_capability(source: gm.GraphSource) -> None:
    reply = _ask(source, "initialize", {"protocolVersion": "2025-03-26"})
    result = reply["result"]
    assert result["serverInfo"]["name"] == "agents-graph"
    assert result["protocolVersion"] == "2025-03-26"
    assert result["capabilities"] == {"tools": {}}


def test_tools_list_has_five_closed_schemas(source: gm.GraphSource) -> None:
    tools = {tool["name"]: tool for tool in _ask(source, "tools/list")["result"]["tools"]}
    assert set(tools) == {"callers", "callees", "dependents", "impact", "path"}
    for tool in tools.values():
        assert tool["inputSchema"]["additionalProperties"] is False
        assert tool["inputSchema"]["type"] == "object"
    assert tools["path"]["inputSchema"]["required"] == ["file", "from_symbol", "to_symbol"]
    assert tools["impact"]["inputSchema"]["required"] == ["file"]
    assert tools["callers"]["inputSchema"]["required"] == ["file", "symbol"]


def _text(reply: dict[str, Any]) -> tuple[bool, str]:
    result = reply["result"]
    return result["isError"], result["content"][0]["text"]


def test_callers_includes_cross_file(source: gm.GraphSource) -> None:
    is_error, text = _text(_call(source, "callers", {"file": A, "symbol": "leaf"}))
    assert not is_error
    assert json.loads(text) == [f"{A}::mid", f"{B}::use"]


def test_callees(source: gm.GraphSource) -> None:
    is_error, text = _text(_call(source, "callees", {"file": A, "symbol": "main"}))
    assert not is_error
    assert json.loads(text) == [f"{A}::mid"]


def test_dependents_and_impact(source: gm.GraphSource) -> None:
    assert json.loads(_text(_call(source, "dependents", {"file": A}))[1]) == [B]
    assert json.loads(_text(_call(source, "impact", {"file": A}))[1]) == [B, C]


def test_path_found_and_absent(source: gm.GraphSource) -> None:
    found = _text(_call(source, "path", {"file": A, "from_symbol": "main", "to_symbol": "leaf"}))[1]
    assert json.loads(found) == {"path": [f"{A}::main", f"{A}::mid", f"{A}::leaf"]}
    absent = _text(_call(source, "path", {"file": A, "from_symbol": "leaf", "to_symbol": "main"}))[1]
    assert json.loads(absent) == {"path": None}


def test_unknown_symbol_and_file_are_error_results(source: gm.GraphSource) -> None:
    for name, arguments in (
        ("callers", {"file": A, "symbol": "nope"}),
        ("callers", {"file": "scripts/zzz.py", "symbol": "leaf"}),
        ("impact", {"file": "scripts/zzz.py"}),
    ):
        reply = _call(source, name, arguments)
        assert "error" not in reply
        assert _text(reply)[0] is True
    assert _text(_call(source, "dependents", {"file": A}))[0] is False


@pytest.mark.parametrize(
    "arguments",
    [{}, {"file": A}, {"file": A, "symbol": "leaf", "extra": "x"}, {"file": A, "symbol": 3}, ["x"]],
)
def test_bad_arguments_are_error_results(source: gm.GraphSource, arguments: object) -> None:
    reply = _call(source, "callers", arguments)
    assert _text(reply)[0] is True


def test_unknown_tool_is_rpc_error(source: gm.GraphSource) -> None:
    reply = _call(source, "rebuild", {})
    assert reply["error"]["code"] == -32602


def test_unknown_method_is_rpc_error(source: gm.GraphSource) -> None:
    assert _ask(source, "resources/list")["error"]["code"] == -32601


def test_malformed_jsonrpc(source: gm.GraphSource) -> None:
    assert gm.reply_for_line(source, "{not json")["error"]["code"] == -32700  # type: ignore[index]
    assert gm.reply_for_line(source, "[1, 2]")["error"]["code"] == -32600  # type: ignore[index]
    assert gm.reply_for_line(source, json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"})) is None


def test_non_object_params_do_not_crash(source: gm.GraphSource) -> None:
    reply = gm.reply_for_line(source, json.dumps({"jsonrpc": "2.0", "id": 7, "method": "tools/call", "params": [1]}))
    assert reply is not None and reply["error"]["code"] == -32602


def test_missing_graph_is_error_result_and_server_survives(tmp_path: Path) -> None:
    source = gm.GraphSource(tmp_path / "graphify-out" / "graph.json")
    assert "result" in _ask(source, "initialize")
    reply = _call(source, "dependents", {"file": A})
    is_error, text = _text(reply)
    assert is_error and "graph unavailable" in text
    assert len(_ask(source, "tools/list")["result"]["tools"]) == 5


def test_graph_appearing_later_is_picked_up(tmp_path: Path) -> None:
    graph = tmp_path / "graph.json"
    source = gm.GraphSource(graph)
    assert _text(_call(source, "dependents", {"file": A}))[0] is True
    graph.write_text(json.dumps(_graph()), encoding="utf-8")
    assert json.loads(_text(_call(source, "dependents", {"file": A}))[1]) == [B]


def test_unparsable_graph_is_error_result(tmp_path: Path) -> None:
    graph = tmp_path / "graph.json"
    graph.write_text("{broken", encoding="utf-8")
    assert _text(_call(gm.GraphSource(graph), "impact", {"file": A}))[0] is True


def test_unexpected_exception_type_is_contained(source: gm.GraphSource, monkeypatch: pytest.MonkeyPatch) -> None:
    class Surprise(Exception):
        pass

    def boom(*_: object) -> object:
        raise Surprise("x")

    monkeypatch.setattr(gm, "run_query", boom)
    is_error, text = _text(_call(source, "impact", {"file": A}))
    assert is_error and "Surprise" in text


def test_serve_writes_one_line_per_request_and_skips_blank(source: gm.GraphSource) -> None:
    lines = [
        json.dumps({"jsonrpc": "2.0", "id": 1, "method": "ping"}),
        "",
        json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"}),
        "garbage",
    ]
    out = io.StringIO()
    gm.serve(source, io.StringIO("\n".join(lines) + "\n"), out)
    replies = [json.loads(line) for line in out.getvalue().splitlines()]
    assert len(replies) == 2
    assert replies[0]["result"] == {}
    assert replies[1]["error"]["code"] == -32700


def test_subprocess_stdio_end_to_end(root: Path) -> None:
    requests = [
        {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
        {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": "impact", "arguments": {"file": A}}},
    ]
    stdin = "".join(json.dumps(request) + "\n" for request in requests)
    done = subprocess.run(
        [sys.executable, "-I", str(SCRIPTS / "graph_mcp.py"), "--root", str(root)],
        input=stdin,
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )
    assert done.returncode == 0
    replies = [json.loads(line) for line in done.stdout.splitlines()]
    assert [reply["id"] for reply in replies] == [1, 2]
    assert json.loads(replies[1]["result"]["content"][0]["text"]) == [B, C]


def test_subprocess_missing_graph_logs_to_stderr_only(tmp_path: Path) -> None:
    request = {"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": "impact", "arguments": {"file": A}}}
    done = subprocess.run(
        [sys.executable, "-I", str(SCRIPTS / "graph_mcp.py"), "--root", str(tmp_path)],
        input=json.dumps(request) + "\n",
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )
    assert done.returncode == 0
    assert json.loads(done.stdout)["result"]["isError"] is True
    assert "graph unavailable" in done.stderr
    assert done.stdout.count("\n") == 1


def test_bad_arguments_exit_two() -> None:
    done = subprocess.run(
        [sys.executable, "-I", str(SCRIPTS / "graph_mcp.py"), "--bogus"],
        input="",
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )
    assert done.returncode == 2
