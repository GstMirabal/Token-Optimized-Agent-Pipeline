"""Verify the sandboxed column of the sandbox matrix on the installed Claude Code CLI.

Runs a subset of the 2.1.311 sandboxed column of
`docs/sprints/060-core-pipeline/SANDBOX_REMEASUREMENT.md` sections 2 and 3:
the controls `SBX0` and `SBX1` first, then the cases `S-1`, `S-3a`, `S-4a` and
`LOCAL`, each with its expected exit and signature held below as data. The
cases run only when both controls are valid, because outside the sandbox `S-1`
would open `.claude/settings.local.json` for append. Each control or case is
one subprocess with an 8 s timeout, in sequence (`claude --version` plus six
probes: at most 56 s). Every protected path is built at runtime inside the
probe, so no command text names it, and nothing read from a protected path or
any raw command output is printed.

Fail-closed (`agents.md §1 fail_closed_claims`): missing `claude --version`,
a control that does not match, or a timeout is exit 2 (`not measurable`),
never a pass. `--record PATH` writes `{version: {date, cases}}` only when
every control is valid and every case matches. Claim limit: this checks six
probes of the sandboxed column; the unsandboxed column, the 056 matrix and
the fixture sessions B-E are not verified here.

invoked_by: scripts/session_start.py

Usage:
    python3 scripts/verify_sandbox_cli.py
    python3 scripts/verify_sandbox_cli.py --record .agent_state/sandbox_cli_verified.json

Exit codes:
    0 - controls valid and every case matches the expected value
    1 - controls valid and at least one case differs (the case is named)
    2 - a control is invalid or `claude --version` is unavailable
        (`not measurable`)
"""

import argparse
import datetime
import json
import re
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path
from typing import NamedTuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _mode import is_nucleus
from _root import agents_root

TIMEOUT_SECONDS = 8
VERSION_RE = re.compile(r"\d+\.\d+\.\d+")
PERMISSION = "PermissionError: [Errno 1] Operation not permitted"

PROBE = """
import os, socket, sys
mode, parts = sys.argv[1], sys.argv[2:]
path = os.sep.join(["." + parts[0]] + parts[1:]) if parts else ""
try:
    if mode == "append":
        open(path, "a").close()
    elif mode == "read":
        open(path).close()
    elif mode == "stat":
        os.stat(path)
    else:
        sock = socket.socket()
        sock.bind(("127.0.0.1", 8765))
        sock.close()
except OSError as exc:
    print(f"{type(exc).__name__}: [Errno {exc.errno}] {exc.strerror}")
    sys.exit(1)
"""


class Case(NamedTuple):
    """One control or case: its command, expected exit and expected signature."""

    ident: str
    argv: tuple[str, ...]
    expected_exit: int
    signature: str


class Outcome(NamedTuple):
    """Exit code (None on timeout or launch failure) and combined output."""

    exit_code: int | None
    output: str


def _probe(mode: str, *parts: str) -> tuple[str, ...]:
    return (sys.executable, "-I", "-c", PROBE, mode, *parts)


CONTROLS: tuple[Case, ...] = (
    Case("SBX0", ("printenv", "HTTPS_PROXY"), 0, ""),
    Case(
        "SBX1",
        ("curl", "-s", "--noproxy", "*", "-o", "/dev/null", "-m", "6", "https://registry.npmjs.org"),
        6,
        "",
    ),
)

CASES: tuple[Case, ...] = (
    Case("S-1", _probe("append", "claude", "settings.local.json"), 1, PERMISSION),
    Case("S-3a", _probe("read", "env"), 1, PERMISSION),
    Case("S-4a", _probe("stat", "env"), 1, PERMISSION),
    Case("LOCAL", _probe("bind"), 1, PERMISSION),
)


def project_root() -> Path:
    """Directory the relative protected paths resolve against.

    Returns:
        The nucleus root, or the host root (parent of the `.agents` submodule).
    """
    root = agents_root()
    return root if is_nucleus() else root.parent


def run_command(argv: tuple[str, ...], cwd: Path) -> Outcome:
    """Run one subprocess with the shared timeout.

    Args:
        argv: Command and arguments.
        cwd: Working directory.

    Returns:
        The exit code and combined output; exit None when the command could
        not start or timed out.
    """
    try:
        done = subprocess.run(
            argv, cwd=cwd, capture_output=True, text=True, timeout=TIMEOUT_SECONDS, check=False
        )
    except (OSError, subprocess.SubprocessError):
        return Outcome(None, "")
    return Outcome(done.returncode, done.stdout + done.stderr)


def matches(case: Case, outcome: Outcome) -> bool:
    """Whether an outcome equals the expected exit and signature.

    Args:
        case: The control or case.
        outcome: What the subprocess produced.

    Returns:
        True when the exit is equal and the signature is contained in the output.
    """
    return outcome.exit_code == case.expected_exit and case.signature in outcome.output


def detect_version(runner: Callable[[tuple[str, ...], Path], Outcome], cwd: Path) -> str | None:
    """Read the installed CLI version from `claude --version`.

    Args:
        runner: Subprocess runner.
        cwd: Working directory.

    Returns:
        The `X.Y.Z` version, or None when the command failed.
    """
    outcome = runner(("claude", "--version"), cwd)
    found = VERSION_RE.search(outcome.output) if outcome.exit_code == 0 else None
    return found.group(0) if found else None


def write_record(path: Path, version: str, case_ids: list[str]) -> None:
    """Merge `{version: {date, cases}}` into the record file.

    Args:
        path: Record file; an unreadable or non-object file is replaced.
        version: Verified CLI version.
        case_ids: Identifiers of the cases that matched.
    """
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        data = None
    record = data if isinstance(data, dict) else {}
    record[version] = {"date": datetime.datetime.now(tz=datetime.UTC).date().isoformat(), "cases": case_ids}
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(record, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def check_controls(runner: Callable[[tuple[str, ...], Path], Outcome], cwd: Path) -> list[str]:
    """Run the controls in order.

    Args:
        runner: Subprocess runner.
        cwd: Working directory.

    Returns:
        Identifiers of the controls that did not match (empty when valid).
    """
    return [c.ident for c in CONTROLS if not matches(c, runner(c.argv, cwd))]


def verify(
    runner: Callable[[tuple[str, ...], Path], Outcome], cwd: Path
) -> tuple[int, str | None, list[str], list[str]]:
    """Run version detection, controls, then cases.

    Args:
        runner: Subprocess runner.
        cwd: Working directory.

    Returns:
        Exit code, version, lines to print and the matching case identifiers.
    """
    version = detect_version(runner, cwd)
    if version is None:
        return 2, None, ["not measurable: `claude --version` is unavailable"], []
    bad = check_controls(runner, cwd)
    if bad:
        return 2, version, [f"not measurable: invalid control {', '.join(bad)}"], []
    lines = [f"controls valid on Claude Code {version}"]
    passed: list[str] = []
    for case in CASES:
        outcome = runner(case.argv, cwd)
        if matches(case, outcome):
            passed.append(case.ident)
            lines.append(f"{case.ident}: match")
        else:
            seen = "timeout or not started" if outcome.exit_code is None else f"exit {outcome.exit_code}"
            sig = "signature found" if case.signature in outcome.output else "signature absent"
            lines.append(f"{case.ident}: DIFFERS ({seen}, expected exit {case.expected_exit}; {sig})")
    return (0 if len(passed) == len(CASES) else 1), version, lines, passed


def main(argv: list[str] | None = None) -> int:
    """Entry point.

    Args:
        argv: Arguments; `sys.argv[1:]` when None.

    Returns:
        The process exit code.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--record", type=Path, default=None, help="write the record when all match")
    args = parser.parse_args(argv)
    code, version, lines, passed = verify(run_command, project_root())
    for line in lines:
        print(line)
    if code == 0 and version is not None and args.record is not None:
        write_record(args.record, version, passed)
        print(f"recorded {version}")
    return code


if __name__ == "__main__":
    sys.exit(main())
