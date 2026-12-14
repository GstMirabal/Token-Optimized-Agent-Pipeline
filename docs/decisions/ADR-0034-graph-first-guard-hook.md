# 📜 ADR-0034: Graph-first guard hook (deny-only `PreToolUse` hook run from an installed copy)
**Status**: `Accepted`
**Date**: 2026-12-08
**Sprint**: 060
**Owner**: `principal_agent`
**Writer**: `doc_orchestrator`
**Amends**: `ADR-0019` (`docs/decisions/ADR-0019-sandbox-regime.md`) on one item only: decision D5 ("Hooks in the nucleus"), for `scripts/graph_first_guard.py` and for no other hook. `ADR-0019` stays `Accepted` and is not edited beyond the line `Amended by ADR-0034` in its D5 row; every part of D5 not named here is unchanged, including the prohibition of any other hook in the nucleus.
**Triggers**: 2, 3 (`rules/documentation_standard.md §3.1`): the hook exit code (`2` on a recursive search without a prior graph query) and the `PreToolUse` entry it adds to the host template are consumed by hosts (trigger 2); the hook runs outside the sandbox and the decision concerns where its code may live relative to the sandbox write surface (trigger 3). Two or more triggers require the full MADR format of sections 4 and 5 (`rules/documentation_standard.md §3.2`).

---

## 1. Context

| Fact | Source |
| :--- | :--- |
| `ADR-0019` D5 decided "None now" for hooks in the nucleus. Reason that applies here: the nucleus hook code (`hooks/`, `scripts/`) is writable from the sandbox, and a hook runs outside it (A7-3, B3, `KI-059-23`). A future hook requires measured write protection of the hook code (HAS rows A4-c, A7-a). | `docs/decisions/ADR-0019-sandbox-regime.md` D5 |
| `rules/graphify.md` line 28 asks for a graph query before a recursive grep in a code or architecture question. Measured over the 429 transcripts of `ai-sprint/060` (session 132): 13 query first, 278 have no deciding call, 138 search first; of those 138, 128 search one named file and 10 run a recursive search over a tree first. | Design D31, `docs/sprints/060-core-pipeline/IMPLEMENTATION_PLAN.md`; `KI-060-44` in `docs/sprints/060-core-pipeline/SPRINT_LOG.md` |
| A hook that only denies cannot widen what an agent may do: it never returns an approval, so the approval vector (M13) does not apply to it. | Design D31 decision 1 |
| Session 132 measured one thing about the location of the installed code: `mkdir ~/.config/agents-graph-probe` from the sandbox returned `Operation not permitted`. That is the creation of a sibling directory. It is not a write onto a file inside the installed copy. | Design D31 decision 2 |
| In a host, `.agents/` is a submodule. The host template denies writes to it (`sandbox.filesystem.denyWrite`, `Edit(/.agents/**)`); those denies reduce exposure and are not a boundary (`RA-19`). | `rules/project_topology.md` line 83 |

## 2. Decision

| # | Subject | Decision |
| :--- | :--- | :--- |
| 1 | Scope of the amendment | `ADR-0019` D5 is amended for `scripts/graph_first_guard.py` only. No other hook is permitted in the nucleus by this ADR. |
| 2 | Hook behaviour | The hook is deny-only: it exits `2` (`RA-11`) on a recursive search without a prior graph query in the transcript, and otherwise exits without a decision. It never approves a call, so the approval vector M13 does not apply. Implemented by Q-34 (`tests/test_graph_first_guard.py`). |
| 3 | Where the code runs from | The code is installed in `$AGENTS_GRAPH_HOME` (default `~/.config/agents-graph`) from a signed tag or from a commit of `main` by `scripts/install_broker.py` (landed in `a84212b`, Q-36), and is run with `python3 -I`. The installed content is read from that ref, never from the working tree (`RA-19` (3)). |
| 4 | Nucleus registration | `scripts/install.py` registers the hook in the nucleus `.claude/settings.json` only when the installed copy exists (landed in `2e8b072`, Q-37). When the copy is absent, nothing is registered. |
| 5 | Host registration | The host template `claude/settings.hooks.json` carries a `PreToolUse` entry (matcher `Grep\|Bash`) that runs `.agents/scripts/graph_first_guard.py` with `python3 -I` when the file is present (landed in `246ceef`, Q-38). In a host, the submodule copy sits under the `denyWrite` of `rules/project_topology.md` line 83, which reduces exposure and is not a boundary (`RA-19`). |
| 6 | Write protection of the installed copy | Not measured. Write protection of the installed copy is measured in Sprint 061 with the four probes of unit Q-43, and not before. Until that measurement is recorded, this ADR does not state that the installed copy is outside any writable tree, and no document may cite this ADR for that claim. |
| 7 | Evidence cited | The only measurement cited is the session 132 `mkdir` of a sibling directory (section 1). It supports no boundary claim. |
| 8 | Boundary claim | None (`RA-19`). The properties above are the decision; the commits and tests named are evidence of them, never their definition (`rules/documentation_standard.md`, "An enumeration in a decision record becomes the implementation's ceiling"). |

## 3. Consequences

| Direction | Consequence |
| :--- | :--- |
| Easier | The graph-first rule of `rules/graphify.md` line 28 has a mechanism that stops a recursive search made before a graph query, instead of an instrument that only counts it afterwards. |
| Easier | The hook is deny-only, so a defect in it can block a call and cannot approve one. |
| Harder | The nucleus depends on a second installed copy (`$AGENTS_GRAPH_HOME`) next to the broker's; its content changes only through a new signed tag or `main` commit and a re-run of `scripts/install_broker.py`. |
| Harder | The hook is absent in a nucleus session until the human installs the copy; `check_graph_usage.py` prints `guard: not registered` in that state (Q-35). |
| Negative | Write protection of the installed copy is unmeasured until Sprint 061. A hook that runs outside the sandbox with code the sandbox can overwrite would reopen the `ADR-0019` D5 risk; this ADR neither measures nor excludes that case. The Q-43 probes are the instrument that decides it. |
| Negative | In a host, the submodule copy is protected only by write-denies that are exposure reduction (`RA-19`). |
| Negative | The deny rule classifies searches by the shape of the call (`Grep` without `path` or with a directory; `grep`/`egrep` with a recursive flag, `rg`, `git grep`), so a search the classifier does not match passes. |

## 4. Deciders

Human, 2026-12-07 (session 132), decisions 1 to 3 of design D31; the ADR was drafted by `doc_orchestrator` in Phase 6 (Q-39).

## 5. Considered Options

| Option | Pros | Cons |
| :--- | :--- | :--- |
| Keep the instrument strict and require the graph before every search | Simple rule | The graph does not cover sprint documents; 128 of the 138 search-first cases search one named file |
| Fix only the instrument, no hook | No change to `ADR-0019` D5 | The 10 recursive-search violations continue with no mechanism acting on them |
| Register `hooks/graph_first_guard.py` directly in the nucleus | No installation step | Reopens `ADR-0019` D5 (A7-3): the hook code is writable from the sandbox and runs outside it |
| Install the copy from the sprint branch to measure in Sprint 060 | Measurement in the same sprint | Breaks `RA-19` (3): a safety procedure would run content an agent can write |
| Install from a signed tag or a `main` commit into `$AGENTS_GRAPH_HOME`, deny-only, `python3 -I` (chosen) | Code read from a signed tag or `main` commit, not from the working tree; the hook cannot approve; same installation path as the broker | Write protection unmeasured until Sprint 061; needs a human installation step |

---
*Immutable once Accepted — a changed decision gets a new ADR that supersedes this one, never an in-place edit (`rules/documentation_standard.md §3`). File lives at `docs/decisions/ADR-0034-graph-first-guard-hook.md`.*
