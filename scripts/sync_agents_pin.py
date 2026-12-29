"""Ping origin and checkout a newer published `.agents` tag when the host is behind.

Host `/start` used to report a newer tag and wait. O6 (human 2026-08-26): each
nucleus close publishes a tag so hosts can keep working; waiting left them on a
stale pin until someone noticed. Auto-update is **version tags only**
(``vX.Y.Z``, the deploy product), never ``main`` HEAD. Unreachable origin
degrades to the current pin (start continues). A dirty `.agents` tree while
behind exits ``2`` and does not overwrite (`submodule_purity`). A newer tag is
installed only after ``git verify-tag`` accepts its SSH signature against
``config/allowed_signers`` of the **installed commit** (plan D6, ``KI-059-26``);
neither the file on disk nor the file of the tag being installed is the trust
anchor. Nucleus mode is a no-op: this checkout *is* the framework.

What is installed is what was verified (``D24``, ``KI-066-33``): ``git fsck``
must pass, so no stored object differs from its id; the tag is
resolved to an object id with replacement refs off, that object is verified, the
name it signs must be the requested version, and the commit id it names is the
thing checked out. Every git call of this script runs with the commit-graph and
the multi-pack index off, because a forged one answers for an object without it
being read (``KI-066-35``).

Only known settings are accepted (``D25``, ``KI-066-37``). A setting of the
repository configuration of ``.agents`` (scopes ``local`` and ``worktree``, files
they include counted) that ``ALLOWED_SETTINGS`` does not list, with a value it
accepts, refuses the update; so does an ``info/attributes`` file, and a work
tree that is not ``.agents``. This is checked before the fetch and again before
the install. The fetch does not enter submodules, and neither does ``git
status`` or the checkout report.

Every git call of this script runs with the hooks path and fsmonitor off and
with ``GIT_NO_LAZY_FETCH=1``, and may use only the transports of ``PROTOCOLS``,
whatever the environment or a setting allows. A partial clone is not updated
(``D27``, ``KI-066-44``): its settings are not accepted. The script prints their
removal and the ``git fetch --refetch`` that downloads what the clone lacks. A
git older than 2.45 may ignore the variable.

The result is compared to the signed commit (``D26``): each file it lists is
read from disk, without git filters or index, and hashed as a git blob; its
kind (file or link) and execute bit must match too. Before the checkout this
covers the files that the checkout will not rewrite (same entry in both
commits), so a difference there keeps HEAD and the files as they are. After the
checkout it covers every file; a difference or a failure puts HEAD back, so the
next run tries again and finds `.agents` dirty. On Windows the execute bit is
not compared, a file that differs only by CRLF is accepted, and a link written
as a file holding its target is accepted.

A directory without ``.git`` is not initialized here: the script prints the
command for a person and exits ``2``.

Limits, not checked:

- whoever can rewrite the whole repository of ``.agents``, the installed commit
  included, can still deceive the check;
- the user's global and system configuration, and ``GIT_CONFIG*`` variables, are
  not checked: a filter, a configured hook or ``core.sshCommand`` they define
  can run;
- files that the signed commit does not list are not compared;
- the content of a nested repository (a gitlink entry) is not compared;
- a run that is killed between the checkout and the comparison leaves HEAD at
  the new commit, and the next run does not compare it;
- a filesystem that does not keep the execute bit refuses the bump;
- a setting or file written by another process between a check and its use is
  not seen;
- the command printed for a missing ``.git`` runs with the settings an earlier
  git directory kept in the host holds, hooks path and fsmonitor apart;
- files under ``remotes/`` and ``branches/`` of the git directory, which also
  define remotes, are not checked.

A tag that origin moved (rewritten history, or an altered tag) makes git refuse
to overwrite the local copy and fail the fetch. The script names the tags, keeps
the pin and prints the forced fetch for the human; it never runs that fetch.

invoked_by: workflows/start_workflow.md#lightweight_sync

Usage:
    python3 .agents/scripts/sync_agents_pin.py
    python3 scripts/sync_agents_pin.py   # nucleus (no-op)

Exit codes:
    0 — nucleus; already current; bumped; or, before the install, any failure:
        no remote, a failed or refused fetch, no version tag, a setting,
        ``info/attributes`` or work tree of ``.agents`` that is not accepted or
        cannot be read, or any error (the pin is kept)
    2 — ``.agents`` has no ``.git``; or a required bump was refused or failed:
        dirty tree, a setting, ``info/attributes`` or work tree found before
        the install, a file that differs from its commit, any error or timeout,
        or a newer tag that is not accepted (not an annotated tag of a commit,
        another signed name, unsigned, signed by a key outside
        ``allowed_signers``, ``config/allowed_signers`` missing from the
        installed commit, or ``ssh-keygen`` missing) (RA-11, fail closed)
"""

from __future__ import annotations

import hashlib
import os
import re
import shlex
import shutil
import stat
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import TextIO

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _mode import is_nucleus
from _root import agents_root

FETCH_TIMEOUT_S = 20
GIT_TIMEOUT_S = 15
FSCK_TIMEOUT_S = 120
ALLOWED_SIGNERS = Path("config") / "allowed_signers"
CLOBBERED_TAG = re.compile(
    r"^[ \t]*![ \t]+\[rejected\][ \t]+(\S+)[ \t]+->[ \t]+\S+"
    r"[ \t]+\(would clobber existing tag\)[ \t]*$",
    re.MULTILINE,
)
MAX_LISTED = 5
# The transports git may use; a remote helper such as ``ext::`` is not one.
PROTOCOLS = "file:git:http:https:ssh"
WINDOWS = os.name == "nt"
OBJECT_ID = re.compile(r"[0-9a-f]{40}(?:[0-9a-f]{24})?\Z")
# Any value that git cannot read as an option.
ANY = r"(?!-).*"
TRUE = r"(?i:true|yes|on|1)"
# git writes ``core.symlinks=false`` on Windows; elsewhere it changes how a
# checkout writes a link.
SYMLINKS = ANY if WINDOWS else TRUE
# The settings a repository of ``.agents`` may hold, as git names them (section
# and variable in lower case), each with the values accepted. Only the values of
# ``tagopt`` may start with a dash; ``setting_allowed`` refuses a name with a
# leading dash. A valueless key counts as ``true``.
ALLOWED_SETTINGS = tuple(
    (re.compile(key), re.compile(value, re.DOTALL))
    for key, value in (
        # Written by init and clone.
        (r"core\.(?:repositoryformatversion|filemode|bare|logallrefupdates)", ANY),
        (r"core\.(?:ignorecase|precomposeunicode)", ANY),
        (r"core\.symlinks", SYMLINKS),
        # Written for a submodule; the work tree it gives is compared to ``root``.
        (r"core\.worktree", ANY),
        # Written for a SHA-256 or a reftable repository.
        (r"extensions\.objectformat", r"sha1|sha256"),
        (r"extensions\.refstorage", r"files|reftable"),
        # Turns on ``config.worktree``, whose keys are checked too.
        (r"extensions\.worktreeconfig", ANY),
        # Written by clone, with --filter and --no-tags included.
        (r"remote\..+\.(?:url|fetch)", ANY),
        (r"remote\..+\.tagopt", r"--tags|--no-tags"),
        (r"branch\..+\.(?:remote|merge)", ANY),
        # Written by --recurse-submodules and submodule init.
        (r"submodule\.(?:.+\.)?active", ANY),
        (r"submodule\..+\.url", ANY),
        # Identity and signing of the user; this script signs nothing.
        (r"user\.(?:name|email|signingkey)", ANY),
        (r"(?:commit|tag)\.gpgsign", ANY),
        (r"gpg\.format", r"openpgp|x509|ssh"),
    )
)
Blocker = tuple[str, str, str]  # what blocks, command to look, command to remove
NO_PROGRAMS = ("-c", f"core.hooksPath={os.devnull}", "-c", "core.fsmonitor=false")
# How a printed git command starts: no hook, monitor or pager of the repository.
PRINTED_GIT = f"git -C .agents --no-pager {shlex.join(NO_PROGRAMS)}"
# The settings that make git treat the repository as a partial clone.
PARTIAL_CLONE = re.compile(
    r"extensions\.partialclone|remote\.(.+)\.(?:promisor|partialclonefilter)"
)
# Lookup files that can answer for an object without it being read.
NO_SHORTCUTS = ("-c", "core.commitGraph=false", "-c", "core.multiPackIndex=false")


def git(
    args: list[str],
    cwd: Path | None,
    timeout: int | None = GIT_TIMEOUT_S,
    errors: str = "backslashreplace",
) -> subprocess.CompletedProcess[str]:
    """Run git with prompts, replacement refs, hooks and lazy fetch disabled.

    ``GIT_ALLOW_PROTOCOL`` is set to ``PROTOCOLS``, over any value inherited.

    Every call gets ``NO_PROGRAMS`` (hooks path and fsmonitor off) and
    ``NO_SHORTCUTS`` (commit-graph and multi-pack index off). Does not raise on
    non-zero exit.

    Args:
        args: Arguments after ``git``.
        cwd: Working directory, or None for the process cwd.
        timeout: Seconds before ``TimeoutExpired``.
        errors: How output bytes that are not UTF-8 are decoded.

    Returns:
        subprocess.CompletedProcess[str]: stdout/stderr as text.
    """
    env = os.environ.copy()
    env["GIT_TERMINAL_PROMPT"] = "0"
    env["LC_ALL"] = "C"  # git output is parsed; translations would hide it
    env["GIT_NO_REPLACE_OBJECTS"] = "1"  # read the object the id names
    env["GIT_NO_LAZY_FETCH"] = "1"  # a download runs programs of its own
    env["GIT_ALLOW_PROTOCOL"] = PROTOCOLS
    return subprocess.run(
        ["git", *NO_PROGRAMS, *NO_SHORTCUTS, *args],
        cwd=cwd,
        capture_output=True,
        encoding="utf-8",
        errors=errors,
        timeout=timeout,
        env=env,
        check=False,
    )


def _leading_digits(raw: str) -> str:
    """Digits at the start of ``raw``, stopping at the first non-digit.

    Args:
        raw: One dot-separated component of a version tag.

    Returns:
        str: The leading digit run; empty when ``raw`` starts with a
            non-digit.
    """
    digits = ""
    for char in raw:
        if char not in "0123456789":
            break
        digits += char
    return digits


def parse_version(tag: str) -> tuple[int, ...]:
    """Numeric tuple from a ``vX.Y.Z`` tag. Non-digits inside a part stop it.

    Args:
        tag: Tag name, with or without a leading ``v``.

    Returns:
        tuple[int, ...]: Comparable version components.
    """
    body = tag.removeprefix("v")
    parts: list[int] = []
    for raw in body.split("."):
        digits = _leading_digits(raw)
        parts.append(int(digits) if digits else 0)
    return tuple(parts)


def is_version_tag(tag: str) -> bool:
    """True when ``tag`` looks like a published framework version.

    Args:
        tag: A git tag name.

    Returns:
        bool: True for ``v`` + a digit, False otherwise.
    """
    return len(tag) >= 2 and tag[0] == "v" and tag[1].isdigit()


def remote_name(root: Path) -> str | None:
    """Prefer ``origin``, else the first remote, else None.

    Args:
        root: Framework checkout.

    Returns:
        str | None: Remote name to fetch.
    """
    result = git(["remote"], cwd=root)
    # One name per line, and a name may hold spaces. The repository settings
    # refuse a leading dash; the user's configuration, which is not checked, can
    # still list such a name, and ``git fetch`` would read it as an option.
    names = [
        name for name in result.stdout.split("\n")
        if name and not name.startswith("-")
    ]
    if "origin" in names:
        return "origin"
    return names[0] if names else None


def shortened(items: list[str]) -> str:
    """The first ``MAX_LISTED`` items and the count of the rest.

    Args:
        items: Non-empty.

    Returns:
        str: One line.
    """
    listed = ", ".join(items[:MAX_LISTED])
    if len(items) > MAX_LISTED:
        listed += f" and {len(items) - MAX_LISTED} more"
    return listed


def report_clobbered_tags(remote: str, tags: list[str]) -> None:
    """Say which tags ``remote`` moved and what the human does next.

    Args:
        remote: Remote name that was fetched.
        tags: Tags whose local copy differs; must not be empty.
    """
    lines = (
        f"`{remote}` changed published tags; the local copies differ: {shortened(tags)}",
        "Keeping current pin.",
        (
            "Either the nucleus rewrote its history or someone altered a published "
            "tag. Before going on, a person must confirm which with the nucleus "
            "maintainer or its Releases page."
        ),
        (
            "Then, in your own terminal, from the host root (an agent does not run "
            "the forced fetch):"
        ),
        (f"    {PRINTED_GIT} fetch --tags --force --no-recurse-submodules "
         f"{shlex.quote(remote)}"),
        "    python3 .agents/scripts/sync_agents_pin.py",
        (
            "The second command checks the signature of the newest tag before it "
            "moves the pin."
        ),
    )
    for line in lines:
        print(f"[sync_agents_pin] {line}")


def ping_fetch_tags(root: Path, remote: str) -> bool:
    """Fetch tags from ``remote``. False on non-zero git.

    A refusal to overwrite moved tags gets its own report
    (``report_clobbered_tags``) instead of the ``ping failed`` line.

    Args:
        root: Framework checkout.
        remote: Remote name.

    Returns:
        bool: True when the fetch succeeded.
    """
    result = git(
        ["fetch", "--tags", "--no-recurse-submodules", remote],
        cwd=root,
        timeout=FETCH_TIMEOUT_S,
    )
    if result.returncode != 0:
        output = result.stderr or result.stdout
        moved = list(dict.fromkeys(CLOBBERED_TAG.findall(output)))
        if moved:
            report_clobbered_tags(remote, moved)
            return False
        err = output.strip().replace("\n", " ")[:200]
        print(f"[sync_agents_pin] ping failed ({err}) — keeping current pin")
        return False
    return True


def porcelain(root: Path) -> list[str] | None:
    """Non-empty ``git status --porcelain -uall`` lines.

    Args:
        root: Framework checkout.

    Returns:
        list[str] | None: Dirty paths, empty when clean; None when git failed.
    """
    args = [
        # A nested repository is not entered: its own settings would apply.
        "status", "--porcelain", "-uall", "--ignore-submodules=dirty",
    ]
    result = git(args, cwd=root)
    if result.returncode != 0:
        return None
    return [line for line in result.stdout.splitlines() if line.strip()]


def current_tag(root: Path) -> str | None:
    """Nearest annotated/lightweight tag at HEAD, or None.

    Args:
        root: Framework checkout.

    Returns:
        str | None: ``vX.Y.Z`` or None when untagged.
    """
    result = git(["describe", "--tags", "--abbrev=0"], cwd=root)
    if result.returncode != 0:
        return None
    tag = result.stdout.strip()
    return tag or None


def version_tags(root: Path) -> list[str]:
    """Version tags newest-first (``--sort=-v:refname``).

    Args:
        root: Framework checkout.

    Returns:
        list[str]: Tags matching ``is_version_tag``.
    """
    result = git(["tag", "--sort=-v:refname"], cwd=root)
    return [line for line in result.stdout.split() if is_version_tag(line)]


def checkout_tag(root: Path, tag: str, commit: str) -> bool:
    """Detach HEAD at ``commit``, the commit of the verified ``tag``.

    Submodule recursion is off, and ``--quiet`` keeps git from running a status
    inside a nested repository to report local changes; ``git`` turns off hooks,
    fsmonitor, the commit-graph file (which can name another tree for a
    commit) and the multi-pack index.

    Args:
        root: Framework checkout.
        tag: Version tag, named in the failure line.
        commit: Commit id returned by ``verified_commit``.

    Returns:
        bool: True when git exited 0.
    """
    args = [
        # The suffix keeps a branch named as the id from taking its place.
        "checkout", "--quiet", "--no-recurse-submodules", "--detach",
        f"{commit}^{{commit}}",
    ]
    result = git(args, cwd=root, timeout=30)
    if result.returncode != 0:
        err = (result.stderr or result.stdout).strip().replace("\n", " ")[:200]
        print(f"[sync_agents_pin] checkout {tag} failed ({err})")
        return False
    return True


def objects_intact(root: Path) -> bool:
    """True when ``git fsck`` finds every stored object matching its id.

    git does not re-hash a blob or a tree that it checks out or reads, so an
    object file rewritten under a signed id would be installed as signed.

    Args:
        root: Framework checkout.

    Returns:
        bool: True when git exited 0.
    """
    args = ["fsck", "--full", "--no-dangling", "--no-reflogs", "--no-progress"]
    result = git(args, cwd=root, timeout=FSCK_TIMEOUT_S)
    if result.returncode != 0:
        err = (result.stderr or result.stdout).strip().replace("\n", " ")[:200]
        print(
            f"[sync_agents_pin] `git fsck` of `.agents` failed ({err}). "
            f"A person runs `{PRINTED_GIT} fsck --full` before any bump."
        )
        return False
    return True


def read_git(root: Path, args: list[str]) -> str | None:
    """Stripped stdout of a git call, or None when git exited non-zero.

    Args:
        root: Framework checkout.
        args: Arguments after ``git``.

    Returns:
        str | None: Output of a successful call.
    """
    result = git(args, cwd=root)
    return result.stdout.strip() if result.returncode == 0 else None


def release_object(root: Path, tag: str) -> tuple[str, str] | None:
    """Resolve ``refs/tags/<tag>`` to a tag object that names ``tag``.

    Args:
        root: Framework checkout.
        tag: Version tag.

    Returns:
        tuple[str, str] | None: Tag object id and commit id; None, with the
        reason printed, when the ref is not an annotated tag of a commit or
        the object is named otherwise. The signature is not checked here.
    """
    refused = f"[sync_agents_pin] tag {tag} has no valid signature"
    oid = read_git(root, ["show-ref", "--verify", "--hash", f"refs/tags/{tag}"])
    if not oid or read_git(root, ["cat-file", "-t", oid]) != "tag":
        print(f"{refused} (not an annotated tag object)")
        return None
    head = (read_git(root, ["cat-file", "tag", oid]) or "").split("\n")[:3]
    if len(head) != 3 or head[1] != "type commit":
        print(f"{refused} (it does not point at a commit)")
        return None
    if head[2] != f"tag {tag}":
        print(f"{refused} for this version (the object is named {head[2][4:]!r})")
        return None
    commit = head[0].removeprefix("object ")
    if not OBJECT_ID.match(commit) or read_git(root, ["cat-file", "-t", commit]) != "commit":
        print(f"{refused} (it does not point at a commit)")
        return None
    return oid, commit


def installed_signers(root: Path) -> str | None:
    """``config/allowed_signers`` as committed at HEAD, not as on disk.

    Args:
        root: Framework checkout (current pin).

    Returns:
        str | None: File content; None when HEAD does not provide it.
    """
    result = git(["cat-file", "blob", f"HEAD:{ALLOWED_SIGNERS.as_posix()}"], cwd=root)
    return result.stdout if result.returncode == 0 and result.stdout else None


def signature_accepted(
    root: Path, tag: str, oid: str, signers: str, ssh_keygen: str
) -> bool:
    """``git verify-tag`` on the object ``oid`` against ``signers``.

    The call names every verifying program, because git otherwise takes them
    from the repository configuration (``KI-066-30``). The signature block, not
    ``gpg.format``, picks the backend, so the OpenPGP and X.509 programs are set
    to a path that cannot run.

    Args:
        root: Framework checkout.
        tag: Version tag, named in the failure line.
        oid: Tag object id.
        signers: Content of the allowed signers file.
        ssh_keygen: Path of ``ssh-keygen``.

    Returns:
        bool: True only when git exited 0.
    """
    with tempfile.TemporaryDirectory() as scratch:
        signers_file = Path(scratch) / "allowed_signers"
        signers_file.write_text(signers)
        args = [
            "-c", "gpg.format=ssh",
            "-c", f"gpg.ssh.program={os.path.abspath(ssh_keygen)}",
            "-c", f"gpg.openpgp.program={os.devnull}",
            "-c", f"gpg.x509.program={os.devnull}",
            "-c", f"gpg.ssh.allowedSignersFile={signers_file}",
            "verify-tag", oid,
        ]
        result = git(args, cwd=root, timeout=30)
    if result.returncode != 0:
        err = (result.stderr or result.stdout).strip().replace("\n", " ")[:200]
        print(f"[sync_agents_pin] tag {tag} has no valid signature ({err})")
        return False
    return True


def verified_commit(root: Path, tag: str) -> str | None:
    """The commit that the validly signed ``tag`` names, or None.

    A caller installs from the returned id, never from the tag name, which can
    resolve elsewhere. Fails closed: a missing ``allowed_signers``, a missing
    ``ssh-keygen``, a git error, a timeout, a lightweight or unsigned tag,
    another signed name and a signature by an unlisted key all return None.

    Args:
        root: Framework checkout (current pin).
        tag: Version tag about to be installed.

    Returns:
        str | None: Commit id taken from the verified tag object.
    """
    if not (root / ALLOWED_SIGNERS).is_file():
        print(f"[sync_agents_pin] cannot verify {tag}: {ALLOWED_SIGNERS} missing")
        return None
    ssh_keygen = shutil.which("ssh-keygen")
    if ssh_keygen is None:
        print(f"[sync_agents_pin] cannot verify {tag}: ssh-keygen not found")
        return None
    try:
        signers = installed_signers(root)
        if signers is None:
            print(
                f"[sync_agents_pin] cannot verify {tag}: {ALLOWED_SIGNERS} "
                "missing from the installed commit"
            )
            return None
        release = release_object(root, tag)
        if release is None:
            return None
        oid, commit = release
        if not signature_accepted(root, tag, oid, signers, ssh_keygen):
            return None
    except subprocess.TimeoutExpired:
        print(f"[sync_agents_pin] verify-tag {tag} timed out")
        return None
    except Exception as exc:  # noqa: BLE001 - fault boundary: any failure refuses
        print(f"[sync_agents_pin] cannot verify {tag}: {type(exc).__name__}: {exc}")
        return None
    return commit


def verify_tag(root: Path, tag: str) -> bool:
    """True when ``verified_commit`` accepts ``tag``.

    Args:
        root: Framework checkout (current pin).
        tag: Version tag.

    Returns:
        bool: True only for a validly signed tag of that name.
    """
    return verified_commit(root, tag) is not None


def setting_allowed(key: str, value: str) -> bool:
    """True when ``ALLOWED_SETTINGS`` lists ``key`` and accepts ``value``.

    A key whose subsection (the name of a remote, branch or submodule) starts
    with a dash is refused, because git can put that name on a command line.

    Args:
        key: Configuration key as ``git config --list`` prints it.
        value: Its value.

    Returns:
        bool: True for a listed key with an accepted value.
    """
    if key.partition(".")[2].startswith("-"):
        return False
    return any(
        keys.fullmatch(key) and values.fullmatch(value)
        for keys, values in ALLOWED_SETTINGS
    )


def setting_blocker(key: str, origin: str) -> Blocker:
    """Describe a refused setting with the commands that show and remove it.

    Args:
        key: Configuration key.
        origin: ``--show-origin`` field, ``file:<path>``.

    Returns:
        Blocker: What blocks, the command to look, the command to remove.
    """
    path = shlex.quote(origin.removeprefix("file:"))
    call = f"{PRINTED_GIT} config --file {path}"
    name = shlex.quote(key)
    return (
        f"setting {key!r} in {origin.removeprefix('file:')}" + (
            " (a partial clone is not updated; a full clone solves it)"
            if PARTIAL_CLONE.fullmatch(key) else ""
        ),
        f"{call} --get-all {name}",
        f"{call} --unset-all {name}",
    )


def config_entries(root: Path) -> list[tuple[str, str, str, str]] | None:
    """The settings of the repository configuration of ``.agents``.

    Args:
        root: Framework checkout.

    Returns:
        list[tuple[str, str, str, str]] | None: Scope, origin, key and value of
        each ``local`` and ``worktree`` setting; None when git failed.
    """
    listed = git(
        ["config", "--list", "--show-scope", "--show-origin", "--includes",
         "--null"],
        cwd=root,
    )
    if listed.returncode != 0:
        return None
    fields = listed.stdout.split("\0")
    entries = []
    for scope, origin, entry in zip(fields[0::3], fields[1::3], fields[2::3]):
        key, newline, value = entry.partition("\n")
        if scope in ("local", "worktree"):
            entries.append((scope, origin, key, value if newline else "true"))
    return entries


def download_blockers(settings: dict[str, str]) -> list[Blocker]:
    """The download that completes a partial clone once its settings are gone.

    Removing the settings alone leaves objects missing and ``git fsck`` failing.

    Args:
        settings: Value of each repository setting.

    Returns:
        list[Blocker]: One per partial clone remote that has a URL.
    """
    found = [match for match in map(PARTIAL_CLONE.fullmatch, settings) if match]
    names = dict.fromkeys(match[1] or settings[match[0]] for match in found)
    fetch = f"{PRINTED_GIT} fetch --refetch --tags --no-recurse-submodules --"
    return [
        ("objects a partial clone lacks; download them after the removals", "",
         f"{fetch} {shlex.quote(name)}")
        for name in names
        if f"remote.{name}.url" in settings and not name.startswith("-")
    ]


def settings_blockers(root: Path) -> list[Blocker] | None:
    """Refused settings and ``info/attributes`` of the repository.

    Args:
        root: Framework checkout.

    Returns:
        list[Blocker] | None: Empty when accepted; None when git failed.
    """
    entries = config_entries(root)
    attributes = read_git(
        root,
        ["rev-parse", "--path-format=absolute", "--git-path", "info/attributes"],
    )
    if entries is None or not attributes:
        return None
    refused = dict.fromkeys(
        (key, origin)
        for _, origin, key, value in entries
        if not setting_allowed(key, value)
    )
    blockers = [setting_blocker(key, origin) for key, origin in refused]
    if os.path.lexists(attributes):
        path = shlex.quote(attributes)
        blockers.append((
            f"attributes file {attributes}",
            f"cat {path}",
            f"mv {path} {shlex.quote(attributes + '.disabled')}",
        ))
    return blockers + download_blockers({key: value for *_, key, value in entries})


def moves_work_tree(root: Path, git_dir: str, key: str, value: str) -> bool:
    """True when this setting is why git does not work on ``root``.

    Args:
        root: Framework checkout.
        git_dir: Git directory, which a relative ``core.worktree`` starts from.
        key: Configuration key.
        value: Its value.

    Returns:
        bool: True for a true ``core.bare`` and for a ``core.worktree`` that
        names another directory.
    """
    if key == "core.bare":
        return re.fullmatch(TRUE, value) is not None
    if key != "core.worktree":
        return False
    tree = os.path.join(git_dir, value)
    return not (os.path.exists(tree) and os.path.samefile(tree, root))


def work_tree_blockers(root: Path, top: str | None) -> list[Blocker]:
    """Describe a work tree that is not ``.agents``.

    A removal is printed only for a setting that ``moves_work_tree``, in the
    file that holds it, so the ``core.worktree`` git wrote for a submodule is
    not offered for removal while it names ``.agents``.

    Args:
        root: Framework checkout.
        top: Work tree git answers for; None for a bare repository.

    Returns:
        list[Blocker]: One per setting; else one with the look command only.
    """
    what = f"the work tree of git is not `.agents` ({top or 'bare repository'})"
    look = (
        f"{PRINTED_GIT} config --show-origin --show-scope --get-regexp "
        "'^core\\.(worktree|bare)$'"
    )
    git_dir = read_git(root, ["rev-parse", "--absolute-git-dir"])
    # git names a relative origin from the directory it moved to.
    inside = top is not None and root.resolve().is_relative_to(Path(top).resolve())
    base = Path(top) if inside else root
    blockers = []
    for _, origin, key, value in config_entries(root) or []:
        if git_dir and moves_work_tree(root, git_dir, key, value):
            file = base / origin.removeprefix("file:")
            found, show, remove = setting_blocker(key, f"file:{file}")
            blockers.append((f"{what}: {found}", show, remove))
    return blockers or [(what, look, "")]


def repository_blockers(root: Path) -> list[Blocker] | None:
    """What in the repository of ``.agents`` refuses an update.

    The work tree comes first: when git answers for another one, the settings it
    lists can be those of another repository.

    Args:
        root: Framework checkout.

    Returns:
        list[Blocker] | None: Empty when accepted; None when git failed.
    """
    top = read_git(root, ["rev-parse", "--show-toplevel"])
    if top and os.path.exists(top) and os.path.samefile(top, root):
        return settings_blockers(root)
    bare = read_git(root, ["config", "--type=bool", "--get", "core.bare"])
    if top is None and bare != "true":
        return None
    return work_tree_blockers(root, top)


def report_blockers(
    blockers: list[Blocker] | None, outcome: str, stream: TextIO
) -> None:
    """Print why the update is refused and what a person runs.

    Args:
        blockers: Non-empty, or None when the repository cannot be read.
        outcome: What the script did instead.
        stream: Where to print.
    """
    if blockers is None:
        blockers = [(
            "its git configuration cannot be read",
            f"{PRINTED_GIT} config --show-origin --show-scope --list",
            "",
        )]
    lines = [f"{outcome}. `.agents` could run a program or install other files:"]
    for what, look, remove in blockers:
        lines.append(f"  {what}")
        if look:
            lines.append(f"    look:   {look}")
        if remove:
            lines.append(f"    remove: {remove}")
    lines.append(
        "A person runs these from the host root and re-runs `/agents:start`."
    )
    for line in lines:
        print(f"[sync_agents_pin] {line}", file=stream)


def tree_entries(root: Path, commit: str) -> set[tuple[str, str, str]]:
    """The files and links that ``commit`` lists; gitlinks are left out.

    Args:
        root: Framework checkout.
        commit: Commit id.

    Returns:
        set[tuple[str, str, str]]: Mode, object id and path of each. A path that
        is not UTF-8 keeps its bytes as surrogates.

    Raises:
        RuntimeError: git cannot list the commit.
    """
    listed = git(
        ["ls-tree", "-r", "-z", "--full-tree", commit],
        cwd=root,
        errors="surrogateescape",
    )
    if listed.returncode != 0:
        raise RuntimeError(f"cannot list the files of {commit}")
    split = (entry.split("\t", 1) for entry in listed.stdout.split("\0") if entry)
    return {
        (meta.split()[0], meta.split()[2], name)
        for meta, name in split
        if not meta.startswith("160000 ")
    }


def blob_id(data: bytes, like: str) -> str:
    """The id git gives a blob of ``data``.

    Args:
        data: Content.
        like: An object id of the repository; its length names the hash.

    Returns:
        str: Hex id.
    """
    algorithm = "sha256" if len(like) == 64 else "sha1"
    return hashlib.new(algorithm, b"blob %d\0" % len(data) + data).hexdigest()


def read_entry(path: Path) -> tuple[bool, bytes, int] | None:
    """What ``path`` holds, without following a link or opening a special file.

    Args:
        path: File or link.

    Returns:
        tuple[bool, bytes, int] | None: Whether it is a link, its target or
        content, and its mode bits; None when it is neither or cannot be read.
    """
    try:
        mode = path.lstat().st_mode
        if stat.S_ISLNK(mode):
            return True, os.fsencode(os.readlink(path)), mode
        return (False, path.read_bytes(), mode) if stat.S_ISREG(mode) else None
    except OSError:
        return None


def file_differs(root: Path, mode: str, oid: str, name: str) -> bool:
    """True when the disk does not hold the entry as the commit does.

    A directory above the file must be itself and not a link, so nothing is read
    through one.

    Args:
        root: Framework checkout.
        mode: Mode of the tree entry.
        oid: Object id of the tree entry.
        name: Path in the tree.

    Returns:
        bool: True also when the path cannot be read.
    """
    path = root / name
    parent = os.path.join(os.path.realpath(root), os.path.dirname(name))
    real = os.path.normcase(os.path.realpath(path.parent))
    if real != os.path.normcase(os.path.normpath(parent)):
        return True
    found = read_entry(path)
    if found is None:
        return True
    is_link, data, bits = found
    if is_link:
        target = data.replace(b"\\", b"/") if WINDOWS else data
        return mode != "120000" or blob_id(target, oid) != oid
    if WINDOWS:  # git may write CRLF there; no execute bit to compare
        unix = data.replace(b"\r\n", b"\n")
        return oid not in (blob_id(data, oid), blob_id(unix, oid))
    executable = bool(bits & stat.S_IXUSR)
    wrong_mode = mode == "120000" or executable != (mode == "100755")
    return wrong_mode or blob_id(data, oid) != oid


def files_match(
    root: Path, entries: set[tuple[str, str, str]], before: str, outcome: str,
    held: str | None = None,
) -> bool:
    """Compare ``entries`` with the disk and print what to do about differences.

    Args:
        root: Framework checkout.
        entries: From ``tree_entries``.
        before: Commit installed before this bump.
        outcome: What the script did, with its subject.
        held: Commit whose files the checkout wrote; None before a checkout.

    Returns:
        bool: True when no entry differs.
    """
    altered = sorted(
        name for mode, oid, name in entries if file_differs(root, mode, oid, name)
    )
    if not altered:
        return True
    names = shortened([repr(name) for name in altered])
    keys = r"^(core\.(autocrlf|eol|filemode|attributesfile)|filter\.)"
    # ``read-tree`` drops the index flags and lists the files the checkout added,
    # so the forced checkout removes them and no untracked file.
    lines = (
        f"{outcome}: files of `.agents` differ from their commit: {names}",
        ("Causes: a local edit (an index flag can hide it from `git status`), a "
         "line-ending, filter or attributes setting, or lost execute bits."),
        f"    look:   {PRINTED_GIT} config --show-origin --get-regexp '{keys}'",
        ("A person removes the cause, saves any edit to keep, then from the host "
         "root discards the rest and re-runs `/agents:start`:"),
        f"    remove: {PRINTED_GIT} read-tree {held or before}",
        f"    remove: {PRINTED_GIT} checkout --force --detach {before}",
    )
    for line in lines:
        print(f"[sync_agents_pin] {line}", file=sys.stderr)
    return False


def install(root: Path, tag: str, before: str, commit: str) -> bool:
    """Check out ``commit`` and keep HEAD there only when the files match it.

    Args:
        root: Framework checkout.
        tag: Version tag of ``commit``.
        before: Commit installed now.
        commit: Verified commit.

    Returns:
        bool: True when every file on disk is that of ``commit``.
    """
    release = tree_entries(root, commit)
    # The checkout leaves these as they are, so a difference would stay.
    kept = tree_entries(root, before) & release
    if not files_match(root, kept, before, f"not bumping to {tag}"):
        return False
    installed = False
    try:
        installed = checkout_tag(root, tag, commit) and files_match(
            root, release, before, f"{tag} is not installed, HEAD stays at {before}",
            held=commit,
        )
    finally:
        if not installed:
            restore_head(root, before, commit)
    return installed


def restore_head(root: Path, before: str, commit: str) -> None:
    """Put HEAD back to ``before`` if it is at ``commit``.

    Args:
        root: Framework checkout.
        before: Commit installed before the checkout.
        commit: Commit of the checkout.
    """
    args = ["update-ref", "--no-deref", "HEAD", before, commit]
    moved = git(args, cwd=root).returncode != 0
    if moved and read_git(root, ["rev-parse", "HEAD"]) != before:
        print(
            f"[sync_agents_pin] HEAD could not be put back to {before}; a "
            f"person runs `{PRINTED_GIT} checkout --force --detach {before}`",
            file=sys.stderr,
        )


def move_pin(root: Path, latest: str) -> tuple[str, str] | None:
    """Check the preconditions, verify ``latest`` and install its commit.

    ``repository_blockers`` comes first, again after the fetch: ``git status``
    itself can run a program that a setting names.

    Args:
        root: Framework checkout.
        latest: Newest version tag after fetch.

    Returns:
        tuple[str, str] | None: Commit ids before and after; None, with the
        reason printed, when the bump was refused or failed.
    """
    blockers = repository_blockers(root)
    if blockers is None or blockers:
        report_blockers(blockers, f"not bumping to {latest}", sys.stderr)
        return None
    dirty = porcelain(root)
    if dirty is None or dirty:
        state = "of unknown state (git status failed)" if dirty is None else "dirty"
        print(
            f"[sync_agents_pin] `.agents` is {state} and behind "
            f"{latest} — not overwriting. Stash or move host files, then "
            "re-run `/agents:start`.",
            file=sys.stderr,
        )
        return None
    if not objects_intact(root):  # before the signers are read from HEAD
        return None
    commit = verified_commit(root, latest)
    if commit is None:
        return None
    before = read_git(root, ["rev-parse", "--verify", "HEAD^{commit}"])
    if before is None or not install(root, latest, before, commit):
        return None
    return before, commit


def bump_if_behind(root: Path, current: str | None, latest: str) -> int:
    """Checkout ``latest`` when it is newer than ``current``.

    Args:
        root: Framework checkout.
        current: Tag at HEAD, or None if untagged.
        latest: Newest version tag after fetch.

    Returns:
        int: 0 bumped or already current; 2 the required bump was refused.
    """
    if current is not None and parse_version(current) >= parse_version(latest):
        print(f"[sync_agents_pin] pin current ({current})")
        return 0
    try:
        moved = move_pin(root, latest)
    except Exception as exc:  # noqa: BLE001 - fault boundary: any failure exits 2
        print(f"[sync_agents_pin] bump to {latest} failed ({type(exc).__name__}: {exc})")
        return 2
    if moved is None:
        return 2
    was = current if current is not None else "untagged"
    print(
        f"[sync_agents_pin] bumped {was} -> {latest}. "
        "Host gitlink is dirty until committed. Read `.agents/CHANGELOG.md`. "
        "If `agents.md` §0 Rule Contexts gained a file, read it (advisory)."
    )
    try:
        shipped = shipped_host_ids(root, *moved)
    except Exception as exc:  # noqa: BLE001 - the pin already moved; report only
        print(f"[sync_agents_pin] shipped findings not listed ({type(exc).__name__})")
        return 0
    if shipped:
        print(
            f"[sync_agents_pin] Ships host findings: {', '.join(shipped)}. "
            "Run `upstream_outbox.py deltas` to find the host deltas they retire."
        )
    return 0


HOST_CITATION = re.compile(r"host:([A-Za-z0-9][A-Za-z0-9._-]*)")


def shipped_host_ids(root: Path, before: str, latest: str) -> list[str]:
    """List the ``host:<id>`` citations a pin bump added to ``CHANGELOG.md``.

    A nucleus CHANGELOG entry that publishes a host finding cites it as
    ``host:<id>`` (Sprint 058 plan D4, element 5); the ids added between the
    old pin and the new one are the findings this bump ships.

    Args:
        root: Framework checkout.
        before: Commit the checkout held before the bump; empty if unknown.
        latest: The commit just checked out.

    Returns:
        list[str]: Cited ids, deduplicated, in CHANGELOG order; empty when
        ``before`` is unknown or the diff cannot be read.
    """
    if not before:
        return []
    diff = git(
        ["diff", "--no-ext-diff", "--no-textconv", "--unified=0",
         before, latest, "--", "CHANGELOG.md"],
        cwd=root,
    )
    if diff.returncode != 0:
        return []
    added = [line for line in diff.stdout.splitlines() if line.startswith("+") and not line.startswith("+++")]
    ids = [match for line in added for match in HOST_CITATION.findall(line)]
    return list(dict.fromkeys(ids))


def published_versions(root: Path) -> tuple[str | None, str] | None:
    """Check the repository, fetch and read the current and newest version.

    Args:
        root: Framework checkout.

    Returns:
        tuple[str | None, str] | None: Tag at HEAD and newest tag; None, with
        the reason printed, when the pin is kept.
    """
    blockers = repository_blockers(root)
    if blockers is None or blockers:
        report_blockers(blockers, "not updating, keeping current pin", sys.stdout)
        return None
    remote = remote_name(root)
    if remote is None:
        print("[sync_agents_pin] no git remote — keeping current pin")
        return None
    if not ping_fetch_tags(root, remote):
        return None
    tags = version_tags(root)
    if not tags:
        print("[sync_agents_pin] no version tags after fetch — keeping current pin")
        return None
    return current_tag(root), tags[0]


def main() -> int:
    """Ping and bump the host pin, or no-op in nucleus mode.

    Returns:
        int: Process exit code (0 or 2).
    """
    if is_nucleus():
        print("[sync_agents_pin] nucleus: skip (this checkout is the framework)")
        return 0
    root = agents_root()
    if not (root / ".git").exists():
        print(
            "[sync_agents_pin] `.agents` is not a git checkout. A person runs "
            f"this from the host root: git {shlex.join(NO_PROGRAMS)} "
            "submodule update --init -- .agents\n"
            "[sync_agents_pin] Settings that an earlier checkout left under "
            "`.git/modules` of the host apply to that command."
        )
        return 2
    try:
        found = published_versions(root)
    except Exception as exc:  # noqa: BLE001 - fault boundary: keep the pin
        detail = f"{type(exc).__name__}: {exc}".replace("\n", " ")[:200]
        print(
            f"[sync_agents_pin] could not check for a newer version ({detail}) — "
            "keeping current pin"
        )
        return 0
    return 0 if found is None else bump_if_behind(root, *found)


if __name__ == "__main__":
    sys.exit(main())
