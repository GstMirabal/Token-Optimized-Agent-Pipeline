"""Guard the quality-venv role boundary (Sprint 060 S-22, KI-060-23).

Claim, bounded by `fail_closed_claims`: no versioned file outside the
exception list contains the literal `venv_quality`. This is a subset check
on that single literal only. It does not prove that no other interpreter
path is misused, and it does not read `.claude/settings.json` (not
versioned). The `denyWrite` case lives in
`tests/test_install_nucleus_sandbox.py`.
"""

from __future__ import annotations

import subprocess
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
LITERAL = b"venv_quality"
EXCEPTION_PREFIXES = ("docs/",)
EXCEPTION_FILES = frozenset({"rules/project_topology.md", "tests/test_venv_roles.py"})


def is_exception(rel: str) -> bool:
    """Return True when a repo-relative path may name the literal.

    Args:
        rel: POSIX path relative to the repository root.

    Returns:
        True for `docs/` records and the two named files.
    """
    return rel in EXCEPTION_FILES or rel.startswith(EXCEPTION_PREFIXES)


def tracked_files(root: Path) -> list[str]:
    """List versioned paths with `git ls-files`; raise when git fails.

    Args:
        root: Repository root.

    Returns:
        Repo-relative POSIX paths.
    """
    result = subprocess.run(
        ["git", "-C", str(root), "ls-files", "-z"],
        capture_output=True,
        check=True,
    )
    raw = result.stdout.decode("utf-8", errors="replace")
    return [item for item in raw.split("\0") if item]


def find_offenders(root: Path, rels: list[str]) -> list[str]:
    """Return non-exception files under `root` containing the literal.

    Symlinks are skipped so reads never leave the repository.

    Args:
        root: Directory the relative paths resolve against.
        rels: Repo-relative POSIX paths to scan.

    Returns:
        Sorted offending paths.
    """
    offenders: list[str] = []
    for rel in rels:
        path = root / rel
        if is_exception(rel) or path.is_symlink() or not path.is_file():
            continue
        if LITERAL in path.read_bytes():
            offenders.append(rel)
    return sorted(offenders)


def test_literal_absent_from_versioned_files() -> None:
    """Fail when `git ls-files` fails or an offender exists."""
    rels = tracked_files(REPO)
    assert rels, "git ls-files returned no files"
    assert find_offenders(REPO, rels) == []


def test_detects_literal_in_hook_copy_not_in_exception(tmp_path: Path) -> None:
    """A hook copy naming the literal is found; an exception path is not."""
    (tmp_path / "hooks").mkdir()
    (tmp_path / "docs").mkdir()
    (tmp_path / "hooks" / "sample_hook.py").write_text(
        'PYTHON = "venv_quality/bin/python"\n', encoding="utf-8"
    )
    (tmp_path / "docs" / "record.md").write_text("venv_quality\n", encoding="utf-8")
    (tmp_path / "hooks" / "clean_hook.py").write_text("x = 1\n", encoding="utf-8")
    rels = ["hooks/sample_hook.py", "hooks/clean_hook.py", "docs/record.md"]
    assert find_offenders(tmp_path, rels) == ["hooks/sample_hook.py"]
