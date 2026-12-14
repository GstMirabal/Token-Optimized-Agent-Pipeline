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
| 0323e4736a4cb970354ca1711a6ce42c8d8f1790 | `docs/sprints/023-core-pipeline/task_scope.md` | 212 | cfde6bbfb75b |
| 9bfb9f5c8c114d23d3ff1f573e039f8c251ad16b | `CHANGELOG.md` | 8 | cfde6bbfb75b |
| 9bfb9f5c8c114d23d3ff1f573e039f8c251ad16b | `docs/roadmaps/core/pipeline/017-pre-publication-hardening.md` | 22 | cfde6bbfb75b |
| 4d51964555f53ef83950e2b6f168b4e454f72ab4 | `CHANGELOG.md` | 9 | cfde6bbfb75b |
| 4d51964555f53ef83950e2b6f168b4e454f72ab4 | `docs/roadmaps/core/pipeline/014-identity-branding-hardening.md` | 15 | cfde6bbfb75b |
| 4d51964555f53ef83950e2b6f168b4e454f72ab4 | `docs/roadmaps/core/pipeline/014-identity-branding-hardening.md` | 22 | cfde6bbfb75b |
| 4d51964555f53ef83950e2b6f168b4e454f72ab4 | `docs/roadmaps/core/pipeline/014-identity-branding-hardening.md` | 121 | cfde6bbfb75b |
| 4d51964555f53ef83950e2b6f168b4e454f72ab4 | `docs/roadmaps/core/pipeline/015-terminology-and-nomenclature-hardening.md` | 65 | cfde6bbfb75b |
| 4d51964555f53ef83950e2b6f168b4e454f72ab4 | `docs/roadmaps/core/pipeline/016-folder-topology-migration.md` | 33 | cfde6bbfb75b |
| 4d51964555f53ef83950e2b6f168b4e454f72ab4 | `docs/roadmaps/core/pipeline/016-folder-topology-migration.md` | 38 | cfde6bbfb75b |
| d98e8971f97ed0f5781397756b54cd840c3dd075 | `docs/roadmaps/core/matrix/014-identity-branding-hardening.md` | 15 | cfde6bbfb75b |
| d98e8971f97ed0f5781397756b54cd840c3dd075 | `docs/roadmaps/core/matrix/014-identity-branding-hardening.md` | 22 | cfde6bbfb75b |
| d98e8971f97ed0f5781397756b54cd840c3dd075 | `docs/roadmaps/core/matrix/014-identity-branding-hardening.md` | 121 | cfde6bbfb75b |
| 76b7ca531cdb302837e5e91e26339ed094128ed5 | `agents.md` | 79 | cfde6bbfb75b |
| 76b7ca531cdb302837e5e91e26339ed094128ed5 | `workflows/extract_workflow.md` | 24 | cfde6bbfb75b |
| 1fa8c10292ca7dbb06a01060ba098d281b7c2302 | `agents.md` | 78 | cfde6bbfb75b |
| 356bad4d5f42096c0a896a69bbcc06d00cc98eeb | `agents.md` | 76 | cfde6bbfb75b |
| 3e31d91915643d4d362d6d837638513fb3d8b57e | `agents.md` | 69 | cfde6bbfb75b |
| 9bfb9f5c8c114d23d3ff1f573e039f8c251ad16b | `<message>` | 18 | cfde6bbfb75b |
| 4d51964555f53ef83950e2b6f168b4e454f72ab4 | `<message>` | 49 | cfde6bbfb75b |
| 588c77b01d4c7ae20fe165dc29a6303a61ea0af1 | `<message>` | 29 | cfde6bbfb75b |
| 1643a2385cb4465176bf085e048f5650f44a73d7 | `<message>` | 16 | cfde6bbfb75b |
| e9e63469c7595af336b90fdd3eafbe15fa25b83b | `<message>` | 5 | cfde6bbfb75b |

## What a clean run would not prove

The scanner detects only a token that matches its normalization and whose SHA-256 is listed or derived. A term split across lines, inside a binary file, encoded, or written in a form outside the token regex is NOT detected, so a clean run does not prove the absence of a host term. This run was not clean; its findings are bounded by the same limit, so the table is a lower bound, not a full inventory.

## Decision

Rewriting history is a human decision (`KI-059-12`). This report records locations only and changes no history.
