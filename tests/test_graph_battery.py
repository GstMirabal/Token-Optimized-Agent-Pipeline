"""Tests for scripts/graph_battery.py (Sprint 060, M-01, D14).

Every test runs on fixture sources and a fixture ``graph.json`` written under
``tmp_path``; none reads the real ``graphify-out/graph.json``.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"
sys.path.insert(0, str(SCRIPTS))

import graph_battery as gb

A_SOURCE = (
    "def helper() -> int:\n    return 1\n\n\n"
    "def worker() -> int:\n    return helper()\n\n\n"
    "def top() -> int:\n    return worker()\n"
)
B_SOURCE = "from a import top\n\n\ndef use() -> int:\n    return top()\n"

FIXTURE_BATTERY = (
    gb.Case("callees", "scripts/a.py", "worker"),
    gb.Case("callers", "scripts/a.py", "helper"),
    gb.Case("dependents", "scripts/a.py"),
    gb.Case("impact", "scripts/a.py"),
    gb.Case("path", "scripts/a.py", "top", "helper"),
    gb.Case("path", "scripts/a.py", "helper", "top"),
)

GOOD_CALLS = [("worker", "helper"), ("top", "worker")]
GOOD_IMPORTS = [("scripts_b", "scripts_a")]


def _node(file: str, label: str, ident: str) -> dict[str, object]:
    return {
        "id": ident,
        "label": label,
        "source_file": file,
        "_callable": label.endswith("()"),
    }


def _write_graph(
    path: Path,
    calls: list[tuple[str, str]],
    imports: list[tuple[str, str]],
) -> None:
    nodes = [_node("scripts/a.py", "a.py", "scripts_a"), _node("scripts/b.py", "b.py", "scripts_b")]
    nodes += [_node("scripts/a.py", f"{name}()", f"scripts_a_{name}") for name in ("helper", "worker", "top")]
    nodes.append(_node("scripts/b.py", "use()", "scripts_b_use"))
    links = [{"source": f"scripts_a_{a}", "target": f"scripts_a_{b}", "relation": "calls"} for a, b in calls]
    links += [{"source": a, "target": b, "relation": "imports_from"} for a, b in imports]
    path.write_text(json.dumps({"nodes": nodes, "links": links}), encoding="utf-8")


@pytest.fixture
def root(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Fixture root with two sources, a matching graph and the fixture battery."""
    (tmp_path / "scripts").mkdir()
    (tmp_path / "scripts" / "a.py").write_text(A_SOURCE, encoding="utf-8")
    (tmp_path / "scripts" / "b.py").write_text(B_SOURCE, encoding="utf-8")
    _write_graph(tmp_path / "graph.json", GOOD_CALLS, GOOD_IMPORTS)
    monkeypatch.setattr(gb, "BATTERY", FIXTURE_BATTERY)
    return tmp_path


def _run(root: Path, capsys: pytest.CaptureFixture[str]) -> tuple[int, str]:
    code = gb.main(["--root", str(root), "--graph", "graph.json"])
    captured = capsys.readouterr()
    return code, captured.out + captured.err


def test_all_match_exits_zero(root: Path, capsys: pytest.CaptureFixture[str]) -> None:
    code, output = _run(root, capsys)
    assert code == 0
    assert "0 inverted edges" in output


def test_differing_callees_exits_two(root: Path, capsys: pytest.CaptureFixture[str]) -> None:
    _write_graph(root / "graph.json", [("top", "worker")], GOOD_IMPORTS)
    code, output = _run(root, capsys)
    assert code == 2
    assert "FAIL callees scripts/a.py::worker expected=[helper] found=[]" in output


def test_inverted_call_edge_exits_two(
    root: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(gb, "BATTERY", (gb.Case("dependents", "scripts/a.py"),))
    _write_graph(root / "graph.json", [("helper", "worker"), ("top", "worker")], GOOD_IMPORTS)
    code, output = _run(root, capsys)
    assert code == 2
    assert output.strip() == (
        "FAIL inverted-edge scripts/a.py::helper->worker "
        "expected=scripts/a.py::worker->helper found=scripts/a.py::helper->worker"
    )


def test_inverted_import_edge_exits_two(
    root: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(gb, "BATTERY", (gb.Case("callers", "scripts/a.py", "helper"),))
    _write_graph(root / "graph.json", GOOD_CALLS, [("scripts_a", "scripts_b")])
    code, output = _run(root, capsys)
    assert code == 2
    assert "FAIL inverted-edge scripts/a.py->scripts/b.py" in output


def test_missing_graph_exits_two(root: Path, capsys: pytest.CaptureFixture[str]) -> None:
    (root / "graph.json").unlink()
    code, output = _run(root, capsys)
    assert code == 2
    assert "graph missing" in output


def test_unparsable_graph_exits_two(root: Path, capsys: pytest.CaptureFixture[str]) -> None:
    (root / "graph.json").write_text("{not json", encoding="utf-8")
    code, output = _run(root, capsys)
    assert code == 2
    assert "graph unparsable" in output


def test_malformed_graph_exits_two(root: Path, capsys: pytest.CaptureFixture[str]) -> None:
    (root / "graph.json").write_text(json.dumps({"nodes": []}), encoding="utf-8")
    code, output = _run(root, capsys)
    assert code == 2
    assert "graph malformed" in output


def test_missing_battery_symbol_exits_two(
    root: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(gb, "BATTERY", (gb.Case("callees", "scripts/a.py", "absent"),))
    code, output = _run(root, capsys)
    assert code == 2
    assert "FAIL callees scripts/a.py::absent expected=present found=missing(absent)" in output


def test_missing_battery_file_exits_two(
    root: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(gb, "BATTERY", (gb.Case("dependents", "scripts/gone.py"),))
    code, output = _run(root, capsys)
    assert code == 2
    assert "found=missing(scripts/gone.py)" in output


def test_unparsable_source_exits_two(root: Path, capsys: pytest.CaptureFixture[str]) -> None:
    (root / "scripts" / "b.py").write_text("def broken(:\n", encoding="utf-8")
    code, output = _run(root, capsys)
    assert code == 2
    assert "SyntaxError" in output


def test_cli_missing_graph_exits_two(tmp_path: Path) -> None:
    proc = subprocess.run(
        [sys.executable, str(SCRIPTS / "graph_battery.py"), "--root", str(tmp_path), "--graph", "none.json"],
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )
    assert proc.returncode == 2
    assert "graph missing" in proc.stderr
