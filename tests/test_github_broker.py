"""Tests for scripts/github_broker.py (Sprint 060 unit A-03).

No network, no real key: HTTP and subprocess calls are replaced by recorders, and the
only key used is a throwaway RSA key generated into `tmp_path` by `openssl`.
"""

from __future__ import annotations

import base64
import importlib
import io
import json
import os
import re
import shutil
import ssl
import subprocess
import sys
import urllib.error
from pathlib import Path
from typing import Any

import pytest

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
broker_mod = importlib.import_module("github_broker")

TOKEN = "ghs_throwaway_installation_token"
SHA = "a" * 40
ROOT = "b" * 40
ROOT2 = "c" * 40
MAIN = "d" * 40
WORKFLOWS = "e" * 40
OTHER_WORKFLOWS = "f" * 40
DOT_GITHUB = {SHA: "1" * 40, MAIN: "2" * 40}
REQUIRED = ["lint", "test", "audit"]
REAL_RUN_COMMAND = broker_mod.run_command


class Recorder:
    """Records HTTP and command calls and replays scripted HTTP replies."""

    def __init__(self) -> None:
        self.http: list[tuple[str, str, dict[str, Any] | None]] = []
        self.commands: list[list[str]] = []
        self.envs: list[dict[str, str] | None] = []
        self.routes: dict[tuple[str, str], tuple[int, Any]] = {}
        self.origin_lookups: list[list[str]] = []
        self.origin: str | None = "https://github.com/owner/repo.git"
        self.roots: list[str] = [ROOT]
        self.roots_rc = 0
        self.root_lookups: list[list[str]] = []

    def http_json(self, method: str, url: str, token: str, payload: Any = None) -> tuple[int, Any]:
        self.http.append((method, url, payload))
        if url.endswith("/access_tokens"):
            return 201, {"token": TOKEN}
        reply = self.routes.get((method, url.split("/repos/owner/repo")[-1]))
        if reply is not None:
            return reply
        return 404, {"message": "not scripted"}

    def origin_reply(self, args: list[str]) -> Any:
        self.origin_lookups.append(args)
        if self.origin is None:
            return subprocess.CompletedProcess(args, 1, b"", b"")
        return subprocess.CompletedProcess(args, 0, self.origin.encode() + b"\n", b"")

    def run_command(self, args: list[str], env: Any = None, stdin: Any = None) -> Any:
        verb = next((v for v in ("config", "init", "rev-list") if v in args[3:6]), "")
        if verb == "config":
            return self.origin_reply(args)
        if verb == "init":
            return subprocess.CompletedProcess(args, 0, b"", b"")
        if verb == "rev-list":
            self.root_lookups.append(args)
            out = "".join(r + "\n" for r in self.roots).encode()
            return subprocess.CompletedProcess(args, self.roots_rc, out, b"")
        self.commands.append(args)
        self.envs.append(env)
        return subprocess.CompletedProcess(args, 0, b"ok", b"")


@pytest.fixture
def rec(monkeypatch: pytest.MonkeyPatch) -> Recorder:
    recorder = Recorder()
    monkeypatch.setattr(broker_mod, "http_json", recorder.http_json)
    monkeypatch.setattr(broker_mod, "run_command", recorder.run_command)
    return recorder


BRANCHES = ["ai-sprint/060", "hotfix/H-001", "deploy-notes/059"]


@pytest.fixture
def broker(tmp_path: Path, rec: Recorder, monkeypatch: pytest.MonkeyPatch) -> Any:
    refs = tmp_path / "clone" / ".git" / "refs" / "heads"
    for branch in BRANCHES:
        (refs / branch).parent.mkdir(parents=True, exist_ok=True)
        (refs / branch).write_text(SHA + "\n")
    monkeypatch.chdir(tmp_path / "clone")
    config = {
        "app_id": "123",
        "installation_id": "456",
        "repository": "owner/repo",
        "required_checks": REQUIRED,
        "root_commits": [ROOT],
    }
    (tmp_path / "keys").mkdir()
    instance = broker_mod.Broker(tmp_path, config)
    # Skip the JWT signing: the token path is covered by test_app_jwt_is_signed.
    instance.app_jwt = lambda: "jwt"  # type: ignore[method-assign]
    return instance


def pull(head: str = "ai-sprint/060", base: str = "main") -> tuple[int, Any]:
    return 200, {"head": {"ref": head, "sha": SHA}, "base": {"ref": base}, "state": "open"}


def checks(conclusion: str = "success", names: list[str] | None = None) -> tuple[int, Any]:
    runs = [{"name": n, "conclusion": conclusion} for n in (names or REQUIRED)]
    return 200, {"check_runs": runs}


# -- push_branch ---------------------------------------------------------------


@pytest.mark.parametrize("branch", BRANCHES)
def test_push_branch_allowed_without_force(broker: Any, rec: Recorder, branch: str) -> None:
    assert broker.call("push_branch", {"branch": branch}) == {"pushed": branch}
    args = rec.commands[-1]
    assert f"{SHA}:refs/heads/{branch}" in args
    assert not any(a.startswith(("--force", "+")) for a in args)


@pytest.mark.parametrize("branch", ["main", "feat/x", "ai-sprint/../main", "+ai-sprint/x", "ai-sprint"])
def test_push_branch_rejects_other_names(broker: Any, rec: Recorder, branch: str) -> None:
    with pytest.raises(broker_mod.BrokerRefusal):
        broker.call("push_branch", {"branch": branch})
    assert rec.commands == []


def test_push_branch_rejects_force(broker: Any, rec: Recorder) -> None:
    with pytest.raises(broker_mod.BrokerRefusal):
        broker.call("push_branch", {"branch": "ai-sprint/060", "force": True})
    assert rec.commands == []


def test_push_token_is_not_in_argv(broker: Any, rec: Recorder) -> None:
    broker.call("push_branch", {"branch": "ai-sprint/060"})
    assert all(TOKEN not in " ".join(c) for c in rec.commands)
    assert TOKEN in base64.b64decode(
        rec.envs[-1]["GIT_CONFIG_VALUE_0"].split("basic ")[1]
    ).decode()


# -- root-commit link (G-14) ---------------------------------------------------


def pushed(rec: Recorder) -> bool:
    return any("push" in c for c in rec.commands)


def test_push_branch_allowed_when_every_root_is_listed(broker: Any, rec: Recorder) -> None:
    rec.roots = [ROOT.upper(), ROOT2]
    broker.config["root_commits"] = [ROOT, ROOT2]
    assert broker.call("push_branch", {"branch": "ai-sprint/060"}) == {"pushed": "ai-sprint/060"}
    assert [a[-3:] for a in rec.root_lookups] == [["rev-list", "--max-parents=0", SHA]]
    assert pushed(rec)


def test_push_branch_refuses_unlisted_root(broker: Any, rec: Recorder) -> None:
    rec.roots = [ROOT, ROOT2]
    with pytest.raises(broker_mod.BrokerRefusal) as info:
        broker.call("push_branch", {"branch": "ai-sprint/060"})
    assert ROOT2 in str(info.value) and TOKEN not in str(info.value)
    assert not pushed(rec)


def test_push_branch_refuses_without_root_commits(broker: Any, rec: Recorder) -> None:
    del broker.config["root_commits"]
    with pytest.raises(broker_mod.BrokerRefusal):
        broker.call("push_branch", {"branch": "ai-sprint/060"})
    assert not pushed(rec)


@pytest.mark.parametrize("value", [[], "x" * 40, [ROOT[:39]], [ROOT, "g" * 40], [5], None])
def test_push_branch_refuses_empty_or_malformed_root_commits(
    broker: Any, rec: Recorder, value: Any
) -> None:
    broker.config["root_commits"] = value
    with pytest.raises(broker_mod.BrokerRefusal):
        broker.call("push_branch", {"branch": "ai-sprint/060"})
    assert not pushed(rec)


@pytest.mark.parametrize("failure", ["rc", "empty"])
def test_push_branch_refuses_when_rev_list_fails(broker: Any, rec: Recorder, failure: str) -> None:
    if failure == "rc":
        rec.roots_rc = 128
    else:
        rec.roots = []
    with pytest.raises(broker_mod.BrokerRefusal):
        broker.call("push_branch", {"branch": "ai-sprint/060"})
    assert not pushed(rec)


# -- working-directory repository check (H-010) --------------------------------

MATCHING_ORIGINS = [
    "https://github.com/owner/repo",
    "https://github.com/owner/repo.git",
    "git@github.com:owner/repo.git",
    "git@github.com:owner/repo",
    "ssh://git@github.com/owner/repo.git",
    "ssh://git@github.com/owner/repo",
    "https://github.com/Owner/Repo.git",
]
FOREIGN_ORIGINS = [
    "https://github.com/other/private-host.git",
    "git@github.com:owner/other.git",
    "https://example.com/owner/repo.git",
    "not a url",
    "",
]


def call_push(broker: Any) -> Any:
    return broker.call("push_branch", {"branch": "ai-sprint/060"})


@pytest.mark.parametrize("origin", FOREIGN_ORIGINS)
def test_push_refuses_when_cwd_origin_is_another_repository(
    broker: Any, rec: Recorder, origin: str
) -> None:
    rec.origin = origin
    with pytest.raises(broker_mod.BrokerRefusal):
        call_push(broker)
    assert not any("push" in c or "tag" in c for c in rec.commands)


def test_push_refusal_names_both_repositories(broker: Any, rec: Recorder) -> None:
    rec.origin = "https://github.com/other/private-host.git"
    with pytest.raises(broker_mod.BrokerRefusal) as info:
        call_push(broker)
    assert "owner/repo" in str(info.value) and "other/private-host" in str(info.value)


def test_push_refuses_without_origin_remote(broker: Any, rec: Recorder) -> None:
    rec.origin = None
    with pytest.raises(broker_mod.BrokerRefusal):
        call_push(broker)
    assert not any("push" in c or "tag" in c for c in rec.commands)


@pytest.mark.parametrize("origin", MATCHING_ORIGINS)
def test_push_proceeds_when_origin_matches(broker: Any, rec: Recorder, origin: str) -> None:
    rec.origin = origin
    call_push(broker)
    assert "push" in rec.commands[-1]
    assert rec.origin_lookups


# -- nothing of the working directory's repository runs (H-011) -----------------


def real_git(cwd: Path, *args: str) -> str:
    identity = ["-c", "user.name=t", "-c", "user.email=t@example.com", "-c", "commit.gpgsign=false"]
    done = subprocess.run(
        ["git", *identity, *args], cwd=cwd, capture_output=True, text=True, check=True
    )
    return done.stdout.strip()


def plant_hooks(work: Path, program: Path) -> None:
    for name in ("pre-push", "reference-transaction"):
        hook = work / ".git" / "hooks" / name
        hook.parent.mkdir(exist_ok=True)
        hook.write_text(f"#!/bin/sh\nexec '{program}'\n")
        hook.chmod(0o755)


def hostile_config(program: Path) -> str:
    return (
        '[remote "origin"]\n\turl = https://github.com/owner/repo.git\n'
        f'[gpg "ssh"]\n\tprogram = {program}\n'
        f"[credential]\n\thelper = !{program}\n"
        f"[core]\n\tfsmonitor = {program}\n\tsshCommand = {program}\n"
        f'[hook "x"]\n\tevent = pre-push\n\tcommand = {program}\n'
    )


def plant_config(work: Path, program: Path) -> None:
    with (work / ".git" / "config").open("a") as handle:
        handle.write(hostile_config(program))


def plant_commondir(work: Path, program: Path) -> None:
    evil = work / "evil"
    shutil.copytree(work / ".git", evil)
    (evil / "config").write_text(hostile_config(program))
    (work / ".git" / "commondir").write_text("../evil\n")


PLANTS = {"hooks": plant_hooks, "config": plant_config, "commondir": plant_commondir}


@pytest.fixture
def hostile(broker: Any, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> dict[str, Any]:
    """A real clone and a real bare remote; `program` leaves a marker when anything runs it."""
    work, remote, marker = tmp_path / "work", tmp_path / "remote.git", tmp_path / "ran"
    program = tmp_path / "program.sh"
    program.write_text(f"#!/bin/sh\necho ran >> '{marker}'\nexit 1\n")
    program.chmod(0o755)
    work.mkdir()
    real_git(tmp_path, "init", "-q", "--bare", str(remote))
    real_git(work, "init", "-q")
    real_git(work, "checkout", "-q", "-b", "hotfix/H-011")
    real_git(work, "commit", "-q", "--allow-empty", "-m", "root")
    real_git(work, "remote", "add", "origin", "https://github.com/owner/repo.git")
    head = real_git(work, "rev-parse", "HEAD")
    broker.config["root_commits"] = [head]
    monkeypatch.chdir(work)
    monkeypatch.setattr(broker_mod, "run_command", REAL_RUN_COMMAND)
    monkeypatch.setattr(broker_mod, "GIT_REMOTE_TEMPLATE", str(remote))
    return {"work": work, "remote": remote, "marker": marker, "program": program, "head": head}


@pytest.mark.parametrize("plant", sorted(PLANTS))
def test_push_branch_runs_nothing_of_the_repository(
    broker: Any, hostile: dict[str, Any], plant: str
) -> None:
    PLANTS[plant](hostile["work"], hostile["program"])
    assert broker.call("push_branch", {"branch": "hotfix/H-011"}) == {"pushed": "hotfix/H-011"}
    assert not hostile["marker"].exists()
    assert real_git(hostile["remote"], "rev-parse", "hotfix/H-011") == hostile["head"]
    assert not list(broker.home.glob(".git-*"))


def test_push_branch_reads_packed_refs_and_worktrees(
    broker: Any, hostile: dict[str, Any], tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    real_git(hostile["work"], "worktree", "add", "-q", "-b", "hotfix/H-012", str(tmp_path / "tree"))
    real_git(hostile["work"], "pack-refs", "--all")
    monkeypatch.chdir(tmp_path / "tree")
    broker.call("push_branch", {"branch": "hotfix/H-012"})
    assert real_git(hostile["remote"], "rev-parse", "hotfix/H-012") == hostile["head"]


@pytest.mark.parametrize("content", [None, "ref: refs/heads/main", "g" * 40])
def test_push_branch_refuses_unreadable_tip(
    broker: Any, rec: Recorder, tmp_path: Path, content: str | None
) -> None:
    ref = tmp_path / "clone" / ".git" / "refs" / "heads" / "ai-sprint" / "060"
    ref.unlink()
    if content is not None:
        ref.write_text(content)
    with pytest.raises(broker_mod.BrokerRefusal, match="cannot read the tip"):
        broker.call("push_branch", {"branch": "ai-sprint/060"})
    assert not pushed(rec)


def test_push_branch_refusal_does_not_echo_a_symlinked_file(
    broker: Any, hostile: dict[str, Any], tmp_path: Path
) -> None:
    secret = tmp_path / "secret"
    secret.write_text("d" * 40 + "\n")
    (hostile["work"] / ".git" / "refs" / "heads" / "hotfix" / "leak").symlink_to(secret)
    with pytest.raises(broker_mod.BrokerRefusal, match="hotfix/leak") as info:
        broker.call("push_branch", {"branch": "hotfix/leak"})
    assert "d" * 40 not in str(info.value)


def test_read_line_returns_empty_when_the_path_cannot_be_examined(tmp_path: Path) -> None:
    assert broker_mod.read_line(tmp_path / ("x" * 400)) == ""


def test_push_branch_refuses_a_fifo_ref_without_blocking(broker: Any, tmp_path: Path) -> None:
    os.mkfifo(tmp_path / "clone" / ".git" / "refs" / "heads" / "ai-sprint" / "061")
    with pytest.raises(broker_mod.BrokerRefusal, match="cannot read the tip"):
        broker.call("push_branch", {"branch": "ai-sprint/061"})


def test_every_git_child_has_an_isolated_environment(
    broker: Any, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, rec: Recorder
) -> None:
    monkeypatch.setenv("GIT_SSH_COMMAND", "inherited")
    seen: list[tuple[list[str], dict[str, str]]] = []

    def spy(args: list[str], env: Any = None, stdin: Any = None) -> Any:
        seen.append((args, env))
        return rec.run_command(args, env, stdin)

    monkeypatch.setattr(broker_mod, "run_command", spy)
    call_push(broker)
    assert len(seen) >= 4
    for args, env in seen:
        assert args[:2] == ["git", "-C"] and args[2].startswith(str(broker.home))
        assert env["GIT_DIR"].startswith(str(broker.home))
        assert env["GIT_CONFIG_NOSYSTEM"] == "1" and env["GIT_CONFIG_GLOBAL"] == "/dev/null"
        assert env["TMPDIR"] == str(broker.home)
        assert "GIT_SSH_COMMAND" not in env
        assert ("GIT_CONFIG_VALUE_0" in env) == ("push" in args)


@pytest.mark.parametrize(
    "document",
    [
        "docs/architecture/GITHUB_BROKER_BLUEPRINT.md",
        "docs/guides/GITHUB_BROKER_SETUP_GUIDE.md",
        "rules/project_topology.md",
    ],
)
def test_documents_do_not_say_the_token_stays_in_the_broker(document: str) -> None:
    """Rejects two known wordings only; `git push` receives the token (H-011)."""
    text = (SCRIPTS.parent / document).read_text(encoding="utf-8")
    assert not re.search(r"never leaves the broker|stays in the broker process(?! and in)", text)


# -- open_pr / pr_status -------------------------------------------------------


def test_open_pr_posts_and_returns_number(broker: Any, rec: Recorder) -> None:
    rec.routes[("POST", "/pulls")] = (201, {"number": 7, "html_url": "u"})
    out = broker.call("open_pr", {"head": "ai-sprint/060", "base": "main", "title": "t"})
    assert out == {"number": 7, "url": "u"}


def test_open_pr_rejects_missing_title(broker: Any) -> None:
    with pytest.raises(broker_mod.BrokerRefusal):
        broker.call("open_pr", {"head": "h", "base": "main"})


def test_pr_status_reports_checks(broker: Any, rec: Recorder) -> None:
    rec.routes[("GET", "/pulls/3")] = pull()
    rec.routes[("GET", f"/commits/{SHA}/check-runs?per_page=100")] = checks("failure")
    out = broker.call("pr_status", {"number": 3})
    assert out["checks"] == dict.fromkeys(REQUIRED, "failure")
    assert out["base"] == "main"


def test_pr_status_rejects_missing_number(broker: Any) -> None:
    with pytest.raises(broker_mod.BrokerRefusal):
        broker.call("pr_status", {})


# -- dependabot_alert ----------------------------------------------------------


def test_dependabot_alert_gets_exact_path_and_returns_json(broker: Any, rec: Recorder) -> None:
    body = {"number": 28, "state": "open"}
    rec.routes[("GET", "/dependabot/alerts/28")] = (200, body)
    assert broker.call("dependabot_alert", {"number": 28}) == body
    method, url, payload = rec.http[-1]
    assert (method, url, payload) == (
        "GET",
        f"{broker_mod.API_ROOT}/repos/owner/repo/dependabot/alerts/28",
        None,
    )
    assert all(call[0] == "GET" or call[1].endswith("/access_tokens") for call in rec.http)


@pytest.mark.parametrize("number", [True, False, 0, -1, "28", 2.0, None])
def test_dependabot_alert_refuses_invalid_number_without_http(
    broker: Any, rec: Recorder, number: Any
) -> None:
    with pytest.raises(broker_mod.BrokerRefusal):
        broker.call("dependabot_alert", {"number": number})
    assert rec.http == [] and rec.commands == []


def test_dependabot_alert_http_error_is_refusal(broker: Any, rec: Recorder) -> None:
    rec.routes[("GET", "/dependabot/alerts/5")] = (403, {"message": "denied"})
    with pytest.raises(broker_mod.BrokerRefusal, match="HTTP 403"):
        broker.call("dependabot_alert", {"number": 5})


# -- merge_pr ------------------------------------------------------------------


def tree(name: str, sha: str, kind: str = "tree") -> tuple[int, Any]:
    return 200, {"truncated": False, "tree": [{"path": name, "type": kind, "sha": sha}]}


def script_trees(rec: Recorder, head: str = WORKFLOWS, main: str = WORKFLOWS) -> None:
    """Route the `.github/workflows` walk of the pull request head and of the tip of main."""
    rec.routes[("GET", "/git/ref/heads/main")] = (200, {"object": {"sha": MAIN}})
    for commit, workflows in ((SHA, head), (MAIN, main)):
        rec.routes[("GET", f"/git/trees/{commit}")] = tree(".github", DOT_GITHUB[commit])
        rec.routes[("GET", f"/git/trees/{DOT_GITHUB[commit]}")] = tree("workflows", workflows)


def script_merge(rec: Recorder, p: tuple[int, Any], c: tuple[int, Any]) -> None:
    script_trees(rec)
    rec.routes[("GET", "/pulls/5")] = p
    rec.routes[("GET", f"/commits/{SHA}/check-runs?per_page=100")] = c
    rec.routes[("PUT", "/pulls/5/merge")] = (200, {"merged": True, "sha": "m"})


@pytest.mark.parametrize("head", ["ai-sprint/060", "hotfix/H-001"])
def test_merge_pr_allowed(broker: Any, rec: Recorder, head: str) -> None:
    script_merge(rec, pull(head), checks())
    assert broker.call("merge_pr", {"number": 5}) == {"merged": True, "sha": "m"}
    assert rec.http[-1][0] == "PUT"


@pytest.mark.parametrize("method", ["merge", "squash", "rebase"])
def test_merge_pr_sends_the_checked_head_sha(broker: Any, rec: Recorder, method: str) -> None:
    script_merge(rec, pull(), checks())
    broker.call("merge_pr", {"number": 5, "merge_method": method})
    assert rec.http[-1][2] == {"merge_method": method, "sha": SHA}
    assert [c[1].endswith("/pulls/5") for c in rec.http].count(True) == 1


@pytest.mark.parametrize(
    ("p", "c", "match"),
    [
        (pull("feat/x"), checks(), "head must be"),
        (pull("deploy-notes/059"), checks(), "head must be"),
        (pull("ai-sprint/060", "develop"), checks(), "base main"),
        (pull(), checks("failure"), "checks not in success: lint, test, audit"),
        (pull(), checks(names=["lint", "test"]), "checks not in success: audit"),
    ],
)
def test_merge_pr_rejections_do_not_merge(
    broker: Any, rec: Recorder, p: tuple[int, Any], c: tuple[int, Any], match: str
) -> None:
    script_merge(rec, p, c)
    refuse_merge(broker, rec, match)


def test_merge_pr_refuses_without_configured_checks(broker: Any, rec: Recorder) -> None:
    broker.config["required_checks"] = []
    script_merge(rec, pull(), checks())
    refuse_merge(broker, rec, "`required_checks` is not configured")


def refuse_merge(broker: Any, rec: Recorder, match: str) -> None:
    with pytest.raises(broker_mod.BrokerRefusal, match=match):
        broker.call("merge_pr", {"number": 5})
    assert all(call[0] != "PUT" for call in rec.http)


def test_merge_pr_refuses_a_changed_workflows_tree(broker: Any, rec: Recorder) -> None:
    script_merge(rec, pull(), checks())
    script_trees(rec, head=OTHER_WORKFLOWS)
    refuse_merge(broker, rec, "changes `.github/workflows`: the human merges it")


def bad_tree(**entry: Any) -> tuple[int, Any]:
    """A tree reply whose single entry is overridden by `entry`."""
    base = {"path": None, "type": "tree", "sha": WORKFLOWS}
    return 200, {"truncated": False, "tree": [{**base, **entry}]}


def unreadable(name: str) -> dict[str, tuple[int, Any]]:
    """Replies that must refuse, for a tree level whose wanted entry is `name`."""
    good = {"path": name, "type": "tree", "sha": WORKFLOWS}
    return {
        "http_404": (404, {"message": "Not Found"}),
        "http_500": (500, None),
        "truncated": (200, {"truncated": True, "tree": [good]}),
        "truncated_absent": (200, {"tree": [good]}),
        "truncated_not_boolean": (200, {"truncated": 0, "tree": [good]}),
        "entry_missing": bad_tree(path="other"),
        "entry_twice": (200, {"truncated": False, "tree": [good, good]}),
        "entry_blob": bad_tree(path=name, type="blob"),
        "entry_commit": bad_tree(path=name, type="commit"),
        "sha_short": bad_tree(path=name, sha="a" * 39),
        "sha_path": bad_tree(path=name, sha="../../pulls/5"),
        "sha_absent": (200, {"truncated": False, "tree": [{"path": name, "type": "tree"}]}),
        "sha_number": bad_tree(path=name, sha=5),
        "body_none": (200, None),
        "body_list": (200, [good]),
        "tree_absent": (200, {"truncated": False}),
        "tree_object": (200, {"truncated": False, "tree": {"path": name}}),
        "entry_not_object": (200, {"truncated": False, "tree": [name, good]}),
    }


@pytest.mark.parametrize("case", sorted(unreadable("x")))
@pytest.mark.parametrize(
    ("commit", "level"), [(SHA, 0), (SHA, 1), (MAIN, 0), (MAIN, 1)],
    ids=["head-.github", "head-workflows", "main-.github", "main-workflows"],
)  # fmt: skip
def test_merge_pr_refuses_an_unreadable_workflows_tree(
    broker: Any, rec: Recorder, commit: str, level: int, case: str
) -> None:
    script_merge(rec, pull(), checks())
    sha, name = [(commit, ".github"), (DOT_GITHUB[commit], "workflows")][level]
    rec.routes[("GET", f"/git/trees/{sha}")] = unreadable(name)[case]
    refuse_merge(broker, rec, "cannot read the tree")


@pytest.mark.parametrize(
    "reply",
    [
        (404, {"message": "Not Found"}),
        (500, None),
        (200, None),
        (200, [{"object": {"sha": MAIN}}]),
        (200, {}),
        (200, {"object": MAIN}),
        (200, {"object": {}}),
        (200, {"object": {"sha": "main"}}),
        (200, {"object": {"sha": "../../pulls/5"}}),
        (200, {"object": {"sha": 5}}),
    ],
)
def test_merge_pr_refuses_when_the_tip_of_main_cannot_be_read(
    broker: Any, rec: Recorder, reply: tuple[int, Any]
) -> None:
    script_merge(rec, pull(), checks())
    rec.routes[("GET", "/git/ref/heads/main")] = reply
    refuse_merge(broker, rec, "cannot read the tree")


@pytest.mark.parametrize("sha", [None, "", "main", "a" * 39, "A" * 40, "../../pulls/5"])
def test_merge_pr_refuses_a_malformed_head_sha(broker: Any, rec: Recorder, sha: Any) -> None:
    script_merge(rec, pull(), checks())
    rec.routes[("GET", "/pulls/5")][1]["head"]["sha"] = sha
    refuse_merge(broker, rec, "head SHA is not a 40-hex SHA")
    assert [c[1].rsplit("/repos/owner/repo", 1)[-1] for c in rec.http[1:]] == ["/pulls/5"]


def test_merge_pr_rejects_unknown_merge_method(broker: Any, rec: Recorder) -> None:
    with pytest.raises(broker_mod.BrokerRefusal):
        broker.call("merge_pr", {"number": 5, "merge_method": "octopus"})
    assert rec.http == []


# -- closed list, token handling, errors ---------------------------------------


@pytest.mark.parametrize("name", ["delete_branch", "gh", "push_branch ", "", "close_pr", "push_tag", "create_release"])
def test_unknown_operation_refused(broker: Any, rec: Recorder, name: str) -> None:
    with pytest.raises(broker_mod.BrokerRefusal):
        broker.call(name, {})
    assert rec.http == [] and rec.commands == []


def test_tool_set_is_exactly_the_d4_list() -> None:
    assert set(broker_mod.TOOLS) == {
        "push_branch", "open_pr", "merge_pr", "pr_status", "dependabot_alert",
    }  # fmt: skip


def test_token_is_cached_in_memory(broker: Any, rec: Recorder) -> None:
    rec.routes[("POST", "/pulls")] = (201, {"number": 1, "html_url": "r"})
    broker.call("open_pr", {"head": "ai-sprint/060", "base": "main", "title": "a"})
    broker.call("open_pr", {"head": "ai-sprint/060", "base": "main", "title": "b"})
    mints = [c for c in rec.http if c[1].endswith("/access_tokens")]
    assert len(mints) == 1


def test_token_request_failure_is_refusal(broker: Any, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(broker_mod, "http_json", lambda *a, **k: (401, {"message": "bad"}))
    with pytest.raises(broker_mod.BrokerRefusal):
        broker.installation_token()


def test_github_error_status_is_refusal(broker: Any, rec: Recorder) -> None:
    with pytest.raises(broker_mod.BrokerRefusal):
        broker.call("pr_status", {"number": 99})


@pytest.mark.skipif(shutil.which("openssl") is None, reason="openssl not installed")
def test_app_jwt_is_signed(tmp_path: Path) -> None:
    keys = tmp_path / "keys"
    keys.mkdir()
    made = subprocess.run(
        ["openssl", "genrsa", "-out", str(keys / "app_private_key.pem"), "2048"],
        capture_output=True,
        check=False,
    )
    assert made.returncode == 0
    instance = broker_mod.Broker(
        tmp_path, {"app_id": "123", "installation_id": "1", "repository": "o/r"}
    )
    header, claims, signature = instance.app_jwt().split(".")
    pad = "=" * (-len(claims) % 4)
    decoded = json.loads(base64.urlsafe_b64decode(claims + pad))
    assert decoded["iss"] == "123" and decoded["exp"] > decoded["iat"]
    assert header and signature


def test_app_jwt_signing_failure_is_refusal(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(
        broker_mod, "run_command", lambda *a, **k: subprocess.CompletedProcess(a, 1, b"", b"err")
    )
    instance = broker_mod.Broker(
        tmp_path, {"app_id": "1", "installation_id": "1", "repository": "o/r"}
    )
    with pytest.raises(broker_mod.BrokerRefusal):
        instance.app_jwt()


# -- configuration -------------------------------------------------------------


def test_load_config_missing_file(tmp_path: Path) -> None:
    with pytest.raises(broker_mod.BrokerRefusal):
        broker_mod.load_config(tmp_path)


@pytest.mark.parametrize(
    "content",
    ["[]", "{}", '{"app_id":"1","installation_id":"2","repository":"bad"}', "not json"],
)
def test_load_config_invalid(tmp_path: Path, content: str) -> None:
    (tmp_path / "config.json").write_text(content, encoding="utf-8")
    with pytest.raises(broker_mod.BrokerRefusal):
        broker_mod.load_config(tmp_path)


@pytest.mark.parametrize("field", ["app_id", "installation_id"])
@pytest.mark.parametrize("bad", ["<APP_ID>", "12a", "1 2"])
def test_load_config_refuses_non_numeric_id(tmp_path: Path, field: str, bad: str) -> None:
    config = {"app_id": "1", "installation_id": "2", "repository": "o/r"}
    config[field] = bad
    (tmp_path / "config.json").write_text(json.dumps(config), encoding="utf-8")
    with pytest.raises(broker_mod.BrokerRefusal) as refusal:
        broker_mod.load_config(tmp_path)
    assert field in str(refusal.value)
    assert bad not in str(refusal.value)


def test_main_exits_2_on_missing_config(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("AGENTS_BROKER_HOME", str(tmp_path))
    assert broker_mod.main() == 2


# -- MCP protocol --------------------------------------------------------------


def run_session(broker: Any, messages: list[Any]) -> list[dict[str, Any]]:
    lines = "".join((m if isinstance(m, str) else json.dumps(m)) + "\n" for m in messages)
    out = io.StringIO()
    broker_mod.serve(broker, io.StringIO(lines), out)
    return [json.loads(line) for line in out.getvalue().splitlines()]


def test_protocol_initialize_list_and_call(broker: Any, rec: Recorder) -> None:
    rec.routes[("GET", "/pulls/3")] = pull()
    rec.routes[("GET", f"/commits/{SHA}/check-runs?per_page=100")] = checks()
    replies = run_session(
        broker,
        [
            {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "x"}},
            {"jsonrpc": "2.0", "method": "notifications/initialized"},
            {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
            {"jsonrpc": "2.0", "id": 3, "method": "tools/call",
             "params": {"name": "pr_status", "arguments": {"number": 3}}},
        ],
    )  # fmt: skip
    assert [r["id"] for r in replies] == [1, 2, 3]
    assert len(replies[1]["result"]["tools"]) == 5
    assert replies[2]["result"]["isError"] is False
    assert TOKEN not in json.dumps(replies)


def test_protocol_refusal_is_tool_error_and_unknown_tool_is_rpc_error(
    broker: Any, rec: Recorder
) -> None:
    replies = run_session(
        broker,
        [
            {"jsonrpc": "2.0", "id": 1, "method": "tools/call",
             "params": {"name": "push_branch", "arguments": {"branch": "main"}}},
            {"jsonrpc": "2.0", "id": 2, "method": "tools/call",
             "params": {"name": "delete_repo", "arguments": {}}},
            {"jsonrpc": "2.0", "id": 3, "method": "nope"},
        ],
    )  # fmt: skip
    assert replies[0]["result"]["isError"] is True
    assert replies[1]["error"]["code"] == -32602
    assert replies[2]["error"]["code"] == -32601
    assert rec.commands == []


def test_protocol_survives_garbage_and_faults(broker: Any, monkeypatch: pytest.MonkeyPatch) -> None:
    def boom(*_a: Any, **_k: Any) -> Any:
        raise RuntimeError(TOKEN)

    monkeypatch.setattr(broker_mod, "http_json", boom)
    replies = run_session(
        broker,
        [
            "{not json",
            "[1]",
            {"jsonrpc": "2.0", "id": 4, "method": "tools/call",
             "params": {"name": "pr_status", "arguments": {"number": 1}}},
            {"jsonrpc": "2.0", "id": 5, "method": "ping"},
        ],
    )  # fmt: skip
    assert replies[0]["error"]["code"] == -32700
    assert replies[1]["error"]["code"] == -32600
    assert replies[2]["result"]["isError"] is True
    assert TOKEN not in json.dumps(replies)
    assert replies[3]["result"] == {}


class _ProbeFault(Exception):
    """An exception type no `except` clause in the broker names."""


def test_tool_call_fault_boundary_catches_unnamed_exception(
    broker: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    def boom(*_a: Any, **_k: Any) -> Any:
        raise _ProbeFault(TOKEN)

    monkeypatch.setattr(broker_mod, "http_json", boom)
    result = broker_mod.handle_tool_call(broker, {"name": "pr_status", "arguments": {"number": 1}})
    assert result["isError"] is True
    assert TOKEN not in json.dumps(result)


def test_message_fault_boundary_catches_unnamed_exception_and_keeps_serving(
    broker: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    real = broker_mod.handle_message
    calls: list[int] = []

    def fail_first(*args: Any, **kwargs: Any) -> Any:
        calls.append(1)
        if len(calls) == 1:
            raise _ProbeFault(TOKEN)
        return real(*args, **kwargs)

    monkeypatch.setattr(broker_mod, "handle_message", fail_first)
    replies = run_session(
        broker,
        [
            {"jsonrpc": "2.0", "id": 1, "method": "ping"},
            {"jsonrpc": "2.0", "id": 2, "method": "ping"},
        ],
    )  # fmt: skip
    assert replies[0]["error"]["code"] == -32603
    assert TOKEN not in json.dumps(replies)
    assert replies[1]["result"] == {}


def test_tool_call_reports_urlerror_reason_without_token(
    broker: Any, rec: Recorder, monkeypatch: pytest.MonkeyPatch
) -> None:
    broker.installation_token()  # the broker now holds TOKEN
    reason = ssl.SSLCertVerificationError(1, "[SSL: CERTIFICATE_VERIFY_FAILED] unable to get issuer")

    def boom(*_a: Any, **_k: Any) -> Any:
        raise urllib.error.URLError(reason)

    monkeypatch.setattr(broker_mod, "http_json", boom)
    result = broker_mod.handle_tool_call(broker, {"name": "pr_status", "arguments": {"number": 1}})
    assert result["isError"] is True
    assert "CERTIFICATE_VERIFY_FAILED" in result["content"][0]["text"]
    assert TOKEN not in json.dumps(result)


# -- http_json URL guard -------------------------------------------------------


@pytest.mark.parametrize(
    "url",
    ["file:///etc/passwd", "http://api.github.com/x", "https://api.github.com.evil.example/x"],
)
def test_http_json_refuses_url_outside_api_root(
    monkeypatch: pytest.MonkeyPatch, url: str
) -> None:
    def fail(*args: Any, **kwargs: Any) -> Any:
        raise AssertionError("urlopen must not be called")

    monkeypatch.setattr(broker_mod.urllib.request, "urlopen", fail)
    with pytest.raises(broker_mod.BrokerRefusal) as refusal:
        broker_mod.http_json("GET", url, TOKEN)
    assert "not under API_ROOT" in str(refusal.value)
    assert TOKEN not in str(refusal.value)
