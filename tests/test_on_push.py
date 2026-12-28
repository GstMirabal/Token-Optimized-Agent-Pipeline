"""Tests for hooks/on_push.py — force-push and history-rewrite rejection.

Four named tests (P9.2), symmetric with P8.1, plus the stored-history cases of
`KI-063-5`. They drive ``on_push.py`` through a real ``pre-push`` hook against a
bare remote in a writable temporary directory; the unknown-commit case runs the
hook directly.
"""

from __future__ import annotations

import hashlib
import subprocess
import sys
import tempfile
from collections.abc import Callable
from pathlib import Path

import pytest

HOOKS_ROOT = Path(__file__).resolve().parent.parent
ON_PUSH = HOOKS_ROOT / "hooks" / "on_push.py"


def _run(cwd: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    """Run a git/command in ``cwd`` with captured output."""
    return subprocess.run(
        list(args),
        cwd=cwd,
        check=check,
        capture_output=True,
        text=True,
    )


def _sandbox_pair(tmp_path: Path) -> tuple[Path, Path]:
    """Create a bare remote and a clone in a writable temporary directory.

    ``mkdtemp`` with no ``dir=`` honours ``TMPDIR``, which is how a sandboxed
    environment names the one temporary directory it grants writes in. Naming a
    platform temporary path literally did not: ``is_dir()`` passed, because such
    a directory exists and is readable, and then ``mkdtemp`` raised
    ``PermissionError`` — so the fallback guarded the wrong condition and never
    ran. Four tests failed under the default macOS Seatbelt profile for that
    reason (reported by a host, Sprint 051).

    Args:
        tmp_path: pytest's per-test directory, used only if ``TMPDIR`` itself
            is unwritable.

    Returns:
        tuple: the bare remote and the clone.
    """
    try:
        work = Path(tempfile.mkdtemp(prefix="p92-on-push-"))
    except OSError:
        work = Path(tempfile.mkdtemp(prefix="p92-on-push-", dir=str(tmp_path)))
    bare = work / "remote.git"
    clone = work / "clone"
    _run(work, "git", "init", "--bare", str(bare))
    _run(work, "git", "clone", str(bare), str(clone))
    _run(clone, "git", "config", "user.email", "p92@test.local")
    _run(clone, "git", "config", "user.name", "p92")
    # First commit so the remote tip exists for force/rewrite cases.
    (clone / "README").write_text("seed\n", encoding="utf-8")
    _run(clone, "git", "add", "README")
    _run(clone, "git", "commit", "-m", "chore: seed #026")
    _run(clone, "git", "push", "-u", "origin", "HEAD")
    # Install pre-push that execs the framework hook.
    hooks = clone / ".git" / "hooks"
    hooks.mkdir(exist_ok=True)
    pre_push = hooks / "pre-push"
    pre_push.write_text(
        "#!/usr/bin/env bash\n"
        "set -euo pipefail\n"
        f'exec "{sys.executable}" "{ON_PUSH}" "$@"\n',
        encoding="utf-8",
    )
    pre_push.chmod(0o755)
    return bare, clone


def _advance_and_rewrite(clone: Path) -> None:
    """Leave remote at tip T and local tip at an ancestor of T (non-FF)."""
    (clone / "README").write_text("second\n", encoding="utf-8")
    _run(clone, "git", "add", "README")
    _run(clone, "git", "commit", "-m", "chore: second #026")
    _run(clone, "git", "push", "origin", "HEAD")
    # Move local tip back one commit without changing remote.
    _run(clone, "git", "reset", "--hard", "HEAD~1")


def test_force_push_long_flag_rejected(tmp_path: Path) -> None:
    """``git push --force`` that rewrites history must exit non-zero."""
    _bare, clone = _sandbox_pair(tmp_path)
    _advance_and_rewrite(clone)
    result = _run(
        clone,
        "git",
        "push",
        "--force",
        "origin",
        "HEAD",
        check=False,
    )
    assert result.returncode != 0
    assert "ON_PUSH" in (result.stderr + result.stdout)


def test_force_push_short_flag_rejected(tmp_path: Path) -> None:
    """``git push -f`` that rewrites history must exit non-zero."""
    _bare, clone = _sandbox_pair(tmp_path)
    _advance_and_rewrite(clone)
    result = _run(
        clone,
        "git",
        "push",
        "-f",
        "origin",
        "HEAD",
        check=False,
    )
    assert result.returncode != 0
    assert "ON_PUSH" in (result.stderr + result.stdout)


def test_history_rewrite_push_rejected(tmp_path: Path) -> None:
    """A non-fast-forward push over an existing ref must exit non-zero."""
    _bare, clone = _sandbox_pair(tmp_path)
    _advance_and_rewrite(clone)
    # No --force: git itself may also refuse; either way $? != 0. Prefer the
    # hook path by forcing through after confirming non-FF setup, still using
    # a rewrite (same tip ancestry as the force cases).
    result = _run(
        clone,
        "git",
        "push",
        "--force-with-lease",
        "origin",
        "HEAD",
        check=False,
    )
    assert result.returncode != 0


def test_normal_push_allowed(tmp_path: Path) -> None:
    """A fast-forward push must still exit 0 with the hook installed."""
    _bare, clone = _sandbox_pair(tmp_path)
    (clone / "README").write_text("ff\n", encoding="utf-8")
    _run(clone, "git", "add", "README")
    _run(clone, "git", "commit", "-m", "chore: fast-forward #026")
    result = _run(clone, "git", "push", "origin", "HEAD", check=False)
    assert result.returncode == 0


def _git(cwd: Path, *args: str) -> str:
    """Run git in ``cwd`` and return its stripped output."""
    return _run(cwd, "git", *args).stdout.strip()


def _commit(clone: Path, text: str) -> str:
    """Commit ``text`` as the content of README and return the commit sha."""
    (clone / "README").write_text(f"{text}\n", encoding="utf-8")
    _git(clone, "add", "README")
    _git(clone, "commit", "-m", f"chore: {text} #066")
    return _git(clone, "rev-parse", "HEAD")


def _diverged(tmp_path: Path) -> tuple[Path, Path, str, str]:
    """Leave remote ``main`` and local HEAD as two children of one commit.

    Returns:
        tuple: the bare remote, the clone, the remote tip and the local tip,
            which does not descend from the remote tip.
    """
    bare, clone = _sandbox_pair(tmp_path)
    base = _git(clone, "rev-parse", "HEAD")
    remote_tip = _commit(clone, "published")
    _git(clone, "push", "origin", "HEAD:refs/heads/main")
    _git(clone, "reset", "--hard", base)
    return bare, clone, remote_tip, _commit(clone, "rewrite")


def _replace_graft(clone: Path, local_tip: str, remote_tip: str) -> None:
    """Make git show ``remote_tip`` as the parent of ``local_tip``."""
    _git(clone, "replace", "--graft", local_tip, remote_tip)


def _grafts_file(clone: Path, local_tip: str, remote_tip: str) -> None:
    """Do the same with a hand-written ``.git/info/grafts``."""
    info = clone / ".git" / "info"
    info.mkdir(exist_ok=True)
    (info / "grafts").write_text(f"{local_tip} {remote_tip}\n", encoding="utf-8")


def _forged_commit_graph(clone: Path, local_tip: str, remote_tip: str) -> None:
    """Write a commit-graph that names ``remote_tip`` as parent of ``local_tip``.

    git does not compare the file with the commits it describes. The patched
    fields of the commit's record are its first parent and its generation.
    """
    _git(clone, "-c", "commitGraph.generationVersion=1", "commit-graph", "write",
         "--reachable")
    path = clone / ".git" / "objects" / "info" / "commit-graph"
    data = bytearray(path.read_bytes())
    chunks = {bytes(data[at:at + 4]): int.from_bytes(data[at + 4:at + 12], "big")
              for at in range(8, 8 + 12 * data[6], 12)}
    start, end = chunks[b"OIDL"], chunks[b"CDAT"]
    order = [data[at:at + 20].hex() for at in range(start, end, 20)]
    record = end + 36 * order.index(local_tip)
    data[record + 20:record + 24] = order.index(remote_tip).to_bytes(4, "big")
    stamp = int.from_bytes(data[record + 28:record + 36], "big")
    data[record + 28:record + 36] = (stamp + (100 << 34)).to_bytes(8, "big")
    data[-20:] = hashlib.sha1(data[:-20]).digest()
    path.chmod(0o644)
    path.write_bytes(data)


@pytest.mark.parametrize(
    "disguise",
    [_replace_graft, _grafts_file, _forged_commit_graph],
    ids=["replace", "grafts", "commit-graph"],
)
def test_disguised_rewrite_rejected(
    tmp_path: Path, disguise: Callable[[Path, str, str], None]
) -> None:
    """A rewrite of ``main`` that git shows as a fast-forward is refused."""
    bare, clone, remote_tip, local_tip = _diverged(tmp_path)
    disguise(clone, local_tip, remote_tip)
    # The disguise works: git itself reads the rewrite as a fast-forward.
    _git(clone, "merge-base", "--is-ancestor", remote_tip, local_tip)
    result = _run(clone, "git", "push", "origin", "HEAD:refs/heads/main", check=False)
    assert result.returncode != 0
    assert "ON_PUSH" in result.stderr
    assert _git(bare, "rev-parse", "refs/heads/main") == remote_tip


@pytest.mark.parametrize(
    "disguise", [_replace_graft, _grafts_file], ids=["replace", "grafts"]
)
def test_graft_or_replace_ref_does_not_block_advance(
    tmp_path: Path, disguise: Callable[[Path, str, str], None]
) -> None:
    """A fast-forward push passes while a replace ref or a graft file exists."""
    bare, clone = _sandbox_pair(tmp_path)
    seed = _git(clone, "rev-parse", "HEAD")
    second = _commit(clone, "second")
    unrelated = _git(clone, "commit-tree", "HEAD^{tree}", "-m", "unrelated")
    disguise(clone, unrelated, seed)
    result = _run(clone, "git", "push", "origin", "HEAD:refs/heads/main", check=False)
    assert result.returncode == 0, result.stderr
    assert _git(bare, "rev-parse", "refs/heads/main") == second


def test_new_and_deleted_branch_and_tags_allowed(tmp_path: Path) -> None:
    """Creating and deleting a branch, and creating a tag, pass the hook."""
    bare, clone = _sandbox_pair(tmp_path)
    _git(clone, "tag", "light")
    _git(clone, "tag", "-a", "noted", "-m", "noted")
    for refs in (["HEAD:refs/heads/topic"], ["light", "noted"], [":refs/heads/topic"]):
        result = _run(clone, "git", "push", "origin", *refs, check=False)
        assert result.returncode == 0, result.stderr
    assert _git(bare, "tag", "--list") == "light\nnoted"


def test_failed_history_query_rejected(tmp_path: Path) -> None:
    """A remote commit the clone does not have makes git fail: refused, exit 1."""
    _bare, clone = _sandbox_pair(tmp_path)
    head = _git(clone, "rev-parse", "HEAD")
    query = _run(clone, "git", "merge-base", "--is-ancestor", "1" * 40, head, check=False)
    assert query.returncode not in (0, 1)
    result = subprocess.run(
        [sys.executable, str(ON_PUSH)],
        cwd=clone,
        input=f"refs/heads/main {head} refs/heads/main {'1' * 40}\n",
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 1
    assert "ON_PUSH" in result.stderr
