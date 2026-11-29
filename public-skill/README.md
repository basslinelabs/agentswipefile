# Agent Swipe File

![Agent Swipe File. Good references. Better starting points.](assets/agent-swipe-file-banner.png)

Find a reference library for the work in front of you: ads, emails, SMS, landing pages, app UI, prompts, or a design system.

Website: [agentswipefile.com](https://agentswipefile.com)

This skill reads the public directory, asks a short intake, and returns three to five libraries with a reason, a way in, and a first prompt. It does not list tools whose job is to generate video, images, music, voice, or code. No account, API key, or MCP server is required to use the skill. A listed library may have its own access requirements.

## Install

Download the folder or the site zip, unzip it, and copy `skills/agentswipefile` into the skills directory your agent reads.

Claude Code, from the unzipped folder:

```bash
mkdir -p ~/.claude/skills
cp -R skills/agentswipefile ~/.claude/skills/agentswipefile
```

Codex:

```bash
mkdir -p ~/.codex/skills
cp -R skills/agentswipefile ~/.codex/skills/agentswipefile
```

Other agents can read `skills/agentswipefile/SKILL.md` directly. Invocation is commonly `/agentswipefile` or `$agentswipefile`.

The skill page, with the same commands and two sample shortlists: [agentswipefile.com/skill](https://agentswipefile.com/skill/)

## What it does

1. Asks only what your message left out: brand, audience, channel, goal, budget, which agent you use, and what you will do with the references.
2. Reads the live catalog and maps those answers onto collection, asset type, access, MCP or API, and free or paid.
3. Returns 3–5 libraries. Each row says why it fits, how to open it, and a first prompt. Directory links use `utm_source=skill&utm_medium=agent&utm_campaign=public_skill`.
4. Remembers the profile in your agent's memory or in a local `agentswipefile-profile.md` you control. It updates that note when you save or reject a library. It does not send your answers anywhere.

Examples:

```text
/agentswipefile I run a DTC skincare brand. Find TikTok ad references I can study before writing hooks.
/agentswipefile Landing page references for a local plumbing company. Free if possible.
/agentswipefile SaaS onboarding UI patterns my Cursor workflow can browse. No MCP.
```

## Public entry points

```bash
python3 skills/agentswipefile/scripts/find_resources.py --query "tiktok hooks" --asset ads --limit 5
python3 skills/agentswipefile/scripts/find_resources.py --collection product-ui --asset apps --limit 5
python3 skills/agentswipefile/scripts/find_resources.py --asset emails --free --limit 5
```

- [Structured catalog](https://agentswipefile.com/catalog.json)
- [Agent index](https://agentswipefile.com/llms.txt)
- [Skill page](https://agentswipefile.com/skill/)
- [Human and agent guide](https://agentswipefile.com/for-agents/)
- Resource Markdown: `https://agentswipefile.com/resources/{slug}.md`

The helper uses the Python standard library. It sends public GET requests to agentswipefile.com and does not send the user's task. Matching happens locally. If the live catalog is unavailable, say so. A `--catalog-file` is a saved catalog, and the reply should name its date.

## Read the plan before you quote it

A free flag can be a limited preview. It does not mean the full library, MCP, API, or plugin is free. Read `workflow.pricing` on the live record. If a price or connector is missing, the skill says unknown.

The skill does not install tools, connect accounts, or spend money.

## License

The original skill instructions and helper code are MIT licensed. Linked vendor content, trademarks, screenshots, and product libraries retain their own rights. No vendor content is bundled in this repository.
