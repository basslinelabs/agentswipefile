# Receipt: UGC Formats

Run: `research/additions/2026-12-11-ugcformats`
Date: 2026-12-11
State: prepared locally and checked. Production was not changed.

## Outcome

| Input | Outcome | Reason |
| --- | --- | --- |
| https://www.ugcformats.com/ | added | Official name is UGC Formats. Apex host redirects to www. Not in the current catalog or the live catalog of 139 records on 2026-12-11. |

Before: 139 records. After: 140. Featured order unchanged: Mobbin, Bassline, Refero. Incumbent records were not rewritten.

Sections: UGC, Social, and Agent context. Topics: Hooks and Video & motion. Collection: Agent skills. No website-section coverage.

## What was verified

- Homepage, connect page, terms, privacy, hooks, styles, brands, tools, three posts, llms.txt, and the public list API.
- Homepage counts on 2026-12-11: 16,969 posts, 11,133 videos, 5,836 carousels, 394 brands, 15,140 creators.
- Samples: Ultimate Guitar TikTok tutorial, Bath & Body Works photo carousel, Whatnot Instagram reel marked Paid partnership. The tutorial hook page and the Canva brand page were also opened.
- Screenshot: headless Chrome, 1280×800, https://www.ugcformats.com/, 2026-12-11. Icon: official `/icon.svg`, rasterized locally.
- The skill was not installed. The MCP server was not connected. The format report and hook generator were not submitted. `connectionTested` is false.

## Left not established

- Figma plugin and browser extension.
- Whether a paid plan exists outside the site, terms, privacy policy, connect page, and llms.txt. A guessed `/pricing` URL returned 404 and is not an official page.
- Whether the free account or the 100-post daily cap expires.
- Subscriptions for Claude, ChatGPT developer mode, Cursor, Claude Code, VS Code, Codex, and Gemini CLI.
- Windsurf as a client with its own setup steps. It is named only as an example of another app.

Nothing was marked `needs_review`.

## Checks

`npm run build` and `npm run check` passed: 140 resources, starter prompts, site, schema, discovery, expansion, landing pages, growth, search, analytics, and MCP catalog checks.

Local review of `/resources/ugc-formats/` at 1280×900 and 390×844: headline, icon, screenshot, UGC / Social / Agent context, Agent skills, and the three prompt titles render. No "Review before installing" text on the page. The internal flag remains true. The UGC library page includes the card.

## Preview

Deploy preview: https://deploy-preview-29--agentswipefile.netlify.app/resources/ugc-formats/

Checked 2026-12-11. The page returned HTTP 200, the catalog count was 140, and the response header was `x-robots-tag: noindex`. Featured order on the preview catalog was Mobbin, Bassline, Refero. Netlify checks on the pull request completed successfully. Production was not changed.

## Rollback

Do not merge. Closing this pull request leaves production on the previous catalog. To drop the branch locally: `git checkout main` and delete `cursor/add-ugc-formats-03e8`. The previous `contentModifiedAt` was `2026-12-09T17:10:55Z`. `firstPublishedAt` was not changed.
