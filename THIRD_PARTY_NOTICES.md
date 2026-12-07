# Third-party notices

## Unslop (design review checklist)

The website's visual review followed the Unslop skill and its list of signs (skills/unslop/SKILL.md and references/signs.md, commit 620163e) by Damir Sokolovsky (https://x.com/heydamir, https://heydamir.design/unslop), licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). No Unslop text or code is copied into the site. The checklist was used to audit screenshots, and website/UNSLOP_REVIEW.md records the findings and fixes.

## Build tools

The site is built with Vite (MIT license) and TypeScript (Apache License 2.0), installed from npm as development dependencies. They are not shipped in website/dist.

## Python dependencies

The experiments use numpy 2.3.3 and scipy 1.16.2 (each under a BSD license, whose text is in the wheel metadata) and pytest 8.4.2 (MIT), pinned in environment/uv.lock and installed by uv. None of them is copied into this folder.
