"""R7-5 family: no wired hook module writes a file except through
`hooks/safe_write.py`, apart from the reviewed call sites of `REVIEWED`.

Reached modules: the `.py` files the hook commands of the template name, what
they import from `hooks/` and `scripts/` (imports inside functions included),
and every module of those two trees named by an exact string constant such as
`"install.py"`, which is how a hook starts one.

Calls recognised as a write (`_is_write`):
- `open()` or `.open()` whose mode holds `w`, `a`, `x` or `+` or is not a
  literal; every `os.open`;
- `.write_text`, `.write_bytes`, `.mkdir`, `.touch`, `.unlink`, `.rmdir`,
  `.rename`, `.symlink_to`, `.hardlink_to`, `.chmod`, and `.replace` with one
  argument (`Path.replace`);
- the functions of `WRITERS` called on `os`, `shutil` or `tempfile`, or
  imported from them by name.

Not recognised: a write by a started program (git, a shell), a call through
`getattr` or an alias of the module, and a module outside `hooks/` and
`scripts/`.
"""
from __future__ import annotations

import ast
import json
import re
from collections import Counter
from collections.abc import Iterator
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
TREES = ("hooks", "scripts")
HELPER = "hooks/safe_write.py"
METHODS = frozenset({
    "write_text", "write_bytes", "mkdir", "touch", "unlink", "rmdir", "rename",
    "symlink_to", "hardlink_to", "chmod",
})
WRITERS = {
    "os": frozenset({
        "open", "write", "replace", "rename", "renames", "remove", "unlink",
        "mkdir", "makedirs", "rmdir", "removedirs", "symlink", "link", "chmod",
        "truncate", "ftruncate",
    }),
    "shutil": frozenset({"copy", "copy2", "copyfile", "copytree", "move", "rmtree"}),
    "tempfile": frozenset({"mkstemp", "mkdtemp", "NamedTemporaryFile", "TemporaryDirectory"}),
}

# Every write outside the helper, as (module, function, call): count. None is
# closed by QG8; SANDBOX_ENUMERATION.md holds what each one writes. A new entry
# means a new write site of a hook: use the helper, or review it here.
REVIEWED: dict[tuple[str, str, str], int] = {
    ("scripts/cursor_adapter.py", "_prune_dir", ".unlink"): 1,
    ("scripts/cursor_adapter.py", "_write_agents", ".mkdir"): 1,
    ("scripts/cursor_adapter.py", "_write_agents", ".write_text"): 1,
    ("scripts/cursor_adapter.py", "_write_chat_title_rule", ".mkdir"): 1,
    ("scripts/cursor_adapter.py", "_write_chat_title_rule", ".write_text"): 1,
    ("scripts/cursor_adapter.py", "_write_commands", ".mkdir"): 1,
    ("scripts/cursor_adapter.py", "_write_commands", ".write_text"): 1,
    ("scripts/cursor_adapter.py", "_write_constitution", ".mkdir"): 1,
    ("scripts/cursor_adapter.py", "_write_constitution", ".write_text"): 1,
    ("scripts/cursor_adapter.py", "_write_mcp", ".mkdir"): 1,
    ("scripts/cursor_adapter.py", "_write_mcp", ".write_text"): 1,
    ("scripts/cursor_adapter.py", "_write_profile_rules", ".mkdir"): 1,
    ("scripts/cursor_adapter.py", "_write_profile_rules", ".write_text"): 1,
    ("scripts/cursor_adapter.py", "_write_rules", ".mkdir"): 1,
    ("scripts/cursor_adapter.py", "_write_rules", ".write_text"): 1,
    ("scripts/cursor_adapter.py", "install_cursor_bridge", ".mkdir"): 1,
    ("scripts/github_broker.py", "private_repo", ".mkdir"): 1,
    ("scripts/github_broker.py", "private_repo", ".write_text"): 1,
    ("scripts/github_broker.py", "private_repo", "tempfile.TemporaryDirectory"): 1,
    ("scripts/install.py", "_remove_retired_link", ".unlink"): 1,
    ("scripts/install.py", "_write_json", ".mkdir"): 1,
    ("scripts/install.py", "_write_json", ".write_text"): 1,
    ("scripts/install.py", "add_claude_import", ".open"): 1,
    ("scripts/install.py", "ensure_gitignore_entries", ".open"): 1,
    ("scripts/install.py", "install_git_commit_msg", ".chmod"): 1,
    ("scripts/install.py", "install_git_commit_msg", ".mkdir"): 1,
    ("scripts/install.py", "install_git_commit_msg", ".write_text"): 1,
    ("scripts/install.py", "install_git_pre_commit", ".chmod"): 1,
    ("scripts/install.py", "install_git_pre_commit", ".mkdir"): 1,
    ("scripts/install.py", "install_git_pre_commit", ".write_text"): 1,
    ("scripts/install.py", "install_git_pre_push", ".chmod"): 1,
    ("scripts/install.py", "install_git_pre_push", ".mkdir"): 1,
    ("scripts/install.py", "install_git_pre_push", ".write_text"): 1,
    ("scripts/install.py", "install_nucleus_bridge", ".open"): 1,
    ("scripts/install.py", "link_one", ".mkdir"): 1,
    ("scripts/install.py", "link_one", ".symlink_to"): 1,
    ("scripts/install.py", "link_one", "shutil.copy2"): 1,
    ("scripts/install.py", "link_one", "shutil.copytree"): 1,
    ("scripts/install.py", "scaffold_identity_config", ".write_text"): 1,
    ("scripts/install.py", "write_bridge_locks", ".unlink"): 1,
    ("scripts/install.py", "write_bridge_locks", ".write_text"): 1,
    ("scripts/install_broker.py", "write_atomic", ".mkdir"): 1,
    ("scripts/install_broker.py", "write_atomic", ".unlink"): 1,
    ("scripts/install_broker.py", "write_atomic", "os.chmod"): 1,
    ("scripts/install_broker.py", "write_atomic", "os.replace"): 1,
    ("scripts/install_broker.py", "write_atomic", "tempfile.mkstemp"): 1,
    ("scripts/install_lock.py", "run_write", ".write_text"): 1,
    ("scripts/merge_json.py", "main", ".mkdir"): 1,
    ("scripts/merge_json.py", "main", ".write_text"): 1,
    ("scripts/session_start.py", "_refresh_bridge_lock", ".write_text"): 1,
    ("scripts/session_state.py", "save_state", ".mkdir"): 1,
    ("scripts/session_state.py", "save_state", ".write_text"): 1,
    ("scripts/upstream_outbox.py", "cmd_export", ".write_text"): 1,
    ("scripts/upstream_outbox.py", "read_regular_bytes", "os.open"): 1,
    ("scripts/verify_sandbox_cli.py", "write_record", ".mkdir"): 1,
    ("scripts/verify_sandbox_cli.py", "write_record", ".write_text"): 1,
}


def _resolve(name: str) -> list[str]:
    """Return the `hooks/` and `scripts/` files a module or file name stands for."""
    stem = name.removesuffix(".py").split(".")
    candidates = [f"{tree}/{stem[-1]}.py" for tree in TREES if len(stem) == 1 or stem[0] == tree]
    return [c for c in candidates if (ROOT / c).is_file()]


def _named_by(node: ast.AST) -> list[str]:
    """Return the module names one syntax node imports or spells as a `.py` file."""
    if isinstance(node, ast.Import):
        return [alias.name for alias in node.names]
    if isinstance(node, ast.ImportFrom) and node.module:
        return [node.module, *(f"{node.module}.{alias.name}" for alias in node.names)]
    text = node.value if isinstance(node, ast.Constant) else None
    if isinstance(text, str) and re.fullmatch(r"\w+\.py", text):
        return [text]
    return []


def _references(tree: ast.AST) -> set[str]:
    """Return the module names a parsed file imports or names as a `.py` file."""
    return {name for node in ast.walk(tree) for name in _named_by(node)}


def reached_modules() -> set[str]:
    """Return the modules the hook commands of the template reach."""
    template = json.loads((ROOT / "claude" / "settings.hooks.json").read_text())
    commands = [h["command"] for matchers in template["hooks"].values()
                for matcher in matchers for h in matcher["hooks"]]
    pending = [p for c in commands for p in re.findall(r"-f \.agents/(\w+/\w+\.py)", c)]
    seen: set[str] = set()
    while pending:
        module = pending.pop()
        if module in seen:
            continue
        seen.add(module)
        tree = ast.parse((ROOT / module).read_text(encoding="utf-8"))
        pending.extend(found for name in _references(tree) for found in _resolve(name))
    return seen


def _opens_for_writing(node: ast.Call, mode_position: int) -> bool:
    """Tell whether an `open` call may write: a write mode, or one not literal."""
    mode = next((k.value for k in node.keywords if k.arg == "mode"), None)
    if mode is None and len(node.args) > mode_position:
        mode = node.args[mode_position]
    if mode is None:
        return False
    if not (isinstance(mode, ast.Constant) and isinstance(mode.value, str)):
        return True
    return any(letter in mode.value for letter in "wax+")


def _is_write(node: ast.Call) -> str | None:
    """Return the spelled call when `node` is a recognised write, else None."""
    func = node.func
    if isinstance(func, ast.Name):
        return "open" if func.id == "open" and _opens_for_writing(node, 1) else None
    if not isinstance(func, ast.Attribute):
        return None
    owner = func.value.id if isinstance(func.value, ast.Name) else ""
    if owner in WRITERS:
        return f"{owner}.{func.attr}" if func.attr in WRITERS[owner] else None
    if func.attr == "open":
        return ".open" if _opens_for_writing(node, 0) else None
    if func.attr == "replace":
        return ".replace" if len(node.args) == 1 else None
    return f".{func.attr}" if func.attr in METHODS else None


def _writes_at(node: ast.AST) -> list[str]:
    """Return the recognised writes one syntax node spells."""
    if isinstance(node, ast.Call):
        call = _is_write(node)
        return [call] if call else []
    if isinstance(node, ast.ImportFrom) and node.module in WRITERS:
        return [f"from {node.module} import {alias.name}"
                for alias in node.names if alias.name in WRITERS[node.module]]
    return []


def _walk(node: ast.AST, function: str) -> Iterator[tuple[str, str]]:
    """Yield (function, call) for every recognised write under `node`."""
    if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef):
        function = node.name
    yield from ((function, call) for call in _writes_at(node))
    for child in ast.iter_child_nodes(node):
        yield from _walk(child, function)


def writes_of(source: str) -> Counter[tuple[str, str]]:
    """Count the recognised writes of a file as (function, call)."""
    return Counter(_walk(ast.parse(source), "<module>"))


def test_the_wired_modules_are_reached() -> None:
    reached = reached_modules()

    assert {
        "hooks/on_init.py", "hooks/on_commit.py", "hooks/telemetry.py",
        "hooks/state_mirror.py", HELPER, "scripts/graph_first_guard.py",
        "scripts/persist_session_context.py", "scripts/session_end_hook.py",
        "scripts/session_state.py", "scripts/install.py",
        "scripts/submodule_purity.py", "scripts/check_remediation_chain.py",
    } <= reached


def test_hook_writes_go_through_the_helper_or_are_reviewed() -> None:
    found = {
        (module, function, call): count
        for module in sorted(reached_modules() - {HELPER})
        for (function, call), count in writes_of(
            (ROOT / module).read_text(encoding="utf-8")).items()
    }

    assert found == REVIEWED


@pytest.mark.parametrize("statement", [
    "open(p, 'w')", "open(p, mode='a')", "open(p, m)", "p.open('x')",
    "p.write_text(t)", "p.write_bytes(b)", "p.mkdir()", "p.touch()", "p.unlink()",
    "p.rename(q)", "p.replace(q)", "p.symlink_to(q)", "os.open(p, f)",
    "os.replace(a, b)", "shutil.copy2(a, b)", "shutil.rmtree(p)",
    "tempfile.mkstemp()", "from shutil import copy2",
])
def test_the_check_sees_a_write(statement: str) -> None:
    assert sum(writes_of(statement).values()) == 1


@pytest.mark.parametrize("statement", [
    "open(p)", "open(p, 'rb')", "p.open()", "p.read_text()", "t.replace('a', 'b')",
    "groups.remove(g)", "d.copy()", "safe_write.replace_bytes(p, b)",
])
def test_the_check_passes_a_read(statement: str) -> None:
    assert sum(writes_of(statement).values()) == 0
