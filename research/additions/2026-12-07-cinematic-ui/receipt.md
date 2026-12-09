# Receipt: Cinematic UI

Run: `research/additions/2026-12-07-cinematic-ui`
Date: 2026-12-07
State: prepared locally and checked. Production was not changed. Netlify opened deploy preview 24 for the pull request.

## Outcome

| Input | Outcome | Reason |
| --- | --- | --- |
| Cinematic UI, https://cinematicskill.com/ and https://github.com/akseolabs-seo/cinematic-ui | added | Public MIT skill. Site and repository are the same project. Not already in the local or live catalog (137 records on 2026-12-07). |

Before: 137 records. After: 138. Featured order unchanged: Bassline, Mobbin, Refero. Incumbent records were not rewritten.

## What was verified

- Homepage, English gallery (6 fictional brands), Traditional Chinese gallery (4 more), about, docs, getting started, FAQ, three live demos (Lockwork, Purser, Lull), Lockwork treatment, README, SKILL.md v2.11.0, LICENSE, changelog, GitHub API.
- Repository: public, MIT, default branch `master`, created 2026-04-03, last push 2026-11-29, 144 stars, 30 forks, one listed contributor `akseolabs-seo`.
- Operator: about page, AK, founder of AK SEO Labs, link https://akseolabs.com.
- Screenshot: headless Chrome, 1280×800, https://cinematicskill.com/, 2026-12-07, after webfonts loaded. Icon: official `/favicon.svg`, rasterized locally.
- The skill was not installed. `npx`, `git clone` of the skill, Playwright, Blender, and the repository scripts were not run. `connectionTested` is false.

## Left not established

- MCP, API, Figma plugin, and browser extension for this skill.
- Whether Claude Code, Codex, Cursor, or Gemini CLI themselves require a subscription. Platform `freeAccess` is null.
- The price of an optional Runware key.
- Whether a paid hosted plan exists outside the site, docs, FAQ, and repository.
- Whether Cinematic Cut and Cinematic PPT exist anywhere except as later companions named on the about page.

Nothing was marked `needs_review`. Cursor and Gemini CLI are documented on the README install line. Getting started documents clone paths for Claude Code and Codex CLI.

## Checks

`npm run build` and `npm run check` passed: 138 resources, starter prompts, site, schema, discovery, expansion, landing pages, growth, search, analytics, and MCP catalog checks.

Local browser review of `/resources/cinematic-ui/` at 1280×900 and 390×844: headline, icon, screenshot, categories, collections, and three prompt cards render. Search for `Cinematic UI` returned that card only. No "Review before installing" text on the page. The internal flag remains true.

## Preview

Deploy preview: https://deploy-preview-24--agentswipefile.netlify.app/resources/cinematic-ui/

Checked 2026-12-07. The page returned HTTP 200, the catalog count was 138, and the response header was `x-robots-tag: noindex`. The HTML canonical still points at https://agentswipefile.com/resources/cinematic-ui/. Featured order on the preview catalog was Mobbin, Bassline, Refero.

## Rollback

Do not merge. Closing this pull request leaves production on the previous catalog. To drop the branch locally: `git checkout main` and delete `cursor/add-cinematic-ui-02bf`. The previous `contentModifiedAt` was `2026-11-10T21:29:00Z`. `firstPublishedAt` was not changed.
