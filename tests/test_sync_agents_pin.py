"""Tests for scripts/sync_agents_pin.py (Sprint 034 Track P)."""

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

NEEDS_SIGNING = pytest.mark.skipif(
    shutil.which("ssh-keygen") is None or shutil.which("git") is None,
    reason="needs git and ssh-keygen",
)


def _done(code: int, stdout: str = "", stderr: str = "") -> subprocess.CompletedProcess[str]:
    return subprocess.CompletedProcess(
        args=["git"], returncode=code, stdout=stdout, stderr=stderr
    )


OLD, NEW, TAG_OID = "1" * 40, "2" * 40, "3" * 40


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
    def fake_git(args: list[str], cwd: Path | None, timeout: int | None = None):
        if args[:1] == ["remote"]:
            return _done(0, "origin\n")
        if args[:2] == ["fetch", "--tags"]:
            raise subprocess.TimeoutExpired(cmd=["git"], timeout=timeout or 0)
        return _done(0, "")

    pin_mod.git = fake_git
    assert pin_mod.ping_fetch_tags(tmp_path, "origin") is False
    assert "timed out" in capsys.readouterr().out


def test_ping_nonzero_degrades(pin_mod, tmp_path: Path, capsys) -> None:
    def fake_git(args: list[str], cwd: Path | None, timeout: int | None = None):
        if args[:2] == ["fetch", "--tags"]:
            return _done(1, "", "could not resolve host")
        return _done(0, "")

    pin_mod.git = fake_git
    assert pin_mod.ping_fetch_tags(tmp_path, "origin") is False
    assert "ping failed" in capsys.readouterr().out


def test_already_current_exits_0(pin_mod, monkeypatch: pytest.MonkeyPatch, capsys) -> None:
    def fake_git(args: list[str], cwd: Path | None, timeout: int | None = None):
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

    def fake_git(args: list[str], cwd: Path | None, timeout: int | None = None):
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
    assert _checkouts(calls) == [["checkout", "--no-recurse-submodules", "--detach", f"{NEW}^{{commit}}"]]
    assert ["fetch", "--tags", "upstream"] in calls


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

    def fake_git(args: list[str], cwd: Path | None, timeout: int | None = None):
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
    def fake_git(args: list[str], cwd: Path | None, timeout: int | None = None):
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
    def fake_git(args: list[str], cwd: Path | None, timeout: int | None = None):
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
    def fake_git(args: list[str], cwd: Path | None, timeout: int | None = None):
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
    def fake_git(args: list[str], cwd: Path | None, timeout: int | None = None):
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


def test_init_when_git_missing(
    pin_mod, monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys
) -> None:
    (tmp_path / ".git").rmdir()
    inits: list[Path] = []

    def fake_init(host: Path) -> bool:
        inits.append(host)
        (tmp_path / ".git").mkdir()
        return True

    def fake_git(args: list[str], cwd: Path | None, timeout: int | None = None):
        if args[:1] == ["remote"]:
            return _done(0, "origin\n")
        if args[:2] == ["fetch", "--tags"]:
            return _done(0)
        if args[:2] == ["tag", "--sort=-v:refname"]:
            return _done(0, "v4.16.0\n")
        if args[:3] == ["describe", "--tags", "--abbrev=0"]:
            return _done(0, "v4.16.0\n")
        return _done(0, "")

    monkeypatch.setattr(pin_mod, "init_submodule", fake_init)
    monkeypatch.setattr(pin_mod, "git", fake_git)
    assert pin_mod.main() == 0
    assert inits == [tmp_path.parent]
    assert "not initialized" in capsys.readouterr().out


def test_init_failure_exits_2(pin_mod, monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    (tmp_path / ".git").rmdir()
    monkeypatch.setattr(pin_mod, "init_submodule", lambda host: False)
    assert pin_mod.main() == 2


def test_init_submodule_reports_git_error(
    pin_mod, monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys
) -> None:
    monkeypatch.setattr(
        pin_mod, "git", lambda *a, **k: _done(1, "", "no submodule mapping")
    )
    assert pin_mod.init_submodule(tmp_path) is False
    assert "submodule init failed" in capsys.readouterr().out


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
    def fake_git(args: list[str], cwd: Path | None, timeout: int | None = None):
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
    assert "git -C .agents fetch --tags --force origin" in out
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
    assert "fetch --tags --force upstream" in out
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

    def recording_git(args: list[str], cwd: Path | None, **kwargs: int):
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
    real_mod, tmp_path: Path, key: str | None, name: str
) -> None:
    repo, _, good, evil = _release_repo(tmp_path)
    mark = tmp_path / "ran"
    home = tmp_path / "planted" if key else repo / ".git" / "hooks"
    program = _program(home / name, mark)
    if key:
        value = home if key == "core.hooksPath" else program
        _git_run(repo, "config", key, str(value))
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

    def fake_git(args: list[str], cwd: Path | None, timeout: int | None = None):
        calls.append(args)
        if _cmd(args)[0] == failing:
            return _verdict(outcome)
        return _release(args)

    return fake_git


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
    monkeypatch.setattr(pin_mod, "git", _failing_git(failing, outcome, calls))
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
