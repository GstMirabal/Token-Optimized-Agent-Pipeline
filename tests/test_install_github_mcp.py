"""Pin every exit path of `scripts/install_github_mcp.py` (G-04).

The network and the `claude` child process are injected: no test downloads
anything or runs `claude`. Archives and checksums are built in memory from the
real `config/github_mcp.json` shape with a test-local pin.

invoked_by: pytest tests/.
"""

from __future__ import annotations

import hashlib
import io
import json
import os
import platform
import stat
import subprocess
import sys
import tarfile
import zipfile
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import install_github_mcp as mod

SECRET = "s3cr3t-value-for-test"
BINARY = b"#!/bin/sh\necho fake server\n"


def _archive(name: str) -> bytes:
    """Build an in-memory archive holding the fake binary, zip or tar.gz by `name`."""
    buffer = io.BytesIO()
    if name.endswith(".zip"):
        with zipfile.ZipFile(buffer, "w") as archive:
            archive.writestr("github-mcp-server.exe", BINARY)
    else:
        with tarfile.open(fileobj=buffer, mode="w:gz") as archive:
            info = tarfile.TarInfo("github-mcp-server")
            info.size = len(BINARY)
            archive.addfile(info, io.BytesIO(BINARY))
    return buffer.getvalue()


class Env:
    """A configured fake world: config file, fake fetch and recording runner."""

    def __init__(self, tmp_path: Path, bad_checksums: bool = False, bad_asset: bool = False):
        self.name = mod.asset_name(platform.system(), platform.machine())
        self.asset = _archive(self.name)
        digest = hashlib.sha256(self.asset).hexdigest()
        if bad_asset:
            digest = "0" * 64
        self.checksums = f"{digest}  {self.name}\n".encode()
        pin = hashlib.sha256(self.checksums).hexdigest()
        if bad_checksums:
            pin = "f" * 64
        config = json.loads(mod.CONFIG_PATH.read_text(encoding="utf-8"))
        config["checksums_sha256"] = pin
        self.config_path = tmp_path / "github_mcp.json"
        self.config_path.write_text(json.dumps(config), encoding="utf-8")
        self.config = config
        self.install_dir = tmp_path / "install"
        self.fetched: list[str] = []
        self.runs: list[list[str]] = []

    def fetch(self, url: str) -> bytes:
        """Serve the checksums file or the asset; refuse anything else."""
        self.fetched.append(url)
        if url.endswith(self.config["checksums_file"]):
            return self.checksums
        if url.endswith(self.name):
            return self.asset
        raise AssertionError(f"unexpected URL {url}")

    def run(self, argv: list[str]) -> subprocess.CompletedProcess[str]:
        """Record the argv instead of running `claude`."""
        self.runs.append(argv)
        return subprocess.CompletedProcess(argv, 0, "", "")

    def main(self, argv: list[str], env: dict[str, str] | None = None, is_tty: bool = False) -> int:
        """Call the script entry point with this world injected."""

        def no_prompt(_: str) -> str:
            raise AssertionError("prompt must not be called")

        return mod.main(
            argv,
            config_path=self.config_path,
            fetch=self.fetch,
            run=self.run,
            env=env or {},
            is_tty=is_tty,
            prompt=no_prompt,
            install_dir=self.install_dir,
        )


@pytest.fixture
def world(tmp_path: Path) -> Env:
    """A valid fake world."""
    return Env(tmp_path)


def test_no_mode_exits_2(world: Env) -> None:
    """Without --mode argparse exits 2 and nothing happens."""
    with pytest.raises(SystemExit) as exc:
        world.main([])
    assert exc.value.code == 2
    assert world.fetched == [] and world.runs == []


def test_invalid_mode_exits_2(world: Env) -> None:
    """A mode outside app|builtin exits 2."""
    with pytest.raises(SystemExit) as exc:
        world.main(["--mode", "pat"])
    assert exc.value.code == 2
    assert world.runs == []


def test_no_client_secret_option_exists(world: Env) -> None:
    """The secret is never accepted as a script argument."""
    with pytest.raises(SystemExit) as exc:
        world.main(["--mode", "app", "--client-id", "x", "--client-secret", SECRET])
    assert exc.value.code == 2
    assert world.runs == []


def test_app_without_client_id_exits_2(world: Env, capsys: pytest.CaptureFixture[str]) -> None:
    """Mode app without --client-id exits 2 naming the cause."""
    assert world.main(["--mode", "app"], env={mod.SECRET_ENV: SECRET}) == 2
    assert "--client-id" in capsys.readouterr().err
    assert world.fetched == [] and world.runs == []


def test_app_without_secret_source_exits_2(world: Env, capsys: pytest.CaptureFixture[str]) -> None:
    """No env secret and no terminal exits 2 with no download."""
    assert world.main(["--mode", "app", "--client-id", "Iv1.x"], env={}, is_tty=False) == 2
    assert mod.SECRET_ENV in capsys.readouterr().err
    assert world.fetched == [] and world.runs == []


def test_app_with_tty_uses_prompt(world: Env) -> None:
    """With a terminal and no env the secret comes from the prompt."""
    code = mod.main(
        ["--mode", "app", "--client-id", "Iv1.x"],
        config_path=world.config_path,
        fetch=world.fetch,
        run=world.run,
        env={},
        is_tty=True,
        prompt=lambda _: SECRET,
        install_dir=world.install_dir,
    )
    assert code == 0
    assert f"{mod.SECRET_ENV}={SECRET}" in world.runs[0]


def test_app_with_env_secret_registers_in_child_argv(world: Env, tmp_path: Path) -> None:
    """The secret reaches the child argv and no file written by the script holds it."""
    code = world.main(["--mode", "app", "--client-id", "Iv1.x"], env={mod.SECRET_ENV: SECRET})
    assert code == 0
    argv = world.runs[0]
    assert argv[:6] == ["claude", "mcp", "add", "github", "--scope", "local"]
    assert argv.index("-e") > argv.index("github")
    assert argv[argv.index("-e") + 1] == f"{mod.SECRET_ENV}={SECRET}"
    assert "--oauth-client-id" in argv and "Iv1.x" in argv
    assert f"--tools={','.join(world.config['tools'])}" in argv
    assert f"--toolsets={world.config['toolsets']}" in argv
    assert "--lockdown-mode" in argv
    installed = world.install_dir / "github-mcp-server"
    assert installed.read_bytes() == BINARY
    for path in tmp_path.rglob("*"):
        if path.is_file():
            assert SECRET.encode() not in path.read_bytes()


def test_secret_never_printed(world: Env, capsys: pytest.CaptureFixture[str]) -> None:
    """Neither a success nor a failed registration prints the secret."""

    def failing_run(argv: list[str]) -> subprocess.CompletedProcess[str]:
        return subprocess.CompletedProcess(argv, 1, "", f"boom {SECRET}")

    code = mod.main(
        ["--mode", "app", "--client-id", "Iv1.x"],
        config_path=world.config_path,
        fetch=world.fetch,
        run=failing_run,
        env={mod.SECRET_ENV: SECRET},
        is_tty=False,
        install_dir=world.install_dir,
    )
    captured = capsys.readouterr()
    assert code == 2
    assert SECRET not in captured.out + captured.err


def _main_with_failing_add(world: Env, stdout: str, stderr: str) -> int:
    """Run mode app with a `claude mcp add` that exits 1 printing the given streams."""

    def failing_run(argv: list[str]) -> subprocess.CompletedProcess[str]:
        world.runs.append(argv)
        return subprocess.CompletedProcess(argv, 1, stdout, stderr)

    return mod.main(
        ["--mode", "app", "--client-id", "Iv1.x"],
        config_path=world.config_path,
        fetch=world.fetch,
        run=failing_run,
        env={mod.SECRET_ENV: SECRET},
        is_tty=False,
        install_dir=world.install_dir,
    )


@pytest.mark.parametrize("stream", ["stderr", "stdout"])
def test_existing_registration_prints_removal_command(
    world: Env, capsys: pytest.CaptureFixture[str], stream: str
) -> None:
    """An `already exists` failure names the removal command and removes nothing."""
    streams = {"stdout": "", "stderr": ""}
    streams[stream] = f"MCP server github already exists in local config {SECRET}"
    assert _main_with_failing_add(world, **streams) == 2
    captured = capsys.readouterr()
    assert "claude mcp remove github -s local" in captured.err
    assert "run this installer again" in captured.err
    assert SECRET not in captured.out + captured.err
    assert len(world.runs) == 1


def test_other_registration_failure_keeps_its_message(
    world: Env, capsys: pytest.CaptureFixture[str]
) -> None:
    """A different failure reports the child output and no removal command."""
    assert _main_with_failing_add(world, "", "permission denied") == 2
    err = capsys.readouterr().err
    assert "claude mcp add exited 1: permission denied" in err
    assert "claude mcp remove" not in err


def test_builtin_without_flag_exits_2_prints_reach(
    world: Env, capsys: pytest.CaptureFixture[str]
) -> None:
    """Builtin without --accept-all-repositories prints the reach and registers nothing."""
    assert world.main(["--mode", "builtin"], is_tty=False) == 2
    assert "EVERY repository" in capsys.readouterr().err
    assert world.runs == [] and world.fetched == []
    assert not world.install_dir.exists()


def test_builtin_with_flag_registers(world: Env) -> None:
    """Builtin with the flag registers with the builtin args and no secret."""
    assert world.main(["--mode", "builtin", "--accept-all-repositories"]) == 0
    argv = world.runs[0]
    assert "-e" not in argv and "--oauth-client-id" not in argv
    assert argv[argv.index("--") + 1] == str(world.install_dir / "github-mcp-server")


def test_checksums_file_sha_mismatch_exits_2(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """A checksums file differing from the pin exits 2 and installs nothing."""
    bad = Env(tmp_path, bad_checksums=True)
    assert bad.main(["--mode", "builtin", "--accept-all-repositories"]) == 2
    assert "checksums file sha256" in capsys.readouterr().err
    assert not bad.install_dir.exists() and bad.runs == []


def test_asset_sha_mismatch_exits_2(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """An asset differing from its checksums line exits 2 and installs nothing."""
    bad = Env(tmp_path, bad_asset=True)
    assert bad.main(["--mode", "builtin", "--accept-all-repositories"]) == 2
    assert "asset" in capsys.readouterr().err
    assert not bad.install_dir.exists() and bad.runs == []


def test_unexpected_exception_exits_2(world: Env) -> None:
    """The fault boundary turns an unlisted exception type into exit 2."""

    class Fresh(Exception):
        """An exception type the script does not enumerate."""

    def boom(url: str) -> bytes:
        raise Fresh(url)

    code = mod.main(
        ["--mode", "builtin", "--accept-all-repositories"],
        config_path=world.config_path,
        fetch=boom,
        run=world.run,
        env={},
        is_tty=False,
        install_dir=world.install_dir,
    )
    assert code == 2 and world.runs == []


def test_reinstall_replaces_binary_with_new_inode(world: Env) -> None:
    """Reinstalling leaves a new inode holding the new content with mode 0755."""
    world.install_dir.mkdir()
    target = world.install_dir / mod.extract_binary(world.asset, world.name)[0]
    target.write_bytes(b"previous binary")
    with target.open("rb") as old_handle:  # keeps the old inode number from being reused
        mod.install_binary(world.asset, world.name, world.install_dir)
        assert target.stat().st_ino != os.fstat(old_handle.fileno()).st_ino
    assert target.read_bytes() == BINARY
    assert stat.S_IMODE(target.stat().st_mode) == 0o755
    assert list(world.install_dir.iterdir()) == [target]


def test_failed_replace_keeps_previous_binary(
    world: Env, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A failing replace propagates, keeps the old binary and leaves no temporary file."""
    world.install_dir.mkdir()
    target = world.install_dir / mod.extract_binary(world.asset, world.name)[0]
    target.write_bytes(b"previous binary")

    def failing_replace(source: str, destination: str) -> None:
        raise OSError("replace refused")

    monkeypatch.setattr(mod.os, "replace", failing_replace)
    with pytest.raises(OSError, match="replace refused"):
        mod.install_binary(world.asset, world.name, world.install_dir)
    assert target.read_bytes() == b"previous binary"
    assert list(world.install_dir.iterdir()) == [target]


def test_unsupported_platform_raises() -> None:
    """An unknown OS has no asset."""
    with pytest.raises(mod.InstallError):
        mod.asset_name("Plan9", "arm64")


def test_windows_zip_asset_extracts() -> None:
    """The Windows zip path returns the .exe binary."""
    name = mod.asset_name("Windows", "AMD64")
    assert name.endswith("_Windows_x86_64.zip")
    base, content = mod.extract_binary(_archive(name), name)
    assert base == "github-mcp-server.exe" and content == BINARY
