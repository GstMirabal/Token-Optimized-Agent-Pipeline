"""Ping origin and checkout a newer published `.agents` tag when the host is behind.

Host `/start` used to report a newer tag and wait. O6 (human 2026-08-26): each
nucleus close publishes a tag so hosts can keep working; waiting left them on a
stale pin until someone noticed. Auto-update is **version tags only**
(``vX.Y.Z``, the deploy product), never ``main`` HEAD. Unreachable origin
degrades to the current pin (start continues). A dirty `.agents` tree while
behind exits ``2`` and does not overwrite (`submodule_purity`). A newer tag is
checked out only after ``git verify-tag`` accepts its SSH signature against the
**currently pinned** checkout's ``config/allowed_signers`` (plan D6, ``KI-059-26``);
the file of the tag being installed is never the trust anchor. Nucleus mode is
a no-op: this checkout *is* the framework.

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
    2 — dirty tree blocked a required bump, or the newer tag has no valid
        signature (unsigned, signed by a key outside ``allowed_signers``,
        ``config/allowed_signers`` missing, or ``ssh-keygen`` missing); the
        pin does not move (RA-11, fail closed)
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _mode import is_nucleus
from _root import agents_root

FETCH_TIMEOUT_S = 20
GIT_TIMEOUT_S = 15
ALLOWED_SIGNERS = Path("config") / "allowed_signers"
CLOBBERED_TAG = re.compile(
    r"^[ \t]*![ \t]+\[rejected\][ \t]+(\S+)[ \t]+->[ \t]+\S+"
    r"[ \t]+\(would clobber existing tag\)[ \t]*$",
    re.MULTILINE,
)
MAX_TAGS_LISTED = 5


def git(
    args: list[str],
    cwd: Path | None,
    timeout: int | None = GIT_TIMEOUT_S,
) -> subprocess.CompletedProcess[str]:
    """Run git with prompts disabled. Does not raise on non-zero exit.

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
    return subprocess.run(
        ["git", *args],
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


def porcelain(root: Path) -> list[str]:
    """Non-empty ``git status --porcelain -uall`` lines.

    Args:
        root: Framework checkout.

    Returns:
        list[str]: Dirty paths; empty when clean.
    """
    result = git(["status", "--porcelain", "-uall"], cwd=root)
    if result.returncode != 0:
        return []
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


def checkout_tag(root: Path, tag: str) -> bool:
    """Detach HEAD at ``tag``.

    Args:
        root: Framework checkout.
        tag: Version tag to check out.

    Returns:
        bool: True when git exited 0.
    """
    result = git(["checkout", "--detach", tag], cwd=root, timeout=30)
    if result.returncode != 0:
        err = (result.stderr or result.stdout).strip().replace("\n", " ")[:200]
        print(f"[sync_agents_pin] checkout {tag} failed ({err})")
        return False
    return True


def verify_tag(root: Path, tag: str) -> bool:
    """Accept ``tag`` only when ``git verify-tag`` validates its SSH signature.

    The trust anchor is ``config/allowed_signers`` of the checkout currently
    pinned, read before the checkout moves. Fails closed: a missing
    ``allowed_signers``, a missing ``ssh-keygen``, a timeout, an unsigned tag
    and a signature by an unlisted key all return False.

    The call names every verifying program, because git otherwise takes them
    from the repository configuration (``KI-066-30``). The signature block, not
    ``gpg.format``, picks the backend, so the OpenPGP and X.509 programs are set
    to a path that cannot run. Both ``tag`` and ``refs/tags/<tag>`` are
    verified: a ref such as ``refs/<tag>`` takes precedence over the tag for
    the bare name that the callers resolve.

    Args:
        root: Framework checkout (current pin).
        tag: Version tag about to be checked out.

    Returns:
        bool: True only when git exited 0.
    """
    signers = root / ALLOWED_SIGNERS
    if not signers.is_file():
        print(f"[sync_agents_pin] cannot verify {tag}: {ALLOWED_SIGNERS} missing")
        return False
    ssh_keygen = shutil.which("ssh-keygen")
    if ssh_keygen is None:
        print(f"[sync_agents_pin] cannot verify {tag}: ssh-keygen not found")
        return False
    args = [
        "-c", "gpg.format=ssh",
        "-c", f"gpg.ssh.program={os.path.abspath(ssh_keygen)}",
        "-c", f"gpg.openpgp.program={os.devnull}",
        "-c", f"gpg.x509.program={os.devnull}",
        "-c", f"gpg.ssh.allowedSignersFile={signers}",
        "verify-tag", tag, f"refs/tags/{tag}",
    ]
    try:
        result = git(args, cwd=root, timeout=30)
    except subprocess.TimeoutExpired:
        print(f"[sync_agents_pin] verify-tag {tag} timed out")
        return False
    if result.returncode != 0:
        err = (result.stderr or result.stdout).strip().replace("\n", " ")[:200]
        print(f"[sync_agents_pin] tag {tag} has no valid signature ({err})")
        return False
    return True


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


def bump_if_behind(root: Path, current: str | None, latest: str) -> int:
    """Checkout ``latest`` when it is newer than ``current``.

    Args:
        root: Framework checkout.
        current: Tag at HEAD, or None if untagged.
        latest: Newest version tag after fetch.

    Returns:
        int: 0 bumped or already current; 2 dirty-while-behind or unverified signature.
    """
    if current is not None and parse_version(current) >= parse_version(latest):
        print(f"[sync_agents_pin] pin current ({current})")
        return 0
    dirty = porcelain(root)
    if dirty:
        print(
            "[sync_agents_pin] `.agents` is dirty and behind "
            f"{latest} — not overwriting. Stash or move host files, then "
            "re-run `/agents:start`.",
            file=sys.stderr,
        )
        return 2
    if not verify_tag(root, latest):
        return 2
    before = git(["rev-parse", "HEAD"], cwd=root).stdout.strip()
    if not checkout_tag(root, latest):
        return 2
    was = current if current is not None else "untagged"
    print(
        f"[sync_agents_pin] bumped {was} -> {latest}. "
        "Host gitlink is dirty until committed. Read `.agents/CHANGELOG.md`. "
        "If `agents.md` §0 Rule Contexts gained a file, read it (advisory)."
    )
    shipped = shipped_host_ids(root, before, latest)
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
        latest: The tag just checked out.

    Returns:
        list[str]: Cited ids, deduplicated, in CHANGELOG order; empty when
        ``before`` is unknown or the diff cannot be read.
    """
    if not before:
        return []
    diff = git(["diff", "--unified=0", before, latest, "--", "CHANGELOG.md"], cwd=root)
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
