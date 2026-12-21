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
