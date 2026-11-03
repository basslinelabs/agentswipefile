# Receipt: Claude skills for marketing

Prepared locally on 2026-11-03. No catalog records added or edited. No production deploy. No Netlify preview: the Netlify CLI is not installed here, and this run is not allowed to sign in or deploy.

## Page

`/guides/claude-skills-for-marketing/` is generated at build time from the current `data/resources.json`. The order is a job grouping for a DTC brand team, not a rank. The supplied search volume is not on the page.

The catalog has one record whose description is marketing instructions: Marketing Skills. Clients on that record are not established. The other table rows are design skills, an email library, ad references that name Claude, an App Store skill, and product-video skills. UI Skills and Marketing MCP are named and left out of the table because a Claude client is not established.

## Catalog records in the table

marketing-skills, anthropic-skills, curated, impeccable, taste-skill, ui-ux-pro-max, email-love, before-click, gethookd, hookest, video-shotcraft, remotion, hyperframes.

Mentioned, not tabulated: ui-skills, marketing-mcp.

## Checks

`npm run build` (`python3 scripts/build.py`) and `npm run check` passed on 2026-11-03. That run includes starter prompts, site and schema checks, skill matching, pricing, discovery, landing pages, expansion, visual, growth, search, analytics, clipboard, and the read-only MCP catalog.

Desktop 1440 and mobile 390 screenshots of the built page are in `verification/`. The guides index shows the card. Marketing Skills resource page was opened; the backlink is covered by `test_landing_pages.py`.

## Catalog

`data/resources.json` sha256 `a71d6220a353e6a2c4cfa5a58d14366039559b4ff63069911512666dcf2a6c24`, 136 records, unchanged.
