"""Tests for scripts/check_fix_reproduces.py, built on throwaway git repositories."""

from __future__ import annotations

import json
import os
import posixpath
import re
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import check_fix_reproduces as cfr

BROKEN = "def add(a, b):\n    return a - b\n"
FIXED = "def add(a, b):\n    return a + b\n"
RED_TEST = "def test_add():\n    from calc import add\n    assert add(2, 3) == 5\n"
GREEN_TEST = "def test_add():\n    from calc import add\n    assert add(2, 3) == 5 or True\n"
TRAILER = "Repro: tests/test_calc.py::test_add — fails at {base}"


def git(repo: Path, *args: str) -> str:
    return subprocess.run(
        ["git", *args], cwd=repo, capture_output=True, text=True, check=True
    ).stdout.strip()


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    git(tmp_path, "init", "-q")
    git(tmp_path, "config", "user.email", "t@example.com")
    git(tmp_path, "config", "user.name", "Tester")
    git(tmp_path, "config", "commit.gpgsign", "false")
    (tmp_path / ".git" / "info" / "exclude").write_text("node_modules\n")
    (tmp_path / "calc.py").write_text(BROKEN)
    git(tmp_path, "add", "-A")
    git(tmp_path, "commit", "-qm", "chore: base")
    return tmp_path


def commit_fix(repo: Path, files: dict[str, str], trailer: str | None, subject: str = "fix(calc): add") -> str:
    base = git(repo, "rev-parse", "HEAD")
    for name, text in files.items():
        (repo / name).parent.mkdir(parents=True, exist_ok=True)
        (repo / name).write_text(text)
    git(repo, "add", "-A")
    msg = subject + "\n\nbody\n"
    if trailer:
        msg += "\n" + trailer.format(base=base[:7]) + "\n"
    git(repo, "commit", "-qm", msg)
    return base


def run(repo: Path, base: str, capsys: pytest.CaptureFixture[str]) -> tuple[int, str]:
    code = cfr.main(["--range", f"{base}..HEAD", "--repo", str(repo)])
    return code, capsys.readouterr().out


def test_red_to_green_fix_is_ok(repo, capsys):
    base = commit_fix(repo, {"calc.py": FIXED, "tests/test_calc.py": RED_TEST}, TRAILER)
    code, out = run(repo, base, capsys)
    assert code == 0
    assert " OK " in out


def test_test_passing_on_parent_is_refused(repo, capsys):
    base = commit_fix(repo, {"calc.py": FIXED, "tests/test_calc.py": GREEN_TEST}, TRAILER)
    code, out = run(repo, base, capsys)
    assert code == 2
    assert "PASSES_ON_PARENT" in out


def test_collection_error_on_parent_is_wrong_failure(repo, capsys):
    top_import = "from calc import add\n\n\ndef test_add():\n    assert add(2, 3) == 5\n"
    fixed = FIXED
    (repo / "calc.py").write_text("def sub(a, b):\n    return a - b\n")
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "chore: rename")
    base = commit_fix(repo, {"calc.py": fixed, "tests/test_calc.py": top_import}, TRAILER)
    code, out = run(repo, base, capsys)
    assert code == 2
    assert "WRONG_FAILURE" in out
    assert "fail by assertion" in out


def test_fix_without_trailer_is_missing_trailer(repo, capsys):
    base = commit_fix(repo, {"calc.py": FIXED}, None)
    code, out = run(repo, base, capsys)
    assert code == 2
    assert "MISSING_TRAILER" in out


def test_manual_trailer_is_skipped(repo, capsys):
    base = commit_fix(repo, {"calc.py": FIXED}, "Repro: manual -- SPRINT_LOG section 3")
    code, out = run(repo, base, capsys)
    assert code == 0
    assert "MANUAL" in out


def test_unsupported_suffix_is_unreplayed(repo, capsys):
    trailer = "Repro: tests/calc_spec.rb::adds — fails at {base}"
    base = commit_fix(repo, {"calc.py": FIXED, "tests/calc_spec.rb": "# t\n"}, trailer)
    code, out = run(repo, base, capsys)
    assert code == 2
    assert "UNREPLAYED" in out
    assert "no runner for tests/calc_spec.rb" in out


def test_test_failing_at_commit_is_refused(repo, capsys):
    always_red = "def test_add():\n    assert False\n"
    base = commit_fix(repo, {"calc.py": FIXED, "tests/test_calc.py": always_red}, TRAILER)
    code, out = run(repo, base, capsys)
    assert code == 2
    assert "FAILS_AT_COMMIT" in out


def test_zero_fix_commits_exits_zero_and_says_so(repo, capsys):
    base = commit_fix(repo, {"calc.py": FIXED}, None, subject="feat(calc): add")
    code, out = run(repo, base, capsys)
    assert code == 0
    assert "0 fix( commits in range" in out


def test_bad_range_exits_two(repo, capsys):
    code = cfr.main(["--range", "nope..HEAD", "--repo", str(repo)])
    assert code == 2
    assert "ERROR" in capsys.readouterr().err


def test_worktree_removed_after_exception(repo, capsys, monkeypatch, tmp_path_factory):
    temp_root = tmp_path_factory.mktemp("tmproot")
    monkeypatch.setenv("TMPDIR", str(temp_root))
    monkeypatch.setattr(cfr.tempfile, "tempdir", None)
    base = commit_fix(repo, {"calc.py": FIXED, "tests/test_calc.py": RED_TEST}, TRAILER)

    def boom(cwd, ids):
        raise RuntimeError("runner exploded")

    monkeypatch.setattr(cfr, "run_pytest", boom)
    assert cfr.main(["--range", f"{base}..HEAD", "--repo", str(repo)]) == 2
    assert "ERROR: RuntimeError: runner exploded" in capsys.readouterr().err
    assert list(temp_root.glob("fix-repro-*")) == []
    listing = git(repo, "worktree", "list").splitlines()
    assert len(listing) == 1


def test_replay_runs_when_git_dir_is_read_only(repo, capsys):
    """KI-060-42: the replay writes nothing under the repository ``.git``."""
    base = commit_fix(repo, {"calc.py": FIXED, "tests/test_calc.py": RED_TEST}, TRAILER)
    git_dir = repo / ".git"
    git_dir.chmod(0o555)
    try:
        code, out = run(repo, base, capsys)
    finally:
        git_dir.chmod(0o755)
    assert code == 0
    assert " OK " in out


def test_runner_without_pytest_is_runner_unavailable(repo, tmp_path, capsys):
    base = commit_fix(repo, {"calc.py": FIXED, "tests/test_calc.py": RED_TEST}, TRAILER)
    stub = tmp_path / "nopytest.sh"
    stub.write_text("#!/bin/sh\nexit 1\n")
    stub.chmod(0o755)
    code = cfr.main(["--range", f"{base}..HEAD", "--repo", str(repo), "--python", str(stub)])
    captured = capsys.readouterr()
    assert code == 2
    assert "RUNNER_UNAVAILABLE" in captured.err + captured.out
    assert str(stub) in captured.err + captured.out
    assert "FAILS_AT_COMMIT" not in captured.out
    assert "PASSES_ON_PARENT" not in captured.out
    assert len(git(repo, "worktree", "list").splitlines()) == 1


def test_default_interpreter_prefers_repo_venv(tmp_path):
    venv_python = tmp_path / "venv_skillopt" / "bin" / "python"
    venv_python.parent.mkdir(parents=True)
    venv_python.write_text("")
    assert cfr.resolve_python(tmp_path, None) == str(venv_python)


def test_default_interpreter_falls_back_to_sys_executable(tmp_path):
    assert cfr.resolve_python(tmp_path, None) == sys.executable


def test_explicit_python_overrides_default(tmp_path):
    assert cfr.resolve_python(tmp_path, "/x/python") == "/x/python"


def test_runner_unavailable_names_the_reason(repo, tmp_path, capsys):
    """QA Gate 1 round 2 R2-2: the preflight's cause reaches the operator."""
    base = commit_fix(repo, {"calc.py": FIXED, "tests/test_calc.py": RED_TEST}, TRAILER)
    missing = tmp_path / "absent" / "python"
    code = cfr.main(["--range", f"{base}..HEAD", "--repo", str(repo), "--python", str(missing)])
    captured = capsys.readouterr()
    assert code == 2
    assert "RUNNER_UNAVAILABLE" in captured.err
    assert "No such file" in captured.err


def test_runner_unavailable_shows_the_pytest_exit(repo, tmp_path, capsys):
    base = commit_fix(repo, {"calc.py": FIXED, "tests/test_calc.py": RED_TEST}, TRAILER)
    stub = tmp_path / "nopytest.sh"
    stub.write_text("#!/bin/sh\necho 'No module named pytest' >&2\nexit 1\n")
    stub.chmod(0o755)
    code = cfr.main(["--range", f"{base}..HEAD", "--repo", str(repo), "--python", str(stub)])
    captured = capsys.readouterr()
    assert code == 2
    assert "No module named pytest" in captured.err


def test_json_only_fix_is_judged_not_skipped(repo, capsys):
    """KI-056-2: a fix( commit whose only non-test file is .json is replayed."""
    base = commit_fix(repo, {"settings.json": "{}\n", "tests/test_calc.py": GREEN_TEST}, TRAILER)
    code, out = run(repo, base, capsys)
    assert "1 fix( commits in range" in out
    assert "PASSES_ON_PARENT" in out
    assert code == 2


@pytest.mark.parametrize(
    "trailer",
    [
        "Repro:tests/test_calc.py::test_add — fails at {base}",
        "Repro: tests/test_calc.py::test_add — because it was broken",
        "Repro: manual — ",
    ],
)
def test_trailer_outside_the_shared_grammar_is_missing_trailer(repo, capsys, trailer):
    """A-4: the replayer accepts exactly the grammar of the commit hook."""
    base = commit_fix(repo, {"calc.py": FIXED, "tests/test_calc.py": RED_TEST}, trailer)
    code, out = run(repo, base, capsys)
    assert code == 2
    assert "MISSING_TRAILER" in out


SETUP_ERROR_TEST = (
    "import pytest\n\n\n"
    "@pytest.fixture\n"
    "def service():\n"
    "    from calc import add\n"
    "    if add(2, 3) != 5:\n"
    "        raise RuntimeError('service is not running')\n\n\n"
    "def test_add(service):\n"
    "    assert True\n"
)


def test_setup_error_on_parent_is_wrong_failure(repo, capsys):
    """B-4: a fixture that raises on the parent is an error, not a reproduction."""
    base = commit_fix(repo, {"calc.py": FIXED, "tests/test_calc.py": SETUP_ERROR_TEST}, TRAILER)
    code, out = run(repo, base, capsys)
    assert code == 2
    assert "WRONG_FAILURE" in out
    assert "setup error" in out


def test_script_runs_under_isolated_mode() -> None:
    """`python3 -I` drops the script directory from `sys.path` (QA1-6)."""
    script = Path(__file__).resolve().parent.parent / "scripts" / "check_fix_reproduces.py"
    result = subprocess.run(
        [sys.executable, "-I", "-B", str(script), "--help"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr


JS_TRAILER = "Repro: tests/calc.test.ts::adds — fails at {base}"
# Every file the simulated runners are asked about, each with one test ``adds``.
JS_FILES = ("tests/calc.test.ts", "src/a.test.ts", "a.test.ts", "web/a.test.ts", "x.test.ts", "y.test.ts")


def _everywhere(outcome: str) -> dict:
    return {f: [("adds", outcome)] for f in JS_FILES}


PASS = _everywhere("pass")
FAIL = _everywhere("fail")
HOOK = _everywhere("error")  # a failed ``beforeAll``: its test does not run
BAD = ("fail", "error")
JSON_STATUS = {"pass": "passed", "fail": "failed", "skip": "skipped", "error": "skipped"}
JUNIT_CHILD = {"pass": "", "fail": "<failure/>", "error": "<error/>", "skip": "<skipped/>"}


def _filtered(cases: list, pattern: str) -> list:
    """Apply ``-t``. An entry named ``!title`` is a failed suite or file, never filtered."""
    return [
        (name, outcome if name.startswith("!") or re.search(pattern, name.replace(" > ", " ")) else "skip")
        for name, outcome in cases
    ]


def _json_result(path: str, cases: list) -> dict:
    """One ``testResults`` entry as ``--reporter=json`` of vitest 4.1.12 writes it."""
    tests = [(name.split(" > "), o) for name, o in cases if not name.startswith("!")]
    broken = any(o in BAD or name.startswith("!") for name, o in cases)
    return {
        "name": path,
        "status": "failed" if broken else "passed",
        "message": "",
        "assertionResults": [
            {"ancestorTitles": parts[:-1], "title": parts[-1], "status": JSON_STATUS[o]}
            for parts, o in tests
        ],
    }


def _junit_suite(label: str, cases: list, classname: str) -> str:
    body = "".join(
        f'<testcase classname="{classname}" name="{name.lstrip("!")}">{JUNIT_CHILD[o]}</testcase>'
        for name, o in cases
    )
    return f'<testsuite name="{label}">{body}</testsuite>'


def _report(cmd: list, cwd: Path, suites: dict, label_root: str, spell) -> str:
    """Render ``suites`` in the format the ``--reporter`` of ``cmd`` asks for."""
    if "--reporter=json" in cmd:
        return json.dumps({"testResults": [
            _json_result(spell(str(cwd.resolve() / f)), cases) for f, cases in suites.items()
        ]})
    labels = {f: posixpath.relpath(f, label_root or ".") for f in suites}
    return "<testsuites>" + "".join(
        _junit_suite(labels[f], cases, labels[f]) for f, cases in suites.items()
    ) + "</testsuites>"


def _green(suites: dict) -> dict:
    """The same tests, all passing; a skipped one stays skipped."""
    return {
        f: [(n, "skip" if o == "skip" else "pass") for n, o in cases if not n.startswith("!")]
        or [("adds", "pass")]
        for f, cases in suites.items()
    }


def install(repo: Path, *directories: str) -> None:
    """Imitate ``pnpm install``: a lockfile, and in each directory a ``node_modules`` with vitest."""
    (repo / "pnpm-lock.yaml").write_text("lockfileVersion: '9.0'\n")
    for directory in directories:
        package = repo / directory / "node_modules" / "vitest"
        package.mkdir(parents=True)
        (package / "package.json").write_text('{"bin": {"vitest": "./cli/start.mjs"}}')
        (package.parent / "origin").write_text(directory)


def _origin(cwd: Path) -> str | None:
    """The directory whose ``install`` made the ``node_modules`` of ``cwd``; None when absent or a link."""
    packages = cwd / "node_modules"
    origin = packages / "origin"
    return origin.read_text() if origin.is_file() and not packages.is_symlink() else None


def fake_vitest(
    monkeypatch, parent, commit=None, *, calls=None, commit_exit=None, label_root="",
    spell=lambda path: path, on_run=None,
):
    """Simulated runner: writes a report instead of running ``node``. ``cp`` is real.

    ``parent`` and ``commit`` map a file to ``[(joined name, outcome)]``, or are
    the raw report text (``""`` writes no report). ``commit`` defaults to the
    green form of ``parent``. The report follows the ``--reporter`` asked for, so
    a test added with the JSON route also fails, for its own defect, on the JUnit
    route it replaced. ``label_root`` imitates a config ``root`` below the package
    in the JUnit labels; ``spell`` rewrites the path of the JSON report;
    ``on_run`` is called with the working directory of each run.
    """
    real = subprocess.run
    monkeypatch.setattr(cfr.shutil, "which", lambda name: f"/fake/{name}")
    if commit is None:
        commit = PASS if isinstance(parent, str) else _green(parent)

    def fake(cmd, *a, **kw):
        if cmd[0] != "node":
            return real(cmd, *a, **kw)
        cwd = Path(kw["cwd"])
        root = next(d for d in (cwd, *cwd.parents) if (d / "calc.py").exists())
        arg = cmd[cmd.index("run") + 1]
        rel = os.path.relpath(arg, cwd.resolve()) if os.path.isabs(arg) else arg
        if calls is not None:
            calls.append((cwd.relative_to(root).as_posix(), rel, _origin(cwd), cmd))
        if on_run is not None:
            on_run(cwd)
        on_parent = (root / "calc.py").read_text() == BROKEN
        spec, code = (parent, None) if on_parent else (commit, commit_exit)
        out = Path(next(c for c in cmd if c.startswith("--outputFile=")).split("=", 1)[1])
        if isinstance(spec, str):
            suites, text = {}, spec
        else:
            pattern = cmd[cmd.index("-t") + 1] if "-t" in cmd else ""
            suites = {f: _filtered(cases, pattern) for f, cases in spec.items() if rel in f}
            text = _report(cmd, cwd, suites, label_root, spell)
        if text:
            out.write_text(text)
        broken = any(o in BAD or n.startswith("!") for cases in suites.values() for n, o in cases)
        return subprocess.CompletedProcess(cmd, int(broken) if code is None else code, "", "")

    monkeypatch.setattr(cfr.subprocess, "run", fake)


@pytest.fixture
def js_repo(repo: Path) -> Path:
    install(repo, ".")
    return repo


def commit_js(repo: Path) -> str:
    return commit_fix(repo, {"calc.py": FIXED, "tests/calc.test.ts": "// t\n"}, JS_TRAILER)


def test_vitest_failure_then_pass_is_ok(js_repo, capsys, monkeypatch):
    calls: list[tuple] = []
    fake_vitest(monkeypatch, FAIL, PASS, calls=calls)
    code, out = run(js_repo, commit_js(js_repo), capsys)
    assert code == 0
    assert " OK " in out
    cmd = calls[0][3]
    assert cmd[0] == "node" and cmd[2] == "run"
    assert os.path.isabs(cmd[3]) and cmd[3].endswith("/tests/calc.test.ts")
    assert "-t" in cmd and "--reporter=json" in cmd


def test_vitest_runs_from_the_clone_without_pnpm_and_coverage(js_repo, capsys, monkeypatch):
    """KI-064-9: pnpm can stop the run, by its pinned version or by its dependency check."""
    calls: list[tuple] = []
    fake_vitest(monkeypatch, FAIL, PASS, calls=calls)
    run(js_repo, commit_js(js_repo), capsys)
    assert len(calls) == 2
    for *_, cmd in calls:
        assert cmd[1].endswith("/wt/node_modules/vitest/cli/start.mjs")
        assert not cmd[1].startswith(str(js_repo))
        assert "--coverage.enabled=false" in cmd


def test_vitest_runs_without_the_stripped_variables(js_repo, capsys, monkeypatch):
    """``GIT_INDEX_FILE``, one of ``STRIPPED_ENV``, does not reach vitest."""
    fake_vitest(monkeypatch, FAIL, PASS)
    inner, seen = cfr.subprocess.run, []

    def spy(cmd, *a, **kw):
        if cmd[0] == "node":
            seen.append(kw.get("env", os.environ))
        return inner(cmd, *a, **kw)

    monkeypatch.setattr(cfr.subprocess, "run", spy)
    base = commit_js(js_repo)
    monkeypatch.setenv("GIT_INDEX_FILE", "/outer/index")
    run(js_repo, base, capsys)
    assert ["GIT_INDEX_FILE" in env for env in seen] == [False, False]


def test_vitest_hook_error_on_parent_is_wrong_failure(js_repo, capsys, monkeypatch):
    fake_vitest(monkeypatch, HOOK, PASS)
    code, out = run(js_repo, commit_js(js_repo), capsys)
    assert code == 2
    assert "WRONG_FAILURE" in out


def test_vitest_pass_on_parent_is_refused(js_repo, capsys, monkeypatch):
    fake_vitest(monkeypatch, PASS, PASS)
    code, out = run(js_repo, commit_js(js_repo), capsys)
    assert code == 2
    assert "PASSES_ON_PARENT" in out


def test_vitest_failing_at_commit_is_refused(js_repo, capsys, monkeypatch):
    fake_vitest(monkeypatch, FAIL, FAIL)
    code, out = run(js_repo, commit_js(js_repo), capsys)
    assert code == 2
    assert "FAILS_AT_COMMIT" in out


UNREADABLE = {
    "absent": "",
    "not-json": "{",
    "not-an-object": "[]",
    "no-test-results": "{}",
    "results-not-a-list": '{"testResults": {}}',
    "entry-not-an-object": '{"testResults": [1]}',
    "name-not-a-string": '{"testResults": [{"name": 1, "assertionResults": []}]}',
    "too-deep": "[" * 100000,
}
UNREADABLE_TESTS = {
    "tests-not-a-list": {},
    "test-not-an-object": [1],
    "no-ancestors": [{"title": "adds", "status": "failed"}],
    "ancestor-not-a-string": [{"ancestorTitles": [1], "title": "adds", "status": "failed"}],
    "title-not-a-string": [{"ancestorTitles": [], "title": 1, "status": "failed"}],
    "status-not-a-string": [{"ancestorTitles": [], "title": "adds", "status": []}],
}


def _unreadable(case: str, path: str) -> str:
    if case in UNREADABLE:
        return UNREADABLE[case]
    return json.dumps({"testResults": [{"name": path, "assertionResults": UNREADABLE_TESTS[case]}]})


def _fake_broken(monkeypatch, case: str, on_parent: bool) -> None:
    """A report that cannot be read, on one side; its path is that of the run."""
    fake_vitest(monkeypatch, FAIL, PASS)
    inner = cfr.subprocess.run

    def fake(cmd, *a, **kw):
        result = inner(cmd, *a, **kw)
        if cmd[0] != "node" or ((Path(kw["cwd"]) / "calc.py").read_text() == BROKEN) != on_parent:
            return result
        out = Path(next(c for c in cmd if c.startswith("--outputFile=")).split("=", 1)[1])
        out.unlink()
        if text := _unreadable(case, cmd[cmd.index("run") + 1]):
            out.write_text(text)
        return result

    monkeypatch.setattr(cfr.subprocess, "run", fake)


@pytest.mark.parametrize("on_parent,verdict", [(True, "WRONG_FAILURE"), (False, "FAILS_AT_COMMIT")])
@pytest.mark.parametrize("case", [*UNREADABLE, *UNREADABLE_TESTS])
def test_vitest_unreadable_report_is_a_verdict_not_a_traceback(
    js_repo, capsys, monkeypatch, case, on_parent, verdict
):
    _fake_broken(monkeypatch, case, on_parent)
    code, out = run(js_repo, commit_js(js_repo), capsys)
    assert code == 2
    assert f" {verdict} " in out
    assert "no readable report" in out


def test_missing_node_modules_is_explicit_unreplayed(repo, capsys, monkeypatch):
    fake_vitest(monkeypatch, FAIL, PASS)
    code, out = run(repo, commit_js(repo), capsys)
    assert code == 2
    assert "UNREPLAYED" in out
    assert "no vitest in the node_modules" in out


def test_missing_node_is_explicit_unreplayed(js_repo, capsys, monkeypatch):
    fake_vitest(monkeypatch, FAIL, PASS)
    monkeypatch.setattr(cfr.shutil, "which", lambda name: None)
    code, out = run(js_repo, commit_js(js_repo), capsys)
    assert code == 2
    assert "UNREPLAYED" in out
    assert "node is not on PATH" in out


# --- SOURCE_TEXT warning (R-8): denylist of five literal substrings, no coverage claim ---

PATTERN_BODIES = {
    "readFileSync(": "    data = lambda: readFileSync('x')\n",
    "?raw": "    data = '?raw'\n",
    ".read_text(": "    data = lambda: Path('calc.py').read_text()\n",
    ".read_bytes(": "    data = lambda: Path('calc.py').read_bytes()\n",
    "open(": "    data = lambda: open('calc.py')\n",
}


def _py_test(body: str) -> str:
    return "def test_add():\n    from calc import add\n" + body + "    assert add(2, 3) == 5\n"


@pytest.mark.parametrize("pattern", sorted(PATTERN_BODIES))
def test_each_pattern_triggers_source_text(repo, capsys, pattern):
    text = _py_test(PATTERN_BODIES[pattern])
    base = commit_fix(repo, {"calc.py": FIXED, "tests/test_calc.py": text}, TRAILER)
    code, out = run(repo, base, capsys)
    sha = git(repo, "rev-parse", "--short=7", "HEAD")
    assert f"SOURCE_TEXT {sha} tests/test_calc.py::test_add: {pattern}" in out
    assert code == 0 and " OK " in out


def test_behaviour_test_has_no_source_text(repo, capsys):
    base = commit_fix(repo, {"calc.py": FIXED, "tests/test_calc.py": RED_TEST}, TRAILER)
    _, out = run(repo, base, capsys)
    assert "SOURCE_TEXT" not in out


def test_source_text_does_not_change_verdict_or_exit(repo, capsys):
    text = _py_test(PATTERN_BODIES["open("]).replace("== 5", "== 5 or True")
    base = commit_fix(repo, {"calc.py": FIXED, "tests/test_calc.py": text}, TRAILER)
    code, out = run(repo, base, capsys)
    assert "SOURCE_TEXT" in out and "PASSES_ON_PARENT" in out
    assert code == 2


def test_class_qualified_id_resolves_to_method(repo, capsys):
    text = (
        "class TestCalc:\n    def test_add(self):\n        from calc import add\n"
        "        data = lambda: open('calc.py')\n        assert add(2, 3) == 5\n"
    )
    trailer = "Repro: tests/test_calc.py::TestCalc::test_add — fails at {base}"
    base = commit_fix(repo, {"calc.py": FIXED, "tests/test_calc.py": text}, trailer)
    code, out = run(repo, base, capsys)
    assert code == 0
    assert "TestCalc::test_add: open(" in out
    assert "function not located" not in out


def test_hit_in_sibling_function_does_not_trigger(repo, capsys):
    text = RED_TEST + "\n\ndef test_other():\n    open('calc.py')\n"
    base = commit_fix(repo, {"calc.py": FIXED, "tests/test_calc.py": text}, TRAILER)
    _, out = run(repo, base, capsys)
    assert "SOURCE_TEXT" not in out


def test_unlocated_python_function_falls_back_to_whole_file(repo):
    sha_base = commit_fix(repo, {"calc.py": FIXED, "tests/test_calc.py": "x = open('a')\n"}, TRAILER)
    sha = git(repo, "rev-parse", "HEAD")
    lines = cfr.source_text_hits(repo, sha, ["tests/test_calc.py::test_add"])
    assert sha_base and lines == [
        f"SOURCE_TEXT {sha[:7]} tests/test_calc.py::test_add: open( (whole file: function not located)"
    ]


def test_js_id_inspects_whole_file(repo):
    js = "import fs from 'fs';\nconst a = 1;\ntest('t', () => {});\nfs.readFileSync('x');\n"
    commit_fix(repo, {"calc.py": FIXED, "web/a.test.ts": js}, "Repro: web/a.test.ts::t — fails at {base}")
    sha = git(repo, "rev-parse", "HEAD")
    lines = cfr.source_text_hits(repo, sha, ["web/a.test.ts::t"])
    assert lines == [f"SOURCE_TEXT {sha[:7]} web/a.test.ts::t: readFileSync("]


def test_refused_clone_exits_2_with_error_line_and_no_traceback(repo, capsys, monkeypatch):
    base = commit_fix(repo, {"calc.py": FIXED, "tests/test_calc.py": RED_TEST}, TRAILER)
    real_git = cfr._git

    def refuse(r, *args):
        if args[0] == "clone":
            return subprocess.CompletedProcess(
                args, 128, "", "fatal: could not create work tree dir: Read-only file system\nhint: x\n"
            )
        return real_git(r, *args)

    monkeypatch.setattr(cfr, "_git", refuse)
    code = cfr.main(["--range", f"{base}..HEAD", "--repo", str(repo)])
    captured = capsys.readouterr()
    assert code == 2
    assert "ERROR: git clone refused: fatal: could not create" in captured.err
    assert "hint: x" not in captured.err
    assert "Traceback" not in captured.err + captured.out


@pytest.mark.parametrize("subject", ["FIX: add", "FIX(calc): add", "Fix(calc): add", "fix(calc): add"])
def test_uppercase_fix_subject_is_selected_like_lowercase(repo, subject):
    """KI-058-5 d: any case of ``fix`` selects the commit, as lowercase ``fix(`` does."""
    base = commit_fix(repo, {"calc.py": FIXED}, None, subject=subject)
    head = git(repo, "rev-parse", "HEAD")
    assert cfr.select_fixes(repo, [head]) == [head]
    assert base != head


# --- a parent run that executes no failing test (Sprint 066, B-15, S116-N2) ---

TRUE_TEST = "def test_add():\n    assert True\n"
ENDS_WITH_1 = {
    "before-collection": (
        "import pytest\n\n\ndef pytest_collection(session):\n"
        '    pytest.exit("stop", returncode=1)\n'
    ),
    "process-dies": "import os\n\nos._exit(1)\n",
    "after-passing-tests": "def pytest_sessionfinish(session):\n    session.exitstatus = 1\n",
}


@pytest.mark.parametrize("case", list(ENDS_WITH_1))
def test_exit_1_on_the_parent_without_a_failed_test_is_wrong_failure(repo, capsys, case):
    """Repro S116-N2: the parent ends with exit 1 and no test of the report failed."""
    (repo / "conftest.py").write_text(
        "from boot import *  # noqa: F403\n", encoding="utf-8")
    (repo / "boot.py").write_text(ENDS_WITH_1[case], encoding="utf-8")
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "chore: boot")
    base = commit_fix(repo, {"boot.py": "", "tests/test_calc.py": TRUE_TEST}, TRAILER)
    code, out = run(repo, base, capsys)
    assert code == 2, out
    assert "WRONG_FAILURE" in out
    assert "no failed test" in out


# --- fix( commits that are not judged (G-02) ---


def short(repo: Path) -> str:
    return git(repo, "rev-parse", "--short=7", "HEAD")


def test_unjudged_fixes_are_counted_and_named_when_nothing_is_judged(repo, capsys):
    base = commit_fix(repo, {"README.md": "a\n"}, None)
    first = short(repo)
    commit_fix(repo, {"docs.md": "b\n"}, None)
    code, out = run(repo, base, capsys)
    assert code == 0
    assert out.splitlines() == [
        ("2 fix( commit(s) not judged, no source file changed "
         f"(_repro_grammar.is_source_path): {first} {short(repo)}"),
        "0 fix( commits in range, 0 violation(s)",
    ]


def test_unjudged_line_precedes_the_summary_beside_a_judged_fix(repo, capsys):
    base = commit_fix(repo, {"calc.py": FIXED, "tests/test_calc.py": RED_TEST}, TRAILER)
    judged = short(repo)
    commit_fix(repo, {"README.md": "a\n"}, None)
    skipped = short(repo)
    commit_fix(repo, {"other.md": "a\n"}, None, subject="docs: other")
    code, out = run(repo, base, capsys)
    assert code == 0
    lines = out.splitlines()
    assert lines[-2].startswith("1 fix( commit(s) not judged")
    assert lines[-2].endswith(f": {skipped}")
    assert judged not in lines[-2]
    assert lines[-1] == "1 fix( commits in range, 0 violation(s)"


def test_no_unjudged_line_when_every_fix_is_judged(repo, capsys):
    base = commit_fix(repo, {"calc.py": FIXED, "tests/test_calc.py": RED_TEST}, TRAILER)
    _, out = run(repo, base, capsys)
    assert "not judged" not in out


# --- vitest runs in the package directory of each test file (G-03) ---


def test_vitest_runs_in_the_package_directory_of_the_test(repo, capsys, monkeypatch):
    install(repo, "web")
    calls: list[tuple] = []
    fake_vitest(monkeypatch, FAIL, PASS, calls=calls)
    files = {"calc.py": FIXED, "web/package.json": "{}\n", "web/src/a.test.ts": "// t\n"}
    base = commit_fix(repo, files, "Repro: web/src/a.test.ts::adds — fails at {base}")
    code, out = run(repo, base, capsys)
    assert " OK " in out
    assert code == 0
    assert [c[:3] for c in calls] == [("web", "src/a.test.ts", "web")] * 2


def test_vitest_uses_the_nearest_package_json(repo, capsys, monkeypatch):
    install(repo, ".", "web/ui")
    calls: list[tuple] = []
    fake_vitest(monkeypatch, FAIL, PASS, calls=calls)
    files = {
        "calc.py": FIXED, "package.json": "{}\n", "web/package.json": "{}\n",
        "web/ui/package.json": "{}\n", "web/ui/a.test.ts": "// t\n",
    }
    base = commit_fix(repo, files, "Repro: web/ui/a.test.ts::adds — fails at {base}")
    _, out = run(repo, base, capsys)
    assert " OK " in out
    assert [c[:3] for c in calls] == [("web/ui", "a.test.ts", "web/ui")] * 2


def test_vitest_without_any_package_json_runs_at_the_root(js_repo, capsys, monkeypatch):
    calls: list[tuple] = []
    fake_vitest(monkeypatch, FAIL, PASS, calls=calls)
    base = commit_js(js_repo)
    _, out = run(js_repo, base, capsys)
    assert " OK " in out
    assert [c[:3] for c in calls] == [(".", "tests/calc.test.ts", ".")] * 2


def test_package_json_is_looked_up_at_the_judged_commit(repo, capsys, monkeypatch):
    install(repo, ".")
    calls: list[tuple] = []
    fake_vitest(monkeypatch, FAIL, PASS, calls=calls)
    files = {"calc.py": FIXED, "web/a.test.ts": "// t\n"}
    base = commit_fix(repo, files, "Repro: web/a.test.ts::adds — fails at {base}")
    commit_fix(repo, {"web/package.json": "{}\n"}, None, subject="chore: later package")
    _, out = run(repo, base, capsys)
    assert " OK " in out
    assert [c[:2] for c in calls] == [(".", "web/a.test.ts")] * 2


def test_packages_are_those_of_the_judged_commit(repo, capsys, monkeypatch):
    """T3-2: a later commit removes the package that holds vitest."""
    install(repo, "web")
    fake_vitest(monkeypatch, FAIL, PASS)
    files = {"calc.py": FIXED, "web/package.json": "{}\n", "web/a.test.ts": "// t\n"}
    base = commit_fix(repo, files, "Repro: web/a.test.ts::adds — fails at {base}")
    git(repo, "rm", "-q", "web/package.json")
    git(repo, "commit", "-qm", "chore: drop the package")
    _, out = run(repo, base, capsys)
    assert " OK " in out


def web_id(repo, capsys) -> str:
    """Commit a fix whose id is in the package ``web`` and return the output."""
    files = {"calc.py": FIXED, "web/package.json": "{}\n", "web/a.test.ts": "// t\n"}
    base = commit_fix(repo, files, "Repro: web/a.test.ts::adds — fails at {base}")
    return run(repo, base, capsys)[1]


def test_vitest_of_a_directory_above_the_package_serves_it(js_repo, capsys, monkeypatch):
    calls: list[tuple] = []
    fake_vitest(monkeypatch, FAIL, PASS, calls=calls)
    assert " OK " in web_id(js_repo, capsys)
    assert [c[0] for c in calls] == ["web"] * 2
    assert calls[0][3][1].endswith("/wt/node_modules/vitest/cli/start.mjs")


@pytest.mark.parametrize("manifest", [None, "{}", "{", "[]", '{"bin": "x.mjs"}'])
def test_nearest_vitest_without_a_bin_is_named(js_repo, capsys, monkeypatch, manifest):
    calls: list[tuple] = []
    fake_vitest(monkeypatch, FAIL, PASS, calls=calls)
    install(js_repo, "web")
    package = js_repo / "web/node_modules/vitest/package.json"
    package.unlink()
    if manifest is not None:
        package.write_text(manifest)
    out = web_id(js_repo, capsys)
    assert "UNREPLAYED web/a.test.ts::adds: cannot replay JS/TS ids with vitest: no bin.vitest in " in out
    assert calls == []


def two_packages(repo: Path) -> str:
    install(repo, "a", "b")
    files = {
        "calc.py": FIXED, "a/package.json": "{}\n", "b/package.json": "{}\n",
        "a/x.test.ts": "// t\n", "b/y.test.ts": "// t\n",
    }
    trailers = "Repro: a/x.test.ts::adds — fails at {base}\nRepro: b/y.test.ts::adds — fails at {base}"
    return commit_fix(repo, files, trailers)


def test_ids_of_two_packages_run_each_in_its_own_directory(repo, capsys, monkeypatch):
    calls: list[tuple] = []
    fake_vitest(monkeypatch, FAIL, PASS, calls=calls)
    base = two_packages(repo)
    _, out = run(repo, base, capsys)
    assert " OK 2 vitest id(s)" in out
    assert [c[:2] for c in calls] == [("a", "x.test.ts")] * 2 + [("b", "y.test.ts")] * 2
    assert [c[2] for c in calls] == ["a"] * 2 + ["b"] * 2


def test_second_package_that_does_not_reproduce_decides(repo, capsys, monkeypatch):
    fake_vitest(monkeypatch, {**FAIL, "y.test.ts": [("adds", "pass")]}, PASS)
    base = two_packages(repo)
    code, out = run(repo, base, capsys)
    assert code == 2
    assert "PASSES_ON_PARENT b/y.test.ts::adds: " in out


def test_parent_without_the_package_directory_yields_a_verdict(repo, capsys, monkeypatch):
    install(repo, "web")
    fake_vitest(monkeypatch, HOOK, PASS)
    files = {"calc.py": FIXED, "web/package.json": "{}\n", "web/a.test.ts": "// t\n"}
    base = commit_fix(repo, files, "Repro: web/a.test.ts::adds — fails at {base}")
    code, out = run(repo, base, capsys)
    assert code == 2
    assert "WRONG_FAILURE" in out


# --- only the tests the Repro id names count (R4-1) ---


def judge_id(repo, capsys, *test_ids: str) -> str:
    """Commit a fix with one trailer per id and return the verdict word."""
    files = {"calc.py": FIXED, **{i.split("::")[0].removeprefix("./"): "// t\n" for i in test_ids}}
    trailers = "\n".join(f"Repro: {i} — fails at {{base}}" for i in test_ids)
    base = commit_fix(repo, files, trailers)
    _, out = run(repo, base, capsys)
    return out.split()[1]


ADDS_TWO = [("adds", "pass"), ("adds two", "fail")]


@pytest.mark.parametrize(
    "test_id,files,verdict",
    [
        ("a.test.ts::adds", {"a.test.ts": ADDS_TWO}, "PASSES_ON_PARENT"),
        ("a.test.ts", {"a.test.ts": [("t", "pass")], "src/data.test.ts": [("t", "fail")]},
         "PASSES_ON_PARENT"),
        ("a.test.ts::t", {"a.test.ts": [("t", "pass")], "a.test.tsx": [("t", "fail")]},
         "PASSES_ON_PARENT"),
        ("web/a.test.ts::t", {"web/a.test.ts": [("t", "pass")], "lib/web/a.test.ts": [("t", "fail")]},
         "PASSES_ON_PARENT"),
        ("a.test.ts::adds", {"a.test.ts": [("math > adds", "fail"), ("math > adds two", "pass")]}, "OK"),
        ("a.test.ts::adds", {"a.test.ts": [("math > adds", "pass"), ("math > adds two", "fail")]},
         "PASSES_ON_PARENT"),
        ("a.test.ts::math", {"a.test.ts": [("math > adds", "fail"), ("other math", "pass")]},
         "WRONG_FAILURE"),
        ("a.test.ts::math", {"a.test.ts": [("math > adds", "pass"), ("other math", "fail")]},
         "WRONG_FAILURE"),
        ("a.test.ts::math", {"a.test.ts": [("math > adds", "pass"), ("!adds", "fail")]}, "PASSES_ON_PARENT"),
        ("a.test.ts::add", {"a.test.ts": [("adds two", "fail")]}, "OK"),
        ("a.test.ts::adds", {"a.test.ts": [("adds", "skip"), ("adds two", "fail")]}, "WRONG_FAILURE"),
        ("a.test.ts::adds", {"a.test.ts": [("adds", "error")]}, "WRONG_FAILURE"),
        ("a.test.ts::adds", {"a.test.ts": [("adds", "fail"), ("adds two", "error")]}, "OK"),
        ("a.test.ts::nothing", {"a.test.ts": [("adds", "fail")]}, "WRONG_FAILURE"),
        ("a.test.ts", {"a.test.ts": [("adds", "fail"), ("subtracts", "pass")]}, "OK"),
        ("./a.test.ts::adds", {"a.test.ts": [("adds", "fail")]}, "OK"),
    ],
)
def test_vitest_counts_only_what_the_id_names(js_repo, capsys, monkeypatch, test_id, files, verdict):
    fake_vitest(monkeypatch, files)
    assert judge_id(js_repo, capsys, test_id) == verdict


@pytest.mark.parametrize(
    "failed,entries",
    [
        ("math > adds", [("math > adds", "pass"), ("!math", "fail")]),
        ("math > inner > adds", [("math > inner > adds", "pass"), ("!inner", "fail")]),
        ("adds", [("adds", "pass"), ("!a.test.ts", "fail")]),
        ("adds", [("adds", "pass"), ("!a.test.ts", "error")]),
    ],
)
def test_vitest_failed_suite_or_file_fails_at_commit(js_repo, capsys, monkeypatch, failed, entries):
    fake_vitest(monkeypatch, {"a.test.ts": [(failed, "fail")]}, {"a.test.ts": entries})
    assert judge_id(js_repo, capsys, "a.test.ts::adds") == "FAILS_AT_COMMIT"


def test_vitest_failed_file_without_a_failed_test_is_not_a_reproduction(js_repo, capsys, monkeypatch):
    fake_vitest(monkeypatch, {"a.test.ts": [("adds", "pass"), ("!a.test.ts", "fail")]})
    assert judge_id(js_repo, capsys, "a.test.ts::adds") == "PASSES_ON_PARENT"


@pytest.mark.parametrize(
    "spell,verdict",
    [
        (lambda path: path, "OK"),
        (lambda path: path.replace("/a.test.ts", "/./a.test.ts"), "OK"),
        (lambda path: path.replace("/a.test.ts", "/other/a.test.ts"), "WRONG_FAILURE"),
    ],
)
def test_vitest_file_is_recognised_by_its_resolved_path(js_repo, capsys, monkeypatch, spell, verdict):
    fake_vitest(monkeypatch, {"a.test.ts": [("adds", "fail")]}, spell=spell)
    assert judge_id(js_repo, capsys, "a.test.ts::adds") == verdict


def test_vitest_file_is_recognised_under_a_symlinked_tmpdir(js_repo, capsys, monkeypatch, tmp_path_factory):
    real = tmp_path_factory.mktemp("real")
    link = real.parent / f"{real.name}-link"
    link.symlink_to(real, target_is_directory=True)
    monkeypatch.setattr(cfr.tempfile, "tempdir", str(link))
    calls: list[tuple] = []
    fake_vitest(monkeypatch, FAIL, PASS, calls=calls)
    assert judge_id(js_repo, capsys, "a.test.ts::adds") == "OK"
    cmd = calls[0][3]
    assert cmd[cmd.index("run") + 1].startswith(str(real.resolve()))


def test_vitest_report_without_the_named_file_is_a_setup_error(js_repo, capsys, monkeypatch):
    fake_vitest(monkeypatch, {"src/data.test.ts": [("adds", "fail")]},
                spell=lambda path: "/elsewhere/data.test.ts")
    files = {"calc.py": FIXED, "a.test.ts": "// t\n"}
    base = commit_fix(js_repo, files, "Repro: a.test.ts::adds — fails at {base}")
    _, out = run(js_repo, base, capsys)
    assert "WRONG_FAILURE" in out
    assert "holds no test of a.test.ts" in out


# --- each Repro id is judged by itself (R5-1) ---

TWO_PY = {
    "calc.py": FIXED,
    "tests/test_calc.py": RED_TEST + "\n\ndef test_still():\n    assert True\n",
}


def test_second_py_id_that_passes_on_parent_decides(repo, capsys):
    trailers = TRAILER + "\nRepro: tests/test_calc.py::test_still — fails at {base}"
    base = commit_fix(repo, TWO_PY, trailers)
    code, out = run(repo, base, capsys)
    assert code == 2, out
    assert "PASSES_ON_PARENT tests/test_calc.py::test_still: " in out


def test_second_vitest_id_that_passes_on_parent_decides(js_repo, capsys, monkeypatch):
    fake_vitest(monkeypatch, {"x.test.ts": [("adds", "fail")], "y.test.ts": [("adds", "pass")]})
    assert judge_id(js_repo, capsys, "x.test.ts::adds", "y.test.ts::adds") == "PASSES_ON_PARENT"


def mixed(repo: Path, py_test: str, first: str) -> str:
    """Commit a fix with one pytest id and one vitest id, ``first`` of the two leading."""
    ids = ["tests/test_calc.py::test_add", "a.test.ts::adds"]
    ids.sort(key=lambda i: not i.startswith(first))
    files = {"calc.py": FIXED, "tests/test_calc.py": py_test, "a.test.ts": "// t\n"}
    return commit_fix(repo, files, "\n".join(f"Repro: {i} — fails at {{base}}" for i in ids))


def test_mixed_ids_name_the_one_that_does_not_reproduce(js_repo, capsys, monkeypatch):
    fake_vitest(monkeypatch, PASS)
    _, out = run(js_repo, mixed(js_repo, RED_TEST, "tests/"), capsys)
    assert "PASSES_ON_PARENT a.test.ts::adds: " in out


def test_mixed_ids_first_in_trailer_order_decides(js_repo, capsys, monkeypatch):
    fake_vitest(monkeypatch, FAIL, FAIL)
    _, out = run(js_repo, mixed(js_repo, GREEN_TEST, "a.test.ts"), capsys)
    assert "FAILS_AT_COMMIT a.test.ts::adds: " in out


def test_mixed_ids_that_both_reproduce_are_ok(js_repo, capsys, monkeypatch):
    fake_vitest(monkeypatch, FAIL)
    code, out = run(js_repo, mixed(js_repo, RED_TEST, "tests/"), capsys)
    assert code == 0, out
    assert " OK 2 test id(s)" in out


# --- what counts as a reproduction (R5-2, R5-3, R5-5, KI-064-5, KI-064-8) ---


def test_vitest_failed_describe_hook_on_parent_is_not_a_reproduction(js_repo, capsys, monkeypatch):
    """R5-2: ``math > adds`` passes and only the entry of the describe failed."""
    fake_vitest(monkeypatch, {"a.test.ts": [("math > adds", "pass"), ("!math", "fail")]})
    assert judge_id(js_repo, capsys, "a.test.ts::adds") == "PASSES_ON_PARENT"


def test_vitest_config_root_below_the_package_is_ok(js_repo, capsys, monkeypatch):
    """R5-3: a config with ``root: 'src'``."""
    fake_vitest(monkeypatch, {"src/a.test.ts": [("adds", "fail")]}, label_root="src")
    assert judge_id(js_repo, capsys, "src/a.test.ts::adds") == "OK"


def test_vitest_describe_named_like_a_passing_test_does_not_count(js_repo, capsys, monkeypatch):
    """R5-5: ``adds`` passes on the parent and ``adds > two`` fails."""
    fake_vitest(monkeypatch, {"a.test.ts": [("adds", "pass"), ("adds > two", "fail")]})
    assert judge_id(js_repo, capsys, "a.test.ts::adds") == "PASSES_ON_PARENT"


SKIPS_AT_COMMIT = (
    "import pytest\n\n\n"
    "def test_add():\n"
    "    from calc import add\n"
    "    if add(2, 3) == 5:\n"
    "        pytest.skip('fixed')\n"
    "    assert False\n"
)


def test_pytest_test_skipped_at_commit_is_refused(repo, capsys):
    """KI-064-5, pytest: the run at the commit exits 0 because the test is skipped."""
    base = commit_fix(repo, {"calc.py": FIXED, "tests/test_calc.py": SKIPS_AT_COMMIT}, TRAILER)
    code, out = run(repo, base, capsys)
    assert code == 2, out
    assert "FAILS_AT_COMMIT" in out


@pytest.mark.parametrize(
    "after",
    [[("t", "skip"), ("u", "pass")], [("u", "pass")]],
    ids=["skipped", "absent"],
)
def test_vitest_failed_test_not_passing_at_commit_is_refused(js_repo, capsys, monkeypatch, after):
    """KI-064-5, vitest: a file-only id, another test keeps the run green."""
    fake_vitest(monkeypatch, {"a.test.ts": [("t", "fail"), ("u", "pass")]}, {"a.test.ts": after})
    assert judge_id(js_repo, capsys, "a.test.ts") == "FAILS_AT_COMMIT"


def test_vitest_file_that_does_not_load_on_parent_is_wrong_failure(js_repo, capsys, monkeypatch):
    """KI-064-8: the report holds the failed file and no test."""
    fake_vitest(monkeypatch, {"a.test.ts": [("!a.test.ts", "fail")]})
    assert judge_id(js_repo, capsys, "a.test.ts::adds") == "WRONG_FAILURE"


def test_vitest_name_that_selects_two_tests_is_wrong_failure(js_repo, capsys, monkeypatch):
    fake_vitest(monkeypatch, {"a.test.ts": [("math > adds", "fail"), ("text > adds", "pass")]})
    files = {"calc.py": FIXED, "a.test.ts": "// t\n"}
    base = commit_fix(js_repo, files, "Repro: a.test.ts::adds — fails at {base}")
    _, out = run(js_repo, base, capsys)
    assert "WRONG_FAILURE a.test.ts::adds: " in out
    assert "selects more than one test: math > adds; text > adds" in out


def test_vitest_exit_1_at_commit_with_every_test_passed_is_refused(js_repo, capsys, monkeypatch):
    fake_vitest(monkeypatch, FAIL, PASS, commit_exit=1)
    _, out = run(js_repo, commit_js(js_repo), capsys)
    assert "FAILS_AT_COMMIT" in out


@pytest.mark.parametrize(
    "parent,commit,verdict",
    [
        (["pass", "fail"], ["pass", "pass"], "OK"),
        (["fail"], ["pass", "skip"], "FAILS_AT_COMMIT"),
    ],
)
def test_vitest_entries_of_one_name_are_one_test(js_repo, capsys, monkeypatch, parent, commit, verdict):
    sides = [{"a.test.ts": [("math > adds", o) for o in side]} for side in (parent, commit)]
    fake_vitest(monkeypatch, *sides)
    assert judge_id(js_repo, capsys, "a.test.ts::adds") == verdict


# The conftest ends the run at the commit with exit 0 and no readable junit report.
BREAK_REPORT = {
    "absent": "import os\n\n\ndef pytest_sessionstart(session):\n    os._exit(0)\n",
    "malformed": (
        "from pathlib import Path\n\n\n"
        "def pytest_unconfigure(config):\n    Path(config.option.xmlpath).write_text('<')\n"
    ),
}


@pytest.mark.parametrize("case", list(BREAK_REPORT))
def test_pytest_unreadable_report_at_commit_is_refused(repo, capsys, case):
    (repo / "conftest.py").write_text("from boot import *  # noqa: F403\n", encoding="utf-8")
    (repo / "boot.py").write_text("", encoding="utf-8")
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "chore: boot")
    files = {"calc.py": FIXED, "boot.py": BREAK_REPORT[case], "tests/test_calc.py": RED_TEST}
    base = commit_fix(repo, files, TRAILER)
    code, out = run(repo, base, capsys)
    assert code == 2, out
    assert "FAILS_AT_COMMIT" in out


def test_one_clone_per_revision_serves_every_id(repo, capsys, monkeypatch):
    clones: list[str] = []
    real_git = cfr._git

    def count(r, *args):
        if args[0] == "clone":
            clones.append(args[-1])
        return real_git(r, *args)

    monkeypatch.setattr(cfr, "_git", count)
    both = RED_TEST + "\n\n" + RED_TEST.replace("test_add", "test_two")
    trailers = TRAILER + "\nRepro: tests/test_calc.py::test_two — fails at {base}"
    base = commit_fix(repo, {"calc.py": FIXED, "tests/test_calc.py": both}, trailers)
    code, out = run(repo, base, capsys)
    assert code == 0, out
    assert len(clones) == 2


def test_pytest_rootdir_above_the_clone_does_not_hide_the_passed_test(
    repo, capsys, monkeypatch, tmp_path_factory
):
    """The clone directory is in ``classname`` then, and differs between the two clones."""
    above = tmp_path_factory.mktemp("above")
    (above / "pytest.ini").write_text("[pytest]\n")
    monkeypatch.setattr(cfr.tempfile, "tempdir", str(above))
    base = commit_fix(repo, {"calc.py": FIXED, "tests/test_calc.py": RED_TEST}, TRAILER)
    code, out = run(repo, base, capsys)
    assert code == 0, out
    assert " OK " in out


# --- the clones hold a copy of the installed packages (R6-1) ---


@pytest.fixture
def workspace(repo: Path) -> Path:
    """``web`` depends on ``lib`` as pnpm links a ``workspace:*`` package."""
    install(repo, ".", "web")
    (repo / "web/node_modules/lib").symlink_to("../../lib", target_is_directory=True)
    commit_fix(repo, {"lib/i.js": "old\n", "lib/package.json": "{}\n"}, None, subject="chore: lib")
    return repo


def test_workspace_package_is_the_one_of_each_revision(workspace, capsys, monkeypatch):
    seen: list[str] = []
    fake_vitest(monkeypatch, FAIL, on_run=lambda cwd: seen.append((cwd / "node_modules/lib/i.js").read_text()))
    (workspace / "lib/i.js").write_text("new\n")
    assert " OK " in web_id(workspace, capsys)
    assert seen == ["old\n", "new\n"]


def test_a_write_in_node_modules_does_not_reach_the_main_checkout(js_repo, capsys, monkeypatch):
    fake_vitest(monkeypatch, FAIL, on_run=lambda cwd: (cwd / "node_modules/origin").write_text("changed"))
    code, out = run(js_repo, commit_js(js_repo), capsys)
    assert code == 0, out
    assert (js_repo / "node_modules/origin").read_text() == "."


def test_one_copy_serves_both_clones(js_repo, capsys, monkeypatch):
    fake_vitest(monkeypatch, FAIL)
    copied: list[Path] = []
    real = cfr._copy_packages
    monkeypatch.setattr(cfr, "_copy_packages", lambda src, dst: (copied.append(src), real(src, dst)))
    assert judge_id(js_repo, capsys, "x.test.ts::adds", "y.test.ts::adds") == "OK"
    assert copied == [js_repo / "node_modules"]


def test_node_modules_that_is_a_symlink_is_copied_as_a_directory(js_repo, capsys, monkeypatch, tmp_path_factory):
    shared = tmp_path_factory.mktemp("shared") / "node_modules"
    (js_repo / "node_modules").rename(shared)
    (js_repo / "node_modules").symlink_to(shared, target_is_directory=True)
    calls: list[tuple] = []
    fake_vitest(monkeypatch, FAIL, calls=calls)
    assert judge_id(js_repo, capsys, "a.test.ts::adds") == "OK"
    assert [c[2] for c in calls] == [".", "."]


@pytest.mark.parametrize(
    "target,verdict",
    [("main/lib", "UNREPLAYED"), ("main/node_modules/vitest", "UNREPLAYED"), ("away/lib", "UNREPLAYED"),
     ("away/node_modules/lib", "OK"), ("inside", "OK")],
)
def test_link_to_source_of_no_revision_is_refused(
    js_repo, capsys, monkeypatch, tmp_path_factory, target, verdict
):
    place, _, rest = target.partition("/")
    base = {"main": js_repo, "away": tmp_path_factory.mktemp("away"), "inside": Path("vitest")}[place]
    (js_repo / "node_modules/@s").mkdir()
    link = base / rest if rest else Path("../vitest")
    (js_repo / "node_modules/@s/lib").symlink_to(link, target_is_directory=True)
    calls: list[tuple] = []
    fake_vitest(monkeypatch, FAIL, calls=calls)
    assert judge_id(js_repo, capsys, "a.test.ts::adds") == verdict
    assert len(calls) == (2 if verdict == "OK" else 0)


@pytest.mark.parametrize(
    "line,verdict",
    [
        ("    resolution: {directory: f, type: directory}", "UNREPLAYED"),
        ("    resolution: {integrity: x, tarball: file:v/f.tgz}", "UNREPLAYED"),
        ("    resolution: {integrity: x, tarball: 'file:v/a,b/f.tgz'}", "UNREPLAYED"),
        ("    resolution: {integrity: x, tarball: https://example.com/f.tgz}", "OK"),
        ("        version: link:../f", "OK"),
    ],
)
@pytest.mark.parametrize("where", [".", "web"])
def test_lockfile_that_declares_a_copied_local_package_is_refused(
    repo, capsys, monkeypatch, where, line, verdict
):
    install(repo, "web")
    (repo / where / "pnpm-lock.yaml").write_text(f"packages:\n  f:\n{line}\n")
    calls: list[tuple] = []
    fake_vitest(monkeypatch, FAIL, calls=calls)
    out = web_id(repo, capsys)
    assert out.split()[1] == verdict
    if verdict != "OK":
        assert out.splitlines()[0].endswith(f"pnpm-lock.yaml declares a local package installed as a copy: {line.strip()}")
        assert calls == []


def test_no_lockfile_is_refused(js_repo, capsys, monkeypatch):
    (js_repo / "pnpm-lock.yaml").unlink()
    fake_vitest(monkeypatch, FAIL)
    code, out = run(js_repo, commit_js(js_repo), capsys)
    assert code == 2
    assert "UNREPLAYED" in out and "no pnpm-lock.yaml in " in out


@pytest.mark.parametrize("commands,verdict", [((["false"], ["cp", "-R"]), "OK"), ((["false"],), "UNREPLAYED")])
def test_copy_falls_back_and_its_failure_is_a_verdict(js_repo, capsys, monkeypatch, commands, verdict):
    monkeypatch.setattr(cfr, "COPY_COMMANDS", commands)
    fake_vitest(monkeypatch, FAIL)
    assert judge_id(js_repo, capsys, "a.test.ts::adds") == verdict


def test_packages_that_cannot_move_are_a_verdict(js_repo, capsys, monkeypatch):
    """The revision itself holds a ``node_modules``, so the copy has no free place."""
    fake_vitest(monkeypatch, FAIL)
    git(js_repo, "add", "-f", "node_modules/origin")
    git(js_repo, "commit", "-qm", "chore: tracked")
    code, out = run(js_repo, commit_js(js_repo), capsys)
    assert code == 2
    assert "UNREPLAYED" in out and "packages not placed in the clone" in out


# --- a missing file, a new pytest.ini, and the mutants of R6-2 ---


def test_id_whose_file_does_not_exist_leaves_the_other_commits_judged(repo, capsys):
    """R6-5."""
    base = commit_fix(repo, {"calc.py": FIXED}, "Repro: tests/test_gone.py::test_x — fails at {base}")
    commit_fix(repo, {"calc.py": BROKEN}, None, subject="chore: back")
    commit_fix(repo, {"calc.py": FIXED, "tests/test_calc.py": RED_TEST}, TRAILER)
    code, out = run(repo, base, capsys)
    assert code == 2
    assert "UNREPLAYED tests/test_gone.py::test_x: tests/test_gone.py does not exist at " in out
    assert " OK 1 test id(s)" in out
    assert "2 fix( commits in range, 1 violation(s)" in out


def test_pytest_ini_added_by_the_fix_does_not_rename_the_test(repo, capsys):
    """R6-4: pytest would take ``tests`` as its rootdir at the commit only."""
    files = {"calc.py": FIXED, "tests/test_calc.py": RED_TEST, "tests/pytest.ini": "[pytest]\npythonpath = ..\n",
             "tests/conftest.py": ""}
    base = commit_fix(repo, files, TRAILER)
    code, out = run(repo, base, capsys)
    assert code == 0, out


WHOLE_FILE = "Repro: tests/test_calc.py — fails at {base}"
HEAD = "import pytest\nfrom calc import add\n\nGOOD = add(2, 3) == 5\n\n\ndef test_a():\n    assert GOOD\n\n\n"
PY_MUTANTS = {
    "second failed test skipped at the commit": (
        "def test_b():\n    if GOOD:\n        pytest.skip('x')\n    assert GOOD\n", "FAILS_AT_COMMIT"),
    "setup error beside a failure": (
        "@pytest.fixture\ndef f():\n    assert GOOD\n\n\ndef test_b(f):\n    pass\n", "WRONG_FAILURE"),
    "exit 2 beside a failure": (
        "def test_b():\n    if not GOOD:\n        raise KeyboardInterrupt\n", "WRONG_FAILURE"),
}


@pytest.mark.parametrize("case", list(PY_MUTANTS))
def test_pytest_file_id_reads_every_result(repo, capsys, case):
    body, verdict = PY_MUTANTS[case]
    base = commit_fix(repo, {"calc.py": FIXED, "tests/test_calc.py": HEAD + body}, WHOLE_FILE)
    code, out = run(repo, base, capsys)
    assert code == 2, out
    assert f" {verdict} " in out


@pytest.mark.parametrize(
    "test_id,parent,commit,verdict",
    [
        ("a.test.ts::adds", [("adds", "pass"), ("adds", "fail")], [("adds", "skip")], "FAILS_AT_COMMIT"),
        ("a.test.ts::adds(1)", [("adds(1)", "fail")], [("adds(1)", "pass")], "OK"),
        ("a.test.ts::adds", [("adds", "fail"), ("adds two", "fail")],
         [("adds", "pass"), ("adds two", "skip")], "OK"),
    ],
    ids=["mixed entries on the parent", "name with regex characters", "failed test the id does not name"],
)
def test_vitest_checks_the_tests_the_id_selects(js_repo, capsys, monkeypatch, test_id, parent, commit, verdict):
    fake_vitest(monkeypatch, {"a.test.ts": parent}, {"a.test.ts": commit})
    assert judge_id(js_repo, capsys, test_id) == verdict


# --- a pytest test is the one the id names, in any layout (R7-1, RV-64-50 to RV-64-59) ---

CLASS_TEST = "class TestK:\n    def test_add(self):\n        from calc import add\n        assert add(2, 3) == 5\n"
READS_ROOT = (
    "def test_add(pytestconfig):\n    from calc import add\n"
    "    numbers = (pytestconfig.rootpath / 'data.txt').read_text().split()\n"
    "    assert add(*map(int, numbers)) == 5\n"
)
SKIPS_BY_ROOT = (
    "import pytest\n\n\ndef pytest_collection_modifyitems(config, items):\n    for item in items:\n"
    "        if config.rootpath / 'tests' not in item.path.parents:\n"
    "            item.add_marker(pytest.mark.skip(reason='not a unit test'))\n"
)
PASSING = "def test_x():\n    pass\n"
FAILING = "import calc\n\n\ndef test_{}():\n    assert calc.add(2, 3) == 5\n"
SKIPPED_ON_PARENT = (
    "import calc\nimport pytest\n\n\ndef test_x():\n    if calc.add(2, 3) != 5:\n        pytest.skip('x')\n"
)
GONE_AT_COMMIT = (
    "import calc\n\nif calc.add(2, 3) != 5:\n    def test_x():\n        assert False\n"
    "else:\n    def test_z():\n        pass\n"
)
CASES_TEST = (
    "import calc\nimport pytest\n\n\n@pytest.mark.parametrize('x', ['a::b', 'c'])\n"
    "def test_x(x):\n    assert calc.add(2, 3) == 5\n"
)
SAME_NAMES = (
    "import pytest\nfrom calc import add\n\n\ndef test_x():\n    pass\n\n\nclass test_a:\n    def test_x(self):\n"
    "        if add(2, 3) == 5:\n            pytest.skip('x')\n        assert False\n"
)
RENAMES = "def pytest_itemcollected(item):\n    item._nodeid = {}\n"
RENAMES_ITEM = "def pytest_itemcollected(item):\n    item.name = 'a title'\n"
INI = "[pytest]\npythonpath = {}\n"
ROOT = {"pytest.ini": INI.format(".")}
ADDS = {"pytest.ini": INI.format(".") + "addopts = tests\n"}

# name: (files of the parent, files the fix writes, id, verdict)
LAYOUTS = {
    "no-config": ({"conftest.py": ""}, {"tests/test_a.py": CLASS_TEST}, "tests/test_a.py::TestK::test_add", "OK"),
    "root-config": (ROOT, {"tests/test_a.py": CLASS_TEST}, "tests/test_a.py::TestK::test_add", "OK"),
    "package-config-read-by-the-test": (
        {"b/pytest.ini": INI.format(".."), "b/data.txt": "2 3"}, {"b/tests/test_a.py": READS_ROOT},
        "b/tests/test_a.py::test_add", "OK"),
    "package-config-read-by-conftest": (
        {"b/pytest.ini": INI.format(".."), "b/tests/conftest.py": SKIPS_BY_ROOT}, {"b/tests/test_a.py": CLASS_TEST},
        "b/tests/test_a.py::TestK::test_add", "OK"),
    "package-config-passes-on-parent": (
        {"b/pytest.ini": INI.format("..")}, {"b/tests/test_a.py": PASSING}, "b/tests/test_a.py::test_x",
        "PASSES_ON_PARENT"),
    "folder-named-like-the-module": (
        {"conftest.py": ""}, {"test_a/test_a.py": CLASS_TEST, "test_a/pytest.ini": INI.format("..")},
        "test_a/test_a.py::TestK::test_add", "OK"),
    "junit-prefix-added": (
        {"conftest.py": ""},
        {"tests/test_a.py": CLASS_TEST, "tests/pytest.ini": INI.format("..") + "addopts = --junit-prefix=p\n"},
        "tests/test_a.py::TestK::test_add", "OK"),
    "folder-file-and-class-of-one-name": (
        {"test_a/pytest.ini": INI.format("..") + "python_classes = test_a\n"},
        {"test_a/test_a.py": SAME_NAMES, "test_a/pytest.ini": None,
         "pytest.ini": INI.format(".") + "python_classes = test_a\n"},
        "test_a/test_a.py", "FAILS_AT_COMMIT"),
    "test-gone-and-same-name-in-an-added-file": (
        {**ADDS, "tests/test_b.py": PASSING}, {"tests/test_a.py": GONE_AT_COMMIT}, "tests/test_a.py",
        "FAILS_AT_COMMIT"),
    "another-file-fails": (
        {**ADDS, "tests/test_b.py": FAILING.format("y")}, {"tests/test_a.py": PASSING}, "tests/test_a.py::test_x",
        "WRONG_FAILURE"),
    "another-file-fails-and-the-id-has-no-name": (
        {**ADDS, "tests/test_b.py": FAILING.format("y")}, {"tests/test_a.py": PASSING}, "tests/test_a.py",
        "WRONG_FAILURE"),
    "another-file-fails-and-the-test-is-skipped": (
        {**ADDS, "tests/test_b.py": FAILING.format("y")}, {"tests/test_a.py": SKIPPED_ON_PARENT},
        "tests/test_a.py::test_x", "WRONG_FAILURE"),
    "a-longer-name-of-the-file-fails": (
        ADDS, {"tests/test_a.py": PASSING + "\n\n" + FAILING.format("xy")}, "tests/test_a.py::test_x",
        "WRONG_FAILURE"),
    "class-id": (ROOT, {"tests/test_a.py": CLASS_TEST}, "tests/test_a.py::TestK", "OK"),
    "parametrized-id": (ROOT, {"tests/test_a.py": CASES_TEST}, "tests/test_a.py::test_x", "OK"),
    "one-case-id": (ROOT, {"tests/test_a.py": CASES_TEST}, "tests/test_a.py::test_x[a::b]", "OK"),
    "conftest-replaces-the-node-id": (
        {**ROOT, "conftest.py": RENAMES.format("'a title'")}, {"tests/test_a.py": CLASS_TEST},
        "tests/test_a.py::TestK::test_add", "OK"),
    "conftest-replaces-the-node-id-and-test-gone": (
        {**ROOT, "conftest.py": RENAMES.format("'a title'")}, {"tests/test_a.py": GONE_AT_COMMIT},
        "tests/test_a.py", "FAILS_AT_COMMIT"),
    "conftest-renames-the-tests": (
        {**ROOT, "conftest.py": RENAMES_ITEM}, {"tests/test_a.py": CLASS_TEST},
        "tests/test_a.py::TestK::test_add", "OK"),
    "conftest-renames-the-tests-and-test-gone": (
        {**ROOT, "conftest.py": RENAMES_ITEM}, {"tests/test_a.py": GONE_AT_COMMIT}, "tests/test_a.py",
        "FAILS_AT_COMMIT"),
    "id-with-a-leading-dot": (ROOT, {"tests/test_a.py": CLASS_TEST}, "./tests/test_a.py::TestK::test_add", "OK"),
    "conftest-drops-the-properties": (
        {**ROOT, "conftest.py": "def pytest_runtest_setup(item):\n    item.user_properties = []\n"},
        {"tests/test_a.py": CLASS_TEST}, "tests/test_a.py::TestK::test_add", "WRONG_FAILURE"),
}


@pytest.mark.parametrize("case", list(LAYOUTS))
def test_pytest_layout_gives_the_verdict_of_the_named_test(repo, capsys, case):
    before, after, test_id, verdict = LAYOUTS[case]
    commit_fix(repo, before, None, subject="chore: layout")
    for name in [n for n, text in after.items() if text is None]:
        (repo / name).unlink()
    files = {"calc.py": FIXED, **{n: text for n, text in after.items() if text is not None}}
    base = commit_fix(repo, files, f"Repro: {test_id} — fails at {{base}}")
    _, out = run(repo, base, capsys)
    assert out.split()[1] == verdict, out


STOPS_AT_COMMIT = (
    "import calc\nimport pytest\n\n\ndef test_add():\n    assert calc.add(2, 3) == 5\n\n\n"
    "def test_last():\n    if calc.add(2, 3) == 5:\n        pytest.exit('stop', returncode=3)\n"
)
ERROR_IN_ONE_RUN = (
    "import calc\nimport pytest\n\nRUNS = []\n\n\n@pytest.fixture\ndef first():\n    RUNS.append(1)\n"
    "    if len(RUNS) == {} and calc.add(2, 3) != 5:\n        raise OSError\n\n\n"
    "def test_add(first):\n    assert calc.add(2, 3) == 5\n"
)


@pytest.mark.parametrize(
    "options,test,verdict",
    [
        ("", STOPS_AT_COMMIT, "FAILS_AT_COMMIT tests/test_a.py: pytest exited 3 at the commit"),
        ("addopts = tests/test_a.py --keep-duplicates\n", ERROR_IN_ONE_RUN.format(1),
         "WRONG_FAILURE tests/test_a.py: 1 test(s) hit a setup error"),
        ("addopts = tests/test_a.py --keep-duplicates\n", ERROR_IN_ONE_RUN.format(2),
         "WRONG_FAILURE tests/test_a.py: 1 test(s) hit a setup error"),
    ],
    ids=["another-exit-code-at-the-commit", "error-in-the-first-of-two-runs", "error-in-the-second-of-two-runs"],
)
def test_pytest_run_that_is_not_clean_is_refused(repo, capsys, options, test, verdict):
    """T3-1 and R8-1."""
    commit_fix(repo, {"pytest.ini": INI.format(".") + options}, None, subject="chore: configuration")
    base = commit_fix(repo, {"calc.py": FIXED, "tests/test_a.py": test}, "Repro: tests/test_a.py — fails at {base}")
    _, out = run(repo, base, capsys)
    assert verdict in out, out


def test_pytest_keeps_the_pythonpath_of_the_host(repo, capsys, monkeypatch, tmp_path_factory):
    """RV-64-63: the plugin adds its directory, before one that holds the plugin of an outer replay."""
    library = tmp_path_factory.mktemp("library")
    (library / "expected.py").write_text("SUM = 5\n")
    (library / f"{cfr.ID_PROPERTY}.py").write_text(cfr.ID_PLUGIN.format(name=cfr.ID_PROPERTY, clone="/outer"))
    monkeypatch.setenv("PYTHONPATH", str(library))
    test = "def test_add():\n    from calc import add\n    from expected import SUM\n    assert add(2, 3) == SUM\n"
    base = commit_fix(repo, {"calc.py": FIXED, "tests/test_calc.py": test}, TRAILER)
    code, out = run(repo, base, capsys)
    assert code == 0, out


@pytest.mark.parametrize(
    "linked,refused",
    [
        ("lib", "lib/b/node_modules"),
        ("lib/b", "lib/b/node_modules"),
        ("lib/b/node_modules", "lib/b/node_modules"),
        ("lib/b/node_modules/origin", "lib/b/node_modules/origin"),
    ],
)
def test_packages_are_not_placed_through_a_symlink_of_the_parent(
    js_repo, capsys, monkeypatch, tmp_path_factory, linked, refused
):
    """RV-64-62, 65, 66, 74: the parent tracks a link out of the clone where the packages go."""
    away = tmp_path_factory.mktemp("away")
    (js_repo / linked).parent.mkdir(parents=True, exist_ok=True)
    (js_repo / linked).symlink_to(away / "absent" if linked.endswith("origin") else away)
    git(js_repo, "add", "-f", linked)
    git(js_repo, "commit", "-qm", "chore: link")
    git(js_repo, "rm", "-q", linked)
    install(js_repo, "lib/b")
    fake_vitest(monkeypatch, FAIL)
    files = {"calc.py": FIXED, "lib/b/package.json": "{}\n", "a.test.ts": "// t\n"}
    base = commit_fix(js_repo, files, "Repro: a.test.ts::adds — fails at {base}")
    _, out = run(js_repo, base, capsys)
    assert list(away.iterdir()) == []
    assert "UNREPLAYED" in out and f"vitest: {refused} leads outside the clone" in out


def test_link_that_reaches_the_main_checkout_in_two_steps_is_refused(
    js_repo, capsys, monkeypatch, tmp_path_factory
):
    """R7-2: the shape of a globally linked package."""
    away = tmp_path_factory.mktemp("global") / "node_modules"
    away.mkdir()
    (away / "lib").symlink_to(js_repo / "lib", target_is_directory=True)
    (js_repo / "node_modules/lib").symlink_to(away / "lib", target_is_directory=True)
    fake_vitest(monkeypatch, FAIL)
    assert judge_id(js_repo, capsys, "a.test.ts::adds") == "UNREPLAYED"


@pytest.mark.parametrize("linked", ["tests", "tests/test_calc.py"])
def test_copy_of_a_test_does_not_follow_a_symlink_of_the_parent(repo, capsys, tmp_path_factory, linked):
    """KI-064-12: the parent holds a symlink where the commit holds a test."""
    away = tmp_path_factory.mktemp("away")
    victim = away / "test_calc.py"
    victim.write_text("mine\n")
    (repo / linked).parent.mkdir(exist_ok=True)
    (repo / linked).symlink_to(away if linked == "tests" else victim)
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "chore: link")
    (repo / linked).unlink()
    base = commit_fix(repo, {"calc.py": FIXED, "tests/test_calc.py": RED_TEST}, TRAILER)
    code, out = run(repo, base, capsys)
    assert victim.read_text() == "mine\n"
    assert code == 0, out


def test_id_whose_file_is_absent_after_a_good_id_is_unreplayed(repo, capsys):
    trailers = f"{TRAILER}\nRepro: tests/test_gone.py — fails at {{base}}"
    base = commit_fix(repo, {"calc.py": FIXED, "tests/test_calc.py": RED_TEST}, trailers)
    _, out = run(repo, base, capsys)
    assert "UNREPLAYED tests/test_gone.py: tests/test_gone.py does not exist" in out


def test_only_the_named_test_file_is_copied(repo, tmp_path_factory):
    """A name with brackets is not a pattern; RV-64-68: a checkout that fails is not ignored."""
    old = {"a.test.ts": "// old\n", "[ab].test.ts": "// old\n"}
    commit_fix(repo, old, None, subject="chore: tests")
    new = {name: "// new\n" for name in old}
    commit_fix(repo, new, None)
    clone = tmp_path_factory.mktemp("copy") / "clone"
    git(repo, "worktree", "add", "-q", "--detach", str(clone), "HEAD^")
    sha = git(repo, "rev-parse", "HEAD").strip()
    cfr._copy_tests(repo, sha, clone, ["[ab].test.ts::adds"])
    assert (clone / "[ab].test.ts").read_text() == "// new\n"
    assert (clone / "a.test.ts").read_text() == "// old\n"
    with pytest.raises(RuntimeError, match="not copied to the clone"):
        cfr._copy_tests(repo, sha, tmp_path_factory.mktemp("empty"), ["a.test.ts"])


def test_test_file_that_is_a_symlink_is_replayed(repo, capsys):
    commit_fix(repo, {"shared.py": RED_TEST}, None, subject="chore: shared")
    (repo / "tests").mkdir()
    (repo / "tests/test_calc.py").symlink_to("../shared.py")
    base = commit_fix(repo, {"calc.py": FIXED}, TRAILER)
    code, out = run(repo, base, capsys)
    assert code == 0, out
