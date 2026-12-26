---
description: "Repository Hardening Protocol (Keyword: harden)"
version: 1.1.0
invoked_by: human:/agents:harden
---

# 🔒 Workflow: Repository Hardening

Turn on the platform controls a public repository should have, in an order that
does not lock you out of your own work. Runs **first** in any multi-repository
programme — it reduces risk without touching code — except for Phase 8 (branch
protection), which runs after any history rewrite for a reason given below, and
Phases 9 and 10, which follow it.

**Mode**: This protocol applies in nucleus mode too. It governs the `.agents`
repository itself, not only host projects. Precedent (`RA-16`): `/agents:harden`
shipped in PR #29 and was never run against this repository, so five platform
controls sat disabled for weeks. Run it here exactly as it is run against any
host.

> [!IMPORTANT]
> Order matters twice. Branch protection blocks history rewriting, so it goes
> after any planned rewrite. And a required status check that never runs makes
> every pull request unmergeable — so protection is configured from check names
> **observed on a real run**, never from names typed from memory.

## Execution Flow

One row per phase. **Operation** is the imperative action to take. **Verify** is
the read-back that proves it, lifted from the phase prose below. Phases 2, 3, 6
and 7 have no `gh` verify call in their prose, so the standard read-back for that
setting is given instead. `$R` is `owner/repo` as set at the top of Phase 1.

| Phase | Step id | Operation | Verify |
| :--- | :--- | :--- | :--- |
| **1** | `secret_scanning` | Enable secret scanning, secret-scanning push protection and private vulnerability reporting, then confirm each setting reads back as `enabled` | `gh api "repos/$R" --jq '.security_and_analysis'` |
| **2** | `dependabot` | Enable Dependabot alerts and Dependabot security updates, then confirm the alert stream is live | `gh api "repos/$R" --jq '.security_and_analysis.dependabot_security_updates'` |
| **3** | `code_scanning` | Enable CodeQL code scanning and confirm the analysis state is reported as configured | `gh api "repos/$R/code-scanning/default-setup" --jq '.state'` |
| **4** | `alert_triage` | Triage every open alert into false positive, expired credential or live credential; verify fixes against a clean install, never the manifest file | `python3 -m venv /tmp/verify && /tmp/verify/bin/pip install -q -r requirements.txt; /tmp/verify/bin/pip list --format=freeze \| grep -iE '^(django\|cryptography\|pillow)='` |
| **5** | `community_health` | Create repository-specific `SECURITY.md`, `CONTRIBUTING.md` and issue templates only where the account-level `.github` defaults would be wrong | `gh api graphql -f query='{ repository(owner:"OWNER", name:"REPO") { issueTemplates { name filename } } }'` |
| **6** | `repo_metadata` | Update the repository description, topics and homepage URL | `gh api "repos/$R" --jq '{description, homepage, topics}'` |
| **7** | `history_rewrite` | Rewrite or squash history only after confirming explicit per-operation human authorization, stating what will be lost before each irreversible action | `git log --oneline origin/main..HEAD` |
| **8** | `branch_protection` | Update branch protection on `main` from the status-check names observed on a real check-run listing, requiring exactly those checks with `enforce_admins:true` and a `required_pull_request_reviews` object with `required_approving_review_count:0` | `gh api "repos/$R/commits/main/check-runs" --jq '.check_runs[] \| select(.conclusion=="success") \| .name'` |
| **9** | `rulesets_posture` | Apply the `main` and tag rulesets and `delete_branch_on_merge` in the web, save the `repository_ruleset_read` responses as one JSON list, then run `check_github_posture.py` on that file | `python3 .agents/scripts/check_github_posture.py --rulesets-json $TMPDIR/rulesets.json` (exit `0`; add `--creation-bypass-actor` when a creation-only tag ruleset has bypass actors, Phase 9 step (6)) |
| **10** | `release_environment` | Where a GitHub Actions workflow publishes through an environment: protect the environment `release`, then store the signing key and deploy key in it and name the deploy key as bypass actor of the tag creation ruleset | `gh api "repos/$R/environments/release" --jq '{can_admins_bypass, protection_rules, deployment_branch_policy}'` |

Sandbox behaviour of the `gh` calls above: see the single table `rules/project_topology.md` section 4. A `gh` call fails in the sandbox with `x509: OSStatus -26276`. Under the template sandbox, every `gh` call in this workflow (the verify column and the code blocks below) is run by the human (condition and unsandboxed case: the `gh` row of that table); no `gh` pattern is excluded from the sandbox. Residual risk: the "After a sandboxed agent session" row of that table.

Phase 4 (`alert_triage`) precedes any Phase 7 (`history_rewrite`) decision — an alert must be triaged before the evidence it depends on can be rewritten or squashed away.

## Phase 1 — What is free, and what is not

```bash
R=owner/repo
gh api -X PATCH "repos/$R" -f 'security_and_analysis[secret_scanning][status]=enabled'
gh api -X PATCH "repos/$R" -f 'security_and_analysis[secret_scanning_push_protection][status]=enabled'
gh api -X PUT "repos/$R/private-vulnerability-reporting"
```

**Check `private-vulnerability-reporting` specifically.** A `SECURITY.md` —
including the one GitHub applies from an account-level `.github` repository —
typically instructs readers to use the Security tab's *Report a vulnerability*.
That button does not exist until this is enabled, so the policy documents a
channel that is switched off, and a researcher either cannot report or reports
publicly.

Not free on every plan: `secret_scanning_non_provider_patterns` and
`secret_scanning_validity_checks` belong to GitHub Secret Protection. On a free
account **the API accepts the PATCH, returns 200, and leaves the value
`disabled`** — no error. Verify by reading the value back:

```bash
gh api "repos/$R" --jq '.security_and_analysis'
```

Provider-format tokens (AWS, Stripe, GitHub) are still scanned. Generic secrets
— a Fernet key, a hex pepper, a signing key — are not. Where that gap matters,
a local pre-commit hook is the compensating control, and it is free.

## Phase 4 — Triage before deciding anything about history

Classify each alert: **false positive**, **expired credential**, **live
credential**. This replaces a manual scan; the tooling is already there and was
merely switched off.

Two things worth knowing:

- **A live credential is rotated, not erased.** Rewriting history does not
  remove it — GitHub retains unreachable commits addressable by SHA. Rotation
  is the fix; rewriting is cosmetic.
- **Dependabot alerts lag.** After raising a version floor, alerts against the
  old manifest stay open until the next scan. Verify against a **clean
  install**, not against the manifest file:

```bash
python3 -m venv /tmp/verify && /tmp/verify/bin/pip install -q -r requirements.txt
/tmp/verify/bin/pip list --format=freeze | grep -iE '^(django|cryptography|pillow)='
```

A floor of `>=12.3.0` in a file proves what the file says. What resolves proves
what you ship.

## Phase 5 — One place, not nine

An account-level repository named `.github` supplies `CONTRIBUTING.md`,
`CODE_OF_CONDUCT.md`, `SECURITY.md`, `ISSUE_TEMPLATE/` and
`PULL_REQUEST_TEMPLATE.md` to every repository that lacks its own.

Write a repository-specific file only where a generic one would be wrong. For a
project holding credentials, `SECURITY.md` should state the boundary between
what the project owns and what its host owns, the limitations that are known
and deliberate, and what to do if a key is exposed — none of which an
account-wide file can say.

**Verification note**: `repos/$R/community/profile` reports `issue_template` as
`null` when templates live in an `ISSUE_TEMPLATE/` **directory**, which is the
current form. That field is a false alarm. Check the real thing:

```bash
gh api graphql -f query='{ repository(owner:"OWNER", name:"REPO")
  { issueTemplates { name filename } } }'
```

## Phase 8 — Branch protection, from observed check names

Collect the names from a run that actually happened:

```bash
gh api "repos/$R/commits/main/check-runs" \
  --jq '.check_runs[] | select(.conclusion=="success") | .name'
```

Then require exactly those:

```bash
gh api -X PUT "repos/$R/branches/main/protection" --input - <<'JSON'
{
  "required_status_checks": {"strict": true, "checks": [{"context": "ci / Lint and tests"}]},
  "enforce_admins": true,
  "required_pull_request_reviews": {"required_approving_review_count": 0},
  "restrictions": null,
  "allow_force_pushes": false,
  "allow_deletions": false,
  "required_linear_history": false,
  "required_conversation_resolution": false
}
JSON
```

The `context` value `ci / Lint and tests` is an example, not a nucleus value. The nucleus requires the three names `audit`, `Analyze (python)` and `CodeQL` (observed 2026-11-24).

Measured state of `main` protection (ADR-0019 D7; `HARNESS_MEASUREMENT.md` rows A10-4 and B11-6):

- **`enforce_admins: true`** (B11-6, `KI-059-24`). The required checks apply to the repository owner as well as to other accounts.
- **`required_pull_request_reviews`: an object with `required_approving_review_count: 0`** (A10-4). A pull request is required and no approval is required, because the repository has one maintainer.
- **`required_linear_history: false` and `required_conversation_resolution: false`** (A10-4). Neither is required.
- **Force pushes and deletions: not allowed** (A10-4).

What the protection enforces: no force-push, no branch deletion, a pull request for every change, and checks that must pass.

Measured state of the GitHub App installation (ADR-0025 D4; human, 2026-11-24), each fact as the human measured it through `docs/guides/GITHUB_BROKER_SETUP_GUIDE.md`:

- **App registration** (guide 3.1; observed in the GitHub settings by the human). The App is created under the owner account. Repository permissions: Contents read/write, Pull requests read/write, Metadata read-only. Every other Repository permission (Administration included) and every Organization and Account permission is at No access. The webhook is inactive. The App is installable only on the owner account and is installed on the nucleus repository only.
- **App private key** (guide 3.2). Path `~/.config/agents-broker/keys/app_private_key.pem`, mode `600`; `openssl rsa ... -noout` exit `0`.
- **Tag-signing key** (guide 3.3). Path `~/.config/agents-broker/keys/tag_signing`, mode `600`; its fingerprint equals the `config/allowed_signers` line `SHA256:pBu73cdpPSZX9l3ZiSyJsurn2cbGA3XCJelkvLrVSEk` (a public fingerprint, not a secret).
- **Broker configuration** (guide 3.4). `~/.config/agents-broker/config.json` mode `600`; the shape check of guide 3.4.3 exit `0`; `required_checks` = `audit`, `Analyze (python)`, `CodeQL`, the three status checks that the `main` protection requires, as the human read them in the repository settings on 2026-11-24.
- **Not measured.** The broker is not yet installed or registered (guide 3.5-3.6) and is not measured (unit A-10, `docs/sprints/060-core-pipeline/BROKER_MEASUREMENT.md`). No claim about the broker beyond rows M1-M4 of that file is made here (`RA-19`).

The App permissions in the first bullet are the state of 2026-11-24; the reads of 2026-12-22 in `docs/sprints/062-core-pipeline/RELEASE_MEASUREMENT.md` list Dependabot alerts read, and code, pull requests and workflows read and write.

Consequence for `KI-059-24`, as decided and not as measured: with ADR-0025 the agent merges without human review only through the broker's `merge_pr`, which refuses unless the head is `ai-sprint/*` or `hotfix/*`, the base is `main`, and every `required_checks` name is `success` (ADR-0025 D4). This replaces the `ADR-0019` D7 reliance on "no agent holding a token with Pull requests write" (D6, superseded by ADR-0025 section 2.2). The App holds no Administration permission, so it cannot change the `main` protection; the `gh api -X PUT` step of this phase stays a human step.

**Workflow changes (ADR-0040, D11).** `merge_pr` also refuses a pull request whose `.github/workflows` tree differs from the one on `main`, or when it cannot read either one; the human merges that pull request on the web with a merge commit. Declared limit: this refusal is in the repository code and works only once the human reinstalls the broker after `v4.45.0` verifies; until then it is procedure (ADR-0040, sections 2.5 and 2.6). No GitHub permission enforces it, because the App holds `Workflows`.

**Tag protection (ADR-0037).** Steps (1) to (4) are the human's; the App gains no `Administration`. Step (2) runs before step (3), so no instant exists without the `creation` rule on `refs/tags/v*`. The state these steps expect, with the App as the only bypass actor of `version-tags-create`, is the state before Phase 10, which changes the actors.

Step (1). Read the rulesets, take `<tags-id>` (the id of the existing tag ruleset) from the list, then read that ruleset before any write:

```bash
gh api "repos/$R/rulesets" --jq '.[] | "\(.id) \(.target) \(.enforcement) \(.name)"'
gh api "repos/$R/rulesets/<tags-id>" --jq '{name, enforcement, rules: [.rules[].type], bypass_actors: (.bypass_actors | if . == null then null else map({actor_id, actor_type, bypass_mode}) end)}'
```

`bypass_actors` is not returned without a token that can read it. The alternative to `gh api` for this read, and for the reads of step (4), is the MCP tool `repository_ruleset_read` (toolset `governance`) with method `get` (Phase 9, step (5)); the fields to compare are the same.

Expected: `enforcement` is `active`; `rules` holds `deletion`, `non_fast_forward`, `creation` and `update`; `bypass_actors` is `[]`. A `bypass_actors` of `null` is a token that cannot read the field, not an empty list, and differs from Expected. When it differs, stop, paste the output and run no further step.

`<app-id>` is the `app_id` of `~/.config/agents-broker/config.json` (guide 3.4), read by the human.

Step (2). Create the ruleset `version-tags-create`. The command prints the id of the created ruleset (`<create-id>`):

```bash
gh api -X POST "repos/$R/rulesets" --input - --jq '.id' <<'JSON'
{"name": "version-tags-create", "target": "tag", "enforcement": "active", "conditions": {"ref_name": {"include": ["refs/tags/v*"], "exclude": []}}, "rules": [{"type": "creation"}], "bypass_actors": [{"actor_id": <app-id>, "actor_type": "Integration", "bypass_mode": "always"}]}
JSON
```

When GitHub refuses (2), step (3) does not run: paste the error and stop the deployment.

Step (3). Only after (2), remove `creation` from the existing tag ruleset:

```bash
gh api -X PUT "repos/$R/rulesets/<tags-id>" --input - <<'JSON'
{"rules": [{"type": "deletion"}, {"type": "non_fast_forward"}, {"type": "update"}]}
JSON
```

When GitHub refuses (3), paste the error and stop the deployment. `version-tags-create` from step (2) stays in place and the old ruleset keeps `creation`, so the `creation` rule on `refs/tags/v*` still holds; run no tag push.

Step (4). Read `<tags-id>` and `<create-id>`, each as `<id>`, and compare with the expected state. This is a read of the configuration, not a test that GitHub refuses moving or deleting a tag:

```bash
gh api "repos/$R/rulesets/<id>" --jq '{name, enforcement, rules: [.rules[].type], bypass_actors: (.bypass_actors | if . == null then null else map({actor_id, actor_type, bypass_mode}) end)}'
```

Expected:

- `<tags-id>`: `enforcement` `active`; `rules` `deletion`, `non_fast_forward`, `update`; `bypass_actors` `[]`.
- `version-tags-create`: `enforcement` `active`; `rules` `creation`; `bypass_actors` exactly one actor with `actor_type` `Integration`, `actor_id` equal to `<app-id>` and `bypass_mode` `always`.

When any field of the read differs from Expected (a `bypass_actors` of `null` differs from `[]`), paste the output and stop the deployment; run no tag push.

## Phase 7 — On rewriting history

Weigh it against what the history now contains. A history of noisy early
commits is worth compacting; one whose recent commits explain *why* each
decision was taken is not — squashing destroys exactly the part worth reading.

Both operations are irreversible from an agent's side. **Ask before each one,
every time**, and state plainly what will be lost.

## Phase 9 — Rulesets and `delete_branch_on_merge`, then the posture check

Runs after Phase 8. Applying a ruleset or `delete_branch_on_merge` needs the `Administration` permission, which the GitHub MCP token does not hold, so steps (1) to (3) are human web steps in the repository settings. Command forms: host `python3 .agents/scripts/check_github_posture.py`, nucleus `python3 scripts/check_github_posture.py`.

<!-- map_workflows:skip-table -->

| Step | Actor | Operation | Done when |
| :--- | :--- | :--- | :--- |
| (1) | Human, web | Settings, Rules, Rulesets: create a branch ruleset targeting `main`, enforcement `active`, with the rules `Restrict deletions`, `Require a pull request before merging`, `Require status checks to pass` and `Block force pushes`, and an empty bypass list | The ruleset page lists those four rules and no bypass actor |
| (2) | Human, web | Settings, Rules, Rulesets: create a tag ruleset, enforcement `active`, with at least one rule (the nucleus tag rules are in Phase 8, steps (1) to (4)), and an empty bypass list. A separate tag ruleset whose only rule is `Restrict creations` has its actors named instead (Phase 10, step (9)) | The ruleset page lists the rule and no bypass actor |
| (3) | Human, web | Settings, General, Pull Requests: enable `Automatically delete head branches` (API name `delete_branch_on_merge`) | The checkbox is ticked. No MCP tool of `github-mcp-server` `v2.3.0` reads or writes this setting (measured in `docs/sprints/061-core-pipeline/GITHUB_ACCESS_MEASUREMENT.md`), and `check_github_posture.py` does not check it, so this web read is its only verification |
| (4) | Human, web | In step (1), add the observed check names to `Require status checks to pass` (names observed on a real run, Phase 8). Add `dependency-advisories` only after the Sprint 061 merge into `main`: before that merge `main` is red, and requiring it makes every pull request unmergeable | Each required name appears in the ruleset page and in the check-run listing of Phase 8 |
| (5) | Agent or human | Call the MCP tool `repository_ruleset_read` (toolset `governance`) with method `get` for every ruleset: `main`, the tag ruleset, and `version-tags-create` when it exists. Save all responses, combined as one JSON list, in one file, for example `$TMPDIR/rulesets.json`. In the nucleus, which does not register that MCP server (`ADR-0040`), and in any repository without it, the human runs the block below this table instead | The file parses as JSON and holds one object for each ruleset listed on Settings, Rules, Rulesets. A file with only `main` fails step (6) with exit `2` for the missing tag rule |
| (6) | Agent or human | Run `python3 .agents/scripts/check_github_posture.py --rulesets-json $TMPDIR/rulesets.json` (nucleus: `python3 scripts/check_github_posture.py --rulesets-json $TMPDIR/rulesets.json`). When a creation-only tag ruleset has bypass actors, add `--creation-bypass-actor <actor>` once per actor, where `<actor>` is `DeployKey` or `Integration:<actor_id>`. With the option, each creation-only ruleset must list exactly the named actors, each with `bypass_mode` `always`, and every other ruleset an empty list; without it, any actor exits `2` | Exit `0`. Exit `2` prints the missing rule or the unexpected `bypass_actors`; apply the fix in the web and repeat (5) and (6) |

Step (5) without the MCP server, in the human terminal, with an account that administers the repository (another account does not receive `bypass_actors`, and step (6) then exits `2`):

```bash
{ sep='['; for id in $(gh api --paginate "repos/$R/rulesets?includes_parents=false&per_page=100" --jq '.[].id'); do printf '%s' "$sep"; gh api "repos/$R/rulesets/$id"; sep=','; done; printf ']'; } > "$TMPDIR/rulesets.json"
```

### Private repository on a GitHub Free account

The rulesets API answers `403` with `Upgrade to GitHub Pro or make this repository public to enable this feature.`, so steps (1), (2) and (5) cannot run. Save that literal error in a file, then run:

```bash
python3 .agents/scripts/check_github_posture.py --rulesets-error $TMPDIR/rulesets_error.txt
```

Exit `2`, with the cause named as the GitHub plan. The host chooses one of three exits; none is forced:

<!-- map_workflows:skip-table -->

| Exit | Host action | Done when |
| :--- | :--- | :--- |
| (a) GitHub Pro | Upgrade the account plan, then run steps (1) to (6) | Step (6) exits `0` |
| (b) Public repository | Make the repository public, then run steps (1) to (6) | Step (6) exits `0` |
| (c) Accepted risk | Write a host-owned ADR that declares the missing rulesets as an accepted risk; the file MUST contain the word `rulesets`. Run `python3 .agents/scripts/check_github_posture.py --rulesets-error $TMPDIR/rulesets_error.txt --accepted-risk-adr <path-to-adr>` | Exit `0` with a warning naming the ADR. An ADR path that does not exist, or a file without the word `rulesets`, exits `2` |

Any other error (`404`, `401`) exits `2` with its cause; it is not the plan limit and no exit above covers it.

## Phase 10 — The release environment and its two keys

Runs after Phase 9. Scope: the nucleus, and any repository that publishes from a GitHub Actions workflow through an environment; a repository that does not publish that way skips this phase. It is recommended for a repository that publishes signed releases and is not required of a host.

Why: a version is signed and published only after a recorded human approval. The signing key and the deploy key are secrets of the environment, so they are available only to the job that was approved.

Every step is the human's, in their own terminal or on the web. The agent runs none of them, and never reads, prints or receives a private key. The environment is protected (steps (1) to (3)) before any secret is stored in it. Steps (1) to (11) come before the first launch of the release workflow.

<!-- map_workflows:skip-table -->

| Step | Actor | Operation | Done when |
| :--- | :--- | :--- | :--- |
| (1) | Human, terminal | Create the environment `release` with block (1): a required reviewer, `prevent_self_review` `false`, deployment from `main` only. With one maintainer the same account launches and approves; a team is recommended to set `prevent_self_review` to `true`. In the nucleus the environment exists since 2026-12-22: do not run block (1), verify it with step (3) | The three commands exit `0` |
| (2) | Human, web | Settings, Environments, `release`: turn off the setting that lets administrators bypass the configured protection rules, then save the protection rules. Decided for the nucleus and recommended to adopters (`KI-062-26`), because otherwise an administrator can publish with no recorded approval. Limits: whoever controls an administrator account can turn it on again, and the setting does not show its value at a past release. | The page shows the setting off after a reload |
| (3) | Human, terminal | Read the environment back with block (3), before any secret is stored | The values match the expected values under block (3). When any differs, stop and store no secret. This includes a missing `required_reviewers` rule, for example when GitHub does not offer it for the repository: without it no approval is recorded |
| (4) | Human, terminal | Store the signing key as the secret `RELEASE_SIGNING_KEY` with block (4). Redirection keeps the key off the terminal and out of the shell history. An adopter gives the path of their own signing key, whose public part is in `config/allowed_signers`. Keep the local copy: in the nucleus it stays until `v4.45.0` verifies, and `docs/guides/GITHUB_BROKER_SETUP_GUIDE.md` owns its deletion | The command exits `0` |
| (5) | Human, terminal | Generate the deploy key with block (5) in `~/.config/agents-broker/keys/`, which agent sessions under the template sandbox cannot read. The passphrase is empty because the job cannot type one | `release_deploy` and `release_deploy.pub` exist there |
| (6) | Human, terminal | Upload the public part with write access, block (6) | The command exits `0` |
| (7) | Human, terminal | Store the private part as the secret `RELEASE_DEPLOY_KEY`, then list the secrets, block (7) | The list shows exactly `RELEASE_DEPLOY_KEY` and `RELEASE_SIGNING_KEY` |
| (8) | Human, terminal | Only after step (7) shows both names, delete the two local deploy key files, block (8). No copy is needed: a lost deploy key is replaced by a new one | Both `test ! -e` commands exit `0` |
| (9) | Human, web | Settings, Rules, Rulesets, `version-tags-create`: Add bypass, Deploy keys, mode always, save. In the nucleus the broker App stays as a second actor until step (12). A repository without that ruleset creates it: target tags, pattern `v*` (`refs/tags/v*`), enforcement `active`, `Restrict creations` as its only rule, Deploy keys as its only bypass actor; the other tag rules stay in a separate ruleset with an empty bypass list and without `Restrict creations` | The reads of block (9) match the expected values under it |
| (10) | Human, terminal | List the deploy keys again, block (10), because the actor type `DeployKey` admits any deploy key of the repository: a second write key could also create a version tag. Repeat this step whenever a deploy key is added | Exactly one key has `read_only=false`, and its title is `release-tags` |
| (11) | Human | Repeat Phase 9 steps (5) and (6) with every ruleset, `version-tags-create` included, adding `--creation-bypass-actor DeployKey`, and also `--creation-bypass-actor Integration:<app-id>` while the App is a bypass actor | The check exits `0` |
| (12) | Human | Nucleus only, after `v4.45.0` verifies with block (12): remove the broker App from the bypass list of `version-tags-create` on the web, then repeat step (11) with `--creation-bypass-actor DeployKey` alone. If `release.yml` produced no tag that verifies, do not run this step: the App stays (ADR-0040, section 2.6) | The check exits `0` |

Block (1). `<user-id>` is the number the first command prints:

```bash
gh api user --jq .id
gh api -X PUT "repos/$R/environments/release" --input - <<'JSON'
{"wait_timer": 0, "prevent_self_review": false, "reviewers": [{"type": "User", "id": <user-id>}], "deployment_branch_policy": {"protected_branches": false, "custom_branch_policies": true}}
JSON
gh api -X POST "repos/$R/environments/release/deployment-branch-policies" -f name=main -f type=branch
```

Block (3):

```bash
gh api "repos/$R/environments/release" --jq '{can_admins_bypass, protection_rules: [.protection_rules[] | {type, prevent_self_review, reviewers: (if .reviewers then [.reviewers[].reviewer | (.login // .slug)] else null end)}], deployment_branch_policy}'
gh api "repos/$R/environments/release/deployment-branch-policies" --jq '.branch_policies[] | "\(.name) \(.type)"'
```

Expected:

- `can_admins_bypass` is `false` (`true` only for an adopter who chose to keep the bypass).
- `protection_rules` holds one `required_reviewers` rule, with `prevent_self_review` as chosen in step (1) and the intended reviewers, and one `branch_policy` rule.
- `deployment_branch_policy` is `protected_branches` `false` and `custom_branch_policies` `true`.
- The second command prints the single line `main branch`.

GitHub caches the branch policy read for about a minute after a change (`RELEASE_MEASUREMENT.md`, A2): when it does not yet show the change, wait and read again.

Block (4):

```bash
gh secret set RELEASE_SIGNING_KEY --env release --repo "$R" < ~/.config/agents-broker/keys/tag_signing
```

Block (5):

```bash
mkdir -p -m 700 ~/.config/agents-broker/keys
ssh-keygen -t ed25519 -N "" -C release-tags -f ~/.config/agents-broker/keys/release_deploy
```

Block (6):

```bash
gh repo deploy-key add ~/.config/agents-broker/keys/release_deploy.pub --repo "$R" --title release-tags --allow-write
```

Block (7):

```bash
gh secret set RELEASE_DEPLOY_KEY --env release --repo "$R" < ~/.config/agents-broker/keys/release_deploy
gh secret list --env release --repo "$R"
```

Block (8):

```bash
rm -f ~/.config/agents-broker/keys/release_deploy ~/.config/agents-broker/keys/release_deploy.pub
test ! -e ~/.config/agents-broker/keys/release_deploy
test ! -e ~/.config/agents-broker/keys/release_deploy.pub
```

Block (9). `<create-id>` is the id of `version-tags-create` in the ruleset list of Phase 8 step (1). The first command is the read of Phase 8 step (4); the second reads the pattern, which the posture check does not read:

```bash
gh api "repos/$R/rulesets/<create-id>" --jq '{name, enforcement, rules: [.rules[].type], bypass_actors: (.bypass_actors | if . == null then null else map({actor_id, actor_type, bypass_mode}) end)}'
gh api "repos/$R/rulesets/<create-id>" --jq '.conditions.ref_name.include'
```

Expected: `enforcement` `active`; `rules` `creation` only; `bypass_actors` holds one actor with `actor_type` `DeployKey` and `bypass_mode` `always`, plus, in the nucleus until step (12), the `Integration` actor of Phase 8; the second command prints `["refs/tags/v*"]`. The shape GitHub returns for a deploy key actor is not measured: when it reports other values than `actor_type` `DeployKey` and `bypass_mode` `always`, paste the output and stop.

Block (10):

```bash
gh api --paginate "repos/$R/keys" --jq '.[] | "\(.id) \(.title) read_only=\(.read_only)"'
```

Block (12):

```bash
git fetch --tags origin
git -c gpg.format=ssh -c gpg.ssh.allowedSignersFile=config/allowed_signers verify-tag v4.45.0
```

Not measured: a tag push with a deploy key as bypass actor, a deployment waiting for approval, and self-approval in practice.

---
*Complements `deployment_workflow.md`, which owns tags and releases. This
workflow owns platform configuration only.*
