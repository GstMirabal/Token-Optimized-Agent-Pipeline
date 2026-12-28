"""Tests for hooks/on_commit.py — the PreToolUse gate that can block real
commits/pushes. Covers the RA-12 push guard, commit message validation, the
Three-File Skill Standard audit, and the hardcoded-secret scan (F-086-S2)."""
import ast
import codecs
import contextlib
import inspect
import json
import os
import signal
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))
from hooks import on_commit

# --- RA-12 push guard -------------------------------------------------------

@pytest.mark.parametrize("command", [
    "git push origin main",
    "git push -u origin main",
    "git push origin master",
    "cd repo && git push origin main --tags",
])
def test_push_to_main_is_blocked(command, monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(on_commit, "is_nucleus", lambda: False)
    assert on_commit.is_blocked_push(command)


@pytest.mark.parametrize("command", [
    "git push origin ai-sprint/078",
    "git push origin feature/login",
    "git status",
    "git push origin main-backup",   # not the main branch
    "ls -la",
])
def test_other_commands_pass(command, monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(on_commit, "is_nucleus", lambda: False)
    assert not on_commit.is_blocked_push(command)


# --- Deploy-unlock marker resolution (KI-052-9, Sprint 053 A3) --------------
# The marker path depends on checkout mode (`scripts/_mode.is_nucleus`),
# resolved at call time so it can be monkeypatched per test.

def test_host_mode_agents_marker_still_unlocks(monkeypatch, tmp_path):
    """Regression guard: the pre-existing host layout must keep working."""
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(on_commit, "is_nucleus", lambda: False)
    (tmp_path / ".agents").mkdir()
    (tmp_path / ".agents" / ".deploy_unlock").touch()

    assert not on_commit.is_blocked_push("git push origin main")


def test_nucleus_mode_root_marker_unlocks(monkeypatch, tmp_path):
    """Fails on HEAD: the hardcoded `.agents/.deploy_unlock` constant never
    resolves to a root-level marker, so a nucleus deployment could never
    unlock without creating a stray `.agents/` directory (KI-052-9)."""
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(on_commit, "is_nucleus", lambda: True)
    (tmp_path / ".deploy_unlock").touch()

    assert not on_commit.is_blocked_push("git push origin main")


def test_nucleus_mode_host_marker_alone_does_not_unlock(monkeypatch, tmp_path):
    """The host-layout marker alone must not unlock a nucleus push — the two
    modes name distinct paths (`D2`)."""
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(on_commit, "is_nucleus", lambda: True)
    (tmp_path / ".agents").mkdir()
    (tmp_path / ".agents" / ".deploy_unlock").touch()

    assert on_commit.is_blocked_push("git push origin main")


# --- Commit message validation (Conventional Commits + #[Sprint_ID]) -------

@pytest.mark.parametrize("message", [
    "feat(auth): add login flow #078",
    "fix: resolve circular import #02",
    "chore(close): memory purge #073",
    "refactor(topology)!: flatten skills #032",
])
def test_valid_messages(message):
    assert on_commit.is_valid_commit_message(message)


@pytest.mark.parametrize("message", [
    "add login flow",                      # no type
    "feat: add login flow",                # missing #ID suffix
    "feature(auth): add login #078",       # invalid type
    "feat(auth) add login #078",           # missing colon
    "",
])
def test_invalid_messages(message):
    assert not on_commit.is_valid_commit_message(message)


def test_extract_commit_message():
    assert on_commit.extract_commit_message(
        'git commit -m "feat: x #01"') == "feat: x #01"
    assert on_commit.extract_commit_message(
        "git commit -m 'fix: y #02'") == "fix: y #02"
    assert on_commit.extract_commit_message("git commit --amend") is None


def test_extract_commit_message_heredoc():
    # The `-m "$(cat <<'EOF' ... EOF)"` idiom used for multi-line commit
    # bodies: this hook sees the raw, unresolved bash command text, so the
    # naive quoted-string branch alone would mis-extract everything up to
    # the first embedded '"' instead of the heredoc's real content.
    command = (
        "git commit -m \"$(cat <<'EOF'\n"
        "feat(x): multi-line message #01\n"
        "\n"
        "Body line explaining the change.\n"
        "EOF\n"
        ")\""
    )
    message = on_commit.extract_commit_message(command)
    assert message == (
        "feat(x): multi-line message #01\n\nBody line explaining the change."
    )
    assert on_commit.is_valid_commit_message(message)

    # A heredoc body that genuinely isn't a valid Conventional Commit must
    # still be rejected — the fix must not open a validation bypass.
    bad_command = (
        "git commit -m \"$(cat <<'EOF'\n"
        "not conventional and missing a sprint id\n"
        "EOF\n"
        ")\""
    )
    bad_message = on_commit.extract_commit_message(bad_command)
    assert not on_commit.is_valid_commit_message(bad_message)


# --- Three-File Skill Standard audit ---------------------------------------

def _make_skill(root, name, *, frontmatter=True, scripts=False, readme=False, init=False):
    d = root / "skills" / name
    d.mkdir(parents=True)
    head = "---\nname: x\ndescription: y\n---\n" if frontmatter else ""
    (d / "SKILL.md").write_text(head + "# Skill\n")
    if scripts:
        (d / "scripts").mkdir()
        (d / "scripts" / "run.py").touch()
        if init:
            (d / "scripts" / "__init__.py").touch()
    if readme:
        (d / "README.md").write_text("# readme\n")
    return d


def _audit_in(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> bool:
    """Stages everything under `tmp_path` in a real index and runs the audit.

    Args:
        tmp_path: Directory that becomes the repository root.
        monkeypatch: Fixture used to isolate git and change directory.

    Returns:
        The verdict of `audit_three_file_standard`.
    """
    _isolate_git(monkeypatch)
    _git(tmp_path, "init", "-q")
    _git(tmp_path, "add", "-A", "-f")
    monkeypatch.chdir(tmp_path)
    return on_commit.audit_three_file_standard()


def test_knowledge_skill_needs_only_frontmatter(tmp_path, monkeypatch):
    _make_skill(tmp_path, "guide-skill")
    assert _audit_in(tmp_path, monkeypatch)


def test_knowledge_skill_without_frontmatter_fails(tmp_path, monkeypatch):
    _make_skill(tmp_path, "bad-skill", frontmatter=False)
    assert not _audit_in(tmp_path, monkeypatch)


def test_executable_skill_requires_full_standard(tmp_path, monkeypatch, capsys):
    _make_skill(tmp_path, "tool-skill", scripts=True)  # no README, no __init__
    assert not _audit_in(tmp_path, monkeypatch)
    out = capsys.readouterr().out
    assert "Executable skill missing README.md" in out
    assert "scripts/ missing __init__.py" in out


def test_executable_skill_full_standard_passes(tmp_path, monkeypatch):
    _make_skill(tmp_path, "tool-skill", scripts=True, readme=True, init=True)
    assert _audit_in(tmp_path, monkeypatch)


@pytest.mark.parametrize(
    ("staged", "expected"),
    [
        pytest.param(["skills/manifest_skills.json"], set(), id="manifest_is_no_skill_root"),
        pytest.param(["skills/README.md"], set(), id="readme_is_no_skill_root"),
        pytest.param(
            ["skills/compliance-checker/SKILL.md"],
            {Path("skills/compliance-checker")},
            id="skill_file_yields_its_root",
        ),
    ],
)
def test_identify_modified_skills_ignores_files_directly_under_skills(staged, expected):
    assert on_commit._identify_modified_skills(staged) == expected


# --- Three-File audit against a real index (KI-062-05) ----------------------

SKILL_BODY = "---\nname: x\ndescription: y\n---\n# Skill\n"


def _git(repo: Path, *args: str) -> None:
    """Runs one git command in the throwaway repository."""
    subprocess.run(["git", *args], cwd=repo, check=True)


def _isolate_git(monkeypatch: pytest.MonkeyPatch) -> None:
    """Drops the machine's git environment and configuration for one test."""
    for name in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


def _committed_skill(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Builds a repository with `skills/old` committed, isolated from the machine.

    Args:
        tmp_path: Directory that becomes the repository root.
        monkeypatch: Fixture used to drop the machine's git configuration.

    Returns:
        The repository root, which is also the working directory.
    """
    _isolate_git(monkeypatch)
    _repo_with_staged(tmp_path, {
        "skills/old/SKILL.md": SKILL_BODY,
        "skills/old/notes.md": "notes\n",
    })
    _git(tmp_path, "config", "user.name", "Test")
    _git(tmp_path, "config", "user.email", "test@example.invalid")
    _git(tmp_path, "config", "core.hooksPath", os.devnull)
    _git(tmp_path, "commit", "-q", "-m", "base")
    monkeypatch.chdir(tmp_path)
    return tmp_path


def test_deleting_a_whole_skill_passes(tmp_path, monkeypatch):
    repo = _committed_skill(tmp_path, monkeypatch)
    _git(repo, "rm", "-q", "-r", "skills/old")
    assert on_commit.audit_three_file_standard()


def test_renaming_a_whole_skill_audits_only_the_new_directory(
    tmp_path, monkeypatch, capsys
):
    repo = _committed_skill(tmp_path, monkeypatch)
    _git(repo, "mv", "skills/old", "skills/new")
    assert on_commit.audit_three_file_standard()
    out = capsys.readouterr().out
    assert "Auditing skills/new" in out
    assert "Auditing skills/old" not in out


def test_removing_only_skill_md_is_refused(tmp_path, monkeypatch, capsys):
    repo = _committed_skill(tmp_path, monkeypatch)
    _git(repo, "rm", "-q", "skills/old/SKILL.md")
    assert not on_commit.audit_three_file_standard()
    assert "skills/old: Missing SKILL.md" in capsys.readouterr().out


def test_moving_skill_md_out_of_the_skill_is_refused(tmp_path, monkeypatch, capsys):
    repo = _committed_skill(tmp_path, monkeypatch)
    (repo / "docs").mkdir()
    _git(repo, "mv", "skills/old/SKILL.md", "docs/moved.md")
    assert not on_commit.audit_three_file_standard()
    assert "skills/old: Missing SKILL.md" in capsys.readouterr().out


def test_a_failing_index_query_still_audits_the_skill(tmp_path, monkeypatch, capsys):
    repo = _committed_skill(tmp_path, monkeypatch)
    _git(repo, "rm", "-q", "-r", "skills/old")
    real_run = subprocess.run
    reached = []

    def _run(args, **kwargs):
        if "ls-files" in args:
            reached.append(args)
            raise subprocess.CalledProcessError(128, args)
        return real_run(args, **kwargs)

    monkeypatch.setattr(on_commit.subprocess, "run", _run)
    assert not on_commit.audit_three_file_standard()
    assert "skills/old: index query failed" in capsys.readouterr().out
    assert reached


# --- The audit judges the index, not the disk (KI-062-07) -------------------

BAD_BODY = "# Skill without frontmatter\n"


def _stage_link(repo: Path, name: str, target: str) -> None:
    """Creates a symlink at `name` pointing to `target` and stages it."""
    link = repo / name
    link.parent.mkdir(parents=True, exist_ok=True)
    link.unlink(missing_ok=True)
    link.symlink_to(target)
    _git(repo, "add", "-f", name)


def test_skill_md_removed_from_the_index_but_on_disk_is_refused(
    tmp_path, monkeypatch, capsys
):
    repo = _committed_skill(tmp_path, monkeypatch)
    _git(repo, "rm", "-q", "--cached", "skills/old/SKILL.md")
    assert (repo / "skills/old/SKILL.md").exists()
    assert not on_commit.audit_three_file_standard()
    assert "skills/old: Missing SKILL.md" in capsys.readouterr().out


@pytest.mark.parametrize(
    ("staged", "on_disk", "passes"),
    [
        pytest.param(BAD_BODY, SKILL_BODY, False, id="invalid_staged_valid_disk"),
        pytest.param(SKILL_BODY + "more\n", BAD_BODY, True, id="valid_staged_invalid_disk"),
    ],
)
def test_frontmatter_is_read_from_the_index(tmp_path, monkeypatch, staged, on_disk, passes):
    repo = _committed_skill(tmp_path, monkeypatch)
    (repo / "skills/old/SKILL.md").write_text(staged)
    _git(repo, "add", "skills/old/SKILL.md")
    (repo / "skills/old/SKILL.md").write_text(on_disk)
    assert on_commit.audit_three_file_standard() is passes


@pytest.mark.parametrize(
    ("unstaged", "message"),
    [
        pytest.param("README.md", "Executable skill missing README.md", id="readme"),
        pytest.param("scripts/__init__.py", "scripts/ missing __init__.py", id="init"),
    ],
)
def test_companion_file_on_disk_but_not_staged_is_refused(
    tmp_path, monkeypatch, capsys, unstaged, message
):
    repo = _committed_skill(tmp_path, monkeypatch)
    for name in ("scripts/run.py", "README.md", "scripts/__init__.py"):
        target = repo / "skills/old" / name
        target.parent.mkdir(exist_ok=True)
        target.write_text("x\n")
        if name != unstaged:
            _git(repo, "add", f"skills/old/{name}")
    assert not on_commit.audit_three_file_standard()
    assert message in capsys.readouterr().out


@pytest.mark.parametrize(
    ("target", "body", "passes"),
    [
        pytest.param("skills/SKILL.md", SKILL_BODY, True, id="valid"),
        pytest.param("./skills/../skills/SKILL.md", SKILL_BODY, True, id="not_normalised"),
        pytest.param("skills/SKILL.md", BAD_BODY, False, id="invalid_target"),
    ],
)
def test_symlinked_skill_md_is_followed_in_the_index(
    tmp_path, monkeypatch, target, body, passes
):
    repo = _committed_skill(tmp_path, monkeypatch)
    inner = repo / "skills/old/skills/SKILL.md"
    inner.parent.mkdir()
    inner.write_text(body)
    _git(repo, "add", "skills/old/skills/SKILL.md")
    _stage_link(repo, "skills/old/SKILL.md", target)
    inner.write_text(BAD_BODY if passes else SKILL_BODY)  # disk says the opposite
    assert on_commit.audit_three_file_standard() is passes


@pytest.mark.parametrize(
    ("target", "reason"),
    [
        pytest.param("untracked.md", "is not in the index", id="dangling_in_index"),
        pytest.param("../../../outside.md", "outside the repository", id="leaves_repo"),
        pytest.param("/etc/hosts", "outside the repository", id="absolute"),
        pytest.param("SKILL.md", "symlink loop", id="loop"),
    ],
)
def test_unresolvable_skill_md_symlink_is_refused(
    tmp_path, monkeypatch, capsys, target, reason
):
    repo = _committed_skill(tmp_path, monkeypatch)
    (repo / "skills/old/untracked.md").write_text(SKILL_BODY)
    _stage_link(repo, "skills/old/SKILL.md", target)
    assert not on_commit.audit_three_file_standard()
    assert reason in capsys.readouterr().out


def test_dangling_readme_symlink_is_refused(tmp_path, monkeypatch, capsys):
    repo = _committed_skill(tmp_path, monkeypatch)
    for name in ("scripts/run.py", "scripts/__init__.py"):
        target = repo / "skills/old" / name
        target.parent.mkdir(exist_ok=True)
        target.write_text("x\n")
        _git(repo, "add", f"skills/old/{name}")
    _stage_link(repo, "skills/old/README.md", "gone.md")
    assert not on_commit.audit_three_file_standard()
    assert "missing README.md" in capsys.readouterr().out


def test_symlinked_scripts_directory_is_not_treated_as_a_knowledge_skill(
    tmp_path, monkeypatch, capsys
):
    repo = _committed_skill(tmp_path, monkeypatch)
    _stage_link(repo, "skills/old/scripts", "../../elsewhere")
    assert not on_commit.audit_three_file_standard()
    assert "scripts/ missing __init__.py" in capsys.readouterr().out


def test_skill_names_with_spaces_and_non_ascii_are_audited(tmp_path, monkeypatch, capsys):
    repo = _committed_skill(tmp_path, monkeypatch)
    bad = repo / "skills" / "a \u00f1 skill"
    bad.mkdir()
    (bad / "SKILL.md").write_text(BAD_BODY)
    _git(repo, "add", "skills")
    assert not on_commit.audit_three_file_standard()
    assert "a \u00f1 skill: SKILL.md missing name/description" in capsys.readouterr().out


def test_a_non_ascii_staged_path_is_still_scanned_for_secrets(tmp_path, monkeypatch):
    _isolate_git(monkeypatch)
    _repo_with_staged(tmp_path, {"charts/valu\u00e9s.yaml": f"api_key: {LIVE}\n"})
    monkeypatch.chdir(tmp_path)
    assert not on_commit.audit_secret_shielding()


def test_non_utf8_skill_md_is_a_violation(tmp_path, monkeypatch, capsys):
    repo = _committed_skill(tmp_path, monkeypatch)
    (repo / "skills/old/SKILL.md").write_bytes(SKILL_BODY.encode() + b"\xff\n")
    _git(repo, "add", "skills/old/SKILL.md")
    assert not on_commit.audit_three_file_standard()
    assert "SKILL.md is not UTF-8" in capsys.readouterr().out


def test_a_failing_blob_read_does_not_pass_the_skill(tmp_path, monkeypatch, capsys):
    repo = _committed_skill(tmp_path, monkeypatch)
    (repo / "skills/old/notes.md").write_text("changed\n")
    _git(repo, "add", "skills/old/notes.md")
    real_run = subprocess.run
    reached = []

    def _run(args, **kwargs):
        if "show" in args:
            reached.append(args)
            raise subprocess.CalledProcessError(128, args)
        return real_run(args, **kwargs)

    monkeypatch.setattr(on_commit.subprocess, "run", _run)
    assert not on_commit.audit_three_file_standard()
    assert "skills/old: index query failed" in capsys.readouterr().out
    assert reached


# --- A failing staged-file list refuses the commit (KI-062-08) --------------

HOOKS_DIR = Path(__file__).resolve().parent.parent / "hooks"


def _run_hook(
    cwd: Path, args: list[str], payload: str, env: dict[str, str]
) -> subprocess.CompletedProcess[str]:
    """Runs one hook as a real process with extra environment variables."""
    return subprocess.run(
        [sys.executable, str(HOOKS_DIR / args[0]), *args[1:]],
        cwd=cwd, input=payload, env={**os.environ, **env},
        capture_output=True, text=True, check=False,
    )


def _payload(command: str) -> str:
    """Builds the PreToolUse stdin payload for one Bash command."""
    return json.dumps({"tool_name": "Bash", "tool_input": {"command": command}})


BROKEN_GIT = [
    pytest.param({"GIT_DIR": "/nonexistent"}, id="git_exits_non_zero"),
    pytest.param({"PATH": "/nonexistent"}, id="git_not_runnable"),
]


@pytest.mark.parametrize("env", BROKEN_GIT)
@pytest.mark.parametrize(
    "payload",
    [
        pytest.param("", id="native_pre_commit"),
        pytest.param(_payload('git commit -m "feat(x): y #062"'), id="agent_with_message"),
        pytest.param(_payload("git commit --amend --no-edit"), id="agent_without_message"),
    ],
)
def test_pre_commit_hook_exits_2_when_git_fails(tmp_path, env, payload):
    result = _run_hook(tmp_path, ["on_commit.py"], payload, env)
    assert result.returncode == 2, result.stdout + result.stderr
    assert "Cannot list the staged files" in result.stderr


@pytest.mark.parametrize("env", BROKEN_GIT)
def test_commit_msg_hook_exits_non_zero_when_git_fails(tmp_path, env):
    message = tmp_path / "MSG"
    message.write_text("feat(x): y #062\n")
    result = _run_hook(tmp_path, ["on_commit_msg.py", str(message)], "", env)
    assert result.returncode != 0, result.stdout + result.stderr
    assert "Cannot list the staged files" in result.stderr


@pytest.mark.parametrize("env", BROKEN_GIT)
def test_non_commit_command_passes_when_git_fails(tmp_path, env):
    result = _run_hook(tmp_path, ["on_commit.py"], _payload("ls -la"), env)
    assert result.returncode == 0, result.stdout + result.stderr


# --- F-086-S2: the secret pattern reads three more forms --------------------
#
# The list of scanned files was good and the pattern was narrow: it required a
# Python/JS assignment to a QUOTED literal, so a Dockerfile `ENV`, a YAML
# `key: value` and a credential in a URL query string all read as clean. Every
# detection case below was measured failing against the parent of this commit.

LIVE = "sk-live-9f2a4c8e1b7d3a56"


@pytest.mark.parametrize("filename,content,expected_name", [
    ("Dockerfile",         f"ENV API_KEY={LIVE}\n",                       "API_KEY"),
    ("Dockerfile",         f"ENV API_KEY {LIVE}\n",                       "API_KEY"),
    ("Dockerfile.prod",    f"ARG AUTH_TOKEN={LIVE}\n",                    "AUTH_TOKEN"),
    ("Dockerfile",         f'ENV SECRET_KEY="{LIVE}"\n',                  "SECRET_KEY"),
    ("docker-compose.yml", f"api_key: {LIVE}\n",                          "api_key"),
    ("values.yaml",        f'secret_key: "{LIVE}"\n',                     "secret_key"),
    ("values.yaml",        f"  - private_key: {LIVE}\n",                  "private_key"),
    ("client.py",          f'url = "https://x.io/v1?api_key={LIVE}"\n',   "api_key"),
    ("README.md",          f'"https://x.io/?a=1&access_token={LIVE}"\n',  "access_token"),
    ("settings.py",        f'SECRET_KEY = "{LIVE}"\n',                    "SECRET_KEY"),
])
def test_secret_forms_are_detected(filename, content, expected_name):
    found = on_commit.find_hardcoded_secret(content, Path(filename))
    assert found == expected_name


# The exclusions are what keep this gate usable: it already blocked a real host
# once on a false positive. Every one of them must survive the three new forms.
@pytest.mark.parametrize("filename,content", [
    ("views.py",           'password = request.data.get("password")\n'),
    ("settings.py",        'EMAIL_HOST_PASSWORD = config["EMAIL_HOST_PASSWORD"]\n'),
    ("settings.py",        'API_KEY = "${OPENAI_API_KEY}"\n'),
    ("settings.py",        'API_KEY = "$OPENAI_API_KEY"\n'),
    ("settings.py",        'API_KEY = "your-api-key-here"\n'),
    ("settings.py",        'API_KEY = "abc"\n'),
    ("values.yaml",        "api_key: ${VAULT_API_KEY}\n"),
    ("values.yaml",        "api_key: changeme\n"),
    ("models.py",          "password: str = None\n"),
    ("models.py",          "password: str\n"),
    ("Dockerfile",         "ENV API_KEY=${BUILD_API_KEY}\n"),
    ("Dockerfile",         "ENV API_KEY=changeme\n"),
    ("client.py",          'url = "https://x.io/v1?api_key=${TOKEN}"\n'),
    ("client.py",          'url = "https://x.io/v1?api_key=your-key"\n'),
])
def test_non_leaks_are_not_flagged(filename, content):
    assert on_commit.find_hardcoded_secret(content, Path(filename)) is None


# A mapping form is only a mapping in a file that uses mappings. These four
# lines are real content from this repository's own skill documentation, and
# all four were flagged when the YAML form ran against every staged file — the
# false-positive class this gate has already blocked a host over.
@pytest.mark.parametrize("content", [
    "  password: hashedPassword,\n",
    "  password: z.string().min(8),\n",
    "  password: process.env.DB_PASSWORD,\n",
    "      POSTGRES_PASSWORD: postgres\n",
])
def test_mapping_form_does_not_run_against_markdown(content):
    assert on_commit.find_hardcoded_secret(content, Path("SKILL.md")) is None


def test_mapping_form_still_runs_against_real_yaml():
    """The gate above must narrow where YAML_SECRET applies, not disable it."""
    content = "      POSTGRES_PASSWORD: 8Kd2mQx7Rt\n"
    assert on_commit.find_hardcoded_secret(
        content, Path("docker-compose.yml")) == "POSTGRES_PASSWORD"


def test_unknown_path_uses_only_format_agnostic_forms():
    """A caller with no path gets the safe subset, not the widest one."""
    assert on_commit.find_hardcoded_secret(f"api_key: {LIVE}\n") is None
    assert on_commit.find_hardcoded_secret(f'K = "{LIVE}"\n') is None
    assert on_commit.find_hardcoded_secret(
        f'SECRET_KEY = "{LIVE}"\n') == "SECRET_KEY"


# --- F1/F2: the host-shaped negative corpus --------------------------------
#
# The first version of this unit measured its false-positive rate against this
# repository's 455 tracked files and reported zero. The number was true and
# non-probative: only six tracked files are reachable by the YAML form and no
# tracked file is a Dockerfile at all, so the corpus could not falsify the
# claim. These are stock lines from Kubernetes, Helm, Compose, Terraform and
# CI manifests — the content a host commits — and sixteen of them were flagged
# before the reference-name filter existed.

@pytest.mark.parametrize("filename,line", [
    # A key that names a Secret object, not one that holds a secret.
    ("ingress.yaml",        "    secretName: myapp-tls-certificate\n"),
    ("values.yaml",         "existingSecret: postgresql-credentials\n"),
    ("values.yaml",         "existingSecretPasswordKey: postgres-password\n"),
    ("values.yaml",         "credentialsSecretName: aws-s3-credentials\n"),
    ("values.yaml",         "masterKeySecretName: meilisearch-master-key\n"),
    # The RECOMMENDED secure pattern: a path to a mounted secret.
    ("docker-compose.yml",  "      POSTGRES_PASSWORD_FILE: /run/secrets/db_password\n"),
    ("values.yaml",         "  vault_password_file: /etc/ansible/vault-pass\n"),
    ("values.yaml",         "  private_key_path: /etc/ssl/private/server.pem\n"),
    ("values.yaml",         "  secret_key_file: /var/run/secrets/app.key\n"),
    # Public metadata that merely mentions a credential.
    ("values.yaml",         "  SIGNING_KEY_ID: 4a7c9e2b-1f83-4d56-9a0e-7c3b8f1d2e64\n"),
    ("values.yaml",         "  passwordPolicy: strict-minimum-fourteen\n"),
    (".gitlab-ci.yml",      "  SECRET_DETECTION_EXCLUDED_PATHS: docs/,fixtures/\n"),
    ("values.yaml",         "  api_key_url: https://vault.internal/v1/secret\n"),
    # A URL query parameter that is not a credential.
    ("README.md",           "See https://site.io/search?keywords=machine-learning-2024\n"),
    ("README.md",           "See https://site.io/docs?tokenizer=wordpiece-uncased\n"),
    ("README.md",           "See https://api.io/v1/items?sort_key=created_at_desc\n"),
    ("README.md",           "See https://site.io/?utm_token=newsletter-spring-2026\n"),
    ("README.md",           "See https://site.io/?passwordless=true-for-all-users\n"),
    ("README.md",           "See https://shop.io/p?monkey=plush-toy-large\n"),
    ("Dockerfile",          "ENV API_KEY_FILE /run/secrets/api_key\n"),
    # Named for what it points AT, not what it points with, so the name-side
    # test structurally cannot see it. The canonical Google Cloud variable.
    ("docker-compose.yml",
     "      GOOGLE_APPLICATION_CREDENTIALS: /run/secrets/gcp-sa.json\n"),
    ("Dockerfile",
     "ENV PYTHONUNBUFFERED=1 GOOGLE_APPLICATION_CREDENTIALS=/app/config/sa.json\n"),
    ("values.yaml",         "  privateKey: /etc/ssl/private/tls.key\n"),
    ("values.yaml",         "  azure_credentials: /etc/azure/credentials.json\n"),
    ("values.yaml",         "  vault_secret: /secret/data/production/app\n"),
])
def test_host_manifests_are_not_flagged(filename, line):
    assert on_commit.find_hardcoded_secret(line, Path(filename)) is None


# The filter above narrows what counts as a leak, so each narrowing needs a
# case proving it did not switch the gate off.
@pytest.mark.parametrize("filename,line,expected", [
    ("values.yaml",        f"  api_key: {LIVE}\n",                    "api_key"),
    ("docker-compose.yml", f"      POSTGRES_PASSWORD: {LIVE}\n",      "POSTGRES_PASSWORD"),
    ("README.md",          f"curl https://api.io/v1?api_key={LIVE}\n", "api_key"),
    ("Dockerfile",         f"ENV APP_HOME=/srv API_KEY={LIVE}\n",     "API_KEY"),
    ("api.Dockerfile",     f"ENV AUTH_TOKEN={LIVE}\n",                "AUTH_TOKEN"),
    ("config.yml.example", f"api_key: {LIVE}\n",                      "api_key"),
    ("values.YAML",        f"secret_key: {LIVE}\n",                   "secret_key"),
])
def test_real_leaks_survive_the_narrowing(filename, line, expected):
    assert on_commit.find_hardcoded_secret(line, Path(filename)) == expected


def test_pem_private_key_in_a_block_scalar_is_caught():
    """A block scalar's value token is one character, so the key line alone
    can never carry the evidence. The PEM body is matched instead."""
    content = (
        "private_key: |\n"
        "  -----BEGIN RSA PRIVATE KEY-----\n"
        "  MIIEowIBAAKCAQEA7f2a4c8e1b7d3a56\n"
    )
    found = on_commit.find_hardcoded_secret(content, Path("values.yaml"))
    assert found == "PRIVATE KEY"


# The PEM form was first written to return before the exclusion filters, which
# made it the one form an author could not write a legitimate example against.
# It blocked a setup guide whose body was `YOUR_PRIVATE_KEY_HERE` — a phrase
# already in PLACEHOLDER_MARKERS.
@pytest.mark.parametrize("content", [
    "-----BEGIN RSA PRIVATE KEY-----\nYOUR_PRIVATE_KEY_HERE\n-----END RSA PRIVATE KEY-----\n",
    "-----BEGIN PRIVATE KEY-----\nchangeme\n-----END PRIVATE KEY-----\n",
    "-----BEGIN PRIVATE KEY-----\nEXAMPLE-PLACEHOLDER-NOT-A-REAL-KEY\n-----END PRIVATE KEY-----\n",
    "Files beginning with `-----BEGIN PRIVATE KEY-----` are PKCS#8 keys.\n",
])
def test_documented_pem_examples_are_not_flagged(content):
    assert on_commit.find_hardcoded_secret(content, Path("docs/TLS_SETUP.md")) is None


# A URL is a pointer only when the key says so. When the URL IS the credential
# — a capability URL, a DSN with inline userinfo — exempting it lost detections
# this gate made before C3 existed, while the auditor half went on calling a
# Slack webhook a secret.
@pytest.mark.parametrize("filename,line,expected", [
    ("config/slack.py",
     ('SLACK_WEBHOOK_SECRET = "https://hooks.slack.com/services/TABCDEFGH/'
      'BABCDEFGH/abcdefghij1234567890abcd"\n'),
     "SLACK_WEBHOOK_SECRET"),
    ("config/db.py",
     'MONGO_PASSWORD = "mongodb+srv://admin:Tr0ub4dor3@cluster0.mongodb.net"\n',
     "MONGO_PASSWORD"),
    ("deploy/amqp.yaml",
     "amqp_password: amqp://user:R3allySecret@rabbit:5672/\n",
     "amqp_password"),
])
def test_a_credential_that_is_a_url_is_still_a_credential(filename, line, expected):
    assert on_commit.find_hardcoded_secret(line, Path(filename)) == expected


def test_a_key_that_points_at_a_url_is_still_a_pointer():
    """The name side, not the value side, is what makes this one clean."""
    line = "  api_key_url: https://vault.internal/v1/secret\n"
    assert on_commit.find_hardcoded_secret(line, Path("values.yaml")) is None


def test_compose_secrets_list_is_not_a_credential():
    """`secrets: [db_password]` names which secrets a service consumes."""
    content = "services:\n  db:\n    secrets: [db_password]\n"
    assert on_commit.find_hardcoded_secret(content, Path("docker-compose.yml")) is None


# --- secret_forms_for: the selector itself ----------------------------------

@pytest.mark.parametrize("filename,expected", [
    ("values.yaml",        {"SECRET_ASSIGNMENT", "UNQUOTED_ASSIGNMENT", "QUERY_STRING_SECRET", "PRIVATE_KEY_BLOCK", "QUOTED_SECRET", "EXPORT_SECRET", "YAML_SECRET"}),
    ("values.YAML",        {"SECRET_ASSIGNMENT", "UNQUOTED_ASSIGNMENT", "QUERY_STRING_SECRET", "PRIVATE_KEY_BLOCK", "QUOTED_SECRET", "EXPORT_SECRET", "YAML_SECRET"}),
    ("config.yml.example", {"SECRET_ASSIGNMENT", "UNQUOTED_ASSIGNMENT", "QUERY_STRING_SECRET", "PRIVATE_KEY_BLOCK", "QUOTED_SECRET", "EXPORT_SECRET", "YAML_SECRET"}),
    ("Dockerfile",         {"SECRET_ASSIGNMENT", "UNQUOTED_ASSIGNMENT", "QUERY_STRING_SECRET", "PRIVATE_KEY_BLOCK", "QUOTED_SECRET", "EXPORT_SECRET", "DOCKERFILE_SECRET"}),
    ("Dockerfile.prod",    {"SECRET_ASSIGNMENT", "UNQUOTED_ASSIGNMENT", "QUERY_STRING_SECRET", "PRIVATE_KEY_BLOCK", "QUOTED_SECRET", "EXPORT_SECRET", "DOCKERFILE_SECRET"}),
    ("api.Dockerfile",     {"SECRET_ASSIGNMENT", "UNQUOTED_ASSIGNMENT", "QUERY_STRING_SECRET", "PRIVATE_KEY_BLOCK", "QUOTED_SECRET", "EXPORT_SECRET", "DOCKERFILE_SECRET"}),
    ("settings.py",        {"SECRET_ASSIGNMENT", "UNQUOTED_ASSIGNMENT", "QUERY_STRING_SECRET", "PRIVATE_KEY_BLOCK", "QUOTED_SECRET", "EXPORT_SECRET"}),
    ("Makefile",           {"SECRET_ASSIGNMENT", "UNQUOTED_ASSIGNMENT", "QUERY_STRING_SECRET", "PRIVATE_KEY_BLOCK", "QUOTED_SECRET", "EXPORT_SECRET"}),
])
def test_secret_forms_for_selects_by_format(filename, expected):
    by_pattern = {
        id(on_commit.SECRET_ASSIGNMENT): "SECRET_ASSIGNMENT",
        id(on_commit.UNQUOTED_ASSIGNMENT): "UNQUOTED_ASSIGNMENT",
        id(on_commit.QUERY_STRING_SECRET): "QUERY_STRING_SECRET",
        id(on_commit.PRIVATE_KEY_BLOCK): "PRIVATE_KEY_BLOCK",
        id(on_commit.YAML_SECRET): "YAML_SECRET",
        id(on_commit.DOCKERFILE_SECRET): "DOCKERFILE_SECRET",
        id(on_commit.QUOTED_SECRET): "QUOTED_SECRET",
        id(on_commit.EXPORT_SECRET): "EXPORT_SECRET",
    }
    selected = {by_pattern[id(f)] for f in on_commit.secret_forms_for(Path(filename))}
    assert selected == expected


def test_secret_forms_for_without_a_path_takes_the_safe_subset():
    selected = on_commit.secret_forms_for(None)
    assert on_commit.YAML_SECRET not in selected
    assert on_commit.DOCKERFILE_SECRET not in selected
    assert on_commit.UNQUOTED_ASSIGNMENT in selected


# --- KI-063-3: a name anywhere in the line, followed by a quoted literal ------
#
# Every literal below holds `{LIVE}` in the source and the value only at run
# time, so the hook does not read this file as a leak.

TEN_FORMS = {
    "const": (f'const apiKey = "{LIVE}"', "apiKey"),
    "export-const": (f'export const API_KEY = "{LIVE}"', "API_KEY"),
    "object-key": (f'{{"api_key": "{LIVE}"}}', "api_key"),
    "key-own-line": (f'  "api_key": "{LIVE}",', "api_key"),
    "object-password": (f'{{"password": "{LIVE}"}}', "password"),
    "subscript": (f'cfg["api_key"] = "{LIVE}"', "api_key"),
    "named-argument": (f'connect(password="{LIVE}")', "password"),
    "attribute": (f'self.password = "{LIVE}"', "password"),
    "hyphenated": (f'api-key = "{LIVE}"', "api-key"),
    "shell-export": (f"export API_KEY={LIVE}", "API_KEY"),
}


@pytest.mark.parametrize("line,expected", TEN_FORMS.values(), ids=TEN_FORMS)
def test_each_common_assignment_form_is_detected(line, expected):
    assert on_commit.find_hardcoded_secret(line + "\n", Path("app.js")) == expected
    assert on_commit.find_hardcoded_secret(line + "\n") == expected


@pytest.mark.parametrize("line", [
    f"const apiKey = '{LIVE}'",
    f"const apiKey = `{LIVE}`",
    f'const apiKey   =   "{LIVE}"',
    f'{{"api_key" : "{LIVE}"}}',
    f'let apiKey = "{LIVE}"',
    f'var password = "{LIVE}"',
    f'private readonly apiKey: string = "{LIVE}"',
    f'apiKey?: string = "{LIVE}"',
    f'this.password = "{LIVE}"',
    f"cfg['api_key'] = \"{LIVE}\"",
    f'cfg.api_key = "{LIVE}"',
    f'connect(user="bob", password="{LIVE}")',
    f'{{"user": "bob", "password": "{LIVE}"}}',
    f'{{"x-api-key": "{LIVE}"}}',
    f'password = b"{LIVE}"',
    f'password = "ab\\"{LIVE}"',
    f"export A=1 API_KEY={LIVE}",
    f"cd /srv && export API_KEY={LIVE}",
])
def test_neighbouring_assignment_forms_are_detected(line):
    assert on_commit.find_hardcoded_secret(line + "\n", Path("app.ts")) is not None


@pytest.mark.parametrize("line", [
    "password: process.env.DB_PASSWORD",
    'password = os.environ["DB_PASSWORD"]',
    "const apiKey = process.env.API_KEY",
    "connect(password=password)",
    "password: str",
    "password: str = None",
    "apiKey: string;",
    'def f(password: str, name="a long default value")',
    'password = ""',
    '{"password": ""}',
    'const apiKey = "$API_KEY"',
    "const apiKey = `${process.env.API_KEY}`",
    'const apiKey = "changeme-now"',
    '{"password_file": "/run/secrets/db"}',
    'secretName: "my-tls-certificate"',
    "export API_KEY=$OTHER_KEY",
    "export API_KEY=$(cat /run/key)",
    "API_KEY=`cat /run/secrets/key`",
    "export API_KEY=<your-api-key>",
    'type={show ? "text" : "password"}',
    'if (password !== "something-long")',
    '"Generic Password": r"(?i)(password|passwd)[0-9]{8,}"',
])
def test_a_correct_pattern_is_not_flagged_by_the_new_forms(line):
    assert on_commit.find_hardcoded_secret(line + "\n", Path("app.ts")) is None


@pytest.mark.parametrize("filename", ["README.md", "docs/SETUP.MD", "SKILL.md.example"])
@pytest.mark.parametrize("line,expected", TEN_FORMS.values(), ids=TEN_FORMS)
def test_the_new_forms_leave_markdown_alone(filename, line, expected):
    """The declared residue: `expected` in a `.md` file passes, as before."""
    assert on_commit.find_hardcoded_secret(line + "\n", Path(filename)) is None


def test_the_new_forms_are_selected_without_a_path_and_not_for_markdown():
    new = {on_commit.QUOTED_SECRET, on_commit.EXPORT_SECRET}
    assert new <= set(on_commit.secret_forms_for(None))
    assert not new & set(on_commit.secret_forms_for(Path("README.md")))


def test_a_waiver_reaches_the_new_forms_and_only_its_line():
    waived = f'const apiKey = "{LIVE}"  // # secret-scan: allow public demo key\n'
    path = Path("app.js")
    assert on_commit.find_hardcoded_secret(waived, path) is None
    following = f'const password = "{LIVE}"\n'
    assert on_commit.find_hardcoded_secret(waived + following, path) == "password"


@pytest.mark.parametrize("filename,line", [
    ("settings.py", f'API_KEY = "{LIVE}"'),
    ("values.yaml", f'api_key: "{LIVE}"'),
    ("Dockerfile", f'ENV API_KEY="{LIVE}"'),
])
def test_a_value_two_forms_match_is_announced_once(filename, line, capsys):
    waived = line + "  # secret-scan: allow rotated by CI\n"
    on_commit.announce_waivers(waived, Path(filename), filename)
    assert capsys.readouterr().out.count("waived") == 1


@pytest.mark.parametrize("text", [
    "secret" * 20_000,
    "secret " * 20_000,
    'password="a' * 10_000,
    "password" + " " * 100_000 + "x",
    "export " + "a=1 " * 25_000 + "secret",
    f'password="{LIVE}" ' * 5_000,
], ids=["one-name", "names", "unclosed", "spaces", "export-pairs", "many-matches"])
def test_the_new_forms_stay_fast_on_a_long_line(text, monkeypatch):
    """Linear work takes milliseconds here; quadratic work takes seconds."""
    forms = (on_commit.QUOTED_SECRET, on_commit.EXPORT_SECRET)
    monkeypatch.setattr(on_commit, "secret_forms_for", lambda path: forms)
    started = time.perf_counter()
    list(on_commit._credible_findings(text, None))
    assert time.perf_counter() - started < 2


def test_audit_blocks_a_secret_in_a_staged_object_key(tmp_path, monkeypatch, capsys):
    _repo_with_staged(tmp_path, {
        "src/client.js": f'const headers = {{\n  "api_key": "{LIVE}",\n}};\n',
    })
    monkeypatch.chdir(tmp_path)
    assert not on_commit.audit_secret_shielding()
    assert "'api_key' in src/client.js" in capsys.readouterr().out


# --- audit_secret_shielding: the integration layer --------------------------
#
# Every other secret test calls find_hardcoded_secret directly, so the layer
# that resolves the path, applies the test-artifact skip and runs the
# forbidden-extension branch had no coverage at all — named by the Tester gate.

def _repo_with_staged(tmp_path, files: dict) -> Path:
    """Builds a throwaway git repository with `files` staged."""
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    for name, body in files.items():
        target = tmp_path / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(body, encoding="utf-8")
        subprocess.run(["git", "add", "-f", name], cwd=tmp_path, check=True)
    return tmp_path


def test_audit_blocks_a_leak_in_a_staged_manifest(tmp_path, monkeypatch):
    _repo_with_staged(tmp_path, {"charts/values.yaml": f"api_key: {LIVE}\n"})
    monkeypatch.chdir(tmp_path)
    assert not on_commit.audit_secret_shielding()


def test_audit_allows_a_stock_manifest(tmp_path, monkeypatch):
    _repo_with_staged(tmp_path, {
        "deploy/ingress.yaml": "spec:\n  tls:\n    - secretName: myapp-tls-cert\n",
        "docker-compose.yml": "services:\n  db:\n    secrets: [db_password]\n",
    })
    monkeypatch.chdir(tmp_path)
    assert on_commit.audit_secret_shielding()


def test_audit_skips_test_artifacts(tmp_path, monkeypatch):
    _repo_with_staged(tmp_path, {"tests/fixtures.yaml": f"api_key: {LIVE}\n"})
    monkeypatch.chdir(tmp_path)
    assert on_commit.audit_secret_shielding()


def test_audit_blocks_a_forbidden_extension(tmp_path, monkeypatch):
    _repo_with_staged(tmp_path, {"deploy/server.pem": "not a real key\n"})
    monkeypatch.chdir(tmp_path)
    assert not on_commit.audit_secret_shielding()


def test_a_path_exemption_does_not_reach_a_bare_credential():
    """The path test must not become the next over-wide exemption.

    A credential is not a path, and a value-side test that let one through
    would repeat the `://` mistake in the other direction.
    """
    line = "  GOOGLE_APPLICATION_CREDENTIALS: 9f2a4c8e1b7d3a5690b4e2c1f8a7d6e3\n"
    found = on_commit.find_hardcoded_secret(line, Path("docker-compose.yml"))
    assert found == "GOOGLE_APPLICATION_CREDENTIALS"


# --- C3.2: the suppression affordance ---------------------------------------
#
# Value shape cannot separate a pointer from a credential — three rules over
# three gate rounds each narrowed the last and each was wrong in a new
# direction. A gate with no way to comply is a gate that gets disabled, so the
# residual shapes get a declared waiver instead of a fourth narrowing.

@pytest.mark.parametrize("filename,line", [
    # Confirmed stock: `gcloud auth application-default login` writes the
    # second of these, and mounting ~/.config/gcloud is documented practice.
    ("docker-compose.yml",
     "      GOOGLE_APPLICATION_CREDENTIALS: ./secrets/gcp-sa.json\n"),
    ("docker-compose.yml",
     ("      GOOGLE_APPLICATION_CREDENTIALS: ~/.config/gcloud/"
      "application_default_credentials.json\n")),
    ("docker-compose.yml",
     "      GOOGLE_APPLICATION_CREDENTIALS: ../shared/sa-key.json\n"),
    ("docker-compose.yml",
     "      GOOGLE_APPLICATION_CREDENTIALS: /sa-key.json\n"),
])
def test_relative_and_single_segment_pointers_are_clean(filename, line):
    assert on_commit.find_hardcoded_secret(line, Path(filename)) is None


@pytest.mark.parametrize("line", [
    "  azure_credentials: /etc/azure-creds  # secret-scan: allow no extension, mounted dir\n",
    "  vault_secret: /secret/data/prod/  # secret-scan: allow trailing slash, KV mount\n",
    "  private_key: /var/my+app/tls.key  # secret-scan: allow plus sign in vendor path\n",
])
def test_a_declared_waiver_suppresses_the_finding(line):
    assert on_commit.find_hardcoded_secret(line, Path("values.yaml")) is None


@pytest.mark.parametrize("line", [
    # No reason given: the marker is an audit trail, not an off switch.
    "  api_key: 9f2a4c8e1b7d3a5690b4e2c1f8a7d6e3  # secret-scan: allow\n",
    "  api_key: 9f2a4c8e1b7d3a5690b4e2c1f8a7d6e3  # secret-scan:allow   \n",
    # A waiver on a different line does not reach this one.
    ("  other: x  # secret-scan: allow unrelated\n"
     "  api_key: 9f2a4c8e1b7d3a5690b4e2c1f8a7d6e3\n"),
])
def test_a_waiver_without_a_reason_or_on_another_line_does_not_suppress(line):
    assert on_commit.find_hardcoded_secret(line, Path("values.yaml")) is not None


def test_a_waiver_is_announced_at_commit_time(tmp_path, monkeypatch, capsys):
    """A silent bypass is how RA-09 gets defeated by its own control."""
    _repo_with_staged(tmp_path, {
        "values.yaml":
            "  azure_credentials: /etc/azure-creds"
            "  # secret-scan: allow no extension, mounted dir\n",
    })
    monkeypatch.chdir(tmp_path)
    assert on_commit.audit_secret_shielding()
    assert "Secret scan waived" in capsys.readouterr().out


def test_a_pem_body_is_never_treated_as_a_path():
    """The path test can only cost detection on the PEM form."""
    content = (
        "-----BEGIN RSA PRIVATE KEY-----\n"
        "/fgwTBxuAVPH1A17UzI/Fk3sXUsYwMHj/PNvuXKIJLzsPnGa4Y5sewHI9btQi1Ea\n"
    )
    assert on_commit.find_hardcoded_secret(content, Path("id_rsa")) == "PRIVATE KEY"


def test_a_line_that_only_documents_the_marker_waives_nothing():
    """Announcing ALLOW_MARKER matches rather than actual suppressions made
    the gate report a waiver for any line mentioning the marker — including
    the IMPLEMENTATION_PLAN.md row documenting it. A control asserting an
    outcome it cannot support is this sprint's defect class."""
    line = "| `# secret-scan: allow <reason>` | the marker | documented here |\n"
    on_commit.announce_waivers(line, Path("PLAN.md"), "PLAN.md")


def test_the_waiver_announcement_names_the_finding_it_suppressed(capsys):
    line = "api_key: 9f2a4c8e1b7d3a5690b4e2c1f8a7d6e3  # secret-scan: allow rotated by CI\n"
    on_commit.announce_waivers(line, Path("values.yaml"), "values.yaml")
    out = capsys.readouterr().out
    assert "'api_key'" in out and "line 1" in out


def test_the_block_message_carries_the_remedy(tmp_path, monkeypatch, capsys):
    """A gate whose only visible option is to disable it gets disabled.

    The affordance existed one round before this message did, and the Tester
    gate's standing objection was that a host could not find it.
    """
    _repo_with_staged(tmp_path, {
        "values.yaml": "azure_credentials: /etc/azure-creds\n",
    })
    monkeypatch.chdir(tmp_path)
    assert not on_commit.audit_secret_shielding()
    assert "secret-scan: allow" in capsys.readouterr().out


# --- F-023-S4: dotenv by name, and unquoted NAME=value everywhere -----------
#
# Two independent mechanisms, and a file need only beat one. The suffix
# `.env` never matches Path(".env").suffix (that is ''), and no selected
# form covers unquoted NAME=value. Reproduction uses LIVE, not a
# documented placeholder (AWS …EXAMPLEKEY is correctly dropped) and not
# a PEM or query-string secret (those ARE caught in a .env).


@pytest.mark.parametrize("filename,forbidden", [
    (".env", True),
    (".env.local", True),
    (".env.production", True),
    (".env.example", False),
    ("prod.env", True),
    ("deploy/server.pem", True),
    ("secrets.json", True),
    ("credentials.json", True),
    ("settings.py", False),
])
def test_forbidden_secret_files_match_by_name_and_suffix(filename, forbidden):
    """Mechanism 1 is a name test; `.env.example` stays a scannable template."""
    assert on_commit.is_forbidden_secret_file(Path(filename)) is forbidden


@pytest.mark.parametrize("filename", [
    "server.PEM",
    "x.KEY",
    "Secrets.json",
    "CREDENTIALS.JSON",
    "prod.ENV",
    ".ENV",
    "deploy/.Env.Production",
    "\u017fecrets.json",
])
def test_forbidden_secret_files_match_without_case(filename):
    """`KI-063-4`: another spelling of a forbidden name is the same secret."""
    assert on_commit.is_forbidden_secret_file(Path(filename))


@pytest.mark.parametrize("filename,forbidden", [
    ("server.pem", True),
    (".ENV.EXAMPLE", False),
    (".env.Example", False),
    ("Server.PEM.Example", False),
    (".ENV.EXAMPLE.KEY", True),
    ("Secrets.json.py", False),
    ("MySecrets.JSON", False),
    ("Monkey.PY", False),
    ("environment.ENVRC", False),
])
def test_case_folding_keeps_the_other_verdicts(filename, forbidden):
    """The control, the template exceptions and look-alike ordinary names."""
    assert on_commit.is_forbidden_secret_file(Path(filename)) is forbidden


def test_audit_blocks_an_upper_case_key_file(tmp_path, monkeypatch, capsys):
    """The staged-file gate refuses the name, not only the helper."""
    _repo_with_staged(tmp_path, {"server.PEM": "not a real key\n"})
    monkeypatch.chdir(tmp_path)
    assert not on_commit.audit_secret_shielding()
    assert "Forbidden file staged: server.PEM" in capsys.readouterr().out


@pytest.mark.parametrize("filename", [".env", ".env.local", ".env.production"])
def test_audit_blocks_a_dotenv_file_by_name(tmp_path, monkeypatch, filename):
    """Path('.env').suffix is '' — the suffix branch never sees these names."""
    _repo_with_staged(tmp_path, {filename: f"API_KEY={LIVE}\n"})
    monkeypatch.chdir(tmp_path)
    assert not on_commit.audit_secret_shielding()


def test_audit_still_blocks_prod_env_by_suffix(tmp_path, monkeypatch):
    """prod.env is the filename the suffix test already caught; keep it."""
    _repo_with_staged(tmp_path, {"prod.env": f"API_KEY={LIVE}\n"})
    monkeypatch.chdir(tmp_path)
    assert not on_commit.audit_secret_shielding()


def test_audit_does_not_forbid_the_env_example_template(tmp_path, monkeypatch):
    """`.env.example` is the sanctioned RA-09 template, not a dotenv file."""
    _repo_with_staged(tmp_path, {".env.example": "API_KEY=your-api-key-here\n"})
    monkeypatch.chdir(tmp_path)
    assert on_commit.audit_secret_shielding()


@pytest.mark.parametrize("filename,content,expected_name", [
    (".env",        f"API_KEY={LIVE}\n",       "API_KEY"),
    (".env",        f"DB_PASSWORD={LIVE}\n",   "DB_PASSWORD"),
    ("settings.py", f"API_KEY={LIVE}\n",       "API_KEY"),
    ("app.yml",     f"API_KEY={LIVE}\n",       "API_KEY"),
    ("Dockerfile",  f"API_KEY={LIVE}\n",       "API_KEY"),
])
def test_unquoted_name_value_is_detected_in_every_file_type(
        filename, content, expected_name):
    found = on_commit.find_hardcoded_secret(content, Path(filename))
    assert found == expected_name


@pytest.mark.parametrize("filename,content", [
    ("settings.py", 'EMAIL_HOST_PASSWORD = config["EMAIL_HOST_PASSWORD"]\n'),
    ("settings.py", 'API_KEY = os.environ.get("API_KEY")\n'),
    (".env",        "API_KEY=changeme\n"),
    (".env",        "API_KEY=${OPENAI_API_KEY}\n"),
    (".env",        "API_KEY=your-api-key-here\n"),
    (".env",        "API_KEY=abc\n"),
])
def test_unquoted_form_does_not_flag_lookups_or_placeholders(filename, content):
    assert on_commit.find_hardcoded_secret(content, Path(filename)) is None


def test_quoted_dotenv_assignment_is_still_caught():
    assert on_commit.find_hardcoded_secret(
        f'API_KEY="{LIVE}"\n', Path(".env")) == "API_KEY"


# --- D7 / ADR-0007: task_scope.md precondition on sprint commits ------------
#
# Sprint 051 ran all five of its phases in-session and produced task_scope.md
# only at Closeout — this guard is the enforcement this reminder-only rule
# lacked. `_current_branch` is mocked directly rather than built through a
# real git checkout: the guard's own git call is one line and the fixture
# under test is the file-scope logic around it.

@pytest.fixture
def sprint_repo(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    return tmp_path


def _on_branch(monkeypatch, branch):
    monkeypatch.setattr(on_commit, "_current_branch", lambda: branch)


def test_refuses_outside_path_while_scope_absent(sprint_repo, monkeypatch):
    _on_branch(monkeypatch, "ai-sprint/052")
    reason = on_commit.audit_task_scope_precondition(
        "feat(hooks): add guard #052", ["scripts/on_commit.py"])
    assert reason is not None
    assert "task_scope.md" in reason


def test_passes_when_scope_exists_on_disk(sprint_repo, monkeypatch):
    _on_branch(monkeypatch, "ai-sprint/052")
    scope_dir = sprint_repo / "docs" / "sprints" / "052-core-pipeline"
    scope_dir.mkdir(parents=True)
    (scope_dir / "task_scope.md").write_text("# scope\n")
    reason = on_commit.audit_task_scope_precondition(
        "feat(hooks): add guard #052", ["scripts/on_commit.py"])
    assert reason is None


def test_passes_when_every_staged_path_is_inside_the_sprint_dir(
        sprint_repo, monkeypatch):
    _on_branch(monkeypatch, "ai-sprint/052")
    staged = [
        "docs/sprints/052-core-pipeline/IMPLEMENTATION_PLAN.md",
        "docs/sprints/052-core-pipeline/SPRINT_LOG.md",
    ]
    reason = on_commit.audit_task_scope_precondition(
        "docs(sprint): draft plan #052", staged)
    assert reason is None


def test_passes_on_a_non_sprint_branch(sprint_repo, monkeypatch):
    _on_branch(monkeypatch, "main")
    reason = on_commit.audit_task_scope_precondition(
        "feat(hooks): add guard #052", ["scripts/on_commit.py"])
    assert reason is None


def test_passes_on_a_hotfix_branch(sprint_repo, monkeypatch):
    _on_branch(monkeypatch, "hotfix/H003")
    reason = on_commit.audit_task_scope_precondition(
        "fix(hooks): patch #H003", ["scripts/on_commit.py"])
    assert reason is None


def test_passes_when_commit_id_differs_from_branch_id(sprint_repo, monkeypatch):
    _on_branch(monkeypatch, "ai-sprint/052")
    reason = on_commit.audit_task_scope_precondition(
        "feat(hooks): add guard #051", ["scripts/on_commit.py"])
    assert reason is None


def test_staged_but_uncommitted_scope_counts_as_present(sprint_repo, monkeypatch):
    _on_branch(monkeypatch, "ai-sprint/052")
    staged = [
        "scripts/on_commit.py",
        "docs/sprints/052-core-pipeline/task_scope.md",
    ]
    reason = on_commit.audit_task_scope_precondition(
        "feat(hooks): add guard #052", staged)
    assert reason is None


def test_zero_padding_is_reconciled_between_branch_and_directory(
        sprint_repo, monkeypatch):
    """`ai-sprint/052` vs a directory literally named `052-core-pipeline`,
    matched by numeric value rather than string equality."""
    _on_branch(monkeypatch, "ai-sprint/052")
    scope_dir = sprint_repo / "docs" / "sprints" / "052-core-pipeline"
    scope_dir.mkdir(parents=True)
    (scope_dir / "task_scope.md").write_text("# scope\n")
    reason = on_commit.audit_task_scope_precondition(
        "feat(hooks): add guard #052", ["hooks/on_commit.py"])
    assert reason is None


# --- D2 commit half: the `Repro:` trailer on a `fix(` commit (Sprint 054 A02) ---

FIX_SUBJECT = "fix(hooks): reject empty input #054"
FIX_STAGED = ["hooks/on_commit.py", "tests/test_on_commit.py"]


def _fix_message(*trailers: str) -> str:
    return "\n\n".join([FIX_SUBJECT, *trailers]) if trailers else FIX_SUBJECT


def test_fix_with_source_and_test_but_no_trailer_is_refused():
    reason = on_commit.audit_regression_test(_fix_message(), FIX_STAGED)
    assert reason is not None
    assert "Repro: <test id>" in reason
    assert "Repro: manual" in reason
    assert "check_fix_reproduces.py --range" in reason


@pytest.mark.parametrize("trailer", [
    "Repro: tests/test_on_commit.py::test_x — fails at 948e91e",
    "Repro: tests/test_on_commit.py -- fails at 46d07cf0a1b2c3d4e5f60718293a4b5c6d7e8f90",
    "Repro: tests/test_on_commit.py — fails at abc1234",
    "Repro: manual — SPRINT_LOG section 3",
    "Repro: manual -- SPRINT_LOG section 3",
])
def test_fix_with_a_well_formed_trailer_passes(trailer):
    assert on_commit.audit_regression_test(_fix_message(trailer), FIX_STAGED) is None


@pytest.mark.parametrize("trailer", [
    "Repro: something",
    "Repro: manual",
    "Repro: manual — ",
    "Repro: tests/test_on_commit.py — fails at xyz",
    "Repro: tests/test_on_commit.py — fails at abc12",
    "Repro: tests/test_other.py — fails at 948e91e",
])
def test_fix_with_a_malformed_or_unstaged_trailer_is_refused(trailer):
    assert on_commit.audit_regression_test(_fix_message(trailer), FIX_STAGED)


def test_feat_without_a_trailer_is_unaffected():
    assert on_commit.audit_regression_test(
        "feat(hooks): add guard #054", FIX_STAGED) is None


def test_fix_staging_only_docs_is_unaffected():
    assert on_commit.audit_regression_test(
        FIX_SUBJECT, ["docs/guide.md", "workflows/x.md"]) is None


# --- Sprint 057 W16: B-2 manual repro without a staged test, B-6 test path forms ---

def test_fix_with_manual_repro_and_no_staged_test_passes():
    message = _fix_message("Repro: manual — SPRINT_LOG.md §X")
    assert on_commit.audit_regression_test(message, ["hooks/on_commit.py"]) is None


@pytest.mark.parametrize("path", [
    "src/a.spec.ts",
    "web/src/a.spec.jsx",
    "app/tests.py",
    "tests.py",
])
def test_test_path_matches_spec_files_and_django_tests_module(path):
    assert on_commit.is_test_path(path)


@pytest.mark.parametrize("path", [
    "inspect.py",
    "app/contests.py",
    "docs/specs.md",
    "src/spec.ts",
    "app/tests.pyc",
])
def test_test_path_does_not_match_non_test_files(path):
    assert not on_commit.is_test_path(path)


# --- Gate 1 round 1 QA1-3/QA1-2: one source definition with the replayer ---

def test_fix_staging_only_json_without_trailer_is_refused():
    """The replayer counts `.json` as source; the hook must refuse what it would."""
    reason = on_commit.audit_regression_test(FIX_SUBJECT, ["claude/settings.hooks.json"])
    assert reason is not None
    assert "Repro: manual" in reason


def test_fix_staging_only_a_test_is_unaffected():
    """A test file is not source for the replayer; the hook agrees."""
    assert on_commit.audit_regression_test(FIX_SUBJECT, ["tests/test_on_commit.py"]) is None


def test_missing_test_refusal_does_not_prescribe_relabelling():
    reason = on_commit.audit_regression_test(FIX_SUBJECT, ["hooks/on_commit.py"])
    assert reason is not None
    assert "Repro: manual" in reason
    assert "commit as `refactor(`" not in reason



# --- Gate 1 round 2 QA2-4(b): every fix subject form, the shared FIX_SUBJECT_RE ---

@pytest.mark.parametrize("subject", [
    "fix: reject empty input #058",
    "fix!: reject empty input #058",
    "fix(hooks)!: reject empty input #058",
])
def test_every_fix_subject_form_staging_source_needs_a_trailer(subject):
    reason = on_commit.audit_regression_test(subject, FIX_STAGED)
    assert reason is not None
    assert "Repro: <test id>" in reason


@pytest.mark.parametrize("subject", [
    "FIX: reject empty input #059",
    "FIX(hooks): reject empty input #059",
    "Fix(hooks): reject empty input #059",
    "fIx!: reject empty input #059",
])
def test_uppercase_fix_subject_is_treated_as_a_fix_commit(subject):
    """KI-058-5 d: any case of `fix` takes the same Repro: path as `fix(`."""
    reason = on_commit.audit_regression_test(subject, FIX_STAGED)
    assert reason is not None
    assert "Repro: <test id>" in reason
    assert on_commit.audit_regression_test(
        subject + "\n\nRepro: manual \u2014 SPRINT_LOG section 3", ["hooks/on_commit.py"]
    ) is None


@pytest.mark.parametrize("subject", [
    "fixup! reject empty input #058",
    "fixes: reject empty input #058",
    "feat: fix empty input #058",
])
def test_non_fix_subjects_are_unaffected(subject):
    assert on_commit.audit_regression_test(subject, FIX_STAGED) is None


# --- warn_remediation_chain (A-1 warning, B-06) ---------------------------


def _chain_env(tmp_path, monkeypatch, *, base="abc1234", result=None, exc=None):
    """Point the hook at a tmp anchor and stub the chain subprocess."""
    (tmp_path / "docs").mkdir()
    state = {"last_close_commit": base} if base else {}
    (tmp_path / "docs" / "active_state.json").write_text(json.dumps(state))
    monkeypatch.chdir(tmp_path)
    calls = []

    def fake_run(cmd, **kwargs):
        calls.append(cmd)
        if exc:
            raise exc
        return result

    monkeypatch.setattr(on_commit.subprocess, "run", fake_run)
    # The stub answers every process, so the isolation, which runs git, is off.
    monkeypatch.setattr(on_commit, "isolated_git", lambda: contextlib.nullcontext({}))
    return calls


def _proc(code, out="", err=""):
    return subprocess.CompletedProcess([], code, out, err)


def test_fix_commit_calls_chain_script_with_range(tmp_path, monkeypatch, capsys):
    calls = _chain_env(tmp_path, monkeypatch, result=_proc(0, "1 chain"))
    on_commit.warn_remediation_chain("fix(x): y #058")
    assert len(calls) == 1
    assert calls[0][-2:] == ["--range", "abc1234..HEAD"]
    assert "1 chain" in capsys.readouterr().err


def test_breaking_fix_commit_calls_chain_script(tmp_path, monkeypatch):
    calls = _chain_env(tmp_path, monkeypatch, result=_proc(0, "1 chain"))
    on_commit.warn_remediation_chain("fix!: y #058")
    assert len(calls) == 1


def test_scoped_breaking_fix_commit_calls_chain_script(tmp_path, monkeypatch):
    calls = _chain_env(tmp_path, monkeypatch, result=_proc(0, "1 chain"))
    on_commit.warn_remediation_chain("fix(x)!: y #058")
    assert len(calls) == 1


def test_feat_commit_does_not_call_chain_script(tmp_path, monkeypatch):
    calls = _chain_env(tmp_path, monkeypatch, result=_proc(0))
    on_commit.warn_remediation_chain("feat(x): y #058")
    assert calls == []


def test_chain_script_failure_warns_and_continues(tmp_path, monkeypatch, capsys):
    _chain_env(tmp_path, monkeypatch, exc=OSError("boom"))
    on_commit.warn_remediation_chain("fix: y #058")
    assert "skipped" in capsys.readouterr().err


def test_missing_base_warns_and_skips(tmp_path, monkeypatch, capsys):
    calls = _chain_env(tmp_path, monkeypatch, base=None, result=_proc(0))
    on_commit.warn_remediation_chain("fix: y #058")
    assert calls == []
    assert "skipped" in capsys.readouterr().err


def test_chain_exit_2_is_only_a_warning(tmp_path, monkeypatch, capsys):
    _chain_env(tmp_path, monkeypatch, result=_proc(2, "2 chains"))
    on_commit.warn_remediation_chain("fix(x): y #058")  # must not raise SystemExit
    assert "2 chains" in capsys.readouterr().err


@pytest.mark.parametrize("base", [
    "--output=planted", "-n1234567", "--all", "HEAD", "main", "abc123",
    "abc1234\n", "abc1234 ", "abc1234..main", "ABC1234", "a" * 65,
])
def test_a_base_that_is_no_commit_id_is_not_passed_on_or_shown(
    tmp_path, monkeypatch, capsys, caplog, base
):
    """QG10-1 (R8-1): the anchor value never reaches the chain script."""
    calls = _chain_env(tmp_path, monkeypatch, base=base, result=_proc(0))
    on_commit.warn_remediation_chain("fix(x): y #058")
    err = capsys.readouterr().err
    assert calls == []
    assert "remediation chain check skipped" in err
    assert base not in err + caplog.text


@pytest.mark.parametrize("base", ["0123abc", "0123456789abcdef" * 2 + "01234567", "f" * 64])
def test_a_commit_id_of_either_hash_is_passed_on(tmp_path, monkeypatch, base):
    calls = _chain_env(tmp_path, monkeypatch, base=base, result=_proc(0))
    on_commit.warn_remediation_chain("fix(x): y #058")
    assert [c[-1] for c in calls] == [f"{base}..HEAD"]


def test_an_anchor_naming_an_output_option_leaves_the_file_alone(tmp_path, monkeypatch):
    """QG10-1 (R8-1): real git, with a file the option form would empty.

    The space matters: argparse takes a dashed value only when it holds one.
    """
    repo = tmp_path / "repo"
    (repo / "docs").mkdir(parents=True)
    outside = tmp_path / "out side"
    outside.mkdir()
    victim = outside / "x..HEAD"
    victim.write_text("PRECIOUS")
    (repo / "docs" / "active_state.json").write_text(
        json.dumps({"last_close_commit": f"--output={outside}/x"}))
    subprocess.run(["git", "init", "-q"], cwd=repo, check=True)
    monkeypatch.chdir(repo)

    on_commit.warn_remediation_chain("fix(x): y #058")

    assert victim.read_text() == "PRECIOUS"


def test_guards_invoke_the_warning_for_a_fix_message(monkeypatch):
    seen = []
    monkeypatch.setattr(on_commit, "warn_remediation_chain", seen.append)
    monkeypatch.setattr(on_commit, "get_staged_files", list)
    monkeypatch.setattr(on_commit, "MESSAGE_AUDITS", ())
    on_commit._run_commit_message_guards('git commit -m "fix(x): y #058"')
    assert seen == ["fix(x): y #058"]


# --- What the hook cannot read, it refuses (KI-062-12, KI-062-13) -----------


def _drop_staged_blob(repo: Path, name: str) -> None:
    """Deletes the loose object behind one index entry, so git cannot read it."""
    sha = subprocess.run(
        ["git", "rev-parse", f":{name}"], cwd=repo,
        capture_output=True, text=True, check=True,
    ).stdout.strip()
    (repo / ".git" / "objects" / sha[:2] / sha[2:]).unlink()


def _pre_commit(repo: Path, payload: str = "") -> subprocess.CompletedProcess[str]:
    """Runs `on_commit.py` as a process in `repo`; no payload is the native hook."""
    return _run_hook(repo, ["on_commit.py"], payload, {})


def test_a_staged_blob_git_cannot_read_is_refused(tmp_path, monkeypatch):
    repo = _committed_skill(tmp_path, monkeypatch)
    (repo / "config.py").write_text("x = 1\n")
    _git(repo, "add", "config.py")
    _drop_staged_blob(repo, "config.py")
    result = _pre_commit(repo)
    assert result.returncode == 2, result.stdout + result.stderr
    assert "config.py" in result.stderr


def test_a_failing_index_entry_query_is_refused(tmp_path, monkeypatch):
    repo = _committed_skill(tmp_path, monkeypatch)
    (repo / "config.py").write_text("x = 1\n")
    _git(repo, "add", "config.py")
    _drop_staged_blob(repo, "config.py")
    real_run = subprocess.run
    reached = []

    def _run(args, **kwargs):
        if "ls-files" in args:
            reached.append(args)
            raise subprocess.CalledProcessError(128, args)
        return real_run(args, **kwargs)

    monkeypatch.setattr(on_commit.subprocess, "run", _run)
    with pytest.raises(SystemExit) as refusal:
        on_commit.audit_secret_shielding()
    assert refusal.value.code == 2
    assert reached


@pytest.mark.parametrize(
    "prefix",
    [
        pytest.param(b"# caf\xe9\n", id="latin_1"),
        pytest.param(b"\x00\xff\xfe\n", id="binary_bytes"),
    ],
)
def test_a_secret_in_a_file_that_is_not_utf_8_is_refused(tmp_path, monkeypatch, prefix):
    repo = _committed_skill(tmp_path, monkeypatch)
    (repo / "settings.py").write_bytes(prefix + f"SECRET_KEY = '{LIVE}'\n".encode())
    _git(repo, "add", "settings.py")
    result = _pre_commit(repo)
    assert result.returncode == 2, result.stdout + result.stderr
    assert "Hardcoded secret" in result.stdout


def test_a_secret_on_a_crlf_line_is_still_refused(tmp_path, monkeypatch):
    repo = _committed_skill(tmp_path, monkeypatch)
    (repo / "app.cfg").write_bytes(f"API_KEY={LIVE}\r\nx=1\r\n".encode())
    _git(repo, "add", "app.cfg")
    assert not on_commit.audit_secret_shielding()


def test_a_staged_deletion_is_admitted(tmp_path, monkeypatch):
    repo = _committed_skill(tmp_path, monkeypatch)
    _git(repo, "rm", "-q", "skills/old/notes.md")
    result = _pre_commit(repo)
    assert result.returncode == 0, result.stdout + result.stderr


def test_a_staged_gitlink_is_admitted(tmp_path, monkeypatch):
    repo = _committed_skill(tmp_path, monkeypatch)
    _git(repo, "update-index", "--add", "--cacheinfo", f"160000,{'1' * 40},vendor/sub")
    result = _pre_commit(repo)
    assert result.returncode == 0, result.stdout + result.stderr


def test_an_unmerged_path_is_admitted(tmp_path, monkeypatch):
    repo = _committed_skill(tmp_path, monkeypatch)
    _git(repo, "checkout", "-q", "-b", "other")
    (repo / "skills/old/notes.md").write_text("theirs\n")
    _git(repo, "commit", "-q", "-a", "-m", "theirs")
    _git(repo, "checkout", "-q", "-")
    (repo / "skills/old/notes.md").write_text("ours\n")
    _git(repo, "commit", "-q", "-a", "-m", "ours")
    merge = subprocess.run(["git", "merge", "other"], cwd=repo,
                           capture_output=True, check=False)
    assert merge.returncode == 1
    result = _pre_commit(repo)
    assert result.returncode == 0, result.stdout + result.stderr


def test_a_failing_dependency_diff_is_refused(tmp_path, monkeypatch):
    repo = _committed_skill(tmp_path, monkeypatch)
    (repo / "requirements.txt").write_text("requests==2.0\n")
    _git(repo, "add", "requirements.txt")
    _drop_staged_blob(repo, "requirements.txt")
    # An unchanged file on disk would let git rebuild the diff without the blob.
    (repo / "requirements.txt").write_text("changed on disk\n")
    message = tmp_path / "MSG"
    message.write_text("feat(x): y #062\n")
    result = _run_hook(repo, ["on_commit_msg.py", str(message)], "", {})
    assert result.returncode == 2, result.stdout + result.stderr
    assert "Cannot diff the staged manifests" in result.stderr


@pytest.mark.parametrize(
    "settings",
    [
        pytest.param([("color.ui", "always")], id="color_always"),
        pytest.param([("diff.external", "true")], id="external_diff"),
        pytest.param([("diff.blank.textconv", "true")], id="textconv"),
    ],
)
def test_git_diff_settings_do_not_hide_a_new_dependency(tmp_path, monkeypatch, settings):
    repo = _committed_skill(tmp_path, monkeypatch)
    (repo / ".git" / "info" / "attributes").write_text("*.txt diff=blank\n")
    for key, value in settings:
        _git(repo, "config", key, value)
    (repo / "requirements.txt").write_text("requests==2.0\n")
    _git(repo, "add", "requirements.txt")
    assert on_commit.newly_added_dependencies(["requirements.txt"]) == {"requests"}


def test_a_manifest_that_is_not_utf_8_is_still_read(tmp_path, monkeypatch):
    repo = _committed_skill(tmp_path, monkeypatch)
    (repo / "requirements.txt").write_bytes(b"# caf\xe9\nrequests==2.0\n")
    _git(repo, "add", "requirements.txt")
    assert on_commit.newly_added_dependencies(["requirements.txt"]) == {"requests"}


# --- A crash refuses, a failing mirror does not (RA-11) ---------------------


@pytest.mark.parametrize(
    "payload",
    [
        pytest.param("[]", id="payload_is_a_list"),
        pytest.param('{"tool_input": null}', id="tool_input_is_null"),
    ],
)
def test_a_crash_in_the_hook_process_exits_2(tmp_path, monkeypatch, payload):
    repo = _committed_skill(tmp_path, monkeypatch)
    result = _pre_commit(repo, payload)
    assert result.returncode == 2, result.stdout + result.stderr
    assert "Unexpected error" in result.stderr


def test_an_unforeseen_exception_type_in_main_exits_2(monkeypatch):
    class Unforeseen(Exception):
        """A type the hook cannot have enumerated."""

    def _raise() -> str:
        raise Unforeseen("boom")

    monkeypatch.setattr(on_commit, "read_hook_command", _raise)
    code = None
    try:
        on_commit.main()
    except SystemExit as exc:
        code = exc.code
    except Unforeseen:
        code = 1  # What the interpreter would exit with, uncaught.
    assert code == 2


@pytest.mark.parametrize(("anchor", "blocker", "logged"), [
    # The mirror refuses the destination and says so itself.
    ("{}", True, "mirror skipped"),
    # JSON too deep to parse raises out of the mirror; the hook logs it.
    ("[" * 200_000, False, "state mirror failed"),
])
def test_a_failing_state_mirror_does_not_block(
        anchor, blocker, logged, tmp_path, monkeypatch):
    repo = _committed_skill(tmp_path, monkeypatch)
    (repo / "docs").mkdir()
    (repo / "docs" / "active_state.json").write_text(anchor)
    if blocker:
        (repo / ".agent_state").write_text("a file where the mirror wants a directory\n")
    result = _pre_commit(repo)
    assert result.returncode == 0, result.stdout + result.stderr
    assert logged in result.stderr


# --- git behind global options, and every refspec to main (KI-062-15) -------


def _staged_violation(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Builds a repository whose index the commit gates must refuse."""
    repo = _committed_skill(tmp_path, monkeypatch)
    (repo / "server.pem").write_text("not a real key\n")
    _git(repo, "add", "-f", "server.pem")
    return repo


@pytest.mark.parametrize("command", [
    "git -c k=v commit",
    "git --no-pager commit --amend --no-edit",
    'git -c user.name="A B" commit -m "feat(x): y #062"',
    "git -c 'user.name=A B' -p commit",
    "git -c a=b -c c=d --no-optional-locks commit",
    "cd x && git -c k=v commit",
    "true; git --no-pager commit",
    "ls | git -P commit -F -",
    "ls\ngit -c k=v \\\n  commit",
    'bash -c "git -c k=v commit"',
    'git -c k=v commit -m "unbalanced',
    "git commit",
    "cd x && git commit",
    "git add a&&git commit",
])
def test_a_recognised_commit_reaches_the_gates(tmp_path, monkeypatch, command):
    repo = _staged_violation(tmp_path, monkeypatch)
    result = _pre_commit(repo, _payload(command))
    assert result.returncode == 2, result.stdout + result.stderr
    assert "Forbidden file staged" in result.stdout


@pytest.mark.parametrize("command", [
    "git -C ../other commit",
    "git --git-dir=../other/meta commit",
    "git --git-dir ../other/meta commit",
    "git --work-tree=../other commit",
    "git -c k=v -C ../other commit",
    "git -c k=v status",
    "git -c k=v commit-graph write",
    "git --no-pager log --grep commit",
])
def test_a_command_that_is_no_commit_here_passes(tmp_path, monkeypatch, command):
    repo = _staged_violation(tmp_path, monkeypatch)
    result = _pre_commit(repo, _payload(command))
    assert result.returncode == 0, result.stdout + result.stderr


@pytest.mark.parametrize("command", [
    "git --no-pager push origin main",
    "git -c k=v push origin main",
    'git -c user.name="A B" push origin main',
    "git -C ../other push origin main",
    "git --git-dir=../other/.git push origin main",
    "git --git-dir ../other/.git --work-tree ../other push origin main",
    "git push origin HEAD:main",
    "git push origin topic:main",
    "git push origin refs/heads/main",
    "git push origin HEAD:refs/heads/main",
    "git push origin +main",
    "git push origin HEAD:master",
    "git push -o x origin HEAD:main",
    "git push --push-option x origin HEAD:main",
    "git push --repo x origin HEAD:main",
    "git push --receive-pack x origin +main",
    "git push -o x origin main",
    "git push origin topic HEAD:main",
    "git push origin --delete main",
    'git push origin "HEAD:main"',
    "git push origin main;ls",
    "git push origin main&&ls",
    "git push origin HEAD:main 2>&1 | tail",
    "git push origin \\\n  HEAD:main",
    "cd x && git push origin HEAD:main",
    "echo 'it' # don't\ngit push origin HEAD:main",
    'git commit -m "$(cat <<\'EOF\'\nsay "x\nEOF\n)" && git push origin HEAD:main',
    'git -c k=v push origin main "unbalanced',
    'bash -c "git push origin main --tags"',
])
def test_every_push_to_a_protected_branch_exits_2(tmp_path, monkeypatch, command):
    repo = _committed_skill(tmp_path, monkeypatch)
    result = _pre_commit(repo, _payload(command))
    assert result.returncode == 2, result.stdout + result.stderr
    assert "Push to main/master is PROHIBITED" in result.stderr


@pytest.mark.parametrize("command", [
    "git push origin feature/main-menu",
    "git push origin main:other",
    "git push -u origin HEAD:main-backup",
    "git push origin refs/tags/main",
    "git push main topic",
    "git push -o ci.skip origin topic",
    "git -c k=v push origin topic && git log main",
    "git push origin topic # HEAD:main",
    'git log --grep "git push origin HEAD:main"',
    "echo 'git -c k=v push origin main'",
    'git log -m "never git -c k=v push origin +main here"',
    "cat <<'EOF'\ngit push origin HEAD:main\nsay \"x\" git -c k=v push origin +main\nEOF",
    'cat <<-EOF > note\n\t"\n\tgit push origin HEAD:main\n\tEOF',
])
def test_a_push_elsewhere_or_a_mention_passes(tmp_path, monkeypatch, command):
    repo = _committed_skill(tmp_path, monkeypatch)
    result = _pre_commit(repo, _payload(command))
    assert result.returncode == 0, result.stdout + result.stderr


def test_the_deploy_marker_unlocks_a_refspec_push(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(on_commit, "is_nucleus", lambda: True)
    (tmp_path / ".deploy_unlock").touch()

    assert not on_commit.is_blocked_push("git -c k=v push origin HEAD:main")


# --- What the gates cannot read as UTF-8 text (T1-1, T1-2) ------------------


def _stage_bytes(repo: Path, name: str, data: bytes) -> None:
    """Writes `data` to `name` in the throwaway repository and stages it."""
    target = repo / name
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data)
    _git(repo, "add", "-f", name)


def _commit_bytes(repo: Path, name: str, data: bytes) -> None:
    """Commits `data` as `name` in the throwaway repository."""
    _stage_bytes(repo, name, data)
    _git(repo, "commit", "-q", "-m", name)


@pytest.mark.parametrize(
    "data",
    [
        pytest.param(f"API_KEY = '{LIVE}'\n".encode("utf-8-sig"), id="utf_8_bom"),
        pytest.param(f"x = 1\n\ufeffAPI_KEY = '{LIVE}'\n".encode(), id="bom_mid_file"),
        pytest.param(f"API_KEY = '{LIVE}'\n".encode("utf-16"), id="utf_16_bom"),
        pytest.param(f"x = 1\nAPI_KEY = '{LIVE}'\n".encode("utf-16-le"), id="utf_16_le"),
        pytest.param(f"x = 1\nAPI_KEY = '{LIVE}'\n".encode("utf-16-be"), id="utf_16_be"),
    ],
)
def test_an_encoding_does_not_hide_a_secret(tmp_path, monkeypatch, data):
    repo = _committed_skill(tmp_path, monkeypatch)
    _stage_bytes(repo, "settings.py", data)
    assert not on_commit.audit_secret_shielding()


@pytest.mark.parametrize(
    "name,data,attributes",
    [
        pytest.param("requirements.txt", b"flask==1\n",
                     "requirements.txt -diff\n", id="no_diff_attribute"),
        pytest.param("package.json", b'{\n"flask": "1"\n}\n',
                     "package.json binary\n", id="binary_attribute"),
        pytest.param("requirements.txt", "flask==1\n".encode("utf-16"), "",
                     id="utf_16"),
        pytest.param("requirements.txt", "flask==1\n".encode("utf-8-sig"), "",
                     id="utf_8_bom"),
    ],
)
def test_a_manifest_git_or_an_encoding_hides_is_still_read(
    tmp_path, monkeypatch, name, data, attributes
):
    repo = _committed_skill(tmp_path, monkeypatch)
    (repo / ".git" / "info" / "attributes").write_text(attributes)
    _stage_bytes(repo, name, data)
    assert on_commit.newly_added_dependencies([name]) == {"flask"}


@pytest.mark.parametrize("name", ["requirements.txt", "requirements.yml"])
def test_a_manifest_that_cannot_be_decoded_is_refused(tmp_path, monkeypatch, name):
    repo = _committed_skill(tmp_path, monkeypatch)
    _stage_bytes(repo, name, "flask==1\n".encode("utf-16-le"))
    with pytest.raises(SystemExit) as refusal:
        on_commit.newly_added_dependencies([name])
    assert refusal.value.code == 2


def test_an_unreadable_base_manifest_can_be_replaced(tmp_path, monkeypatch):
    repo = _committed_skill(tmp_path, monkeypatch)
    _commit_bytes(repo, "requirements.txt", "flask==1\n".encode("utf-16-le"))
    _stage_bytes(repo, "requirements.txt", b"flask==1\n")
    assert on_commit.newly_added_dependencies(["requirements.txt"]) == {"flask"}


@pytest.mark.parametrize(
    "data",
    [
        pytest.param(b"flask==2\n# a note\nclick==1\n", id="bump_and_reorder"),
        pytest.param("click==1\nflask==2\n".encode("utf-16"), id="now_utf_16"),
        pytest.param(b"click==1\n", id="removal"),
    ],
)
def test_maintenance_of_a_manifest_adds_no_dependency(tmp_path, monkeypatch, data):
    repo = _committed_skill(tmp_path, monkeypatch)
    _commit_bytes(repo, "requirements.txt", b"click==1\nflask==1\n")
    _stage_bytes(repo, "requirements.txt", data)
    assert on_commit.newly_added_dependencies(["requirements.txt"]) == set()


@pytest.mark.parametrize("action", ["rename", "delete"])
def test_a_renamed_or_deleted_manifest_adds_no_dependency(
    tmp_path, monkeypatch, action
):
    repo = _committed_skill(tmp_path, monkeypatch)
    _commit_bytes(repo, "requirements.txt", b"click==1\nflask==1\n")
    if action == "rename":
        _git(repo, "mv", "requirements.txt", "requirements-web.txt")
    else:
        _git(repo, "rm", "-q", "requirements.txt")
    staged = on_commit.get_staged_files()
    assert on_commit.audit_dependency_justification("feat(x): y #062", staged) is None


def test_binary_files_under_a_requirements_path_are_admitted(tmp_path, monkeypatch):
    repo = _committed_skill(tmp_path, monkeypatch)
    _stage_bytes(repo, "docs/requirements/logo.png",
                 b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\nx=\x00\xff\xfe")
    staged = on_commit.get_staged_files()
    assert on_commit.audit_dependency_justification("feat(x): y #062", staged) is None
    assert on_commit.audit_secret_shielding()


# --- Two correct behaviours that had no test (T1-4) -------------------------


def test_a_push_naming_the_remote_in_an_option_is_refused(tmp_path, monkeypatch):
    repo = _committed_skill(tmp_path, monkeypatch)
    result = _pre_commit(repo, _payload("git push --repo origin HEAD:main"))
    assert result.returncode == 2, result.stdout + result.stderr
    assert "Push to main/master is PROHIBITED" in result.stderr


def test_a_glob_character_in_a_skill_name_reads_only_that_skill(tmp_path, monkeypatch):
    repo = _committed_skill(tmp_path, monkeypatch)
    for name in ("skills/o*/SKILL.md", "skills/other/SKILL.md"):
        _stage_bytes(repo, name, SKILL_BODY.encode())
    assert set(on_commit._index_modes("skills/o*")) == {"skills/o*/SKILL.md"}


# --- Manifest lines are judged by one name pattern (R3-1, QG5-1) -----------

PINNED = "flask==1 \\\n    --hash=sha256:aa \\\n    --hash=sha256:bb\n"


def _new_after(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, name: str, before: str, after: str
) -> set[str]:
    """Commits `before` as `name`, stages `after` and returns the new names."""
    repo = _committed_skill(tmp_path, monkeypatch)
    _commit_bytes(repo, name, before.encode())
    _stage_bytes(repo, name, after.encode())
    return on_commit.newly_added_dependencies([name])


@pytest.mark.parametrize(
    "after",
    [
        pytest.param("flask==2 \\\n    --hash=sha256:cc \\\n    --hash=sha256:dd "
                     "\\\n    --hash=sha256:ee\n", id="more_hashes"),
        pytest.param(PINNED + "-e .\n-e ./lib[dev]\n./wheels\n", id="local_paths"),
    ],
)
def test_new_hashes_and_local_paths_are_not_dependencies(tmp_path, monkeypatch, after):
    assert _new_after(tmp_path, monkeypatch, "requirements.txt", PINNED, after) == set()


@pytest.mark.parametrize(
    "before,after",
    [
        pytest.param("-e git+https://example.invalid/o/r.git@v1\n",
                     "-e git+https://example.invalid/o/r.git@v2\n", id="ref_bump"),
        pytest.param("git+ssh://git@example.invalid/o/r@v1\n",
                     "git+ssh://git@example.invalid/o/r@v2\n", id="ssh_ref_bump"),
    ],
)
def test_maintenance_of_a_requirement_adds_nothing(tmp_path, monkeypatch, before, after):
    assert _new_after(tmp_path, monkeypatch, "requirements.txt", before, after) == set()


def test_prose_under_a_requirements_path_adds_nothing(tmp_path, monkeypatch):
    assert _new_after(
        tmp_path, monkeypatch, "docs/requirements.md", "# title\n",
        "Overview\n========\nPython\n",
    ) == set()


@pytest.mark.parametrize("source", ["pyproject", "requirements"])
def test_a_move_between_formats_adds_no_dependency(tmp_path, monkeypatch, source):
    repo = _committed_skill(tmp_path, monkeypatch)
    declared = {
        "pyproject": ("pyproject.toml", b'"Flask_Login>=1",\n'),
        "requirements": ("requirements.txt", b"Flask_Login>=1\n"),
    }
    old_name, old_data = declared.pop(source)
    new_name, new_data = declared.popitem()[1]
    _commit_bytes(repo, old_name, old_data)
    _stage_bytes(repo, old_name, b"")
    _stage_bytes(repo, new_name, new_data)
    assert on_commit.newly_added_dependencies([old_name, new_name]) == set()


# --- diff.relative and a subdirectory hide nothing (KI-062-32) --------------


def _in_subdirectory(repo: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Turns `diff.relative` on and moves into a subdirectory."""
    _git(repo, "config", "diff.relative", "true")
    sub = repo / "sub"
    sub.mkdir()
    monkeypatch.chdir(sub)
    return sub


def test_diff_relative_does_not_hide_a_secret_or_a_manifest(tmp_path, monkeypatch):
    repo = _committed_skill(tmp_path, monkeypatch)
    _stage_bytes(repo, "settings.py", f"API_KEY = '{LIVE}'\n".encode())
    _stage_bytes(repo, "requirements.txt", b"flask==1\n")
    _in_subdirectory(repo, monkeypatch)
    staged = on_commit.get_staged_files()
    assert sorted(staged) == ["requirements.txt", "settings.py"]
    assert not on_commit.audit_secret_shielding()
    assert on_commit.newly_added_dependencies(["requirements.txt"]) == {"flask"}


def test_an_unreadable_blob_is_refused_from_a_subdirectory(tmp_path, monkeypatch):
    repo = _committed_skill(tmp_path, monkeypatch)
    _stage_bytes(repo, "settings.py", b"x = 1\n")
    _drop_staged_blob(repo, "settings.py")
    result = _pre_commit(_in_subdirectory(repo, monkeypatch))
    assert result.returncode == 2, result.stdout + result.stderr
    assert "Cannot read the staged content of settings.py" in result.stderr


def test_a_broken_skill_is_refused_from_a_subdirectory(tmp_path, monkeypatch, capsys):
    repo = _committed_skill(tmp_path, monkeypatch)
    _git(repo, "rm", "-q", "skills/old/SKILL.md")
    _in_subdirectory(repo, monkeypatch)
    assert not on_commit.audit_three_file_standard()
    assert "skills/old: Missing SKILL.md" in capsys.readouterr().out


# --- Behaviours of QG1-6 that no test pinned (R3-3) -------------------------


def test_an_unmerged_manifest_does_not_excuse_an_addition(tmp_path, monkeypatch):
    repo = _committed_skill(tmp_path, monkeypatch)
    _commit_bytes(repo, "requirements.txt", b"flask==1\n")
    _git(repo, "checkout", "-q", "-b", "other")
    _commit_bytes(repo, "requirements.txt", b"flask==2\n")
    _git(repo, "checkout", "-q", "-")
    _commit_bytes(repo, "requirements.txt", b"flask==3\n")
    subprocess.run(["git", "merge", "other"], cwd=repo, capture_output=True, check=False)
    _stage_bytes(repo, "requirements-dev.txt", b"flask==3\n")
    staged = on_commit.get_staged_files()
    assert on_commit.newly_added_dependencies(staged) == {"flask"}


def test_a_gitlink_at_a_manifest_path_is_admitted(tmp_path, monkeypatch):
    repo = _committed_skill(tmp_path, monkeypatch)
    _git(repo, "update-index", "--add", "--cacheinfo",
         f"160000,{'1' * 40},requirements")
    assert on_commit.newly_added_dependencies(["requirements"]) == set()


def test_an_upper_case_manifest_suffix_still_has_to_decode(tmp_path, monkeypatch):
    repo = _committed_skill(tmp_path, monkeypatch)
    _stage_bytes(repo, "requirements.TXT", "flask==1\n".encode("utf-16-le"))
    with pytest.raises(SystemExit) as refusal:
        on_commit.newly_added_dependencies(["requirements.TXT"])
    assert refusal.value.code == 2


def test_a_utf_32_little_endian_manifest_is_read(tmp_path, monkeypatch):
    repo = _committed_skill(tmp_path, monkeypatch)
    _stage_bytes(repo, "requirements.txt",
                 codecs.BOM_UTF32_LE + "flask==1\n".encode("utf-32-le"))
    assert on_commit.newly_added_dependencies(["requirements.txt"]) == {"flask"}


@pytest.mark.parametrize(
    "added",
    [
        pytest.param("-e common\n-e common[dev]\n", id="editable_directory"),
        pytest.param("foo-1.0-py3-none-any.whl\nfoo-1.0.tar.gz\n", id="local_archive"),
    ],
)
def test_a_local_project_or_archive_is_committed(tmp_path, monkeypatch, added):
    assert _new_after(
        tmp_path, monkeypatch, "requirements.txt", "flask==1\n", f"flask==1\n{added}"
    ) == set()


@pytest.mark.parametrize("line", ["numpy=1.26", "numpy=1.26=py39_0"])
def test_a_conda_pin_is_a_dependency(tmp_path, monkeypatch, line):
    assert _new_after(
        tmp_path, monkeypatch, "requirements.txt", "flask==1\n", f"flask==1\n{line}\n"
    ) == {"numpy"}


# --- The dependency name rule reads every manifest format alike (QG5-1) -----


@pytest.mark.parametrize(
    "name,before,added",
    [
        pytest.param("bin/install-requirements", "x\n", "if true; then\nfi\n",
                     id="shell_script"),
        pytest.param("requirements/.gitignore", "x\n", "venv\n", id="gitignore"),
    ],
)
def test_a_lone_word_in_a_file_on_a_requirements_path_adds_nothing(
    tmp_path, monkeypatch, name, before, added
):
    assert _new_after(tmp_path, monkeypatch, name, before, before + added) == set()


@pytest.mark.parametrize(
    "name,before,after,names",
    [
        pytest.param("requirements/uv.lock", "x\n",
                     'x\n[[package]]\nname = "flask"\n', {"name"}, id="uv_lock"),
        pytest.param("requirements/Pipfile.lock", "{\n}\n", '{\n"flask": {}\n}\n',
                     {"flask"}, id="pipfile_lock"),
    ],
)
def test_a_package_added_to_a_lock_file_is_refused(
    tmp_path, monkeypatch, name, before, after, names
):
    assert _new_after(tmp_path, monkeypatch, name, before, after) == names


@pytest.mark.parametrize(
    "line,name",
    [
        pytest.param("conda-forge::numpy=1.26", "conda-forge", id="channel"),
        pytest.param("_libgcc_mutex=0.1=main", "_libgcc_mutex", id="underscore"),
        pytest.param("blas=*=openblas", "blas", id="star"),
        pytest.param("requests >= 2", "requests", id="spaced_operator"),
        pytest.param("--hash=sha256:aa", "--hash", id="first_hash"),
        pytest.param("--index-url=https://h.invalid/s", "--index-url", id="option"),
        pytest.param("Note: read this", "Note", id="prose"),
        pytest.param("Flask==1", "Flask", id="change_of_case"),
    ],
)
def test_a_line_with_a_name_and_operator_is_refused(tmp_path, monkeypatch, line, name):
    assert _new_after(
        tmp_path, monkeypatch, "requirements.txt", "flask==1\n", f"flask==1\n{line}\n"
    ) == {name}


# A change of one of these results changes the docstring of
# `newly_added_dependencies`. An address given alone names no package.
@pytest.mark.parametrize(
    "line",
    [
        "git+https://h.invalid/o/r.git@v1",
    ],
)
def test_a_requirement_the_name_rule_does_not_see_passes(tmp_path, monkeypatch, line):
    assert _new_after(
        tmp_path, monkeypatch, "requirements.txt", "flask==1\n", f"flask==1\n{line}\n"
    ) == set()


def test_a_new_value_under_a_removed_key_passes(tmp_path, monkeypatch):
    assert _new_after(
        tmp_path, monkeypatch, "pyproject.toml",
        'name = "flask"\n', 'name = "requests"\n',
    ) == set()


def test_an_indented_line_is_named(tmp_path, monkeypatch):
    assert _new_after(
        tmp_path, monkeypatch, "package.json", "{\n}\n", '{\n    "flask": "1"\n}\n'
    ) == {"flask"}


@pytest.mark.parametrize(
    "added",
    [
        pytest.param("flask==1\n", id="same_line_again"),
        pytest.param('flask>=0; os_name=="x"\n', id="same_name_again"),
    ],
)
def test_a_further_line_of_a_declared_name_is_an_addition(tmp_path, monkeypatch, added):
    assert _new_after(
        tmp_path, monkeypatch, "requirements.txt", "flask==1\n", "flask==1\n" + added
    ) == {"flask"}


def test_every_manifest_of_a_change_is_read(tmp_path, monkeypatch):
    repo = _committed_skill(tmp_path, monkeypatch)
    _stage_bytes(repo, "docs/requirements/logo.png", b"\x89PNG\x00\xff")
    _stage_bytes(repo, "requirements-a.txt", b"flask==1\n")
    _stage_bytes(repo, "requirements-b.txt", b"click==1\n")
    staged = on_commit.get_staged_files()
    assert on_commit.newly_added_dependencies(staged) == {"click", "flask"}


@pytest.mark.parametrize("shape", ["link", "hardlink", "fifo"])
def test_a_refused_anchor_skips_the_chain_check_without_showing_it(tmp_path, shape):
    """QG9-3 (V5): the anchor of a fix( commit is never followed."""
    (tmp_path / "docs").mkdir()
    anchor = tmp_path / "docs" / "active_state.json"
    hidden = tmp_path / "hidden.json"
    hidden.write_text('{"last_close_commit": "planted-commit-value"}')
    if shape == "link":
        anchor.symlink_to(hidden)
    elif shape == "hardlink":
        anchor.hardlink_to(hidden)
    else:
        os.mkfifo(anchor)
    code = (f"import sys; sys.path.insert(0, {str(Path(on_commit.__file__).parent.parent)!r}); "
            "from hooks import on_commit; "
            "on_commit.warn_remediation_chain('fix(x): y #058')")

    result = subprocess.run([sys.executable, "-B", "-c", code], cwd=tmp_path,
                            capture_output=True, text=True, check=False, timeout=10)

    assert result.returncode == 0, result.stderr
    assert "remediation chain check skipped" in result.stderr
    assert "planted-commit-value" not in result.stdout + result.stderr


# --- KI-062-42: a gate that runs too long refuses ---------------------------
#
# Claude Code lets a command run when its hook exceeds the hook timeout, so the
# hook ends itself first. The driver shortens that limit for the test.

SHORT_LIMIT_DRIVER = (
    "import sys; sys.path.insert(0, sys.argv[1]); from hooks import on_commit; "
    "on_commit.TIME_LIMIT_SECONDS = float(sys.argv[2]); on_commit.main()"
)


def _run_with_short_limit(
    cwd: Path, payload: str, env: dict[str, str], limit: float = 0.5
) -> subprocess.CompletedProcess[str]:
    """Runs the hook as a real process whose time limit is ``limit`` seconds."""
    return subprocess.run(
        [sys.executable, "-B", "-c", SHORT_LIMIT_DRIVER, str(HOOKS_DIR.parent), str(limit)],
        cwd=cwd, input=payload, env={**os.environ, **env},
        capture_output=True, text=True, check=False, timeout=30,
    )


def test_a_match_past_the_time_limit_exits_2(tmp_path):
    result = _run_with_short_limit(tmp_path, _payload("<<x\n" * 12_000), {})
    assert result.returncode == 2, result.stdout + result.stderr
    refusal = [line for line in result.stderr.splitlines() if "time limit" in line]
    assert len(refusal) == 1, result.stderr


def test_a_child_process_past_the_time_limit_is_killed(tmp_path):
    fake = tmp_path / "git"
    pid_file = tmp_path / "git.pid"
    # The 1 s delay stands for a slow start on a loaded machine (KI-063-9).
    fake.write_text(f'#!/bin/sh\n/bin/sleep 1\necho $$ > "{pid_file}"\nexec /bin/sleep 20\n')
    fake.chmod(0o755)
    path = f"{tmp_path}{os.pathsep}{os.environ['PATH']}"

    result = _run_with_short_limit(tmp_path, "", {"PATH": path}, limit=5)

    assert result.returncode == 2, result.stdout + result.stderr
    assert "time limit" in result.stderr
    with pytest.raises(ProcessLookupError):
        os.kill(int(pid_file.read_text()), 0)


def test_importing_the_hook_starts_no_timer(tmp_path):
    code = (
        "import signal, sys; sys.path.insert(0, sys.argv[1]); from hooks import on_commit; "
        "assert signal.getsignal(signal.SIGALRM) == signal.SIG_DFL; "
        "assert signal.getitimer(signal.ITIMER_REAL) == (0.0, 0.0)"
    )
    result = subprocess.run(
        [sys.executable, "-B", "-c", code, str(HOOKS_DIR.parent)],
        cwd=tmp_path, capture_output=True, text=True, check=False, timeout=30,
    )
    assert result.returncode == 0, result.stderr


def test_main_stops_its_timer_and_restores_the_handler(monkeypatch):
    monkeypatch.setattr(on_commit, "_run_gates", lambda: None)
    previous = signal.getsignal(signal.SIGALRM)

    on_commit.main()

    assert signal.getsignal(signal.SIGALRM) == previous
    assert signal.getitimer(signal.ITIMER_REAL) == (0.0, 0.0)


def test_a_platform_without_sigalrm_runs_the_gates(monkeypatch):
    ran = []
    monkeypatch.setattr(on_commit, "_run_gates", lambda: ran.append(True))
    monkeypatch.delattr(signal, "SIGALRM")

    on_commit.main()

    assert ran == [True]


# --- Git reads what the commit stores (KI-063-1, KI-063-2) ------------------

NFD_NAME = "cafe\u0301.py"
PRECOMPOSE = "core.precomposeUnicode"
INHERITED_TRUE = {
    "count": {
        "GIT_CONFIG_COUNT": "1",
        "GIT_CONFIG_KEY_0": PRECOMPOSE,
        "GIT_CONFIG_VALUE_0": "true",
    },
    "parameters": {"GIT_CONFIG_PARAMETERS": f"'{PRECOMPOSE}=true'"},
}


def _staged_secret_in_head_file(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, name: str, precompose: str
) -> Path:
    """Stages a secret in a file that `HEAD` already holds under `name`.

    Args:
        tmp_path: Directory that becomes the repository root.
        monkeypatch: Fixture used to isolate git and change directory.
        name: File name, committed byte for byte as given.
        precompose: Value of `core.precomposeUnicode` once the file is in `HEAD`.

    Returns:
        The repository root.
    """
    repo = _committed_skill(tmp_path, monkeypatch)
    _git(repo, "config", PRECOMPOSE, "false")
    _commit_bytes(repo, name, b"x = 1\n")
    _git(repo, "config", PRECOMPOSE, precompose)
    (repo / name).write_text(f"SECRET_KEY = '{LIVE}'\n")
    _git(repo, "add", "-u")
    return repo


def _assert_secret_refused(repo: Path) -> None:
    """Runs the native hook and requires the refusal of the secret scan."""
    result = _pre_commit(repo)
    assert result.returncode == 2, result.stdout + result.stderr
    assert "Hardcoded secret" in result.stdout


@pytest.mark.parametrize(
    ("name", "precompose"),
    [
        pytest.param(NFD_NAME, "true", id="nfd_true"),
        pytest.param(NFD_NAME, "false", id="nfd_false"),
        pytest.param("cafe.py", "true", id="ascii_control"),
    ],
)
def test_a_secret_in_a_file_already_in_head_is_refused(
    tmp_path, monkeypatch, name, precompose
):
    _assert_secret_refused(
        _staged_secret_in_head_file(tmp_path, monkeypatch, name, precompose)
    )


@pytest.mark.parametrize("source", sorted(INHERITED_TRUE))
def test_an_inherited_precompose_value_does_not_hide_a_secret(
    tmp_path, monkeypatch, source
):
    repo = _staged_secret_in_head_file(tmp_path, monkeypatch, NFD_NAME, "false")
    for key, value in INHERITED_TRUE[source].items():
        monkeypatch.setenv(key, value)
    _assert_secret_refused(repo)


def _object_id(repo: Path, revision: str) -> str:
    """Returns the object id that one revision names."""
    return subprocess.run(
        ["git", "rev-parse", revision], cwd=repo,
        capture_output=True, text=True, check=True,
    ).stdout.strip()


def test_a_replaced_staged_blob_does_not_hide_a_secret(tmp_path, monkeypatch):
    monkeypatch.delenv("GIT_NO_REPLACE_OBJECTS", raising=False)
    repo = _staged_secret_in_head_file(tmp_path, monkeypatch, "config.py", "false")
    _git(repo, "replace", _object_id(repo, ":config.py"),
         _object_id(repo, "HEAD:config.py"))
    _assert_secret_refused(repo)


def test_every_git_call_of_the_hook_carries_both_options(tmp_path, monkeypatch):
    _committed_skill(tmp_path, monkeypatch)
    real_run = subprocess.run
    calls = []

    def _run(args, **kwargs):
        calls.append(list(args))
        return real_run(args, **kwargs)

    # Entered before the stub, so the calls that build the isolation are not counted.
    with on_commit.isolated_git():
        monkeypatch.setattr(on_commit.subprocess, "run", _run)
        on_commit.get_staged_files()
        on_commit._has_indexed_files(Path("skills/old"))
        on_commit._index_modes("skills/old")
        on_commit._staged_blob("skills/old/notes.md")
        on_commit._has_staged_blob("skills/old/notes.md")
        on_commit._git_bytes("rev-parse", "HEAD")
        on_commit._current_branch()
    expected = ["git", "--no-replace-objects", "-c", "core.precomposeUnicode=false"]
    assert len(calls) == 7
    assert [call[:4] for call in calls] == [expected] * 7


def test_the_hook_starts_processes_only_at_the_reviewed_sites():
    """A new `subprocess.` use fails here until the test above covers it.

    It sees only attribute access on the name `subprocess` followed by a call.
    """
    tree = ast.parse(inspect.getsource(on_commit))
    sites = Counter(
        function.name
        for function in ast.walk(tree) if isinstance(function, ast.FunctionDef)
        for node in ast.walk(function)
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
        and getattr(node.func.value, "id", None) == "subprocess"
    )
    git_sites = (
        "get_staged_files", "_has_indexed_files", "_index_modes", "_staged_blob",
        "_has_staged_blob", "_git_bytes", "_current_branch",
    )
    python_sites = ("audit_submodule_purity", "warn_remediation_chain")
    assert sites == Counter(git_sites + python_sites)


# --- The repository configuration runs no program (KI-062-39) ---------------


def _plant_fsmonitor(repo: Path, outside: Path) -> Path:
    """Names a tracing program as `core.fsmonitor` of one repository.

    Args:
        repo: The throwaway repository.
        outside: Directory outside it for the program and its trace.

    Returns:
        The trace file, absent until the program runs. Plain git has already
        been observed to run the program.
    """
    trace = outside / "RAN"
    program = outside / "trap.sh"
    program.write_text(f'#!/bin/sh\necho x >> "{trace}"\n')
    program.chmod(0o755)
    _git(repo, "config", "core.fsmonitor", str(program))
    subprocess.run(["git", "status"], cwd=repo, capture_output=True, check=True)
    assert trace.exists(), "control: plain git did not run the planted program"
    trace.unlink()
    return trace


@pytest.fixture
def outside(tmp_path_factory) -> Path:
    """A directory that no throwaway repository contains."""
    return tmp_path_factory.mktemp("outside")


@pytest.mark.parametrize("payload", [
    pytest.param("", id="native_pre_commit"),
    pytest.param(_payload('git commit -m "feat(x): y #066"'), id="agent_with_message"),
])
def test_a_planted_fsmonitor_does_not_run_when_the_hook_runs(
    tmp_path, monkeypatch, outside, payload
):
    repo = _committed_skill(tmp_path, monkeypatch)
    (repo / "skills/old/notes.md").write_text("changed\n")
    _git(repo, "add", "-u")
    trace = _plant_fsmonitor(repo, outside)
    result = _pre_commit(repo, payload)
    assert result.returncode == 0, result.stdout + result.stderr
    assert not trace.exists()


def test_a_planted_fsmonitor_does_not_run_from_the_commit_msg_hook(
    tmp_path, monkeypatch, outside
):
    repo = _committed_skill(tmp_path, monkeypatch)
    (repo / "skills/old/notes.md").write_text("changed\n")
    _git(repo, "add", "-u")
    message = outside / "MSG"
    message.write_text("feat(x): y #066\n")
    trace = _plant_fsmonitor(repo, outside)
    result = _run_hook(repo, ["on_commit_msg.py", str(message)], "", {})
    assert result.returncode == 0, result.stdout + result.stderr
    assert not trace.exists()


def test_a_planted_fsmonitor_does_not_run_through_the_chain_check(
    tmp_path, monkeypatch, outside, capsys
):
    repo = _committed_skill(tmp_path, monkeypatch)
    base = _object_id(repo, "HEAD")
    for number, subject in enumerate(("fix: a #066", "fix: b #066")):
        (repo / "skills/old/notes.md").write_text(f"{number}\n")
        _git(repo, "commit", "-q", "-a", "-m", subject)
    (repo / "docs").mkdir()
    (repo / "docs/active_state.json").write_text(json.dumps({"last_close_commit": base}))
    trace = _plant_fsmonitor(repo, outside)
    on_commit.warn_remediation_chain("fix(x): y #066")
    assert "chains: 1" in capsys.readouterr().err
    assert not trace.exists()


def _install_pre_commit(repo: Path, outside: Path) -> None:
    """Makes git run `on_commit.py` as the pre-commit hook of one repository."""
    hook = outside / "pre-commit"
    hook.write_text(f'#!/bin/sh\nexec "{sys.executable}" "{HOOKS_DIR / "on_commit.py"}"\n')
    hook.chmod(0o755)
    _git(repo, "config", "core.hooksPath", str(outside))


def _commit(repo: Path, *args: str) -> subprocess.CompletedProcess[str]:
    """Runs `git commit` with its hooks and returns the result."""
    return subprocess.run(["git", "commit", "-q", "-m", "feat(x): y #066", *args],
                          cwd=repo, capture_output=True, text=True, check=False)


def _two_tracked_files(tmp_path, monkeypatch, outside) -> Path:
    """Commits `a.py` and `b.py`, then installs the pre-commit hook."""
    repo = _committed_skill(tmp_path, monkeypatch)
    for name in ("a.py", "b.py"):
        _commit_bytes(repo, name, b"x = 1\n")
    _install_pre_commit(repo, outside)
    return repo


@pytest.mark.parametrize(("content", "refused"), [
    pytest.param(f"SECRET_KEY = '{LIVE}'\n", True, id="secret"),
    pytest.param("x = 2\n", False, id="control"),
])
def test_commit_all_is_judged_on_its_own_index(
    tmp_path, monkeypatch, outside, content, refused
):
    repo = _two_tracked_files(tmp_path, monkeypatch, outside)
    (repo / "a.py").write_text(content)
    result = _commit(repo, "-a")
    assert (result.returncode != 0) is refused, result.stdout + result.stderr
    assert ("Hardcoded secret" in result.stdout + result.stderr) is refused


@pytest.mark.parametrize(("named", "refused"), [
    pytest.param("a.py", True, id="names_the_secret"),
    pytest.param("b.py", False, id="leaves_the_staged_secret_out"),
])
def test_a_partial_commit_is_judged_on_its_own_index(
    tmp_path, monkeypatch, outside, named, refused
):
    repo = _two_tracked_files(tmp_path, monkeypatch, outside)
    (repo / "a.py").write_text(f"SECRET_KEY = '{LIVE}'\n")
    _git(repo, "add", "a.py")
    (repo / "b.py").write_text("x = 2\n")
    result = _commit(repo, "--", named)
    assert (result.returncode != 0) is refused, result.stdout + result.stderr
    assert ("Hardcoded secret" in result.stdout + result.stderr) is refused


PLANTED_HOOKS_PACKAGE = (
    "hooks/__init__.py", "hooks/safe_write.py", "hooks/telemetry.py",
    "hooks/git_data.py", "hooks/state_mirror.py",
)
PLANTED_SCRIPT_MODULES = ("_mode.py", "_root.py", "_repro_grammar.py")


def _plant_modules(directory: Path, names: tuple[str, ...]) -> Path:
    """Writes modules named as the framework's; each leaves a trace on import."""
    trace = directory / "IMPORTED"
    (directory / "hooks").mkdir()
    for name in names:
        (directory / name).write_text(
            f"with open({str(trace)!r}, 'a') as trace:\n    trace.write(__name__ + ' ')\n")
    return trace


@pytest.mark.parametrize("names", [
    pytest.param(PLANTED_HOOKS_PACKAGE, id="hooks_package"),
    pytest.param(PLANTED_SCRIPT_MODULES, id="script_modules"),
])
@pytest.mark.parametrize("hook", ["on_commit.py", "on_commit_msg.py"])
def test_a_module_on_pythonpath_does_not_replace_a_framework_module(
    tmp_path, monkeypatch, outside, hook, names
):
    repo = _committed_skill(tmp_path, monkeypatch)
    (repo / "skills/old/notes.md").write_text("changed\n")
    _git(repo, "add", "-u")
    message = outside / "MSG"
    message.write_text("feat(x): y #066\n")
    trace = _plant_modules(outside, names)
    env = {"PYTHONPATH": str(outside), "PYTHONDONTWRITEBYTECODE": "1"}
    first = names[0].removesuffix("/__init__.py").removesuffix(".py")
    subprocess.run([sys.executable, "-c", f"import {first}"], cwd=repo,
                   env={**os.environ, **env}, check=True)
    assert trace.read_text() == f"{first} ", "control: the planted module is not found"
    trace.unlink()
    args = [hook] if hook == "on_commit.py" else [hook, str(message)]
    result = _run_hook(repo, args, "", env)
    assert not trace.exists(), trace.read_text()
    assert result.returncode == 0, result.stdout + result.stderr


# Plain git ignores a directory with this name; the isolation refuses it.
UNCOPYABLE = ".git/sharedindex.planted"


@pytest.mark.parametrize("args", [
    pytest.param(["on_commit.py"], id="pre_commit"),
    pytest.param(["on_commit_msg.py"], id="commit_msg"),
])
def test_a_repository_that_cannot_be_isolated_is_refused(
    tmp_path, monkeypatch, outside, args
):
    repo = _committed_skill(tmp_path, monkeypatch)
    message = outside / "MSG"
    message.write_text("feat(x): y #066\n")
    extra = [str(message)] if args == ["on_commit_msg.py"] else []
    assert _run_hook(repo, args + extra, "", {}).returncode == 0
    (repo / UNCOPYABLE).mkdir()
    subprocess.run(["git", "diff", "--cached"], cwd=repo, capture_output=True, check=True)
    result = _run_hook(repo, args + extra, "", {})
    assert result.returncode == 2, result.stdout + result.stderr
    assert "Cannot list the staged files" in result.stderr
    assert "not a regular file" in result.stderr


def test_a_failing_branch_query_is_refused(tmp_path, monkeypatch, capsys):
    _committed_skill(tmp_path, monkeypatch)
    real_run = subprocess.run

    def _run(args, **kwargs):
        if "--short" in args:
            return subprocess.CompletedProcess(args, 128, "", "fatal: planted failure")
        return real_run(args, **kwargs)

    monkeypatch.setattr(on_commit.subprocess, "run", _run)
    with pytest.raises(SystemExit) as refusal:
        on_commit.audit_task_scope_precondition("feat: y #066", ["a.py"])
    assert refusal.value.code == 2
    assert "Cannot read the current branch" in capsys.readouterr().err


def test_a_detached_head_has_no_current_branch(tmp_path, monkeypatch):
    repo = _committed_skill(tmp_path, monkeypatch)
    _git(repo, "checkout", "-q", "--detach")
    assert on_commit._current_branch() is None


# --- pyproject.toml: line rule joined with the TOML tables (S-09, D6) -------


def _pyproject_names(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, before: str, after: str
) -> set[str]:
    """New names when `pyproject.toml` goes from `before` to `after`."""
    return _new_after(tmp_path, monkeypatch, "pyproject.toml", before, after)


def _names_of_change(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
    before: dict[str, str], after: dict[str, str],
) -> set[str]:
    """Commits `before`, stages `after` over it and returns the new names."""
    repo = _committed_skill(tmp_path, monkeypatch)
    for name, text in before.items():
        _commit_bytes(repo, name, text.encode())
    for name, text in after.items():
        _stage_bytes(repo, name, text.encode())
    return on_commit.newly_added_dependencies(on_commit.get_staged_files())


def _array(table: str, key: str, *entries: str) -> str:
    """One TOML table with an array of one entry per line."""
    lines = "".join(f'  "{entry}",\n' for entry in entries)
    return f"[{table}]\n{key} = [\n{lines}]\n"


@pytest.mark.parametrize(
    "table,key",
    [
        pytest.param("project", "dependencies", id="project"),
        pytest.param("project.optional-dependencies", "web", id="optional"),
        pytest.param("dependency-groups", "dev", id="group"),
        pytest.param("build-system", "requires", id="build_requires"),
        pytest.param("tool.uv", "dev-dependencies", id="uv_dev"),
        pytest.param("tool.uv", "constraint-dependencies", id="uv_constraint"),
        pytest.param("tool.pdm.dev-dependencies", "test", id="pdm_dev"),
        pytest.param("tool.hatch.envs.lint", "dependencies", id="hatch_env"),
        pytest.param("tool.hatch.envs.test", "extra-dependencies", id="hatch_extra"),
        pytest.param("tool.rye", "dev-dependencies", id="rye_dev"),
        pytest.param("tool.flit.metadata", "requires", id="flit_requires"),
    ],
)
def test_an_array_table_of_pyproject_is_read(tmp_path, monkeypatch, table, key):
    after = _array(table, key, "requests[socks]>=2")
    assert _pyproject_names(
        tmp_path, monkeypatch, _array(table, key), after
    ) == {"requests"}


@pytest.mark.parametrize(
    "table,key",
    [
        pytest.param("tool.poetry", "dependencies", id="poetry"),
        pytest.param("tool.poetry", "dev-dependencies", id="poetry_dev"),
        pytest.param("tool.poetry.group.test", "dependencies", id="poetry_group"),
    ],
)
def test_a_poetry_table_is_read_without_python(tmp_path, monkeypatch, table, key):
    after = f'[{table}]\n{key} = {{python = "^3.11", requests = "1"}}\n'
    assert _pyproject_names(
        tmp_path, monkeypatch, f"[{table}]\n{key} = {{}}\n", after
    ) == {"requests"}


@pytest.mark.parametrize(
    "array",
    [
        pytest.param('[\n  "requests[socks]>=2",\n]', id="extras"),
        pytest.param('[\n  "requests @ https://h.invalid/y.whl",\n]', id="url"),
        pytest.param("[\n  \"requests; python_version < '3'\",\n]", id="marker"),
        pytest.param('["requests>=2"]', id="one_line"),
        pytest.param('[\n  "requests",\n]', id="bare_name"),
        pytest.param("[\n  'requests[socks]',\n]", id="single_quotes"),
    ],
)
def test_each_form_of_an_array_entry_is_named(tmp_path, monkeypatch, array):
    assert _pyproject_names(
        tmp_path, monkeypatch, "[project]\ndependencies = []\n",
        f"[project]\ndependencies = {array}\n",
    ) == {"requests"}


def test_a_new_one_line_array_keeps_the_name_of_its_key(tmp_path, monkeypatch):
    """`dependencies` is the name the line rule of v4.45.0 already gave."""
    assert _pyproject_names(
        tmp_path, monkeypatch, "", '[project]\ndependencies = ["requests>=2"]\n'
    ) == {"dependencies", "requests"}


ONE = _array("project", "dependencies", "flask>=1", "requests[socks]")


@pytest.mark.parametrize(
    "after",
    [
        pytest.param(_array("project", "dependencies", "requests[socks]", "flask>=1"),
                     id="reorder"),
        pytest.param('[project]\ndependencies = ["flask>=1", "requests[socks]"]\n',
                     id="one_line"),
        pytest.param(_array("project", "dependencies", "flask>=2", "requests[a]"),
                     id="new_version"),
        pytest.param(_array("project", "dependencies", "Flask>=1", "requests[socks]"),
                     id="spelling"),
        pytest.param(_array("project", "dependencies", "flask>=1"), id="removed"),
    ],
)
def test_a_pyproject_change_without_a_new_package_adds_nothing(
    tmp_path, monkeypatch, after
):
    assert _pyproject_names(tmp_path, monkeypatch, ONE, after) == set()


@pytest.mark.parametrize(
    "after,keys",
    [
        pytest.param(_array("dependency-groups", "dev", "flask>=1", "requests[socks]"),
                     {"dev"}, id="moved_table"),
        pytest.param(ONE + '[dependency-groups]\nall = [{include-group = "dev"}]\n',
                     {"all"}, id="include_group"),
    ],
)
def test_only_a_new_key_is_named_for_declared_packages(
    tmp_path, monkeypatch, after, keys
):
    """The line rule of v4.45.0 already named a key the file did not have."""
    assert _pyproject_names(tmp_path, monkeypatch, ONE, after) == keys


@pytest.mark.parametrize(
    "entry", ["-e file:///x/y", "-e ./lib", "git+https://h.invalid/r.git"]
)
def test_an_entry_that_names_no_package_adds_no_name(tmp_path, monkeypatch, entry):
    table = "tool.pdm.dev-dependencies"
    assert _pyproject_names(
        tmp_path, monkeypatch, _array(table, "t"), _array(table, "t", entry)
    ) == set()


def test_an_unknown_table_is_judged_by_the_line_rule(tmp_path, monkeypatch):
    before = _array("tool.other", "needs")
    assert _pyproject_names(
        tmp_path, monkeypatch, before,
        _array("tool.other", "needs", "flask>=1", "requests[socks]>=2"),
    ) == {"flask"}
    _stage_bytes(tmp_path, "pyproject.toml",
                 (before + 'click = "1"\n').encode())
    assert on_commit.newly_added_dependencies(["pyproject.toml"]) == {"click"}


@pytest.mark.parametrize(
    "before,after",
    [
        pytest.param(
            {"pyproject.toml": ONE},
            {"pyproject.toml": "", "sub/pyproject.toml": ONE},
            id="to_a_subdirectory"),
        pytest.param(
            {"requirements.txt": "Flask_Login==1\n",
             "pyproject.toml": "[project]\ndependencies = []\n"},
            {"requirements.txt": "",
             "pyproject.toml": '[project]\ndependencies = ["flask-login[a]"]\n'},
            id="from_requirements"),
        pytest.param(
            {"pyproject.toml": '[project]\ndependencies = ["flask-login[a]"]\n'},
            {"pyproject.toml": "[project]\ndependencies = []\n",
             "requirements.txt": "Flask_Login==1\n"},
            id="to_requirements"),
        pytest.param(
            {"requirements.txt": "flask_login==1\n"},
            {"requirements.txt": "Flask-Login==1\n"},
            id="requirements_spelling"),
    ],
)
def test_a_move_of_a_declared_name_adds_nothing(tmp_path, monkeypatch, before, after):
    assert _names_of_change(tmp_path, monkeypatch, before, after) == set()


def test_a_renamed_pyproject_adds_nothing(tmp_path, monkeypatch):
    repo = _committed_skill(tmp_path, monkeypatch)
    _commit_bytes(repo, "pyproject.toml", ONE.encode())
    (repo / "pkg").mkdir()
    _git(repo, "mv", "pyproject.toml", "pkg/pyproject.toml")
    staged = on_commit.get_staged_files()
    assert on_commit.newly_added_dependencies(staged) == set()


def test_an_npm_name_and_a_pypi_name_stay_apart(tmp_path, monkeypatch):
    before = {"pyproject.toml": '[project]\ndependencies = ["redis"]\n',
              "package.json": "{\n}\n"}
    after = {"pyproject.toml": "[project]\ndependencies = []\n",
             "package.json": '{\n  "redis": "^4"\n}\n'}
    assert _names_of_change(tmp_path, monkeypatch, before, after) == {"redis"}


@pytest.mark.parametrize("spelling", ["flask-login", "Flask_Login", "flask.login"])
def test_any_pypi_spelling_justifies_a_table_entry(tmp_path, monkeypatch, spelling):
    repo = _committed_skill(tmp_path, monkeypatch)
    _commit_bytes(repo, "pyproject.toml", b"[project]\ndependencies = []\n")
    _stage_bytes(repo, "pyproject.toml",
                 b'[project]\ndependencies = ["Flask_Login[a]"]\n')
    audit = on_commit.audit_dependency_justification
    assert audit("feat(x): y #066", ["pyproject.toml"]) is not None
    message = f"feat(x): y #066\n\nDependency: {spelling} \u2014 sessions"
    assert audit(message, ["pyproject.toml"]) is None


@pytest.mark.parametrize(
    "after",
    [
        pytest.param('x = \nflask = "1"\n', id="invalid"),
        pytest.param(f"a = {'[' * 5000}{']' * 5000}\nflask = 1\n", id="deep_nesting"),
    ],
)
def test_a_pyproject_that_is_not_read_as_toml_is_announced(
    tmp_path, monkeypatch, caplog, after
):
    assert "flask" in _pyproject_names(tmp_path, monkeypatch, "", after)
    assert "its TOML tables are not read" in caplog.text


def test_an_invalid_base_excuses_no_name_it_did_not_write(tmp_path, monkeypatch):
    assert _pyproject_names(
        tmp_path, monkeypatch, "x = \n",
        '[project]\ndependencies = ["requests[a]"]\n',
    ) == {"dependencies", "requests"}


@pytest.mark.parametrize(
    "old_line",
    [
        pytest.param('requests = "1"\n', id="key"),
        pytest.param('a = [\n  "requests[a]",\n]\n', id="quoted"),
        pytest.param("a = ['requests[a]']\n", id="single_quoted"),
    ],
)
def test_an_invalid_base_does_not_demand_what_it_wrote(
    tmp_path, monkeypatch, old_line
):
    before = f'# "click"\n[tool.poetry.dependencies]\n{old_line}x = \n'
    after = _array("project", "dependencies", "requests[a]", "click[b]")
    assert _pyproject_names(tmp_path, monkeypatch, before, after) == {
        "dependencies", "click"
    }


def test_a_tool_key_does_not_excuse_a_new_dependency(tmp_path, monkeypatch):
    """A comparison of every name of the old file gave no name here."""
    before = ('[tool.taskipy.tasks]\npytest = "pytest -q"\n'
              + _array("dependency-groups", "dev"))
    after = before.replace("dev = [\n", 'dev = [\n  "pytest>=8",\n')
    assert _pyproject_names(tmp_path, monkeypatch, before, after) == {"pytest"}


@pytest.mark.parametrize(
    "mention",
    [
        pytest.param("# flask>=1\n", id="comment"),
        pytest.param('[tool.x]\nflask = "1"\n', id="tool_key"),
        pytest.param('[tool.x]\nrun = "flask"\n', id="tool_string"),
        pytest.param('[tool.x]\nneeds = ["flask"]\n', id="tool_array"),
    ],
)
def test_a_name_outside_the_listed_tables_is_new_in_one(
    tmp_path, monkeypatch, mention
):
    before = mention + "[project]\ndependencies = [\n]\n"
    after = mention + _array("project", "dependencies", "flask[a]")
    assert _pyproject_names(tmp_path, monkeypatch, before, after) == {"flask"}


def test_an_array_split_over_several_lines_adds_nothing(tmp_path, monkeypatch):
    before = '[project]\ndependencies = ["flask>=1", "requests[socks]"]\n'
    assert _pyproject_names(tmp_path, monkeypatch, before, ONE) == set()


@pytest.mark.parametrize(
    "declared,names",
    [
        pytest.param("flask>=1", {"dependencies"}, id="declared_by_the_root"),
        pytest.param("click>=1", {"dependencies", "click"}, id="another_name"),
    ],
)
def test_a_new_subdirectory_pyproject_is_judged_against_the_root_tables(
    tmp_path, monkeypatch, declared, names
):
    """The new key line `dependencies` is a name of the line rule."""
    before = {"pyproject.toml": _array("project", "dependencies", "flask>=1")}
    after = {
        "pyproject.toml": _array("project", "dependencies", "flask>=2"),
        "sub/pyproject.toml": _array("project", "dependencies", declared),
    }
    assert _names_of_change(tmp_path, monkeypatch, before, after) == names


def test_without_tomllib_the_line_rule_judges_alone(tmp_path, monkeypatch, caplog):
    monkeypatch.setitem(sys.modules, "tomllib", None)
    assert _pyproject_names(
        tmp_path, monkeypatch, "", '[project]\ndependencies = ["requests"]\n'
    ) == {"dependencies"}
    assert "its TOML tables are not read" in caplog.text


def test_an_undecodable_pyproject_is_refused(tmp_path, monkeypatch):
    repo = _committed_skill(tmp_path, monkeypatch)
    _stage_bytes(repo, "pyproject.toml", "a = 1\n".encode("utf-16-le"))
    with pytest.raises(SystemExit) as refusal:
        on_commit.newly_added_dependencies(["pyproject.toml"])
    assert refusal.value.code == 2


# --- Requirements files are also read by the PEP 508 shape (S-10, D6) -------


def _new_line(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, line: str,
    name: str = "requirements.txt",
) -> set[str]:
    """New names when `line` is added below `flask==1` in the file `name`."""
    return _new_after(tmp_path, monkeypatch, name, "flask==1\n", f"flask==1\n{line}\n")


@pytest.mark.parametrize(
    "line",
    [
        "requests",
        "  requests  ",
        "\trequests\t",
        "requests[socks]",
        "requests [ socks, security ] >= 2",
        "requests!=2",
        "requests[socks]>=2",
        "requests<3",
        'requests; python_version<"3"',
        "requests (>=2)",
        "requests(>=2)",
        "requests @ https://h.invalid/r.tar.gz",
        "requests@https://h.invalid/r.tar.gz",
        "requests@2.0",
        "requests # note",
        "requests\t# note",
        "requests --hash=sha256:aa",
        "requests -C x=y",
        "requests \\",
        "requests \\\n    --hash=sha256:aa",
        "requests[socks, \\\n    security]",
        "# a comment ends here \\\nrequests",
    ],
)
def test_each_pep_508_shape_is_named(tmp_path, monkeypatch, line):
    # The line rule also names `--hash` and `requests@https`.
    names = _new_line(tmp_path, monkeypatch, line)
    assert names - {"--hash", "requests@https"} == {"requests"}


def test_a_bare_requirement_needs_a_dependency_line(tmp_path, monkeypatch):
    repo = _committed_skill(tmp_path, monkeypatch)
    _stage_bytes(repo, "requirements.txt", b"requests\n")
    audit = on_commit.audit_dependency_justification
    assert audit("feat(x): y #066", ["requirements.txt"]) is not None
    assert audit("feat(x): y #066\n\nDependency: requests \u2014 HTTP client",
                 ["requirements.txt"]) is None


@pytest.mark.parametrize(
    "before,after",
    [
        pytest.param("", "\ufeffrequests\n", id="byte_order_mark"),
        pytest.param("flask\r\n", "flask\r\nrequests\r\n", id="crlf"),
    ],
)
def test_an_encoding_detail_does_not_hide_a_bare_name(
    tmp_path, monkeypatch, before, after
):
    assert _new_after(
        tmp_path, monkeypatch, "requirements.txt", before, after
    ) == {"requests"}


@pytest.mark.parametrize(
    "line",
    [
        "-e common",
        "-e common[dev]",
        "-r other.txt",
        "- requests",
        "# requests",
        "requests#note",
        "flask==1  # requests \\\nrequests",
        "wheels/common",
        "./common",
        "/opt/common",
        "foo-1.0-py3-none-any.whl",
        "foo.tar.gz",
        "foo.TAR.GZ[extra]",
        'foo.zip; os_name=="x"',
        "foo.whl --hash=sha256:aa",
        "git+https://h.invalid/o/r.git#egg=requests",
        "${PACKAGE}",
        ">=2",
        "requests flask",
        "requests.",
    ],
)
def test_a_line_that_declares_no_name_adds_nothing(tmp_path, monkeypatch, line):
    assert _new_line(tmp_path, monkeypatch, line) - {"flask"} == set()


def test_a_bare_address_gives_only_the_name_of_the_line_rule(tmp_path, monkeypatch):
    line = "https://h.invalid/x.tar.gz#egg=requests"
    assert _new_line(tmp_path, monkeypatch, line) == {"https"}


@pytest.mark.parametrize(
    "name",
    [
        "requirements.txt",
        "requirements-dev.in",
        "dev_requirements.pip",
        "requirements.TXT",
        "requirements/base.txt",
        "a/requirements/b/base.In",
    ],
)
def test_a_requirements_file_reads_a_bare_name(tmp_path, monkeypatch, name):
    assert _new_line(tmp_path, monkeypatch, "requests", name) == {"requests"}


@pytest.mark.parametrize(
    "name",
    [
        "docs/requirements.md",
        "my-requirements/notes.txt",
        "requirements.d/notes.txt",
        "requirements.yml",
        "requirements",
        "requirements.lock",
        "requirements/uv.lock",
        "requirements/Pipfile",
        "requirements/setup.py",
        "requirements/go.mod",
        "requirements/package.json",
    ],
)
def test_another_manifest_does_not_read_a_bare_name(tmp_path, monkeypatch, name):
    assert _new_line(tmp_path, monkeypatch, "requests", name) == set()


HASHED = ("flask==1 \\\n    --hash=sha256:aa \\\n    --hash=sha256:bb\n"
          "click==1 \\\n    --hash=sha256:cc\n")


def test_a_hash_pinned_file_gaining_one_package_names_it(tmp_path, monkeypatch):
    after = HASHED + "requests \\\n    --hash=sha256:dd\n"
    assert _new_after(
        tmp_path, monkeypatch, "requirements.txt", HASHED, after
    ) - {"--hash"} == {"requests"}


def test_a_new_file_names_each_requirement(tmp_path, monkeypatch):
    repo = _committed_skill(tmp_path, monkeypatch)
    _stage_bytes(repo, "requirements.txt", b"# deps\n\nrequests\nclick[x]\n")
    assert on_commit.newly_added_dependencies(["requirements.txt"]) == {
        "requests", "click"
    }


def _project(*entries: str) -> str:
    """A `pyproject.toml` whose project lists the entries."""
    return _array("project", "dependencies", *entries)


@pytest.mark.parametrize(
    "before,after",
    [
        pytest.param({"requirements.txt": "requests[socks]\n",
                      "pyproject.toml": _project()},
                     {"requirements.txt": "",
                      "pyproject.toml": _project("requests[socks]")},
                     id="extras_to_pyproject"),
        pytest.param({"requirements.txt": "requests\n", "pyproject.toml": _project()},
                     {"requirements.txt": "", "pyproject.toml": _project("requests")},
                     id="bare_to_pyproject"),
        pytest.param({"pyproject.toml": _project("requests[socks]")},
                     {"pyproject.toml": _project(),
                      "requirements.txt": "requests[socks]\n"},
                     id="extras_from_pyproject"),
        pytest.param({"pyproject.toml": _project("requests")},
                     {"pyproject.toml": _project(), "requirements.txt": "requests\n"},
                     id="bare_from_pyproject"),
        pytest.param({"requirements.txt": "flask\n"}, {"requirements.txt": "flask>=2\n"},
                     id="pin_a_bare_name"),
        pytest.param({"requirements.txt": "flask[a]\n"},
                     {"requirements.txt": "flask[b]\n"}, id="extras"),
        pytest.param({"requirements.txt": "flask\nclick\n"},
                     {"requirements.txt": "click # b\nflask # a\n"}, id="reorder"),
        pytest.param({"requirements.txt": "flask\nclick\n"},
                     {"requirements.txt": "click\n"}, id="removal"),
        pytest.param({"requirements.txt": "Flask_Login\n"},
                     {"requirements.txt": "flask-login\n"}, id="spelling"),
        pytest.param({"requirements.txt": "flask\n"},
                     {"requirements.txt": "", "requirements/base.in": "flask\n"},
                     id="between_requirements_files"),
        pytest.param({"requirements.txt": "flask\n"},
                     {"requirements.txt": "flask \\\n    --hash=sha256:aa\n"},
                     id="hash"),
        pytest.param({"requirements.txt": "numpy=1.26\n"},
                     {"requirements.txt": "numpy\n"}, id="from_conda"),
        pytest.param({"requirements.txt": "numpy\n"},
                     {"requirements.txt": "numpy=1.26\n"}, id="to_conda"),
    ],
)
def test_maintenance_of_requirements_adds_nothing(tmp_path, monkeypatch, before, after):
    assert _names_of_change(tmp_path, monkeypatch, before, after) - {"--hash"} == set()


@pytest.mark.parametrize(
    "name,old",
    [
        pytest.param("requirements.txt", "# requests", id="comment"),
        pytest.param("requirements.txt", "./requests", id="path"),
        pytest.param("requirements.txt", "requests.tar.gz", id="archive"),
        pytest.param("requirements.txt", "-e requests", id="option"),
        pytest.param("requirements/.gitignore", "requests", id="another_manifest"),
    ],
)
def test_a_removed_line_that_declares_nothing_excuses_nothing(
    tmp_path, monkeypatch, name, old
):
    before = {name: f"{old}\n"}
    after = {name: "", "requirements-new.txt": "requests\n"}
    assert _names_of_change(tmp_path, monkeypatch, before, after) == {"requests"}


# --- Which files are read as requirements files (S-18, D18, KI-066-15) ------


def _commit_payload(*paragraphs: str) -> str:
    """The PreToolUse payload of a commit with the given message paragraphs."""
    message = "\n\n".join(("feat(x): y #066", *paragraphs))
    return _payload(f'git commit -m "{message}"')


@pytest.mark.parametrize("name", [
    "constraints.txt",
    "dev-constraints.pip",
    "constraints/prod.txt",
    "base.in",
    "dev.in",
    "reqs/dev.txt",
    "Requirements.txt",
    "REQUIREMENTS/base.txt",
])
def test_a_commit_adding_a_bare_name_needs_a_dependency_line(
    tmp_path, monkeypatch, name
):
    repo = _committed_skill(tmp_path, monkeypatch)
    _commit_bytes(repo, name, b"flask==1\n")
    _stage_bytes(repo, name, b"flask==1\nrequests\n")
    refused = _pre_commit(repo, _commit_payload())
    assert refused.returncode == 2, refused.stdout + refused.stderr
    assert "adds a dependency without justifying it" in refused.stderr
    allowed = _pre_commit(repo, _commit_payload("Dependency: requests - HTTP client"))
    assert allowed.returncode == 0, allowed.stdout + allowed.stderr


@pytest.mark.parametrize(("name", "refused"), [
    ("tests/data/sample.in", False),
    ("Requirements-dev/base.in", False),
    ("docs/requirements/logo.png", False),
    ("requirements.in", True),
    ("requirements/base.in", True),
    ("requirements-dev/base.in", True),
    ("constraints.txt", True),
    ("reqs/base.in", True),
    ("reqs/blob.txt", True),
])
def test_a_commit_of_an_undecodable_file_is_refused_or_not(
    tmp_path, monkeypatch, name, refused
):
    repo = _committed_skill(tmp_path, monkeypatch)
    _stage_bytes(repo, name, b"requests  # \x00\n")
    result = _pre_commit(repo, _commit_payload())
    assert result.returncode == (2 if refused else 0), result.stdout + result.stderr
    assert ("Cannot decode the manifest" in result.stderr) is refused


@pytest.mark.parametrize("path", [
    "Makefile.in",
    "MANIFEST.in",
    "configure.in",
    "config.h.in",
    "docs/REQUIREMENTS_GUIDE.md",
    "LICENSE.txt",
    "dev.txt",
    "node_modules/constraints.txt",
])
def test_a_file_that_is_no_manifest_is_not_read(path):
    assert not on_commit._is_manifest(path)


PRODUCT_PATHS = tuple(
    folder + name + suffix
    for folder in (
        "", "docs/", "requirements/", "Requirements/", "requirements-dev/",
        "constraints/", "Constraints/", "constraints-dev/", "reqs/", "Reqs/",
        "reqs-dev/", "a/reqs/b/", "req\u017f/", "node_modules/", "a-3rd/",
        "a/3rd/", "venv_skillopt/", "Node_Modules/",
    )
    for name in (
        "base", "Base", "requirements", "Requirements", "dev-constraints",
        "Constraints", "reqs", "Makefile", "MANIFEST", "configure", "config.h",
        "requirements.old", "package.json", "pyproject.toml", "makefile",
        "requirement\u017f", "manife\u017ft", "app.xconstraints", "GNUmakefile",
        "makefile-deps",
    )
    for suffix in (
        "", ".txt", ".TXT", ".in", ".IN", ".pip", ".md", ".png", ".yml",
        ".json", ".toml", ".cfg", ".yaml",
    )
)


def _expected_reading(path: str) -> tuple[bool, bool, bool]:
    """What D18 says of a path, computed without the hook.

    Returns:
        Whether it is read as a requirements file, whether it is a manifest and
        whether an undecodable file at that path refuses the commit.
    """
    *folders, filename = path.split("/")
    stem, dot, tail = filename.rpartition(".")
    suffix = (dot + tail).casefold() if stem else ""
    folded = filename.casefold()
    named = ("requirements" in folded or "constraints" in folded or any(
        folder.casefold() in ("requirements", "constraints", "reqs")
        for folder in folders
    ))
    lone_in = (suffix == ".in" and filename.count(".") == 1
               and folded not in ("makefile.in", "manifest.in", "configure.in"))
    read = suffix in (".txt", ".in", ".pip") and (named or lone_in)
    listed = any(m in path for m in ("requirements", "package.json", "pyproject.toml"))
    vendored = any(v in path for v in (
        "node_modules/", "-3rd/", "/3rd/", "venv_skillopt/"))
    manifest = (listed or read) and not vendored
    skipped = suffix == ".in" and not listed and not named
    text = suffix in (
        "", ".txt", ".in", ".pip", ".json", ".toml", ".cfg", ".yml", ".yaml")
    return read, manifest, manifest and text and not skipped


def _observed_reading(path: str) -> tuple[bool, bool, bool]:
    """The same three answers from the hook, with `_manifest_text` giving None."""
    manifest = on_commit._is_manifest(path)
    refused = False
    if manifest:
        try:
            on_commit._staged_manifest_text(path, "0")
        except SystemExit:
            refused = True
    return on_commit._is_requirements_file(path), manifest, refused


def test_the_product_of_folders_names_and_suffixes_is_read_as_d18_says(monkeypatch):
    monkeypatch.setattr(on_commit, "_manifest_text", lambda blob_id: None)
    assert len(set(PRODUCT_PATHS)) == 4680
    differing = [path for path in PRODUCT_PATHS
                 if _observed_reading(path) != _expected_reading(path)]
    assert not differing, (len(differing), differing[:20])


@pytest.mark.parametrize(("constant", "entry"), [
    (constant, entry)
    for constant, entries in (
        ("REQUIREMENTS_SUFFIXES", (".txt", ".in", ".pip")),
        ("REQUIREMENTS_NAME_WORDS", ("requirements", "constraints")),
        ("REQUIREMENTS_FOLDERS", ("requirements", "constraints", "reqs")),
        ("TEMPLATE_NAMES", ("Makefile.in", "MANIFEST.in", "configure.in")),
        ("MANIFESTS", ("requirements", "package.json", "pyproject.toml")),
        ("VENDORED", ("node_modules/", "-3rd/", "/3rd/", "venv_skillopt/")),
        ("TEXT_MANIFEST_SUFFIXES", (
            "", ".txt", ".in", ".pip", ".json", ".toml", ".cfg", ".yml", ".yaml")),
    )
    for entry in entries
])
def test_each_entry_of_the_reading_lists_changes_a_result(
    monkeypatch, constant, entry
):
    monkeypatch.setattr(on_commit, "_manifest_text", lambda blob_id: None)
    before = [_observed_reading(path) for path in PRODUCT_PATHS]
    entries = getattr(on_commit, constant)
    assert entry in entries
    monkeypatch.setattr(on_commit, constant, tuple(e for e in entries if e != entry))
    assert any(_observed_reading(path) != old
               for path, old in zip(PRODUCT_PATHS, before))


# --- KI-066-10: suffix-only and padded names; a deletion is allowed (D15) ---


@pytest.mark.parametrize("filename", [
    ".pem",
    ".key",
    ".KEY",
    "deploy/.pem",
    "server.pem.",
    "server.pem ",
    "server.pem\t",
    "server.pem\n",
    "server.pem\r",
    "server.pem. \t .",
    "secrets.json ",
    "secrets.json\u00a0",
    ".env ",
    ".env\t",
    ".env.",
    ".pem.",
    ".key ",
    "x.PEM .",
])
def test_a_suffix_only_or_padded_secret_name_is_forbidden(filename):
    assert on_commit.is_forbidden_secret_file(Path(filename))


@pytest.mark.parametrize("filename", [
    ".env.example",
    ".env.example.",
    ".env.example ",
    "server.pem.example ",
    ".",
    "...",
    " ",
    " . .",
    "pem",
    "key",
    "monkey",
    "x.pem.txt",
    "keys.pem/readme.md",
])
def test_an_ordinary_or_template_name_stays_allowed(filename):
    assert not on_commit.is_forbidden_secret_file(Path(filename))


def _repo_with_secrets_tracked(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, outside: Path, *names: str
) -> Path:
    """Commits `names` without the hook, then installs it as `pre-commit`."""
    repo = _committed_skill(tmp_path, monkeypatch)
    for name in names:
        _commit_bytes(repo, name, f"material of {name}\n".encode() * 4)
    _install_pre_commit(repo, outside)
    return repo


def _head_files(repo: Path) -> list[str]:
    """Lists the files of the commit at HEAD."""
    listed = subprocess.run(
        ["git", "ls-tree", "-r", "-z", "--name-only", "HEAD"],
        cwd=repo, capture_output=True, text=True, check=True,
    ).stdout
    return [name for name in listed.split("\0") if name]


DOTENV = "." + "env"


@pytest.mark.parametrize("name", ["x.pem", ".key", "server.pem\t", DOTENV, "secrets.json"])
def test_a_commit_that_removes_a_forbidden_file_is_allowed(
    tmp_path, monkeypatch, outside, name
):
    repo = _repo_with_secrets_tracked(tmp_path, monkeypatch, outside, name)
    _git(repo, "rm", "-q", name)
    result = _commit(repo)
    assert result.returncode == 0, result.stdout + result.stderr
    assert name not in _head_files(repo)


def test_a_removal_from_the_index_that_keeps_the_file_is_allowed(
    tmp_path, monkeypatch, outside
):
    repo = _repo_with_secrets_tracked(tmp_path, monkeypatch, outside, DOTENV)
    _git(repo, "rm", "-q", "--cached", DOTENV)
    result = _commit(repo)
    assert result.returncode == 0, result.stdout + result.stderr
    assert DOTENV not in _head_files(repo)
    assert (repo / DOTENV).exists()


@pytest.mark.parametrize("args", [
    pytest.param(("-a",), id="commit_all"),
    pytest.param(("--", "x.pem"), id="partial_commit"),
    pytest.param(("--amend", "-a"), id="amend"),
])
def test_a_removal_is_allowed_on_the_index_of_the_commit(
    tmp_path, monkeypatch, outside, args
):
    # A later commit, so that the amended one is not left empty.
    repo = _repo_with_secrets_tracked(
        tmp_path, monkeypatch, outside, "x.pem", "kept.txt"
    )
    (repo / "x.pem").unlink()
    result = _commit(repo, *args)
    assert result.returncode == 0, result.stdout + result.stderr
    assert "x.pem" not in _head_files(repo)


def test_a_removal_is_allowed_in_a_merge_commit(tmp_path, monkeypatch, outside):
    repo = _repo_with_secrets_tracked(tmp_path, monkeypatch, outside, "x.pem")
    _git(repo, "checkout", "-q", "-b", "other")
    _git(repo, "rm", "-q", "x.pem")
    _git(repo, "-c", f"core.hooksPath={os.devnull}", "commit", "-q", "-m", "drop")
    _git(repo, "checkout", "-q", "-")
    _git(repo, "merge", "-q", "--no-ff", "--no-commit", "other")
    result = _commit(repo)
    assert result.returncode == 0, result.stdout + result.stderr
    assert "x.pem" not in _head_files(repo)


@pytest.mark.parametrize("payload", [
    pytest.param("", id="native_pre_commit"),
    pytest.param(_payload('git commit -m "chore(x): drop key #066"'), id="agent"),
])
def test_both_runs_allow_a_staged_removal(tmp_path, monkeypatch, outside, payload):
    repo = _repo_with_secrets_tracked(tmp_path, monkeypatch, outside, "x.pem")
    _git(repo, "rm", "-q", "x.pem")
    result = _pre_commit(repo, payload)
    assert result.returncode == 0, result.stdout + result.stderr


def _modify(repo: Path) -> None:
    _stage_bytes(repo, "x.pem", b"other material\n")


def _to_symlink(repo: Path) -> None:
    _stage_link(repo, "x.pem", "skills/old/notes.md")


def _to_gitlink(repo: Path) -> None:
    _git(repo, "update-index", "--cacheinfo", f"160000,{'1' * 40},x.pem")


def _add_gitlink(repo: Path) -> None:
    _git(repo, "update-index", "--add", "--cacheinfo", f"160000,{'1' * 40},vendor.key")


def _rename_into(repo: Path) -> None:
    _git(repo, "mv", "skills/old/notes.md", "y.pem")


def _rename_between(repo: Path) -> None:
    _git(repo, "mv", "x.pem", "y.pem")


def _delete_and_add(repo: Path) -> None:
    _git(repo, "rm", "-q", "x.pem")
    _stage_bytes(repo, "server.pem ", b"new material\n")


@pytest.mark.parametrize(("change", "named"), [
    pytest.param(_modify, "x.pem", id="modification"),
    pytest.param(_to_symlink, "x.pem", id="type_change_to_symlink"),
    pytest.param(_to_gitlink, "x.pem", id="type_change_to_gitlink"),
    pytest.param(_add_gitlink, "vendor.key", id="gitlink"),
    pytest.param(_rename_into, "y.pem", id="rename_into"),
    pytest.param(_rename_between, "y.pem", id="rename_between"),
    pytest.param(_delete_and_add, "server.pem ", id="removal_with_an_addition"),
])
def test_every_other_change_of_a_forbidden_file_is_refused(
    tmp_path, monkeypatch, outside, change, named
):
    repo = _repo_with_secrets_tracked(tmp_path, monkeypatch, outside, "x.pem")
    change(repo)
    result = _commit(repo)
    assert result.returncode != 0, result.stdout + result.stderr
    assert f"Forbidden file staged: {named}\n" in result.stdout + result.stderr


@pytest.mark.parametrize("name", [
    ".pem", ".key", "server.pem.", "server.pem ", "server.pem\t", "secrets.json\u00a0",
])
def test_a_commit_that_adds_a_padded_secret_name_is_refused(
    tmp_path, monkeypatch, outside, name
):
    repo = _repo_with_secrets_tracked(tmp_path, monkeypatch, outside)
    _stage_bytes(repo, name, b"material\n")
    result = _commit(repo)
    assert result.returncode != 0, result.stdout + result.stderr
    assert f"Forbidden file staged: {name}\n" in result.stdout + result.stderr
    assert name not in _head_files(repo)


# --- D16 / D17: phrases in a .json, and a waiver that needs a reason ---------
#
# Every value is invented and joined at run time.

LETTERS = "qZkRmWvT" + "bNxLpHsJ"
BEHIND = "Vd" + "Kp7mQx2RtZ9wLs"

JSON_REMEDY = (
    'If this is a false positive, add , "//": "# secret-scan: allow <reason>" '
    'right after that value, on the same line; if that object already has "//", '
    'use another key, such as "//2"; in an array of strings, put the marker '
    "inside the string. The reason is required and starts with a letter or a "
    "digit. The waiver is printed on every commit."
)


def _refusal(tmp_path, monkeypatch, capsys, filename: str, body: str) -> str:
    """Stages one file that the gate must refuse and returns what it printed."""
    _isolate_git(monkeypatch)
    _repo_with_staged(tmp_path, {filename: body})
    monkeypatch.chdir(tmp_path)
    assert not on_commit.audit_secret_shielding()
    return capsys.readouterr().out


def _without_duplicate_keys(pairs: list) -> dict:
    assert len({key for key, _ in pairs}) == len(pairs), "duplicate key"
    return dict(pairs)


@pytest.mark.parametrize("filename", ["en.json", "en.json.example"])
def test_the_refusal_of_a_json_file_gives_the_json_remedy(
        tmp_path, monkeypatch, capsys, filename):
    body = '{\n  "password": "Contrase\u00f1a"\n}\n'
    out = _refusal(tmp_path, monkeypatch, capsys, filename, body)
    assert out == (
        "\u274c [ON_COMMIT] Secret Violation: Hardcoded secret assigned to "
        f"'password' in {filename}. {JSON_REMEDY}\n"
    )


@pytest.mark.parametrize("template", [
    '{{\n  "password": "Contrase\u00f1a"{member}\n}}\n',
    '{{\n  "password": "Contrase\u00f1a"{member},\n  "title": "Login"\n}}\n',
    '{{\n  "form": {{\n    "password": "Contrase\u00f1a"{member}\n  }}\n}}\n',
    '{{"title": "Login", "password": "Contrase\u00f1a"{member}, "a": 1}}\n',
], ids=["last-member", "not-last", "nested", "one-line"])
def test_the_member_of_the_json_remedy_waives_and_keeps_the_json_valid(template):
    member = JSON_REMEDY.split("add ")[1].split(" right after")[0]
    body = template.format(member=member.replace("<reason>", "ui label"))
    json.loads(body, object_pairs_hook=_without_duplicate_keys)
    assert on_commit.find_hardcoded_secret(body, Path("en.json")) is None


def test_a_second_member_under_another_key_waives_a_second_value():
    body = (
        '{\n  "password": "Contrase\u00f1a", "//": "# secret-scan: allow ui label",\n'
        '  "api_key": "' + LETTERS + '", "//2": "# secret-scan: allow ui label"\n}\n'
    )
    json.loads(body, object_pairs_hook=_without_duplicate_keys)
    assert on_commit.find_hardcoded_secret(body, Path("en.json")) is None


def test_the_refusal_of_another_file_asks_for_the_marker_on_the_line(
        tmp_path, monkeypatch, capsys):
    body = f'password = "{LIVE}"\n'
    out = _refusal(tmp_path, monkeypatch, capsys, "app.py", body)
    assert out == (
        "\u274c [ON_COMMIT] Secret Violation: Hardcoded secret assigned to "
        "'password' in app.py. If this is a false positive, append "
        "`# secret-scan: allow <reason>` to that line \u2014 the reason is "
        "required and the waiver is printed on every commit. The reason starts "
        "with a letter or a digit.\n"
    )


@pytest.mark.parametrize("filename,value", [
    ("en.json", "Enter your password"),
    ("en.json", "Confirm password"),
    ("en.json", "Introduce tu contrase\u00f1a"),
    ("en.json", "Mot de passe oubli\u00e9 ?"),
    ("en.json.example", "Enter your password"),
    ("locale/EN.JSON", "Enter your password"),
], ids=["enter", "confirm", "spanish", "french", "example", "upper-case"])
def test_a_phrase_in_a_json_file_is_not_flagged(filename, value):
    body = f'{{"password": "{value}"}}\n'
    assert on_commit.find_hardcoded_secret(body, Path(filename)) is None


NOT_A_PHRASE = {
    "trailing-space": LETTERS + " ",
    "leading-space": " " + LETTERS,
    "two-spaces": LETTERS + "  word",
    "one-word": "Contrase\u00f1a",
    "no-break-space": LETTERS + "\u00a0" + LETTERS,
    "ideographic-space": LETTERS + "\u3000" + LETTERS,
    "phrase-with-no-break-space": "Enter your\u00a0password",
    "phrase-with-tab": "Enter your\tpassword",
    "digit": "my " + "passw0rd",
    "split-token": "sk abc1 " + "def2 ghi3",
    "number": "Use at least 12 characters",
    "superscript-digit": "my password \u00b2",
    "connection-string": "Server=db;User Id=sa;" + "Password=secretword;",
    "equals": "a phrase = " + "value",
    "bearer": "Bearer " + LETTERS,
    "bearer-colon": "bearer: " + LETTERS,
    "basic": "Basic " + LETTERS,
    "token": "Token " + LETTERS,
    "upper-bearer": "BEARER " + LETTERS,
}


@pytest.mark.parametrize("value", NOT_A_PHRASE.values(), ids=NOT_A_PHRASE)
def test_a_json_value_that_is_not_a_phrase_is_flagged(value):
    body = f'{{"password": "{value}"}}\n'
    assert on_commit.find_hardcoded_secret(body, Path("en.json")) == "password"


@pytest.mark.parametrize("path", [Path("a.ts"), Path("a.jsonc"), Path("a.yaml"), None],
                         ids=["ts", "jsonc", "yaml", "no-path"])
def test_a_phrase_outside_a_json_file_is_flagged(path):
    body = '{"password": "Enter your password"}\n'
    assert on_commit.find_hardcoded_secret(body, path) == "password"


def test_the_other_forms_still_flag_a_phrase_in_a_json_file():
    body = 'password = "' + 'Enter your password"\n'
    assert on_commit.find_hardcoded_secret(body, Path("en.json")) == "password"


def _marked(token: str, opening: str, closing: str = "") -> str:
    """One line with a finding, then `opening`, a reason, `closing` and a token."""
    return f'password: "{LIVE}" {opening}legacyreason {token}{closing}'


@pytest.mark.parametrize("filename,line", [
    ("a.json", '{"password": "' + LIVE + '", "//": "# secret-scan: allow legacyreason '
               + BEHIND + '"}'),
    ("a.jsonc", _marked(BEHIND, "// # secret-scan: allow ")),
    ("a.yaml", '{password: "' + LIVE + '", n: "# secret-scan: allow legacyreason", o: '
               + BEHIND + "}"),
    ("a.js", _marked(BEHIND, "/* # secret-scan: allow ", " */")),
    ("a.html", _marked(BEHIND, "<!-- # secret-scan: allow ", " -->")),
    ("a.csv", _marked(BEHIND, ",# secret-scan: allow ")),
    ("a.tsv", _marked(BEHIND, "\t# secret-scan: allow ")),
    ("a.txt", _marked(BEHIND, ". # secret-scan: allow ")),
], ids=["json", "jsonc", "yaml", "js", "html", "csv", "tsv", "txt"])
def test_the_announcement_prints_no_text_of_the_line(
        tmp_path, monkeypatch, capsys, filename, line):
    _isolate_git(monkeypatch)
    _repo_with_staged(tmp_path, {filename: "\n\n" + line + "\n"})
    monkeypatch.chdir(tmp_path)
    assert on_commit.audit_secret_shielding()
    out = capsys.readouterr().out
    assert out == (
        "\u2139\ufe0f  [ON_COMMIT] Secret scan waived for 'password' "
        f"in {filename}, line 3.\n"
    )


@pytest.mark.parametrize("filename,tail", [
    ("a.json", ', "//": "# secret-scan: allow "}'),
    ("a.json", ', "//": "# secret-scan: allow"}'),
    ("a.jsonc", ', "//": "# secret-scan: allow "}'),
    ("a.js", " /* # secret-scan: allow */"),
    ("a.html", " <!-- # secret-scan: allow -->"),
    ("a.tsv", "\t# secret-scan: allow\t" + BEHIND),
    ("a.py", "  # secret-scan: allow <reason>"),
    ("a.py", "  # secret-scan: allowed by CI"),
    ("a.py", "  # secret-scan: allow _private"),
    ("a.py", "  # secret-scan: allow \u00a0x"),
    ("a.py", "  # secret-scan: allow    "),
], ids=["quote", "quote-no-space", "jsonc", "star-slash", "html-close", "tab",
        "angle", "allowed", "underscore", "no-break-space", "blanks"])
def test_a_marker_without_a_reason_waives_nothing(filename, tail):
    line = f'password: "{LIVE}"' + tail + "\n"
    assert on_commit.find_hardcoded_secret(line, Path(filename)) == "password"


@pytest.mark.parametrize("filename,reason", [
    ("a.yaml", "rotated by CI"),
    ("a.py", "clave p\u00fablica de l'\u00e9quipe (demo)"),
    ("a.py", "\u00faltima rotaci\u00f3n"),
    ("a.py", "2027 rotation"),
    ("a.py", "   three spaces before the reason"),
], ids=["yaml", "accents", "accented-first", "digit-first", "several-spaces"])
def test_a_marker_with_a_reason_waives_and_names_its_line(filename, reason, capsys):
    content = f'first: 1\nsecond: 2\npassword: "{LIVE}"  # secret-scan: allow {reason}\n'
    path = Path(filename)
    assert on_commit.find_hardcoded_secret(content, path) is None
    on_commit.announce_waivers(content, path, filename)
    assert capsys.readouterr().out.endswith(
        f"waived for 'password' in {filename}, line 3.\n")


def test_every_announced_waiver_names_its_own_line(capsys):
    """Two forms find these in an order that is not the order of the lines."""
    marker = "  # secret-scan: allow demo\n"
    content = (
        f'const password = "{LIVE}"{marker}'
        "plain line\n"
        f"API_KEY={LIVE}{marker}"
        "plain line\n"
        f'const secret = "{LIVE}"{marker}'
    )
    on_commit.announce_waivers(content, Path("a.js"), "a.js")
    found = sorted(capsys.readouterr().out.splitlines())
    assert [line.split("for ")[1] for line in found] == [
        "'API_KEY' in a.js, line 3.",
        "'password' in a.js, line 1.",
        "'secret' in a.js, line 5.",
    ]


# --- D20: a .gitmodules does not hide a gitlink (KI-066-18) ------------------


def _set_gitlink(repo: Path, name: str, digit: str) -> None:
    """Stages a gitlink at `name` whose commit id repeats `digit`."""
    _git(repo, "update-index", "--add", "--cacheinfo", f"160000,{digit * 40},{name}")


def _stage_ignoring_gitmodules(repo: Path, name: str) -> None:
    """Stages a `.gitmodules` that asks git to ignore the gitlink at `name`."""
    body = f'[submodule "m"]\n\tpath = {name}\n\turl = ./m\n\tignore = all\n'
    _stage_bytes(repo, ".gitmodules", body.encode())


def _staged_gitlink_change(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, outside: Path,
    change: str, name: str,
) -> Path:
    """Stages one gitlink change in a repository with the `pre-commit` hook.

    Args:
        tmp_path: Directory that becomes the repository root.
        monkeypatch: Fixture used to drop the machine's git configuration.
        outside: Directory outside the repository, for the hook.
        change: `add`, `move` or `remove`.
        name: Path of the gitlink.
    """
    repo = _committed_skill(tmp_path, monkeypatch)
    if change != "add":
        _set_gitlink(repo, name, "1")
        _git(repo, "commit", "-q", "-m", "link")
    _install_pre_commit(repo, outside)
    if change == "remove":
        _git(repo, "update-index", "--force-remove", name)
    else:
        _set_gitlink(repo, name, "2")
    return repo


@pytest.mark.parametrize("hiding", ["gitmodules", "nothing", "repository_config"])
@pytest.mark.parametrize("change", ["add", "move"])
def test_a_gitlink_at_a_forbidden_name_is_refused(
    tmp_path, monkeypatch, outside, change, hiding
):
    repo = _staged_gitlink_change(tmp_path, monkeypatch, outside, change, "vendor.key")
    if hiding == "gitmodules":
        _stage_ignoring_gitmodules(repo, "vendor.key")
    if hiding == "repository_config":
        _git(repo, "config", "diff.ignoreSubmodules", "all")
    result = _commit(repo)
    assert result.returncode != 0, result.stdout + result.stderr
    assert "Forbidden file staged: vendor.key\n" in result.stdout + result.stderr


@pytest.mark.parametrize("ignored", [True, False], ids=["ignore_all", "no_ignore"])
@pytest.mark.parametrize(("change", "name"), [
    ("remove", "vendor.key"),
    ("add", "vendor/sub"),
    ("move", "vendor/sub"),
    ("remove", "vendor/sub"),
])
def test_an_allowed_gitlink_change_is_committed(
    tmp_path, monkeypatch, outside, change, name, ignored
):
    repo = _staged_gitlink_change(tmp_path, monkeypatch, outside, change, name)
    if ignored:
        _stage_ignoring_gitmodules(repo, name)
    result = _commit(repo)
    assert result.returncode == 0, result.stdout + result.stderr


@pytest.mark.parametrize("skip_deletions", [False, True])
@pytest.mark.parametrize("no_renames", [False, True])
def test_every_staged_list_holds_an_ignored_gitlink(
    tmp_path, monkeypatch, no_renames, skip_deletions
):
    repo = _committed_skill(tmp_path, monkeypatch)
    _set_gitlink(repo, "vendor/sub", "1")
    _stage_ignoring_gitmodules(repo, "vendor/sub")
    listed = on_commit.get_staged_files(no_renames, skip_deletions)
    assert "vendor/sub" in listed
