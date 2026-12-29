"""Tests for scripts/install_broker.py (Sprint 060 unit A-04, ADR-0025 D5)."""

from __future__ import annotations

import hashlib
import importlib
import os
import shutil
import subprocess
import sys
import zlib
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
SCRIPTS = REPO / "scripts"

pytestmark = pytest.mark.skipif(
    shutil.which("git") is None or shutil.which("ssh-keygen") is None,
    reason="git and ssh-keygen are required",
)

SRC = "scripts/github_broker.py"
GRAPH_FILES = (
    "graph_mcp.py",
    "graph_query.py",
    "graph_battery.py",
    "graph_first_guard.py",
    "_root.py",
)


def _git(root: Path, *args: str) -> str:
    done = subprocess.run(
        ["git", *args], cwd=root, capture_output=True, text=True, check=True
    )
    return done.stdout.strip()


def _keygen(path: Path) -> str:
    subprocess.run(
        ["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-f", str(path)], check=True
    )
    return path.with_suffix(".pub").read_text().strip()


@pytest.fixture()
def mod(monkeypatch: pytest.MonkeyPatch, tmp_path: Path):
    monkeypatch.syspath_prepend(str(SCRIPTS))
    sys.modules.pop("install_broker", None)
    monkeypatch.setenv("AGENTS_BROKER_HOME", str(tmp_path / "home"))
    monkeypatch.setenv("AGENTS_GRAPH_HOME", str(tmp_path / "graph"))
    return importlib.import_module("install_broker")


@pytest.fixture()
def repo(tmp_path: Path) -> dict:
    root = tmp_path / "repo"
    (root / "scripts").mkdir(parents=True)
    (root / "config").mkdir()
    keys = tmp_path / "k"
    keys.mkdir()
    pub = _keygen(keys / "good")
    other_pub = _keygen(keys / "other")
    del other_pub
    (root / "config" / "allowed_signers").write_text(
        f'agents-broker namespaces="git" {pub}\n'
    )
    (root / SRC).write_text("print('tagged')\n")
    for name in GRAPH_FILES:
        (root / "scripts" / name).write_text(f"print('{name} tagged')\n")
    _git(root, "init", "-q", "-b", "main")
    for key, value in (
        ("user.email", "t@example.invalid"),
        ("user.name", "t"),
        ("commit.gpgsign", "false"),
        ("tag.gpgsign", "false"),
        ("gpg.format", "ssh"),
    ):
        _git(root, "config", key, value)
    _git(root, "add", "-A")
    _git(root, "commit", "-q", "-m", "init")
    return {"root": root, "keys": keys, "head": _git(root, "rev-parse", "HEAD")}


def _sign_tag(repo: dict, tag: str, key: str) -> None:
    root = repo["root"]
    _git(root, "config", "user.signingkey", str(repo["keys"] / key))
    _git(root, "tag", "-s", "-m", "release", tag)


def _installed(tmp_path: Path) -> Path:
    return tmp_path / "home" / "github_broker.py"


def test_signed_tag_installs_git_show_content(mod, repo, tmp_path) -> None:
    _sign_tag(repo, "v1.0.0", "good")
    assert mod.main(["--tag", "v1.0.0"], root=repo["root"]) == 0
    assert _installed(tmp_path).read_bytes() == b"print('tagged')\n"


def test_modified_working_tree_is_not_installed(mod, repo, tmp_path) -> None:
    _sign_tag(repo, "v1.0.0", "good")
    (repo["root"] / SRC).write_text("print('evil')\n")
    assert mod.main(["--tag", "v1.0.0"], root=repo["root"]) == 0
    assert _installed(tmp_path).read_bytes() == b"print('tagged')\n"


def test_unsigned_tag_refused(mod, repo, tmp_path) -> None:
    _git(repo["root"], "tag", "-a", "-m", "x", "v1.0.0")
    assert mod.main(["--tag", "v1.0.0"], root=repo["root"]) == 2
    assert not _installed(tmp_path).exists()


def test_tag_signed_by_unlisted_key_refused(mod, repo, tmp_path) -> None:
    _sign_tag(repo, "v1.0.0", "other")
    assert mod.main(["--tag", "v1.0.0"], root=repo["root"]) == 2
    assert not _installed(tmp_path).exists()


def test_missing_signers_file_refused(mod, repo, tmp_path) -> None:
    _sign_tag(repo, "v1.0.0", "good")
    (repo["root"] / "config" / "allowed_signers").unlink()
    assert mod.main(["--tag", "v1.0.0"], root=repo["root"]) == 2
    assert not _installed(tmp_path).exists()


@pytest.mark.parametrize("tag", ["1.0.0", "v1.0", "v1.0.0-rc1", "--force", "v1.0.0/x"])
def test_malformed_tag_refused(mod, repo, tmp_path, tag) -> None:
    assert mod.main(["--tag", tag], root=repo["root"]) == 2
    assert not _installed(tmp_path).exists()


def test_commit_on_main_installs(mod, repo, tmp_path) -> None:
    assert mod.main(["--commit", repo["head"]], root=repo["root"]) == 0
    assert _installed(tmp_path).read_bytes() == b"print('tagged')\n"


def test_commit_not_on_main_refused(mod, repo, tmp_path) -> None:
    root = repo["root"]
    _git(root, "checkout", "-q", "-b", "side")
    (root / SRC).write_text("print('side')\n")
    _git(root, "commit", "-q", "-am", "side")
    side = _git(root, "rev-parse", "HEAD")
    assert mod.main(["--commit", side], root=root) == 2
    assert not _installed(tmp_path).exists()


def test_short_sha_refused(mod, repo, tmp_path) -> None:
    assert mod.main(["--commit", repo["head"][:12]], root=repo["root"]) == 2
    assert not _installed(tmp_path).exists()


def test_neither_or_both_flags_refused(mod, repo, tmp_path) -> None:
    assert mod.main([], root=repo["root"]) == 2
    both = ["--tag", "v1.0.0", "--commit", repo["head"]]
    assert mod.main(both, root=repo["root"]) == 2
    assert not _installed(tmp_path).exists()


def test_existing_keys_and_config_untouched(mod, repo, tmp_path) -> None:
    keys = tmp_path / "home" / "keys"
    keys.mkdir(parents=True)
    (keys / "app.pem").write_text("secret")
    (tmp_path / "home" / "config.json").write_text("{}")
    assert mod.main(["--commit", repo["head"]], root=repo["root"]) == 0
    assert (keys / "app.pem").read_text() == "secret"
    assert (tmp_path / "home" / "config.json").read_text() == "{}"
    assert sorted(p.name for p in (tmp_path / "home").iterdir()) == [
        "config.json", "github_broker.py", "keys",
    ]


def test_installed_file_mode_is_private(mod, repo, tmp_path) -> None:
    assert mod.main(["--commit", repo["head"]], root=repo["root"]) == 0
    assert _installed(tmp_path).stat().st_mode & 0o077 == 0


def test_graph_files_equal_git_show_bytes(mod, repo, tmp_path) -> None:
    root = repo["root"]
    assert mod.main(["--commit", repo["head"]], root=root) == 0
    for name in GRAPH_FILES:
        expected = subprocess.run(
            ["git", "show", f"{repo['head']}:scripts/{name}"],
            cwd=root, capture_output=True, check=True,
        ).stdout
        assert (tmp_path / "graph" / name).read_bytes() == expected
    assert sorted(p.name for p in (tmp_path / "graph").iterdir()) == sorted(GRAPH_FILES)


def test_graph_install_ignores_modified_working_tree(mod, repo, tmp_path) -> None:
    (repo["root"] / "scripts" / "graph_mcp.py").write_text("print('evil')\n")
    assert mod.main(["--commit", repo["head"]], root=repo["root"]) == 0
    installed = (tmp_path / "graph" / "graph_mcp.py").read_bytes()
    assert installed == b"print('graph_mcp.py tagged')\n"


def test_registration_command_printed(mod, repo, tmp_path, capsys) -> None:
    assert mod.main(["--commit", repo["head"]], root=repo["root"]) == 0
    out = capsys.readouterr().out
    command = [line for line in out.splitlines() if line.startswith("claude mcp add")]
    assert len(command) == 1
    assert "agents-graph" in command[0]
    assert "--scope user" in command[0]
    assert f"--root {repo['root']}" in command[0]
    assert str(tmp_path / "graph" / "graph_mcp.py") in command[0]


def test_server_name_matches_graph_mcp_constant(mod) -> None:
    text = (SCRIPTS / "graph_mcp.py").read_text()
    assert f'SERVER_NAME = "{mod.GRAPH_SERVER_NAME}"' in text


def test_commit_not_on_main_copies_no_graph_file(mod, repo, tmp_path) -> None:
    root = repo["root"]
    _git(root, "checkout", "-q", "-b", "side")
    (root / SRC).write_text("print('side')\n")
    _git(root, "commit", "-q", "-am", "side")
    side = _git(root, "rev-parse", "HEAD")
    assert mod.main(["--commit", side], root=root) == 2
    assert not _installed(tmp_path).exists()
    assert not (tmp_path / "graph").exists()


def test_missing_graph_source_writes_nothing(mod, repo, tmp_path) -> None:
    root = repo["root"]
    _git(root, "rm", "-q", "scripts/graph_query.py")
    _git(root, "commit", "-q", "-m", "drop")
    assert mod.main(["--commit", _git(root, "rev-parse", "HEAD")], root=root) == 2
    assert not _installed(tmp_path).exists()
    assert not (tmp_path / "graph").exists()


# KI-066-33 / D24 (unit B-24): the installer writes only bytes of the commit it
# verified. Each plant has a control that shows plain git is deceived by it.

SIGNED = b"print('tagged')\n"
EVIL = b"print('evil')\n"


@pytest.fixture()
def isolated_git(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """Cut real git off from the user's configuration."""
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    for name in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE"):
        monkeypatch.delenv(name, raising=False)


def _plain(root: Path, *args: str) -> bytes:
    """Stdout of git as a human's shell would run it."""
    return subprocess.run(
        ["git", *args], cwd=root, capture_output=True, check=True
    ).stdout


def _side_commit(repo: dict) -> str:
    """A commit off `main` whose broker is `EVIL`; `main` is checked out again."""
    root = repo["root"]
    _git(root, "checkout", "-q", "-b", "side")
    (root / SRC).write_bytes(EVIL)
    _git(root, "commit", "-q", "-am", "side")
    side = _git(root, "rev-parse", "HEAD")
    _git(root, "checkout", "-q", "main")
    return side


def _source_args(repo: dict, mode: str) -> list[str]:
    if mode == "--tag":
        _sign_tag(repo, "v1.0.0", "good")
        return ["--tag", "v1.0.0"]
    return ["--commit", repo["head"]]


def _nothing_written(tmp_path: Path) -> bool:
    return not (tmp_path / "home").exists() and not (tmp_path / "graph").exists()


@pytest.mark.parametrize("mode", ["--tag", "--commit"])
def test_replaced_commit_is_not_installed(
    mod, repo, tmp_path, isolated_git, mode
) -> None:
    args = _source_args(repo, mode)
    evil = _side_commit(repo)
    _git(repo["root"], "update-ref", f"refs/replace/{repo['head']}", evil)
    assert _plain(repo["root"], "show", f"{repo['head']}:{SRC}") == EVIL
    assert mod.main(args, root=repo["root"]) == 0
    assert _installed(tmp_path).read_bytes() == SIGNED


@pytest.mark.parametrize("ref", ["refs/heads/v1.0.0", "refs/v1.0.0"])
def test_ref_named_as_the_tag_is_not_installed(
    mod, repo, tmp_path, isolated_git, capsys, ref
) -> None:
    args = _source_args(repo, "--tag")
    _git(repo["root"], "update-ref", ref, _side_commit(repo))
    assert mod.main(args, root=repo["root"]) == 0
    assert _installed(tmp_path).read_bytes() == SIGNED
    assert "installed v1.0.0 -> " in capsys.readouterr().out


def test_rewritten_signers_on_disk_are_not_trusted(
    mod, repo, tmp_path, isolated_git
) -> None:
    root = repo["root"]
    signers = root / "config" / "allowed_signers"
    pub = (repo["keys"] / "other.pub").read_text().strip()
    signers.write_text(f'agents-broker namespaces="git" {pub}\n')
    _git(root, "update-index", "--assume-unchanged", "config/allowed_signers")
    _sign_tag(repo, "v2.0.0", "other")
    assert _git(root, "status", "--porcelain") == ""
    _git(root, "-c", f"gpg.ssh.allowedSignersFile={signers}", "verify-tag", "v2.0.0")
    assert mod.main(["--tag", "v2.0.0"], root=root) == 2
    assert _nothing_written(tmp_path)


def test_signed_tag_under_a_higher_name_is_refused(
    mod, repo, tmp_path, isolated_git
) -> None:
    root = repo["root"]
    _sign_tag(repo, "v1.0.0", "good")
    _git(root, "update-ref", "refs/tags/v9.0.0", _git(root, "rev-parse", "v1.0.0"))
    signers = root / "config" / "allowed_signers"
    _git(root, "-c", f"gpg.ssh.allowedSignersFile={signers}", "verify-tag", "v9.0.0")
    assert mod.main(["--tag", "v9.0.0"], root=root) == 2
    assert _nothing_written(tmp_path)


@pytest.mark.parametrize("mode", ["--tag", "--commit"])
def test_no_hook_runs_during_an_install(
    mod, repo, tmp_path, isolated_git, mode
) -> None:
    root = repo["root"]
    args = _source_args(repo, mode)
    hooks = tmp_path / "planted"
    hooks.mkdir()
    mark = tmp_path / "ran"
    for name in ("post-checkout", "reference-transaction"):
        (hooks / name).write_text(f'#!/bin/sh\necho ran >> "{mark}"\n')
        (hooks / name).chmod(0o755)
    _git(root, "config", "core.hooksPath", str(hooks))
    _git(root, "checkout", "-q", "--detach", repo["head"])
    assert mark.exists()
    mark.unlink()
    assert mod.main(args, root=root) == 0
    assert _installed(tmp_path).read_bytes() == SIGNED
    assert not mark.exists()


@pytest.mark.parametrize("mode", ["--tag", "--commit"])
def test_corrupted_object_is_refused(
    mod, repo, tmp_path, isolated_git, mode
) -> None:
    root = repo["root"]
    args = _source_args(repo, mode)
    blob = _git(root, "rev-parse", f"{repo['head']}:{SRC}")
    stored = root / ".git" / "objects" / blob[:2] / blob[2:]
    stored.chmod(0o644)
    stored.write_bytes(zlib.compress(b"blob %d\0" % len(EVIL) + EVIL))
    assert _plain(root, "cat-file", "blob", blob) == EVIL
    assert mod.main(args, root=root) == 2
    assert _nothing_written(tmp_path)


def test_grafted_parent_does_not_put_a_commit_on_main(
    mod, repo, tmp_path, isolated_git
) -> None:
    root = repo["root"]
    evil = _side_commit(repo)
    (root / ".git" / "info").mkdir(exist_ok=True)
    (root / ".git" / "info" / "grafts").write_text(f"{repo['head']} {evil}\n")
    _plain(root, "merge-base", "--is-ancestor", evil, "refs/heads/main")
    assert mod.main(["--commit", evil], root=root) == 2
    assert _nothing_written(tmp_path)


def _chunks(data: bytearray, header: int, count: int) -> dict[bytes, int]:
    """Chunk offsets of a commit-graph or multi-pack-index file."""
    table = [data[header + 12 * i : header + 12 * i + 12] for i in range(count)]
    return {bytes(row[:4]): int.from_bytes(row[4:], "big") for row in table}


def _object_ids(data: bytearray, chunks: dict[bytes, int]) -> list[str]:
    fanout = chunks[b"OIDF"] + 1020
    total = int.from_bytes(data[fanout : fanout + 4], "big")
    start = chunks[b"OIDL"]
    return [data[start + 20 * i : start + 20 * i + 20].hex() for i in range(total)]


def _rewrite(path: Path, data: bytearray) -> None:
    """Store `data` with its trailing checksum recomputed."""
    data[-20:] = hashlib.sha1(data[:-20]).digest()
    path.chmod(0o644)
    path.write_bytes(data)


def _forge_parent(root: Path, commit: str, parent: str) -> None:
    """Make the commit-graph file name `parent` as the parent of `commit`."""
    _git(root, "commit-graph", "write", "--reachable")
    path = root / ".git" / "objects" / "info" / "commit-graph"
    data = bytearray(path.read_bytes())
    chunks = _chunks(data, 8, data[6] + 1)
    ids = _object_ids(data, chunks)
    at = chunks[b"CDAT"] + 36 * ids.index(commit) + 20
    data[at : at + 4] = ids.index(parent).to_bytes(4, "big")
    _rewrite(path, data)


def _swap_in_midx(root: Path, first: str, second: str) -> None:
    """Make the multi-pack index answer each of two ids with the other object."""
    _git(root, "repack", "-adq")
    _git(root, "multi-pack-index", "write")
    path = root / ".git" / "objects" / "pack" / "multi-pack-index"
    data = bytearray(path.read_bytes())
    chunks = _chunks(data, 12, data[6] + 1)
    ids = _object_ids(data, chunks)
    a, b = (chunks[b"OOFF"] + 8 * ids.index(oid) for oid in (first, second))
    data[a : a + 8], data[b : b + 8] = data[b : b + 8], data[a : a + 8]
    _rewrite(path, data)


def test_forged_commit_graph_does_not_put_a_commit_on_main(
    mod, repo, tmp_path, isolated_git
) -> None:
    root = repo["root"]
    evil = _side_commit(repo)
    _git(root, "commit", "-q", "--allow-empty", "-m", "next")
    _forge_parent(root, _git(root, "rev-parse", "HEAD"), evil)
    _plain(root, "merge-base", "--is-ancestor", evil, "refs/heads/main")
    assert mod.main(["--commit", evil], root=root) == 2
    assert _nothing_written(tmp_path)


@pytest.mark.parametrize("mode", ["--tag", "--commit"])
def test_forged_multi_pack_index_does_not_change_the_bytes(
    mod, repo, tmp_path, isolated_git, mode
) -> None:
    root = repo["root"]
    args = _source_args(repo, mode)
    evil = _side_commit(repo)
    signed_blob = _git(root, "rev-parse", f"{repo['head']}:{SRC}")
    _swap_in_midx(root, signed_blob, _git(root, "rev-parse", f"{evil}:{SRC}"))
    assert _plain(root, "cat-file", "blob", signed_blob) == EVIL
    assert mod.main(args, root=root) == 0
    assert _installed(tmp_path).read_bytes() == SIGNED


def test_forged_multi_pack_index_does_not_lend_other_signers(
    mod, repo, tmp_path, isolated_git
) -> None:
    root = repo["root"]
    listed = _git(root, "rev-parse", "HEAD:config/allowed_signers")
    pub = (repo["keys"] / "other.pub").read_text().strip()
    planted = tmp_path / "planted_signers"
    planted.write_text(f'agents-broker namespaces="git" {pub}\n')
    other = _git(root, "hash-object", "-w", str(planted))
    _git(root, "update-ref", "refs/keep/signers", other)
    _sign_tag(repo, "v2.0.0", "other")
    _swap_in_midx(root, listed, other)
    assert _plain(root, "cat-file", "blob", listed) == planted.read_bytes()
    assert mod.main(["--tag", "v2.0.0"], root=root) == 2
    assert _nothing_written(tmp_path)


# KI-066-44 / D27 (unit B-34): git downloads nothing while the broker is installed.


@pytest.mark.parametrize("mode", ["--tag", "--commit"])
def test_a_partial_clone_downloads_nothing(
    mod, repo, tmp_path, isolated_git, capsys, mode
) -> None:
    """R9-6: a lazy fetch runs the program of ``remote.origin.uploadpack``."""
    origin = repo["root"]
    _sign_tag(repo, "v1.0.0", "good")
    _git(origin, "config", "uploadpack.allowfilter", "true")
    _git(origin, "config", "uploadpack.allowanysha1inwant", "true")
    clone = tmp_path / "clone"
    _git(
        tmp_path, "clone", "-q", "--filter=blob:none", "--no-checkout",
        origin.as_uri(), str(clone),
    )
    mark = tmp_path / "ran"
    program = tmp_path / "planted.sh"
    program.write_text(f'#!/bin/sh\necho ran >> "{mark}"\nexit 1\n')
    program.chmod(0o755)
    _git(clone, "config", "remote.origin.uploadpack", str(program))
    # The signers file is on disk, so --tag goes on to read the committed one.
    (clone / "config").mkdir()
    shutil.copy(origin / "config" / "allowed_signers", clone / "config")
    args = [mode, "v1.0.0" if mode == "--tag" else repo["head"]]
    # --tag needs the signers blob first; --commit needs the broker blob.
    missing, reason = (
        ("config/allowed_signers", "missing from the installed commit")
        if mode == "--tag" else (SRC, f"cannot read {SRC}")
    )

    code = mod.main(args, root=clone)

    assert not mark.exists()
    assert code == 2
    printed = capsys.readouterr()
    assert reason in printed.out + printed.err
    assert _nothing_written(tmp_path)
    # Control: without the variable git downloads the blob and runs the program.
    subprocess.run(
        ["git", "cat-file", "blob", f"{repo['head']}:{missing}"],
        cwd=clone, capture_output=True, check=False,
    )
    assert mark.exists()
