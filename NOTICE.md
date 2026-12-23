# NOTICE — Third-Party Licenses

This repository is distributed under the MIT License (`LICENSE.txt`), except for the third-party skills listed below, which retain their own original license. The Apache-2.0 texts are in `skills/frontend-design-3rd/LICENSE.txt` and `skills/skill-creator/LICENSE.txt`; the MIT copyright lines and permission text are in [MIT License texts](#mit-license-texts) below. This file discloses the mixed licensing at the top level.

| Skill | License | Origin |
| :--- | :--- | :--- |
| `skills/frontend-design-3rd/` | Apache License 2.0 | See `skills/frontend-design-3rd/LICENSE.txt`. |
| `skills/skill-creator/` | Apache License 2.0 | [github.com/anthropics/skills](https://github.com/anthropics/skills). The framework modified files of this copy; the list is in `docs/sprints/062-core-pipeline/SKILL_PROVENANCE.md`. See `skills/skill-creator/LICENSE.txt`. |
| `skills/graphify/` | MIT | Safi Shamsi — [github.com/safishamsi/graphify](https://github.com/safishamsi/graphify), file `graphify/skill.md` at commit `461e346f`. |
| `skills/django-expert-3rd/` | MIT | Vinta Software — [github.com/vintasoftware/django-ai-plugins](https://github.com/vintasoftware/django-ai-plugins). Attribution also in the skill's own `README.md`. |
| `skills/django-patterns-3rd/` | MIT | ECC — [github.com/affaan-m/ECC](https://github.com/affaan-m/ECC). The skill's `origin: ECC` frontmatter names its source project. |
| `skills/django-security-3rd/` | MIT | ECC — [github.com/affaan-m/ECC](https://github.com/affaan-m/ECC). |
| `skills/django-tdd-3rd/` | MIT | ECC — [github.com/affaan-m/ECC](https://github.com/affaan-m/ECC). |
| `skills/django-verification-3rd/` | MIT | ECC — [github.com/affaan-m/ECC](https://github.com/affaan-m/ECC). |
| `skills/vite-3rd/` | MIT | Anthony Fu — generated from [vitejs/vite](https://github.com/vitejs/vite) (MIT) by the scripts at [antfu/skills](https://github.com/antfu/skills) (MIT), as its own `source` metadata states. |
| `skills/seo-3rd/` | MIT | [addyosmani/web-quality-skills](https://github.com/addyosmani/web-quality-skills) — the `web-quality-skills` named in the skill's `author` field. |
| `skills/accessibility-3rd/` | MIT | [addyosmani/web-quality-skills](https://github.com/addyosmani/web-quality-skills). |
| `skills/nodejs-backend-patterns-3rd/` | MIT | [wshobson/agents](https://github.com/wshobson/agents). |
| `skills/tailwind-css-patterns-3rd/` | MIT | [giuseppe-trisciuoglio/developer-kit](https://github.com/giuseppe-trisciuoglio/developer-kit). |
| `skills/typescript-advanced-types-3rd/` | MIT | [wshobson/agents](https://github.com/wshobson/agents). |
| `skills/vercel-composition-patterns-3rd/` | MIT | [vercel-labs/agent-skills](https://github.com/vercel-labs/agent-skills). MIT as declared in the upstream `README.md` and `SKILL.md`; no licence file found upstream. |
| `skills/vercel-react-best-practices-3rd/` | MIT | [vercel-labs/agent-skills](https://github.com/vercel-labs/agent-skills). MIT as declared in the upstream `README.md` and `SKILL.md`; no licence file found upstream. |

For vendored skills whose license/provenance is **not yet verified**, see `docs/audits/THIRD_PARTY_PROVENANCE_REGISTER.md` — those are tracked separately and are not covered by this notice.

## MIT License texts

| Source repository of the copyright line | Skills it covers |
| :--- | :--- |
| `addyosmani/web-quality-skills` | `seo-3rd`, `accessibility-3rd` |
| `wshobson/agents` | `nodejs-backend-patterns-3rd`, `typescript-advanced-types-3rd` |
| `giuseppe-trisciuoglio/developer-kit` | `tailwind-css-patterns-3rd` |
| `antfu/skills` | `vite-3rd` |
| `affaan-m/ECC` | `django-patterns-3rd`, `django-security-3rd`, `django-tdd-3rd`, `django-verification-3rd` |
| `safishamsi/graphify` | `graphify` |
| `vitejs/vite` | `vite-3rd` (generated from it) |

`vintasoftware/django-ai-plugins` (`django-expert-3rd`) and `vercel-labs/agent-skills` (`vercel-composition-patterns-3rd`, `vercel-react-best-practices-3rd`) declare MIT, but no licence file was found upstream, so no copyright line is given for them.

### Copyright lines

In the order of the table above.

```text
Copyright (c) 2026 Addy Osmani
Copyright (c) 2024 Seth Hobson
Copyright (c) 2025 Giuseppe Trisciuoglio
Copyright (c) 2025-PRESENT Anthony Fu <https://github.com/antfu>
Copyright (c) 2026 Affaan Mustafa
Copyright (c) 2026 Safi Shamsi
Copyright (c) 2019-present, VoidZero Inc. and Vite contributors
```

### Permission notice

It applies to each copyright line above.

```text
Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```
