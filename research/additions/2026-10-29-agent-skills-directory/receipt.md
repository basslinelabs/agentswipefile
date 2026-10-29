# Receipt: agent skills directory guide

Prepared locally on 2026-10-29. No catalog records added or edited. No production deploy.

## Page

`/guides/agent-skills-directory/` is generated at build time from the current `data/resources.json`. The order is a job grouping, not a rank. Search volumes are not on the page.

## Catalog records used

skills-sh, awesome-agent-skills, awesome-copilot, anthropic-skills, marketing-skills, ui-skills, impeccable, taste-skill, ui-ux-pro-max, awesome-claude-code, awesome-claude-code-subagents, awesome-mcp-servers, inspo-mcp, claude-cookbooks.

Claude Cookbooks stays in its own group because its limitation says the record does not treat the cookbook as a skill marketplace. Inspo MCP stays out of the MCP list group because it is one documented design server.

## Checks

`npm run build`, then `npm run check` (check_site, check_schema, test_skill_matching, test_pricing, test_discovery, test_landing_pages, test_search, test_analytics, test_ui_actions). All passed. Desktop 1440 and mobile 390 screenshots were taken from the built page in headless Chrome.
