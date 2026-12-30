"""Verify a role left the sprint artifact the registry assigns it.

Reads ``config/artifact_registry.json``. Given ``--role`` and ``--sprint-dir``,
exits ``2`` when any ``required`` sprint-scoped artifact whose ``role`` matches
is absent from that directory, or when a Double-Gate role that is due left no
Gate row in ``SPRINT_LOG.md`` (registry ``gate_evidence``; the role is due once
the gate before it has an APPROVED or RECORD row).

From the ``rounds`` start sprint of ``check_gate_log.rule_starts`` on (the
sprint id is read from the directory name; a host sets the start in
``.agents-gate-log.json`` at the root that holds that directory), a Double-Gate
role also exits ``2``, due or not, on:
``round_findings`` of that script for its gate (a Gate cell of neither gate
counts for both); a visible verdict row of its gate whose Round is not an
integer; or a ``gate_evidence`` token that is not one of ``GATE_PREFIXES``.
A directory name without a sprint id, and an earlier sprint, get none of these.
A ``.agents-gate-log.json`` that ``rule_starts`` cannot use is itself a finding
of a Double-Gate role; it is read only where ``check_gate_log.py`` reads it (a
gate log, a sprint id of ``SKIP_BEFORE`` or more, a host).

``--role`` accepts either form: the registry display name (``Rule Validator``)
or the profile name the rest of the framework uses (``rule_validator``). Until
Sprint 034 only the first worked, and the second returned zero matches — which
this script reported as success. Every caller using the framework's own role
vocabulary was therefore approving empty directories (D17).

invoked_by: Makefile 'role-artifacts' target; workflows/pipeline_workflow.md
Phase 7; workflows/deployment_workflow.md ledger_seal (unit F-05). The shipped
``claude/settings.hooks.json`` has no ``SubagentStop`` entry; ``--from-hook``
runs only where a settings file still calls it.

Usage:
    python3 scripts/check_role_artifact.py --role Orchestrator --sprint-dir docs/sprints/027-core-pipeline
    python3 scripts/check_role_artifact.py --role rule_validator --sprint-dir ...
    python3 scripts/check_role_artifact.py --from-hook   # SubagentStop: JSON on stdin
    python3 scripts/check_role_artifact.py --owner-commit HEAD   # ADR-0020 ledger-seal bound

Exit codes:
    0 — nothing above is missing or found, or the registry declares nothing for
        the role
    2 — a required artifact or Gate row is missing, a gate role's rounds are
        refused (above), ``--sprint-dir`` does not exist, or the role is unknown
        (RA-11: only 2 blocks)
    1 — ``--owner-commit`` refusal: the commit is not within the owner_writes bound
    2 — also ``--owner-commit`` only when git fails (bad sha, missing parent,
        or a word git cannot resolve to a revision)

``--owner-commit`` takes a revision git resolves (``HEAD`` or a SHA) and checks
that commit alone; the deployment step runs it with ``HEAD`` at the seal commit.

The CLI refuses an unrecognised role; ``--from-hook`` only warns, because a
SubagentStop payload carries arbitrary agent types including the runtime's own
built-ins, and blocking those would stop unrelated subagents.

``--from-hook`` resolves the sprint directory against the repository the gate
*audits*, never against this process's own working directory (F-051-R3,
Sprint 052 D4). A subagent starts in, and cannot change, the parent
session's own cwd (Claude Code ``sub-agents.md``/``hooks.md``: a Bash ``cd``
does not persist inside a subagent), so the SubagentStop payload's ``cwd``
is the **parent session's** directory even when the gate subagent audited a
nested clone opened for ``agents.md §4 feedback_upstream`` — it does not,
by itself, distinguish the two repositories.

The declared contract (Sprint 052 U17/U18 add this to
``agents/qa_agent.md`` / ``agents/tester_agent.md``'s final-message
register): a gate's own final message is the only thing that knows which
repository it audited, so ``--from-hook`` reads
``payload["last_assistant_message"]`` for a line of the exact form (key
case-insensitive, path may be wrapped in backticks)::

    Audited repository: `/absolute/path/to/repository`

Resolution order, each tried with ``git rev-parse --show-toplevel``, first
match wins: (1) the declared ``Audited repository:`` line, (2) the
payload's own ``cwd``, (3) this process's own working directory when
neither of the above resolves to a git working tree.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _root import agents_root

ACTIVE_STATE = Path("docs/active_state.json")

# Sprint 052 U17/U18 contract: a gate's final message declares the
# repository it audited with this exact line (key case-insensitive, path
# optionally backticked). See module docstring.
_AUDITED_REPO_RE = re.compile(
    r"(?i)audited repository:\s*`?(?P<path>[^`\r\n]+?)`?\s*(?:\r?\n|$)"
)

# Profile name (agent frontmatter ``name``, or the snake_case filename the
# framework writes in task_scope.md) → artifact_registry role display name.
# Every profile in agents/ is listed: an absent one used to fall through to a
# fabricated Title Case string that no registry entry matched, and zero matches
# read as success.
_AGENT_TYPE_TO_ROLE = {
    "principal-agent": "Principal Agent",
    "orchestrator": "Orchestrator",
    "agent-orchestrator": "Agent Orchestrator",
    "skill-architect": "Skill Architect",
    "rule-validator": "Rule Validator",
    "devops-agent": "DevOps Agent",
    "governance-learner": "Governance Learner",
    "qa-agent": "QA Agent",
    "tester-agent": "Tester Agent",
    "doc-orchestrator": "Doc Orchestrator",
    "implementer-agent": "Implementer Agent",
    "token-economy-agent": "Token Economy Agent",
    "git-sync-agent": "Git Sync Agent",
    "topology-mapper": "Topology Mapper",
}


def _registry() -> dict:
    """Return the parsed framework registry.

    Returns:
        dict: ``config/artifact_registry.json`` as parsed JSON.
    """
    path = agents_root() / "config" / "artifact_registry.json"
    return json.loads(path.read_text(encoding="utf-8"))


def load_registry() -> list[dict]:
    """Return the artifacts list from the framework registry.

    Returns:
        list[dict]: The registry's ``artifacts`` entries, empty when absent.
    """
    return list(_registry().get("artifacts") or [])


def gate_evidence() -> dict[str, str]:
    """Map each registry role display name to the token its ``Gate`` cell must start with.

    Returns:
        dict[str, str]: ``gate_evidence.roles`` from the registry, empty when absent.
    """
    block = _registry().get("gate_evidence") or {}
    return dict(block.get("roles") or {})


def known_roles() -> set[str]:
    """Role display names the registry declares, artifacts and gates alike.

    Returns:
        set[str]: Every artifact ``role`` plus every gate-evidence role.
    """
    roles = {entry.get("role") for entry in load_registry() if entry.get("role")}
    return roles | set(gate_evidence())


def missing_for_role(role: str, sprint_dir: Path) -> list[str]:
    """Filenames required for ``role`` that are absent under ``sprint_dir``.

    Args:
        role: Registry role display name.
        sprint_dir: Sprint directory to inspect.

    Returns:
        list[str]: Required sprint-scope filenames of ``role`` that do not exist.
    """
    missing: list[str] = []
    for entry in load_registry():
        if entry.get("scope") != "sprint":
            continue
        if not entry.get("required"):
            continue
        if entry.get("role") != role:
            continue
        filename = entry.get("filename")
        if not filename:
            continue
        if not (sprint_dir / filename).is_file():
            missing.append(str(filename))
    return missing


def role_from_agent_type(agent_type: str) -> str | None:
    """Map a profile name to a registry role display name, or None if unknown.

    Purely lexical: it does not assert the registry declares the result. The
    Title Case fallback this function used to have is gone — it manufactured
    names like ``Qa Agent`` that matched nothing, and matching nothing was
    reported as success.

    Args:
        agent_type (str): Profile name in any case, ``-`` or ``_`` separated.

    Returns:
        str | None: Registry display name, or None when unrecognised.
    """
    key = agent_type.strip().lower().replace("_", "-")
    if not key:
        return None
    return _AGENT_TYPE_TO_ROLE.get(key)


def resolve_role(name: str) -> str | None:
    """Accept a display name or a profile name; return the display name.

    Args:
        name (str): ``Rule Validator`` or ``rule_validator``, either accepted.

    Returns:
        str | None: Registry display name, or None when unrecognised.
    """
    raw = name.strip()
    if not raw:
        return None
    if raw in known_roles():
        return raw
    return role_from_agent_type(raw)


def _git_toplevel(path: Path) -> Path | None:
    """Return the git repository root containing ``path``, or None outside one.

    Runs ``git rev-parse --show-toplevel`` anchored at ``path`` itself (or
    its nearest existing ancestor — the sprint directory this script is
    asked about may not exist yet). This is "the anchor of the repository
    the gate audits" (``agents.md §3 jurisdiction``), which is not
    necessarily this process's own working directory (F-051-R3).

    Args:
        path: A path inside, or naming, the repository to anchor to.

    Returns:
        Path | None: Absolute repository root, or None when ``path`` is not
            inside a git working tree, or ``git`` cannot be run at all.
    """
    start = path if path.is_dir() else path.parent
    try:
        result = subprocess.run(
            ["git", "rev-parse", "--show-toplevel"],
            cwd=start,
            capture_output=True,
            text=True,
            check=False,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        print(f"⚠️ [ROLE-ARTIFACT] git rev-parse failed for {start}: {exc}", file=sys.stderr)
        return None
    if result.returncode != 0 or not result.stdout.strip():
        return None
    return Path(result.stdout.strip())


def _declared_audited_path(payload: dict) -> Path | None:
    """Extract the gate's self-declared audited repository, if any.

    Reads ``payload["last_assistant_message"]`` for the U17/U18 contract
    line ``Audited repository: <path>`` (key case-insensitive, path
    optionally backticked — see module docstring). This, not the payload's
    ``cwd``, is the only field that can name a repository other than the
    parent session's own: a subagent starts in, and cannot change, the
    parent session's cwd (F-051-R3 rework — the original fix read ``cwd``
    for this and modelled a payload shape Claude Code does not produce).

    Args:
        payload: Parsed SubagentStop JSON.

    Returns:
        Path | None: The declared path, or None when no such line is
            present in the message.
    """
    message = str(payload.get("last_assistant_message") or "")
    match = _AUDITED_REPO_RE.search(message)
    if not match:
        return None
    return Path(match.group("path").strip())


def _audited_root(candidates: list[Path]) -> Path:
    """Repository root to resolve the sprint anchor against (D4, F-051-R3).

    Args:
        candidates: Paths inside the repository the gate audits, tried in
            priority order (the declared ``Audited repository:`` line, then
            the payload's own ``cwd``). An empty list is the "no path was
            given" case.

    Returns:
        Path: ``git rev-parse --show-toplevel`` of the first candidate that
            names a path inside a git working tree. The process's own
            current working directory in every other case — both "no
            candidate was given" (the documented fallback, D4) and "no
            given candidate is inside a git repository". The second case is
            deliberately the same fallback rather than a hard fail-closed
            exit: this function only feeds ``sprint_dir_from_anchor``,
            whose only caller (``main_from_hook``) already treats an
            unresolved sprint as an advisory skip, never a block — see its
            docstring — so failing closed here would add a stricter
            failure mode than the one the hook was designed to have.
    """
    for candidate in candidates:
        toplevel = _git_toplevel(candidate)
        if toplevel is not None:
            return toplevel
    return Path.cwd()


def sprint_dir_from_anchor(
    anchor: Path | None = None, audited_paths: list[Path] | None = None
) -> Path | None:
    """Derive ``docs/sprints/[ID]-[Layer]-[App]`` from the audited anchor.

    Args:
        anchor: Explicit path to ``active_state.json``, overriding root
            resolution entirely (direct callers/tests only). None resolves
            it from ``audited_paths`` instead (D4).
        audited_paths: Paths inside the repository the gate audits, in
            priority order. Resolved to a repository root via ``git
            rev-parse --show-toplevel`` (F-051-R3), first match wins, so the
            returned directory belongs to that repository, never to this
            process's own working directory.

    Returns:
        Path | None: Absolute sprint directory, or None when no current
            sprint is recorded or the anchor file is unreadable.
    """
    root = _audited_root(list(audited_paths or []))
    resolved_anchor = anchor if anchor is not None else root / ACTIVE_STATE
    if not resolved_anchor.is_file():
        return None
    try:
        state = json.loads(resolved_anchor.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return None
    sprint = state.get("current_sprint") or {}
    sprint_id = sprint.get("id")
    if sprint_id is None:
        return None
    layer = sprint.get("layer") or "core"
    app = sprint.get("app") or "pipeline"
    return root / f"docs/sprints/{int(sprint_id):03d}-{layer}-{app}"


def _table_cells(header: list[str], rows: list[list[str]]) -> list[tuple[str, str]]:
    """Return ``(Gate cell, Verdict cell)`` per row of one table; none without a Gate column.

    Args:
        header: Column names of the table.
        rows: Data rows as lists of cells.

    Returns:
        list[tuple[str, str]]: One pair per row long enough to hold a Gate cell; the
            Verdict cell is empty when the table or the row has none.
    """
    if "Gate" not in header:
        return []
    gate = header.index("Gate")
    verdict = header.index("Verdict") if "Verdict" in header else None
    out: list[tuple[str, str]] = []
    for row in rows:
        if len(row) <= gate:
            continue
        cell = row[verdict] if verdict is not None and len(row) > verdict else ""
        out.append((row[gate].strip(), cell))
    return out


def _gate_cells(log: Path) -> list[tuple[str, str]]:
    """Return ``(Gate cell, Verdict cell)`` for every gate-table row in ``log``.

    Args:
        log: Path of a ``SPRINT_LOG.md``.

    Returns:
        list[tuple[str, str]]: Pairs from every table whose header holds ``Verdict``.
    """
    from check_gate_log import gate_tables

    cells: list[tuple[str, str]] = []
    for header, rows in gate_tables(log.read_text(encoding="utf-8")):
        cells.extend(_table_cells(header, rows))
    return cells


def _predecessor_passed(role: str, tokens: dict[str, str], cells: list[tuple[str, str]]) -> bool:
    """True when the gate that precedes ``role`` in the registry left a passing row.

    The Double-Gate runs in registry order (QA, then Tester). A role is due
    only once the previous gate has an ``APPROVED`` or ``RECORD`` row; the
    first gate has no predecessor and is always due. ``SubagentStop`` fires on
    every stop of that agent type, including mid-sprint dispatches, so
    demanding the later row earlier blocks a legitimate log (B-7).

    Args:
        role: Registry role display name.
        tokens: Gate-evidence map from ``gate_evidence``, in registry order.
        cells: ``(Gate cell, Verdict cell)`` pairs from ``_gate_cells``.

    Returns:
        bool: True for the first gate, or when the previous gate has an
            ``APPROVED`` or ``RECORD`` row.
    """
    order = list(tokens)
    index = order.index(role)
    if index == 0:
        return True
    previous = tokens[order[index - 1]]
    return any(
        gate.startswith(previous) and ("APPROVED" in verdict or "RECORD" in verdict)
        for gate, verdict in cells
    )


def missing_gate_row(role: str, sprint_dir: Path) -> str | None:
    """Describe the absent ``Gate`` row for ``role``, or None when it is there.

    A Double-Gate role owns no file of its own, so file existence cannot show
    it ran: ``SPRINT_LOG.md`` is written at Phase 3, long before any gate. The
    evidence is a row inside it. The row is owed only once the role's phase is
    due (the preceding gate approved), see ``_predecessor_passed``.

    Args:
        role (str): Registry role display name.
        sprint_dir (Path): Sprint directory to inspect.

    Returns:
        str | None: What is missing, or None when the role owes no gate row.
    """
    block = _registry().get("gate_evidence") or {}
    tokens = block.get("roles") or {}
    token = tokens.get(role)
    if not token:
        return None
    log = sprint_dir / (block.get("file") or "SPRINT_LOG.md")
    if not log.is_file():
        return f"{log.name} (no gate log to carry the {token!r} row)"

    cells = _gate_cells(log)
    if any(gate.startswith(token) for gate, _ in cells):
        return None
    if not _predecessor_passed(role, tokens, cells):
        return None
    return f"{token!r} row in {log.name}"


def gate_round_findings(role: str, sprint_dir: Path) -> list[str]:
    """Round findings of ``role``'s gate in the sprint log, from the ``rounds`` start on.

    The start sprint is ``check_gate_log.rule_starts`` for the repository that
    holds ``sprint_dir``. The criterion is ``check_gate_log.round_findings``. It
    skips a Round that is not an integer, so those rows of this gate are added
    here.

    Args:
        role: Registry role display name.
        sprint_dir: Sprint directory to inspect.

    Returns:
        list[str]: Finding messages; empty for a role with no gate, a log that
            is absent, or a sprint that the rule does not cover. One message
            naming the file when ``.agents-gate-log.json`` cannot be used.
    """
    from _current_sprint import project_root
    from check_gate_log import (
        GATE_PREFIXES,
        SKIP_BEFORE,
        GateLogConfigError,
        _gate_of,
        _origin,
        _verdict_rows,
        round_findings,
        rule_starts,
    )
    from check_task_scope import sprint_id_from_dir

    block = _registry().get("gate_evidence") or {}
    token = (block.get("roles") or {}).get(role)
    log = sprint_dir / (block.get("file") or "SPRINT_LOG.md")
    sprint_id = sprint_id_from_dir(sprint_dir)
    if not token or sprint_id is None or sprint_id < SKIP_BEFORE or not log.is_file():
        return []
    try:
        start = rule_starts(project_root(sprint_dir))["rounds"]
    except GateLogConfigError as exc:
        return [str(exc)]
    if sprint_id < start:
        return []
    if token not in GATE_PREFIXES:
        return [f"gate_evidence token {token!r} of {role!r} is not one of {GATE_PREFIXES}"]
    text = log.read_text(encoding="utf-8")
    unnumbered = [
        f"gate {cell!r}: Round {number!r} is not an integer"
        for cell, number in _verdict_rows(text)
        if _gate_of(cell) == token and not number.isdecimal()
    ]
    suffix = _origin("rounds", start)
    return [item + suffix for item in round_findings(text, token) + unnumbered]


def _report(role: str, sprint_dir: Path) -> int:
    """Shared exit logic for CLI and --from-hook.

    Args:
        role: Registry role display name.
        sprint_dir: Sprint directory to inspect.

    Returns:
        int: 0 when every required artifact and gate row is present and the
            gate rounds are not refused, 2 otherwise or when ``sprint_dir``
            does not exist.
    """
    if not sprint_dir.is_dir():
        print(f"❌ [ROLE-ARTIFACT] sprint dir not found: {sprint_dir}", file=sys.stderr)
        return 2

    missing = missing_for_role(role, sprint_dir)
    gate_gap = missing_gate_row(role, sprint_dir)
    if gate_gap:
        missing.append(gate_gap)
    problems = [f"missing: {', '.join(missing)}"] if missing else []
    problems += gate_round_findings(role, sprint_dir)
    if problems:
        print(
            f"❌ [ROLE-ARTIFACT] role={role!r} {'; '.join(problems)}",
            file=sys.stderr,
        )
        return 2
    if role not in known_roles():
        print(f"✅ [ROLE-ARTIFACT] role={role!r} — registry declares no artifact")
        return 0
    print(f"✅ [ROLE-ARTIFACT] role={role!r} — required artifacts present")
    return 0


def main_from_hook(stdin_text: str | None = None) -> int:
    """SubagentStop path: read agent_type from stdin JSON; sprint from anchor.

    Exit 0 (advisory skip) when agent_type or sprint cannot be resolved — the
    portable guarantee remains ``make role-artifacts`` / close Phase 2.6.

    Sprint resolution anchors to the repository the gate audited (D4,
    F-051-R3), tried in order: (1) the ``Audited repository:`` line the
    gate's own ``last_assistant_message`` declares (U17/U18 contract — see
    module docstring); (2) the payload's own ``cwd``; (3) this process's own
    working directory. ``cwd`` is checked before falling all the way to the
    process's own cwd because it is occasionally already correct — but it is
    the *parent session's* directory, never the subagent's own (a subagent
    cannot change it), so it cannot by itself distinguish a gate that audited
    a nested clone opened for ``agents.md §4 feedback_upstream`` from one
    that audited the host.

    Args:
        stdin_text: The hook payload; read from stdin when None.

    Returns:
        int: 0 on an advisory skip or when ``_report`` finds nothing, 2 when it
            does (see ``_report``).
    """
    raw = stdin_text if stdin_text is not None else sys.stdin.read()
    try:
        payload = json.loads(raw) if raw.strip() else {}
    except json.JSONDecodeError:
        print("⚠️ [ROLE-ARTIFACT] --from-hook: invalid JSON on stdin; skip", file=sys.stderr)
        return 0

    agent_type = str(payload.get("agent_type") or "")
    role = resolve_role(agent_type)
    if not role:
        print(
            f"⚠️ [ROLE-ARTIFACT] --from-hook: unrecognised agent_type {agent_type!r}; skip",
            file=sys.stderr,
        )
        return 0

    declared = _declared_audited_path(payload)
    raw_cwd = payload.get("cwd")
    candidates = [p for p in (declared, Path(raw_cwd) if raw_cwd else None) if p is not None]
    sprint_dir = sprint_dir_from_anchor(audited_paths=candidates)
    if sprint_dir is None:
        print("⚠️ [ROLE-ARTIFACT] --from-hook: no current_sprint; skip", file=sys.stderr)
        return 0

    return _report(role, sprint_dir)


_VERSION_HEADING_RE = re.compile(r"^## \[v?\d+\.\d+\.\d+\]")
_UNRELEASED_HEADING = "## [Unreleased]"


def _git_out(*args: str) -> str:
    """Run ``git`` in the current working directory and return its stdout.

    Args:
        *args: Git arguments after the program name.

    Returns:
        str: Standard output of the command.

    Raises:
        RuntimeError: When git cannot run or exits non-zero (the message holds stderr).
    """
    try:
        done = subprocess.run(["git", *args], capture_output=True, text=True, check=False)
    except (OSError, subprocess.SubprocessError) as exc:
        raise RuntimeError(f"git could not run: {exc}") from exc
    if done.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} failed: {done.stderr.strip()}")
    return done.stdout


def _owner_bounds_error(path: str, entry: dict) -> str | None:
    """Describe why the registry entry for ``path`` does not bound an owner write.

    Args:
        path: Repository-relative path the commit touches.
        entry: Registry entry whose ``host_path`` or ``nucleus_path`` equals ``path``.

    Returns:
        str | None: The refusal, or None when both bounds are declared.
    """
    block = entry.get("owner_writes")
    if not isinstance(block, dict):
        return f"{path}: registry entry {entry.get('filename')!r} has no owner_writes; the owner may not write it"
    for key in ("max_added_lines", "max_deleted_lines"):
        if not isinstance(block.get(key), int) or isinstance(block.get(key), bool):
            return f"{path}: registry entry {entry.get('filename')!r} owner_writes lacks {key}"
    return None


def _is_ledger_seal(sha: str) -> bool:
    """True when ``sha`` renames ``[Unreleased]`` to a version heading in CHANGELOG.md.

    The rule, read from real seals (``25bd78e``, ``23d5b46``, ``5b591c5``): the
    diff adds a ``## [X.Y.Z]`` or ``## [vX.Y.Z]`` heading line, and the
    ``## [Unreleased]`` heading is either still present after the commit (the
    form every sealed ledger takes, a fresh empty section stays on top) or is
    removed by it.

    Args:
        sha: Commit to inspect.

    Returns:
        bool: Whether both halves of the rule hold.
    """
    diff = _git_out("diff", "-U0", f"{sha}^", sha, "--", "CHANGELOG.md").splitlines()
    added = any(
        line.startswith("+") and not line.startswith("+++") and _VERSION_HEADING_RE.match(line[1:])
        for line in diff
    )
    removed_unreleased = f"-{_UNRELEASED_HEADING}" in diff
    kept = any(
        line.rstrip() == _UNRELEASED_HEADING
        for line in _git_out("show", f"{sha}:CHANGELOG.md").splitlines()
    )
    return added and (removed_unreleased or kept)


def _numstat(sha: str, path: str) -> tuple[int, int]:
    """Return ``(added, deleted)`` lines of ``path`` in ``sha`` by ``git diff --numstat``.

    Args:
        sha: Commit to inspect.
        path: Repository-relative path.

    Returns:
        tuple[int, int]: Added and deleted line counts; ``(0, 0)`` when untouched.
    """
    out = _git_out("diff", "--numstat", f"{sha}^", sha, "--", path).split()
    if len(out) < 2 or not (out[0].isdigit() and out[1].isdigit()):
        return (0, 0)
    return (int(out[0]), int(out[1]))


def _owner_commit_errors(sha: str) -> list[str]:
    """Collect every reason the owner may not have written commit ``sha``.

    Args:
        sha: Commit asserted to be owner-written.

    Returns:
        list[str]: Refusals, empty when all of ADR-0020 conditions 1 to 3 hold.
    """
    by_path = {
        str(entry[key]): entry
        for entry in load_registry()
        for key in ("host_path", "nucleus_path")
        if entry.get(key)
    }
    touched = _git_out("diff", "--name-only", f"{sha}^", sha).splitlines()
    errors = [
        err
        for path in touched
        if path in by_path
        for err in [_owner_bounds_error(path, by_path[path])]
        if err
    ]
    errors += [
        f"commit also touches {path}, which is not the owner_writes artifact"
        for path in touched
        if path not in by_path
    ]
    if errors or "CHANGELOG.md" not in touched:
        return errors or ["commit does not touch CHANGELOG.md"]
    if not _is_ledger_seal(sha):
        return ["CHANGELOG.md change is not a ledger seal (no [Unreleased] rename to a version)"]
    added, deleted = _numstat(sha, "CHANGELOG.md")
    bound = by_path["CHANGELOG.md"]["owner_writes"]
    if added > bound["max_added_lines"]:
        errors.append(f"CHANGELOG.md added {added} lines, bound {bound['max_added_lines']}")
    if deleted > bound["max_deleted_lines"]:
        errors.append(f"CHANGELOG.md deleted {deleted} lines, bound {bound['max_deleted_lines']}")
    return errors


def check_owner_commit(sha: str) -> int:
    """ADR-0020 check: may the owner have written commit ``sha`` without the writer.

    Args:
        sha: Revision git resolves (``HEAD`` or a SHA) of the commit the caller
            asserts is owner-written.

    Returns:
        int: 0 when every condition holds; 1 on a refusal; 2 on any git failure
            (a bad sha, a missing parent or an unresolvable revision).
    """
    try:
        errors = _owner_commit_errors(sha)
    except Exception as exc:  # noqa: BLE001 - fault boundary: a bad sha or missing parent must not traceback
        print(f"❌ [ROLE-ARTIFACT] --owner-commit {sha!r}: {exc}", file=sys.stderr)
        return 2
    if errors:
        print(f"❌ [ROLE-ARTIFACT] --owner-commit {sha!r}: {'; '.join(errors)}", file=sys.stderr)
        return 1
    print(f"✅ [ROLE-ARTIFACT] --owner-commit {sha!r} — within the owner_writes bound")
    return 0


def main(argv: list[str] | None = None) -> int:
    """CLI entry: exit 2 when required role artifacts are missing.

    Args:
        argv: Arguments without the program name; ``sys.argv`` when None.

    Returns:
        int: The ``main_from_hook`` or ``_report`` result, or 2 for an unknown
            role; ``--owner-commit`` returns 0 within the bound, 1 on a refusal
            and 2 on a git error; argparse exits 2 itself on a usage error.
    """
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n", 1)[0])
    parser.add_argument(
        "--from-hook",
        action="store_true",
        help="Read SubagentStop JSON from stdin; derive sprint from active_state",
    )
    parser.add_argument(
        "--role",
        help="Registry display name ('Rule Validator') or profile name ('rule_validator')",
    )
    parser.add_argument(
        "--sprint-dir",
        type=Path,
        help="Path to docs/sprints/[ID]-[Layer]-[App]/",
    )
    parser.add_argument(
        "--owner-commit",
        metavar="SHA",
        help="Assert SHA is owner-written; require a bounded ledger seal (ADR-0020)",
    )
    args = parser.parse_args(argv)

    if args.owner_commit:
        return check_owner_commit(args.owner_commit)

    if args.from_hook:
        return main_from_hook()

    if not args.role or not args.sprint_dir:
        parser.error("--role and --sprint-dir are required unless --from-hook is set")

    role = resolve_role(args.role)
    if role is None:
        print(
            f"❌ [ROLE-ARTIFACT] unknown role {args.role!r} — known: "
            f"{', '.join(sorted(known_roles()))}",
            file=sys.stderr,
        )
        return 2

    return _report(role, args.sprint_dir)


if __name__ == "__main__":
    sys.exit(main())
