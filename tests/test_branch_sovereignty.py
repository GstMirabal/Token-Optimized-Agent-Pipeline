"""Behavior of `scripts/branch_sovereignty.py audit` on throwaway repositories.

Each repository lives under `tmp_path`. The script runs with `cwd` at that
repository and a `PATH` holding a temporary directory with only a symlink to
`git`, preceded where a case needs it by a directory holding only a fake `gh`.
The fake `gh` appends one line to a counter file per call.
"""

import shutil
import subprocess
import sys
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "branch_sovereignty.py"

REFUSAL_GH = "echo 'open config: operation not permitted' >&2\nexit 1"
PLAIN_FAIL_GH = "echo 'HTTP 503 upstream' >&2\nexit 1"
MIXED_GH = (
    'case " $* " in\n'
    '  *" refused "*) echo "open config: operation not permitted" >&2; exit 1;;\n'
    "esac\n"
    "echo 'HTTP 503 upstream' >&2\nexit 1"
)


def make_path(tmp_path: Path, gh_body: str | None = None) -> tuple[str, Path]:
    """Build the `PATH` value and the fake `gh` counter file path."""
    git_dir = tmp_path / "bin_git"
    git_dir.mkdir()
    (git_dir / "git").symlink_to(shutil.which("git"))
    counter = tmp_path / "gh_calls.txt"
    if gh_body is None:
        return str(git_dir), counter
    gh_dir = tmp_path / "bin_gh"
    gh_dir.mkdir()
    gh = gh_dir / "gh"
    gh.write_text(f'#!/bin/sh\necho call >> "{counter}"\n{gh_body}\n', encoding="utf-8")
    gh.chmod(0o755)
    return f"{gh_dir}:{git_dir}", counter


class Repo:
    """A repository under `tmp_path` and the environment its commands run in."""

    def __init__(self, tmp_path: Path, gh_body: str | None = None) -> None:
        self.path = tmp_path / "repo"
        self.path.mkdir()
        self.search_path, self.counter = make_path(tmp_path, gh_body)
        self.env = {"PATH": self.search_path, "HOME": str(tmp_path)}
        self.git("init", "-b", "main")
        self.git("config", "user.name", "Test")
        self.git("config", "user.email", "test@example.invalid")

    def git(self, *args: str) -> None:
        subprocess.run(["git", *args], cwd=self.path, env=self.env, check=True,
                       capture_output=True, text=True)

    def commit(self, name: str, text: str) -> None:
        (self.path / name).write_text(text, encoding="utf-8")
        self.git("add", "-A")
        self.git("commit", "-m", f"change {name}")

    def audit(self) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, str(SCRIPT), "audit"], cwd=self.path,
                              env=self.env, capture_output=True, text=True, check=False)

    def prune(self) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, str(SCRIPT), "prune"], cwd=self.path,
                              env=self.env, capture_output=True, text=True, check=False)

    def branches(self) -> list[str]:
        out = subprocess.run(["git", "branch", "--list", "--format=%(refname:short)"],
                             cwd=self.path, env=self.env, capture_output=True,
                             text=True, check=True).stdout
        return out.split()

    def calls(self) -> int:
        if not self.counter.exists():
            return 0
        return len(self.counter.read_text(encoding="utf-8").splitlines())


def feature_branch(repo: Repo, name: str = "feat") -> None:
    """Leave `repo` on `main` with `name` holding two commits main lacks."""
    repo.commit("base.txt", "base\n")
    repo.git("checkout", "-b", name)
    repo.commit("one.txt", "one\n")
    repo.commit("two.txt", "two\n")
    repo.git("checkout", "main")


def test_squash_merged_branch_is_integrated(tmp_path: Path) -> None:
    repo = Repo(tmp_path)
    feature_branch(repo)
    repo.git("merge", "--squash", "feat")
    repo.git("commit", "-m", "squash feat")
    result = repo.audit()
    assert result.returncode == 0, result.stderr
    assert "feat" in result.stdout and "work is in main" in result.stdout


def rename_branch(repo: Repo) -> None:
    repo.commit("old.txt", "payload\n")
    repo.git("checkout", "-b", "ren")
    repo.git("mv", "old.txt", "new.txt")
    repo.git("commit", "-m", "rename")
    repo.commit("extra.txt", "extra\n")
    repo.git("checkout", "main")


def test_rename_is_integrated_when_base_lacks_the_old_path(tmp_path: Path) -> None:
    repo = Repo(tmp_path)
    rename_branch(repo)
    repo.git("merge", "--squash", "ren")
    repo.git("commit", "-m", "squash ren")
    result = repo.audit()
    assert result.returncode == 0, result.stderr


def test_rename_is_not_integrated_when_base_keeps_the_old_path(tmp_path: Path) -> None:
    repo = Repo(tmp_path)
    rename_branch(repo)
    repo.git("checkout", "ren", "--", "new.txt", "extra.txt")
    repo.git("commit", "-m", "copy the renamed files, keep the old path")
    result = repo.audit()
    assert result.returncode == 2
    assert "ren" in result.stderr


def test_branch_contained_in_checked_out_sprint_branch_is_carried(tmp_path: Path) -> None:
    repo = Repo(tmp_path)
    feature_branch(repo)
    repo.git("checkout", "feat")
    repo.git("checkout", "-b", "ai-sprint/x")
    result = repo.audit()
    assert result.returncode == 0, result.stderr
    assert "feat" in result.stdout and "carried by ai-sprint/x" in result.stdout


def test_prune_keeps_a_carried_branch(tmp_path: Path) -> None:
    repo = Repo(tmp_path)
    feature_branch(repo)
    repo.git("checkout", "feat")
    repo.git("checkout", "-b", "ai-sprint/x")
    result = repo.prune()
    assert result.returncode == 0, result.stderr
    assert "feat" in repo.branches()


def test_equal_content_wins_over_carried(tmp_path: Path) -> None:
    repo = Repo(tmp_path)
    feature_branch(repo)
    repo.git("merge", "--squash", "feat")
    repo.git("commit", "-m", "squash feat")
    repo.git("checkout", "feat")
    repo.git("checkout", "-b", "ai-sprint/x")
    result = repo.audit()
    assert result.returncode == 0, result.stderr
    assert "feat — work is in main" in result.stdout
    assert "carried by" not in result.stdout
    pruned = repo.prune()
    assert pruned.returncode == 0, pruned.stderr
    assert "feat" not in repo.branches()


def test_branch_is_not_carried_under_a_scratch_branch(tmp_path: Path) -> None:
    repo = Repo(tmp_path)
    feature_branch(repo)
    repo.git("checkout", "feat")
    repo.git("checkout", "-b", "scratch")
    assert repo.audit().returncode == 2


def test_branch_is_not_carried_on_a_detached_head(tmp_path: Path) -> None:
    repo = Repo(tmp_path)
    feature_branch(repo)
    repo.git("checkout", "--detach", "feat")
    assert repo.audit().returncode == 2


def test_branch_with_own_content_and_no_gh_is_indeterminate(tmp_path: Path) -> None:
    repo = Repo(tmp_path)
    feature_branch(repo)
    assert shutil.which("gh", path=repo.search_path) is None
    result = repo.audit()
    assert result.returncode == 2
    assert "could NOT be determined" in result.stderr
    assert "usually transient" not in result.stderr


def test_refusal_is_not_retried_and_reports_no_transient_advice(tmp_path: Path) -> None:
    repo = Repo(tmp_path, REFUSAL_GH)
    feature_branch(repo)
    result = repo.audit()
    assert result.returncode == 2
    assert repo.calls() == 1
    assert "operation not permitted" in result.stderr
    assert "after 1 attempt(s)" in result.stderr
    assert "usually transient" not in result.stderr


def test_plain_gh_failure_is_retried_and_advises_a_rerun(tmp_path: Path) -> None:
    repo = Repo(tmp_path, PLAIN_FAIL_GH)
    feature_branch(repo)
    result = repo.audit()
    assert result.returncode == 2
    assert repo.calls() == 3
    assert "usually transient" in result.stderr


def test_mixed_refusal_and_plain_failure_advises_a_rerun(tmp_path: Path) -> None:
    repo = Repo(tmp_path, MIXED_GH)
    feature_branch(repo, "refused")
    repo.git("checkout", "-b", "flaky", "main")
    repo.commit("flaky.txt", "flaky\n")
    repo.git("checkout", "main")
    result = repo.audit()
    assert result.returncode == 2
    assert "operation not permitted" in result.stderr and "flaky" in result.stderr
    assert "usually transient" in result.stderr
    assert repo.calls() == 4


def merge_commit_integrated(repo: Repo) -> None:
    """Integrate `feat` into `main` with a merge commit, so its tip is an ancestor of `main`."""
    feature_branch(repo)
    repo.git("merge", "--no-ff", "-m", "merge feat", "feat")
    repo.git("merge-base", "--is-ancestor", "feat", "main")


def test_audit_classifies_a_merge_commit_integrated_branch_as_integrated(tmp_path: Path) -> None:
    repo = Repo(tmp_path)
    merge_commit_integrated(repo)
    result = repo.audit()
    assert result.returncode == 0, result.stderr
    assert "feat — work is in main" in result.stdout
    assert "carried by" not in result.stdout


def test_prune_deletes_a_merge_commit_integrated_branch(tmp_path: Path) -> None:
    repo = Repo(tmp_path)
    merge_commit_integrated(repo)
    result = repo.prune()
    assert result.returncode == 0, result.stderr
    assert "deleted feat" in result.stdout
    assert "feat" not in repo.branches()
    assert "main" in repo.branches()
