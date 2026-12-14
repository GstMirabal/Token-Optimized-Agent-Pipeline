"""Paired test for scripts/check_skill_dependencies.py (temporary trees only)."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import check_skill_dependencies as csd


def build(tmp_path: Path, source: str, requirements: str | None = "skillopt==0.1.0\n") -> Path:
    """Make a framework tree with one skill script holding ``source``."""
    scripts = tmp_path / "skills" / "demo" / "scripts"
    scripts.mkdir(parents=True)
    (scripts / "main.py").write_text(source, encoding="utf-8")
    (scripts / "helper.py").write_text("", encoding="utf-8")
    (scripts / "utils.py").write_text("", encoding="utf-8")
    (tmp_path / "scripts").mkdir()
    (tmp_path / "scripts" / "_root.py").write_text("", encoding="utf-8")
    if requirements is not None:
        (tmp_path / "requirements-core.txt").write_text(requirements, encoding="utf-8")
    return tmp_path


@pytest.mark.parametrize(
    "source",
    [
        "import os\n",
        "import helper\n",
        "from _root import x\n",
        "from skills.demo.scripts import y\n",
        "from scripts.utils import z\n",
        "def f():\n    import json\n",
        "import importlib\nimportlib.import_module('os')\n",
    ],
)
def test_first_party_passes(tmp_path: Path, source: str) -> None:
    root = build(tmp_path, source)
    assert csd.main(["--root", str(root)]) == 0


def test_scripts_alias_to_skillopt(tmp_path: Path) -> None:
    root = build(tmp_path, "from scripts.train import main\n")
    assert csd.main(["--root", str(root)]) == 0
    root2 = build(tmp_path / "b", "from scripts.train import main\n", "other==1\n")
    assert csd.main(["--root", str(root2)]) == 2


def test_alias_and_pep503(tmp_path: Path) -> None:
    root = build(tmp_path, "import yaml\nimport tree_sitter\n", "PyYAML==6\ntree_sitter==1\n")
    assert csd.main(["--root", str(root)]) == 0


def test_missing_module_exits_2(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    root = build(tmp_path, "def f():\n    import nonexistent_mod\n")
    assert csd.main(["--root", str(root)]) == 2
    assert "nonexistent_mod" in capsys.readouterr().err


def test_literal_import_module_missing_exits_2(tmp_path: Path) -> None:
    root = build(tmp_path, "import importlib\nimportlib.import_module('ghost')\n")
    assert csd.main(["--root", str(root)]) == 2


def test_no_requirements_exits_2(tmp_path: Path) -> None:
    root = build(tmp_path, "import os\n", requirements=None)
    assert csd.main(["--root", str(root)]) == 2
