"""Personalized starter prompts, kept out of data/resources.json.

The data file is the editorial source. This module renders it onto resource
pages, Markdown, the public catalog, and the /prompts/ hub.
"""
from pathlib import Path
import html
import json
import re

import display

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data' / 'starter-prompts.json'
LISTING = 'https://agentswipefile.com/resources/{slug}/'
E = lambda value: html.escape(str(value), quote=True)
# One instruction for every starter prompt. It is not stored inside each prompt.
GUARDRAIL = "Use only facts from the source pages. Don't invent features, integrations, prices or results."
CAP_LABELS = {
    'mcp': 'MCP',
    'api': 'an API',
    'figmaPlugin': 'a Figma plugin',
    'browserExtension': 'a browser extension',
    'markdown': 'Markdown',
    'skills': 'skills',
}
INSTALL_SUBJECT = re.compile(
    r'(agent[ -]skills?|mcp servers?|subagents?|(?:cursor|claude|agent) rules?)',
    re.I,
)
INSTALL_FORM = re.compile(r'\b(collection|directory|list)\b', re.I)

def load():
    document = json.loads(DATA.read_text())
    if document.get('schemaVersion') != '1.0' or not isinstance(document.get('resources'), dict):
        raise SystemExit('starter-prompts.json must be schemaVersion 1.0 with a resources object')
    return document

def requires_install_review(resource):
    """Skill, MCP, subagent, and rule collections use a source-side paste target.

    A single documented connector is not a collection. Brand-guideline directories
    are not agent-rule collections. The record flag is authoritative when set.
    """
    if resource.get('reviewBeforeInstalling'):
        return True
    blob = f"{resource.get('kind', '')}. {resource.get('description', '')}"
    return bool(INSTALL_SUBJECT.search(blob) and INSTALL_FORM.search(blob))

def entry(slug):
    found = load()['resources'].get(slug)
    if not found:
        raise SystemExit(f'Missing starter prompts for {slug}')
    return found

def public_entry(slug):
    found = entry(slug)
    return {
        'directAnswer': found['directAnswer'],
        'intro': found['intro'],
        'instruction': GUARDRAIL,
        'prompts': found['prompts'],
    }

def prompt_body(prompt):
    """Prompt text plus the shared instruction, for the copy button."""
    return f'{display.prompt_html(prompt["prompt"])}<span hidden>{E(GUARDRAIL)}</span>'

def prompt_card(prompt, copy_id, copy_icon, heading, button_class, anchor='', compact=False):
    anchor_attr = f' id="{anchor}"' if anchor else ''
    head = (
        f'<li class="starter-card"{anchor_attr}>'
        f'<div class="starter-card-head"><{heading}>{E(prompt["title"])}</{heading}>'
        f'<button type="button" class="button button-small {button_class}" data-copy-target="{copy_id}">{copy_icon} <span data-copy-label>Copy</span></button></div>'
    )
    if compact:
        return (
            head
            + f'<details class="r-prompt"><summary>Show prompt</summary>'
            + f'<div class="starter-prompt-copy" id="{copy_id}">{prompt_body(prompt)}</div></details></li>'
        )
    return (
        head
        + f'<p class="starter-how">{E(prompt["howToUse"])}</p>'
        + f'<p class="starter-best-for">{E(prompt["bestFor"])}</p>'
        + f'<div class="starter-prompt-copy" id="{copy_id}">{prompt_body(prompt)}</div></li>'
    )

def prompt_note(found):
    return ', '.join(prompt['title'] for prompt in found['prompts'])

def section_html(resource, copy_icon):
    slug = resource['slug']
    found = entry(slug)
    category = resource['categories'][0]
    cards = []
    for index, prompt in enumerate(found['prompts'], 1):
        cards.append(prompt_card(
            prompt, f'starter-copy-{slug}-{index}', copy_icon, 'h3', 'button-dark',
            f'make-it-yours-{slug}-{index}', compact=True,
        ))
    return (
        f'<details class="r-more" id="make-it-yours">'
        f'<summary><span>3 starter prompts</span><small>{E(prompt_note(found))}</small></summary>'
        f'<div class="r-more-body">'
        f'<p class="starter-guard">{E(GUARDRAIL)}</p>'
        f'<ol class="starter-prompt-list">{"".join(cards)}</ol>'
        f'<p class="starter-more"><a href="/prompts/#{E(category)}">More {E(category)} prompts</a></p>'
        f'</div></details>'
    )

def markdown_block(resource):
    found = entry(resource['slug'])
    lines = ['## Make it yours', '', found['directAnswer'], '', GUARDRAIL, '', found['intro'], '']
    for prompt in found['prompts']:
        lines += [f'### {prompt["title"]}', '', f'Best for: {prompt["bestFor"]}', '', prompt['prompt'], '', f'How to use: {prompt["howToUse"]}', '']
    return '\n'.join(lines)

def howto(resource, site):
    slug = resource['slug']
    found = entry(slug)
    return {
        '@type': 'HowTo',
        'name': '3 starter prompts',
        'description': prompt_note(found),
        'step': [
            {
                '@type': 'HowToStep',
                'position': index,
                'name': prompt['title'],
                'text': prompt['prompt'],
                'url': f'{site}/resources/{slug}/#make-it-yours-{slug}-{index}',
            }
            for index, prompt in enumerate(found['prompts'], 1)
        ],
    }

def publish_hub(write, layout, crumb_schema, breadcrumbs, resources, categories, copy_icon, site):
    grouped = {key: [] for key in categories}
    for resource in resources:
        grouped[resource['categories'][0]].append(resource)
    jumps = ''.join(f'<a href="#{E(key)}">{E(label[0])}</a>' for key, label in categories.items())
    sections = []
    for key, label in categories.items():
        articles = []
        for resource in grouped[key]:
            found = entry(resource['slug'])
            prompts = []
            for index, prompt in enumerate(found['prompts'], 1):
                copy_id = f'hub-{resource["slug"]}-{index}'
                prompts.append(prompt_card(prompt, copy_id, copy_icon, 'h4', 'button-white'))
            articles.append(
                f'<article class="prompt-hub-resource" id="{E(key)}-{E(resource["slug"])}">'
                f'<h3><a href="/resources/{E(resource["slug"])}/#make-it-yours">{E(resource["name"])}</a></h3>'
                f'<p>{E(found["directAnswer"])}</p><p class="starter-guard">{E(GUARDRAIL)}</p><ol>{"".join(prompts)}</ol></article>'
            )
        sections.append(f'<section class="prompt-group" id="{E(key)}"><h2>{E(label[0])} prompts</h2>{"".join(articles)}</section>')
    answer = 'The fastest way to use these AI marketing prompts for your brand is to copy one, add your product and audience, and keep the answer inside what that resource listing documents.'
    content = (
        f'<p class="starter-answer" id="ai-marketing-prompts">{E(answer)}</p>'
        f'<nav class="prompt-jump" aria-label="Prompt categories">{jumps}</nav>'
        + ''.join(sections)
    )
    title = 'AI marketing prompts'
    description = 'AI marketing prompts for DTC brands and creative teams. Copy a starter prompt for every Agent Swipe File resource, grouped by ads, email, UGC, websites, apps, and agent context.'
    path = '/prompts/'
    crumb = [('Home', '/'), (title, None)]
    listing = {
        '@type': 'ItemList',
        'name': 'AI marketing prompts by category',
        'numberOfItems': len(categories),
        'itemListElement': [
            {'@type': 'ListItem', 'position': index, 'name': f'{label[0]} prompts', 'url': f'{site}/prompts/#{key}'}
            for index, (key, label) in enumerate(categories.items(), 1)
        ],
    }
    page = (
        f'<div class="page-width">{breadcrumbs(crumb)}</div>'
        f'<section class="text-hero page-width"><span class="eyebrow">STARTER PROMPTS</span><h1>{E(title)}</h1><p>{E(description)}</p></section>'
        f'<div class="prose page-width">{content}</div>'
    )
    write(path + 'index.html', layout(title, description, page, path, [crumb_schema(crumb), listing]))
