"""Scan the tracked tree or the git history for host terms, by SHA-256 only.

The plain text of a host term never enters the repository (`RA-15`). The
scanner hashes each normalized token of each line and compares the digest
with `config/host_term_hashes.json`. Standard library only.

Claim, stated narrowly (`agents.md §1 fail_closed_claims`): this detects only
a token that matches the normalization below and whose SHA-256 is listed. A
term split across lines, inside a binary file, encoded, or written in a form
outside the token regex is NOT detected, so a clean run does not prove the
absence of a host term.

Normalization: the candidates of a line are every maximal match of
`[A-Za-z0-9]+(?:[-_.][A-Za-z0-9]+)*`, plus each `[A-Za-z0-9]+` part of a
match that contains a separator; each candidate is `casefold()`ed and hashed
as UTF-8.

Fail-closed on error: a missing or malformed hash file, an empty hash list,
a missing git, a failing git command or any unexpected exception is exit 2,
never a silent pass. A finding prints its location and the first 12 hex
digits of the digest, never the matched text or the line content.

invoked_by: Makefile#verify

Usage:
    python3 scripts/check_host_terms.py [--root PATH] [--hashes PATH]
    python3 scripts/check_host_terms.py --history REF [--root PATH] [--hashes PATH]
    python3 scripts/check_host_terms.py --hash < terms.txt

Exit codes:
    0 - no finding (tree/history), or digests printed (--hash)
    2 - a finding, or an error of any kind (see above)
"""

import argparse
import hashlib
import json
import logging
import re
import subprocess
import sys
from collections.abc import Iterable
from pathlib import Path

LOGGER = logging.getLogger("check_host_terms")

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_HASHES = REPO_ROOT / "config" / "host_term_hashes.json"
TOKEN_RE = re.compile(r"[A-Za-z0-9]+(?:[-_.][A-Za-z0-9]+)*")
PART_RE = re.compile(r"[A-Za-z0-9]+")
HEX64_RE = re.compile(r"[0-9a-f]{64}")
HUNK_RE = re.compile(r"^@@ -\d+(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")
BINARY_PROBE_BYTES = 8000
MESSAGE_PATH = "<message>"


class HostTermError(Exception):
    """Raised when a scan cannot be completed or its inputs are invalid."""


def token_digest(text: str) -> str:
    """Return the SHA-256 hex digest of a normalized token.

    Args:
        text: Token or whole term; stripped and `casefold()`ed before hashing.

    Returns:
        64 lowercase hex characters.
    """
    return hashlib.sha256(text.strip().casefold().encode("utf-8")).hexdigest()


def candidates(line: str) -> list[str]:
    """Return the token candidates of one line (see the module docstring).

    Args:
        line: One text line.

    Returns:
        Each maximal token, followed by its parts when it has a separator.
    """
    found: list[str] = []
    for match in TOKEN_RE.findall(line):
        found.append(match)
        parts = PART_RE.findall(match)
        if len(parts) > 1:
            found.extend(parts)
    return found


def scan_line(line: str, hashes: frozenset[str]) -> list[str]:
    """Return the distinct listed digests that match a candidate of the line.

    Args:
        line: One text line.
        hashes: The listed digests.

    Returns:
        Matching digests in order of first appearance.
    """
    matched: list[str] = []
    for candidate in candidates(line):
        digest = token_digest(candidate)
        if digest in hashes and digest not in matched:
            matched.append(digest)
    return matched


def format_finding(location: str, line_no: int, digest: str) -> str:
    """Format one finding without the matched text.

    Args:
        location: `path` (tree) or `sha:path` (history).
        line_no: 1-based line number.
        digest: Matching digest; only its first 12 hex digits are printed.

    Returns:
        The output line.
    """
    return f"{location}:{line_no}: host term (sha256 {digest[:12]})"


def scan_text(text: str, location: str, hashes: frozenset[str]) -> list[str]:
    """Scan every line of a text and format the findings.

    Args:
        text: Decoded file content.
        location: Location prefix of the findings.
        hashes: The listed digests.

    Returns:
        One formatted finding per matching digest per line.
    """
    findings: list[str] = []
    for line_no, line in enumerate(text.split("\n"), start=1):
        for digest in scan_line(line, hashes):
            findings.append(format_finding(location, line_no, digest))
    return findings


def load_hashes(path: Path) -> frozenset[str]:
    """Load and validate the hash file.

    Args:
        path: JSON file `{"algorithm": "sha256", "hashes": [...]}`.

    Returns:
        The set of listed digests.

    Raises:
        HostTermError: On a missing file, invalid JSON, wrong algorithm, a
            malformed entry or an empty list.
    """
    if not path.is_file():
        raise HostTermError(f"hash file not found: {path}")
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise HostTermError(f"hash file unreadable or invalid JSON: {path}") from exc
    if not isinstance(data, dict) or data.get("algorithm") != "sha256":
        raise HostTermError("hash file algorithm must be sha256")
    entries = data.get("hashes")
    if not isinstance(entries, list) or not entries:
        raise HostTermError("hash file has an empty or missing hashes list")
    for entry in entries:
        if not isinstance(entry, str) or not HEX64_RE.fullmatch(entry):
            raise HostTermError("hash file entry is not 64 lowercase hex characters")
    return frozenset(entries)


def run_git(root: Path, args: list[str]) -> bytes:
    """Run git at a root and return its stdout.

    Args:
        root: Repository root.
        args: Arguments after `git -C <root>`.

    Returns:
        Raw stdout bytes.

    Raises:
        HostTermError: When git is missing or exits non-zero.
    """
    try:
        done = subprocess.run(
            ["git", "-C", str(root), *args],
            capture_output=True,
            check=False,
        )
    except OSError as exc:
        raise HostTermError(f"git could not be run: {type(exc).__name__}") from exc
    if done.returncode != 0:
        reason = done.stderr.decode("utf-8", errors="replace").strip().split("\n")[0]
        raise HostTermError(f"git {args[0]} failed: {reason}")
    return done.stdout


def read_scannable(path: Path) -> str | None:
    """Read a tracked file as text unless it is absent or binary.

    Args:
        path: File to read.

    Returns:
        Decoded text, or None for a non-regular file or one with a NUL byte
        in its first 8000 bytes.

    Raises:
        HostTermError: When the file exists but cannot be read.
    """
    if not path.is_file():
        return None
    try:
        raw = path.read_bytes()
    except OSError as exc:
        raise HostTermError(f"file unreadable: {path}") from exc
    if b"\0" in raw[:BINARY_PROBE_BYTES]:
        return None
    return raw.decode("utf-8", errors="replace")


def scan_tree(
    root: Path, hashes: frozenset[str], skip: Path | None
) -> tuple[list[str], int]:
    """Scan every tracked file of the working tree.

    Args:
        root: Repository root.
        hashes: The listed digests.
        skip: Resolved path of the hash file, excluded from the scan.

    Returns:
        The findings and the number of files scanned.
    """
    out = run_git(root, ["ls-files", "-z"]).decode("utf-8", errors="replace")
    findings: list[str] = []
    scanned = 0
    for rel in filter(None, out.split("\0")):
        path = root / rel
        if skip is not None and path.resolve() == skip:
            continue
        text = read_scannable(path)
        if text is None:
            continue
        scanned += 1
        findings.extend(scan_text(text, rel, hashes))
    return findings, scanned


class HistoryScanner:
    """Stateful reader of `git log -p -U0` output; collects added-line findings."""

    def __init__(self, hashes: frozenset[str]) -> None:
        """Create a scanner.

        Args:
            hashes: The listed digests.
        """
        self.hashes = hashes
        self.findings: list[str] = []
        self.commit = ""
        self.path: str | None = None
        self.new_line = 0
        self.old_left = 0
        self.new_left = 0

    def feed(self, line: str) -> None:
        """Consume one output line.

        Args:
            line: One line of `git log -p` output, without its newline.
        """
        if (self.old_left > 0 or self.new_left > 0) and self._hunk_line(line):
            return
        self.old_left = self.new_left = 0
        if line.startswith("\x00"):
            self.commit = line[1:].strip()
            self.path = None
            return
        if line.startswith("+++ "):
            self.path = self._target_path(line[4:])
            return
        if line.startswith("@@ "):
            self._open_hunk(line)

    @staticmethod
    def _target_path(spec: str) -> str | None:
        """Return the path of a `+++` header, or None for `/dev/null`."""
        spec = spec.strip()
        if spec.startswith('"b/') and spec.endswith('"'):
            return spec[3:-1]
        return spec[2:] if spec.startswith("b/") else None

    def _open_hunk(self, line: str) -> None:
        """Read the line counts of a hunk header."""
        match = HUNK_RE.match(line)
        if match is None:
            return
        self.old_left = int(match.group(1) or 1)
        self.new_line = int(match.group(2))
        self.new_left = int(match.group(3) or 1)

    def _hunk_line(self, line: str) -> bool:
        """Consume a hunk body line; return False when the line is not one."""
        if line.startswith("+") and self.new_left > 0:
            self.new_left -= 1
            self._scan_added(line[1:])
            self.new_line += 1
            return True
        if line.startswith("-") and self.old_left > 0:
            self.old_left -= 1
            return True
        return line.startswith("\\")

    def _scan_added(self, text: str) -> None:
        """Scan one added line and record its findings."""
        if self.path is None:
            return
        for digest in scan_line(text, self.hashes):
            location = f"{self.commit}:{self.path}"
            self.findings.append(format_finding(location, self.new_line, digest))


def scan_messages(text: str, hashes: frozenset[str]) -> tuple[list[str], int]:
    """Scan commit messages from `git log --format=%x00%H%n%B` output.

    Args:
        text: Decoded log output.
        hashes: The listed digests.

    Returns:
        The findings and the number of commits seen.
    """
    findings: list[str] = []
    commit = ""
    commits = 0
    line_no = 0
    for line in text.split("\n"):
        if line.startswith("\x00"):
            commit = line[1:].strip()
            commits += 1
            line_no = 0
            continue
        line_no += 1
        location = f"{commit}:{MESSAGE_PATH}"
        for digest in scan_line(line, hashes):
            findings.append(format_finding(location, line_no, digest))
    return findings, commits


def scan_history(
    root: Path, ref: str, hashes: frozenset[str]
) -> tuple[list[str], int]:
    """Scan the added lines and the commit messages reachable from a ref.

    Args:
        root: Repository root.
        ref: Revision to walk back from.
        hashes: The listed digests.

    Returns:
        The findings and the number of commits scanned.

    Raises:
        HostTermError: When the ref is an option or git fails.
    """
    if ref.startswith("-"):
        raise HostTermError("history ref must not start with '-'")
    patch = ["log", "--format=%x00%H", "-p", "-U0", "--no-color", "--no-renames"]
    diff_out = run_git(root, [*patch, ref, "--"]).decode("utf-8", errors="replace")
    scanner = HistoryScanner(hashes)
    for line in diff_out.split("\n"):
        scanner.feed(line)
    msg_out = run_git(root, ["log", "--format=%x00%H%n%B", ref, "--"])
    messages, commits = scan_messages(msg_out.decode("utf-8", errors="replace"), hashes)
    return [*scanner.findings, *messages], commits


def hash_terms(lines: Iterable[str]) -> list[str]:
    """Digest each non-blank line as a whole term, never tokenizing.

    Args:
        lines: Terms, one per line.

    Returns:
        One digest per non-blank line, in input order.

    Raises:
        HostTermError: When no non-blank line was given.
    """
    digests = [token_digest(line) for line in lines if line.strip()]
    if not digests:
        raise HostTermError("--hash read no term from stdin")
    return digests


def parse_args(argv: list[str] | None) -> argparse.Namespace:
    """Parse the command line.

    Args:
        argv: Arguments, or None for `sys.argv`.

    Returns:
        The parsed namespace.
    """
    parser = argparse.ArgumentParser(description="Scan for host terms by SHA-256.")
    parser.add_argument("--root", type=Path, default=REPO_ROOT, help="repository root")
    parser.add_argument("--hashes", type=Path, default=DEFAULT_HASHES, help="hash file")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--history", metavar="REF", help="scan history reachable from REF")
    mode.add_argument("--hash", action="store_true", help="print digests of stdin terms")
    return parser.parse_args(argv)


def run(args: argparse.Namespace) -> int:
    """Execute the selected mode.

    Args:
        args: Parsed command line.

    Returns:
        The process exit code.
    """
    if args.hash:
        for digest in hash_terms(sys.stdin.read().split("\n")):
            print(digest)
        return 0
    hashes = load_hashes(args.hashes)
    root = args.root.resolve()
    if args.history is not None:
        findings, count = scan_history(root, args.history, hashes)
        unit = "commits"
    else:
        findings, count = scan_tree(root, hashes, args.hashes.resolve())
        unit = "files"
    for finding in findings:
        print(finding)
    if findings:
        return 2
    print(f"host terms: 0 findings in {count} {unit}")
    return 0


def main(argv: list[str] | None = None) -> int:
    """Run the scanner and map every failure to exit 2.

    Args:
        argv: Arguments, or None for `sys.argv`.

    Returns:
        The process exit code.
    """
    logging.basicConfig(stream=sys.stderr, format="check_host_terms: %(message)s")
    args = parse_args(argv)
    try:
        return run(args)
    except HostTermError as exc:
        LOGGER.error("%s", exc)
    except Exception as exc:  # noqa: BLE001 - total fault boundary: any failure is exit 2, logged
        LOGGER.error("unexpected %s", type(exc).__name__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
