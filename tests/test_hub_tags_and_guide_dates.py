"""Hub cards show the install tag. Guide Article dates come from page-seo, not the build day."""
import json
import sys
import unittest
from datetime import date
from pathlib import Path

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import build  # noqa: E402

OUT = ROOT / 'dist'
TAG = 'Review before installing'
RES = json.loads((ROOT / 'data/resources.json').read_text())
SEO = json.loads((ROOT / 'data/page-seo.json').read_text())
PUBLICATION = json.loads((ROOT / 'data/publication.json').read_text())


def page(path):
    file = OUT / 'index.html' if path == '/' else OUT / path.strip('/') / 'index.html'
    return BeautifulSoup(file.read_text(encoding='utf-8'), 'html.parser')


def article_of(soup):
    graph = json.loads(soup.select_one('script[type="application/ld+json"]').string)['@graph']
    return next(node for node in graph if node.get('@type') == 'Article')


class HubTagTests(unittest.TestCase):
    def test_each_flagged_hub_card_renders_the_tag(self):
        by_slug = {record['slug']: record for record in RES}
        design_flags = 0
        for key in build.CATEGORIES:
            soup = page(f'/libraries/{key}/')
            cards = soup.select('#collection .studio-card')
            self.assertTrue(cards, key)
            flagged = 0
            for card in cards:
                record = by_slug[card['data-resource']]
                chip = card.select_one('.tag.tag-context')
                if record.get('reviewBeforeInstalling'):
                    flagged += 1
                    self.assertIsNotNone(chip, record['slug'])
                    self.assertEqual(chip.get_text(strip=True), TAG, record['slug'])
                    self.assertNotIn('review-tag', chip.get('class') or [])
                else:
                    self.assertIsNone(chip, record['slug'])
            if key == 'design':
                design_flags = flagged
        self.assertEqual(design_flags, 10)
        home = page('/')
        self.assertIsNone(home.select_one('.tag.tag-context'))
        self.assertNotIn(TAG, home.get_text())
        repos = page('/collections/repos/')
        self.assertIsNone(repos.select_one('.tag.tag-context'))
        self.assertNotIn(TAG, repos.get_text())

    def test_guide_article_dates_are_stored_not_the_build_day(self):
        build_day = date.today().isoformat()
        guides = sorted(path for path in (OUT / 'guides').glob('*/index.html'))
        self.assertGreaterEqual(len(guides), 12)
        css = (OUT / 'assets/site.css').read_text()
        self.assertIn('.tag.tag-context{background:var(--tag-context-bg);color:var(--tag-context-ink)}', css)
        for file in guides:
            slug = file.parent.name
            path = f'/guides/{slug}/'
            soup = BeautifulSoup(file.read_text(encoding='utf-8'), 'html.parser')
            article = article_of(soup)
            entry = SEO[path]
            published = entry.get('published')
            modified = entry.get('modified')
            if published:
                self.assertEqual(article['datePublished'], published + 'T00:00:00Z', path)
            else:
                self.assertNotIn('datePublished', article, path)
            if modified:
                self.assertEqual(article['dateModified'], modified + 'T00:00:00Z', path)
            else:
                self.assertNotIn('dateModified', article, path)
            for value in (article.get('datePublished'), article.get('dateModified')):
                if not value:
                    continue
                self.assertNotEqual(value, build_day, path)
                self.assertNotEqual(value, PUBLICATION['contentModifiedAt'], path)
                self.assertNotEqual(value, PUBLICATION['firstPublishedAt'], path)
                self.assertFalse(value.startswith(build_day) and not value.endswith('T00:00:00Z'), path)


if __name__ == '__main__':
    unittest.main()
