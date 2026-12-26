"""Pass or fail the preflight of a nucleus release. It returns no value.

Exit 0 only when all of these hold:

1. The first `## [` heading of `CHANGELOG.md` other than exactly
   `## [Unreleased]` is a complete `X.Y.Z` version (ASCII digits, no leading
   zeros), and its section, up to the next `## [` line, is not blank. A
   malformed first heading fails; an older valid one is never used instead.
2. `--commit` equals the checked-out `HEAD` and the tip of `refs/heads/main`
   on the remote `origin`.
3. `refs/tags/vX.Y.Z` does not exist on `origin`.

The remote is read with `git ls-remote`, never from local refs. The changelog
is read from the working tree: an uncommitted edit of it is not detected.

The script writes no file and no job output (plan `062` D9). Text from the
changelog or from git is printed with `repr`, so no message line can begin
with a `::` workflow command.

Framework-scoped: anchored with `os.chdir(agents_root())` in `main()`.

invoked_by: .github/workflows/release.yml

Usage:
    python3 scripts/release_preflight.py --commit <40 hex sha>

Exit codes:
    0 - every condition holds
    2 - a condition fails, or any error (git, timeout, changelog, arguments)
"""

from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import NoReturn

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _root import agents_root

FAILURE = 2
GIT_TIMEOUT_SECONDS = 60
MAIN_REF = "refs/heads/main"
UNRELEASED = "## [Unreleased]"
COMMIT_RE = re.compile(r"[0-9a-f]{40}")
_NUMBER = r"(?:0|[1-9][0-9]*)"
HEADING_RE = re.compile(rf"## \[({_NUMBER}\.{_NUMBER}\.{_NUMBER})\](?:\s.*)?")


class PreflightError(Exception):
    """A release condition does not hold, or it could not be checked."""


class _Parser(argparse.ArgumentParser):
    """Argument parser whose error message cannot start a line with `::`."""

    def error(self, message: str) -> NoReturn:
        """Report a usage error and exit with the failure code.

        Args:
            message: Text from argparse; it may repeat raw arguments.
        """
        print(f"release_preflight: error: arguments: {message!r}", file=sys.stderr)
        sys.exit(FAILURE)


def release_version(changelog_text: str) -> str:
    """Return the version of the section that would be released.

    Args:
        changelog_text: Full CHANGELOG.md text.

    Returns:
        str: The `X.Y.Z` of the first heading other than `## [Unreleased]`.

    Raises:
        PreflightError: When there is no such heading, it is not a complete
            version, or its section is blank.
    """
    lines = [line.rstrip("\r") for line in changelog_text.split("\n")]
    headings = [i for i, line in enumerate(lines) if line.startswith("## [")]
    for position, start in enumerate(headings):
        if lines[start] == UNRELEASED:
            continue
        match = HEADING_RE.fullmatch(lines[start])
        if match is None:
            raise PreflightError(f"malformed version heading: {lines[start]!r}")
        end = headings[position + 1] if position + 1 < len(headings) else len(lines)
        if not any(line.strip() for line in lines[start + 1 : end]):
            raise PreflightError(f"empty section for version {match.group(1)}")
        return match.group(1)
    raise PreflightError("no version section in CHANGELOG.md")


def read_changelog(path: Path) -> str:
    """Read the changelog, refusing anything but a regular file.

    Args:
        path: CHANGELOG path.

    Returns:
        str: The decoded text.

    Raises:
        PreflightError: When the file is missing, a link, not a regular file,
            unreadable or not UTF-8.
    """
    if path.is_symlink() or not path.is_file():
        raise PreflightError("CHANGELOG.md is missing or not a regular file")
    try:
        return path.read_bytes().decode("utf-8-sig")
    except (OSError, UnicodeDecodeError) as exc:
        raise PreflightError(f"cannot read CHANGELOG.md: {str(exc)!r}") from exc


def git_output(args: list[str]) -> str:
    """Run one git command in the current directory and return its stdout.

    Args:
        args: Arguments after `git`.

    Returns:
        str: Standard output of a command that exited 0.

    Raises:
        PreflightError: When git cannot start, times out or exits non-zero.
    """
    try:
        result = subprocess.run(
            ["git", *args],
            capture_output=True,
            text=True,
            errors="replace",
            check=False,
            timeout=GIT_TIMEOUT_SECONDS,
            env={**os.environ, "GIT_TERMINAL_PROMPT": "0"},
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise PreflightError(f"git {args[0]} did not run: {str(exc)!r}") from exc
    if result.returncode != 0:
        raise PreflightError(f"git {args[0]} failed: {result.stderr.strip()!r}")
    return result.stdout


def remote_refs(names: list[str]) -> dict[str, str]:
    """Read the named refs from `origin`.

    `ls-remote` patterns match by path tail, so the result can hold other
    refs: look up exact names only.

    Args:
        names: Full ref names.

    Returns:
        dict[str, str]: Ref name to object SHA, for every line returned.

    Raises:
        PreflightError: When `git ls-remote` fails.
    """
    output = git_output(["ls-remote", "origin", *names])
    pairs = (line.split("\t", 1) for line in output.splitlines())
    return {pair[1]: pair[0] for pair in pairs if len(pair) == 2}


def preflight(commit: str) -> str:
    """Check every release condition for `commit`.

    Args:
        commit: The SHA that would be signed.

    Returns:
        str: The version that passed.

    Raises:
        PreflightError: When a condition fails or cannot be checked.
    """
    if not COMMIT_RE.fullmatch(commit):
        raise PreflightError(f"--commit is not a 40 character hex SHA: {commit!r}")
    version = release_version(read_changelog(Path("CHANGELOG.md")))
    head = git_output(["rev-parse", "--verify", "HEAD"]).strip()
    if head != commit:
        raise PreflightError(f"--commit {commit} is not the checked-out HEAD {head!r}")
    tag_ref = f"refs/tags/v{version}"
    refs = remote_refs([MAIN_REF, tag_ref])
    if MAIN_REF not in refs:
        raise PreflightError(f"origin has no {MAIN_REF}")
    if refs[MAIN_REF] != commit:
        raise PreflightError(f"--commit {commit} is not the tip of main on origin")
    if tag_ref in refs:
        raise PreflightError(f"tag v{version} already exists on origin")
    return version


def main(argv: list[str] | None = None) -> int:
    """Entry point.

    Args:
        argv: Arguments without the program name.

    Returns:
        int: 0 when every condition holds, 2 otherwise.
    """
    parser = _Parser(
        description="Preflight of a nucleus release.", add_help=False, allow_abbrev=False
    )
    parser.add_argument("--commit", required=True)
    args = parser.parse_args([] if argv is None else argv)

    try:
        os.chdir(agents_root())
        version = preflight(args.commit)
    except PreflightError as exc:
        print(f"release_preflight: error: {exc}", file=sys.stderr)
        return FAILURE
    except Exception as exc:  # noqa: BLE001 - fault boundary: any error is a failed preflight
        print(f"release_preflight: error: unexpected {exc!r}", file=sys.stderr)
        return FAILURE
    print(f"release_preflight: OK: v{version} can be released from {args.commit}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
