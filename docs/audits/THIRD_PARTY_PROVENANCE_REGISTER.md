# Third-Party Provenance Register

Record of the vendored skills that lacked a verifiable license or source at the pre-publication audit. Every row is closed. The current register is `config/external_skills.json`; `python3 scripts/check_external_skills.py` checks registration and integrity against it.

## Resolved

- [x] **`origin: ECC` identified** — the 4 Django skills come from [`affaan-m/ECC`](https://github.com/affaan-m/ECC) ("The agent harness performance optimization system"), **MIT licensed**. Confirmed, not inferred: ECC's own `skills/django-patterns/SKILL.md` carries a byte-identical `description` to the vendored copy and stamps `metadata: origin: ECC` on its own skills, which is exactly the field that appears here. ECC also ships `django-security`, `django-tdd` and `django-verification` under the same paths. Attribution added to `NOTICE.md`; the vendored `SKILL.md` files themselves are left untouched under the Skill Documentation Veto (`rules/skills_and_integrations.md §3`).
  - `skills/django-patterns-3rd/`, `skills/django-security-3rd/`, `skills/django-tdd-3rd/`, `skills/django-verification-3rd/`

- [x] **`skills/vite-3rd/` traced and attributed** — its `source` metadata already named the chain; both ends verified **MIT** via the GitHub API: [vitejs/vite](https://github.com/vitejs/vite) (the content) and [antfu/skills](https://github.com/antfu/skills) (the generation scripts, by Anthony Fu, matching the declared `author`).
- [x] **`skills/seo-3rd/` and `skills/accessibility-3rd/` traced and attributed** — the unresolvable-looking `author: web-quality-skills` is [addyosmani/web-quality-skills](https://github.com/addyosmani/web-quality-skills), **MIT**. Confirmed rather than assumed: that repo ships both skills under `skills/seo/` and `skills/accessibility/`, and each `description` is byte-identical to the vendored copy — the same verification method that resolved ECC.

The five rows below were added in the same commit `f40a7c0` ("chore(skills): register new design and backend skills #066", 2026-05-14). They were closed with the comparison of 2026-12-22 recorded in `docs/sprints/062-core-pipeline/SKILL_PROVENANCE.md` (Sprint 062, unit S-11). A match proves that the files are identical to those of the named repository at the named commit, not that the content is safe.

- [x] **`skills/vercel-composition-patterns-3rd/` kept** — identical to `skills/composition-patterns` of [vercel-labs/agent-skills](https://github.com/vercel-labs/agent-skills) at commit `5a37a6329fbad3666c3207392a6a7c0110e92efb`. License: MIT as stated in the `README.md` and the `SKILL.md` frontmatter; no license file was found.
- [x] **`skills/vercel-react-best-practices-3rd/` kept** — identical to `skills/react-best-practices` of [vercel-labs/agent-skills](https://github.com/vercel-labs/agent-skills) at commit `73140fc5b3a214ad3222bcf557b397b3c02d11c1`. License: MIT as stated in the `README.md` and the `SKILL.md` frontmatter; no license file was found.
- [x] **`skills/tailwind-css-patterns-3rd/` kept** — identical to `plugins/developer-kit-typescript/skills/tailwind-css-patterns` of [giuseppe-trisciuoglio/developer-kit](https://github.com/giuseppe-trisciuoglio/developer-kit) at commit `fe73fb33a09ee6562eeec7415a3f9a3bcf795177`. License: MIT (`LICENSE`).
- [x] **`skills/nodejs-backend-patterns-3rd/` kept** — identical to `plugins/javascript-typescript/skills/nodejs-backend-patterns` of [wshobson/agents](https://github.com/wshobson/agents) at commit `4bb47e9eeb4e8564642eb23384ec8f7bf1855417`. License: MIT (`LICENSE`).
- [x] **`skills/nodejs-best-practices/` removed** — no match in the author's repository [vudovn/ag-kit](https://github.com/vudovn/ag-kit). Deleted in commit `9ec2bbc2` under `ADR-0039` section 2.3 (D5).
