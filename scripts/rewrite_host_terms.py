"""Rewrite host names out of the history of a bare mirror (Sprint 060 `D-13`, `D23`).

The plain text of a host name never enters the repository (`RA-15`), and this
script never prints one: it prints counts, SHAs, branch names without a term and
exit codes. The names come from `derive_names` of `scripts/check_host_terms.py`
in nucleus mode (framework root = this checkout); the local list of digests
(`~/.config/agents/host_term_hashes.json`) feeds only the re-scan and the counts,
because a digest cannot be turned back into a replacement.

Steps, in order (each failure is exit 2, `ADR-0032`):

1. `--repo` must be a bare repository; `--bundle-out` requires `--control-bundle`.
2. Names: none derived is exit 3 (`not measurable`, no pass claimed). Prints the
   number of names and the number of listed digests that cannot be rewritten.
3. A `0600` replacement file in `$TMPDIR` (one `regex:(?i)(?<![A-Za-z0-9])<name>
   (?![A-Za-z0-9])==>host-<n>` line per name, `n` in digest order) is given to
   `git-filter-repo --replace-text` and `--replace-message`; it is deleted in a
   `finally`. A copy of the mirror made before the rewrite keeps the old objects
   for the comparison of step 5 and is deleted in the same `finally`.
4. In a non-bare clone of the rewritten mirror, every SHA citation (7 to 40
   lowercase hex characters between non-alphanumeric characters) of a tracked
   text file is translated through the `commit-map`. A prefix that matches
   more than one old commit is left and counted; a hexadecimal that matches
   none is left untouched. The translation commit
   `docs: translate commit citations after the history rewrite #<sprint-id>` is
   created on `main` and pushed back to the mirror (no commit when no citation
   changed).
5. Every line that differs between the old `main` and the new `main` must be the
   old line after the `host-<n>` replacements, with each SHA token either equal
   or the translation of the old one; any other change is exit 2.
6. The union of the history of `main` and of every tag is re-scanned with the
   functions of `check_host_terms.py` (`scan_history`); a tag whose commit is an
   ancestor of another scanned tip is skipped because its history is a subset.
   Any finding is exit 2.
7. `make verify` runs in the non-bare clone (nucleus mode) and, with
   `--control-bundle`, in a clone of that bundle; either exit other than `0` is
   exit 2. Their output is never printed.
8. Prints the old SHAs of the rewritten commits that held a term as one
   `--contains <sha> --contains <sha> ...` line, the `## [X.Y.Z]` versions of
   `CHANGELOG.md` whose section changed by the replacement (translation commit
   excluded), and the name of each branch other than `main` with a rewritten
   commit; a branch whose name holds a term is only counted (`hidden`).
9. `--bundle-out` writes `main` (`HEAD` on `main`) and the tags, runs
   `git bundle verify` on it and prints its SHA-256 and the new `main` SHA.

Claim, stated narrowly (`agents.md §1 fail_closed_claims`): file paths, author
and committer names, binary content that is not decodable as text and anything
outside git are NOT rewritten. A path that holds a name is not renamed: the
re-scan of step 6 reports it and the run exits 2.

invoked_by: workflows/deployment_workflow.md#history_host_rewrite

Usage:
    python3 scripts/rewrite_host_terms.py --repo MIRROR.git --sprint-id ID
        [--filter-repo BIN] [--bundle-out FILE --control-bundle FILE]

Exit codes:
    0 - rewritten, checked and (with --bundle-out) bundled
    2 - any failure or failed check, or a failed control
    3 - no host name derived: nothing to rewrite, not measurable
"""

import argparse
import contextlib
import hashlib
import logging
import os
import re
import shutil
import subprocess
import sys
import tempfile
from collections.abc import Iterator
from dataclasses import dataclass, field
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_host_terms as cht
from _root import agents_root

LOGGER = logging.getLogger("rewrite_host_terms")

MAKE_COMMAND: list[str] = ["make"]
MAKE_TIMEOUT_SECONDS = 1800
GIT_SAFE = [
    "-c", "core.hooksPath=/dev/null",
    "-c", "core.fsmonitor=false",
    "-c", "commit.gpgsign=false",
]
MAIN_REF = "refs/heads/main"
OLD_MAIN_REF = "refs/old/main"
OLD_MIRROR = "old.git"
TRANSLATION_SUBJECT = "docs: translate commit citations after the history rewrite"
IDENTITY_FALLBACK = {"user.name": "rewrite-host-terms", "user.email": "noreply@example.invalid"}
SPRINT_ID_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9-]*")
SHA_RE = re.compile(r"(?<![0-9A-Za-z])[0-9a-f]{7,40}(?![0-9A-Za-z])")
SHA_SPLIT_RE = re.compile(r"((?<![0-9A-Za-z])[0-9a-f]{7,40}(?![0-9A-Za-z]))")
FULL_SHA_RE = re.compile(r"[0-9a-f]{40}")
COMMIT_LOCATION_RE = re.compile(r"^([0-9a-f]{40}):")
SECTION_RE = re.compile(r"^## \[([^\]]+)\]", re.MULTILINE)
ZERO_SHA = "0" * 40
SHA_PREFIX_INDEX = 7
CHANGELOG = "CHANGELOG.md"
BINARY_PROBE_BYTES = 8000
MAX_FINDINGS_PRINTED = 20
NOT_MEASURABLE = "host names: not measurable, no name derived, nothing to rewrite"
HEADER_VIOLATIONS = (
    "Binary files", "GIT binary patch", "new file mode", "deleted file mode",
    "old mode", "new mode", "rename ", "copy ", "similarity", "dissimilarity",
)


class RewriteError(Exception):
    """Raised for any failure or failed check; the message never holds a name."""


class NotMeasurableError(Exception):
    """Raised when no host name is derived (exit 3)."""


@dataclass(frozen=True)
class Terms:
    """The names to rewrite and the digests the re-scan compares."""

    names: list[str]
    patterns: list["re.Pattern[str]"]
    hashes: frozenset[str]
    unrewritable: int


@dataclass(frozen=True)
class CommitIndex:
    """The `commit-map` and its grouping by the first 7 characters of the old SHA."""

    mapping: dict[str, str]
    groups: dict[str, list[str]]


@dataclass
class Job:
    """Everything one run needs."""

    repo: Path
    workdir: Path
    terms: Terms
    sprint_id: str
    filter_bin: str
    control_bundle: Path | None
    bundle_out: Path | None


@dataclass
class HistoryChange:
    """What the mirror looked like before and after `git-filter-repo`."""

    old_main: str
    old_heads: dict[str, str]
    new_heads: dict[str, str]
    term_commits: list[str]
    index: CommitIndex
    changelog_changed: list[str] = field(default_factory=list)


@dataclass
class CloneState:
    """The non-bare clone of the rewritten mirror after the translation."""

    path: Path
    translated: int
    ambiguous: int
    commit: str | None


def run_git(
    cwd: Path, args: list[str], config: tuple[str, ...] = ()
) -> str:
    """Run git in a directory and return its stdout.

    Hooks, fsmonitor and signing are disabled for every call. The failure message
    holds the subcommand and the exit code only, never git's stderr (it can
    echo a ref or path that holds a name).

    Args:
        cwd: Directory passed to `git -C`.
        args: Arguments after `git -C <cwd>`.
        config: Extra `key=value` pairs passed as `-c key=value`.

    Returns:
        Decoded stdout (surrogateescape keeps undecodable bytes reversible).

    Raises:
        RewriteError: When git cannot run or exits non-zero.
    """
    extra = [item for pair in config for item in ("-c", pair)]
    command = ["git", *GIT_SAFE, *extra, "-C", str(cwd), *args]
    try:
        done = subprocess.run(command, capture_output=True, check=False)
    except OSError as exc:
        raise RewriteError(f"git {args[0]} could not run: {type(exc).__name__}") from exc
    if done.returncode != 0:
        raise RewriteError(f"git {args[0]} failed with exit {done.returncode}")
    return done.stdout.decode("utf-8", errors="surrogateescape")


def name_regex(name: str) -> str:
    """Return the pattern that matches a name as a whole token, case-insensitively.

    Args:
        name: One derived name.

    Returns:
        The regular expression body (without the `regex:` prefix).
    """
    return rf"(?<![A-Za-z0-9]){re.escape(name)}(?![A-Za-z0-9])"


def replacement_lines(names: list[str]) -> list[str]:
    """Build the lines of the `git-filter-repo` replacement file.

    Args:
        names: Names in digest order.

    Returns:
        One `regex:(?i)<pattern>==>host-<n>` line per name, `n` from 1.
    """
    return [
        f"regex:(?i){name_regex(name)}==>host-{number}"
        for number, name in enumerate(names, start=1)
    ]


def apply_names(text: str, patterns: list["re.Pattern[str]"]) -> str:
    """Apply the replacements in file order, as `git-filter-repo` does.

    Args:
        text: A line or a document.
        patterns: Compiled name patterns in digest order.

    Returns:
        The text with each match replaced by `host-<n>`.
    """
    for number, pattern in enumerate(patterns, start=1):
        text = pattern.sub(f"host-{number}", text)
    return text


def build_terms(names: list[str], listed: frozenset[str]) -> Terms:
    """Validate the names and compile their patterns.

    Args:
        names: Derived names in `casefold()` form, digest order.
        listed: Digests of the local list.

    Returns:
        The `Terms` of the run.

    Raises:
        RewriteError: When a name cannot be written in a replacement file.
    """
    for name in names:
        if "\n" in name or "\r" in name or "==>" in name:
            raise RewriteError("a derived name cannot be written in a replacement file")
    patterns = [re.compile(f"(?i){name_regex(n)}", re.ASCII) for n in names]
    own = frozenset(cht.token_digest(n) for n in names)
    return Terms(names, patterns, own | listed, len(listed - own))


def load_terms() -> Terms:
    """Derive the names (nucleus mode) and read the local list.

    Returns:
        The `Terms` of the run.

    Raises:
        NotMeasurableError: When no name is derived.
        RewriteError: When the derivation or the list fails.
    """
    root = agents_root()
    try:
        names, _, _ = cht.derive_names("nucleus", root, root)
        try:
            listed = cht.load_hashes(cht.default_hashes_path())
        except cht.NoLocalListError:
            listed = frozenset()
    except cht.HostTermError as exc:
        raise RewriteError("host names or the local list could not be read") from exc
    if not names:
        raise NotMeasurableError(NOT_MEASURABLE)
    return build_terms(names, listed)


@contextlib.contextmanager
def replacement_file(names: list[str]) -> Iterator[Path]:
    """Create the `0600` replacement file in `$TMPDIR` and delete it afterwards.

    Args:
        names: Names in digest order.

    Yields:
        The path of the file.
    """
    fd, raw = tempfile.mkstemp(prefix="host-replacements-", suffix=".txt")
    path = Path(raw)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write("\n".join(replacement_lines(names)) + "\n")
        os.chmod(path, 0o600)
        yield path
    finally:
        path.unlink(missing_ok=True)


def run_filter_repo(binary: str, repo: Path, names: list[str]) -> None:
    """Run `git-filter-repo` on the bare mirror with both replacement options.

    Args:
        binary: Path of the `git-filter-repo` executable.
        repo: The bare mirror (the working directory of the tool).
        names: Names in digest order.

    Raises:
        RewriteError: When the tool cannot run or exits non-zero.
    """
    with replacement_file(names) as path:
        command = [
            binary, "--force", "--replace-text", str(path), "--replace-message", str(path),
        ]
        try:
            done = subprocess.run(command, cwd=repo, capture_output=True, check=False)
        except OSError as exc:
            raise RewriteError(f"git-filter-repo could not run: {type(exc).__name__}") from exc
    if done.returncode != 0:
        raise RewriteError(f"git-filter-repo failed with exit {done.returncode}")


def read_commit_map(repo: Path) -> CommitIndex:
    """Read `filter-repo/commit-map` of the rewritten mirror.

    Args:
        repo: The bare mirror.

    Returns:
        The index of old SHA to new SHA.

    Raises:
        RewriteError: When the file is unreadable or holds no pair.
    """
    try:
        text = (repo / "filter-repo" / "commit-map").read_text(encoding="ascii")
    except (OSError, UnicodeDecodeError) as exc:
        raise RewriteError("commit-map unreadable") from exc
    mapping: dict[str, str] = {}
    for line in text.splitlines()[1:]:
        parts = line.split()
        if len(parts) == 2 and all(FULL_SHA_RE.fullmatch(p) for p in parts):
            mapping[parts[0]] = parts[1]
    if not mapping:
        raise RewriteError("commit-map holds no commit")
    groups: dict[str, list[str]] = {}
    for old in mapping:
        groups.setdefault(old[:SHA_PREFIX_INDEX], []).append(old)
    return CommitIndex(mapping, groups)


def translate_token(token: str, index: CommitIndex) -> tuple[str, str]:
    """Translate one SHA citation through the commit-map.

    Args:
        token: 7 to 40 lowercase hexadecimal characters.
        index: The commit-map index.

    Returns:
        The replacement and a status: `none` (no old commit or an unchanged one),
        `ambiguous` (several old commits, or a pruned one) or `translated`.
    """
    olds = [o for o in index.groups.get(token[:SHA_PREFIX_INDEX], []) if o.startswith(token)]
    if not olds:
        return token, "none"
    if len(olds) > 1:
        return token, "ambiguous"
    new = index.mapping[olds[0]]
    if new == olds[0]:
        return token, "none"
    if new == ZERO_SHA:
        return token, "ambiguous"
    return new[: len(token)], "translated"


def translate_text(text: str, index: CommitIndex) -> tuple[str, int, int]:
    """Translate every SHA citation of a text.

    Args:
        text: Decoded file content.
        index: The commit-map index.

    Returns:
        The new text, the number translated and the number left ambiguous.
    """
    counts = {"translated": 0, "ambiguous": 0}

    def swap(match: re.Match[str]) -> str:
        new, status = translate_token(match.group(), index)
        if status in counts:
            counts[status] += 1
        return new

    return SHA_RE.sub(swap, text), counts["translated"], counts["ambiguous"]


def read_text_file(path: Path) -> str | None:
    """Read a tracked file as strict UTF-8 text.

    Args:
        path: File to read.

    Returns:
        The text, or None for a symlink, a non-regular file, a file with a NUL
        byte in its first 8000 bytes or one that is not valid UTF-8.
    """
    if path.is_symlink() or not path.is_file():
        return None
    raw = path.read_bytes()
    if b"\0" in raw[:BINARY_PROBE_BYTES]:
        return None
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        return None


def translate_tree(clone: Path, index: CommitIndex) -> tuple[list[str], int, int]:
    """Translate the SHA citations of every tracked text file of a clone.

    Args:
        clone: Non-bare clone, `main` checked out.
        index: The commit-map index.

    Returns:
        The changed paths, the number translated and the number left ambiguous.
    """
    listing = run_git(clone, ["ls-files", "-z"]).split("\0")
    changed: list[str] = []
    translated = ambiguous = 0
    for rel in filter(None, listing):
        text = read_text_file(clone / rel)
        if text is None:
            continue
        new, done, left = translate_text(text, index)
        translated += done
        ambiguous += left
        if new != text:
            (clone / rel).write_bytes(new.encode("utf-8"))
            changed.append(rel)
    return changed, translated, ambiguous


def identity_config(clone: Path) -> tuple[str, ...]:
    """Return `-c` pairs for a commit identity the clone lacks.

    Args:
        clone: Non-bare clone.

    Returns:
        `key=value` pairs for `user.name` and `user.email` when git has none.
    """
    pairs: list[str] = []
    for key, fallback in IDENTITY_FALLBACK.items():
        try:
            done = subprocess.run(
                ["git", "-C", str(clone), "config", "--get", key],
                capture_output=True, check=False,
            )
        except OSError as exc:
            raise RewriteError(f"git config could not run: {type(exc).__name__}") from exc
        if done.returncode != 0 or not done.stdout.strip():
            pairs.append(f"{key}={fallback}")
    return tuple(pairs)


def commit_translation(clone: Path, files: list[str], sprint_id: str) -> str:
    """Commit the translated files on `main` and push the commit to the mirror.

    Args:
        clone: Non-bare clone, `main` checked out, `origin` = the mirror.
        files: Paths changed by the translation.
        sprint_id: Sprint identifier for the `#<id>` suffix.

    Returns:
        The SHA of the translation commit.
    """
    run_git(clone, ["add", "--", *files])
    message = f"{TRANSLATION_SUBJECT} #{sprint_id}"
    run_git(clone, ["commit", "-q", "-m", message], config=identity_config(clone))
    run_git(clone, ["push", "-q", "origin", f"HEAD:{MAIN_REF}"])
    return run_git(clone, ["rev-parse", "HEAD"]).strip()


def branch_tips(repo: Path) -> dict[str, str]:
    """Map each local branch name of a repository to its tip.

    Args:
        repo: The repository.

    Returns:
        Branch name (without `refs/heads/`) to commit SHA.
    """
    out = run_git(repo, ["for-each-ref", "--format=%(refname)%00%(objectname)", "refs/heads"])
    tips: dict[str, str] = {}
    for line in filter(None, out.split("\n")):
        ref, sha = line.split("\0")
        tips[ref.removeprefix("refs/heads/")] = sha
    return tips


def commit_tips(repo: Path, selectors: list[str]) -> list[str]:
    """Return the commits the selectors name that no other of them reaches.

    Args:
        repo: The repository.
        selectors: `rev-list` selectors such as `--branches` or `--tags`.

    Returns:
        Commit SHAs; an ancestor of another tip is dropped because its history
        is a subset of that tip's history.
    """
    listed = run_git(repo, ["rev-list", "--no-walk=unsorted", *selectors]).split()
    if not listed:
        return []
    return run_git(repo, ["merge-base", "--independent", *listed]).split()


def scan_tips(repo: Path, tips: list[str], hashes: frozenset[str]) -> list[str]:
    """Scan the history reachable from each tip and join the findings.

    Args:
        repo: The repository.
        tips: Commit SHAs.
        hashes: The digests to look for.

    Returns:
        The distinct findings in order of first appearance.

    Raises:
        RewriteError: When a scan fails.
    """
    found: dict[str, None] = {}
    for tip in tips:
        try:
            findings, _ = cht.scan_history(repo, tip, hashes)
        except cht.HostTermError as exc:
            raise RewriteError("history scan failed") from exc
        found.update(dict.fromkeys(findings))
    return list(found)


def commits_with_terms(repo: Path, hashes: frozenset[str]) -> list[str]:
    """List the commits whose added lines, message or paths hold a term.

    Args:
        repo: The repository before the rewrite.
        hashes: The digests to look for.

    Returns:
        Sorted full SHAs.
    """
    tips = commit_tips(repo, ["--branches", "--tags"])
    found: set[str] = set()
    for finding in scan_tips(repo, tips, hashes):
        match = COMMIT_LOCATION_RE.match(finding)
        if match:
            found.add(match.group(1))
    return sorted(found)


def show_file(repo: Path, ref: str, path: str) -> str:
    """Read a file at a revision.

    Args:
        repo: The repository.
        ref: Revision.
        path: Repository path.

    Returns:
        The content, or an empty string when the file does not exist there.
    """
    try:
        return run_git(repo, ["show", f"{ref}:{path}"])
    except RewriteError:
        LOGGER.debug("%s absent at a revision", path)
        return ""


def changelog_sections(text: str) -> dict[str, str]:
    """Split a changelog at its `## [version]` headings.

    Args:
        text: The changelog.

    Returns:
        Version label to the text of its section.
    """
    matches = list(SECTION_RE.finditer(text))
    sections: dict[str, str] = {}
    for position, match in enumerate(matches):
        end = matches[position + 1].start() if position + 1 < len(matches) else len(text)
        sections[match.group(1)] = text[match.start() : end]
    return sections


def changed_changelog_versions(old_repo: Path, old_main: str, repo: Path) -> list[str]:
    """List the changelog versions whose section differs after the rewrite.

    Args:
        old_repo: The copy of the mirror made before the rewrite.
        old_main: SHA of the old `main`.
        repo: The rewritten mirror (`main` before the translation commit).

    Returns:
        Version labels in the order of the old changelog.
    """
    before = changelog_sections(show_file(old_repo, old_main, CHANGELOG))
    after = changelog_sections(show_file(repo, MAIN_REF, CHANGELOG))
    return [version for version, text in before.items() if after.get(version) != text]


def rewrite_history(job: Job) -> HistoryChange:
    """Copy the mirror, record what the old history held and run the rewrite.

    Args:
        job: The run.

    Returns:
        The before and after facts the later steps need.
    """
    old_repo = job.workdir / OLD_MIRROR
    shutil.copytree(job.repo, old_repo, symlinks=True)
    old_main = run_git(job.repo, ["rev-parse", "--verify", MAIN_REF]).strip()
    old_heads = branch_tips(job.repo)
    term_commits = commits_with_terms(job.repo, job.terms.hashes)
    run_filter_repo(job.filter_bin, job.repo, job.terms.names)
    change = HistoryChange(
        old_main, old_heads, branch_tips(job.repo), term_commits, read_commit_map(job.repo)
    )
    change.changelog_changed = changed_changelog_versions(old_repo, old_main, job.repo)
    return change


def prepare_clone(job: Job, change: HistoryChange) -> CloneState:
    """Clone the rewritten mirror, translate the citations and push the commit.

    Args:
        job: The run.
        change: The result of `rewrite_history`.

    Returns:
        The state of the clone.
    """
    path = job.workdir / "work"
    run_git(job.workdir, ["clone", "-q", "--branch", "main", str(job.repo), str(path)])
    files, translated, ambiguous = translate_tree(path, change.index)
    commit = commit_translation(path, files, job.sprint_id) if files else None
    return CloneState(path, translated, ambiguous, commit)


class DiffChecker:
    """Check that each changed line is a name replacement or a SHA translation."""

    def __init__(self, patterns: list["re.Pattern[str]"], index: CommitIndex) -> None:
        """Create a checker.

        Args:
            patterns: Compiled name patterns in digest order.
            index: The commit-map index.
        """
        self.patterns = patterns
        self.index = index
        self.checked = 0
        self.violations = 0
        self.removed: list[str] = []
        self.added: list[str] = []
        self.in_hunk = False

    def feed(self, line: str) -> None:
        """Consume one line of `git diff -U0` output.

        Args:
            line: One output line without its newline.
        """
        if line.startswith("diff --git "):
            self.flush()
            self.in_hunk = False
            return
        if line.startswith("@@ "):
            self.flush()
            self.in_hunk = True
            return
        if not self.in_hunk:
            self.violations += line.startswith(HEADER_VIOLATIONS)
            return
        if line.startswith("-"):
            self.removed.append(line[1:])
        if line.startswith("+"):
            self.added.append(line[1:])

    def flush(self) -> None:
        """Check the removed and added lines of the hunk just closed."""
        removed, added = self.removed, self.added
        self.removed, self.added = [], []
        if len(removed) != len(added):
            self.violations += 1
            return
        for old, new in zip(removed, added):
            self.checked += 1
            self.violations += not self.line_ok(old, new)

    def line_ok(self, old: str, new: str) -> bool:
        """Tell whether a new line is the old line after the allowed changes.

        Args:
            old: The removed line.
            new: The added line.

        Returns:
            True when the lines differ only by `host-<n>` replacements and by
            SHA tokens replaced with their translation.
        """
        expected = apply_names(old, self.patterns)
        if expected == new:
            return True
        left = SHA_SPLIT_RE.split(expected)
        right = SHA_SPLIT_RE.split(new)
        if len(left) != len(right):
            return False
        return all(
            (translate_token(x, self.index)[0] if position % 2 else x) == y
            for position, (x, y) in enumerate(zip(left, right))
        )


def check_changed_lines(job: Job, change: HistoryChange, clone: CloneState) -> int:
    """Compare the old `main` with the final `main` line by line.

    Args:
        job: The run.
        change: The result of `rewrite_history`.
        clone: The clone holding the final `main`.

    Returns:
        The number of lines checked.

    Raises:
        RewriteError: When any change is not a replacement or a translation.
    """
    old_repo = job.workdir / OLD_MIRROR
    run_git(clone.path, ["fetch", "-q", str(old_repo), f"{MAIN_REF}:{OLD_MAIN_REF}"])
    diff = run_git(
        clone.path,
        ["diff", "--no-renames", "--no-color", "--no-ext-diff", "--no-textconv", "--text",
         "-U0", OLD_MAIN_REF, "HEAD", "--"],
    )
    checker = DiffChecker(job.terms.patterns, change.index)
    for line in diff.split("\n"):
        checker.feed(line)
    checker.flush()
    if checker.violations:
        raise RewriteError(
            f"{checker.violations} change(s) are not a host-<n> replacement or a translated SHA"
        )
    return checker.checked


def rescan(job: Job) -> None:
    """Re-scan `main` and every tag of the rewritten mirror.

    Args:
        job: The run.

    Raises:
        RewriteError: On any finding (the first ones are printed, redacted).
    """
    tips = commit_tips(job.repo, [MAIN_REF, "--tags"])
    findings = scan_tips(job.repo, tips, job.terms.hashes)
    for finding in findings[:MAX_FINDINGS_PRINTED]:
        print(finding)
    if findings:
        raise RewriteError(f"re-scan found {len(findings)} host term finding(s)")
    print(f"re-scan: 0 findings in {len(tips)} tip(s) of main and tags")


def run_make_verify(directory: Path, filter_bin: str) -> int:
    """Run `make verify` in a clone and discard its output.

    Args:
        directory: A non-bare clone.
        filter_bin: The `git-filter-repo` path handed to `make` as `FILTER_REPO_BIN`.

    Returns:
        The exit code of `make`.

    Raises:
        RewriteError: When `make` cannot run or exceeds the timeout.
    """
    command = [*MAKE_COMMAND, "-C", str(directory), "verify"]
    env = {**os.environ, "FILTER_REPO_BIN": filter_bin}
    try:
        done = subprocess.run(
            command, cwd=directory, capture_output=True, check=False,
            timeout=MAKE_TIMEOUT_SECONDS, env=env,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise RewriteError(f"make verify could not finish: {type(exc).__name__}") from exc
    return done.returncode


def check_verify(job: Job, clone: CloneState) -> None:
    """Run `make verify` in the rewritten clone and in the control clone.

    Args:
        job: The run.
        clone: The clone holding the final `main`.

    Raises:
        RewriteError: When either run exits non-zero.
    """
    code = run_make_verify(clone.path, job.filter_bin)
    print(f"make verify (rewritten clone): exit {code}")
    if code != 0:
        raise RewriteError("make verify failed in the rewritten clone")
    if job.control_bundle is None:
        return
    control = job.workdir / "control"
    run_git(job.workdir, ["clone", "-q", str(job.control_bundle), str(control)])
    code = run_make_verify(control, job.filter_bin)
    print(f"make verify (control clone): exit {code}")
    if code != 0:
        raise RewriteError("make verify failed in the control clone")


def rewritten_branches(
    change: HistoryChange, hashes: frozenset[str]
) -> tuple[list[str], int]:
    """List the branches other than `main` whose tip changed.

    Args:
        change: The result of `rewrite_history`.
        hashes: The digests; a branch name holding one is counted, not named.

    Returns:
        The names and the number of hidden branches.
    """
    named: list[str] = []
    hidden = 0
    for name, tip in sorted(change.old_heads.items()):
        if name == "main" or change.new_heads.get(name) == tip:
            continue
        if cht.scan_line(name, hashes):
            hidden += 1
        else:
            named.append(name)
    return named, hidden


def report(job: Job, change: HistoryChange, clone: CloneState, checked: int) -> None:
    """Print the facts the deployment step records.

    Args:
        job: The run.
        change: The result of `rewrite_history`.
        clone: The clone holding the final `main`.
        checked: The number of lines the change check compared.
    """
    rewritten = sum(1 for old, new in change.index.mapping.items() if old != new)
    print(f"rewritten commits: {rewritten}")
    print(f"citations translated: {clone.translated}, left ambiguous: {clone.ambiguous}")
    print(f"translation commit: {clone.commit or 'none, no citation changed'}")
    print(f"changed lines checked: {checked}")
    print(f"old commits that held a term: {len(change.term_commits)}")
    if change.term_commits:
        print(" ".join(f"--contains {sha}" for sha in change.term_commits))
    versions = ", ".join(change.changelog_changed) or "none"
    print(f"changelog versions changed: {versions}")
    named, hidden = rewritten_branches(change, job.terms.hashes)
    for name in named:
        print(f"rewritten branch: {name}")
    print(f"hidden rewritten branches: {hidden}")


def write_bundle(repo: Path, out: Path) -> tuple[str, str]:
    """Write the bundle of `main` and the tags, verify it and hash it.

    Args:
        repo: The rewritten mirror.
        out: Destination file.

    Returns:
        The SHA-256 of the bundle and the new `main` SHA.
    """
    run_git(repo, ["symbolic-ref", "HEAD", MAIN_REF])
    run_git(repo, ["bundle", "create", str(out), MAIN_REF, "HEAD", "--tags"])
    run_git(repo, ["bundle", "verify", str(out)])
    digest = hashlib.sha256(out.read_bytes()).hexdigest()
    return digest, run_git(repo, ["rev-parse", "--verify", MAIN_REF]).strip()


def execute(job: Job) -> None:
    """Run steps 3 to 9 on a prepared job.

    Args:
        job: The run.
    """
    change = rewrite_history(job)
    clone = prepare_clone(job, change)
    checked = check_changed_lines(job, change, clone)
    rescan(job)
    check_verify(job, clone)
    report(job, change, clone, checked)
    if job.bundle_out is not None:
        digest, new_main = write_bundle(job.repo, job.bundle_out)
        print(f"bundle sha256: {digest}")
        print(f"new main sha: {new_main}")


def remove_tree(path: Path) -> None:
    """Delete a work directory; a failure is logged, never silent.

    Args:
        path: The directory.
    """
    try:
        shutil.rmtree(path)
    except OSError as exc:
        LOGGER.warning("work directory not removed: %s", type(exc).__name__)


def resolve_filter_repo(explicit: Path | None) -> str:
    """Find the `git-filter-repo` executable.

    Args:
        explicit: The `--filter-repo` value, or None.

    Returns:
        The executable path.

    Raises:
        RewriteError: When it is absent or not executable.
    """
    found = str(explicit) if explicit is not None else shutil.which("git-filter-repo")
    if not found or not os.path.isfile(found) or not os.access(found, os.X_OK):
        raise RewriteError("git-filter-repo not found or not executable")
    return str(Path(found).resolve())


def require_bare(repo: Path) -> None:
    """Fail unless the path is a bare repository.

    Args:
        repo: The `--repo` value.

    Raises:
        RewriteError: When it is not a bare repository.
    """
    if not repo.is_dir():
        raise RewriteError("--repo is not a directory")
    if run_git(repo, ["rev-parse", "--is-bare-repository"]).strip() != "true":
        raise RewriteError("--repo is not a bare repository")


def check_options(args: argparse.Namespace) -> None:
    """Validate the option combinations that need no repository.

    Args:
        args: Parsed command line.

    Raises:
        RewriteError: On a missing control, a bad sprint id or a missing bundle.
    """
    if args.bundle_out is not None and args.control_bundle is None:
        raise RewriteError("--bundle-out requires --control-bundle")
    if not SPRINT_ID_RE.fullmatch(args.sprint_id):
        raise RewriteError("--sprint-id must be letters, digits and hyphens")
    if args.control_bundle is not None and not args.control_bundle.is_file():
        raise RewriteError("--control-bundle is not a file")


def run(args: argparse.Namespace) -> int:
    """Validate, derive the names and execute the rewrite.

    Args:
        args: Parsed command line.

    Returns:
        The process exit code (0 here; failures raise).
    """
    check_options(args)
    repo = args.repo.resolve()
    require_bare(repo)
    terms = load_terms()
    print(f"host names: {len(terms.names)} derived, {terms.unrewritable} listed digests not rewritable")
    binary = resolve_filter_repo(args.filter_repo)
    out = args.bundle_out.resolve() if args.bundle_out else None
    control = args.control_bundle.resolve() if args.control_bundle else None
    workdir = Path(tempfile.mkdtemp(prefix="rewrite-host-terms-"))
    try:
        execute(Job(repo, workdir, terms, args.sprint_id, binary, control, out))
    finally:
        remove_tree(workdir)
    return 0


def parse_args(argv: list[str] | None) -> argparse.Namespace:
    """Parse the command line.

    Args:
        argv: Arguments, or None for `sys.argv`.

    Returns:
        The parsed namespace.
    """
    parser = argparse.ArgumentParser(description="Rewrite host names out of a bare mirror.")
    parser.add_argument("--repo", type=Path, required=True, help="bare mirror to rewrite")
    parser.add_argument("--sprint-id", required=True, help="suffix of the translation commit")
    parser.add_argument("--filter-repo", type=Path, help="git-filter-repo executable")
    parser.add_argument("--bundle-out", type=Path, help="write main and tags as a bundle")
    parser.add_argument("--control-bundle", type=Path, help="backup bundle for the control run")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    """Run the rewrite and map every failure to exit 2 (no name to derive: 3).

    Args:
        argv: Arguments, or None for `sys.argv`.

    Returns:
        The process exit code.
    """
    logging.basicConfig(stream=sys.stderr, format="rewrite_host_terms: %(message)s")
    args = parse_args(argv)
    try:
        return run(args)
    except NotMeasurableError as exc:
        print(str(exc))
        return 3
    except RewriteError as exc:
        LOGGER.error("%s", exc)
    except Exception as exc:  # noqa: BLE001 - total fault boundary: any failure is exit 2, logged
        LOGGER.error("unexpected %s", type(exc).__name__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
