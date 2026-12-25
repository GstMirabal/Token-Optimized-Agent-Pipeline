"""Tests for hooks/on_commit.py — the PreToolUse gate that can block real
commits/pushes. Covers the RA-12 push guard, commit message validation, the
Three-File Skill Standard audit, and the hardcoded-secret scan (F-086-S2)."""
import codecs
import json
import os
import subprocess
import sys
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

    def _run(args, **kwargs):
        if args[:2] == ["git", "ls-files"]:
            raise subprocess.CalledProcessError(128, args)
        return real_run(args, **kwargs)

    monkeypatch.setattr(on_commit.subprocess, "run", _run)
    assert not on_commit.audit_three_file_standard()
    assert "skills/old: index query failed" in capsys.readouterr().out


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

    def _run(args, **kwargs):
        if args[:2] == ["git", "show"]:
            raise subprocess.CalledProcessError(128, args)
        return real_run(args, **kwargs)

    monkeypatch.setattr(on_commit.subprocess, "run", _run)
    assert not on_commit.audit_three_file_standard()
    assert "skills/old: index query failed" in capsys.readouterr().out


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
    ("values.yaml",        {"SECRET_ASSIGNMENT", "UNQUOTED_ASSIGNMENT", "QUERY_STRING_SECRET", "PRIVATE_KEY_BLOCK", "YAML_SECRET"}),
    ("values.YAML",        {"SECRET_ASSIGNMENT", "UNQUOTED_ASSIGNMENT", "QUERY_STRING_SECRET", "PRIVATE_KEY_BLOCK", "YAML_SECRET"}),
    ("config.yml.example", {"SECRET_ASSIGNMENT", "UNQUOTED_ASSIGNMENT", "QUERY_STRING_SECRET", "PRIVATE_KEY_BLOCK", "YAML_SECRET"}),
    ("Dockerfile",         {"SECRET_ASSIGNMENT", "UNQUOTED_ASSIGNMENT", "QUERY_STRING_SECRET", "PRIVATE_KEY_BLOCK", "DOCKERFILE_SECRET"}),
    ("Dockerfile.prod",    {"SECRET_ASSIGNMENT", "UNQUOTED_ASSIGNMENT", "QUERY_STRING_SECRET", "PRIVATE_KEY_BLOCK", "DOCKERFILE_SECRET"}),
    ("api.Dockerfile",     {"SECRET_ASSIGNMENT", "UNQUOTED_ASSIGNMENT", "QUERY_STRING_SECRET", "PRIVATE_KEY_BLOCK", "DOCKERFILE_SECRET"}),
    ("settings.py",        {"SECRET_ASSIGNMENT", "UNQUOTED_ASSIGNMENT", "QUERY_STRING_SECRET", "PRIVATE_KEY_BLOCK"}),
    ("Makefile",           {"SECRET_ASSIGNMENT", "UNQUOTED_ASSIGNMENT", "QUERY_STRING_SECRET", "PRIVATE_KEY_BLOCK"}),
])
def test_secret_forms_for_selects_by_format(filename, expected):
    by_pattern = {
        id(on_commit.SECRET_ASSIGNMENT): "SECRET_ASSIGNMENT",
        id(on_commit.UNQUOTED_ASSIGNMENT): "UNQUOTED_ASSIGNMENT",
        id(on_commit.QUERY_STRING_SECRET): "QUERY_STRING_SECRET",
        id(on_commit.PRIVATE_KEY_BLOCK): "PRIVATE_KEY_BLOCK",
        id(on_commit.YAML_SECRET): "YAML_SECRET",
        id(on_commit.DOCKERFILE_SECRET): "DOCKERFILE_SECRET",
    }
    selected = {by_pattern[id(f)] for f in on_commit.secret_forms_for(Path(filename))}
    assert selected == expected


def test_secret_forms_for_without_a_path_takes_the_safe_subset():
    selected = on_commit.secret_forms_for(None)
    assert on_commit.YAML_SECRET not in selected
    assert on_commit.DOCKERFILE_SECRET not in selected
    assert on_commit.UNQUOTED_ASSIGNMENT in selected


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
    assert "'api_key'" in out and "rotated by CI" in out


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


def _chain_env(tmp_path, monkeypatch, *, base="abc123", result=None, exc=None):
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
    return calls


def _proc(code, out="", err=""):
    return subprocess.CompletedProcess([], code, out, err)


def test_fix_commit_calls_chain_script_with_range(tmp_path, monkeypatch, capsys):
    calls = _chain_env(tmp_path, monkeypatch, result=_proc(0, "1 chain"))
    on_commit.warn_remediation_chain("fix(x): y #058")
    assert len(calls) == 1
    assert calls[0][-2:] == ["--range", "abc123..HEAD"]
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

    def _run(args, **kwargs):
        if args[:2] == ["git", "ls-files"]:
            raise subprocess.CalledProcessError(128, args)
        return real_run(args, **kwargs)

    monkeypatch.setattr(on_commit.subprocess, "run", _run)
    with pytest.raises(SystemExit) as refusal:
        on_commit.audit_secret_shielding()
    assert refusal.value.code == 2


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


def test_a_failing_state_mirror_does_not_block(tmp_path, monkeypatch):
    repo = _committed_skill(tmp_path, monkeypatch)
    (repo / "docs").mkdir()
    (repo / "docs" / "active_state.json").write_text("{}")
    (repo / ".agent_state").write_text("a file where the mirror wants a directory\n")
    result = _pre_commit(repo)
    assert result.returncode == 0, result.stdout + result.stderr
    assert "state mirror failed" in result.stderr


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


def test_a_name_declared_a_second_time_is_an_addition(tmp_path, monkeypatch):
    repo = _committed_skill(tmp_path, monkeypatch)
    _commit_bytes(repo, "package.json", b'{\n"test": "run"\n}\n')
    _stage_bytes(repo, "package.json", b'{\n"test": "run",\n"test": "^1"\n}\n')
    assert on_commit.newly_added_dependencies(["package.json"]) == {"test"}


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


# --- A requirements file is judged by requirements syntax (R3-1, KI-062-32) -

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
        pytest.param(PINNED + "--index-url=https://example.invalid/simple\n"
                     "--extra-index-url https://example.invalid/more\n", id="indexes"),
        pytest.param(PINNED + "-r=other.txt\n-c constraints.txt\n--no-binary=:all:\n"
                     "--prefer-binary\n", id="includes_and_flags"),
        pytest.param(PINNED + "-e .\n-e ./lib[dev]\n--editable=../other\n./wheels\n",
                     id="local_paths"),
    ],
)
def test_pip_options_and_local_paths_are_not_dependencies(tmp_path, monkeypatch, after):
    assert _new_after(tmp_path, monkeypatch, "requirements.txt", PINNED, after) == set()


@pytest.mark.parametrize(
    "line,name",
    [
        pytest.param("requests", "requests", id="bare"),
        pytest.param("requests[socks]>=2", "requests", id="extras"),
        pytest.param('requests ; python_version<"3.9"', "requests", id="marker"),
        pytest.param("requests @ https://example.invalid/r.tar.gz", "requests", id="at_url"),
        pytest.param("requests  # a note", "requests", id="comment"),
        pytest.param("requests \\\n    >=2", "requests", id="continuation"),
        pytest.param("# a note \\\nrequests", "requests", id="after_comment_backslash"),
        pytest.param("Zope.Interface==5 --hash=sha256:aa", "zope-interface", id="spelling"),
        pytest.param("-e git+https://example.invalid/o/r.git@v1#egg=My_Pkg", "my-pkg",
                     id="editable_egg"),
        pytest.param("git+https://example.invalid/o/r.git@v1",
                     "git+https://example.invalid/o/r.git", id="url_without_name"),
    ],
)
def test_every_requirement_form_is_a_dependency(tmp_path, monkeypatch, line, name):
    after = f"flask==1\n{line}\n"
    assert _new_after(
        tmp_path, monkeypatch, "requirements.txt", "flask==1\n", after
    ) == {name}


@pytest.mark.parametrize(
    "before,after",
    [
        pytest.param("Flask_Login==1\n", "flask-login==2\n", id="respelled"),
        pytest.param("-e git+https://example.invalid/o/r.git@v1\n",
                     "-e git+https://example.invalid/o/r.git@v2\n", id="ref_bump"),
        pytest.param("git+ssh://git@example.invalid/o/r@v1\n",
                     "git+ssh://git@example.invalid/o/r@v2\n", id="ssh_ref_bump"),
    ],
)
def test_maintenance_of_a_requirement_adds_nothing(tmp_path, monkeypatch, before, after):
    assert _new_after(tmp_path, monkeypatch, "requirements.txt", before, after) == set()


@pytest.mark.parametrize(
    "name,added",
    [
        pytest.param("docs/requirements.md", "Overview\nPython\n", id="markdown"),
        pytest.param("docs/requirements_notes.txt",
                     "Python: 3.9\nUsers = many\nThe system shall log in.\n", id="text"),
    ],
)
def test_prose_under_a_requirements_path_adds_nothing(tmp_path, monkeypatch, name, added):
    assert _new_after(tmp_path, monkeypatch, name, "# title\n", added) == set()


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


# The expected names are what pip 26.0.1 declares for each text, except that a
# local path or file declares nothing, a requirement given by address alone is
# named by its address, and conda's `name=version`, which pip rejects, counts.
_SHA = "--hash=sha256:aa"
_REPO = "git+https://h.invalid/o/r.git"


def _row(row_id: str, text: str, *names: str, file: str = "requirements.txt"):
    """Builds one row of the table below."""
    return pytest.param(file, text, set(names), id=row_id)


@pytest.mark.parametrize(
    "path,text,names",
    [
        _row("bare", "requests", "requests"),
        _row("pinned", "requests==2.31.0", "requests"),
        _row("lower_bound", "requests>=2", "requests"),
        _row("upper_bound", "requests < 3", "requests"),
        _row("compatible", "requests~=2.0", "requests"),
        _row("not_equal", "requests!=2.0", "requests"),
        _row("arbitrary", "requests===2.0", "requests"),
        _row("two_clauses", "requests>=2,<3", "requests"),
        _row("parenthesised", "requests (>=2.0)", "requests"),
        _row("empty_parentheses", "requests ()", "requests"),
        _row("parentheses_spaced", "requests ( >=2.0 )", "requests"),
        _row("marker_double_quoted", 'requests; "3" < python_version', "requests"),
        _row("short_option", "requests -C key=value", "requests"),
        _row("extras", "requests[socks]", "requests"),
        _row("extras_spaced", "requests [ socks , security ] >= 2", "requests"),
        _row("spelling", "Zope.Interface", "zope-interface"),
        _row("marker_quoted", "requests ; python_version<'3.9'", "requests"),
        _row("marker_reversed", "requests; '3' < python_version", "requests"),
        _row("marker_group", "requests ; (os_name=='posix')", "requests"),
        _row("marker_in", "requests ; sys_platform in 'linux'", "requests"),
        _row("marker_not_in", "requests ; sys_platform not in 'win32'", "requests"),
        _row("marker_dotted", "requests ; os.name == 'posix'", "requests"),
        _row("marker_empty", "requests;", "requests"),
        _row("at_url", "requests @ https://h.invalid/r.tar.gz", "requests"),
        _row("at_url_tight", "requests@https://h.invalid/r.whl", "requests"),
        _row("at_url_extras", "requests[socks] @ https://h.invalid/r.zip", "requests"),
        _row("at_file", "requests @ file:///src/requests", "requests"),
        _row("at_vcs", f"requests @ {_REPO}@v1", "requests"),
        _row("hash_option", f"requests==2 {_SHA}", "requests"),
        _row("hash_continued", f"requests==2 \\\n    {_SHA} \\\n    {_SHA}", "requests"),
        _row("comment", "requests  # a note", "requests"),
        _row("comment_line", "# requests"),
        _row("comment_indented", "    # requests"),
        _row("hash_inside_word", "requests#egg"),
        _row("comment_continues", "# a note \\\nrequests", "requests"),
        _row("comment_ends_join", "requests\\\n# a note", "requests"),
        _row("trailing_comment_joins", "flask # note \\\nrequests", "flask"),
        _row("join_before_comment", "flask \\\n# note \\\nrequests", "flask", "requests"),
        _row("indented_comment_continues", "   # c \\\nrequests", "requests"),
        _row("backslash_both_ends", "\\requests \\\n>=2", "requests"),
        _row("comment_continued_last", "requests # c \\", "requests"),
        _row("continued_name", "requ\\\nests", "requests"),
        _row("continued_last", "requests \\", "requests"),
        _row("leading_backslash", "\\\nrequests \\\n>=2", "requests"),
        _row("crlf", "requests\r\nflask\r\n", "requests", "flask"),
        _row("indented", "   requests   ", "requests"),
        _row("index", "--index-url https://h.invalid/simple"),
        _row("include", "-r other.txt\n-c constraints.txt\n--no-binary=:all:"),
        _row("find_links", "--find-links https://h.invalid/w"),
        _row("lone_hash", _SHA),
        _row("editable_dot", "-e ."),
        _row("editable_name", "-e common"),
        _row("editable_name_extras", "-e common[dev]"),
        _row("editable_long", "--editable=common"),
        _row("editable_glued", "-ecommon"),
        _row("editable_path", "-e ./lib[dev]"),
        _row("editable_file", "-e file:///src/lib#egg=lib"),
        _row("editable_vcs_file", "-e git+file:///src/lib#egg=lib"),
        _row("editable_vcs", f"-e {_REPO}@v1", _REPO),
        _row("editable_egg", f"--editable={_REPO}@v1#egg=My_Pkg", "my-pkg"),
        _row("editable_at", f"-e pkg @ {_REPO}", "pkg"),
        _row("editable_quoted_at", f'-e "pkg @ {_REPO}"', "pkg"),
        _row("editable_quoted_url", f"-e '{_REPO}@v1'", _REPO),
        _row("editable_quoted_split", f'-e " \\\n{_REPO}#egg=pkg"', "pkg"),
        _row("editable_abbreviated", f"--ed={_REPO}#egg=pkg", "pkg"),
        _row("editable_scp", "-e git+git@h.invalid:o/r.git#egg=pkg", "pkg"),
        _row("editable_scp_ref", "-e git+git@h.invalid:o/r.git@v1", "git+git@h.invalid:o/r.git"),
        _row("scp_without_ref", "git+git@h.invalid:o/r.git", "git+git@h.invalid:o/r.git"),
        _row("path_dot", "./wheels"),
        _row("path_parent", "../lib"),
        _row("path_nested", "libs/common"),
        _row("file_url", "file:///src/lib"),
        _row("vcs_file_url", "git+file:///src/lib"),
        _row("hg_file_url", "hg+file:///src/lib"),
        *[_row(f"archive_{suffix}", f"foo-1.0{suffix}") for suffix in (
            ".whl", ".zip", ".tar", ".tar.gz", ".tgz", ".tar.bz2", ".tbz",
            ".tar.xz", ".txz", ".tlz", ".tar.lz", ".tar.lzma")],
        _row("wheel_tagged", "foo-1.0-py3-none-any.whl"),
        _row("archive_uppercase", "Foo-1.0.TAR.GZ"),
        _row("archive_extras", "foo-1.0.tar.gz [dev]"),
        _row("archive_marker", "foo-1.0.zip ; os_name=='posix'"),
        _row("archive_hash", f"foo-1.0.whl {_SHA}"),
        _row("archive_empty_extras", "a.zip[]", "a-zip"),
        _row("gz_is_no_archive", "foo.gz", "foo-gz"),
        _row("url_archive", "https://h.invalid/p/r.tar.gz", "https://h.invalid/p/r.tar.gz"),
        _row("url_egg", f"{_REPO}@v1#egg=My_Pkg", "my-pkg"),
        _row("url_ref", f"{_REPO}@v1", _REPO),
        _row("url_branch_ref", f"{_REPO}@feature/x", _REPO),
        _row("url_query", "https://h.invalid/r.zip?token=1", "https://h.invalid/r.zip"),
        _row("url_fragment", f"{_REPO}#subdirectory=a", _REPO),
        _row("url_egg_second", f"{_REPO}#subdirectory=a&egg=pkg", "pkg"),
        _row("url_vcs_no_ref_quoted", f'-e "{_REPO}"', _REPO),
        _row("url_login", "git+ssh://git@h.invalid/o/r", "git+ssh://git@h.invalid/o/r"),
        _row("url_login_ref", "git+ssh://git@h.invalid/o/r@v1", "git+ssh://git@h.invalid/o/r"),
        _row("url_scope", "https://h.invalid/@scope/r", "https://h.invalid/@scope/r"),
        _row("url_scope_ref", "git+https://h.invalid/@scope/r@v1",
             "git+https://h.invalid/@scope/r"),
        _row("url_at_no_vcs", "https://h.invalid/r@2.zip", "https://h.invalid/r@2.zip"),
        _row("hg_ref", "hg+http://h.invalid/r@v1", "hg+http://h.invalid/r"),
        _row("svn_ref", "svn://h.invalid/r@12", "svn://h.invalid/r"),
        _row("bzr_ref", "bzr+https://h.invalid/r@7", "bzr+https://h.invalid/r"),
        _row("static_http_ref", "hg+static-http://h.invalid/r@v1",
             "hg+static-http://h.invalid/r"),
        _row("conda", "numpy=1.26", "numpy"),
        _row("conda_build", "numpy=1.26=py39_0", "numpy"),
        _row("conda_star", "numpy=1.*", "numpy"),
        _row("assignment", "timeout = 30"),
        _row("assignment_word", "mode=fast"),
        _row("assignment_tail", "retries=3 times"),
        _row("prose", "Security is mandatory"),
        _row("prose_parentheses", "Security (mandatory)"),
        _row("prose_semicolon", "Users; many of them"),
        _row("prose_colon", "Note: read this"),
        _row("lock_file", f"requests==2 \\\n    {_SHA}", "requests", file="requirements.lock"),
        _row("no_suffix", f"requests \\\n    {_SHA}", "requests", file="requirements"),
        _row("in_file", "requests", "requests", file="requirements.in"),
        _row("pip_file", "requests", "requests", file="requirements.pip"),
        _row("upper_suffix", "requests", "requests", file="requirements.TXT"),
        _row("manifest_like_suffix", "requests", file="pyproject.toml.lock"),
        _row("other_manifest", "requests", file="package.json"),
    ],
)
def test_a_requirements_file_declares_what_pip_reads_in_it(path, text, names):
    assert {name for _, name in on_commit._declared_names(path, text)} == names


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
