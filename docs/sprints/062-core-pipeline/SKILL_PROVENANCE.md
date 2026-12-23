# Skill Provenance (Sprint 062)

Purpose: provenance record of unit S-11 of `IMPLEMENTATION_PLAN.md`, the input of D5, of unit S-12 and of abort criterion 3. Date of the S-11 run: 2026-12-22, on 17 skills. `skills/graphify`, the 18th, was measured on 2026-12-23 by unit S-29. Every decision is a **proposal** until the human confirms it; the `graphify` decision was confirmed on 2026-12-23.

**Result of abort criterion 3:** the reading found no code or instruction that downloads, hides or runs a payload in the 17 skills of the S-11 run. S-29 found no compromise indicator in `skills/graphify` (2026-12-23); its install commands are recorded under Reading findings.

## Method

The steps below describe the S-11 run; the last table of this section states what S-29 did for `skills/graphify`.

Each candidate author repository was cloned bare with `--filter=blob:none` outside this repository. No checkout was made and no skill content was executed or imported.

| Step | Command or instrument |
| :--- | :--- |
| Local tree and blob ids | `git ls-tree HEAD skills/`, `git ls-tree -r HEAD skills/<name>` |
| Whole-tree match | Compare the local tree id with the tree of every path in every commit reachable from any ref of the clone (`git log --all -m --raw -t`, `git cat-file --batch-check`) |
| No whole-tree match | Compare blob ids file by file, pick the commit that shares most files, read each difference with `git diff --no-index` |
| Framework-added files | `git log -- <path>` in this repository |
| Import state | `git ls-tree a202fa2c skills/`, `git rev-parse ab06fe10:skills/skill-creator` |
| Automated scan of 166 tracked files | Script outside the repository: invisible and control characters (Unicode `Cf`, `Co`, `Cc`, tag block), lines over 600 characters, binary files, symlinks, download and execution patterns, URL hosts |
| Full reading | Every tracked text file, with blank lines stripped. The two compiled `AGENTS.md` files of the `vercel-*` skills: only the lines absent from the other files of the same skill. `skills/frontend-design/LICENSE.txt`: `git diff --no-index --stat` shows that the `skill-creator` licence, which was read, adds 25 lines to it and removes none |

| `skills/graphify` step (S-29, 2026-12-23) | Measured |
| :--- | :--- |
| Author repository | `safishamsi/graphify`; the installed package `graphifyy` 0.9.121 names `Graphify-Labs/graphify`; both URLs served the same `HEAD` `2229fd5871a460d383406b889fe3ba1f7108a418` |
| Match | No whole-tree match: upstream keeps the file as `graphify/skill.md` among package code, so it is compared by blob id |
| Reading | The whole file (1114 lines): lines 1-39, frontmatter and usage, and line 40 to the end, in two readings |
| Search | No invisible character (`U+200B`-`U+200F`, `U+202A`-`U+202E`, `U+2060`-`U+2064`, `U+FEFF`, `U+E0000`-`U+E007F`) and no HTML comment; three lines over 600 characters, prose or JSON schema |

"Newest" in the Results table means the newest commit of the clone that holds the matching tree. For the nine matches, that commit is an ancestor of the clone's `HEAD`. In the batch imported by `a202fa2c`, the trees of the unmarked skills are the same today as at import.

## Results

| Type | Directory | Author repository | Matching commit or `no match` | Upstream path | Differences | Reading result | Licence | Decision (proposed) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| skill | `skills/accessibility` | `addyosmani/web-quality-skills` | `0b377cef290343ed3f652f66caa19927223d5451` (2026-05-02) | `skills/accessibility` | none | no indicator; 3 files, 864 lines | MIT, `LICENSE` | keep |
| skill | `skills/seo` | `addyosmani/web-quality-skills` | `cbeffa07002247a57aa96bcefd56603173cb854c` (2026-05-06) | `skills/seo` | none | no indicator; 1 file, 513 lines | MIT, `LICENSE` | keep |
| skill | `skills/frontend-design` | `anthropics/skills` | `5d25128289ff72bc9c7839ac3d245f4d57515447` (2026-06-10) | `skills/frontend-design` | none | no indicator; 2 files, 219 lines | Apache-2.0, `skills/frontend-design/LICENSE.txt` | keep |
| skill | `skills/skill-creator` | `anthropics/skills` | `no match` | `skills/skill-creator` | 7 files differ, 1 local-only file | no indicator; 19 files, 5688 lines; see Reading findings | Apache-2.0, `skills/skill-creator/LICENSE.txt` | human decides; proposal: keep |
| skill | `skills/nodejs-backend-patterns` | `wshobson/agents` | `4bb47e9eeb4e8564642eb23384ec8f7bf1855417` (2026-05-21) | `plugins/javascript-typescript/skills/nodejs-backend-patterns` | none | no indicator; 2 files, 1069 lines | MIT, `LICENSE` | keep |
| skill | `skills/typescript-advanced-types` | `wshobson/agents` | `4bb47e9eeb4e8564642eb23384ec8f7bf1855417` (2026-05-21) | `plugins/javascript-typescript/skills/typescript-advanced-types` | none | no indicator; 1 file, 717 lines | MIT, `LICENSE` | keep |
| skill | `skills/nodejs-best-practices` | `vudovn/ag-kit` | `no match` | `.agent/skills/nodejs-best-practices` | `SKILL.md` frontmatter and one added section | no indicator; 1 file, 338 lines | MIT, `LICENSE` of `vudovn/ag-kit` | delete |
| skill | `skills/tailwind-css-patterns` | `giuseppe-trisciuoglio/developer-kit` | `fe73fb33a09ee6562eeec7415a3f9a3bcf795177` (2026-09-10) | `plugins/developer-kit-typescript/skills/tailwind-css-patterns` | none | no indicator; 9 files, 1835 lines | MIT, `LICENSE` | keep |
| skill | `skills/vercel-composition-patterns` | `vercel-labs/agent-skills` | `5a37a6329fbad3666c3207392a6a7c0110e92efb` (2026-11-20) | `skills/composition-patterns` | none | no indicator; 14 files, 2029 lines | no licence file found; `README.md` and the `SKILL.md` frontmatter state MIT | keep |
| skill | `skills/vercel-react-best-practices` | `vercel-labs/agent-skills` | `73140fc5b3a214ad3222bcf557b397b3c02d11c1` (2026-04-02) | `skills/react-best-practices` | none | no indicator; 75 files, 7972 lines | no licence file found; `README.md` and the `SKILL.md` frontmatter state MIT | keep |
| skill | `skills/vite` | `antfu/skills` | `e98e476e315f068f72d53bd3afb34fdd4d5851c3` (2026-09-25) | `skills/vite` | none | no indicator; 8 files, 1108 lines | MIT, `LICENSE.md` | keep |
| skill | `skills/django-expert-3rd` | `vintasoftware/django-ai-plugins` | `no match` (all 13 upstream files identical at `4f5e94b4d8490b1fe0a44ee7cc5c3669d9b187e7`, 2026-03-27) | `plugins/django-expert` | 2 local-only framework files | no indicator; 14 files and 1 symlink, 6029 lines | no licence file found; `README.md` and both `plugin.json` files state MIT | human decides; proposal: keep |
| skill | `skills/django-patterns-3rd` | `affaan-m/ECC` | `no match` (`SKILL.md` identical at `ae47883fc655b7239a6b7b6d54e45fb439f0ab72`, 2026-09-24) | `skills/django-patterns` | 2 local-only framework files | no indicator; 3 files, 745 lines | MIT, `LICENSE` | human decides; proposal: keep |
| skill | `skills/django-security-3rd` | `affaan-m/ECC` | `no match` (`SKILL.md` identical at `ae47883fc655b7239a6b7b6d54e45fb439f0ab72`, 2026-09-24) | `skills/django-security` | 2 local-only framework files | no indicator; 3 files, 604 lines | MIT, `LICENSE` | human decides; proposal: keep |
| skill | `skills/django-tdd-3rd` | `affaan-m/ECC` | `no match` (`SKILL.md` identical at `ae47883fc655b7239a6b7b6d54e45fb439f0ab72`, 2026-09-24) | `skills/django-tdd` | 2 local-only framework files | no indicator; 3 files, 740 lines | MIT, `LICENSE` | human decides; proposal: keep |
| skill | `skills/django-verification-3rd` | `affaan-m/ECC` | `no match` (`SKILL.md` identical at `d6c7f8fb0afd6d0175c90540f5f9ec7286927e60`, 2026-03-30) | `skills/django-verification` | 2 local-only framework files | no indicator; 3 files, 480 lines | MIT, `LICENSE` | human decides; proposal: keep |
| skill | `skills/skills-samples-3rd` | none found | `no match` (not searched: no candidate repository) | none | not comparable | no indicator; 4 files, 75 lines | no licence file and no licence statement | human decides; proposal: delete |
| skill | `skills/graphify` | `safishamsi/graphify` | `no match` (`SKILL.md` identical at `461e346f3ad07d439f7250dfebec6d8c6ffd4f50`, 2026-05-23) | `graphify/skill.md` | no tree to compare: the upstream file is not in a skill directory; the file is identical | no indicator; 1 file, 1114 lines; see Reading findings | MIT, `LICENSE` | keep, under its own name (confirmed by the human, 2026-12-23) |

## Local tree ids

| Directory under `skills/` | Tree id at `HEAD` |
| :--- | :--- |
| `accessibility` | `610035b217cff3f6e63b4d9edfe1e113ecebf5f6` |
| `seo` | `4e2636fafef2fbd4ffa6eb8474ad0f0b5f3ff4ac` |
| `frontend-design` | `928950704df8a8b885c03de5da626331e6f29cf8` |
| `skill-creator` | `5b32243eded7d43e7b9ff9204cdd9d2baea0b871` |
| `nodejs-backend-patterns` | `079c9e24dc821881da383213c07fdbb51f04728c` |
| `typescript-advanced-types` | `a2fe3beb2f08b66b467981df7e09a2ccc5c9c7d2` |
| `nodejs-best-practices` | `6c6abac0d2d853c520b9a5e4d5f796339b367d01` |
| `tailwind-css-patterns` | `577fb9d8370f939395ce3b6783d44b828fba91dd` |
| `vercel-composition-patterns` | `bf90d0a4b83ea054653350f9c67f6de235d3a368` |
| `vercel-react-best-practices` | `a203aee7243640ceb56ce2c6c4ab286573df5e69` |
| `vite` | `3c0dc60ce4ffc34fca02aaa7eb21130ae48c8dff` |
| `django-expert-3rd` | `6207dbe99f013e545338758ac2e136f1cd479300` |
| `django-patterns-3rd` | `6c49af7fa5548c1706e9fdf8be07ebc60da090b3` |
| `django-security-3rd` | `b773b5a5f6ec6b8cc88563a7866e711e4aa20f5d` |
| `django-tdd-3rd` | `03e3db7a9c0185feb2ea0b83f967f9b711f3a7ae` |
| `django-verification-3rd` | `f4f0cdc6522246a2ae53ebdc0b66335d3982a3da` |
| `skills-samples-3rd` | `ea3a7dc2ece56dee871a152e20b7eaac599d3ab7` |
| `graphify` | `96ed20752f74dd1f9f189a3050dd142cb625ac0e` |

## Skills without a match

### `nodejs-best-practices` (decision by the literal rule of D5: delete)

| Fact | Measured |
| :--- | :--- |
| Search of `vudovn/ag-kit` | 499 commits, paths `.agent/skills` and `.agents/skills`: no tree and no `SKILL.md` blob equals the local one |
| Closest author version | Commit `63938f3f0cac02f9bde0ebcd0f46f73bcf2e531d` (2026-01-20). The local file adds 7 lines and removes 2 |
| Difference | The `description` value is quoted; `allowed-tools: Read, Write, Edit, Glob, Grep` is replaced by `risk: unknown`, `source: community`, `date_added: "2026-02-27"`; a `## When to Use` section is added |
| Local edits after import | none: `git log` shows only the addition |
| Information only | The aggregator `sickn33/agentic-awesome-skills` holds the exact local tree at `skills/nodejs-best-practices`: oldest `fc3c7ae8a2c4fc2b768ae50906d8c89f3d52f64b` (2026-03-20), newest `c808808f9f028a57990dd0af25e2b50419df63aa` (2026-04-13). Its root holds `LICENSE` and `LICENSE-CONTENT`. An aggregator is not the author's repository, so this match does not meet D5 |

For the human: the local content is the aggregator's copy of the author's text. The differences from the author are metadata and one two-line section, and the reading found no indicator. An intake of the author's version under `ADR-0039` can replace it.

### `skill-creator` (proposal: keep)

The newest upstream tree with most files in common is `98a510d1cfef9f82c3b1eec200229ca68725e613`, newest commit `2c7ec5e78b8e5d43ea02e90bb8826f6b9f147b0c` (2026-04-16): 11 files identical, 7 differ, 0 upstream-only, 1 local-only. The tree at the local import `ab06fe10` (2026-03-29) equals `98a510d1cfef9f82c3b1eec200229ca68725e613` exactly. All differences are later local edits.

| File | Difference |
| :--- | :--- |
| `README.md` | local-only, added by the framework (`76b7ca53`, moved by `afaaca17`) |
| `SKILL.md` | 2 lines added: a note that `scripts/quick_validate.py` imports PyYAML, with its pin |
| `eval-viewer/generate_review.py` | `f` prefix removed from 3 strings |
| `scripts/aggregate_benchmark.py` | docstrings reflowed, `timezone.utc` to `UTC`, `f` prefix removed |
| `scripts/package_skill.py` | docstrings reflowed |
| `scripts/quick_validate.py` | docstring reflowed, unused `import os` removed, whitespace and final newline |
| `scripts/run_eval.py` | two `if`/`elif` branches merged into one `or` condition |
| `scripts/run_loop.py` | `f` prefix removed |

The reading found no new behaviour in these differences. Proposal: keep, and either record the skill as a modified copy under `ADR-0039` or restore the seven upstream files.

**A record in this repository does not match the measurement.** `config/quality_audit_exclusions.json` states that its files were compared with upstream commit `3d59511518591fa82e6cfcf0438d68dd5dad3e76`. For `scripts/improve_description.py` it records `identical`: the local blob is `06bcec76122446986e3610c20a39c466de36f495` and the blob at that commit is `a270777b9a18bbe23162ae4c0dcfd399a67b44a1`. The local blob equals the one of `2c7ec5e78b8e5d43ea02e90bb8826f6b9f147b0c`. For `scripts/run_loop.py` it records one `f`-prefix difference, and upstream changed 4 further lines of that file between the two commits. This unit did not edit that file.

Consumers: `config/quality_audit_exclusions.json`, `rules/code_craft.md`, `config/invocation_exceptions.json`, `skills/manifest_skills.json`, `NOTICE.md`, `README.md`, `skills/README.md`. `rg` found no name hit for it in `agents/`, `workflows/`, `scripts/` or `docs/guides/`.

### `django-expert-3rd` (proposal: keep)

The 13 upstream files are identical at `4f5e94b4d8490b1fe0a44ee7cc5c3669d9b187e7`, path `plugins/django-expert` (tree `a0542a71db6dd1eedc7e17da2288793bcf08bc6a`). The 2 local-only entries are `SKILL.md`, a symlink to `skills/SKILL.md` (added by `76b7ca53`, type changed by `0323e473`), and an empty `scripts/__init__.py`.

Consumers: `rules/django_backend_standard.md`, `rules/skills_and_integrations.md` (naming example), `config/invocation_exceptions.json`, `skills/manifest_skills.json`, `tests/test_mass_standardizer.py`, `NOTICE.md`, `skills/README.md`.

### `django-patterns-3rd`, `django-security-3rd`, `django-tdd-3rd`, `django-verification-3rd` (proposal: keep)

In each, the only upstream file, `SKILL.md`, is identical. The 2 local-only files, `README.md` and `scripts/__init__.py`, are the framework's Three-File Standard additions (`76b7ca53`). Upstream tree ids at the matched commits:

| Directory | Upstream tree id |
| :--- | :--- |
| `django-patterns-3rd` | `d48dfdc4c50a5097b19d17476fcd3920d862e53b` |
| `django-security-3rd` | `21fa76d8d889c9f9986e64164cfa33a2091c78e4` |
| `django-tdd-3rd` | `ce591b3b0446aac2a0cd74b21ae9d4899cf4bbe8` |
| `django-verification-3rd` | `4258e7bf4b2da37706ebafb9bd583a6d12c8a5da` |

Consumers: `config/invocation_exceptions.json`, `skills/manifest_skills.json`, `NOTICE.md`; `skills/README.md` names `django-tdd-3rd` as an example.

### `skills-samples-3rd` (proposal: delete)

| Evidence | Measured |
| :--- | :--- |
| First commit | `aefdd0e0d0ffe0c073e1fdd1a8acab6e46aa197a` (2026-03-29), by the repository owner, subject `feat(skills): integrate Skills-samples as a master reference`, adds `skills/skills-samples/README.md` and `skills-lock.json` |
| `README.md` | Presents a "Skills Samples" repository for "Universal-Agents" and links a `commiter` skill and a `skill-creator` skill. `git log --all -- skills/commiter` prints no commit in this repository |
| `SKILL.md` | The scaffold text of `skills/mass-standardizer/scripts/mass_standardizer.py` with an empty procedure list; it cites "Rule 1 & Rule 71" |
| `skills-lock.json` | Names `anthropics/skills` as the source of `skill-creator`. Its `computedHash` was not verified: the hash algorithm is not stated |

Authorship is **not established** by this record. The content can be the owner's own; the evidence does not decide it. The proposal rests on what the files hold: no procedure and no tool.

Consumers: `config/invocation_exceptions.json`, `skills/manifest_skills.json`. A deletion also changes the skill count in `README.md`.

### `graphify` (keep, confirmed by the human on 2026-12-23)

| Fact | Measured |
| :--- | :--- |
| Local content | One tracked file, `SKILL.md`, blob `c3e39b3f454ef201263e91d345ade92f322cbcb1`; added by `1d3e22dd` (2026-05-24), no later local edit |
| Upstream content | `graphify/skill.md` holds the same blob from `a234c5238e7ff4b9a389e7ae4ade82574d3cea6f` (2026-05-18) up to `461e346f3ad07d439f7250dfebec6d8c6ffd4f50` (2026-05-23), an ancestor of the clone's `HEAD`; `71b4e57b67e2fa0482e49bf775ff0e0a9b3759c1` replaced it |
| Licence | At `a234c523`: MIT, `LICENSE`, "Copyright (c) 2026 Safi Shamsi". The newer installed package declares Apache-2.0 |
| Name | No `-3rd` suffix: the skill keeps its own name |

Consumers: `commands/graphify.md`, `rules/graphify.md`, `config/rule_triggers.json`, `scripts/install.py` (comment), `tests/test_installer.sh`, `skills/manifest_skills.json`.

## Reading findings

No compromise indicator. The items below are recorded for the human.

| Where | Observation |
| :--- | :--- |
| `skill-creator/eval-viewer/generate_review.py` | Sends `SIGTERM` to any process that `lsof` finds on port 3117, serves on `127.0.0.1` and opens a browser |
| `skill-creator/scripts/run_eval.py`, `improve_description.py` | Run `claude -p` as a subprocess and remove the `CLAUDECODE` variable to allow nesting; `run_eval.py` writes temporary files under `.claude/commands/` and deletes them |
| `skill-creator/eval-viewer/viewer.html` | Loads SheetJS from `cdn.sheetjs.com` with a `sha384` integrity value, and Google Fonts; inserts spreadsheet-derived HTML and benchmark metadata through `innerHTML` without escaping (upstream code; a weakness, not an indicator) |
| `skill-creator/README.md` | Framework-added file that names `scripts/create_skill.py`, which does not exist, and claims features that the skill does not hold |
| `accessibility`, `seo` | Refer to sibling skills of the upstream repository that are not present here |
| `vercel-react-best-practices` | One upstream example passes a session cookie value to a log function |
| `django-security-3rd` | An example reads a `.env` file through `environ` |
| `graphify/SKILL.md` | Step 1 installs an unpinned `graphifyy` with `uv tool install --upgrade` or `pip install`, falling back to `--break-system-packages` |
| `graphify/SKILL.md` | The skill can clone GitHub repositories, fetch URLs, install a git post-commit hook and write a section into `CLAUDE.md` |
| `graphify/SKILL.md` | One line asks for sponsorship of the author |

Install and execution commands written as documentation, none run:

| Skill | Commands |
| :--- | :--- |
| `accessibility` | `npx lighthouse`, `npm install @axe-core/cli -g` |
| `tailwind-css-patterns` | `npx tailwindcss`, `npm install -D cssnano`, `npm create vite@latest`, `npm install tailwindcss @tailwindcss/vite` |
| `vercel-react-best-practices` | `npx svgo`, `pnpm install`, `pnpm build` |
| `vite` | `pnpm add -D rolldown-vite`, `pnpm add -D vite@8` |
| `django-expert-3rd` | `pip install` of the Django, test and deployment packages that the references name; a deploy script example with `git pull` |
| `django-verification-3rd`, `django-security-3rd` | `pip install`, `npm audit fix`, `npm run build` |
| `graphify` | `uv tool install --upgrade graphifyy`, `pip install graphifyy` (with the `--break-system-packages` fallback), `pip install` of the `gemini` and `video` extras, `graphify clone`, `graphify hook install` |

In the 17 skills of the S-11 run, URL hosts: local addresses, the `example.com` family, and the documentation of each topic (MDN, W3C, Deque, WebAIM, schema.org, react.dev, nextjs.org, vercel.com, vite.dev, tailwindcss.com and the sites of the named libraries). The other hosts are `cdn.sheetjs.com`, `fonts.googleapis.com`, `fonts.gstatic.com`, `img.shields.io` and placeholders. No invisible character and no binary file was found. The one symlink is `django-expert-3rd/SKILL.md`. Lines over 600 characters exist in `skill-creator` and in `tailwind-css-patterns/references/reference.md`; they are prose.

## Limits of this record

| Limit | Meaning |
| :--- | :--- |
| A reading is not a guarantee | No statement here certifies that any skill content is benign or correct |
| A match proves identity, not trust | It shows that the local files equal files of the named repository at the named commit, not that the repository or its author is trustworthy |
| Candidate repositories | They came from hints (notices, metadata, the map of `midudev/autoskills`). A match confirms one holder of the content; it does not prove that no other repository published it first |
| Not read by line | Blank lines; the lines of the two compiled `AGENTS.md` files that repeat lines of other files; untracked `__pycache__` and `.DS_Store` files |
| Not measured | Whether the linked URLs still serve the described content; the `computedHash` in `skills-lock.json`; a licence grant beyond the files and statements named in the table |
| `skills/graphify` | It was not part of the automated scan of S-11; its URL hosts are not listed in this record |
