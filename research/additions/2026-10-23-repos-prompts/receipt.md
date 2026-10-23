# Receipt: 2026-10-23 repos and prompts batch

Prepared locally. Production was not changed. Netlify is not linked to this repo, so there is no deploy preview. `netlify.toml` was not edited. `publish_skill.py` was not run.

## Owner decisions applied on this branch

1. **Prompts rename — kept.** The collection label stays Prompts. It is not reverted to Prompt libraries.
2. **Impeccable — site only.** Catalog URL remains `https://impeccable.style/`. The secondary GitHub access row was removed. The copied agent brief no longer includes the repository URL. The Roll API's visitor link now opens the site docs. README and license URLs remain as evidence citations for the tool list and Apache-2.0 license, so the "works with" chips and "Check official plans" still open those files.
3. **taste-skill — repository only.** Catalog URL is `https://github.com/leonxlnx/taste-skill`. Every `tasteskill.dev` link was removed from the record. The public preview is a capture of that GitHub page. Cursor was removed from documented clients because the README reviewed on 2026-10-23 names Claude Code and Codex, and the only Cursor citation was the product website.

Baseline catalog: 109 records. Result: 112. Incumbent slug order preserved. Featured order unchanged (Mobbin, Bassline, Refero). `prompts-chat` stays in its existing position. The three new records are appended.

Run folder: `research/additions/2026-10-23-repos-prompts/`.

## Per-input outcome

1. **awesome-mcp-servers — added.** `https://github.com/punkpeye/awesome-mcp-servers` was not in the catalog. Slug `awesome-mcp-servers`. Collection `repos` only. Subcategory `agent-skills` (tool directory). Not added to the agent-skills collection, which is for installable skills or a skill directory. Tagged review before installing.
2. **Impeccable — added.** `https://impeccable.style/` and `https://github.com/pbakaus/impeccable` are the same project. Slug `impeccable`. Collections `repos` and `agent-skills`. Tagged review before installing. The only catalog link is `https://impeccable.style/`. The GitHub access row was removed.
3. **taste-skill — added.** Slug `taste-skill`. Collections `repos` and `agent-skills`. Tagged review before installing. Catalog URL is `https://github.com/leonxlnx/taste-skill`. The record does not link the product website.
4. **prompts.chat — updated, not duplicated.** Slug `prompts-chat` and URL `https://prompts.chat/` were already in collection `prompts` (formerly labeled Prompt libraries). Former name Awesome ChatGPT Prompts is on the GitHub description and the homepage. The record was updated in place. The collection label is now Prompts. Not tagged review before installing.

Rejected: none. Deferred: none. Scout files (`approved-github-15.csv`, `video-baseline.md`, `candidates.csv`) were leads only. No other repository from those notes was added.

## Facts re-verified 2026-10-23

| Resource | Stars | License | Maintainer evidence | Latest commit |
| --- | --- | --- | --- | --- |
| awesome-mcp-servers | 96,792 | MIT. Copyright 2024 Frank Fiegel (frank@glama.ai) | GitHub owner `punkpeye`. Commit `18af7132` git author is Frank Fiegel with that email, GitHub author login `punkpeye` | 2026-10-23T18:40:31Z |
| Impeccable | 85,415 | Apache-2.0 | GitHub owner `pbakaus`. Site and README name Paul Bakaus | 2026-10-23T18:42:22Z, github-actions[bot], "Sync generated provider output" |
| taste-skill | 101,548 | MIT. Copyright 2026 Leonxlnx | GitHub owner `Leonxlnx`. Commit `6010f91a` git author name Leon Lin | 2026-10-20T18:38:06Z |
| prompts.chat | 174,209 | Dual: code/site MIT (Fatih Kadir Akin and contributors); prompt data CC0. GitHub license API `NOASSERTION` | GitHub owner `f`. Homepage `https://prompts.chat` | 2026-10-23T03:17:24Z, thanos0000-star |

`connectionTested` is false on every new or updated integration and platform. No installer, skill script, MCP call, or API call was run.

## Fields left unknown, not_established, or needs_review

- **prompts.chat paid badge:** interface copy on the terms and support pages says "Verified Supporter", `$$9.99/month`, and "Subscribe for $9.99/month to keep the community running, get a verified badge, and see your name on the wall. Cancel anytime." Adjacent copy says premium features are coming soon and does not name them. Visible terms prose separately says verification is administrator discretion for quality contributors, with no strict criteria and no price. Those two uses of "verified" were not reconciled. Checkout was not completed. Currency code is not stated. GitHub Sponsors tiers, including a public $800/month tier, are a different product and were not treated as the badge price.
- **Impeccable and Taste Skill `paidPlansAvailable`:** omitted. No subscription price was found on the pages reviewed. That does not prove no paid plan exists. Client subscriptions for named coding tools are unknown. Taste Skill GitHub Sponsors tier prices were not reviewed.
- **Impeccable browser extension:** `needs_review`. The README mentions one. No store listing was opened.
- **Impeccable roll API:** documented from the README and not called. `freeAccess` null.
- **taste-skill skill inventory:** GitHub `/skills` returned only `taste-skill`. The README says `design-taste-frontend` remains and other skills moved. The website still links extra skill paths. Those paths were not confirmed.
- **awesome-mcp-servers:** README saved excerpt is the first 80KB, not a full inventory. Licenses and safety of listed servers were not reviewed. Glama pricing was not reviewed. The icon is the GitHub owner avatar because the repository root has no logo file.
- **MCP/API/Figma/browser/markdown** stay `not_established` where the table above does not mark them documented.

## Taxonomy

`data/collections.json` gained `repos` (agents group, before prompts). The existing `prompts` collection label changed from "Prompt libraries" to "Prompts". Its definition was not rewritten. Navigation under "For your agent" now includes Repos (3) and Prompts (6). Homepage collection-link count follows `len(collections.json)` (10). Public skill version 1.3.0 → 1.4.0. `python3 scripts/package_skill.py` refreshed the site mirror and zip.

## Checks

`npm run build` and `npm run check` passed again after the owner-decision edits. `python3 scripts/test_expansion.py` passed (9 tests). Discovery: 6. Pricing: 4. Skill matching: 10. Search, analytics, and clipboard checks passed.

Local server: `http://127.0.0.1:4173`. Desktop about 1440px wide and mobile about 390px wide. Impeccable and Taste Skill card and detail screenshots were refreshed, as was the Repos section. Impeccable's detail host is impeccable.style. Taste Skill's detail host is github.com, and the built page contains no tasteskill.dev.

## Rollback

Do not merge this pull request. To drop the change, close the PR or revert the branch. Production `https://agentswipefile.com` was not deployed.

## Owner decisions

Applied: Prompts label kept. Impeccable catalog link is only the site. taste-skill catalog link is only the GitHub repository.

Still open:

- Awesome MCP Servers stays out of the agent-skills collection.
- prompts.chat paid Verified Supporter badge versus the terms' unpaid admin verified status.
- Whether `reviewBeforeInstalling` should be added to the public catalog allowlist.
- Impeccable "works with" chips and "Check official plans" still cite the README and LICENSE. Say if those evidence links should also be removed.
- Merging to `main` remains Ramon's release approval. Netlify was not changed.
