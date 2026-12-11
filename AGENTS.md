# AgentSwipeFile: agent notes

- Canonical source: https://github.com/basslinelabs/agentswipefile (private). The old local folder /Users/ramonchanco/Repos/AgentSwipeFile is a working copy of this repo.
- To add or update resources, follow `.cursor/skills/agentswipefile-add/SKILL.md` and its references.
- Work on a branch and open a pull request. Never push to `main` directly; merging to `main` is Ramon's release approval.
- Netlify site: agentswipefile (agentswipefile.com). Build `npm run build`, publish `dist`.

## Copy and UI rules

Follow these on every page, template, and public field. The cited rulebook, with the UI tells and the pre-ship checklist, is `docs/anti-slop-rulebook.md`.

1. A human page answers five things: what it is, who it is best for, price or access, one caveat at most, and the link. Everything else is collapsed or lives in the .md and JSON twins.
2. One caveat per resource, 100 characters or less, in the caveat key: a usage restriction or access gate the reader would otherwise trip over.
3. The review process never reaches a page, a prompt or a data field that renders: no "opened", "reviewed", "inspected", "sampled N posts", no sample URLs from the review (this includes limitations, agentPrompt, starter prompts, editorialNote).
4. No dated counts or live stats ("16,969 posts on December 11"). Numbers that go stale stay in research/ and PR notes.
5. No rate limits, quotas, result-page sizes or request caps on human pages; they belong in integrations[].requirements for agents (md and JSON).
6. No hedges and no "still unknown" lists: state the fact, blank the cell, or cut (already in the skill, now enforced by the check).
7. Front-load: the first six words carry the point; sentences of 20 words or fewer; paragraphs of two sentences or fewer.
8. One idea per block; a second idea becomes a second block or goes behind a Details.
9. Say a repeated caveat once on the page (or in Terms), never per section or per record.
10. No eyebrow labels and no boilerplate that repeats on every page ("Confirm billing…", "Use the reference. Keep the work yours.").
11. Proposed length caps: description 120 characters; bestFor 3 items of 60 characters; editorialNote 1 sentence (160 characters); pricing.summary 1 sentence (140 characters); agentPrompt 90 words; each starter prompt 70 words (today editorialNote averages 25 words, max 73; pricing.summary averages 24, max 93).
12. Disclose, do not delete, what an evaluator may need: put it in a Details titled by the decision it supports ("Pricing, access and clients").
13. When a reviewer finds a detail worth keeping that fails these rules, it goes in research/additions/<run-id>/ or the PR description, not the record's public fields.
14. `scripts/check_copy.py` runs inside `npm run check`. It flags a month-name or ISO date outside `<time>` in built resource HTML; "N results", "N requests", "per minute", or "a day" in resource HTML; "opened", "sampled", "reviewed", or "this review" in public fields; any sentence repeated on more than 3 built pages; an em dash in visible copy; and eyebrow markup. `STRICT = False` prints a count per rule and exits 0. The data-cleanup PR sets `STRICT = True`. Do not weaken the check to clear a warning.
