"""Fail the build on anti-slop copy in the build and in public fields.

Fail mode prints a count per rule and exits 1 when any count is above zero.
"""
from pathlib import Path
import json
import os
import re
import sys
from collections import defaultdict

from bs4 import BeautifulSoup

STRICT = True

RULES = (
    'dates_outside_time',
    'stale_counts',
    'process_words',
    'repeated_sentences',
    'em_dashes',
    'eyebrows',
)

# A label or button name is not the boilerplate this rule is for.
MIN_SENTENCE_WORDS = 6
REPEAT_PAGE_LIMIT = 3
# One shared starter-prompt instruction, applied on every resource page.
SHARED_INSTRUCTIONS = frozenset({
    'Use only facts from the source pages.',
    "Don't invent features, integrations, prices or results.",
})
# A cited result count kept with its check date. Not a live stat to blank.
CITED_RESULT_SENTENCES = (
    'A signed-out list from the public API returns 24 results.',
    'A signed-out list returns 24 results.',
)

ROOT = Path(__file__).resolve().parents[1]
EM_DASH = '\u2014'
VISIBLE_ATTRS = ('alt', 'aria-label', 'placeholder', 'title')
# Closed status tokens are data, not the prose "reviewed" this rule flags.
STATUS_TOKENS = {'reviewed', 'documented', 'not_established', 'needs_review', 'unclear'}

MONTH = (
    r'(?:January|February|March|April|June|July|August|September|October|November|'
    r'December|Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sept|Sep|Oct|Nov|Dec|May)'
)
MONTH_DATE = re.compile(
    rf'\b{MONTH}\.?\s+\d{{1,2}}(?:st|nd|rd|th)?(?:,\s+\d{{4}})?\b'
    rf'|\b\d{{1,2}}(?:st|nd|rd|th)?\s+{MONTH}\.?(?:,?\s+\d{{4}})?\b'
    rf'|\b{MONTH}\.?\s+\d{{4}}\b',
    re.I,
)
ISO_DATE = re.compile(r'\b(?:19|20)\d{2}-\d{2}-\d{2}\b')
STALE = (
    re.compile(r'\b\d[\d,]*\s+results\b', re.I),
    re.compile(r'\b\d[\d,]*\s+requests\b', re.I),
    re.compile(r'\bper minute\b', re.I),
    re.compile(r'\ba day\b', re.I),
)
PROCESS = re.compile(r'\b(?:opened|sampled|reviewed)\b|\bthis review\b', re.I)
def empty_counts():
    return {rule: 0 for rule in RULES}


def is_resource_page(path, dist):
    parts = path.relative_to(dist).parts
    return len(parts) == 3 and parts[0] == 'resources' and parts[2] == 'index.html'


def count_eyebrows(soup):
    total = 0
    for tag in soup.find_all(True):
        classes = tag.get('class') or []
        if any(str(name).casefold() == 'eyebrow' for name in classes):
            total += 1
    return total


def collect_visible(soup):
    parts = [soup.get_text('\n', strip=True)]
    for tag in soup.find_all(True):
        for attr in VISIBLE_ATTRS:
            value = tag.get(attr)
            if isinstance(value, list):
                value = ' '.join(str(item) for item in value)
            if isinstance(value, str) and value.strip():
                parts.append(value.strip())
    return '\n'.join(parts)


def sentences_of(text):
    """Sentences of at least MIN_SENTENCE_WORDS.

    A newline separates blocks, the way visible text is collected.
    A dot inside a token (Deck.gallery, brandguidelines.com) is not a break.
    A break is . ! or ? followed by whitespace.
    """
    found = set()
    for line in text.splitlines():
        for part in re.split(r'(?<=[.!?])\s+', line.strip()):
            sentence = ' '.join(part.split())
            if not sentence or sentence[-1] not in '.!?':
                continue
            # A [placeholder] is a fill-in blank, repeated because every brief asks for it.
            if '[' in sentence or sentence in SHARED_INSTRUCTIONS:
                continue
            words = re.findall(r"[A-Za-z0-9']+", sentence)
            if len(words) >= MIN_SENTENCE_WORDS:
                found.add(sentence)
    return found


def add_prose(found, value):
    if isinstance(value, str):
        text = value.strip()
        if text and text.casefold() not in STATUS_TOKENS:
            found.append(text)
    elif isinstance(value, list):
        for item in value:
            add_prose(found, item)


def public_strings(resource, prompt_entry):
    """Prose that renders or ships in the public catalog. Skips URLs and enums."""
    found = []
    for key in ('description', 'metaDescription', 'kind', 'editorialNote', 'agentPrompt', 'sourceStatus', 'pricing'):
        add_prose(found, resource.get(key))
    add_prose(found, resource.get('bestFor'))
    for access in resource.get('access') or []:
        if isinstance(access, dict):
            add_prose(found, access.get('label'))
            add_prose(found, access.get('status'))
    workflow = resource.get('workflow') or {}
    if isinstance(workflow, dict):
        for key in ('primaryJob', 'included'):
            add_prose(found, workflow.get(key))
        add_prose(found, workflow.get('limitations'))
        pricing = workflow.get('pricing') or {}
        if isinstance(pricing, dict):
            for key in ('summary', 'accessLabel'):
                add_prose(found, pricing.get(key))
            add_prose(found, pricing.get('unknowns'))
            for plan in pricing.get('plans') or []:
                if not isinstance(plan, dict):
                    continue
                for key in ('name', 'price', 'billing', 'limits'):
                    add_prose(found, plan.get(key))
                add_prose(found, plan.get('included'))
        for item in workflow.get('integrations') or []:
            if not isinstance(item, dict):
                continue
            for key in ('label', 'evidenceSummary', 'requirements'):
                add_prose(found, item.get(key))
        for item in workflow.get('platforms') or []:
            if isinstance(item, dict):
                add_prose(found, item.get('platform'))
    if isinstance(prompt_entry, dict):
        for key in ('directAnswer', 'intro'):
            add_prose(found, prompt_entry.get(key))
        for prompt in prompt_entry.get('prompts') or []:
            if not isinstance(prompt, dict):
                continue
            for key in ('title', 'prompt', 'howToUse', 'bestFor'):
                add_prose(found, prompt.get(key))
    return found


def count_process_words(resources, prompts_by_slug):
    total = 0
    for resource in resources:
        slug = resource.get('slug')
        for text in public_strings(resource, prompts_by_slug.get(slug)):
            total += len(PROCESS.findall(text))
    return total


def single_resource_sentences(resources, prompts_by_slug):
    """Sentences that belong to one record.

    Home, category, and related cards reprint that record's own sentences.
    Those reprints are one fact, not boilerplate copied across records.
    """
    owners = defaultdict(set)
    for resource in resources:
        slug = resource.get('slug')
        for text in public_strings(resource, prompts_by_slug.get(slug)):
            for sentence in sentences_of(text):
                owners[sentence].add(slug)
    return {sentence for sentence, slugs in owners.items() if len(slugs) == 1}


def scan(dist, resources, prompts_by_slug):
    counts = empty_counts()
    sentence_pages = defaultdict(set)
    owned_once = single_resource_sentences(resources, prompts_by_slug)
    pages = sorted(path for path in dist.rglob('*.html') if path.is_file())
    for path in pages:
        soup = BeautifulSoup(path.read_text(encoding='utf-8', errors='replace'), 'html.parser')
        for tag in soup.find_all(['script', 'style', 'noscript']):
            tag.decompose()
        counts['eyebrows'] += count_eyebrows(soup)
        visible = collect_visible(soup)
        counts['em_dashes'] += visible.count(EM_DASH)
        page_id = str(path.relative_to(dist))
        for sentence in sentences_of(visible):
            sentence_pages[sentence].add(page_id)
        if is_resource_page(path, dist):
            for tag in soup.find_all('time'):
                tag.decompose()
            prose = collect_visible(soup)
            counts['dates_outside_time'] += len(MONTH_DATE.findall(prose)) + len(ISO_DATE.findall(prose))
            for sentence in CITED_RESULT_SENTENCES:
                prose = prose.replace(sentence, '')
            counts['stale_counts'] += sum(len(pattern.findall(prose)) for pattern in STALE)
    counts['process_words'] = count_process_words(resources, prompts_by_slug)
    counts['repeated_sentences'] = sum(
        1 for sentence, pages in sentence_pages.items()
        if len(pages) > REPEAT_PAGE_LIMIT and sentence not in owned_once
    )
    return counts


def format_report(counts, strict=None):
    if strict is None:
        strict = STRICT
    mode = 'fail' if strict else 'warn'
    lines = [f'copy check ({mode}, STRICT={strict})']
    for rule in RULES:
        lines.append(f'{rule}: {counts[rule]}')
    return '\n'.join(lines)


def exit_code(counts, strict=None):
    if strict is None:
        strict = STRICT
    if strict and any(counts[rule] for rule in RULES):
        return 1
    return 0


def main():
    dist = Path(os.environ.get('BUILD_DIR', str(ROOT / 'dist'))).resolve()
    if not dist.is_dir():
        print(f'copy check: build directory not found: {dist}', file=sys.stderr)
        raise SystemExit(1)
    resources = json.loads((ROOT / 'data' / 'resources.json').read_text())
    document = json.loads((ROOT / 'data' / 'starter-prompts.json').read_text())
    prompts = document.get('resources') or {}
    meta_path = ROOT / 'data' / 'resource-meta.json'
    if meta_path.exists():
        meta_map = json.loads(meta_path.read_text())
        by_slug = {resource.get('slug'): resource for resource in resources}
        for slug, meta in meta_map.items():
            if slug in by_slug and isinstance(meta, str):
                by_slug[slug] = dict(by_slug[slug], metaDescription=meta)
        resources = [by_slug.get(resource.get('slug'), resource) for resource in resources]
    counts = scan(dist, resources, prompts)
    print(format_report(counts))
    raise SystemExit(exit_code(counts))


if __name__ == '__main__':
    main()
