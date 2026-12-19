# Receipt: Do agent skills help guide

Added `/guides/do-agent-skills-help/` on 2026-12-19. No catalog records were added or edited. RELAI and agent-eval-loop are mentioned only in the guide.

## Verification

`npm run build` passed. `npm run check` passed. Copy check STRICT counts were all 0: dates_outside_time, stale_counts, process_words, repeated_sentences, em_dashes, eyebrows.

Schema check reported 18 guides. `llms-full.txt` stayed one line per catalog resource (141). The guide is on the field notes index, in the sitemap, and in `llms.txt`.

Local browser check covered the guide at 1280px and 390px, the guides index, and the agent skills directory cross-link. The comparison table scrolls inside its wrapper on mobile.

## Rollback

Do not merge. Closing the pull request leaves production on main. To drop the branch locally: `git checkout main` and delete `cursor/do-agent-skills-help-4aec`.
