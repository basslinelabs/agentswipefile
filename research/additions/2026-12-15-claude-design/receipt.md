# Receipt: Claude Design guide

Added `/guides/claude-design/` on 2026-12-15. No catalog records were added or edited. Claude Design, the Figma agent, and the Framer Agent are mentioned only in the guide.

## Verification

`npm run build` passed. `npm run check` passed. Copy check STRICT counts were all 0: dates_outside_time, stale_counts, process_words, repeated_sentences, em_dashes, eyebrows.

Local preview: `http://127.0.0.1:4173/guides/claude-design/` returned HTTP 200. A headless Chrome capture showed the TL;DR, the byline "Updated Dec 15, 2026", quick-pick cards, the comparison table with a blank Framer plans cell, the old-site checklist, and the catalog icon table.

## Rollback

Do not merge. Closing the pull request leaves production on main. To drop the branch locally: `git checkout main` and delete `cursor/claude-design-guide-0969`.
