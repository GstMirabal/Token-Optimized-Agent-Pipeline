"""GitHub App broker: a stdio MCP server that executes a closed list of GitHub operations.

Implements ADR-0025 D4 (`docs/decisions/ADR-0025-github-app-broker.md`), with the
operation list and the `merge_pr` workflow refusal of ADR-0040, as designed in
`docs/architecture/GITHUB_BROKER_BLUEPRINT.md`. The server reads one JSON-RPC message
per line on stdin and writes one per line on stdout; logs go to stderr only. It signs an
App JWT with `openssl`, exchanges it for a one-hour installation token and keeps that
token in process memory; only its `git push` child receives it, as an environment
variable. The token is never written to a file, passed in argv, or put in a
tool result. It holds no listening socket.

Operations (anything else is an error): `push_branch`, `open_pr`, `merge_pr`,
`pr_status`, `dependabot_alert`.

Configuration is read from `$AGENTS_BROKER_HOME` (default `~/.config/agents-broker`):

| File | Content |
| :--- | :--- |
| `config.json` | `app_id`, `installation_id`, `repository` (`owner/name`), `required_checks` (list of the check-run names `merge_pr` requires in `success`), `root_commits` (non-empty list of 40-hex root commit SHAs of the repository; required by `push_branch` only, which refuses a tip with a root outside it) |
| `keys/app_private_key.pem` | App private key (human-generated; this script only passes its path to `openssl`) |

invoked_by: docs/guides/GITHUB_BROKER_SETUP_GUIDE.md

Usage:
    python3 scripts/github_broker.py        (launched by Claude Code over stdio)

Exit codes:
    0 - stdin closed
    2 - the configuration file is missing or invalid at startup
"""

import base64
import json
import logging
import os
import re
import subprocess  # nosec B404  # runs only argument vectors without a shell, see run_command
import sys
import tempfile
import time
import urllib.error
import urllib.request
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any, TextIO

LOGGER = logging.getLogger("github_broker")

API_ROOT = "https://api.github.com"
GIT_REMOTE_TEMPLATE = "https://github.com/{repository}.git"
PROTOCOL_VERSION = "2024-11-05"
SERVER_NAME = "agents-broker"
HTTP_TIMEOUT_SECONDS = 30
TOKEN_REFRESH_MARGIN_SECONDS = 300

PUSH_BRANCH_RE = re.compile(r"^(ai-sprint|hotfix|deploy-notes)/[A-Za-z0-9._-]+(/[A-Za-z0-9._-]+)*$")
MERGE_HEAD_RE = re.compile(r"^(ai-sprint|hotfix)/[A-Za-z0-9._/-]+$")
SHA_RE = re.compile(r"^[0-9a-f]{40}$")
MERGE_METHODS = ("merge", "squash", "rebase")
ORIGIN_RE = re.compile(
    r"^(?:https://(?:[^@/]+@)?github\.com/|ssh://git@github\.com/|git@github\.com:)"
    r"(?P<repository>[A-Za-z0-9._-]+/[A-Za-z0-9._-]+?)(?:\.git)?/?$"
)


class BrokerRefusal(Exception):
    """An operation was refused by a D4 or D11 rule or by a missing precondition."""


def _schema(properties: dict[str, dict[str, str]], required: list[str]) -> dict[str, Any]:
    """Build a closed JSON schema for one tool.

    Args:
        properties: Property name to a one-key `type` mapping.
        required: Names of required properties.

    Returns:
        dict[str, Any]: A JSON schema that rejects unknown properties.
    """
    return {
        "type": "object",
        "properties": properties,
        "required": required,
        "additionalProperties": False,
    }


STR = {"type": "string"}
INT = {"type": "integer"}

TOOLS: dict[str, tuple[str, dict[str, Any]]] = {
    "push_branch": (
        "Push a branch matching ai-sprint/*, hotfix/* or deploy-notes/* (never main, never force).",
        _schema({"branch": STR}, ["branch"]),
    ),
    "open_pr": (
        "Open a pull request.",
        _schema({"head": STR, "base": STR, "title": STR, "body": STR}, ["head", "base", "title"]),
    ),
    "merge_pr": (
        (
            "Merge a pull request whose head is ai-sprint/* or hotfix/*, base main, required "
            "checks green, and .github/workflows equal to the tip of main."
        ),
        _schema({"number": INT, "merge_method": STR}, ["number"]),
    ),
    "pr_status": (
        "Read the state and check-run conclusions of a pull request.",
        _schema({"number": INT}, ["number"]),
    ),
    "dependabot_alert": (
        "Read one Dependabot alert of the repository (read-only).",
        _schema({"number": INT}, ["number"]),
    ),
}


def broker_home() -> Path:
    """Return the broker install directory.

    Returns:
        Path: `$AGENTS_BROKER_HOME`, or `~/.config/agents-broker` when unset.
    """
    override = os.environ.get("AGENTS_BROKER_HOME")
    return Path(override) if override else Path.home() / ".config" / "agents-broker"


def load_config(home: Path) -> dict[str, Any]:
    """Read and validate `config.json` under the broker home.

    Args:
        home: The broker install directory.

    Returns:
        dict[str, Any]: The validated configuration.

    Raises:
        BrokerRefusal: The file is missing, unreadable, lacks a key or has a non-numeric ID.
    """
    try:
        config = json.loads((home / "config.json").read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise BrokerRefusal(f"broker configuration unreadable: {type(error).__name__}") from error
    if not isinstance(config, dict):
        raise BrokerRefusal("broker configuration must be a JSON object")
    for key in ("app_id", "installation_id", "repository"):
        if not config.get(key):
            raise BrokerRefusal(f"broker configuration lacks `{key}`")
    for key in ("app_id", "installation_id"):
        if not re.fullmatch(r"[0-9]+", str(config[key])):
            raise BrokerRefusal(f"broker configuration `{key}` must be a number")
    if not re.fullmatch(r"[\w.-]+/[\w.-]+", str(config["repository"])):
        raise BrokerRefusal("broker configuration `repository` must be owner/name")
    return config


def b64url(data: bytes) -> str:
    """Encode bytes as unpadded base64url.

    Args:
        data: Raw bytes.

    Returns:
        str: The base64url text without padding.
    """
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def read_line(path: Path) -> str:
    """Read the first line of a small text file.

    Args:
        path: File to read.

    Returns:
        str: The stripped first line, or an empty string when `path` is not a regular
            file or cannot be read.
    """
    try:
        if not path.is_file():
            return ""
        lines = path.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeDecodeError) as exc:
        LOGGER.debug("cannot read %s: %s", path.name, type(exc).__name__)
        return ""
    return lines[0].strip() if lines else ""


def find_common_dir(start: Path) -> Path | None:
    """Locate the git common directory of the repository that contains `start`.

    Reads files only and starts no `git`, so nothing in the directory can run (H-011).

    Args:
        start: The directory to search upward from.

    Returns:
        Path | None: The directory that holds `config`, `objects` and `refs`, or None.
    """
    dot = next((d / ".git" for d in (start, *start.parents) if (d / ".git").exists()), None)
    if dot is None:
        return None
    if dot.is_file():
        line = read_line(dot)
        if not line.startswith("gitdir: "):
            return None
        dot = dot.parent / line.removeprefix("gitdir: ")
    common = read_line(dot / "commondir")
    return (dot / common if common else dot).resolve()


def read_branch_tip(common: Path, branch: str) -> str | None:
    """Read a branch tip from the loose ref or from `packed-refs`, without `git`.

    Args:
        common: The git common directory.
        branch: The validated branch name.

    Returns:
        str | None: The 40-hex commit SHA, or None when no such ref can be read.
    """
    ref = f"refs/heads/{branch}"
    loose = read_line(common / ref)
    if loose:
        return loose if SHA_RE.fullmatch(loose) else None
    packed_path = common / "packed-refs"
    if not packed_path.is_file():
        return None
    try:
        packed = packed_path.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeDecodeError) as exc:
        LOGGER.debug("cannot read packed-refs: %s", type(exc).__name__)
        return None
    found = next((line.split(" ")[0] for line in packed if line.endswith(f" {ref}")), "")
    return found if SHA_RE.fullmatch(found) else None


def isolated_git_env(git_dir: Path) -> dict[str, str]:
    """Build a `git` environment that reads no configuration but that of `git_dir`.

    Args:
        git_dir: The broker's private repository.

    Returns:
        dict[str, str]: The inherited environment without any `GIT_*` variable, plus the
            variables that pin the repository and the temporary directory and disable
            system and global configuration.
    """
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(
        {
            "GIT_DIR": str(git_dir),
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_TERMINAL_PROMPT": "0",
            "TMPDIR": str(git_dir.parent),
        }
    )
    return env


def run_command(
    args: list[str], env: dict[str, str] | None = None, stdin: bytes | None = None
) -> subprocess.CompletedProcess[bytes]:
    """Run a subprocess without a shell and capture its output.

    Args:
        args: The argument vector.
        env: Environment for the child, or None to inherit.
        stdin: Bytes written to the child's stdin.

    Returns:
        subprocess.CompletedProcess[bytes]: The finished process.
    """
    return subprocess.run(  # nosec B603  # argument vector, no shell; callers fix the program openssl or git
        args, env=env, input=stdin, capture_output=True, check=False, timeout=120
    )


def http_json(
    method: str, url: str, token: str, payload: dict[str, Any] | None = None
) -> tuple[int, Any]:
    """Send one GitHub REST request and decode the JSON reply.

    Args:
        method: HTTP method.
        url: Absolute URL under `API_ROOT`.
        token: A bearer token (App JWT or installation token).
        payload: Optional JSON body.

    Returns:
        tuple[int, Any]: The HTTP status and the decoded body (None when empty).

    Raises:
        BrokerRefusal: The URL is not under API_ROOT.
    """
    if not url.startswith(f"{API_ROOT}/"):
        raise BrokerRefusal("http_json refused: url is not under API_ROOT")
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    request = urllib.request.Request(url, data=data, method=method)
    request.add_header("Authorization", f"Bearer {token}")
    request.add_header("Accept", "application/vnd.github+json")
    request.add_header("X-GitHub-Api-Version", "2022-11-28")
    request.add_header("User-Agent", SERVER_NAME)
    try:
        with urllib.request.urlopen(request, timeout=HTTP_TIMEOUT_SECONDS) as reply:  # nosec B310  # url is checked against API_ROOT above
            status, raw = reply.status, reply.read()
    except urllib.error.HTTPError as error:
        status, raw = error.code, error.read()
    return status, (json.loads(raw) if raw else None)


class Broker:
    """The closed operation set, holding the installation token in memory, never in a file."""

    def __init__(self, home: Path, config: dict[str, Any]) -> None:
        """Bind the broker to its install directory and configuration.

        Args:
            home: The broker install directory.
            config: The validated configuration from `load_config`.
        """
        self.home = home
        self.config = config
        self.repository = str(config["repository"])
        self._token = ""  # nosec B105  # empty initial value, not a credential
        self._token_expiry = 0.0

    # -- authentication ----------------------------------------------------

    def app_jwt(self) -> str:
        """Sign a short-lived App JWT with `openssl` and the App private key.

        Returns:
            str: The compact JWT.

        Raises:
            BrokerRefusal: `openssl` failed to sign.
        """
        now = int(time.time())
        header = b64url(json.dumps({"alg": "RS256", "typ": "JWT"}).encode("utf-8"))
        claims = {"iat": now - 60, "exp": now + 540, "iss": str(self.config["app_id"])}
        signing_input = f"{header}.{b64url(json.dumps(claims).encode('utf-8'))}"
        key = self.home / "keys" / "app_private_key.pem"
        done = run_command(
            ["openssl", "dgst", "-sha256", "-sign", str(key)], stdin=signing_input.encode("ascii")
        )
        if done.returncode != 0 or not done.stdout:
            raise BrokerRefusal("openssl failed to sign the App JWT")
        return f"{signing_input}.{b64url(done.stdout)}"

    def installation_token(self) -> str:
        """Return a valid installation token, minting one when needed.

        Returns:
            str: The token (held in memory, never in a file).

        Raises:
            BrokerRefusal: GitHub did not issue a token.
        """
        if self._token and time.time() < self._token_expiry - TOKEN_REFRESH_MARGIN_SECONDS:
            return self._token
        url = f"{API_ROOT}/app/installations/{self.config['installation_id']}/access_tokens"
        status, body = http_json("POST", url, self.app_jwt())
        if status != 201 or not isinstance(body, dict) or not body.get("token"):
            raise BrokerRefusal(f"installation token request failed: HTTP {status}")
        self._token = str(body["token"])
        self._token_expiry = time.time() + 3600
        return self._token

    def api(self, method: str, path: str, payload: dict[str, Any] | None = None) -> Any:
        """Call the repository REST API with the installation token.

        Args:
            method: HTTP method.
            path: Path under `/repos/{repository}`.
            payload: Optional JSON body.

        Returns:
            Any: The decoded JSON body.

        Raises:
            BrokerRefusal: GitHub answered with a status of 400 or above.
        """
        url = f"{API_ROOT}/repos/{self.repository}{path}"
        status, body = http_json(method, url, self.installation_token(), payload)
        if status >= 400:
            message = body.get("message", "") if isinstance(body, dict) else ""
            raise BrokerRefusal(f"GitHub {method} {path} failed: HTTP {status} {message}".strip())
        return body

    @contextmanager
    def private_repo(self, common: Path) -> Iterator[Path]:
        """Create a throwaway bare repository that borrows only the objects of `common`.

        The agent can write the working directory's repository, and `git` started there
        runs the hooks and the programs its configuration names. Here `git` sees only this
        repository, created under the broker home, which the sandbox cannot write (H-011).

        Args:
            common: The git common directory whose object store is read.

        Yields:
            Path: The private repository, removed on exit.

        Raises:
            BrokerRefusal: `git init` failed.
        """
        with tempfile.TemporaryDirectory(prefix=".git-", dir=self.home) as name:
            repo = Path(name)
            self.git(repo, ["init", "--quiet", "--bare", "--template=", str(repo)])
            info = repo / "objects" / "info"
            info.mkdir(parents=True, exist_ok=True)
            (info / "alternates").write_text(f"{common / 'objects'}\n", encoding="utf-8")
            yield repo

    def token_env(self) -> dict[str, str]:
        """Build the variables that carry the token as a git config header.

        Returns:
            dict[str, str]: Variables for one `git push` child; never logged.
        """
        raw = f"x-access-token:{self.installation_token()}".encode()
        return {
            "GIT_CONFIG_COUNT": "1",
            "GIT_CONFIG_KEY_0": "http.https://github.com/.extraheader",
            "GIT_CONFIG_VALUE_0": "Authorization: basic " + base64.b64encode(raw).decode("ascii"),
        }

    def git(self, repo: Path, args: list[str], extra_env: dict[str, str] | None = None) -> str:
        """Run `git` in the private repository `repo`, never in the working directory's.

        Args:
            repo: A repository created by `private_repo`.
            args: Arguments after `git -C <repo>`.
            extra_env: Variables added to the isolated environment.

        Returns:
            str: Decoded stdout and stderr, with the token redacted.

        Raises:
            BrokerRefusal: `git` exited non-zero.
        """
        env = {**isolated_git_env(repo), **(extra_env or {})}
        done = run_command(["git", "-C", str(repo), *args], env=env)
        text = (done.stdout + done.stderr).decode("utf-8", errors="replace")
        text = text.replace(self._token, "[redacted]") if self._token else text
        if done.returncode != 0:
            raise BrokerRefusal(f"git {args[0]} failed (exit {done.returncode}): {text.strip()}")
        return text.strip()

    def _repository_common_dir(self) -> Path:
        """Return the working directory's git common dir if its `origin` is the repository.

        The refs a push sends come from the broker's working directory, which is the
        directory of whatever agent session started the broker (H-010).

        Returns:
            Path: The git common directory.

        Raises:
            BrokerRefusal: The directory is not a git repository, has no `origin`
                remote, or its `origin` is not the configured repository.
        """
        common = find_common_dir(Path.cwd())
        url = ""
        if common is not None:
            source = ["--file", str(common / "config"), "--no-includes"]
            done = run_command(
                ["git", "-C", str(self.home), "config", *source, "--get", "remote.origin.url"],
                env=isolated_git_env(self.home / ".no-repository"),
            )
            url = done.stdout.decode("utf-8", errors="replace").strip()
        found = ORIGIN_RE.fullmatch(url)
        if common is None or found is None:
            raise BrokerRefusal(
                f"push refused: the working directory has no `origin` remote of {self.repository} "
                "(not a git repository, no origin, or an unrecognized URL)"
            )
        actual = found.group("repository")
        if actual.lower() != self.repository.lower():
            raise BrokerRefusal(
                f"push refused: the working directory's origin is {actual}, "
                f"not the configured repository {self.repository}"
            )
        return common

    def _known_roots(self) -> set[str]:
        """Read the configured root commits.

        Returns:
            set[str]: Lower-case root commit SHAs.

        Raises:
            BrokerRefusal: `root_commits` is not a non-empty list of 40-hex SHAs.
        """
        listed = self.config.get("root_commits")
        valid = isinstance(listed, list) and bool(listed)
        if not valid or not all(isinstance(s, str) and SHA_RE.fullmatch(s.lower()) for s in listed):
            raise BrokerRefusal(
                "push refused: `root_commits` in config.json must be a non-empty list of "
                "40-hex commit SHAs (list them with `git rev-list --max-parents=0 HEAD`)"
            )
        return {s.lower() for s in listed}

    def _assert_roots_known(self, repo: Path, tip: str, branch: str) -> None:
        """Refuse unless every root commit of `tip` is listed in `root_commits`.

        This stops an accidental push of another project's history. It is not a boundary:
        whoever writes the object store can build a commit on a known root.

        Args:
            repo: The private repository that can read the objects.
            tip: The 40-hex commit about to be pushed.
            branch: The branch name, used in messages (never the content read from a file).

        Raises:
            BrokerRefusal: `root_commits` is missing or malformed, the root commits of the
                tip cannot be listed, or one is not in the list.
        """
        known = self._known_roots()
        args = ["git", "-C", str(repo), "-c", "core.commitGraph=false", "rev-list", "--max-parents=0", tip]
        done = run_command(args, env=isolated_git_env(repo))
        roots = done.stdout.decode("utf-8", errors="replace").split()
        if done.returncode != 0 or not roots:
            raise BrokerRefusal(f"push refused: cannot list the root commits of `{branch}`")
        foreign = [r for r in roots if r.lower() not in known]
        if foreign:
            raise BrokerRefusal(
                f"push refused: `{branch}` has root commit(s) {', '.join(foreign)} "
                "not listed in `root_commits` (a foreign history)"
            )

    # -- operations --------------------------------------------------------

    def push_branch(self, branch: str) -> dict[str, Any]:
        """Push `branch` to the repository, without force.

        Args:
            branch: Branch name matching `ai-sprint/*`, `hotfix/*` or `deploy-notes/*`.

        Returns:
            dict[str, Any]: The pushed branch name.

        Raises:
            BrokerRefusal: The name does not match an allowed pattern, or contains `..`,
                or the working directory is not a clone of the configured repository,
                or the branch does not exist there,
                or a root commit of the branch is not in the configured `root_commits`
                (missing, empty or malformed `root_commits` also refuses).
        """
        if branch == "main" or ".." in branch or not PUSH_BRANCH_RE.fullmatch(branch):
            raise BrokerRefusal(f"push_branch refused: `{branch}` is not an allowed branch pattern")
        common = self._repository_common_dir()
        tip = read_branch_tip(common, branch)
        if tip is None:
            raise BrokerRefusal(f"push refused: cannot read the tip of `{branch}`")
        remote = GIT_REMOTE_TEMPLATE.format(repository=self.repository)
        with self.private_repo(common) as repo:
            self._assert_roots_known(repo, tip, branch)
            self.git(repo, ["push", remote, f"{tip}:refs/heads/{branch}"], self.token_env())
        return {"pushed": branch}

    def open_pr(self, head: str, base: str, title: str, body: str = "") -> dict[str, Any]:
        """Open a pull request.

        Args:
            head: Head branch.
            base: Base branch.
            title: Pull request title.
            body: Pull request description.

        Returns:
            dict[str, Any]: The pull request number and URL.
        """
        reply = self.api("POST", "/pulls", {"head": head, "base": base, "title": title, "body": body})
        return {"number": reply.get("number"), "url": reply.get("html_url")}

    def _failing_checks(self, head_sha: str) -> list[str]:
        """List required checks that are not in `success` for a commit.

        Args:
            head_sha: The pull request head commit.

        Returns:
            list[str]: Required check names missing or not `success`.

        Raises:
            BrokerRefusal: No `required_checks` list is configured.
        """
        required = self.config.get("required_checks")
        if not isinstance(required, list) or not required:
            raise BrokerRefusal("merge_pr refused: `required_checks` is not configured")
        runs = self.api("GET", f"/commits/{head_sha}/check-runs?per_page=100").get("check_runs", [])
        conclusions = {run.get("name"): run.get("conclusion") for run in runs}
        return [name for name in required if conclusions.get(name) != "success"]

    def _subtree_sha(self, sha: str, name: str) -> str:
        """Read the SHA of the directory `name` in one level of a Git tree.

        Args:
            sha: A validated 40-hex tree or commit SHA.
            name: The entry to find.

        Returns:
            str: The 40-hex tree SHA of the entry.

        Raises:
            BrokerRefusal: The request fails, the reply is malformed or truncated, or it
                does not hold exactly one `name` entry that is a tree with a 40-hex SHA.
        """
        reply = self.api("GET", f"/git/trees/{sha}")
        if not isinstance(reply, dict) or reply.get("truncated") is not False:
            raise BrokerRefusal(f"tree {sha} is truncated or malformed")
        entries = reply.get("tree")
        if not isinstance(entries, list) or not all(isinstance(e, dict) for e in entries):
            raise BrokerRefusal(f"tree {sha} is malformed")
        found = [e for e in entries if e.get("path") == name]
        if len(found) != 1 or found[0].get("type") != "tree":
            raise BrokerRefusal(f"tree {sha} has no single `{name}` directory")
        child = found[0].get("sha")
        if not isinstance(child, str) or not SHA_RE.fullmatch(child):
            raise BrokerRefusal(f"tree {sha} gives no valid SHA for `{name}`")
        return child

    def _workflows_sha(self, commit: str) -> str:
        """Read the tree SHA of `.github/workflows` at a commit.

        Args:
            commit: A validated 40-hex commit SHA.

        Returns:
            str: The tree SHA.

        Raises:
            BrokerRefusal: Either level of the walk cannot be read.
        """
        return self._subtree_sha(self._subtree_sha(commit, ".github"), "workflows")

    def _main_tip(self) -> str:
        """Read the commit at the tip of `main`.

        Returns:
            str: The 40-hex commit SHA.

        Raises:
            BrokerRefusal: The request fails or the reply holds no 40-hex `object.sha`.
        """
        reply = self.api("GET", "/git/ref/heads/main")
        target = reply.get("object") if isinstance(reply, dict) else None
        sha = target.get("sha") if isinstance(target, dict) else None
        if not isinstance(sha, str) or not SHA_RE.fullmatch(sha):
            raise BrokerRefusal("the ref of main gives no valid commit SHA")
        return sha

    def _assert_workflows_unchanged(self, head_sha: str) -> None:
        """Refuse unless `.github/workflows` is the same at `head_sha` and at `main` (D11).

        Args:
            head_sha: The validated pull request head commit.

        Raises:
            BrokerRefusal: The two trees differ, or either one cannot be read.
        """
        try:
            head_tree = self._workflows_sha(head_sha)
            main_tree = self._workflows_sha(self._main_tip())
        except BrokerRefusal as refusal:
            raise BrokerRefusal(
                f"merge_pr refused: cannot read the tree of `.github/workflows`: {refusal}"
            ) from refusal
        if head_tree != main_tree:
            raise BrokerRefusal(
                "merge_pr refused: the pull request changes `.github/workflows`: the human merges it "
                "on the GitHub web page, or the branch is behind a workflow change on main and must "
                "be updated first"
            )

    def merge_pr(self, number: int, merge_method: str = "merge") -> dict[str, Any]:
        """Merge a pull request when it satisfies D4 and the workflow refusal D11.

        D4 covers head, base and required checks. D11 of Sprint 062 (ADR-0040) refuses a
        head whose `.github/workflows` differs from that of `main`. The head SHA is read
        once and sent with the merge, so GitHub rejects a head that moved afterwards.

        Args:
            number: Pull request number.
            merge_method: `merge`, `squash` or `rebase`.

        Returns:
            dict[str, Any]: Whether it merged and the merge commit SHA.

        Raises:
            BrokerRefusal: Head, base or a required check does not satisfy D4, the head
                SHA is malformed, or `.github/workflows` differs from `main` or cannot
                be read (D11).
        """
        if merge_method not in MERGE_METHODS:
            raise BrokerRefusal(f"merge_pr refused: merge_method must be one of {MERGE_METHODS}")
        pull = self.api("GET", f"/pulls/{number}")
        head, base = pull["head"], pull["base"]
        if not MERGE_HEAD_RE.fullmatch(str(head.get("ref", ""))) or base.get("ref") != "main":
            raise BrokerRefusal("merge_pr refused: head must be ai-sprint/* or hotfix/* and base main")
        head_sha = str(head.get("sha", ""))
        if not SHA_RE.fullmatch(head_sha):
            raise BrokerRefusal("merge_pr refused: the pull request head SHA is not a 40-hex SHA")
        failing = self._failing_checks(head_sha)
        if failing:
            raise BrokerRefusal(f"merge_pr refused: checks not in success: {', '.join(failing)}")
        self._assert_workflows_unchanged(head_sha)
        payload = {"merge_method": merge_method, "sha": head_sha}
        reply = self.api("PUT", f"/pulls/{number}/merge", payload)
        return {"merged": bool(reply.get("merged")), "sha": reply.get("sha")}

    def pr_status(self, number: int) -> dict[str, Any]:
        """Read a pull request's state and its check-run conclusions.

        Args:
            number: Pull request number.

        Returns:
            dict[str, Any]: State, merged flag, refs and check conclusions.
        """
        pull = self.api("GET", f"/pulls/{number}")
        sha = str(pull["head"]["sha"])
        runs = self.api("GET", f"/commits/{sha}/check-runs?per_page=100").get("check_runs", [])
        return {
            "state": pull.get("state"),
            "merged": bool(pull.get("merged")),
            "head": pull["head"].get("ref"),
            "base": pull["base"].get("ref"),
            "checks": {run.get("name"): run.get("conclusion") for run in runs},
        }

    def dependabot_alert(self, number: int) -> dict[str, Any]:
        """Read one Dependabot alert of the repository; performs no write.

        Args:
            number: Dependabot alert number (a positive integer).

        Returns:
            dict[str, Any]: The JSON of `GET /repos/{repository}/dependabot/alerts/{number}`.

        Raises:
            BrokerRefusal: The number is not a positive integer, or GitHub answered with a
                status of 400 or above.
        """
        if isinstance(number, bool) or not isinstance(number, int) or number < 1:
            raise BrokerRefusal("dependabot_alert refused: number must be a positive integer")
        alert: dict[str, Any] = self.api("GET", f"/dependabot/alerts/{number}")
        return alert

    def call(self, name: str, arguments: dict[str, Any]) -> dict[str, Any]:
        """Dispatch one tool call against the closed list.

        Args:
            name: Tool name.
            arguments: Tool arguments.

        Returns:
            dict[str, Any]: The operation result.

        Raises:
            BrokerRefusal: Unknown operation, `force` requested, or arguments that do not
                match the tool schema.
        """
        if name not in TOOLS:
            raise BrokerRefusal(f"unknown operation `{name}`")
        if arguments.get("force"):
            raise BrokerRefusal("force is never allowed")
        schema = TOOLS[name][1]
        unknown = set(arguments) - set(schema["properties"])
        missing = set(schema["required"]) - set(arguments)
        if unknown or missing:
            raise BrokerRefusal(f"{name} refused: unexpected {sorted(unknown)} or missing {sorted(missing)}")
        handler: Callable[..., dict[str, Any]] = getattr(self, name)
        return handler(**arguments)


# -- JSON-RPC / MCP ------------------------------------------------------------


def rpc_result(request_id: Any, result: dict[str, Any]) -> dict[str, Any]:
    """Build a JSON-RPC success reply.

    Args:
        request_id: The request id.
        result: The result object.

    Returns:
        dict[str, Any]: The reply message.
    """
    return {"jsonrpc": "2.0", "id": request_id, "result": result}


def rpc_error(request_id: Any, code: int, message: str) -> dict[str, Any]:
    """Build a JSON-RPC error reply.

    Args:
        request_id: The request id (None when unknown).
        code: JSON-RPC error code.
        message: Error text (never contains the token).

    Returns:
        dict[str, Any]: The reply message.
    """
    return {"jsonrpc": "2.0", "id": request_id, "error": {"code": code, "message": message}}


def tools_list() -> list[dict[str, Any]]:
    """List the closed tool set in MCP form.

    Returns:
        list[dict[str, Any]]: One entry per operation.
    """
    return [
        {"name": name, "description": text, "inputSchema": schema}
        for name, (text, schema) in TOOLS.items()
    ]


def handle_tool_call(broker: Broker, params: dict[str, Any]) -> dict[str, Any]:
    """Run a `tools/call` and wrap the outcome as an MCP tool result.

    Args:
        broker: The broker.
        params: The `tools/call` params.

    Returns:
        dict[str, Any]: A tool result with `isError` set on refusal or failure.
    """
    name = str(params.get("name", ""))
    arguments = params.get("arguments") or {}
    try:
        if not isinstance(arguments, dict):
            raise BrokerRefusal("arguments must be an object")
        text, is_error = json.dumps(broker.call(name, arguments)), False
    except BrokerRefusal as refusal:
        text, is_error = str(refusal), True
    except Exception as error:  # fault boundary: no operation failure may kill the server
        LOGGER.exception("operation %s failed", name)
        detail = f": {error.reason}" if isinstance(error, urllib.error.URLError) else ""
        text, is_error = f"{name} failed: {type(error).__name__}{detail}", True
    return {"content": [{"type": "text", "text": text}], "isError": is_error}


def handle_message(broker: Broker, message: dict[str, Any]) -> dict[str, Any] | None:
    """Answer one JSON-RPC message.

    Args:
        broker: The broker.
        message: The decoded message.

    Returns:
        dict[str, Any] | None: The reply, or None for a notification.
    """
    method, request_id = message.get("method"), message.get("id")
    params = message.get("params") or {}
    if request_id is None:
        return None
    if method == "initialize":
        version = params.get("protocolVersion", PROTOCOL_VERSION)
        return rpc_result(
            request_id,
            {
                "protocolVersion": version,
                "capabilities": {"tools": {}},
                "serverInfo": {"name": SERVER_NAME, "version": "1"},
            },
        )
    if method == "ping":
        return rpc_result(request_id, {})
    if method == "tools/list":
        return rpc_result(request_id, {"tools": tools_list()})
    if method == "tools/call":
        if params.get("name") not in TOOLS:
            return rpc_error(request_id, -32602, f"unknown operation `{params.get('name')}`")
        return rpc_result(request_id, handle_tool_call(broker, params))
    return rpc_error(request_id, -32601, f"method not found: {method}")


def reply_for_line(broker: Broker, line: str) -> dict[str, Any] | None:
    """Decode one input line and produce the reply for it.

    Args:
        broker: The broker.
        line: One non-empty input line.

    Returns:
        dict[str, Any] | None: The reply, or None for a notification.
    """
    try:
        message = json.loads(line)
        if not isinstance(message, dict):
            return rpc_error(None, -32600, "invalid request")
        return handle_message(broker, message)
    except ValueError:
        return rpc_error(None, -32700, "parse error")
    except Exception as error:  # fault boundary: keep serving after any fault
        LOGGER.exception("message handling failed")
        return rpc_error(None, -32603, f"internal error: {type(error).__name__}")


def serve(broker: Broker, stdin: TextIO, stdout: TextIO) -> None:
    """Read JSON-RPC messages by line until stdin closes.

    Args:
        broker: The broker.
        stdin: Input stream.
        stdout: Output stream.
    """
    for line in stdin:
        reply = reply_for_line(broker, line) if line.strip() else None
        if reply is not None:
            stdout.write(json.dumps(reply) + "\n")
            stdout.flush()


def main() -> int:
    """Load the configuration and serve MCP over stdio.

    Returns:
        int: Exit code (0 on stdin close, 2 on invalid configuration).
    """
    logging.basicConfig(stream=sys.stderr, level=logging.INFO)
    home = broker_home()
    try:
        config = load_config(home)
    except BrokerRefusal as refusal:
        LOGGER.error("%s", refusal)
        return 2
    serve(Broker(home, config), sys.stdin, sys.stdout)
    return 0


if __name__ == "__main__":
    sys.exit(main())
