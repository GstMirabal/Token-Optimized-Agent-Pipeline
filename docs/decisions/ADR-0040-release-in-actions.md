# 📜 ADR-0040: Signed release in GitHub Actions; the broker loses tag signing and publication
**Status**: `Accepted`
**Date**: 2026-12-22
**Sprint**: 062
**Owner**: `principal_agent`
**Writer**: `doc_orchestrator`
**Amends**: `ADR-0025` (broker operations, registration scope and place of the tag-signing key), `ADR-0035`, `ADR-0036` (listing command), `ADR-0037`, `ADR-0038` (D6, D7, D14). Section 2.8 lists each clause. The amended ADRs stay `Accepted` and are not edited beyond the text `Amended by ADR-0040` in each amended row; every part of them not named in section 2.8 is unchanged.
**Triggers**: 1, 2, 3 (`rules/documentation_standard.md §3.1`): the only local copy of the tag-signing key is deleted after the release verifies (trigger 1); hosts check the signature of the tag that the new path produces (trigger 2); who can sign and publish a version is a security boundary (trigger 3). Trigger 3 alone requires the full MADR format of sections 4 and 5.

---

## 1. Context

Abbreviations: plan = `docs/sprints/062-core-pipeline/IMPLEMENTATION_PLAN.md`; D7 to D13 = its design rows with those ids; unit ids of the form `G-NN` = rows of its `## Work` section; RM = `docs/sprints/062-core-pipeline/RELEASE_MEASUREMENT.md`; broker = `scripts/github_broker.py`. The module is described by `docs/architecture/RELEASE_BLUEPRINT.md`.

| Item | Fact | Source |
| :--- | :--- | :--- |
| Current release path | A version is signed with a local key and published by the broker (`push_tag`, `create_release`) | plan Context 3; `ADR-0025` D4 |
| Standing decision | Sprint 062 opens with the automatic release in Actions (G5) | `ADR-0038` D7; plan Context 3 |
| Broker push | The broker also pushes the nucleus branches; the measurement M2 of Sprint 061 found no credential in the sandbox for `git push` | plan Context 3; `ADR-0038` D3 |
| Ruleset bypass | `version-tags-create` offers a deploy key as bypass actor and the repository has no deploy key (A1 `PASS`, 2026-12-22). A tag push with a deploy key as bypass actor is not measured | RM, A1 |
| Environment | The environment `release` admits a required reviewer, a restriction to `main` and self-approval (A2 `PASS`, configuration only). A deployment waiting for approval and self-approval in practice are not measured | RM, A2 |
| App installations | The broker App is installed only on this repository and holds code, pull requests and workflows write; the host App of the official MCP is not installed on this repository | RM, "App reads behind the re-plan" |
| Prerequisite of D11 | `H-011`: the broker ran `git` in the repository of the working directory, so agent-writable hooks or configuration could run outside the sandbox. The fix takes effect only when the human reinstalls the broker | `docs/hotfixes/H-011-broker.md` |

## 2. Decision

Human re-plan of 2026-12-22. This ADR records decisions; it does not state that any unit has landed, and nothing that units G-08 to G-24 build has been run.

### 2.1 The version is signed and published in Actions (D7)

| Rule | Text |
| :--- | :--- |
| Workflow | `.github/workflows/release.yml`, `workflow_dispatch` with no inputs, in the environment `release`: deployment only from `main`, with a required reviewer, the human |
| Launch and approval | The human launches it, with `gh workflow run release.yml --ref main` in their terminal or with the web button, and approves it on the web |
| Tag push | A deploy key with write access pushes the tag. Its private part is a second secret of the environment `release`, and the deploy key is the only bypass actor of `version-tags-create` |

### 2.2 The current key signs (D8)

| Rule | Text |
| :--- | :--- |
| Transfer | The human copies the private key into the environment secret with a command in their terminal |
| Local copy | The human deletes the local copy only after `v4.45.0` verifies |
| Agent | The agent does not read the key directly at any step (`RA-09`). The only code that receives it is `release.yml`, and D11 leaves the merge of that code to the human |
| Verification | `git -c gpg.format=ssh -c gpg.ssh.allowedSignersFile=config/allowed_signers verify-tag v4.45.0` exits `0` at the deployment |

### 2.3 No agent-controlled data reaches the signing job as code (D9)

| Part | Text |
| :--- | :--- |
| (1) | `release.yml` declares no inputs and no outputs between jobs |
| (2) | `scripts/release_preflight.py`, with a test, runs in a prior job with no environment and no secrets, and only passes or fails: first section `## [X.Y.Z]` of `CHANGELOG.md`, commit equal to the tip of `main`, tag not yet existing |
| (3) | The signing job reads the version from that same section, requires the full `X.Y.Z` format and signs `github.sha`. Its steps are written in `release.yml`: no `${{ }}` inside `run:` (values enter through `env:` and are used quoted), no interpreter that loads files of the checkout, and `actions/checkout` pinned by SHA with `persist-credentials: false` as the only action. The Release body and `config/allowed_signers` are read as data files |
| (4) | `tests/test_release_workflow.py` compares the whole workflow file with a reviewed copy. The test warns of a change; the barrier is the human merge of D11 |

### 2.4 Broker operations (D10) and registration scope

| Rule | Text |
| :--- | :--- |
| Kept | `push_branch`, `open_pr`, `pr_status`, `merge_pr`, `dependabot_alert` |
| Removed | `push_tag`, `create_release` |
| Hosts | The official MCP stays the path of hosts |
| Registration | In the nucleus the broker is registered at local scope, not at user scope: `claude mcp add --scope local`, run from the root of the nucleus checkout and never from the temporary clone of section 3.5 of `docs/guides/GITHUB_BROKER_SETUP_GUIDE.md` (`H-011`), after `claude mcp remove agents-broker -s user`. The human runs both at the reinstallation of D12 |
| Official MCP in the nucleus | The nucleus registration of `ADR-0038` D14 is withdrawn: no new GitHub App and no MCP registration in the nucleus |

**Declared cost**: the private key of the broker App stays on the machine.

### 2.5 The human merges workflow changes (D11)

| Rule | Text |
| :--- | :--- |
| Rule | The human merges on the web every PR that changes `.github/workflows/`, including the PR of Sprint 062, so that the agent does not carry to `main` the code that receives the keys |
| Enforcement | `merge_pr` of the broker compares the `sha` of the `.github/workflows` tree at the PR head with the one at the tip of `main`, and refuses when they differ or when it cannot read either one. The merge sends the `sha` of the checked head, so GitHub rejects a head that changed afterwards. A branch that is behind a workflow change of `main` is also refused and is updated first |
| Posture check | The tag ruleset whose only rule is `creation` passes `scripts/check_github_posture.py` with a non-empty `bypass_actors` only when its actors are exactly those named by a repeatable option (`Integration` with its `actor_id`, or `DeployKey`). Without the option nothing changes (unit G-23) |

**Declared limits**:

| Limit | Text |
| :--- | :--- |
| Kind of barrier | The barrier is the installed broker code, not a GitHub permission, because the broker App holds `Workflows` (`ADR-0035`) to push branches |
| Start | It starts when the human reinstalls the broker (D12). For the Sprint 062 PR the human merge is procedure only |
| Condition | It requires that no `git` of the broker runs in the repository of the working directory (`H-011`) |
| Other credentials | Other credentials of the human on the machine are not enumerated. Units G-14 and G-19 prohibit the agent from using them for this |

### 2.6 The installed broker is the fallback (D12)

| Rule | Text |
| :--- | :--- |
| Installed copy | The broker installed in `~/.config/agents-broker/` is independent of the repository and keeps `push_tag` and `create_release` until the human reinstalls it |
| Fallback | If `release.yml` produces no tag that `verify-tag` accepts, `v4.45.0` is published with the installed broker, the local key is not deleted, the broker App stays a bypass actor and G5 is recorded as not closed (plan Abort criterion 2) |
| Open window | While that copy stays installed, its `merge_pr` can merge workflow changes, because it has no D11 refusal. The separation starts when the human reinstalls the broker, in the same step that deletes the local key after `v4.45.0` verifies |

### 2.7 History rewrite keeps the human route (D13)

The history rewrite stays a human procedure. `scripts/sync_agents_pin.py` explains the refusal caused by a rewritten tag and names the step for the host.

### 2.8 Amendments

"Said" quotes or summarises the amended text; "says now" takes effect as section 3 states.

| ADR and clause | What it said | What it says now | Applied by |
| :--- | :--- | :--- | :--- |
| `ADR-0025` D4, broker operations | Allowed operations include `push_tag` (`vX.Y.Z` on a commit of `main`, SSH-signed by the broker) and `create_release`; `dependabot_alert` was added by `ADR-0031` | The broker keeps `push_branch`, `open_pr`, `pr_status`, `merge_pr` and `dependabot_alert`; `push_tag` and `create_release` are removed; `merge_pr` adds the refusal of D11 | G-11 (code); human reinstallation (D12) |
| `ADR-0025` D2, registration | "The broker is installed in `~/.config/agents-broker/` and registered at user scope (`claude mcp add --scope user`)" | Same install directory; in the nucleus the registration is at local scope. The prohibition of the project `.mcp.json` and of `claude/mcp.json` is unchanged | G-17 (guide), G-12 (blueprint); human step |
| `ADR-0025` D3 and D6-detail, tag-signing key | The tag-signing key lives in `~/.config/agents-broker/keys/`, next to the App private key | The tag-signing key is a secret of the environment `release`; the human deletes the local copy after `v4.45.0` verifies. The App private key stays in that directory. The signer principal `agents-broker` and the rule that the agent never holds the private key are unchanged | G-16, G-17 (workflow and guide text); human step (D8, D12) |
| `ADR-0035`, Option A and its consequences | `push_branch` and `merge_pr` carry workflow changes without the human running GitHub operations; `merge_pr` carries changed CI jobs to `main` when the 3 required checks are in `success` | The permission `Workflows` stays, for `push_branch`. `merge_pr` refuses a PR whose `.github/workflows` tree differs from `main`; the human merges it on the web | G-11 (code), G-14 and G-19 (procedure); human reinstallation (D12) |
| `ADR-0036`, decision "Property", listing command | The human lists the rulesets with `gh api repos/<repo>/rulesets` (filter: enabled rulesets only) | The listing uses `--paginate`, `includes_parents=false` and a filter on `main` or tags. The property (every active ruleset on `main` or on tags) is unchanged | G-15 |
| `ADR-0037`, decision "Property" (and its `push_tag` amendment of `ADR-0025` D4) | The only bypass actor of `version-tags-create` is the broker App (`actor_type: Integration`) | The deploy key of D7 is the only bypass actor. The App is removed as actor after `v4.45.0` verifies; `push_tag` leaves the broker | G-16 (workflow text), G-11; human ruleset step |
| `ADR-0038` D6, posture check | `scripts/check_github_posture.py` exits `2` when a rule of `main` or of tags is missing or `bypass_actors` is not empty | A repeatable option names each admitted actor; only the tag ruleset whose only rule is `creation` passes with exactly those actors. Without the option the check is unchanged | G-23; used by G-16; G-24 (blueprint) |
| `ADR-0038` D7 | "The nucleus keeps deploying with the broker until 062"; automatic release in Actions (G5) opens 062. Its section 2.3 and section 5 also state the broker "until 062" and its later retirement | The broker stays in the nucleus for `push_branch`, `open_pr`, `pr_status`, `merge_pr` and `dependabot_alert`, with no retirement date. `release.yml` signs and publishes. Hosts still update only by signed tag | G-09, G-11, G-14, G-19, G-24 |
| `ADR-0038` D14 | "The official MCP is also registered in the nucleus, with lockdown active (D5). `pr_flow` reads the log of a failing job with `get_job_logs`. No new broker operation" | The nucleus registration is withdrawn. No new broker operation is added | G-18, G-19, G-24 |

## 3. Consequences

| Consequence | Unit or human step | When it takes effect |
| :--- | :--- | :--- |
| The module has a blueprint before code | G-06 | With that unit |
| The preflight checks of D9 (2) exist, with a test | G-08 | With that unit |
| `release.yml` and its whole-file test exist; only the steps that derive the version and the body are executed by the test before the deployment | G-09 | The workflow can be launched only once it is on `main`, after the merge of the Sprint 062 PR |
| The broker loses `push_tag` and `create_release` and `merge_pr` adds the refusal of D11 | G-11 | Repository code with that unit; installed broker at the human reinstallation |
| The broker blueprint states five operations, the refusal and the local scope | G-12 | With that unit |
| The deployment workflow states the release launch and approval by the human, the fallback of D12, and prohibits the agent from merging a workflow PR, launching `release.yml` and approving its deployment | G-14 | With that unit, as procedure |
| The `history_host_rewrite` listing command changes | G-15 | With that unit |
| The hardening workflow states the environment, the two secrets, the deploy key and the ruleset actors | G-16 | With that unit |
| Environment with required reviewer and `main` only, with self-approval allowed | Human step, already created (RM, A2) | Now, configuration only |
| The human sets the two secrets, generates the deploy key, deletes its two local files after upload and adds it as bypass actor | Human step written by G-16 | Before the launch of `release.yml` |
| The human merges the Sprint 062 PR on the web | Human step (D11) | At the deployment; procedure only |
| The human launches `release.yml` and approves it | Human step (D7) | At the deployment, after the merge |
| The agent verifies the tag after `git fetch --tags origin` | G-14 | At the deployment |
| If the tag is pushed and the Release fails, the human creates it on the web from that tag, with the same `CHANGELOG.md` section as body | G-14; human step | At the deployment |
| The human deletes the local signing key and reinstalls the broker, registering it at local scope | Human step written by G-17 (D8, D12) | After `v4.45.0` verifies; D11 enforcement starts here |
| The human removes the broker App as bypass actor | Human step written by G-16 | After `v4.45.0` verifies |
| The setup guide states the five operations; its section 3.3 (signing key) holds only until `v4.45.0` verifies | G-17 | With that unit |
| `devops_agent` and `rules/project_topology.md` state the nucleus operations and the D11 rule | G-18, G-19 | With those units |
| A refusal caused by a rewritten tag has its own message | G-21 (D13) | When a host holds the version that carries it |
| The posture check admits the named actors | G-23 | With that unit, before G-16 |
| The access blueprint describes the nucleus path | G-24 | With that unit |

Negative consequences and limits:

| Consequence | Detail |
| :--- | :--- |
| Keys on the machine | The private key of the broker App stays on the machine (D10) |
| Signing key in GitHub | After the human deletes the local copy, the signing key is an environment secret. GitHub does not return secret values, so a lost secret requires a new key, and a host rejects a tag signed with a key that its `config/allowed_signers` does not hold. Rotation is a later roadmap row (plan "Out of scope") |
| Barrier | The D11 barrier is installed broker code, not a GitHub permission; section 2.5 states its limits |
| Workflow test | `tests/test_release_workflow.py` warns of a change; the human merge is the barrier |
| Deploy keys | The actor type `DeployKey` admits any deploy key of the repository; the step of G-16 lists the deploy keys again |
| Admin bypass of the environment | RM measured `can_admins_bypass: true`, so an administrator can skip the approval. The plan does not decide this setting; RM proposes that G-16 state it |
| Human steps per release | Each release needs a human launch and a human approval; each PR that changes `.github/workflows/` needs a human merge |
| Untested path | Apart from the two derivation steps of G-09, the steps of `release.yml` do not run before the deployment |

## 4. Deciders

| Role | Who | Part |
| :--- | :--- | :--- |
| Human | The repository owner | Re-plan of 2026-12-22 (D7, D9, D10); the current key signs (D8, 2026-12-22); approval of the plan |
| `principal_agent` | Owner | Plan design |
| `doc_orchestrator` | Writer | This document |

## 5. Considered Options

| Item | Option | Pros | Cons |
| :--- | :--- | :--- | :--- |
| Launch (D7) | **The human launches and approves (chosen)** | No further server or App for the nucleus | One human step per release |
| Launch (D7) | The agent launches | One step less | Needs another server and another App with `Actions: write` on the nucleus, for a release the human approves anyway |
| Tag push (D7) | **Deploy key as the only bypass actor (chosen)** | Its private part is a secret of the approved environment | One more key; `DeployKey` admits any deploy key |
| Tag push (D7) | GitHub Actions as bypass actor | No key | A workflow of an `ai-sprint/*` branch with `contents: write` could create a `v*` tag, and a higher unsigned tag makes `scripts/sync_agents_pin.py` exit `2` on every host |
| Tag push (D7) | A dedicated App | Separate identity | More human steps for the same reach |
| Signing key (D8) | **The current key (chosen)** | A host on `v4.44.0` accepts `v4.45.0` | The private key moves into GitHub |
| Signing key (D8) | A new key | The old key never leaves the machine | A host on `v4.44.0` rejects a tag signed with a key absent from its `config/allowed_signers`, and G5 would not close in Sprint 062 |
| Version input (D9) | **Read from `CHANGELOG.md` in the signing job (chosen)** | No input or output to control | The version is fixed by the merged file |
| Version input (D9) | Pass it as input or as output of the preflight | Simple | The agent controls both |
| Workflow check (D9) | **Equality with a reviewed copy (chosen)** | Any change is reported | Every change updates the copy |
| Workflow check (D9) | Prohibit each dangerous construct in the test | Allows other changes | Three audit rounds each found a different path |
| Broker (D10) | **Keep five operations (chosen)** | No new App; the agent keeps push, PR, status and merge | The App private key stays on the machine |
| Broker (D10) | Move PR, status and merge of the nucleus to the MCP | Fewer broker operations | Needs a new App or a wider host App, with its secret and registration; the broker key stays for the push |
| Broker (D10) | Retire the whole broker | No broker key on the machine | Every nucleus push is a human step, because M2 failed |
| Workflow merge (D11) | **Broker refusal plus human web merge (chosen)** | No new App | Installed code, not a GitHub permission |
| Workflow merge (D11) | A permission absent from a new MCP App | A GitHub barrier | The cost of D10 |
| Workflow merge (D11) | Read the file list of the PR | No tree comparison | Pages, renames and a possible lag behind the head |
| Workflow merge (D11) | Trust the agent not to merge it | No code | It is prose |
| Fallback (D12) | **Keep the installed broker (chosen)** | A release path if `release.yml` fails | The D11 separation starts later |
| Fallback (D12) | Rehearse before the merge | Would test the workflow early | `workflow_dispatch` requires the file on the default branch |
| History rewrite (D13) | **Keep the human route (chosen)** | No `Administration` for the App | Human commands; the rewrite has run once (Sprint 060) |
| History rewrite (D13) | A one-shot broker operation | Fewer human commands | Needs force-push and `Administration`, which `ADR-0025` denies |

---
*Immutable once Accepted — a changed decision gets a new ADR that supersedes this one, never an in-place edit (`rules/documentation_standard.md §3`). File lives at `docs/decisions/ADR-0040-release-in-actions.md`.*
