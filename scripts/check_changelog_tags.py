"""Fail the build when the framework CHANGELOG.md disagrees with its git tags.

Checks exactly these five properties and nothing else (no coverage claim,
`agents.md` §1 `fail_closed_claims`):

1. Presence: every git tag matching `^v(\\d+)\\.(\\d+)\\.(\\d+)$` has a header line
   `## [X.Y.Z]` in `CHANGELOG.md`.
2. Order: the `## [X.Y.Z]` version headers (`## [Unreleased]` ignored) appear in
   strictly descending semantic-version order, compared numerically.
3. Citations (D12): every commit SHA cited in the body of the `## [Unreleased]`
   section and of the `## [4.44.0]` section (when present) resolves with
   `git cat-file -e <sha>^{commit}`.

4. Readable citations: in the `## [Unreleased]` section only, every lowercase
   `host:` not preceded by a letter, digit, `_` or `-` is directly followed by
   an id that `HOST_CITATION` of `scripts/sync_agents_pin.py` reads. A backtick,
   a space, `<` or the line end there is a violation. Sealed sections are not
   judged; `Host:` in another case is not seen.
5. Coverage of the findings register (D3): every table row of
   `docs/audits/UPSTREAM_FINDINGS_FROM_HOSTS.md` whose LAST cell starts with
   `Fixed in` has the id of its first cell (backticks removed) cited as
   `host:<id>`, as `HOST_CITATION` reads it, somewhere in `CHANGELOG.md`. The
   match is exact: `host:X.` at the end of a sentence reads as `X.`, not `X`,
   and a longer id does not cite its prefix. A first cell that is not one
   readable id is a violation. A missing or non-UTF-8 register exits 2.

Check 5 covers a declared subset only: a fix the register does not mark
`Fixed in` at the start of the last cell is NOT detected (bold text before it,
a heading entry, a table that ends in another column). Rows without a leading
`|` are not read, and an unescaped `|` inside a cell (even in backticks) splits
it, so that row can be missed; `\\|` does not split.

Check 3 covers a declared subset only: the `[Unreleased]` and `[4.44.0]`
sections. Older released sections are NOT checked, because they cite SHAs that
the earlier squash merges orphaned (RA-08 now requires a merge commit, so SHAs
cited from 4.44.0 on stay resolvable). A SHA citation is recognized only as an
inline-code token of 7 to 40 lowercase hexadecimal characters containing at
least one digit (regex `CITATION_RE`), e.g. `ee672119`. Versions (`4.44.0`),
dates (`2026-12-13`), `#104` references and `GHSA-` ids never match. A SHA
written without backticks, in uppercase, or made only of the letters a-f is not
seen. A shallow clone (`git rev-parse --is-shallow-repository` prints `true`)
exits 2 naming the cause: check 3 is never skipped, so CI must fetch full
history (`fetch-depth: 0`).

It does not check header dates, other section bodies, tag-to-commit mapping, or
that a header has a tag. "Fail-closed" here means only fail-closed on error: a
missing CHANGELOG or register, or a failing `git`, exits 2.

Stated limit (checks 1 and 2 only): a checkout where `git tag` shows zero
semver tags gets the order check only. Check 1 and the stale-gap check are
skipped, one notice goes to stderr, and the exit code follows check 2. With at
least one semver tag visible, both checks run. Check 3 does not take this
limit.

Why (`KI-056-8`): the Sprint 056 `[Unreleased]` insertion overwrote the
`## [4.38.0] - 2026-10-11` header. `make verify`, drift detection, both gates
and CI passed, and `session_state.py set-topology` silently derived `4.37.0`.

`HISTORICAL_GAPS` lists tags that predate a ledger section. Closed history is
not rewritten (`workflows/standardization_workflow.md`), so those tags are
skipped for check 1 only. A listed tag that now has a header, or is no longer a
tag, is a stale entry and exits 2.

Framework-scoped: reads the framework's own `CHANGELOG.md`, register and `git tag`,
anchored with `os.chdir(agents_root())` in `main()` (`scripts/_root.py`).

invoked_by: Makefile `verify` target.

Usage:
    python3 scripts/check_changelog_tags.py
    python3 scripts/check_changelog_tags.py --changelog <path>

Exit codes:
    0 - all checks pass
    2 - violation or error (RA-11: 2 is what blocks)
"""

from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
from itertools import pairwise
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _root import agents_root
from sync_agents_pin import HOST_CITATION

TAG_RE = re.compile(r"^v(\d+)\.(\d+)\.(\d+)$")
HEADER_RE = re.compile(r"^## \[(\d+)\.(\d+)\.(\d+)\]", re.MULTILINE)

# Tags released without a CHANGELOG section. Closed history is not rewritten.
HISTORICAL_GAPS: frozenset[str] = frozenset(
    {
        # Annotated "v3.4.0 - documentation_standard" (2026-07-24); the ledger
        # jumps from 3.5.0 to 3.3.2 with no 3.4.0 section.
        "v3.4.0",
        # Patch tag on fix(hooks) telemetry bugs (2026-07-26, #17); the ledger
        # tops out at 3.5.1 for that day with no 3.5.2 section.
        "v3.5.2",
    }
)

CITATION_RE = re.compile(r"`((?=[0-9a-f]*[0-9])[0-9a-f]{7,40})`")
CHECKED_SECTIONS: tuple[str, ...] = ("Unreleased", "4.44.0")

# Relative to the framework root; `main()` changes into it.
REGISTER = Path("docs/audits/UPSTREAM_FINDINGS_FROM_HOSTS.md")
HOST_PREFIX_RE = re.compile(r"(?<![\w-])host:")
CELL_SPLIT_RE = re.compile(r"(?<!\\)\|")

Version = tuple[int, int, int]

NO_TAGS_NOTICE = "no semver tags visible (shallow clone without tags); presence check skipped"


def parse_tags(tags: list[str]) -> dict[str, Version]:
    """Map each semver tag name to its numeric version; other tags are ignored.

    Args:
        tags: Raw tag names.

    Returns:
        dict[str, Version]: Tag name to (major, minor, patch).
    """
    found: dict[str, Version] = {}
    for tag in tags:
        match = TAG_RE.match(tag.strip())
        if match:
            found[tag.strip()] = (
                int(match.group(1)),
                int(match.group(2)),
                int(match.group(3)),
            )
    return found


def parse_headers(changelog_text: str) -> list[Version]:
    """Return the `## [X.Y.Z]` header versions in file order.

    Args:
        changelog_text: Full CHANGELOG.md text.

    Returns:
        list[Version]: Versions as numeric tuples, in appearance order.
    """
    return [
        (int(m.group(1)), int(m.group(2)), int(m.group(3)))
        for m in HEADER_RE.finditer(changelog_text)
    ]


def fmt(version: Version) -> str:
    """Render a version tuple as `X.Y.Z`.

    Args:
        version: A `(major, minor, patch)` tuple.

    Returns:
        str: The dotted version string.
    """
    return ".".join(str(part) for part in version)


def check_stale_gaps(tags: dict[str, Version], headers: set[Version]) -> list[str]:
    """Report HISTORICAL_GAPS entries that are no longer true.

    Args:
        tags: Semver tags from `parse_tags`.
        headers: Set of header versions present.

    Returns:
        list[str]: One message per stale entry.
    """
    errors = [
        f"stale HISTORICAL_GAPS entry {gap}: no longer a tag"
        for gap in sorted(HISTORICAL_GAPS)
        if gap not in tags
    ]
    errors.extend(
        f"stale HISTORICAL_GAPS entry {gap}: CHANGELOG.md now has its header"
        for gap in sorted(HISTORICAL_GAPS)
        if gap in tags and tags[gap] in headers
    )
    return errors


def check_presence(tags: dict[str, Version], headers: set[Version]) -> list[str]:
    """Check 1 plus stale-gap detection.

    Args:
        tags: Semver tags from `parse_tags`.
        headers: Set of header versions present.

    Returns:
        list[str]: One violation message per problem.
    """
    errors: list[str] = []
    for name, version in sorted(tags.items(), key=lambda item: item[1]):
        if name not in HISTORICAL_GAPS and version not in headers:
            errors.append(f"tag {name} has no '## [{fmt(version)}]' header in CHANGELOG.md")
    errors.extend(check_stale_gaps(tags, headers))
    return errors


def check_order(headers: list[Version]) -> list[str]:
    """Check 2: headers strictly descending by numeric version.

    Args:
        headers: Header versions in file order.

    Returns:
        list[str]: One violation per adjacent pair that is not descending.
    """
    errors: list[str] = []
    for previous, current in pairwise(headers):
        if current >= previous:
            errors.append(
                f"header order: [{fmt(current)}] follows [{fmt(previous)}] "
                "but must be strictly lower"
            )
    return errors


def check(tags: list[str], changelog_text: str) -> list[str]:
    """Run both checks on injected inputs.

    Args:
        tags: Raw git tag names.
        changelog_text: Full CHANGELOG.md text.

    Returns:
        list[str]: All violations; empty when clean.
    """
    headers = parse_headers(changelog_text)
    semver = parse_tags(tags)
    errors = check_presence(semver, set(headers)) if semver else []
    errors.extend(check_order(headers))
    return errors


def section_body(changelog_text: str, name: str) -> str | None:
    """Return the body of the `## [name]` section, or None when it is absent.

    Args:
        changelog_text: Full CHANGELOG.md text.
        name: Header label inside the brackets, e.g. `Unreleased`.

    Returns:
        str | None: Text after the header line up to the next `## [` header.
    """
    match = re.search(rf"^## \[{re.escape(name)}\][^\n]*\n", changelog_text, re.MULTILINE)
    if not match:
        return None
    rest = changelog_text[match.end() :]
    following = re.search(r"^## \[", rest, re.MULTILINE)
    return rest[: following.start()] if following else rest


def cited_shas(changelog_text: str) -> dict[str, list[str]]:
    """Collect the SHAs cited in each checked section, in first-seen order.

    Args:
        changelog_text: Full CHANGELOG.md text.

    Returns:
        dict[str, list[str]]: Section name to unique cited SHAs; absent
            sections are omitted.
    """
    found: dict[str, list[str]] = {}
    for name in CHECKED_SECTIONS:
        body = section_body(changelog_text, name)
        if body is not None:
            found[name] = list(dict.fromkeys(CITATION_RE.findall(body)))
    return found


def check_readable_citations(changelog_text: str) -> list[str]:
    """Check 4: every `host:` in `[Unreleased]` is followed by a readable id.

    Args:
        changelog_text: Full CHANGELOG.md text.

    Returns:
        list[str]: One violation per unreadable citation, with its file line.
    """
    body = section_body(changelog_text, "Unreleased")
    if body is None:
        return []
    first = changelog_text[: changelog_text.index(body)].count("\n") + 1
    return [
        f"CHANGELOG.md line {first + body[: found.start()].count(chr(10))} [Unreleased]: "
        "'host:' has no readable id directly after it (no backtick, space or line end)"
        for found in HOST_PREFIX_RE.finditer(body)
        if not HOST_CITATION.match(body, found.start())
    ]


def fixed_rows(register_text: str) -> list[tuple[int, str]]:
    """List the register table rows whose last cell starts with `Fixed in`.

    Args:
        register_text: Full findings register text.

    Returns:
        list[tuple[int, str]]: Line number and first cell without backticks.
    """
    rows: list[tuple[int, str]] = []
    for number, line in enumerate(register_text.split("\n"), start=1):
        stripped = line.strip()
        if not stripped.startswith("|"):
            continue
        cells = CELL_SPLIT_RE.split(stripped.removeprefix("|").removesuffix("|"))
        if cells[-1].strip().startswith("Fixed in"):
            rows.append((number, cells[0].strip().strip("`").strip()))
    return rows


def row_error(number: int, finding: str, cited: set[str]) -> str | None:
    """Judge one `Fixed in` register row.

    Args:
        number: Line number of the row in the register.
        finding: First cell of the row, without backticks.
        cited: Ids that `HOST_CITATION` reads in the CHANGELOG.

    Returns:
        str | None: The violation, or None when the row is cited.
    """
    if not HOST_CITATION.fullmatch(f"host:{finding}"):
        return f"register line {number}: first cell '{finding}' is not one id"
    if finding in cited:
        return None
    return (
        f"register line {number}: {finding} is 'Fixed in' but CHANGELOG.md "
        f"has no readable 'host:{finding}' (a trailing '.' is read as part of the id)"
    )


def check_register(changelog_text: str, register_text: str) -> list[str]:
    """Check 5: each `Fixed in` register row has a readable citation.

    Args:
        changelog_text: Full CHANGELOG.md text.
        register_text: Full findings register text.

    Returns:
        list[str]: One violation per uncited or unidentifiable row.
    """
    cited = set(HOST_CITATION.findall(changelog_text))
    errors = (row_error(number, finding, cited) for number, finding in fixed_rows(register_text))
    return [error for error in errors if error]


def run_git(args: list[str]) -> subprocess.CompletedProcess[str]:
    """Run one git command in the current directory.

    Args:
        args: Arguments after `git`.

    Returns:
        subprocess.CompletedProcess[str]: The finished process.

    Raises:
        RuntimeError: When git cannot be started.
    """
    try:
        return subprocess.run(["git", *args], capture_output=True, text=True, check=False)
    except OSError as exc:
        raise RuntimeError(f"cannot run git: {exc}") from exc


def check_citations(changelog_text: str) -> list[str]:
    """Check 3: every SHA cited in the checked sections resolves to a commit.

    Args:
        changelog_text: Full CHANGELOG.md text.

    Returns:
        list[str]: One violation per unresolved SHA.

    Raises:
        RuntimeError: When the clone is shallow or `git` cannot run.
    """
    shallow = run_git(["rev-parse", "--is-shallow-repository"])
    if shallow.returncode != 0:
        raise RuntimeError(f"git rev-parse failed: {shallow.stderr.strip()}")
    if shallow.stdout.strip() == "true":
        raise RuntimeError(
            "shallow clone: check 3 cannot resolve cited SHAs (fetch full history)"
        )
    errors: list[str] = []
    for name, shas in cited_shas(changelog_text).items():
        errors.extend(
            f"SHA {sha} cited in [{name}] does not resolve to a commit"
            for sha in shas
            if run_git(["cat-file", "-e", f"{sha}^{{commit}}"]).returncode != 0
        )
    return errors


def read_git_tags() -> list[str]:
    """List git tags of the current directory.

    Returns:
        list[str]: Tag names.

    Raises:
        RuntimeError: When `git tag` cannot run or exits non-zero.
    """
    try:
        result = subprocess.run(
            ["git", "tag", "--list"], capture_output=True, text=True, check=False
        )
    except OSError as exc:
        raise RuntimeError(f"cannot run git: {exc}") from exc
    if result.returncode != 0:
        raise RuntimeError(f"git tag failed: {result.stderr.strip()}")
    return result.stdout.split()


def main(argv: list[str] | None = None) -> int:
    """Entry point.

    Args:
        argv: Arguments without the program name.

    Returns:
        int: 0 clean, 2 on violation or error.
    """
    parser = argparse.ArgumentParser(description="Check CHANGELOG.md against git tags.")
    parser.add_argument(
        "--changelog",
        help="CHANGELOG path, relative to the current directory (default: framework CHANGELOG.md).",
    )
    args = parser.parse_args([] if argv is None else argv)

    given = Path(args.changelog).resolve() if args.changelog else None
    os.chdir(agents_root())
    path = given or Path("CHANGELOG.md")
    try:
        text = path.read_text(encoding="utf-8")
        tags = read_git_tags()
        citation_errors = check_citations(text)
        citation_errors += check_readable_citations(text)
        citation_errors += check_register(text, REGISTER.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, RuntimeError) as exc:
        print(f"check_changelog_tags: error: {exc}", file=sys.stderr)
        return 2

    if not parse_tags(tags):
        print(NO_TAGS_NOTICE, file=sys.stderr)
    errors = check(tags, text) + citation_errors
    if errors:
        print("CHANGELOG.md disagrees with git or the findings register:", file=sys.stderr)
        for error in errors:
            print(f"  - {error}", file=sys.stderr)
        return 2
    print(
        f"OK: {len(parse_tags(tags))} semver tags, "
        f"{len(parse_headers(text))} version headers, "
        f"{len(HISTORICAL_GAPS)} historical gaps, "
        f"{sum(len(v) for v in cited_shas(text).values())} cited SHAs resolved."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
