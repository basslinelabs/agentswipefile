"""Unavailable listings stay addressable, and lastChecked comes only from evidence."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import build  # noqa: E402
import growth_kit  # noqa: E402
import last_checked  # noqa: E402

SOURCE = json.loads((ROOT / 'data' / 'resources.json').read_text())


class ListingStatusTests(unittest.TestCase):
    def test_last_checked_matches_evidence_and_can_be_null(self):
        set_count = 0
        null_count = 0
        for record in SOURCE:
            self.assertIn('lastChecked', record)
            expected = last_checked.evidence_date(record)
            self.assertEqual(record['lastChecked'], expected, record['slug'])
            if expected:
                set_count += 1
            else:
                null_count += 1
            self.assertIsNone(record.get('status'))
        self.assertGreater(set_count, 0)
        self.assertGreater(null_count, 0)

    def test_unavailable_fixture_keeps_the_page_facts_and_hides_the_visit_link(self):
        fixture = {
            'slug': 'gone-example',
            'name': 'Gone Example',
            'status': 'unavailable',
            'unavailableSince': '2026-01-02',
            'reason': 'The site no longer resolves.',
            'featured': True,
            'outboundUrl': 'https://example.invalid/out',
            'url': 'https://example.invalid/',
            'lastChecked': None,
            'description': 'A fixture record.',
            'kind': 'Fixture library',
            'categories': ['ads'],
            'bestFor': ['A fixture job'],
            'pricing': '',
            'access': [],
            'reviewBeforeInstalling': False,
            'workflow': {'pricing': {}},
        }
        note = build.unavailable_note(fixture)
        self.assertIn('The site no longer resolves.', note)
        self.assertNotIn('example.invalid', note)
        self.assertTrue(build.is_unavailable(fixture))
        self.assertFalse(build.show_featured(fixture))
        self.assertEqual(build.checked_html(fixture), '')
        dated = dict(fixture, lastChecked='2026-01-02')
        checked = build.checked_html(dated)
        self.assertIn('Checked', checked)
        self.assertIn('<time datetime="2026-01-02">', checked)
        self.assertIn('Jan 2, 2026', checked)
        self.assertNotIn('Last checked', checked)
        live = {'slug': 'mobbin', 'featured': True}
        self.assertGreater(build.listing_key(fixture)[0], build.listing_key(live)[0])
        public = growth_kit.public_resource(fixture)
        self.assertEqual(public['status'], 'unavailable')
        self.assertEqual(public['unavailableSince'], '2026-01-02')
        self.assertEqual(public['reason'], 'The site no longer resolves.')
        self.assertIsNone(public['lastChecked'])
        self.assertEqual(public['url'], 'https://agentswipefile.com/resources/gone-example/')


if __name__ == '__main__':
    unittest.main()
