"""Tests for scripts/graph_update.py (Sprint 059 L-01, D39; Sprint 060 K-01 removed the threshold override)."""

from __future__ import annotations

import importlib.util
import json
import os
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


def test_ast_items_of_another_checkout_are_removed_and_the_guards_stay_on(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str]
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

    assert graph_update.main([]) == 0

    after = json.loads(graph.read_text())
    assert after.pop("hyperedges") == [_item(FAR, id="group", nodes=["rel"])]  # left to graphify
    assert after == {"directed": False, "nodes": own, "links": [edge], "edges": []}
    assert calls[0]["force"] is False  # RV-64-90: the guards of graphify stay on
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
    assert graph_update.main([]) == 0
    assert calls[0]["force"] is False
    if content is not None:
        assert graph.read_text() == content
        assert graph.stat().st_mtime == 1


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


@pytest.mark.parametrize("step", ["os.fdopen", "shutil.copymode", "os.replace"])
def test_graph_that_cannot_be_rewritten_is_nonzero_and_leaves_no_file(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str], step: str
) -> None:
    _, calls = _install(monkeypatch)
    monkeypatch.chdir(tmp_path)
    graph = _write_graph(tmp_path, nodes=[_item(FAR, id="far")])
    before = graph.read_text()
    seen: list[list[str]] = []

    def refuse(*_args: object, **_kwargs: object) -> None:
        seen.append(sorted(p.suffix for p in graph.parent.iterdir()))
        raise OSError("no space left")

    module, name = step.split(".")
    monkeypatch.setattr(getattr(graph_update, module), name, refuse)
    assert graph_update.main([]) == 1
    monkeypatch.undo()
    assert calls == []
    assert seen == [[".json", ".tmp"]]  # the temporary file is next to the graph
    assert graph.read_text() == before
    assert [p.name for p in graph.parent.iterdir()] == ["graph.json"]
    assert len(capsys.readouterr().err.strip().splitlines()) == 1
