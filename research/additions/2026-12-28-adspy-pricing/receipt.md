# Receipt: Adspy pricing correction (2026-12-28)

## Outcome

Updated the existing `adspy` listing. Catalog count stayed 141. No listing was added or removed.

## Verified facts

Sources fetched 2026-12-28:

- https://www.adspy.sh/pricing.md
- https://www.adspy.sh/pricing
- https://www.adspy.sh/
- https://www.adspy.sh/llms.txt
- https://www.adspy.sh/library
- https://www.adspy.sh/library/allbirds

- No free plan.
- Starter $19 a month, Pro $39 a month, Scale $99 a month. Enterprise is custom, billed by invoice.
- Starter, Pro, and Scale are billed monthly in US dollars.
- The first subscription starts with a 3-day free trial. A card is required.
- Public brand pages remain free to read with no account. That is a public preview, not a free plan.

## Files changed

- `data/resources.json`
- `data/starter-prompts.json`
- `data/editorial.json`
- `data/workflow-review.json`
- `data/publication.json`
- `data/page-seo.json`
- `netlify/functions/catalog.json`
- `scripts/review.py`
- `scripts/table_cells.py`
- `scripts/test_table_cells.py`

## Checks

`npm run build` and `npm run check` passed. Built Adspy page FAQ: "Adspy has a free trial. Paid plans are listed after the trial." Price cell: Free trial, Starter $19/mo, Pro $39/mo.

## Remaining

Platform rows still list Claude, Claude Code, and Codex. The expansion test pins that list. ChatGPT is named on the current Adspy pricing and homepage, and in the updated plan text, but it was not added as a platform row in this correction.
