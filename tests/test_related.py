"""Related cards stay relevant, spread inbound links, and stay deterministic."""
from collections import Counter
from copy import deepcopy
from pathlib import Path
import json
import sys
import unittest

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import related  # noqa: E402

DIST = ROOT / 'dist'
RESOURCES = json.loads((ROOT / 'data/resources.json').read_text())


def html_related(slug):
    soup = BeautifulSoup((DIST / 'resources' / slug / 'index.html').read_text(encoding='utf-8'), 'html.parser')
    section = soup.select_one('section.related-section')
    heading = section.select_one('h2') if section else None
    cards = section.select('.resource-card') if section else []
    return heading.get_text(strip=True) if heading else '', [card.get('data-resource') for card in cards]


class RelatedLinkTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.picks = related.assign(RESOURCES)
        cls.by_slug = {record['slug']: record for record in RESOURCES}

    def test_two_runs_match(self):
        again = related.assign(RESOURCES)
        self.assertEqual(self.picks, again)
        shuffled = list(reversed(RESOURCES))
        self.assertEqual(related.assign(shuffled), self.picks)

    def test_each_page_gets_three_relevant_links_without_self(self):
        for record in RESOURCES:
            pool = [candidate for candidate in RESOURCES if related.is_related_candidate(record, candidate)]
            chosen = self.picks[record['slug']]
            expected = min(related.RELATED_COUNT, len(pool))
            self.assertEqual(len(chosen), expected, record['slug'])
            self.assertEqual(len(chosen), len(set(chosen)), record['slug'])
            self.assertNotIn(record['slug'], chosen)
            for slug in chosen:
                candidate = self.by_slug[slug]
                self.assertTrue(related.is_linkable(candidate), slug)
                self.assertTrue(related.shares_category_or_collection(record, candidate), (record['slug'], slug))

    def test_inbound_links_reach_the_floor_and_cap(self):
        inbound = related.inbound_counts(self.picks)
        published = [record for record in RESOURCES if related.is_linkable(record)]
        self.assertTrue(published)
        below = []
        for record in published:
            sources = [page for page in RESOURCES if related.is_related_candidate(page, record)]
            if len(sources) >= related.MIN_INBOUND:
                if inbound[record['slug']] < related.MIN_INBOUND:
                    below.append((record['slug'], inbound[record['slug']], len(sources)))
            self.assertLessEqual(inbound[record['slug']], related.MAX_INBOUND, record['slug'])
        self.assertEqual(below, [])
        self.assertEqual(related.unmet_inbound(RESOURCES, self.picks), [])

    def test_unavailable_records_are_not_linked(self):
        records = deepcopy(RESOURCES)
        target = next(record for record in records if record['slug'] == 'hyperframes')
        target['status'] = 'unavailable'
        picks = related.assign(records)
        for chosen in picks.values():
            self.assertNotIn('hyperframes', chosen)
        hidden = deepcopy(RESOURCES)
        hidden[0]['published'] = False
        hidden_slug = hidden[0]['slug']
        for chosen in related.assign(hidden).values():
            self.assertNotIn(hidden_slug, chosen)

    def test_built_pages_keep_the_related_heading_and_picks(self):
        if not DIST.exists():
            self.skipTest('dist is missing; run npm run build first')
        inbound = Counter()
        for record in RESOURCES:
            heading, slugs = html_related(record['slug'])
            self.assertEqual(heading, 'Related', record['slug'])
            self.assertEqual(slugs, self.picks[record['slug']], record['slug'])
            inbound.update(slugs)
        published = [record['slug'] for record in RESOURCES if related.is_linkable(record)]
        self.assertGreaterEqual(min(inbound[slug] for slug in published), related.MIN_INBOUND)
        self.assertLessEqual(max(inbound[slug] for slug in published), related.MAX_INBOUND)


if __name__ == '__main__':
    unittest.main()
