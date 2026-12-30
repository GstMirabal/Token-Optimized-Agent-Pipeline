"""Tests for hooks/on_push.py — force-push and history-rewrite rejection.

Four named tests (P9.2), symmetric with P8.1, plus the stored-history cases of
`KI-063-5` and the input-line cases of `KI-066-7`. They drive ``on_push.py``
through a real ``pre-push`` hook against a bare remote in a writable temporary
directory; the unknown-commit and input-line cases run the hook directly.
"""

from __future__ import annotations

import hashlib
import importlib.util
import os
import shutil
import subprocess
import sys
import tempfile
from collections.abc import Callable
from pathlib import Path

import pytest

HOOKS_ROOT = Path(__file__).resolve().parent.parent
ON_PUSH = HOOKS_ROOT / "hooks" / "on_push.py"
INSTALLER = HOOKS_ROOT / "scripts" / "install.py"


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


def _install_pre_push(clone: Path) -> None:
    """Install the hook with the text ``scripts/install.py`` writes in the nucleus."""
    spec = importlib.util.spec_from_file_location("installer_under_test", INSTALLER)
    installer = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(installer)
    (clone / "hooks").mkdir()
    shutil.copy(ON_PUSH, clone / "hooks" / "on_push.py")
    installer.install_git_pre_push(
        hooks_dir=clone / ".git" / "hooks", script_path="hooks/on_push.py"
    )


def _installed_pair(tmp_path: Path, object_format: str) -> tuple[Path, Path]:
    """Create a bare remote and a clone of ``object_format`` with the hook installed.

    Skips the test when this git cannot create a repository of that format.
    """
    bare, clone = tmp_path / "remote.git", tmp_path / "clone"
    init = _run(tmp_path, "git", "init", "--bare", "-b", "main",
                f"--object-format={object_format}", str(bare), check=False)
    if init.returncode != 0:
        pytest.skip(f"git cannot create a {object_format} repository: {init.stderr}")
    _run(tmp_path, "git", "clone", str(bare), str(clone))
    _git(clone, "config", "user.email", "p92@test.local")
    _git(clone, "config", "user.name", "p92")
    _install_pre_push(clone)
    return bare, clone


@pytest.mark.parametrize("object_format", ["sha1", "sha256"])
def test_rewrite_with_space_in_source_rejected(
    tmp_path: Path, object_format: str
) -> None:
    """A forced rewrite of ``main`` from a source that holds a space is refused."""
    bare, clone = _installed_pair(tmp_path, object_format)
    seed = _commit(clone, "seed")
    published = _commit(clone, "published")
    _git(clone, "push", "origin", "HEAD:refs/heads/main")
    _git(clone, "reset", "--hard", seed)
    _commit(clone, "c c")
    result = _run(clone, "git", "push", "-f", "origin", "HEAD^{/c c}:refs/heads/main",
                  check=False)
    assert result.returncode != 0
    assert "ON_PUSH" in result.stderr
    assert _git(bare, "rev-parse", "refs/heads/main") == published


@pytest.mark.parametrize("object_format", ["sha1", "sha256"])
def test_fast_forward_with_space_in_source_allowed(
    tmp_path: Path, object_format: str
) -> None:
    """A fast-forward from a source that holds a space passes."""
    bare, clone = _installed_pair(tmp_path, object_format)
    _commit(clone, "seed")
    _git(clone, "push", "origin", "HEAD:refs/heads/main")
    tip = _commit(clone, "c c")
    result = _run(clone, "git", "push", "origin", "HEAD^{/c c}:refs/heads/main",
                  check=False)
    assert result.returncode == 0, result.stderr
    assert _git(bare, "rev-parse", "refs/heads/main") == tip


def test_sha256_branch_created_and_deleted(tmp_path: Path) -> None:
    """In a SHA-256 repository the 64 zeros mean creation and deletion."""
    bare, clone = _installed_pair(tmp_path, "sha256")
    tip = _commit(clone, "seed")
    created = _run(clone, "git", "push", "origin", "HEAD:refs/heads/topic", check=False)
    assert created.returncode == 0, created.stderr
    assert _git(bare, "rev-parse", "refs/heads/topic") == tip
    deleted = _run(clone, "git", "push", "origin", ":refs/heads/topic", check=False)
    assert deleted.returncode == 0, deleted.stderr
    assert _git(bare, "for-each-ref") == ""


def _hook(cwd: Path, lines: bytes) -> subprocess.CompletedProcess[bytes]:
    """Run the hook on ``lines`` as its standard input."""
    return subprocess.run(
        [sys.executable, str(ON_PUSH)], cwd=cwd, input=lines,
        capture_output=True, check=False,
    )


def _line(source: bytes, local: str, remote: str) -> bytes:
    """Build one pre-push input line for an update of ``main``."""
    return b" ".join(
        [source, local.encode(), b"refs/heads/main", remote.encode()]
    ) + b"\n"


def _assert_refused(result: subprocess.CompletedProcess[bytes]) -> None:
    """Assert a refusal with a message: exit 1, no traceback, no raw control."""
    assert result.returncode == 1, result.stderr
    message = result.stderr.decode("utf-8")
    assert "ON_PUSH" in message
    assert "Traceback" not in message
    assert message.removesuffix("\n").isprintable(), repr(message)


SOURCES = {
    "space": b"HEAD^{/c c}",
    "leading": b" HEAD",
    "trailing": b"HEAD ",
    "double": b"HEAD^{/c  c}",
    "only-spaces": b"   ",
    "tab": b"HEAD^{/c\tc}",
    "cr": b"HEAD^{/c\rc}",
    "nbsp": "HEAD^{/c\u00a0c}".encode(),
    "u2028": "HEAD^{/c\u2028c}".encode(),
    "formfeed": b"HEAD^{/c\x0cc}",
    "non-utf8": b"HEAD^{/c|\xff}",
}


@pytest.mark.parametrize("source", SOURCES.values(), ids=SOURCES.keys())
def test_source_expression_does_not_change_the_verdict(
    tmp_path: Path, source: bytes
) -> None:
    """Whatever the source holds, only the two ids decide."""
    _bare, clone, remote_tip, local_tip = _diverged(tmp_path)
    _assert_refused(_hook(clone, _line(source, local_tip, remote_tip)))
    base = _git(clone, "rev-parse", "HEAD~1")
    advance = _hook(clone, _line(source, local_tip, base))
    assert advance.returncode == 0, advance.stderr


A, B = "a" * 40, "b" * 40
ZEROS = "0" * 40
NOT_UNDERSTOOD = {
    "blank": b"\n",
    "spaces": b"   \n",
    "three-fields": f"{A} refs/heads/main {B}\n".encode(),
    "empty-source": _line(b"", ZEROS, B),
    "trailing-space": _line(b"HEAD", ZEROS, f"{B} "),
    "crlf": _line(b"HEAD", ZEROS, f"{B}\r"),
    "short-id": _line(b"HEAD", ZEROS, "b" * 39),
    "long-id": _line(b"HEAD", ZEROS, "b" * 41),
    "not-hex": _line(b"HEAD", ZEROS, "g" * 40),
    "mixed-lengths": _line(b"HEAD", "0" * 64, B),
    "controls": b"\x1b[2J\r\x07 \x00 " + "\u009b\u2028".encode() + b" \xff\n",
    "no-terminator": b"HEAD",
    "after-allowed": _line(b"HEAD", ZEROS, B) + b"junk\n",
    "before-allowed": b"junk\n" + _line(b"HEAD", ZEROS, B),
}


@pytest.mark.parametrize("lines", NOT_UNDERSTOOD.values(), ids=NOT_UNDERSTOOD.keys())
def test_line_not_understood_rejected(tmp_path: Path, lines: bytes) -> None:
    """A line without four fields and two ids of one length refuses the push."""
    result = _hook(tmp_path, lines)
    _assert_refused(result)
    assert b"not understood" in result.stderr


ALLOWED = {
    "empty-input": b"",
    "create-40": _line(b"HEAD", A, ZEROS),
    "create-64": _line(b"HEAD", "a" * 64, "0" * 64),
    "delete-40": _line(b"(delete)", ZEROS, B),
    "delete-64": _line(b"(delete)", "0" * 64, "b" * 64),
    "upper-case": _line(b"HEAD", "A" * 40, ZEROS),
    "no-terminator": _line(b"HEAD", A, ZEROS).rstrip(),
}


@pytest.mark.parametrize("lines", ALLOWED.values(), ids=ALLOWED.keys())
def test_absent_ref_and_empty_input_allowed(tmp_path: Path, lines: bytes) -> None:
    """Creations, deletions and an empty input need no history query."""
    result = _hook(tmp_path, lines)
    assert result.returncode == 0, result.stderr


@pytest.mark.parametrize("end", [b"\n", b""], ids=["terminated", "unterminated"])
def test_rewrite_after_an_allowed_line_rejected(tmp_path: Path, end: bytes) -> None:
    """An allowed line first does not let a later rewrite through."""
    _bare, clone, remote_tip, local_tip = _diverged(tmp_path)
    rewrite = _line(b"HEAD", local_tip, remote_tip).removesuffix(b"\n")
    lines = _line(b"HEAD", local_tip, ZEROS) + rewrite + end
    result = _hook(clone, lines)
    _assert_refused(result)
    assert b"non-fast-forward" in result.stderr


@pytest.mark.skipif(os.name != "posix", reason="the program is a POSIX shell script")
def test_partial_clone_history_query_runs_no_program(tmp_path: Path) -> None:
    """A missing remote commit refuses the push and starts no ``uploadpack``."""
    bare, full = _installed_pair(tmp_path, "sha1")
    _commit(full, "seed")
    _git(full, "push", "origin", "HEAD:refs/heads/main")
    _git(bare, "config", "uploadpack.allowFilter", "true")
    partial = tmp_path / "partial"
    _run(tmp_path, "git", "clone", "--filter=blob:none", bare.as_uri(), str(partial))
    _git(partial, "config", "user.email", "p92@test.local")
    _git(partial, "config", "user.name", "p92")
    published = _commit(full, "published")
    _git(full, "push", "origin", "HEAD:refs/heads/main")
    _commit(partial, "mine")
    marker = tmp_path / "ran"
    program = tmp_path / "uploadpack.sh"
    program.write_text(f'#!/bin/sh\n: > "{marker}"\nexit 1\n', encoding="utf-8")
    program.chmod(0o755)
    _git(partial, "config", "remote.origin.uploadpack", str(program))
    _install_pre_push(partial)
    result = _run(partial, "git", "push", "-f", "origin", "HEAD:refs/heads/main",
                  check=False)
    assert result.returncode != 0
    assert "ON_PUSH" in result.stderr
    assert not marker.exists()
    assert _git(bare, "rev-parse", "refs/heads/main") == published
