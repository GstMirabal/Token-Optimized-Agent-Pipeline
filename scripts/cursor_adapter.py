"""Generate the Cursor bridge from framework sources.

Imported by scripts/install.py when ``--target`` is ``cursor`` or ``both``.

invoked_by: scripts/install.py (import; --target cursor|both).

Rule ``.mdc`` frontmatter contract (measured once in Sprint 026 ``P4.0``;
absorbed here by ``A3.1`` so the sprint directory carries no tool-probe
receipt). Only these keys are emitted:

* ``description`` — string (agent-selected rules)
* ``globs`` — comma-separated string, not a YAML list
* ``alwaysApply`` — lowercase boolean

Nucleus entry point: ``00-constitution.mdc`` with ``alwaysApply: true``
importing ``agents.md``. Do not add a root ``AGENTS.md`` beside
``agents.md`` on case-insensitive filesystems (``P4.0b``).

Subagent files under ``.cursor/agents/`` follow the Cursor contract
(https://cursor.com/docs/subagents): ``name``, ``description``, ``model``,
``readonly``, ``is_background``. ``model`` is always ``inherit`` — Task
applies ``config/model_tiers.json`` (ADR-0010). Claude-only keys
(``tools``, ``tier``) are not copied.

Every file under ``.cursor/`` is written and deleted through
``hooks/safe_write.py``, with the project root as the trusted directory: a
linked ``.cursor/``, subdirectory or destination file is refused and listed for
the caller. The Windows exception of ``safe_write`` applies: links are followed
there.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path, PurePath

SCRIPT_DIR = Path(__file__).resolve().parent
AGENTS_DIR = SCRIPT_DIR.parent
RULE_TRIGGERS_PATH = AGENTS_DIR / "config" / "rule_triggers.json"
MCP_TEMPLATE = AGENTS_DIR / "claude" / "mcp.json"

# Ahead of every other entry, so a `hooks` package on PYTHONPATH, the host's
# included, is not imported instead.
sys.path.insert(0, str(AGENTS_DIR))
from hooks import safe_write

CONSTITUTION_RULE = "00-constitution.mdc"
CHAT_TITLE_RULE = "01-chat-title.mdc"
# Keys emitted in rule frontmatter; keep in sync with the module docstring.
MDC_RULE_FRONTMATTER_KEYS = ("description", "globs", "alwaysApply")
CURSOR_AGENT_FRONTMATTER_KEYS = (
    "name",
    "description",
    "model",
    "readonly",
    "is_background",
)
# Paths refused since `install_cursor_bridge` last cleared it, each once.
_REFUSED: list[Path] = []


def _record_refusal(root: Path, relative: PurePath) -> None:
    """Adds to `_REFUSED` what stopped a write or delete of `root / relative`.

    That is the first component below ``root`` that is a symbolic link or, where
    a directory is needed, is not one; otherwise the destination itself.

    Args:
        root: Project root the path starts from.
        relative: Path the operation was refused for.
    """
    blocked = root
    for part in relative.parts:
        blocked = blocked / part
        if blocked.is_symlink() or (blocked.exists() and not blocked.is_dir()):
            break
    if blocked not in _REFUSED:
        _REFUSED.append(blocked)


def _put(cursor_dir: Path, relative: str, text: str) -> None:
    """Writes one file of the mirror, or records why it was refused.

    Args:
        cursor_dir: The ``.cursor/`` directory; its parent is the project root,
            created when absent.
        relative: Destination below ``cursor_dir``.
        text: Whole new content.

    Raises:
        OSError: The file cannot be written for a reason other than a refusal.
    """
    root = cursor_dir.parent
    root.mkdir(parents=True, exist_ok=True)
    target = PurePath(cursor_dir.name) / relative
    try:
        safe_write.replace_bytes(target, text.encode("utf-8"), root=root)
    except safe_write.Refused:
        _record_refusal(root, target)


def _load_rule_triggers() -> dict[str, dict]:
    data = json.loads(RULE_TRIGGERS_PATH.read_text(encoding="utf-8"))
    return {entry["path"]: entry for entry in data["rules"]}


def _globs_for_mdc(patterns: list[str]) -> str:
    return ", ".join(patterns)


def _constitution_import(*, nucleus: bool) -> str:
    return "@agents.md" if nucleus else "@.agents/agents.md"


def _rewrite_command_body(body: str, *, nucleus: bool) -> str:
    """Render one command body for Cursor.

    Two substitutions, both of which exist because ``commands/`` is a single
    source mirrored asymmetrically: Claude reads **symlinks** to these files, so
    the source text must already be correct for Claude, while Cursor reads
    **rendered copies**, so anything Cursor-specific is produced here.

    ``--tool claude-code`` becomes ``--tool cursor`` for that reason (Sprint
    041). Before it, ``commands/start.md`` hardcoded ``--tool cursor`` and both
    harnesses read that, so a Claude Code session running ``/agents:start``
    claimed the anchor as Cursor — which silenced ``session_cost.py`` and
    applied ``RA-18`` and the Cursor dispatch rules to a session that cannot
    execute them. Runtime harness detection was rejected as the alternative: it
    fails toward a default silently, which is the failure being repaired.

    Args:
        body: Command body, frontmatter already stripped.
        nucleus: True when rendering inside the framework checkout, where
            ``@.agents/`` paths resolve at the repository root instead.

    Returns:
        str: The bytes Cursor's copy carries.
    """
    text = body.replace("--tool claude-code", "--tool cursor")
    if nucleus:
        return text.replace("@.agents/", "@")
    return text


def _commands_digest(commands_root: Path) -> dict[str, str]:
    """Map relative command paths to sha256 hex digests of file bytes."""
    digests: dict[str, str] = {}
    if not commands_root.is_dir():
        return digests
    for path in sorted(commands_root.rglob("*.md")):
        rel = path.relative_to(commands_root).as_posix()
        digests[rel] = hashlib.sha256(path.read_bytes()).hexdigest()
    return digests


def expected_cursor_command_text(src_text: str, *, nucleus: bool) -> str:
    """Render the bytes ``_write_commands`` would write for one command file."""
    text = src_text
    if text.startswith("---"):
        parts = text.split("---", 2)
        if len(parts) >= 3:
            front = parts[1]
            body = _rewrite_command_body(parts[2].lstrip("\n"), nucleus=nucleus)
            text = f"---{front}---\n{body}"
    return text


def commands_stale(host_dir: Path, *, nucleus: bool) -> bool:
    """True when ``.cursor/commands`` digests disagree with ``commands/``.

    Compares the *rendered* Cursor copy (path rewrite applied) against what is
    on disk under ``.cursor/commands``. A matching ``.bridge_cursor.lock`` alone
    is not freshness — copies can drift after the lock was written (Sprint 039).

    Args:
        host_dir: Repository root that holds ``commands/`` and ``.cursor/``.
        nucleus: Same flag ``_write_commands`` uses for ``@.agents/`` rewrite.

    Returns:
        bool: True when any command is missing, extra, or content-mismatched.
    """
    src_root = host_dir / "commands"
    dest_root = host_dir / ".cursor" / "commands"
    if not src_root.is_dir():
        return False
    if not dest_root.is_dir():
        return True
    expected: dict[str, str] = {}
    for src in sorted(src_root.glob("*.md")):
        rendered = expected_cursor_command_text(
            src.read_text(encoding="utf-8"), nucleus=nucleus
        )
        expected[src.name] = hashlib.sha256(rendered.encode("utf-8")).hexdigest()
    actual = _commands_digest(dest_root)
    return expected != actual


def _write_commands(cursor_dir: Path, *, nucleus: bool) -> set[str]:
    """Upsert command mirrors; return the set of expected filenames."""
    expected: set[str] = set()
    for src in sorted((AGENTS_DIR / "commands").glob("*.md")):
        text = expected_cursor_command_text(src.read_text(encoding="utf-8"), nucleus=nucleus)
        _put(cursor_dir, f"commands/{src.name}", text)
        expected.add(src.name)
    return expected


def _prune_dir(directory: Path, *, expected_names: set[str], suffix: str) -> None:
    """Delete files under ``directory`` whose names are not in ``expected_names``.

    Only deletes entries that are files (a link to a file included: the link
    goes, its target stays) with ``suffix``. Does not remove ``directory``
    itself — Cursor's agent sandbox denies ``rmtree`` on ``.cursor/`` while
    still allowing per-file write/unlink (Sprint 040).

    Args:
        directory: A subdirectory of ``.cursor/``; two levels up is the project
            root handed to ``safe_write``. A refused delete is recorded.
        expected_names: File names to keep.
        suffix: Only files with this suffix are candidates.
    """
    if not directory.is_dir():
        return
    for path in sorted(directory.iterdir()):
        if not path.is_file():
            continue
        if path.suffix != suffix:
            continue
        if path.name not in expected_names:
            _delete(path)


def _delete(path: Path) -> None:
    """Deletes ``<root>/.cursor/<sub>/<name>``, or records why it was refused.

    Args:
        path: File of the mirror; the third parent is the project root.
    """
    root = path.parents[2]
    relative = path.relative_to(root)
    try:
        safe_write.delete_file(relative, root=root)
    except safe_write.Refused:
        _record_refusal(root, relative)


def _write_rules(cursor_dir: Path) -> set[str]:
    """Upsert rule ``.mdc`` files; return expected filenames (excl. constitution)."""
    triggers = _load_rule_triggers()
    expected: set[str] = set()
    for src in sorted((AGENTS_DIR / "rules").glob("*.md")):
        key = f"rules/{src.name}"
        trigger = triggers[key]
        body = src.read_text(encoding="utf-8")
        description = trigger["trigger_prose"].replace('"', "'")
        globs = _globs_for_mdc(trigger["globs"])
        fields = {
            "description": description,
            "globs": globs,
            "alwaysApply": "false",
        }
        if tuple(fields) != MDC_RULE_FRONTMATTER_KEYS:
            raise RuntimeError("rule frontmatter keys drifted from MDC_RULE_FRONTMATTER_KEYS")
        frontmatter = (
            "---\n"
            + "".join(f"{key}: {value}\n" for key, value in fields.items())
            + "---\n"
        )
        name = f"{src.stem}.mdc"
        _put(cursor_dir, f"rules/{name}", frontmatter + body)
        expected.add(name)
    return expected


class ProfileRuleTriggerError(RuntimeError):
    """A profile rule has neither its own trigger entry nor usable frontmatter.

    Raised by `_write_profile_rules` (D3) instead of two silent failure modes:
    a bare `KeyError` from indexing a missing trigger, or defaulting the rule
    to `alwaysApply: true`, which would load a domain rule on every turn
    regardless of what is being edited — exactly what `agents.md §2
    token_saver` prohibits.
    """


def _load_profile_rule_triggers(profile_dir: Path) -> dict[str, dict]:
    """A profile's own ``rule_triggers.json``, same schema as the nucleus's.

    Returns an empty map when the file is absent — the primary rung of the
    `D3` cascade simply does not apply, and the caller falls back to
    frontmatter.
    """
    path = profile_dir / "rule_triggers.json"
    if not path.is_file():
        return {}
    data = json.loads(path.read_text(encoding="utf-8"))
    return {entry["path"]: entry for entry in data["rules"]}


def _profile_rule_fallback(text: str) -> tuple[str, str] | None:
    """``description``/``globs`` read from a profile rule's own frontmatter.

    Returns ``None`` when either field is missing, so the caller can raise
    `ProfileRuleTriggerError` naming the file instead of writing a malformed
    `.mdc`.
    """
    fields, _ = _split_frontmatter(text)
    description = fields.get("description")
    globs = fields.get("globs")
    if not description or not globs:
        return None
    return description, globs


def _resolve_profile_rule_fields(
    src: Path, text: str, key: str, triggers: dict[str, dict], profile_dir: Path
) -> tuple[str, str, str]:
    """Resolve one profile rule's description/globs/body via the `D3` cascade.

    Args:
        src: The rule source file, named in the error when both rungs fail.
        text: Full source text (frontmatter, if any, plus body).
        key: Trigger lookup key, ``"rules/<filename>"``.
        triggers: The profile's own ``rule_triggers.json`` entries, keyed by
            ``key``. Empty when the profile carries no such file.
        profile_dir: Profile root, named in the error when both rungs fail.

    Returns:
        tuple[str, str, str]: ``(description, globs, body)``.

    Raises:
        ProfileRuleTriggerError: Neither cascade rung resolves the rule.
    """
    if key in triggers:
        trigger = triggers[key]
        description = trigger["trigger_prose"].replace('"', "'")
        globs = _globs_for_mdc(trigger["globs"])
        return description, globs, text
    fallback = _profile_rule_fallback(text)
    if fallback is None:
        raise ProfileRuleTriggerError(
            f"{src}: no entry for {key!r} in "
            f"{profile_dir / 'rule_triggers.json'}, and no "
            "description/globs frontmatter of its own"
        )
    description, globs = fallback
    _, body = _split_frontmatter(text)
    return description, globs, body


def _write_profile_rules(cursor_dir: Path, profile_dir: Path) -> set[str]:
    """Upsert a profile's rule ``.mdc`` files; return expected filenames.

    `D3` cascade, in order: (1) the profile's own ``rule_triggers.json``
    entry, body taken verbatim from the rule `.md` (mirrors how the nucleus's
    own `rules/*.md` carry no frontmatter of their own); (2) the rule file's
    own ``description``/``globs`` frontmatter, body is what follows it; (3)
    neither exists — raise `ProfileRuleTriggerError` naming the file, never a
    bare `KeyError` and never a silent `alwaysApply: true` default.
    """
    rules_src = profile_dir / "rules"
    if not rules_src.is_dir():
        return set()
    triggers = _load_profile_rule_triggers(profile_dir)
    expected: set[str] = set()
    for src in sorted(rules_src.glob("*.md")):
        key = f"rules/{src.name}"
        text = src.read_text(encoding="utf-8")
        description, globs, body = _resolve_profile_rule_fields(
            src, text, key, triggers, profile_dir
        )
        fields = {
            "description": description,
            "globs": globs,
            "alwaysApply": "false",
        }
        frontmatter = (
            "---\n"
            + "".join(f"{key}: {value}\n" for key, value in fields.items())
            + "---\n"
        )
        name = f"{src.stem}.mdc"
        _put(cursor_dir, f"rules/{name}", frontmatter + body)
        expected.add(name)
    return expected


def _profile_skill_names(profile_dir: Path) -> list[str]:
    """Skill directory names under a profile's ``skills/``.

    Cursor's bridge has no skills destination (`D2`): `install_cursor_bridge`
    names every entry this returns instead of dropping it without a trace.
    """
    skills_dir = profile_dir / "skills"
    if not skills_dir.is_dir():
        return []
    return sorted(path.name for path in skills_dir.iterdir() if path.is_dir())


def _write_constitution(cursor_dir: Path, *, nucleus: bool) -> None:
    import_line = _constitution_import(nucleus=nucleus)
    text = (
        "---\n"
        "alwaysApply: true\n"
        "---\n\n"
        f"Follow the framework constitution at {import_line} for every session.\n"
    )
    _put(cursor_dir, f"rules/{CONSTITUTION_RULE}", text)


def _write_chat_title_rule(cursor_dir: Path) -> None:
    """Emit the standing chat-tab rule. Regenerated on every Cursor install.

    The title format is the one `scripts/session_state.py` prints (D16).
    """
    text = (
        "---\n"
        "description: Rename the chat tab to the sprint or hotfix of this conversation\n"
        "alwaysApply: true\n"
        "---\n\n"
        "# Chat title = sprint or hotfix\n\n"
        "Standing request for this repository: the chat tab MUST carry the title "
        "on the `Chat title:` line that the session boot and `open-sprint` print. "
        "Treat each such line as an explicit `rename_chat` request. If the tool "
        "cannot rename the chat, show the title text to the user.\n\n"
        "| When | Title |\n"
        "| :--- | :--- |\n"
        "| A sprint with a name | `Sprint 064 · <name>` |\n"
        "| A sprint without a name | `Sprint 064` |\n"
        "| A hotfix | `Hotfix H-007` |\n"
        "| Several sprints or hotfixes in this chat | join with ` + ` in first-seen "
        "order; a later line for the same one replaces its earlier title |\n"
        "| Generic titles (`Chat`, `Chat initialization`, New chat) | replace as "
        "soon as a `Chat title:` line is printed |\n"
        "| No `Chat title:` line (`main` or another branch) | keep the current title; "
        "do not put the branch name in it |\n"
    )
    _put(cursor_dir, f"rules/{CHAT_TITLE_RULE}", text)


def _split_frontmatter(text: str) -> tuple[dict[str, str], str]:
    """Return YAML-ish keys from the first frontmatter block, plus the body."""
    if not text.startswith("---"):
        return {}, text
    parts = text.split("---", 2)
    if len(parts) < 3:
        return {}, text
    fields: dict[str, str] = {}
    for line in parts[1].splitlines():
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        fields[key.strip()] = value.strip()
    return fields, parts[2].lstrip("\n")


def _tools_allow_write(tools: str) -> bool:
    tokens = {item.strip() for item in tools.split(",") if item.strip()}
    return bool(tokens & {"Write", "Edit"})


def _cursor_agent_document(src_text: str) -> str:
    """Render one nucleus profile as a Cursor subagent file."""
    fields, body = _split_frontmatter(src_text)
    name = fields.get("name", "")
    description = fields.get("description", "")
    if not name or not description or not body.strip():
        raise ValueError(
            "Cursor subagents require name, description, and a non-empty prompt body"
        )
    readonly = "false" if _tools_allow_write(fields.get("tools", "")) else "true"
    emitted = {
        "name": name,
        "description": description,
        "model": "inherit",
        "readonly": readonly,
        "is_background": "false",
    }
    if tuple(emitted) != CURSOR_AGENT_FRONTMATTER_KEYS:
        raise RuntimeError("agent frontmatter keys drifted from CURSOR_AGENT_FRONTMATTER_KEYS")
    front = "---\n" + "".join(f"{key}: {value}\n" for key, value in emitted.items()) + "---\n"
    return f"{front}\n{body}"


def expected_cursor_agent_names(agents_src: Path) -> set[str]:
    """Filenames ``_write_agents`` would produce for ``agents_src``, without writing.

    The Cursor filename comes from the source frontmatter's ``name:`` field
    (hyphenated, e.g. ``principal_agent.md`` -> ``principal-agent.md``), not
    from the source filename — so a caller checking membership cannot diff
    filenames directly and needs this rendering. Used by
    ``bridge_state._cursor_mirror_missing`` (`F-049-2`, `D4`) to detect an
    incomplete mirror without installing one.
    """
    names: set[str] = set()
    if not agents_src.is_dir():
        return names
    for src in sorted(agents_src.glob("*.md")):
        rendered = _cursor_agent_document(src.read_text(encoding="utf-8"))
        names.add(f"{_split_frontmatter(rendered)[0]['name']}.md")
    return names


def expected_cursor_rule_names(rules_src: Path) -> set[str]:
    """``.mdc`` filenames ``_write_rules`` would produce for ``rules_src``.

    Rule filenames are stem-based (no frontmatter lookup needed, unlike
    agents), plus the two standing rules every bridge carries regardless of
    ``rules_src`` content. Used by `bridge_state._cursor_mirror_missing`
    (`F-049-2`, `D4`).
    """
    names = {f"{src.stem}.mdc" for src in rules_src.glob("*.md")} if rules_src.is_dir() else set()
    names |= {CONSTITUTION_RULE, CHAT_TITLE_RULE}
    return names


def _write_agents(cursor_dir: Path, *, agents_src: Path | None = None) -> set[str]:
    """Upsert Cursor agent profiles from ``agents_src``; return expected filenames.

    Args:
        cursor_dir: The ``.cursor/`` directory receiving the rendered files.
        agents_src: Source directory of ``*.md`` agent profiles. Defaults to
            the nucleus's own ``agents/`` — the eight core pipeline roles every
            bridge needs. A profile pack's ``agents/`` is rendered through a
            second call with this override (`D2`).
    """
    src_root = agents_src if agents_src is not None else AGENTS_DIR / "agents"
    expected: set[str] = set()
    for src in sorted(src_root.glob("*.md")):
        rendered = _cursor_agent_document(src.read_text(encoding="utf-8"))
        name = _split_frontmatter(rendered)[0]["name"]
        filename = f"{name}.md"
        _put(cursor_dir, f"agents/{filename}", rendered)
        expected.add(filename)
    return expected


def _rewrite_mcp_value(value: str, *, nucleus: bool) -> str:
    if not nucleus:
        return value
    if value.startswith(".agents/"):
        return value[len(".agents/") :]
    return value


def _rewrite_mcp_config(data: dict, *, nucleus: bool) -> dict:
    if not nucleus:
        return data
    rewritten = json.loads(json.dumps(data))
    for server in rewritten.get("mcpServers", {}).values():
        if "command" in server:
            server["command"] = _rewrite_mcp_value(server["command"], nucleus=nucleus)
        if "args" in server:
            server["args"] = [
                _rewrite_mcp_value(arg, nucleus=nucleus) if isinstance(arg, str) else arg
                for arg in server["args"]
            ]
    return rewritten


def _write_mcp(cursor_dir: Path, *, nucleus: bool) -> None:
    data = json.loads(MCP_TEMPLATE.read_text(encoding="utf-8"))
    data = _rewrite_mcp_config(data, nucleus=nucleus)
    _put(cursor_dir, "mcp.json", json.dumps(data, indent=2) + "\n")


def install_cursor_bridge(
    host_dir: Path, *, nucleus: bool, profile_dir: Path | None = None
) -> list[Path]:
    """Materialize ``.cursor/`` for ``host_dir`` (nucleus or host checkout).

    Happy path is **incremental**: upsert files and prune orphans. Does **not**
    ``rmtree`` the ``.cursor/`` directory — Cursor's agent sandbox denies that
    while still allowing per-file writes (Sprint 040).

    Args:
        host_dir: Repository root receiving ``.cursor/``.
        nucleus: When True, rewrite ``@.agents/`` paths for the nucleus layout.
        profile_dir: Project-family profile pack to render alongside the core
            bridge (`D2`, `F-049-1`). Before this parameter existed, a host
            running ``--target cursor`` with ``--profile``/``--profile-path``
            silently dropped the profile: exit ``0``, no error, zero profile
            artifacts anywhere. ``agents/`` and ``rules/`` are rendered into
            ``.cursor/`` (the latter via the `D3` trigger cascade);
            ``skills/`` has no Cursor destination in this bridge and is named
            on stdout, never dropped without a trace.

    Returns:
        list[Path]: What was refused, empty when the whole mirror was handled.
            Each item is ``host_dir`` joined with the path of the component that
            stopped a write or delete: ``.cursor``, one of its subdirectories
            (a link, or not a directory) or a single destination file (a link or
            not a regular file). Each appears once, in order of first refusal;
            nothing is written or deleted through it, and the rest of the mirror
            is written.

    Raises:
        PermissionError: Re-raised with a stable prefix
            ``bridge: permission denied on .cursor`` when a write/unlink fails.
        ProfileRuleTriggerError: A profile rule has neither a
            ``rule_triggers.json`` entry nor its own ``description``/``globs``
            frontmatter (`D3`).
    """
    cursor_dir = host_dir / ".cursor"
    _REFUSED.clear()
    try:
        command_names = _write_commands(cursor_dir, nucleus=nucleus)
        rule_names = _write_rules(cursor_dir)
        _write_constitution(cursor_dir, nucleus=nucleus)
        _write_chat_title_rule(cursor_dir)
        rule_names |= {CONSTITUTION_RULE, CHAT_TITLE_RULE}
        agent_names = _write_agents(cursor_dir)
        if profile_dir is not None:
            agent_names |= _write_agents(cursor_dir, agents_src=profile_dir / "agents")
            rule_names |= _write_profile_rules(cursor_dir, profile_dir)
        _write_mcp(cursor_dir, nucleus=nucleus)
        _prune_dir(cursor_dir / "commands", expected_names=command_names, suffix=".md")
        _prune_dir(cursor_dir / "rules", expected_names=rule_names, suffix=".mdc")
        _prune_dir(cursor_dir / "agents", expected_names=agent_names, suffix=".md")
    except PermissionError as exc:
        raise PermissionError(
            f"bridge: permission denied on .cursor ({exc})"
        ) from exc
    if not _REFUSED:
        print(f"✅ Cursor bridge written under {cursor_dir}")
    if profile_dir is not None:
        skipped = _profile_skill_names(profile_dir)
        if skipped:
            print(
                "⚠️  Cursor bridge has no skills/ destination — not mirrored: "
                + ", ".join(skipped)
            )
    return list(_REFUSED)
