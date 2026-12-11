"""Fixture checks for scripts/check_copy.py. Does not read the catalog."""
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_copy

SHARED = 'Confirm billing, regional pricing, taxes, and current allowances.'
UNDER = 'This shorter note stays under the repeat limit today.'
ALPHA = '''<!doctype html><html><head>
<style>.eyebrow { letter-spacing: .2em }</style>
<script type="application/ld+json">{"dateModified":"2024-05-06","note":"—"}</script>
</head><body>
<span class="eyebrow">THE PLAN</span>
<p>Updated <time datetime="2026-12-10T00:00:00Z">December 10, 2026</time>.</p>
<p>The gallery listed 24 results on Dec 2 and December 11, 2026, then 2026-03-04.</p>
<p>The API allows 3 requests per minute, and the quota resets once a day.</p>
<p>A clean line — stays, and Jan–Mar is a range. May still be useful.</p>
</body></html>'''
BETA = '''<!doctype html><html><body>
<p>Updated <time datetime="2026-01-02">January 2, 2026</time>.</p>
<script>{"checkedAt":"2024-08-09"}</script>
<p>May still be useful today. No quota language here.</p>
</body></html>'''
GUIDE = f'''<!doctype html><html><body>
<span class="eyebrow">NOTES</span>
<p>{SHARED}</p>
<p>{UNDER}</p>
<p>Guide copy — here. Saw 9 results yesterday.</p>
</body></html>'''


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding='utf-8')


class CheckCopyTests(unittest.TestCase):
    def test_strict_defaults_to_warn(self):
        self.assertIs(check_copy.STRICT, False)
        self.assertIn('warn, STRICT=False', check_copy.format_report(check_copy.empty_counts()))

    def test_exit_code_ignores_hits_until_strict(self):
        hits = {rule: 2 for rule in check_copy.RULES}
        clear = check_copy.empty_counts()
        self.assertEqual(check_copy.exit_code(hits), 0)
        self.assertEqual(check_copy.exit_code(hits, strict=True), 1)
        self.assertEqual(check_copy.exit_code(clear, strict=True), 0)

    def test_scan_counts_each_rule_on_fixtures(self):
        resources = [
            {
                'slug': 'alpha',
                'description': 'A previewed library.',
                'kind': 'Library',
                'editorialNote': 'Three posts were opened in this review.',
                'agentPrompt': 'Use it.',
                'sourceStatus': 'Public pages reviewed',
                'pricing': 'Free',
                'bestFor': ['Find ads'],
                'url': 'https://example.com/reviewed-path',
                'checkedAt': '2026-12-10',
                'access': [{'label': 'Browser', 'status': 'Public pages reviewed', 'url': 'https://example.com/opened'}],
                'workflow': {
                    'primaryJob': 'Browse references',
                    'included': 'The panel reopened.',
                    'limitations': ['Twelve posts were sampled.', 'The panel reopened.'],
                    'pricing': {
                        'summary': 'Paid plans exist.',
                        'status': 'reviewed',
                        'accessLabel': 'Paid',
                        'unknowns': [],
                        'plans': [],
                    },
                    'integrations': [],
                },
            },
            {'slug': 'beta', 'description': 'Another library.', 'bestFor': []},
        ]
        prompts = {
            'alpha': {
                'directAnswer': 'Start with a real job.',
                'intro': 'Add the brand, then compare.',
                'prompts': [{
                    'title': 'First pass',
                    'prompt': 'Find three references and explain them.',
                    'howToUse': 'Paste the prompt into the agent.',
                    'bestFor': 'A first look',
                }],
            }
        }
        with tempfile.TemporaryDirectory() as tmp:
            dist = Path(tmp)
            write(dist / 'resources/alpha/index.html', ALPHA)
            write(dist / 'resources/beta/index.html', BETA)
            write(dist / 'guides/one/index.html', GUIDE)
            write(dist / 'guides/two/index.html', f'<html><body><p>{SHARED}</p><p>{UNDER}</p></body></html>')
            write(dist / 'guides/three/index.html', f'<html><body><p>{SHARED}</p><p>{UNDER}</p></body></html>')
            write(dist / 'guides/four/index.html', f'<html><body><p>{SHARED}</p><script>"{SHARED}"</script></body></html>')
            write(dist / 'guides/script-only/index.html', f'<html><body><script>"{SHARED}"</script></body></html>')
            counts = check_copy.scan(dist, resources, prompts)
        self.assertEqual(counts['dates_outside_time'], 3)
        self.assertEqual(counts['stale_counts'], 4)
        self.assertEqual(counts['process_words'], 5)
        self.assertEqual(counts['repeated_sentences'], 1)
        self.assertEqual(counts['em_dashes'], 2)
        self.assertEqual(counts['eyebrows'], 2)
        report = check_copy.format_report(counts)
        for rule in check_copy.RULES:
            self.assertIn(f'{rule}: {counts[rule]}', report)


if __name__ == '__main__':
    unittest.main()
