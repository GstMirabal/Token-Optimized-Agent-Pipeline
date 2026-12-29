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
thing checked out, with hooks and fsmonitor off. Every git call of this script
runs with the commit-graph and the multi-pack index off, because a forged one
answers for an object without it being read (``KI-066-35``). A bump is refused
when the repository's own configuration (local, worktree and the files they
include) defines a ``clean``, ``smudge`` or ``process`` filter. Filters of the
user's global or system configuration (``git lfs install``) are not refused and
can run. The fetch follows the repository's transport configuration and is not
covered by this paragraph.

Accepted limit: whoever can rewrite the whole repository of ``.agents``, the
installed commit included, can still deceive the check.

A tag that origin moved (rewritten history, or an altered tag) makes git refuse
to overwrite the local copy and fail the fetch. The script names the tags, keeps
the pin and prints the forced fetch for the human; it never runs that fetch.

invoked_by: workflows/start_workflow.md#lightweight_sync

Usage:
    python3 .agents/scripts/sync_agents_pin.py
    python3 scripts/sync_agents_pin.py   # nucleus (no-op)

Exit codes:
    0 — nucleus; already current; bumped; ping failed (degraded); or the fetch
        was refused because origin moved a tag (the pin is kept)
    2 — a required bump was refused: dirty tree, a filter defined by the
        repository's configuration, a git error or timeout, or a newer tag
        that is not accepted (not an annotated tag of a commit, another signed
        name, unsigned, signed by a key outside ``allowed_signers``,
        ``config/allowed_signers`` missing from the installed commit, or
        ``ssh-keygen`` missing) (RA-11, fail closed)
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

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
MAX_TAGS_LISTED = 5
OBJECT_ID = re.compile(r"[0-9a-f]{40}(?:[0-9a-f]{24})?\Z")
FILTER_KEY = re.compile(r"filter\..+\.(?:clean|smudge|process)\Z")
NO_PROGRAMS = ("-c", f"core.hooksPath={os.devnull}", "-c", "core.fsmonitor=false")
# Lookup files that can answer for an object without it being read.
NO_SHORTCUTS = ("-c", "core.commitGraph=false", "-c", "core.multiPackIndex=false")


def git(
    args: list[str],
    cwd: Path | None,
    timeout: int | None = GIT_TIMEOUT_S,
) -> subprocess.CompletedProcess[str]:
    """Run git with prompts, replacement refs and lookup shortcuts disabled.

    Every call gets ``NO_SHORTCUTS``: the commit-graph and the multi-pack index
    are off. Does not raise on non-zero exit.

    Args:
        args: Arguments after ``git``.
        cwd: Working directory, or None for the process cwd.
        timeout: Seconds before ``TimeoutExpired``.

    Returns:
        subprocess.CompletedProcess[str]: stdout/stderr as text.
    """
    env = os.environ.copy()
    env["GIT_TERMINAL_PROMPT"] = "0"
    env["LC_ALL"] = "C"  # git output is parsed; translations would hide it
    env["GIT_NO_REPLACE_OBJECTS"] = "1"  # read the object the id names
    return subprocess.run(
        ["git", *NO_SHORTCUTS, *args],
        cwd=cwd,
        capture_output=True,
        text=True,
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
        if not char.isdigit():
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
    names = result.stdout.split()
    if "origin" in names:
        return "origin"
    return names[0] if names else None


def report_clobbered_tags(remote: str, tags: list[str]) -> None:
    """Say which tags ``remote`` moved and what the human does next.

    Args:
        remote: Remote name that was fetched.
        tags: Tags whose local copy differs; must not be empty.
    """
    listed = ", ".join(tags[:MAX_TAGS_LISTED])
    if len(tags) > MAX_TAGS_LISTED:
        listed += f" and {len(tags) - MAX_TAGS_LISTED} more"
    lines = (
        f"`{remote}` changed published tags; the local copies differ: {listed}",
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
        f"    git -C .agents fetch --tags --force {remote}",
        "    python3 .agents/scripts/sync_agents_pin.py",
        (
            "The second command checks the signature of the newest tag before it "
            "moves the pin."
        ),
    )
    for line in lines:
        print(f"[sync_agents_pin] {line}")


def ping_fetch_tags(root: Path, remote: str) -> bool:
    """Fetch tags from ``remote``. False on timeout or non-zero git.

    A refusal to overwrite moved tags gets its own report
    (``report_clobbered_tags``) instead of the ``ping failed`` line.

    Args:
        root: Framework checkout.
        remote: Remote name.

    Returns:
        bool: True when the fetch succeeded.
    """
    try:
        result = git(
            ["fetch", "--tags", remote],
            cwd=root,
            timeout=FETCH_TIMEOUT_S,
        )
    except subprocess.TimeoutExpired:
        print(
            f"[sync_agents_pin] ping timed out after {FETCH_TIMEOUT_S}s — "
            "keeping current pin"
        )
        return False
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
    result = git([*NO_PROGRAMS, "status", "--porcelain", "-uall"], cwd=root)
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

    Hooks, fsmonitor and submodule recursion are off; ``git`` turns off the
    commit-graph file (which can name another tree for a commit) and the
    multi-pack index.

    Args:
        root: Framework checkout.
        tag: Version tag, named in the failure line.
        commit: Commit id returned by ``verified_commit``.

    Returns:
        bool: True when git exited 0.
    """
    args = [
        *NO_PROGRAMS,
        # The suffix keeps a branch named as the id from taking its place.
        "checkout", "--no-recurse-submodules", "--detach", f"{commit}^{{commit}}",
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
    args = [
        *NO_PROGRAMS,
        "fsck", "--full", "--no-dangling", "--no-reflogs", "--no-progress",
    ]
    result = git(args, cwd=root, timeout=FSCK_TIMEOUT_S)
    if result.returncode != 0:
        err = (result.stderr or result.stdout).strip().replace("\n", " ")[:200]
        print(
            f"[sync_agents_pin] `git fsck` of `.agents` failed ({err}). "
            "A person runs `git -C .agents fsck --full` before any bump."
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


def repository_filters(root: Path) -> list[str] | None:
    """Filter programs that the repository's own configuration defines.

    Scopes ``local`` and ``worktree``, files they include counted with them.
    ``global`` and ``system`` filters are the user's own and are not listed.

    Args:
        root: Framework checkout.

    Returns:
        list[str] | None: Configuration keys; None when git failed.
    """
    result = git(
        ["config", "--list", "--show-scope", "--includes", "--null"], cwd=root
    )
    if result.returncode != 0:
        return None
    fields = result.stdout.split("\0")
    keys = {
        entry.split("\n", 1)[0]
        for scope, entry in zip(fields[0::2], fields[1::2])
        if scope in ("local", "worktree")
    }
    return sorted(key for key in keys if FILTER_KEY.match(key))


def init_submodule(host: Path) -> bool:
    """``git submodule update --init -- .agents`` from the host root.

    Args:
        host: Superproject root (parent of `.agents`).

    Returns:
        bool: True when git exited 0.
    """
    result = git(
        ["submodule", "update", "--init", "--", ".agents"],
        cwd=host,
        timeout=60,
    )
    if result.returncode != 0:
        err = (result.stderr or result.stdout).strip().replace("\n", " ")[:200]
        print(f"[sync_agents_pin] submodule init failed ({err})")
        return False
    return True


def move_pin(root: Path, latest: str) -> tuple[str, str] | None:
    """Check the preconditions, verify ``latest`` and check out its commit.

    The filter check comes first: ``git status`` itself can run a filter.

    Args:
        root: Framework checkout.
        latest: Newest version tag after fetch.

    Returns:
        tuple[str, str] | None: Commit ids before and after; None, with the
        reason printed, when the bump was refused or failed.
    """
    filters = repository_filters(root)
    if filters is None or filters:
        reason = (
            "its git configuration cannot be read"
            if filters is None
            else f"its git configuration defines {', '.join(filters)}"
        )
        print(
            f"[sync_agents_pin] not bumping to {latest}: `.agents` could run a "
            f"program at checkout because {reason}. A person finds the file with "
            "`git -C .agents config --show-origin --list`, removes the entry and "
            "re-runs `/agents:start`.",
            file=sys.stderr,
        )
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
    if before is None or not checkout_tag(root, latest, commit):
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
        host = root.parent
        print("[sync_agents_pin] submodule not initialized — running update --init")
        if not init_submodule(host):
            return 2
    remote = remote_name(root)
    if remote is None:
        print("[sync_agents_pin] no git remote — keeping current pin")
        return 0
    if not ping_fetch_tags(root, remote):
        return 0
    tags = version_tags(root)
    if not tags:
        print("[sync_agents_pin] no version tags after fetch — keeping current pin")
        return 0
    return bump_if_behind(root, current_tag(root), tags[0])


if __name__ == "__main__":
    sys.exit(main())
