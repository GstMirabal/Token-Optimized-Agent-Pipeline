"""Graph freshness probe: built_at_commit ancestry, not mtime (Sprint 034 Track B)."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
import session_probe as spr

SOURCE_PY = "mod.py"
SUBMODULE_GRAPH = ".agents/graphify-out/graph.json"
REBUILD = "(cd .agents && venv_skillopt/bin/python -I scripts/graph_update.py)"


def _git(cwd: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", *args], cwd=cwd, check=True, capture_output=True, text=True,
    )
    return result.stdout.strip()


def _repo(path: Path) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    _git(path, "init", "-q", "-b", "main")
    _git(path, "config", "user.email", "t@example.com")
    _git(path, "config", "user.name", "T")
    (path / SOURCE_PY).write_text("x = 1\n", encoding="utf-8")
    _git(path, "add", SOURCE_PY)
    _git(path, "commit", "-qm", "source")
    return path


def _write_graph(path: Path, built_at: str | None) -> Path:
    graph_dir = path / "graphify-out"
    graph_dir.mkdir()
    payload: dict = {"directed": False, "graph": {}, "nodes": [], "links": []}
    if built_at is not None:
        payload["built_at_commit"] = built_at
    target = graph_dir / "graph.json"
    target.write_text(json.dumps(payload), encoding="utf-8")
    os.utime(target, (0, 0))
    return target


@pytest.fixture()
def graph_repo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    repo = _repo(tmp_path / "repo")
    monkeypatch.chdir(repo)
    monkeypatch.setattr(spr, "GRAPH", repo / "graphify-out" / "graph.json")
    monkeypatch.setattr(spr, "is_nucleus", lambda: True)
    return repo


@pytest.fixture()
def host_repo(graph_repo: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """The same temporary repository, seen as a host; cwd is its root."""
    monkeypatch.setattr(spr, "is_nucleus", lambda: False)
    return graph_repo


def _write_submodule_graph(host: Path) -> None:
    target = host / SUBMODULE_GRAPH
    target.parent.mkdir(parents=True)
    target.write_text("{}", encoding="utf-8")


def test_stale_mtime_with_current_built_at_is_not_behind(graph_repo: Path) -> None:
    """Close used to rebuild the graph, then stamp changelog; mtime lost to HEAD %ct."""
    built = _git(graph_repo, "rev-parse", "HEAD")
    _write_graph(graph_repo, built)
    (graph_repo / "CHANGELOG.md").write_text("seal\n", encoding="utf-8")
    _git(graph_repo, "add", "CHANGELOG.md")
    _git(graph_repo, "commit", "-qm", "changelog after graph")
    os.utime(spr.GRAPH, (0, 0))
    assert spr.probe_graph() is None


def test_missing_built_at_does_not_claim_behind_from_mtime(graph_repo: Path) -> None:
    _write_graph(graph_repo, None)
    (graph_repo / "CHANGELOG.md").write_text("seal\n", encoding="utf-8")
    _git(graph_repo, "add", "CHANGELOG.md")
    _git(graph_repo, "commit", "-qm", "later non-source")
    os.utime(spr.GRAPH, (0, 0))
    assert spr.probe_graph() is None


def test_source_commit_after_graph_build_is_behind(graph_repo: Path) -> None:
    built = _git(graph_repo, "rev-parse", "HEAD")
    _write_graph(graph_repo, built)
    (graph_repo / SOURCE_PY).write_text("x = 2\n", encoding="utf-8")
    _git(graph_repo, "add", SOURCE_PY)
    _git(graph_repo, "commit", "-qm", "source after graph")
    report = spr.probe_graph()
    assert report is not None
    assert "behind" in report.lower() or "does not include" in report


def test_missing_graph_file_proposes_update(graph_repo: Path) -> None:
    assert spr.GRAPH.exists() is False
    report = spr.probe_graph()
    assert report is not None
    assert "graphify-out" in report


# --- the framework submodule's graph, in a host (D5) -------------------------

def test_nucleus_never_looks_at_the_submodule_graph(graph_repo: Path) -> None:
    _write_graph(graph_repo, _git(graph_repo, "rev-parse", "HEAD"))
    assert spr.probe_graph() is None


@pytest.mark.parametrize("built_at", ["current", None])
def test_host_missing_submodule_graph_is_reported(
    host_repo: Path, built_at: str | None
) -> None:
    """A current or unstamped host graph must not end the probe early."""
    if built_at is not None:
        built_at = _git(host_repo, "rev-parse", "HEAD")
    _write_graph(host_repo, built_at)
    report = spr.probe_graph()
    assert report is not None
    assert SUBMODULE_GRAPH in report
    assert f"`{REBUILD}`" in report
    assert "human" in report


def test_host_without_source_commit_still_reports_submodule(
    host_repo: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _write_graph(host_repo, _git(host_repo, "rev-parse", "HEAD"))
    monkeypatch.setattr(spr, "last_source_commit", lambda: None)
    report = spr.probe_graph()
    assert report is not None
    assert REBUILD in report


def test_host_missing_both_graphs_reports_both(host_repo: Path) -> None:
    report = spr.probe_graph()
    assert report is not None
    assert "No knowledge graph at graphify-out/." in report
    assert SUBMODULE_GRAPH in report
    assert REBUILD in report


def test_host_stale_graph_and_missing_submodule_reports_both(
    host_repo: Path,
) -> None:
    _write_graph(host_repo, _git(host_repo, "rev-parse", "HEAD"))
    (host_repo / SOURCE_PY).write_text("x = 2\n", encoding="utf-8")
    _git(host_repo, "add", SOURCE_PY)
    _git(host_repo, "commit", "-qm", "source after graph")
    report = spr.probe_graph()
    assert report is not None
    assert "does not include" in report
    assert REBUILD in report


def test_host_with_both_graphs_current_is_clean(host_repo: Path) -> None:
    _write_graph(host_repo, _git(host_repo, "rev-parse", "HEAD"))
    _write_submodule_graph(host_repo)
    assert spr.probe_graph() is None


# --- probe_anchor_hygiene: sealed-status vocabulary (KI-052-2, Sprint 053 A2) -

def test_hygiene_fires_for_the_literal_release_writes() -> None:
    """`release()` writes `CLOSED_SUCCESSFULLY` (`session_state.CLOSED`), not
    the bare `"CLOSED"` this check compared against. Fails on HEAD: the
    finding never fires for the literal the writer actually produces."""
    state = {
        "status": "IN_PROGRESS",
        "current_sprint": {"id": 52, "status": "CLOSED_SUCCESSFULLY"},
    }

    finding = spr.probe_anchor_hygiene(state)

    assert finding is not None
    assert "CLOSED_SUCCESSFULLY" in finding


def test_hygiene_still_fires_for_the_legacy_closed_literal() -> None:
    """Regression guard: the legacy `"CLOSED"` alias (written before Sprint
    050) must keep firing once the comparison moves to `SEALED_STATUSES`."""
    state = {
        "status": "IN_PROGRESS",
        "current_sprint": {"id": 52, "status": "CLOSED"},
    }

    finding = spr.probe_anchor_hygiene(state)

    assert finding is not None


def test_hygiene_fires_for_a_host_written_deployed_status() -> None:
    """`DEPLOYED` is sealed (F-114-N2, D9): a live session over it is flagged
    exactly as over `CLOSED_SUCCESSFULLY`."""
    state = {
        "status": "IN_PROGRESS",
        "current_sprint": {"id": 52, "status": "DEPLOYED"},
    }

    finding = spr.probe_anchor_hygiene(state)

    assert finding is not None
    assert "DEPLOYED" in finding


def test_hygiene_does_not_fire_for_an_open_sprint() -> None:
    state = {
        "status": "IN_PROGRESS",
        "current_sprint": {"id": 52, "status": "OPEN"},
    }

    assert spr.probe_anchor_hygiene(state) is None


# --- the work graph's findings name the sanctioned entry point (KI-063-14) ---

@pytest.mark.parametrize("nucleus, prefix", [(True, ""), (False, ".agents/")],
                         ids=["nucleus", "host"])
@pytest.mark.parametrize("graph", ["missing", "stale"])
def test_work_graph_finding_proposes_graph_update(
    graph_repo: Path, monkeypatch: pytest.MonkeyPatch, graph: str, nucleus: bool, prefix: str
) -> None:
    monkeypatch.setattr(spr, "is_nucleus", lambda: nucleus)
    _write_submodule_graph(graph_repo)
    if graph == "stale":
        _write_graph(graph_repo, _git(graph_repo, "rev-parse", "HEAD"))
        (graph_repo / SOURCE_PY).write_text("x = 2\n", encoding="utf-8")
        _git(graph_repo, "add", SOURCE_PY)
        _git(graph_repo, "commit", "-qm", "source after graph")
    report = spr.probe_graph()
    assert report is not None
    assert (f"Propose: `{prefix}venv_skillopt/bin/python -I "
            f"{prefix}scripts/graph_update.py`") in report
    assert "graphify update" not in report


def test_branch_suffix_that_is_a_superscript_digit_is_no_evidence(monkeypatch):
    """R6-6: ``isdigit()`` accepts the superscript two and ``int()`` does not."""
    branch = subprocess.CompletedProcess([], 0, "ai-sprint/\u00b2\n", "")
    monkeypatch.setattr(spr.subprocess, "run", lambda *a, **kw: branch)
    assert spr.probe_anchor_sprint({"current_sprint": {"id": 64}}) is None
