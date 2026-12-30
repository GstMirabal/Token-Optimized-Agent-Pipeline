"""Replay every ``fix(`` commit of a range: its tests must fail on the parent, pass at the commit.

The ``Repro:`` trailer on a ``fix(`` commit is only a claim (``hooks/on_commit.py``).
This script observes it: for each ``fix(`` commit that touches a source file it
creates a temporary clone at the parent and at the commit, copies the
commit's version of the named test files into each, runs pytest, and requires
exit code EXACTLY 1 on the parent and 0 at the commit. A collection or usage
error on the parent (pytest exit 2/3/4/5) is not a reproduction, and neither is
an exit 1 whose junit report is unreadable or holds no testcase with a
``failure`` (``WRONG_FAILURE``; plan D14 of Sprint 066).

JS/TS test ids (``.js .jsx .ts .tsx .mjs .cjs``) are replayed the same way with
``pnpm exec vitest run <file> -t <name> --reporter=junit`` and a stdlib parse of
the JUnit XML: a ``<failure>`` is a reproduction; an ``<error>``, a missing or
unreadable report, or no executed testcase is a setup error (``WRONG_FAILURE``
on the parent). vitest runs in the package directory of the test file: the
nearest directory, walking up from the file to the repository root, that holds a
``package.json`` at the judged ``fix(`` commit (the root when none does), and
the file path is given relative to it. Ids of one commit are grouped by that
directory and each group is replayed on its own. The ``node_modules`` of the
same directory in the main checkout is symlinked into the temporary clone;
without it, or without ``pnpm`` on PATH, the verdict is ``UNREPLAYED`` naming
the missing piece. The nucleus ships no JS dependency.

Only the testcases of the file named by the id are read, because vitest takes
the file argument as a substring filter and ``-t`` as an unanchored regex. A
testcase belongs to that file when its ``classname``, or the ``name`` of its
``<testsuite>``, equals the path given to vitest once both are normalised. An
``<error>`` directly under the root or under such a suite counts too. A report
with no testcase of the file is a setup error, and a log line lists the suite
names seen. When the id has a name that equals the whole testcase name, or one
whole `` > `` segment of it, of at least one testcase of the file, only those
testcases count, plus each failed entry named after the file or after a segment
that precedes the last one in a matched name (vitest reports a failed suite or
file load as a testcase). If none of those ran, that is a setup error. Limit:
otherwise every testcase vitest selected in the file counts, so a name given in
part (an id holds no spaces) is credited with the failure of any test it
matches. The report layout is the one read in the source of vitest 4.1.12; it
was not observed from a run.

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
import logging
import os
import posixpath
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
HINT = (
    "make the test fail by assertion on the parent (for example import the new "
    "name inside the test function), not by a collection error"
)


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


def run_pytest(cwd: Path, test_ids: list[str]) -> tuple[int, int, int]:
    """Run pytest on the given ids and return its exit code, errors and failures.

    Args:
        cwd: Temporary clone used as working directory.
        test_ids: Pytest node ids or file paths.

    Returns:
        ``(exit_code, errors, failures)``: the pytest process exit code, run with
        the module-level ``RUNNER_PYTHON``, and the number of ``<error>`` results
        (setup or teardown errors, which also exit 1) and of ``<failure>`` results
        of testcases in a ``--junitxml`` report. An unreadable report counts as 0
        of each.
    """
    with tempfile.TemporaryDirectory() as tmp:
        report = Path(tmp) / "report.xml"
        cmd = [RUNNER_PYTHON, "-m", "pytest", "-q", "-p", "no:cacheprovider",
               f"--junitxml={report}", *test_ids]
        code = subprocess.run(
            cmd, cwd=cwd, env=_env(), capture_output=True, text=True, check=False, timeout=900
        ).returncode
        try:
            root = ET.parse(report).getroot()
        except (OSError, ET.ParseError) as exc:
            LOG.warning("junit report not read: %s", exc)
            return code, 0, 0
    errors = len(root.findall(".//testcase/error"))
    return code, errors, len(root.findall(".//testcase/failure"))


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
    """Copy the commit's version of each named test file into a temporary clone.

    Args:
        repo: Repository directory.
        commit: Commit supplying the file contents.
        wt: Destination temporary clone.
        test_ids: Test ids from the trailers.

    Raises:
        RuntimeError: If a named file does not exist at ``commit``.
    """
    for rel in sorted({t.split("::")[0] for t in test_ids}):
        shown = _git(repo, "show", f"{commit}:{rel}")
        if shown.returncode != 0:
            raise RuntimeError(f"{rel} does not exist at {commit[:7]}")
        target = wt / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(shown.stdout, encoding="utf-8")


def replay(repo: Path, commit: str, rev: str, test_ids: list[str]) -> tuple[int, int, int]:
    """Run the commit's tests inside a temporary clone at ``rev``.

    Args:
        repo: Repository directory.
        commit: Commit whose version of the test files is copied in.
        rev: Revision checked out in the temporary clone.
        test_ids: Test ids from the trailers.

    Returns:
        The ``(exit_code, errors, failures)`` triple from ``run_pytest``.
    """
    with temp_clone(repo, rev) as wt:
        _copy_tests(repo, commit, wt, test_ids)
        return run_pytest(wt, test_ids)


def run_vitest(cwd: Path, test_ids: list[str]) -> tuple[int, int]:
    """Run vitest once per id and count failing and erroring testcases.

    Args:
        cwd: Temporary clone (with ``node_modules`` linked) used as working directory.
        test_ids: ``path[::name]`` ids of JS/TS tests.

    Returns:
        ``(failures, errors)`` summed over the ids, read from a JUnit report. A
        ``<failure>`` is an assertion failure; an ``<error>``, an unreadable
        report, or a report with no executed testcase counts as one error.
    """
    failures = errors = 0
    for test_id in test_ids:
        path, _, name = test_id.partition("::")
        with tempfile.TemporaryDirectory() as tmp:
            report = Path(tmp) / "report.xml"
            cmd = ["pnpm", "exec", "vitest", "run", path]
            cmd += ["-t", re.escape(name)] if name else []
            cmd += ["--reporter=junit", f"--outputFile={report}"]
            subprocess.run(
                cmd, cwd=cwd, env=_env(), capture_output=True, text=True, check=False, timeout=900
            )
            f, e = _read_junit(report, path, name)
        failures, errors = failures + f, errors + e
    return failures, errors


def _same_file(label: str | None, path: str) -> bool:
    """Tell whether a JUnit ``name`` or ``classname`` value names the file ``path``."""
    if not label:
        return False
    return posixpath.normpath(label.replace("\\", "/")) == posixpath.normpath(path)


def _file_cases(root: ET.Element, path: str) -> tuple[list[ET.Element], int]:
    """Collect what a JUnit report holds about one test file.

    Args:
        root: Root element of the report.
        path: File path given to vitest.

    Returns:
        ``(testcases, errors)``: the testcases of the file, and the number of
        ``<error>`` elements directly under the root or under one of its suites.
    """
    cases: list[ET.Element] = []
    errors = len(root.findall("./error"))
    for suite in root.iter("testsuite"):
        own = _same_file(suite.get("name"), path)
        errors += len(suite.findall("./error")) if own else 0
        cases += [
            c for c in suite.findall("./testcase") if own or _same_file(c.get("classname"), path)
        ]
    return cases, errors


def _select_cases(cases: list[ET.Element], path: str, name: str) -> list[ET.Element]:
    """Narrow the testcases of a file to the ones an id names.

    Args:
        cases: Testcases of the file.
        path: File path given to vitest.
        name: Name part of the id, possibly empty.

    Returns:
        The testcases whose name equals ``name`` whole or by one `` > `` segment,
        plus the failed suite or file entries around them; every testcase when
        there is no such match.
    """
    split = [(c, c.get("name", "").split(" > ")) for c in cases]
    matched = [(c, parts) for c, parts in split if name in parts or name == " > ".join(parts)]
    if not name or not matched:
        return cases
    around = {part for _, parts in matched for part in parts[:-1]}
    exact = [c for c, _ in matched]
    return exact + [
        c for c in cases
        if c not in exact
        and (c.find("failure") is not None or c.find("error") is not None)
        and (c.get("name") in around or _same_file(c.get("name"), path))
    ]


def _read_junit(report: Path, path: str, name: str) -> tuple[int, int]:
    """Count failures and errors in a vitest JUnit report.

    Args:
        report: Path of the XML written by ``--outputFile``.
        path: File path given to vitest; other files of the report are ignored.
        name: Name part of the id, possibly empty.

    Returns:
        ``(failures, errors)``. Unreadable XML or no executed (non-skipped)
        testcase yields ``(0, 1)``, a setup error, never a pass.
    """
    try:
        root = ET.parse(report).getroot()
    except (OSError, ET.ParseError) as exc:
        LOG.warning("vitest junit report not read: %s", exc)
        return 0, 1
    found, errors = _file_cases(root, path)
    if not found:
        seen = [s.get("name") for s in root.iter("testsuite")]
        LOG.warning("vitest junit report holds no testcase of %s (testsuite names: %s)", path, seen)
    selected = _select_cases(found, path, name)
    cases = [c for c in selected if c.find("skipped") is None]
    failures = sum(c.find("failure") is not None for c in cases)
    errors += sum(len(c.findall("error")) for c in selected)
    return failures, errors if cases or errors else 1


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


def vitest_problem(repo: Path, directory: str = ".") -> str | None:
    """Explain why vitest cannot be replayed, or return None when it can.

    Args:
        repo: Main checkout.
        directory: Package directory expected to hold ``node_modules``.

    Returns:
        A reason naming the missing piece, or None.
    """
    if shutil.which("pnpm") is None:
        return "pnpm is not on PATH"
    if not (repo / directory / "node_modules").is_dir():
        return f"no node_modules in {repo / directory}"
    return None


def replay_vitest(
    repo: Path, commit: str, rev: str, test_ids: list[str], directory: str = "."
) -> tuple[int, int]:
    """Run the commit's JS/TS tests inside a temporary clone at ``rev``.

    Args:
        repo: Repository directory; the ``node_modules`` of ``directory`` is
            symlinked into the same place of the clone.
        commit: Commit whose version of the test files is copied in.
        rev: Revision checked out in the temporary clone.
        test_ids: JS/TS test ids from the trailers, repository-relative.
        directory: Package directory vitest runs in; every id lies under it.

    Returns:
        The ``(failures, errors)`` pair from ``run_vitest``.
    """
    with temp_clone(repo, rev) as wt:
        _copy_tests(repo, commit, wt, test_ids)
        cwd = wt / directory
        cwd.mkdir(parents=True, exist_ok=True)
        (cwd / "node_modules").symlink_to(repo / directory / "node_modules", target_is_directory=True)
        return run_vitest(cwd, [_relative_id(i, directory) for i in test_ids])


def _relative_id(test_id: str, directory: str) -> str:
    """Rewrite the file of a test id relative to its package directory."""
    path, sep, name = test_id.partition("::")
    return f"{PurePosixPath(path).relative_to(directory)}{sep}{name}"


def judge_vitest(repo: Path, sha: str, ids: list[str]) -> tuple[str, str]:
    """Replay JS/TS test ids on the parent and at the commit.

    Args:
        repo: Repository directory.
        sha: The ``fix(`` commit.
        ids: JS/TS test ids.

    Returns:
        ``(verdict, detail)``; ``OK`` only if every package directory passes
        ``_judge_package``, else the verdict of the first one that does not.
    """
    groups: dict[str, list[str]] = {}
    for test_id in ids:
        groups.setdefault(package_dir(repo, sha, test_id.split("::")[0]), []).append(test_id)
    for directory, group in groups.items():
        verdict, detail = _judge_package(repo, sha, group, directory)
        if verdict != "OK":
            return verdict, detail
    return "OK", f"{len(ids)} vitest id(s) fail on the parent and pass at the commit"


def _judge_package(repo: Path, sha: str, ids: list[str], directory: str) -> tuple[str, str]:
    """Replay the ids of one package directory on the parent and at the commit.

    Args:
        repo: Repository directory.
        sha: The ``fix(`` commit.
        ids: JS/TS test ids lying under ``directory``.
        directory: Package directory vitest runs in.

    Returns:
        ``(verdict, detail)``; ``OK`` only if the parent shows a ``<failure>``
        and no error, and the commit shows neither.
    """
    problem = vitest_problem(repo, directory)
    if problem:
        return "UNREPLAYED", f"cannot replay JS/TS ids with vitest: {problem}"
    failures, errors = replay_vitest(repo, sha, f"{sha}^", ids, directory)
    if errors:
        return "WRONG_FAILURE", f"vitest reported {errors} setup error(s) on the parent, not an assertion failure; {HINT}"
    if not failures:
        return "PASSES_ON_PARENT", "vitest tests pass on the parent, so they do not reproduce the defect"
    failures, errors = replay_vitest(repo, sha, sha, ids, directory)
    if failures or errors:
        return "FAILS_AT_COMMIT", f"vitest reported {failures} failure(s), {errors} error(s) at the commit, expected none"
    return "OK", f"{len(ids)} vitest id(s) fail on the parent and pass at the commit"


def judge_pytest(repo: Path, sha: str, ids: list[str]) -> tuple[str, str]:
    """Replay ``.py`` test ids on the parent and at the commit.

    Args:
        repo: Repository directory.
        sha: The ``fix(`` commit.
        ids: Pytest ids.

    Returns:
        ``(verdict, detail)``.
    """
    code, errors, failures = replay(repo, sha, f"{sha}^", ids)
    if errors:
        return "WRONG_FAILURE", f"{errors} test(s) hit a setup error on the parent, not an assertion failure; {HINT}"
    if code == 0:
        return "PASSES_ON_PARENT", "tests pass on the parent, so they do not reproduce the defect"
    if code != 1:
        return "WRONG_FAILURE", f"pytest exited {code} on the parent, expected 1; {HINT}"
    if not failures:
        return "WRONG_FAILURE", f"pytest exited 1 on the parent with no failed test in a readable junit report; {HINT}"
    code = replay(repo, sha, sha, ids)[0]
    if code != 0:
        return "FAILS_AT_COMMIT", f"pytest exited {code} at the commit, expected 0"
    return "OK", f"{len(ids)} test id(s) fail on the parent and pass at the commit"


def judge(repo: Path, sha: str) -> tuple[str, str]:
    """Replay one ``fix(`` commit and return its verdict.

    Args:
        repo: Repository directory.
        sha: The ``fix(`` commit.

    Returns:
        ``(verdict, detail)``. Ids are split by suffix (``.py`` to pytest, JS/TS
        to vitest); the first group that is not ``OK`` decides.
    """
    claims = parse_trailers(_git(repo, "log", "-1", "--format=%B", sha).stdout)
    if not claims:
        return "MISSING_TRAILER", "fix( commit carries no 'Repro:' trailer"
    ids = [c for c in claims if c != "manual"]
    if not ids:
        return "MANUAL", "Repro: manual (not replayed)"
    files = {i: i.split("::")[0] for i in ids}
    py = [i for i, f in files.items() if f.endswith(".py")]
    js = [i for i, f in files.items() if f.endswith(JS_SUFFIXES)]
    bad = sorted({f for i, f in files.items() if i not in py and i not in js})
    if bad:
        return "UNREPLAYED", f"no runner for {', '.join(bad)} (replayable: .py via pytest; {', '.join(JS_SUFFIXES)} via vitest)"
    results = [judge_pytest(repo, sha, py)] if py else []
    results += [judge_vitest(repo, sha, js)] if js else []
    return next((r for r in results if r[0] != "OK"), results[0])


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
