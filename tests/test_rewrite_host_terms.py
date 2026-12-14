"""Tests for scripts/rewrite_host_terms.py; every repository is a temporary one.

The tool tests use the real `git-filter-repo` named by `FILTER_REPO_BIN` and FAIL,
never skip, when it is missing (RV-396). `make verify` is replaced by a recorded
executable. The only name used anywhere is the invented `quillmark`.
"""

import hashlib
import json
import logging
import os
import stat
import subprocess
import sys
import tempfile
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import _mode
import rewrite_host_terms as rht

TERM = "quillmark"
SPRINT = "060"
SUBJECT = f"docs: translate commit citations after the history rewrite #{SPRINT}"
NOT_A_SHA = "0123456"

FAKE_MAKE = """#!{python}
import json, os, sys
log = os.environ["FAKE_MAKE_LOG"]
codes = os.environ.get("FAKE_MAKE_CODES", "").split(",")
seen = len(open(log).read().splitlines()) if os.path.exists(log) else 0
record = {{"args": sys.argv[1:], "dir": sys.argv[2], "git_is_dir": os.path.isdir(os.path.join(sys.argv[2], ".git")), "filter_bin": os.environ.get("FILTER_REPO_BIN")}}
with open(log, "a") as handle:
    handle.write(json.dumps(record) + "\\n")
sys.exit(int(codes[seen]) if seen < len(codes) and codes[seen] else 0)
"""

FAKE_FILTER_FAILS = """#!{python}
import json, os, stat, sys
args = sys.argv[1:]
path = args[args.index("--replace-text") + 1]
record = {{
    "args": args,
    "mode": stat.S_IMODE(os.stat(path).st_mode),
    "same": args[args.index("--replace-message") + 1] == path,
    "text": open(path).read(),
}}
open(os.environ["FAKE_FILTER_LOG"], "w").write(json.dumps(record))
sys.exit(1)
"""

FOREIGN_FILTER = """#!{python}
import os, sys
args = sys.argv[1:]
path = args[args.index("--replace-text") + 1]
with open(path, "a") as handle:
    handle.write("alpha==>omega\\n")
os.execv({real!r}, [{real!r}, *args])
"""


def write_script(path: Path, body: str) -> Path:
    path.write_text(body.format(python=sys.executable, real=os.environ.get("FILTER_REPO_BIN", "")))
    path.chmod(path.stat().st_mode | stat.S_IXUSR)
    return path


@pytest.fixture(autouse=True)
def sandboxed(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Isolate HOME, TMPDIR, the derived names and `make`; return the temp dir."""
    scratch = tmp_path / "scratch"
    scratch.mkdir()
    home = tmp_path / "home"
    home.mkdir()
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setattr(tempfile, "tempdir", str(scratch))
    monkeypatch.setattr(rht.cht, "derive_names", lambda *_a: ([TERM], 0, 0))
    make = write_script(tmp_path / "fake_make.py", FAKE_MAKE)
    monkeypatch.setattr(rht, "MAKE_COMMAND", [str(make)])
    monkeypatch.setenv("FAKE_MAKE_LOG", str(tmp_path / "make.log"))
    monkeypatch.delenv("FAKE_MAKE_CODES", raising=False)
    return scratch


def require_filter_repo() -> str:
    """Return `FILTER_REPO_BIN`, skipping in a host and failing in the nucleus.

    `is_nucleus()` is read at call time. The tool is nucleus-only (D-14), so a host
    skips; the nucleus never skips (RV-396).

    Returns:
        str: The path of the executable `git-filter-repo`.
    """
    if not _mode.is_nucleus():
        pytest.skip("nucleus-only tool (D-14): not run in a host")
    path = os.environ.get("FILTER_REPO_BIN", "")
    if not path or not os.access(path, os.X_OK):
        pytest.fail("FILTER_REPO_BIN must name an executable git-filter-repo (RV-396)")
    return path


@pytest.fixture
def filter_repo() -> str:
    """Return the real `git-filter-repo` path (see `require_filter_repo`)."""
    return require_filter_repo()


def test_filter_repo_fixture_skips_in_a_host(monkeypatch: pytest.MonkeyPatch) -> None:
    """In a host the real-tool fixture skips with the D-14 reason."""
    monkeypatch.setattr(_mode, "is_nucleus", lambda: False)
    monkeypatch.delenv("FILTER_REPO_BIN", raising=False)
    with pytest.raises(pytest.skip.Exception) as raised:
        require_filter_repo()
    assert str(raised.value) == "nucleus-only tool (D-14): not run in a host"


def test_filter_repo_fixture_fails_in_the_nucleus_without_the_binary(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """In the nucleus a missing binary fails the fixture; it never skips (RV-396)."""
    monkeypatch.setattr(_mode, "is_nucleus", lambda: True)
    monkeypatch.delenv("FILTER_REPO_BIN", raising=False)
    with pytest.raises(pytest.fail.Exception, match="RV-396"):
        require_filter_repo()


def git(repo: Path, *args: str) -> str:
    done = subprocess.run(
        ["git", "-C", str(repo), *args], capture_output=True, text=True, check=True
    )
    return done.stdout.strip()


def commit(repo: Path, message: str, files: dict[str, str]) -> str:
    for name, text in files.items():
        path = repo / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", message)
    return git(repo, "rev-parse", "HEAD")


class Source:
    """Source repository, its mirror, its backup bundle and the facts tests assert."""

    def __init__(self, tmp_path: Path, with_path: bool = False) -> None:
        work = tmp_path / "source"
        work.mkdir()
        git(work, "init", "-q", "-b", "main")
        git(work, "config", "user.name", "Test")
        git(work, "config", "user.email", "test@example.invalid")
        git(work, "config", "commit.gpgsign", "false")
        git(work, "config", "core.hooksPath", "/dev/null")
        self.c1 = commit(work, "chore: start", {"a.txt": "alpha\n"})
        git(work, "branch", "old-base")
        self.c2 = commit(
            work,
            f"feat: add {TERM} support",
            {
                "notes.txt": f"deployed by the {TERM.capitalize()} team\n",
                "CHANGELOG.md": f"# Changelog\n\n## [1.1.0]\n- {TERM} thing\n\n## [1.0.0]\n- first\n",
            },
        )
        self.c3 = commit(
            work,
            "docs: cite",
            {"refs.md": f"see {self.c2[:7]}\nfull {self.c2}\nnot a sha {NOT_A_SHA}\n"},
        )
        git(work, "tag", "-a", "v1.0", "-m", f"release of {TERM}")
        git(work, "branch", f"{TERM}-branch")
        git(work, "checkout", "-q", "-b", "feature-a")
        commit(work, "feat: more", {"b.txt": "beta\n"})
        git(work, "checkout", "-q", "main")
        if with_path:
            commit(work, "docs: guide", {f"docs/{TERM}_guide.md": "plain\n"})
        self.mirror = tmp_path / "mirror.git"
        subprocess.run(
            ["git", "clone", "-q", "--mirror", str(work), str(self.mirror)], check=True
        )
        self.backup = tmp_path / "backup.bundle"
        git(self.mirror, "bundle", "create", str(self.backup), "--all")
        self.bundle = tmp_path / "rewritten.bundle"

    def argv(self, binary: str, *extra: str) -> list[str]:
        return [
            "--repo", str(self.mirror), "--filter-repo", binary, "--sprint-id", SPRINT, *extra,
        ]

    def bundle_argv(self, binary: str) -> list[str]:
        return self.argv(
            binary, "--bundle-out", str(self.bundle), "--control-bundle", str(self.backup)
        )


def run_main(
    capsys: pytest.CaptureFixture[str], argv: list[str]
) -> tuple[int, str]:
    """Run `main`; return the exit code and all stdout, stderr and log text."""
    records: list[str] = []

    class Collect(logging.Handler):
        def emit(self, record: logging.LogRecord) -> None:
            records.append(record.getMessage())

    handler = Collect()
    rht.LOGGER.addHandler(handler)
    try:
        code = rht.main(argv)
    finally:
        rht.LOGGER.removeHandler(handler)
    captured = capsys.readouterr()
    return code, captured.out + captured.err + "\n".join(records)


def make_calls(tmp_path: Path) -> list[dict[str, object]]:
    log = tmp_path / "make.log"
    if not log.exists():
        return []
    return [json.loads(line) for line in log.read_text().splitlines()]


def test_run_make_verify_passes_the_filter_repo_binary(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.delenv("FILTER_REPO_BIN", raising=False)
    clone = tmp_path / "clone"
    clone.mkdir()
    binary = str(tmp_path / "bin" / "git-filter-repo")
    assert rht.run_make_verify(clone, binary) == 0
    calls = make_calls(tmp_path)
    assert [c["filter_bin"] for c in calls] == [binary]


def test_non_bare_repository_exits_2(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    work = tmp_path / "plain"
    work.mkdir()
    git(work, "init", "-q")
    code, text = run_main(capsys, ["--repo", str(work), "--sprint-id", SPRINT])
    assert code == 2
    assert "not a bare repository" in text


def test_no_derived_name_exits_3(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    source = Source(tmp_path)
    monkeypatch.setattr(rht.cht, "derive_names", lambda *_a: ([], 0, 0))
    code, text = run_main(capsys, source.argv("/nonexistent"))
    assert code == 3
    assert "not measurable" in text


def test_bundle_out_without_control_bundle_exits_2(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    source = Source(tmp_path)
    code, text = run_main(capsys, source.argv("/nonexistent", "--bundle-out", str(source.bundle)))
    assert code == 2
    assert "--bundle-out requires --control-bundle" in text


def test_absent_filter_repo_exits_2(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    source = Source(tmp_path)
    code, _ = run_main(capsys, source.argv(str(tmp_path / "missing-binary")))
    assert code == 2
    monkeypatch.setattr(rht.shutil, "which", lambda _name: None)
    code, text = run_main(capsys, ["--repo", str(source.mirror), "--sprint-id", SPRINT])
    assert code == 2
    assert "git-filter-repo not found" in text


def test_replacement_file_is_0600_and_deleted_after_a_failure(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
    sandboxed: Path,
) -> None:
    source = Source(tmp_path)
    fake = write_script(tmp_path / "fake_filter.py", FAKE_FILTER_FAILS)
    log = tmp_path / "filter.json"
    monkeypatch.setenv("FAKE_FILTER_LOG", str(log))
    code, text = run_main(capsys, source.argv(str(fake)))
    record = json.loads(log.read_text())
    assert code == 2
    assert "git-filter-repo failed with exit 1" in text
    assert record["mode"] == 0o600
    assert record["same"] is True
    assert record["args"][0] == "--force"
    assert record["text"] == (
        f"regex:(?i)(?<![A-Za-z0-9]){TERM}(?![A-Za-z0-9])==>host-1\n"
    )
    assert list(sandboxed.iterdir()) == []
    assert TERM not in text.casefold()


def test_replacement_lines_escape_and_number_names() -> None:
    lines = rht.replacement_lines(["alpha-one", "beta"])
    assert lines == [
        "regex:(?i)(?<![A-Za-z0-9])alpha\\-one(?![A-Za-z0-9])==>host-1",
        "regex:(?i)(?<![A-Za-z0-9])beta(?![A-Za-z0-9])==>host-2",
    ]


def test_apply_names_respects_token_boundaries_and_case() -> None:
    terms = rht.build_terms([TERM], frozenset())
    assert rht.apply_names("Quillmark and quillmark-x, xquillmarkx", terms.patterns) == (
        "host-1 and host-1-x, xquillmarkx"
    )


def test_translation_of_7_and_40_prefixes_ambiguous_and_non_sha() -> None:
    old1, new1 = "abc1234" + "0" * 33, "9999999" + "1" * 33
    old2, old3 = "abcdef0" + "a" * 33, "abcdef0" + "b" * 33
    kept = "5555555" + "2" * 33
    index = rht.CommitIndex(
        {old1: new1, old2: "7" * 40, old3: "8" * 40, kept: kept},
        {"abc1234": [old1], "abcdef0": [old2, old3], "5555555": [kept]},
    )
    text = f"{old1[:7]} {old1} {old1[:12]} {old2[:7]} {NOT_A_SHA} {kept[:7]} x{old1[:7]}"
    new, translated, ambiguous = rht.translate_text(text, index)
    assert new == (
        f"{new1[:7]} {new1} {new1[:12]} {old2[:7]} {NOT_A_SHA} {kept[:7]} x{old1[:7]}"
    )
    assert (translated, ambiguous) == (3, 1)


def checker(index: rht.CommitIndex | None = None) -> rht.DiffChecker:
    terms = rht.build_terms([TERM], frozenset())
    return rht.DiffChecker(terms.patterns, index or rht.CommitIndex({}, {}))


def feed(diff_checker: rht.DiffChecker, *lines: str) -> tuple[int, int]:
    for line in lines:
        diff_checker.feed(line)
    diff_checker.flush()
    return diff_checker.checked, diff_checker.violations


def test_diff_checker_accepts_replacements_and_translated_prefixes() -> None:
    old1, new1 = "abc1234" + "0" * 33, "9999999" + "1" * 33
    index = rht.CommitIndex({old1: new1}, {"abc1234": [old1]})
    result = feed(
        checker(index),
        "diff --git a/f b/f", "--- a/f", "+++ b/f", "@@ -1,2 +1,2 @@",
        f"-by {TERM} at {old1[:7]}", f"+by host-1 at {new1[:7]}",
        "-plain", "+plain",
    )
    assert result == (2, 0)


@pytest.mark.parametrize(
    "lines",
    [
        ["@@ -1 +1 @@", "-alpha", "+omega"],
        ["@@ -1 +1 @@", f"-{TERM}", "+host-2"],
        ["@@ -1 +1,2 @@", "-alpha", "+alpha", "+extra"],
        ["@@ -1 +1 @@", f"-see {'abc1234'}", "+see 9999999"],
        ["index 1..2 100644", "Binary files a/x and b/x differ"],
        ["new file mode 100644"],
    ],
)
def test_diff_checker_rejects_any_other_change(lines: list[str]) -> None:
    _, violations = feed(checker(), "diff --git a/f b/f", *lines)
    assert violations >= 1


def test_real_filter_repo_rewrites_and_leaves_the_scan_at_zero(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], filter_repo: str, sandboxed: Path
) -> None:
    source = Source(tmp_path)
    code, text = run_main(capsys, source.bundle_argv(filter_repo))
    assert code == 0, text
    assert TERM not in text.casefold()
    lines = text.splitlines()
    digest = hashlib.sha256(source.bundle.read_bytes()).hexdigest()
    assert f"bundle sha256: {digest}" in lines
    clone = tmp_path / "clone"
    subprocess.run(
        ["git", "clone", "-q", "--branch", "main", str(source.bundle), str(clone)], check=True
    )
    assert f"new main sha: {git(clone, 'rev-parse', 'HEAD')}" in lines
    assert git(clone, "log", "-1", "--format=%s") == SUBJECT
    new_c2 = git(clone, "log", "--format=%H", "--grep=support", "main")
    refs = (clone / "refs.md").read_text()
    assert refs == f"see {new_c2[:7]}\nfull {new_c2}\nnot a sha {NOT_A_SHA}\n"
    assert (clone / "notes.txt").read_text() == "deployed by the host-1 team\n"
    assert git(clone, "tag", "-l") == "v1.0"
    assert git(clone, "tag", "-l", "--format=%(contents)") == "release of host-1"
    assert f"--contains {source.c2}" in lines
    assert "old commits that held a term: 1" in lines
    assert "changelog versions changed: 1.1.0" in lines
    assert "rewritten branch: feature-a" in lines
    assert "hidden rewritten branches: 1" in lines
    assert not any("old-base" in line for line in lines)
    assert not any(line.startswith("rewritten branch:") and "host" in line for line in lines)
    hashes = frozenset({rht.cht.token_digest(TERM)})
    assert rht.cht.scan_history(source.mirror, "main", hashes)[0] == []
    assert rht.cht.scan_history(clone, "main", hashes)[0] == []
    calls = make_calls(tmp_path)
    assert [c["git_is_dir"] for c in calls] == [True, True]
    assert all(c["args"][0] == "-C" and c["args"][2] == "verify" for c in calls)
    assert calls[0]["dir"] != calls[1]["dir"]
    assert [c["filter_bin"] for c in calls] == [str(Path(filter_repo).resolve())] * 2
    assert list(sandboxed.iterdir()) == []


def test_each_named_branch_prints_one_line_and_hidden_ones_are_counted(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], filter_repo: str
) -> None:
    source = Source(tmp_path)
    code, text = run_main(capsys, source.argv(filter_repo))
    assert code == 0, text
    branch_lines = [line for line in text.splitlines() if line.startswith("rewritten branch:")]
    assert branch_lines == ["rewritten branch: feature-a"]
    assert text.splitlines().count("hidden rewritten branches: 1") == 1
    assert f"{TERM}-branch" not in text


def test_bundle_sha256_is_printed_and_only_after_the_control(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], filter_repo: str
) -> None:
    source = Source(tmp_path)
    code, text = run_main(capsys, source.bundle_argv(filter_repo))
    assert code == 0, text
    printed = [line for line in text.splitlines() if line.startswith("bundle sha256: ")]
    assert len(printed) == 1
    assert len(printed[0].split()[-1]) == 64
    assert "make verify (control clone): exit 0" in text


@pytest.mark.parametrize("codes", ["0,1", "1"])
def test_failed_make_verify_exits_2_and_writes_no_bundle(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
    filter_repo: str,
    codes: str,
) -> None:
    source = Source(tmp_path)
    monkeypatch.setenv("FAKE_MAKE_CODES", codes)
    code, text = run_main(capsys, source.bundle_argv(filter_repo))
    assert code == 2
    assert "make verify failed in the " + ("control" if codes == "0,1" else "rewritten") in text
    assert not source.bundle.exists()
    assert "bundle sha256" not in text


def test_a_change_other_than_the_replacement_exits_2(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], filter_repo: str
) -> None:
    source = Source(tmp_path)
    assert filter_repo == os.environ["FILTER_REPO_BIN"]
    wrapper = write_script(tmp_path / "foreign_filter.py", FOREIGN_FILTER)
    code, text = run_main(capsys, source.bundle_argv(str(wrapper)))
    assert code == 2
    assert "are not a host-<n> replacement or a translated SHA" in text
    assert not source.bundle.exists()


def test_a_remaining_name_in_a_path_fails_the_rescan(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], filter_repo: str
) -> None:
    source = Source(tmp_path, with_path=True)
    code, text = run_main(capsys, source.bundle_argv(filter_repo))
    assert code == 2
    assert "re-scan found 1 host term finding(s)" in text
    assert "<host-term>" in text
    assert TERM not in text.casefold()
    assert not source.bundle.exists()
    assert make_calls(tmp_path) == []
