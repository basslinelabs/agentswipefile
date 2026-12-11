# Receipt: Mobbin MCP setup guide

Run: 2026-11-24-mobbin-mcp. Prepared locally. Production was not deployed from this run.

## Outcome

Added `/guides/mobbin-mcp/` as the how-to page for connecting the Mobbin MCP. No catalog records were added or edited. `connectionTested` stays false. The MCP was not installed or called.

## Verification

`npm run build` and `npm run check` passed on 2026-11-24. Local preview at `http://127.0.0.1:4173/guides/mobbin-mcp/` was opened in headless Chrome at desktop and mobile widths. The Mobbin listing shows a "Set up the Mobbin MCP" section that links to the guide.

The shared editorial byline still reads Updated November 10, 2026, because that date comes from `data/publication.json`, which this branch does not change.
