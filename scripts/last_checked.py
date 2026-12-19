"""Evidence dates for lastChecked. A date is set only when a capture or a receipt names it.

screenshot.capturedAt is a capture date on the record.
Receipt dates below are verification dates written in research/additions receipts.
checkedAt and reviewedAt are not used. A record with neither source stays null.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESOURCES = ROOT / 'data' / 'resources.json'
DAY = re.compile(r'^\d{4}-\d{2}-\d{2}$')

# Facts re-verified 2026-10-23. research/additions/2026-10-23-repos-prompts/receipt.md
RECHECKED_2026_10_23 = {
    'awesome-mcp-servers',
    'impeccable',
    'taste-skill',
    'prompts-chat',
}
# Stars and commit dates rechecked 2026-10-23. research/additions/2026-10-23-approved-github-15/receipt.md
RECHECKED_2026_10_23 |= {
    'awesome-claude-code',
    'awesome-agent-skills',
    'anthropic-skills',
    'awesome-selfhosted',
    'free-for-dev',
    'public-apis',
    'awesome-llm-apps',
    'openalternative',
    'awesome-copilot',
    'mcp-reference-servers',
    'awesome-claude-code-subagents',
    'openai-cookbook',
    'claude-cookbooks',
    'fabric-patterns',
    'raycast-prompt-explorer',
}
# Verified 2026-10-24. research/additions/2026-10-24-design-repos/receipt.md
VERIFIED_2026_10_24 = {
    'impeccable',
    'ui-ux-pro-max',
    'mcp-for-blender',
    'img2threejs',
    'video-shotcraft',
    'hyperframes',
    'penpot',
    'remotion',
    'lemo-opuscar',
    'diagram-design',
}


def day(value):
    if isinstance(value, str) and DAY.fullmatch(value[:10]):
        return value[:10]
    return None


def evidence_date(record):
    """Latest capture or receipt date for this record, or None."""
    found = []
    shot = ((record.get('workflow') or {}).get('screenshot') or {}).get('capturedAt')
    captured = day(shot)
    if captured:
        found.append(captured)
    source = day(record.get('sourceCapturedAt'))
    if source:
        found.append(source)
    slug = record.get('slug')
    if slug in RECHECKED_2026_10_23:
        found.append('2026-10-23')
    if slug in VERIFIED_2026_10_24:
        found.append('2026-10-24')
    return max(found) if found else None


def with_last_checked(record):
    """Copy of the record with lastChecked set from evidence_date."""
    updated = dict(record)
    updated['lastChecked'] = evidence_date(record)
    return updated


def insert_dates(text, records):
    """Insert lastChecked after each top-level checkedAt. Leaves other formatting alone."""
    dates = {record['slug']: evidence_date(record) for record in records}
    pattern = re.compile(
        r'(    "slug": "([^"]+)",\n(?:.*\n)*?    "checkedAt": "[0-9]{4}-[0-9]{2}-[0-9]{2}",\n)'
    )

    def repl(match):
        slug = match.group(2)
        if slug not in dates:
            raise SystemExit(f'lastChecked insert found an unknown slug {slug}')
        value = 'null' if dates[slug] is None else json.dumps(dates[slug])
        return match.group(1) + f'    "lastChecked": {value},\n'

    updated, count = pattern.subn(repl, text)
    if count != len(records):
        raise SystemExit(f'lastChecked insert matched {count} records, expected {len(records)}')
    if '"lastChecked"' in text:
        raise SystemExit('resources.json already has lastChecked')
    return updated


def main():
    text = RESOURCES.read_text(encoding='utf-8')
    records = json.loads(text)
    RESOURCES.write_text(insert_dates(text, records), encoding='utf-8')
    set_count = sum(1 for record in records if evidence_date(record))
    print(json.dumps({'records': len(records), 'lastChecked': set_count, 'null': len(records) - set_count}))


if __name__ == '__main__':
    main()
