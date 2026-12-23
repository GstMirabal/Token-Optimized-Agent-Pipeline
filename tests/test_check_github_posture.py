"""Pin every exit path of `scripts/check_github_posture.py` (G-06).

Fixtures are built in `tmp_path` from the shape measured in G-01 (ruleset
`get` response; private Free `403` literal error). No network is used.

invoked_by: pytest tests/.
"""

from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import check_github_posture as mod

MAIN = {
    "name": "main",
    "target": "branch",
    "enforcement": "active",
    "bypass_actors": [],
    "conditions": {"ref_name": {"include": ["~DEFAULT_BRANCH"], "exclude": []}},
    "rules": [
        {"type": "deletion"},
        {"type": "pull_request", "parameters": {"required_approving_review_count": 0}},
        {"type": "required_status_checks", "parameters": {"strict_required_status_checks_policy": True}},
        {"type": "non_fast_forward"},
    ],
}
TAG = {
    "name": "version-tags",
    "target": "tag",
    "enforcement": "active",
    "bypass_actors": [],
    "conditions": {"ref_name": {"include": ["refs/tags/v*"], "exclude": []}},
    "rules": [{"type": "deletion"}],
}
DEPLOY_KEY = {"actor_id": None, "actor_type": "DeployKey", "bypass_mode": "always"}
APP = {"actor_id": 12345, "actor_type": "Integration", "bypass_mode": "always"}
CREATE = {
    "name": "version-tags-create",
    "target": "tag",
    "enforcement": "active",
    "bypass_actors": [DEPLOY_KEY],
    "conditions": {"ref_name": {"include": ["refs/tags/v*"], "exclude": []}},
    "rules": [{"type": "creation"}],
}
PLAN_ERROR = "403 Upgrade to GitHub Pro or make this repository public to enable this feature."


def _write(tmp_path: Path, name: str, content: str) -> str:
    """Write a fixture file and return its path."""
    path = tmp_path / name
    path.write_text(content, encoding="utf-8")
    return str(path)


def _json(tmp_path: Path, data: object) -> list[str]:
    """Build the argv for a saved JSON response."""
    return ["--rulesets-json", _write(tmp_path, "rulesets.json", json.dumps(data))]


def test_complete_valid_json_exits_0(tmp_path: Path) -> None:
    """A main ruleset and a tag ruleset with empty bypass_actors pass."""
    assert mod.main(_json(tmp_path, [MAIN, TAG])) == 0


def test_json_without_main_rule_exits_2(tmp_path: Path) -> None:
    """A response with only the tag ruleset fails."""
    assert mod.main(_json(tmp_path, [TAG])) == 2


def test_json_main_missing_one_rule_exits_2(tmp_path: Path) -> None:
    """A main ruleset without non_fast_forward fails."""
    main = copy.deepcopy(MAIN)
    main["rules"] = [r for r in main["rules"] if r["type"] != "non_fast_forward"]
    assert mod.main(_json(tmp_path, [main, TAG])) == 2


def test_json_without_tag_rule_exits_2(tmp_path: Path) -> None:
    """A response with only the main ruleset fails."""
    assert mod.main(_json(tmp_path, [MAIN])) == 2


def test_non_empty_bypass_actors_exits_2(tmp_path: Path) -> None:
    """A bypass actor on the main ruleset fails."""
    main = copy.deepcopy(MAIN)
    main["bypass_actors"] = [{"actor_id": 5, "actor_type": "RepositoryRole", "bypass_mode": "always"}]
    assert mod.main(_json(tmp_path, [main, TAG])) == 2


def test_null_bypass_actors_exits_2(tmp_path: Path) -> None:
    """An unreadable (null) bypass_actors list fails closed."""
    main = copy.deepcopy(MAIN)
    main["bypass_actors"] = None
    assert mod.main(_json(tmp_path, [main, TAG])) == 2


def test_unparseable_json_exits_2(tmp_path: Path) -> None:
    """Text that is not JSON fails."""
    assert mod.main(["--rulesets-json", _write(tmp_path, "bad.json", "{not json")]) == 2


def test_neither_input_exits_2() -> None:
    """No input fails."""
    assert mod.main([]) == 2


def test_both_inputs_exit_2(tmp_path: Path) -> None:
    """Both inputs together fail."""
    argv = _json(tmp_path, [MAIN, TAG]) + ["--rulesets-error", _write(tmp_path, "e.txt", PLAN_ERROR)]
    assert mod.main(argv) == 2


def test_plan_403_without_adr_exits_2(tmp_path: Path, capsys) -> None:
    """The plan 403 without an ADR fails and names the GitHub plan."""
    assert mod.main(["--rulesets-error", _write(tmp_path, "e.txt", PLAN_ERROR)]) == 2
    assert "GitHub plan" in capsys.readouterr().err


def test_plan_403_with_valid_adr_exits_0(tmp_path: Path, capsys) -> None:
    """The plan 403 with an ADR containing rulesets passes with a warning."""
    adr = _write(tmp_path, "adr.md", "We accept no rulesets on this private repository.")
    argv = ["--rulesets-error", _write(tmp_path, "e.txt", PLAN_ERROR), "--accepted-risk-adr", adr]
    assert mod.main(argv) == 0
    assert "WARNING" in capsys.readouterr().out


def test_plan_403_with_missing_adr_exits_2(tmp_path: Path) -> None:
    """The plan 403 with an ADR path that does not exist fails."""
    argv = ["--rulesets-error", _write(tmp_path, "e.txt", PLAN_ERROR), "--accepted-risk-adr", str(tmp_path / "no.md")]
    assert mod.main(argv) == 2


def test_plan_403_with_adr_without_rulesets_exits_2(tmp_path: Path) -> None:
    """The plan 403 with an ADR lacking the token fails."""
    adr = _write(tmp_path, "adr.md", "Unrelated decision.")
    argv = ["--rulesets-error", _write(tmp_path, "e.txt", PLAN_ERROR), "--accepted-risk-adr", adr]
    assert mod.main(argv) == 2


def test_404_error_exits_2(tmp_path: Path) -> None:
    """A 404 is not the plan limit and fails even with a valid ADR."""
    adr = _write(tmp_path, "adr.md", "rulesets accepted")
    argv = ["--rulesets-error", _write(tmp_path, "e.txt", "404 Not Found"), "--accepted-risk-adr", adr]
    assert mod.main(argv) == 2


def test_401_error_exits_2(tmp_path: Path) -> None:
    """A 401 is not the plan limit and fails."""
    assert mod.main(["--rulesets-error", _write(tmp_path, "e.txt", "401 Bad credentials")]) == 2


def test_creation_ruleset_with_named_actor_exits_0(tmp_path: Path) -> None:
    """The tag creation ruleset with exactly its named actor passes."""
    argv = _json(tmp_path, [MAIN, TAG, CREATE]) + ["--creation-bypass-actor", "DeployKey"]
    assert mod.main(argv) == 0


KEY = "DeployKey"
INTEGRATION = "Integration:12345"
NO_CREATION = "no active tag creation ruleset"
NO_OTHER_TAG = "no active tag ruleset with a rule besides creation"


def _run(tmp_path: Path, rulesets: list[dict], *actors: str) -> int:
    """Run the check over rulesets with one option per named actor."""
    argv = _json(tmp_path, rulesets)
    for actor in actors:
        argv += ["--creation-bypass-actor", actor]
    return mod.main(argv)


def _changed(ruleset: dict, **fields: object) -> dict:
    """Return a copy of a ruleset with some keys replaced."""
    return copy.deepcopy(ruleset) | fields


@pytest.mark.parametrize(
    ("actors", "named"),
    [
        ([APP], [INTEGRATION]),
        ([DEPLOY_KEY | {"actor_id": 77}], [KEY]),
        ([APP, DEPLOY_KEY], [INTEGRATION, KEY]),
        ([DEPLOY_KEY, APP], [INTEGRATION, KEY]),
        ([APP, DEPLOY_KEY], [KEY, INTEGRATION]),
        ([DEPLOY_KEY], [KEY, KEY]),
    ],
)
def test_exactly_the_named_actors_exit_0(tmp_path: Path, actors: list, named: list) -> None:
    """Both actor types pass, alone or together, in any order."""
    assert _run(tmp_path, [MAIN, TAG, _changed(CREATE, bypass_actors=actors)], *named) == 0


@pytest.mark.parametrize(
    ("actors", "named"),
    [
        ([DEPLOY_KEY, APP], [KEY]),
        ([DEPLOY_KEY], [KEY, INTEGRATION]),
        ([APP | {"actor_id": 999}], [INTEGRATION]),
        ([APP | {"actor_type": "Team"}], [INTEGRATION]),
        ([APP], [KEY]),
        ([DEPLOY_KEY | {"bypass_mode": "pull_request"}], [KEY]),
        ([{"actor_id": None, "actor_type": "DeployKey"}], [KEY]),
        ([APP | {"bypass_mode": "exempt"}], [INTEGRATION]),
        ([{"actor_id": 12345, "actor_type": "Integration"}], [INTEGRATION]),
        ([], [KEY]),
        (None, [KEY]),
        (["DeployKey"], [KEY]),
        ([{}], [KEY]),
        (DEPLOY_KEY, [KEY]),
        ([DEPLOY_KEY, DEPLOY_KEY], [KEY]),
        ([DEPLOY_KEY, DEPLOY_KEY], [KEY, INTEGRATION]),
        ([APP | {"actor_id": True}], ["Integration:1"]),
        ([APP | {"actor_id": "12345"}], [INTEGRATION]),
        ([APP | {"actor_id": 12345.0}], [INTEGRATION]),
    ],
)
def test_other_actor_lists_exit_2(tmp_path: Path, capsys, actors: object, named: list) -> None:
    """A creation ruleset with any other list fails and names found and expected."""
    assert _run(tmp_path, [MAIN, TAG, _changed(CREATE, bypass_actors=actors)], *named) == 2
    err = capsys.readouterr().err
    assert f"ruleset version-tags-create has bypass_actors {actors!r}" in err
    assert f"expected exactly {', '.join(sorted(set(named)))}" in err


def test_absent_bypass_actors_with_option_exits_2(tmp_path: Path, capsys) -> None:
    """A creation ruleset without the key fails."""
    create = {k: v for k, v in CREATE.items() if k != "bypass_actors"}
    assert _run(tmp_path, [MAIN, TAG, create], KEY) == 2
    assert "version-tags-create has bypass_actors None, expected exactly DeployKey" in capsys.readouterr().err


@pytest.mark.parametrize(
    "value",
    [
        "deploykey",
        "DeployKey:1",
        "Integration",
        "Integration:",
        "Integration:0",
        "Integration:012",
        "Integration:-1",
        "Integration:+1",
        "Integration:1.0",
        "Integration: 1",
        "Integration:1\n",
        "Integration:\u0661",
        "RepositoryRole:5",
        "",
    ],
)
def test_malformed_option_value_exits_2(tmp_path: Path, capsys, value: str) -> None:
    """A value outside the two forms is a usage error."""
    assert _run(tmp_path, [MAIN, TAG, CREATE], value) == 2
    assert "expected DeployKey or Integration:<actor_id>" in capsys.readouterr().err


def test_option_with_rulesets_error_exits_2(tmp_path: Path, capsys) -> None:
    """The option is refused with --rulesets-error even when an ADR accepts the risk."""
    adr = _write(tmp_path, "adr.md", "rulesets accepted")
    argv = ["--rulesets-error", _write(tmp_path, "e.txt", PLAN_ERROR), "--accepted-risk-adr", adr]
    assert mod.main(argv + ["--creation-bypass-actor", KEY]) == 2
    assert "--creation-bypass-actor needs --rulesets-json" in capsys.readouterr().err


@pytest.mark.parametrize(
    "rules",
    [
        [{"type": "creation"}, {"type": "deletion"}],
        [{"type": "creation"}, "creation"],
        [{"type": "creation"}, {}],
        [],
        None,
    ],
)
def test_tag_ruleset_not_only_creation_keeps_empty_requirement(tmp_path: Path, capsys, rules: object) -> None:
    """A tag ruleset with another or a malformed rule admits no actor."""
    assert _run(tmp_path, [MAIN, TAG, CREATE, _changed(CREATE, name="mixed", rules=rules)], KEY) == 2
    err = capsys.readouterr().err
    assert "ruleset mixed has bypass_actors" in err
    assert "expected []" in err
    assert "version-tags-create has" not in err


def test_branch_creation_ruleset_with_actor_exits_2(tmp_path: Path, capsys) -> None:
    """A branch ruleset whose only rule is creation admits no actor."""
    branch = _changed(CREATE, name="branches", target="branch")
    assert _run(tmp_path, [MAIN, TAG, CREATE, branch], KEY) == 2
    err = capsys.readouterr().err
    assert "ruleset branches has bypass_actors" in err
    assert "expected []" in err


def test_actor_on_main_with_option_exits_2(tmp_path: Path, capsys) -> None:
    """Naming an actor does not admit it on main."""
    assert _run(tmp_path, [_changed(MAIN, bypass_actors=[DEPLOY_KEY]), TAG, CREATE], KEY) == 2
    err = capsys.readouterr().err
    assert "ruleset main has bypass_actors" in err
    assert "expected []" in err


def test_option_without_creation_ruleset_exits_2(tmp_path: Path, capsys) -> None:
    """A named actor with no creation ruleset is reported."""
    assert _run(tmp_path, [MAIN, TAG], KEY) == 2
    err = capsys.readouterr().err
    assert f"{NO_CREATION} for the named bypass actors DeployKey" in err
    assert NO_OTHER_TAG not in err


def test_option_with_disabled_creation_ruleset_exits_2(tmp_path: Path, capsys) -> None:
    """A disabled creation ruleset does not satisfy the option."""
    assert _run(tmp_path, [MAIN, TAG, _changed(CREATE, enforcement="disabled")], KEY) == 2
    assert NO_CREATION in capsys.readouterr().err


def test_creation_ruleset_alone_with_option_exits_2(tmp_path: Path, capsys) -> None:
    """The creation ruleset does not stand in for the other tag protection."""
    assert _run(tmp_path, [MAIN, CREATE], KEY) == 2
    err = capsys.readouterr().err
    assert NO_OTHER_TAG in err
    assert NO_CREATION not in err
    assert "bypass_actors" not in err


def test_without_option_creation_actor_is_rejected(tmp_path: Path, capsys) -> None:
    """Without the option the message is the previous one."""
    assert _run(tmp_path, [MAIN, TAG, CREATE]) == 2
    expected = f"check_github_posture: ruleset version-tags-create has bypass_actors {[DEPLOY_KEY]!r}, expected []\n"
    assert capsys.readouterr().err == expected


def test_without_option_creation_ruleset_is_a_tag_rule(tmp_path: Path) -> None:
    """Without the option an actor-free creation ruleset still meets the tag check."""
    assert _run(tmp_path, [MAIN, _changed(CREATE, bypass_actors=[])]) == 0
