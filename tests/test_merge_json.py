"""Tests for scripts/merge_json.py — the non-destructive merge that touches
host users' .claude/settings.json and .mcp.json. A regression here corrupts
real user configuration, hence the coverage."""
import copy
import json
import sys
from pathlib import Path
from typing import ClassVar

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))
import merge_json
from merge_json import merge


def test_adds_missing_keys():
    dest = {}
    template = {"hooks": {"SessionStart": ["x"]}}
    assert merge(dest, template) == {"hooks": {"SessionStart": ["x"]}}


def test_never_overwrites_host_scalars():
    dest = {"model": "opus"}
    template = {"model": "sonnet"}
    assert merge(dest, template)["model"] == "opus"


def test_deep_merges_nested_dicts():
    dest = {"hooks": {"PreToolUse": ["host-hook"]}}
    template = {"hooks": {"SessionStart": ["ours"], "PreToolUse": ["ours"]}}
    result = merge(dest, template)
    assert result["hooks"]["SessionStart"] == ["ours"]
    # Host list preserved, template item appended without duplication logic clobbering it
    assert "host-hook" in result["hooks"]["PreToolUse"]


def test_appends_list_items_without_duplicates():
    dest = {"permissions": {"deny": ["Bash(rm -rf /:*)"]}}
    template = {"permissions": {"deny": ["Bash(rm -rf /:*)", "Bash(git push -f:*)"]}}
    result = merge(dest, template)
    assert result["permissions"]["deny"].count("Bash(rm -rf /:*)") == 1
    assert "Bash(git push -f:*)" in result["permissions"]["deny"]


def test_mcp_servers_merge_is_additive():
    dest = {"mcpServers": {"host-server": {"command": "x"}}}
    template = {"mcpServers": {"graphify": {"command": "y"}}}
    result = merge(dest, template)
    assert set(result["mcpServers"]) == {"host-server", "graphify"}


class TestDeprecatedHookPrune:
    """A template hook-command upgrade must replace old entries on re-install,
    never duplicate them, and never touch the host's own hooks."""

    def _old_host_settings(self):
        return {"hooks": {
            "SessionStart": [{"hooks": [
                {"type": "command", "command": "python3 .agents/hooks/on_init.py"}]}],
            "PreToolUse": [{"matcher": "Bash", "hooks": [
                {"type": "command", "command": "python3 .agents/hooks/on_commit.py"},
                {"type": "command", "command": "python3 my_own_hook.py"}]}],
        }}

    def test_deprecated_commands_are_pruned(self):
        dest = self._old_host_settings()
        merge_json.prune_deprecated_hooks(dest)
        cmds = [h["command"] for ms in dest["hooks"].values() for m in ms for h in m["hooks"]]
        assert cmds == ["python3 my_own_hook.py"]

    def test_empty_matchers_and_events_are_removed(self):
        dest = {"hooks": {"Stop": [{"hooks": [
            {"type": "command", "command": "python3 .agents/hooks/state_mirror.py"}]}]}}
        merge_json.prune_deprecated_hooks(dest)
        assert "Stop" not in dest["hooks"]

    def test_reinstall_upgrades_without_duplicates(self):
        import json as _json
        template = _json.loads(
            (Path(__file__).resolve().parent.parent / "claude" / "settings.hooks.json").read_text())
        dest = self._old_host_settings()
        merge_json.prune_deprecated_hooks(dest)
        merged = merge_json.merge(dest, template)
        session_start = merged["hooks"]["SessionStart"]
        assert len(session_start) == 1
        assert "if [ -f .agents/hooks/on_init.py ]" in session_start[0]["hooks"][0]["command"]
        pre_cmds = [h["command"] for m in merged["hooks"]["PreToolUse"] for h in m["hooks"]]
        assert "python3 my_own_hook.py" in pre_cmds

    def test_pre_install_py_session_start_command_is_replaced(self):
        """W44: the SessionStart command naming the install.sh shim is retired."""
        import json as _json
        template = _json.loads(
            (Path(__file__).resolve().parent.parent / "claude" / "settings.hooks.json").read_text())
        new_cmd = template["hooks"]["SessionStart"][0]["hooks"][0]["command"]
        old_cmd = next(c for c in merge_json.DEPRECATED_HOOK_COMMANDS if "install.sh" in c)
        assert old_cmd != new_cmd
        dest = {"hooks": {"SessionStart": [{"hooks": [{"type": "command", "command": old_cmd}]}]}}
        merge_json.prune_deprecated_hooks(dest)
        merged = merge_json.merge(dest, template)
        cmds = [h["command"] for m in merged["hooks"]["SessionStart"] for h in m["hooks"]]
        assert cmds == [new_cmd]

    def test_retired_subagent_stop_entry_is_pruned_and_host_entry_kept(self):
        """KI-057-4: the retired check_role_artifact SubagentStop entry leaves hosts."""
        import json as _json
        template = _json.loads(
            (Path(__file__).resolve().parent.parent / "claude" / "settings.hooks.json").read_text())
        retired = ("if [ -f .agents/scripts/check_role_artifact.py ]; then "
                   "python3 .agents/scripts/check_role_artifact.py --from-hook; fi")
        dest = {"hooks": {"SubagentStop": [{"hooks": [
            {"type": "command", "command": retired},
            {"type": "command", "command": "python3 my_own_stop_hook.py"}]}]}}
        merge_json.prune_deprecated_hooks(dest)
        merged = merge_json.merge(dest, template)
        cmds = [h["command"] for m in merged["hooks"]["SubagentStop"] for h in m["hooks"]]
        assert cmds == ["python3 my_own_stop_hook.py"]


def test_merge_preserves_host_deny_and_adds_template_deny():
    """Abort criterion for Sprint 027 C1: re-install must not drop host deny rules."""
    dest = {
        "permissions": {
            "deny": [
                "Bash(git push --force:*)",
                "Bash(host-only-deny:*)",
            ]
        }
    }
    template = {
        "permissions": {
            "deny": [
                "Bash(git push --force:*)",
                "Bash(git push -f:*)",
                "Bash(rm -rf /:*)",
            ],
            "defaultMode": "auto",
        },
        "autoMode": {
            "hard_deny": ["$defaults", "Never force-push."],
        },
    }
    result = merge(dest, template)
    deny = result["permissions"]["deny"]
    assert "Bash(host-only-deny:*)" in deny
    assert "Bash(git push --force:*)" in deny
    assert deny.count("Bash(git push --force:*)") == 1
    assert "Bash(rm -rf /:*)" in deny
    assert result["permissions"]["defaultMode"] == "auto"
    assert result["autoMode"]["hard_deny"][0] == "$defaults"


class TestRetiredValuePrune:
    """Values the framework once shipped and retired leave host lists on merge."""

    RETIRED: ClassVar[dict[str, frozenset[str]]] = {"sandbox.filesystem.denyRead": frozenset({"./old-secret"})}

    def test_retired_value_absent_from_template_is_removed(self):
        dest = {"sandbox": {"filesystem": {"denyRead": ["./old-secret", "./keep"]}}}
        template = {"sandbox": {"filesystem": {"denyRead": ["./new"]}}}
        result = merge(dest, template, retired=self.RETIRED)
        assert "./old-secret" not in result["sandbox"]["filesystem"]["denyRead"]

    def test_host_added_value_survives(self):
        dest = {"sandbox": {"filesystem": {"denyRead": ["./old-secret", "./host-own"]}}}
        template = {"sandbox": {"filesystem": {"denyRead": ["./new"]}}}
        deny = merge(dest, template, retired=self.RETIRED)["sandbox"]["filesystem"]["denyRead"]
        assert "./host-own" in deny and "./new" in deny

    def test_retired_value_still_in_template_is_kept(self):
        dest = {"sandbox": {"filesystem": {"denyRead": ["./old-secret"]}}}
        template = {"sandbox": {"filesystem": {"denyRead": ["./old-secret"]}}}
        deny = merge(dest, template, retired=self.RETIRED)["sandbox"]["filesystem"]["denyRead"]
        assert deny == ["./old-secret"]

    def test_empty_retired_mapping_changes_nothing(self):
        dest = {"a": {"b": ["x", "y"]}}
        assert merge(dest, {"a": {"b": ["z"]}}, retired={}) == {"a": {"b": ["x", "y", "z"]}}

    def test_missing_key_path_is_a_noop(self):
        dest = {"other": ["./old-secret"]}
        merge_json.prune_retired_values(dest, {}, self.RETIRED)
        assert dest == {"other": ["./old-secret"]}


RETIRED_EXCLUDED = frozenset({
    "python3 -I .agents/scripts/with_env.py graphify-extract",
    "python3 -I .agents/scripts/with_env.py graphify-extract-deep",
    "python3 -I .agents/scripts/with_env.py graphify-label",
    "gh pr create *",
    "gh release create *",
    "gh pr checks *",
    "gh pr list *",
    "gh repo view *",
    "gh release view *",
    "gh auth status",
})


# KI-056-3: the per-subtree entries `bb2463a` replaced with the whole submodule.
_SUBTREES = ("hooks", "scripts", "config", "skills", "claude")
RETIRED_SUBTREE_DENY = frozenset({
    "Edit(/.agents/scripts/with_env.py)",
    "Edit(/.agents/config/with_env_allowlist.json)",
    "Edit(/.agents/venv_skillopt/**)",
    *(f"Edit(/.agents/{name}/**)" for name in _SUBTREES),
})
RETIRED_SUBTREE_DENY_WRITE = frozenset({
    "./.agents/scripts/with_env.py",
    "./.agents/config/with_env_allowlist.json",
    "./.agents/venv_skillopt",
    *(f"./.agents/{name}" for name in _SUBTREES),
})


def _real_settings_template() -> dict:
    path = Path(__file__).parent.parent / "claude" / "settings.hooks.json"
    return json.loads(path.read_text(encoding="utf-8"))


class TestSubtreeDenyRetirement:
    """Hosts bridged before `bb2463a` lose the per-subtree denies, keep their own."""

    def test_old_subtree_denies_are_pruned_and_host_entries_survive(self):
        dest = {
            "permissions": {"deny": [*sorted(RETIRED_SUBTREE_DENY), "Read(/.env)", "Edit(/secrets/**)"]},
            "sandbox": {"filesystem": {"denyWrite": [
                *sorted(RETIRED_SUBTREE_DENY_WRITE), "./.env", "./host-own"]}},
        }
        merged = merge(dest, _real_settings_template())
        deny = merged["permissions"]["deny"]
        deny_write = merged["sandbox"]["filesystem"]["denyWrite"]
        assert not RETIRED_SUBTREE_DENY & set(deny)
        assert not RETIRED_SUBTREE_DENY_WRITE & set(deny_write)
        assert {"Edit(/secrets/**)", "Edit(/.agents/**)", "Read(/.env)"} <= set(deny)
        assert {"./host-own", "./.agents", "./.env"} <= set(deny_write)


class TestShippedHooksReplaced:
    """The merge itself (the install path) replaces shipped hook commands once."""

    ON_COMMIT, GUARD = (
        entry["hooks"][0]["command"]
        for entry in _real_settings_template()["hooks"]["PreToolUse"])

    def _commands(self, settings: dict, event: str) -> list[str]:
        return [h["command"] for m in settings["hooks"][event] for h in m["hooks"]]

    def test_bare_deprecated_command_does_not_survive_merge(self):
        dest = {"hooks": {"PreToolUse": [{"matcher": "Bash", "hooks": [
            {"type": "command", "command": "python3 .agents/hooks/on_commit.py"}]}]}}
        merged = merge(dest, _real_settings_template())
        assert self._commands(merged, "PreToolUse") == [self.ON_COMMIT, self.GUARD]

    def test_changed_matcher_shape_does_not_duplicate_shipped_command(self):
        old_shape = {"matcher": "Bash|Edit", "hooks": [
            {"type": "command", "command": self.ON_COMMIT},
            {"type": "command", "command": "python3 my_own_hook.py"}]}
        merged = merge({"hooks": {"PreToolUse": [old_shape]}}, _real_settings_template())
        commands = self._commands(merged, "PreToolUse")
        assert commands.count(self.ON_COMMIT) == 1
        assert "python3 my_own_hook.py" in commands

    def test_merge_twice_equals_merge_once(self):
        template = _real_settings_template()
        dest = {"hooks": {"PreToolUse": [{"matcher": "Bash", "hooks": [
            {"type": "command", "command": "python3 .agents/hooks/on_commit.py"},
            {"type": "command", "command": "python3 my_own_hook.py"}]}]}}
        once = merge(copy.deepcopy(dest), template)
        twice = merge(copy.deepcopy(once), template)
        assert twice == once

    def test_events_the_template_lacks_are_untouched(self):
        dest = {"hooks": {"HostEvent": [{"hooks": [{"type": "command", "command": "x"}]}]}}
        merged = merge(copy.deepcopy(dest), _real_settings_template())
        assert merged["hooks"]["HostEvent"] == dest["hooks"]["HostEvent"]


# The hooks block the template shipped with cwd-relative paths (KI-062-34),
# as a host bridged before QG7-1 holds it.
RELATIVE_PATH_HOOKS = {
    "SessionStart": [{"hooks": [{"type": "command", "command": (
        "if [ -f .agents/hooks/on_init.py ]; then python3 .agents/hooks/on_init.py; else echo "
        "'\u26a0\ufe0f [.agents] hooks unavailable \u2014 initialize the submodule: "
        "git submodule update --init .agents && python3 .agents/scripts/install.py'; fi")}]}],
    "PreToolUse": [
        {"matcher": "Bash", "hooks": [{"type": "command", "command": (
            "if [ -f .agents/hooks/on_commit.py ]; then python3 .agents/hooks/on_commit.py; fi")}]},
        {"matcher": "Grep|Bash", "hooks": [{"type": "command", "command": (
            "if [ -f .agents/scripts/graph_first_guard.py ]; then "
            "python3 -I .agents/scripts/graph_first_guard.py; fi")}]},
    ],
    "Stop": [{"hooks": [{"type": "command", "command": (
        "if [ -f .agents/hooks/state_mirror.py ]; then python3 .agents/hooks/state_mirror.py; fi")}]}],
    "PreCompact": [{"hooks": [{"type": "command", "command": (
        "if [ -f .agents/scripts/persist_session_context.py ]; then "
        "python3 .agents/scripts/persist_session_context.py; fi")}]}],
    "PostCompact": [{"hooks": [{"type": "command", "command": (
        "if [ -f docs/active_state.json ]; then echo '[.agents] PostCompact: re-read "
        "docs/active_state.json and the current sprint task_scope.md (anti_amnesia)'; fi")}]}],
    "SessionEnd": [{"hooks": [{"type": "command", "command": (
        "if [ -f .agents/scripts/session_end_hook.py ]; then "
        "python3 .agents/scripts/session_end_hook.py; fi")}]}],
}


def _commands_by_event(settings: dict) -> dict[str, list[str]]:
    """Return the hook commands of a settings dict, sorted, per event.

    Args:
        settings: A settings dict with a `hooks` block.

    Returns:
        Event name to its sorted `command` strings.
    """
    return {
        event: sorted(h["command"] for m in matchers for h in m["hooks"])
        for event, matchers in settings["hooks"].items()
    }


def _rewritten_template() -> dict:
    """Return a template whose every hook command differs from the relative-path one.

    Returns:
        A settings dict shaped like RELATIVE_PATH_HOOKS with new command text.
    """
    hooks = copy.deepcopy(RELATIVE_PATH_HOOKS)
    entries = [h for matchers in hooks.values() for m in matchers for h in m["hooks"]]
    for hook in entries:
        hook["command"] = f"cd /project && {hook['command']}"
    return {"hooks": hooks}


class TestRelativePathHooksReplaced:
    """A re-install replaces the relative-path hook commands in every event."""

    HOST_HOOK: ClassVar[dict] = {"type": "command", "command": "python3 my_own_hook.py"}

    def _host(self) -> dict:
        hooks = copy.deepcopy(RELATIVE_PATH_HOOKS)
        for matchers in hooks.values():
            matchers.append({"hooks": [dict(self.HOST_HOOK)]})
        return {"hooks": hooks}

    def _expected(self, template: dict) -> dict[str, list[str]]:
        return {
            event: sorted([*commands, self.HOST_HOOK["command"]])
            for event, commands in _commands_by_event(template).items()
        }

    @pytest.mark.parametrize("load", [_rewritten_template, _real_settings_template])
    def test_each_hook_once_and_host_hooks_kept(self, load):
        template = load()
        merged = merge(self._host(), template)
        assert _commands_by_event(merged) == self._expected(template)

    @pytest.mark.parametrize("load", [_rewritten_template, _real_settings_template])
    def test_second_merge_changes_nothing(self, load):
        once = merge(self._host(), load())
        assert merge(copy.deepcopy(once), load()) == once

    def test_every_replaced_command_is_listed(self):
        listed = merge_json.DEPRECATED_HOOK_COMMANDS
        assert _commands_by_event({"hooks": RELATIVE_PATH_HOOKS}).keys() == {
            "SessionStart", "PreToolUse", "Stop", "PreCompact", "PostCompact", "SessionEnd"}
        for commands in _commands_by_event({"hooks": RELATIVE_PATH_HOOKS}).values():
            assert set(commands) <= listed


class TestShippedRetiredValues:
    """The real RETIRED_VALUES applied against the real shipped template."""

    def test_retired_values_are_exactly_the_reviewed_four_lists(self):
        assert dict(merge_json.RETIRED_VALUES) == {
            "sandbox.excludedCommands": RETIRED_EXCLUDED,
            "permissions.deny": RETIRED_SUBTREE_DENY,
            "sandbox.filesystem.denyWrite": RETIRED_SUBTREE_DENY_WRITE,
            "sandbox.network.allowedDomains": frozenset({"skills.sh"}),
        }

    def test_real_template_merge_drops_skills_sh_and_keeps_other_domains(self):
        dest = {"sandbox": {"network": {"allowedDomains": [
            "skills.sh", "api.osv.dev", "host.example.com"]}}}
        merged = merge(dest, _real_settings_template())
        domains = merged["sandbox"]["network"]["allowedDomains"]
        assert "skills.sh" not in domains
        assert {"api.osv.dev", "host.example.com"} <= set(domains)

    def test_real_template_merge_drops_retired_and_keeps_host_entry(self):
        template_path = Path(__file__).parent.parent / "claude" / "settings.hooks.json"
        template = json.loads(template_path.read_text(encoding="utf-8"))
        dest = {"sandbox": {"excludedCommands": [*sorted(RETIRED_EXCLUDED), "gh run list *"]}}
        excluded = merge(dest, template)["sandbox"]["excludedCommands"]
        assert not RETIRED_EXCLUDED & set(excluded)
        assert "gh run list *" in excluded


# `graphify` entries the template has shipped, and the shapes the additive merge
# left in hosts bridged before `bb2c683` (Hotfix H-008).
GRAPHIFY_PRE_246CD20 = {
    "command": ".agents/venv_skillopt/bin/python",
    "args": ["-m", "graphify.serve", "graphify-out/graph.json"],
    "description": "Graphify Knowledge Graph MCP Server",
}
RETIRED_LAUNCHER = ".agents/mcp_servers/github_mcp/scripts/start_mcp.sh"
# A template that defines a server. The shipped one defines none (Sprint 064 D5),
# so the replace-whole rule of H-008 is exercised with this one.
SYNTHETIC_MCP_TEMPLATE = {"mcpServers": {"graphify": {
    **GRAPHIFY_PRE_246CD20,
    "args": ["-I", *GRAPHIFY_PRE_246CD20["args"]],
}}}


def _graphify_host_shapes() -> dict[str, dict]:
    """Return the host entries that a template defining `graphify` must replace.

    Returns:
        Named host entries: the pre-`bb2c683` shape, that shape after an
        additive re-merge appended `-I` at the end, and a host-changed command.
    """
    appended = copy.deepcopy(GRAPHIFY_PRE_246CD20)
    appended["args"].append("-I")
    changed = {**copy.deepcopy(GRAPHIFY_PRE_246CD20), "command": "python3"}
    return {"pre-bb2c683": GRAPHIFY_PRE_246CD20, "appended -I": appended, "host command": changed}


def _real_mcp_template() -> dict:
    """Return the shipped `claude/mcp.json`.

    Returns:
        The parsed template.
    """
    path = Path(__file__).resolve().parent.parent / "claude" / "mcp.json"
    return json.loads(path.read_text(encoding="utf-8"))


class TestTemplateOwnedMcpServers:
    """A server the template defines is the template's entry after every merge (H-008)."""

    SHAPES: ClassVar[list[str]] = sorted(_graphify_host_shapes())

    @pytest.mark.parametrize("shape", SHAPES)
    def test_template_server_replaces_host_entry(self, shape: str) -> None:
        """Every historical host shape of a template server becomes the template entry."""
        template = copy.deepcopy(SYNTHETIC_MCP_TEMPLATE)
        dest = {"mcpServers": {"graphify": copy.deepcopy(_graphify_host_shapes()[shape])}}
        assert merge(dest, template)["mcpServers"]["graphify"] == template["mcpServers"]["graphify"]

    def test_host_own_server_is_untouched(self) -> None:
        """A server the template does not define is left exactly as the host wrote it."""
        own = {"command": "node", "args": ["server.js"], "env": {"K": "v"}}
        result = merge({"mcpServers": {"host-server": copy.deepcopy(own)}}, _real_mcp_template())
        assert result["mcpServers"]["host-server"] == own

    def test_replacement_is_reported(self, capsys: pytest.CaptureFixture[str]) -> None:
        """A host entry that differed from the template is named on stderr."""
        dest = {"mcpServers": {"graphify": copy.deepcopy(GRAPHIFY_PRE_246CD20)}}
        merge(dest, copy.deepcopy(SYNTHETIC_MCP_TEMPLATE))
        assert "replaced MCP server 'graphify'" in capsys.readouterr().err

    @pytest.mark.parametrize("host_servers", [["x"], None, "x"])
    def test_non_mapping_host_servers_are_reported(
        self, host_servers: object, capsys: pytest.CaptureFixture[str]
    ) -> None:
        """A host `mcpServers` that is not a mapping is left as is and named on stderr (QA-H008-R1-1)."""
        result = merge({"mcpServers": copy.deepcopy(host_servers)}, _real_mcp_template())
        assert result["mcpServers"] == host_servers
        assert "not a mapping" in capsys.readouterr().err

    @pytest.mark.parametrize("name", ["git-sync-agent", "github-sentinel"])
    def test_retired_server_with_shipped_launch_is_removed(self, name: str) -> None:
        """A retired server whose launch is the one the framework shipped is removed."""
        entry = {"command": "/bin/bash", "args": [RETIRED_LAUNCHER], "env": {"GITHUB_TOKEN": "x"}}
        assert name not in merge({"mcpServers": {name: entry}}, _real_mcp_template())["mcpServers"]

    def test_retired_name_with_host_launch_is_kept(self, capsys: pytest.CaptureFixture[str]) -> None:
        """A retired name the host relaunched differently is kept and reported."""
        entry = {"command": "node", "args": ["mine.js"]}
        dest = {"mcpServers": {"github-sentinel": copy.deepcopy(entry)}}
        result = merge(dest, _real_mcp_template())
        assert result["mcpServers"]["github-sentinel"] == entry
        assert "github-sentinel" in capsys.readouterr().err


# The only `github` server entry the template ever shipped; G-04 removed it.
SHIPPED_GITHUB = {
    "type": "http",
    "url": "https://api.githubcopilot.com/mcp/",
    "description": "GitHub Remote MCP Server (OAuth via /mcp)",
}
HOST_HEADER_VALUE = "Bearer HOST-HEADER-SENTINEL"


class TestRetiredHttpMcpServer:
    """The retired remote `github` server leaves hosts that did not change it (G-05)."""

    @pytest.mark.parametrize("entry", [
        SHIPPED_GITHUB,
        {**SHIPPED_GITHUB, "description": "host wording"},
        {key: value for key, value in SHIPPED_GITHUB.items() if key != "description"},
    ], ids=["shipped", "other description", "no description"])
    def test_shipped_entry_is_removed(
        self, entry: dict, capsys: pytest.CaptureFixture[str]
    ) -> None:
        """The shipped `type` and `url` alone identify the entry; the removal is named."""
        result = merge({"mcpServers": {"github": copy.deepcopy(entry)}}, _real_mcp_template())
        assert "github" not in result["mcpServers"]
        assert "removed retired MCP server 'github'" in capsys.readouterr().err

    @pytest.mark.parametrize("entry", [
        {**SHIPPED_GITHUB, "url": "https://host.example.com/mcp/"},
        {**SHIPPED_GITHUB, "type": "sse"},
        {**SHIPPED_GITHUB, "headers": {"Authorization": HOST_HEADER_VALUE}},
        {**SHIPPED_GITHUB, "env": {}},
        {**SHIPPED_GITHUB, "command": None},
        {"command": "node", "args": ["mine.js"]},
        {},
        None,
    ], ids=["url", "type", "headers", "env", "null command", "stdio", "empty", "null entry"])
    def test_changed_entry_is_kept_and_reported_without_values(
        self, entry: object, capsys: pytest.CaptureFixture[str]
    ) -> None:
        """A `github` entry the host changed survives; the notice prints no host value."""
        result = merge({"mcpServers": {"github": copy.deepcopy(entry)}}, _real_mcp_template())
        assert result["mcpServers"]["github"] == entry
        notices = capsys.readouterr().err
        assert "kept MCP server 'github'" in notices
        assert "launch" not in notices
        assert HOST_HEADER_VALUE not in notices
        assert "example.com" not in notices and "mine.js" not in notices

    def test_template_that_ships_the_name_keeps_it(self) -> None:
        """A name the template still defines is not retired."""
        template = {"mcpServers": {"github": SHIPPED_GITHUB}}
        result = merge({"mcpServers": {"github": copy.deepcopy(SHIPPED_GITHUB)}}, template)
        assert result["mcpServers"]["github"] == SHIPPED_GITHUB

    def test_real_template_merge_leaves_only_host_servers(self) -> None:
        """A host holding shipped `github` and `graphify` entries ends with its own servers."""
        own = {"type": "http", "url": "https://host.example.com/mcp/"}
        dest = {"mcpServers": {
            "github": copy.deepcopy(SHIPPED_GITHUB),
            "graphify": copy.deepcopy(SYNTHETIC_MCP_TEMPLATE["mcpServers"]["graphify"]),
            "host-server": copy.deepcopy(own),
        }}
        assert merge(dest, _real_mcp_template())["mcpServers"] == {"host-server": own}


def _retired_stop_command() -> str:
    """Return the retired `SubagentStop` command (KI-062-45).

    Returns:
        The member of DEPRECATED_HOOK_COMMANDS that runs check_role_artifact.py.
    """
    return next(c for c in merge_json.DEPRECATED_HOOK_COMMANDS if "check_role_artifact" in c)


def _hook(command: object) -> dict:
    """Return one `command` hook entry.

    Args:
        command: The `command` value, of any JSON kind.

    Returns:
        The hook entry.
    """
    return {"type": "command", "command": command}


class TestRetiredHooksInEventsTheTemplateLacks:
    """A retired command leaves an event the template does not define (KI-062-45)."""

    RETIRED: ClassVar[str] = _retired_stop_command()
    OWN: ClassVar[dict] = _hook("python3 my_own_stop_hook.py")

    def test_template_does_not_define_the_event(self) -> None:
        assert "SubagentStop" not in _real_settings_template()["hooks"]

    @pytest.mark.parametrize(("before", "after"), [
        ([{"hooks": [_hook(RETIRED), OWN]}], [{"hooks": [OWN]}]),
        ([{"matcher": "A", "hooks": [_hook(RETIRED)]}, {"matcher": "B", "hooks": [OWN]}],
         [{"matcher": "B", "hooks": [OWN]}]),
        ([{"matcher": "B", "hooks": []}, "x", None, {"hooks": [_hook(RETIRED), "s", _hook(["x"])]}],
         [{"matcher": "B", "hooks": []}, "x", None, {"hooks": ["s", _hook(["x"])]}]),
        ([{"matcher": "Bash"}, {"hooks": [_hook(RETIRED), _hook({"a": 1})]}],
         [{"matcher": "Bash"}, {"hooks": [_hook({"a": 1})]}]),
    ], ids=["host hook kept", "emptied matcher", "mixed entries", "dict command"])
    def test_only_the_retired_command_is_removed(self, before: list, after: list) -> None:
        merged = merge({"hooks": {"SubagentStop": copy.deepcopy(before)}}, _real_settings_template())
        assert merged["hooks"]["SubagentStop"] == after

    def test_an_emptied_event_is_dropped(self) -> None:
        dest = {"hooks": {"SubagentStop": [{"hooks": [_hook(self.RETIRED)]}]}}
        assert "SubagentStop" not in merge(dest, _real_settings_template())["hooks"]

    @pytest.mark.parametrize("value", [
        [],
        [{"matcher": "Bash"}],
        [{"matcher": "B", "hooks": []}],
        [{"matcher": "B", "hooks": "x"}],
        ["x"],
        [None],
        [{"hooks": ["python3 x.py"]}],
        [{"hooks": [_hook(["x"])]}],
        [{"hooks": [_hook({"a": "b"})]}],
        "x",
        None,
        {"a": 1},
    ])
    def test_event_without_a_retired_command_is_left_as_found(self, value: object) -> None:
        merged = merge({"hooks": {"HostEvent": copy.deepcopy(value)}}, _real_settings_template())
        assert merged["hooks"]["HostEvent"] == value

    @pytest.mark.parametrize("hooks", [[], None, "x"])
    def test_non_mapping_hooks_is_left_as_found(self, hooks: object) -> None:
        merged = merge({"hooks": copy.deepcopy(hooks)}, _real_settings_template())
        assert merged["hooks"] == hooks

    def test_template_without_hooks_removes_nothing(self) -> None:
        value = [{"hooks": [_hook(self.RETIRED)]}]
        merged = merge({"hooks": {"SubagentStop": copy.deepcopy(value)}}, _real_mcp_template())
        assert merged["hooks"]["SubagentStop"] == value

    @pytest.mark.parametrize("entry", [
        {"matcher": "B", "hooks": []},
        {"matcher": "B", "hooks": [_hook(["x"])]},
        {"matcher": "B", "hooks": [_hook({"a": "b"})]},
    ], ids=["empty hooks", "list command", "dict command"])
    def test_template_event_keeps_entries_that_hold_no_shipped_command(self, entry: dict) -> None:
        """In a template event: an empty matcher stays; a non-string command does not raise."""
        merged = merge({"hooks": {"Stop": [copy.deepcopy(entry)]}}, _real_settings_template())
        assert entry in merged["hooks"]["Stop"]


GRAPHIFY_COMMAND = ".agents/venv_skillopt/bin/python"
GRAPH_PATH = "graphify-out/graph.json"
# The three `graphify` args the framework created (Sprint 064 D5).
GRAPHIFY_CREATED_ARGS = {
    "isolated": ["-I", "-m", "graphify.serve", GRAPH_PATH],
    "not isolated": ["-m", "graphify.serve", GRAPH_PATH],
    "appended -I": ["-m", "graphify.serve", GRAPH_PATH, "-I"],
}
# Loaders of templates that do not define `graphify`.
TEMPLATES_WITHOUT_GRAPHIFY = {
    "shipped": _real_mcp_template,
    "other server": lambda: {"mcpServers": {"other": {"command": "x"}}},
}
NOT_ISOLATED = "`-I` is not its first argument, so it may not be isolated"


def _created_graphify(shape: str, **changes: object) -> dict:
    """Return a framework-created `graphify` entry, with the given keys replaced.

    Args:
        shape: A key of GRAPHIFY_CREATED_ARGS.
        changes: Keys to set on the entry.

    Returns:
        A new host entry.
    """
    return {
        "command": GRAPHIFY_COMMAND,
        "args": list(GRAPHIFY_CREATED_ARGS[shape]),
        "description": "Graphify Knowledge Graph MCP Server",
        **changes,
    }


def _merge_graphify(entry: object, template: str = "shipped") -> dict:
    """Merge a template without `graphify` into a host that holds that entry.

    Args:
        entry: The host `graphify` value.
        template: A key of TEMPLATES_WITHOUT_GRAPHIFY.

    Returns:
        The merged `mcpServers` mapping.
    """
    dest = {"mcpServers": {"graphify": copy.deepcopy(entry)}}
    return merge(dest, TEMPLATES_WITHOUT_GRAPHIFY[template]())["mcpServers"]


class TestRetiredGraphifyServer:
    """`graphify` leaves hosts that did not change it (Sprint 064 C-01, H-MCP-1)."""

    @pytest.mark.parametrize("template", sorted(TEMPLATES_WITHOUT_GRAPHIFY))
    @pytest.mark.parametrize("shape", sorted(GRAPHIFY_CREATED_ARGS))
    def test_created_shape_is_removed(self, shape: str, template: str) -> None:
        assert "graphify" not in _merge_graphify(_created_graphify(shape), template)

    @pytest.mark.parametrize("shape", sorted(GRAPHIFY_CREATED_ARGS))
    def test_description_is_ignored(self, shape: str) -> None:
        missing = _created_graphify(shape)
        del missing["description"]
        assert "graphify" not in _merge_graphify(missing)
        assert "graphify" not in _merge_graphify(_created_graphify(shape, description="mine"))

    @pytest.mark.parametrize("changes", [
        {"env": {}},
        {"env": {"K": "v"}},
        {"cwd": "."},
        {"type": "stdio"},
        {"command": "python3"},
        {"args": ["-I", "-m", "graphify.serve", "other/graph.json"]},
        {"args": [*GRAPHIFY_CREATED_ARGS["isolated"], "--x"]},
        {"args": ["-I", *GRAPHIFY_CREATED_ARGS["appended -I"]]},
        {"args": ["-m", "-I", "graphify.serve", GRAPH_PATH]},
    ])
    def test_changed_entry_is_kept_and_reported(
        self, changes: dict, capsys: pytest.CaptureFixture[str]
    ) -> None:
        entry = _created_graphify("isolated", **changes)
        assert _merge_graphify(entry)["graphify"] == entry
        assert "kept MCP server 'graphify'" in capsys.readouterr().err

    def test_removal_notice_says_how_to_go_on(self, capsys: pytest.CaptureFixture[str]) -> None:
        _merge_graphify(_created_graphify("isolated"))
        notice = capsys.readouterr().err
        for text in (
            "removed retired MCP server 'graphify'",
            "generated with `.agents/scripts/graph_update.py`",
            "queried with `.agents/scripts/graph_query.py`",
            "register it under another name with `-I` as the first argument",
        ):
            assert text in notice

    def test_other_removal_notice_has_no_graph_advice(
        self, capsys: pytest.CaptureFixture[str]
    ) -> None:
        merge({"mcpServers": {"github": copy.deepcopy(SHIPPED_GITHUB)}}, {"mcpServers": {}})
        notice = capsys.readouterr().err
        assert "removed retired MCP server 'github'" in notice
        assert "graph_query" not in notice

    @pytest.mark.parametrize("entry", [
        _created_graphify("not isolated", env={}),
        _created_graphify("appended -I", env={}),
        {"command": "python3", "args": ["-mgraphify.serve", "g.json"]},
        {"command": "bash", "args": ["-c", "python3 -m graphify.serve g.json"]},
        {"command": "python3", "args": [5, "-I", "graphify.serve"]},
        {"command": "python3", "args": ["-Im", "graphify.serve", GRAPH_PATH]},
        {"command": "python3", "args": ["-E", "-I", "-m", "graphify.serve", GRAPH_PATH]},
        {"command": "uv", "args": ["run", "python", "-I", "-m", "graphify.serve", GRAPH_PATH]},
    ], ids=["no -I", "-I last", "joined -m", "shell string", "non-string first",
            "combined -Im", "-I second", "uv run wrapper"])
    def test_entry_without_leading_i_is_flagged(
        self, entry: dict, capsys: pytest.CaptureFixture[str]
    ) -> None:
        """The notice says what was checked and asserts nothing about isolation."""
        assert _merge_graphify(entry)["graphify"] == entry
        notice = capsys.readouterr().err
        assert NOT_ISOLATED in notice
        assert "it is not isolated" not in notice

    @pytest.mark.parametrize("entry", [
        _created_graphify("isolated", env={}),
        {"command": "node", "args": ["server.js"]},
        None,
        "graphify.serve",
        5,
        [],
        {},
        {"args": None},
        {"args": 5},
        {"args": "-m graphify.serve"},
        {"args": {"graphify.serve": 1}},
        {"args": []},
        {"args": [5, None, {}, ["graphify.serve"]]},
    ])
    def test_kept_entry_without_the_warning(
        self, entry: object, capsys: pytest.CaptureFixture[str]
    ) -> None:
        """Isolated, unrelated and malformed entries stay, unflagged, without raising."""
        assert _merge_graphify(entry)["graphify"] == entry
        notice = capsys.readouterr().err
        assert "kept MCP server 'graphify'" in notice
        assert NOT_ISOLATED not in notice

    def test_warning_is_only_for_the_graphify_name(
        self, capsys: pytest.CaptureFixture[str]
    ) -> None:
        entry = {"command": "python3", "args": ["-m", "graphify.serve"]}
        merge({"mcpServers": {"github": entry}}, {"mcpServers": {}})
        notice = capsys.readouterr().err
        assert "kept MCP server 'github'" in notice
        assert NOT_ISOLATED not in notice
