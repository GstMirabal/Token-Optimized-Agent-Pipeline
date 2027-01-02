"""Portable installer for the .agents bridge.

invoked_by: scripts/install.sh, start_workflow.md#bridge_check, hooks/on_init.py.

Cross-platform port of the original bash installer (install.sh is now a
thin wrapper around this). Idempotent: safe to re-run any time.

Usage:
    python3 .agents/scripts/install.py [--profile <name>] [--profile-path <path>]
        [--target claude|cursor|both]

What it does:
  1. Symlinks agents/*.md, commands/*.md and each skills/*/ that holds a
     SKILL.md into the host's .claude/ tree, so Claude Code auto-discovers them (it never reads inside a submodule).
     Falls back to copying when symlinks are unavailable (e.g. Windows without
     Developer Mode) — re-run after submodule updates to refresh copies.
     In a host, skills/graphify is not linked into .claude/skills
     (/agents:graphify reads it by path). Before linking, the Claude bridge
     removes from .claude/skills each link with the installer's own link text
     (../../.agents/skills/<entry name>) that names graphify, is broken or leads
     to a directory without SKILL.md. The directory in the framework stays. A real directory named in
     RETIRED_SKILLS is named for the human to delete, never deleted.
  2. Non-destructively merges claude/settings.hooks.json into the host's
     .claude/settings.json, and claude/mcp.json into the host's .mcp.json.
  3. Appends the constitution import (@.agents/agents.md) to the host CLAUDE.md.
  4. Appends any missing .gitignore entries for the bridge mirror (CLAUDE.md,
     .claude/agents|commands|skills, .claude/settings.local.json) and
     graphify-out/ — everything regenerated locally that must never be
     committed. .claude/settings.json itself is left trackable on purpose:
     it degrades gracefully without the submodule and must survive a fresh
     clone for SessionStart to ever bootstrap the rest. The graph-first date
     file below is ignored too; the rest of .agent_state/ is left to the host.
  5. With --profile or --profile-path: additionally links the profile's
     {agents,skills} and imports its rules. --profile resolves
     profiles/<name> inside the submodule (illustrative packs only). --profile-path
     accepts a host-controlled directory outside the submodule (RA-15 production
     profiles). The two flags are mutually exclusive.
  6. Prunes, per machine, any `sandbox.excludedCommands` line a previous
     install rendered for `with_env.py` from the host's untracked
     .claude/settings.local.json (host mode only). No exclusions are shipped:
     a command chained after any excluded entry runs unsandboxed. Other keys
     are left untouched; no change means no write. Before any write, the
     Claude bridge refuses with exit 2 when an excluded entry would survive
     the install in .claude/settings.json or .claude/settings.local.json
     (Sprint 056, D8): it names each entry and its file, and writes nothing.
  7. Marks .agents/.bridge_claude.lock and/or .agents/.bridge_cursor.lock
     (per --target) so hooks/on_init.py and start_workflow bridge_check
     can detect a deliberate submodule update and re-link automatically.

CLAUDE.md, .gitignore, identity.config.json and the lock files are writable by
the agent, so steps 3, 4 and 7 go through hooks/safe_write.py (whose docstring
states the Windows rule). A symbolic link, a hard link or anything but a regular
file that would need a write is refused with one line on stdout; a link that
already holds what is needed is left alone. The rest of the install runs, no
lock is written (so the next session retries) and the exit code is 4. A path of
the .cursor/ mirror that the Cursor bridge refuses (a link or an unexpected file
type) is reported and ends the run the same way.

The JSON files of steps 2, 4 and 6 and identity.config.json are read and written
through hooks/safe_write.py with the project root as root, so a link in any
component below that root is refused even when nothing would be written; the
line names the linked component. The exclusions of a settings file that is
refused are reported as not checked.

The three git hooks are installed before the other steps, so a later step that
fails does not leave the project without them. In a host with a Claude target they
follow the check of `sandbox.excludedCommands`, which still refuses with nothing
written. A hook that permissions keep from being written is recorded as refused;
an existing one that cannot be read is left alone with one line.

The three git hooks are written through hooks/safe_write.py with the directory
that holds `.git` as the root: a linked `.git` or `.git/hooks`, and a dangling
link at a hook name, are refused. An existing hook is left alone, a link to an
existing file included.

The bridge links, their copy fallback and the deletion of retired skill links go
through hooks/safe_write.py with the project root as root: a linked directory
below that root, or a file standing where a directory belongs, is refused and
nothing is created or deleted through it. A bridge link or its copy that
permissions deny at the destination ends the run with exit 3 and a line that names
the path; a source that cannot be read for the copy is reported and ends the run
with exit 4. The whole source of a copy is read before the copy is written, so a
source that cannot be read leaves no partial copy; a write that fails midway
leaves one (KI-066-23).

The run that first registers the graph-first hook (the project
.claude/settings.json had no `PreToolUse` command containing
graph_first_guard.py, and the write of this run adds one) also writes
`.agent_state/graph_guard_registered.json` at the project root, as
`{"registered_at": "<ISO 8601 UTC with offset>"}`. An existing file is never
changed, and no date is written for a hook that was already registered. The date
is stored before the settings are written. When it cannot be (a linked
`.agent_state` or date file, or denied permissions), that run writes the settings
without the hook, records the path as refused and ends with exit 4, so the next
run stores both. When the settings are then not written, the date this run
created is deleted. Residue: the agent can write this file.
"""
import argparse
import errno
import os
import re
import shlex
import stat
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
AGENTS_DIR = SCRIPT_DIR.parent
HOST_DIR = AGENTS_DIR.parent

# Ahead of every other entry, so a `hooks` package or a module of the same name
# on PYTHONPATH, the host's included, is not imported instead.
sys.path[:0] = [str(AGENTS_DIR), str(SCRIPT_DIR)]
import json

from _mode import is_nucleus
from install_broker import graph_home
from merge_json import RETIRED_VALUES, merge, prune_shipped_hooks

from hooks import safe_write

BRIDGE_WRITE_DENIED = 3
EXCLUSION_REFUSED = 2
HOST_FILE_REFUSED = 4
REPLACE_REMEDY = "Replace it with a real file or directory and run the installer again."
# Destinations refused during this run, in order, each once.
REFUSED_HOST_FILES: list[Path] = []
# What the exit 3 line and the exit 2 refusal propose to run again: main() stores
# the target and the profile option of its run.
RERUN = {"target": "claude", "options": ""}
RENDER_OWNED_RE = re.compile(r"^.+ -I .+/scripts/with_env\.py \S+$")
TRANSCRIPT_MARKER = "{{PROJECT_TRANSCRIPT_DIR}}"
TRANSCRIPT_PREFIX = "~/.claude/projects/"
# File, relative to the project root, and key of the registration date (D9).
GRAPH_GUARD_DATE_PATH = ".agent_state/graph_guard_registered.json"
GRAPH_GUARD_DATE_KEY = "registered_at"
GRAPH_GUARD_SCRIPT = "graph_first_guard.py"
# Linked directly, this skill installs unpinned packages without the
# prohibitions of commands/graphify.md (Sprint 062, S-25).
UNLINKED_SKILL = "graphify"
# Skill directory names this framework removed, renamed or no longer links.
RETIRED_SKILLS: frozenset[str] = frozenset({
    "accessibility", "autoskills-3rd", "frontend-design", "graphify",
    "nodejs-backend-patterns", "nodejs-best-practices", "seo", "skills-samples-3rd",
    "tailwind-css-patterns", "typescript-advanced-types", "vercel-composition-patterns",
    "vercel-react-best-practices", "vite",
})


def _symlink_matches(dest: Path, target: str) -> bool:
    """Whether dest is already a symlink pointing at target.

    Args:
        dest: Existing symlink to inspect.
        target: Expected relative link target.

    Returns:
        bool: True if dest's readlink equals target; False on mismatch or OSError.
    """
    try:
        return str(dest.readlink()) == target
    except OSError:
        return False


def _linked_component(dest: Path, root: Path) -> Path:
    """Names what makes a destination refused.

    Args:
        dest: Refused path below `root`.
        root: Project root; it is trusted and never named.

    Returns:
        Path: The first component below `root` that is a symbolic link or
            something other than a directory, or `dest` when none is.
    """
    walked = root
    for part in dest.relative_to(root).parts:
        walked = walked / part
        if walked.is_symlink() or (walked.exists() and not walked.is_dir()):
            return walked
    return dest


def _refuse_host_file(dest: Path, remedy: str, root: Path | None = None,
                      problem: str = "is a symbolic link, a hard link or not a regular file "
                                     "or directory") -> None:
    """Records a refused destination and prints one line for it, once.

    The line goes to stdout: at SessionStart only stdout reaches the session.

    Args:
        dest: Path that was not written.
        remedy: What the human can do about it.
        root: Project root of `dest`; when given, the linked component below it
            is recorded and named instead of `dest`.
        problem: What is wrong with `dest`, printed after its path.
    """
    if root is not None:
        dest = _linked_component(dest, root)
    if dest in REFUSED_HOST_FILES:
        return
    REFUSED_HOST_FILES.append(dest)
    print(f"🛑 Not written: {dest} {problem}. {remedy}")


def _refuse_mirror_paths(refused: list[Path]) -> None:
    """Records what the Cursor bridge refused, so the run ends as refused.

    Args:
        refused: Paths returned by `cursor_adapter.install_cursor_bridge`: each
            is a link or not the file type the mirror expects there.
    """
    for dest in refused:
        _refuse_host_file(dest, "Move it away and run the installer again; this also applies "
                                "to a file standing where a directory belongs.")


def _lines_of(dest: Path) -> list[str]:
    """Returns the lines of a host file, to decide whether a write is needed.

    Reads only, so a link is followed; nothing of the content is printed. A
    FIFO or a dangling link reads as empty and is then refused by the write.

    Args:
        dest: File to inspect.
    """
    return dest.read_text(errors="replace").splitlines() if dest.is_file() else []


def _append_to_host_file(dest: Path, addition: str, remedy: str) -> bool:
    """Appends text to a host file without following a link.

    When the file has content that does not end with a line break, and the
    addition does not start with a newline, one is inserted between them, so
    the addition never joins the last line. The existing bytes are not changed.

    Args:
        dest: File directly under a trusted directory; created when absent.
        addition: Text to add after the current content.
        remedy: What the human can do when the file is refused.

    Returns:
        bool: False when the file was refused and is unchanged.
    """
    try:
        current = safe_write.read_bytes(dest.name, root=dest.parent) or b""
        if current and not current.endswith((b"\n", b"\r")) and not addition.startswith("\n"):
            current += b"\n"
        safe_write.replace_bytes(dest.name, current + addition.encode("utf-8"), root=dest.parent)
    except safe_write.Refused:
        _refuse_host_file(dest, remedy)
        return False
    return True


def _report_taken(dest: Path, target: str) -> None:
    """Says why a bridge link was not created over an existing entry.

    A link that already holds `target` is left without a line.

    Args:
        dest: Existing entry, below directories that are not links.
        target: Text the bridge link would hold.
    """
    if not dest.is_symlink():
        print(f"⚠️  Skipping {dest}: already exists and is not our symlink.")
    elif not _symlink_matches(dest, target):
        print(f"⚠️  Skipping {dest}: exists as a different symlink.")


class _SourceDenied(Exception):
    """Permissions keep the source of a bridge copy from being read."""


def _read_source(source: Path) -> dict[str, object] | tuple[bytes, int]:
    """Reads the whole source of a copy, before anything of it is written.

    Links inside `source` are followed. Only regular files are opened.

    Args:
        source: File or directory to copy.

    Returns:
        dict[str, object] | tuple[bytes, int]: For a directory, what this
            function returns for each child, by name; for a regular file, its
            content and its permission bits.

    Raises:
        _SourceDenied: Permissions deny a read; it carries the path that was
            being read.
        OSError: A path is neither a regular file nor a directory, or a read
            fails for another reason.
    """
    try:
        if source.is_dir():
            return {child.name: _read_source(child) for child in sorted(source.iterdir())}
        mode = source.stat().st_mode
        if not stat.S_ISREG(mode):
            raise OSError(errno.EINVAL, "not a regular file", str(source))
        return source.read_bytes(), mode & 0o777
    except PermissionError as exc:
        raise _SourceDenied(source) from exc


def _copy_below_root(found: dict[str, object] | tuple[bytes, int], dest: Path,
                     root: Path) -> None:
    """Writes what `_read_source` returned to dest without following a link below root.

    A file gets the permission bits of its source; a directory does not, and no
    timestamp is kept.

    Args:
        found: Return value of `_read_source` for the source of the copy.
        dest: Absent path below `root`.
        root: Project root.

    Raises:
        safe_write.Refused: A component of the destination is refused.
        OSError: A write fails. A write that fails midway leaves a partial copy
            (KI-066-23).
    """
    if isinstance(found, dict):
        safe_write.make_directory(dest.relative_to(root), root=root)
        for name, child in found.items():
            _copy_below_root(child, dest / name, root)
        return
    data, mode = found
    safe_write.replace_bytes(dest.relative_to(root), data, root=root, mode=mode)


def link_one(target: str, dest: Path, root: Path) -> None:
    """Creates dest as a relative symlink to target, never clobbering host content.

    Where a link cannot be created, `target` is copied instead. A refused
    destination is recorded and printed, and is never copied to. A source that
    permissions keep from being read is recorded and printed too, and nothing of
    it is copied.

    Args:
        target: Link text, relative to the directory of dest.
        dest: Bridge path below `root`.
        root: Project root; no link below it is followed to write.

    Raises:
        SystemExit: With BRIDGE_WRITE_DENIED when permissions deny the link or
            its copy at the destination.
        OSError: The link or its copy fails for another reason.
    """
    try:
        # Before any look at dest: a linked parent would answer for it.
        safe_write.make_directory(dest.parent.relative_to(root), root=root)
        if dest.is_symlink() or dest.exists():
            _report_taken(dest, target)
            return
        try:
            safe_write.make_link(dest.relative_to(root), target, root=root)
            print(f"✅ Linked {dest} -> {target}")
        except FileExistsError:
            _report_taken(dest, target)
        except safe_write.Refused:
            raise
        except OSError:
            # Windows without Developer Mode: degrade to a copy. The source is
            # normalised as text; no directory of dest.parent is a link.
            found = _read_source(Path(os.path.normpath(dest.parent / target)))
            _copy_below_root(found, dest, root)
            print(f"✅ Copied (no symlink support) {dest}")
    except safe_write.Refused:
        _refuse_host_file(dest.parent, REPLACE_REMEDY, root)
    except PermissionError as exc:
        _report_write_denied(dest)
        raise SystemExit(BRIDGE_WRITE_DENIED) from exc
    except _SourceDenied as exc:
        _refuse_host_file(dest, "Correct the permissions of the source and run the installer "
                                "again.",
                          problem=f"cannot be copied: its source {exc.args[0]} cannot be read "
                                  "(permission denied)")


def _is_retired_link(entry: Path) -> bool:
    """Whether a host skill symlink is one the installer wrote and must remove.

    Ownership is judged on the link text alone: only
    `../../.agents/skills/<entry name>`, the text the installer writes, counts.

    Args:
        entry: Symlink directly under the host's `.claude/skills`.

    Returns:
        bool: True for such a link when it names UNLINKED_SKILL or its target
            holds no SKILL.md (a broken link included).

    Raises:
        OSError: When the link cannot be read.
    """
    written = f"../../.agents/skills/{entry.name}"
    if os.readlink(entry).replace(os.sep, "/") != written:
        return False
    return entry.name == UNLINKED_SKILL or not (entry / "SKILL.md").is_file()


def _remove_retired_link(entry: Path, root: Path) -> None:
    """Remove entry when it is a retired installer link; report a failure.

    A failure is printed to stderr and does not stop the install or change its
    exit code.

    Args:
        entry: Symlink directly under the host's `.claude/skills`.
        root: Project root; the delete follows no link below it.
    """
    try:
        if not _is_retired_link(entry):
            return
        if not safe_write.delete_file(entry.relative_to(root), root=root):
            return
    except OSError as exc:
        print(f"⚠️  Could not remove retired skill link {entry}: {type(exc).__name__}: {exc}. "
              "Delete it by hand.", file=sys.stderr)
        return
    print(f"🧹 Removed retired skill link {entry}")


def _clean_skill_entry(entry: Path, root: Path) -> None:
    """Remove a retired link, or name a real directory with a retired name.

    Args:
        entry: Direct child of the host's `.claude/skills`.
        root: Project root.
    """
    if entry.is_symlink():
        _remove_retired_link(entry, root)
        return
    if entry.is_dir() and entry.name in RETIRED_SKILLS:
        print(f"⚠️  {entry} has the name of a skill this framework no longer installs. "
              "Delete it if it is a copy made by this installer; keep it if it is your "
              "own. Nothing was deleted.")


def remove_retired_skills(skills_dir: Path, root: Path | None = None) -> None:
    """Clean the host's `.claude/skills` of skills the installer no longer links.

    Symlinks are removed per `_is_retired_link`. A real directory named in
    RETIRED_SKILLS may be a copy (platform without symlinks) or the host's own,
    so it is only named. Nothing is done when skills_dir is absent or resolves
    into the framework checkout, where nothing may be deleted. A linked
    component below root, or a file in the place of a directory, is refused
    before anything behind it is read.

    Args:
        skills_dir: The host's `.claude/skills` path.
        root: Project root; by default the directory two levels above
            skills_dir, the one that holds `.claude`.
    """
    root = root or skills_dir.parent.parent
    blocking = _linked_component(skills_dir, root)
    if blocking != skills_dir or skills_dir.is_symlink() or skills_dir.is_file():
        _refuse_host_file(blocking, REPLACE_REMEDY)
        return
    if not skills_dir.is_dir():
        return
    real = skills_dir.resolve()
    if any(path.samefile(AGENTS_DIR) for path in (real, *real.parents)):
        return
    for entry in sorted(skills_dir.iterdir()):
        _clean_skill_entry(entry, root)


def install_command(target: str, nucleus: bool) -> str:
    """The exact command a human runs outside the sandbox to install a target.

    Args:
        target: Bridge target (`claude`, `cursor` or `both`).
        nucleus: True in nucleus mode, False in a host (submodule) checkout.

    Returns:
        str: `python3 scripts/install.py --target <t>` in the nucleus,
        `python3 .agents/scripts/install.py --target <t>` in a host.
    """
    prefix = "" if nucleus else ".agents/"
    return f"python3 {prefix}scripts/install.py --target {target}"


def _remember_run(args: argparse.Namespace) -> None:
    """Stores in RERUN what a command has to repeat to do this run again.

    The profile value is kept as given: a relative path is resolved against the
    host directory in the repeated run too.

    Args:
        args: Parsed CLI arguments.
    """
    chosen = (("--profile", args.profile), ("--profile-path", args.profile_path))
    RERUN.update(target=args.target, options="".join(
        f" {flag}={shlex.quote(value)}" for flag, value in chosen if value))


def _report_write_denied(dest: Path) -> None:
    """Print the one-line advisory for a denied bridge write to stderr.

    Args:
        dest: Path whose write was refused; shown relative to the host directory when possible.
    """
    try:
        shown = dest.relative_to(HOST_DIR)
    except ValueError:
        shown = dest
    print(
        f"⚠️  PermissionError: cannot write {shown} (agent sandbox protects it). "
        f"Run `{install_command(RERUN['target'], is_nucleus())}{RERUN['options']}` "
        "outside the sandbox.",
        file=sys.stderr,
    )


def _read_json(dest: Path, root: Path) -> tuple[bool, object]:
    """Read a JSON file below the project root without following a link.

    Args:
        dest: JSON file below `root`.
        root: Project root the walk starts from.

    Returns:
        tuple[bool, object]: (True, parsed value), with an empty dict for an
            absent file; (False, None) when the path is refused, which is
            recorded and printed. A refused file is not an absent one.
    """
    try:
        raw = safe_write.read_bytes(dest.relative_to(root), root=root)
    except safe_write.Refused:
        _refuse_host_file(dest, REPLACE_REMEDY, root)
        return False, None
    return True, {} if raw is None else json.loads(raw)


def _refuse_denied_file(dest: Path) -> None:
    """Records a destination that permissions keep the run from storing.

    Args:
        dest: Path that was not written.
    """
    _refuse_host_file(dest, "Correct its permissions or those of its directory and run "
                            "the installer again.",
                      problem="cannot be read or written (permission denied)")


def _write_json(dest: Path, data: dict, root: Path, *, denied_exits: bool = True) -> bool:
    """Write data to dest as JSON without following a link below root.

    `safe_write.replace_bytes` would replace a file that has no write
    permission, so such a file is treated as a denied write first.

    Args:
        dest: Settings file to create or overwrite.
        data: JSON-serialisable mapping to store.
        root: Project root of dest; created when absent.
        denied_exits: When False, a write denied by permissions is recorded as a
            refused file and the run goes on.

    Returns:
        bool: False when the file was not written, which is recorded and printed.

    Raises:
        SystemExit: With BRIDGE_WRITE_DENIED when the write is refused by
            permissions and `denied_exits` is True; any other OSError propagates
            unchanged.
    """
    content = (json.dumps(data, indent=2) + "\n").encode("utf-8")
    try:
        root.mkdir(parents=True, exist_ok=True)
        relative = dest.relative_to(root)
        if safe_write.read_bytes(relative, root=root) is not None and not os.access(dest, os.W_OK):
            raise PermissionError(errno.EACCES, os.strerror(errno.EACCES), str(dest))
        safe_write.replace_bytes(relative, content, root=root)
    except safe_write.Refused:
        _refuse_host_file(dest, REPLACE_REMEDY, root)
        return False
    except OSError as exc:
        if not isinstance(exc, PermissionError) and exc.errno not in (errno.EPERM, errno.EACCES):
            raise
        if not denied_exits:
            _refuse_denied_file(dest)
            return False
        _report_write_denied(dest)
        raise SystemExit(BRIDGE_WRITE_DENIED) from exc
    return True


def encode_project_dir(root: Path) -> str:
    """Encode a project root the way Claude Code names its project directory.

    Every character that is not an ASCII letter or digit becomes `-`, one dash
    per UTF-16 code unit (the unit of the JavaScript `[^a-zA-Z0-9]` replace),
    so `/srv/dev/.agents` becomes `-srv-dev--agents`.

    Evidence (measured): the memory directory of a session started in
    `/Users/<user>/Developer/.agents` is `~/.claude/projects/-Users-<user>-Developer--agents/`,
    which fits the rule for `/` and `.`. Not measured: `_`, spaces and non-ASCII
    characters against a real Claude Code directory (the sandbox denies listing
    `~/.claude/projects`), and the truncation with a hash suffix that Claude Code
    is reported to apply to paths longer than about 200 characters; for such a
    path the rendered entry may open no directory, and the failure shows as
    `session_cost.py` reporting `measurable: false`. The path is taken as given
    (no symlink resolution beyond what the caller passes).

    Args:
        root: Absolute project root being installed.

    Returns:
        str: The encoded directory name.
    """
    return "".join(
        ch if ch.isascii() and ch.isalnum() else "-" * (len(ch.encode("utf-16-le")) // 2)
        for ch in str(root))


def transcript_dir(root: Path) -> str:
    """Return the `~/` form of a project's Claude Code transcript directory.

    Args:
        root: Absolute project root (host root for a host, nucleus root for the nucleus).

    Returns:
        str: `~/.claude/projects/<encoded>`; no absolute home path is written.
    """
    return TRANSCRIPT_PREFIX + encode_project_dir(root)


def render_transcript_marker(node: object, rendered: str) -> object:
    """Replace the transcript marker in every string of a JSON tree.

    Args:
        node: Parsed JSON value (dict, list, str or scalar); not mutated.
        rendered: Value that replaces `TRANSCRIPT_MARKER`.

    Returns:
        object: A new tree with the marker replaced.
    """
    if isinstance(node, str):
        return node.replace(TRANSCRIPT_MARKER, rendered)
    if isinstance(node, list):
        return [render_transcript_marker(item, rendered) for item in node]
    if isinstance(node, dict):
        return {k: render_transcript_marker(v, rendered) for k, v in node.items()}
    return node


def prune_stale_transcript_entries(data: dict, rendered: str) -> None:
    """Drop transcript `allowRead` entries other than the rendered one.

    An entry under `~/.claude/projects/` left by an install from another path,
    or an unrendered marker, would keep another project's transcript readable
    (ADR-0027 D5); `sandbox.filesystem.allowRead` entries of that shape are
    nucleus-owned and replaced by the current one.

    Args:
        data: Merged settings dict, mutated in place.
        rendered: The current project's rendered transcript entry.
    """
    sandbox = data.get("sandbox")
    fs = sandbox.get("filesystem") if isinstance(sandbox, dict) else None
    allow = fs.get("allowRead") if isinstance(fs, dict) else None
    if not isinstance(allow, list):
        return
    allow[:] = [e for e in allow if not (
        isinstance(e, str) and e != rendered
        and (e.startswith(TRANSCRIPT_PREFIX) or TRANSCRIPT_MARKER in e))]


def assert_marker_rendered(data: dict, dest: Path) -> None:
    """Fail closed when the transcript marker would remain in a written file.

    Args:
        data: Settings dict about to be written to dest.
        dest: Settings file the dict is destined for.

    Raises:
        SystemExit: Non-zero with one stderr line when the marker is present.
    """
    if TRANSCRIPT_MARKER in json.dumps(data):
        raise SystemExit(f"🛑 {dest}: {TRANSCRIPT_MARKER} would remain unrendered; "
                         "nothing written.")


# Settings keys a past template shipped and the current one does not (Q-26,
# ADR-0030): `merge_json.merge` only adds, so these are removed by key path.
RETIRED_KEYS: tuple[tuple[str, str], ...] = (("permissions", "disableAutoMode"),)


def _drop_unrestricted_auto(dest: dict, template: dict) -> bool:
    """Remove `permissions.defaultMode: "auto"` held next to `disableAutoMode`.

    Removing `disableAutoMode` alone would leave that mode without its
    restriction (D6). Without `disableAutoMode`, or with a template that ships
    either key, dest is left unchanged.

    Args:
        dest: Destination settings dict, mutated in place; it must still hold
            `disableAutoMode`.
        template: Template dict about to be merged.

    Returns:
        bool: True when `defaultMode` was removed.
    """
    held = dest.get("permissions")
    shipped = template.get("permissions")
    if not isinstance(held, dict) or "disableAutoMode" not in held:
        return False
    if isinstance(shipped, dict) and ("disableAutoMode" in shipped or "defaultMode" in shipped):
        return False
    if held.get("defaultMode") != "auto":
        return False
    del held["defaultMode"]
    return True


def _report_auto_removed(dest: Path) -> None:
    """Print that the write of dest removed `permissions.defaultMode: "auto"`.

    Args:
        dest: Settings file that was written.
    """
    print(f'🧹 Removed permissions.defaultMode "auto" from {dest}: the retired key '
          "permissions.disableAutoMode, removed with it, restricted that mode.")


def prune_retired_keys(dest: dict, template: dict) -> bool:
    """Remove each retired key from dest when the template no longer carries it.

    Only the key paths in `RETIRED_KEYS` are touched, plus the `defaultMode`
    that `_drop_unrestricted_auto` states; a destination without the key, or a
    parent that is not an object, is left unchanged. Nothing is printed, so a
    caller that only compares stays silent.

    Args:
        dest: Destination settings dict, mutated in place.
        template: Template dict about to be merged; a retired key it still
            ships is kept.

    Returns:
        bool: True when `defaultMode: "auto"` was removed too.
    """
    removed_auto = _drop_unrestricted_auto(dest, template)
    for parent, key in RETIRED_KEYS:
        target = dest.get(parent)
        shipped = template.get(parent)
        if isinstance(shipped, dict) and key in shipped:
            continue
        if isinstance(target, dict):
            target.pop(key, None)
    return removed_auto


def _graph_guard_commands(settings: object) -> list[str]:
    """List the `PreToolUse` commands of settings that run the graph-first hook.

    Same definition as `guard_line` of scripts/check_graph_usage.py.

    Args:
        settings: Parsed `.claude/settings.json`; any shape is accepted.

    Returns:
        list[str]: The commands that contain GRAPH_GUARD_SCRIPT.
    """
    hooks = settings.get("hooks") if isinstance(settings, dict) else None
    groups = hooks.get("PreToolUse") if isinstance(hooks, dict) else None
    inner = [g.get("hooks") for g in groups if isinstance(g, dict)] \
        if isinstance(groups, list) else []
    commands = [h.get("command") for item in inner if isinstance(item, list)
                for h in item if isinstance(h, dict)]
    return [c for c in commands if isinstance(c, str) and GRAPH_GUARD_SCRIPT in c]


def _runs_graph_guard(settings: object) -> bool:
    """Tell whether settings register the graph-first hook.

    Args:
        settings: Parsed `.claude/settings.json`; any shape is accepted.

    Returns:
        bool: True when a `PreToolUse` command contains GRAPH_GUARD_SCRIPT.
    """
    return bool(_graph_guard_commands(settings))


def _leave_guard_out(before: dict, merged: dict) -> None:
    """Remove from merged the graph-first hook that this run was to register.

    Args:
        before: Settings as read; they do not register the hook.
        merged: Settings about to be written, mutated in place.
    """
    guards = [{"command": command} for command in _graph_guard_commands(merged)]
    prune_shipped_hooks(merged, {"hooks": {"PreToolUse": [{"hooks": guards}]}})
    if "hooks" not in before and not merged.get("hooks"):
        merged.pop("hooks", None)


def _record_guard_date(root: Path) -> bool | None:
    """Store the date of the first registration of the graph-first hook (D9).

    An existing file is left as it is, whatever it holds. A path that is refused
    or denied by permissions is recorded and printed.

    Args:
        root: Project root.

    Returns:
        bool | None: True when this call created the file, False when it was
            already there, None when the date cannot be stored.
    """
    dest = root / GRAPH_GUARD_DATE_PATH
    try:
        if safe_write.read_bytes(GRAPH_GUARD_DATE_PATH, root=root) is not None:
            return False
    except safe_write.Refused:
        _refuse_host_file(dest, REPLACE_REMEDY, root)
        return None
    except PermissionError:
        _refuse_denied_file(dest)
        return None
    now = datetime.now(timezone.utc).isoformat()
    if not _write_json(dest, {GRAPH_GUARD_DATE_KEY: now}, root, denied_exits=False):
        return None
    print(f"✅ Recorded the graph-first hook registration date -> {dest}")
    return True


def _discard_guard_date(root: Path) -> None:
    """Delete the date this run created for a hook it did not register.

    A failure is printed to stderr, so the error of the settings write is kept.

    Args:
        root: Project root.
    """
    try:
        safe_write.delete_file(GRAPH_GUARD_DATE_PATH, root=root)
    except OSError as exc:
        print(f"⚠️  Could not delete {root / GRAPH_GUARD_DATE_PATH}: {type(exc).__name__}: "
              f"{exc}. Delete it by hand.", file=sys.stderr)


def _write_settings(root: Path, dest: Path, before: dict, merged: dict, *,
                    skip_unchanged: bool = False) -> bool:
    """Write merged settings; store the graph-first hook date before them (D9).

    When this write would register the hook for the first time and its date
    cannot be stored, the hook is left out of what is written.

    Args:
        root: Project root.
        dest: Settings file below root.
        before: Settings as read from dest.
        merged: Settings to write; may lose the graph-first hook.
        skip_unchanged: When True, settings equal to `before` are not written.

    Returns:
        bool: True when dest was written.

    Raises:
        SystemExit: As `_write_json` raises it.
    """
    dated = None
    if not _runs_graph_guard(before) and _runs_graph_guard(merged):
        dated = _record_guard_date(root)
        if dated is None:
            _leave_guard_out(before, merged)
            print(f"⚠️  The graph-first hook is not registered in {dest}: its registration "
                  "date cannot be stored.")
    if skip_unchanged and merged == before:
        return False
    written = False
    try:
        written = _write_json(dest, merged, root)
    finally:
        if dated and not written:
            _discard_guard_date(root)
    return written


def merge_into(template: Path, dest: Path, project_root: Path | None = None) -> None:
    """Merge a JSON template into dest without clobbering existing keys.

    The `{{PROJECT_TRANSCRIPT_DIR}}` marker is rendered for `project_root`
    (default: the root two levels above dest, i.e. the project holding
    `.claude/settings.json`), stale transcript entries are pruned and an
    unrendered marker aborts the write. A refused dest is recorded and left.
    A write that first registers the graph-first hook stores its date first, as
    `_write_settings` does.

    Args:
        template: Template JSON file shipped by the framework.
        dest: Settings file to create or update.
        project_root: Project root whose transcript directory is rendered, and
            the root below which dest is read and written without following
            a link.

    Raises:
        SystemExit: With BRIDGE_WRITE_DENIED when the write is refused by
            permissions, or non-zero when the marker would remain; any other
            OSError propagates unchanged.
    """
    root = project_root or dest.parent.parent
    rendered = transcript_dir(root)
    template_data = render_transcript_marker(json.loads(template.read_text()), rendered)
    readable, dest_data = _read_json(dest, root)
    if not readable:
        return
    before = json.loads(json.dumps(dest_data))
    removed_auto = prune_retired_keys(dest_data, template_data)
    merged = merge(dest_data, template_data)
    prune_stale_transcript_entries(merged, rendered)
    assert_marker_rendered(merged, dest)
    if _write_settings(root, dest, before, merged):
        print(f"✅ Merged {template} -> {dest}")
        if removed_auto:
            _report_auto_removed(dest)


def prune_rendered_exclusions(host_dir: Path) -> None:
    """Remove with_env exclusion lines of the rendered shape from settings.

    The framework ships no `sandbox.excludedCommands`: a command chained
    after any excluded entry runs unsandboxed. Every string entry shaped
    `<interpreter> -I <path>/scripts/with_env.py <name>` (RENDER_OWNED_RE,
    anchored on that suffix; interpreter and path may contain spaces) is
    removed. That covers lines rendered by an earlier install and also a
    host-written `python3 -I .agents/scripts/with_env.py <name>` line; the
    pruning of the latter is the safe direction, since it is the same escape.
    Every other key and entry, including other host exclusions and the
    rendered write-denies, is left untouched. No file, a root JSON value
    that is not an object, or nothing to prune means no write. A refused path
    is recorded and left.

    Args:
        host_dir: Host root holding `.claude/settings.local.json`.

    Raises:
        SystemExit: With BRIDGE_WRITE_DENIED when the write is refused.
    """
    dest = host_dir / ".claude" / "settings.local.json"
    _, data = _read_json(dest, host_dir)
    if not isinstance(data, dict):
        return
    sandbox = data.get("sandbox")
    current = sandbox.get("excludedCommands") if isinstance(sandbox, dict) else None
    if not isinstance(current, list):
        return
    kept = [c for c in current if not (isinstance(c, str) and RENDER_OWNED_RE.match(c))]
    pruned = len(current) - len(kept)
    if pruned == 0:
        return
    if kept:
        sandbox["excludedCommands"] = kept
    else:
        del sandbox["excludedCommands"]
    if _write_json(dest, data, host_dir):
        print(f"✅ Pruned {pruned} rendered with_env exclusion(s) -> {dest}")


def _excluded_commands(dest: Path) -> list:
    """Return the sandbox.excludedCommands list of a settings file.

    Args:
        dest: Settings JSON file to read, in the `.claude/` of the project.

    Returns:
        list: The entries, or an empty list when the file, the `sandbox`
            object or the list is absent, or the root is not an object. A
            refused file also gives an empty list, after a line that says its
            exclusions were not checked.
    """
    readable, data = _read_json(dest, dest.parent.parent)
    if not readable:
        print(f"⚠️  Not checked: the sandbox.excludedCommands entries of {dest}, which "
              "cannot be read without following a link.")
        return []
    sandbox = data.get("sandbox") if isinstance(data, dict) else None
    current = sandbox.get("excludedCommands") if isinstance(sandbox, dict) else None
    return current if isinstance(current, list) else []


def surviving_exclusions(host_dir: Path) -> list[tuple[str, object]]:
    """List the excludedCommands entries the install would leave in place.

    In `.claude/settings.json` the merge prunes only the values retired from
    earlier templates (`merge_json.RETIRED_VALUES`); in
    `.claude/settings.local.json` `prune_rendered_exclusions` removes only
    render-owned lines (RENDER_OWNED_RE). Every other entry survives, and any
    surviving entry is an escape: a command chained after it runs unsandboxed
    (`N1`). Reads only; writes nothing. A refused file contributes no entry and
    is recorded, so the run does not end as installed.

    Args:
        host_dir: Host root holding the `.claude/` settings files.

    Returns:
        list[tuple[str, object]]: (relative file path, entry) pairs, in file order.
    """
    retired = RETIRED_VALUES["sandbox.excludedCommands"]
    found: list[tuple[str, object]] = []
    for entry in _excluded_commands(host_dir / ".claude" / "settings.json"):
        if not (isinstance(entry, str) and entry in retired):
            found.append((".claude/settings.json", entry))
    for entry in _excluded_commands(host_dir / ".claude" / "settings.local.json"):
        if not (isinstance(entry, str) and RENDER_OWNED_RE.match(entry)):
            found.append((".claude/settings.local.json", entry))
    return found


def report_surviving_exclusions(found: list[tuple[str, object]]) -> None:
    """Print the refusal for host-owned excludedCommands entries to stderr.

    Args:
        found: (relative file path, entry) pairs from surviving_exclusions.
    """
    print("🛑 Install refused: the host's Claude Code settings carry "
          "sandbox.excludedCommands entries.", file=sys.stderr)
    for rel, entry in found:
        print(f"   - {rel}: {json.dumps(entry)}", file=sys.stderr)
    print("   Reason: any excluded entry is an escape. A command chained after it runs "
          "wholly unsandboxed (N1; rules/project_topology.md section 4, "
          "\"Excluded commands\" row). No entry may be added, by the framework or by a host.",
          file=sys.stderr)
    print(f"   Fix: remove each entry listed above from the file named, then re-run "
          f"`{install_command(RERUN['target'], False)}{RERUN['options']}`. "
          "Nothing was written.", file=sys.stderr)


USER_ADVICE_RE = re.compile(r"`(cp ~/\.claude/settings\.json [^`]*\.sandbox\.network\.strictAllowlist[^`]*)`")


def user_settings_path() -> Path:
    """Return the user-scope Claude settings path (patched by tests).

    Returns:
        Path: `~/.claude/settings.json` under the current home directory.
    """
    return Path.home() / ".claude" / "settings.json"


def read_base_advice() -> tuple[list[str], str]:
    """Parse the base domain list and the jq command from the topology rule.

    The rule file is the single source (`rules/project_topology.md` section 5);
    nothing is duplicated here.

    Returns:
        tuple[list[str], str]: (base domains, backup-and-jq command); ([], "")
        when the rule file or its command line is absent.
    """
    try:
        text = (AGENTS_DIR / "rules" / "project_topology.md").read_text(encoding="utf-8")
    except OSError:
        return [], ""
    match = USER_ADVICE_RE.search(text)
    if not match:
        return [], ""
    command = match.group(1)
    listed = command.split("+ [", 1)[-1].split("]", 1)[0]
    return re.findall(r'"([^"]+)"', listed), command


def _user_network(path: Path) -> tuple[dict, str]:
    """Read the user-scope sandbox.network block read-only.

    Args:
        path: User settings file; never created or modified.

    Returns:
        tuple[dict, str]: (network block, warning); the block is empty and the
        warning set when the file is unreadable or malformed. A missing file
        yields an empty block and no warning.
    """
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {}, ""
    except (OSError, UnicodeDecodeError):
        return {}, f"{path} is unreadable"
    except ValueError:
        return {}, f"{path} is malformed JSON"
    sandbox = data.get("sandbox") if isinstance(data, dict) else None
    network = sandbox.get("network") if isinstance(sandbox, dict) else None
    return (network if isinstance(network, dict) else {}), ""


def advise_user_sandbox() -> None:
    """Print the jq command when the user-scope sandbox allowlist is incomplete.

    Advisory only: it never writes the user file and never changes the exit
    code of the install. Complete settings print nothing. This is a fault
    boundary: any Exception from the check becomes a one-line warning.
    """
    try:
        _advise_user_sandbox()
    except Exception as exc:  # noqa: BLE001 - fault boundary: advisory never changes the exit code
        print(f"⚠️  User-scope sandbox check failed for {user_settings_path()}: "
              f"{type(exc).__name__}: {exc}; install exit code unchanged.", file=sys.stderr)


def _advise_user_sandbox() -> None:
    """Run the user-scope sandbox check; may raise on malformed settings content."""
    base, command = read_base_advice()
    if not command:
        print("⚠️  Could not read the base allowlist from rules/project_topology.md; "
              "user-scope sandbox check skipped.", file=sys.stderr)
        return
    network, warning = _user_network(user_settings_path())
    if warning:
        print(f"⚠️  {warning}; treating the user-scope sandbox as unconfigured.", file=sys.stderr)
    listed = network.get("allowedDomains")
    present = set(listed) if isinstance(listed, list) else set()
    missing = [d for d in base if d not in present]
    if network.get("strictAllowlist") is True and not missing:
        return
    if network.get("strictAllowlist") is not True:
        print("ℹ️  User-scope sandbox: sandbox.network.strictAllowlist is not true.")
    if missing:
        print(f"ℹ️  User-scope sandbox: allowedDomains is missing {', '.join(missing)}.")
    print("   Advisory only (install exit code unchanged). Run, then see "
          "rules/project_topology.md section 5:")
    print(f"   {command}")


def add_claude_import(import_line: str) -> None:
    """Appends an import line to the host CLAUDE.md when it is missing.

    Args:
        import_line: The whole line, for example `@.agents/agents.md`.
    """
    claude_md = HOST_DIR / "CLAUDE.md"
    if import_line in _lines_of(claude_md):
        return
    remedy = f"Add the line `{import_line}` to it yourself, or make it a regular file."
    if _append_to_host_file(claude_md, import_line + "\n", remedy):
        print(f"✅ Added import to CLAUDE.md: {import_line}")


# Submodule-dependent bridge mirror (regenerated by this script) and the
# graphify knowledge-graph output (regenerated by its own git hooks on every
# commit/checkout — see skills/graphify/SKILL.md "For git commit hook") must
# never be committed to the host. Found the hard way on a live host: a
# pre-existing broad `settings.json` rule silently swallowed
# .claude/settings.json (which must stay tracked — see below) while leaving
# the actual bridge mirror merely untracked-but-not-ignored, so an accidental
# `git add -A` or a plain `git clean -fd` could commit/wipe it either way;
# separately, graphify-out/ had accumulated 23MB across 20 commits with no
# pruning. `.agents`'s own .gitignore already excludes both for itself
# (nucleus_neutrality doesn't apply here — every host needs this, not just
# the nucleus), so hosts get the same hygiene automatically.
GITIGNORE_ENTRIES = [
    "/CLAUDE.md",
    "/.claude/agents/",
    "/.claude/commands/",
    "/.claude/skills/",
    "/.claude/settings.local.json",
    "/.cursor/commands/",
    "/.cursor/rules/",
    "/.cursor/agents/",
    "/.cursor/mcp.json",
    "/graphify-out/",
    f"/{GRAPH_GUARD_DATE_PATH}",
]


def ensure_gitignore_entries() -> None:
    """Appends any missing bridge/graphify entries to the host's root
    .gitignore. Idempotent: never touches or reorders existing lines, never
    removes a host's own entries (e.g. if they deliberately track
    graphify-out/ for some reason, re-running this won't fight them — it only
    adds what's absent)."""
    gitignore = HOST_DIR / ".gitignore"
    existing_lines = _lines_of(gitignore)
    missing = [e for e in GITIGNORE_ENTRIES if e not in existing_lines]
    if not missing:
        return
    separator = "\n" if existing_lines and existing_lines[-1] != "" else ""
    header = ("\n# .agents Claude/Cursor bridge + graphify output "
              "(regenerated locally, never commit)\n")
    block = separator + header + "".join(entry + "\n" for entry in missing)
    remedy = f"Add these lines to it yourself, or make it a regular file: {' '.join(missing)}"
    if not _append_to_host_file(gitignore, block, remedy):
        return
    print(f"✅ Added {len(missing)} missing .gitignore entr{'y' if len(missing) == 1 else 'ies'} "
          f"for the bridge/graphify output: {', '.join(missing)}")


def scaffold_identity_config() -> None:
    """Copies docs/standards/templates/IDENTITY_TEMPLATE.json to the host root
    as identity.config.json, but only the first time — never touches or merges
    over a host's existing copy (plain existence-guard, same criterion as
    link_one(), not a recursive merge since this is a flat file). A copy that
    permissions keep from being read is left as it is, with one line. Best-effort
    auto-fills repo_slug from `git remote get-url origin`; a missing/foreign
    remote is not a failure, it just leaves repo_slug blank for the human to
    fill in manually. This script never runs render_readme.py itself — that
    stays a deliberate, manual step for the host owner.
    """
    dest = HOST_DIR / "identity.config.json"
    try:
        if safe_write.read_bytes(dest.name, root=HOST_DIR) is not None:
            return
    except safe_write.Refused:
        _refuse_host_file(dest, REPLACE_REMEDY, HOST_DIR)
        return
    except PermissionError:
        print(f"ℹ️  {dest} cannot be read (permission denied) and was left as it is.")
        return
    template = AGENTS_DIR / "docs" / "standards" / "templates" / "IDENTITY_TEMPLATE.json"
    data = json.loads(template.read_text())

    try:
        remote_url = subprocess.run(
            ["git", "-C", str(HOST_DIR), "remote", "get-url", "origin"],
            capture_output=True, text=True, check=True,
        ).stdout.strip()
        match = re.search(r"github\.com[:/](?P<owner>[^/]+)/(?P<repo>.+?)(?:\.git)?/?$", remote_url)
        if match:
            data["repo_slug"] = f"{match.group('owner')}/{match.group('repo')}"
    except (subprocess.CalledProcessError, OSError) as exc:
        print(f"ℹ️  Could not auto-detect repo_slug from 'git remote get-url origin': {exc}")

    text = json.dumps(data, indent=2) + "\n"
    try:
        safe_write.replace_bytes(dest.name, text.encode("utf-8"), root=HOST_DIR)
    except safe_write.Refused:
        _refuse_host_file(dest, REPLACE_REMEDY, HOST_DIR)
        return
    print(f"✅ Scaffolded {dest}")
    print("📝 Fill in identity.config.json with your project's details, then run "
          "`.agents/scripts/render_readme.py` manually to generate your README — "
          "the installer never does this automatically.")


BRIDGE_LOCKS_BY_TARGET = {
    "claude": (".bridge_claude.lock",),
    "cursor": (".bridge_cursor.lock",),
    "both": (".bridge_claude.lock", ".bridge_cursor.lock"),
}


def current_submodule_commit() -> str:
    """HEAD of the .agents submodule, or ``unknown`` outside a git context."""
    try:
        return subprocess.run(
            ["git", "-C", str(AGENTS_DIR), "rev-parse", "HEAD"],
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()
    except (subprocess.CalledProcessError, OSError):
        return "unknown"


def write_bridge_locks(target: str) -> None:
    """Record the installed submodule commit in per-target lock files."""
    commit = current_submodule_commit()
    legacy_lock = AGENTS_DIR / ".claude_bridge.lock"
    if legacy_lock.exists():
        legacy_lock.unlink()
    for lock_name in BRIDGE_LOCKS_BY_TARGET[target]:
        lock_path = AGENTS_DIR / lock_name
        try:
            safe_write.replace_bytes(lock_name, (commit + "\n").encode(), root=AGENTS_DIR)
        except safe_write.Refused:
            _refuse_host_file(lock_path, "Delete it and run the installer again.")
            continue
        print(f"🔒 Bridge installed at commit {commit[:12]}. Marked {lock_path}")


NUCLEUS_SANDBOX_BLOCK: dict = {"sandbox": {"enabled": True, "autoAllowBashIfSandboxed": True}}

# Settings `env` pair that lets pip pass TLS inside the sandbox (HM A1-10). The
# certificate path is the macOS one and the failure is trustd's, so the pair is
# merged only when `sys.platform == "darwin"` (plan D59).
DARWIN_PIP_ENV: dict[str, str] = {
    "PIP_USE_DEPRECATED": "legacy-certs",
    "PIP_CERT": "/etc/ssl/cert.pem",
}

# `sandbox.filesystem.denyWrite` entries owned by the nucleus (ADR-0019 D9 A3, B5).
NUCLEUS_DENY_WRITE: tuple[str, ...] = ("./agents", "./venv_skillopt")

# Template `denyWrite` entries naming the host-side submodule; `./.agents` does
# not exist in the nucleus, so they are left out of the nucleus merge.
HOST_ONLY_DENY_WRITE: frozenset[str] = frozenset({"./.agents", "./.git/modules/.agents"})


def platform_env_block() -> dict:
    """Return the settings fragment of the platform `env` pair.

    Returns:
        `{"env": DARWIN_PIP_ENV}` copy when `sys.platform == "darwin"`, else `{}`.
    """
    return {"env": dict(DARWIN_PIP_ENV)} if sys.platform == "darwin" else {}


def merge_platform_env(dest: Path) -> None:
    """Merge the platform `env` pair into a host settings file, non-destructively.

    An `env` key the file already holds keeps its value (the shared merge leaves
    a conflicting scalar alone). On a platform other than macOS nothing is
    read or written.

    Args:
        dest: Settings file to update.

    Raises:
        SystemExit: With BRIDGE_WRITE_DENIED when the write is refused.
    """
    block = platform_env_block()
    if not block:
        return
    root = dest.parent.parent
    readable, data = _read_json(dest, root)
    if not readable:
        return
    merged = merge(json.loads(json.dumps(data)), block)
    if merged != data and _write_json(dest, merged, root):
        print(f"✅ Merged the pip env pair -> {dest}")


def nucleus_settings_block(root: Path) -> dict:
    """Build the settings fragment the nucleus bridge merges.

    Holds the sandbox flags, the `sandbox` and `permissions` keys of the
    template (minus the host-only submodule `denyWrite` paths), the nucleus
    `denyWrite` entries and the platform `env` pair. The template `hooks` block
    is never included (its paths are host-relative), with one exception: when
    `graph_first_guard.py` exists under `graph_home()` at install time, a single
    `hooks.PreToolUse` entry (matcher `Grep|Bash`) runs that copy (D31).

    Args:
        root: Nucleus root holding `claude/settings.hooks.json`.

    Returns:
        A new dict ready for `merge`.
    """
    template = render_transcript_marker(
        json.loads((root / "claude" / "settings.hooks.json").read_text()), transcript_dir(root))
    shipped = {key: template[key] for key in ("sandbox", "permissions") if key in template}
    block = merge(json.loads(json.dumps(NUCLEUS_SANDBOX_BLOCK)), json.loads(json.dumps(shipped)))
    deny_write = block["sandbox"].setdefault("filesystem", {}).setdefault("denyWrite", [])
    deny_write[:] = [e for e in deny_write if e not in HOST_ONLY_DENY_WRITE]
    deny_write.extend(e for e in NUCLEUS_DENY_WRITE if e not in deny_write)
    block = merge(block, platform_env_block())
    guard = graph_home() / "graph_first_guard.py"
    if guard.is_file():
        q = shlex.quote(str(guard))
        command = f"if [ -f {q} ]; then python3 -I {q}; fi"
        block["hooks"] = {"PreToolUse": [
            {"matcher": "Grep|Bash", "hooks": [{"type": "command", "command": command}]}]}
    return block


def _write_nucleus_settings(root: Path, dest: Path, data: object) -> None:
    """Merge the nucleus block into the settings read from dest, and write it.

    Args:
        root: Nucleus root.
        dest: `.claude/settings.json` below root.
        data: Parsed content of dest, or an empty dict when it is absent.

    Raises:
        SystemExit: Non-zero with a message when the file root, its `sandbox`
            value or its `permissions` value is present and not an object;
            nothing is written.
    """
    bad_key = isinstance(data, dict) and any(
        k in data and not isinstance(data[k], dict) for k in ("sandbox", "permissions", "env"))
    if not isinstance(data, dict) or bad_key:
        raise SystemExit(f"🛑 {dest}: the root or its `sandbox`, `permissions` or `env` value is "
                         "not a JSON object; refusing to overwrite it. "
                         "Fix the file and re-run the installer.")
    before = json.loads(json.dumps(data))
    block = nucleus_settings_block(root)
    removed_auto = prune_retired_keys(data, block)
    merged = merge(data, block)
    prune_stale_transcript_entries(merged, transcript_dir(root))
    assert_marker_rendered(merged, dest)
    if _write_settings(root, dest, before, merged, skip_unchanged=True):
        print(f"✅ Merged the nucleus settings block -> {dest}")
        if removed_auto:
            _report_auto_removed(dest)


def merge_nucleus_sandbox(root: Path) -> None:
    """Merge the nucleus settings block into `.claude/settings.json`.

    Writes the fragment of `nucleus_settings_block` (D12, plan D59): no hook
    except the installed graph-first guard (D31), and no `sandbox.excludedCommands`. Existing keys are kept, retired entries are
    pruned by the shared merge, and a second run changes nothing. A refused
    settings.json is recorded and left, and the exclusions of
    settings.local.json are still pruned.

    Args:
        root: Nucleus root holding `.claude/settings.json`.

    Raises:
        SystemExit: As `_write_nucleus_settings` and `_write_json` raise it.
    """
    dest = root / ".claude" / "settings.json"
    readable, data = _read_json(dest, root)
    if readable:
        _write_nucleus_settings(root, dest, data)
    prune_rendered_exclusions(root)


def install_nucleus_bridge() -> int:
    """Minimal self-bridge for the nucleus repo itself: commands + agents +
    constitution import + the sandbox/permissions settings block, so `/agents:*` works
    while developing the framework. No template hooks (paths are host-relative; the one exception is the
    graph-first guard entry of `nucleus_settings_block`, D31), no
    skills links, no MCP, no scaffolding — nucleus_neutrality governs
    structure, not tooling access."""
    print(f"🧬 Nucleus detected — installing minimal self-bridge into {AGENTS_DIR / '.claude'} ...")
    merge_nucleus_sandbox(AGENTS_DIR)
    for f in sorted((AGENTS_DIR / "commands").glob("*.md")):
        link_one(f"../../../commands/{f.name}",
                 AGENTS_DIR / ".claude" / "commands" / "agents" / f.name, AGENTS_DIR)
    for f in sorted((AGENTS_DIR / "agents").glob("*.md")):
        link_one(f"../../agents/{f.name}", AGENTS_DIR / ".claude" / "agents" / f.name,
                 AGENTS_DIR)
    claude_md = AGENTS_DIR / "CLAUDE.md"
    remedy = "Add the line `@agents.md` to it yourself, or make it a regular file."
    if ("@agents.md" not in _lines_of(claude_md)
            and _append_to_host_file(claude_md, "@agents.md\n", remedy)):
        print("✅ Added constitution import to nucleus CLAUDE.md")
    print("🔒 Nucleus self-bridge installed. Restart the Claude Code session to load it.")
    return 0


def _install_git_hook(hooks_dir: Path | None, name: str, body: str, marker: str,
                      advice: str, installed: str) -> None:
    """Writes one native git hook without following a link.

    The directory that holds `.git` is the root of the write. Nothing is done
    when `.git` is absent or is a file (worktree, submodule). An existing hook
    belongs to the project: it is never overwritten nor given another mode.

    Args:
        hooks_dir: The `hooks` directory of `.git`; None for the host's.
        name: Hook file name.
        body: Content of a new hook.
        marker: Text whose presence means an existing hook already calls ours.
        advice: Printed when an existing hook does not hold `marker`.
        installed: Printed after the hook is written.

    Raises:
        OSError: The hook cannot be written for a reason other than a refusal
            or denied permissions, which are recorded and printed instead.
    """
    if hooks_dir is None:
        hooks_dir = HOST_DIR / ".git" / "hooks"
    if not hooks_dir.parent.is_dir() and not hooks_dir.parent.is_symlink():
        return
    root = hooks_dir.parent.parent
    hook_path = hooks_dir / name
    try:
        safe_write.make_directory(hooks_dir.relative_to(root), root=root)
        present = hook_path.exists()
        if not present:
            safe_write.replace_bytes(hook_path.relative_to(root), body.encode("utf-8"),
                                     root=root, mode=0o755)
    except safe_write.Refused:
        _refuse_host_file(hook_path, REPLACE_REMEDY, root)
        return
    except PermissionError:
        _refuse_denied_file(hook_path)
        return
    if not present:
        print(installed)
        return
    try:
        current = hook_path.read_text(encoding="utf-8", errors="replace")
    except PermissionError:
        print(f"ℹ️  {hook_path} cannot be read (permission denied) and was left alone.")
        return
    if marker not in current:
        print(advice)


def install_git_commit_msg(
    *,
    hooks_dir: Path | None = None,
    script_path: str = ".agents/hooks/on_commit_msg.py",
) -> None:
    """Install a native commit-msg hook that runs the message gates.

    `on_commit.py` runs at pre-commit time, where the message does not yet
    exist — git has not finalised `COMMIT_EDITMSG`, so reading it there would
    test the previous commit's message. The agent path escapes this because its
    Bash command carries `-m`; a terminal or IDE commit had no message gate at
    all. `commit-msg` is the hook that does have it. It catches mistakes;
    `--no-verify` skips it.

    Same ownership rule as the pre-commit installer: an existing hook belongs
    to the project and is never overwritten.
    """
    body = (
        "#!/usr/bin/env bash\n"
        "# Installed by .agents/scripts/install.py\n"
        "#\n"
        "# Conventional Commit format, regression-test and dependency-\n"
        "# justification gates. pre-commit cannot run these: the message does\n"
        "# not exist yet at that point.\n"
        "# It catches mistakes; --no-verify skips it.\n"
        "set -euo pipefail\n"
        f"[ -f {script_path} ] || exit 0\n"
        f'exec python3 {script_path} "$1"\n'
    )

    _install_git_hook(
        hooks_dir, "commit-msg", body, "on_commit_msg.py",
        "ℹ️  A commit-msg hook already exists and was left alone. To gate "
        "commit messages too, add:\n"
        f'      python3 {script_path} "$1"',
        "🪝 Installed .git/hooks/commit-msg (runs the message gates)",
    )


def install_git_pre_commit(
    *,
    hooks_dir: Path | None = None,
    script_path: str = ".agents/hooks/on_commit.py",
) -> None:
    """Install a native pre-commit hook so a terminal commit is scanned too.

    The secret scanner also runs as a Claude Code `PreToolUse` hook, which sees
    the commits the agent makes through its Bash tool. The native hook runs when
    git runs `pre-commit`, for a commit typed in a terminal too. It catches
    mistakes; `--no-verify` skips it.

    Written only when no pre-commit hook exists. An existing one belongs to the
    project and is never overwritten; the path to add is printed instead.
    """
    body = (
        "#!/usr/bin/env bash\n"
        "# Installed by .agents/scripts/install.py\n"
        "#\n"
        "# Runs the secret scan when git runs pre-commit, for a commit typed\n"
        "# in a terminal too. It catches mistakes; --no-verify skips it.\n"
        "set -euo pipefail\n"
        f"[ -f {script_path} ] || exit 0\n"
        f"exec python3 {script_path}\n"
    )

    _install_git_hook(
        hooks_dir, "pre-commit", body, "on_commit.py",
        "ℹ️  A pre-commit hook already exists and was left alone. To scan "
        "terminal commits too, add:\n"
        f"      python3 {script_path}",
        "🪝 Installed .git/hooks/pre-commit (scans terminal commits too)",
    )


def install_git_pre_push(
    *,
    hooks_dir: Path | None = None,
    script_path: str = ".agents/hooks/on_push.py",
) -> None:
    """Install a native pre-push hook that refuses a non-fast-forward push.

    It catches mistakes; `--no-verify` skips it.
    """
    body = (
        "#!/usr/bin/env bash\n"
        "# Installed by .agents/scripts/install.py\n"
        "#\n"
        "# Blocks force-push and non-fast-forward updates. Claude Code\n"
        "# permissions.deny does not apply under Cursor.\n"
        "# It catches mistakes; --no-verify skips it.\n"
        "set -euo pipefail\n"
        f"[ -f {script_path} ] || exit 0\n"
        f'exec python3 {script_path} "$@"\n'
    )

    _install_git_hook(
        hooks_dir, "pre-push", body, "on_push.py",
        "ℹ️  A pre-push hook already exists and was left alone. To block "
        "force-push too, add:\n"
        f'      python3 {script_path} "$@"',
        "🪝 Installed .git/hooks/pre-push (refuses a non-fast-forward push)",
    )


def install_host_git_hooks() -> None:
    """Install the three native git hooks in the host repository.

    Git runs them for a commit or a push made in a terminal or in Cursor too.
    They catch mistakes; `--no-verify` skips them.
    """
    install_git_pre_commit()
    install_git_commit_msg()
    install_git_pre_push()


def install_nucleus_git_hooks() -> None:
    """Install git hooks into the nucleus repo (repo-relative hook script paths)."""
    hooks_dir = AGENTS_DIR / ".git" / "hooks"
    install_git_pre_commit(hooks_dir=hooks_dir, script_path="hooks/on_commit.py")
    install_git_commit_msg(hooks_dir=hooks_dir, script_path="hooks/on_commit_msg.py")
    install_git_pre_push(hooks_dir=hooks_dir, script_path="hooks/on_push.py")


def install_profile_from_dir(profile_dir: Path) -> None:
    """Link a profile pack's agents/skills into the host bridge and import rules."""
    profile_dir = profile_dir.resolve()
    agents_src = profile_dir / "agents"
    if agents_src.is_dir():
        for agent_file in sorted(agents_src.glob("*.md")):
            dest = HOST_DIR / ".claude" / "agents" / agent_file.name
            link_one(os.path.relpath(agent_file, dest.parent), dest, HOST_DIR)
    skills_src = profile_dir / "skills"
    if skills_src.is_dir():
        for skill_dir in sorted(p for p in skills_src.iterdir() if p.is_dir()):
            dest = HOST_DIR / ".claude" / "skills" / skill_dir.name
            link_one(os.path.relpath(skill_dir, dest.parent), dest, HOST_DIR)
    rules_src = profile_dir / "rules"
    if rules_src.is_dir():
        for rule_file in sorted(rules_src.glob("*.md")):
            import_path = os.path.relpath(rule_file, HOST_DIR)
            add_claude_import(f"@{import_path}")
    registry = profile_dir / "mcp" / "registry.json"
    if registry.exists():
        print(
            f"ℹ️  Profile MCP servers listed in {registry} "
            "— add the ones you need to .mcp.json manually (they may require API keys)."
        )


def resolve_profile_dir(profile: str | None, profile_path: str | None) -> Path | None:
    """Resolve --profile (submodule) or --profile-path (host/external) to a directory."""
    if profile and profile_path:
        print("🛑 Use only one of --profile or --profile-path.", file=sys.stderr)
        sys.exit(1)
    if profile_path:
        candidate = Path(profile_path)
        if not candidate.is_absolute():
            candidate = (HOST_DIR / candidate).resolve()
        else:
            candidate = candidate.resolve()
        if not candidate.is_dir():
            print(f"🛑 Profile path not found: {candidate}", file=sys.stderr)
            sys.exit(1)
        return candidate
    if profile:
        profile_dir = AGENTS_DIR / "profiles" / profile
        if not profile_dir.is_dir():
            print(f"🛑 Profile not found: {profile_dir}", file=sys.stderr)
            sys.exit(1)
        return profile_dir
    return None


def install_host_claude_bridge(profile_dir: Path | None) -> int:
    """Install the full Claude Code bridge into a host checkout.

    Refuses before any write when an excludedCommands entry would survive the
    install (surviving_exclusions; Sprint 056, D8). The git hooks come next,
    before every other step.

    Args:
        profile_dir: Profile pack to link after the bridge, or None.

    Returns:
        int: 0 on success, EXCLUSION_REFUSED when a host exclusion is found.
    """
    found = surviving_exclusions(HOST_DIR)
    if found:
        report_surviving_exclusions(found)
        return EXCLUSION_REFUSED
    print(f"🌉 Installing Claude Code bridge for .agents into {HOST_DIR} ...")
    install_host_git_hooks()
    remove_retired_skills(HOST_DIR / ".claude" / "skills", HOST_DIR)

    for f in sorted((AGENTS_DIR / "agents").glob("*.md")):
        link_one(f"../../.agents/agents/{f.name}", HOST_DIR / ".claude" / "agents" / f.name,
                 HOST_DIR)

    for f in sorted((AGENTS_DIR / "commands").glob("*.md")):
        link_one(f"../../../.agents/commands/{f.name}",
                 HOST_DIR / ".claude" / "commands" / "agents" / f.name, HOST_DIR)

    for d in sorted((AGENTS_DIR / "skills").iterdir()):
        if d.name != UNLINKED_SKILL and (d / "SKILL.md").is_file():
            link_one(f"../../.agents/skills/{d.name}", HOST_DIR / ".claude" / "skills" / d.name,
                     HOST_DIR)

    merge_into(AGENTS_DIR / "claude" / "settings.hooks.json",
               HOST_DIR / ".claude" / "settings.json", HOST_DIR)
    merge_platform_env(HOST_DIR / ".claude" / "settings.json")
    merge_into(AGENTS_DIR / "claude" / "mcp.json", HOST_DIR / ".mcp.json", HOST_DIR)
    prune_rendered_exclusions(HOST_DIR)

    add_claude_import("@.agents/agents.md")
    ensure_gitignore_entries()
    scaffold_identity_config()

    if profile_dir is not None:
        print(f"📦 Installing profile: {profile_dir}")
        install_profile_from_dir(profile_dir)
    return 0


def finish_install(target: str) -> int:
    """Marks the install complete, unless a host file was refused.

    Args:
        target: Bridge target whose lock files are written.

    Returns:
        int: 0, or HOST_FILE_REFUSED when any destination was refused; a refusal
            before the locks leaves them unwritten.
    """
    if not REFUSED_HOST_FILES:
        write_bridge_locks(target)
    advise_user_sandbox()
    return HOST_FILE_REFUSED if REFUSED_HOST_FILES else 0


def install_nucleus(args: argparse.Namespace, install_cursor_bridge) -> int:
    """Install the nucleus self-bridge for one target.

    Nucleus mode (`agents.md §5 nucleus_neutrality`): the full host bridge is
    refused, but the minimal self-bridge (commands, agents, constitution
    import, and the `sandbox` block in `.claude/settings.json`) is installed
    so the framework's own workflows are invocable while developing it.

    **Every target gets both** — git hooks first, the lock last. Neither is
    Cursor-specific: the hooks are the secret scanner, the `#[Sprint_ID]`
    commit-message gate and the force-push block, and the lock is what tells
    the next boot the bridge is current. The `claude` branch used to
    `return install_nucleus_bridge()` before reaching either, so a Claude-only
    checkout had no gates and a lock that was never written (Sprint 041).

    Args:
        args: Parsed CLI arguments; `target` and the profile flags are read.
        install_cursor_bridge: Imported lazily by the caller to keep the
            adapter off the import path of a Claude-only install.

    Returns:
        int: 0 on success, 1 when a profile was requested, HOST_FILE_REFUSED
            when a destination was refused.
    """
    if args.profile or args.profile_path:
        print("🛑 Profiles cannot be installed into the nucleus.", file=sys.stderr)
        return 1
    install_nucleus_git_hooks()
    if args.target in ("claude", "both"):
        rc = install_nucleus_bridge()
        if rc != 0:
            return rc
    if args.target in ("cursor", "both"):
        _refuse_mirror_paths(install_cursor_bridge(AGENTS_DIR, nucleus=True))
    return finish_install(args.target)


def main() -> int:
    parser = argparse.ArgumentParser(description="Install the .agents bridge.")
    parser.add_argument(
        "--profile",
        help="Illustrative profile name under .agents/profiles/<name> (submodule)",
    )
    parser.add_argument(
        "--profile-path",
        dest="profile_path",
        help="Host-controlled profile directory outside the submodule (absolute or relative to host root)",
    )
    parser.add_argument(
        "--target",
        choices=["claude", "cursor", "both"],
        default="claude",
        help="Installation target: 'claude' (Claude Code, default), 'cursor' (Cursor), or 'both'"
    )
    args = parser.parse_args()
    REFUSED_HOST_FILES.clear()
    _remember_run(args)
    from cursor_adapter import install_cursor_bridge

    if (AGENTS_DIR / ".git").is_dir():
        return install_nucleus(args, install_cursor_bridge)

    profile_dir = resolve_profile_dir(args.profile, args.profile_path)

    if args.target in ("claude", "both"):
        rc = install_host_claude_bridge(profile_dir)
        if rc != 0:
            return rc

    if args.target in ("cursor", "both"):
        # With `both`, the Claude bridge above has installed the git hooks.
        if args.target == "cursor":
            install_host_git_hooks()
        _refuse_mirror_paths(
            install_cursor_bridge(HOST_DIR, nucleus=False, profile_dir=profile_dir))
        ensure_gitignore_entries()

    return finish_install(args.target)


if __name__ == "__main__":
    sys.exit(main())
