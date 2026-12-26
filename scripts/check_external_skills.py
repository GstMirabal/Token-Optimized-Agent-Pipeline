"""Fail the build when `skills/` drifts from `config/external_skills.json`.

Intake rule: `docs/decisions/ADR-0039-external-skill-intake.md` section 2.2.
The `_doc` field of the register defines its record fields.

The check reports every problem it finds in one run:

- a directory directly under `skills/` (on disk, or in the git index, where a
  symlink or gitlink entry counts as one) that is in neither `external` nor
  `own`;
- a `-3rd` directory without an `external` record, also when `own` lists it;
- an `external` record or `own` entry without a directory, a directory listed
  twice, or a directory listed in both;
- an external directory whose git tree id in the index differs from its record,
  that has unstaged changes or untracked non-ignored files, or that has an index
  entry flagged assume-unchanged or skip-worktree;
- a register that is missing, invalid or of the wrong shape, and any failing
  git command.

Limits:

- Exit 0 shows registration and integrity only. It does not show that the
  content of a skill is benign (ADR-0039 section 2.2).
- Gitignored files are not examined.
- The content of `own` directories is not hashed.
- The disk is compared with the index as git compares it, so the repository's
  git attributes, filters and `core.fileMode` setting apply.

Every `GIT_*` variable is removed from the environment of the git commands, so
`GIT_DIR`, `GIT_INDEX_FILE` and similar cannot make the check judge another
repository or another index. `git write-tree` adds tree objects to the object
database; it changes no tracked file.

invoked_by: Makefile `verify` target.

Usage:
    python3 scripts/check_external_skills.py

Exit codes:
    0 - the register and `skills/` are consistent
    2 - a problem was found, or the check could not run (RA-11)
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _root import agents_root

REGISTER = "config/external_skills.json"
MAX_REGISTER_BYTES = 1_000_000
TOP_KEYS = frozenset({"_doc", "external", "own"})
TEXT_FIELDS = ("directory", "upstream", "upstream_path")
ID_FIELDS = ("upstream_commit", "tree")
RECORD_KEYS = frozenset((*TEXT_FIELDS, *ID_FIELDS, "modified_copy"))
DIRECTORY_FORM = re.compile(r"skills/(?!\.{1,2}$)[^/\x00]+")
OBJECT_ID = re.compile(r"[0-9a-f]{40}")


class CheckError(Exception):
    """The check cannot run, or one of its git commands failed."""


@dataclass
class Register:
    """The usable part of the register and what is wrong with the rest.

    Attributes:
        external: One (directory, tree id) pair per record that names a valid
            directory; the tree id is None when the record's id is invalid.
        own: The valid entries of the `own` list.
        errors: One message per shape problem.
    """

    external: list[tuple[str, str | None]] = field(default_factory=list)
    own: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)


def is_directory_name(value: object) -> bool:
    """Tell whether a value has the form `skills/<name>`.

    Args:
        value: Any JSON value.

    Returns:
        bool: True for a string of that form.
    """
    return isinstance(value, str) and DIRECTORY_FORM.fullmatch(value) is not None


def reject_duplicate_keys(pairs: list[tuple[str, object]]) -> dict[str, object]:
    """Build a JSON object, refusing a repeated key.

    Args:
        pairs: Key and value pairs in document order.

    Returns:
        dict[str, object]: The object.

    Raises:
        ValueError: A key appears twice.
    """
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate key {key!r}")
        result[key] = value
    return result


def read_register(path: Path) -> object:
    """Read and decode the register file.

    Args:
        path: The register file.

    Returns:
        object: The decoded JSON value.

    Raises:
        CheckError: The file is not a readable regular file of valid JSON.
    """
    if not path.is_file():
        raise CheckError(f"{REGISTER}: missing or not a regular file")
    try:
        if path.stat().st_size > MAX_REGISTER_BYTES:
            raise CheckError(f"{REGISTER}: larger than {MAX_REGISTER_BYTES} bytes")
        text = path.read_text(encoding="utf-8")
        return json.loads(text, object_pairs_hook=reject_duplicate_keys)
    except (OSError, ValueError, RecursionError) as error:
        raise CheckError(f"{REGISTER}: invalid JSON or unreadable: {error}") from error


def record_errors(record: dict[str, object], label: str) -> list[str]:
    """List the shape problems of one external record.

    Args:
        record: The record object.
        label: How to name the record in a message.

    Returns:
        list[str]: One message per problem.
    """
    errors = [f"{label}: missing field {k!r}" for k in sorted(RECORD_KEYS - set(record))]
    errors += [f"{label}: unknown field {k!r}" for k in sorted(set(record) - RECORD_KEYS)]
    for key in TEXT_FIELDS:
        if key in record and not (isinstance(record[key], str) and record[key]):
            errors.append(f"{label}: field {key!r} is not a non-empty string")
    for key in ID_FIELDS:
        value = record.get(key)
        if key in record and not (isinstance(value, str) and OBJECT_ID.fullmatch(value)):
            errors.append(f"{label}: field {key!r} is not 40 lowercase hex")
    if "modified_copy" in record and not isinstance(record["modified_copy"], bool):
        errors.append(f"{label}: field 'modified_copy' is not a boolean")
    directory = record.get("directory")
    if isinstance(directory, str) and directory and not is_directory_name(directory):
        errors.append(f"{label}: directory is not of the form skills/<name>")
    return errors


def add_record(register: Register, index: int, record: object) -> None:
    """Add one `external` element to the register.

    Args:
        register: The register being built.
        index: Position of the element, for messages.
        record: The element.
    """
    if not isinstance(record, dict):
        register.errors.append(f"{REGISTER}: external[{index}] is not an object")
        return
    directory = record.get("directory")
    label = f"{REGISTER}: external[{index}] ({directory!r})"
    register.errors += record_errors(record, label)
    if not is_directory_name(directory):
        return
    tree = record.get("tree")
    valid = isinstance(tree, str) and OBJECT_ID.fullmatch(tree) is not None
    register.external.append((directory, tree if valid else None))


def parse_register(data: object) -> Register:
    """Turn the decoded register into its usable entries and shape errors.

    Args:
        data: The decoded JSON value.

    Returns:
        Register: Entries and errors.

    Raises:
        CheckError: The top level is wrong, so no entry can be judged.
    """
    if not isinstance(data, dict):
        raise CheckError(f"{REGISTER}: wrong shape, the top level is not an object")
    for key in ("external", "own"):
        if not isinstance(data.get(key), list):
            raise CheckError(f"{REGISTER}: wrong shape, {key!r} is missing or not a list")
    register = Register()
    register.errors += [
        f"{REGISTER}: unknown top-level key {k!r}" for k in sorted(set(data) - TOP_KEYS)
    ]
    for index, record in enumerate(data["external"]):
        add_record(register, index, record)
    for index, entry in enumerate(data["own"]):
        if is_directory_name(entry):
            register.own.append(entry)
            continue
        register.errors.append(
            f"{REGISTER}: own[{index}] ({entry!r}) is not of the form skills/<name>"
        )
    return register


def git(root: Path, *args: str) -> str:
    """Run one git command in the framework repository.

    Args:
        root: The framework root.
        *args: The git subcommand and its arguments.

    Returns:
        str: Standard output.

    Raises:
        CheckError: git is absent or the command fails.
    """
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    command = [
        "git", "-C", str(root), "--no-optional-locks", "--literal-pathspecs",
        "-c", "core.fsmonitor=false", "-c", "core.untrackedCache=false", *args,
    ]
    try:
        result = subprocess.run(command, env=env, capture_output=True, check=False)
    except OSError as error:
        raise CheckError(f"cannot run git: {error}") from error
    if result.returncode != 0:
        detail = result.stderr.decode("utf-8", "replace").strip()
        raise CheckError(f"git {args[0]} failed (exit {result.returncode}): {detail}")
    return os.fsdecode(result.stdout)


def require_own_repository(root: Path) -> None:
    """Refuse a root that is not the top of its git work tree.

    Args:
        root: The framework root.

    Raises:
        CheckError: git resolves another top level, such as a parent project.
    """
    top = git(root, "rev-parse", "--show-toplevel").rstrip("\n")
    if not top or not os.path.samefile(top, root):
        raise CheckError(f"git resolves the work tree {top!r}, not the framework root")


def index_directories(root: Path) -> set[str]:
    """Directories directly under `skills/` according to the git index.

    Args:
        root: The framework root.

    Returns:
        set[str]: Names of the form `skills/<name>`.
    """
    found: set[str] = set()
    for entry in git(root, "ls-files", "--stage", "-z", "--", "skills").split("\0"):
        if not entry:
            continue
        meta, path = entry.split("\t", 1)
        parts = path.split("/")
        if len(parts) > 2 or meta.split(" ", 1)[0] in ("120000", "160000"):
            found.add("/".join(parts[:2]))
    return found


def disk_directories(root: Path) -> set[str]:
    """Directories directly under `skills/` on disk, ignored ones included.

    Args:
        root: The framework root.

    Returns:
        set[str]: Names of the form `skills/<name>`.
    """
    return {f"skills/{p.name}" for p in (root / "skills").iterdir() if p.is_dir()}


def repeated(names: list[str]) -> list[str]:
    """Names that appear more than once.

    Args:
        names: A list of names.

    Returns:
        list[str]: The repeated names, sorted.
    """
    return sorted({n for n in names if names.count(n) > 1})


def registration_errors(register: Register, present: set[str]) -> list[str]:
    """Compare the register's two lists with the directories that exist.

    Args:
        register: The parsed register.
        present: Directories on disk or in the index.

    Returns:
        list[str]: One message per problem.
    """
    names = [directory for directory, _ in register.external]
    external, own = set(names), set(register.own)
    errors = [f"{d}: listed twice in 'external'" for d in repeated(names)]
    errors += [f"{d}: listed twice in 'own'" for d in repeated(register.own)]
    errors += [f"{d}: listed in both 'external' and 'own'" for d in sorted(external & own)]
    errors += [f"{d}: has an 'external' record but no directory" for d in sorted(external - present)]
    errors += [f"{d}: listed in 'own' but no directory" for d in sorted(own - present)]
    errors += [
        f"{d}: neither recorded in 'external' nor listed in 'own'"
        for d in sorted(present - external - own)
    ]
    errors += [
        f"{d}: a -3rd directory without an 'external' record"
        for d in sorted(present - external)
        if d.endswith("-3rd")
    ]
    return errors


def worktree_errors(root: Path, directory: str) -> list[str]:
    """Find what makes the index an incomplete description of a directory.

    Args:
        root: The framework root.
        directory: A name of the form `skills/<name>`.

    Returns:
        list[str]: One message per affected path.
    """
    errors: list[str] = []
    status = git(
        root, "status", "--porcelain=v1", "-z", "--no-renames",
        "--untracked-files=all", "--ignore-submodules=none", "--", directory,
    )
    for entry in filter(None, status.split("\0")):
        code, path = entry[:2], entry[3:]
        if code[1] != " ":
            kind = "untracked file" if code == "??" else "unstaged change in"
            errors.append(f"{directory}: {kind} {path}")
    for entry in filter(None, git(root, "ls-files", "-v", "-z", "--", directory).split("\0")):
        if entry[0] != "H":
            errors.append(
                f"{directory}: index flag {entry[0]!r} (assume-unchanged, "
                f"skip-worktree or unmerged) on {entry[2:]}"
            )
    return errors


def tree_errors(root: Path, directory: str, recorded: str | None) -> list[str]:
    """Judge one external directory against its record.

    Args:
        root: The framework root.
        directory: A name of the form `skills/<name>`.
        recorded: The recorded tree id, or None when the record has no valid one.

    Returns:
        list[str]: One message per problem.
    """
    try:
        errors = worktree_errors(root, directory)
        if not git(root, "ls-files", "-z", "--", f"{directory}/"):
            return [*errors, f"{directory}: no file of it is in the git index"]
        actual = git(root, "write-tree", f"--prefix={directory}/").strip()
    except CheckError as error:
        return [f"{directory}: {error}"]
    if recorded is not None and actual != recorded:
        errors.append(f"{directory}: tree id differs, recorded {recorded}, index {actual}")
    return errors


def find_problems(root: Path) -> list[str]:
    """Run every part of the check.

    Args:
        root: The framework root.

    Returns:
        list[str]: One message per problem; empty when consistent.

    Raises:
        CheckError: A failure that stops the whole check.
    """
    register = parse_register(read_register(root / REGISTER))
    require_own_repository(root)
    disk = disk_directories(root)
    present = disk | index_directories(root)
    errors = register.errors + registration_errors(register, present)
    for directory, recorded in register.external:
        if directory in present:
            errors += tree_errors(root, directory, recorded)
    return errors


def main() -> int:
    """Run the check on the framework repository.

    Returns:
        int: 0 when consistent, 2 otherwise.
    """
    try:
        problems = find_problems(agents_root())
    except CheckError as error:
        problems = [str(error)]
    except Exception as error:  # noqa: BLE001 - fault boundary: any failure exits 2
        problems = [f"the check could not run: {type(error).__name__}: {error}"]
    if problems:
        print("❌ External skill register check failed:", file=sys.stderr)
        for problem in problems:
            print(f"  • {problem}", file=sys.stderr)
        return 2
    print(f"✅ skills/ matches {REGISTER} (registration and integrity only).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
