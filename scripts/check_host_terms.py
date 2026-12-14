"""Scan the tracked tree or the git history for host terms, by SHA-256 only.

The plain text of a host term never enters the repository (`RA-15`). The
scanner hashes each normalized token of each line and compares the digest
with the local list `~/.config/agents/host_term_hashes.json` (`Path.home()`,
computed at call time; `--hashes` overrides it). The list lives outside every
repository on purpose (D22): the nucleus is public and installed by many
users, so it cannot know which names are host names, and a public list of
unsalted SHA-256 digests of guessable names would disclose the names it
protects. Each user creates and extends the list with `--add`.

Two sources of terms, joined (`D22`, `D-08`):

1. Derived terms, computed from local repositories without network access.
   In a host (`_mode.is_nucleus()` false) the host root is the parent of the
   framework root; its terms are that folder's name and the repository name of
   its `origin` remote (last path segment of the URL without `.git`). In the
   nucleus the host roots come from two places, and each root gives the same
   two terms: (a) each host of `.upstream_hosts.json` (read with `load_hosts`
   of `scripts/upstream_intake.py`), which is OPTIONAL: its `name`, and the
   root deduced from `outbox` (three directories above
   `docs/audits/UPSTREAM_OUTBOX.json`); an entry whose outbox has another tail,
   or whose root does not exist, is skipped and counted; (b) the hosts found by
   `discover_hosts`, which walks the parent of the framework root with
   `os.scandir`, three levels deep (the direct children of the parent are level
   1), follows no symlink and does not enter the framework root, a directory
   whose name starts with `.`, a directory of `SKIP_DIRS`, or a host already
   found. A directory is a host when a `url =` line of its `.gitmodules` names
   the same repository (compared with `casefold()`, so a fork under another
   owner counts) as the `origin` of the framework; without a framework `origin`
   nothing is found. LIMIT: a host more than three levels below the parent, or
   in a skipped directory, is NOT found; an unreadable directory or
   `.gitmodules` is skipped (debug log, no path printed).
2. The local list above, for names no repository holds (clients, domains).

Filter on derived terms: a term of fewer than 4 characters after `casefold()`,
a term in `COMMON_TERMS`, and the framework's own name (the repository name of
its `origin` plus its folder name without a leading dot) are dropped. Only
counts are printed (host mode `<n> derived, <m> listed, <k> hosts skipped`;
nucleus mode `<n> derived, <m> listed, <k> hosts skipped, <h> hosts found`),
never a term or a path. Standard library only, plus the sibling `upstream_intake`.

Claim, stated narrowly (`agents.md §1 fail_closed_claims`): this detects only
a token that matches the normalization below and whose SHA-256 is listed. A
term split across lines, inside a binary file, encoded, or written in a form
outside the token regex is NOT detected, so a clean run does not prove the
absence of a host term.

Normalization: the candidates of a line are every maximal match of
`[A-Za-z0-9]+(?:[-_.][A-Za-z0-9]+)*`, plus each `[A-Za-z0-9]+` part of a
match that contains a separator; each candidate is `casefold()`ed and hashed
as UTF-8.

`--history REF` scans four sources: the added lines (`<sha>:<path>:<line>`),
the commit messages (`<sha>:<message>:<line>`), the messages of every
annotated tag (`tag:<name>:<line>`) and the file path of each commit
(`<sha>:<path>:path:1`). A path that holds a listed token is printed with that
token replaced by `<host-term>`, so no output carries a name.

Fail-closed on error: an unreadable or malformed hash file, an empty hash
list, a missing git, a failing git command or any unexpected exception is exit 2,
never a silent pass. A finding prints its location and the first 12 hex
digits of the digest, never the matched text or the line content.

invoked_by: workflows/close_workflow.md#host_term_scan

Usage:
    python3 scripts/check_host_terms.py [--root PATH] [--hashes PATH]
    python3 scripts/check_host_terms.py --history REF [--root PATH] [--hashes PATH]
    python3 scripts/check_host_terms.py --file PATH [--hashes PATH]
    python3 scripts/check_host_terms.py --hash < terms.txt
    python3 scripts/check_host_terms.py --add [--hashes PATH] < terms.txt

Exit codes:
    0 - no finding (tree/history/file), digests printed (--hash), or terms added (--add)
    2 - a finding, or an error of any kind (see above)
    3 - no derived term and no local list: not measurable, no pass claimed
        (in the nucleus the message ends with `, <h> hosts found`)
"""

import argparse
import hashlib
import json
import logging
import os
import re
import stat
import subprocess
import sys
from collections.abc import Iterable
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _mode import is_nucleus
from _root import agents_root
from upstream_intake import OutboxError, load_hosts

LOGGER = logging.getLogger("check_host_terms")

REPO_ROOT = Path(__file__).resolve().parent.parent
NO_LOCAL_LIST = "host terms: not measurable, no term derived and no local list"
MIN_TERM_LENGTH = 4
OUTBOX_TAIL = ("docs", "audits", "UPSTREAM_OUTBOX.json")
DISCOVERY_DEPTH = 3
GITMODULES = ".gitmodules"
MAX_GITMODULES_BYTES = 1_000_000
SKIP_DIRS = frozenset({"node_modules", "venv", "__pycache__", "site-packages"})
SUBMODULE_URL_RE = re.compile(r"^\s*url\s*=\s*(\S.*?)\s*$", re.MULTILINE)
COMMON_TERMS = frozenset(
    {
        "app", "api", "web", "backend", "frontend", "server", "client",
        "core", "main", "docs", "site", "project", "agents",
    }
)
TOKEN_RE = re.compile(r"[A-Za-z0-9]+(?:[-_.][A-Za-z0-9]+)*")
PART_RE = re.compile(r"[A-Za-z0-9]+")
HEX64_RE = re.compile(r"[0-9a-f]{64}")
HUNK_RE = re.compile(r"^@@ -\d+(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")
BINARY_PROBE_BYTES = 8000
MESSAGE_PATH = "<message>"
TAG_PREFIX = "tag:"
PATH_KIND = "path"
REDACTED = "<host-term>"


class HostTermError(Exception):
    """Raised when a scan cannot be completed or its inputs are invalid."""


class NoLocalListError(HostTermError):
    """Raised when the local list does not exist (exit 3, not measurable)."""


def default_hashes_path() -> Path:
    """Return the per-user list path, computed at each call.

    Returns:
        `~/.config/agents/host_term_hashes.json` under the current `Path.home()`.
    """
    return Path.home() / ".config" / "agents" / "host_term_hashes.json"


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
        NoLocalListError: When nothing exists at the path.
        HostTermError: On a non-regular file, invalid JSON, wrong algorithm, a
            malformed entry or an empty list. No message contains the path.
    """
    if not path.exists():
        raise NoLocalListError(NO_LOCAL_LIST)
    if not path.is_file():
        raise HostTermError("hash file is not a regular file")
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise HostTermError("hash file unreadable or invalid JSON") from exc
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


def repo_name(url: str) -> str:
    """Return the repository name of a remote URL.

    Args:
        url: A remote such as `git@host:owner/repo.git` or
            `https://host/owner/repo.git`.

    Returns:
        The last path segment without a trailing `.git`.
    """
    segment = re.split(r"[/:\\]", url.strip().rstrip("/"))[-1]
    return segment.removesuffix(".git")


def origin_url(root: Path) -> str | None:
    """Read the `origin` URL of the repository at a root.

    Args:
        root: Directory to inspect.

    Returns:
        The URL, or None when there is no `origin` (git exit 1) or the
        directory is not a repository.

    Raises:
        HostTermError: When git is missing or fails in another way.
    """
    if not root.is_dir():
        return None
    try:
        done = subprocess.run(
            ["git", "-C", str(root), "config", "--get", "remote.origin.url"],
            capture_output=True,
            check=False,
        )
    except OSError as exc:
        raise HostTermError(f"git could not be run: {type(exc).__name__}") from exc
    if done.returncode == 1:
        return None
    if done.returncode != 0:
        raise HostTermError("git config failed while deriving host terms")
    return done.stdout.decode("utf-8", errors="replace").strip() or None


def root_terms(root: Path) -> list[str]:
    """Return the folder name and the `origin` repository name of a root.

    Args:
        root: A repository root.

    Returns:
        The folder name, then the repository name when `origin` exists.
    """
    terms = [root.name]
    url = origin_url(root)
    if url:
        terms.append(repo_name(url))
    return terms


def outbox_root(outbox: str) -> Path | None:
    """Deduce a host root from the path of its outbox.

    Args:
        outbox: The `outbox` value of a registry entry.

    Returns:
        The directory three levels above the outbox file, or None when the
        path does not end in `docs/audits/UPSTREAM_OUTBOX.json` or the root
        is not a directory.
    """
    path = Path(outbox).expanduser()
    if path.parts[-3:] != OUTBOX_TAIL:
        return None
    root = path.parents[2]
    return root.resolve() if root.is_dir() else None


def registry_hosts(registry_root: Path) -> tuple[list[str], list[Path], int]:
    """Read the nucleus registry through `upstream_intake.load_hosts`.

    Args:
        registry_root: Nucleus root holding `.upstream_hosts.json`.

    Returns:
        The host names, the deduced host roots and the number of skipped hosts.

    Raises:
        HostTermError: When the registry is malformed.
    """
    try:
        hosts = load_hosts(registry_root)
    except OutboxError as exc:
        raise HostTermError("host registry is malformed") from exc
    names: list[str] = []
    roots: list[Path] = []
    skipped = 0
    for host in hosts:
        names.append(host["name"])
        root = outbox_root(host["outbox"])
        if root is None:
            skipped += 1
        else:
            roots.append(root)
    return names, roots, skipped


def framework_terms(framework_root: Path) -> set[str]:
    """Return the casefolded names of the framework itself.

    Args:
        framework_root: The framework checkout.

    Returns:
        Its `origin` repository name and its folder name without a leading dot.
    """
    names = [*root_terms(framework_root), framework_root.name.removeprefix(".")]
    return {name.casefold() for name in names}


def child_dirs(directory: Path, own: Path) -> list[Path]:
    """List the subdirectories that the host walk may enter.

    Args:
        directory: The directory to list.
        own: The framework root, which is never entered.

    Returns:
        Sorted real directories (symlinks excluded) whose name does not start
        with `.` and is not in `SKIP_DIRS`. An unreadable directory gives an
        empty list and a debug log without its path.
    """
    try:
        with os.scandir(directory) as entries:
            found = [
                Path(entry.path)
                for entry in entries
                if entry.is_dir(follow_symlinks=False)
                and not entry.name.startswith(".")
                and entry.name not in SKIP_DIRS
            ]
    except OSError as exc:
        LOGGER.debug("directory skipped during host discovery: %s", type(exc).__name__)
        return []
    return sorted(child for child in found if child != own)


def is_host_dir(directory: Path, target: str) -> bool:
    """Tell whether the `.gitmodules` of a directory names the framework.

    Args:
        directory: Candidate host root.
        target: Casefolded repository name of the framework `origin`.

    Returns:
        True when a `url =` line has that repository name. A missing, non
        regular or unreadable `.gitmodules` gives False (unreadable: debug log
        without the path).
    """
    path = directory / GITMODULES
    try:
        if not stat.S_ISREG(path.lstat().st_mode):
            return False
        with path.open("rb") as handle:
            data = handle.read(MAX_GITMODULES_BYTES)
    except FileNotFoundError:
        return False
    except OSError as exc:
        LOGGER.debug("%s skipped during host discovery: %s", GITMODULES, type(exc).__name__)
        return False
    text = data.decode("utf-8", errors="replace")
    return any(repo_name(url).casefold() == target for url in SUBMODULE_URL_RE.findall(text))


def scan_level(
    directories: list[Path], own: Path, target: str
) -> tuple[list[Path], list[Path]]:
    """Split the children of some directories into hosts and directories to walk.

    Args:
        directories: The directories to list.
        own: The framework root, which is never entered.
        target: Casefolded repository name of the framework `origin`.

    Returns:
        The hosts found, then the other children (the next level).
    """
    hosts: list[Path] = []
    below: list[Path] = []
    for directory in directories:
        for child in child_dirs(directory, own):
            (hosts if is_host_dir(child, target) else below).append(child)
    return hosts, below


def discover_hosts(framework_root: Path) -> list[Path]:
    """Find the host repositories that list the framework as a submodule.

    The walk starts at the parent of the framework root and goes
    `DISCOVERY_DEPTH` levels down (the parent's children are level 1). A host
    outside those levels is not found. Nothing it logs or returns is printed.

    Args:
        framework_root: The framework checkout.

    Returns:
        The host roots, or an empty list when the framework has no `origin`.

    Raises:
        HostTermError: When git is missing or fails reading the `origin`.
    """
    url = origin_url(framework_root)
    if not url:
        return []
    target = repo_name(url).casefold()
    own = framework_root.resolve()
    hosts: list[Path] = []
    level = [own.parent]
    for _ in range(DISCOVERY_DEPTH):
        found, level = scan_level(level, own, target)
        hosts.extend(found)
    return hosts


def derive_names(
    mode: str, framework_root: Path, registry_root: Path
) -> tuple[list[str], int, int]:
    """Derive the kept host names from local repositories.

    The names are plain text: the caller MUST NOT print or log them.

    Args:
        mode: `"host"` or `"nucleus"`.
        framework_root: The framework checkout (`agents_root()`).
        registry_root: Nucleus root holding `.upstream_hosts.json`.

    Returns:
        The kept names in `casefold()` form sorted by their digest, the number
        of skipped registry hosts and the number of hosts found by
        `discover_hosts` (0 in host mode).

    Raises:
        HostTermError: On a malformed registry, missing git or a git failure.
    """
    names: list[str] = []
    skipped = 0
    found = 0
    if mode == "nucleus":
        names, roots, skipped = registry_hosts(registry_root)
        discovered = discover_hosts(framework_root)
        found = len(discovered)
        roots = [*roots, *discovered]
    else:
        roots = [framework_root.parent]
    for root in roots:
        names.extend(root_terms(root))
    excluded = framework_terms(framework_root) | COMMON_TERMS
    kept = {
        name.casefold() for name in names if len(name.casefold()) >= MIN_TERM_LENGTH
    }
    ordered = sorted(kept - excluded, key=token_digest)
    return ordered, skipped, found


def derive_terms(
    mode: str, framework_root: Path, registry_root: Path
) -> tuple[frozenset[str], int, int]:
    """Derive host-term digests from local repositories.

    Args:
        mode: `"host"` or `"nucleus"`.
        framework_root: The framework checkout (`agents_root()`).
        registry_root: Nucleus root holding `.upstream_hosts.json`.

    Returns:
        The digests of the kept terms, the number of skipped registry hosts
        and the number of hosts found by `discover_hosts` (0 in host mode).

    Raises:
        HostTermError: On a malformed registry, missing git or a git failure.
    """
    names, skipped, found = derive_names(mode, framework_root, registry_root)
    return frozenset(token_digest(n) for n in names), skipped, found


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


def scan_tag_messages(root: Path, hashes: frozenset[str]) -> list[str]:
    """Scan the messages of the annotated tags of the repository.

    Args:
        root: Repository root.
        hashes: The listed digests.

    Returns:
        The findings, located at `tag:<name>`.
    """
    fmt = "--format=%00%(objecttype)%00%(refname:lstrip=2)%00%(contents)"
    out = run_git(root, ["for-each-ref", fmt, "refs/tags"])
    fields = out.decode("utf-8", errors="replace").split("\0")[1:]
    findings: list[str] = []
    for index in range(0, len(fields) - 2, 3):
        kind, name, contents = fields[index : index + 3]
        if kind == "tag":
            findings.extend(scan_text(contents, f"{TAG_PREFIX}{name}", hashes))
    return findings


def redact_path(path: str, hashes: frozenset[str]) -> str:
    """Replace each listed candidate inside a path, so a finding prints no name.

    Args:
        path: A file path of a commit.
        hashes: The listed digests.

    Returns:
        The path with every whole token or part whose digest is listed
        replaced by `REDACTED`.
    """

    def part(match: re.Match[str]) -> str:
        return REDACTED if token_digest(match.group()) in hashes else match.group()

    def token(match: re.Match[str]) -> str:
        if token_digest(match.group()) in hashes:
            return REDACTED
        return PART_RE.sub(part, match.group())

    return TOKEN_RE.sub(token, path)


def scan_paths(root: Path, ref: str, hashes: frozenset[str]) -> list[str]:
    """Scan the file paths touched by each commit reachable from a ref.

    Args:
        root: Repository root.
        ref: Revision to walk back from.
        hashes: The listed digests.

    Returns:
        The findings, located at `<sha>:<path>:path` with the path redacted.
    """
    args = ["log", "--format=%x01%H", "--name-only", "-z", "--no-renames", ref, "--"]
    out = run_git(root, args).decode("utf-8", errors="replace")
    findings: list[str] = []
    commit = ""
    for piece in out.split("\0"):
        piece = piece.removeprefix("\n")
        if piece.startswith("\x01"):
            commit = piece[1:].strip()
            continue
        findings.extend(scan_path(commit, piece, hashes))
    return findings


def scan_path(commit: str, path: str, hashes: frozenset[str]) -> list[str]:
    """Format the findings of one commit path, with the path redacted.

    Args:
        commit: Full SHA of the commit.
        path: A file path touched by the commit.
        hashes: The listed digests.

    Returns:
        One finding per matching digest, located at `<sha>:<path>:path`.
    """
    location = f"{commit}:{redact_path(path, hashes)}:{PATH_KIND}"
    return [format_finding(location, 1, d) for d in scan_line(path, hashes)]


def scan_history(
    root: Path, ref: str, hashes: frozenset[str]
) -> tuple[list[str], int]:
    """Scan added lines, messages, tag messages and paths reachable from a ref.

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
    tags = scan_tag_messages(root, hashes)
    paths = scan_paths(root, ref, hashes)
    return [*scanner.findings, *messages, *tags, *paths], commits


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


def write_hashes(path: Path, digests: list[str]) -> None:
    """Write the list atomically with mode 0600, creating its directory.

    Args:
        path: Destination list file.
        digests: All digests to store, in order.
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    body = json.dumps({"algorithm": "sha256", "hashes": digests}, indent=2) + "\n"
    tmp = path.with_name(path.name + ".tmp")
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as handle:
        handle.write(body)
    os.chmod(tmp, 0o600)
    os.replace(tmp, path)


def add_terms(path: Path, lines: Iterable[str]) -> int:
    """Append the digests of the given terms to the list.

    The existing list is loaded first, so a malformed one raises before any
    write and stays byte-identical.

    Args:
        path: The list file; created when absent.
        lines: Terms, one per line; blank lines are ignored.

    Returns:
        The number of digests added (duplicates are not added).

    Raises:
        HostTermError: On no term, or an existing list that cannot be loaded.
    """
    terms = [line for line in lines if line.strip()]
    if not terms:
        raise HostTermError("--add read no term from stdin")
    try:
        stored = list(load_hashes(path))
    except NoLocalListError:
        stored = []
    known = set(stored)
    added = 0
    for term in terms:
        digest = token_digest(term)
        if digest not in known:
            known.add(digest)
            stored.append(digest)
            added += 1
    if added:
        write_hashes(path, stored)
    return added


def scan_file(
    path: Path, hashes: frozenset[str], skip: Path
) -> tuple[list[str], int]:
    """Scan one file.

    Args:
        path: File to scan.
        hashes: The listed digests.
        skip: Resolved path of the hash file, excluded from the scan.

    Returns:
        The findings and the number of files scanned (0 or 1).

    Raises:
        HostTermError: When the path is not a readable regular file.
    """
    if not path.is_file():
        raise HostTermError("--file path is not a readable regular file")
    if path.resolve() == skip:
        return [], 0
    text = read_scannable(path)
    if text is None:
        return [], 0
    return scan_text(text, str(path), hashes), 1


def parse_args(argv: list[str] | None) -> argparse.Namespace:
    """Parse the command line.

    Args:
        argv: Arguments, or None for `sys.argv`.

    Returns:
        The parsed namespace.
    """
    parser = argparse.ArgumentParser(description="Scan for host terms by SHA-256.")
    parser.add_argument("--root", type=Path, default=REPO_ROOT, help="repository root")
    parser.add_argument(
        "--hashes", type=Path, default=default_hashes_path(), help="hash file"
    )
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--history", metavar="REF", help="scan history reachable from REF")
    mode.add_argument("--hash", action="store_true", help="print digests of stdin terms")
    mode.add_argument("--add", action="store_true", help="add stdin terms to the list")
    mode.add_argument("--file", type=Path, metavar="PATH", help="scan one file")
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
    if args.add:
        print(add_terms(args.hashes, sys.stdin.read().split("\n")))
        return 0
    try:
        listed = load_hashes(args.hashes)
    except NoLocalListError:
        listed = frozenset()
    mode = "nucleus" if is_nucleus() else "host"
    derived, skipped, found = derive_terms(mode, agents_root(), agents_root())
    hashes = listed | derived
    found_text = f", {found} hosts found" if mode == "nucleus" else ""
    if not hashes:
        raise NoLocalListError(NO_LOCAL_LIST + found_text)
    root = args.root.resolve()
    if args.file is not None:
        findings, count = scan_file(args.file, hashes, args.hashes.resolve())
        unit = "files"
    elif args.history is not None:
        findings, count = scan_history(root, args.history, hashes)
        unit = "commits"
    else:
        findings, count = scan_tree(root, hashes, args.hashes.resolve())
        unit = "files"
    for finding in findings:
        print(finding)
    if not findings:
        print(f"host terms: 0 findings in {count} {unit}")
    print(
        f"host terms: {len(derived)} derived, {len(listed)} listed, "
        f"{skipped} hosts skipped{found_text}"
    )
    return 2 if findings else 0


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
    except NoLocalListError as exc:
        print(str(exc))
        return 3
    except HostTermError as exc:
        LOGGER.error("%s", exc)
    except Exception as exc:  # noqa: BLE001 - total fault boundary: any failure is exit 2, logged
        LOGGER.error("unexpected %s", type(exc).__name__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
