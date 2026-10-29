# Agent Swipe File

Canonical local project: `/Users/ramonchanco/Repos/AgentSwipeFile`. The earlier Documents workspace was copied intact as a backup on October 21, 2026. Continue new work in Repos.

Brand library: https://agentswipefile.com/brand/

Brand kit source and visual board: `branding/brand-kit/index.html`. Rebuild kit with `python3 scripts/make_brand_vectors.py`, `python3 scripts/make_brand_kit.py`, `node scripts/export_brand_kit.mjs`, then `python3 scripts/package_brand_kit.py`. The export script uses the bundled Sharp runtime path.

Published site: https://agentswipefile.com

Netlify fallback: https://agentswipefile.netlify.app

Last deploy trigger: 2026-10-29

Purchased primary domain: https://agentswipefile.com (DNS and managed HTTPS verified).

Public skill: https://github.com/ramon-chanco/agentswipefile-skill

Skill page: https://agentswipefile.com/skill/

A curated directory of creative reference libraries for people and AI agents. The launch contains 66 resources across 10 asset categories, 66 resource Markdown exports, a public JSON catalog, two starter briefs, and three original field guides. Bassline appears first as a featured resource.

## Editorial sources

The collection starts with the user's Notion inspiration library. Additional resources came from focused X discovery using ScrapeCreators, last30days research, and category gap research. Firecrawl supplied public-page evidence and preview captures. Summaries, practical notes, and research prompts are original editorial copy. Vendor-documented access is labeled separately from integrations actually tested.

Private Notion exports, scrape snapshots, exclusion notes, discovery receipts, and deployment receipts stay outside the publish directory. Two unavailable resources remain in the research backlog; Godly was merged into its redirect destination, Recent.design.

## Maintain the catalog

- Edit `data/editorial.json` for curated positioning and practical notes.
- `scripts/enrich_catalog.py` combines those notes with cached source evidence into `data/resources.json`.
- `scripts/compile_workflows.py` merges source judgments and `data/workflow-review.json` into each workflow profile.
- `scripts/build.py` generates HTML, Markdown, JSON, sitemap, and robots files from that catalog.
- Brand direction and research synthesis live in `docs/brand-strategy.md`.

```sh
npm run build
npm run check
npm run dev
```

## Agent catalog and read-only MCP

The build writes these from `data/resources.json`:

- `/llms.txt` and `/llms-full.txt`
- `/api/resources.json` and `/api/categories.json`
- `/feed.xml`
- `/agents/`, `/badges/`, `/packs/dtc-ugc-ad-stack/`
- `netlify/functions/catalog.json`, which the MCP function imports

`netlify.toml` sets the functions directory to `netlify/functions`. `/mcp` is a rewrite to that function, added in the generated `_redirects` file. The server is read-only Streamable HTTP, with no auth and no outbound requests. Tool `limit` values above 25 are capped at 25.

Set `BEEHIIV_EMBED_URL` to the publication’s https subscribe-form action before building if the weekly email form should appear. Leave it unset to show the RSS link instead. A rebuild is required after changing it.

Test the MCP server locally after a build:

```sh
node scripts/mcp-local.mjs
```

That listens at `http://127.0.0.1:4174/mcp`. `npm run dev` serves the static site only. Client configs for Claude Code, Cursor, and Claude Desktop are on `/agents/`. `server.json` is registry-style metadata and is not published to a registry.

Python 3 is required for building. The checker uses BeautifulSoup; enrichment and social artwork use Pillow. The deployed site has no runtime package dependencies.

For a clean local release outside a synced Documents folder:

```sh
BUILD_DIR=/private/tmp/agentswipefile-release npm run build
BUILD_DIR=/private/tmp/agentswipefile-release npm run check
netlify deploy --dir /private/tmp/agentswipefile-release --site dda58790-b835-43e6-acff-dab89a38211a --no-build --json
# Wait for the preview to be ready, verify it, then promote that exact deploy ID.
netlify api restoreSiteDeploy --data '{"site_id":"dda58790-b835-43e6-acff-dab89a38211a","deploy_id":"VERIFIED_DEPLOY_ID"}'
```

`BUILD_DIR` is a disposable generated directory. The builder replaces its contents. Deploy only the generated output, never the workspace root.

## Hosting and contact routing

Netlify site ID: `dda58790-b835-43e6-acff-dab89a38211a`.

Sponsorship, corrections/removal, and suggestions use Netlify Forms with a private email notification hook. The recipient is configured in Netlify and is absent from public HTML, JavaScript, JSON, and Markdown. A labeled sponsorship test reached the thank-you page, appeared in Netlify submissions, and delivered its notification to the configured inbox on October 21, 2026. The other two forms are registered and share that notification hook.

All outbound resource links include `utm_source=agentswipefile`. Saved resources use browser-local storage. No visitor analytics tracker was installed at launch.

## Domain connection

The domain has been purchased, attached as primary in Netlify, and added as the build default. `www.agentswipefile.com` is an alias. GoDaddy DNS must retain only `75.2.60.5` for the apex A record. See `docs/domain-setup.md` for exact entries and the outstanding parking-record cleanup. The agent skill uses agentswipefile.com and includes a first-party Netlify fallback during this transition.

## Launch verification

- 91 HTML documents, 89 indexable URLs, 66 resource Markdown exports.
- All internal links/assets, required page metadata, JSON-LD syntax, referral parameters, and public-data boundaries pass the release checker.
- Live desktop and 390px mobile views checked; 66 resource cards load, no broken preview images or horizontal overflow observed.
- Search, empty results, saved resources, and copy-brief behavior tested.
- Firecrawl extracted the published Foreplay resource page, its research brief, source/access notes, and tracked links.
- Public agent entry points: `/for-agents/`, `/catalog.json`, `/llms.txt`, and `/resources/{slug}.md`.
- Live preview capture: `docs/screenshots/live-desktop.jpg`.

Source review and schema make the site crawlable; search indexing, rankings, and AI citations are not guaranteed. Resource pricing and integration documentation should be rechecked periodically.

## Workflow and skill release

All 66 profiles now include workflow capabilities, supported platforms, scoped vendor integrations, pricing evidence, known plan allowances and practical limits in HTML, Markdown and catalog schema 2.0. There are 35 documented capability entries and 20 profiles with specific reviewed plans. Unknown attributes stay explicit. A free library does not imply a free connector.

The public skill package has no authentication requirements or paid runtime dependencies. Five behavioral checks cover free plugin access, free-preview versus paid-MCP distinctions, gallery examples versus platform support, parent-product integration scope, and placement-independent matching. Anonymous live testing returned Email Love for a free email-library/Figma-plugin requirement.

Jev completed 140 auditable calls for $0.03877629 of the approved $5 OpenRouter budget, with no uncertain charges. The shared ledger and receipts are private under `research/jev-workflows/`. The 66 classifications were checked against source scope; manual editorial reviews prevent common false integration or pricing claims.

The active handmade poster and photographic paper texture are documented in `docs/paper-brand-assets.md`. Earlier glass-card artwork is retained as historical provenance in `docs/brand-assets.md`.

## Studio Index release

The October 21 redesign uses a three-pane catalog and an inline mobile inspector. Complete resource facts and the public skill are preserved. See `docs/studio-index-release.md`, `DESIGN.md`, and `.impeccable/design.json` for verification and design-system details. `npm run check` covers page/link/privacy checks, semantic schema and catalog fidelity, and agent-skill matching.


## Paper Archive release

The latest user-approved identity applies ivory paper, pastel source stocks, cobalt Y2K lettering, the original brand graphic and a new orbital-star wordmark across the site. The Studio Index browsing structure, all 66 resource records and the public skill remain intact. See `docs/paper-archive-release.md` for deployment and verification receipts, `DESIGN.md` for the active system, and `docs/paper-brand-assets.md` for asset provenance.


## Quiet Archive refinement and schema audit

The latest release replaces the wrinkled page field with light beige fine grain, unifies resource-card colors and adds reviewed, color-coded asset tags. Resource Article schema uses each source screenshot and avoids unnecessary third-party free-access/paywall classification. See `docs/calm-schema-release.md`, `docs/calm-design-audit.md` and `docs/calm-brand-assets.md` for the current release, audit and asset provenance.


## SEO and schema audit, October 21, 2026

See `docs/seo-audit-2026-10-21.md` and `docs/seo-url-inventory.csv`. The audit covers all 10 categories and 66 resources in a rendered browser, plus all 90 indexable URLs over HTTP. `scripts/audit_seo.py --label NAME` records a live crawl under research/seo-NAME; it does not submit forms or mutate Search Console.

Pillow is now used at build time for exact source image dimensions. Responsive derivatives and WOFF2 files are generated with `scripts/optimize_assets.py` (Pillow, fontTools and Brotli), while original media and licensed TTFs are retained. The deployed site still has no runtime package dependencies.

The homepage Google verification tag is intentionally persistent. Removing it can revoke the verified Search Console ownership. XML and byte-identical gzip sitemaps are emitted from the actual canonical indexable routes with the recorded content modification timestamp. Robots advertises the compressed sitemap; the original XML remains available. Markdown exports include HTTP canonicals to their HTML resource guides.
