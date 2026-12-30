"""Tests for scripts/check_fix_reproduces.py, built on throwaway git repositories."""

from __future__ import annotations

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


def _junit(child: str) -> str:
    return "<testsuites>" + "".join(
        f'<testsuite name="{f}"><testcase classname="{f}" name="adds">{child}</testcase></testsuite>'
        for f in JS_FILES
    ) + "</testsuites>"


PASS_XML = _junit("")
FAIL_XML = _junit('<failure message="x"/>')
ERROR_XML = _junit('<error message="x"/>')


@pytest.fixture
def js_repo(repo: Path) -> Path:
    (repo / "node_modules").mkdir()
    return repo


def fake_vitest(monkeypatch, parent_xml, commit_xml="", calls=None):
    """Simulated runner: writes fixture JUnit XML instead of running pnpm."""
    real = subprocess.run
    monkeypatch.setattr(cfr.shutil, "which", lambda name: "/fake/pnpm")

    def fake(cmd, *a, **kw):
        if cmd[0] != "pnpm":
            return real(cmd, *a, **kw)
        if calls is not None:
            calls.append(cmd)
        out = next(c for c in cmd if c.startswith("--outputFile=")).split("=", 1)[1]
        on_parent = (Path(kw["cwd"]) / "calc.py").read_text() == BROKEN
        xml = parent_xml if on_parent else commit_xml
        if xml:
            Path(out).write_text(xml)
        return subprocess.CompletedProcess(cmd, 0, "", "")

    monkeypatch.setattr(cfr.subprocess, "run", fake)


def commit_js(repo: Path) -> str:
    return commit_fix(repo, {"calc.py": FIXED, "tests/calc.test.ts": "// t\n"}, JS_TRAILER)


def test_vitest_failure_then_pass_is_ok(js_repo, capsys, monkeypatch):
    calls: list[list[str]] = []
    fake_vitest(monkeypatch, FAIL_XML, PASS_XML, calls)
    code, out = run(js_repo, commit_js(js_repo), capsys)
    assert code == 0
    assert " OK " in out
    assert calls[0][:5] == ["pnpm", "exec", "vitest", "run", "tests/calc.test.ts"]
    assert "-t" in calls[0] and "--reporter=junit" in calls[0]


def test_vitest_error_on_parent_is_wrong_failure(js_repo, capsys, monkeypatch):
    fake_vitest(monkeypatch, ERROR_XML, PASS_XML)
    code, out = run(js_repo, commit_js(js_repo), capsys)
    assert code == 2
    assert "WRONG_FAILURE" in out


def test_vitest_missing_report_is_wrong_failure(js_repo, capsys, monkeypatch):
    fake_vitest(monkeypatch, "", PASS_XML)
    code, out = run(js_repo, commit_js(js_repo), capsys)
    assert code == 2
    assert "WRONG_FAILURE" in out


def test_vitest_pass_on_parent_is_refused(js_repo, capsys, monkeypatch):
    fake_vitest(monkeypatch, PASS_XML, PASS_XML)
    code, out = run(js_repo, commit_js(js_repo), capsys)
    assert code == 2
    assert "PASSES_ON_PARENT" in out


def test_vitest_failing_at_commit_is_refused(js_repo, capsys, monkeypatch):
    fake_vitest(monkeypatch, FAIL_XML, FAIL_XML)
    code, out = run(js_repo, commit_js(js_repo), capsys)
    assert code == 2
    assert "FAILS_AT_COMMIT" in out


def test_missing_node_modules_is_explicit_unreplayed(repo, capsys, monkeypatch):
    fake_vitest(monkeypatch, FAIL_XML, PASS_XML)
    code, out = run(repo, commit_js(repo), capsys)
    assert code == 2
    assert "UNREPLAYED" in out
    assert "no node_modules" in out


def test_missing_pnpm_is_explicit_unreplayed(js_repo, capsys, monkeypatch):
    fake_vitest(monkeypatch, FAIL_XML, PASS_XML)
    monkeypatch.setattr(cfr.shutil, "which", lambda name: None)
    code, out = run(js_repo, commit_js(js_repo), capsys)
    assert code == 2
    assert "UNREPLAYED" in out
    assert "pnpm is not on PATH" in out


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


def fake_packages(monkeypatch, calls, xml_for=None):
    """Simulated runner that records ``(cwd in clone, file argument, linked node_modules)``."""
    real = subprocess.run
    monkeypatch.setattr(cfr.shutil, "which", lambda name: "/fake/pnpm")

    def fake(cmd, *a, **kw):
        if cmd[0] != "pnpm":
            return real(cmd, *a, **kw)
        cwd = Path(kw["cwd"])
        root = next(d for d in (cwd, *cwd.parents) if (d / "calc.py").exists())
        link = cwd / "node_modules"
        where = cwd.relative_to(root).as_posix()
        calls.append((where, cmd[4], str(link.readlink()) if link.is_symlink() else None))
        on_parent = (root / "calc.py").read_text() == BROKEN
        default = FAIL_XML if on_parent else PASS_XML
        xml = (xml_for or {}).get((where, on_parent), default)
        Path(next(c for c in cmd if c.startswith("--outputFile=")).split("=", 1)[1]).write_text(xml)
        return subprocess.CompletedProcess(cmd, 0, "", "")

    monkeypatch.setattr(cfr.subprocess, "run", fake)


def test_vitest_runs_in_the_package_directory_of_the_test(repo, capsys, monkeypatch):
    (repo / "web" / "node_modules").mkdir(parents=True)
    calls: list[tuple] = []
    fake_packages(monkeypatch, calls)
    files = {"calc.py": FIXED, "web/package.json": "{}\n", "web/src/a.test.ts": "// t\n"}
    base = commit_fix(repo, files, "Repro: web/src/a.test.ts::adds — fails at {base}")
    code, out = run(repo, base, capsys)
    assert " OK " in out
    assert code == 0
    link = str(repo / "web" / "node_modules")
    assert calls == [("web", "src/a.test.ts", link)] * 2


def test_vitest_uses_the_nearest_package_json(repo, capsys, monkeypatch):
    (repo / "node_modules").mkdir()
    (repo / "web" / "ui" / "node_modules").mkdir(parents=True)
    calls: list[tuple] = []
    fake_packages(monkeypatch, calls)
    files = {
        "calc.py": FIXED, "package.json": "{}\n", "web/package.json": "{}\n",
        "web/ui/package.json": "{}\n", "web/ui/a.test.ts": "// t\n",
    }
    base = commit_fix(repo, files, "Repro: web/ui/a.test.ts::adds — fails at {base}")
    _, out = run(repo, base, capsys)
    assert " OK " in out
    assert [c[:2] for c in calls] == [("web/ui", "a.test.ts")] * 2


def test_vitest_without_any_package_json_runs_at_the_root(js_repo, capsys, monkeypatch):
    calls: list[tuple] = []
    fake_packages(monkeypatch, calls)
    base = commit_js(js_repo)
    _, out = run(js_repo, base, capsys)
    assert " OK " in out
    assert calls == [(".", "tests/calc.test.ts", str(js_repo / "node_modules"))] * 2


def test_package_json_is_looked_up_at_the_judged_commit(repo, capsys, monkeypatch):
    (repo / "node_modules").mkdir()
    calls: list[tuple] = []
    fake_packages(monkeypatch, calls)
    files = {"calc.py": FIXED, "web/a.test.ts": "// t\n"}
    base = commit_fix(repo, files, "Repro: web/a.test.ts::adds — fails at {base}")
    commit_fix(repo, {"web/package.json": "{}\n"}, None, subject="chore: later package")
    _, out = run(repo, base, capsys)
    assert " OK " in out
    assert [c[:2] for c in calls] == [(".", "web/a.test.ts")] * 2


def test_missing_node_modules_of_the_package_directory_is_named(js_repo, capsys, monkeypatch):
    calls: list[tuple] = []
    fake_packages(monkeypatch, calls)
    files = {"calc.py": FIXED, "web/package.json": "{}\n", "web/a.test.ts": "// t\n"}
    base = commit_fix(js_repo, files, "Repro: web/a.test.ts::adds — fails at {base}")
    code, out = run(js_repo, base, capsys)
    assert code == 2
    assert f"UNREPLAYED cannot replay JS/TS ids with vitest: no node_modules in {js_repo / 'web'}\n" in out
    assert calls == []


def two_packages(repo: Path) -> str:
    for name in ("a", "b"):
        (repo / name / "node_modules").mkdir(parents=True)
    files = {
        "calc.py": FIXED, "a/package.json": "{}\n", "b/package.json": "{}\n",
        "a/x.test.ts": "// t\n", "b/y.test.ts": "// t\n",
    }
    trailers = "Repro: a/x.test.ts::adds — fails at {base}\nRepro: b/y.test.ts::adds — fails at {base}"
    return commit_fix(repo, files, trailers)


def test_ids_of_two_packages_run_each_in_its_own_directory(repo, capsys, monkeypatch):
    calls: list[tuple] = []
    fake_packages(monkeypatch, calls)
    base = two_packages(repo)
    _, out = run(repo, base, capsys)
    assert " OK 2 vitest id(s)" in out
    assert [c[:2] for c in calls] == [("a", "x.test.ts")] * 2 + [("b", "y.test.ts")] * 2
    assert [c[2] for c in calls] == [str(repo / "a" / "node_modules")] * 2 + [str(repo / "b" / "node_modules")] * 2


def test_second_package_that_does_not_reproduce_decides(repo, capsys, monkeypatch):
    fake_packages(monkeypatch, [], {("b", True): PASS_XML})
    base = two_packages(repo)
    code, out = run(repo, base, capsys)
    assert code == 2
    assert "PASSES_ON_PARENT" in out


def test_parent_without_the_package_directory_yields_a_verdict(repo, capsys, monkeypatch):
    (repo / "web" / "node_modules").mkdir(parents=True)
    calls: list[tuple] = []
    fake_packages(monkeypatch, calls, {("web", True): ERROR_XML})
    files = {"calc.py": FIXED, "web/package.json": "{}\n", "web/a.test.ts": "// t\n"}
    base = commit_fix(repo, files, "Repro: web/a.test.ts::adds — fails at {base}")
    code, out = run(repo, base, capsys)
    assert code == 2
    assert "WRONG_FAILURE" in out


# --- only the testcases the Repro id names count (R4-1) ---


def _case(name: str, outcome: str, classname: str) -> str:
    child = {"pass": "", "fail": "<failure/>", "error": "<error/>", "skip": "<skipped/>"}[outcome]
    return f'<testcase classname="{classname}" name="{name}">{child}</testcase>'


def _suite(label: str, cases: list, pattern: str, classname: str) -> str:
    """Render one suite, skipping the tests the ``-t`` pattern does not select."""
    body = "".join(
        _case(
            name.lstrip("!"),
            outcome if name.startswith("!") or re.search(pattern, name.replace(" > ", " ")) else "skip",
            classname,
        )
        for name, outcome in cases
    )
    return f'<testsuite name="{label}">{body}</testsuite>'


def fake_filtering(monkeypatch, parent, commit=None, classname=None, label="{}"):
    """Runner imitating vitest: substring file filter, unanchored ``-t`` regex.

    ``parent`` and ``commit`` map a file to ``[(joined name, outcome)]``. An entry
    named ``!title`` is a failed suite or file entry, listed whatever ``-t`` says.
    """
    real = subprocess.run
    monkeypatch.setattr(cfr.shutil, "which", lambda name: "/fake/pnpm")
    green = {
        f: [(n, "skip" if o == "skip" else "pass") for n, o in cases if not n.startswith("!")]
        or [("adds", "pass")]
        for f, cases in parent.items()
    }

    def fake(cmd, *a, **kw):
        if cmd[0] != "pnpm":
            return real(cmd, *a, **kw)
        pattern = cmd[cmd.index("-t") + 1] if "-t" in cmd else ""
        on_parent = (Path(kw["cwd"]) / "calc.py").read_text() == BROKEN
        files = parent if on_parent else commit or green
        suites = "".join(
            _suite(label.format(f), cases, pattern, classname or label.format(f))
            for f, cases in files.items()
            if cmd[4] in f
        )
        out = next(c for c in cmd if c.startswith("--outputFile=")).split("=", 1)[1]
        Path(out).write_text(f"<testsuites>{suites}</testsuites>")
        return subprocess.CompletedProcess(cmd, 0, "", "")

    monkeypatch.setattr(cfr.subprocess, "run", fake)


def judge_id(repo, capsys, test_id: str) -> str:
    """Commit a fix whose trailer is ``test_id`` and return the verdict word."""
    files = {"calc.py": FIXED, test_id.split("::")[0].removeprefix("./"): "// t\n"}
    base = commit_fix(repo, files, f"Repro: {test_id} — fails at {{base}}")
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
        ("a.test.ts::math", {"a.test.ts": [("math > adds", "fail"), ("other math", "pass")]}, "OK"),
        ("a.test.ts::math", {"a.test.ts": [("math > adds", "pass"), ("other math", "fail")]},
         "PASSES_ON_PARENT"),
        ("a.test.ts::math", {"a.test.ts": [("math > adds", "pass"), ("!adds", "fail")]}, "PASSES_ON_PARENT"),
        ("a.test.ts::add", {"a.test.ts": [("adds two", "fail")]}, "OK"),
        ("a.test.ts::adds", {"a.test.ts": [("adds", "skip"), ("adds two", "fail")]}, "WRONG_FAILURE"),
        ("a.test.ts::adds", {"a.test.ts": [("adds", "error")]}, "WRONG_FAILURE"),
        ("a.test.ts::adds", {"a.test.ts": [("adds", "fail"), ("adds two", "error")]}, "OK"),
        ("a.test.ts::adds", {"a.test.ts": [("!a.test.ts", "fail")]}, "OK"),
        ("./a.test.ts::adds", {"a.test.ts": [("adds", "fail")]}, "OK"),
    ],
)
def test_vitest_counts_only_what_the_id_names(js_repo, capsys, monkeypatch, test_id, files, verdict):
    fake_filtering(monkeypatch, files)
    assert judge_id(js_repo, capsys, test_id) == verdict


@pytest.mark.parametrize(
    "entries",
    [
        [("math > adds", "pass"), ("!math", "fail")],
        [("math > inner > adds", "pass"), ("!inner", "fail")],
        [("adds", "pass"), ("!a.test.ts", "fail")],
        [("adds", "pass"), ("!a.test.ts", "error")],
    ],
)
def test_vitest_failed_suite_or_file_entry_fails_at_commit(js_repo, capsys, monkeypatch, entries):
    fake_filtering(monkeypatch, {"a.test.ts": [("math > adds", "fail"), ("adds", "fail")]},
                   {"a.test.ts": entries})
    assert judge_id(js_repo, capsys, "a.test.ts::adds") == "FAILS_AT_COMMIT"


@pytest.mark.parametrize(
    "kwargs",
    [{"classname": "custom"}, {"label": "./{}"}, {"label": ".\\{}"}],
)
def test_vitest_file_is_recognised(js_repo, capsys, monkeypatch, kwargs):
    fake_filtering(monkeypatch, {"a.test.ts": [("adds", "fail")]}, **kwargs)
    assert judge_id(js_repo, capsys, "a.test.ts::adds") == "OK"


def test_vitest_classname_alone_identifies_the_file(tmp_path):
    report = tmp_path / "r.xml"
    report.write_text(f'<testsuites><testsuite name="x">{_case("t", "fail", "a.test.ts")}</testsuite></testsuites>')
    assert cfr._read_junit(report, "a.test.ts", "t") == (1, 0)


@pytest.mark.parametrize(
    "xml,expected",
    [
        ('<testsuite name="b.test.ts"><error/></testsuite>', (1, 0)),
        ('<testsuite name="b.test.ts"><testcase name="t"><error/></testcase></testsuite>', (1, 0)),
        ('<testsuite name="a.test.ts"><error/></testsuite>', (1, 1)),
        ("<error/>", (1, 1)),
    ],
)
def test_vitest_errors_outside_testcases_count_for_the_named_file(tmp_path, xml, expected):
    report = tmp_path / "r.xml"
    own = f'<testsuite name="a.test.ts">{_case("t", "fail", "a.test.ts")}</testsuite>'
    report.write_text(f"<testsuites>{own}{xml}</testsuites>")
    assert cfr._read_junit(report, "a.test.ts", "t") == expected


def test_vitest_report_without_the_named_file_is_a_setup_error(js_repo, capsys, monkeypatch, caplog):
    fake_filtering(monkeypatch, {"src/data.test.ts": [("adds", "fail")]})
    assert judge_id(js_repo, capsys, "a.test.ts::adds") == "WRONG_FAILURE"
    assert "holds no testcase of a.test.ts (testsuite names: ['src/data.test.ts'])" in caplog.text
