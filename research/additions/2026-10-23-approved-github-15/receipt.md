# Receipt: 15 approved GitHub lists and prompt libraries

Prepared locally on 2026-10-23. Production was not changed. Netlify was not contacted. This branch includes `72dc70c` from `cursor/repos-prompts-batch-852b` (PR #2). Merge this pull request after PR #2.

## Outcomes

15 added. 0 updated. 0 duplicates. 0 rejected. 0 deferred. Catalog count 112 → 127.

| Resource | Outcome | Stars | Latest default-branch commit | Catalog URL |
| --- | --- | --- | --- | --- |
| Awesome Claude Code | added | 56,338 | 2026-10-23 | https://github.com/hesreallyhim/awesome-claude-code |
| Awesome Agent Skills | added | 36,223 | 2026-10-23 | https://officialskills.sh/ |
| Anthropic Skills | added | 183,257 | 2026-10-09 | https://github.com/anthropics/skills |
| Awesome-Selfhosted | added | 329,643 | 2026-10-22 | https://awesome-selfhosted.net/ |
| free-for-dev | added | 139,958 | 2026-10-23 | https://free-for.dev/ |
| Public APIs | added | 491,636 | 2026-10-21 | https://github.com/public-apis/public-apis |
| Awesome LLM Apps | added | 142,815 | 2026-10-21 | https://github.com/Shubhamsaboo/awesome-llm-apps |
| OpenAlternative | added | 6,839 | 2026-10-23 | https://openalternative.co/ |
| Awesome GitHub Copilot | added | 40,353 | 2026-10-22 | https://awesome-copilot.github.com/ |
| MCP reference servers | added | 91,520 | 2026-10-19 | https://github.com/modelcontextprotocol/servers |
| Awesome Claude Code Subagents | added | 25,974 | 2026-10-11 | https://github.com/VoltAgent/awesome-claude-code-subagents |
| OpenAI Cookbook | added | 76,779 | 2026-10-21 | https://developers.openai.com/cookbook |
| Claude Cookbooks | added | 53,705 | 2026-10-17 | https://github.com/anthropics/claude-cookbooks |
| Fabric patterns | added | 44,406 | 2026-10-23 (patterns path 2026-10-13) | https://github.com/danielmiessler/Fabric/tree/main/data/patterns |
| Raycast Prompt Explorer | added | 2,366 | 2026-10-05 | https://ray.so/prompts |

Stars and commit dates were rechecked on 2026-10-23 with `gh api`. The minimum star count in the batch is 2,366. The oldest default-branch commit is 2026-10-05. Both gates pass. `piotrkulpinski/openalternative` redirects to `piotrkulpinski/open-source-alternatives` and showed the same star count and commit.

## Placement

Repos plus Agent skills, review before installing: Awesome Claude Code, Awesome Agent Skills, Anthropic Skills, Awesome LLM Apps, Awesome GitHub Copilot.

Repos only, review before installing: Public APIs (MCP install table), MCP reference servers, Awesome Claude Code Subagents.

Repos only, no install-review tag: Awesome-Selfhosted, free-for-dev, OpenAlternative.

Prompts and Repos: OpenAI Cookbook, Claude Cookbooks, Fabric patterns. Fabric also has the install-review tag because the README documents a CLI install.

Prompts only: Raycast Prompt Explorer. The ray-so repository also contains other ray.so tools, so it is not a Repos listing.

Primary asset is context. Subcategories are agent-skills or prompts where the source supports them, otherwise empty. sectionTypes stay empty. featured stays false. Featured order is unchanged.

## Left unchanged

Awesome MCP Servers, Impeccable, Taste Skill, and prompts.chat were not edited. Impeccable remains `https://impeccable.style/`. Taste Skill remains `https://github.com/leonxlnx/taste-skill`, and that record contains no `tasteskill.dev` string. The Taste Skill icon provenance in `resource-icons.json` still cites the apple-touch file that was already saved on the parent branch.

`connectionTested` is false on every new integration and platform. Unknown prices, licenses, and capabilities stay not established.

## Files

- `data/resources.json` — 15 records appended
- `data/resource-icons.json` — 15 icon provenance entries
- `data/collection-review.json` — membership and decision lines
- `data/publication.json` — content time and evidence sentence
- `scripts/test_discovery.py`, `scripts/test_expansion.py` — counts and boundary checks
- `static/icons/`, `static/images/`, responsive variants, `research/seo-responsive-assets.json`
- `research/additions/2026-10-23-approved-github-15/` — intake, gate, sources, media, candidates, evidence, receipt

## Checks

`npm run build`, `npm run check`, and `python3 scripts/test_expansion.py` passed. See `verification/checks.txt`.

Local preview was served from `dist` at `http://127.0.0.1:4173`. Desktop and mobile screenshots are in the pull request. Access-filter clicks were not exercised; the discovery test asserts the filter options the build emits.

## Rollback

Revert this pull request. Do not revert PR #2 with it. The four parent records are byte-identical to `72dc70c` apart from collection membership that PR #2 already set.

## Open decisions

- officialskills.sh said 660 official skills; the README badge said 1497+. Both numbers are unaudited.
- Public APIs homepage on GitHub is an APILayer sponsor URL and is not the catalog link.
- theunwindai.com is not the Awesome LLM Apps catalog link.
- getdesign.md is not the subagents catalog link.
- free-for-dev has no LICENSE file in the repository root.
- Anthropic Skills mixes Apache 2.0 and source-available document skills. Claude.ai plan prices were not on the README.
- OpenAI and Claude API prices were not reviewed. The environment-variable name for an OpenAI key is intentionally absent from the catalog.
- OpenAlternative Silver is $147/month and Gold is $297/month on the advertise page. Yearly amounts and the Platinum price were outside the captured text. VoltAgent sponsor prices were not on the reviewed READMEs.
- Fabric's LICENSE copyright line names Scott Chacon and others. That line was not treated as the pattern author's copyright.
- cookbook.openai.com redirects to developers.openai.com/cookbook. anthropics/anthropic-cookbook redirects to claude-cookbooks.
- MCP reference servers are not the MCP Registry.
- Homepage payload counts and README counts were not audited file by file.
- This pull request must merge after PR #2.
