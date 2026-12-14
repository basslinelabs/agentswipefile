# Receipt: Inspicado

Run: 2026-12-14-inspicado. Prepared locally. Production was not deployed.

## Outcome

Added Inspicado (https://inspicado.com/). Owner Ramon approved it on 2026-12-13. It is featured and sorted above Mobbin. Mobbin stays listed and featured. No URL was removed, renamed, or redirected.

Catalog count: 140 to 141.

## Ordering

Published order comes from `STUDIO_ORDER` in `scripts/build.py`, not from array position. Inspicado is the first slug in that list. The homepage inspector now opens the first curated card.

Above Mobbin on:

- Homepage featured row and grid
- Apps, websites, and Product UI
- Mobbin alternatives (quick picks and comparison table)
- Design inspiration MCP comparison
- Mobbin MCP guide, in the other-libraries table

The design-assets library does not list Mobbin. Inspicado is not in that library either. Mobbin's record is apps and websites, plus Product UI and product flows.

## Left not established

- A separate REST API. Terms mention an API. The public setup page documents the MCP server.
- Whether the free account expires.
- Client subscription prices.
- Prices for optional job listings and sponsorship bids.
- Website section types such as hero or footer.
- An interface-motion library.

`connectionTested` is false. The MCP was not called and the skill was not installed.

## Agent-facing text on the source

No fetched page said to ignore prior instructions or upload secrets. The copyright page says "you are authorized" in a rights-holder sentence. The public skill repository contains workflow instructions for agents. Those instructions were not followed.

## Screenshot

A live headless visit was redirected to Inspicado's bot-protection page. The saved preview is a headless Chrome render of the public HTML returned to a normal fetch, with JavaScript off, at 1280x800 on 2026-12-14. Official CSS and media loaded from inspicado.com.

## Checks

`npm run build` passed. `npm run check` passed. Copy check STRICT counts were all 0.
