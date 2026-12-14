"""
🛡️ Token-Optimized Agent Pipeline: Environment Shielding Auditor (3rd-party)
Agnostic security check script for avoiding PII leaks and hardcoded secrets.
"""

import logging
import os
import re
import sys
from collections.abc import Iterable, Iterator

logger = logging.getLogger(__name__)

# Secret Patterns (High-level samples)
SECRET_PATTERNS = {
    "Generic API Key": r"(?i)(api[_-]?key|access[_-]?token|auth[_-]?token|secret[_-]?key)['\"]?\s*[:=]\s*['\"]?[a-z0-9+/=]{16,}['\"]?",
    "JWT Token": r"ey[A-Za-z0-9-_=]+\.[A-Za-z0-9-_=]+\.?[A-Za-z0-9-_.+/=]*",
    "Slack Webhook": r"https://hooks\.slack\.com/services/T[A-Z0-9_]{8}/B[A-Z0-9_]{8}/[A-Za-z0-9_]{24}",
    "AWS Key": r"AKIA[0-9A-Z]{16}",
    "Generic Password": r"(?i)(password|passwd|pwd)['\"]?\s*[:=]\s*['\"]?[a-z0-9@#$%^&*()_+]{8,}['\"]?"
}

# Credentials live in configuration far more often than in source, and the
# original list read source only: Compose, Helm values, Terraform, `.ini`,
# `.cfg`, `.conf` and `.toml` were all unread (F-086-S1). `.example` covers the
# `config.toml.example` form the sanctioned RA-09 pattern uses.
# `.env.example` is deliberately absent: `endswith` is suffix matching, so
# `.example` already covers it, and keeping both would be an entry that can
# never be the one that matched.
SCANNED_SUFFIXES = (
    ".py", ".js", ".ts", ".json", ".env", ".sh", ".bash",
    ".yml", ".yaml", ".toml", ".cfg", ".ini", ".conf", ".tf", ".example",
)

# Files whose whole name is the identifier: a suffix test cannot see them,
# because they have no suffix. `docker-compose.yml` is already reachable via
# `.yml` and is named anyway, so grepping this tuple answers the question of
# whether Compose is covered.
SCANNED_NAMES = ("Dockerfile", "Makefile", "docker-compose.yml")

# `Dockerfile.prod` and `api.Dockerfile`: splitting the build file leaves an
# affix that is not a format suffix, so neither test above sees it. Matched
# here so this auditor and hooks/on_commit.py agree on what a build file is
# called — the two halves of this unit disagreed until the gates said so, in
# two successive rounds.
BUILD_FILE_NAME = "dockerfile"


def is_scanned(filename: str) -> bool:
    """Reports whether a file is one this auditor reads.

    Comparison is lowercased throughout: `endswith` is case-sensitive, so
    `values.YAML` was skipped here while hooks/on_commit.py, which lowercases,
    read it — the same rule disagreeing with itself across the two halves.

    Args:
        filename: Bare filename, without its directory.

    Returns:
        True when the file matches a scanned suffix, an exact name, or one of
        the container build-file spellings.
    """
    lowered = filename.lower()
    return (
        lowered.endswith(SCANNED_SUFFIXES)
        or lowered in tuple(n.lower() for n in SCANNED_NAMES)
        or lowered == BUILD_FILE_NAME
        or lowered.startswith(f"{BUILD_FILE_NAME}.")
        or lowered.endswith(f".{BUILD_FILE_NAME}")
    )


EXCLUDED_FRAGMENTS = (".git", ".agents", "venv", "node_modules", ".agent_state")


def _should_skip_dir(name: str) -> bool:
    """Reports whether a directory below the scanned root is excluded.

    Args:
        name: Bare directory name (one path component), never the root path.

    Returns:
        True when `name` contains one of the excluded fragments.
    """
    return any(x in name for x in EXCLUDED_FRAGMENTS)


def _scanned_files_in_root(root: str, files: list[str]) -> list[str]:
    """Full paths, under `root`, of every file `is_scanned` accepts.

    Args:
        root: The directory these `files` were listed from.
        files: Bare filenames as returned by `os.walk` for `root`.

    Returns:
        Full paths for the files that `is_scanned` accepts.
    """
    return [os.path.join(root, f) for f in files if is_scanned(f)]


def _iter_scanned_files(directory: str) -> Iterator[str]:
    """Yields full paths of every scan-eligible file under `directory`.

    The exclusion list prunes only components below `directory`; the given
    root itself is always walked, wherever it sits.

    Args:
        directory: The root directory to walk.

    Yields:
        Full paths for files that pass `is_scanned` outside excluded folders.
    """
    for root, dirs, files in os.walk(directory):
        dirs[:] = [d for d in dirs if not _should_skip_dir(d)]
        yield from _scanned_files_in_root(root, files)


def _match_patterns(file_path: str, line_no: int, line: str) -> list[str]:
    """Leak report strings for every SECRET_PATTERNS match on one line.

    Args:
        file_path: Path of the file the line was read from.
        line_no: 1-based line number of `line` within `file_path`.
        line: The line content to test against SECRET_PATTERNS.

    Returns:
        One formatted leak report string per matching pattern.
    """
    return [
        f"🚨 {name} found: {file_path} (Line {line_no})"
        for name, pattern in SECRET_PATTERNS.items()
        if re.search(pattern, line)
    ]


def _leaks_in_lines(file_path: str, lines: Iterable[str]) -> list[str]:
    """Leak report strings for every secret-pattern match across `lines`.

    Args:
        file_path: Path of the file `lines` were read from.
        lines: An iterable of line strings, 1-indexed by enumeration.

    Returns:
        The concatenated leak reports for every matching line.
    """
    found = []
    for i, line in enumerate(lines, 1):
        found.extend(_match_patterns(file_path, i, line))
    return found


def _find_leaks_in_file(file_path: str) -> list[str]:
    """Leak report strings found inside one file.

    Args:
        file_path: Path of the file to open and scan.

    Returns:
        The leak reports for `file_path`, or an empty list when the file
        cannot be read (unreadable files are silently skipped).
    """
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            return _leaks_in_lines(file_path, f)
    except (OSError, ValueError) as exc:
        # Unreadable or undecodable files are skipped, not fatal.
        logger.debug("Skipping unreadable file %s: %s", file_path, exc)
    return []


def scan_files(path: str) -> list[str]:
    """Leak reports for a directory tree or for one file.

    Args:
        path: A directory (walked) or a file (scanned itself, any name).

    Returns:
        Leak report strings carrying path and line, never the value.
    """
    if os.path.isfile(path):
        return _find_leaks_in_file(path)
    leaks: list[str] = []
    for file_path in _iter_scanned_files(path):
        leaks.extend(_find_leaks_in_file(file_path))
    return leaks


def _check_env_in_gitignore(content: str) -> bool:
    """Reports and prints whether `.env` appears in gitignore content.

    Args:
        content: The full text content of the `.gitignore` file.

    Returns:
        True when `.env` is present in `content`, False otherwise.
    """
    if ".env" in content:
        print("✅ .env is present in .gitignore.")
        return True
    print("❌ .env is NOT in .gitignore! This is a Major Security Risk.")
    return False


def check_gitignore(root: str = ".") -> bool:
    """Reports whether the `.gitignore` of `root` lists `.env`.

    Args:
        root: Directory whose `.gitignore` is read.

    Returns:
        True only when the file exists and lists `.env`; a missing file is False.
    """
    gitignore = os.path.join(root, ".gitignore")
    if not os.path.exists(gitignore):
        print(f"❌ .gitignore not found in {root}.")
        return False
    with open(gitignore, "r", encoding="utf-8") as f:
        return _check_env_in_gitignore(f.read())


def _gitignore_root(path: str) -> str:
    """Directory whose `.gitignore` governs `path`.

    Args:
        path: A scanned directory or file.

    Returns:
        `path` for a directory, its parent directory for a file.
    """
    if os.path.isfile(path):
        return os.path.dirname(path) or "."
    return path


def _report(leaks: list[str]) -> None:
    """Prints the leak list and the final summary.

    Args:
        leaks: Leak report strings (path and line only).
    """
    if leaks:
        print(f"\n🚨 {len(leaks)} Potential Leaks Detected:")
        for leak in leaks:
            print(leak)
    else:
        print("\n✅ No hardcoded secrets found in source code.")


def main(argv: list[str] | None = None) -> int:
    """Runs the audit over the given paths (default: current directory).

    Args:
        argv: Paths to scan; `sys.argv[1:]` when None.

    Returns:
        2 when a path does not exist, 1 on a leak or a `.gitignore` that is
        missing or lacks `.env`, 0 otherwise.
    """
    paths = (sys.argv[1:] if argv is None else argv) or ["."]
    print("🚀 Initializing Environment Shielding Audit...")
    missing = [p for p in paths if not os.path.exists(p)]
    if missing:
        print(f"❌ Path not found: {', '.join(missing)}")
        return 2
    ignored = [check_gitignore(r) for r in dict.fromkeys(map(_gitignore_root, paths))]
    print("\n🔍 Scanning for Hardcoded Secrets (Wait brief moment)...")
    leaks = [leak for p in paths for leak in scan_files(p)]
    _report(leaks)
    print("\n🏁 --- [Final Shielding Summary] ---")
    if leaks or not all(ignored):
        print("❌ FAIL: Secrets detected or environment is vulnerable.")
        return 1
    print("🏆 Environment and Secrets are currently Certified.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
