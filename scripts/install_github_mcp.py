"""Install the pinned GitHub MCP server and register it for one project.

Downloads the release asset for the current OS and architecture plus its
checksums file, verifies the checksums file against the sha256 pinned in
`config/github_mcp.json`, verifies the asset against its line in the checksums
file, installs the binary into the configured directory and registers it with
`claude mcp add --scope local`. Every pin and argument comes from the config;
no value is duplicated here.

`--mode` is required and has no default. `app` registers the user's own GitHub
App (`--client-id`); its client secret is read from the environment variable
`GITHUB_OAUTH_CLIENT_SECRET` or, when stdin is a terminal, from `getpass`,
never from a script argument. The secret travels in the argv of the child
`claude mcp add` process (`-e`), the vector M1 enumerates; this script writes
it to no file and never prints it. `builtin` registers the app OAuth client
built into the binary, whose token reaches every repository of the user (M3):
without `--accept-all-repositories` it prints that reach and exits `2`,
registering nothing and asking nothing.

Lockdown (D5): `--lockdown-mode` is passed when `lockdown_repositories` in the
config is non-empty. It is a server-wide content filter, so the list names the
repositories it is meant for and does not select them.

invoked_by: docs/guides/GITHUB_ACCESS_GUIDE.md

Usage:
    python3 scripts/install_github_mcp.py --mode app --client-id <id>
    python3 scripts/install_github_mcp.py --mode builtin --accept-all-repositories

Exit codes:
    0 - binary installed and registered
    2 - bad arguments, missing secret, verification mismatch, download,
        install or registration failure; nothing is installed or registered
        past the failing step
"""

from __future__ import annotations

import argparse
import getpass
import hashlib
import io
import json
import os
import platform
import subprocess
import sys
import tarfile
import tempfile
import urllib.request
import zipfile
from collections.abc import Callable, Sequence
from pathlib import Path

CONFIG_PATH = Path(__file__).resolve().parents[1] / "config" / "github_mcp.json"
SECRET_ENV = "GITHUB_OAUTH_CLIENT_SECRET"  # secret-scan: allow name of an environment variable, not a value
SERVER_NAME = "github"
BINARY_NAME = "github-mcp-server"
MODES = ("app", "builtin")
OS_NAMES = {"Darwin": "Darwin", "Linux": "Linux", "Windows": "Windows"}
ARCH_NAMES = {
    "arm64": "arm64",
    "aarch64": "arm64",
    "x86_64": "x86_64",
    "amd64": "x86_64",
    "i386": "i386",
    "i686": "i386",
}
BUILTIN_REACH = (
    "The builtin OAuth app token reaches EVERY repository of your GitHub account, "
    "including private ones where no GitHub App is installed (measured in M3, "
    "GITHUB_ACCESS_MEASUREMENT.md). Nothing was registered. Re-run with "
    "--accept-all-repositories to accept that reach, or use --mode app."
)

Fetch = Callable[[str], bytes]
Run = Callable[[list[str]], "subprocess.CompletedProcess[str]"]


class InstallError(Exception):
    """A cause that stops the installation with exit code 2."""


def load_config(path: Path) -> dict:
    """Read the pinned configuration.

    Args:
        path: Location of `config/github_mcp.json`.

    Returns:
        dict: The parsed configuration.

    Raises:
        InstallError: The file is missing, unparseable or not an object.
    """
    try:
        config = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise InstallError(f"cannot read config {path.name}: {exc}") from exc
    if not isinstance(config, dict):
        raise InstallError(f"config {path.name} is not a JSON object")
    return config


def asset_name(system: str, machine: str) -> str:
    """Name the release asset for an OS and architecture.

    Args:
        system: `platform.system()` value.
        machine: `platform.machine()` value.

    Returns:
        str: The asset file name.

    Raises:
        InstallError: The OS or architecture has no published asset.
    """
    os_name = OS_NAMES.get(system)
    arch = ARCH_NAMES.get(machine.lower())
    if os_name is None or arch is None:
        raise InstallError(f"no release asset for platform {system}/{machine}")
    suffix = "zip" if os_name == "Windows" else "tar.gz"
    return f"{BINARY_NAME}_{os_name}_{arch}.{suffix}"


def release_url(config: dict, name: str) -> str:
    """Build the download URL of a file of the pinned release.

    Args:
        config: Parsed configuration.
        name: File name inside the release.

    Returns:
        str: The HTTPS URL.
    """
    return f"https://github.com/{config['server']}/releases/download/{config['version']}/{name}"


def sha256_hex(data: bytes) -> str:
    """Return the lowercase sha256 hex digest of `data`."""
    return hashlib.sha256(data).hexdigest()


def checksum_for(checksums: bytes, name: str) -> str:
    """Find the sha256 of `name` in a checksums file.

    Args:
        checksums: Content of the checksums file (`<sha256>  <name>` lines).
        name: Asset file name.

    Returns:
        str: The lowercase digest on the matching line.

    Raises:
        InstallError: No line names the asset.
    """
    for line in checksums.decode("utf-8", errors="replace").splitlines():
        parts = line.split()
        if len(parts) == 2 and parts[1].lstrip("*") == name:
            return parts[0].lower()
    raise InstallError(f"checksums file has no line for {name}")


def verify_downloads(config: dict, name: str, checksums: bytes, asset: bytes) -> None:
    """Verify the checksums file against the pin, then the asset against it.

    Args:
        config: Parsed configuration (`checksums_sha256` is the pin).
        name: Asset file name.
        checksums: Downloaded checksums file.
        asset: Downloaded release asset.

    Raises:
        InstallError: Either digest differs; the message names which one.
    """
    if sha256_hex(checksums) != str(config["checksums_sha256"]).lower():
        raise InstallError("checksums file sha256 does not match the pin in config/github_mcp.json")
    if sha256_hex(asset) != checksum_for(checksums, name):
        raise InstallError(f"asset {name} sha256 does not match its line in the checksums file")


def _zip_binary(asset: bytes) -> tuple[str, bytes] | None:
    """Return the binary of a zip archive, or None when absent."""
    with zipfile.ZipFile(io.BytesIO(asset)) as archive:
        wanted = (BINARY_NAME, BINARY_NAME + ".exe")
        hits = [i for i in archive.infolist() if not i.is_dir() and Path(i.filename).name in wanted]
        return (Path(hits[0].filename).name, archive.read(hits[0])) if hits else None


def _tar_binary(asset: bytes) -> tuple[str, bytes] | None:
    """Return the binary of a tar.gz archive, or None when absent."""
    with tarfile.open(fileobj=io.BytesIO(asset), mode="r:gz") as archive:
        hits = [m for m in archive.getmembers() if m.isfile() and Path(m.name).name == BINARY_NAME]
        handle = archive.extractfile(hits[0]) if hits else None
        return (BINARY_NAME, handle.read()) if handle is not None else None


def extract_binary(asset: bytes, name: str) -> tuple[str, bytes]:
    """Read the server binary out of the archive in memory.

    Args:
        asset: Archive bytes (`.tar.gz` or `.zip`).
        name: Asset file name, whose suffix selects the archive type.

    Returns:
        tuple[str, bytes]: The binary file name and its content.

    Raises:
        InstallError: The archive has no member with the binary's base name.
    """
    found = _zip_binary(asset) if name.endswith(".zip") else _tar_binary(asset)
    if found is None:
        raise InstallError(f"archive {name} contains no {BINARY_NAME} binary")
    return found


def install_binary(asset: bytes, name: str, install_dir: Path) -> Path:
    """Put the binary into the install directory with mode 0755, atomically.

    The content goes to a temporary file in `install_dir` that is then renamed
    onto the target, so a reinstall yields a new inode: macOS kills (exit 137) a
    signed binary that was overwritten in place.

    Args:
        asset: Verified archive bytes.
        name: Asset file name.
        install_dir: Target directory, created when missing.

    Returns:
        Path: The installed binary.

    Raises:
        InstallError: The archive has no member with the binary's base name.
        OSError: Writing or renaming fails; the previous binary stays as it was
            and the temporary file is removed.
    """
    base, content = extract_binary(asset, name)
    install_dir.mkdir(parents=True, exist_ok=True)
    target = install_dir / base
    descriptor, temporary_name = tempfile.mkstemp(dir=install_dir, prefix=f".{base}.", suffix=".tmp")
    temporary = Path(temporary_name)
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(content)
        temporary.chmod(0o755)
        os.replace(temporary, target)
    finally:
        temporary.unlink(missing_ok=True)
    return target


def registration_argv(
    config: dict, mode: str, binary: Path, client_id: str | None, secret: str | None
) -> list[str]:
    """Build the `claude mcp add` argument vector.

    The server name precedes `-e` because `-e` is variadic (P-02 measurement).

    Args:
        config: Parsed configuration.
        mode: `app` or `builtin`.
        binary: Installed server binary.
        client_id: GitHub App client id, required in mode `app`.
        secret: Client secret for mode `app`, else None.

    Returns:
        list[str]: The argv, secret included in mode `app`.
    """
    argv = ["claude", "mcp", "add", SERVER_NAME, "--scope", "local"]
    if secret is not None:
        argv += ["-e", f"{SECRET_ENV}={secret}"]
    argv += ["--", str(binary), "stdio", f"--tools={','.join(config['tools'])}"]
    argv.append(f"--toolsets={config['toolsets']}")
    if config["lockdown_repositories"]:
        argv.append("--lockdown-mode")
    for arg in config["modes"][mode]["args"]:
        argv.append(client_id if arg == "<client-id>" else arg)
    return argv


def resolve_secret(
    env: dict[str, str], is_tty: bool, prompt: Callable[[str], str]
) -> str:
    """Take the client secret from the environment or a terminal prompt.

    Args:
        env: Environment mapping.
        is_tty: Whether stdin is a terminal.
        prompt: `getpass`-like callable, used only when `is_tty`.

    Returns:
        str: The non-empty secret.

    Raises:
        InstallError: Neither source yields a secret.
    """
    secret = env.get(SECRET_ENV, "")
    if not secret and is_tty:
        secret = prompt(f"{SECRET_ENV}: ")
    if not secret:
        raise InstallError(
            f"mode app needs the client secret: set {SECRET_ENV} or run from a terminal"
        )
    return secret


def register(argv: list[str], run: Run, secret: str | None) -> None:
    """Run `claude mcp add`, reporting a failure without leaking the secret.

    An existing local-scope registration is never removed here: the error names
    the removal command for the user to run.

    Args:
        argv: Output of `registration_argv`.
        run: Subprocess runner (injected in tests).
        secret: Secret to scrub from any reported output.

    Raises:
        InstallError: The child exits non-zero. When its stderr or stdout says
            the server already exists, the message is the removal command
            instead of the child output.
    """
    result = run(argv)
    if result.returncode != 0:
        if f"{SERVER_NAME} already exists" in f"{result.stderr}\n{result.stdout}":
            raise InstallError(
                f"a '{SERVER_NAME}' server is already registered for this project at local "
                f"scope. Remove it with: claude mcp remove {SERVER_NAME} -s local\n"
                "Then run this installer again."
            )
        detail = (result.stderr or result.stdout or "").strip()
        if secret:
            detail = detail.replace(secret, "***")
        raise InstallError(f"claude mcp add exited {result.returncode}: {detail}")


def parse_args(argv: Sequence[str]) -> argparse.Namespace:
    """Parse the command line (there is deliberately no secret option).

    Args:
        argv: Arguments after the program name.

    Returns:
        argparse.Namespace: The parsed options; argparse exits `2` on error.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--mode", required=True, choices=MODES)
    parser.add_argument("--client-id", help="GitHub App client id (mode app)")
    parser.add_argument("--accept-all-repositories", action="store_true")
    return parser.parse_args(list(argv))


def check_mode_inputs(
    args: argparse.Namespace, env: dict[str, str], is_tty: bool, prompt: Callable[[str], str]
) -> str | None:
    """Validate the mode-specific inputs before any network use.

    Args:
        args: Parsed options.
        env: Environment mapping.
        is_tty: Whether stdin is a terminal.
        prompt: `getpass`-like callable.

    Returns:
        str | None: The client secret in mode `app`, else None.

    Raises:
        InstallError: Missing client id or secret, or builtin without the flag.
    """
    if args.mode == "builtin":
        if not args.accept_all_repositories:
            raise InstallError(BUILTIN_REACH)
        return None
    if not args.client_id:
        raise InstallError("mode app needs --client-id <id>")
    return resolve_secret(env, is_tty, prompt)


def default_fetch(url: str) -> bytes:
    """Download a URL over HTTPS and return its body."""
    if not url.startswith("https://"):
        raise InstallError(f"refusing non-HTTPS URL {url}")
    with urllib.request.urlopen(url, timeout=60) as response:
        return response.read()


def default_run(argv: list[str]) -> subprocess.CompletedProcess[str]:
    """Run a command capturing its text output, without a shell."""
    return subprocess.run(argv, capture_output=True, text=True, check=False)


def execute(
    args: argparse.Namespace,
    config: dict,
    secret: str | None,
    fetch: Fetch,
    run: Run,
    install_dir: Path,
) -> None:
    """Download, verify, install and register.

    Args:
        args: Parsed options.
        config: Parsed configuration.
        secret: Client secret (mode `app`) or None.
        fetch: Download callable.
        run: Subprocess runner.
        install_dir: Directory receiving the binary.
    """
    name = asset_name(platform.system(), platform.machine())
    checksums = fetch(release_url(config, config["checksums_file"]))
    asset = fetch(release_url(config, name))
    verify_downloads(config, name, checksums, asset)
    binary = install_binary(asset, name, install_dir)
    register(registration_argv(config, args.mode, binary, args.client_id, secret), run, secret)
    print(f"installed {binary} and registered server '{SERVER_NAME}' (mode {args.mode})")


def main(
    argv: Sequence[str] | None = None,
    *,
    config_path: Path = CONFIG_PATH,
    fetch: Fetch = default_fetch,
    run: Run = default_run,
    env: dict[str, str] | None = None,
    is_tty: bool | None = None,
    prompt: Callable[[str], str] = getpass.getpass,
    install_dir: Path | None = None,
) -> int:
    """Entry point; every collaborator is injectable for tests.

    Args:
        argv: Arguments, default `sys.argv[1:]`.
        config_path: Pinned configuration file.
        fetch: Download callable.
        run: Subprocess runner.
        env: Environment mapping, default `os.environ`.
        is_tty: Whether stdin is a terminal, default measured from stdin.
        prompt: Secret prompt, used only with a terminal.
        install_dir: Override of the configured install directory.

    Returns:
        int: `0` on success, `2` on any failure.
    """
    args = parse_args(sys.argv[1:] if argv is None else argv)
    environment = dict(os.environ) if env is None else env
    tty = sys.stdin.isatty() if is_tty is None else is_tty
    try:
        config = load_config(config_path)
        secret = check_mode_inputs(args, environment, tty, prompt)
        target = install_dir or Path(config["install_dir"]).expanduser()
        execute(args, config, secret, fetch, run, target)
    except InstallError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    except Exception as exc:  # noqa: BLE001 - fault boundary: any failure is exit 2, never a traceback
        print(f"error: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
