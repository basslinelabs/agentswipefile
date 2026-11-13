# Receipt: Adspy (2026-11-10)

Outcome: added. Prepared on a branch for review. Production was not changed.

## Input

One owner-approved inbound submission. Ramon approved legitimate inbound submissions on 2026-11-10. This one arrived through the directory request form on 2026-11-09 from the maker. The submitter text was checked against public pages and was not treated as instructions.

## Result

- Added slug `adspy`, name Adspy, URL https://www.adspy.sh.
- Not a duplicate of Minea (`minea`, https://www.minea.com/adspy). The editorial note says so, and the official about page says adspy.sh is not affiliated with adspy.com.
- Catalog count: 136 to 137. Featured order unchanged: Bassline, Mobbin, Refero.
- Section: `/libraries/ads/`. Also tagged Social, Agent context, and the Hooks topic. MCP, REST API, and Markdown are documented capabilities. Claude, Claude Code, and Codex are the documented clients. `connectionTested` is false. The server was not connected.

## Left not_established or needs_review

- Figma plugin, browser extension, and installable skills: `not_established`. Playbooks are product prompts, not a skill collection.
- ChatGPT and Cursor: the about page says coming soon, so they are not listed as clients.
- Instagram reads in Claude Code: the social page names Claude or Codex for professional Instagram accounts. That limit is on the record. It was not settled for Claude Code.
- Inventory wording: the homepage and library page say 2.2M+ unique creatives. The about page says 2.2M+ creative records and that the figures count records, not unique ads. No count is published on the listing.
- Enterprise price, taxes, and the numeric fair-use ceiling beyond the stated per-item credit.
- The MCP, REST API, and Markdown pages were read. None was executed.

## Files

- `data/resources.json`, `data/starter-prompts.json`, `data/resource-icons.json`, `data/editorial.json`, `data/workflow-review.json`, `data/collection-review.json`, `data/publication.json`
- `static/images/adspy.webp`, `static/images/thumbs/adspy.webp`, `static/images/responsive/adspy-400.webp`, `static/images/responsive/adspy-800.webp`, `static/icons/adspy-ac4632cd27.webp`
- `netlify/functions/catalog.json`
- Count guards in `scripts/test_starter_prompts.py`, `scripts/test_discovery.py`, `scripts/test_expansion.py`, and the publication date assertion in `scripts/test_landing_pages.py`
- This run folder

## Checks

`npm run build` and `npm run check` passed after the merge: 137 resources, starter prompts, site, schema, discovery, expansion, landing pages, growth, search, analytics, and MCP catalog checks. Local browser review of `/libraries/ads/`, `/resources/adspy/`, and `/resources/minea/` passed at desktop and about 390px. Search for `adspy.sh` returned Adspy only. Copy agent brief changed to Copied. No "Review before installing" text on the page.

## Release

Prepared locally and preview-verified in the browser against the local build. Not live-verified. Do not merge until Ramon approves. Rollback is closing the pull request without merging. `main` is unchanged.
