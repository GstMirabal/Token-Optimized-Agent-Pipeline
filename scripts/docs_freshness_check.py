"""Deterministic documentation freshness and integrity checks.

**Host-scoped**: the root of this script is the project being worked, taken from
`repo_root`, never the framework. Anchoring it to `.agents` would make it audit
the framework's documentation instead of the host's. The only exceptions are
`DENYLIST_DIR` and `ARTIFACT_REGISTRY`, which are framework data and say so.

invoked_by: close_workflow.md#docs_freshness_gate, Makefile `docs-freshness-check`.

Implements rules/documentation_standard.md §2.1 (C4 Level 3 density),
§4 (bold-key metadata parsing, freshness-gate threshold, and the five
documentation-integrity sub-checks). Invoked via `make docs-freshness-check`
from close_workflow.md Phase 1 — never re-derives what a script can
already compute, per the same discipline the rest of the framework holds
itself to.

Exit codes: 0 always in WARN-only rollout; the caller (close_workflow.md)
decides whether a non-empty BLOCK list actually halts the session, based
on which cycle this host is on (see §4.2).
"""
import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _root import agents_root

GRAPH_JSON = Path("graphify-out/graph.json")
DENYLIST_LANGUAGES = {"python", "js", "go"}
METADATA_FIELD_RE = re.compile(r"^\*\*([^*]+)\*\*:\s*(.+)$", re.MULTILINE)
C4_OVERRIDE_RE = re.compile(r"C4 Level Override.*?justification:\s*(ADR-\d{4})")
SUPERSEDED_RE = re.compile(r"Superseded by\s+(ADR-\d{4})")
ADR_ID_RE = re.compile(r"^ADR-(\d{4})-")
ADR_STATUS_SUPERSEDED_RE = re.compile(
    r"^\s*(?:Status:|\*\*Status\*\*:)\s*`?Superseded", re.MULTILINE
)

ADR_DIR = Path("docs/decisions")
BLUEPRINT_GLOB = "docs/**/*_BLUEPRINT.md"
SPRINTS_DIR = Path("docs/sprints")
# The two paths below are FRAMEWORK data read by a host-scoped script, so they
# anchor to `agents_root()` while every other path here stays relative to the
# host. `DENYLIST_DIR` was `.agents/scripts/denylists`, host-relative: correct
# inside a host, and in nucleus mode a directory that does not exist, so the
# three denylists that do ship were never found and the density filter ran empty.
DENYLIST_DIR = agents_root() / "scripts" / "denylists"
ARTIFACT_REGISTRY = agents_root() / "config" / "artifact_registry.json"
GRAPH_STATS_WINDOW = 10
BOOTSTRAP_MIN_DELTAS = 5


@dataclass
class Finding:
    """One check outcome.

    Attributes:
        level: "WARN" or "BLOCK".
        message: Human-readable description, includes the offending path.
    """
    level: str
    message: str


@dataclass
class FreshnessReport:
    """Aggregated outcome of a full run."""
    findings: list[Finding] = field(default_factory=list)

    def warn(self, message: str) -> None:
        self.findings.append(Finding(level="WARN", message=message))

    def block(self, message: str) -> None:
        self.findings.append(Finding(level="BLOCK", message=message))

    @property
    def has_block(self) -> bool:
        return any(f.level == "BLOCK" for f in self.findings)

    def print_summary(self) -> None:
        if not self.findings:
            print("[OK] docs-freshness-check: no findings")
            return
        for f in self.findings:
            print(f"[{f.level}] {f.message}")


def metadata_region(text: str) -> str:
    """Return the slice between the H1 and the first '---' rule.

    Every real template places its bold-key metadata block there —
    anchoring the parse prevents a field name that merely appears in
    body prose from being mistaken for metadata.
    """
    marker = text.find("\n---")
    return text[:marker] if marker != -1 else text


def parse_metadata_fields(text: str) -> dict[str, str]:
    """Extract '**Field**: value' pairs from a document's metadata block."""
    region = metadata_region(text)
    return {name.strip(): value.strip() for name, value in METADATA_FIELD_RE.findall(region)}


def find_duplicate_metadata_fields(text: str) -> list[str]:
    """Return field names repeated inside the metadata block."""
    region = metadata_region(text)
    names = [name.strip() for name, _ in METADATA_FIELD_RE.findall(region)]
    seen: set[str] = set()
    duplicates: list[str] = []
    for name in names:
        if name in seen and name not in duplicates:
            duplicates.append(name)
        seen.add(name)
    return duplicates


def check_metadata_duplicates(report: FreshnessReport, blueprint_paths: list[Path]) -> None:
    """§4.1: flag repeated metadata fields inside any Blueprint's block."""
    for path in blueprint_paths:
        duplicates = find_duplicate_metadata_fields(path.read_text(encoding="utf-8"))
        for field_name in duplicates:
            report.warn(f"{path}: metadata field '{field_name}' repeated in its block")


def adr_files(repo_root: Path) -> list[Path]:
    """All real ADR files on disk, empty list if the directory doesn't exist yet."""
    adr_dir = repo_root / ADR_DIR
    if not adr_dir.is_dir():
        return []
    return sorted(adr_dir.glob("ADR-*.md"))


def adr_ids_in_dir(repo_root: Path) -> dict[str, Path]:
    """Map ADR numeric ID -> its file path, for existence/duplicate checks."""
    ids: dict[str, Path] = {}
    for path in adr_files(repo_root):
        match = ADR_ID_RE.match(path.name)
        if match:
            ids.setdefault(match.group(1), path)
    return ids


def check_duplicate_adr_ids(report: FreshnessReport, repo_root: Path) -> None:
    """§4.4(c): no two ADR files may share the same numeric ID."""
    seen: dict[str, list[Path]] = {}
    for path in adr_files(repo_root):
        match = ADR_ID_RE.match(path.name)
        if not match:
            continue
        seen.setdefault(match.group(1), []).append(path)
    for adr_id, paths in seen.items():
        if len(paths) > 1:
            names = ", ".join(str(p) for p in paths)
            report.warn(f"Duplicate ADR-{adr_id} across: {names}")


def is_adr_superseded(path: Path) -> bool:
    """True if the ADR's own Status line marks it Superseded."""
    return bool(ADR_STATUS_SUPERSEDED_RE.search(path.read_text(encoding="utf-8")))


def _check_c4_override_ref(report: FreshnessReport, path: Path, adr_ref: str, known_ids: dict) -> None:
    """§4.4(a) check for a single C4 Level Override citation.

    Args:
        report: Freshness report to warn into.
        path: Blueprint file containing the citation.
        adr_ref: Raw ADR reference text, e.g. ``ADR-0017``.
        known_ids: Map of ADR id -> path, from `adr_ids_in_dir()`.
    """
    adr_id = adr_ref.removeprefix("ADR-")
    if adr_id not in known_ids:
        report.warn(f"{path}: C4 Level Override cites {adr_ref}, which does not exist")
        return
    if is_adr_superseded(known_ids[adr_id]):
        report.warn(f"{path}: C4 Level Override cites {adr_ref}, which is superseded")


def check_c4_override_pointers(report: FreshnessReport, blueprint_paths: list[Path], repo_root: Path) -> None:
    """§4.4(a): every C4 Level Override justification resolves to a real, live ADR."""
    known_ids = adr_ids_in_dir(repo_root)
    for path in blueprint_paths:
        text = path.read_text(encoding="utf-8")
        for adr_ref in C4_OVERRIDE_RE.findall(text):
            _check_c4_override_ref(report, path, adr_ref, known_ids)


def _check_superseded_ref(report: FreshnessReport, path: Path, adr_ref: str, known_ids: dict) -> None:
    """§4.4(b) check for a single 'Superseded by ADR-XXXX' reference.

    Args:
        report: Freshness report to warn into.
        path: ADR file containing the reference.
        adr_ref: Raw ADR reference text, e.g. ``ADR-0017``.
        known_ids: Map of ADR id -> path, from `adr_ids_in_dir()`.
    """
    adr_id = adr_ref.removeprefix("ADR-")
    if adr_id not in known_ids:
        report.warn(f"{path}: 'Superseded by {adr_ref}' does not resolve to a real ADR")


def check_superseded_chains(report: FreshnessReport, repo_root: Path) -> None:
    """§4.4(b): every 'Superseded by ADR-XXXX' reference resolves to a real ADR."""
    known_ids = adr_ids_in_dir(repo_root)
    for path in adr_files(repo_root):
        text = path.read_text(encoding="utf-8")
        for adr_ref in SUPERSEDED_RE.findall(text):
            _check_superseded_ref(report, path, adr_ref, known_ids)


def load_active_state(repo_root: Path) -> dict:
    """Read the host's docs/active_state.json, empty dict if absent."""
    state_path = repo_root / "docs" / "active_state.json"
    if not state_path.is_file():
        return {}
    return json.loads(state_path.read_text(encoding="utf-8"))


def check_code_containers_roots(report: FreshnessReport, repo_root: Path, state: dict) -> None:
    """§4.4(d): every declared code_containers root must exist on disk."""
    for entry in state.get("code_containers", []):
        root = entry.get("root", "")
        if root and not (repo_root / root).is_dir():
            report.warn(f"code_containers root '{root}' (stack={entry.get('stack')}) does not exist")


def load_denylist(denylist_dir: Path, language: str) -> set[str]:
    """Load one language's primitive denylist; empty set if not shipped/declared.

    Per §2.1.3: a stack whose language has no denylist stays advisory rather
    than silently running the filter empty (callers check emptiness).
    """
    path = denylist_dir / f"{language}.txt"
    if not path.is_file():
        return set()
    lines = path.read_text(encoding="utf-8").splitlines()
    return {line.strip() for line in lines if line.strip() and not line.startswith("#")}


def is_tooling_path(source_file: str) -> bool:
    """Whether a graph node is tooling rather than host application code.

    A leading dot is the convention for configuration and vendored tooling —
    `.agents/`, `.claude/`, `.github/` — none of which is a container the host
    architects or documents.

    An absolute path is excluded too. Graph extractors sometimes record one,
    and it cannot be repo-relative by definition; taken as a container it
    produces an entry with an empty name.

    This matters because a repository whose code sits at its root must declare
    `root: "."`, and every top-level directory then resolves to a container.
    Without this, the framework's own submodule is reported as a container of
    the host, needing a C4 Level 3 the host cannot write.

    Args:
        source_file: Path as recorded on the graph node.

    Returns:
        True when the path's first segment is hidden.
    """
    return source_file.startswith((".", "/"))


def container_for_source(source_file: str, containers: list[dict]) -> tuple[str, str] | None:
    """Map a node's source_file to its (stack, container) tuple, per §2.1.2.

    A file directly under a declared root with no subdirectory of its own
    (e.g. 'apps/__init__.py') is deliberately excluded — it would otherwise
    register as a phantom zero-density container.

    Hidden paths are excluded for the same reason: a repository whose code sits
    at the root must declare `root: "."`, which then matches every `.agents/**`
    and `.claude/**` node in the graph and invents containers named after the
    tooling.
    """
    if is_tooling_path(source_file):
        return None
    for entry in containers:
        root = entry.get("root", "")
        if not root:
            continue
        # A repository whose code sits at its own root declares `root: "."`.
        # Taken literally, `source_file[len(root):]` then removes the first
        # character of every path — 'users/views.py' became 'sers/views.py'
        # and matched nothing, while '.agents/hooks/x.py' became
        # 'agents/hooks/x.py' and matched. The host's real code was invisible
        # and the vendored framework was reported as its container.
        prefix = "" if root in (".", "./") else root
        if prefix and not source_file.startswith(prefix):
            continue
        remainder = source_file[len(prefix):].split("/", 1)
        if len(remainder) < 2:
            continue
        return entry.get("stack", ""), remainder[0]
    return None


def load_graph(repo_root: Path) -> dict:
    """Load graphify's output graph, empty structure if absent."""
    graph_path = repo_root / GRAPH_JSON
    if not graph_path.is_file():
        return {"nodes": [], "links": []}
    return json.loads(graph_path.read_text(encoding="utf-8"))


def compute_degrees(graph: dict) -> dict[str, int]:
    """Node id -> degree, counting both endpoints of every link (§2.1.4)."""
    degrees: dict[str, int] = {}
    for link in graph.get("links", []):
        degrees[link["source"]] = degrees.get(link["source"], 0) + 1
        degrees[link["target"]] = degrees.get(link["target"], 0) + 1
    return degrees


def compute_container_density(repo_root: Path, denylist_dir: Path, state: dict) -> dict[tuple[str, str], float]:
    """Average degree per (stack, container), primitives excluded — §2.1.3-4.

    Returns an empty dict (advisory mode) if code_containers isn't declared.
    """
    containers = state.get("code_containers", [])
    if not containers:
        return {}
    graph = load_graph(repo_root)
    degrees = compute_degrees(graph)
    denylists = {lang: load_denylist(denylist_dir, lang) for lang in DENYLIST_LANGUAGES}
    totals: dict[tuple[str, str], list[int]] = {}
    for node in graph.get("nodes", []):
        source_file = node.get("source_file", "")
        label = node.get("label", "")
        if any(label in denylist for denylist in denylists.values()):
            continue
        key = container_for_source(source_file, containers)
        if key is None:
            continue
        totals.setdefault(key, []).append(degrees.get(node["id"], 0))
    return {key: sum(values) / len(values) for key, values in totals.items() if values}


def percentile(sorted_values: list[float], pct: float) -> float:
    """Nearest-rank percentile over an already-sorted list."""
    if not sorted_values:
        return 0.0
    index = min(len(sorted_values) - 1, round((pct / 100) * (len(sorted_values) - 1)))
    return sorted_values[index]


def level3_qualifying_containers(densities: dict[tuple[str, str], float]) -> set[tuple[str, str]]:
    """Containers at/above the 75th density percentile, computed per stack (§2.1.5-6).

    Fewer than 5 containers in a stack degenerates the percentile — that
    stack's single highest-density container always qualifies instead.
    """
    by_stack: dict[str, list[tuple[str, float]]] = {}
    for (stack, container), density in densities.items():
        by_stack.setdefault(stack, []).append((container, density))

    qualifying: set[tuple[str, str]] = set()
    for stack, entries in by_stack.items():
        entries.sort(key=lambda pair: pair[1])
        values = [density for _, density in entries]
        if len(entries) < 5:
            best_container = max(entries, key=lambda pair: pair[1])[0]
            qualifying.add((stack, best_container))
            continue
        cutoff = percentile(values, 75)
        qualifying.update((stack, container) for container, density in entries if density >= cutoff)
    return qualifying


def graph_stats_snapshots(repo_root: Path) -> list[tuple[int, dict]]:
    """Load (sprint_id, stats) pairs from docs/sprints/*/graph_stats.json, sorted by sprint."""
    sprints_dir = repo_root / SPRINTS_DIR
    if not sprints_dir.is_dir():
        return []
    snapshots: list[tuple[int, dict]] = []
    for sprint_dir in sorted(sprints_dir.iterdir()):
        stats_file = sprint_dir / "graph_stats.json"
        if not stats_file.is_file():
            continue
        digits = "".join(ch for ch in sprint_dir.name.split("-")[0] if ch.isdecimal())
        if digits:
            snapshots.append((int(digits), json.loads(stats_file.read_text(encoding="utf-8"))))
    return sorted(snapshots, key=lambda pair: pair[0])


def check_graph_stats_gaps(report: FreshnessReport, repo_root: Path) -> None:
    """§4.4(e): a missing graph_stats.json inside an otherwise-populated
    sprint range is flagged — it may be corruption, not just absence.
    """
    snapshots = graph_stats_snapshots(repo_root)
    if len(snapshots) < 2:
        return
    ids = [sprint_id for sprint_id, _ in snapshots]
    for expected in range(ids[0], ids[-1] + 1):
        if expected not in ids:
            report.warn(f"docs/sprints/{expected:03d}*/graph_stats.json missing inside a populated range")


def _count(snapshot: dict, key: str) -> int:
    """A snapshot's count for ``key``, treating a missing or null value as 0.

    ``dict.get(key, 0)`` is not a null guard: when a snapshot stores
    ``"communities": null`` the key **is present**, so the default never
    applies and ``get`` returns ``None``. The subtraction below then raised
    ``TypeError: unsupported operand type(s) for -: 'NoneType' and 'int'`` and
    took down a mandatory close step. Measured at a host's Sprint 099 close
    against a real ``graph_stats.json`` carrying that value, reported, and left
    unchanged for eleven sprints because the findings register said nothing was
    open (`H099-3`).

    A non-numeric value is coerced rather than raising: this runs inside a close
    gate, and a snapshot written by an older graph build should not be able to
    stop a close over a field this function only counts.
    """
    value = snapshot.get(key)
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return 0
    return int(value)


def node_delta(previous: dict, current: dict) -> int:
    """Absolute change in node/edge count plus any new community, per §4.3."""
    node_change = abs(_count(current, "nodes") - _count(previous, "nodes"))
    edge_change = abs(_count(current, "edges") - _count(previous, "edges"))
    community_change = max(0, _count(current, "communities") - _count(previous, "communities"))
    return node_change + edge_change + (community_change * 100)


def load_phase_artifacts(registry: Path = ARTIFACT_REGISTRY) -> dict[str, str]:
    """Artifact filename -> the pipeline phase that produces it.

    Reported by phase, not by filename, so the reader learns which STEP was
    skipped rather than which file happens to be absent. Order follows the
    registry, which is ordered by phase, so a report on a sprint that skipped
    several steps reads in the order they should have run.

    Only `scope: sprint` entries marked `required` are returned. Repository-scoped
    artifacts do not live in the sprint directory, and the two written during the
    close itself — `PHASE_REGISTER.md` and `graph_stats.json` — would be reported
    missing by every check that runs before the close, which is every run of this
    one.

    Args:
        registry (Path): Path to `config/artifact_registry.json`.

    Returns:
        dict[str, str]: filename -> "Phase N (Name) — Role". Empty when the
            registry is absent or unparseable; the caller reports that as doubt
            rather than treating it as nothing to check.
    """
    try:
        data = json.loads(registry.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}
    return {
        entry["filename"]: f"{entry['phase']} — {entry['role']}"
        for entry in data.get("artifacts", [])
        if entry.get("scope") == "sprint" and entry.get("required")
    }


def check_phase_artifacts(repo_root: Path, current_sprint: int, report) -> None:
    """Detect a pipeline phase that never ran, by the artifact it failed to leave.

    Every other control in this framework inspects the CONTENT of what was
    written: `on_commit.py` validates commit shape and scans for secrets, and
    the checks above compare documentation against the graph. None of them asks
    whether the phase responsible for a file executed at all, so an entire
    phase can be skipped and leave no signal.

    That is not hypothetical. A host ran a sprint without Phases 4 and 7;
    `task_scope.md` had been produced by every sprint for thirty cycles and its
    absence raised nothing for twelve commits. The cost was not procedural —
    `jurisdictional_lock` and `no_interference` are both enforced by READING
    `task_scope.md`, so skipping the phase that writes it silently disabled two
    isolation rules while they appeared to be in force.

    Which artifacts count is read from `config/artifact_registry.json`, not
    written here: a phase is defined by the artifact it leaves, so the list
    belongs in the registry every consumer shares (Sprint 023 `C0.2`).

    Args:
        repo_root (Path): Host repository root.
        current_sprint (int): Active sprint id.
        report: Accumulator exposing `warn` and `block`.
    """
    if not current_sprint:
        return

    sprints_dir = repo_root / SPRINTS_DIR
    if not sprints_dir.is_dir():
        return

    sprint_dir = next(
        (
            candidate
            for candidate in sorted(sprints_dir.iterdir())
            if candidate.is_dir()
            and "".join(ch for ch in candidate.name.split("-")[0] if ch.isdigit())
            == f"{current_sprint:03d}"
        ),
        None,
    )

    if sprint_dir is None:
        report.warn(
            f"docs/sprints/{current_sprint:03d}* does not exist — Phase 3 instantiates the "
            "sprint hierarchy before the first commit (RA-12)"
        )
        return

    # Passed explicitly rather than left to the default: a default argument is
    # bound once at definition, so a test could not substitute the registry and
    # the doubt path below would be unreachable by construction.
    phase_artifacts = load_phase_artifacts(ARTIFACT_REGISTRY)
    if not phase_artifacts:
        report.warn(
            f"{ARTIFACT_REGISTRY.name} is absent or unparseable — the phase-completion "
            "check reported nothing rather than passing. It did not run"
        )
        return

    for artifact, phase in phase_artifacts.items():
        if not (sprint_dir / artifact).is_file():
            report.warn(
                f"{sprint_dir.name}/{artifact} is missing — {phase} left no artifact, "
                "so that phase did not run"
            )


def structural_change_status(repo_root: Path, last_audit_sprint: int, current_sprint: int) -> tuple[bool, str]:
    """§4.3: does a structural-change delta exist since last_audit_sprint,
    and has enough history accumulated to allow BLOCK (vs. WARN-only)?

    Returns:
        (delta_exceeds_threshold, mode) where mode is "advisory" (bootstrap
        floor not met) or "enforced".
    """
    snapshots = graph_stats_snapshots(repo_root)
    if not snapshots:
        return False, "advisory"
    recent = [s for sid, s in snapshots if sid < current_sprint][-GRAPH_STATS_WINDOW:]
    if len(recent) < BOOTSTRAP_MIN_DELTAS:
        return False, "advisory"
    deltas = sorted(node_delta(recent[i - 1], recent[i]) for i in range(1, len(recent)))
    threshold = percentile(deltas, 90)
    last_snapshot = next((s for sid, s in snapshots if sid == last_audit_sprint), recent[0])
    current_snapshot = next((s for sid, s in snapshots if sid == current_sprint), recent[-1])
    exceeded = node_delta(last_snapshot, current_snapshot) > threshold
    return exceeded, "enforced"


def collect_blueprint_paths(repo_root: Path) -> list[Path]:
    return sorted(repo_root.glob(BLUEPRINT_GLOB))


def _check_structural_change_delta(
    report: FreshnessReport, repo_root: Path, last_audit_sprint: int, current_sprint: int
) -> None:
    """§4.4: block or warn on structural change since the last anchor refresh.

    Args:
        report: Freshness report to block/warn into.
        repo_root: Host project root.
        last_audit_sprint: Sprint id at which anchors were last refreshed.
        current_sprint: The sprint ID being closed.
    """
    exceeded, mode = structural_change_status(repo_root, last_audit_sprint, current_sprint)
    if exceeded and mode == "enforced":
        report.block("Structural change since last audit exceeds the p90 delta threshold — refresh anchors")
        return
    if exceeded:
        report.warn("Structural change detected, but <5 historical deltas — advisory only until baseline builds")


def run(repo_root: Path, current_sprint: int, denylist_dir: Path = DENYLIST_DIR) -> FreshnessReport:
    """Run every check and return the aggregated report.

    Args:
        repo_root: host project root (where docs/active_state.json lives).
        current_sprint: the sprint ID being closed.
        denylist_dir: directory holding per-language primitive denylists.

    Returns:
        A FreshnessReport with every finding at its assigned level.
    """
    report = FreshnessReport()
    blueprint_paths = collect_blueprint_paths(repo_root)
    state = load_active_state(repo_root)

    check_metadata_duplicates(report, blueprint_paths)
    check_c4_override_pointers(report, blueprint_paths, repo_root)
    check_superseded_chains(report, repo_root)
    check_duplicate_adr_ids(report, repo_root)
    check_code_containers_roots(report, repo_root, state)
    check_graph_stats_gaps(report, repo_root)

    if state.get("code_containers"):
        densities = compute_container_density(repo_root, denylist_dir, state)
        qualifying = level3_qualifying_containers(densities)
        names = ", ".join(f"{stack}/{container}" for stack, container in sorted(qualifying))
        if names:
            report.warn(f"C4 Level 3 required for: {names}")
        # No qualifying container is the ordinary case for a small repository,
        # and "required for: (none)" read as a finding where there was none.
        # Silence is the honest report; a gate that speaks when it has nothing
        # to say is one people stop reading.
    else:
        report.warn("code_containers not declared — C4 Level 3 stays advisory")

    check_phase_artifacts(repo_root, current_sprint, report)

    last_audit_sprint = state.get("current_sprint", {}).get("last_audit_sprint")
    if last_audit_sprint is None:
        # Skipping quietly is how this check came to do nothing in a host that
        # declared `current_sprint_id` at the root instead. The structural
        # delta is the only producer of a BLOCK, so an unreadable sprint number
        # disabled the sole check capable of stopping anything — silently.
        report.warn(
            "current_sprint.last_audit_sprint is unreadable in "
            "docs/active_state.json, so the structural-change check is "
            "skipped. Declare it under `current_sprint`, not as a root-level "
            "`current_sprint_id`."
        )
    else:
        _check_structural_change_delta(report, repo_root, int(last_audit_sprint), current_sprint)

    return report


if __name__ == "__main__":
    import sys

    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
    sprint_arg = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    result = run(root, sprint_arg)
    result.print_summary()
    # A BLOCK exits non-zero. Until this line the exit was an unconditional
    # `sys.exit(0)`: `has_block` was computed on every run and consulted on
    # none, so the gate `documentation_standard.md §4` describes as gating
    # SESSION LOCKED could not fail a build in any host. Every green run of it,
    # anywhere, was a constant rather than a verification.
    sys.exit(1 if result.has_block else 0)
