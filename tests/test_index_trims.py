"""Guides index, hub copy, footer, and for-agents disclosure."""
import sys
import unittest
from pathlib import Path

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import build  # noqa: E402

OUT = ROOT / 'dist'


def page(path):
    file = OUT / 'index.html' if path == '/' else OUT / path.strip('/') / 'index.html'
    return BeautifulSoup(file.read_text(encoding='utf-8'), 'html.parser')


class IndexTrimTests(unittest.TestCase):
    def test_guides_index_groups_every_guide(self):
        soup = page('/guides/')
        self.assertEqual(soup.h1.get_text(strip=True), 'A few notes for the creative process.')
        self.assertIsNone(soup.select_one('.guide-card'))
        self.assertNotIn('Read the note', soup.get_text())
        rows = soup.select('.guide-index .gi-row')
        hrefs = [row['href'] for row in rows]
        self.assertEqual(len(hrefs), len(set(hrefs)))
        on_disk = sorted(
            '/' + path.parent.relative_to(OUT).as_posix() + '/'
            for path in (OUT / 'guides').glob('*/index.html')
        )
        self.assertEqual(sorted(hrefs), on_disk)
        for row in rows:
            self.assertTrue(row.select_one('.gi-title').get_text(strip=True))
            self.assertTrue(row.select_one('.gi-desc').get_text(strip=True))
        start = [row['href'] for row in soup.select('.gi-start .gi-row')]
        self.assertEqual(list(build.GUIDE_START), start)
        self.assertTrue(all('big' in row['class'] for row in soup.select('.gi-start .gi-row')))
        labels = [heading.get_text(strip=True) for heading in soup.select('.guide-index h2')]
        self.assertEqual(labels[0], 'Start here')
        self.assertEqual(labels[1:], [label for label, _paths in build.GUIDE_GROUPS])
        self.assertNotIn('More', labels)
        placed = set(build.GUIDE_START)
        for _label, paths in build.GUIDE_GROUPS:
            placed.update(paths)
        self.assertTrue(set(on_disk) <= placed)

    def test_hubs_keep_the_intro_and_drop_the_bullets(self):
        home = page('/')
        self.assertIsNone(home.select_one('.category-guide'))
        self.assertNotIn('Source previews belong to their respective creators.', home.get_text())
        emails = page('/libraries/emails/')
        guide = emails.select_one('.category-guide')
        self.assertIsNone(guide.select_one('ul'))
        self.assertIn('DTC retention programs run email and SMS together', guide.get_text())
        self.assertIsNotNone(guide.select_one('a[href="/guides/email-inspiration-by-campaign/"]'))
        self.assertIsNotNone(guide.select_one('a[href="/guides/sms-marketing-examples/"]'))
        for key in build.CATEGORIES:
            section = page(f'/libraries/{key}/').select_one('.category-guide')
            self.assertIsNotNone(section, key)
            self.assertIsNone(section.select_one('ul'), key)
            self.assertTrue(section.select_one('p').get_text(strip=True), key)
            self.assertTrue(section.select_one('a'), key)
        for key in build.COLLECTIONS:
            section = page(f'/collections/{key}/').select_one('.category-guide')
            self.assertIsNotNone(section, key)
            self.assertIsNone(section.select_one('ul'), key)
            self.assertIn(build.COLLECTIONS[key]['description'], section.get_text(), key)
            self.assertIn(build.COLLECTIONS[key]['guidance'][0], (ROOT / 'data/collections.json').read_text(), key)

    def test_one_footer_slogan_and_an_unchanged_sponsor_line(self):
        guides = page('/guides/')
        footer = guides.select_one('footer.site-footer').get_text(' ', strip=True)
        self.assertIn('Good references. Better starting points.', footer)
        self.assertNotIn('Curated for curious minds', footer)
        self.assertEqual(page('/sponsor/').h1.get_text(strip=True), 'A good place to be discovered.')
        terms = page('/terms/').get_text(' ', strip=True)
        self.assertIn('belong to their respective owners', terms)

    def test_for_agents_collapses_the_brief_and_moves_the_reader_note(self):
        agents_for = page('/for-agents/')
        details = agents_for.select_one('details.r-more')
        self.assertEqual(details.select_one('summary').get_text(strip=True), 'How to brief an agent')
        self.assertFalse(details.has_attr('open'))
        brief = details.get_text(' ', strip=True)
        for step in ('Choose the asset', 'Choose the source', 'Copy the brief', 'Review the evidence', 'Make it your own'):
            self.assertIn(step, brief)
        self.assertIn('A source becomes useful when an agent understands the job.', brief)
        self.assertEqual(len(agents_for.select('.toolkit-card')), 3)
        self.assertIn('Browser access and agent access are different.', agents_for.get_text())
        self.assertNotIn('For tools that read the web.', agents_for.get_text())
        catalog = page('/agents/')
        self.assertIn('For tools that read the web.', catalog.get_text())
        self.assertIn('/resources/slug.md', catalog.get_text())
        twin = (OUT / 'resources/mobbin.md').read_text(encoding='utf-8')
        self.assertIn('Account, plan, and pricing details can change.', twin)


if __name__ == '__main__':
    unittest.main()
