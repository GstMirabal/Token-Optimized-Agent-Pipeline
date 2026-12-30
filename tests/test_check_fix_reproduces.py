"""Tests for scripts/check_fix_reproduces.py, built on throwaway git repositories."""

from __future__ import annotations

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
PASS_XML = '<testsuites><testsuite><testcase name="adds"/></testsuite></testsuites>'
FAIL_XML = '<testsuites><testsuite><testcase name="adds"><failure message="x"/></testcase></testsuite></testsuites>'
ERROR_XML = '<testsuites><testsuite><testcase name="adds"><error message="x"/></testcase></testsuite></testsuites>'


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


# --- Repro-repaired: a test( commit repairs the test of a fix( (G-04) ---

BROKEN_TEST = "def test_add():\n    assert False\n"
SKIPPED = "import pytest\n\n\n"


def commit_repair(repo: Path, files: dict[str, str], value: str, subject: str = "test(calc): repair") -> str:
    """Commit ``files`` with a ``Repro-repaired: <value>`` line; return the short sha."""
    commit_fix(repo, files, f"Repro-repaired: {value}", subject=subject)
    return short(repo)


def broken_fix(repo: Path, text: str = BROKEN_TEST) -> tuple[str, str]:
    """Commit a fix whose test fails at the commit; return ``(base, fix sha)``."""
    base = commit_fix(repo, {"calc.py": FIXED, "tests/test_calc.py": text}, TRAILER)
    return base, git(repo, "rev-parse", "HEAD")


def repaired_case(repo: Path, capsys, text: str, **kwargs) -> tuple[int, str, str]:
    """Broken fix followed by one repair with ``text``; return ``(code, out, repair)``."""
    base, fix = broken_fix(repo)
    repair = commit_repair(repo, {"tests/test_calc.py": text}, fix[:8], **kwargs)
    code, out = run(repo, base, capsys)
    return code, out, repair


def test_repaired_test_that_reproduces_is_repaired(repo, capsys):
    base, fix = broken_fix(repo)
    repair = commit_repair(repo, {"tests/test_calc.py": RED_TEST}, fix[:7])
    code, out = run(repo, base, capsys)
    assert out.splitlines() == [
        (f"{fix[:7]} REPAIRED 1 test id(s) from repair {repair} "
         "fail on the parent and pass at the commit"),
        "1 fix( commits in range, 0 violation(s)",
    ]
    assert code == 0


@pytest.mark.parametrize("subject", ["test: repair", "test(calc)!: repair", "test(calc): repair"])
def test_both_test_subject_forms_and_a_full_sha_are_read(repo, capsys, subject):
    base, fix = broken_fix(repo)
    commit_repair(repo, {"tests/test_calc.py": RED_TEST}, fix.upper(), subject=subject)
    code, out = run(repo, base, capsys)
    assert " REPAIRED " in out
    assert code == 0


def assert_refused(code: int, out: str, repair: str, got: str) -> None:
    assert code == 2, out
    assert " REPAIRED " not in out
    assert " FAILS_AT_COMMIT pytest exited 1 at the commit, expected 0; repair of " in out
    assert f"by {repair} was tried and got {got}: tests/test_calc.py::test_add: " in out
    assert "1 fix( commits in range, 1 violation(s)" in out


def test_repair_passing_on_parent_keeps_the_original_verdict(repo, capsys):
    code, out, repair = repaired_case(repo, capsys, GREEN_TEST)
    assert_refused(code, out, repair, "PASSES_ON_PARENT")


def test_repair_erroring_at_setup_on_parent_is_refused(repo, capsys):
    code, out, repair = repaired_case(repo, capsys, SETUP_ERROR_TEST)
    assert_refused(code, out, repair, "WRONG_FAILURE")


def test_repair_failing_at_the_fix_is_refused(repo, capsys):
    code, out, repair = repaired_case(repo, capsys, "def test_add():\n    assert 0 == 1\n")
    assert_refused(code, out, repair, "FAILS_AT_COMMIT")


SKIP_WHEN = (
    "import pytest\n\n\ndef test_add():\n    from calc import add\n"
    "    if add(2, 3) {op} 5:\n        pytest.skip('later')\n    assert add(2, 3) == 5\n"
)


def test_repair_skipped_at_the_fix_is_refused(repo, capsys):
    code, out, repair = repaired_case(repo, capsys, SKIP_WHEN.format(op="=="))
    assert_refused(code, out, repair, "FAILS_AT_COMMIT")
    assert "did not run" in out


def test_repair_skipped_on_parent_is_refused(repo, capsys):
    code, out, repair = repaired_case(repo, capsys, SKIP_WHEN.format(op="!="))
    assert_refused(code, out, repair, "PASSES_ON_PARENT")


def test_repair_that_ends_the_process_at_the_fix_is_refused(repo, capsys):
    text = (
        "import os\n\n\ndef test_add():\n    from calc import add\n"
        "    if add(2, 3) == 5:\n        os._exit(0)\n    assert False\n"
    )
    code, out, repair = repaired_case(repo, capsys, text)
    assert_refused(code, out, repair, "FAILS_AT_COMMIT")


def test_a_reproducing_case_skipped_at_the_fix_beside_a_passing_one_is_refused(repo, capsys):
    text = (
        "import pytest\n\nfrom calc import add\n\n\n"
        "@pytest.mark.parametrize('n', [1, 2])\ndef test_add(n):\n"
        "    if n == 1 and add(2, 3) == 5:\n        pytest.skip('later')\n"
        "    assert n == 2 or add(2, 3) == 5\n"
    )
    code, out, repair = repaired_case(repo, capsys, text)
    assert_refused(code, out, repair, "FAILS_AT_COMMIT")


def test_repair_lacking_the_named_file_is_refused_without_abort(repo, capsys):
    base, fix = broken_fix(repo)
    (repo / "tests" / "test_calc.py").unlink()
    repair = commit_repair(repo, {"notes.md": "gone\n"}, fix[:8])
    code, out = run(repo, base, capsys)
    assert_refused(code, out, repair, "UNREPLAYED")
    assert f"tests/test_calc.py does not exist at {repair}" in out


def test_two_ids_where_one_still_does_not_reproduce_are_refused(repo, capsys):
    trailers = TRAILER + "\nRepro: tests/test_calc.py::test_other — fails at {base}"
    both_broken = BROKEN_TEST + "\n\ndef test_other():\n    assert False\n"
    base = commit_fix(repo, {"calc.py": FIXED, "tests/test_calc.py": both_broken}, trailers)
    fix = git(repo, "rev-parse", "HEAD")
    one_green = RED_TEST + "\n\ndef test_other():\n    assert True\n"
    commit_repair(repo, {"tests/test_calc.py": one_green}, fix[:8])
    code, out = run(repo, base, capsys)
    assert code == 2
    assert " REPAIRED " not in out
    assert "was tried and got PASSES_ON_PARENT: tests/test_calc.py::test_other: " in out


def test_repair_outside_the_range_is_not_read(repo, capsys):
    base, fix = broken_fix(repo)
    head = git(repo, "rev-parse", "HEAD")
    commit_repair(repo, {"tests/test_calc.py": RED_TEST}, fix[:8])
    code = cfr.main(["--range", f"{base}..{head}", "--repo", str(repo)])
    out = capsys.readouterr().out
    assert code == 2
    assert "REPAIRED" not in out and "IGNORED" not in out and "tried" not in out


def test_repair_on_a_branch_without_the_fix_is_ignored(repo, capsys):
    main_branch = git(repo, "branch", "--show-current")
    base, fix = broken_fix(repo)
    git(repo, "checkout", "-q", "-b", "side", base)
    repair = commit_repair(repo, {"tests/test_calc.py": RED_TEST}, fix[:8])
    git(repo, "checkout", "-q", main_branch)
    git(repo, "merge", "-q", "--no-commit", "-s", "ours", "side")
    git(repo, "commit", "-qm", "chore: merge")
    code, out = run(repo, base, capsys)
    assert code == 2
    assert f"IGNORED Repro-repaired in {repair}: fix( {fix[:7]} is not an ancestor" in out
    assert "REPAIRED" not in out and "tried" not in out


@pytest.mark.parametrize(
    "subject", ["docs(calc): repair", "fix: repair", "tests: repair", "chore: test: repair"]
)
def test_trailer_in_a_commit_of_another_type_is_ignored(repo, capsys, subject):
    base, fix = broken_fix(repo)
    repair = commit_repair(repo, {"notes.md": "x\n"}, fix[:8], subject=subject)
    code, out = run(repo, base, capsys)
    assert code == 2
    assert f"IGNORED Repro-repaired in {repair}: the commit subject is not test( or test:" in out
    assert "REPAIRED" not in out


@pytest.mark.parametrize(
    "value, reason",
    [
        ("0123abc", "0123abc names 0 judged fix( commits"),
        ("abc12", "'abc12' is not a 7-40 hex sha"),
        ("HEAD~1", "'HEAD~1' is not a 7-40 hex sha"),
        ("", "'' is not a 7-40 hex sha"),
    ],
)
def test_unresolvable_value_is_ignored_and_does_not_change_the_exit(repo, capsys, value, reason):
    base = commit_fix(repo, {"calc.py": FIXED, "tests/test_calc.py": RED_TEST}, TRAILER)
    commit_repair(repo, {"notes.md": "x\n"}, value)
    code, out = run(repo, base, capsys)
    assert code == 0
    assert f"IGNORED Repro-repaired in {short(repo)}: {reason}" in out


def test_ambiguous_sha_is_ignored(repo):
    fixes = ["abcdef1" + "0" * 33, "abcdef1" + "1" * 33]
    fix, reason = cfr._resolve_repair(repo, "HEAD", "test: x", "abcdef1", fixes)
    assert fix == ""
    assert "names 2 judged fix( commits" in reason


def test_sha_of_a_fix_that_was_not_judged_is_ignored(repo, capsys):
    base = commit_fix(repo, {"README.md": "a\n"}, None)
    skipped = git(repo, "rev-parse", "HEAD")
    commit_repair(repo, {"notes.md": "x\n"}, skipped[:8])
    code, out = run(repo, base, capsys)
    assert code == 0
    assert "names 0 judged fix( commits" in out


@pytest.mark.parametrize(
    "fix_files, trailer, verdict",
    [
        ({"tests/test_calc.py": RED_TEST}, TRAILER, "OK"),
        ({}, "Repro: manual -- SPRINT_LOG section 3", "MANUAL"),
        ({}, None, "MISSING_TRAILER"),
        ({"tests/test_calc.py": RED_TEST}, "Repro: tests/x.rb::a — fails at {base}", "UNREPLAYED"),
    ],
)
def test_a_verdict_that_is_not_repairable_is_never_changed(repo, capsys, fix_files, trailer, verdict):
    base = commit_fix(repo, {"calc.py": FIXED, **fix_files}, trailer)
    fix = git(repo, "rev-parse", "HEAD")
    repair = commit_repair(repo, {"tests/test_calc.py": RED_TEST + "\n"}, fix[:8])
    _, out = run(repo, base, capsys)
    assert f"{fix[:7]} {verdict} " in out
    assert f"IGNORED Repro-repaired in {repair}: verdict {verdict} of {fix[:7]} is not repairable" in out
    assert "tried" not in out and " REPAIRED " not in out


@pytest.mark.parametrize("first, last, code", [(GREEN_TEST, RED_TEST, 0), (RED_TEST, GREEN_TEST, 2)])
def test_of_two_repairs_the_last_is_used_alone(repo, capsys, first, last, code):
    base, fix = broken_fix(repo)
    early = commit_repair(repo, {"tests/test_calc.py": first}, fix[:8])
    late = commit_repair(repo, {"tests/test_calc.py": last}, fix[:8])
    got, out = run(repo, base, capsys)
    assert got == code
    assert (" REPAIRED " in out) is (code == 0)
    assert f"IGNORED Repro-repaired in {early}: superseded by the later repair {late}" in out
    assert late in out.splitlines()[0]


def test_the_same_line_twice_in_one_commit_is_not_superseding_itself(repo, capsys):
    base, fix = broken_fix(repo)
    value = f"{fix[:8]}\nRepro-repaired: {fix[:8]}"
    commit_repair(repo, {"tests/test_calc.py": RED_TEST}, value)
    code, out = run(repo, base, capsys)
    assert code == 0
    assert "IGNORED" not in out


def test_source_text_of_a_repaired_fix_inspects_the_repaired_file(repo, capsys):
    text = _py_test(PATTERN_BODIES["open("])
    code, out, _ = repaired_case(repo, capsys, text)
    assert code == 0
    assert "tests/test_calc.py::test_add: open(" in out
    assert "whole file" not in out


def test_source_text_of_a_refused_repair_inspects_the_original_file(repo, capsys):
    code, out, _ = repaired_case(repo, capsys, GREEN_TEST + "    open\n    # open(\n")
    assert code == 2
    assert "SOURCE_TEXT" not in out


def repaired_js(repo: Path, capsys, monkeypatch, parent_xml: str, commit_xml: str) -> tuple[int, str]:
    """A JS fix that fails at the commit, then a repair; the stub answers by test text."""
    real = subprocess.run
    monkeypatch.setattr(cfr.shutil, "which", lambda name: "/fake/pnpm")

    def fake(cmd, *a, **kw):
        if cmd[0] != "pnpm":
            return real(cmd, *a, **kw)
        cwd = Path(kw["cwd"])
        xml = FAIL_XML
        if (cwd / "tests/calc.test.ts").read_text() == "// repaired\n":
            xml = parent_xml if (cwd / "calc.py").read_text() == BROKEN else commit_xml
        Path(next(c for c in cmd if c.startswith("--outputFile=")).split("=", 1)[1]).write_text(xml)
        return subprocess.CompletedProcess(cmd, 0, "", "")

    monkeypatch.setattr(cfr.subprocess, "run", fake)
    base = commit_js(repo)
    fix = git(repo, "rev-parse", "HEAD")
    commit_repair(repo, {"tests/calc.test.ts": "// repaired\n"}, fix[:8])
    return run(repo, base, capsys)


def test_vitest_repair_that_reproduces_is_repaired(js_repo, capsys, monkeypatch):
    code, out = repaired_js(js_repo, capsys, monkeypatch, FAIL_XML, PASS_XML)
    assert " REPAIRED " in out
    assert code == 0


SKIPPED_BESIDE_PASS = (
    '<testsuites><testsuite><testcase name="adds"><skipped/></testcase>'
    '<testcase name="other"/></testsuite></testsuites>'
)


@pytest.mark.parametrize(
    "parent_xml, commit_xml, got",
    [
        (FAIL_XML, SKIPPED_BESIDE_PASS, "FAILS_AT_COMMIT"),
        (PASS_XML, PASS_XML, "PASSES_ON_PARENT"),
        (ERROR_XML, PASS_XML, "WRONG_FAILURE"),
        (FAIL_XML, FAIL_XML, "FAILS_AT_COMMIT"),
    ],
)
def test_vitest_repair_that_does_not_reproduce_is_refused(
    js_repo, capsys, monkeypatch, parent_xml, commit_xml, got
):
    code, out = repaired_js(js_repo, capsys, monkeypatch, parent_xml, commit_xml)
    assert code == 2
    assert " REPAIRED " not in out
    assert f"was tried and got {got}: " in out


def test_mixed_pytest_and_vitest_ids_need_both_to_be_ok(js_repo, capsys, monkeypatch):
    fake_vitest(monkeypatch, PASS_XML, PASS_XML)
    trailers = TRAILER + "\n" + JS_TRAILER
    files = {"calc.py": FIXED, "tests/test_calc.py": BROKEN_TEST, "tests/calc.test.ts": "// t\n"}
    base = commit_fix(js_repo, files, trailers)
    fix = git(js_repo, "rev-parse", "HEAD")
    commit_repair(js_repo, {"tests/test_calc.py": RED_TEST}, fix[:8])
    code, out = run(js_repo, base, capsys)
    assert code == 2
    assert " REPAIRED " not in out
    assert "was tried and got PASSES_ON_PARENT: tests/calc.test.ts::adds: " in out


def test_repair_is_recognised_when_pytest_roots_above_the_clone(repo, capsys, monkeypatch, tmp_path_factory):
    """The clone directory name must not be part of a testcase identity."""
    above = tmp_path_factory.mktemp("above")
    (above / "pytest.ini").write_text("[pytest]\n")
    monkeypatch.setenv("TMPDIR", str(above))
    monkeypatch.setattr(cfr.tempfile, "tempdir", None)
    code, out, _ = repaired_case(repo, capsys, RED_TEST)
    assert " REPAIRED " in out
    assert code == 0
