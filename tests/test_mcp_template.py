"""Guards the template claude/mcp.json (Sprint 056, D12, Q3; H-007; Sprint 064 D5).

The template ships no MCP server: `mcpServers` is an empty object. It is still an
input of the install: install.py merges it into a host's .mcp.json, where
merge_json.py also removes retired servers, and cursor_adapter.py writes
.cursor/mcp.json from it. A server added here is launched outside the sandbox
with the host root as working directory. A Python server started with `-m` and
without `-I` puts that directory first on sys.path, so a host-root package named
like the served module shadows the installed one (SANDBOX_ENUMERATION.md E10).
A server that fetches a package from a registry at launch runs whatever the
registry serves (H-007).

What `test_template_equals_reviewed_copy` proves, and no more (agents.md §1
`fail_closed_claims`): the template, parsed with duplicate keys rejected, is
equal to `REVIEWED_TEMPLATE`, so any added, removed or changed key, server or
value fails until the reviewed copy is changed in the same commit, where a
reviewer sees it. It does not judge the reviewed copy itself. It does not cover
the content of a host `.mcp.json` or `.cursor/mcp.json`.

Two further rules apply to a server that a later reviewed copy adds, and each
checks a stated subset only: a `command` ending in `/python` or `/python3` takes
`-I` as its first argument, and a server has no `headers` key and no `${` text.
With no server in the template, synthetic servers are what exercise both rules.
"""
import copy
import json
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "claude" / "mcp.json"

# The template as reviewed in Sprint 064 C-02. Change it only together with
# claude/mcp.json, and only after reviewing what a new entry launches.
REVIEWED_TEMPLATE: dict[str, Any] = {"mcpServers": {}}

# The template before H-007 (95642f0), kept as a rejected case.
PRE_H007_SERVER: dict[str, Any] = {
    "command": "/bin/bash",
    "args": [".agents/mcp_servers/github_mcp/scripts/start_mcp.sh"],
    "env": {},
    "description": "Git Security and Audit Filter - Git Sync Auditor",
}

# The remote `github` entry removed in Sprint 062 G-04 (it conflicts with the
# local-scope server of ADR-0038), kept as a rejected case.
RETIRED_REMOTE_GITHUB_SERVER: dict[str, Any] = {
    "type": "http",
    "url": "https://api.githubcopilot.com/mcp/",
    "description": "GitHub Remote MCP Server (OAuth via /mcp)",
}

DOCKER_SERVER: dict[str, Any] = {
    "command": "docker",
    "args": ["run", "-i", "--rm", "ghcr.io/github/github-mcp-server"],
}

# The `graphify` entry removed in Sprint 064 C-02, kept as a rejected case.
RETIRED_GRAPHIFY_SERVER: dict[str, Any] = {
    "command": ".agents/venv_skillopt/bin/python",
    "args": ["-I", "-m", "graphify.serve", "graphify-out/graph.json"],
    "description": "Graphify Knowledge Graph MCP Server",
}
UNISOLATED_GRAPHIFY_SERVER: dict[str, Any] = {
    **RETIRED_GRAPHIFY_SERVER,
    "args": ["-m", "graphify.serve", "graphify-out/graph.json"],
}


def _unique_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    """Build a JSON object, refusing a key that appears twice.

    Args:
        pairs: The key/value pairs of one JSON object, in document order.

    Returns:
        The object as a dict.

    Raises:
        ValueError: If a key is repeated; parsers keep one of the two silently.
    """
    keys = [key for key, _ in pairs]
    duplicates = sorted({key for key in keys if keys.count(key) > 1})
    if duplicates:
        raise ValueError(f"duplicate JSON keys: {duplicates}")
    return dict(pairs)


def _template() -> dict[str, Any]:
    """Return the template as shipped.

    Returns:
        The parsed content of `claude/mcp.json`, duplicate keys rejected.
    """
    return json.loads(TEMPLATE.read_text(encoding="utf-8"), object_pairs_hook=_unique_keys)


def _is_reviewed(template: dict[str, Any]) -> bool:
    """Tell whether a template is exactly the reviewed copy.

    Args:
        template: A parsed `mcp.json` document.

    Returns:
        bool: True only when the whole document equals `REVIEWED_TEMPLATE`.
    """
    return template == REVIEWED_TEMPLATE


def _unisolated_python_servers(document: dict[str, Any]) -> list[str]:
    """Return the Python servers whose first argument is not `-I`.

    Args:
        document: A parsed `mcp.json` document.

    Returns:
        Names of the servers whose `command` ends with `/python` or `/python3`
        and whose `args` do not start with `-I`. Other commands are not checked.
    """
    return [
        name for name, server in document["mcpServers"].items()
        if server.get("command", "").endswith(("/python", "/python3"))
        and server.get("args", [])[:1] != ["-I"]
    ]


def _credential_servers(document: dict[str, Any]) -> list[str]:
    """Return the servers that carry a header or a variable expansion.

    Args:
        document: A parsed `mcp.json` document.

    Returns:
        Names of the servers with a `headers` key or the text `${` in the entry.
    """
    return [
        name for name, server in document["mcpServers"].items()
        if "headers" in server or "${" in json.dumps(server)
    ]


def test_template_equals_reviewed_copy() -> None:
    """The shipped template is exactly the reviewed copy (H-007, Sprint 064 D5)."""
    assert _is_reviewed(_template())


def test_template_servers_run_isolated() -> None:
    """No Python server of the shipped template starts without `-I`."""
    assert _unisolated_python_servers(_template()) == []


@pytest.mark.parametrize(("server", "flagged"), [
    (RETIRED_GRAPHIFY_SERVER, False),
    (UNISOLATED_GRAPHIFY_SERVER, True),
    ({"command": "/usr/bin/python3", "args": ["-m", "x", "-I"]}, True),
    ({"command": "/usr/bin/python3"}, True),
    (DOCKER_SERVER, False),
    (RETIRED_REMOTE_GITHUB_SERVER, False),
], ids=["isolated", "no -I", "-I last", "no args", "not Python", "no command"])
def test_unisolated_python_server_is_named(server: dict[str, Any], flagged: bool) -> None:
    """The isolation rule names a Python server without a leading `-I`, and no other."""
    assert _unisolated_python_servers({"mcpServers": {"x": server}}) == (["x"] if flagged else [])


def test_no_server_carries_a_credential() -> None:
    """No server entry of the shipped template has `headers` or a `${` expansion."""
    assert _credential_servers(_template()) == []


@pytest.mark.parametrize(("server", "flagged"), [
    ({**RETIRED_REMOTE_GITHUB_SERVER, "headers": {}}, True),
    ({"command": "x", "env": {"TOKEN": "${TOKEN}"}}, True),
    (RETIRED_REMOTE_GITHUB_SERVER, False),
], ids=["headers", "expansion", "neither"])
def test_credential_server_is_named(server: dict[str, Any], flagged: bool) -> None:
    """The credential rule names a server with `headers` or `${`, and no other."""
    assert _credential_servers({"mcpServers": {"x": server}}) == (["x"] if flagged else [])


def _add(name: str, server: dict[str, Any]) -> Callable[[dict[str, Any]], None]:
    """Return a mutation that adds one server to a template copy.

    Args:
        name: Server name.
        server: Server entry.

    Returns:
        A function that adds the entry under `mcpServers`, in place.
    """
    return lambda template: template["mcpServers"].update({name: server})


MUTATIONS: dict[str, Callable[[dict[str, Any]], None]] = {
    "pre-H-007 server": _add("git-sync-agent", PRE_H007_SERVER),
    "retired remote github server": _add("github", RETIRED_REMOTE_GITHUB_SERVER),
    "docker server": _add("x", DOCKER_SERVER),
    "graphify with -I": _add("graphify", RETIRED_GRAPHIFY_SERVER),
    "graphify without -I": _add("graphify", UNISOLATED_GRAPHIFY_SERVER),
    "removed mcpServers": lambda t: t.pop("mcpServers"),
    "mcpServers is a list": lambda t: t.update({"mcpServers": []}),
    "mcpServers is null": lambda t: t.update({"mcpServers": None}),
    "top-level key": lambda t: t.update({"servers": {}}),
}


def test_duplicate_keys_are_refused() -> None:
    """A repeated key fails to parse instead of one copy being kept silently (F-R5-4)."""
    with pytest.raises(ValueError, match="duplicate JSON keys"):
        json.loads('{"command": "/bin/bash", "command": "x"}', object_pairs_hook=_unique_keys)


@pytest.mark.parametrize("mutation", sorted(MUTATIONS))
def test_any_change_is_rejected(mutation: str) -> None:
    """Each change to the reviewed copy makes the guard reject it (the guard is not vacuous)."""
    template = copy.deepcopy(REVIEWED_TEMPLATE)
    MUTATIONS[mutation](template)
    assert not _is_reviewed(template)
