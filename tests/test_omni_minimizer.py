"""Tests for skills/omni-context-minimizer — F-07 (fail_closed_claims).

A path that does not exist, or a Python file that does not parse, must exit 1;
the script used to print an error and exit 0. The script is run as a
subprocess because the skill directory name is hyphenated.
"""
import subprocess
import sys
from pathlib import Path

FRAMEWORK = Path(__file__).resolve().parent.parent
SCRIPT_PATH = (
    FRAMEWORK / "skills" / "omni-context-minimizer" / "scripts" /
    "omni_minimizer.py"
)


def _run(path: Path) -> subprocess.CompletedProcess:
    """Runs the minimizer on one path and captures its output."""
    return subprocess.run(
        [sys.executable, str(SCRIPT_PATH), str(path)],
        capture_output=True, text=True, check=False,
    )


def test_missing_path_exits_one(tmp_path: Path) -> None:
    result = _run(tmp_path / "does_not_exist.py")
    assert result.returncode == 1
    assert "[ERROR]" in result.stdout


def test_unparseable_python_exits_one(tmp_path: Path) -> None:
    broken = tmp_path / "broken.py"
    broken.write_text("def (:\n", encoding="utf-8")
    assert _run(broken).returncode == 1


def test_valid_python_exits_zero(tmp_path: Path) -> None:
    good = tmp_path / "good.py"
    good.write_text("import os\n\n\ndef f() -> None:\n    pass\n", encoding="utf-8")
    result = _run(good)
    assert result.returncode == 0
    assert "Line 4: def f() -> None:" in result.stdout
