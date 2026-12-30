"""Report chains of `fix(` commits that correct each other inside a range (A-1).

A `fix(` commit (subject starting `fix(` or `fix:`) is a link when a line it
removes or modifies was introduced by another `fix(` commit of the same range.
Links form chains: fix A <- fix B <- fix C is one chain. Attribution is
`git blame --porcelain` on the commit's first parent over the removed line
ranges. The old-side paths come from a `-z` listing of the commit's changes
(`git diff-tree --no-renames`, added paths excluded), and the ranges from the
`-U0` hunk headers of a diff limited to one path, so no file name is parsed
from diff text. A submodule pin (old-side mode 160000) is no file of this
repository, so it has nothing to blame and is left out; the files the same commit
changes are still judged. A path that was a file and becomes a pin is still
blamed. `git blame` reads its path from the current directory, so the path is
written from there, and any directory of the work tree gives the same result.
A hunk with no removed lines (a pure addition) has nothing to
blame and is skipped, as are root commits. Only commits inside the range count:
a correction of a line from a `fix(` outside it is not a link. A deleted or
renamed file is blamed at its old path in the parent, so neither crashes the
scan. Every git call reads the objects as stored (`--no-replace-objects`) and
takes names unrewritten (`core.precomposeUnicode=false`).

The count of chains is the signal, not the commit count: one chain is a normal
remediation, a second chain means remediation is not converging
(`rules/qa_and_testing.md §4`).

invoked_by: hooks/on_commit.py (warning on each `fix(` commit, exit 0) and QA
Gate 1 second check (workflows/pipeline_workflow.md Phase 7, agents/qa_agent.md).

Usage:
    python3 scripts/check_remediation_chain.py --range <base>..HEAD

Exit codes:
    0 - zero or one chain
    2 - two or more chains (the A-1 stop), or any git/range failure
        (fail closed on error)
"""

from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys

FIX_RE = re.compile(r"^fix(\([^)]*\))?!?:|^fix\(", re.IGNORECASE)
HUNK_RE = re.compile(r"^@@ -(\d+)(?:,(\d+))? \+")
BLAME_RE = re.compile(r"^([0-9a-f]{40}|[0-9a-f]{64}) \d+ \d+")
# The mode git gives a submodule pin (a gitlink) in a tree.
GITLINK_MODE = "160000"
# A full object name: SHA-1 has 40 digits, SHA-256 has 64.
COMMIT_ID_RE = re.compile(r"[0-9a-f]{40}|[0-9a-f]{64}")
# The start of every git call, as in `hooks/on_commit.py`: `git replace` would
# hand this check other content than the commit stores, and
# `core.precomposeUnicode` would rewrite an NFD name given to git.
GIT_COMMAND = ("git", "--no-replace-objects", "-c", "core.precomposeUnicode=false")


def _git_bytes(*args: str) -> bytes:
    """Run git and return stdout as git wrote it.

    Args:
        *args: Arguments after the `GIT_COMMAND` prefix.

    Returns:
        Standard output.

    Raises:
        RuntimeError: When git exits non-zero.
    """
    proc = subprocess.run([*GIT_COMMAND, *args], capture_output=True, check=False)
    if proc.returncode != 0:
        error = proc.stderr.decode("utf-8", errors="replace").strip()
        raise RuntimeError(f"git {' '.join(args)}: {error}")
    return proc.stdout


def _git(*args: str) -> str:
    """Run git and return stdout as text.

    Args:
        *args: Arguments after the `GIT_COMMAND` prefix.

    Returns:
        Standard output, undecodable bytes replaced and no line end translated,
        so only the line feeds git wrote end a line.

    Raises:
        RuntimeError: When git exits non-zero.
    """
    return _git_bytes(*args).decode("utf-8", errors="replace")


def range_commits(rng: str) -> list[tuple[str, str, str]]:
    """List the range's single-parent-or-merge commits, oldest first.

    Args:
        rng: A revision range such as `base..HEAD`.

    Returns:
        Tuples of (sha, first parent or empty string, subject).

    Raises:
        RuntimeError: When `rng` is not a revision range git knows (a value
            that starts with `-` is one of those, never an option), or when the
            output holds something else where a commit id belongs.
    """
    # `rng` may come from an agent-writable file: after `--end-of-options`
    # (git 2.24) git cannot read it as `--output=<file>` or any other option.
    out = _git("rev-list", "--reverse", "--parents", "--format=%s",
               "--end-of-options", rng, "--")
    commits: list[tuple[str, str, str]] = []
    # Not `splitlines()`: a subject may hold CR, FF, U+2028 and the like, and
    # text after one of those would be read as the ids of another commit.
    lines = out.split("\n")
    for i in range(0, len(lines) - 1, 2):
        ids = lines[i].split()[1:]
        if not ids or not all(COMMIT_ID_RE.fullmatch(x) for x in ids):
            raise RuntimeError(f"not a commit id in the rev-list output: {lines[i]!r}")
        sha = ids[0]
        parent = ids[1] if len(ids) > 1 else ""
        commits.append((sha, parent, lines[i + 1]))
    return commits


def removed_ranges(parent: str, sha: str) -> list[tuple[str, int, int]]:
    """Return the old-side line ranges a commit removes or modifies.

    Args:
        parent: Parent commit id.
        sha: The commit id.

    Returns:
        Tuples of (old path, first line, last line), pure additions excluded.
        A path is decoded with `os.fsdecode`, so it goes back to git with the
        same bytes.

    Raises:
        RuntimeError: When git exits non-zero.
    """
    found: list[tuple[str, int, int]] = []
    for path in _old_paths(parent, sha):
        # `top,literal`: the name is relative to the repository root and no
        # character of it is a pattern. `--no-literal-pathspecs` keeps an
        # inherited GIT_LITERAL_PATHSPECS from reading that prefix as a name.
        diff = _git("--no-literal-pathspecs", "diff-tree", "-r", "-p", "-U0",
                    "--no-renames", parent, sha, "--", f":(top,literal){path}")
        spans = map(_removed_span, diff.split("\n"))
        found.extend((path, *span) for span in spans if span)
    return found


def _old_paths(parent: str, sha: str) -> list[str]:
    """List the paths of `parent` that a commit changes or deletes.

    Args:
        parent: Parent commit id.
        sha: The commit id.

    Returns:
        The paths relative to the repository root; added paths and submodule
        pins are left out, because they hold no line to blame.

    Raises:
        RuntimeError: When git exits non-zero.
    """
    # Each change is two fields: `:<old mode> <new mode> <ids> <status>`, path.
    out = _git_bytes("diff-tree", "-r", "-z", "--raw", "--no-renames",
                     "--diff-filter=a", parent, sha)
    fields = os.fsdecode(out).split("\0")
    return [path for change, path in zip(fields[::2], fields[1::2])
            if not change.startswith(f":{GITLINK_MODE} ")]


def _removed_span(line: str) -> tuple[int, int] | None:
    """Parse a hunk header into its removed old-side span.

    Args:
        line: One diff line.

    Returns:
        (first, last) old-side lines, or None when not a hunk or a pure addition.
    """
    hunk = HUNK_RE.match(line)
    if not hunk:
        return None
    start = int(hunk.group(1))
    count = 1 if hunk.group(2) is None else int(hunk.group(2))
    return (start, start + count - 1) if count > 0 else None


def _path_to_root() -> str:
    """Return the way from the current directory up to the work tree's top.

    Returns:
        One `../` for each directory below the top; empty at the top and where
        git names no directory of a work tree.

    Raises:
        RuntimeError: When git exits non-zero.
    """
    return "../" * _git("rev-parse", "--show-prefix").count("/")


def blamed_commits(parent: str, path: str, first: int, last: int) -> set[str]:
    """Return the commits that introduced the given lines in `parent`.

    Args:
        parent: Commit whose tree is blamed.
        path: Old-side path, as seen from the current directory.
        first: First line, 1-based.
        last: Last line, inclusive.

    Returns:
        Full commit ids.
    """
    # `--no-textconv`: the line numbers come from a diff of the stored content.
    out = _git("blame", "--porcelain", "--no-textconv",
               "-L", f"{first},{last}", parent, "--", path)
    return {m.group(1) for m in map(BLAME_RE.match, out.split("\n")) if m}


def find_links(commits: list[tuple[str, str, str]]) -> list[tuple[str, str]]:
    """Find (earlier fix, later fix) pairs within the range.

    Args:
        commits: Output of `range_commits`.

    Returns:
        Pairs where the later `fix(` corrected lines of the earlier one.
    """
    fixes = {sha for sha, _, subj in commits if FIX_RE.match(subj)}
    links: list[tuple[str, str]] = []
    up = _path_to_root()
    for sha, parent, _ in commits:
        if sha not in fixes or not parent:
            continue
        sources: set[str] = set()
        for path, first, last in removed_ranges(parent, sha):
            sources |= blamed_commits(parent, up + path, first, last)
        links.extend((src, sha) for src in sorted(sources & fixes) if src != sha)
    return links


def build_chains(links: list[tuple[str, str]]) -> list[list[str]]:
    """Group linked commits into connected chains.

    Args:
        links: Pairs from `find_links`.

    Returns:
        Each chain as its commit ids, in first-seen order.
    """
    groups: list[list[str]] = []
    for a, b in links:
        hit = [g for g in groups if a in g or b in g]
        merged = [x for g in hit for x in g]
        for g in hit:
            groups.remove(g)
        merged += [x for x in (a, b) if x not in merged]
        groups.append(merged)
    return groups


def main(argv: list[str] | None = None) -> int:
    """Run the check.

    Args:
        argv: Optional argument list.

    Returns:
        Process exit code.
    """
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--range", required=True, dest="rng")
    args = ap.parse_args(argv)
    try:
        commits = range_commits(args.rng)
        chains = build_chains(find_links(commits))
    except RuntimeError as exc:
        print(f"check_remediation_chain: error: {exc}", file=sys.stderr)
        return 2
    subjects = {sha: subj for sha, _, subj in commits}
    order = {sha: i for i, (sha, _, _) in enumerate(commits)}
    for n, chain in enumerate(chains, 1):
        print(f"chain {n}:")
        for sha in sorted(chain, key=order.__getitem__):
            print(f"  {sha[:7]} {subjects[sha]}")
    print(f"chains: {len(chains)}")
    if len(chains) >= 2:
        print("A-1 stop: second remediation chain in the range", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
