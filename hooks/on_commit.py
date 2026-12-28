"""Secret and integrity gates for commits, run as two hooks.

The Claude Code ``PreToolUse`` hook judges commits the agent makes through its
Bash tool. The native ``pre-commit`` hook judges a commit typed in a terminal or
made from an IDE, where git runs it.

Of the native ``pre-commit`` run, not of the ``PreToolUse`` run:
This native git hook catches mistakes. It does not stop whoever writes the git
command, its environment or the files of .git/: --no-verify skips it.

invoked_by: .git/hooks/pre-commit, installed by scripts/install.py.

Every git query of this module, those of the remediation chain check included,
runs in the environment of `hooks/git_data.py`, so a program named by the
repository configuration does not run (`KI-062-39`). The submodule purity check
is a separate script that this module starts with its own environment.

Usage:
    python3 hooks/on_commit.py

Exit codes:
    0 — commit allowed
    2 — rejected: blocks the git commit AND the Claude Code ``PreToolUse`` Bash
        call. ``RA-11`` requires ``2``, not ``1`` — the model only sees stderr on
        exit ``2``. This hook is dual-wired (native ``pre-commit`` +
        ``claude/settings.hooks.json`` PreToolUse); ``block()`` always
        ``sys.exit(2)``. An unexpected exception inside ``main()`` also exits
        ``2``; a failure to import this module is outside that guard. So does
        a run that exceeds ``TIME_LIMIT_SECONDS``.

Time limit:
    Claude Code lets a command run when its ``PreToolUse`` hook exceeds the
    hook timeout (600 s by default), so ``main()`` refuses first, with
    ``SIGALRM``. It also covers the native ``pre-commit`` run, where git aborts
    the commit and shows the refusal line. A platform without ``SIGALRM``
    (Windows) has NO time limit: there a slow enough input still skips the
    ``PreToolUse`` gate. Importing this module starts no timer.
"""

import bisect
import codecs
import itertools
import json
import logging
import os
import posixpath
import re
import signal
import subprocess
import sys
from collections import Counter
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from pathlib import Path

# The framework directories go first, so a `hooks` package or a module of the
# same name on PYTHONPATH, the host's included, is not imported instead.
FRAMEWORK_ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(FRAMEWORK_ROOT), str(FRAMEWORK_ROOT / "scripts")]
from _mode import is_nucleus
from _repro_grammar import is_source_path, is_test_path, parse_trailers

from hooks import safe_write
from hooks.git_data import GitDataError, isolated_environment
from hooks.telemetry import log_error

logger = logging.getLogger(__name__)

# The start of every git call of this module. `git replace` would hand the gates
# other content than the commit stores, and `core.precomposeUnicode` would
# rewrite an NFD name given to git so that the index no longer holds it. Command
# options, not environment variables: an inherited `git -c` overrides those.
GIT_COMMAND = ("git", "--no-replace-objects", "-c", "core.precomposeUnicode=false")

# The environment of the open `isolated_git` block; empty outside one.
_git_environment: list[dict[str, str]] = []


@contextmanager
def _shared(env: dict[str, str]) -> Iterator[None]:
    """Makes one environment the one of the queries inside the block."""
    _git_environment.append(env)
    try:
        yield
    finally:
        _git_environment.pop()


@contextmanager
def isolated_git() -> Iterator[dict[str, str]]:
    """Yields the environment of every git query; nested blocks share it.

    Also usable as a decorator. The outermost block takes one snapshot of the
    index, the branch and the commit, and the queries inside it read that one.

    Yields:
        The environment for `subprocess.run`.

    Raises:
        SystemExit: With code 2 when the environment cannot be built, because
            no query may then be answered (`RA-11`).
    """
    if _git_environment:
        yield _git_environment[-1]
        return
    try:
        with isolated_environment() as env, _shared(env):
            yield env
    except GitDataError as exc:
        logger.exception("git isolation failed")
        block(f"Cannot list the staged files, commit refused: {exc}")


@isolated_git()
def get_staged_files(no_renames: bool = False,
                     skip_deletions: bool = False) -> list[str]:
    """Retrieves the list of files staged for the current commit.

    A change of a gitlink is listed even when a `.gitmodules` or
    `diff.ignoreSubmodules` says to ignore it.

    Args:
        no_renames: Disable rename detection, so a renamed file is listed
            under its old path as well as its new one.
        skip_deletions: Leave out the changes with status `D`. With rename
            detection, the new path of a rename is still listed.

    Returns:
        The staged paths, exactly as git stores them.

    Raises:
        SystemExit: With code 2 when git cannot list them, because an empty
            list would pass every audit (`RA-11`).
    """
    # `diff.relative` would list only the files under the current directory.
    command = [*GIT_COMMAND, "-c", "diff.relative=false",
               "diff", "--cached", "--name-only", "-z",
               "--ignore-submodules=none"]
    if no_renames:
        command.append("--no-renames")
    if skip_deletions:
        command.append("--diff-filter=d")
    try:
        result = subprocess.run(
            command, env=_git_environment[-1], capture_output=True, check=True
        )
    except (subprocess.CalledProcessError, OSError) as exc:
        logger.exception("staged file list failed")
        block(f"Cannot list the staged files, commit refused: {exc}")
    return [path for path in os.fsdecode(result.stdout).split("\0") if path]

def _identify_modified_skills(staged_files: list[str]) -> set[Path]:
    """Finds the skill roots that own at least one staged file.

    Args:
        staged_files: Paths staged for the current commit.

    Returns:
        The set of `skills/<name>` roots (flat topology) touched by this
        commit.
    """
    modified_skills = set()
    for file_path in staged_files:
        path = Path(file_path)
        if "skills/" not in file_path:
            continue
        # skills/skill-name/<file> -> skill-name is at index 1 (flat topology);
        # a file directly under skills/ (two parts) belongs to no skill root.
        parts = path.parts
        if len(parts) < 3 or parts[0] != "skills":
            continue
        modified_skills.add(Path(*parts[:2]))
    return modified_skills


@isolated_git()
def _has_indexed_files(skill_path: Path) -> bool:
    """Tells whether the git index still holds a file under a skill root.

    Args:
        skill_path: The `skills/<name>` root to look up.

    Returns:
        False only when git answers that no file is left. A failing query
        returns True, so the skill is audited rather than skipped.
    """
    try:
        result = subprocess.run(
            [*GIT_COMMAND, "ls-files", "--", f":(top,literal){skill_path.as_posix()}"],
            env=_git_environment[-1],
            capture_output=True,
            text=True,
            check=True
        )
    except Exception:
        logger.exception("index query failed for %s, auditing it", skill_path)
        return True
    return bool(result.stdout.strip())


SYMLINK_MODE = "120000"
GITLINK_MODE = "160000"


@isolated_git()
def _index_modes(path: str) -> dict[str, str]:
    """Reads the git index entries at or under one path.

    Args:
        path: Repository-relative file or directory, matched literally.

    Returns:
        The index mode of every entry found, keyed by path.
    """
    result = subprocess.run(
        [*GIT_COMMAND, "ls-files", "-s", "-z", "--full-name", "--",
         f":(top,literal){path}"],
        env=_git_environment[-1],
        capture_output=True,
        check=True
    )
    modes = {}
    for record in os.fsdecode(result.stdout).split("\0"):
        meta, tab, name = record.partition("\t")
        if tab:
            modes[name] = meta.split()[0]
    return modes


@isolated_git()
def _staged_blob(path: str) -> bytes:
    """Returns the staged content of one path; for a symlink, its target."""
    # The explicit stage 0 keeps a path such as `2:name` from being read as
    # stage 2 of `name`.
    return subprocess.run(
        [*GIT_COMMAND, "show", f":0:{path}"],
        env=_git_environment[-1], capture_output=True, check=True
    ).stdout


@isolated_git()
def _has_staged_blob(path: str) -> bool:
    """Tells whether the index entry of one path holds content git must give.

    Args:
        path: Repository-relative file, matched literally.

    Returns:
        False for a path deleted from the index, a gitlink and an unmerged path
        (no stage 0 entry).

    Raises:
        subprocess.CalledProcessError: The index query failed.
        OSError: git cannot be run.
    """
    result = subprocess.run(
        [*GIT_COMMAND, "ls-files", "-s", "-z", "--full-name", "--",
         f":(top,literal){path}"],
        env=_git_environment[-1],
        capture_output=True,
        check=True
    )
    for record in os.fsdecode(result.stdout).split("\0"):
        meta, tab, name = record.partition("\t")
        if not tab or name != path:
            continue
        mode, _, stage = meta.split()
        if stage == "0":
            return mode != GITLINK_MODE
    return False


def _resolve_indexed(path: str) -> str:
    """Follows symlinks inside the git index until a regular entry.

    Args:
        path: Repository-relative path to resolve.

    Returns:
        The path of the entry that holds the content.

    Raises:
        ValueError: A link target is not in the index, leaves the repository,
            or the links form a loop.
    """
    seen = set()
    while path not in seen:
        seen.add(path)
        mode = _index_modes(path).get(path)
        if mode is None:
            raise ValueError(f"symlink target {path} is not in the index")
        if mode != SYMLINK_MODE:
            return path
        target = os.fsdecode(_staged_blob(path))
        joined = posixpath.normpath(posixpath.join(posixpath.dirname(path), target))
        if posixpath.isabs(joined) or joined.split("/")[0] == "..":
            raise ValueError(f"{path} links outside the repository")
        path = joined
    raise ValueError(f"symlink loop at {path}")


def _skill_md_violations(root: str, modes: dict[str, str]) -> list[str]:
    """Checks the staged SKILL.md of one skill and its frontmatter.

    Args:
        root: The `skills/<name>` root.
        modes: Index entries under that root.

    Returns:
        The violation messages, empty when SKILL.md complies.
    """
    skill_md = f"{root}/SKILL.md"
    if skill_md not in modes:
        return [f"{root}: Missing SKILL.md"]
    try:
        text = _staged_blob(_resolve_indexed(skill_md)).decode("utf-8")
    except UnicodeDecodeError:
        return [f"{root}: SKILL.md is not UTF-8"]
    except ValueError as exc:
        return [f"{root}: SKILL.md cannot be resolved: {exc}"]
    head = text.replace("\r\n", "\n")[:500]
    if not head.startswith("---") or "name:" not in head or "description:" not in head:
        return [f"{root}: SKILL.md missing name/description frontmatter"]
    return []


def _is_indexed_file(path: str, modes: dict[str, str]) -> bool:
    """Tells whether the index holds a file, or a link that resolves, at path."""
    if path not in modes:
        return False
    try:
        _resolve_indexed(path)
    except ValueError:
        logger.warning("unresolvable index entry %s", path, exc_info=True)
        return False
    return True


def _companion_violations(root: str, modes: dict[str, str]) -> list[str]:
    """Checks the files a skill with `scripts/` must also ship.

    A knowledge skill (no `scripts/`) is complete with just SKILL.md. A
    `scripts` symlink counts as `scripts/`.

    Args:
        root: The `skills/<name>` root.
        modes: Index entries under that root.

    Returns:
        The violation messages, empty when nothing is missing.
    """
    scripts = f"{root}/scripts"
    is_linked = modes.get(scripts) == SYMLINK_MODE
    if not is_linked and not any(name.startswith(f"{scripts}/") for name in modes):
        return []
    required = (
        (f"{root}/README.md", "Executable skill missing README.md"),
        (f"{scripts}/__init__.py", "scripts/ missing __init__.py"),
    )
    return [f"{root}: {text}" for path, text in required
            if not _is_indexed_file(path, modes)]


def _audit_skill_structure(skill_path: Path) -> list[str]:
    """Checks one skill root, as staged, against the Three-File Standard.

    Only the git index is read, never the working tree.

    Args:
        skill_path: The `skills/<name>` root to audit.

    Returns:
        The violation messages for this skill, empty when it complies. A
        failing git query is a violation.
    """
    print(f"🔍 [DEVOPS AGENT] Auditing {skill_path}...")

    root = skill_path.as_posix()
    try:
        modes = _index_modes(root)
        return _skill_md_violations(root, modes) + _companion_violations(root, modes)
    except (subprocess.CalledProcessError, OSError) as exc:
        logger.exception("index query failed for %s", root)
        return [f"{root}: index query failed, skill not certified: {exc}"]


@isolated_git()
def audit_three_file_standard() -> bool:
    """Certifies the Three-File Skill Standard (agents.md §3 three_file_standard) for modified skills.

    A skill root with no file left in the git index (deleted or renamed away
    whole) is not audited.

    Returns:
        bool: True when every audited skill complies.
    """
    staged_files = get_staged_files(no_renames=True)
    if not staged_files:
        return True

    modified_skills = _identify_modified_skills(staged_files)

    violations = []
    for skill_path in modified_skills:
        if _has_indexed_files(skill_path):
            violations.extend(_audit_skill_structure(skill_path))

    if violations:
        for v in violations:
            print(f"❌ [ON_COMMIT] Structure Violation: {v}")
        return False

    return True

# A secret leaks when a secret-named identifier is assigned a STRING LITERAL.
# Matching the bare substring "PASSWORD =" instead flags every legitimate read
# of a secret (`password = request.data.get("password")`,
# `EMAIL_HOST_PASSWORD = config["EMAIL_HOST_PASSWORD"]`), which no project
# handling authentication can avoid — the gate then blocks every commit and
# stops meaning anything. The literal on the right-hand side is what
# distinguishes a leak from a lookup.
# `ACCESS_TOKEN` and `REFRESH_TOKEN` are the OAuth pair and were both absent:
# the list held `AUTH_?TOKEN` and `ACCESS_?KEY`, so `access_token` — among the
# commonest credential parameter names there is — matched no form. It went
# unnoticed because the query-string form briefly used a loose `token`
# substring that covered it by accident, and removing that loose list is what
# exposed the real gap underneath.
SECRET_WORDS = (
    r"API_?KEY|SECRET|PASSWORD|PASSWD|PRIVATE_?KEY|AUTH_?TOKEN"
    r"|ACCESS_?TOKEN|REFRESH_?TOKEN"
    r"|MASTER_?KEY|SIGNING_?KEY|ACCESS_?KEY|PEPPER|CREDENTIAL"
)

# The affix groups are `*`, not `+`: the secret word may be the whole
# identifier (MASTER_KEY), a suffix (EMAIL_HOST_PASSWORD) or a prefix
# (SECRET_KEY_FALLBACK).
SECRET_ASSIGNMENT = re.compile(
    rf"""^[ \t]*
        (?P<name>[A-Za-z0-9_]*(?:{SECRET_WORDS})[A-Za-z0-9_]*)
        [ \t]*(?::[^=\n]+)?[ \t]*=[ \t]*
        (?P<q>['"])(?P<value>(?:(?!(?P=q)).)*)(?P=q)
    """,
    re.IGNORECASE | re.MULTILINE | re.VERBOSE,
)

# Unquoted `NAME=value` with an end-of-line terminator. SECRET_ASSIGNMENT is
# the Python/JS quoted-literal form and must stay that: making it
# quote-optional would not close F-023-S4 (three of the four other forms
# already accept unquoted values, each in a different shape) and would
# re-flag lookups (`EMAIL_HOST_PASSWORD = config["EMAIL_HOST_PASSWORD"]`).
# Brackets and parentheses are excluded from the value so those lookups
# still miss; `$` / placeholder filters in `_credible_findings` cover the
# sanctioned template spellings. Selected for every file type — the shape
# was covered nowhere, including `settings.py` and `Dockerfile`.
UNQUOTED_ASSIGNMENT = re.compile(
    rf"""^[ \t]*
        (?P<name>[A-Za-z0-9_]*(?:{SECRET_WORDS})[A-Za-z0-9_]*)
        [ \t]*=[ \t]*
        (?P<value>[^\s#'"\[\]()]+)
        [ \t]*(?:\#[^\n]*)?$
    """,
    re.IGNORECASE | re.MULTILINE | re.VERBOSE,
)

# The quoted-literal assignment above is the Python/JS form and only that form.
# Three others carry credentials just as directly and read as clean against it
# (F-086-S2), so each gets its own alternation rather than one regex widened
# until it matches everything: a Dockerfile `ENV`/`ARG`, a YAML `key: value`,
# and a credential in a URL query string. Every one of them is filtered by the
# same exclusions in find_hardcoded_secret — the gate has already blocked a
# real host once on a false positive, and widening what it reads is exactly
# when that risk returns.

# `ENV API_KEY=x`, `ARG API_KEY=x`, and the legacy space-separated `ENV KEY x`.
# The `=` form is not anchored to the first pair on the line: `ENV` accepts
# several pairs at once (`ENV APP_HOME=/srv API_KEY=…`), and anchoring examined
# only the first, so the documented multi-pair syntax hid every later one.
DOCKERFILE_SECRET = re.compile(
    rf"""^[ \t]*(?:ENV|ARG)[ \t]+
        (?:\S+[ \t]+)*?
        (?P<name>[A-Za-z0-9_]*(?:{SECRET_WORDS})[A-Za-z0-9_]*)
        (?:[ \t]*=[ \t]*|[ \t]+)
        (?P<value>"[^"\n]*"|'[^'\n]*'|[^\s#]+)
    """,
    re.IGNORECASE | re.MULTILINE | re.VERBOSE,
)

# YAML `api_key: value`, including a list item (`- api_key: value`). The value
# is a single token deliberately: `password: str = None` is a Python type
# annotation, not a mapping, and a token-bounded value reads `str` there —
# under MIN_SECRET_LENGTH, so it is dropped instead of blocking the commit.
YAML_SECRET = re.compile(
    rf"""^[ \t]*(?:-[ \t]+)?
        (?P<name>[A-Za-z0-9_-]*(?:{SECRET_WORDS})[A-Za-z0-9_-]*)
        [ \t]*:[ \t]+
        (?P<value>"[^"\n]*"|'[^'\n]*'|[^\s#]+)
    """,
    re.IGNORECASE | re.MULTILINE | re.VERBOSE,
)

# `?api_key=…` / `&access_token=…` anywhere in a line: a credential pasted into
# a URL is not an assignment and so was never matched.
#
# The name uses SECRET_WORDS like every other form, and ENDS on it. A bare
# substring list (`key|token|secret|password`) read `?keywords=`, `?tokenizer=`,
# `?sort_key=`, `?utm_token=` and `?monkey=` as credentials — this form is the
# one that applies to every file type including prose, so it is also the one
# that could not afford a loose word list. Ending on the word is what separates
# a parameter that CARRIES a credential (`?api_key=`) from one that merely
# contains the letters (`?passwordless=`).
QUERY_STRING_SECRET = re.compile(
    rf"""[?&](?P<name>[A-Za-z0-9_-]*(?:{SECRET_WORDS}))=
        (?P<value>[^&\s'"#]+)
    """,
    re.IGNORECASE | re.VERBOSE,
)

# A PEM private key is the highest-value leak there is, and it reaches a values
# file as a YAML block scalar (`private_key: |`) whose value token on the key
# line is one character — dropped under MIN_SECRET_LENGTH before anything looks
# at the block. Matched on its own header instead, which is format-agnostic and
# so covers the folded, flow and multi-line spellings in one rule.
#
# The BODY is captured, not just the header, for two reasons. It made this a
# form like any other, filtered by the same exclusions — the first version
# returned early and so bypassed all of them, blocking a setup guide whose
# body was literally `YOUR_PRIVATE_KEY_HERE`, a phrase already in
# PLACEHOLDER_MARKERS. And requiring a base64-shaped body is what distinguishes
# a key from prose that merely quotes the header, which has no closing
# delimiter at all.
# The closing `-----END` is NOT required: a key pasted into a diff hunk or
# truncated mid-file is still a key, and requiring the delimiter lost exactly
# that case. Sixteen unbroken base64 characters after the header carry the
# whole distinction on their own — `YOUR_PRIVATE_KEY_HERE` breaks at the
# underscore, prose quoting the header is followed by prose, and neither
# reaches sixteen.
PRIVATE_KEY_BLOCK = re.compile(
    r"-----BEGIN (?:[A-Z][A-Z0-9 ]*[ ])?(?P<name>PRIVATE KEY)-----"
    r"\s*(?P<value>[A-Za-z0-9+/=]{16,})"
)

# `KI-063-3`: the forms above ask for the name at the start of the line, so a
# declaration keyword, a quoted key, a subscript, a named argument or an
# attribute hid the literal. `QUOTED_SECRET` starts at any name instead, and so
# needs a QUOTED literal: an unquoted value there is a lookup, such as
# `password: process.env.DB_PASSWORD`.
#
# Both patterns must stay linear. A name is tried once, at its first character
# (the lookbehind), and the lookahead looks for the secret word once. A form
# `[chars]*(?:WORDS)[chars]*` is quadratic on a long name.
HYPHENATED_SECRET_WORDS = SECRET_WORDS.replace("_?", "[_-]?")
# `: str =`, `: Optional[str] =`, `: string | null =`. No comma outside the
# brackets, so `password: str, user="..."` is not one assignment.
TYPE_ANNOTATION = (
    r"[A-Za-z_][\w.]*"
    r"(?:\[[\w., |\[\]]{0,40}\]|<[\w., |<>\[\]]{0,40}>)?"
    r"(?:[ \t]*\|[ \t]*[A-Za-z_][\w.]*){0,4}"
)
# A raw string (`r"..."`) is left alone: it holds a regular expression.
# A backtick literal that holds a space is left alone: in a shell it is a
# command substitution (`` API_KEY=`cat key` ``), not a literal.
QUOTED_SECRET = re.compile(
    rf"""(?<![A-Za-z0-9_-])
        (?=[A-Za-z0-9_-]*?(?:{HYPHENATED_SECRET_WORDS}))
        (?P<name>[A-Za-z0-9_-]+)
        ["'`]?
        (?:[ \t]*\])?
        [ \t]*
        (?: [?!]?:[ \t]*{TYPE_ANNOTATION}[ \t]*= | = | \??: )
        [ \t]*
        [bBuU]?
        (?!`[^`\n]*[ \t])
        (?P<q>["'`])(?P<value>(?:\\.|(?!(?P=q))[^\\\n])*)(?P=q)
    """,
    re.IGNORECASE | re.VERBOSE,
)

# The one unquoted shape of this group: a shell `export NAME=value`, with any
# unquoted pairs before it. `export` must follow a space, `;`, `&`, `|`, `(`
# or the start of a line, so one scan never restarts inside another.
EXPORT_SECRET = re.compile(
    rf"""(?<![^\s;&|(])export[ \t]+
        (?:[A-Za-z_][A-Za-z0-9_]*=[^\s;&|<>()'"`]*[ \t]+)*?
        (?=[A-Za-z0-9_]*?(?:{SECRET_WORDS}))
        (?P<name>[A-Za-z0-9_]+)=
        (?P<value>[^\s;&|<>()'"`]+)
    """,
    re.IGNORECASE | re.VERBOSE,
)

# A mapping form is only a mapping in a file that uses mappings. Applied to
# every staged file regardless of type, YAML_SECRET reads JavaScript object
# literals inside Markdown code blocks as leaks — measured against this
# repository: five false positives across its own skill documentation, among
# them `password: process.env.DB_PASSWORD`, which is the sanctioned RA-09
# pattern. So the format-specific forms are selected by path, and the
# format-agnostic ones always apply.
YAML_SUFFIXES = (".yml", ".yaml")

# `Dockerfile`, plus the `Dockerfile.prod` and `api.Dockerfile` spellings a
# real deployment splits it into — the second is the monorepo convention and
# was missed by both halves of this unit until the Tester gate said so. Held
# as one name rather than a list: `Containerfile` was carried here briefly and
# no file of that name exists in this repository, which `rules/code_craft.md
# §1` calls configuring what nobody asked to vary.
DOCKERFILE_NAME = "dockerfile"


def _is_build_file(name: str) -> bool:
    """Reports whether a lowercased filename is a container build file.

    Args:
        name: A filename, already lowercased and stripped of `.example`.

    Returns:
        True for `dockerfile`, `dockerfile.prod` and `api.dockerfile`.
    """
    return (
        name == DOCKERFILE_NAME
        or name.startswith(f"{DOCKERFILE_NAME}.")
        or name.endswith(f".{DOCKERFILE_NAME}")
    )


def _is_dotenv_file(name: str) -> bool:
    """Reports whether a case-folded filename is a live dotenv file.

    A suffix test cannot see `.env`: `Path(".env").suffix` is `''`, and
    `.env.production` has suffix `.production`. Matched by name, the way
    `_is_build_file` matches `Dockerfile`. `.env.example` is the sanctioned
    RA-09 template and is excluded — it is scanned as content, not banned
    as a file.

    Args:
        name: A filename, already case-folded, so the `.example` exception
            ignores case too. `.example` is still present.

    Returns:
        True for `.env`, `.env.local`, `.env.production`. False for
        `.env.example` and for `prod.env` (that one is a suffix).
    """
    if name.endswith(".example"):
        return False
    return name == ".env" or name.startswith(".env.")


def _without_trailing_dots_and_blanks(name: str) -> str:
    """Removes every dot and `str.isspace` character from the end of a name."""
    end = len(name)
    while end and (name[end - 1] == "." or name[end - 1].isspace()):
        end -= 1
    return name[:end]


def is_forbidden_secret_file(path: Path) -> bool:
    """Reports whether staging this path is a hard secret-shielding violation.

    The file name is compared without the dots and `str.isspace` characters at
    its end. A character that `str.isspace` does not count, such as U+200B or
    U+FEFF, is not removed, so `server.pem` followed by one is allowed.

    Args:
        path: Path of a staged file.

    Returns:
        True for dotenv files matched by name, for `.env`/`.pem`/`.key`
        suffixes, for the names `.pem` and `.key`, and for `secrets.json` /
        `credentials.json`, all compared without case, because a
        case-insensitive filesystem opens `X.KEY` as `x.key`. The
        `ALLOW_MARKER` does not unlock this boundary.
    """
    name = _without_trailing_dots_and_blanks(path.name).casefold()
    return (
        Path(name).suffix in (".env", ".pem", ".key")
        or name in (".pem", ".key", "secrets.json", "credentials.json")
        or _is_dotenv_file(name)
    )


def secret_forms_for(path: Path | None) -> tuple[re.Pattern[str], ...]:
    """Selects the secret patterns that apply to one file.

    `QUOTED_SECRET` and `EXPORT_SECRET` apply to every file but `.md`, where
    documentation shows such lines as examples: a secret in one of those two
    forms inside a `.md` file is NOT detected.

    Neither form detects, for example: an unquoted value without `export`; a
    value given by `==`, `:=`, `=>`, `+=` or as a positional argument; a
    literal on another line than its name; a raw string; a name whose quotes
    are escaped with a backslash.

    Args:
        path: Path of the file being scanned, or None when it is not known.

    Returns:
        The applicable compiled patterns. A format-specific form is omitted
        when the path does not identify that format, including when the path
        is unknown: a leak missed in an unidentified file is caught by the
        next scan, whereas a gate that blocks a legitimate commit gets
        disabled and then catches nothing at all.
    """
    forms = [
        SECRET_ASSIGNMENT,
        UNQUOTED_ASSIGNMENT,
        QUERY_STRING_SECRET,
        PRIVATE_KEY_BLOCK,
    ]
    if path is None:
        return (*forms, QUOTED_SECRET, EXPORT_SECRET)
    # `config.yml.example` is a YAML file whose suffix says `.example`, and it
    # is the spelling agents.md §3 secret_sovereignty sanctions for a committed
    # template. Stripping the marker first is what makes this half agree with
    # the auditor half, which reaches the same file through `.example`.
    name = path.name.lower().removesuffix(".example")
    if Path(name).suffix != ".md":
        forms += [QUOTED_SECRET, EXPORT_SECRET]
    if Path(name).suffix in YAML_SUFFIXES:
        forms.append(YAML_SECRET)
    if _is_build_file(name):
        forms.append(DOCKERFILE_SECRET)
    return tuple(forms)

# A key that NAMES a secret is not a key that CONTAINS one. In Kubernetes,
# Helm and Compose the dominant use of a secret-worded key is a reference —
# the name of a Secret object, the path of a mounted secret file, the id of a
# signing key — and every one of them was read as a leak. Measured on stock
# manifests: 16 of 20 legitimate lines flagged, including
# `POSTGRES_PASSWORD_FILE: /run/secrets/db_password`, which is the RECOMMENDED
# secure pattern. Blocking a host for doing it correctly is the failure this
# gate's abort criterion is written against.
REFERENCE_KEY_SUFFIXES = (
    "name", "file", "path", "paths", "ref", "id", "policy",
    "dir", "url", "uri", "arn", "provider",
)
REFERENCE_KEY_PREFIXES = ("existing",)

# The name side above cannot cover every pointer, because not every pointer is
# named for what it points WITH. `GOOGLE_APPLICATION_CREDENTIALS` — the
# canonical Google Cloud variable — is named for what it points AT, ends in a
# SECRET_WORD, and always holds a path to a mounted key file. So a value-side
# test is needed after all, and this is the narrow one.
#
# It is narrow because the wide version was wrong twice. Exempting anything
# containing `://` dropped credentials that ARE URLs — a Slack webhook, a
# MongoDB DSN with inline userinfo — including ones this gate caught before
# this unit existed. And exempting anything merely starting with `/` was
# justified by the claim that base64 does not begin with `/`, which is false:
# 1 in 64 does.
#
# So: an absolute path of at least two segments, over a character set that
# EXCLUDES `+` and `=`. That last part is what keeps base64 out, and it is
# measured rather than argued — see the exemption rate quoted in
# tests/test_on_commit.py. A URL fails on the leading `/`; a DSN fails on it
# too; a Slack webhook fails on it too.
# `./`, `../` and `~/` carry no base64 risk at all: neither `.` nor `~` is in
# the base64 alphabet, so a key can never take these shapes. The leading-`/`
# form is the only one that needs a guard, and it gets one below.
RELATIVE_PATH_VALUE = re.compile(r"^(?:\./|\.\./|~/)[A-Za-z0-9._/-]*[A-Za-z0-9._-]$")
ABSOLUTE_PATH_VALUE = re.compile(r"^/[A-Za-z0-9._/-]*[A-Za-z0-9._-]$")


def _points_at_a_file(value: str) -> bool:
    """Reports whether a value is a filesystem path rather than a credential.

    Args:
        value: The matched value, already unquoted.

    Returns:
        True for an absolute multi-segment path. A file extension or a third
        segment is required on top of the shape, because base64 contains no
        `.` at all and rarely carries three `/`.

        Measured over 200,000 random values per size, not reasoned about,
        which is the mistake the deleted `/`-prefix rule made: it wrongly
        exempted 1.54% of 24-byte base64 while its comment asserted it
        exempted none.

        This test exempts 0.080% at 24 bytes, 0.121% at 32 and 0.153% at 48,
        **with `=` padding stripped**. That clause is not decoration: a padded
        32-byte value ends in `=`, which is outside this charset, so the
        padded rate at that size is exactly 0% and the figure above is
        unreachable without it. An earlier version of this docstring omitted
        the method and did not reproduce — the same defect as the rule it
        replaced, one round later. Deliberately not claimed to be zero.

        The third-segment threshold is kept strict rather than relaxed to two,
        which was measured at 0.35% — five times worse — for the sake of
        `/etc/azure-creds`. Shapes this test declines are what ALLOW_MARKER is
        for; loosening the heuristic to chase each one is what failed three
        times before the marker existed.
    """
    if RELATIVE_PATH_VALUE.match(value):
        return True
    if not ABSOLUTE_PATH_VALUE.match(value):
        return False
    return "." in value or value.count("/") >= 3


def _names_a_reference(name: str) -> bool:
    """Reports whether an identifier refers to a secret rather than holds one.

    Args:
        name: The matched identifier, in its original casing.

    Returns:
        True when the name ends in a reference word (`secretName`,
        `vault_password_file`, `SIGNING_KEY_ID`) or begins with one
        (`existingSecret`), in which case its value is a pointer.
    """
    lowered = name.lower().rstrip("_-")
    return (
        lowered.startswith(REFERENCE_KEY_PREFIXES)
        or lowered.endswith(REFERENCE_KEY_SUFFIXES)
    )


# Values that are obviously not live credentials.
PLACEHOLDER_MARKERS = (
    "example", "changeme", "change-me", "placeholder", "your-", "your_",
    "dummy", "sample", "redacted", "xxxx", "insert", "fake", "test",
)

MIN_SECRET_LENGTH = 8


def _is_test_artifact(path: Path) -> bool:
    """Reports whether a path holds test fixtures rather than shipped code.

    Test credentials are deliberately hardcoded and carry no production value,
    so scanning them only produces noise.
    """
    parts = {p.lower() for p in path.parts}
    if {"tests", "test", "fixtures", "factories"} & parts:
        return True
    name = path.name.lower()
    return (
        name.startswith("test_")
        or name.endswith("_test.py")
        or name in {"conftest.py", "factories.py", "tests.py"}
    )


def _is_json_file(path: Path | None) -> bool:
    """Tells whether a path is a `.json` or `.json.example` file, in any case."""
    if path is None:
        return False
    return Path(path.name.lower().removesuffix(".example")).suffix == ".json"


# The first words that announce a credential after them.
CREDENTIAL_SCHEMES = ("bearer", "basic", "token")


def _is_json_phrase(value: str) -> bool:
    """Tells whether a quoted value in a `.json` file is a phrase, not flagged.

    The four conditions, on the text as written in the file (an escape such as
    `\\t` is two characters):

    1. two or more words separated by exactly one U+0020, none at the start or
       the end;
    2. no other `str.isspace` character;
    3. no `str.isdigit` character and no `=`;
    4. the first word, compared without case and without a trailing `:`, is not
       `bearer`, `basic` or `token`.

    In a `.json` file every value that meets them passes, a secret or not.

    Args:
        value: The text between the quotes.

    Returns:
        True when the value meets the four conditions.
    """
    words = value.split(" ")
    if len(words) < 2 or not all(words):
        return False
    if any(c.isspace() or c.isdigit() or c == "=" for word in words for c in word):
        return False
    return words[0].casefold().rstrip(":") not in CREDENTIAL_SCHEMES


# A gate with no way to comply is a gate that gets disabled, and then it
# catches nothing. Three value-side rules in three rounds of this unit each
# narrowed the last and each was wrong in a new direction — exempting every
# URL dropped real credentials, exempting nothing blocked real pointers,
# exempting absolute paths blocked relative ones. Value shape cannot separate
# a pointer from a credential, because the same string is either one depending
# on what reads it. Every production secret scanner ships an allowlist for
# that reason; this one ships a marker.
#
# The reason is MANDATORY and every waiver is announced at commit time. A silent
# bypass is how RA-09 gets defeated by the control meant to enforce it; a
# declared one is an audit trail. After `allow` come one or more U+0020 and then
# a letter or a digit (`[^\W_]` is `str.isalnum`), so the quote or the `*/` that
# closes an empty marker is not a reason. The reason stays in the file: nothing
# separates it from a value that follows it on the line.
ALLOW_MARKER = re.compile(
    r"#[ \t]*secret-scan:[ \t]*allow +[^\W_]",
    re.IGNORECASE,
)


def _is_waived(content: str, offset: int) -> bool:
    """Tells whether the line of a finding carries a marker with a reason.

    Args:
        content: Full text of the file being scanned.
        offset: Character offset where the candidate match begins.

    Returns:
        True when the line holds `ALLOW_MARKER`.
    """
    start = content.rfind("\n", 0, offset) + 1
    end = content.find("\n", offset)
    line = content[start:] if end == -1 else content[start:end]
    return bool(ALLOW_MARKER.search(line))


def _unquote(value: str) -> str:
    """Strips one matched pair of surrounding quotes, if present.

    Args:
        value: A captured value, quoted or bare depending on the form matched.

    Returns:
        The value without its surrounding quotes.
    """
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "'\"":
        return value[1:-1]
    return value


def _credible_findings(content: str, path: Path | None):
    """Yields every match that survives the exclusions, with its waiver.

    A value that two forms match is yielded once. In a `.json` file,
    `QUOTED_SECRET` leaves out the values of `_is_json_phrase`.

    One filter chain shared by the detector and the waiver announcer, so the
    two can never disagree about what counts as a finding.

    Args:
        content: Full text of a staged file.
        path: Path of that file, used to select the format-specific patterns.

    Yields:
        Tuples of the offending identifier, whether its line waives it, and the
        offset where the match begins.
    """
    matches = itertools.chain.from_iterable(
        form.finditer(content) for form in secret_forms_for(path)
    )
    reported: set[int] = set()
    is_json = _is_json_file(path)
    # Start, end and waiver of the last line read. Reading the line again for
    # each of its matches is quadratic on one long line.
    line: tuple[int, int, bool] = (0, -1, False)
    for match in matches:
        value = _unquote(match.group("value"))

        if len(value) < MIN_SECRET_LENGTH:
            continue
        if _names_a_reference(match.group("name")):
            continue
        # A PEM body is never a filesystem path, so the path test can only
        # cost detection there: 0.142% of generated key first lines took a
        # path shape, roughly 1 private key in 706.
        if match.re is not PRIVATE_KEY_BLOCK and _points_at_a_file(value):
            continue
        # "$VAR" / "${VAR}" are environment interpolation placeholders, which is
        # exactly the sanctioned pattern in config.toml.example (RA-09).
        # "[" and "{" additionally open a YAML flow collection: Compose's
        # `secrets: [db_password]` declares which secrets a service consumes
        # and is a list of names, never a credential.
        if value.startswith(("$", "{", "[")):
            continue
        if any(marker in value.lower() for marker in PLACEHOLDER_MARKERS):
            continue
        # The text between the quotes as written, before `_unquote`.
        if is_json and match.re is QUOTED_SECRET and _is_json_phrase(match.group("value")):
            continue

        # LAST, because it is the only filter that scans backwards through the
        # file. Ordered before the cheap tests it made the whole scan
        # quadratic: every surviving match paid a `rfind` that, on a single
        # long line, walks to position 0. Measured on a 200 KB single-line
        # JSON export whose values are env placeholders — 259 ms against
        # 0.83 ms, a 313x regression — and it doubled fourfold from there.
        # Some forms capture the quotes, so count from the first character inside.
        start = match.start("value") + (match.group("value") != value)
        if start in reported:
            continue
        reported.add(start)
        offset = match.start()
        if not line[0] <= offset <= line[1]:
            end = content.find("\n", offset)
            line = (content.rfind("\n", 0, offset) + 1,
                    len(content) if end == -1 else end,
                    _is_waived(content, offset))
        yield match.group("name"), line[2], offset


def find_hardcoded_secret(content: str, path: Path | None = None) -> str | None:
    """Returns the identifier of the first unwaived hardcoded secret, if any.

    Args:
        content: Full text of a staged file.
        path: Path of that file, used to select the format-specific patterns.

    Returns:
        The offending variable name, or None when nothing credible is found.
    """
    for name, waived, _ in _credible_findings(content, path):
        if not waived:
            return name
    return None


def announce_waivers(content: str, path: Path, file_path: str) -> None:
    """Prints every waiver that actually suppressed a finding.

    Each line names the key, the file and the line number. No other text of the
    waived line is printed, the reason included: it is read in the file.

    Announcing `ALLOW_MARKER` matches instead would report a waiver for any
    line that merely mentions the marker — the row of IMPLEMENTATION_PLAN.md
    documenting it, for one — so the gate would claim to have waived something
    it never found. A control asserting an outcome it cannot support is the
    defect class this whole sprint exists to remove.

    Args:
        content: Full text of the staged file.
        path: Path of that file, for format selection.
        file_path: Path as staged, used in the message.
    """
    waived_findings = [(name, offset)
                       for name, waived, offset in _credible_findings(content, path)
                       if waived]
    if not waived_findings:
        return
    # One pass over the file: counting from the start for each finding is
    # quadratic on many waived lines.
    breaks = [match.start() for match in re.finditer("\n", content)]
    for name, offset in waived_findings:
        print(
            f"ℹ️  [ON_COMMIT] Secret scan waived for '{name}' "
            f"in {file_path}, line {bisect.bisect_left(breaks, offset) + 1}."
        )


def _blob_unless_absent(path: str) -> bytes | None:
    """Returns the staged content of one path, or None when there is none.

    Raises:
        subprocess.CalledProcessError: git cannot give content that the index
            says it holds, or the index query failed.
        OSError: git cannot be run.
    """
    try:
        return _staged_blob(path)
    except subprocess.CalledProcessError:
        if not _has_staged_blob(path):
            return None
        raise


# UTF-32 first: its little-endian mark starts with the UTF-16 one.
BYTE_ORDER_MARKS = (
    (codecs.BOM_UTF32_LE, "utf-32"),
    (codecs.BOM_UTF32_BE, "utf-32"),
    (codecs.BOM_UTF16_LE, "utf-16"),
    (codecs.BOM_UTF16_BE, "utf-16"),
    (codecs.BOM_UTF8, "utf-8-sig"),
)


def _staged_text(file_path: str) -> str | None:
    """Reads the staged content of one path as text, for the secret scan.

    Bytes that are not UTF-8 become replacement characters, so the ASCII text
    around them is still scanned. A leading byte order mark and every NUL byte
    are removed before decoding, which recovers the ASCII text of UTF-16 and
    UTF-32 with or without a mark; a mark further down the file is removed too.
    The patterns are anchored at the start of a line, where either would hide
    a secret. Line endings are normalised to `\\n`, which the patterns anchored
    at end of line need.

    Args:
        file_path: Path of the staged file, as written by git.

    Returns:
        The text, or None when the index holds no content to give: a deleted
        path, a gitlink or an unmerged path.

    Raises:
        SystemExit: With code 2 when git cannot give the content, or cannot
            tell whether there is content to give (`RA-11`).
    """
    try:
        raw = _blob_unless_absent(file_path)
    except (subprocess.CalledProcessError, OSError, ValueError) as exc:
        logger.exception("staged content unreadable: %s", file_path)
        block(f"Cannot read the staged content of {file_path}, commit refused: {exc}")
    if raw is None:
        return None
    for mark, _ in BYTE_ORDER_MARKS:
        if raw.startswith(mark):
            raw = raw.removeprefix(mark)
            break
    text = raw.replace(b"\0", b"").decode("utf-8", errors="replace")
    return text.replace("\ufeff", "").replace("\r\n", "\n").replace("\r", "\n")


JSON_WAIVER_REMEDY = (
    'If this is a false positive, add , "//": "# secret-scan: allow <reason>" '
    'right after that value, on the same line; if that object already has "//", '
    'use another key, such as "//2"; in an array of strings, put the marker '
    "inside the string. The reason is required and starts with a letter or a "
    "digit. The waiver is printed on every commit."
)


def _scan_file_for_secrets(file_path: str) -> str | None:
    """Scans one staged file and returns its violation message, if any.

    The content is read by `_staged_text`, whatever its encoding.

    Args:
        file_path: Path of the staged file, as written by git.

    Returns:
        The violation message for this file, or None when it is clean.

    Raises:
        SystemExit: With code 2 when git cannot give the staged content.
    """
    path = Path(file_path)

    if is_forbidden_secret_file(path):
        return f"Forbidden file staged: {file_path}"

    content = _staged_text(file_path)
    if content is None or _is_test_artifact(path):
        return None

    # Basic content scanning for API keys or secrets
    announce_waivers(content, path, file_path)

    leak = find_hardcoded_secret(content, path)
    if not leak:
        return None
    # The remedy travels with the refusal. A gate whose only visible option is
    # to disable it gets disabled: the affordance existed one round before this
    # message did, and a host that cannot find it is in the same position as a
    # host without it.
    found = f"Hardcoded secret assigned to '{leak}' in {file_path}. "
    # A comment after the line would break a JSON file.
    if _is_json_file(path):
        return found + JSON_WAIVER_REMEDY
    return found + (
        "If this is a false positive, append "
        "`# secret-scan: allow <reason>` to that line — the reason "
        "is required and the waiver is printed on every commit. "
        "The reason starts with a letter or a digit."
    )


@isolated_git()
def audit_secret_shielding() -> bool:
    """Certifies secret shielding (agents.md §3 secret_sovereignty / RA-09).

    A change with status `D` is not judged: removing a forbidden file is how a
    secret leaves the repository.
    """
    staged_files = get_staged_files(skip_deletions=True)

    violations = []
    for file_path in staged_files:
        reason = _scan_file_for_secrets(file_path)
        if reason:
            violations.append(reason)

    if violations:
        for v in violations:
            print(f"❌ [ON_COMMIT] Secret Violation: {v}")
        return False

    return True

def deploy_unlock_path() -> Path:
    """Resolve the deploy-unlock marker path for the current checkout mode.

    Nucleus mode (`scripts/_mode.is_nucleus`) keeps the marker at the
    repository root; host mode keeps the legacy `.agents/.deploy_unlock`
    submodule layout. Resolved at call time, not at import, so a nucleus
    deployment does not have to create a stray `.agents/` directory just to
    satisfy a host-only constant (`KI-052-9`, Sprint 053 `D2`).

    Returns:
        Path: `.deploy_unlock` in nucleus mode, `.agents/.deploy_unlock`
            in host mode.
    """
    return Path(".deploy_unlock") if is_nucleus() else Path(".agents/.deploy_unlock")

# Conventional Commit type + optional scope + description ending in #[Sprint_ID]
# (agents.md §5 historical_log). Example: "feat(auth): add login flow #078".
COMMIT_MSG_REGEX = re.compile(
    r"^(feat|fix|docs|chore|refactor|test|style|perf|ci|build|revert)"
    r"(\([\w\-./]+\))?!?: .+#\w+"
)


def read_hook_command() -> str:
    """Reads the PreToolUse payload from stdin and returns the Bash command.

    Claude Code invokes PreToolUse hooks on every matching tool call (here: every
    Bash call), passing {"tool_name": ..., "tool_input": {"command": ...}} on stdin.
    Returns "" when there is no payload (e.g. run manually for testing).
    """
    try:
        payload = json.load(sys.stdin)
    except (json.JSONDecodeError, ValueError):
        return ""
    return payload.get("tool_input", {}).get("command", "")


# One shell word, quoted parts included, and the blank between two words.
SHELL_WORD = r"""(?:"(?:\\.|[^"\\])*"|'[^']*'|\\.|[^\s"'\\;&|<>()`])+"""
SHELL_GAP = r"(?:[ \t]|\\\r?\n)+"
# git global options whose value is the next word.
GIT_VALUED_OPTIONS = ("-c", "--namespace", "--config-env", "--super-prefix",
                      "--attr-source")
# Global options that point git at another repository.
GIT_REPOSITORY_OPTIONS = ("-C", "--git-dir", "--work-tree")


def _git_call(subcommand: str, other_repository: bool) -> re.Pattern[str]:
    """Builds the recogniser of one git subcommand behind global options.

    Args:
        subcommand: The subcommand to find, such as `commit`.
        other_repository: Whether a call with `-C`, `--git-dir` or
            `--work-tree` still counts.

    Returns:
        The compiled pattern; a match ends right after the subcommand.
    """
    valued = GIT_VALUED_OPTIONS
    barred = ""
    if other_repository:
        valued += GIT_REPOSITORY_OPTIONS
    else:
        barred = rf"(?!(?:{'|'.join(GIT_REPOSITORY_OPTIONS)})(?![\w-]))"
    names = "|".join(valued)
    option = (rf"(?:(?:{names}){SHELL_GAP}{SHELL_WORD}"
              rf"|(?!(?:{names})(?![\w=-])){barred}-{SHELL_WORD})")
    return re.compile(
        rf"(?<![\w.-])git(?:{SHELL_GAP}{option})*{SHELL_GAP}{subcommand}(?![\w-])"
    )


GIT_COMMIT_CALL = _git_call("commit", other_repository=False)
GIT_PUSH_CALL = _git_call("push", other_repository=True)

# `git push <options> <remote> main` anywhere in the raw text, quoted or not.
PLAIN_PUSH = re.compile(
    r"git push\s+(?:-[^\s]+\s+)*\S+\s+(?:main|master)"
    r"""(?=\s|$|:(?![^\s'";&|)])|:(?:(?:refs/)?heads/)?(?:main|master)(?![\w./-]))"""
)
PROTECTED_BRANCH = re.compile(r"(?:(?:refs/)?heads/)?(?:main|master)")
HEREDOC_BODY = re.compile(
    r"""((?<!<)<<(?!<)-?[ \t]*\\?(['"]?)([\w.-]+)\2[^\n]*\n)"""
    r"""(?:.*?\n)??[ \t]*\3(?=[ \t]*(?:\)|$))""",
    re.DOTALL | re.MULTILINE,
)
QUOTED_OR_COMMENT = re.compile(
    r"""\\[\s\S]|"(?:\\[\s\S]|[^"\\])*(?:"|\Z)|'[^']*(?:'|\Z)|(?<![^\s;&|()])#[^\n]*"""
)
ARGUMENT_TOKEN = re.compile(
    rf"(?P<gap>{SHELL_GAP}|\r)"
    rf"|(?P<redirect>\d*(?:&>|[<>])[<>&|]*[ \t]*(?:{SHELL_WORD})?)"
    rf"|(?P<word>{SHELL_WORD})"
    r"|(?P<stop>[\s\S])"
)
PUSH_VALUED_OPTIONS = ("--push-option", "--repo", "--receive-pack", "--exec")


def _blank(match: re.Match[str]) -> str:
    """Hides the content of a quoted span or a comment, keeping its length."""
    span = match.group()
    if span.startswith("#"):
        return "_" * len(span)
    if span.startswith("\\") or len(span) < 2:
        return span
    return span[0] + "_" * (len(span) - 2) + span[-1]


def _push_arguments(text: str, start: int) -> list[str]:
    """Reads the words that follow `push`, up to the end of that command.

    Args:
        text: The command text.
        start: Offset right after the `push` word.

    Returns:
        The words, without their quotes, backslashes and redirections.
    """
    words = []
    for token in ARGUMENT_TOKEN.finditer(text, start):
        word = token.group("word")
        if token.group("stop") or (word and word.startswith("#")):
            break
        if word:
            words.append(re.sub(r"""\$?['"]|\\""", "", word))
    return words


def _pushed_refspecs(arguments: list[str]) -> list[str]:
    """Separates the refspecs of a push from its options and its remote.

    Args:
        arguments: The words after `push`.

    Returns:
        The refspecs. With `--repo`, every positional word, the first included.
    """
    positionals = []
    has_repo = False
    pending = iter(arguments)
    for word in pending:
        if word == "--":
            positionals.extend(pending)
            continue
        if not word.startswith("-"):
            positionals.append(word)
            continue
        has_repo = has_repo or word.split("=")[0] == "--repo"
        if word in PUSH_VALUED_OPTIONS or re.fullmatch(r"-[a-np-zA-Z0-9]*o", word):
            next(pending, None)
    return positionals if has_repo else positionals[1:]


def _targets_protected(refspec: str) -> bool:
    """Tells whether the destination of one refspec is `main` or `master`."""
    source, _, destination = refspec.lstrip("+").rpartition(":")
    return bool(PROTECTED_BRANCH.fullmatch(destination or source))


def _pushes_protected_branch(command: str) -> bool:
    """Tells whether a command pushes to `main` or `master`.

    Args:
        command: The raw Bash command text.

    Returns:
        True for the plain form anywhere in the text, and for any recognised
        push outside quotes, comments and heredoc bodies that names such a
        destination.
    """
    if PLAIN_PUSH.search(command):
        return True
    text = HEREDOC_BODY.sub(r"\1", command)
    masked = QUOTED_OR_COMMENT.sub(_blank, text)
    return any(
        _targets_protected(refspec)
        for call in GIT_PUSH_CALL.finditer(masked)
        for refspec in _pushed_refspecs(_push_arguments(text, call.end()))
    )


def is_blocked_push(command: str) -> bool:
    """RA-12 mechanical enforcement: pushes to main/master are blocked unless the
    deployment workflow has explicitly created the mode's deploy-unlock marker
    (`deploy_unlock_path`).

    Global git options before `push` are recognised, `-C`, `--git-dir` and
    `--work-tree` included. Not covered: git aliases; commands, remotes or
    branches built with variables or substitutions; pushes that name no
    destination (`git push` alone, `HEAD`, `:`, wildcard refspecs, `--all`,
    `--mirror`); quoted command words (`"git" push`, `git 'push'`); brace
    expansion (`git push origin {HEAD:main,x}`); and, inside quoted text or a
    heredoc body, every form other than `git push <options> <remote> main`.

    Args:
        command: The raw Bash command text.

    Returns:
        True when the push must be refused.
    """
    return _pushes_protected_branch(command) and not deploy_unlock_path().exists()


def is_git_commit(command: str) -> bool:
    """Tells whether a command holds a commit the commit gates must judge.

    The raw text is searched, quoted text included, so a mention also counts.
    Not covered: git aliases, commands built with variables, and calls with
    `-C`, `--git-dir` or `--work-tree`, which name another repository whose
    index this hook does not read.

    Args:
        command: The raw Bash command text.

    Returns:
        True when the gates must run.
    """
    return "git commit" in command or bool(GIT_COMMIT_CALL.search(command))


HEREDOC_COMMIT_MSG_REGEX = re.compile(
    r"-m\s+\"\$\(cat\s+<<-?\s*['\"]?(\w+)['\"]?\s*\n(.*?)\n\1\s*\)\"",
    re.DOTALL,
)


def extract_commit_message(command: str) -> str | None:
    """Pulls the -m message out of a git commit command, if present.

    Handles both a plain quoted string and the `-m "$(cat <<'EOF' ...
    EOF)"` heredoc idiom recommended for multi-line Conventional Commit
    bodies: this hook only ever sees the raw, unresolved bash command text
    (Claude Code's PreToolUse payload), never the shell-expanded result, so
    a heredoc's body has to be parsed out of the literal `-m "$(cat <<...`
    syntax explicitly — the naive quoted-string match below stops at the
    first embedded `"` and silently mis-extracts everything before the
    heredoc's actual content, which used to produce false COMMIT_MSG_VIOLATION
    reports for perfectly valid Conventional Commit messages.
    """
    heredoc = HEREDOC_COMMIT_MSG_REGEX.search(command)
    if heredoc:
        return heredoc.group(2)
    m = re.search(r"-m\s+(?:\"([^\"]*)\"|'([^']*)')", command)
    if not m:
        return None
    return m.group(1) if m.group(1) is not None else m.group(2)


def is_valid_commit_message(message: str) -> bool:
    """Conventional Commit + mandatory #[Sprint_ID] suffix (agents.md §5)."""
    first_line = message.splitlines()[0] if message else ""
    return bool(COMMIT_MSG_REGEX.match(first_line))


MANIFESTS = ("requirements", "package.json", "pyproject.toml")
# A manifest inside vendored material is not this project's dependency
# declaration. The retroactive run over 156 commits flagged two commits whose
# only "dependency changes" were package.json files under node_modules/ inside
# a vendored `-3rd` skill — nothing the author chose or controls.
VENDORED = ("node_modules/", "-3rd/", "/3rd/", "venv_skillopt/")
DEPENDENCY_LINE = re.compile(r"^Dependency:\s*\S+\s*[—-]\s*\S", re.MULTILINE)


def _has_repro_trailer(message: str, staged: list[str]) -> bool:
    """Tells whether the message carries one acceptable `Repro:` trailer.

    The path of a test-id trailer must be among the staged files: the presence
    check already requires a staged test, and an unstaged path would be a claim
    about a file this commit does not touch. The short SHA is deliberately not
    checked against the real parent, because a rebase rewrites it.

    Args:
        message: The commit message.
        staged: Paths staged for this commit.

    Returns:
        bool: True when a `Repro: manual` or a staged test-id trailer is present.
    """
    claims = parse_trailers(message)
    if any(c.kind == "manual" for c in claims):
        return True
    return any(c.path in staged for c in claims)


def audit_regression_test(message: str, staged: list[str]) -> str | None:
    """A bug fix must ship its test and record that it reproduced the bug.

    Measured here: either a `Repro: manual` CLAIM naming a SPRINT_LOG section,
    which is the route when no test can show the defect, or the PRESENCE of a
    staged test file plus a `Repro:` trailer naming that test and the short SHA
    at which it failed. Nothing here observes
    ordering: whether the test failed before the fix is observed afterwards by
    the replay `scripts/check_fix_reproduces.py --range <base>..HEAD` at QA
    Gate 1 (`RA-13 SEQUENTIAL_GATES`; a per-commit replay is too slow for a hook).

    A fix commit is any subject `FIX_SUBJECT_RE` matches (`fix(`, `fix:`,
    `fix!:`, `fix(x)!:`), the pattern `warn_remediation_chain` also uses; the
    messages below say `fix(` for all of them.

    Exempt by design, following the PR #27 lesson that a gate must recognise
    the legitimate case instead of blocking everything that resembles the
    illegitimate one: a `fix(` commit that stages no source file at all has
    nothing to write a test against. Test and source paths are the shared
    definitions of `scripts/_repro_grammar.py`, the ones the replay uses.

    It judges `staged` as its caller read it, and it has two callers. The
    PreToolUse guard in this file reads the index before the agent's command
    runs, so it does not see files that command stages itself (`git add x &&
    git commit`, `git commit -a`). The git `commit-msg` hook
    (`hooks/on_commit_msg.py`, installed by `scripts/install.py`) reads the
    index git is committing, so it does judge them; pinned by
    `tests/test_code_craft_gates.py::test_commit_msg_hook_judges_files_added_in_the_same_command`
    and `::test_commit_msg_hook_judges_files_staged_by_commit_all`. Where that
    git hook is not installed, only the Gate 1 replay sees those files.

    Args:
        message: The commit message.
        staged: Paths staged for this commit.

    Returns:
        str | None: Failure reason, or None when the commit passes.
    """
    if not FIX_SUBJECT_RE.match(message.lstrip()):
        return None  # Any fix form: `fix(`, `fix:`, `fix!:`, `fix(x)!:` (QA2-4(b)).
    if not any(is_source_path(path) for path in staged):
        return None  # Tests, documentation or .yml/.yaml/.toml configuration only.
    if any(c.kind == "manual" for c in parse_trailers(message)):
        return None  # `Repro: manual` is the alternative when no test can show the defect.
    if not any(is_test_path(path) for path in staged):
        return ("A `fix(` commit that stages source must stage the test that proves the bug "
                "(rules/code_craft.md §6): write the failing test, record the failure in a "
                "`Repro:` trailer, then fix. When no test can show the defect, carry "
                "`Repro: manual \u2014 <SPRINT_LOG section>` naming where the reproduction is "
                "recorded. Relabelling the fix as `refactor(` or `chore(` is not a route.")
    if _has_repro_trailer(message, staged):
        return None
    return ("A `fix(` commit that stages source must carry a `Repro:` trailer, in one of two forms: "
            "`Repro: <test id> \u2014 fails at <7-40 hex sha>` (`--` also "
            "accepted as the separator), or `Repro: manual \u2014 <SPRINT_LOG section>`. "
            "<test id> is a staged test path, optionally with ::node. The trailer is a claim; "
            "`scripts/check_fix_reproduces.py --range <base>..HEAD` verifies it at QA Gate 1.")


PACKAGE_NAME = re.compile(r'^\s*"?([A-Za-z0-9_.@/-]+)"?\s*[:=><~^"]')
# A manifest with one of these suffixes must decode, or the commit is refused.
# Any other manifest, an image for one, may be binary. One exception: a `.in`
# that only the single-suffix condition of `_is_requirements_file` accepts, with
# no entry of `MANIFESTS` in its path, is skipped (`_must_decode`).
TEXT_MANIFEST_SUFFIXES = (
    "", ".txt", ".in", ".pip", ".json", ".toml", ".cfg", ".yml", ".yaml",
)
# Index modes of a side of a diff that holds no file content.
NO_BLOB_MODES = ("000000", GITLINK_MODE)

# The tables of `pyproject.toml` that are read as TOML: the key path, where "*"
# stands for every key, and the expected type of the value. A list holds
# requirement strings; the keys of a dict are package names.
TOML_DEPENDENCY_TABLES: tuple[tuple[tuple[str, ...], type], ...] = (
    (("build-system", "requires"), list),
    (("project", "dependencies"), list),
    (("project", "optional-dependencies", "*"), list),
    (("dependency-groups", "*"), list),
    (("tool", "poetry", "dependencies"), dict),
    (("tool", "poetry", "dev-dependencies"), dict),
    (("tool", "poetry", "group", "*", "dependencies"), dict),
    (("tool", "uv", "dev-dependencies"), list),
    (("tool", "uv", "constraint-dependencies"), list),
    (("tool", "pdm", "dev-dependencies", "*"), list),
    (("tool", "hatch", "envs", "*", "dependencies"), list),
    (("tool", "hatch", "envs", "*", "extra-dependencies"), list),
    (("tool", "rye", "dev-dependencies"), list),
    (("tool", "flit", "metadata", "requires"), list),
)
# A requirement string names a package when its leading word is followed by the
# end, extras, an operator, a marker, a URL or a parenthesis. An option such as
# `-e`, a path and a bare address name none.
REQUIREMENT_NAME = re.compile(
    r"\s*([A-Za-z0-9][A-Za-z0-9._-]*)(?=\s*(?:\Z|[\[<>=!~;@(]))"
)
# A quoted string on one line, for a base that cannot be read as TOML.
QUOTED_STRING = re.compile(r"""(?:"([^"\n]*)")|(?:'([^'\n]*)')""")

# The lists of `_is_requirements_file`, each compared without case.
REQUIREMENTS_SUFFIXES = (".txt", ".in", ".pip")
REQUIREMENTS_NAME_WORDS = ("requirements", "constraints")
REQUIREMENTS_FOLDERS = ("requirements", "constraints", "reqs")
# The `.in` names that are templates of something else.
TEMPLATE_NAMES = ("Makefile.in", "MANIFEST.in", "configure.in")
# The comment pattern of pip, written so that a run of blanks is read once.
REQUIREMENT_COMMENT = re.compile(r"(?<!\S)#.*")
# A whole line in the shape of a PEP 508 requirement: a name, optional extras,
# then the end, an operator, `;`, `@`, `(` or a pip option (`--...`, `-C`). No two
# neighbouring repetitions can take the same characters, so a match is linear.
REQUIREMENT_LINE = re.compile(
    r"(?P<name>[A-Za-z0-9](?:[A-Za-z0-9._-]*[A-Za-z0-9])?)"
    r"(?:\s*\[[A-Za-z0-9._,\s-]*\])?\s*"
    r"(?P<after>===|==|~=|!=|<=|>=|<|>|;|@|\(|(?<=\s)(?:--|-C)|$)"
)
# The archive suffixes pip 26.0.1 lists (`ARCHIVE_EXTENSIONS`).
ARCHIVE_SUFFIXES = (
    ".whl", ".zip", ".tar", ".tar.gz", ".tgz", ".tar.bz2", ".tbz",
    ".tar.xz", ".txz", ".tlz", ".tar.lz", ".tar.lzma",
)


def _is_manifest(path: str) -> bool:
    """Tells whether a path is read for dependencies of this project.

    Read: a path that holds an entry of `MANIFESTS`, in that case, or that
    `_is_requirements_file` accepts, and in both cases holds no entry of
    `VENDORED`, in that case.

    Limit: every other file that declares dependencies passes unread and
    without a warning, for example `dev.txt` outside the folders of
    `REQUIREMENTS_FOLDERS`, `setup.py`, `setup.cfg`, `Pipfile`, `go.mod` or
    `Cargo.toml`, and so does a `.in` that `_must_decode` lets be skipped
    because it cannot be decoded. A text that declares no dependency is read
    all the same when its path meets one of the conditions.
    """
    return ((any(m in path for m in MANIFESTS) or _is_requirements_file(path))
            and not any(v in path for v in VENDORED))


@isolated_git()
def _git_bytes(*args: str) -> bytes:
    """Returns the output of one git query about the staged manifests.

    Raises:
        SystemExit: With code 2 when git fails, because an empty answer would
            pass the audit (`RA-11`).
    """
    result = subprocess.run(
        [*GIT_COMMAND, *args], env=_git_environment[-1], capture_output=True, check=False
    )
    if result.returncode != 0:
        error = result.stderr.decode("utf-8", errors="replace").strip()
        block(f"Cannot diff the staged manifests, commit refused: {error}")
    return result.stdout


def _staged_manifest_sides(manifests: list[str]) -> list[tuple[str, str, str]]:
    """Lists the blobs on each side of the staged manifest changes.

    A deleted manifest is included even when `manifests` omits it, so the
    names of a renamed one are not read as new. An unmerged path is left out.

    Args:
        manifests: Staged manifest paths.

    Returns:
        Tuples of path, base blob id and staged blob id; an id is empty when
        that side holds no file.
    """
    fields = os.fsdecode(_git_bytes(
        "-c", "diff.relative=false", "diff", "--cached", "--raw", "-z", "--no-renames", "--no-abbrev"
    )).split("\0")
    sides = []
    for meta, path in zip(fields[::2], fields[1::2]):
        old_mode, new_mode, old_id, new_id, status = meta.lstrip(":").split()
        deleted = status == "D" and _is_manifest(path)
        if status == "U" or not (deleted or path in manifests):
            continue
        sides.append((path,
                      "" if old_mode in NO_BLOB_MODES else old_id,
                      "" if new_mode in NO_BLOB_MODES else new_id))
    return sides


def _manifest_text(blob_id: str) -> str | None:
    """Decodes one manifest blob by its byte order mark, else as UTF-8.

    The blob is read as stored, so no attribute, filter or diff setting can
    hide it.

    Args:
        blob_id: Object id of the blob, or empty for a side with no file.

    Returns:
        The text, or None when the result still holds a NUL character: binary
        content, or UTF-16 without a byte order mark.

    Raises:
        SystemExit: With code 2 when git cannot give the blob.
    """
    if not blob_id:
        return ""
    raw = _git_bytes("cat-file", "blob", blob_id)
    encoding = next(
        (codec for mark, codec in BYTE_ORDER_MARKS if raw.startswith(mark)), "utf-8"
    )
    text = raw.decode(encoding, errors="replace")
    return None if "\0" in text else text


def _staged_manifest_text(path: str, blob_id: str) -> str | None:
    """Decodes the staged side of one manifest, or refuses the commit.

    Args:
        path: Staged manifest path.
        blob_id: Object id of the staged blob, or empty for a deleted path.

    Returns:
        The text, or None for a file that cannot be decoded and is skipped: a
        suffix outside `TEXT_MANIFEST_SUFFIXES`, or a `.in` that `_must_decode`
        excepts.

    Raises:
        SystemExit: With code 2 when git cannot give the blob, or when a path
            that `_must_decode` accepts cannot be decoded.
    """
    text = _manifest_text(blob_id)
    if text is None and _must_decode(path):
        block(f"Cannot decode the manifest {path}, commit refused: save it as UTF-8.")
    return text


def _must_decode(path: str) -> bool:
    """Tells whether a manifest that cannot be decoded refuses the commit.

    Its suffix is one of `TEXT_MANIFEST_SUFFIXES`. A `.in` also needs an entry
    of `MANIFESTS` in its path, or `_is_named_as_requirements`.
    """
    suffix = Path(path).suffix.lower()
    if suffix not in TEXT_MANIFEST_SUFFIXES:
        return False
    return (suffix != ".in" or any(m in path for m in MANIFESTS)
            or _is_named_as_requirements(path))


def _package_names(lines: Counter[str]) -> set[str]:
    """Names declared by the given manifest lines."""
    return {match.group(1) for match in map(PACKAGE_NAME.match, lines) if match}


def _is_named_as_requirements(path: str) -> bool:
    """Tells whether the name or a folder of a path says requirements.

    The name holds a word of `REQUIREMENTS_NAME_WORDS`, or one of the folders
    is named exactly as an entry of `REQUIREMENTS_FOLDERS`; both without case
    (`str.casefold`).
    """
    file = Path(path)
    name = file.name.casefold()
    return (any(word in name for word in REQUIREMENTS_NAME_WORDS)
            or any(part.casefold() in REQUIREMENTS_FOLDERS for part in file.parts[:-1]))


def _is_requirements_file(path: str) -> bool:
    """Tells whether a path is read as a requirements file.

    Its suffix is one of `REQUIREMENTS_SUFFIXES`, and at least one of these
    holds, all compared without case (`str.casefold`):

    1. its name holds `requirements` or `constraints`;
    2. one of its folders is named exactly `requirements`, `constraints` or
       `reqs`;
    3. it is a `.in` with a single suffix and is not named as one of
       `TEMPLATE_NAMES`.
    """
    file = Path(path)
    suffix = file.suffix.casefold()
    if suffix not in REQUIREMENTS_SUFFIXES:
        return False
    if _is_named_as_requirements(path):
        return True
    return (suffix == ".in" and len(file.suffixes) == 1
            and file.name.casefold() not in map(str.casefold, TEMPLATE_NAMES))


def _logical_lines(text: str) -> Iterator[str]:
    """Yields the lines of a requirements file as pip reads them.

    A line that ends in a backslash is joined with the next one, unless it is a
    comment line, which ends a continuation. Comments and outer blanks are then
    removed.
    """
    parts: list[str] = []
    for line in text.splitlines():
        is_comment = line.lstrip().startswith("#")
        if line.endswith("\\") and not is_comment:
            parts.append(line.strip("\\"))
            continue
        # The blank keeps the `#` of a comment line a comment after the join.
        parts.append(f" {line}" if is_comment else line)
        yield REQUIREMENT_COMMENT.sub("", "".join(parts)).strip()
        parts = []
    yield REQUIREMENT_COMMENT.sub("", "".join(parts)).strip()


def _required_names(lines: Counter[str]) -> set[str]:
    """Names of the lines that have the shape of a PEP 508 requirement.

    A name with a suffix of `ARCHIVE_SUFFIXES` is a local file, unless `@`
    follows it.
    """
    return {
        match["name"]
        for match in map(REQUIREMENT_LINE.match, lines)
        if match and (match["after"] == "@"
                      or not match["name"].lower().endswith(ARCHIVE_SUFFIXES))
    }


def _normalised(name: str) -> str:
    """The form of a package name that PyPI compares (PEP 503)."""
    return re.sub(r"[-_.]+", "-", name).lower()


def _unnamed_in(names: set[str], others: set[str]) -> set[str]:
    """The names that `others` holds in no PyPI spelling."""
    known = set(map(_normalised, others))
    return {name for name in names if _normalised(name) not in known}


def _table_values(node: object, keys: tuple[str, ...]) -> Iterator[object]:
    """Yields what a parsed document holds at the key path `keys`."""
    if not keys:
        yield node
        return
    if not isinstance(node, dict):
        return
    for child in node.values() if keys[0] == "*" else [node.get(keys[0])]:
        yield from _table_values(child, keys[1:])


def _declared_names(value: object, kind: type) -> list[str]:
    """Package names of one dependency table; an unexpected type holds none.

    An entry of a list that is no string, `include-group` for one, is no
    package. In a dict, `python` is the interpreter constraint.
    """
    if not isinstance(value, kind):
        return []
    if kind is dict:
        return [key for key in value if _normalised(key) != "python"]
    found = (REQUIREMENT_NAME.match(entry) for entry in value if isinstance(entry, str))
    return [match.group(1) for match in found if match]


def _table_names(path: str, text: str) -> set[str] | None:
    """Reads the names of `TOML_DEPENDENCY_TABLES` from one side of a file.

    Args:
        path: Staged manifest path, for the warning.
        text: Content of that side, empty for a side with no file.

    Returns:
        The names, or None with a warning when the text cannot be read as TOML.
    """
    try:
        import tomllib  # Python 3.11 or newer.

        document = tomllib.loads(text)
    except Exception as error:  # noqa: BLE001 - fault boundary: the line rule still judges
        logger.warning("%s: a side cannot be read as TOML, its TOML tables are not read: %s",
                       path, type(error).__name__)
        return None
    return {
        name
        for keys, kind in TOML_DEPENDENCY_TABLES
        for value in _table_values(document, keys)
        for name in _declared_names(value, kind)
    }


def _written_names(text: str) -> set[str]:
    """Names that a text which is not valid TOML may already declare.

    These are the names of the line rule and of the quoted strings, outside the
    lines that start with `#`.
    """
    body = "\n".join(line for line in text.splitlines() if not line.lstrip().startswith("#"))
    quoted = [double or single for double, single in QUOTED_STRING.findall(body)]
    return _package_names(Counter(body.splitlines())) | set(_declared_names(quoted, list))


def _pyproject_table_names(path: str, base: str, staged: str) -> tuple[set[str], set[str]]:
    """Table names of both sides of a `pyproject.toml`.

    A staged side that cannot be read as TOML gives no table name on either
    side. A base that cannot be read gives the names of `_written_names`, so
    that the dependencies it already had are not all read as new.

    Returns:
        The names before the change and the names after it.
    """
    staged_names = _table_names(path, staged)
    if staged_names is None:
        return set(), set()
    base_names = _table_names(path, base)
    return (_written_names(base) if base_names is None else base_names), staged_names


@isolated_git()
def newly_added_dependencies(manifests: list[str]) -> set[str]:
    """Package names the staged change introduces, ignoring bumps and removals.

    Firing on any touch of a manifest was the first version of this check, and
    the retroactive run over 156 commits rejected 3 of 3 — including version
    bumps and removals, where demanding a justification line is nonsense.

    The base and staged contents are compared, not the diff text. A base that
    cannot be decoded counts as empty.

    The line rule: a line that the manifests, taken together, hold more often
    after the change than before it is added, the opposite is removed. A line
    is named only when its leading word (letters, digits, `_.@/-`), alone or in
    double quotes, is followed, after optional white space, by one of
    `: = > < ~ ^ "`.

    A requirements file (`_is_requirements_file`) is read a second way, in
    addition: its logical lines (`_logical_lines`) are compared in the same
    manner, apart from the other files, and an added or removed one is also
    named when it has the shape of `REQUIREMENT_LINE`.

    The result is the names of the added lines of both readings, joined with
    the names that the staged `pyproject.toml` files hold in the tables of
    `TOML_DEPENDENCY_TABLES`, minus the names of the removed lines of both
    readings and the names that the base of those files held in those tables.
    The names are compared as PyPI does (PEP 503). A word in any other line of
    a base file does not remove a name. `package.json` files hold npm names:
    they are judged by the line rule among themselves, as spelled.

    When the staged side of a `pyproject.toml` is not valid TOML, or `tomllib`
    is missing (Python older than 3.11), the line rule alone judges that file
    and a warning says so; the commit is not refused for it. When only the base
    is not valid TOML, the warning is the same, and the names of its lines and
    of its quoted strings stand for its tables.

    Silent passes: a name that a removed line of any of these files also had,
    so a new value under a removed key is not seen. In a requirements file: a
    line that the line rule cannot name and that has no requirement shape, such
    as a path, a local archive, an option line (`-e ...#egg=name` too), a bare
    or `git+...` address, a name built from `${...}`, a second package after
    the first on one line, or a line that pip joins to a trailing comment; what
    a file named by `-r` or `-c` holds outside the staged manifests. A manifest
    that is no requirements file, `requirements.yml` or `requirements.lock` for
    one, has the line rule alone, which cannot name a bare name. In a
    `pyproject.toml`: in a table outside the list, an entry that the line rule
    cannot name, such as `"requests[socks]>=2"`; in a listed table, a path, an
    option such as `-e` and a bare address; dependencies declared `dynamic`; a
    new version, extra, marker, URL or source of a name that a listed table of
    the base of any of these files declared; when a base is not valid TOML, a
    name that it only quotes or writes at the start of a line.

    False refusals: any added line so shaped counts, a dependency or not. In a
    requirements file that includes a line of one word, such as a heading, a
    local directory without `./` or a version alone (`1.2.3`); a word before
    `(`, `;`, an operator, `@` or ` --`, as in `Note (draft)`; the name in
    `name @ file:...`. Other examples: a `--hash=` line when the change removes
    none, a new
    `--index-url=...` line, a change of the case of a `package.json` name,
    prose such as `Note: read this`, and in a `pyproject.toml` a key line such
    as `dependencies`, `version` or `requires-python` that is added and not
    removed, also in a new file whose packages are all declared elsewhere. Only
    the staged files are read, so a name that an unchanged `pyproject.toml`
    declares is new.

    Args:
        manifests: Staged manifest paths.

    Returns:
        The new names, spelled as in the manifest.

    Raises:
        SystemExit: With code 2 when git fails, or when a staged manifest with
            a suffix of `TEXT_MANIFEST_SUFFIXES` cannot be decoded (`RA-11`),
            except a `.in` that `_must_decode` excepts, which is skipped.
    """
    before: Counter[str] = Counter()
    after: Counter[str] = Counter()
    npm_before: Counter[str] = Counter()
    npm_after: Counter[str] = Counter()
    required_before: Counter[str] = Counter()  # Logical lines of requirements files.
    required_after: Counter[str] = Counter()
    tables_before: set[str] = set()
    tables_after: set[str] = set()
    for path, old_id, new_id in _staged_manifest_sides(manifests):
        staged_text = _staged_manifest_text(path, new_id)
        if staged_text is None:
            continue
        base_text = _manifest_text(old_id) or ""
        base_name = Path(path).name
        if base_name == "pyproject.toml":
            old_names, new_names = _pyproject_table_names(path, base_text, staged_text)
            tables_before |= old_names
            tables_after |= new_names
        is_npm = base_name == "package.json"
        (npm_before if is_npm else before).update(base_text.splitlines())
        (npm_after if is_npm else after).update(staged_text.splitlines())
        if _is_requirements_file(path):
            required_before.update(_logical_lines(base_text))
            required_after.update(_logical_lines(staged_text))
    gained = (_package_names(after - before) | tables_after
              | _required_names(required_after - required_before))
    known = (tables_before | _package_names(before - after)
             | _required_names(required_before - required_after))
    npm_added = _package_names(npm_after - npm_before) - _package_names(npm_before - npm_after)
    return npm_added | _unnamed_in(gained, known)


def audit_dependency_justification(message: str, staged: list[str]) -> str | None:
    """A new dependency must say why it earned its place (code_craft.md §7).

    `agents.md §8` governs how a dependency is installed; nothing governed
    whether it should enter. Every dependency is permanent code the project
    does not control.

    Exempt: `chore(deps)`, which is the conventional prefix for version
    maintenance rather than admission of something new.

    What is seen as new, and what passes unseen: `newly_added_dependencies`.

    Args:
        message: The commit message.
        staged: Paths staged for this commit.

    Returns:
        str | None: Failure reason, or None when the commit passes.
    """
    if message.startswith("chore(deps"):
        return None
    manifests = [path for path in staged if _is_manifest(path)]
    if not manifests or not newly_added_dependencies(manifests):
        return None
    if DEPENDENCY_LINE.search(message):
        return None
    return ("This commit adds a dependency without justifying it "
            "(rules/code_craft.md §7). Add a line `Dependency: <name> — <reason>` to the "
            "commit message, or use `chore(deps)` if it is version maintenance rather "
            "than a new dependency.")


SPRINT_BRANCH_RE = re.compile(r"^ai-sprint/(\d+)$")
SPRINT_DIR_RE = re.compile(r"^docs/sprints/(\d+)-[^/]+$")
COMMIT_SPRINT_SUFFIX = re.compile(r"#(\d+)\s*$")


@isolated_git()
def _current_branch() -> str | None:
    """Returns the checked-out branch name, or None on a detached HEAD.

    Mirrors `scripts/branch_sovereignty.py:current_branch`. Kept as its own
    call rather than an import: `hooks/` has no jurisdiction to grow a
    dependency on `scripts/`, and the check is one `git` call either way.

    Raises:
        SystemExit: With code 2 when git fails, because None passes the
            task_scope audit (`RA-11`). Exit 1 of this query is git's answer
            for a detached HEAD, not a failure.
    """
    result = subprocess.run(
        [*GIT_COMMAND, "symbolic-ref", "--quiet", "--short", "HEAD"],
        env=_git_environment[-1], capture_output=True, text=True, check=False,
    )
    if result.returncode == 1:
        return None
    if result.returncode != 0:
        block(f"Cannot read the current branch, commit refused: {result.stderr.strip()}")
    return result.stdout.strip()


def _commit_sprint_suffix(message: str) -> str | None:
    """Returns the digits of a commit message's `#[ID]` suffix.

    Args:
        message: The commit message.

    Returns:
        The numeric suffix as written (zero-padding preserved), or None when
        the first line carries no trailing `#<digits>` (e.g. a hotfix `#H003`).
    """
    first_line = message.splitlines()[0] if message else ""
    match = COMMIT_SPRINT_SUFFIX.search(first_line)
    return match.group(1) if match else None


def _sprint_dir_for(sprint_id: str, staged: list[str]) -> str | None:
    """Finds the canonical sprint directory naming one numeric sprint ID.

    Checked against staged paths first, because Phase 3's very first commit
    creates the directory in the same commit that names it: the directory
    does not exist on disk yet when that commit is evaluated. Falls back to
    the working tree, which covers every later commit of the sprint.

    Args:
        sprint_id: The sprint's numeric ID, zero-padded or not (e.g. "052").
        staged: Paths staged for this commit.

    Returns:
        The directory's relative path (e.g. "docs/sprints/052-core-pipeline"),
        or None when no directory anywhere names this sprint.
    """
    target = int(sprint_id)
    for path in staged:
        parts = path.split("/")
        if len(parts) < 3 or parts[0] != "docs" or parts[1] != "sprints":
            continue
        match = SPRINT_DIR_RE.match(f"docs/sprints/{parts[2]}")
        if match and int(match.group(1)) == target:
            return f"docs/sprints/{parts[2]}"

    sprints_root = Path("docs/sprints")
    if not sprints_root.is_dir():
        return None
    for entry in sprints_root.iterdir():
        if not entry.is_dir():
            continue
        match = SPRINT_DIR_RE.match(f"docs/sprints/{entry.name}")
        if match and int(match.group(1)) == target:
            return f"docs/sprints/{entry.name}"
    return None


def audit_task_scope_precondition(message: str, staged: list[str]) -> str | None:
    """A sprint commit outside its own directory needs `task_scope.md` first.

    `ADR-0007` / `D7` (`docs/sprints/052-core-pipeline/IMPLEMENTATION_PLAN.md`):
    Sprint 051 ran all five of its phases in-session and produced
    `task_scope.md` only at Closeout — the enforcement gap this guard closes,
    found inside the repository that owns the rule. Commits that stay inside
    `docs/sprints/[ID]-*/` (the plan, the log, the scope itself) always pass,
    because Phases 3-4 write nothing else *inside the sprint directory*
    before Phase 4.3 produces the scope. The one Phase 4 write outside that
    directory is Phase 4.2's P2 skill forge (`workflows/pipeline_workflow.md`
    Phase 4.2 row; `agents/skill_architect.md` `skill_search` P2 rung), which
    lands at the host forge destination (e.g. `.claude/skills/`), not under
    `docs/sprints/`; this guard still requires that forge commit to land
    after `task_scope.md` exists (4.3).

    Args:
        message: The commit message.
        staged: Paths staged for this commit.

    Returns:
        str | None: Failure reason, or None when the commit passes.
    """
    branch = _current_branch()
    branch_match = SPRINT_BRANCH_RE.match(branch) if branch else None
    if not branch_match:
        return None

    commit_id = _commit_sprint_suffix(message)
    if commit_id is None or int(commit_id) != int(branch_match.group(1)):
        return None

    sprint_dir = _sprint_dir_for(branch_match.group(1), staged)
    inside_prefix = f"{sprint_dir}/" if sprint_dir else None
    outside = [p for p in staged if not inside_prefix or not p.startswith(inside_prefix)]
    if not outside:
        return None

    scope_path = f"{sprint_dir}/task_scope.md" if sprint_dir else None
    scope_present = bool(scope_path) and (scope_path in staged or Path(scope_path).exists())
    if scope_present:
        return None

    return (
        f"Commit stages paths outside {inside_prefix or 'the sprint directory'} "
        "while task_scope.md is absent (agents.md §0, ADR-0007 D7). Phase 4.3 "
        "must produce docs/sprints/[ID]-*/task_scope.md before this sprint "
        "touches any other tree."
    )


def audit_submodule_purity() -> str | None:
    """Refuse a host commit while the framework submodule carries host work.

    `agents.md §3 jurisdiction`. Delegates to `scripts/submodule_purity.py` so
    the rule has one implementation rather than two that can drift apart — the
    close-time gate (`close_workflow.md` Phase 5) invokes the same script.

    Returns:
        str | None: the refusal reason, or None in nucleus mode / when clean.
    """
    script = Path(__file__).resolve().parent.parent / "scripts" / "submodule_purity.py"
    if not script.exists():
        # A missing check is reported by RA-16's invocation coverage, not
        # silently treated as a pass here.
        return None
    result = subprocess.run(
        [sys.executable, str(script)], capture_output=True, text=True, check=False
    )
    if result.returncode == 0:
        return None
    return (result.stderr.strip() or
            "Host work found inside the .agents submodule (agents.md §3 jurisdiction).")


def block(reason: str) -> None:
    # Claude Code only feeds stderr back to the model on a blocking hook, and
    # only exit code 2 actually blocks (RA-11 HOOK_BLOCKING_SEMANTICS).
    print(f"❌ [DEVOPS AGENT] {reason}", file=sys.stderr)
    sys.exit(2)


# The message audits: every `audit_*(message, staged)` function of this module,
# each with the telemetry code the PreToolUse guard below logs when it refuses
# (`hooks/on_commit_msg.py` runs the same audits and logs
# `MESSAGE_GATE_VIOLATION` instead).
MESSAGE_AUDITS: tuple[tuple[Callable[[str, list[str]], str | None], str], ...] = (
    (audit_regression_test, "REGRESSION_TEST_MISSING"),  # rules/code_craft.md §6
    (audit_dependency_justification, "DEPENDENCY_UNJUSTIFIED"),  # rules/code_craft.md §7
    (audit_task_scope_precondition, "TASK_SCOPE_PRECONDITION"),  # D7, ADR-0007
)


FIX_SUBJECT_RE = re.compile(r"^fix(\([^)]*\))?!?:|^fix\(", re.IGNORECASE)
# An object name, abbreviated or full: SHA-1 has 40 digits, SHA-256 has 64.
COMMIT_ID_RE = re.compile(r"[0-9a-f]{7,64}")


def warn_remediation_chain(message: str) -> None:
    """Prints the A-1 fix-chain report to stderr when the commit is a `fix(`.

    Warning only (`RA-11`): whatever the chain script reports, a git failure
    inside it included, this causes no exit 2. A failure to isolate the
    repository before the script starts does refuse. The script runs in the
    environment of `isolated_git`, which its git queries inherit. Range base: the
    `last_close_commit` stored in `docs/active_state.json` (the commit where
    the last sprint close sealed), as `<last_close_commit>..HEAD`. The hook
    runs before the new commit exists, so the range covers the sprint's
    commits so far, not the commit being made. The anchor is agent-writable, so
    the field is used only when the whole value is a commit id
    (`COMMIT_ID_RE`); any other value would reach git as an argument. When the
    field is missing, unreadable or not a commit id, the check is skipped with a
    one-line warning that does not show the value. The chain script
    is resolved from this file's location, which holds in nucleus and host
    (`.agents/`) layouts alike.

    Args:
        message: The commit message being made.

    Raises:
        SystemExit: With code 2 when the repository cannot be isolated.
    """
    if not FIX_SUBJECT_RE.match(message.lstrip()):
        return
    try:
        content = safe_write.read_bytes("docs/active_state.json")
        if content is None:
            raise ValueError("docs/active_state.json absent")
        state = json.loads(content)
        base = state.get("last_close_commit")
        if not isinstance(base, str) or not COMMIT_ID_RE.fullmatch(base):
            raise ValueError("last_close_commit absent or not a commit id")
        script = Path(__file__).resolve().parent.parent / "scripts" / "check_remediation_chain.py"
        with isolated_git() as env:
            proc = subprocess.run(
                [sys.executable, str(script), "--range", f"{base}..HEAD"],
                env=env, capture_output=True, text=True, check=False, timeout=60,
            )
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        logger.warning("remediation chain check skipped: %s", exc)
        print(f"[DEVOPS AGENT] remediation chain check skipped: {exc}", file=sys.stderr)
        return
    report = (proc.stdout + proc.stderr).strip()
    if report:
        print(f"[DEVOPS AGENT] A-1 remediation chain (warning only):\n{report}", file=sys.stderr)


def _run_commit_message_guards(command: str) -> None:
    """Runs the guards that need the parsed commit message.

    They are Guard 2, `is_valid_commit_message`, and every entry of
    `MESSAGE_AUDITS`. This hook can read the message only on the agent path
    (the Bash command carries `-m`). At native pre-commit time git has not yet finalised
    COMMIT_EDITMSG, so reading it there would test the PREVIOUS commit's
    message — worse than not checking. Terminal and IDE commits are judged
    instead by the git `commit-msg` hook, `hooks/on_commit_msg.py`, installed
    by `scripts/install.py`, which runs the same guards; where that hook
    is not installed, a native commit passes no message gate.

    Args:
        command: The raw Bash command text from the PreToolUse payload.
    """
    message = extract_commit_message(command)
    if message is None:
        return

    # Guard 2 (agents.md §5): Conventional Commit + #[Sprint_ID] suffix.
    if not is_valid_commit_message(message):
        log_error("on_commit", "COMMIT_MSG_VIOLATION", f"Non-conforming message: {message[:80]}")
        block("Commit message must follow Conventional Commits and end with the "
              "#[Sprint_ID] suffix, e.g. \"feat(auth): add login flow #078\" (agents.md §5).")

    staged = get_staged_files()
    for audit, code in MESSAGE_AUDITS:
        if reason := audit(message, staged):
            log_error("on_commit", code, message[:80])
            block(reason)
    warn_remediation_chain(message)


def _mirror_state_best_effort() -> None:
    """Mirrors the state anchor; a failure is logged and never blocks."""
    try:
        from hooks.state_mirror import mirror_active_state
        mirror_active_state()
    except Exception:
        logger.warning("state mirror failed, commit not blocked", exc_info=True)


def _run_gates() -> None:
    """Runs every gate that applies to the hook's payload.

    Raises:
        SystemExit: With code 0 to allow and 2 to refuse.
    """
    command = read_hook_command()

    # Guard 1 (RA-12): no direct pushes to main/master outside deployment.
    if command and is_blocked_push(command):
        log_error("on_commit", "BRANCH_VIOLATION", "Direct push to main/master blocked (RA-12)")
        block("Push to main/master is PROHIBITED (RA-12 Branch Discipline). "
              "Merge through the deployment workflow (/agents:deployment), which creates "
              f"{deploy_unlock_path()} for its sanctioned fallback push.")

    # Everything below only applies to git commit invocations.
    if command and not is_git_commit(command):
        sys.exit(0)

    # Guard 1.5 (agents.md §3 jurisdiction): a host session's work never lands
    # inside the framework submodule. Checked HERE and not only at close,
    # because by close time the contamination has had a whole sprint to spread
    # and a commit may already record a dirty submodule. No-op in nucleus mode.
    if reason := audit_submodule_purity():
        log_error("on_commit", "JURISDICTION_VIOLATION", reason[:80])
        block(reason)

    _run_index_gates(command)


@isolated_git()
def _run_index_gates(command: str) -> None:
    """Runs the gates that query the repository, on one snapshot of it.

    Args:
        command: The raw Bash command text, or empty for the native hook.

    Raises:
        SystemExit: With code 0 to allow and 2 to refuse.
    """
    if command:
        _run_commit_message_guards(command)

    print("🛡️ [DEVOPS AGENT] Pre-Commit Integrity Handshake...")

    three_file_ok = audit_three_file_standard()
    if not three_file_ok:
        log_error("on_commit", "STRUCTURE_VIOLATION", "three_file_standard compliance check failed")

    secrets_ok = audit_secret_shielding()
    if not secrets_ok:
        log_error("on_commit", "SECRET_VIOLATION", "secret_sovereignty scrutiny detected vulnerabilities")

    if three_file_ok and secrets_ok:
        _mirror_state_best_effort()
        print("✅ [DEVOPS AGENT] PR_COMMIT_UNLOCKED: PASSED.")
        sys.exit(0)
    else:
        block("CRITICAL VIOLATION DETECTED. Commit blocked.")


# Measured: 0.2 s for 2 staged files, 4 s for 267, 15 s for 970. Far below
# the 600 s after which Claude Code stops waiting and runs the command anyway.
TIME_LIMIT_SECONDS = 120
# A second alarm follows if something swallows the first one.
TIME_LIMIT_REPEAT_SECONDS = 5


class _TimeLimitReached(BaseException):
    """Raised by the alarm. Not an ``Exception``, so no gate can swallow it."""


def _raise_time_limit(signum: int, frame: object) -> None:
    """Interrupts whatever runs, a regular expression match or a child wait."""
    raise _TimeLimitReached


@contextmanager
def _time_limit() -> Iterator[None]:
    """Bounds the enclosed run; does nothing on a platform without ``SIGALRM``.

    ``subprocess.run`` kills its direct child when the alarm interrupts it. A
    process that the child itself started is not killed.
    """
    if not hasattr(signal, "SIGALRM"):
        yield
        return
    previous = signal.signal(signal.SIGALRM, _raise_time_limit)
    signal.setitimer(signal.ITIMER_REAL, TIME_LIMIT_SECONDS, TIME_LIMIT_REPEAT_SECONDS)
    try:
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, previous)


def _run_gates_fail_closed() -> None:
    """Runs the gates and refuses when one of them crashes."""
    try:
        _run_gates()
    except Exception as exc:
        logger.exception("commit gate crashed")
        block(f"Unexpected error in the commit gate, commit refused: {exc}")


def main() -> None:
    """Runs the gates under the time limit, refusing on a crash or a timeout.

    ``PreToolUse`` only warns on exit ``1``, the code of an uncaught exception
    (`RA-11`). ``SystemExit`` is not an ``Exception``, so it passes unchanged.

    Raises:
        SystemExit: With code 0 to allow and 2 to refuse.
    """
    try:
        with _time_limit():
            _run_gates_fail_closed()
    except _TimeLimitReached:
        block(f"The commit gate passed its {TIME_LIMIT_SECONDS} s time limit, command "
              "refused. Usual cause: a very long line in the command or in a staged "
              "file. Split that line or commit fewer files, then retry.")


if __name__ == "__main__":
    main()
