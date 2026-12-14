"""Fail the build when a skill script imports a module no requirements file pins.

Scans every ``skills/*/scripts/**/*.py`` with ``ast`` (``import``, ``from ...
import`` at any nesting level, and ``importlib.import_module`` with a literal
argument). An imported module is first party, and needs no pin, when it is:

| Class | Test |
| :--- | :--- |
| stdlib | top-level name in ``sys.stdlib_module_names`` |
| own skill | ``.py`` stem or directory in the skill's own ``scripts/`` |
| framework scripts | ``scripts/<name>.py`` at the framework root |
| repository package | top-level name ``skills`` |
| own ``scripts.<file>`` | ``scripts.<file>`` where the skill's ``scripts/`` has the file |

Any other module is translated to a distribution name by ``ALIASES`` (a
``scripts.`` import the skill has no file for is the ``skillopt`` wheel's
``scripts`` package), normalized per PEP 503, and compared with the names
pinned in every ``requirements-*.txt``. Binaries are outside the claim.

invoked_by: Makefile `verify` target.

Usage:
    python3 scripts/check_skill_dependencies.py

Exit codes:
    0 - every third-party import is pinned
    2 - an import is unpinned, or no ``requirements-*.txt`` exists
"""

from __future__ import annotations

import argparse
import ast
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _root import agents_root

# Import name (longest dotted prefix wins) -> distribution name.
ALIASES: dict[str, str] = {
    "yaml": "PyYAML",
    "dotenv": "python-dotenv",
    "google.generativeai": "google-generativeai",
    "claude_agent_sdk": "claude-agent-sdk",
    "tree_sitter": "tree-sitter",
    "scripts": "skillopt",
}

_REQ_NAME = re.compile(r"^([A-Za-z0-9][A-Za-z0-9._-]*)")


def normalize(name: str) -> str:
    """Normalize a distribution name per PEP 503."""
    return re.sub(r"[-_.]+", "-", name).lower()


def pinned_names(root: Path) -> set[str] | None:
    """Return normalized names pinned in every ``requirements-*.txt``.

    Args:
        root: Framework root.

    Returns:
        The set of names, or None when no requirements file exists.
    """
    files = sorted(root.glob("requirements-*.txt"))
    if not files:
        return None
    lines = [ln for f in files for ln in f.read_text(encoding="utf-8").splitlines()]
    matches = (_REQ_NAME.match(ln.strip()) for ln in lines)
    return {normalize(m.group(1)) for m in matches if m}


def imported_modules(tree: ast.AST) -> list[str]:
    """Return dotted module names imported anywhere in ``tree``.

    Relative imports are skipped; ``from scripts import x`` yields
    ``scripts.x`` so the own-file test can see the file.
    """
    found: list[str] = []
    for node in ast.walk(tree):
        found.extend(_node_modules(node))
    return found


def _node_modules(node: ast.AST) -> list[str]:
    """Return the dotted module names one AST node imports."""
    if isinstance(node, ast.Import):
        return [a.name for a in node.names]
    if isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
        if node.module == "scripts":
            return [f"scripts.{a.name}" for a in node.names]
        return [node.module]
    if _is_import_module_call(node):
        return [node.args[0].value]  # type: ignore[attr-defined]
    return []


def _is_import_module_call(node: ast.AST) -> bool:
    """True for ``importlib.import_module("literal")`` / ``import_module("literal")``."""
    if not isinstance(node, ast.Call) or not node.args:
        return False
    func = node.func
    name = func.attr if isinstance(func, ast.Attribute) else getattr(func, "id", "")
    first = node.args[0]
    return (
        name == "import_module"
        and isinstance(first, ast.Constant)
        and isinstance(first.value, str)
    )


def has_module(directory: Path, name: str) -> bool:
    """True when ``directory`` holds ``name.py`` or a ``name`` directory."""
    return (directory / f"{name}.py").is_file() or (directory / name).is_dir()


def is_first_party(module: str, skill_scripts: Path, root: Path) -> bool:
    """Apply the first-party classes of the module docstring."""
    parts = module.split(".")
    top = parts[0]
    if top in sys.stdlib_module_names or top == "skills":
        return True
    if top == "scripts":
        return len(parts) > 1 and has_module(skill_scripts, parts[1])
    return has_module(skill_scripts, top) or (root / "scripts" / f"{top}.py").is_file()


def distribution_for(module: str) -> str:
    """Translate an import name to a distribution name via ``ALIASES``."""
    parts = module.split(".")
    for size in range(len(parts), 0, -1):
        key = ".".join(parts[:size])
        if key in ALIASES:
            return ALIASES[key]
    return parts[0]


def scan(root: Path, pins: set[str]) -> list[str]:
    """Return one message per unpinned third-party import under ``skills/``."""
    problems: list[str] = []
    for skill_scripts in sorted(root.glob("skills/*/scripts")):
        for path in sorted(skill_scripts.rglob("*.py")):
            problems.extend(_check_file(path, skill_scripts, root, pins))
    return problems


def _check_file(path: Path, skill_scripts: Path, root: Path, pins: set[str]) -> list[str]:
    """Return the unpinned-import messages of one file."""
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    out: list[str] = []
    for module in sorted(set(imported_modules(tree))):
        if is_first_party(module, skill_scripts, root):
            continue
        dist = distribution_for(module)
        if normalize(dist) not in pins:
            out.append(f"{path.relative_to(root)}: imports '{module}' (distribution '{dist}'), pinned in no requirements-*.txt")
    return out


def main(argv: list[str] | None = None) -> int:
    """Run the check; return 0 when clean, 2 otherwise."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=None, help="Framework root (default: this repository).")
    args = parser.parse_args([] if argv is None else argv)
    root = args.root if args.root is not None else agents_root()

    pins = pinned_names(root)
    if pins is None:
        print("check_skill_dependencies: no requirements-*.txt found", file=sys.stderr)
        return 2
    try:
        problems = scan(root, pins)
    except Exception as exc:  # noqa: BLE001 - fault boundary: an unparsable script fails closed
        print(f"check_skill_dependencies: scan failed: {exc!r}", file=sys.stderr)
        return 2
    if problems:
        print("check_skill_dependencies: unpinned imports in skill scripts:", file=sys.stderr)
        for problem in problems:
            print(f"  - {problem}", file=sys.stderr)
        return 2
    print("check_skill_dependencies: every skill script import is first party or pinned")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
