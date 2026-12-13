"""Refuse to seal a session while a branch still holds unintegrated work.

`close_workflow.md` pushes `ai-sprint/[ID]` and leaves it unmerged, because
`RA-12` reserves merging for `deployment_workflow.md`. When deployment is not
run, the branch survives — by design, and invisibly. Nothing ever checked.

**Why `git branch --merged` is the wrong instrument here.** `deployment` merges
with `gh pr merge --squash`. A squash merge creates one new commit whose SHA is
not a descendant of the branch, so the branch never appears in
`git branch --merged`, however completely its work landed. Verified on this
repository: `git log --all --merges` after v4.3.0 shows zero merge commits, yet
five pull requests were integrated.

`git cherry` is better but not sufficient either: it compares per-commit
patch-ids, so it recognises a fast-forward, a rebase or a cherry-pick, and
still misses a multi-commit branch collapsed into one. The authoritative signal
for a squash workflow is the pull request state, so that is consulted first and
`git cherry` is the offline fallback. Anything neither can prove is reported,
not assumed — and a false positive is answered with a recorded waiver rather
than by weakening the check.

**That promise used to be broken by this file's own code.** The pull-request
lookup returned a plain bool and mapped any non-zero exit to `False`, so
"I could not find out" became "no merged PR exists". Measured against the live
API: **2 of 12 calls returned `rc=1`, `HTTP 503`**. Since `content_is_integrated`
already returns `False` for every squash-merged branch, one 503 was enough to
flip an *integrated* branch to unintegrated. Two triple-runs of `audit` on an
unchanged tree exited `0,2,0` and `0,0,2`, **accusing a different branch each
time** — the signature of a per-call failure rather than a property of any
branch. The verdict was therefore assumed, not reported, and the operator was
steered toward a permanent waiver for a healthy branch: exactly the "weakening
the check" this docstring warns against, produced by the check itself.

So the lookup is now **three-valued** — `YES` / `NO` / `UNKNOWN` — and `UNKNOWN`
is carried through to the report as its own category. **It still blocks**, and
that is deliberate: a real outage that passed the gate would be a false green,
which is the same defect inverted. What changes is that the report names the
cause. A retry with backoff makes the state rare; the third value makes it
honest.

**Signals, in the order `classify` asks them for each branch** (KI-060-50, D36):

1. `git cherry` — every commit has a patch-id equivalent in the base.
2. Equal content — the paths the branch changed since its merge-base with the
   base (`git diff --name-only --no-renames -z`) are a non-empty set and none of
   them still differs between the base and the branch. This is what recognises a
   multi-commit branch squash-merged into the base without the network.
3. Carried — the branch tip is an ancestor of `HEAD` and `HEAD` is a checked-out
   `ai-sprint/*` or `hotfix/*` branch, the branches `deployment_workflow.md`
   merges. Reported with that branch name; it neither blocks nor is pruned.
4. Merged pull request state (`gh`), three-valued. A refusal with
   `operation not permitted` is not retried, and its report omits the advice
   that the cause is usually transient.

invoked_by: close_workflow.md#branch_audit (audit), close_workflow.md#local_prune
(prune), deployment_workflow.md#local_prune (prune after merge). Close runs
prune *before* the branch is integrated, so it cannot delete the branch just
published; deployment re-invokes prune after `gh pr merge --squash`.

Usage:
    python3 scripts/branch_sovereignty.py audit
    python3 scripts/branch_sovereignty.py prune

Exit codes:
    0 — nothing unintegrated (audit), or pruning finished
    2 — unintegrated branches remain, or integration could not be determined:
        the session must not be sealed either way (RA-11)
"""

import argparse
import fnmatch
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import NamedTuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _root import agents_root

# **Mixed scope, deliberately**: every git command below runs against the HOST
# repository in the cwd, while the waiver list is FRAMEWORK data. As a bare
# relative path this was read from wherever the caller stood, so running the
# gate from any other directory found no waivers and said nothing about it —
# a declared exception silently ignored reads exactly like no exception.
WAIVERS = agents_root() / "config" / "abandoned_branches.json"

# Three answers, because two cannot express doubt. The whole finding behind this
# file's second docstring paragraph is that `NO` and `UNKNOWN` were the same value.
YES, NO, UNKNOWN = "yes", "no", "unknown"

# A fourth state that is not an answer about the pull request: the branch's work
# is inside the branch the session is carrying to deployment.
CARRIED = "carried"
CARRIER_PATTERNS = ("ai-sprint/*", "hotfix/*")

# Sandboxed `gh` cannot read its configuration; retrying cannot change that.
REFUSAL_MARKER = "operation not permitted"

# A transient API failure is common enough to be worth retrying and rare enough
# that three attempts collapse it: 2-in-12 per call becomes roughly 1-in-200.
ATTEMPTS = 3
BACKOFF_SECONDS = 1.5

# `gh` exiting non-zero does not always mean the lookup failed — sometimes it
# means there is nothing to look up, and the two must not share a verdict.
# Where no GitHub repository is reachable at all, no merged pull request can
# exist, so the honest answer is NO rather than UNKNOWN. Getting this wrong
# would trade an intermittently-wrong gate for a permanently-closed one: every
# local-only repository, and every test running in a bare temporary repo, would
# refuse its own seal forever.
#
# These strings are empirical — each was produced by running the exact query
# against a repository in that state, not recalled. Deliberately absent:
# `Could not resolve to a Repository`, which means either the repository does
# not exist or the token cannot see it. That is genuinely undetermined, and a
# misconfigured remote should surface rather than read as clean.
NO_GITHUB_SIDE = (
    "no git remotes found",
    "not a git repository",
    "none of the git remotes",
)


def git(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], capture_output=True, text=True, check=False)


def base_branch() -> str:
    """The integration branch, `main` unless the repository says otherwise."""
    result = git("symbolic-ref", "--quiet", "--short", "refs/remotes/origin/HEAD")
    if result.returncode == 0 and result.stdout.strip():
        return result.stdout.strip().split("/", 1)[-1]
    return "main"


def current_branch() -> str | None:
    """The checked-out branch, or None on a detached HEAD."""
    result = git("symbolic-ref", "--quiet", "--short", "HEAD")
    return result.stdout.strip() if result.returncode == 0 else None


def local_branches(base: str) -> list[str]:
    """Every local branch except the base and the one currently checked out.

    Deliberately not filtered to `ai-sprint/*`: this repository has never used
    that prefix (`git log --all` records no such reference), and a check scoped
    to a naming convention the repository does not follow reports clean on a
    dirty tree — the failure `revdoc` Phase 4 documents.

    **The checked-out branch is excluded, and that is not a weakening.**
    `close_workflow.md` Phase 5.5 runs this while the sprint branch holds the
    sprint's own commits, and Phase 6 of the same workflow states that branch
    stays unmerged until `deployment_workflow.md` integrates it. Auditing it
    here refused every seal for the branch being sealed — verified on
    `ai-sprint/024`, where `audit` passed until the first commit and then exited
    `2` naming that same branch, advising `/agents:deployment` to integrate what
    Phase 6 says must not be integrated yet. What this check exists to catch is
    stated in its own docstring: branches left behind by *earlier* sprints. The
    branch whose close is executing is the subject of the close, not a leftover.
    """
    result = git("for-each-ref", "--format=%(refname:short)", "refs/heads/")
    skip = {base, current_branch()}
    return [b for b in result.stdout.split() if b not in skip]


def load_waivers() -> dict[str, str]:
    """Branches the human has declared abandoned, with a reason."""
    if not WAIVERS.exists():
        return {}
    data = json.loads(WAIVERS.read_text(encoding="utf-8"))
    return {entry["branch"]: entry["reason"] for entry in data.get("abandoned", [])}


def _one_pr_lookup(branch: str) -> tuple[str | None, str, bool]:
    """Run one `gh pr list` lookup and classify its result.

    Isolates the per-attempt work of `merged_pr_exists` so that its retry loop
    does not have to nest a `try`/`except` inside two `if` levels of its own.

    Args:
        branch: local branch name, used as the pull request's head ref.

    Returns:
        tuple: `(verdict, error, retryable)`. `verdict` is `YES`/`NO` when the
            lookup is conclusive, else `None`. `error` is the message to show
            when `verdict` is `None`, else `""`. `retryable` is True only for a
            transient `gh` failure that another attempt might resolve; an
            unparseable response and a confirmed no-GitHub state are both
            terminal, so `retryable` is False for those.
    """
    result = subprocess.run(
        ["gh", "pr", "list", "--state", "merged", "--head", branch, "--json", "number"],
        capture_output=True, text=True, check=False,
    )
    if result.returncode == 0:
        try:
            return (YES if json.loads(result.stdout or "[]") else NO), "", False
        except json.JSONDecodeError:
            error = f"unparseable output: {result.stdout.strip()[:120]}"
            return None, error, False

    stderr = result.stderr.strip()
    # Retrying will not conjure a remote. This is an answer, not a failure.
    if any(marker in stderr for marker in NO_GITHUB_SIDE):
        return NO, "", False

    error = stderr.splitlines()[0][:120] if stderr else f"exit {result.returncode}"
    if REFUSAL_MARKER in stderr.lower():
        refused = f"{error} (the sandbox denies the read of the gh configuration)"
        return None, refused, False
    return None, error, True


def merged_pr_exists(branch: str) -> tuple[str, str, bool]:
    """Whether a merged pull request exists for `branch` — or that it is unknown.

    Authoritative for a squash workflow, and the only signal that recognises one.
    Returns a **three-valued** answer rather than a bool, because the two things
    this used to conflate are not the same fact: "no merged PR exists" is a
    finding about the repository, while "the lookup failed" is a finding about
    the network. Reporting the second as the first is what made this gate
    intermittently accuse healthy branches.

    Args:
        branch: local branch name, used as the pull request's head ref.

    Returns:
        tuple: `(state, cause, retryable)`. `state` is `YES`, `NO`, or
            `UNKNOWN`. `NO` also covers every state in which no GitHub
            repository can be reached at all (see `NO_GITHUB_SIDE`), since no
            pull request can exist there. `UNKNOWN` covers `gh` being absent, a
            refusal, a request that kept failing, and unparseable output — each
            logged with its cause rather than silently folded into a verdict
            (`agents.md §1 exception_handling`). `cause` is `""` unless the
            state is `UNKNOWN`. `retryable` is True only when `gh` exited
            non-zero with a message that is neither the refusal nor a
            no-GitHub state; absent `gh`, a refusal and unparseable output are
            not retryable.
    """
    if not shutil.which("gh"):
        print(f"   ℹ️  {branch}: `gh` is not installed, so pull request state "
              f"cannot be read here.", file=sys.stderr)
        return UNKNOWN, "`gh` is not installed", False

    cause, retryable, calls = "", False, 0
    for attempt in range(1, ATTEMPTS + 1):
        calls = attempt
        verdict, cause, retryable = _one_pr_lookup(branch)
        if verdict is not None:
            return verdict, "", False
        if not retryable:
            break
        if attempt < ATTEMPTS:
            time.sleep(BACKOFF_SECONDS * attempt)

    print(f"   ⚠️  {branch}: pull request state undetermined after {calls} "
          f"attempt(s) — {cause}", file=sys.stderr)
    return UNKNOWN, cause, retryable


def content_is_integrated(branch: str, base: str) -> bool:
    """True when every commit on `branch` has an equivalent in `base`.

    Recognises fast-forward, rebase and cherry-pick. Does NOT recognise a
    multi-commit branch squashed into one — see the module docstring.
    """
    result = git("cherry", base, branch)
    if result.returncode != 0:
        return False
    return not any(line.startswith("+") for line in result.stdout.splitlines())


def _changed_paths(old: str, new: str) -> set[str] | None:
    """Paths that differ between two revisions, or None when git cannot say.

    `-z` and `--no-renames` make every path appear as its own entry, so a rename
    contributes both its old and its new path.
    """
    result = git("diff", "--name-only", "--no-renames", "-z", old, new)
    if result.returncode != 0:
        return None
    return {path for path in result.stdout.split("\0") if path}


def equal_content_integrated(branch: str, base: str) -> bool:
    """True when the base already holds every path the branch changed.

    A = paths changed between the merge-base and the branch; B = paths that still
    differ between the base and the branch. Integrated when A is not empty and
    A and B share no path. An empty A, a failing `git merge-base` or a failing
    `git diff` proves nothing, so the answer is False. Recognises a squash merge
    of a multi-commit branch, which `git cherry` cannot.
    """
    merge_base = git("merge-base", base, branch)
    if merge_base.returncode != 0:
        return False
    changed = _changed_paths(merge_base.stdout.strip(), branch)
    differing = _changed_paths(base, branch)
    if not changed or differing is None:
        return False
    return not changed & differing


def is_carried(branch: str, head: str | None) -> bool:
    """True when `branch` is inside a checked-out `ai-sprint/*` or `hotfix/*`.

    Args:
        branch: local branch name.
        head: the checked-out branch name, None on a detached HEAD.
    """
    if head is None:
        return False
    if not any(fnmatch.fnmatchcase(head, pattern) for pattern in CARRIER_PATTERNS):
        return False
    return git("merge-base", "--is-ancestor", branch, "HEAD").returncode == 0


def _state_of(branch: str, base: str, head: str | None) -> tuple[str, str, bool]:
    """Ask the signals in order and return `(state, cause, retryable)`."""
    if content_is_integrated(branch, base) or equal_content_integrated(branch, base):
        return YES, "", False
    if is_carried(branch, head):
        return CARRIED, "", False
    return merged_pr_exists(branch)


class Classification(NamedTuple):
    """The result of `classify`; `indeterminate` maps branch to `(cause, retryable)`."""

    integrated: list[str]
    unintegrated: list[str]
    indeterminate: dict[str, tuple[str, bool]]
    carried: list[str]
    waivers: dict[str, str]


def classify(base: str) -> Classification:
    """Split local branches into integrated, unintegrated, indeterminate, carried and waived.

    The signals are asked in cost order (see the module docstring): the local
    ones first, so a branch they can already prove never reaches the network.
    Only what they cannot prove costs a pull request lookup.

    **The condition is spelled out rather than chained**, because the previous
    `content_is_integrated(...) or merged_pr_exists(...)` cannot survive a
    three-valued answer: `NO` and `UNKNOWN` are non-empty strings, so both are
    truthy and *every* branch would be reported integrated. A silent inversion of
    this gate is worse than the flakiness it replaces.

    Returns:
        Classification: the five groups; `indeterminate` keeps the cause and the
            retryable flag of each branch for `audit`.
    """
    waivers = load_waivers()
    integrated, unintegrated, carried = [], [], []
    indeterminate: dict[str, tuple[str, bool]] = {}
    # A dict dispatch, not `if state == YES: ... elif ...: ... else: ...`:
    # the elif chain nests one `If` inside another in the AST, pushing the
    # final `else` branch to depth 4. `.get` keeps every branch at depth 2.
    buckets = {YES: integrated, NO: unintegrated, CARRIED: carried}
    head = current_branch()
    for branch in local_branches(base):
        if branch in waivers:
            continue
        state, cause, retryable = _state_of(branch, base, head)
        bucket = buckets.get(state)
        if bucket is None:
            indeterminate[branch] = (cause, retryable)
        else:
            bucket.append(branch)
    return Classification(integrated, unintegrated, indeterminate, carried, waivers)


def _report_indeterminate(indeterminate: dict[str, tuple[str, bool]]) -> None:
    """Name each undetermined branch; advise a re-run only when one is retryable."""
    print(
        f"\n⚠️  {len(indeterminate)} branch(es) could NOT be determined; "
        f"the seal is refused because unproven is not the same as clean:",
        file=sys.stderr,
    )
    for branch in indeterminate:
        print(f"   • {branch}", file=sys.stderr)
    rerun = ""
    if any(retryable for _, retryable in indeterminate.values()):
        rerun = "Re-run this check: the cause is usually transient. "
    print(
        "\n   This is not an accusation. `git cherry` cannot see a squash "
        "merge, and the pull request lookup did not answer — so nothing "
        "here says the work is missing, only that it is unproven.\n"
        f"   {rerun}Do NOT record "
        "a waiver for these — a waiver is permanent and would silence a "
        "branch that may be perfectly integrated.",
        file=sys.stderr,
    )


def audit(base: str) -> int:
    """Report each branch's integration state; refuse the seal unless all are proven.

    Both failure categories exit `2` (`RA-11`), and they are reported separately
    on purpose. An unintegrated branch is a finding about the repository and has
    a remedy the operator can act on. An indeterminate one is a finding about the
    network and has a different remedy — retry — so offering the waiver there
    would invite disabling the check for a branch that was never at fault.
    """
    integrated, unintegrated, indeterminate, carried, waivers = classify(base)

    for branch, reason in waivers.items():
        print(f"⚪ {branch} — waived: {reason}")
    for branch in integrated:
        print(f"✅ {branch} — work is in {base}")
    for branch in carried:
        print(f"🔗 {branch} — carried by {current_branch()}, integrated when it is")

    if unintegrated:
        print(
            f"\n❌ {len(unintegrated)} branch(es) still hold unintegrated work; "
            f"the session must not be sealed:",
            file=sys.stderr,
        )
        for branch in unintegrated:
            print(f"   • {branch}", file=sys.stderr)
        print(
            f"\n   Run `/agents:deployment` to integrate them — merging is that "
            f"protocol's job, not this one's (RA-12), and it holds the Tester "
            f"signature and the observed-green CI gate (RA-13).\n"
            f"   If a branch is genuinely abandoned, record it in {WAIVERS} "
            f"with a reason; an undeclared exception is how this check gets "
            f"disabled instead of answered.",
            file=sys.stderr,
        )

    if indeterminate:
        _report_indeterminate(indeterminate)

    if unintegrated or indeterminate:
        return 2

    print("\n✅ No unintegrated branches. Safe to seal.")
    return 0


def origin_has_head(branch: str) -> bool:
    """True when `origin` still holds a head named `branch`.

    `git remote prune origin` only drops stale tracking refs after the remote
    head is already gone. GitHub `delete_branch_on_merge` is an independent
    remote-side setting and is `false` on this nucleus (measured 2026-08-25
    with `gh api repos/:owner/:repo --jq .delete_branch_on_merge`), so a
    squash-merged origin head survives unless something deletes it.
    """
    remotes = git("remote")
    if remotes.returncode != 0 or "origin" not in remotes.stdout.split():
        return False
    result = git("ls-remote", "--heads", "origin", branch)
    if result.returncode != 0:
        cause = (result.stderr.strip() or f"exit {result.returncode}")[:120]
        print(f"   ℹ️  {branch}: origin lookup failed — {cause}", file=sys.stderr)
        return False
    return bool(result.stdout.strip())


def delete_origin_head(branch: str) -> None:
    """Delete `origin/<branch>` when that head still exists."""
    if not origin_has_head(branch):
        return
    result = git("push", "origin", "--delete", branch)
    if result.returncode == 0:
        print(f"🧹 deleted origin/{branch}")
        return
    cause = (result.stderr.strip() or f"exit {result.returncode}")[:120]
    print(f"⚠️  origin/{branch}: {cause}", file=sys.stderr)


def prune(base: str) -> int:
    """Delete only branches whose integration was proven.

    Deletion is irreversible, so `integrated` is the only category acted on.
    Indeterminate branches are left alone and named — the third value costs one
    extra run here, and buys never deleting a branch on the strength of a lookup
    that did not answer.

    Proven-integrated origin heads are deleted first (`git push origin --delete`).
    `git remote prune origin` then drops leftover tracking refs; it cannot
    delete a live origin head, which is why origin survived PRs #51 and #52.
    """
    integrated, unintegrated, indeterminate, carried, _ = classify(base)
    for branch in integrated:
        delete_origin_head(branch)
        result = git("branch", "-D", branch)
        print(f"🧹 deleted {branch}" if result.returncode == 0 else f"⚠️  {branch}: {result.stderr.strip()}")
    git("remote", "prune", "origin")
    if carried:
        print(f"⚠️  Left untouched (carried by {current_branch()}): {', '.join(carried)}")
    if unintegrated:
        print(f"⚠️  Left untouched (not integrated): {', '.join(unintegrated)}")
    if indeterminate:
        print(f"⚠️  Left untouched (integration undetermined, re-run to resolve): "
              f"{', '.join(indeterminate)}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("command", choices=["audit", "prune"])
    args = parser.parse_args()
    base = base_branch()
    return audit(base) if args.command == "audit" else prune(base)


if __name__ == "__main__":
    sys.exit(main())
