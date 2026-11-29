"""Check every exact pin of the root `requirements*.txt` files against OSV.

Collects each `name==version` pin (comments, `--hash=` continuation lines,
option lines and environment markers are ignored) and asks
`POST https://api.osv.dev/v1/querybatch` whether the PyPI release has a
published advisory. Standard library only.

Fail-closed (`agents.md §1 fail_closed_claims`): a network failure, a
malformed OSV answer, an unreadable requirements file or zero pins found is
exit 2, never a silent pass. `--root PATH` points the scan at another tree
(a host); the default is the repository root derived from this script.

invoked_by: .github/workflows/ci.yml; scripts/session_start.py

Usage:
    python3 scripts/check_dependency_advisories.py --check
    python3 scripts/check_dependency_advisories.py --check --root PATH

Exit codes:
    0 - every pin was queried and none has an advisory
    2 - an advisory exists, the request failed or returned malformed data,
        a file could not be read, or no pin was found
"""

import argparse
import json
import logging
import re
import sys
import urllib.request
from pathlib import Path
from typing import NamedTuple

LOGGER = logging.getLogger("check_dependency_advisories")

OSV_URL = "https://api.osv.dev/v1/querybatch"
TIMEOUT_SECONDS = 30
PIN_RE = re.compile(
    r"^([A-Za-z0-9][A-Za-z0-9._-]*(?:\[[^\]]*\])?)\s*==\s*([A-Za-z0-9][A-Za-z0-9._+!-]*)"
)


class Pin(NamedTuple):
    """One exact pin and where it was declared."""

    file: str
    line: int
    name: str
    version: str


class AdvisoryError(Exception):
    """Raised when a pin cannot be proven free of advisories."""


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
        with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:  # nosec B310
            payload = json.loads(response.read().decode("utf-8"))
    except (OSError, ValueError) as exc:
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


def run(root: Path) -> int:
    """Scan `root` and print one line per pin that has an advisory.

    Args:
        root: Directory holding the requirements files.

    Returns:
        0 when clean, 2 on any advisory or failure.
    """
    try:
        pins = collect_pins(root)
        ids = query_osv(pins)
    except AdvisoryError as exc:
        print(f"[FAIL] {exc}", file=sys.stderr)
        return 2
    status = 0
    for pin, vuln_ids in zip(pins, ids):
        if vuln_ids:
            status = 2
            print(f"{pin.file}:{pin.line} {pin.name}=={pin.version} {' '.join(vuln_ids)}")
    if status == 0:
        print(f"[OK] {len(pins)} pins, no advisory")
    return status


def main(argv: list[str] | None = None) -> int:
    """Entry point; the fault boundary catches every exception as exit 2.

    Args:
        argv: Arguments; `sys.argv[1:]` when None.

    Returns:
        The process exit code.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="scan and set the exit code")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent)
    args = parser.parse_args(argv)
    try:
        return run(args.root)
    except Exception as exc:  # noqa: BLE001 - fault boundary: any failure is fail-closed
        LOGGER.error("unexpected failure: %s", exc)
        print(f"[FAIL] unexpected failure: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
