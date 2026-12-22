# 📜 ADR-0039: External skill intake (no directory search, pinned origin, recorded integrity)
**Status**: `Accepted`
**Date**: 2026-12-22
**Sprint**: 062
**Owner**: `principal_agent`
**Writer**: `doc_orchestrator`
**Amends**: `ADR-0028` section 2.4 (the `skills.sh` egress) and the row "3. D8" of `ADR-0024` section 2.2 (only its `skills.sh` entry of the project `allowedDomains`). Both stay `Accepted`; every part of them not named here is unchanged (section 2.4).
**Triggers**: 2, 3 (`rules/documentation_standard.md §3.1`): the `allowedDomains` list in `claude/settings.hooks.json`, the assignment template and the exit codes of the checks are part of the contract that hosts install from the nucleus (trigger 2); which third-party instructions and code enter the framework, and which network destinations it allows, are security boundaries (trigger 3). Trigger 3 alone requires the full MADR format of sections 4 and 5.

---

## 1. Context

Abbreviations: plan = `docs/sprints/062-core-pipeline/IMPLEMENTATION_PLAN.md`; D3 to D6 and D14 = its design rows with those ids; unit ids of the form `S-NN` = rows of its `## Work` section.

| Item | Fact | Source |
| :--- | :--- | :--- |
| Campaign on the directory the framework names | JFrog published the LeaderboardCoup campaign on 2026-12-21: about 9,100 skills on `skills.sh` attributed to it, with names copied from known skills, and one skill with confirmed malware rated `Safe` by the three scanners of the directory | plan Context 1, which cites `https://research.jfrog.com/post/leaderboardcoup-skills-sh-campaign-windows-infostealer/` |
| Another directory | A Cloud Security Alliance note of 2026-06-24 records 1,184 malicious skills on ClawHub that distribute a credential stealer for macOS | plan Context 1 |
| Scanner evidence | The same note cites natural-language attacks with 0 % detection | plan D4 |
| Search state | `skills.sh` answers `308` to `www.skills.sh`, which the sandbox refuses with `403` (measured 2026-12-22 with `curl -sS -I`) | plan Context 1 |
| Current ladder | Four rungs: manifest check, `skills/autoskills-3rd`, `skills.sh`, creation | `rules/skills_and_integrations.md` section 1 |
| Unrecorded origin | Ten directories of `skills/` are external and lack the `-3rd` suffix that section 3 of the same rule requires | plan Context 2 |
| Indicators search | The indicators published by JFrog were not found in the framework and user skill directories (2026-12-22). This excludes that campaign; it does not certify origin | plan Context 2 |
| `skills/autoskills-3rd` | A searcher over the same external arsenal, with no `node_modules` installed and 0 uses | plan D6; `docs/audits/CAPABILITY_EVALUATION_REPORT-060.md` |

## 2. Decision

### 2.1 External search is withdrawn (D3)

| Rule | Text |
| :--- | :--- |
| No directory search | The framework stops sending an agent to search a public skill directory. `skills.sh` leaves the sandbox template, the skills rule, the `skill_architect` profile, the assignment template and the forge ladder check. The skills rule may still name it to prohibit it |
| Ladder | Two rungs for each candidate: (1) local manifest, `skills/manifest_skills.json`; (2) own creation |
| Unchanged | The candidate criterion, the recorded verdict per candidate and the A/B threshold of `ADR-0028` sections 2.1 and 2.2 |
| Forge ladder check | From sprint 62, a creation requires the recorded miss of rung 1, not a `skills.sh` miss. Earlier sprints keep their criterion (plan unit S-07) |
| Hosts | `skills.sh` is also removed from the `sandbox.network.allowedDomains` a host already holds, because the settings merge only adds (D14) |

### 2.2 Intake rule for an external skill (D4)

An external skill enters only when every requirement holds.

| Requirement | Text |
| :--- | :--- |
| Origin | The official repository of its author |
| Pin | A fixed commit, and the hash of the skill tree recorded in `config/external_skills.json` |
| Reading | Its whole content is read |
| Authorization | A human authorizes it. For the skills already present, the human confirms the table of S-11 before S-12 starts |
| Not evidence | Popularity, install counts and scanner seals |

**Limit of the check**: `scripts/check_external_skills.py` verifies registration and integrity only. An exit `0` does **not** mean that the content of a skill is benign. No check of this framework proves that.

### 2.3 Skills already present (D5, D6)

| Set | Decision |
| :--- | :--- |
| The ten external skills without the suffix | Each is compared with the official repository of its author. A tree that matches a commit is kept, renamed with `-3rd` and recorded; a tree that matches none is deleted (human, 2026-12-22) |
| The six `-3rd` skills that remain after `autoskills-3rd` is removed | Measured by the same comparison. A mismatch goes to the human before any deletion, because `rules/` and `config/` cite some of them |
| `skill-creator` (external according to `NOTICE.md`, no suffix) | Same treatment as the `-3rd` set; it keeps its name, which `config/quality_audit_exclusions.json` and `config/invocation_exceptions.json` cite |
| `skills/autoskills-3rd` | Deleted |

### 2.4 Amendments

| ADR | Item | Change |
| :--- | :--- | :--- |
| `ADR-0028` | Section 2.4, `skills.sh` egress | The decision to list `skills.sh` in `claude/settings.hooks.json` is reversed. The external rung that the entry served (units O-04 and O-11 of that ADR's section 3) is withdrawn with it |
| `ADR-0024` | Section 2.2, row "3. D8" | The `skills.sh` entry of the project `allowedDomains`, added through `ADR-0028`, is withdrawn. The other entries and the statement that the egress control is at user or managed scope are unchanged |

## 3. Consequences

Each row names the plan unit that applies it. This ADR states no unit as done; a criterion holds only after its unit lands.

| Consequence | Unit | How it is checked |
| :--- | :--- | :--- |
| The host template no longer allows `skills.sh` | S-02 | `rg -n "skills\.sh" claude/settings.hooks.json` gives no output, exit `1` |
| Installing removes the entry from hosts | S-03 | `venv_skillopt/bin/python -m pytest -q tests/test_merge_json.py` exits `0` |
| The skills rule carries the two-rung ladder and the intake rule of section 2.2 | S-04 | Text of the rule; `python3 scripts/verify_references.py` exits `0` |
| The `skill_architect` profile searches only locally | S-05 | `rg -n "skills\.sh" agents/skill_architect.md` gives no output; `python3 scripts/check_model_tiers.py` exits `0` |
| The assignment template drops `skills.sh` and `autoskills-3rd` | S-06 | `rg -n "skills\.sh" docs/standards/templates/SKILL_ASSIGNMENT_TEMPLATE.md` gives no output; `python3 scripts/check_template_gates.py` exits `0` |
| The forge ladder check accepts a creation on a rung 1 miss | S-07 | Tests in `tests/test_check_forge_ladder.py` |
| `skills/autoskills-3rd` is removed with its manifest and invocation exception entries | S-08 | `test -d skills/autoskills-3rd` exits `1` |
| The skills README example and the `sprint-architect` origin line stop referring to the removed searcher and directory | S-09, S-10 | Text of each file |
| Every external skill gets a provenance row: repository, matching commit or `no match`, differences, result of reading the content, `keep` or `delete`. Downloaded files are treated as data and are not executed | S-11 | `rg -c "^\| skill " docs/sprints/062-core-pipeline/SKILL_PROVENANCE.md` gives one row per external skill |
| Each of the ten unsuffixed skills is renamed to `-3rd` or deleted, with its `NOTICE.md` row and manifest entry | S-12 to S-21 | Result per the row of S-11 |
| Every kept skill is recorded with directory, repository, commit and tree hash, and every other directory of `skills/` is listed as own | S-22 | `config/external_skills.json` |
| A directory of `skills/` that is neither recorded as external nor listed as own, a `-3rd` directory without a record, a record without a directory or a different hash fails the build | S-23 | `python3 scripts/check_external_skills.py` exits `0` on a consistent tree and `2` otherwise; called from `make verify`; `tests/test_check_external_skills.py` |
| The open rows of the provenance register are closed with the results of the comparison | S-24 | `docs/audits/THIRD_PARTY_PROVENANCE_REGISTER.md` |
| Installing on a host removes broken skill links and names the retired copies for the human to delete; it deletes no copy | S-25 | Tests in `tests/test_install.py` |

Negative consequences and limits:

| Consequence | Detail |
| :--- | :--- |
| No discovery of third-party skills | A need that the local manifest does not cover is met by creation, unless a human brings an author's repository through section 2.2 |
| Capability can be lost | A skill whose tree matches no commit of its author is deleted, or goes to the human if it is in the `-3rd` set or is `skill-creator`; its use in hosts is not measured |
| Integrity is not safety | Section 2.2: a recorded, matching skill can still carry harmful instructions. The reading of S-11 is a record, not a guarantee |
| The own list is a declaration | The check fails on a directory in neither list, so an undeclared skill is detected; an external skill that someone lists as own is not |
| Scope outside the framework | Skills installed in a host outside `.agents` and the human's personal settings and skill directories are not changed |
| Compromise found | If the reading of S-11 finds code or instructions that download, hide or run a payload, the sprint stops, the skill is deleted and the human receives the list of published versions that contain it (plan Abort criterion 3) |

## 4. Deciders

| Role | Who | Part |
| :--- | :--- | :--- |
| Human | The repository owner | Keep-or-delete rule of D5 (2026-12-22); approval of the plan that holds D3 to D6 (2026-12-22) |
| `principal_agent` | Owner | Plan design |
| `doc_orchestrator` | Writer | This document |

## 5. Considered Options

| Option | Pros | Cons |
| :--- | :--- | :--- |
| **Withdraw directory search; intake only from the author's official repository, pinned, read and authorized (chosen)** | No route from an agent to a public directory; a later change to a recorded skill is detected | No automated discovery; a full reading per intake; content safety is still not proven |
| Allow `www.skills.sh` | The external rung works again | Opens the sandbox to a directory with active malware |
| Change to another directory | Keeps discovery | Same risk; ClawHub has recorded malicious skills |
| Trust a scanner | No full reading | JFrog documents malware rated `Safe`, and the Cloud Security Alliance note cites attacks with 0 % detection |
| Delete the ten unsuffixed skills without comparing | No measurement work | Their use in hosts is not measured |
| Mark them `-3rd` without verifying | No deletion | Does not resolve provenance |
| Keep `skills/autoskills-3rd` | Keeps a local searcher | Leaves a second route to what section 2.1 closes |

---
*Immutable once Accepted — a changed decision gets a new ADR that supersedes this one, never an in-place edit (`rules/documentation_standard.md §3`). File lives at `docs/decisions/ADR-0039-external-skill-intake.md`.*
