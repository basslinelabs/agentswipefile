"""Build checks for EXP-005 alternatives and examples pages."""
from pathlib import Path
import json
import os
import unittest
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(os.environ.get('BUILD_DIR', str(ROOT / 'dist')))
SITE = 'https://agentswipefile.com'

PAGES = [
    '/compare/foreplay-alternatives/',
    '/compare/really-good-emails-alternatives/',
    '/compare/milled-alternatives/',
    '/compare/adspy-alternatives/',
    '/compare/darkugc-alternatives/',
    '/guides/email-marketing-examples/',
    '/guides/tiktok-ad-examples/',
    '/guides/ugc-ad-examples/',
    '/guides/saas-landing-page-examples/',
    '/guides/social-media-ad-examples/',
]


class GrowthPageTests(unittest.TestCase):
    def test_pages_have_twins_schema_and_unique_titles(self):
        sitemap = (OUT / 'sitemap.xml').read_text()
        titles = []
        for path in PAGES:
            html = OUT / path.strip('/') / 'index.html'
            self.assertTrue(html.is_file(), path)
            soup = BeautifulSoup(html.read_text(), 'html.parser')
            self.assertEqual(len(soup.find_all('h1')), 1, path)
            title = soup.title.get_text()
            titles.append(title)
            self.assertLess(len(title), 60, title)
            meta = soup.select_one('meta[name="description"]')['content']
            self.assertGreaterEqual(len(meta), 140, path)
            self.assertLessEqual(len(meta), 158, path)
            self.assertNotIn('Account required access', meta)
            self.assertTrue((OUT / (path.strip('/') + '.md')).is_file(), path)
            self.assertTrue((OUT / (path.strip('/') + '.json')).is_file(), path)
            self.assertIn(SITE + path, sitemap)
            graph = json.loads(soup.select_one('script[type="application/ld+json"]').string)['@graph']
            types = {node.get('@type') for node in graph}
            self.assertIn('BreadcrumbList', types, path)
            self.assertTrue(any(node.get('@type') == 'ItemList' for node in graph), path)
            table = soup.select_one('table.compare-table')
            self.assertIsNotNone(table, path)
            self.assertIsNotNone(soup.select_one('a[href^="/resources/"]'), path)
            self.assertIsNone(soup.find('h2', string=lambda text: text and text.endswith('?')))
        self.assertEqual(len(titles), len(set(titles)))

    def test_hubs_and_resource_related_links(self):
        ads = BeautifulSoup((OUT / 'libraries/ads/index.html').read_text(), 'html.parser')
        self.assertIsNotNone(ads.select_one('a[href="/guides/tiktok-ad-examples/"]'))
        emails = BeautifulSoup((OUT / 'libraries/emails/index.html').read_text(), 'html.parser')
        self.assertIsNotNone(emails.select_one('a[href="/guides/email-marketing-examples/"]'))
        ugc = BeautifulSoup((OUT / 'libraries/ugc/index.html').read_text(), 'html.parser')
        self.assertIsNotNone(ugc.select_one('a[href="/guides/ugc-ad-examples/"]'))
        websites = BeautifulSoup((OUT / 'libraries/websites/index.html').read_text(), 'html.parser')
        self.assertIsNotNone(websites.select_one('a[href="/guides/saas-landing-page-examples/"]'))
        foreplay = BeautifulSoup((OUT / 'resources/foreplay/index.html').read_text(), 'html.parser')
        related = foreplay.select_one('section.related-section')
        self.assertIsNotNone(related.select_one('a[href="/compare/foreplay-alternatives/"]'))
        dark = BeautifulSoup((OUT / 'resources/darkugc/index.html').read_text(), 'html.parser')
        self.assertIsNone(dark.select_one('a[href="/compare/darkugc-alternatives/"]'))
        self.assertEqual(dark.title.get_text(), BeautifulSoup((OUT / 'resources/darkugc/index.html').read_text(), 'html.parser').title.get_text())


if __name__ == '__main__':
    unittest.main()
