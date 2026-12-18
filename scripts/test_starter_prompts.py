"""Every catalog resource has exactly three grounded starter prompts."""
from pathlib import Path
import json
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import starter_prompts

ROOT = Path(__file__).resolve().parents[1]
RESOURCES = json.loads((ROOT / 'data/resources.json').read_text())
DOCUMENT = json.loads((ROOT / 'data/starter-prompts.json').read_text())
SCHEMA = json.loads((ROOT / 'data/starter-prompts.schema.json').read_text())
PLACEHOLDERS = ('[brand]', '[product]', '[audience]', '[channel]', '[goal]')
DENY = ('guaranteed', 'roi', 'conversion lift', '10x')

def sentence(text):
    return ' '.join(text.split())

def lower_first(text):
    text = text.strip().rstrip('.')
    word = text.split(' ', 1)[0]
    if not text or word.isupper() or sum(character.isupper() for character in word) > 1:
        return text
    return text[0].lower() + text[1:]

def sentences(text):
    return re.findall(r'[^.!?]+[.!?]', text.strip())

def record_text(resource):
    return json.dumps(resource, ensure_ascii=False).lower()

def main():
    assert SCHEMA['properties']['schemaVersion']['const'] == '1.0'
    assert SCHEMA['$defs']['entry']['properties']['prompts']['minItems'] == 3
    assert SCHEMA['$defs']['entry']['properties']['prompts']['maxItems'] == 3
    assert SCHEMA['$defs']['prompt']['properties']['title']['maxLength'] == 42
    assert 'review before installing' not in json.dumps(DOCUMENT).lower()
    assert set(DOCUMENT) == {'schemaVersion', 'resources'}
    assert DOCUMENT['schemaVersion'] == '1.0'
    slugs = [resource['slug'] for resource in RESOURCES]
    assert list(DOCUMENT['resources']) == slugs
    # 138 records on main, including Cinematic UI, plus ProvenHits, UGC Formats, Inspicado, and Good Statics.
    assert len(slugs) == len(set(slugs)) == 142
    assert 'cinematic-ui' in slugs
    assert 'provenhits' in slugs
    assert 'ugc-formats' in slugs
    assert 'inspicado' in slugs
    assert 'good-statics' in slugs
    source_side = []
    for resource in RESOURCES:
        assert 'starterPrompts' not in resource
        slug = resource['slug']
        entry = DOCUMENT['resources'][slug]
        assert set(entry) == {'directAnswer', 'intro', 'prompts'}
        assert len(entry['prompts']) == 3
        name = resource['name']
        assert entry['directAnswer'].startswith(f'The fastest way to use {name} for your brand is ')
        assert entry['directAnswer'].endswith('.')
        known = f"{name} {resource['kind']} {lower_first(sentence(resource['bestFor'][0]))}"
        assert entry['directAnswer'].count('.') - known.count('.') == 1, slug
        assert f'How to use {name} for your brand' in entry['intro']
        assert f'{name} prompts' in entry['intro']
        install = starter_prompts.requires_install_review(resource)
        if install:
            source_side.append(slug)
        titles = []
        for index, prompt in enumerate(entry['prompts']):
            assert set(prompt) == {'title', 'prompt', 'howToUse', 'bestFor'}
            title, body, how, audience = prompt['title'], prompt['prompt'], prompt['howToUse'], prompt['bestFor']
            assert 8 <= len(title) <= 42 and title not in titles
            titles.append(title)
            assert 80 <= len(body)
            assert name in body and resource['url'] in body
            assert f'https://agentswipefile.com/resources/{slug}/' in body
            assert 'Based on my company, brand, or what you know about me' in body
            for token in PLACEHOLDERS:
                assert token in body, (slug, token)
            assert 'ask follow-up questions' not in body.lower()
            assert 'Do not invent features, integrations, prices, or results.' not in body
            assert 'Native connectors were not established' not in body
            assert lower_first(sentence(resource['bestFor'][index])).rstrip('.') in body
            assert len(sentences(how)) == 1 and '\n' not in how
            assert 'http' not in how and '[' not in how
            assert '[' not in audience and how != audience
            blob = record_text(resource)
            for amount in set(re.findall(r'\$\d[\d,]*(?:\.\d+)?', body)):
                assert amount in json.dumps(resource), (slug, amount)
            for word in DENY:
                if word in body.lower() and word not in blob:
                    raise SystemExit(f'{slug} prompt invents {word}')
            if install:
                assert 'Claude Code or Cursor' in how
            else:
                assert 'Claude Project' in how
        assert len(set(titles)) == 3
    sample = RESOURCES[0]
    html = starter_prompts.section_html(sample, '')
    assert 'starter-answer' not in html and 'starter-how' not in html and 'starter-best-for' not in html
    assert 'id="make-it-yours"' in html and '3 starter prompts' in html and 'r-prompt' in html
    assert 'Show prompt' in html
    assert html.count(f'<p class="starter-guard">{starter_prompts.E(starter_prompts.GUARDRAIL)}</p>') == 1
    assert html.count(f'<span hidden>{starter_prompts.E(starter_prompts.GUARDRAIL)}</span>') == 3
    assert starter_prompts.GUARDRAIL not in json.dumps(DOCUMENT)
    for prompt in starter_prompts.entry(sample['slug'])['prompts']:
        assert starter_prompts.GUARDRAIL not in prompt['prompt']
    assert starter_prompts.public_entry(sample['slug'])['instruction'] == starter_prompts.GUARDRAIL
    markdown = starter_prompts.markdown_block(sample)
    assert markdown.count(starter_prompts.GUARDRAIL) == 1
    assert starter_prompts.entry(sample['slug'])['directAnswer'] in markdown
    assert 'How to use:' in markdown and 'Best for:' in markdown
    note = starter_prompts.prompt_note(starter_prompts.entry(sample['slug']))
    assert starter_prompts.howto(sample, 'https://agentswipefile.com')['description'] == note
    assert starter_prompts.howto(sample, 'https://agentswipefile.com')['name'] == '3 starter prompts'
    print(json.dumps({'resources': len(slugs), 'prompts': len(slugs) * 3, 'sourceSidePaste': len(source_side)}, indent=2))

if __name__ == '__main__':
    main()
