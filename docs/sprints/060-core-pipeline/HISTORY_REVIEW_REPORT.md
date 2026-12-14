# Sprint 060 - History Review Report (D-04)

| Field | Value |
| :--- | :--- |
| Unit | D-04 (D22, KI-060-36) |
| Date | 2026-11-30 |
| Command | `python3 scripts/check_host_terms.py --history origin/main` |
| Exit code | `2` (findings present; `3` would mean not measurable) |
| Finding lines | 23 |

## Count line (verbatim)

```
host terms: 2 derived, 0 listed, 0 hosts skipped, 2 hosts found
```

## Findings

Each row is one finding line of the scan. A path of `<message>` means the match is in the commit message, not in a file. The digest prefix is the first 12 hex digits of the SHA-256 of the matched token; the matched text, the line content and every host name are deliberately absent (`RA-15`).

| SHA | Path | Line | Digest prefix |
| :--- | :--- | :--- | :--- |
| 43e27c3f7407861bedcfff7a24140606b38116b9 | `docs/sprints/023-core-pipeline/task_scope.md` | 212 | cfde6bbfb75b |
| 62fa2ef6a1daf1c6d0145ce7f0530034ffa9d146 | `CHANGELOG.md` | 8 | cfde6bbfb75b |
| 62fa2ef6a1daf1c6d0145ce7f0530034ffa9d146 | `docs/roadmaps/core/pipeline/017-pre-publication-hardening.md` | 22 | cfde6bbfb75b |
| 2e19866e6ec6df2c07311eaa2d98b9645ad0a051 | `CHANGELOG.md` | 9 | cfde6bbfb75b |
| 2e19866e6ec6df2c07311eaa2d98b9645ad0a051 | `docs/roadmaps/core/pipeline/014-identity-branding-hardening.md` | 15 | cfde6bbfb75b |
| 2e19866e6ec6df2c07311eaa2d98b9645ad0a051 | `docs/roadmaps/core/pipeline/014-identity-branding-hardening.md` | 22 | cfde6bbfb75b |
| 2e19866e6ec6df2c07311eaa2d98b9645ad0a051 | `docs/roadmaps/core/pipeline/014-identity-branding-hardening.md` | 121 | cfde6bbfb75b |
| 2e19866e6ec6df2c07311eaa2d98b9645ad0a051 | `docs/roadmaps/core/pipeline/015-terminology-and-nomenclature-hardening.md` | 65 | cfde6bbfb75b |
| 2e19866e6ec6df2c07311eaa2d98b9645ad0a051 | `docs/roadmaps/core/pipeline/016-folder-topology-migration.md` | 33 | cfde6bbfb75b |
| 2e19866e6ec6df2c07311eaa2d98b9645ad0a051 | `docs/roadmaps/core/pipeline/016-folder-topology-migration.md` | 38 | cfde6bbfb75b |
| ba88ba7541eaa6e30660ff8aa3d3e9c5d5ae3ec6 | `docs/roadmaps/core/matrix/014-identity-branding-hardening.md` | 15 | cfde6bbfb75b |
| ba88ba7541eaa6e30660ff8aa3d3e9c5d5ae3ec6 | `docs/roadmaps/core/matrix/014-identity-branding-hardening.md` | 22 | cfde6bbfb75b |
| ba88ba7541eaa6e30660ff8aa3d3e9c5d5ae3ec6 | `docs/roadmaps/core/matrix/014-identity-branding-hardening.md` | 121 | cfde6bbfb75b |
| e48fddb9447e35b92d8f69b81b24320ac6f1a928 | `agents.md` | 79 | cfde6bbfb75b |
| e48fddb9447e35b92d8f69b81b24320ac6f1a928 | `workflows/extract_workflow.md` | 24 | cfde6bbfb75b |
| c3edb8b9a6889c74cf3c3632dabeb77ba7c08959 | `agents.md` | 78 | cfde6bbfb75b |
| 363f39b4866f9e2b2bd595bb1651e0ef941d778a | `agents.md` | 76 | cfde6bbfb75b |
| 438dcec2aacfbdef77a7ad4efdc7a9b18110ec04 | `agents.md` | 69 | cfde6bbfb75b |
| 62fa2ef6a1daf1c6d0145ce7f0530034ffa9d146 | `<message>` | 18 | cfde6bbfb75b |
| 2e19866e6ec6df2c07311eaa2d98b9645ad0a051 | `<message>` | 49 | cfde6bbfb75b |
| 9255b80a46ad305da9d2ce8a1cb679d4adc9d497 | `<message>` | 29 | cfde6bbfb75b |
| a118c7ea2629c1878b700441e9326cef8eee362a | `<message>` | 16 | cfde6bbfb75b |
| 4e046d881fa98fc14606b38e9548a807f9039294 | `<message>` | 5 | cfde6bbfb75b |

## What a clean run would not prove

The scanner detects only a token that matches its normalization and whose SHA-256 is listed or derived. A term split across lines, inside a binary file, encoded, or written in a form outside the token regex is NOT detected, so a clean run does not prove the absence of a host term. This run was not clean; its findings are bounded by the same limit, so the table is a lower bound, not a full inventory.

## Decision

Rewriting history is a human decision (`KI-059-12`). This report records locations only and changes no history.
