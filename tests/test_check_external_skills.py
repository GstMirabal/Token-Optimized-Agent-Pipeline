"""`scripts/check_external_skills.py` against throwaway git repositories.

Each test copies the script into its own repository under `tmp_path`, so the
script resolves that repository as the framework root and the real tree is never
mutated. The one test that reads the real tree only runs the check on it.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = "scripts/check_external_skills.py"
THIRD = "skills/alpha-3rd"
OWN = "skills/mine"


def clean_env() -> dict[str, str]:
    """The environment without inherited git variables."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env["GIT_CONFIG_GLOBAL"] = os.devnull
    env["GIT_CONFIG_NOSYSTEM"] = "1"
    return env


def git(repo: Path, *args: str) -> str:
    """Run git in a throwaway repository and return its output."""
    done = subprocess.run(
        ["git", "-C", str(repo), *args],
        env=clean_env(), capture_output=True, text=True, check=True,
    )
    return done.stdout.strip()


def write(repo: Path, relative: str, text: str) -> None:
    """Create or replace a file, with its parents."""
    target = repo / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding="utf-8")


def record(directory: str, tree: str) -> dict[str, object]:
    """A well-formed external record."""
    return {
        "directory": directory,
        "upstream": "https://example.invalid/author/repo",
        "upstream_path": "skills/alpha",
        "upstream_commit": "a" * 40,
        "tree": tree,
        "modified_copy": False,
    }


def read_json(repo: Path) -> dict:
    """The register of a throwaway repository."""
    return json.loads((repo / "config/external_skills.json").read_text("utf-8"))


def save_json(repo: Path, data: object) -> None:
    """Replace the register of a throwaway repository."""
    write(repo, "config/external_skills.json", json.dumps(data))


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    """A consistent repository: one external skill and one own skill."""
    base = tmp_path / "framework"
    base.mkdir()
    git(base, "init", "-q")
    (base / "scripts").mkdir()
    for name in (SCRIPT, "scripts/_root.py"):
        shutil.copy(ROOT / name, base / name)
    write(base, ".gitignore", "__pycache__/\n*.log\n")
    write(base, f"{THIRD}/SKILL.md", "external\n")
    write(base, f"{THIRD}/lib/tool.py", "print(1)\n")
    write(base, f"{OWN}/SKILL.md", "own\n")
    git(base, "add", "-A")
    tree = git(base, "write-tree", f"--prefix={THIRD}/")
    save_json(base, {"_doc": "d", "external": [record(THIRD, tree)], "own": [OWN]})
    git(base, "add", "-A")
    return base


def run(repo: Path, **env: str) -> subprocess.CompletedProcess[str]:
    """Run the repository's copy of the check from an unrelated directory."""
    return subprocess.run(
        [sys.executable, "-B", str(repo / SCRIPT)],
        cwd=repo.parent, env={**clean_env(), **env},
        capture_output=True, text=True, check=False,
    )


def assert_fails(repo: Path, *reasons: str) -> None:
    """Exit 2, every reason printed, no traceback."""
    result = run(repo)
    assert result.returncode == 2, result.stdout + result.stderr
    for reason in reasons:
        assert reason in result.stderr
    assert "Traceback" not in result.stderr
    assert "could not run" not in result.stderr


def test_consistent_tree_passes_and_stays_unchanged(repo: Path) -> None:
    before = git(repo, "status", "--porcelain")
    result = run(repo)
    assert result.returncode == 0, result.stderr
    assert git(repo, "status", "--porcelain") == before


def test_ignored_file_is_not_examined(repo: Path) -> None:
    write(repo, f"{THIRD}/run.log", "noise\n")
    assert run(repo).returncode == 0


def test_own_content_is_not_hashed(repo: Path) -> None:
    write(repo, f"{OWN}/SKILL.md", "changed\n")
    assert run(repo).returncode == 0


def test_untracked_unregistered_directory(repo: Path) -> None:
    write(repo, "skills/new/SKILL.md", "x\n")
    assert_fails(repo, "skills/new: neither recorded in 'external' nor listed in 'own'")


def test_index_only_unregistered_directory(repo: Path) -> None:
    write(repo, "skills/ghost/SKILL.md", "x\n")
    git(repo, "add", "-A")
    shutil.rmtree(repo / "skills/ghost")
    assert_fails(repo, "skills/ghost: neither recorded")


def test_tracked_dangling_symlink_is_a_directory_entry(repo: Path) -> None:
    (repo / "skills/link").symlink_to("../nowhere")
    git(repo, "add", "-A")
    assert_fails(repo, "skills/link: neither recorded")


def test_third_party_suffix_listed_as_own_still_needs_record(repo: Path) -> None:
    write(repo, "skills/beta-3rd/SKILL.md", "x\n")
    data = read_json(repo)
    data["own"].append("skills/beta-3rd")
    save_json(repo, data)
    assert_fails(repo, "skills/beta-3rd: a -3rd directory without an 'external' record")


def test_record_without_directory(repo: Path) -> None:
    data = read_json(repo)
    data["external"].append(record("skills/gone-3rd", "b" * 40))
    save_json(repo, data)
    assert_fails(repo, "skills/gone-3rd: has an 'external' record but no directory")


def test_own_entry_without_directory(repo: Path) -> None:
    data = read_json(repo)
    data["own"].append("skills/gone")
    save_json(repo, data)
    assert_fails(repo, "skills/gone: listed in 'own' but no directory")


def test_directory_in_both_lists(repo: Path) -> None:
    data = read_json(repo)
    data["own"].append(THIRD)
    save_json(repo, data)
    assert_fails(repo, f"{THIRD}: listed in both 'external' and 'own'")


def test_directory_listed_twice(repo: Path) -> None:
    data = read_json(repo)
    data["own"].append(OWN)
    data["external"].append(data["external"][0])
    save_json(repo, data)
    assert_fails(
        repo, f"{OWN}: listed twice in 'own'", f"{THIRD}: listed twice in 'external'"
    )


def test_staged_change_differs_from_record(repo: Path) -> None:
    write(repo, f"{THIRD}/SKILL.md", "tampered\n")
    git(repo, "add", "-A")
    assert_fails(repo, f"{THIRD}: tree id differs")


def test_unstaged_change(repo: Path) -> None:
    write(repo, f"{THIRD}/SKILL.md", "tampered\n")
    assert_fails(repo, f"{THIRD}: unstaged change in {THIRD}/SKILL.md")


def test_untracked_file_in_external(repo: Path) -> None:
    write(repo, f"{THIRD}/extra.py", "x\n")
    assert_fails(repo, f"{THIRD}: untracked file {THIRD}/extra.py")


@pytest.mark.parametrize(
    ("option", "flag"), [("--assume-unchanged", "'h'"), ("--skip-worktree", "'S'")]
)
def test_index_flag_cannot_hide_a_change(repo: Path, option: str, flag: str) -> None:
    git(repo, "update-index", option, f"{THIRD}/SKILL.md")
    write(repo, f"{THIRD}/SKILL.md", "tampered\n")
    assert_fails(repo, f"{THIRD}: index flag {flag}")


def test_external_directory_absent_from_index(repo: Path) -> None:
    git(repo, "rm", "-q", "-r", "--cached", THIRD)
    assert_fails(repo, f"{THIRD}: no file of it is in the git index")


def test_all_problems_reported_in_one_run(repo: Path) -> None:
    write(repo, f"{THIRD}/SKILL.md", "tampered\n")
    write(repo, "skills/new/SKILL.md", "x\n")
    assert_fails(repo, "skills/new: neither recorded", f"{THIRD}: unstaged change")


def test_missing_register(repo: Path) -> None:
    (repo / "config/external_skills.json").unlink()
    assert_fails(repo, "missing or not a regular file")


@pytest.mark.parametrize(
    ("text", "reason"),
    [
        ("{", "invalid JSON"),
        ('{"external": [], "external": [], "own": []}', "duplicate key 'external'"),
        ("[]", "the top level is not an object"),
        ('{"own": []}', "'external' is missing or not a list"),
        ('{"external": [], "own": {}}', "'own' is missing or not a list"),
        ('{"external": [1], "own": []}', "external[0] is not an object"),
        ('{"external": [], "own": [], "x": 1}', "unknown top-level key 'x'"),
        ('{"external": [], "own": ["skills/a/b"]}', "is not of the form skills/<name>"),
        ('{"external": [], "own": ["skills/.."]}', "is not of the form skills/<name>"),
    ],
)
def test_invalid_register(repo: Path, text: str, reason: str) -> None:
    write(repo, "config/external_skills.json", text)
    assert_fails(repo, reason)


@pytest.mark.parametrize(
    ("key", "value", "reason"),
    [
        ("tree", "A" * 40, "field 'tree' is not 40 lowercase hex"),
        ("tree", "abc", "field 'tree' is not 40 lowercase hex"),
        ("upstream_commit", 7, "field 'upstream_commit' is not 40 lowercase hex"),
        ("upstream", "", "field 'upstream' is not a non-empty string"),
        ("upstream_path", None, "field 'upstream_path' is not a non-empty string"),
        ("modified_copy", "no", "field 'modified_copy' is not a boolean"),
        ("directory", "alpha", "directory is not of the form skills/<name>"),
        ("surprise", 1, "unknown field 'surprise'"),
    ],
)
def test_wrong_record_field(repo: Path, key: str, value: object, reason: str) -> None:
    data = read_json(repo)
    data["external"][0][key] = value
    save_json(repo, data)
    assert_fails(repo, reason)


def test_missing_record_field(repo: Path) -> None:
    data = read_json(repo)
    del data["external"][0]["tree"]
    save_json(repo, data)
    assert_fails(repo, "missing field 'tree'")


def test_git_command_failure(repo: Path) -> None:
    (repo / ".git/index").write_bytes(b"not an index")
    assert_fails(repo, "git ls-files failed")


def test_git_absent(repo: Path, tmp_path: Path) -> None:
    result = run(repo, PATH=str(tmp_path / "empty"))
    assert result.returncode == 2
    assert "cannot run git" in result.stderr


def test_parent_repository_is_refused(repo: Path) -> None:
    shutil.rmtree(repo / ".git")
    git(repo.parent, "init", "-q")
    assert_fails(repo, "not the framework root")


def test_unexpected_error_blocks_without_traceback(repo: Path) -> None:
    shutil.rmtree(repo / "skills")
    result = run(repo)
    assert result.returncode == 2
    assert "the check could not run: FileNotFoundError" in result.stderr
    assert "Traceback" not in result.stderr


def test_inherited_git_variables_are_ignored(repo: Path, tmp_path: Path) -> None:
    write(repo, f"{THIRD}/SKILL.md", "tampered\n")
    git(repo, "add", "-A")
    other = tmp_path / "other-index"
    result = run(repo, GIT_INDEX_FILE=str(other), GIT_DIR=str(tmp_path / "no.git"))
    assert result.returncode == 2
    assert f"{THIRD}: tree id differs" in result.stderr


def test_real_register_is_consistent() -> None:
    result = subprocess.run(
        [sys.executable, "-B", str(ROOT / SCRIPT)],
        cwd=ROOT, env=clean_env(), capture_output=True, text=True, check=False,
    )
    assert result.returncode == 0, result.stderr
