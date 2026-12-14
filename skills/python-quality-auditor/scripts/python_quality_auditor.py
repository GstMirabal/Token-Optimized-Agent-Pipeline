"""Python Quality Auditor: Ruff, Mypy, Bandit and Radon health-check.

Runs each tool through the current interpreter (``sys.executable -m <tool>``)
without a shell. Exit contract: ``0`` only when every tool is present and
reports no findings; ``1`` when a tool is missing or reports findings.
"""

from __future__ import annotations

import importlib.util
import logging
import subprocess
import sys

LOGGER = logging.getLogger("python_quality_auditor")

PASS = "PASS"
FAIL = "FAIL"
MISSING = "MISSING"

# name -> (module, extra arguments placed before the targets)
AUDITS: dict[str, tuple[str, list[str]]] = {
    "Linting (Ruff)": ("ruff", ["check"]),
    "Type Safety (Mypy)": ("mypy", []),
    "Security (Bandit)": ("bandit", ["-r"]),
    "Complexity (Radon)": ("radon", ["cc", "-n", "C"]),
}


def tool_command(module: str, args: list[str], targets: list[str]) -> list[str]:
    """Build the argv that runs a tool with the current interpreter.

    Args:
        module: Importable module name of the tool.
        args: Tool arguments placed before the targets.
        targets: File or directory paths to audit.

    Returns:
        The argv list, never a shell string.
    """
    return [sys.executable, "-m", module, *args, *targets]


def run_audit(name: str, module: str, args: list[str], targets: list[str]) -> str:
    """Run one tool and classify the outcome.

    Args:
        name: Display name of the audit.
        module: Importable module name of the tool.
        args: Tool arguments placed before the targets.
        targets: File or directory paths to audit.

    Returns:
        ``PASS``, ``FAIL`` (findings or a tool crash) or ``MISSING``.
    """
    print(f"--- [Auditing {name}] ---")
    if importlib.util.find_spec(module) is None:
        print(f"{name}: tool '{module}' is not installed in {sys.executable}.")
        return MISSING
    try:
        result = subprocess.run(
            tool_command(module, args, targets),
            capture_output=True,
            text=True,
            check=False,
        )
    except Exception:  # fault boundary: any launch failure fails the audit
        LOGGER.exception("%s could not be launched", name)
        return FAIL
    # Radon exits 0 even with findings, so any stdout from `cc -n C` is a finding.
    found = result.returncode != 0 or (module == "radon" and result.stdout.strip() != "")
    if found:
        print(f"{name}: findings reported.")
        print(result.stdout)
        print(result.stderr)
        return FAIL
    print(f"{name}: 0 issues detected.")
    return PASS


def main(argv: list[str] | None = None) -> int:
    """Run every audit on the given paths.

    Args:
        argv: Paths to audit; defaults to ``sys.argv[1:]``, then ``.``.

    Returns:
        ``0`` when all tools pass, ``1`` when a tool is missing or fails.
    """
    args = sys.argv[1:] if argv is None else argv
    targets = args or ["."]
    print(f"Python Quality Audit on: {targets}")
    results = {
        name: run_audit(name, module, extra, targets)
        for name, (module, extra) in AUDITS.items()
    }
    print("\n--- [Final Audit Summary] ---")
    for name, status in results.items():
        print(f"{name}: {status}")
    if all(status == PASS for status in results.values()):
        print("Result: all tools present and clean.")
        return 0
    print("Result: a tool is missing or reported findings; exit 1.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
