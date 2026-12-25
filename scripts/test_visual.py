"""Structure checks for the denser catalog and scannable notes."""
from pathlib import Path
import json
import unittest
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / 'dist'
RES = json.loads((ROOT / 'data/resources.json').read_text())

class VisualTests(unittest.TestCase):
    def test_install_label_stays_in_the_catalog_and_off_the_page(self):
        catalog = json.loads((DIST / 'catalog.json').read_text())
        flagged = [r for r in catalog['resources'] if r.get('reviewBeforeInstalling') is not None]
        self.assertEqual(flagged, [])
        source_flags = [r for r in RES if r.get('reviewBeforeInstalling')]
        self.assertGreater(len(source_flags), 0)
        self.assertTrue(any(r['editorialNote'].startswith('Review before installing.') for r in source_flags))
        for path in DIST.rglob('*.md'):
            text = path.read_text(errors='ignore')
            self.assertNotIn('Review before installing', text, path)
            self.assertNotIn('review-tag', text, path)
        for path in DIST.rglob('*.html'):
            soup = BeautifulSoup(path.read_text(), 'html.parser')
            self.assertIsNone(soup.select_one('.review-tag'), path)
            for script in soup.select('script[type="application/ld+json"]'):
                self.assertNotIn('Review before installing', script.string or '', path)
            for tag in soup.select('style, script'):
                tag.decompose()
            rel = path.relative_to(DIST)
            if len(rel.parts) == 3 and rel.parts[0] == 'libraries' and rel.name == 'index.html':
                for chip in soup.select('.studio-card .tag.tag-context'):
                    chip.decompose()
            self.assertNotIn('Review before installing', soup.get_text(' ', strip=True), path)

    def test_catalog_search_leads_and_cards_carry_facts(self):
        soup = BeautifulSoup((DIST / 'index.html').read_text(), 'html.parser')
        main = soup.select_one('#collection')
        toolbar = main.select_one('.studio-toolbar.finder')
        mast = main.select_one('.archive-masthead')
        order = list(main.descendants)
        self.assertLess(order.index(toolbar), order.index(mast))
        card = soup.select_one('.studio-card')
        image = card.select_one('.card-preview img')
        self.assertTrue(image['width'] and image['height'] and image['alt'].startswith('Preview of '))
        self.assertEqual(image['loading'], 'eager')
        self.assertTrue(card.select_one('.vendor-icon'))
        self.assertTrue(card.select_one('.card-kind'))
        self.assertTrue(card.select_one('.save-button'))
        self.assertEqual(card.select_one('a.card-open')['data-inspect'], card['data-resource'])
        self.assertIsNone(card.select_one('.fact-chip'))
        self.assertIsNone(card.select_one('.asset-tag'))
        self.assertIsNone(card.select_one('.inspect-button'))
        self.assertIsNone(card.select_one('.review-tag'))
        tile = card.get_text(' ', strip=True)
        self.assertNotIn('Checked', tile)
        self.assertNotIn('Quick look', tile)
        later = soup.select('.studio-card .card-preview img')[3]
        self.assertEqual(later['loading'], 'lazy')

    def test_guides_open_with_picks_and_a_table(self):
        for path in ['guides/ad-swipe-file/index.html', 'compare/remotion-vs-hyperframes/index.html', 'guides/choose-ad-inspiration/index.html']:
            soup = BeautifulSoup((DIST / path).read_text(), 'html.parser')
            self.assertTrue(soup.select_one('.tldr'), path)
            self.assertTrue(soup.select_one('.quick-pick img[width][height]'), path)
            self.assertTrue(soup.select_one('.page-toc a[href^="#"]'), path)
            self.assertTrue(soup.select_one('.guide-layout .guide-rail'), path)
            label = 'In this guide' if path.startswith('guides/') else 'On this page'
            self.assertEqual(soup.select_one('.rail-label').get_text(strip=True), label, path)
        ads = BeautifulSoup((DIST / 'guides/ad-swipe-file/index.html').read_text(), 'html.parser')
        self.assertTrue(ads.select_one('.compare-table .name-cell .vendor-icon'))
        self.assertTrue(ads.select_one('.compare-table .cell-list'))
        self.assertIsNone(ads.select_one('.compare-table .cell-more'))
        self.assertTrue(ads.select_one('details.record'))
        self.assertTrue(ads.select_one('details.faq-item[open] summary'))
        self.assertNotIn('Current amounts, billing terms and plan entitlements were not established', ads.get_text(' ', strip=True))
        twin = (DIST / 'guides/ad-swipe-file.md').read_text()
        self.assertNotIn('Current amounts, billing terms and plan entitlements were not established', twin)
        compare = BeautifulSoup((DIST / 'compare/remotion-vs-hyperframes/index.html').read_text(), 'html.parser')
        self.assertEqual(compare.select_one('.rail-label').get_text(strip=True), 'On this page')

    def test_resource_page_is_a_decision_layout(self):
        soup = BeautifulSoup((DIST / 'resources/ugc-formats/index.html').read_text(), 'html.parser')
        self.assertEqual(soup.select_one('.resource-hero h1').get_text(), 'UGC Formats')
        self.assertEqual(len(soup.select('.r-glance .r-cell')), 5)
        self.assertEqual([cell.select_one('.r-label').get_text() for cell in soup.select('.r-cell')], ['Price', 'Free access', 'MCP', 'Agent skill', 'Clients'])
        self.assertEqual(soup.select_one('.r-best h2').get_text(), 'Best for')
        self.assertEqual(len(soup.select('.r-best li')), 3)
        titles = [node.get_text(strip=True) for node in soup.select('details.r-more > summary > span')]
        self.assertEqual(titles, ['Pricing, access and clients', 'Agent brief', '3 starter prompts'])
        self.assertTrue(all(not node.has_attr('open') for node in soup.select('details.r-more')))
        self.assertIsNone(soup.select_one('.r-caveat'))
        self.assertIsNone(soup.select_one('.workflow-limits'))
        self.assertIsNone(soup.select_one('.badge-snippet'))
        self.assertIsNone(soup.select_one('.facts-pricing'))
        text = soup.get_text(' ', strip=True)
        self.assertNotIn('A few things to check', text)
        self.assertNotIn('Use the reference. Keep the work yours.', text)
        self.assertNotIn('Confirm billing, regional pricing', text)

if __name__ == '__main__':
    unittest.main()
