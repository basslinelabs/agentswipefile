# Receipt: 2026-10-24 design repos

Stacked on PR #5 (`cursor/netlify-python-requirements-b0b5`, root `requirements.txt`). Merge PR #5 first. This pull request targets `main` and already contains that commit, so the diff against `main` includes `requirements.txt` plus this batch.

Verified 2026-10-24 with the public GitHub API (`stargazers_count`, `pushed_at`, latest default-branch commit). X post star counts were not used. Gate: at least 1,000 stars, default-branch commit on or after 2026-09-24, repository exists, not archived.

## Outcomes

| Input | Outcome | Stars | Latest default-branch commit | Why |
| --- | --- | --- | --- | --- |
| pbakaus/impeccable | Updated | 86,257 | 2026-10-24, “Release 4.7.1 (#1159)” | Already listed. No second record. URL stays https://impeccable.style/. Refreshed the review date and the latest-commit note (prior review recorded 85,415 stars). |
| nextlevelbuilder/ui-ux-pro-max-skill | Added | 139,880 | 2026-10-23 | Passed both gates. Slug `ui-ux-pro-max`. |
| ahujasid/blender-mcp | Added | 32,234 | 2026-10-24, “hygiene: version bump” | Redirects to ahujasid/mcp-for-blender. Slug `mcp-for-blender`. Submitted URL kept as `discoveryUrl`. |
| img2threejs/img2threejs | Added | 19,157 | 2026-10-21 | Passed both gates. Not a rename. A Trendshift badge still says hoainho/img2threejs. |
| Vincentwei1021/video-shotcraft | Added | 13,413 | 2026-10-17 | Passed both gates. |
| heygen-com/hyperframes | Added | 71,396 | 2026-10-24, probe-page read fix (#6241) | Passed both gates. |
| penpot/penpot | Added | 61,614 | 2026-10-23 on `develop` | Passed both gates. Official MCP is cited, not a second listing. |
| remotion-dev/remotion | Added | 67,085 | 2026-10-24 | Passed both gates. Official skills repo is cited, not a second listing. |
| lemomo-ai/lemo-opuscar | Added | 6,591 | 2026-10-24 | Passed both gates. |
| cathrynlavery/diagram-design | Added | 60,689 | 2026-10-24, plugin manifests 2.6.120 | Passed both gates. |

Zero of the ten inputs were rejected. None were archived.

Citations, not extra catalog records:

- penpot/penpot-mcp: archived, 532 stars, pushed 2026-03-19. Fails the star gate, the recency gate, and the archived gate. Current docs: https://help.penpot.app/mcp/. The remote server URL contains a user token and is not stored.
- remotion-dev/skills: 5,614 stars, commit 2026-10-22, “Update template”. It would pass the gate. It is the official skills repo and stays inside the Remotion record. No LICENSE file (GitHub 404). Remotion MCP docs mark the MCP deprecated (`needs_review`, so it does not light the MCP badge).

## Placement

All nine new records are in Repos, unfeatured, `sectionTypes` empty, `reviewBeforeInstalling` true, `connectionTested` false. Categories include `design`. Video & motion: video-shotcraft, hyperframes, remotion, lemo-opuscar. UI UX Pro Max is also Design context and Agent skills. Penpot is also Design systems. Lemo-Opuscar is also Prompts and Agent skills. Agent skills also includes img2threejs, video-shotcraft, hyperframes, remotion, and diagram-design. MCP for Blender is Repos only.

Catalog count: 127 to 136. Featured order remains Bassline, Mobbin, Refero. Live https://agentswipefile.com/catalog.json on 2026-10-24 was 109 records (`updatedAt` 2026-10-22) and a subset of local. Local was not replaced.

## Left not established or needs review

- `connectionTested` is false on every new and updated connector.
- HyperFrames MCP: `not_established`. A GitHub topic named mcp is not a documented server.
- Remotion MCP: `needs_review` (deprecated).
- Remotion skills repository license: not established.
- UI UX Pro Max premium price: unknown. README counts and uupm.cc counts disagree and were not audited.
- Penpot storage and history figures: not bound to plan names. API reference was not page-audited (`freeAccess` null).
- img2threejs sponsor links are not plans. The WebGL gallery at img2threejs.io was not captured; the preview is the GitHub page.
- video-shotcraft shot counts disagree across the gallery, README, and GitHub description. Audio licenses and a company Remotion license were not decided.
- HyperFrames Studio, HeyGen media, and Lambda prices: unknown. `paidPlansAvailable` omitted.
- Diagram Design hosted-agent retention beyond the 2026-10-01 privacy note: not established.

## Checks

`pip install -r requirements.txt` was already satisfied. Then `npm run build` and `npm run check` passed: 172 HTML pages, 136 resources, internal links, JSON-LD, outbound attribution, schema/sitemap, skill matching (10), pricing (4), discovery (8), search, analytics, and UI actions. `python3 scripts/test_expansion.py` passed (9). Fixed-count tests were extended by the nine additions. Incumbent equality checks were not weakened.

Local preview at http://127.0.0.1:8765. Headless screenshots: Repos at 1280 and 390px (26 resources, rail and cards hold), Penpot (Review before installing, Professional $0, Unlimited $7, Enterprise $25, Private Server $50k), Remotion (free license for eligible teams plus Automators, Creators, and Enterprise), MCP for Blender (free addon and paid plans). Search and filter behavior was checked through the built-page tests. A GUI click-through of the search box was not driven.

Netlify deploy preview: https://deploy-preview-6--agentswipefile.netlify.app. The first attempt failed (https://app.netlify.com/projects/agentswipefile/deploys/6add17474fa3fb286d2025b5). The following deploy succeeded (https://app.netlify.com/projects/agentswipefile/deploys/6add177a1852fc13c5e9bce3). The preview catalog has 136 records, including the nine new slugs, and the Repos, Penpot, Impeccable, and Remotion pages return 200. PR #5's own preview had failed earlier (https://app.netlify.com/projects/agentswipefile/deploys/6adbd617678bb29646d66985).

## Rollback

Revert this pull request. Do not revert PR #5 with it. Impeccable’s URL does not change. Restoring the parent of this batch returns the catalog to 127 records and drops the nine slugs, their icons, screenshots, and review-file rows.
