"""Tests for skills/env-shielding-auditor — F-086-S1.

The auditor's patterns were sound and the file list it applied them to was not:
it read `.py`, `.js`, `.ts`, `.json`, `.env`, `.sh` and `.bash` only, so every
configuration format a real deployment keeps its credentials in — Compose,
Helm values, Terraform, `.ini`, `.conf`, `.toml` — went unread, and files with
no extension at all (`Dockerfile`, `Makefile`) were invisible by construction.

Loaded through importlib because the skill directory name is hyphenated and is
therefore not a legal module path.
"""
import importlib.util
import subprocess
import sys
from pathlib import Path

import pytest

FRAMEWORK = Path(__file__).resolve().parent.parent
AUDITOR_PATH = (
    FRAMEWORK / "skills" / "env-shielding-auditor" / "scripts" /
    "env_shielding_auditor.py"
)


def _load_auditor():
    spec = importlib.util.spec_from_file_location("env_shielding_auditor", AUDITOR_PATH)
    module = importlib.util.module_from_spec(spec)
    sys.modules["env_shielding_auditor"] = module
    spec.loader.exec_module(module)
    return module


auditor = _load_auditor()

# A value that matches the auditor's own "Generic API Key" character class, so
# these cases isolate the FILE LIST defect and nothing else. The separate
# question of which value shapes the patterns accept is recorded in
# docs/sprints/023-core-pipeline/task_scope.md, not conflated here.
LIVE = "abcdef0123456789abcdef"


def _scanned(tmp_path, name: str, body: str) -> bool:
    """Reports whether scan_files opened `name` and found the planted secret."""
    (tmp_path / name).write_text(body, encoding="utf-8")
    return any(name in leak for leak in auditor.scan_files(str(tmp_path)))


@pytest.mark.parametrize("name,body", [
    ("docker-compose.yml", f'    environment:\n      API_KEY: "{LIVE}"\n'),
    ("values.yaml",        f'apiKey: "{LIVE}"\n'),
    ("config.toml",        f'api_key = "{LIVE}"\n'),
    ("settings.ini",       f"api_key = {LIVE}\n"),
    ("app.cfg",            f'secret_key = "{LIVE}"\n'),
    ("service.conf",       f"api_key = {LIVE}\n"),
    ("main.tf",            f'access_token = "{LIVE}"\n'),
    ("config.toml.example", f'api_key = "{LIVE}"\n'),
    ("Dockerfile",         "ENV AWS_KEY=AKIAIOSFODNN7EXAMPLE\n"),
    ("Makefile",           f'export API_KEY = "{LIVE}"\n'),
])
def test_configuration_formats_are_scanned(tmp_path, name, body):
    assert _scanned(tmp_path, name, body)


@pytest.mark.parametrize("name", ["Dockerfile.prod", "Dockerfile.dev"])
def test_split_build_files_are_scanned(tmp_path, name):
    """The two halves of C3 must agree on what a build file is called.

    `hooks/on_commit.py` reads `Dockerfile.prod` and this auditor did not,
    so a credential in a split build file was caught at commit time and
    missed by the audit — found by the QA gate, not by the tests.
    """
    assert _scanned(tmp_path, name, "ENV AWS_KEY=AKIAIOSFODNN7EXAMPLE\n")


def test_env_example_survives_the_removal_of_its_own_entry(tmp_path):
    """`.env.example` is reachable through `.example`, not through itself."""
    assert _scanned(tmp_path, ".env.example", f"API_KEY={LIVE}\n")


@pytest.mark.parametrize("name,body", [
    ("app.py",    f'api_key = "{LIVE}"\n'),
    ("index.js",  f'const apiKey = "{LIVE}";\n'),
    ("data.json", f'{{"api_key": "{LIVE}"}}\n'),
    ("run.sh",    f"export API_KEY={LIVE}\n"),
])
def test_previously_scanned_formats_still_are(tmp_path, name, body):
    """Regression: widening the list must not drop anything already on it."""
    assert _scanned(tmp_path, name, body)


@pytest.mark.parametrize("name", ["notes.md", "logo.png", "report.csv"])
def test_unlisted_formats_stay_unscanned(tmp_path, name):
    """The list is widened deliberately, not abolished."""
    assert not _scanned(tmp_path, name, f'api_key = "{LIVE}"\n')


@pytest.mark.parametrize("name", ["values.YAML", "Config.YML", "api.Dockerfile"])
def test_case_variants_are_scanned(tmp_path, name):
    """`endswith` is case-sensitive, and hooks/on_commit.py lowercases.

    The two halves of C3 disagreed on `values.YAML` until the Tester gate
    measured it: the hook read the file and this auditor skipped it.
    """
    assert _scanned(tmp_path, name, f'api_key = "{LIVE}"\n')


@pytest.mark.parametrize("name,body", [
    ("values.yaml",        "existingSecret: postgresql-credentials\n"),
    ("docker-compose.yml", "      POSTGRES_PASSWORD_FILE: /run/secrets/db_pw\n"),
    ("main.tf",            'name = "app-execution-role"\n'),
])
def test_stock_manifests_are_not_reported(tmp_path, name, body):
    """Widening the file list must not turn legitimate config into findings."""
    assert not _scanned(tmp_path, name, body)


# --- S-12: paths, exit codes and .gitignore verdict -------------------------
# Fake keys are built at runtime so no secret-looking literal sits in this file.
FAKE_KEY = "abcdef" + "0123456789" + "abcdef"
FAKE_LINE = "API_" + "KEY=" + FAKE_KEY + "\n"


def _run(capsys, *paths) -> tuple[int, str]:
    """Runs auditor.main on `paths`; returns the exit code and all output."""
    code = auditor.main([str(p) for p in paths])
    captured = capsys.readouterr()
    return code, captured.out + captured.err


def _clean_dir(tmp_path, gitignore):
    """Builds a leak-free directory; `gitignore` None means no file."""
    (tmp_path / "app.py").write_text("x = 1\n", encoding="utf-8")
    if gitignore is not None:
        (tmp_path / ".gitignore").write_text(gitignore, encoding="utf-8")
    return tmp_path


def test_directory_with_fake_key_exits_1(tmp_path, capsys):
    (tmp_path / ".gitignore").write_text(".env\n", encoding="utf-8")
    (tmp_path / ".env").write_text(FAKE_LINE, encoding="utf-8")
    code, _ = _run(capsys, tmp_path)
    assert code == 1


def test_clean_directory_with_env_ignored_exits_0(tmp_path, capsys):
    code, _ = _run(capsys, _clean_dir(tmp_path, ".env\n"))
    assert code == 0


def test_clean_directory_gitignore_without_env_exits_1(tmp_path, capsys):
    code, _ = _run(capsys, _clean_dir(tmp_path, "node_modules\n"))
    assert code == 1


def test_clean_directory_without_gitignore_exits_1(tmp_path, capsys):
    code, _ = _run(capsys, _clean_dir(tmp_path, None))
    assert code == 1


def test_env_file_passed_as_path_exits_1(tmp_path, capsys):
    target = tmp_path / ".env"
    target.write_text(FAKE_LINE, encoding="utf-8")
    (tmp_path / ".gitignore").write_text(".env\n", encoding="utf-8")
    code, _ = _run(capsys, target)
    assert code == 1


def test_missing_path_exits_2(tmp_path, capsys):
    code, _ = _run(capsys, tmp_path / "absent")
    assert code == 2


def test_directory_under_parent_named_agents_is_scanned(tmp_path, capsys):
    root = tmp_path / ".agents" / "venv" / "proj"
    root.mkdir(parents=True)
    (root / ".gitignore").write_text(".env\n", encoding="utf-8")
    (root / "app.py").write_text(FAKE_LINE, encoding="utf-8")
    code, _ = _run(capsys, root)
    assert code == 1


def test_fake_key_never_appears_in_output(tmp_path, capsys):
    (tmp_path / ".env").write_text(FAKE_LINE, encoding="utf-8")
    _, output = _run(capsys, tmp_path)
    assert FAKE_KEY not in output
    assert ".env" in output


def test_cli_without_arguments_exits_1_on_fake_key(tmp_path):
    (tmp_path / ".gitignore").write_text(".env\n", encoding="utf-8")
    (tmp_path / ".env").write_text(FAKE_LINE, encoding="utf-8")
    result = subprocess.run(
        [sys.executable, "-I", str(AUDITOR_PATH)],
        cwd=tmp_path, capture_output=True, text=True, check=False,
    )
    assert result.returncode == 1
    assert FAKE_KEY not in result.stdout + result.stderr
