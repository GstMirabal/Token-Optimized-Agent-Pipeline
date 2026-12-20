"""Check every exact pin of the root `requirements*.txt` files for advisories.

Collects each `name==version` pin (comments, `--hash=` continuation lines,
option lines and environment markers are ignored) and asks
`POST https://api.osv.dev/v1/querybatch` whether the PyPI release has a
published advisory. When OSV is unreachable (a network failure, not a
malformed answer) it falls back to the GitHub advisory database,
`GET https://api.github.com/advisories`, unauthenticated, in batches of 100
`affects` entries. GitHub's coverage against OSV is not measured; CI keeps
querying OSV as the reference source. Every run prints its source line.
Standard library only (`certifi` is imported only as a last-resort CA source).

CA source (KI-060-39, D27): the first output line of every run, printed before
any request, is `ca: <source>`. `env` when `SSL_CERT_FILE` or `SSL_CERT_DIR` is
set (OpenSSL reads them, the context is unchanged); `system` when the default
`cafile` exists or the default `capath` has entries; `certifi` when neither
holds and `certifi` imports (its bundle feeds the TLS context); `none` when no
store exists, and a TLS failure then names the missing store. Verification is
never disabled.

Fail-closed (`agents.md §1 fail_closed_claims`): a network failure of both
sources, a malformed answer, a GitHub rate limit, the 25 s fallback deadline,
an unreadable requirements file or zero pins found is exit 2, never a silent
pass. `--root PATH` points the scan at another tree (a host); the default is
the repository root derived from this script.

Accepted advisories (Sprint 061 D9): `config/advisory_exceptions.json` under the
scanned root lists exceptions (`advisory`, `package`, `version`, `justification`,
`expires`). A finding whose advisory id, normalized package name and version
equal a valid, unexpired exception is printed as `accepted:` and does not fail
the run; an exception that matches nothing hides nothing. Only the shape is
checked, never the truth of the justification. A missing file means no
exceptions (hosts scanned with `--root` carry none); an unreadable or malformed
file, an expired exception (`expires` before today), a missing or mistyped
field, an empty justification or a malformed date is exit 2.

invoked_by: .github/workflows/ci.yml; scripts/session_start.py

Usage:
    python3 scripts/check_dependency_advisories.py --check
    python3 scripts/check_dependency_advisories.py --check --root PATH

Exit codes:
    0 - every pin was queried and none has an advisory
    2 - an unaccepted advisory exists, the request failed or returned
        malformed data, a file could not be read, no pin was found, or the
        exceptions file is malformed or holds an expired exception
"""

import argparse
import datetime
import json
import logging
import os
import re
import ssl
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import NamedTuple

LOGGER = logging.getLogger("check_dependency_advisories")

OSV_URL = "https://api.osv.dev/v1/querybatch"
TIMEOUT_SECONDS = 30
GITHUB_URL = "https://api.github.com/advisories"
GITHUB_BATCH = 100
GITHUB_REQUEST_TIMEOUT = 10
GITHUB_DEADLINE_SECONDS = 25
GITHUB_HEADERS = {
    "Accept": "application/vnd.github+json",
    "X-GitHub-Api-Version": "2022-11-28",
    "User-Agent": "check-dependency-advisories",
}
NEXT_LINK_RE = re.compile(r'<([^>]+)>\s*;\s*rel="next"')
PIN_RE = re.compile(
    r"^([A-Za-z0-9][A-Za-z0-9._-]*(?:\[[^\]]*\])?)\s*==\s*([A-Za-z0-9][A-Za-z0-9._+!-]*)"
)


EXCEPTIONS_PATH = Path("config") / "advisory_exceptions.json"
DATE_RE = re.compile(r"\d{4}-\d{2}-\d{2}")
EXCEPTION_FIELDS = ("advisory", "package", "version", "justification", "expires")


NO_CA_HINT = "no CA store: set SSL_CERT_FILE or install certifi"
# Mutable holder set once by `run`: the TLS context (None keeps urllib's default)
# and the CA source name that error reasons consult.
TLS: dict[str, object] = {"context": None, "source": "system"}


def _dir_has_entries(path: str | None) -> bool:
    return bool(path) and os.path.isdir(str(path)) and bool(os.listdir(str(path)))


def select_ca_source() -> str:
    """Pick where the TLS trust anchors come from.

    Returns:
        `env`, `system`, `certifi` or `none`, in that order of preference.
    """
    if os.environ.get("SSL_CERT_FILE") or os.environ.get("SSL_CERT_DIR"):
        return "env"
    paths = ssl.get_default_verify_paths()
    if (paths.cafile and os.path.isfile(paths.cafile)) or _dir_has_entries(paths.capath):
        return "system"
    try:
        import certifi  # noqa: F401  # optional, imported only when no store exists
    except ImportError as exc:
        LOGGER.error("no CA store and certifi is not importable: %s", exc)
        return "none"
    return "certifi"


def build_context(source: str) -> ssl.SSLContext | None:
    """Build the TLS context for a CA source.

    Args:
        source: Value returned by `select_ca_source`.

    Returns:
        A verifying context holding the `certifi` bundle for `certifi`, else
        None (urllib then uses its default verifying context).
    """
    if source != "certifi":
        return None
    import certifi

    return ssl.create_default_context(cafile=certifi.where())


def _reason(exc: BaseException) -> str:
    """Describe a request failure, naming the missing CA store when it applies."""
    text = str(exc)
    inner = getattr(exc, "reason", exc)
    if TLS["source"] == "none" and isinstance(inner, ssl.SSLError):
        return f"{text} ({NO_CA_HINT})"
    return text


class Pin(NamedTuple):
    """One exact pin and where it was declared."""

    file: str
    line: int
    name: str
    version: str


class AdvisoryException(NamedTuple):
    """One accepted advisory of `config/advisory_exceptions.json`."""

    advisory: str
    package: str
    version: str
    expires: datetime.date


class AdvisoryError(Exception):
    """Raised when a pin cannot be proven free of advisories."""


class OsvNetworkError(AdvisoryError):
    """Raised when OSV cannot be reached; the only trigger of the fallback."""

    def __init__(self, reason: str) -> None:
        super().__init__(f"OSV request failed: {reason}")
        self.reason = reason


def parse_requirements(path: Path, label: str) -> list[Pin]:
    """Collect the exact pins of one requirements file.

    Args:
        path: Requirements file to read.
        label: Relative path printed for each pin.

    Returns:
        The pins in file order.

    Raises:
        AdvisoryError: When the file cannot be read.
    """
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        raise AdvisoryError(f"cannot read {label}: {exc}") from exc
    pins: list[Pin] = []
    for number, raw in enumerate(text.splitlines(), start=1):
        line = raw.split(";", 1)[0].split(" #", 1)[0].strip()
        if not line or line.startswith(("#", "-")):
            continue
        match = PIN_RE.match(line)
        if match:
            name = match.group(1).split("[", 1)[0]
            pins.append(Pin(label, number, name, match.group(2)))
    return pins


def collect_pins(root: Path) -> list[Pin]:
    """Collect the pins of every `requirements*.txt` at `root`.

    Args:
        root: Directory holding the requirements files.

    Returns:
        All pins, sorted by file name.

    Raises:
        AdvisoryError: When a file is unreadable or no pin is found.
    """
    pins: list[Pin] = []
    for path in sorted(root.glob("requirements*.txt")):
        pins.extend(parse_requirements(path, path.name))
    if not pins:
        raise AdvisoryError("no exact pin found in requirements*.txt")
    return pins


def query_osv(pins: list[Pin]) -> list[list[str]]:
    """Ask OSV for the advisory ids of each pin.

    Args:
        pins: Pins to query.

    Returns:
        One list of advisory ids per pin, in the same order.

    Raises:
        AdvisoryError: On a request failure or a malformed answer.
    """
    queries = [
        {"package": {"name": p.name, "ecosystem": "PyPI"}, "version": p.version}
        for p in pins
    ]
    request = urllib.request.Request(
        OSV_URL,
        data=json.dumps({"queries": queries}).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        # OSV_URL is a constant https URL, so B310 (custom schemes) cannot apply.
        with urllib.request.urlopen(  # nosec B310
            request, timeout=TIMEOUT_SECONDS, context=TLS["context"]
        ) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except OSError as exc:
        raise OsvNetworkError(_reason(exc)) from exc
    except ValueError as exc:
        raise AdvisoryError(f"OSV request failed: {exc}") from exc
    return parse_results(payload, len(pins))


def parse_results(payload: object, expected: int) -> list[list[str]]:
    """Validate an OSV querybatch answer and extract the ids.

    Args:
        payload: Decoded JSON answer.
        expected: Number of queries sent.

    Returns:
        One list of advisory ids per query.

    Raises:
        AdvisoryError: When the shape or the length is not as expected.
    """
    results = payload.get("results") if isinstance(payload, dict) else None
    if not isinstance(results, list) or len(results) != expected:
        raise AdvisoryError("OSV answer malformed: results missing or wrong length")
    return [vuln_ids(item) for item in results]


def vuln_ids(item: object) -> list[str]:
    """Extract the advisory ids of one OSV result entry.

    Args:
        item: One decoded entry of `results`.

    Returns:
        The advisory ids, empty when the entry has no `vulns`.

    Raises:
        AdvisoryError: When the entry is not shaped as OSV documents it.
    """
    vulns = item.get("vulns", []) if isinstance(item, dict) else None
    if not isinstance(vulns, list):
        raise AdvisoryError("OSV answer malformed: bad vulns entry")
    ids: list[str] = []
    for vuln in vulns:
        if not isinstance(vuln, dict) or not isinstance(vuln.get("id"), str):
            raise AdvisoryError("OSV answer malformed: bad vulns entry")
        ids.append(vuln["id"])
    return ids


class Batch:
    """One GitHub request: its `affects` entries and the pins it covers."""

    def __init__(self) -> None:
        self.entries: list[str] = []
        self.versions: dict[str, str] = {}
        self.pins: list[int] = []


def normalize_name(name: str) -> str:
    """Return the PEP 503 normalized form of a package name."""
    return re.sub(r"[-_.]+", "-", name).lower()


def github_entries(pin: Pin) -> list[str]:
    """Build the `affects` entries of a pin.

    `affects` is case-sensitive and GitHub files advisories per spelling, so a
    pin enters with its file spelling and, when different, its normalized name.

    Args:
        pin: The pin.

    Returns:
        One or two `name@version` entries.
    """
    entries = [f"{pin.name}@{pin.version}"]
    normalized = f"{normalize_name(pin.name)}@{pin.version}"
    if normalized not in entries:
        entries.append(normalized)
    return entries


def _fits(batch: Batch, pin: Pin, new: list[str]) -> bool:
    same_version = batch.versions.get(normalize_name(pin.name), pin.version) == pin.version
    merged = len(set(batch.entries) | set(new))
    return same_version and merged <= GITHUB_BATCH


def plan_batches(pins: list[Pin]) -> list[Batch]:
    """Group pins into requests of at most 100 entries.

    Two pins with one normalized name and different versions never share a
    request, so an advisory returned for one version cannot flag the other.

    Args:
        pins: All pins.

    Returns:
        The batches; `Batch.pins` holds indexes into `pins`.
    """
    batches: list[Batch] = []
    for index, pin in enumerate(pins):
        new = github_entries(pin)
        batch = next((b for b in batches if _fits(b, pin, new)), None)
        if batch is None:
            batch = Batch()
            batches.append(batch)
        batch.entries.extend(e for e in new if e not in batch.entries)
        batch.versions[normalize_name(pin.name)] = pin.version
        batch.pins.append(index)
    return batches


def _get_page(url: str, timeout: float) -> tuple[object, str]:
    request = urllib.request.Request(url, headers=GITHUB_HEADERS)
    try:
        # url starts with the constant https GITHUB_URL, so B310 cannot apply.
        with urllib.request.urlopen(  # nosec B310
            request, timeout=timeout, context=TLS["context"]
        ) as response:
            body = json.loads(response.read().decode("utf-8"))
            link = response.headers.get("Link") or ""
    except urllib.error.HTTPError as exc:
        kind = "rate limited" if exc.code in (403, 429) else "request failed"
        raise AdvisoryError(f"GitHub advisory database {kind}: HTTP {exc.code}") from exc
    except (OSError, ValueError) as exc:
        raise AdvisoryError(f"GitHub advisory database request failed: {_reason(exc)}") from exc
    return body, str(link)


def _next_url(link: str) -> str | None:
    match = NEXT_LINK_RE.search(link)
    if match is None:
        return None
    if not match.group(1).startswith(GITHUB_URL):
        raise AdvisoryError("GitHub answer malformed: Link leaves api.github.com/advisories")
    return match.group(1)


def fetch_batch(batch: Batch, deadline: float, sizes: list[int]) -> list[dict[str, object]]:
    """Fetch every page of one batch, honouring the shared deadline.

    Args:
        batch: The batch to query.
        deadline: `time.monotonic()` value after which no request starts.
        sizes: Appended with the entry count of each HTTP request made.

    Returns:
        The advisory objects of all pages.

    Raises:
        AdvisoryError: On deadline, rate limit, failure or a malformed answer.
    """
    query = urllib.parse.urlencode(
        {"ecosystem": "pip", "per_page": 100, "affects": ",".join(batch.entries)}
    )
    url: str | None = f"{GITHUB_URL}?{query}"
    found: list[dict[str, object]] = []
    while url:
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise AdvisoryError(f"GitHub fallback deadline of {GITHUB_DEADLINE_SECONDS} s reached")
        page, link = _get_page(url, min(GITHUB_REQUEST_TIMEOUT, remaining))
        sizes.append(len(batch.entries))
        if not isinstance(page, list) or not all(isinstance(a, dict) for a in page):
            raise AdvisoryError("GitHub answer malformed: expected a list of advisories")
        found.extend(page)
        url = _next_url(link)
    return found


def _advisory_names(advisory: dict[str, object]) -> set[str]:
    names: set[str] = set()
    vulnerabilities = advisory.get("vulnerabilities") or []
    if not isinstance(vulnerabilities, list):
        raise AdvisoryError("GitHub answer malformed: bad vulnerabilities entry")
    for vuln in vulnerabilities:
        package = vuln.get("package") if isinstance(vuln, dict) else None
        if isinstance(package, dict) and isinstance(package.get("name"), str):
            names.add(normalize_name(package["name"]))
    return names


def _flag(
    advisory: dict[str, object], batch: Batch, pins: list[Pin], ids: list[list[str]]
) -> None:
    """Record one advisory on the pins of its batch whose normalized name it names."""
    ghsa = advisory.get("ghsa_id")
    if not isinstance(ghsa, str):
        raise AdvisoryError("GitHub answer malformed: advisory without ghsa_id")
    names = _advisory_names(advisory)
    for index in batch.pins:
        if normalize_name(pins[index].name) in names and ghsa not in ids[index]:
            ids[index].append(ghsa)


def query_github(pins: list[Pin]) -> tuple[list[list[str]], list[int]]:
    """Ask the GitHub advisory database for the advisory ids of each pin.

    Args:
        pins: Pins to query.

    Returns:
        One list of advisory ids per pin (same order) and the entry count of
        each HTTP request made.

    Raises:
        AdvisoryError: On deadline, rate limit, failure or a malformed answer.
    """
    deadline = time.monotonic() + GITHUB_DEADLINE_SECONDS
    sizes: list[int] = []
    ids: list[list[str]] = [[] for _ in pins]
    for batch in plan_batches(pins):
        for advisory in fetch_batch(batch, deadline, sizes):
            _flag(advisory, batch, pins, ids)
    return ids, sizes


def lookup(pins: list[Pin]) -> tuple[list[list[str]], list[str]]:
    """Query OSV, falling back to GitHub only when OSV is unreachable.

    Args:
        pins: Pins to query.

    Returns:
        The ids per pin and the lines to print first (source, request counts).

    Raises:
        AdvisoryError: When OSV fails otherwise, or both sources fail.
    """
    try:
        return query_osv(pins), ["source: osv"]
    except OsvNetworkError as osv_error:
        reason = osv_error
    try:
        ids, sizes = query_github(pins)
    except AdvisoryError as github_error:
        raise AdvisoryError(f"{reason}\n[FAIL] {github_error}") from github_error
    source = f"source: github-advisories (fallback: OSV unreachable: {reason.reason})"
    counts = ", ".join(str(n) for n in sizes)
    return ids, [source, f"github requests: {len(sizes)} (entries per request: {counts})"]


def _parse_exception(entry: object, index: int, today: datetime.date) -> AdvisoryException:
    """Validate one exception entry (shape only) and reject an expired one."""
    label = f"{EXCEPTIONS_PATH.as_posix()} exceptions[{index}]"
    if not isinstance(entry, dict):
        raise AdvisoryError(f"{label} is not an object")
    for field in EXCEPTION_FIELDS:
        value = entry.get(field)
        if not isinstance(value, str) or not value.strip():
            raise AdvisoryError(f"{label}: field `{field}` is missing or not a non-empty string")
    try:
        if not DATE_RE.fullmatch(entry["expires"].strip()):
            raise ValueError(entry["expires"])
        expires = datetime.date.fromisoformat(entry["expires"].strip())
    except ValueError as exc:
        raise AdvisoryError(f"{label}: `expires` is not an ISO date YYYY-MM-DD") from exc
    if expires < today:
        raise AdvisoryError(f"{label}: exception for {entry['advisory']} expired on {expires}")
    return AdvisoryException(
        entry["advisory"].strip(), normalize_name(entry["package"].strip()),
        entry["version"].strip(), expires,
    )


def load_exceptions(root: Path, today: datetime.date) -> list[AdvisoryException]:
    """Read the accepted advisories under `root`.

    Args:
        root: Scanned root; the file is `config/advisory_exceptions.json` there.
        today: Date an exception must not precede.

    Returns:
        The valid exceptions; empty when the file does not exist.

    Raises:
        AdvisoryError: When the file is unreadable or malformed, or an entry is
            expired or lacks a field.
    """
    path = root / EXCEPTIONS_PATH
    if not path.exists():
        return []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise AdvisoryError(f"cannot read {EXCEPTIONS_PATH.as_posix()}: {exc}") from exc
    entries = data.get("exceptions") if isinstance(data, dict) else None
    if not isinstance(entries, list):
        raise AdvisoryError(f"{EXCEPTIONS_PATH.as_posix()}: `exceptions` list is missing")
    return [_parse_exception(entry, i, today) for i, entry in enumerate(entries)]


def _accepted(pin: Pin, advisory: str, exceptions: list[AdvisoryException]) -> bool:
    name = normalize_name(pin.name)
    return any(
        e.advisory == advisory and e.package == name and e.version == pin.version
        for e in exceptions
    )


def run(root: Path, today: datetime.date | None = None) -> int:
    """Scan `root` and print the source and one line per pin with an advisory.

    Args:
        root: Directory holding the requirements files.
        today: Date for exception expiry; the current date when None.

    Returns:
        0 when clean or every advisory is accepted, 2 on any other advisory or
        failure.
    """
    source = select_ca_source()
    print(f"ca: {source}", flush=True)
    today = today or datetime.datetime.now().astimezone().date()
    try:
        TLS["context"] = build_context(source)
        TLS["source"] = source
        exceptions = load_exceptions(root, today)
        pins = collect_pins(root)
        ids, header = lookup(pins)
    except AdvisoryError as exc:
        print(f"[FAIL] {exc}", file=sys.stderr)
        return 2
    print("\n".join(header))
    status = 0
    for pin, vuln_ids in zip(pins, ids):
        tolerated = [v for v in vuln_ids if _accepted(pin, v, exceptions)]
        failing = [v for v in vuln_ids if v not in tolerated]
        if tolerated:
            print(f"accepted: {pin.file}:{pin.line} {pin.name}=={pin.version} {' '.join(tolerated)}")
        if failing:
            status = 2
            print(f"{pin.file}:{pin.line} {pin.name}=={pin.version} {' '.join(failing)}")
    if status == 0:
        print(f"[OK] {len(pins)} pins, no unaccepted advisory")
    return status


def main(argv: list[str] | None = None, today: datetime.date | None = None) -> int:
    """Entry point; the fault boundary catches every exception as exit 2.

    Args:
        argv: Arguments; `sys.argv[1:]` when None.
        today: Date for exception expiry (tests inject it); the clock when None.

    Returns:
        The process exit code.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="scan and set the exit code")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent)
    args = parser.parse_args(argv)
    try:
        return run(args.root, today)
    except Exception as exc:  # noqa: BLE001 - fault boundary: any failure is fail-closed
        LOGGER.error("unexpected failure: %s", exc)
        print(f"[FAIL] unexpected failure: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
