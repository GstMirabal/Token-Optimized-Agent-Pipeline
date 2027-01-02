"""Replay every ``fix(`` commit of a range: its tests must fail on the parent, pass at the commit.

The ``Repro:`` trailer on a ``fix(`` commit is only a claim (``hooks/on_commit.py``).
This script observes it for each ``fix(`` commit that touches a source file. It
uses at most one temporary clone at the parent and one at the commit, copies the
commit's version of every replayable test file into each, and runs each
``Repro:`` id by itself, in its own runner process. The commit is ``OK`` only when
every id is ``OK``; otherwise the first id that is not, in trailer order, gives
the verdict and the detail names it. An id is ``OK`` only when at least one of its
tests fails on the parent, the run at the commit exits 0, and every test that
failed on the parent is reported there as passed. At the commit anything else is
``FAILS_AT_COMMIT``, an absent or unreadable report included.

``.py`` ids run with pytest and are read from its junit report. A test is its
``<file>::<name>``: the path relative to the clone, and the text of its node id
after the file. The replay loads a plugin (``-p fix_replay_id``) that writes it in
the report, because ``classname`` depends on the rootdir. Only a ``failure`` of a test
that the id names reproduces: the tests of its file and, when it has a name, the
test of that name, those below it and its parameters. On the parent the exit code
must be EXACTLY 1: a setup error, another exit code (collection and usage errors
are 2 to 5), or an exit 1 whose report is unreadable or holds no such failure is
``WRONG_FAILURE`` (plan D14 of Sprint 066).

JS/TS ids (``.js .jsx .ts .tsx .mjs .cjs``) run with ``node <vitest> run <file>
[-t <name>] --coverage.enabled=false --reporter=json``. ``<vitest>`` is the file
that ``bin.vitest`` names in the ``package.json`` of the nearest
``node_modules/vitest``; pnpm takes no part, so neither the version pinned in
``packageManager`` nor its dependency check can stop the run (``KI-064-9``). The
option keeps a coverage setting of the host out of the exit code. ``<file>`` is
the resolved absolute path in the clone, and the report entries read are those
whose ``testResults[].name`` resolves to it. A test is its ``ancestorTitles`` plus ``title``; entries with the
same two values are one test, failed when one entry is ``failed`` and passed when
every entry is ``passed``. The name of an id selects the tests whose ``title``
equals it, or else those whose titles joined by spaces contain it; an id with no
name selects every test of the file. On the parent, selecting more than one test
with a name is ``WRONG_FAILURE``, as are an absent or unreadable report, no test
of the file and no selected test that ran. Selected tests that ran and did not
fail are ``PASSES_ON_PARENT``.

vitest runs in the package directory of the test file: the nearest directory,
walking up from the file to the repository root, that holds a ``package.json`` at
the judged ``fix(`` commit (the root when none does). The clones hold a copy of
the installed packages: the ``node_modules`` of the root and of every directory
with a ``package.json`` at that commit, copied from the main checkout with their
symlinks kept, so that a link of a workspace leads to the package of the clone.
One copy serves both clones and is moved to the one that runs next. The verdict is
``UNREPLAYED``, with the reason, when ``node`` or vitest is missing, when the place
of a ``node_modules``, or a link that the revision tracks in one, leads outside the
clone, when the copy fails, or when the tests could load source that is not of the revision: a link of
the copy leads into the main checkout, or outside the clone to a path with no
``node_modules`` in it; a ``pnpm-lock.yaml`` declares a copied local package
(``type: directory`` or ``tarball: file:``); or there is no ``pnpm-lock.yaml`` to
tell. The nucleus ships no JS dependency. The report layout is the one of vitest
4.1.12; the tests of this script simulate it.

An id whose file does not exist at the commit is ``UNREPLAYED``.

Limits:
    - A failed ``beforeEach`` gives its test the status ``failed``, so it counts
      as a failure.
    - ``-t`` also runs other tests whose name contains the name of the id, and
      their failure at the commit gives ``FAILS_AT_COMMIT``.
    - vitest reads ``<file>`` as a substring, so ``a.test.ts`` also runs
      ``a.test.tsx``, with the same effect.
    - The packages are those installed now, for both revisions, and the lockfile
      is taken as their description. A package used compiled, with the compiled
      files outside git, is absent from the clone.
    - ``node_modules/.bin`` is not on the ``PATH`` of the tests.
    - A lockfile that declares a copied local package refuses every JS/TS id of
      the repository, also of tests that do not load it.
    - The trailer grammar admits no space in a name. A title with spaces is named
      by a part of it that no other test of the file contains. The name of a
      ``describe`` with two or more tests, and a title that two ``describe``
      blocks share, are refused; an id with no name is the way out.
    - The ids of one commit share the clone of a revision, so a file that one run
      writes there is visible to the next; one written in ``node_modules`` is
      visible to the other revision too.
    - Only the test files that the ids name are copied to the parent. A test that
      needs another file changed by the commit, a snapshot for example, runs there
      with the version of the parent.
    - When the commit tracks files in a ``node_modules`` that is copied, a JS/TS id
      whose test fails on the parent is ``UNREPLAYED``.
    - pytest tests see the plugin: one more entry in ``PYTHONPATH`` and in the
      ``user_properties`` of each test. A ``conftest.py`` that replaces the latter
      gives ``WRONG_FAILURE``. One that renames the tests with a hook that runs
      before the plugin (``tryfirst``, a wrapper) changes what the ids are compared with.
    - pytest must be 7 or later; an older one gives ``WRONG_FAILURE``.
    - A test that ``addopts`` adds to the run and that fails at the commit gives
      ``FAILS_AT_COMMIT``.
    - A test whose name differs between the two runs, for example one that holds
      a path of the clone, counts as absent at the commit.

A ``fix(`` commit of the range that changes no source file
(``_repro_grammar.is_source_path``) is not judged; one line before the summary
gives the count and the short SHAs of those commits.

Verdicts: OK, MANUAL, MISSING_TRAILER, UNREPLAYED, PASSES_ON_PARENT,
WRONG_FAILURE, FAILS_AT_COMMIT. Everything except OK and MANUAL is a violation.
RUNNER_UNAVAILABLE is not a per-commit verdict: the runner interpreter cannot
run pytest (checked with ``<python> -m pytest --version`` before any replay), so
nothing is replayed and the script exits 2.

SOURCE_TEXT warning (R-8, behaviour not source text): a test that reads source
code as text is not a reproduction. For each replayable ``Repro:`` id the script
prints ``SOURCE_TEXT <sha> <test id>: <pattern>`` when the inspected text
contains one of exactly five literal substrings: ``readFileSync(``, ``?raw``,
``.read_text(``, ``.read_bytes(``, ``open(``. This is a denylist of those five
substrings and makes no coverage claim (``agents.md`` section 1
``fail_closed_claims``); it names nothing about other ways to read source. A
false positive is cheap because the warning never blocks (``open(`` also
matches ``reopen(``). Predicate scope: for a ``.py`` id, the source of the named
test function at the commit, located with stdlib ``ast`` by name (including
``Class::test``; a ``[param]`` suffix is ignored); if that function cannot be
located the whole file is inspected and the line ends with ``(whole file:
function not located)``. For a JS/TS id, the whole test file at the commit,
because the stdlib has no JS parser. The warning leaves the verdict and the
exit code unchanged.

Runner interpreter: ``--python <path>``, else ``<repo>/venv_skillopt/bin/python``
when it exists, else the interpreter running this script.

invoked_by: agents/qa_agent.md (QA Gate 1, first check),
workflows/pipeline_workflow.md Phase 7.

Usage:
    python3 scripts/check_fix_reproduces.py --range <base>..<head>
    python3 scripts/check_fix_reproduces.py --range <base> --repo <path>
    python3 scripts/check_fix_reproduces.py --range <base>..<head> --python <venv python>

Exit codes:
    0 - no violation (including a range with zero ``fix(`` commits)
    2 - at least one violation, a bad range, no git repository, or
        RUNNER_UNAVAILABLE (RA-11)
"""

from __future__ import annotations

import argparse
import ast
import contextlib
import functools
import itertools
import json
import logging
import os
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from collections.abc import Iterator
from pathlib import Path, PurePosixPath

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _repro_grammar import is_source_path
from _repro_grammar import parse_trailers as _parse_claims

LOG = logging.getLogger(__name__)
RUNNER_PYTHON: str = sys.executable
STRIPPED_ENV = ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "DJANGO_SETTINGS_MODULE")
_FIX_SUBJECT = re.compile(r"^fix(\([^)]*\))?!?:|^fix\(", re.IGNORECASE)
JS_SUFFIXES = (".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs")
SOURCE_PATTERNS = ("readFileSync(", "?raw", ".read_text(", ".read_bytes(", "open(")
# What pnpm writes in its lockfile for a local package that it installs as a copy.
_LOCAL_COPY = re.compile(r"type: directory|tarball: ['\"]?file:")
# Copy-on-write first; the plain form serves a ``cp`` that refuses the option.
COPY_COMMANDS = (["cp", "-Rc"] if sys.platform == "darwin" else ["cp", "-R", "--reflink=auto"], ["cp", "-R"])
# A pytest plugin: it writes ``<file>::<name>`` of each test in the junit report, the
# file relative to the clone. The path of the node id is not used, because it depends on
# the rootdir. ``tryfirst`` reads the name before a plain hook of a ``conftest.py`` changes it.
ID_PROPERTY = "fix_replay_id"
ID_PLUGIN = """import os

import pytest


@pytest.hookimpl(tryfirst=True)
def pytest_itemcollected(item):
    path = os.path.relpath(str(item.path), {clone!r})
    name = item.nodeid.partition("::")[2]
    item.user_properties.append(({name!r}, path + "::" + name))
"""
HINT = (
    "make the test fail by assertion on the parent (for example import the new "
    "name inside the test function), not by a collection error"
)
# One entry per test of a report: (enclosing names, name) -> the statuses reported.
Cases = dict[tuple[tuple[str, ...], str], set[str]]


def _env() -> dict[str, str]:
    """Return the child-process environment with replay hygiene applied.

    Returns:
        A copy of ``os.environ`` without git and framework-settings variables
        and with bytecode writing disabled.
    """
    env = {k: v for k, v in os.environ.items() if k not in STRIPPED_ENV}
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    return env


def _git(repo: Path, *args: str) -> subprocess.CompletedProcess[str]:
    """Run git in ``repo`` and capture text output.

    Args:
        repo: Repository (or temporary clone) directory used as cwd.
        *args: Arguments after ``git``.

    Returns:
        The completed process; the caller inspects ``returncode``.
    """
    return subprocess.run(
        ["git", *args], cwd=repo, env=_env(), capture_output=True, text=True, check=False
    )


def normalize_range(spec: str) -> str:
    """Complete a range so its head defaults to HEAD.

    Args:
        spec: ``base..head``, ``base..`` or a bare ``base``.

    Returns:
        A ``base..head`` string.
    """
    base, sep, head = spec.partition("..")
    return f"{base}..{head or 'HEAD'}" if sep or base else spec


def list_commits(repo: Path, spec: str) -> list[str]:
    """List the commits of a range, oldest first.

    Args:
        repo: Repository directory.
        spec: A normalized ``base..head`` range.

    Returns:
        Full SHAs in ``git rev-list --reverse`` order.

    Raises:
        ValueError: If git rejects the range or ``repo`` is not a repository.
    """
    result = _git(repo, "rev-list", "--reverse", spec)
    if result.returncode != 0:
        raise ValueError(f"cannot list range {spec!r} in {repo}: {result.stderr.strip()}")
    return result.stdout.split()


def touches_source(repo: Path, sha: str) -> bool:
    """Tell whether a commit changes at least one source file.

    Args:
        repo: Repository directory.
        sha: Commit to inspect.

    Returns:
        True when a changed path is source under ``_repro_grammar.is_source_path``.
    """
    out = _git(repo, "diff-tree", "--no-commit-id", "--name-only", "-r", "--root", sha).stdout
    return any(is_source_path(f) for f in out.splitlines() if f)


def parse_trailers(message: str) -> list[str]:
    """Extract the claim of every ``Repro:`` trailer.

    Args:
        message: Full commit message.

    Returns:
        The left-hand side of each well-formed trailer (a test id, or ``manual``),
        under the grammar shared with the commit hook (``scripts/_repro_grammar.py``).
    """
    return [c.claim for c in _parse_claims(message)]


class CloneError(RuntimeError):
    """``git clone`` or the detached checkout was refused; carries the first stderr line."""


@contextlib.contextmanager
def temp_clone(repo: Path, rev: str) -> Iterator[Path]:
    """Provide a detached temporary clone, always removed afterwards.

    The clone shares the repository's objects (``git clone --shared``), so
    nothing is written under the repository's ``.git``.

    Args:
        repo: Repository directory.
        rev: Revision to check out detached.

    Yields:
        The clone directory.

    Raises:
        CloneError: If the clone or the checkout cannot be created.
    """
    base = Path(tempfile.mkdtemp(prefix="fix-repro-"))
    path = base / "wt"
    try:
        cloned = _git(repo, "clone", "--shared", "--no-checkout", "--quiet", str(repo), str(path))
        if cloned.returncode == 0:
            cloned = _git(path, "checkout", "--detach", "--quiet", rev)
        if cloned.returncode != 0:
            lines = cloned.stderr.strip().splitlines()
            raise CloneError(lines[0] if lines else f"exit {cloned.returncode}")
        yield path
    finally:
        shutil.rmtree(base, ignore_errors=True)
        if base.exists():
            LOG.warning("temporary directory %s not removed", base)


def run_pytest(cwd: Path, test_id: str) -> tuple[int, Cases | None]:
    """Run pytest on one id and read its junit report.

    Args:
        cwd: Temporary clone used as working directory.
        test_id: Pytest node id or file path.

    Returns:
        ``(exit_code, cases)``: the exit code of pytest, run with the module-level
        ``RUNNER_PYTHON``, and the testcases of the ``--junitxml`` report keyed by
        the ``<file>::<name>`` of ``ID_PLUGIN``; ``None`` when the report cannot be
        read. A testcase without it has its bare name as key, which no id names.
    """
    with tempfile.TemporaryDirectory() as tmp:
        report = Path(tmp) / "report.xml"
        plugin = ID_PLUGIN.format(name=ID_PROPERTY, clone=os.path.realpath(cwd))
        (Path(tmp) / f"{ID_PROPERTY}.py").write_text(plugin, encoding="utf-8")
        env = _env()
        # First, so a replay that runs inside another one loads its own plugin.
        env["PYTHONPATH"] = os.pathsep.join(filter(None, (tmp, env.get("PYTHONPATH"))))
        cmd = [RUNNER_PYTHON, "-m", "pytest", "-q", "-p", "no:cacheprovider", "-p", ID_PROPERTY,
               f"--junitxml={report}", test_id]
        code = subprocess.run(
            cmd, cwd=cwd, env=env, capture_output=True, text=True, check=False, timeout=900
        ).returncode
        try:
            root = ET.parse(report).getroot()
        except (OSError, ET.ParseError) as exc:
            LOG.warning("junit report not read: %s", exc)
            return code, None
    cases: Cases = {}
    for case in root.iter("testcase"):
        found = {c.tag for c in case if c.tag in ("error", "failure", "skipped")} or {"passed"}
        ids = [p.get("value", "") for p in case.iter("property") if p.get("name") == ID_PROPERTY]
        cases.setdefault(((), ids[0] if ids else case.get("name", "")), set()).update(found)
    return code, cases


def _is_named(test_id: str, reported: str) -> bool:
    """Tell whether a pytest id names a test of the report.

    Args:
        test_id: Pytest id of the trailer.
        reported: ``<file>::<name>`` that ``ID_PLUGIN`` wrote.

    Returns:
        True when the file is the same and the id has no name, or its name is that of
        the test, of a class that holds it, or of the function of a parametrized test.
    """
    path, _, name = test_id.partition("::")
    wanted = f"{os.path.normpath(path)}::{name}"
    if not name:
        return reported.startswith(wanted)
    return reported == wanted or reported.startswith((f"{wanted}::", f"{wanted}["))


def resolve_python(repo: Path, override: str | None) -> str:
    """Choose the interpreter that runs pytest.

    Args:
        repo: Repository directory searched for ``venv_skillopt/bin/python``.
        override: Value of ``--python``, or None.

    Returns:
        ``override`` if given, else the repository venv interpreter if it exists,
        else ``sys.executable``.
    """
    if override:
        return override
    venv_python = repo / "venv_skillopt" / "bin" / "python"
    return str(venv_python) if venv_python.exists() else sys.executable


def runner_problem(interpreter: str) -> str | None:
    """Explain why an interpreter cannot run pytest, or return None when it can.

    Args:
        interpreter: Path of the interpreter used for replays.

    Returns:
        None when ``<interpreter> -m pytest --version`` exits 0; otherwise the
        reason, carried into the ``RUNNER_UNAVAILABLE`` message so the operator
        sees it (QA Gate 1 round 2 ``R2-2``: a debug log without a handler
        showed nothing).
    """
    try:
        result = subprocess.run(
            [interpreter, "-m", "pytest", "--version"],
            env=_env(), capture_output=True, text=True, check=False, timeout=60,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        return f"{type(exc).__name__}: {exc}"
    if result.returncode == 0:
        return None
    detail = (result.stderr or result.stdout).strip().splitlines()
    return f"exit {result.returncode}: {detail[-1] if detail else 'no output'}"


def _copy_tests(repo: Path, commit: str, wt: Path, test_ids: list[str]) -> None:
    """Check out the commit's version of each named test file in a temporary clone.

    A file that does not exist at ``commit`` is left out; ``_judge_one`` refuses its id.

    Args:
        repo: Repository directory.
        commit: Commit supplying the file contents.
        wt: Destination temporary clone.
        test_ids: Test ids from the trailers.

    Raises:
        RuntimeError: If git refuses to check out a file that exists at ``commit``.
    """
    for rel in sorted({t.split("::")[0] for t in test_ids}):
        if _git(repo, "cat-file", "-e", f"{commit}:{rel}").returncode != 0:
            continue
        # git replaces a symlink in the way; a plain write would follow it out of the clone.
        done = _git(wt, "--literal-pathspecs", "checkout", "--quiet", commit, "--", rel)
        if done.returncode != 0:
            raise RuntimeError(f"{rel} not copied to the clone: {done.stderr.strip()}")


class PackagesError(RuntimeError):
    """The installed packages cannot serve a replay; carries the reason."""


def _copy_packages(source: Path, target: Path) -> None:
    """Copy the content of one ``node_modules``, keeping its symlinks.

    Args:
        source: Directory of the main checkout, or a symlink to one.
        target: Directory of the clone, created when absent.

    Raises:
        PackagesError: If no form of ``cp`` completes the copy.
    """
    target.mkdir(parents=True, exist_ok=True)
    for command in COPY_COMMANDS:
        done = subprocess.run(
            [*command, f"{source}/.", str(target)], capture_output=True, text=True, check=False
        )
        if done.returncode == 0:
            return
    lines = done.stderr.strip().splitlines()
    raise PackagesError(f"{source} not copied: {lines[0] if lines else f'exit {done.returncode}'}")


def _symlinks(directory: Path) -> Iterator[str]:
    """Yield the path of every symlink below a directory, following none.

    Args:
        directory: Directory to walk.

    Yields:
        Paths starting with ``directory``.
    """
    for parent, folders, files in os.walk(directory):
        yield from filter(os.path.islink, (os.path.join(parent, n) for n in (*folders, *files)))


def _check_place(place: Path, clone: Path) -> None:
    """Refuse to write a ``node_modules`` through a symlink of the revision.

    Args:
        place: Where the ``node_modules`` goes; the revision can track files in it.
        clone: The clone that receives it.

    Raises:
        PackagesError: If the place, or a symlink in it, leads outside the clone.
    """
    inside = os.path.realpath(clone)
    for path in (place, *_symlinks(place)):
        if not Path(os.path.realpath(path)).is_relative_to(inside):
            raise PackagesError(f"{os.path.relpath(path, clone)} leads outside the clone")


def _check_links(packages: Path, clone: Path, repo: Path) -> None:
    """Refuse a copy with a symlink to source that is not of the revision.

    Args:
        packages: One copied ``node_modules``.
        clone: The clone that holds it.
        repo: Main checkout.

    Raises:
        PackagesError: If a link leads into ``repo``, or outside ``clone`` to a path
            with no ``node_modules`` component.
    """
    inside, main_root = Path(os.path.realpath(clone)), Path(os.path.realpath(repo))
    for link in _symlinks(packages):
        target = Path(os.path.realpath(link))
        if target.is_relative_to(inside):
            continue
        if target.is_relative_to(main_root) or "node_modules" not in target.parts:
            raise PackagesError(f"{os.path.relpath(link, clone)} leads outside the clone, to {target}")


class ReplayTrees:
    """The temporary clones of one ``fix(`` commit, at most one per revision."""

    def __init__(
        self, repo: Path, sha: str, test_ids: list[str], stack: contextlib.ExitStack
    ) -> None:
        """Remember what to clone and copy; nothing is created yet.

        Args:
            repo: Repository directory.
            sha: The ``fix(`` commit.
            test_ids: Ids whose test files are copied into every clone.
            stack: Context stack that removes the clones.
        """
        self.repo, self.sha = repo, sha
        self._ids, self._stack = test_ids, stack
        self._trees: dict[str, Path] = {}
        self._holder: Path | None = None

    @functools.cached_property
    def package_dirs(self) -> list[str]:
        """Directories whose ``node_modules`` the clones need, repository-relative.

        The root and each directory with a ``package.json`` at the ``fix(`` commit,
        when the main checkout has a ``node_modules`` there.
        """
        listed = _git(self.repo, "ls-tree", "-r", "-z", "--name-only", self.sha).stdout.split("\0")
        manifests = {str(PurePosixPath(f).parent) for f in listed if PurePosixPath(f).name == "package.json"}
        return [d for d in sorted({".", *manifests}) if (self.repo / d / "node_modules").is_dir()]

    def _place(self, name: Path, source: Path | None, wt: Path) -> None:
        """Put one ``node_modules`` into a clone.

        Args:
            name: Its repository-relative path.
            source: Clone that holds it, or None to copy it from the main checkout.
            wt: Clone that receives it.

        Raises:
            PackagesError: If the place, or a symlink in it, leads outside the clone,
                or the copy or its check fails.
            OSError: If the move fails.
        """
        _check_place(wt / name, wt)
        if source is not None:
            (source / name).rename(wt / name)
            return
        _copy_packages(self.repo / name, wt / name)
        _check_links(wt / name, wt, self.repo)

    def install(self, rev: str) -> None:
        """Put the copy of the installed packages into the clone at ``rev``.

        The first call copies them from the main checkout; a later one moves them
        from the clone that holds them.

        Args:
            rev: Revision about to run.

        Raises:
            PackagesError: If the copy or its check fails.
            OSError: If the move fails.
        """
        wt, source = self.at(rev), self._holder
        if source == wt:
            return
        self._holder = wt
        for directory in self.package_dirs:
            self._place(Path(directory, "node_modules"), source, wt)

    def at(self, rev: str) -> Path:
        """Return the clone at ``rev``, holding the test files of the commit.

        Args:
            rev: Revision checked out in the clone.

        Returns:
            The clone directory, created on the first request.
        """
        if rev not in self._trees:
            wt = self._stack.enter_context(temp_clone(self.repo, rev))
            _copy_tests(self.repo, self.sha, wt, self._ids)
            self._trees[rev] = wt
        return self._trees[rev]


def _vitest_case(entry: object) -> tuple[tuple[tuple[str, ...], str], str]:
    """Read one ``assertionResults`` entry of a vitest JSON report.

    Args:
        entry: The decoded JSON value.

    Returns:
        ``((ancestorTitles, title), status)``.

    Raises:
        TypeError: If the entry does not have that shape.
    """
    if not isinstance(entry, dict) or not isinstance(entry.get("ancestorTitles"), list):
        raise TypeError("assertion result of unreadable shape")
    ancestors = entry["ancestorTitles"]
    title, status = entry.get("title"), entry.get("status")
    if not all(isinstance(v, str) for v in (*ancestors, title, status)):
        raise TypeError("assertion result with a value that is not text")
    return (tuple(ancestors), title), status


def _file_tests(data: object, test_file: str) -> tuple[Cases, list[str]]:
    """Collect the tests of one file from a decoded vitest JSON report.

    Args:
        data: The decoded report.
        test_file: Resolved absolute path of the test file.

    Returns:
        ``(cases, files)``: the tests of ``test_file`` and the file names the
        report holds.

    Raises:
        KeyError: If a member the reader needs is absent.
        TypeError: If a member does not have the expected type.
    """
    results = data["testResults"]
    if not isinstance(results, list):
        raise TypeError("testResults is not a list")
    files = [result["name"] for result in results]
    own = [r["assertionResults"] for r in results if os.path.realpath(r["name"]) == test_file]
    if not all(isinstance(entries, list) for entries in own):
        raise TypeError("assertionResults is not a list")
    cases: Cases = {}
    for key, status in map(_vitest_case, itertools.chain.from_iterable(own)):
        cases.setdefault(key, set()).add(status)
    return cases, files


def _read_vitest(report: Path, test_file: str) -> tuple[Cases | None, list[str]]:
    """Read the tests of one file from a vitest JSON report.

    Args:
        report: Path given to ``--outputFile``.
        test_file: Resolved absolute path of the test file.

    Returns:
        The pair of ``_file_tests``, or ``(None, [])`` when the report is absent or
        unreadable.
    """
    try:
        return _file_tests(json.loads(report.read_text(encoding="utf-8")), test_file)
    except (OSError, ValueError, KeyError, TypeError, RecursionError) as exc:
        LOG.warning("vitest json report not read: %s: %s", type(exc).__name__, exc)
        return None, []


def run_vitest(cwd: Path, vitest: Path, test_file: str, name: str) -> tuple[int, Cases | None, list[str]]:
    """Run vitest on one id and read its JSON report.

    Args:
        cwd: Package directory of the clone.
        vitest: File that ``vitest_entry`` found in the clone.
        test_file: Resolved absolute path of the test file.
        name: Name part of the id, possibly empty.

    Returns:
        ``(exit_code, cases, files)``; the last two are those of ``_read_vitest``.
    """
    with tempfile.TemporaryDirectory() as tmp:
        report = Path(tmp) / "report.json"
        cmd = ["node", str(vitest), "run", test_file]
        cmd += ["-t", re.escape(name)] if name else []
        cmd += ["--coverage.enabled=false", "--reporter=json", f"--outputFile={report}"]
        code = subprocess.run(
            cmd, cwd=cwd, env=_env(), capture_output=True, text=True, check=False, timeout=900
        ).returncode
        return (code, *_read_vitest(report, test_file))


def package_dir(repo: Path, sha: str, rel: str) -> str:
    """Find the directory vitest runs in for one test file.

    Args:
        repo: Repository directory.
        sha: Commit whose tree is searched for ``package.json``.
        rel: Repository-relative path of the test file.

    Returns:
        The nearest directory of ``rel`` holding a ``package.json`` at ``sha``,
        repository-relative; ``"."`` for the root or when none holds one.
    """
    for parent in PurePosixPath(rel).parents:
        if _git(repo, "cat-file", "-e", f"{sha}:{parent / 'package.json'}").returncode == 0:
            return str(parent)
    return "."


def vitest_entry(root: Path, directory: str) -> Path:
    """Find the file that starts vitest for a package directory.

    Args:
        root: Main checkout, or a clone that holds the packages.
        directory: Package directory, relative to ``root``.

    Returns:
        The file that ``bin.vitest`` names in the ``package.json`` of the nearest
        ``node_modules/vitest``, from ``directory`` up to ``root``.

    Raises:
        PackagesError: If there is none, or its ``package.json`` has no ``bin.vitest``.
    """
    for parent in (PurePosixPath(directory) / "node_modules").parents:
        package = root / parent / "node_modules" / "vitest"
        if not package.is_dir():
            continue
        try:
            return package / json.loads((package / "package.json").read_text(encoding="utf-8"))["bin"]["vitest"]
        except (OSError, ValueError, KeyError, TypeError) as exc:
            raise PackagesError(f"no bin.vitest in {package / 'package.json'}: {exc!r}") from exc
    raise PackagesError(f"no vitest in the node_modules of {root / directory} or of a directory above it")


def check_lockfiles(repo: Path, directories: list[str]) -> None:
    """Refuse packages whose lockfile declares a copy of a local package.

    pnpm installs a ``file:`` dependency and an injected workspace package as a
    copy, so the clone would load the source of the last install.

    Args:
        repo: Main checkout.
        directories: Directories whose ``node_modules`` is copied.

    Raises:
        PackagesError: If a lockfile declares one, or no directory has a lockfile.
    """
    locks = [repo / d / "pnpm-lock.yaml" for d in sorted({".", *directories})]
    found = [lock for lock in locks if lock.is_file()]
    if not found:
        raise PackagesError(f"no pnpm-lock.yaml in {repo} or beside a copied node_modules")
    for lock in found:
        lines = lock.read_text(encoding="utf-8").splitlines()
        line = next((ln.strip() for ln in lines if _LOCAL_COPY.search(ln)), None)
        if line:
            raise PackagesError(f"{lock} declares a local package installed as a copy: {line}")


def check_packages(trees: ReplayTrees, directory: str) -> None:
    """Refuse, before any clone, packages that cannot serve a replay.

    Args:
        trees: Clones of the judged commit.
        directory: Package directory vitest runs in.

    Raises:
        PackagesError: If ``node`` or vitest is missing, or ``check_lockfiles`` refuses.
    """
    if shutil.which("node") is None:
        raise PackagesError("node is not on PATH")
    vitest_entry(trees.repo, directory)
    check_lockfiles(trees.repo, trees.package_dirs)


def replay_vitest(
    trees: ReplayTrees, rev: str, test_id: str, directory: str
) -> tuple[int, Cases | None, list[str]]:
    """Run one JS/TS id inside the clone at ``rev``.

    Args:
        trees: Clones of the judged commit.
        rev: Revision to run at.
        test_id: ``path[::name]``, repository-relative.
        directory: Package directory vitest runs in.

    Returns:
        The triple of ``run_vitest``.

    Raises:
        PackagesError: If the packages cannot be placed in the clone.
    """
    wt = trees.at(rev)
    try:
        trees.install(rev)
    except OSError as exc:
        raise PackagesError(f"packages not placed in the clone: {exc}") from exc
    path, _, name = test_id.partition("::")
    cwd = wt / directory
    cwd.mkdir(parents=True, exist_ok=True)
    return run_vitest(cwd, vitest_entry(wt, directory), os.path.realpath(wt / path), name)


def _select_tests(cases: Cases, name: str) -> list[tuple[tuple[str, ...], str]]:
    """Pick the tests an id names.

    Args:
        cases: Tests of the file.
        name: Name part of the id, possibly empty.

    Returns:
        Every test when ``name`` is empty; else those whose title equals it, or,
        when none does, those whose titles joined by spaces contain it.
    """
    if not name:
        return list(cases)
    exact = [key for key in cases if key[1] == name]
    return exact or [key for key in cases if name in " ".join((*key[0], key[1]))]


def _parent_problem(cases: Cases, selected: list, name: str) -> tuple[str, str] | None:
    """Explain why the parent run of a vitest id is not a reproduction.

    Args:
        cases: Tests of the file in the parent report.
        selected: Keys ``_select_tests`` picked.
        name: Name part of the id, possibly empty.

    Returns:
        ``(verdict, detail)``, or ``None`` when a selected test failed.
    """
    if name and len(selected) > 1:
        listed = "; ".join(" > ".join((*key[0], key[1])) for key in selected)
        return "WRONG_FAILURE", f"the name {name!r} selects more than one test: {listed}"
    statuses = set().union(*(cases[key] for key in selected))
    if not statuses & {"passed", "failed"}:
        return "WRONG_FAILURE", f"no selected test ran on the parent; {HINT}"
    if "failed" not in statuses:
        return "PASSES_ON_PARENT", "vitest tests pass on the parent, so they do not reproduce the defect"
    return None


def _judge_commit(
    runner: str, code: int, cases: Cases | None, failed: list
) -> tuple[str, str]:
    """Judge the run of one id at the commit.

    Args:
        runner: Runner name for the detail.
        code: Its exit code.
        cases: Tests of its report, or ``None`` when it cannot be read.
        failed: Keys of the tests that failed on the parent.

    Returns:
        ``(verdict, detail)``; ``OK`` only when the exit code is 0 and every key of
        ``failed`` is reported as passed and nothing else.
    """
    if code != 0:
        return "FAILS_AT_COMMIT", f"{runner} exited {code} at the commit, expected 0"
    if cases is None:
        return "FAILS_AT_COMMIT", f"{runner} wrote no readable report at the commit"
    lost = [" > ".join((*k[0], k[1])) for k in failed if cases.get(k) != {"passed"}]
    if lost:
        return "FAILS_AT_COMMIT", f"failed on the parent and not passed at the commit: {'; '.join(lost)}"
    return "OK", ""


def judge_vitest(trees: ReplayTrees, test_id: str) -> tuple[str, str]:
    """Replay one JS/TS id on the parent and at the commit.

    Args:
        trees: Clones of the judged commit.
        test_id: ``path[::name]``.

    Returns:
        ``(verdict, detail)``.

    Raises:
        PackagesError: If the installed packages cannot serve the replay.
    """
    path, _, name = test_id.partition("::")
    directory = package_dir(trees.repo, trees.sha, path)
    check_packages(trees, directory)
    _, cases, files = replay_vitest(trees, f"{trees.sha}^", test_id, directory)
    if cases is None:
        return "WRONG_FAILURE", f"vitest wrote no readable report on the parent; {HINT}"
    if not cases:
        return "WRONG_FAILURE", (
            f"the vitest report on the parent holds no test of {path} "
            f"(files in the report: {files}); {HINT}"
        )
    selected = _select_tests(cases, name)
    verdict = _parent_problem(cases, selected, name)
    if verdict:
        return verdict
    failed = [key for key in selected if "failed" in cases[key]]
    code, after, _ = replay_vitest(trees, trees.sha, test_id, directory)
    return _judge_commit("vitest", code, after, failed)


def judge_pytest(trees: ReplayTrees, test_id: str) -> tuple[str, str]:
    """Replay one ``.py`` id on the parent and at the commit.

    Args:
        trees: Clones of the judged commit.
        test_id: Pytest id.

    Returns:
        ``(verdict, detail)``.
    """
    code, cases = run_pytest(trees.at(f"{trees.sha}^"), test_id)
    cases = cases or {}
    errors = sum("error" in found for found in cases.values())
    failed = [key for key, found in cases.items() if "failure" in found and _is_named(test_id, key[1])]
    if errors:
        return "WRONG_FAILURE", f"{errors} test(s) hit a setup error on the parent, not an assertion failure; {HINT}"
    if code == 0:
        return "PASSES_ON_PARENT", "tests pass on the parent, so they do not reproduce the defect"
    if code != 1:
        return "WRONG_FAILURE", f"pytest exited {code} on the parent, expected 1; {HINT}"
    if not failed:
        return "WRONG_FAILURE", f"pytest exited 1 on the parent with no failed test of the id in a readable junit report; {HINT}"
    code, after = run_pytest(trees.at(trees.sha), test_id)
    return _judge_commit("pytest", code, after, failed)


def _judge_one(trees: ReplayTrees, test_id: str) -> tuple[str, str]:
    """Judge one id with the runner its file suffix names.

    Args:
        trees: Clones of the judged commit.
        test_id: ``path[::name]``.

    Returns:
        ``(verdict, detail)``.
    """
    path = test_id.split("::")[0]
    if _git(trees.repo, "cat-file", "-e", f"{trees.sha}:{path}").returncode != 0:
        return "UNREPLAYED", f"{path} does not exist at {trees.sha[:7]}"
    if path.endswith(".py"):
        return judge_pytest(trees, test_id)
    if path.endswith(JS_SUFFIXES):
        try:
            return judge_vitest(trees, test_id)
        except PackagesError as exc:
            return "UNREPLAYED", f"cannot replay JS/TS ids with vitest: {exc}"
    return "UNREPLAYED", (
        f"no runner for {path} (replayable: .py via pytest; {', '.join(JS_SUFFIXES)} via vitest)"
    )


def _first_refused(trees: ReplayTrees, ids: list[str]) -> tuple[str, str] | None:
    """Judge each id by itself, in trailer order, up to the first not ``OK``.

    Args:
        trees: Clones of the judged commit.
        ids: Test ids from the trailers.

    Returns:
        ``(verdict, detail)`` of that id, the detail starting with the id, or
        ``None`` when every id is ``OK``.
    """
    for test_id in ids:
        verdict, detail = _judge_one(trees, test_id)
        if verdict != "OK":
            return verdict, f"{test_id}: {detail}"
    return None


def _judge_ids(repo: Path, sha: str, ids: list[str]) -> tuple[str, str]:
    """Judge the ids of one commit inside its own temporary clones.

    Args:
        repo: Repository directory.
        sha: The ``fix(`` commit.
        ids: Test ids from the trailers.

    Returns:
        ``(verdict, detail)``; a detail that is not ``OK`` starts with the id.
    """
    files = [i.split("::")[0] for i in ids]
    replayable = [i for i, f in zip(ids, files) if f.endswith((".py", *JS_SUFFIXES))]
    with contextlib.ExitStack() as stack:
        refused = _first_refused(ReplayTrees(repo, sha, replayable, stack), ids)
    if refused:
        return refused
    kind = "vitest" if all(f.endswith(JS_SUFFIXES) for f in files) else "test"
    return "OK", f"{len(ids)} {kind} id(s) fail on the parent and pass at the commit"


def judge(repo: Path, sha: str) -> tuple[str, str]:
    """Replay one ``fix(`` commit and return its verdict.

    Args:
        repo: Repository directory.
        sha: The ``fix(`` commit.

    Returns:
        ``(verdict, detail)``. ``.py`` ids go to pytest and JS/TS ids to vitest,
        each id by itself.
    """
    claims = parse_trailers(_git(repo, "log", "-1", "--format=%B", sha).stdout)
    if not claims:
        return "MISSING_TRAILER", "fix( commit carries no 'Repro:' trailer"
    ids = [c for c in claims if c != "manual"]
    if not ids:
        return "MANUAL", "Repro: manual (not replayed)"
    return _judge_ids(repo, sha, ids)


def _find_function(tree: ast.AST, parts: list[str]) -> ast.AST | None:
    """Locate a function by name, walking through ``Class`` qualifiers.

    Args:
        tree: Parsed module.
        parts: Id parts after the file, for example ``["TestX", "test_y"]``.

    Returns:
        The function node, or ``None`` when it cannot be located.
    """
    scope: ast.AST = tree
    for name in parts:
        kinds = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)
        found = [n for n in getattr(scope, "body", []) if isinstance(n, kinds) and n.name == name]
        if not found:
            return None
        scope = found[0]
    return scope if isinstance(scope, (ast.FunctionDef, ast.AsyncFunctionDef)) else None


def _inspected_text(text: str, test_id: str) -> tuple[str, bool]:
    """Pick the text the SOURCE_TEXT patterns are searched in.

    Args:
        text: The test file content at the commit.
        test_id: The ``Repro:`` id.

    Returns:
        ``(text, located)``. A ``.py`` id yields the named function's source with
        ``located`` True; a JS/TS id, or a Python function that cannot be
        located, yields the whole file (``located`` True only for JS/TS).
    """
    rel, *parts = test_id.split("::")
    if not rel.endswith(".py"):
        return text, True
    parts = [p.split("[")[0] for p in parts]
    try:
        node = _find_function(ast.parse(text), parts)
    except SyntaxError:
        node = None
    segment = ast.get_source_segment(text, node) if node is not None else None
    return (segment, True) if segment is not None else (text, False)


def source_text_hits(repo: Path, sha: str, ids: list[str]) -> list[str]:
    """Return the SOURCE_TEXT warning lines for the ``Repro:`` ids of a commit.

    A denylist of five literal substrings (``SOURCE_PATTERNS``); it makes no
    coverage claim. Scope is stated in the module docstring.

    Args:
        repo: Repository directory.
        sha: The ``fix(`` commit.
        ids: Test ids from the trailers.

    Returns:
        One ``SOURCE_TEXT <sha> <test id>: <pattern>`` line per pattern hit.
    """
    lines = []
    for test_id in ids:
        shown = _git(repo, "show", f"{sha}:{test_id.split('::')[0]}")
        if shown.returncode != 0:
            continue
        inspected, located = _inspected_text(shown.stdout, test_id)
        note = "" if located else " (whole file: function not located)"
        lines += [
            f"SOURCE_TEXT {sha[:7]} {test_id}: {p}{note}" for p in SOURCE_PATTERNS if p in inspected
        ]
    return lines


def is_fix(repo: Path, sha: str) -> bool:
    """Tell whether a commit's subject is a ``fix(`` subject.

    Args:
        repo: Repository directory.
        sha: Commit to inspect.

    Returns:
        True when the subject matches, in any letter case.
    """
    subject = _git(repo, "log", "-1", "--format=%s", sha).stdout.strip()
    return bool(_FIX_SUBJECT.match(subject))


def select_fixes(repo: Path, commits: list[str]) -> list[str]:
    """Keep the ``fix(`` commits that touch a source file.

    Args:
        repo: Repository directory.
        commits: Candidate SHAs.

    Returns:
        The SHAs to replay, in order.
    """
    return [sha for sha in commits if is_fix(repo, sha) and touches_source(repo, sha)]


def report_unjudged(repo: Path, commits: list[str], judged: list[str]) -> None:
    """Print the ``fix(`` commits of the range that were not judged, if any.

    Args:
        repo: Repository directory.
        commits: Every SHA of the range.
        judged: The SHAs ``select_fixes`` kept.
    """
    skipped = [sha[:7] for sha in commits if sha not in judged and is_fix(repo, sha)]
    if skipped:
        print(
            f"{len(skipped)} fix( commit(s) not judged, no source file changed "
            f"(_repro_grammar.is_source_path): {' '.join(skipped)}"
        )


def _replay(repo: Path, fixes: list[str]) -> int:
    """Judge each fix commit, printing one line per commit.

    Args:
        repo: Repository directory.
        fixes: Fix commit SHAs to replay.

    Returns:
        The number of violations.
    """
    violations = 0
    for sha in fixes:
        verdict, detail = judge(repo, sha)
        violations += verdict not in ("OK", "MANUAL")
        print(f"{sha[:7]} {verdict} {detail}")
        claims = [c for c in parse_trailers(_git(repo, "log", "-1", "--format=%B", sha).stdout) if c != "manual"]
        for warning in source_text_hits(repo, sha, claims):
            print(warning)
    return violations


def main(argv: list[str] | None = None) -> int:
    """Entry point.

    Args:
        argv: Argument list; defaults to ``sys.argv[1:]``.

    Returns:
        0 when no violation, 2 on a violation or a non-verdict (``ERROR:``).
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--range", dest="spec", required=True, help="<base>..<head>")
    parser.add_argument("--repo", default=".", help="repository path (default: cwd)")
    parser.add_argument(
        "--python",
        default=None,
        help="interpreter that runs pytest (default: <repo>/venv_skillopt/bin/python, else this one)",
    )
    args = parser.parse_args(argv)
    repo = Path(args.repo).resolve()
    global RUNNER_PYTHON
    RUNNER_PYTHON = resolve_python(repo, args.python)
    try:
        commits = list_commits(repo, normalize_range(args.spec))
        fixes = select_fixes(repo, commits)
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    problem = runner_problem(RUNNER_PYTHON) if fixes else None
    if problem is not None:
        print(
            f"RUNNER_UNAVAILABLE: {RUNNER_PYTHON} cannot run pytest ({problem}); "
            "nothing was replayed. "
            "Re-run with --python <venv python> (for example venv_skillopt/bin/python).",
            file=sys.stderr,
        )
        return 2
    try:
        violations = _replay(repo, fixes)
    except Exception as exc:  # noqa: BLE001 - fault boundary: a failure is a non-verdict, not a traceback
        LOG.error("replay aborted: %s", exc)
        label = "git clone refused" if isinstance(exc, CloneError) else type(exc).__name__
        print(f"ERROR: {label}: {exc}", file=sys.stderr)
        return 2
    report_unjudged(repo, commits, fixes)
    print(f"{len(fixes)} fix( commits in range, {violations} violation(s)")
    return 2 if violations else 0


if __name__ == "__main__":
    sys.exit(main())
