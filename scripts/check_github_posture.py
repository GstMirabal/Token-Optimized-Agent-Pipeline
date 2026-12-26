"""Check the GitHub ruleset posture of a repository from a saved response.

Read-only and file-only: it makes no network call, uses no token and never runs
`gh`. The unauthenticated API shows the `main` rules but returns `null` for
`bypass_actors` (D6), so the input is the JSON the human or the agent saved from
the GitHub MCP tool `repository_ruleset_read` (method `get`, toolset
`governance`), one ruleset object or a list of them.

Checks over the saved rulesets (the `main` and tag checks count only rulesets
whose `enforcement` is `active`; a disabled ruleset is ignored by them):
  - a branch ruleset targeting `main` (or the default branch) with the rules
    `pull_request`, `required_status_checks`, `non_fast_forward` and `deletion`;
  - a tag ruleset with at least one rule;
  - `bypass_actors` present and empty in every ruleset (`null` or absent means
    the list was not readable and fails closed).

`--creation-bypass-actor` (repeatable; `DeployKey` or `Integration:<actor_id>`)
names the actors admitted on a creation ruleset: a tag ruleset whose every rule
is `creation`. With it:
  - each creation ruleset must list exactly the named actors, each with
    `bypass_mode` `always`; `DeployKey` matches any deploy key of the repository;
  - every other ruleset still needs an empty `bypass_actors`;
  - at least one active creation ruleset must exist;
  - the tag ruleset check above must be met by a ruleset that is not one.
`delete_branch_on_merge` is not checked: no tool exposes it (human web step).

`--rulesets-error` takes the literal error saved from the same tool. A `403`
with `Upgrade to GitHub Pro` is the GitHub plan limit (private repository on a
Free account): exit `2` naming the plan, unless `--accepted-risk-adr <path>`
names an existing file containing `rulesets`, which exits `0` with a warning.
Any other error exits `2` with its cause.

invoked_by: workflows/repository_hardening_workflow.md

Usage:
    python3 scripts/check_github_posture.py --rulesets-json <file> [--creation-bypass-actor <actor>]...
    python3 scripts/check_github_posture.py --rulesets-error <file> [--accepted-risk-adr <path>]

Exit codes:
    0 - posture complete, or the plan limit is covered by an accepted-risk ADR
    2 - any missing rule, `bypass_actors` other than admitted above, missing
        creation ruleset for a named actor, bad usage or input, or fault
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

REQUIRED_MAIN_RULES = ("pull_request", "required_status_checks", "non_fast_forward", "deletion")
MAIN_REFS = ("~DEFAULT_BRANCH", "refs/heads/main", "main")
PLAN_MARKERS = ("403", "Upgrade to GitHub Pro")
ADR_TOKEN = "rulesets"


def _read(path: str) -> str:
    """Read a text file.

    Args:
        path: File path.

    Returns:
        The file content.
    """
    return Path(path).read_text(encoding="utf-8")


def _rulesets(data: object) -> list[dict]:
    """Normalize the parsed JSON into a list of ruleset objects.

    Args:
        data: One ruleset object or a list of them.

    Returns:
        The list of ruleset dicts.

    Raises:
        ValueError: If the shape is neither an object nor a list of objects.
    """
    items = data if isinstance(data, list) else [data]
    if not items or not all(isinstance(item, dict) for item in items):
        raise ValueError("JSON is not a ruleset object or a non-empty list of ruleset objects")
    return items


def _rule_types(ruleset: dict) -> set[str]:
    """Return the rule types of a ruleset.

    Args:
        ruleset: One ruleset object.

    Returns:
        The set of `type` values found in `rules`.
    """
    rules = ruleset.get("rules")
    if not isinstance(rules, list):
        return set()
    return {rule.get("type") for rule in rules if isinstance(rule, dict)}


def _targets_main(ruleset: dict) -> bool:
    """Tell whether a branch ruleset includes `main` or the default branch.

    Args:
        ruleset: One ruleset object.

    Returns:
        True when `conditions.ref_name.include` names the main branch.
    """
    conditions = ruleset.get("conditions")
    ref_name = conditions.get("ref_name") if isinstance(conditions, dict) else None
    include = ref_name.get("include") if isinstance(ref_name, dict) else None
    return isinstance(include, list) and any(ref in MAIN_REFS for ref in include)


def _actor_spec(value: str) -> str:
    """Validate one `--creation-bypass-actor` value.

    Args:
        value: Option value as typed.

    Returns:
        The same value.

    Raises:
        argparse.ArgumentTypeError: If it is neither `DeployKey` nor
            `Integration:<positive integer without leading zero>`.
    """
    if not re.fullmatch(r"DeployKey|Integration:[1-9][0-9]*", value):
        raise argparse.ArgumentTypeError(f"expected DeployKey or Integration:<actor_id>, got {value!r}")
    return value


def _actor_key(actor: object) -> str | None:
    """Express one `bypass_actors` entry in the form the option uses.

    Args:
        actor: One entry of `bypass_actors`.

    Returns:
        The option form, or None for an entry that no option value can admit.
    """
    if not isinstance(actor, dict) or actor.get("bypass_mode") != "always":
        return None
    # `DeployKey` admits any deploy key of the repository, whatever `actor_id` holds.
    if actor.get("actor_type") == "DeployKey":
        return "DeployKey"
    actor_id = actor.get("actor_id")
    if actor.get("actor_type") == "Integration" and type(actor_id) is int:
        return f"Integration:{actor_id}"
    return None


def _is_creation(ruleset: dict) -> bool:
    """Tell whether a ruleset is a tag ruleset that only restricts creation.

    Args:
        ruleset: One ruleset object.

    Returns:
        True when `target` is `tag` and every item of a non-empty `rules` list
        is an object of type `creation`.
    """
    rules = ruleset.get("rules")
    if ruleset.get("target") != "tag" or not isinstance(rules, list) or not rules:
        return False
    return all(isinstance(rule, dict) and rule.get("type") == "creation" for rule in rules)


def _bypass_problem(ruleset: dict, named: set[str]) -> str | None:
    """Check the `bypass_actors` of one ruleset.

    Args:
        ruleset: One ruleset object.
        named: Actors admitted on a creation ruleset; empty when none was given.

    Returns:
        A problem string, or None when the list is the admitted one.
    """
    actors = ruleset.get("bypass_actors")
    found = f"ruleset {ruleset.get('name', '?')} has bypass_actors {actors!r}"
    if not named or not _is_creation(ruleset):
        return None if actors == [] else f"{found}, expected []"
    # The length test rejects duplicate entries, which the set would merge.
    if isinstance(actors, list) and len(actors) == len(named) and {_actor_key(a) for a in actors} == named:
        return None
    return f"{found}, expected exactly {', '.join(sorted(named))}, each with bypass_mode always"


def _tag_problems(rulesets: list[dict], named: set[str]) -> list[str]:
    """List the missing tag rulesets.

    Args:
        rulesets: Active ruleset objects.
        named: Actors admitted on a creation ruleset; empty when none was given.

    Returns:
        Problem strings; empty when the required tag rulesets are active.
    """
    tags = [r for r in rulesets if r.get("target") == "tag" and _rule_types(r)]
    if not named:
        return [] if tags else ["no active tag ruleset with a rule"]
    problems = []
    if not any(_is_creation(r) for r in tags):
        actors = ", ".join(sorted(named))
        problems.append(f"no active tag creation ruleset for the named bypass actors {actors}")
    if all(_is_creation(r) for r in tags):
        problems.append("no active tag ruleset with a rule besides creation")
    return problems


def _main_problems(rulesets: list[dict]) -> list[str]:
    """List the missing `main` rules.

    Args:
        rulesets: Active ruleset objects.

    Returns:
        Problem strings; empty when `main` has every required rule.
    """
    found: set[str] = set()
    for ruleset in rulesets:
        if ruleset.get("target") == "branch" and _targets_main(ruleset):
            found |= _rule_types(ruleset)
    missing = [rule for rule in REQUIRED_MAIN_RULES if rule not in found]
    if not any(r.get("target") == "branch" and _targets_main(r) for r in rulesets):
        return ["no active branch ruleset targets main"]
    return [f"main ruleset lacks rule {rule}" for rule in missing]


def _problems(rulesets: list[dict], named: set[str]) -> list[str]:
    """Evaluate every posture check over the saved rulesets.

    Args:
        rulesets: Ruleset objects as read.
        named: Actors admitted on a creation ruleset; empty when none was given.

    Returns:
        Problem strings; empty when the posture is complete.
    """
    problems = [problem for r in rulesets if (problem := _bypass_problem(r, named))]
    active = [r for r in rulesets if r.get("enforcement") == "active"]
    return problems + _main_problems(active) + _tag_problems(active, named)


def _check_json(path: str, named: set[str]) -> int:
    """Validate a saved `repository_ruleset_read` response.

    Args:
        path: Saved JSON file.
        named: Actors admitted on a creation ruleset; empty when none was given.

    Returns:
        Exit code 0 or 2.
    """
    try:
        rulesets = _rulesets(json.loads(_read(path)))
    except (ValueError, OSError) as exc:
        print(f"check_github_posture: unreadable --rulesets-json: {exc}", file=sys.stderr)
        return 2
    problems = _problems(rulesets, named)
    for problem in problems:
        print(f"check_github_posture: {problem}", file=sys.stderr)
    return 2 if problems else 0


def _adr_accepts(adr: str | None) -> bool:
    """Tell whether the accepted-risk ADR exists and contains `rulesets`.

    Args:
        adr: Path to the ADR, or None.

    Returns:
        True when the file exists and contains the token.
    """
    if adr is None or not Path(adr).is_file():
        return False
    return ADR_TOKEN in _read(adr)


def _check_error(path: str, adr: str | None) -> int:
    """Classify a saved literal error from `repository_ruleset_read`.

    Args:
        path: Saved error file.
        adr: Optional accepted-risk ADR path.

    Returns:
        Exit code 0 or 2.
    """
    try:
        text = _read(path)
    except OSError as exc:
        print(f"check_github_posture: unreadable --rulesets-error: {exc}", file=sys.stderr)
        return 2
    if not all(marker in text for marker in PLAN_MARKERS):
        first = text.strip().splitlines()[0] if text.strip() else "(empty)"
        print(f"check_github_posture: error is not the plan 403, cause unresolved: {first}", file=sys.stderr)
        return 2
    if _adr_accepts(adr):
        print(f"check_github_posture: WARNING rulesets unavailable (GitHub plan); risk accepted in {adr}")
        return 0
    print(
        "check_github_posture: rulesets unavailable, cause: GitHub plan (private repository on Free; "
        "use GitHub Pro, a public repository, or --accepted-risk-adr naming an ADR containing rulesets)",
        file=sys.stderr,
    )
    return 2


def main(argv: list[str] | None = None) -> int:
    """Run the check.

    Args:
        argv: Optional argument list.

    Returns:
        Process exit code.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--rulesets-json")
    parser.add_argument("--rulesets-error")
    parser.add_argument("--accepted-risk-adr")
    parser.add_argument(
        "--creation-bypass-actor",
        action="append",
        type=_actor_spec,
        help="DeployKey or Integration:<actor_id>; repeatable; an actor the tag creation ruleset must list",
    )
    try:
        args = parser.parse_args(argv)
        if (args.rulesets_json is None) == (args.rulesets_error is None):
            print("check_github_posture: pass exactly one of --rulesets-json or --rulesets-error", file=sys.stderr)
            return 2
        named = set(args.creation_bypass_actor or [])
        if args.rulesets_json is not None:
            return _check_json(args.rulesets_json, named)
        if named:
            print("check_github_posture: --creation-bypass-actor needs --rulesets-json", file=sys.stderr)
            return 2
        return _check_error(args.rulesets_error, args.accepted_risk_adr)
    except SystemExit as exc:
        return 2 if exc.code else 0
    except Exception as exc:  # noqa: BLE001 - fault boundary: any failure is exit 2, never a traceback
        print(f"check_github_posture: fault: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
