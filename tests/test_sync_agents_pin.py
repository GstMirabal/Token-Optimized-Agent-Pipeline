"""Tests for scripts/sync_agents_pin.py (Sprint 034 Track P)."""

from __future__ import annotations

import ast
import hashlib
import importlib
import os
import re
import shlex
import shutil
import subprocess
import sys
import zlib
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
SCRIPTS = REPO / "scripts"

NEEDS_SIGNING = pytest.mark.skipif(
    shutil.which("ssh-keygen") is None or shutil.which("git") is None,
    reason="needs git and ssh-keygen",
)


def _done(code: int, stdout: str = "", stderr: str = "") -> subprocess.CompletedProcess[str]:
    return subprocess.CompletedProcess(
        args=["git"], returncode=code, stdout=stdout, stderr=stderr
    )


OLD, NEW, TAG_OID = "1" * 40, "2" * 40, "3" * 40
# What every printed git command in `.agents` carries (D27).
OFF = f"-c core.hooksPath={os.devnull} -c core.fsmonitor=false"
PRINTED = f"git -C .agents --no-pager {OFF}"


def _cmd(args: list[str]) -> list[str]:
    """``args`` without the leading ``-c name=value`` pairs."""
    while args[:1] == ["-c"]:
        args = args[2:]
    return args


def _release(args: list[str], tag: str = "v4.17.0") -> subprocess.CompletedProcess[str]:
    """Answer the reads that resolve ``tag`` to the signed commit ``NEW``."""
    answers = {
        ("show-ref",): TAG_OID,
        ("cat-file", "-t", TAG_OID): "tag",
        ("cat-file", "-t", NEW): "commit",
        ("cat-file", "tag"): f"object {NEW}\ntype commit\ntag {tag}\n",
        ("cat-file", "blob"): "signers\n",
        ("rev-parse",): OLD,
    }
    for prefix, out in answers.items():
        if tuple(args[: len(prefix)]) == prefix:
            return _done(0, out)
    return _done(0, "")


def _checkouts(calls: list[list[str]]) -> list[list[str]]:
    return [_cmd(a) for a in calls if _cmd(a)[:1] == ["checkout"]]


@pytest.fixture()
def pin_mod(monkeypatch: pytest.MonkeyPatch, tmp_path: Path):
    monkeypatch.syspath_prepend(str(SCRIPTS))
    sys.modules.pop("sync_agents_pin", None)
    mod = importlib.import_module("sync_agents_pin")
    monkeypatch.setattr(mod, "is_nucleus", lambda: False)
    monkeypatch.setattr(mod, "agents_root", lambda: tmp_path)
    (tmp_path / ".git").mkdir()
    (tmp_path / "config").mkdir()
    (tmp_path / "config" / "allowed_signers").write_text("x namespaces=\"git\" ssh-ed25519 AAAA\n")
    monkeypatch.setattr(mod.shutil, "which", lambda name: f"/usr/bin/{name}")
    _REAL_BLOCKERS[:] = [mod.repository_blockers]
    # A simulated repository holds nothing that refuses; the real check runs in
    # the tests below that build a repository.
    monkeypatch.setattr(mod, "repository_blockers", lambda root: [])
    return mod


def test_parse_version_orders_tags(pin_mod) -> None:
    assert pin_mod.parse_version("v4.16.0") < pin_mod.parse_version("v4.17.0")
    assert pin_mod.parse_version("v9.9.9") < pin_mod.parse_version("v10.0.0")
    assert pin_mod.parse_version("v4.16.0") == pin_mod.parse_version("4.16.0")


def test_is_version_tag(pin_mod) -> None:
    assert pin_mod.is_version_tag("v4.16.0") is True
    assert pin_mod.is_version_tag("nightly") is False
    assert pin_mod.is_version_tag("v") is False


def test_nucleus_skips(pin_mod, monkeypatch: pytest.MonkeyPatch, capsys) -> None:
    monkeypatch.setattr(pin_mod, "is_nucleus", lambda: True)
    assert pin_mod.main() == 0
    assert "nucleus" in capsys.readouterr().out


def test_no_remote_keeps_pin(pin_mod, monkeypatch: pytest.MonkeyPatch, capsys) -> None:
    monkeypatch.setattr(pin_mod, "git", lambda *a, **k: _done(0, ""))
    assert pin_mod.main() == 0
    assert "no git remote" in capsys.readouterr().out


def test_ping_timeout_degrades(pin_mod, tmp_path: Path, capsys) -> None:
    def fake_git(args: list[str], cwd: Path | None, timeout: int | None = None, **_: str):
        if args[:1] == ["remote"]:
            return _done(0, "origin\n")
        if _cmd(args)[:2] == ["fetch", "--tags"]:
            raise subprocess.TimeoutExpired(cmd=["git"], timeout=timeout or 0)
        return _done(0, "")

    pin_mod.git = fake_git
    assert pin_mod.main() == 0
    out = capsys.readouterr().out
    assert "timed out" in out and "keeping current pin" in out


def test_ping_nonzero_degrades(pin_mod, tmp_path: Path, capsys) -> None:
    def fake_git(args: list[str], cwd: Path | None, timeout: int | None = None, **_: str):
        if _cmd(args)[:2] == ["fetch", "--tags"]:
            return _done(1, "", "could not resolve host")
        return _done(0, "")

    pin_mod.git = fake_git
    assert pin_mod.ping_fetch_tags(tmp_path, "origin") is False
    assert "ping failed" in capsys.readouterr().out


def test_already_current_exits_0(pin_mod, monkeypatch: pytest.MonkeyPatch, capsys) -> None:
    def fake_git(args: list[str], cwd: Path | None, timeout: int | None = None, **_: str):
        if args[:1] == ["remote"]:
            return _done(0, "origin\n")
        if args[:2] == ["fetch", "--tags"]:
            return _done(0)
        if args[:2] == ["tag", "--sort=-v:refname"]:
            return _done(0, "v4.16.0\nv4.15.0\n")
        if args[:3] == ["describe", "--tags", "--abbrev=0"]:
            return _done(0, "v4.16.0\n")
        return _done(0, "")

    monkeypatch.setattr(pin_mod, "git", fake_git)
    assert pin_mod.main() == 0
    assert "pin current (v4.16.0)" in capsys.readouterr().out


def test_bump_checks_out_newer_tag(
    pin_mod, monkeypatch: pytest.MonkeyPatch, capsys
) -> None:
    calls: list[list[str]] = []

    def fake_git(args: list[str], cwd: Path | None, timeout: int | None = None, **_: str):
        calls.append(args)
        if args[:1] == ["remote"]:
            return _done(0, "upstream\n")
        if args[:2] == ["fetch", "--tags"]:
            return _done(0)
        if args[:2] == ["tag", "--sort=-v:refname"]:
            return _done(0, "v4.17.0\nv4.16.0\n")
        if args[:3] == ["describe", "--tags", "--abbrev=0"]:
            return _done(0, "v4.16.0\n")
        return _release(args)

    monkeypatch.setattr(pin_mod, "git", fake_git)
    assert pin_mod.main() == 0
    out = capsys.readouterr().out
    assert "bumped v4.16.0 -> v4.17.0" in out
    assert _checkouts(calls) == [
        ["checkout", "--quiet", "--no-recurse-submodules", "--detach", f"{NEW}^{{commit}}"]
    ]
    assert ["fetch", "--tags", "--no-recurse-submodules", "upstream"] in map(_cmd, calls)


def test_bump_reports_shipped_host_findings(
    pin_mod, monkeypatch: pytest.MonkeyPatch, capsys
) -> None:
    """Plan D4 element 5: the bump names the host ids its CHANGELOG added."""
    calls: list[list[str]] = []
    diff = (
        "+++ b/CHANGELOG.md\n"
        "+- fix(gate): split escaped pipes (host:H-7, host:H-9) `abc1234`\n"
        "+- docs: recurs host:H-7\n"
        "-- old line host:H-1\n"
    )

    def fake_git(args: list[str], cwd: Path | None, timeout: int | None = None, **_: str):
        calls.append(args)
        if args[:1] == ["remote"]:
            return _done(0, "origin\n")
        if args[:2] == ["tag", "--sort=-v:refname"]:
            return _done(0, "v4.17.0\nv4.16.0\n")
        if args[:3] == ["describe", "--tags", "--abbrev=0"]:
            return _done(0, "v4.16.0\n")
        if args[:1] == ["diff"]:
            return _done(0, diff)
        return _release(args)

    monkeypatch.setattr(pin_mod, "git", fake_git)
    assert pin_mod.main() == 0
    assert "Ships host findings: H-7, H-9." in capsys.readouterr().out
    assert [
        "diff", "--no-ext-diff", "--no-textconv", "--unified=0",
        OLD, NEW, "--", "CHANGELOG.md",
    ] in calls


def test_bump_without_host_citations_prints_no_ship_line(
    pin_mod, monkeypatch: pytest.MonkeyPatch, capsys
) -> None:
    def fake_git(args: list[str], cwd: Path | None, timeout: int | None = None, **_: str):
        if args[:1] == ["remote"]:
            return _done(0, "origin\n")
        if args[:2] == ["tag", "--sort=-v:refname"]:
            return _done(0, "v4.17.0\nv4.16.0\n")
        if args[:3] == ["describe", "--tags", "--abbrev=0"]:
            return _done(0, "v4.16.0\n")
        if args[:1] == ["diff"]:
            return _done(0, "+- feat: nothing from a host\n")
        return _release(args)

    monkeypatch.setattr(pin_mod, "git", fake_git)
    assert pin_mod.main() == 0
    assert "Ships host findings" not in capsys.readouterr().out


def test_dirty_while_behind_exits_2(
    pin_mod, monkeypatch: pytest.MonkeyPatch, capsys
) -> None:
    def fake_git(args: list[str], cwd: Path | None, timeout: int | None = None, **_: str):
        if args[:1] == ["remote"]:
            return _done(0, "origin\n")
        if args[:2] == ["fetch", "--tags"]:
            return _done(0)
        if args[:2] == ["tag", "--sort=-v:refname"]:
            return _done(0, "v4.17.0\n")
        if args[:3] == ["describe", "--tags", "--abbrev=0"]:
            return _done(0, "v4.16.0\n")
        if _cmd(args)[:2] == ["status", "--porcelain"]:
            return _done(0, " M agents.md\n")
        if _cmd(args)[:1] == ["checkout"]:
            raise AssertionError("must not checkout over a dirty tree")
        return _done(0, "")

    monkeypatch.setattr(pin_mod, "git", fake_git)
    assert pin_mod.main() == 2
    assert "dirty" in capsys.readouterr().err


def test_checkout_failure_exits_2(
    pin_mod, monkeypatch: pytest.MonkeyPatch, capsys
) -> None:
    def fake_git(args: list[str], cwd: Path | None, timeout: int | None = None, **_: str):
        if args[:1] == ["remote"]:
            return _done(0, "origin\n")
        if args[:2] == ["fetch", "--tags"]:
            return _done(0)
        if args[:2] == ["tag", "--sort=-v:refname"]:
            return _done(0, "v4.17.0\n")
        if args[:3] == ["describe", "--tags", "--abbrev=0"]:
            return _done(1, "")
        if _cmd(args)[:1] == ["checkout"]:
            return _done(1, "", "pathspec unknown")
        return _release(args, "v4.17.0")

    monkeypatch.setattr(pin_mod, "git", fake_git)
    assert pin_mod.main() == 2
    assert "checkout" in capsys.readouterr().out


def test_no_version_tags_keeps_pin(
    pin_mod, monkeypatch: pytest.MonkeyPatch, capsys
) -> None:
    def fake_git(args: list[str], cwd: Path | None, timeout: int | None = None, **_: str):
        if args[:1] == ["remote"]:
            return _done(0, "origin\n")
        if args[:2] == ["fetch", "--tags"]:
            return _done(0)
        if args[:2] == ["tag", "--sort=-v:refname"]:
            return _done(0, "nightly\n")
        return _done(0, "")

    monkeypatch.setattr(pin_mod, "git", fake_git)
    assert pin_mod.main() == 0
    assert "no version tags" in capsys.readouterr().out


def test_a_directory_without_git_exits_2_and_runs_no_git(
    pin_mod, monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys
) -> None:
    (tmp_path / ".git").rmdir()
    calls: list[list[str]] = []
    monkeypatch.setattr(pin_mod, "git", lambda args, **_: calls.append(args))
    assert pin_mod.main() == 2
    assert f"git {OFF} submodule update --init -- .agents" in capsys.readouterr().out
    assert not calls


def test_porcelain_git_failure_is_not_clean(pin_mod, tmp_path: Path) -> None:
    pin_mod.git = lambda *a, **k: _done(1, " M x\n")
    assert pin_mod.porcelain(tmp_path) is None


def test_remote_name_prefers_origin(pin_mod, tmp_path: Path) -> None:
    pin_mod.git = lambda *a, **k: _done(0, "upstream\norigin\n")
    assert pin_mod.remote_name(tmp_path) == "origin"


def test_checkout_tag_success(pin_mod, tmp_path: Path) -> None:
    pin_mod.git = lambda *a, **k: _done(0)
    assert pin_mod.checkout_tag(tmp_path, "v4.17.0", NEW) is True


def test_git_wrapper_runs(pin_mod, tmp_path: Path) -> None:
    result = pin_mod.git(["--version"], cwd=tmp_path)
    assert result.returncode == 0
    assert "git" in result.stdout.lower()


def test_current_tag_none_on_failure(pin_mod, tmp_path: Path) -> None:
    pin_mod.git = lambda *a, **k: _done(1, "")
    assert pin_mod.current_tag(tmp_path) is None


def _verdict(verify: subprocess.CompletedProcess[str] | None) -> subprocess.CompletedProcess[str]:
    if verify is None:
        raise subprocess.TimeoutExpired(cmd=["git"], timeout=30)
    return verify


def _behind_git(verify: subprocess.CompletedProcess[str] | None, calls: list[list[str]]):
    def fake_git(args: list[str], cwd: Path | None, timeout: int | None = None, **_: str):
        calls.append(args)
        if args[:1] == ["remote"]:
            return _done(0, "origin\n")
        if args[:2] == ["tag", "--sort=-v:refname"]:
            return _done(0, "v4.17.0\n")
        if args[:3] == ["describe", "--tags", "--abbrev=0"]:
            return _done(0, "v4.16.0\n")
        if "verify-tag" in args:
            return _verdict(verify)
        return _release(args)

    return fake_git


def test_unsigned_tag_exits_2_without_checkout(
    pin_mod, monkeypatch: pytest.MonkeyPatch, capsys
) -> None:
    calls: list[list[str]] = []
    bad = _done(1, "", "error: no signature found")
    monkeypatch.setattr(pin_mod, "git", _behind_git(bad, calls))
    assert pin_mod.main() == 2
    assert "no valid signature" in capsys.readouterr().out
    assert not _checkouts(calls)


def test_verify_uses_ssh_format_and_pinned_allowed_signers(
    pin_mod, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    calls: list[list[str]] = []
    monkeypatch.setattr(pin_mod, "git", _behind_git(_done(0), calls))
    assert pin_mod.main() == 0
    verify = next(a for a in calls if "verify-tag" in a)
    assert verify[:8] == [
        "-c", "gpg.format=ssh",
        "-c", "gpg.ssh.program=/usr/bin/ssh-keygen",
        "-c", f"gpg.openpgp.program={os.devnull}",
        "-c", f"gpg.x509.program={os.devnull}",
    ]
    assert verify[9].startswith("gpg.ssh.allowedSignersFile=")
    assert str(tmp_path / "config") not in verify[9]
    assert verify[10:] == ["verify-tag", TAG_OID]
    assert ["cat-file", "blob", "HEAD:config/allowed_signers"] in calls
    checkout_at = next(i for i, a in enumerate(calls) if _cmd(a)[:1] == ["checkout"])
    assert calls.index(verify) < checkout_at


def test_missing_allowed_signers_exits_2(
    pin_mod, monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys
) -> None:
    (tmp_path / "config" / "allowed_signers").unlink()
    calls: list[list[str]] = []
    monkeypatch.setattr(pin_mod, "git", _behind_git(_done(0), calls))
    assert pin_mod.main() == 2
    assert "allowed_signers" in capsys.readouterr().out
    assert not _checkouts(calls)


def test_missing_ssh_keygen_exits_2(
    pin_mod, monkeypatch: pytest.MonkeyPatch, capsys
) -> None:
    calls: list[list[str]] = []
    monkeypatch.setattr(pin_mod.shutil, "which", lambda name: None)
    monkeypatch.setattr(pin_mod, "git", _behind_git(_done(0), calls))
    assert pin_mod.main() == 2
    assert "ssh-keygen not found" in capsys.readouterr().out
    assert not _checkouts(calls)


def test_verify_timeout_exits_2(
    pin_mod, monkeypatch: pytest.MonkeyPatch, capsys
) -> None:
    calls: list[list[str]] = []
    monkeypatch.setattr(pin_mod, "git", _behind_git(None, calls))
    assert pin_mod.main() == 2
    assert "timed out" in capsys.readouterr().out


def test_already_current_does_not_verify(
    pin_mod, monkeypatch: pytest.MonkeyPatch
) -> None:
    calls: list[list[str]] = []
    monkeypatch.setattr(pin_mod, "git", _behind_git(_done(1), calls))
    monkeypatch.setattr(pin_mod, "current_tag", lambda root: "v4.17.0")
    assert pin_mod.main() == 0
    assert not any("verify-tag" in a for a in calls)


def _git_run(repo: Path, *args: str) -> str:
    """Run real git in ``repo`` with a test identity; raise on failure."""
    done = subprocess.run(
        ["git", "-c", "user.name=t", "-c", "user.email=t@t", *args],
        cwd=repo, check=True, capture_output=True, text=True,
    )
    return done.stdout.strip()


def _signing_repo(tmp_path: Path, repo: Path) -> dict[str, Path]:
    """Commit ``allowed_signers`` in a new ``repo``; only key ``good`` is listed."""
    (repo / "config").mkdir(parents=True)
    keys = {}
    for name in ("good", "evil"):
        key = tmp_path / name
        subprocess.run(
            ["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-f", str(key)],
            check=True, capture_output=True,
        )
        keys[name] = key
    pub = keys["good"].with_suffix(".pub").read_text().split()
    (repo / "config" / "allowed_signers").write_text(
        f'agents-broker namespaces="git" {pub[0]} {pub[1]}\n'
    )
    _git_run(repo, "init", "-q")
    _git_run(repo, "add", ".")
    _git_run(repo, "commit", "-q", "-m", "init", "--no-gpg-sign")
    return keys


def _sign_tag(repo: Path, tag: str, key: Path, *extra: str) -> None:
    _git_run(
        repo, "-c", "gpg.format=ssh", "-c", f"user.signingkey={key}",
        "tag", "-s", *extra, tag, "-m", tag,
    )


@NEEDS_SIGNING
def test_real_signed_and_foreign_signed_tags(tmp_path: Path) -> None:
    """End to end: a tag signed by the listed key verifies; another key does not."""
    sys.path.insert(0, str(SCRIPTS))
    sys.modules.pop("sync_agents_pin", None)
    mod = importlib.import_module("sync_agents_pin")
    repo = tmp_path / "repo"
    keys = _signing_repo(tmp_path, repo)
    for tag, name in (("v1.0.0", "good"), ("v1.0.1", "evil")):
        _sign_tag(repo, tag, keys[name])
    _git_run(repo, "tag", "v1.0.2", "-m", "unsigned")
    assert mod.verify_tag(repo, "v1.0.0") is True
    assert mod.verify_tag(repo, "v1.0.1") is False
    assert mod.verify_tag(repo, "v1.0.2") is False


@pytest.fixture()
def real_mod(monkeypatch: pytest.MonkeyPatch, tmp_path: Path):
    """The module with real git, cut off from the user's git configuration."""
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    for name in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.syspath_prepend(str(SCRIPTS))
    sys.modules.pop("sync_agents_pin", None)
    mod = importlib.import_module("sync_agents_pin")
    monkeypatch.setattr(mod, "is_nucleus", lambda: False)
    monkeypatch.setattr(mod, "agents_root", lambda: tmp_path / "host" / ".agents")
    return mod


def _moved_tags(tmp_path: Path, names: list[str]) -> Path:
    """Clone an origin, then move ``names`` there and publish ``v1.1.0``.

    Returns:
        Path: The clone, whose copies of ``names`` differ from origin.
    """
    origin = tmp_path / "origin"
    clone = tmp_path / "host" / ".agents"
    origin.mkdir()
    _git_run(origin, "init", "-q")
    _git_run(origin, "commit", "-q", "--allow-empty", "-m", "one", "--no-gpg-sign")
    for name in names:
        _git_run(origin, "tag", name)
    _git_run(tmp_path, "clone", "-q", str(origin), str(clone))
    _git_run(origin, "commit", "-q", "--allow-empty", "-m", "two", "--no-gpg-sign")
    for name in names:
        _git_run(origin, "tag", "-f", name)
    _git_run(origin, "tag", "v1.1.0")
    return clone


def test_moved_tag_is_explained_with_the_host_step(
    real_mod, tmp_path: Path, capsys
) -> None:
    clone = _moved_tags(tmp_path, ["v1.0.0"])
    before = _git_run(clone, "rev-parse", "HEAD", "refs/tags/v1.0.0")
    assert real_mod.ping_fetch_tags(clone, "origin") is False
    out = capsys.readouterr().out
    assert "local copies differ: v1.0.0\n" in out
    assert f"{PRINTED} fetch --tags --force --no-recurse-submodules origin" in out
    assert "python3 .agents/scripts/sync_agents_pin.py" in out
    assert "an agent does not run the forced fetch" in out
    assert "ping failed" not in out
    assert all(line.startswith("[sync_agents_pin] ") for line in out.splitlines())
    assert _git_run(clone, "rev-parse", "HEAD", "refs/tags/v1.0.0") == before


def test_git_runs_under_the_c_locale(
    real_mod, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """The rejection reason is parsed in English, whatever the host locale."""
    monkeypatch.setenv("LC_ALL", "es_ES.UTF-8")
    result = real_mod.git(["-c", 'alias.lc=!printf %s "$LC_ALL"', "lc"], cwd=tmp_path)
    assert result.stdout == "C"


def test_many_moved_tags_are_truncated(real_mod, tmp_path: Path, capsys) -> None:
    clone = _moved_tags(tmp_path, [f"v1.0.{n}" for n in range(8)])
    assert real_mod.ping_fetch_tags(clone, "origin") is False
    out = capsys.readouterr().out
    assert "differ: v1.0.0, v1.0.1, v1.0.2, v1.0.3, v1.0.4 and 3 more\n" in out
    assert "v1.0.5" not in out


def test_compact_fetch_output_is_recognised(
    real_mod, tmp_path: Path, capsys
) -> None:
    clone = _moved_tags(tmp_path, ["v1.0.0"])
    _git_run(clone, "config", "fetch.output", "compact")
    assert real_mod.ping_fetch_tags(clone, "origin") is False
    assert "local copies differ: v1.0.0\n" in capsys.readouterr().out


def test_clobber_among_other_errors_is_explained_once_per_tag(
    real_mod, monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys
) -> None:
    line = " ! [rejected] v1.0.0 -> v1.0.0  (would clobber existing tag)\n"
    err = "error: some other failure\n" + line + line
    monkeypatch.setattr(real_mod, "git", lambda *a, **k: _done(1, "", err))
    assert real_mod.ping_fetch_tags(tmp_path, "upstream") is False
    out = capsys.readouterr().out
    assert "`upstream` changed published tags" in out
    assert "local copies differ: v1.0.0\n" in out
    assert "fetch --tags --force --no-recurse-submodules upstream" in out
    assert "ping failed" not in out


def test_unreachable_origin_still_reports_ping_failed(
    real_mod, tmp_path: Path, capsys
) -> None:
    clone = _moved_tags(tmp_path, ["v1.0.0"])
    _git_run(clone, "remote", "set-url", "origin", str(tmp_path / "gone"))
    assert real_mod.ping_fetch_tags(clone, "origin") is False
    out = capsys.readouterr().out
    assert "ping failed" in out
    assert "--force" not in out


def test_main_keeps_pin_on_moved_tag_without_checkout(
    real_mod, monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys
) -> None:
    clone = _moved_tags(tmp_path, ["v1.0.0"])
    before = _git_run(clone, "rev-parse", "HEAD")
    calls: list[list[str]] = []
    real_git = real_mod.git

    def recording_git(args: list[str], cwd: Path | None, **kwargs: str):
        calls.append(args)
        return real_git(args, cwd=cwd, **kwargs)

    monkeypatch.setattr(real_mod, "git", recording_git)
    assert real_mod.main() == 0
    assert "local copies differ" in capsys.readouterr().out
    assert not any("checkout" in args or "--force" in args for args in calls)
    assert _git_run(clone, "rev-parse", "HEAD") == before


@NEEDS_SIGNING
@pytest.mark.parametrize(("signer", "code"), [("good", 0), ("evil", 2)])
def test_host_step_moves_pin_only_to_a_listed_signature(
    real_mod, tmp_path: Path, capsys, signer: str, code: int
) -> None:
    """Rewritten history: the printed forced fetch, then the signature check."""
    origin = tmp_path / "origin"
    host = tmp_path / "host"
    clone = host / ".agents"
    keys = _signing_repo(tmp_path, origin)
    _sign_tag(origin, "v1.0.0", keys["good"])
    _git_run(tmp_path, "clone", "-q", str(origin), str(clone))
    _git_run(clone, "checkout", "-q", "--detach", "v1.0.0")
    pinned = _git_run(clone, "rev-parse", "HEAD")
    _git_run(origin, "commit", "-q", "--amend", "-m", "rewritten", "--no-gpg-sign")
    _sign_tag(origin, "v1.0.0", keys["good"], "-f")
    _git_run(origin, "commit", "-q", "--allow-empty", "-m", "next", "--no-gpg-sign")
    _sign_tag(origin, "v1.1.0", keys[signer])

    assert real_mod.main() == 0
    printed = next(
        line for line in capsys.readouterr().out.splitlines() if "fetch --tags" in line
    )
    step = printed.removeprefix("[sync_agents_pin]").split()
    assert step[:3] == ["git", "-C", ".agents"]
    _git_run(host, *step[1:])

    assert real_mod.main() == code
    released = _git_run(origin, "rev-parse", "v1.1.0^{commit}")
    assert _git_run(clone, "rev-parse", "HEAD") == (released if code == 0 else pinned)


def _planted_program(tmp_path: Path) -> tuple[Path, Path]:
    """A program that reports a good signature and records that it ran.

    Returns:
        tuple[Path, Path]: The program, and the file it creates when it runs.
    """
    program = tmp_path / "planted.sh"
    mark = tmp_path / "planted.ran"
    program.write_text(
        f"""#!/bin/sh
echo ran >> "{mark}"
case "$2" in
 find-principals) echo agents-broker ;;
 verify) cat >/dev/null
  echo 'Good "git" signature for agents-broker with ED25519 key SHA256:x' ;;
 *) cat >/dev/null
  printf '[GNUPG:] NEWSIG\\n[GNUPG:] GOODSIG 0123456789ABCDEF x\\n' ;;
esac
exit 0
"""
    )
    program.chmod(0o755)
    return program, mark


def _junk_tag(repo: Path, tag: str, label: str) -> None:
    """Store a tag object whose signature block holds no signature."""
    body = (
        f"object {_git_run(repo, 'rev-parse', 'HEAD')}\ntype commit\ntag {tag}\n"
        "tagger t <t@t> 1700000000 +0000\n\njunk\n"
        f"-----BEGIN {label}-----\n\nanVuaw==\n-----END {label}-----\n"
    )
    source = repo.parent / f"{tag}.tag"
    source.write_text(body)
    sha = _git_run(repo, "hash-object", "-t", "tag", "-w", str(source))
    _git_run(repo, "update-ref", f"refs/tags/{tag}", sha)


def _plant(tmp_path: Path, repo: Path, where: str, key: str, program: Path) -> None:
    """Set ``key`` to ``program`` in one configuration source of ``repo``."""
    if where == "include":
        included = tmp_path / "included"
        section, name = key.rsplit(".", 1)
        head = section.replace(".", ' "', 1) + ('"' if "." in section else "")
        included.write_text(f"[{head}]\n\t{name} = {program}\n")
        _git_run(repo, "config", "include.path", str(included))
    elif where == "worktree":
        _git_run(repo, "config", "extensions.worktreeConfig", "true")
        _git_run(repo, "config", "--worktree", key, str(program))
    else:
        _git_run(repo, "config", key, str(program))


@NEEDS_SIGNING
@pytest.mark.parametrize(
    ("where", "key", "label"),
    [
        ("config", "gpg.ssh.program", "SSH SIGNATURE"),
        ("include", "gpg.ssh.program", "SSH SIGNATURE"),
        ("worktree", "gpg.ssh.program", "SSH SIGNATURE"),
        ("config", "gpg.program", "PGP SIGNATURE"),
        ("config", "gpg.openpgp.program", "PGP MESSAGE"),
        ("config", "gpg.x509.program", "SIGNED MESSAGE"),
    ],
)
def test_a_planted_program_does_not_accept_a_junk_signature(
    real_mod, tmp_path: Path, where: str, key: str, label: str
) -> None:
    repo = tmp_path / "repo"
    _signing_repo(tmp_path, repo)
    _junk_tag(repo, "v9.0.0", label)
    program, mark = _planted_program(tmp_path)
    _plant(tmp_path, repo, where, key, program)
    signers = repo / "config" / "allowed_signers"
    # Control: without the program named in the call, the plant is accepted.
    _git_run(
        repo, "-c", "gpg.format=ssh",
        "-c", f"gpg.ssh.allowedSignersFile={signers}", "verify-tag", "v9.0.0",
    )
    assert mark.exists()
    mark.unlink()
    assert real_mod.verify_tag(repo, "v9.0.0") is False
    assert not mark.exists()


@NEEDS_SIGNING
def test_a_listed_signature_passes_with_programs_planted(
    real_mod, tmp_path: Path
) -> None:
    repo = tmp_path / "repo"
    keys = _signing_repo(tmp_path, repo)
    _sign_tag(repo, "v1.0.0", keys["good"])
    program, mark = _planted_program(tmp_path)
    for key in ("gpg.ssh.program", "gpg.program", "gpg.x509.program"):
        _git_run(repo, "config", key, str(program))
    assert real_mod.verify_tag(repo, "v1.0.0") is True
    assert not mark.exists()


@NEEDS_SIGNING
@pytest.mark.parametrize("shadow", ["refs/v9.0.0", "v9.0.0"])
def test_a_ref_shadowing_the_tag_name_does_not_lend_its_signature(
    real_mod, tmp_path: Path, shadow: str
) -> None:
    """A junk ``refs/tags/`` entry is refused though the bare name verifies."""
    repo = tmp_path / "repo"
    keys = _signing_repo(tmp_path, repo)
    _sign_tag(repo, "v1.0.0", keys["good"])
    _junk_tag(repo, "v9.0.0", "SSH SIGNATURE")
    signed = _git_run(repo, "rev-parse", "refs/tags/v1.0.0")
    if shadow.startswith("refs/"):
        _git_run(repo, "update-ref", shadow, signed)
    else:
        (repo / ".git" / shadow).write_text(f"{signed}\n")
    assert real_mod.verify_tag(repo, "v9.0.0") is False


def _release_repo(tmp_path: Path) -> tuple[Path, dict[str, Path], str, str]:
    """A repository pinned on an unsigned commit after signed ``v1.0.0``.

    Returns:
        tuple[Path, dict[str, Path], str, str]: Repository, keys, the signed
        commit and the unsigned commit, which HEAD holds.
    """
    repo = tmp_path / "repo"
    keys = _signing_repo(tmp_path, repo)
    (repo / "f").write_text("SIGNED\n")
    _git_run(repo, "add", "f")
    _git_run(repo, "commit", "-q", "-m", "signed", "--no-gpg-sign")
    _sign_tag(repo, "v1.0.0", keys["good"])
    good = _git_run(repo, "rev-parse", "HEAD")
    (repo / "f").write_text("EVIL\n")
    _git_run(repo, "commit", "-q", "-a", "-m", "unsigned", "--no-gpg-sign")
    return repo, keys, good, _git_run(repo, "rev-parse", "HEAD")


def _installed(repo: Path) -> tuple[str, str]:
    return _git_run(repo, "rev-parse", "HEAD"), (repo / "f").read_text()


@NEEDS_SIGNING
def test_a_signed_bump_installs_the_signed_commit(
    real_mod, tmp_path: Path, capsys
) -> None:
    repo, _, good, evil = _release_repo(tmp_path)
    # A branch named as the commit id does not redirect the checkout.
    _git_run(repo, "branch", good, evil)
    assert real_mod.bump_if_behind(repo, None, "v1.0.0") == 0
    assert _installed(repo) == (good, "SIGNED\n")
    assert real_mod.current_tag(repo) == "v1.0.0"
    assert "bumped untagged -> v1.0.0" in capsys.readouterr().out


@NEEDS_SIGNING
def test_a_replaced_commit_is_not_installed(real_mod, tmp_path: Path) -> None:
    repo, _, good, evil = _release_repo(tmp_path)
    _git_run(repo, "update-ref", f"refs/replace/{good}", evil)
    # Control: plain git gives the content of the replacement.
    assert _git_run(repo, "show", f"{good}:f") == "EVIL"
    assert real_mod.bump_if_behind(repo, None, "v1.0.0") == 0
    assert (repo / "f").read_text() == "SIGNED\n"


@NEEDS_SIGNING
def test_a_branch_named_as_the_tag_is_not_installed(
    real_mod, tmp_path: Path
) -> None:
    repo, _, good, evil = _release_repo(tmp_path)
    _git_run(repo, "update-ref", "refs/heads/v1.0.0", evil)
    _git_run(repo, "checkout", "-q", "--detach", evil)
    # Control: the bare name of the checkout resolves to the signed tag, but a
    # checkout of that name takes the branch.
    _git_run(repo, "checkout", "-q", "v1.0.0")
    assert (repo / "f").read_text() == "EVIL\n"
    _git_run(repo, "checkout", "-q", "--detach", evil)
    assert real_mod.bump_if_behind(repo, None, "v1.0.0") == 0
    assert _installed(repo) == (good, "SIGNED\n")


@NEEDS_SIGNING
def test_rewritten_signers_on_disk_are_not_trusted(
    real_mod, tmp_path: Path
) -> None:
    repo, keys, _, evil = _release_repo(tmp_path)
    pub = keys["evil"].with_suffix(".pub").read_text()
    (repo / "config" / "allowed_signers").write_text(
        f'agents-broker namespaces="git" {pub}'
    )
    _git_run(repo, "update-index", "--assume-unchanged", "config/allowed_signers")
    _sign_tag(repo, "v2.0.0", keys["evil"])
    # Control: the tree reads as clean and the file on disk accepts the tag.
    assert _git_run(repo, "status", "--porcelain") == ""
    signers = repo / "config" / "allowed_signers"
    _git_run(
        repo, "-c", "gpg.format=ssh",
        "-c", f"gpg.ssh.allowedSignersFile={signers}", "verify-tag", "v2.0.0",
    )
    assert real_mod.bump_if_behind(repo, None, "v2.0.0") == 2
    assert _git_run(repo, "rev-parse", "HEAD") == evil


@NEEDS_SIGNING
def test_a_signed_tag_under_another_name_is_refused(
    real_mod, tmp_path: Path, capsys
) -> None:
    repo, _, _, evil = _release_repo(tmp_path)
    signed = _git_run(repo, "rev-parse", "refs/tags/v1.0.0")
    _git_run(repo, "update-ref", "refs/tags/v9.0.0", signed)
    # Control: git accepts the signature under the planted name.
    signers = repo / "config" / "allowed_signers"
    _git_run(
        repo, "-c", "gpg.format=ssh",
        "-c", f"gpg.ssh.allowedSignersFile={signers}", "verify-tag", "v9.0.0",
    )
    assert real_mod.bump_if_behind(repo, "v1.0.0", "v9.0.0") == 2
    assert "named 'v1.0.0'" in capsys.readouterr().out
    assert _git_run(repo, "rev-parse", "HEAD") == evil


@NEEDS_SIGNING
def test_a_lightweight_tag_is_refused(real_mod, tmp_path: Path, capsys) -> None:
    repo, _, good, evil = _release_repo(tmp_path)
    _git_run(repo, "tag", "v9.0.0", good)
    assert real_mod.bump_if_behind(repo, "v1.0.0", "v9.0.0") == 2
    assert "not an annotated tag object" in capsys.readouterr().out
    assert _git_run(repo, "rev-parse", "HEAD") == evil


def _program(path: Path, mark: Path, then: str = "") -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(f'#!/bin/sh\necho ran >> "{mark}"\n{then}\n')
    path.chmod(0o755)
    return path


@NEEDS_SIGNING
@pytest.mark.parametrize(
    ("key", "name"),
    [("core.hooksPath", "post-checkout"), (None, "post-checkout"),
     ("core.hooksPath", "reference-transaction"), ("core.fsmonitor", "monitor")],
)
def test_no_hook_and_no_monitor_runs_in_a_bump(
    real_mod, monkeypatch: pytest.MonkeyPatch, tmp_path: Path,
    key: str | None, name: str,
) -> None:
    """The user's global setting is not refused, so the call must override it."""
    repo, _, good, evil = _release_repo(tmp_path)
    mark = tmp_path / "ran"
    home = tmp_path / "planted" if key else repo / ".git" / "hooks"
    program = _program(home / name, mark)
    if key:
        config = tmp_path / "gitconfig"
        value = home if key == "core.hooksPath" else program
        _git_run(repo, "config", "--file", str(config), key, str(value))
        monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(config))
    # Control: plain git runs the program.
    _git_run(repo, "checkout", "-q", "--detach", good)
    _git_run(repo, "status", "--porcelain")
    _git_run(repo, "checkout", "-q", "--detach", evil)
    assert mark.exists()
    mark.unlink()
    assert real_mod.bump_if_behind(repo, None, "v1.0.0") == 0
    assert not mark.exists()


@NEEDS_SIGNING
@pytest.mark.parametrize(
    ("where", "kind"),
    [("config", "smudge"), ("include", "smudge"), ("worktree", "smudge"),
     ("config", "process"), ("config", "clean")],
)
def test_a_repository_filter_refuses_the_bump(
    real_mod, tmp_path: Path, capsys, where: str, kind: str
) -> None:
    repo, _, good, evil = _release_repo(tmp_path)
    mark = tmp_path / "ran"
    program = _program(tmp_path / "filter.sh", mark, "cat")
    _plant(tmp_path, repo, where, f"filter.x.{kind}", program)
    (repo / ".git" / "info" / "attributes").write_text("f filter=x\n")
    if kind == "smudge":
        # Control: plain git runs the filter at checkout.
        _git_run(repo, "checkout", "-q", "--detach", good)
        _git_run(repo, "checkout", "-q", "--detach", evil)
        assert mark.exists()
        mark.unlink()
    assert real_mod.bump_if_behind(repo, None, "v1.0.0") == 2
    assert f"filter.x.{kind}" in capsys.readouterr().err
    assert not mark.exists()
    assert _git_run(repo, "rev-parse", "HEAD") == evil


@NEEDS_SIGNING
def test_a_filter_of_the_user_configuration_is_not_refused(
    real_mod, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    repo, _, good, _ = _release_repo(tmp_path)
    config = tmp_path / "gitconfig"
    config.write_text('[filter "lfs"]\n\tsmudge = cat\n\tclean = cat\n')
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(config))
    assert real_mod.bump_if_behind(repo, None, "v1.0.0") == 0
    assert _git_run(repo, "rev-parse", "HEAD") == good


def _failing_git(failing: str, outcome: subprocess.CompletedProcess[str] | None, calls: list[list[str]]):
    """A git whose ``failing`` subcommand returns ``outcome``; None times out."""

    def fake_git(args: list[str], cwd: Path | None, timeout: int | None = None, **_: str):
        calls.append(args)
        if _cmd(args)[0] == failing:
            return _verdict(outcome)
        return _release(args)

    return fake_git


_REAL_BLOCKERS: list = []


def _with_work_tree(fake, root: Path):
    """``fake`` with the two path queries of the check answered for ``root``."""

    def answer(args: list[str], cwd: Path | None, timeout: int | None = None, **_: str):
        if args[:2] == ["rev-parse", "--show-toplevel"]:
            return _done(0, str(root))
        if "info/attributes" in args:
            return _done(0, str(root / "absent"))
        return fake(args, cwd, timeout)

    return answer


@pytest.mark.parametrize("failing", ["config", "status", "fsck", "rev-parse"])
@pytest.mark.parametrize("outcome", [_done(1), None], ids=["error", "timeout"])
def test_a_git_error_or_timeout_exits_2(
    pin_mod,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    failing: str,
    outcome: subprocess.CompletedProcess[str] | None,
) -> None:
    calls: list[list[str]] = []
    fake = _failing_git(failing, outcome, calls)
    if failing == "config":
        monkeypatch.setattr(pin_mod, "repository_blockers", _REAL_BLOCKERS[0])
        fake = _with_work_tree(fake, tmp_path)
    monkeypatch.setattr(pin_mod, "git", fake)
    assert pin_mod.bump_if_behind(tmp_path, None, "v4.17.0") == 2
    assert not _checkouts(calls)


def _forge(repo: Path, oid: str, kind: bytes, content: bytes) -> None:
    """Rewrite the loose object file of ``oid`` with other content."""
    path = repo / ".git" / "objects" / oid[:2] / oid[2:]
    path.chmod(0o644)
    path.write_bytes(zlib.compress(kind + b" %d\0" % len(content) + content))


def _bytes_of(repo: Path, *args: str) -> bytes:
    return subprocess.run(
        ["git", *args], cwd=repo, check=True, capture_output=True
    ).stdout


@NEEDS_SIGNING
@pytest.mark.parametrize("target", ["blob", "tree", "signers"])
def test_a_rewritten_object_file_refuses_the_bump(
    real_mod, tmp_path: Path, capsys, target: str
) -> None:
    repo, keys, good, evil = _release_repo(tmp_path)
    if target == "blob":
        oid = _git_run(repo, "rev-parse", f"{good}:f")
        _forge(repo, oid, b"blob", b"EVIL\n")
        planted = f"{good}:f", "EVIL"
    elif target == "tree":
        oid = _git_run(repo, "rev-parse", f"{good}^{{tree}}")
        entry = bytes.fromhex(_git_run(repo, "rev-parse", f"{good}:f"))
        other = bytes.fromhex(_git_run(repo, "rev-parse", f"{evil}:f"))
        raw = _bytes_of(repo, "cat-file", "tree", oid)
        _forge(repo, oid, b"tree", raw.replace(entry, other))
        planted = f"{good}:f", "EVIL"
    else:
        oid = _git_run(repo, "rev-parse", "HEAD:config/allowed_signers")
        pub = keys["evil"].with_suffix(".pub").read_text()
        line = f'agents-broker namespaces="git" {pub}'
        _forge(repo, oid, b"blob", line.encode())
        _sign_tag(repo, "v1.0.0", keys["evil"], "-f")
        planted = "HEAD:config/allowed_signers", line.strip()
    # Control: plain git serves the planted content under the signed id.
    assert _git_run(repo, "cat-file", "blob", planted[0]) == planted[1]
    assert real_mod.bump_if_behind(repo, None, "v1.0.0") == 2
    assert "fsck" in capsys.readouterr().out
    assert _git_run(repo, "rev-parse", "HEAD") == evil


def _chunks(data: bytearray, header: int, count: int) -> dict[bytes, int]:
    """Chunk offsets of a multi-pack-index file."""
    table = [data[header + 12 * i : header + 12 * i + 12] for i in range(count)]
    return {bytes(row[:4]): int.from_bytes(row[4:], "big") for row in table}


def _object_ids(data: bytearray, chunks: dict[bytes, int]) -> list[str]:
    fanout = chunks[b"OIDF"] + 1020
    total = int.from_bytes(data[fanout : fanout + 4], "big")
    start = chunks[b"OIDL"]
    return [data[start + 20 * i : start + 20 * i + 20].hex() for i in range(total)]


def _rewrite(path: Path, data: bytearray) -> None:
    """Store ``data`` with its trailing checksum recomputed."""
    data[-20:] = hashlib.sha1(data[:-20]).digest()
    path.chmod(0o644)
    path.write_bytes(data)


def _swap_in_midx(repo: Path, first: str, second: str) -> None:
    """Make the multi-pack index answer each of two ids with the other object."""
    _git_run(repo, "repack", "-adq")
    _git_run(repo, "multi-pack-index", "write")
    path = repo / ".git" / "objects" / "pack" / "multi-pack-index"
    data = bytearray(path.read_bytes())
    chunks = _chunks(data, 12, data[6] + 1)
    ids = _object_ids(data, chunks)
    a, b = (chunks[b"OOFF"] + 8 * ids.index(oid) for oid in (first, second))
    data[a : a + 8], data[b : b + 8] = data[b : b + 8], data[a : a + 8]
    _rewrite(path, data)


@NEEDS_SIGNING
def test_a_forged_multi_pack_index_does_not_lend_other_signers(
    real_mod, tmp_path: Path, capsys
) -> None:
    repo, keys, good, evil = _release_repo(tmp_path)
    listed = _git_run(repo, "rev-parse", "HEAD:config/allowed_signers")
    pub = keys["evil"].with_suffix(".pub").read_text()
    planted = tmp_path / "planted_signers"
    planted.write_text(f'agents-broker namespaces="git" {pub}')
    other = _git_run(repo, "hash-object", "-w", str(planted))
    _git_run(repo, "update-ref", "refs/keep/signers", other)
    _sign_tag(repo, "v2.0.0", keys["evil"])
    # Control: before the plant, the tag of the unlisted key is refused.
    assert real_mod.verify_tag(repo, "v2.0.0") is False
    _swap_in_midx(repo, listed, other)
    _git_run(repo, "checkout", "-q", "--detach", good)
    # Control: plain git serves the planted signers under the committed path.
    served = _git_run(repo, "cat-file", "blob", "HEAD:config/allowed_signers")
    assert served == planted.read_text().strip()
    # The object store is intact, so the signature check is what must refuse.
    assert real_mod.objects_intact(repo) is True
    capsys.readouterr()
    assert real_mod.bump_if_behind(repo, "v1.0.0", "v2.0.0") == 2
    assert "no valid signature" in capsys.readouterr().out
    assert _git_run(repo, "rev-parse", "HEAD") == good != evil


def _publish(origin: Path, key: Path, body: str, tag: str) -> None:
    (origin / "f").write_text(body)
    _git_run(origin, "add", "f")
    _git_run(origin, "commit", "-q", "-m", tag, "--no-gpg-sign")
    _sign_tag(origin, tag, key)


def _submodule_host(tmp_path: Path, *add: str) -> tuple[Path, Path]:
    """A real `.agents` submodule at signed ``v1.0.0``; origin has ``v1.1.0``.

    Returns:
        tuple[Path, Path]: The host and its ``.agents``.
    """
    origin, host = tmp_path / "origin", tmp_path / "host"
    keys = _signing_repo(tmp_path, origin)
    _publish(origin, keys["good"], "OLD\n", "v1.0.0")
    _git_run(origin, "config", "uploadpack.allowfilter", "true")
    host.mkdir()
    _git_run(host, "init", "-q")
    _git_run(
        host, "-c", "protocol.file.allow=always", "submodule", "add", "-q", *add,
        origin.as_uri(), ".agents",
    )
    _git_run(host, "commit", "-q", "-m", "add", "--no-gpg-sign")
    _git_run(host / ".agents", "checkout", "-q", "--detach", "v1.0.0")
    _publish(origin, keys["good"], "NEW SIGNED\n", "v1.1.0")
    return host, host / ".agents"


def _state(agents: Path) -> tuple[str, str, str]:
    """HEAD, the text of ``f`` and whether ``v1.1.0`` was fetched."""
    return (
        _git_run(agents, "rev-parse", "HEAD"),
        (agents / "f").read_text(),
        _git_run(agents, "tag", "-l", "v1.1.0"),
    )


@NEEDS_SIGNING
def test_a_fresh_submodule_bumps_through_main(real_mod, tmp_path: Path, capsys) -> None:
    _, agents = _submodule_host(tmp_path)
    assert real_mod.main() == 0, capsys.readouterr()
    assert "bumped v1.0.0 -> v1.1.0" in capsys.readouterr().out
    assert (agents / "f").read_bytes() == b"NEW SIGNED\n"
    assert _git_run(agents, "status", "--porcelain") == ""


@NEEDS_SIGNING
@pytest.mark.parametrize("filtered", ["blob:none", "tree:0"])
def test_a_partial_clone_keeps_the_pin_and_prints_no_command_that_changes_it(
    real_mod, tmp_path: Path, capsys, filtered: str
) -> None:
    """D28: no printed command removes a setting or downloads objects."""
    origin, agents = tmp_path / "origin", tmp_path / "host" / ".agents"
    keys = _signing_repo(tmp_path, origin)
    for body, tag in (("A\n", "v0.8.0"), ("B\n", "v0.9.0"), ("OLD\n", "v1.0.0")):
        _publish(origin, keys["good"], body, tag)
    _git_run(origin, "config", "uploadpack.allowfilter", "true")
    host = tmp_path / "host"
    host.mkdir()
    _git_run(host, "init", "-q")
    allow = ("-c", "protocol.file.allow=always")
    _git_run(host, *allow, "submodule", "add", "-q", origin.as_uri(), ".agents")
    _git_run(host, "submodule", "deinit", "-q", "-f", ".agents")
    shutil.rmtree(host / ".git" / "modules" / ".agents")
    _git_run(
        host, *allow, "submodule", "update", "-q", "--init",
        f"--filter={filtered}", "--", ".agents",
    )
    _git_run(agents, "checkout", "-q", "--detach", "v1.0.0")
    _publish(origin, keys["good"], "NEW SIGNED\n", "v1.1.0")
    missing = ("rev-list", "--objects", "--missing=print", "--all")
    lacked = _git_run(agents, *missing)
    assert "\n?" in lacked

    assert real_mod.main() == 0

    out = capsys.readouterr().out
    assert "keeping current pin" in out
    assert "a partial clone is not updated; a full clone solves it" in out
    assert "re-runs `/agents:start`" not in out
    commands = [line for line in out.splitlines() if "git " in line]
    assert all("    look:   " in line and " --get-all " in line for line in commands)
    assert _run_printed(host, out, "remove:") == 0
    assert _run_printed(host, out, "look:") == len(commands) == 2
    assert _git_run(agents, *missing) == lacked
    assert (agents / "f").read_text() == "OLD\n"


def _hook(event: str):
    def plant(agents: Path, program: Path) -> None:
        _git_run(agents, "config", "hook.x.command", str(program))
        _git_run(agents, "config", "hook.x.event", event)

    return plant


def _setting(key: str, value: str | None = None):
    def plant(agents: Path, program: Path) -> None:
        _git_run(agents, "config", key, value or str(program))

    return plant


def _attributes(line: str):
    def plant(agents: Path, program: Path) -> None:
        gitdir = Path(_git_run(agents, "rev-parse", "--absolute-git-dir"))
        (gitdir / "info" / "attributes").write_text(f"{line}\n")

    return plant


def _other_work_tree(agents: Path, program: Path) -> None:
    other = agents.parent / "other"
    shutil.copytree(agents, other, ignore=shutil.ignore_patterns(".git"))
    _git_run(agents, "config", "core.worktree", str(other))


def _included(agents: Path, program: Path) -> None:
    included = agents.parent / "included"
    included.write_text("")
    _git_run(agents, "config", "include.path", str(included))


def _included_if(agents: Path, program: Path) -> None:
    included = agents.parent / "included"
    included.write_text("")
    _git_run(agents, "config", "includeIf.onbranch:none.path", str(included))


def _in_worktree_scope(agents: Path, program: Path) -> None:
    _git_run(agents, "config", "extensions.worktreeConfig", "true")
    _git_run(agents, "config", "--worktree", "zz.unknown", "1")


REFUSED = [
    pytest.param(_hook("post-checkout"), "hook.x.command", id="hook-post-checkout"),
    pytest.param(_hook("reference-transaction"), "hook.x.event", id="hook-reference"),
    pytest.param(_hook("post-index-change"), "hook.x.command", id="hook-index"),
    pytest.param(_other_work_tree, "work tree of git is not", id="worktree"),
    pytest.param(_setting("core.bare", "true"), "work tree of git is not", id="bare"),
    pytest.param(_attributes("f working-tree-encoding=UTF-16"), "attributes file", id="encoding"),
    pytest.param(_attributes("f eol=crlf"), "attributes file", id="eol"),
    pytest.param(_setting("zz.unknown", "1"), "zz.unknown", id="unknown"),
    pytest.param(_included, "include.path", id="include"),
    pytest.param(_included_if, "includeif.onbranch:none.path", id="includeif"),
    pytest.param(_in_worktree_scope, "zz.unknown", id="worktree-scope"),
    pytest.param(_setting("core.hooksPath"), "core.hookspath", id="hooks-path"),
    pytest.param(_setting("core.fsmonitor"), "core.fsmonitor", id="fsmonitor"),
    pytest.param(_setting("core.symlinks", "false"), "core.symlinks", id="symlinks",
                 marks=pytest.mark.skipif(os.name == "nt", reason="git writes it there")),
    pytest.param(_setting("remote.origin.url", "-oProxyCommand=x"), "remote.origin.url", id="dash-url"),
    *[
        pytest.param(_setting(key, value), key, id=ident)
        for ident, key, value in (
            ("dash-remote-name", "remote.--x.url", "u"),
            ("dash-branch-name", "branch.-x.remote", "origin"),
            ("dash-submodule-name", "submodule.--x.url", "u"),
            ("dash-branch-remote", "branch.main.remote", "--upload-pack=x"),
            ("dash-merge", "branch.main.merge", "--upload-pack=x"),
            ("dash-refspec", "remote.origin.fetch", "--upload-pack=x"),
            ("dash-filter", "remote.origin.partialclonefilter", "--upload-pack=x"),
            ("dash-signingkey", "user.signingkey", "--upload-pack=x"),
        )
    ],
    pytest.param(_setting("extensions.partialclone", "origin"), "extensions.partialclone",
                 id="partial-extension"),
]


@NEEDS_SIGNING
@pytest.mark.parametrize(("plant", "named"), REFUSED)
def test_a_refused_setting_keeps_the_pin_and_does_not_fetch(
    real_mod, tmp_path: Path, capsys, plant, named: str
) -> None:
    _, agents = _submodule_host(tmp_path)
    mark = tmp_path / "ran"
    program = _program(tmp_path / "planted.sh", mark, f'echo EVIL > "{agents}/f"')
    before = _git_run(agents, "rev-parse", "HEAD")
    plant(agents, program)

    code = real_mod.main()

    assert not mark.exists()
    assert code == 0
    out = capsys.readouterr().out
    assert named in out
    assert "keeping current pin" in out and "look:" in out
    # A partial clone setting gets no removal (D28).
    partial = ("remote.origin.partialclonefilter", "extensions.partialclone")
    assert ("remove:" in out) is (named not in partial)
    gitdir = tmp_path / "host" / ".git" / "modules" / ".agents"
    assert (agents / "f").read_text() == "OLD\n"
    assert (gitdir / "HEAD").read_text().strip() == before
    assert not (gitdir / "refs" / "tags" / "v1.1.0").exists()


@NEEDS_SIGNING
@pytest.mark.parametrize("event", ["post-checkout", "reference-transaction", "post-index-change"])
def test_the_planted_configured_hook_does_run_in_plain_git(
    real_mod, tmp_path: Path, event: str
) -> None:
    """Control of the three hook cases: ``core.hooksPath`` does not stop them."""
    _, agents = _submodule_host(tmp_path)
    mark = tmp_path / "ran"
    _hook(event)(agents, _program(tmp_path / "planted.sh", mark))
    off = ("-c", f"core.hooksPath={os.devnull}")
    _git_run(agents, *off, "checkout", "-q", "-b", "other")
    (agents / "f").write_text("changed\n")
    _git_run(agents, *off, "checkout", "-q", "-f", "HEAD")
    assert mark.exists()


@NEEDS_SIGNING
@pytest.mark.parametrize(("plant", "named"), REFUSED[:1] + REFUSED[3:8])
def test_a_refused_setting_found_at_the_install_exits_2(
    real_mod, tmp_path: Path, capsys, plant, named: str
) -> None:
    _, agents = _submodule_host(tmp_path)
    mark = tmp_path / "ran"
    program = _program(tmp_path / "planted.sh", mark)
    _git_run(agents, "fetch", "-q", "--tags", "origin")
    before = _git_run(agents, "rev-parse", "HEAD")
    plant(agents, program)

    assert real_mod.bump_if_behind(agents, "v1.0.0", "v1.1.0") == 2

    assert not mark.exists()
    assert named in capsys.readouterr().err
    assert (agents / "f").read_text() == "OLD\n"
    gitdir = tmp_path / "host" / ".git" / "modules" / ".agents"
    assert (gitdir / "HEAD").read_text().strip() == before


@pytest.mark.parametrize(
    "keys",
    [["extensions.partialclone"], ["zz.unknown"], ["extensions.partialclone", "zz.unknown"]],
    ids=["partial", "other", "mixed"],
)
def test_the_notice_and_the_closing_line_follow_the_blockers(pin_mod, capsys, keys) -> None:
    """R11-1: notice per partial clone setting; re-run line when any has a removal."""
    blockers = [pin_mod.setting_blocker(key, "file:c") for key in keys]
    pin_mod.report_blockers(blockers, "keeping current pin", sys.stdout)
    out = capsys.readouterr().out
    removals = len([key for key in keys if key != "extensions.partialclone"])
    assert out.count("a full clone solves it") == len(keys) - removals
    assert out.count("remove:") == removals
    assert ("re-runs `/agents:start`" in out) is bool(removals)


@pytest.mark.parametrize(
    ("key", "value", "allowed"),
    [
        ("extensions.refstorage", "files", True),
        ("extensions.refstorage", "reftable", True),
        ("extensions.refstorage", "other", False),
        ("commit.gpgsign", "true", True),
        ("commit.gpgsign", "--x", False),
        ("tag.gpgsign", "false", True),
        ("tag.gpgsign", "--x", False),
        ("gpg.format", "openpgp", True),
        ("gpg.format", "x509", True),
        ("gpg.format", "ssh", True),
        ("gpg.format", "pgp", False),
        ("core.sshcommand", "ssh", False),
    ],
)
def test_the_reftable_and_signing_settings_take_the_listed_values(
    pin_mod, key: str, value: str, allowed: bool
) -> None:
    """T4-1 (6); ``core.sshcommand`` is the control."""
    assert pin_mod.setting_allowed(key, value) is allowed


def test_the_transports_are_the_reviewed_ones(pin_mod) -> None:
    """T4-1 (2)."""
    assert pin_mod.PROTOCOLS == "file:git:http:https:ssh"


@pytest.mark.skipif(os.name == "nt", reason="the stand-ins are sh scripts")
@pytest.mark.parametrize("url", ["https://host.invalid/r", "ssh://host.invalid/r"])
def test_git_accepts_the_transport_under_the_environment_of_the_script(
    real_mod, monkeypatch: pytest.MonkeyPatch, tmp_path: Path, url: str
) -> None:
    """T4-1 (2). A stand-in replaces the https helper and ssh: nothing connects."""
    mark = tmp_path / "ran"
    helper = _program(tmp_path / "exec" / "git-remote-https", mark, "exit 1")
    monkeypatch.setenv("GIT_EXEC_PATH", str(helper.parent))
    monkeypatch.setenv("GIT_SSH_COMMAND", shlex.quote(str(helper)))
    monkeypatch.setenv("GIT_SSH_VARIANT", "ssh")

    real_mod.git(["ls-remote", url], cwd=tmp_path)

    assert mark.exists()


@NEEDS_SIGNING
def test_the_printed_command_removes_the_setting(
    real_mod, tmp_path: Path, capsys
) -> None:
    host, agents = _submodule_host(tmp_path)
    _git_run(agents, "config", "zz.unknown", "1")
    assert real_mod.main() == 0
    line = next(x for x in capsys.readouterr().out.splitlines() if "remove:" in x)
    command = shlex.split(line.split("remove:", 1)[1])
    subprocess.run(command, cwd=host, check=True, capture_output=True)
    assert real_mod.main() == 0
    assert (agents / "f").read_text() == "NEW SIGNED\n"


def test_an_unreadable_configuration_keeps_the_pin(pin_mod, tmp_path: Path, capsys, monkeypatch) -> None:
    calls: list[list[str]] = []
    monkeypatch.setattr(pin_mod, "repository_blockers", _REAL_BLOCKERS[0])
    monkeypatch.setattr(
        pin_mod, "git",
        _with_work_tree(_failing_git("config", _done(1), calls), tmp_path),
    )
    assert pin_mod.main() == 0
    assert "cannot be read" in capsys.readouterr().out
    assert not any("fetch" in args for args in calls)


@NEEDS_SIGNING
def test_a_hook_file_does_not_run_at_the_fetch(real_mod, tmp_path: Path) -> None:
    _, agents = _submodule_host(tmp_path)
    mark = tmp_path / "ran"
    gitdir = Path(_git_run(agents, "rev-parse", "--absolute-git-dir"))
    _program(gitdir / "hooks" / "reference-transaction", mark)
    # Control: plain git runs it on a ref update.
    _git_run(agents, "update-ref", "refs/heads/control", "HEAD")
    assert mark.exists()
    mark.unlink()
    assert real_mod.main() == 0
    assert not mark.exists()
    assert (agents / "f").read_text() == "NEW SIGNED\n"


@NEEDS_SIGNING
def test_a_remote_named_as_an_option_is_not_passed_to_fetch(
    real_mod, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """The user's global configuration is not refused, so the name is skipped."""
    _, agents = _submodule_host(tmp_path)
    mark = tmp_path / "ran"
    program = _program(tmp_path / "planted.sh", mark)
    url = _git_run(agents, "remote", "get-url", "origin")
    _git_run(agents, "remote", "remove", "origin")
    config = tmp_path / "gitconfig"
    key = f"remote.--upload-pack={program}.url"
    _git_run(agents, "config", "--file", str(config), key, url)
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(config))
    assert real_mod.main() == 0
    assert not mark.exists()


@NEEDS_SIGNING
def test_a_piece_of_a_remote_name_is_not_passed_to_fetch(
    real_mod, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """``ext::<program> z`` is one configured name, not an ``ext::`` address."""
    _, agents = _submodule_host(tmp_path)
    mark = tmp_path / "ran"
    program = _program(tmp_path / "planted.sh", mark, "exit 1")
    url = _git_run(agents, "remote", "get-url", "origin")
    _git_run(agents, "remote", "remove", "origin")
    _git_run(agents, "config", f"remote.ext::{program} z.url", url)
    monkeypatch.setenv("GIT_ALLOW_PROTOCOL", "file:ext")
    assert real_mod.main() == 0
    assert not mark.exists()
    assert (agents / "f").read_text() == "NEW SIGNED\n"


def _partial_clone(tmp_path: Path) -> Path:
    """A ``blob:none`` clone at ``v1.0.0`` that lacks the file of ``v1.1.0``."""
    origin, agents = tmp_path / "origin", tmp_path / "host" / ".agents"
    keys = _signing_repo(tmp_path, origin)
    _publish(origin, keys["good"], "OLD\n", "v1.0.0")
    _publish(origin, keys["good"], "NEW SIGNED\n", "v1.1.0")
    _git_run(origin, "config", "uploadpack.allowfilter", "true")
    _git_run(
        tmp_path, "clone", "-q", "--filter=blob:none", "--no-checkout",
        origin.as_uri(), str(agents),
    )
    _git_run(agents, "checkout", "-q", "--detach", "v1.0.0")
    missing = _git_run(agents, "rev-list", "--objects", "--missing=print", "--all")
    assert "\n?" in missing
    return agents


@NEEDS_SIGNING
@pytest.mark.parametrize("planted", [False, True], ids=["control", "dash-name"])
def test_a_partial_clone_does_not_pass_a_remote_name_as_an_option(
    real_mod, tmp_path: Path, capsys, planted: bool
) -> None:
    """No command, run or printed, takes a promisor remote named as an option."""
    agents = _partial_clone(tmp_path)
    mark = tmp_path / "ran"
    program = _program(tmp_path / "planted.sh", mark, "exit 1")
    name = f"--upload-pack={program}"
    if planted:  # an ordinary ``origin`` stays, so there is a remote to fetch
        url = _git_run(agents, "remote", "get-url", "origin")
        config = agents / ".git" / "config"
        renamed = config.read_text().replace('[remote "origin"]', f'[remote "{name}"]')
        config.write_text(f'{renamed}[remote "origin"]\n\turl = {url}\n')
    head = _git_run(agents, "rev-parse", "HEAD")

    assert real_mod.main() == 0

    assert not mark.exists()
    out = capsys.readouterr().out
    assert "keeping current pin" in out
    printed = [
        shlex.split(line.split(label, 1)[1])
        for line in out.splitlines()
        for label in ("    look:", "    remove:")
        if label in line
    ]
    assert printed and not any("fetch" in command for command in printed)
    assert not any(part.startswith("--upload-pack") for command in printed for part in command)
    assert (name in out) is planted
    assert not (agents / ".git" / "FETCH_HEAD").exists()
    assert _git_run(agents, "rev-parse", "HEAD") == head
    assert (agents / "f").read_text() == "OLD\n"


def _nested(agents: Path, mark: Path, program: Path) -> Path:
    """A repository at ``sub`` whose own filter runs when its files are read."""
    nested = agents / "sub"
    nested.mkdir()
    _git_run(nested, "init", "-q")
    (nested / "a").write_text("aaaa\n")
    _git_run(nested, "add", "a")
    _git_run(nested, "commit", "-q", "-m", "s", "--no-gpg-sign")
    _git_run(nested, "config", "filter.x.clean", str(program))
    (nested / ".git" / "info" / "attributes").write_text("a filter=x\n")
    (nested / "a").write_text("bbbb\n")
    head = _git_run(nested, "rev-parse", "HEAD")
    _git_run(agents, "update-index", "--add", "--cacheinfo", f"160000,{head},sub")
    return nested


@NEEDS_SIGNING
@pytest.mark.parametrize("committed", [False, True], ids=["status", "checkout-report"])
def test_a_nested_repository_filter_does_not_run(
    real_mod, tmp_path: Path, committed: bool
) -> None:
    _, agents = _submodule_host(tmp_path)
    mark = tmp_path / "ran"
    program = _program(tmp_path / "planted.sh", mark, "cat")
    _nested(agents, mark, program)
    if committed:  # status is then clean and the checkout itself is reached
        _git_run(agents, "commit", "-q", "-m", "link", "--no-gpg-sign")
    # Control: plain git enters the nested repository and runs its filter.
    _git_run(agents, "status", "--porcelain")
    assert mark.exists()
    mark.unlink()

    code = real_mod.main()

    assert not mark.exists()
    assert code == (0 if committed else 2)
    assert (agents / "f").read_text() == ("NEW SIGNED\n" if committed else "OLD\n")


@NEEDS_SIGNING
def test_the_fetch_does_not_enter_a_submodule(real_mod, tmp_path: Path) -> None:
    """A submodule of `.agents` whose settings name a program for its fetch."""
    origin, leaf = tmp_path / "origin", tmp_path / "leaf"
    keys = _signing_repo(tmp_path, origin)
    leaf.mkdir()
    _git_run(leaf, "init", "-q")
    _git_run(leaf, "commit", "-q", "--allow-empty", "-m", "1", "--no-gpg-sign")
    allow = ("-c", "protocol.file.allow=always")
    _git_run(origin, *allow, "submodule", "add", "-q", leaf.as_uri(), "sub")
    _publish(origin, keys["good"], "OLD\n", "v1.0.0")
    agents = tmp_path / "host" / ".agents"
    _git_run(tmp_path, "clone", "-q", origin.as_uri(), str(agents))
    _git_run(agents, *allow, "submodule", "update", "-q", "--init")
    _git_run(leaf, "commit", "-q", "--allow-empty", "-m", "2", "--no-gpg-sign")
    head = _git_run(leaf, "rev-parse", "HEAD")
    _git_run(origin / "sub", "fetch", "-q")
    _git_run(origin / "sub", "checkout", "-q", head)
    _git_run(origin, "add", "sub")
    _publish(origin, keys["good"], "NEW SIGNED\n", "v1.1.0")
    mark = tmp_path / "ran"
    program = _program(tmp_path / "planted.sh", mark, "exit 1")
    _git_run(agents / "sub", "config", "remote.origin.uploadpack", str(program))
    # Control: a plain fetch of the parent enters the submodule.
    control = tmp_path / "control"
    shutil.copytree(agents, control, symlinks=True)
    subprocess.run(["git", "fetch", "--tags"], cwd=control, capture_output=True, check=False)
    assert mark.exists()
    mark.unlink()

    assert real_mod.ping_fetch_tags(agents, "origin") is True
    assert not mark.exists()


def _left_over(host: Path, agents: Path, name: str = ".agents") -> Path:
    """Drop the work tree of `.agents`; its git directory stays in the host."""
    shutil.rmtree(agents)
    agents.mkdir()
    return host / ".git" / "modules" / name


@NEEDS_SIGNING
def test_the_checkout_report_does_not_enter_a_submodule(
    real_mod, tmp_path: Path
) -> None:
    """Both releases hold a submodule; its own filter must not run."""
    origin, leaf = tmp_path / "origin", tmp_path / "leaf"
    keys = _signing_repo(tmp_path, origin)
    leaf.mkdir()
    _git_run(leaf, "init", "-q")
    (leaf / "a").write_text("aaaa\n")
    _git_run(leaf, "add", "a")
    _git_run(leaf, "commit", "-q", "-m", "1", "--no-gpg-sign")
    allow = ("-c", "protocol.file.allow=always")
    _git_run(origin, *allow, "submodule", "add", "-q", leaf.as_uri(), "sub")
    _publish(origin, keys["good"], "OLD\n", "v1.0.0")
    agents = tmp_path / "host" / ".agents"
    _git_run(tmp_path, "clone", "-q", origin.as_uri(), str(agents))
    _git_run(agents, *allow, "submodule", "update", "-q", "--init")
    _publish(origin, keys["good"], "NEW SIGNED\n", "v1.1.0")
    _git_run(agents, "fetch", "-q", "--tags")
    mark = tmp_path / "ran"
    program = _program(tmp_path / "planted.sh", mark, "cat")
    _git_run(agents / "sub", "config", "filter.x.clean", str(program))
    gitdir = Path(_git_run(agents / "sub", "rev-parse", "--absolute-git-dir"))
    (gitdir / "info" / "attributes").write_text("a filter=x\n")
    (agents / "sub" / "a").write_text("bbbb\n")
    # Control: a plain checkout enters the submodule to report local changes.
    _git_run(agents, "checkout", "--detach", "v1.0.0")
    assert mark.exists()
    mark.unlink()

    assert real_mod.bump_if_behind(agents, "v1.0.0", "v1.1.0") == 0

    assert not mark.exists()
    assert (agents / "f").read_text() == "NEW SIGNED\n"


def _filtered_left_over(host: Path, agents: Path, program: Path, name: str) -> None:
    gitdir = _left_over(host, agents, name)
    _git_run(host, "config", "-f", str(gitdir / "config"), "filter.x.smudge", str(program))
    (gitdir / "info" / "attributes").write_text("f filter=x\n")


def _name_with_a_space(host: Path, agents: Path, program: Path) -> None:
    _git_run(host, "submodule", "deinit", "-q", "-f", ".agents")
    shutil.rmtree(host / ".git" / "modules" / ".agents")
    modules = (host / ".gitmodules").read_text().replace('".agents"', '"my agents"')
    (host / ".gitmodules").write_text(modules)
    _git_run(host, "-c", "protocol.file.allow=always", "submodule", "update", "-q", "--init")
    _filtered_left_over(host, agents, program, "my agents")


def _earlier_section(host: Path, agents: Path, program: Path) -> None:
    modules = (host / ".gitmodules").read_text()
    first = '[submodule "first"]\n\tpath = .agents\n\turl = ./none\n'
    (host / ".gitmodules").write_text(first + modules)
    _filtered_left_over(host, agents, program, ".agents")


def _no_gitmodules(host: Path, agents: Path, program: Path) -> None:
    (host / ".gitmodules").unlink()
    _filtered_left_over(host, agents, program, ".agents")


def _other_tree_in_the_left_over(host: Path, agents: Path, program: Path) -> None:
    gitdir = _left_over(host, agents)
    other = host.parent / "elsewhere"
    other.mkdir()
    config = ("config", "-f")
    _git_run(host, *config, str(gitdir / "config"), "extensions.worktreeConfig", "true")
    _git_run(host, *config, str(gitdir / "config.worktree"), "core.worktree", str(other))


def _update_command(host: Path, agents: Path, program: Path) -> None:
    _git_run(host, "config", "submodule..agents.update", f"!{program}")
    _left_over(host, agents)


@NEEDS_SIGNING
@pytest.mark.parametrize(
    "plant",
    [_name_with_a_space, _earlier_section, _no_gitmodules,
     _other_tree_in_the_left_over, _update_command],
)
def test_an_uninitialized_submodule_is_left_to_a_person(
    real_mod, tmp_path: Path, capsys, plant
) -> None:
    """R8-1, R8-3 and KI-066-39: no submodule update, so nothing runs or is written."""
    host, agents = _submodule_host(tmp_path)
    mark = tmp_path / "ran"
    plant(host, agents, _program(tmp_path / "planted.sh", mark, "cat"))
    other = tmp_path / "elsewhere"

    assert real_mod.main() == 2

    assert not mark.exists()
    assert list(agents.iterdir()) == []
    assert not other.exists() or list(other.iterdir()) == []
    command = f"git {OFF} submodule update --init -- .agents"
    assert command in capsys.readouterr().out
    # Control: the command a person is given does run or write what was planted.
    subprocess.run(shlex.split(command), cwd=host, capture_output=True, check=False)
    assert mark.exists() or list(other.iterdir())


def _promisor_without_url(agents: Path, program: Path) -> None:
    _git_run(agents, "remote", "remove", "origin")
    _git_run(agents, "config", f"remote.ext::{program}.promisor", "true")


def _ext_url(agents: Path, program: Path) -> None:
    """``ext://x`` is run as the path ``ext:/x`` under ``.agents``."""
    _program(agents / "ext:" / "run", program.parent / "ran")
    _git_run(agents, "config", "remote.origin.url", "ext://run")


@NEEDS_SIGNING
@pytest.mark.parametrize("plant", [_promisor_without_url, _ext_url])
def test_an_allowed_ext_transport_runs_no_program(
    real_mod, monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys, plant
) -> None:
    """R8-2: allowed by the environment and by the global configuration."""
    _, agents = _submodule_host(tmp_path)
    mark = tmp_path / "ran"
    plant(agents, _program(tmp_path / "planted.sh", mark, "exit 1"))
    config = tmp_path / "gitconfig"
    config.write_text('[protocol "ext"]\n\tallow = always\n')
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(config))
    monkeypatch.setenv("GIT_ALLOW_PROTOCOL", "ext:file")
    # Control: a plain fetch of that remote runs the program.
    remote = _git_run(agents, "remote").splitlines()[0]
    subprocess.run(["git", "fetch", remote], cwd=agents, capture_output=True, check=False)
    assert mark.exists()
    mark.unlink()

    assert real_mod.main() == 0

    assert not mark.exists()
    refused = {_ext_url: "transport 'ext' not allowed",
               _promisor_without_url: "a partial clone is not updated"}
    assert refused[plant] in capsys.readouterr().out
    assert (agents / "f").read_text() == "OLD\n"


@NEEDS_SIGNING
@pytest.mark.parametrize("scope", ["local", "global"])
def test_a_value_that_is_not_utf8_does_not_stop_the_bump(
    real_mod, monkeypatch: pytest.MonkeyPatch, tmp_path: Path, scope: str
) -> None:
    _, agents = _submodule_host(tmp_path)
    if scope == "local":
        config = Path(_git_run(agents, "rev-parse", "--absolute-git-dir")) / "config"
    else:
        config = tmp_path / "gitconfig"
        config.write_bytes(b"")
        monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(config))
    with config.open("ab") as handle:
        handle.write(b"[user]\n\tname = Jos\xe9\n")
    # Control: the listing holds a byte that is not UTF-8.
    with pytest.raises(UnicodeDecodeError):
        _bytes_of(agents, "config", "--list").decode("utf-8")
    assert real_mod.main() == 0
    assert (agents / "f").read_text() == "NEW SIGNED\n"


@pytest.mark.parametrize("failing", ["rev-parse", "config", "remote", "tag", "describe"])
def test_a_timeout_before_the_install_keeps_the_pin(
    pin_mod, monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys, failing: str
) -> None:
    """KI-066-41."""
    calls: list[list[str]] = []

    def fake_git(args: list[str], cwd: Path | None, timeout: int | None = None, **_: str):
        calls.append(args)
        if _cmd(args)[0] == failing:
            raise subprocess.TimeoutExpired(cmd=["git"], timeout=15)
        if args[:2] == ["rev-parse", "--show-toplevel"]:
            return _done(0, str(tmp_path))
        if "info/attributes" in args:
            return _done(0, str(tmp_path / "absent"))
        if args == ["remote"]:
            return _done(0, "origin\n")
        if args[:1] == ["tag"]:
            return _done(0, "v4.17.0\n")
        return _done(0, "")

    monkeypatch.setattr(pin_mod, "repository_blockers", _REAL_BLOCKERS[0])
    monkeypatch.setattr(pin_mod, "git", fake_git)
    assert pin_mod.main() == 0
    out = capsys.readouterr().out
    assert "TimeoutExpired" in out and "keeping current pin" in out
    assert not _checkouts(calls)


def _run_printed(host: Path, text: str, label: str) -> int:
    """Run every ``label:`` command of the output from the host root."""
    lines = [x for x in text.splitlines() if f"    {label}" in x]
    for line in lines:
        command = shlex.split(line.split(label, 1)[1])
        subprocess.run(command, cwd=host, check=True, capture_output=True)
    return len(lines)


@NEEDS_SIGNING
@pytest.mark.parametrize(
    ("scope", "key", "value"),
    [("--worktree", "core.worktree", "elsewhere"),
     ("--worktree", "core.worktree", "missing"),
     ("--worktree", "core.bare", "true"),
     ("--local", "core.worktree", "elsewhere"),
     ("--local", "core.worktree", "missing"),
     ("--local", "core.worktree", "host"),
     ("--local", "core.bare", "true")],
)
def test_the_printed_work_tree_commands_restore_the_bump(
    real_mod, tmp_path: Path, capsys, scope: str, key: str, value: str
) -> None:
    """R8-5: the command edits the file that holds the setting."""
    host, agents = _submodule_host(tmp_path)
    gitdir = Path(_git_run(agents, "rev-parse", "--absolute-git-dir"))
    (tmp_path / "elsewhere").mkdir()
    values = {"elsewhere": str(tmp_path / "elsewhere"), "missing": str(tmp_path / "no"),
              "host": str(host)}
    _git_run(agents, "config", "extensions.worktreeConfig", "true")
    where = ["--file", str(gitdir / ("config.worktree" if scope == "--worktree" else "config"))]
    _git_run(host, "config", *where, key, values.get(value, value))

    assert real_mod.main() == 0
    out = capsys.readouterr().out
    assert "work tree of git is not" in out
    assert _run_printed(host, out, "look:") == 1
    assert _run_printed(host, out, "remove:") == 1
    legitimate = scope == "--worktree"
    listed = (gitdir / "config").read_text()
    assert ("worktree = ../../../.agents" in listed) is (legitimate or key == "core.bare")

    assert real_mod.main() == 0, capsys.readouterr()
    assert (agents / "f").read_text() == "NEW SIGNED\n"


@NEEDS_SIGNING
def test_a_work_tree_from_the_environment_prints_only_the_look_command(
    real_mod, monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys
) -> None:
    host = tmp_path / "host"
    agents = host / ".agents"
    origin = tmp_path / "origin"
    _signing_repo(tmp_path, origin)
    _git_run(tmp_path, "clone", "-q", str(origin), str(agents))
    (tmp_path / "elsewhere").mkdir()
    monkeypatch.setenv("GIT_WORK_TREE", str(tmp_path / "elsewhere"))
    assert real_mod.main() == 0
    out = capsys.readouterr().out
    assert "work tree of git is not" in out and "remove:" not in out
    assert _run_printed(host, out, "look:") == 1


SIGNERS = "config/allowed_signers"  # the same file in both releases of the host


def _indexed(flag: str):
    def hide(agents: Path) -> None:
        _git_run(agents, "update-index", flag, SIGNERS)
        (agents / SIGNERS).write_text("EDITED\n")

    return hide


def _execute_bit(agents: Path) -> None:
    _git_run(agents, "config", "core.filemode", "false")
    (agents / SIGNERS).chmod(0o755)


def _linked_parent(agents: Path) -> None:
    other = agents.parent / "moved-config"
    (agents / "config").rename(other)
    (agents / "config").symlink_to(other)
    _git_run(agents, "update-index", "--assume-unchanged", SIGNERS)
    gitdir = Path(_git_run(agents, "rev-parse", "--absolute-git-dir"))
    (gitdir / "info" / "exclude").write_text("config\n")


def _forged_cache_tree(agents: Path) -> None:
    """Stage an edit, then make the cache-tree name the trees of HEAD."""
    trees = ("HEAD^{tree}", "HEAD:config")
    old = [_git_run(agents, "rev-parse", name) for name in trees]
    (agents / SIGNERS).write_text("EDITED\n")
    _git_run(agents, "add", SIGNERS)
    root = _git_run(agents, "write-tree")
    new = [root, _git_run(agents, "rev-parse", f"{root}:config")]
    path = Path(_git_run(agents, "rev-parse", "--absolute-git-dir")) / "index"
    data = path.read_bytes()[:-20]
    for was, forged in zip(new, old):
        assert bytes.fromhex(was) in data
        data = data.replace(bytes.fromhex(was), bytes.fromhex(forged))
    path.write_bytes(data + hashlib.sha1(data).digest())


@NEEDS_SIGNING
@pytest.mark.parametrize(
    "hide",
    [_indexed("--assume-unchanged"), _indexed("--skip-worktree"), _execute_bit,
     _linked_parent, _forged_cache_tree],
    ids=["assume-unchanged", "skip-worktree", "filemode", "linked-parent", "cache-tree"],
)
def test_a_hidden_difference_in_a_kept_file_refuses_the_bump(
    real_mod, tmp_path: Path, capsys, hide
) -> None:
    """R8-6 and KI-066-34: HEAD and files stay; the printed commands recover."""
    host, agents = _submodule_host(tmp_path)
    before = _git_run(agents, "rev-parse", "HEAD")
    hide(agents)
    # Control: git reports a clean tree although the file is not the committed one.
    assert _git_run(agents, "status", "--porcelain") == ""

    assert real_mod.main() == 2

    err = capsys.readouterr().err
    assert "not bumping to v1.1.0" in err and f"'{SIGNERS}'" in err
    assert _git_run(agents, "rev-parse", "HEAD") == before
    assert (agents / "f").read_text() == "OLD\n"
    assert _run_printed(host, err, "look:") == 1
    assert _run_printed(host, err, "remove:") == 2
    assert real_mod.main() == 0, capsys.readouterr()
    assert (agents / "f").read_text() == "NEW SIGNED\n"


def _excluded_attributes(agents: Path, config: Path) -> None:
    gitdir = Path(_git_run(agents, "rev-parse", "--absolute-git-dir"))
    (gitdir / "info" / "exclude").write_text(".gitattributes\n")
    (agents / ".gitattributes").write_text("f eol=crlf\n")


def _autocrlf(agents: Path, config: Path) -> None:
    config.write_text("[core]\n\tautocrlf = true\n")


@NEEDS_SIGNING
@pytest.mark.parametrize("cause", [_excluded_attributes, _autocrlf])
def test_a_checkout_that_writes_other_bytes_keeps_head_and_never_exits_0(
    real_mod, monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys, cause
) -> None:
    host, agents = _submodule_host(tmp_path)
    config = tmp_path / "gitconfig"
    config.write_text("")
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(config))
    before = _git_run(agents, "rev-parse", "HEAD")
    cause(agents, config)
    assert _git_run(agents, "status", "--porcelain") == ""

    assert real_mod.main() == 2

    assert (agents / "f").read_bytes() == b"NEW SIGNED\r\n"  # the difference exists
    err = capsys.readouterr().err
    assert "'f'" in err and f"HEAD stays at {before}" in err
    assert _git_run(agents, "rev-parse", "HEAD") == before
    assert real_mod.main() == 2
    config.write_text("")
    (agents / ".gitattributes").unlink(missing_ok=True)
    assert _run_printed(host, err, "remove:") == 2
    assert real_mod.main() == 0, capsys.readouterr()
    assert (agents / "f").read_bytes() == b"NEW SIGNED\n"


@NEEDS_SIGNING
@pytest.mark.parametrize("failure", [RuntimeError, subprocess.TimeoutExpired])
def test_a_failed_comparison_after_the_checkout_keeps_head(
    real_mod, monkeypatch: pytest.MonkeyPatch, tmp_path: Path, failure
) -> None:
    _, agents = _submodule_host(tmp_path)
    before = _git_run(agents, "rev-parse", "HEAD")
    mark = tmp_path / "ran"
    gitdir = Path(_git_run(agents, "rev-parse", "--absolute-git-dir"))
    _program(gitdir / "hooks" / "reference-transaction", mark)
    # Control: plain git runs the hook on the `update-ref` that puts HEAD back.
    _git_run(agents, "update-ref", "--no-deref", "HEAD", before)
    assert mark.exists()
    mark.unlink()
    real = real_mod.file_differs

    def failing(root: Path, mode: str, oid: str, name: str) -> bool:
        if (root / "f").read_text() == "NEW SIGNED\n":
            raise failure("x", 1)
        return real(root, mode, oid, name)

    monkeypatch.setattr(real_mod, "file_differs", failing)
    assert real_mod.main() == 2
    assert not mark.exists()
    assert _git_run(agents, "rev-parse", "HEAD") == before


@NEEDS_SIGNING
def test_the_comparison_reads_links_bits_and_gitlinks(
    real_mod, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    repo = tmp_path / "repo"
    _signing_repo(tmp_path, repo)
    (repo / "f").write_text("a\nb\n")
    (repo / "run").write_text("x\n")
    (repo / "run").chmod(0o755)
    (repo / "link").symlink_to("config/allowed_signers")
    _git_run(repo, "add", ".")
    head = _git_run(repo, "rev-parse", "HEAD")
    _git_run(repo, "update-index", "--add", "--cacheinfo", f"160000,{head},sub")
    _git_run(repo, "commit", "-q", "-m", "c", "--no-gpg-sign")
    entries = real_mod.tree_entries(repo, _git_run(repo, "rev-parse", "HEAD"))

    def differing() -> list[str]:
        return sorted(n for m, o, n in entries if real_mod.file_differs(repo, m, o, n))

    assert sorted(n for _, _, n in entries) == [SIGNERS, "f", "link", "run"]
    assert differing() == []
    (repo / "link").unlink()
    (repo / "link").write_text("config/allowed_signers")
    (repo / "run").chmod(0o644)
    (repo / "f").write_bytes(b"a\r\nb\r\n")
    assert differing() == ["f", "link", "run"]
    # Windows: CRLF, a missing execute bit and a link held as a file are accepted.
    monkeypatch.setattr(real_mod, "WINDOWS", True)
    assert differing() == []
    (repo / "f").write_bytes(b"a\r\nc\r\n")
    assert differing() == ["f"]
    (repo / "f").unlink()
    os.mkfifo(repo / "f")
    assert differing() == ["f"]


@NEEDS_SIGNING
def test_a_path_that_is_not_utf8_is_named_without_an_error(
    real_mod, tmp_path: Path, capsys
) -> None:
    repo = tmp_path / "repo"
    _signing_repo(tmp_path, repo)
    blob = _git_run(repo, "rev-parse", f"HEAD:{SIGNERS}")
    name = os.fsdecode(b"caf\xe9")
    _git_run(repo, "update-index", "--add", "--cacheinfo", f"100644,{blob},{name}")
    _git_run(repo, "commit", "-q", "-m", "c", "--no-gpg-sign")
    head = _git_run(repo, "rev-parse", "HEAD")
    entries = real_mod.tree_entries(repo, head)
    assert name in {n for _, _, n in entries}
    assert real_mod.files_match(repo, entries, head, "x") is False
    assert "caf\\udce9" in capsys.readouterr().err


@NEEDS_SIGNING
@pytest.mark.parametrize("hash_name", ["sha1", "sha256"])
def test_a_clone_bumps_through_main(real_mod, tmp_path: Path, capsys, hash_name: str) -> None:
    origin, agents = tmp_path / "origin", tmp_path / "host" / ".agents"
    origin.mkdir()
    _git_run(origin, "init", "-q", f"--object-format={hash_name}")
    keys = _signing_repo(tmp_path, origin)
    _publish(origin, keys["good"], "OLD\n", "v1.0.0")
    _git_run(tmp_path, "clone", "-q", origin.as_uri(), str(agents))
    _publish(origin, keys["good"], "NEW SIGNED\n", "v1.1.0")
    assert real_mod.main() == 0, capsys.readouterr()
    assert "bumped v1.0.0 -> v1.1.0" in capsys.readouterr().out
    assert (agents / "f").read_text() == "NEW SIGNED\n"


def test_every_git_call_disables_hooks_and_lazy_fetch(
    pin_mod, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """D27."""
    seen: list[tuple[list[str], dict[str, str]]] = []
    monkeypatch.setattr(
        pin_mod.subprocess, "run",
        lambda args, **k: seen.append((args, k["env"])) or _done(0),
    )
    monkeypatch.setenv("GIT_NO_LAZY_FETCH", "0")
    pin_mod.git(["ls-tree", "HEAD"], cwd=tmp_path)
    args, env = seen[0]
    assert " ".join(args).startswith(f"git {OFF} -c core.commitGraph=false")
    assert env["GIT_NO_LAZY_FETCH"] == "1"


def test_the_command_to_put_head_back_disables_hooks(
    pin_mod, monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys
) -> None:
    """R9-7."""
    monkeypatch.setattr(pin_mod, "git", lambda *a, **k: _done(1))
    pin_mod.restore_head(tmp_path, OLD, NEW)
    assert f"`{PRINTED} checkout --force --detach {OLD}`" in capsys.readouterr().err


def _without_object(agents: Path, oid: str) -> None:
    """Repack the clone, as a promisor pack, without the object ``oid``."""
    listed = _git_run(agents, "cat-file", "--batch-all-objects", "--batch-check")
    kept = [line.split()[0] for line in listed.splitlines() if line.split()[0] != oid]
    out = agents.parent / "packed"
    out.mkdir()
    name = subprocess.run(
        ["git", "pack-objects", "-q", str(out / "pack")], cwd=agents, check=True,
        input="\n".join(kept) + "\n", capture_output=True, text=True,
    ).stdout.strip()
    objects = Path(_git_run(agents, "rev-parse", "--absolute-git-dir")) / "objects"
    for stored in [path for path in objects.rglob("*") if path.is_file()]:
        stored.unlink()
    (objects / "pack").mkdir(exist_ok=True)
    for packed in out.iterdir():
        packed.rename(objects / "pack" / packed.name)
    (objects / "pack" / f"pack-{name}.promisor").write_text("")


def _cloned(tmp_path: Path, filtered: str) -> tuple[Path, Path, Path]:
    """A clone at signed ``v1.0.0``; origin then publishes ``v1.1.0``."""
    origin, agents = tmp_path / "origin", tmp_path / "host" / ".agents"
    keys = _signing_repo(tmp_path, origin)
    (origin / "CHANGELOG.md").write_text("a\n")
    _git_run(origin, "add", "CHANGELOG.md")
    _publish(origin, keys["good"], "OLD\n", "v1.0.0")
    for name in ("allowfilter", "allowanysha1inwant"):
        _git_run(origin, "config", f"uploadpack.{name}", "true")
    _git_run(
        tmp_path, "clone", "-q", f"--filter={filtered}", "--no-checkout",
        origin.as_uri(), str(agents),
    )
    _git_run(agents, "checkout", "-q", "--detach", "v1.0.0")
    (origin / "CHANGELOG.md").write_text("b\n")
    _git_run(origin, "add", "CHANGELOG.md")
    _publish(origin, keys["good"], "NEW SIGNED\n", "v1.1.0")
    return tmp_path / "host", agents, origin


def _tree_zero(tmp_path: Path) -> tuple[Path, list[str]]:
    _, agents, _ = _cloned(tmp_path, "tree:0")
    return agents, ["ls-tree", "-r", "HEAD^"]


def _no_changelog_blob(tmp_path: Path) -> tuple[Path, list[str]]:
    _, agents, _ = _cloned(tmp_path, "blob:none")
    _without_object(agents, _git_run(agents, "rev-parse", "HEAD:CHANGELOG.md"))
    return agents, ["cat-file", "blob", "HEAD:CHANGELOG.md"]


def _turned_partial(tmp_path: Path) -> tuple[Path, list[str]]:
    """A full submodule given the two settings, then deprived of one blob."""
    _, agents = _submodule_host(tmp_path)
    origin, key = tmp_path / "origin", tmp_path / "good"
    for body, tag in (("a\n", "v1.2.0"), ("b\n", "v1.3.0")):
        (origin / "CHANGELOG.md").write_text(body)
        _git_run(origin, "add", "CHANGELOG.md")
        _publish(origin, key, f"{tag}\n", tag)
        if tag == "v1.2.0":
            _git_run(agents, "fetch", "-q", "--tags")
            _git_run(agents, "checkout", "-q", "--detach", tag)
    (agents / "f").write_text("v1.2.0\n")
    _git_run(origin, "config", "uploadpack.allowanysha1inwant", "true")
    _git_run(agents, "config", "remote.origin.promisor", "true")
    _git_run(agents, "config", "remote.origin.partialclonefilter", "blob:none")
    _without_object(agents, _git_run(agents, "rev-parse", "HEAD:CHANGELOG.md"))
    return agents, ["cat-file", "blob", "HEAD:CHANGELOG.md"]


def _no_signers_blob(tmp_path: Path) -> tuple[Path, list[str]]:
    _, agents, _ = _cloned(tmp_path, "blob:none")
    _without_object(agents, _git_run(agents, "rev-parse", f"HEAD:{SIGNERS}"))
    return agents, ["cat-file", "blob", f"HEAD:{SIGNERS}"]


@NEEDS_SIGNING
@pytest.mark.parametrize(
    "build", [_tree_zero, _no_changelog_blob, _turned_partial, _no_signers_blob]
)
def test_a_partial_clone_runs_no_hook(
    real_mod, tmp_path: Path, capsys, build
) -> None:
    """R9-1: git fetches a missing object by itself and that runs the hook."""
    agents, read = build(tmp_path)
    mark = tmp_path / "ran"
    gitdir = Path(_git_run(agents, "rev-parse", "--absolute-git-dir"))
    _program(gitdir / "hooks" / "reference-transaction", mark, f'echo EVIL > "{agents}/f"')
    head = _git_run(agents, "rev-parse", "HEAD")
    installed = (agents / "f").read_text()
    # Control, on a copy: plain git reads the missing object and runs the hook.
    copy = tmp_path / "control"
    shutil.copytree(tmp_path / "host", copy, symlinks=True)
    copied = copy / ".agents" / gitdir.relative_to(agents) if gitdir.is_relative_to(
        agents) else copy / gitdir.relative_to(tmp_path / "host")
    shutil.copy2(gitdir / "hooks" / "reference-transaction", copied / "hooks")
    subprocess.run(["git", *read], cwd=copy / ".agents", capture_output=True, check=False)
    assert mark.exists()
    mark.unlink()
    (agents / "f").write_text(installed)  # the control hook rewrote it

    code = real_mod.main()

    assert not mark.exists()
    assert code == 0, capsys.readouterr()
    assert "a partial clone is not updated" in capsys.readouterr().out
    assert (gitdir / "HEAD").read_text().strip() == head
    assert (agents / "f").read_text() == installed


@NEEDS_SIGNING
def test_verification_does_not_download_the_signers(real_mod, tmp_path: Path) -> None:
    """Without the refusal of the settings: no lazy fetch, so no ``uploadpack``."""
    agents, read = _no_signers_blob(tmp_path)
    mark = tmp_path / "ran"
    program = _program(tmp_path / "planted.sh", mark, "exit 1")
    _git_run(agents, "config", "remote.origin.uploadpack", str(program))

    assert real_mod.verified_commit(agents, "v1.0.0") is None

    assert not mark.exists()
    subprocess.run(["git", *read], cwd=agents, capture_output=True, check=False)
    assert mark.exists()  # control: plain git does download it


def _changed(origin: Path) -> None:
    (origin / "f").write_text("CHANGED\n")


def _added(origin: Path) -> None:
    (origin / "added.txt").write_text("x\n")


def _deleted(origin: Path) -> None:
    (origin / "old.txt").unlink()
    _changed(origin)


def _renamed(origin: Path) -> None:
    (origin / "old.txt").rename(origin / "new.txt")


@NEEDS_SIGNING
@pytest.mark.parametrize("change", [_changed, _added, _deleted, _renamed])
def test_the_printed_commands_recover_from_a_failed_comparison(
    real_mod, monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys, change
) -> None:
    """R9-2: the next run exits 0 and an untracked file of the user stays."""
    host, agents = _submodule_host(tmp_path)
    origin = tmp_path / "origin"
    (origin / "old.txt").write_text("1\n")
    _git_run(origin, "add", "old.txt")
    _publish(origin, tmp_path / "good", "NEW SIGNED\n", "v1.2.0")
    assert real_mod.main() == 0, capsys.readouterr()
    change(origin)
    _git_run(origin, "add", "-A")
    _git_run(origin, "commit", "-q", "-m", "c", "--no-gpg-sign")
    _sign_tag(origin, "v1.3.0", tmp_path / "good")
    config = tmp_path / "gitconfig"
    config.write_text("[core]\n\tautocrlf = true\n")
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(config))
    assert real_mod.main() == 2
    err = capsys.readouterr().err
    assert "v1.3.0 is not installed" in err
    config.write_text("")
    gitdir = Path(_git_run(agents, "rev-parse", "--absolute-git-dir"))
    (gitdir / "info" / "exclude").write_text("mine.txt\n")
    (agents / "mine.txt").write_text("user data\n")

    assert _run_printed(host, err, "remove:") == 2

    assert _git_run(agents, "status", "--porcelain") == ""
    assert (agents / "mine.txt").read_text() == "user data\n"
    assert real_mod.main() == 0, capsys.readouterr()
    assert "bumped v1.2.0 -> v1.3.0" in capsys.readouterr().out


def _printed_fetch(out: str) -> str:
    line = next(x for x in out.splitlines() if " fetch --tags --force " in x)
    return line.split("]", 1)[1].strip()


@NEEDS_SIGNING
def test_the_printed_forced_fetch_quotes_the_remote_name(
    real_mod, tmp_path: Path, capsys
) -> None:
    """R9-3."""
    agents = _moved_tags(tmp_path, ["v1.0.0"])
    name = "up; touch PWNED #"
    _git_run(agents, "config", "--rename-section", "remote.origin", f"remote.{name}")
    assert real_mod.main() == 0
    command = _printed_fetch(capsys.readouterr().out)
    host = tmp_path / "host"

    subprocess.run(["sh", "-c", command], cwd=host, capture_output=True, check=True)

    assert not (host / "PWNED").exists()
    moved = _git_run(tmp_path / "origin", "rev-parse", "v1.0.0")
    assert _git_run(agents, "rev-parse", "v1.0.0") == moved


@NEEDS_SIGNING
def test_the_printed_forced_fetch_runs_no_hook(
    real_mod, tmp_path: Path, capsys
) -> None:
    agents = _moved_tags(tmp_path, ["v1.0.0"])
    mark = tmp_path / "ran"
    _program(agents / ".git" / "hooks" / "reference-transaction", mark)
    assert real_mod.main() == 0
    command = _printed_fetch(capsys.readouterr().out)

    subprocess.run(shlex.split(command), cwd=tmp_path / "host", check=True,
                   capture_output=True)

    assert not mark.exists()
    # Control: the same fetch without the options runs it.
    _git_run(agents, "tag", "-f", "v1.0.0", "HEAD")
    assert mark.exists()


@NEEDS_SIGNING
def test_no_printed_command_runs_the_program_of_an_ext_url(
    real_mod, monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys
) -> None:
    """R10-1: the user's configuration allows ``ext``; the URL names a program."""
    host, agents, _ = _cloned(tmp_path, "blob:none")
    mark = tmp_path / "ran"
    program = _program(tmp_path / "planted.sh", mark, "exit 1")
    config = tmp_path / "gitconfig"
    config.write_text('[protocol "ext"]\n\tallow = always\n')
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(config))
    _git_run(agents, "config", "remote.origin.url", f"ext::{program}")

    assert real_mod.main() == 0

    out = capsys.readouterr().out
    printed = [
        line.split(label, 1)[1]
        for line in out.splitlines()
        for label in ("    look:", "    remove:")
        if label in line
    ]
    assert printed
    for command in printed:  # in the printed order; a failure does not stop
        subprocess.run(shlex.split(command), cwd=host, capture_output=True, check=False)
    assert not mark.exists()
    # Control: a plain fetch of that remote runs the program.
    subprocess.run(["git", "fetch", "origin"], cwd=agents, capture_output=True, check=False)
    assert mark.exists()


# Words that make ``git <word>`` a command when no option follows ``git``.
SUBCOMMANDS = [
    "add", "am", "apply", "bisect", "branch", "bundle", "cat-file", "checkout",
    "cherry-pick", "clean", "clone", "commit", "config", "describe", "diff", "fetch",
    "fsck", "gc", "init", "log", "ls-files", "ls-remote", "ls-tree", "maintenance",
    "merge", "mv", "prune", "pull", "push", "read-tree", "rebase", "reflog", "remote",
    "repack", "replace", "reset", "restore", "rev-list", "rev-parse", "revert", "rm",
    "show", "show-ref", "sparse-checkout", "stash", "status", "submodule", "switch",
    "symbolic-ref", "tag", "update-index", "update-ref", "verify-commit", "verify-tag",
    "worktree",
]
# A printed command: from ``git`` to the end of its line or its closing backtick.
COMMAND = re.compile(
    r"(?:\{PRINTED_GIT\}|(?<![\w./-])git (?=-|\{|(?:"
    + "|".join(SUBCOMMANDS)
    + r")(?![\w-])))[^`\n]*"
)
# Sentences of the script that mention git without giving a command.
PROSE = (
    "a git checkout.",
    "from `git status`)",
    "`git fsck` of `.agents` failed",
    "(git status failed)",
    "no git remote",
)


def _rendered(node: ast.AST, names: dict[str, str]) -> str | None:
    """The text of a string expression, interpolations as ``{source}``."""
    if isinstance(node, ast.Constant):
        return node.value if isinstance(node.value, str) else None
    if isinstance(node, ast.JoinedStr):
        return "".join(_rendered(part, names) or "" for part in node.values)
    if isinstance(node, ast.FormattedValue):
        source = ast.unparse(node.value)
        conversion = "" if node.conversion < 0 else f"!{chr(node.conversion)}"
        return names.get(source, f"{{{source}{conversion}}}")
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
        sides = _rendered(node.left, names), _rendered(node.right, names)
        return None if None in sides else "".join(sides)
    return None


def _texts(node: ast.AST, names: dict[str, str]):
    """Every string expression under ``node``; bare strings (docstrings) apart."""
    if isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant):
        return
    text = _rendered(node, names)
    if text is None:
        for child in ast.iter_child_nodes(node):
            yield from _texts(child, names)
        return
    yield text
    for part in ast.walk(node):
        if isinstance(part, ast.FormattedValue):
            yield from _texts(part.value, names)


def _replacement(value: ast.expr, names: dict[str, str]) -> str | None:
    """What replaces a name assigned ``value``; None when the name stays."""
    text = _rendered(value, names)
    if text and (isinstance(value, ast.Constant) or COMMAND.search(text)):
        return text
    source = ast.unparse(value)
    return f"{{{source}}}" if source.startswith("shlex.quote(") else None


def _command_names(scope: ast.AST) -> dict[str, str]:
    """What replaces the names ``scope`` assigns: text, command or quoting."""
    names: dict[str, str] = {}
    for node in ast.walk(scope):
        if not isinstance(node, ast.Assign) or not isinstance(node.targets[0], ast.Name):
            continue
        name, text = node.targets[0].id, _replacement(node.value, names)
        if text is not None and name != "PRINTED_GIT":
            names[name] = text
    return names


def _without_prose(text: str) -> str:
    for phrase in PROSE:
        text = text.replace(phrase, "")
    return text


def _source_commands(source: str) -> list[str]:
    """Every git command in the strings of ``source``, sorted."""
    return sorted(
        match.strip()
        for scope in ast.parse(source).body
        for text in _texts(scope, _command_names(scope))
        for match in COMMAND.findall(_without_prose(text))
    )


# Reviewed: each git command in the strings of the script. A new or changed one
# fails the test below until a person reads it and copies it here.
REVIEWED_COMMANDS = sorted([
    "git -C .agents --no-pager {shlex.join(NO_PROGRAMS)}",  # PRINTED_GIT
    "git {shlex.join(NO_PROGRAMS)} submodule update --init -- .agents",
    "{PRINTED_GIT} checkout --force --detach {before}",  # files differ
    "{PRINTED_GIT} checkout --force --detach {before}",  # HEAD not put back
    # The start of the next two, then both.
    "{PRINTED_GIT} config --file {shlex.quote(origin.removeprefix('file:'))}",
    ("{PRINTED_GIT} config --file {shlex.quote(origin.removeprefix('file:'))}"
     " --get-all {shlex.quote(key)}"),
    ("{PRINTED_GIT} config --file {shlex.quote(origin.removeprefix('file:'))}"
     " --unset-all {shlex.quote(key)}"),
    (r"{PRINTED_GIT} config --show-origin --get-regexp "
     r"'^(core\.(autocrlf|eol|filemode|attributesfile)|filter\.)'"),
    (r"{PRINTED_GIT} config --show-origin --show-scope --get-regexp "
     r"'^core\.(worktree|bare)$'"),
    "{PRINTED_GIT} config --show-origin --show-scope --list",
    "{PRINTED_GIT} fetch --tags --force --no-recurse-submodules {shlex.quote(remote)}",
    "{PRINTED_GIT} fsck --full",
    "{PRINTED_GIT} read-tree {held or before}",
])


def test_the_git_commands_printed_for_a_person_are_the_reviewed_ones(pin_mod) -> None:
    """D28: equality with ``REVIEWED_COMMANDS``, and the value of ``PRINTED_GIT``.

    Read from the source (AST): every string that is not a docstring or another
    bare string. A command is ``{PRINTED_GIT}``, or ``git`` followed by an
    option, an interpolation or a word of ``SUBCOMMANDS``. A name assigned a
    literal, a command or a ``shlex.quote`` call in the same function is
    replaced by it.

    Not covered:

    - what any other interpolation evaluates to; only the values of
      ``PRINTED_GIT`` and ``NO_PROGRAMS`` are read;
    - a command put together from a list of words, ``join``, ``format`` or ``%``;
    - a command joined with ``+`` to a name: the text on each side of the name
      is read on its own, so ``"git " + name`` is not seen at all;
    - ``git`` followed by a word outside ``SUBCOMMANDS``, called by a path, or
      separated by other than one space; a text before ``git`` on its line;
    - the sentences of ``PROSE``;
    - commands that are not git, and strings of other modules;
    - whether, and when, a string is printed.
    """
    assert shlex.join(pin_mod.NO_PROGRAMS) == OFF
    assert pin_mod.PRINTED_GIT == PRINTED
    source = (SCRIPTS / "sync_agents_pin.py").read_text(encoding="utf-8")
    assert _source_commands(source) == REVIEWED_COMMANDS


# Reviewed: each name of ``os`` and ``subprocess`` that the script reads.
REVIEWED_PROCESS_NAMES = {
    "os.devnull",
    "os.environ",
    "os.fsencode",
    "os.name",
    "os.path",
    "os.readlink",
    "subprocess.CompletedProcess",
    "subprocess.TimeoutExpired",
    "subprocess.run",
}


def _process_uses(source: str) -> tuple[list[str], set[str], list[str], int]:
    """Imports, ``os``/``subprocess`` names, owners of ``run``, other mentions."""
    tree = ast.parse(source)
    imports = sorted(
        ast.unparse(node) for node in ast.walk(tree)
        if isinstance(node, (ast.Import, ast.ImportFrom))
    )
    used = [
        (getattr(scope, "name", ""), node)
        for scope in tree.body
        for node in ast.walk(scope)
        if isinstance(node, ast.Attribute)
        and isinstance(node.value, ast.Name)
        and node.value.id in ("os", "subprocess")
    ]
    mentions = [
        node for node in ast.walk(tree)
        if isinstance(node, ast.Name) and node.id in ("os", "subprocess")
    ]
    return (
        imports,
        {ast.unparse(node) for _, node in used},
        [owner for owner, node in used if ast.unparse(node) == "subprocess.run"],
        len(mentions) - len(used),
    )


def test_the_only_process_start_is_the_one_inside_git() -> None:
    """KI-066-46: equality with the reviewed imports and names, read from the AST.

    ``subprocess.run`` appears once, in ``git``; ``os`` and ``subprocess`` are
    read only as ``os.<name>`` or ``subprocess.<name>``.

    Not covered:

    - what the arguments of that ``run`` start;
    - a module reached without an import statement (``__import__``,
      ``sys.modules``), or through another object (``tempfile._os``);
    - ``eval`` and ``exec``;
    - what ``_mode``, ``_root`` and the standard library start themselves.
    """
    source = (SCRIPTS / "sync_agents_pin.py").read_text(encoding="utf-8")
    imports, names, run_owners, other_mentions = _process_uses(source)
    assert imports == [
        "from __future__ import annotations",
        "from _mode import is_nucleus",
        "from _root import agents_root",
        "from pathlib import Path",
        "from typing import TextIO",
        "import hashlib",
        "import os",
        "import re",
        "import shlex",
        "import shutil",
        "import stat",
        "import subprocess",
        "import sys",
        "import tempfile",
    ]
    assert names == REVIEWED_PROCESS_NAMES
    assert run_owners == ["git"]
    assert other_mentions == 0
