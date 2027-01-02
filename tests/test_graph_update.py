"""Tests for scripts/graph_update.py (Sprint 059 L-01, D39; Sprint 060 K-01 removed the threshold override)."""

from __future__ import annotations

import importlib.util
import json
import os
import subprocess
import sys
import types
from pathlib import Path
from typing import Any

import pytest

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "graph_update.py"
spec = importlib.util.spec_from_file_location("graph_update_under_test", SCRIPT)
assert spec is not None and spec.loader is not None
graph_update = importlib.util.module_from_spec(spec)
spec.loader.exec_module(graph_update)


def _install(
    monkeypatch: pytest.MonkeyPatch,
    *,
    rebuild: Any = "ok",
) -> tuple[types.ModuleType, list[dict[str, Any]]]:
    """Put fake graphify modules into `sys.modules`.

    Args:
        monkeypatch: pytest monkeypatch fixture.
        rebuild: `"ok"` returns True, `"missing"` omits `_rebuild_code`, a bool is
            returned as is, an exception instance is raised.

    Returns:
        tuple[types.ModuleType, list[dict[str, Any]]]: The fake extract module and
        the recorded `_rebuild_code` calls.
    """
    calls: list[dict[str, Any]] = []
    package = types.ModuleType("graphify")
    extract = types.ModuleType("graphify.extract")
    watch = types.ModuleType("graphify.watch")
    extract._PARALLEL_THRESHOLD = 20  # type: ignore[attr-defined]

    def fake_rebuild(path: Path, **kwargs: Any) -> bool:
        calls.append({"path": path, "threshold": extract.__dict__.get("_PARALLEL_THRESHOLD"), **kwargs})
        if isinstance(rebuild, Exception):
            raise rebuild
        return True if rebuild == "ok" else bool(rebuild)

    if rebuild != "missing":
        watch._rebuild_code = fake_rebuild  # type: ignore[attr-defined]
    for name, mod in (("graphify", package), ("graphify.extract", extract), ("graphify.watch", watch)):
        monkeypatch.setitem(sys.modules, name, mod)
    return extract, calls


@pytest.mark.parametrize("force", [False, True])
def test_success_leaves_threshold_alone_and_passes_force(monkeypatch: pytest.MonkeyPatch, force: bool) -> None:
    extract, calls = _install(monkeypatch)
    assert graph_update.main(["--force"] if force else []) == 0
    assert len(calls) == 1
    assert calls[0]["path"] == Path(".")
    assert calls[0]["force"] is force
    assert calls[0]["threshold"] == 20
    assert extract._PARALLEL_THRESHOLD == 20


def test_import_failure_is_nonzero(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    for name in ("graphify", "graphify.extract", "graphify.watch"):
        monkeypatch.setitem(sys.modules, name, None)  # None makes the import raise
    assert graph_update.main([]) == 1
    assert len(capsys.readouterr().err.strip().splitlines()) == 1


def test_missing_extract_module_is_not_required(monkeypatch: pytest.MonkeyPatch) -> None:
    _install(monkeypatch)
    monkeypatch.setitem(sys.modules, "graphify.extract", None)  # None makes an import of it raise
    assert graph_update.main([]) == 0


def test_missing_rebuild_is_nonzero(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    _install(monkeypatch, rebuild="missing")
    assert graph_update.main([]) == 1
    assert "_rebuild_code" in capsys.readouterr().err


def test_rebuild_false_is_nonzero(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    _install(monkeypatch, rebuild=False)
    assert graph_update.main([]) == 1
    assert len(capsys.readouterr().err.strip().splitlines()) == 1


def test_rebuild_raising_unlisted_exception_is_nonzero(monkeypatch: pytest.MonkeyPatch) -> None:
    class Fresh(Exception):
        pass

    _install(monkeypatch, rebuild=Fresh("boom"))
    assert graph_update.main([]) == 1


def _item(path: str | None, origin: str | None = "ast", /, **fields: Any) -> dict[str, Any]:
    return {"source_file": path, **({"_origin": origin} if origin else {}), **fields}


def _write_graph(root: Path, **buckets: Any) -> Path:
    path = root / "graphify-out" / "graph.json"
    path.parent.mkdir()
    path.write_text(json.dumps({"directed": False, **buckets}), encoding="utf-8")
    return path


FAR = "/elsewhere/p/a.py"


@pytest.mark.parametrize("force", [False, True])
def test_ast_items_of_another_checkout_are_removed_after_a_rebuild_and_it_runs_again(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str], force: bool
) -> None:
    _, calls = _install(monkeypatch)
    monkeypatch.chdir(tmp_path)
    own = [_item("a.py", id="rel"), _item(None, id="none"), _item(str(tmp_path / "b.py"), id="abs"),
           _item("../shared/a.py", id="up")]
    edge = _item("a.py", source="rel", target="far")
    graph = _write_graph(tmp_path, nodes=[*own, _item(FAR, id="far")],
                         links=[edge, _item(FAR, source="rel", target="abs")],
                         edges=[_item(FAR, source="far", target="rel")],
                         hyperedges=[_item(FAR, id="group", nodes=["rel"])])

    for name in ("GRAPH_REPORT.md", "graph.html"):
        (graph.parent / name).write_text("far", encoding="utf-8")

    assert graph_update.main(["--force"] if force else []) == 0

    after = json.loads(graph.read_text())
    assert after.pop("hyperedges") == [_item(FAR, id="group", nodes=["rel"])]  # left to graphify
    assert after == {"directed": False, "nodes": own, "links": [edge], "edges": []}
    assert len(graph.read_text().splitlines()) > 1  # RV-64-96: graphify then writes every output
    assert [call["force"] for call in calls] == [force, force]  # RV-64-90: only the caller forces
    assert "removed 3 items" in capsys.readouterr().out
    assert [p.name for p in graph.parent.iterdir()] == ["graph.json"]


@pytest.mark.parametrize("origin", ["semantic", None])
def test_items_that_the_rebuild_cannot_compute_are_kept(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, origin: str | None
) -> None:
    """RV-64-82: an LLM provider was paid for them, so a removal loses them."""
    _install(monkeypatch)
    monkeypatch.chdir(tmp_path)
    paid = {"nodes": [_item(FAR, origin, id="idea")],
            "links": [_item(FAR, origin, source="idea", target="far"),
                      _item("doc.md", origin, source="idea", target="far")],
            "hyperedges": [_item(FAR, origin, id="h", nodes=["idea", "far"]),
                           _item("doc.md", origin, id="i", nodes=["idea", "far"])]}
    graph = _write_graph(tmp_path, **{**paid, "nodes": [*paid["nodes"], _item(FAR, id="far")]})
    assert graph_update.main([]) == 0
    assert json.loads(graph.read_text()) == {"directed": False, **paid}


def test_ast_items_of_a_document_with_semantic_nodes_are_removed_too(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """RV-64-91, a stated limit: their path is not of this project, and the semantic node stays."""
    _install(monkeypatch)
    monkeypatch.chdir(tmp_path)
    paid = _item("doc.md", "semantic", id="idea")
    graph = _write_graph(tmp_path, nodes=[paid, _item("/elsewhere/p/doc.md", id="heading")])
    assert graph_update.main([]) == 0
    assert json.loads(graph.read_text())["nodes"] == [paid]


def test_sibling_directory_with_the_same_prefix_is_outside(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    _install(monkeypatch)
    root = tmp_path / "app"
    root.mkdir()
    monkeypatch.chdir(root)
    graph = _write_graph(root, nodes=[
        _item(str(tmp_path / "app-old" / "a.py"), id="sibling"), _item(str(root / ".." / "x.py"), id="up")])
    assert graph_update.main([]) == 0
    assert json.loads(graph.read_text()) == {"directed": False, "nodes": []}


def test_path_through_a_link_is_inside_on_either_side(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    _, calls = _install(monkeypatch)
    root, link = tmp_path / "real", tmp_path / "link"
    root.mkdir()
    link.symlink_to(root)
    (root / "out.py").symlink_to(tmp_path / "shared.py")
    monkeypatch.chdir(root)
    graph = _write_graph(root, nodes=[
        _item(str(link / "a.py"), id="linked"), _item(str(root / "out.py"), id="link-out")])
    assert graph_update.main([]) == 0
    assert len(json.loads(graph.read_text())["nodes"]) == 2
    assert calls[0]["force"] is False


@pytest.mark.parametrize("content", [
    None, "{", "[]", "{}", '{"nodes": null, "links": 1}', '{"nodes": ["a", {"_origin": "ast", "source_file": 1}]}',
    '{"nodes": [{"id": "a", "_origin": "ast", "source_file": "a.py"}], "hyperedges": null}'])
def test_graph_without_foreign_items_is_left_to_graphify(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, content: str | None
) -> None:
    _, calls = _install(monkeypatch)
    monkeypatch.chdir(tmp_path)
    graph = tmp_path / "graphify-out" / "graph.json"
    if content is not None:
        graph.parent.mkdir()
        graph.write_text(content, encoding="utf-8")
        os.utime(graph, (1, 1))
        (graph.parent / "GRAPH_REPORT.md").write_text("kept", encoding="utf-8")
    assert graph_update.main([]) == 0
    assert len(calls) == 1
    if content is not None:
        assert graph.read_text() == content
        assert graph.stat().st_mtime == 1
        assert (graph.parent / "GRAPH_REPORT.md").read_text() == "kept"


def test_output_directory_of_graphify_is_used(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    _install(monkeypatch)
    sys.modules["graphify.watch"]._GRAPHIFY_OUT = str(tmp_path / "graphify-out")  # type: ignore[attr-defined]
    graph = _write_graph(tmp_path, nodes=[_item(FAR, id="far")])
    (tmp_path / "project").mkdir()
    monkeypatch.chdir(tmp_path / "project")
    assert graph_update.main([]) == 0
    assert json.loads(graph.read_text())["nodes"] == []


@pytest.mark.parametrize("mode", [0o644, 0o664])
def test_rewritten_graph_keeps_its_permissions(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, mode: int
) -> None:
    _install(monkeypatch)
    monkeypatch.chdir(tmp_path)
    graph = _write_graph(tmp_path, nodes=[_item(FAR, id="far")])
    graph.chmod(mode)
    assert graph_update.main([]) == 0
    assert graph.stat().st_mode & 0o777 == mode


@pytest.mark.parametrize("error", [PermissionError("denied"), RecursionError("deep")])
def test_graph_that_cannot_be_read_is_nonzero(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str], error: Exception
) -> None:
    """T4-1: only content that is not JSON is left to graphify."""
    _, calls = _install(monkeypatch)
    monkeypatch.chdir(tmp_path)
    _write_graph(tmp_path, nodes=[])

    def refuse(*_args: object, **_kwargs: object) -> str:
        raise error

    monkeypatch.setattr(graph_update.Path, "read_text", refuse)
    assert graph_update.main([]) == 1
    monkeypatch.undo()
    assert len(calls) == 1
    err = capsys.readouterr().err.strip().splitlines()
    assert len(err) == 1
    assert "graph.json" in err[0]


@pytest.mark.parametrize("step", ["os.fdopen", "shutil.copymode", "os.replace"])
def test_graph_that_cannot_be_rewritten_is_nonzero_and_leaves_no_file(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str], step: str
) -> None:
    _, calls = _install(monkeypatch)
    monkeypatch.chdir(tmp_path)
    graph = _write_graph(tmp_path, nodes=[_item(FAR, id="far")])
    before = graph.read_text()
    (graph.parent / "GRAPH_REPORT.md").write_text("far", encoding="utf-8")  # deleted first (RV-64-98)
    seen: list[list[str]] = []

    def refuse(*_args: object, **_kwargs: object) -> None:
        seen.append(sorted(p.suffix for p in graph.parent.iterdir()))
        raise OSError("no space left")

    module, name = step.split(".")
    monkeypatch.setattr(getattr(graph_update, module), name, refuse)
    assert graph_update.main([]) == 1
    monkeypatch.undo()
    assert len(calls) == 1
    assert seen == [[".json", ".tmp"]]  # the temporary file is next to the graph
    assert graph.read_text() == before
    assert [p.name for p in graph.parent.iterdir()] == ["graph.json"]
    assert len(capsys.readouterr().err.strip().splitlines()) == 1


def _guarded(graph: Path, unreadable: set[str]) -> Any:
    """Fake rebuild with the rules of graphify 0.9.121 that R11-1 needs.

    It computes one node per name of `a`, `b`, `c` that is readable, keeps the other
    nodes of the file, and refuses a graph with fewer nodes unless it is forced.
    """

    def rebuild(_path: Path, *, force: bool) -> bool:
        old = json.loads(graph.read_text())["nodes"]
        new = {name: _item(f"{name}.py", id=name) for name in "abc" if name not in unreadable}
        kept = [n for n in old if n["id"] not in new and str(n["source_file"]).startswith("/")]
        if len(new) + len(kept) < len(old) and not force:
            return False
        graph.write_text(json.dumps({"nodes": [*new.values(), *kept]}))
        return True

    return rebuild


@pytest.mark.parametrize("unreadable", [set(), {"c"}])
def test_removal_does_not_hide_the_nodes_of_an_unreadable_file(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, unreadable: set[str]
) -> None:
    """R11-1: `b` is foreign and computed again, which makes up for the loss of `c`."""
    _install(monkeypatch)
    monkeypatch.chdir(tmp_path)
    graph = _write_graph(tmp_path, nodes=[
        _item("a.py", id="a"), _item("/elsewhere/b.py", id="b"), _item("c.py", id="c")])
    before = graph.read_text()
    sys.modules["graphify.watch"]._rebuild_code = _guarded(graph, unreadable)  # type: ignore[attr-defined]
    assert graph_update.main([]) == (1 if unreadable else 0)
    if unreadable:
        assert graph.read_text() == before
    else:
        assert [n["source_file"] for n in json.loads(graph.read_text())["nodes"]] == ["a.py", "b.py", "c.py"]


@pytest.mark.parametrize("second", [False, None, 1, OSError("disk")])
def test_failure_of_the_second_rebuild_is_nonzero(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str], second: Any
) -> None:
    _install(monkeypatch)
    monkeypatch.chdir(tmp_path)
    _write_graph(tmp_path, nodes=[_item(FAR, id="far")])
    results = iter([True, second])

    def rebuild(_path: Path, **_kwargs: Any) -> bool:
        result = next(results)
        if isinstance(result, Exception):
            raise result
        return result

    sys.modules["graphify.watch"]._rebuild_code = rebuild  # type: ignore[attr-defined]
    assert graph_update.main([]) == 1
    assert len(capsys.readouterr().err.strip().splitlines()) == 1


@pytest.mark.skipif(importlib.util.find_spec("graphify") is None, reason="graphifyy is not installed")
@pytest.mark.skipif(os.name == "nt" or getattr(os, "geteuid", lambda: 1)() == 0, reason="needs file modes")
def test_real_graphify_keeps_the_nodes_of_an_unreadable_file(tmp_path: Path) -> None:
    """R11-1 with the installed graphify, in processes of their own."""

    def run() -> int:
        return subprocess.run([sys.executable, str(SCRIPT)], cwd=tmp_path, capture_output=True, check=False).returncode

    def sources() -> list[str]:
        return sorted(str(n.get("source_file")) for n in json.loads(graph.read_text())["nodes"])

    for name in "abc":
        (tmp_path / f"{name}.py").write_text(f"def {name}1():\n    return 1\n", encoding="utf-8")
    graph = tmp_path / "graphify-out" / "graph.json"
    assert run() == 0
    fresh = sources()
    assert {"a.py", "b.py", "c.py"} <= set(fresh)
    data = json.loads(graph.read_text())
    for item in [*data["nodes"], *data["links"]]:
        if item.get("source_file") == "b.py":
            item["source_file"] = "/elsewhere/b.py"
    data["nodes"].append(_item("/elsewhere/gone.py", id="gone", label="gone", file_type="code"))
    graph.write_text(json.dumps(data), encoding="utf-8")
    before = sources()
    (tmp_path / "c.py").chmod(0)
    assert run() == 1
    assert sources() == before
    (tmp_path / "c.py").chmod(0o644)
    assert run() == 0
    assert sources() == fresh


@pytest.mark.skipif(importlib.util.find_spec("graphify") is None, reason="graphifyy is not installed")
def test_real_graphify_writes_its_outputs_again_without_the_removed_nodes(tmp_path: Path) -> None:
    """RV-64-93 and RV-64-96: the rebuild that follows the removal finds the graph as it should be."""

    def run() -> int:
        return subprocess.run([sys.executable, str(SCRIPT)], cwd=tmp_path, capture_output=True, check=False).returncode

    for name in "abc":
        (tmp_path / f"{name}.py").write_text(f"def {name}1():\n    return 1\n", encoding="utf-8")
    assert run() == 0
    out = tmp_path / "graphify-out"
    data = json.loads((out / "graph.json").read_text())
    for node in data["nodes"]:
        node.update(id=f"far_{node['id']}", label=f"FAR{node['label']}", source_file="/elsewhere/a.py")
    for link in data["links"]:
        link.update(source=f"far_{link['source']}", target=f"far_{link['target']}", source_file="/elsewhere/a.py")
    (out / "graph.json").write_text(json.dumps(data), encoding="utf-8")
    (out / "x-callflow.html").write_text("stale", encoding="utf-8")
    assert run() == 0
    nodes = json.loads((out / "graph.json").read_text())["nodes"]
    assert f"{len(nodes)} nodes" in (out / "GRAPH_REPORT.md").read_text(encoding="utf-8")
    for name in ("graph.json", "GRAPH_REPORT.md", "graph.html", "x-callflow.html"):
        text = (out / name).read_text(encoding="utf-8")
        assert "FAR" not in text
        assert text != "stale"
