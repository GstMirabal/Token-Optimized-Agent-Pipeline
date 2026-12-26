"""Tests for scripts/graph_query.py on fixture graphs written under tmp_path."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))
import graph_query as gq
import install_broker


def _func(file: str, name: str) -> dict[str, object]:
    return {"id": f"{file}:{name}", "label": f"{name}()", "_callable": True, "source_file": file}


def _module(file: str) -> dict[str, object]:
    return {"id": f"mod:{file}", "label": Path(file).name, "source_file": file}


def _edge(relation: str, source: str, target: str) -> dict[str, str]:
    return {"relation": relation, "source": source, "target": target}


A, B, C, D = "scripts/a.py", "scripts/b.py", "scripts/c.py", "scripts/d.py"


def _graph(extra_links: list[dict[str, str]] | None = None) -> dict[str, object]:
    """a.main -> a.mid -> a.leaf; b.use -> a.leaf (cross-file); imports c->b->a; d isolated."""
    nodes = [_module(f) for f in (A, B, C, D)]
    nodes += [_func(A, "main"), _func(A, "mid"), _func(A, "leaf"), _func(A, "lonely"), _func(B, "use")]
    links = [
        _edge("calls", f"{A}:main", f"{A}:mid"),
        _edge("calls", f"{A}:mid", f"{A}:leaf"),
        _edge("calls", f"{B}:use", f"{A}:leaf"),
        _edge("imports_from", f"mod:{B}", f"mod:{A}"),
        _edge("imports", f"mod:{C}", f"mod:{B}"),
        _edge("references", f"{A}:lonely", f"{A}:main"),
        _edge("imports", f"mod:{C}", "argparse"),
    ]
    return {"nodes": nodes, "links": links + (extra_links or [])}


@pytest.fixture
def root(tmp_path: Path) -> Path:
    (tmp_path / "graphify-out").mkdir()
    (tmp_path / "graphify-out" / "graph.json").write_text(json.dumps(_graph()), encoding="utf-8")
    return tmp_path


def _run(root: Path, capsys: pytest.CaptureFixture[str], *argv: str) -> tuple[int, str, str]:
    code = gq.main(["--root", str(root), *argv])
    out = capsys.readouterr()
    return code, out.out, out.err


def test_callers_includes_cross_file_and_ignores_references(root: Path, capsys: pytest.CaptureFixture[str]) -> None:
    code, out, _ = _run(root, capsys, "callers", A, "leaf")
    assert code == 0
    assert json.loads(out) == [f"{A}::mid", f"{B}::use"]
    _, out, _ = _run(root, capsys, "callers", A, "main")
    assert json.loads(out) == []


def test_callees(root: Path, capsys: pytest.CaptureFixture[str]) -> None:
    code, out, _ = _run(root, capsys, "callees", A, "main")
    assert (code, json.loads(out)) == (0, [f"{A}::mid"])


def test_dependents_are_direct_importers_only(root: Path, capsys: pytest.CaptureFixture[str]) -> None:
    code, out, _ = _run(root, capsys, "dependents", A)
    assert (code, json.loads(out)) == (0, [B])


def test_impact_is_the_transitive_closure(root: Path, capsys: pytest.CaptureFixture[str]) -> None:
    code, out, _ = _run(root, capsys, "impact", A)
    assert (code, json.loads(out)) == (0, [B, C])
    _, out, _ = _run(root, capsys, "impact", D)
    assert json.loads(out) == []


def test_impact_terminates_on_an_import_cycle() -> None:
    cyclic = _graph([_edge("imports", f"mod:{A}", f"mod:{C}")])
    assert gq.impact(gq.build_index(cyclic), A) == [B, C]


def test_path_found_and_absent(root: Path, capsys: pytest.CaptureFixture[str]) -> None:
    code, out, _ = _run(root, capsys, "path", A, "main", "leaf")
    assert (code, json.loads(out)) == (0, {"path": [f"{A}::main", f"{A}::mid", f"{A}::leaf"]})
    code, out, _ = _run(root, capsys, "path", A, "leaf", "main")
    assert (code, json.loads(out)) == (0, {"path": None})


def test_direction_correction_normalises_a_reversed_relation() -> None:
    reversed_graph = _graph()
    reversed_graph["links"] = [
        _edge("called_by", f"{A}:mid", f"{A}:main"),  # stored callee -> caller
        _edge("calls", f"{A}:mid", f"{A}:leaf"),
        _edge("imported_by", f"mod:{A}", f"mod:{B}"),  # stored imported -> importer
    ]
    index = gq.build_index(reversed_graph)
    assert gq.callees(index, A, "main") == [f"{A}::mid"]
    assert gq.callers(index, A, "mid") == [f"{A}::main"]
    assert gq.dependents(index, A) == [B]
    assert gq.path(index, A, "main", "leaf") == [f"{A}::main", f"{A}::mid", f"{A}::leaf"]


@pytest.mark.parametrize(
    "argv",
    [
        ("callers", "scripts/missing.py", "x"),
        ("callers", A, "missing"),
        ("callees", A, "missing"),
        ("dependents", "scripts/missing.py"),
        ("impact", "scripts/missing.py"),
        ("path", A, "main", "missing"),
    ],
)
def test_unknown_file_or_symbol_exits_two(root: Path, capsys: pytest.CaptureFixture[str], argv: tuple[str, ...]) -> None:
    code, out, err = _run(root, capsys, *argv)
    assert code == 2 and out == "" and err.startswith("graph_query: GraphQueryError: unknown")


def test_missing_graph_exits_two(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    code, out, err = _run(tmp_path, capsys, "impact", A)
    assert code == 2 and out == "" and "graph missing" in err


def test_unparsable_graph_exits_two(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    (tmp_path / "g.json").write_text("{not json", encoding="utf-8")
    code, _, err = _run(tmp_path, capsys, "--graph", "g.json", "impact", A)
    assert code == 2 and "unparsable" in err


def test_oversized_graph_exits_two(tmp_path: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch) -> None:
    import graph_battery

    (tmp_path / "g.json").write_text(json.dumps(_graph()), encoding="utf-8")
    monkeypatch.setattr(graph_battery, "MAX_GRAPH_BYTES", 10)
    code, _, err = _run(tmp_path, capsys, "--graph", "g.json", "impact", A)
    assert code == 2 and "larger than" in err


def test_bad_arguments_exit_two(root: Path) -> None:
    for argv in (["--root", str(root)], ["--root", str(root), "callers", A], ["--root", str(root), "nonsense"]):
        with pytest.raises(SystemExit) as raised:
            gq.main(argv)
        assert raised.value.code == 2


HOST_ONLY, FRAMEWORK_ONLY = "app/host.py", "scripts/framework.py"


def _write_graph(root: Path, file: str) -> None:
    """Write under ``root`` a graph whose single importer of ``A`` is ``file``."""
    graph = {"nodes": [_module(A), _module(file)], "links": [_edge("imports", f"mod:{file}", f"mod:{A}")]}
    (root / "graphify-out").mkdir(parents=True, exist_ok=True)
    (root / "graphify-out" / "graph.json").write_text(json.dumps(graph), encoding="utf-8")


def _checkout(framework: Path) -> Path:
    """Copy the files ``graph_query.py`` runs on into ``framework/scripts``."""
    (framework / "scripts").mkdir(parents=True)
    for name in ("graph_query.py", "graph_battery.py", "_root.py", "_mode.py"):
        shutil.copy(REPO / "scripts" / name, framework / "scripts" / name)
    return framework


def _host(tmp_path: Path) -> Path:
    """Lay out a host whose ``.agents`` is a submodule checkout; return the host."""
    host = tmp_path / "host"
    framework = _checkout(host / ".agents")
    (framework / ".git").write_text("gitdir: ../.git/modules/.agents\n", encoding="utf-8")
    return host


def _process(script: Path, cwd: Path, *argv: str) -> subprocess.CompletedProcess[str]:
    command = [sys.executable, "-E", str(script), *argv]
    return subprocess.run(command, cwd=cwd, capture_output=True, text=True, timeout=60, check=False)


def _query_host(host: Path, *options: str) -> subprocess.CompletedProcess[str]:
    return _process(host / ".agents" / "scripts" / "graph_query.py", host, *options, "dependents", A)


def test_host_without_root_reads_the_host_graph(tmp_path: Path) -> None:
    host = _host(tmp_path)
    _write_graph(host, HOST_ONLY)
    done = _query_host(host)
    assert (done.returncode, done.stderr) == (0, "")
    assert json.loads(done.stdout) == [HOST_ONLY]


def test_host_graph_wins_over_the_framework_graph(tmp_path: Path) -> None:
    host = _host(tmp_path)
    _write_graph(host, HOST_ONLY)
    _write_graph(host / ".agents", FRAMEWORK_ONLY)
    done = _query_host(host)
    assert (done.returncode, json.loads(done.stdout)) == (0, [HOST_ONLY])


def test_host_without_a_graph_does_not_fall_back_to_the_framework_graph(tmp_path: Path) -> None:
    host = _host(tmp_path)
    _write_graph(host / ".agents", FRAMEWORK_ONLY)
    done = _query_host(host)
    assert (done.returncode, done.stdout) == (2, "")
    assert "graph missing" in done.stderr


def test_host_with_explicit_root_reads_that_root(tmp_path: Path) -> None:
    host = _host(tmp_path)
    _write_graph(host, HOST_ONLY)
    _write_graph(host / ".agents", FRAMEWORK_ONLY)
    done = _query_host(host, "--root", str(host / ".agents"))
    assert (done.returncode, json.loads(done.stdout)) == (0, [FRAMEWORK_ONLY])


def test_nucleus_without_root_reads_its_own_graph(tmp_path: Path) -> None:
    nucleus = _checkout(tmp_path / "nucleus")
    (nucleus / ".git").mkdir()
    _write_graph(nucleus, FRAMEWORK_ONLY)
    _write_graph(tmp_path, HOST_ONLY)
    done = _process(nucleus / "scripts" / "graph_query.py", tmp_path, "dependents", A)
    assert (done.returncode, json.loads(done.stdout)) == (0, [FRAMEWORK_ONLY])


def _installed_copy(tmp_path: Path) -> Path:
    """Copy the graph-server files of ``install_broker`` flat, as installed: no ``_mode.py``."""
    graph_dir = tmp_path / "config" / "agents-graph"
    graph_dir.mkdir(parents=True)
    for source in install_broker.GRAPH_SOURCES:
        shutil.copy(REPO / source, graph_dir / Path(source).name)
    assert not (graph_dir / "_mode.py").exists()
    return graph_dir


def test_installed_copy_without_root_exits_two_with_a_message(tmp_path: Path) -> None:
    graph_dir = _installed_copy(tmp_path)
    _write_graph(graph_dir.parent, FRAMEWORK_ONLY)
    done = _process(graph_dir / "graph_query.py", tmp_path, "dependents", A)
    assert (done.returncode, done.stdout) == (2, "")
    assert done.stderr.startswith("graph_query: ModuleNotFoundError:") and "_mode" in done.stderr


def test_installed_copy_answers_with_an_explicit_root(tmp_path: Path) -> None:
    graph_dir = _installed_copy(tmp_path)
    _write_graph(tmp_path, HOST_ONLY)
    done = _process(graph_dir / "graph_query.py", tmp_path, "--root", str(tmp_path), "dependents", A)
    assert (done.returncode, json.loads(done.stdout)) == (0, [HOST_ONLY])


def test_installed_graph_server_imports_without_mode(tmp_path: Path) -> None:
    graph_dir = _installed_copy(tmp_path)
    done = _process(graph_dir / "graph_mcp.py", tmp_path, "--help")
    assert (done.returncode, done.stderr) == (0, "")
