"""Editorial and AEO checks for verdicts, review pages, headings, and methodology."""
from pathlib import Path
import json
import os
import re
import unittest
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(os.environ.get('BUILD_DIR', str(ROOT / 'dist')))
RESOURCES = json.loads((ROOT / 'data/resources.json').read_text())

ROUNDUPS = [
    '/guides/mobbin-alternatives/',
    '/guides/choose-ad-inspiration/',
    '/guides/mobbin-mcp/',
    '/guides/frontend-design-skill/',
    '/guides/claude-skills-for-marketing/',
    '/compare/remotion-vs-hyperframes/',
    '/compare/impeccable-vs-ui-ux-pro-max/',
]


def soup_for(path):
    return BeautifulSoup((OUT / path.strip('/') / 'index.html').read_text(encoding='utf-8'), 'html.parser')


class EditorialAeoTests(unittest.TestCase):
    def test_roundups_have_verdict_and_jump_targets(self):
        for path in ROUNDUPS:
            soup = soup_for(path)
            verdict = soup.select_one('.guide-verdict')
            self.assertIsNotNone(verdict, path)
            sentences = [part for part in re.split(r'(?<=[.!?])\s+', verdict.get_text(' ', strip=True)) if part]
            self.assertEqual(len(sentences), 2, (path, verdict.get_text()))
            jump = soup.select_one('.best-for-jump')
            self.assertIsNotNone(jump, path)
            links = jump.select('a[href^="#row-"]')
            self.assertTrue(links, path)
            for link in links:
                target = link['href'][1:]
                self.assertIsNotNone(soup.find(id=target), (path, target))
            table = soup.select_one('.compare-wrap')
            self.assertIsNotNone(table, path)
            self.assertLess(
                str(soup).find('best-for-jump'),
                str(soup).find('compare-wrap'),
                path,
            )

    def test_resource_pages_have_fact_strip_and_faq_parity(self):
        self.assertEqual(len(RESOURCES), 141)
        for record in RESOURCES:
            slug = record['slug']
            soup = soup_for(f'/resources/{slug}/')
            labels = [cell.select_one('.r-label').get_text() for cell in soup.select('.r-glance .r-cell')]
            self.assertEqual(labels, ['Price', 'Free access', 'MCP', 'Agent skill', 'Clients'], slug)
            text = soup.get_text(' ', strip=True)
            self.assertNotIn('Not stated', text, slug)
            self.assertNotIn('Unknown', text, slug)
            self.assertIsNotNone(soup.find('h2', string='Why use it'), slug)
            graph = json.loads(soup.select_one('script[type="application/ld+json"]').string)['@graph']
            faq = next(node for node in graph if node.get('@type') == 'FAQPage')
            visible_questions = [node.get_text(strip=True) for node in soup.select('.r-faq h2')]
            schema_questions = [item['name'] for item in faq['mainEntity']]
            self.assertEqual(schema_questions, visible_questions, slug)
            self.assertTrue(3 <= len(schema_questions) <= 4, slug)
            for item in faq['mainEntity']:
                self.assertIn(item['name'], text, slug)
                visible = soup.get_text()
                self.assertIn(item['acceptedAnswer']['text'], visible, slug)
            twin = (OUT / 'resources' / f'{slug}.md').read_text(encoding='utf-8')
            self.assertIn('## Why use it', twin, slug)
            self.assertNotIn('<h2>', twin, slug)
            related = soup.select_one('section.related-section')
            self.assertIsNotNone(related, slug)
            self.assertEqual(related.h2.get_text(strip=True), 'Related', slug)

    def test_no_awkward_template_headings(self):
        awkward = re.compile(
            r'Which (What is|Remotion vs HyperFrames|Do agent skills help|Set up the Mobbin MCP) resources should I open first\?',
            re.I,
        )
        for folder in ('guides', 'compare'):
            root = OUT / folder
            if not root.is_dir():
                continue
            for page in root.rglob('index.html'):
                soup = BeautifulSoup(page.read_text(encoding='utf-8'), 'html.parser')
                for heading in soup.find_all('h2'):
                    text = heading.get_text(' ', strip=True)
                    self.assertIsNone(awkward.search(text), (page, text))
                    self.assertNotIn('Which What is', text)
                    self.assertNotIn('Which Remotion vs HyperFrames resources', text)
                    self.assertNotIn('sit next to', text.lower())
                    self.assertNotIn('What else do people ask', text)

    def test_wrapper_headings_are_plain_labels(self):
        expected = {
            '/guides/ad-swipe-file/': 'Related pages',
            '/guides/creative-brief-template/': 'Related pages',
            '/guides/agent-skills-directory/': 'Related pages',
            '/guides/claude-design/': 'Related pages',
            '/guides/design-inspiration-mcp/': 'Related pages',
            '/guides/design-md/': 'Related pages',
            '/guides/do-agent-skills-help/': 'Related pages',
            '/guides/facebook-ad-examples/': 'Related pages',
            '/guides/sms-marketing-examples/': 'Related pages',
            '/guides/what-is-a-swipe-file/': 'Related pages',
            '/guides/stitch-cli-design-skills/': 'Related pages',
            '/compare/remotion-vs-hyperframes/': 'Related pages',
            '/compare/impeccable-vs-ui-ux-pro-max/': 'Related pages',
            '/guides/claude-skills-for-marketing/': 'Related guides',
            '/guides/frontend-design-skill/': 'Related guides',
            '/guides/mobbin-alternatives/': 'Related guides',
            '/guides/mobbin-mcp/': 'Related guides',
        }
        for path, heading in expected.items():
            soup = soup_for(path)
            headings = [node.get_text(' ', strip=True) for node in soup.find_all('h2')]
            self.assertIn(heading, headings, path)
            self.assertFalse(any('sit next to' in item.lower() for item in headings), path)
        remotion = soup_for('/compare/remotion-vs-hyperframes/')
        self.assertIn('Related skills', [node.get_text(' ', strip=True) for node in remotion.find_all('h2')])
        stitch = soup_for('/guides/stitch-cli-design-skills/')
        self.assertIn('Related resources', [node.get_text(' ', strip=True) for node in stitch.find_all('h2')])
        for path in (
            '/guides/claude-skills-for-marketing/',
            '/guides/frontend-design-skill/',
            '/guides/mobbin-alternatives/',
            '/guides/mobbin-mcp/',
        ):
            soup = soup_for(path)
            self.assertIn('FAQ', [node.get_text(' ', strip=True) for node in soup.find_all('h2')], path)
            twin = OUT / (path.strip('/') + '.md')
            self.assertNotIn('What else do people ask', twin.read_text(encoding='utf-8'), path)

    def test_ad_swipe_file_lead_names_ungated_free_and_artoo_gate(self):
        soup = soup_for('/guides/ad-swipe-file/')
        verdict = soup.select_one('.guide-verdict')
        self.assertIsNotNone(verdict)
        text = verdict.get_text(' ', strip=True)
        self.assertIn('Meta Ad Library is free to browse without an email.', text)
        self.assertIn('The Artoo Swipe File asks for an email and vendor opt-in.', text)
        self.assertNotIn('top pick for free access', text)
        self.assertEqual(soup.title.get_text(), 'Ad Swipe File: Static and DTC Ad Libraries Compared | Agent Swipe File')
        self.assertEqual(
            soup.h1.get_text(),
            'Ad swipe file: where to find DTC ad examples and how to keep your own',
        )
        twin = (OUT / 'guides/ad-swipe-file.md').read_text(encoding='utf-8')
        self.assertIn('Meta Ad Library is free to browse without an email.', twin)
        self.assertIn('The Artoo Swipe File asks for an email and vendor opt-in.', twin)
        jump = soup.select_one('.best-for-jump')
        self.assertIsNotNone(jump)
        self.assertNotIn('Best free: The Artoo Swipe File', jump.get_text(' ', strip=True))

    def test_methodology_section_is_linked_from_guides(self):
        about = soup_for('/about/')
        target = about.find(id='how-we-choose')
        self.assertIsNotNone(target)
        self.assertIn('How we choose and verify', about.get_text())
        self.assertIn('90-day', about.get_text())
        self.assertNotIn('reviewed', about.get_text().lower())
        for path in ROUNDUPS + ['/guides/what-is-a-swipe-file/', '/guides/ad-swipe-file/']:
            soup = soup_for(path)
            link = soup.select_one('a[href="/about/#how-we-choose"]')
            self.assertIsNotNone(link, path)
            self.assertEqual(link.get_text(strip=True), 'How we choose and verify', path)

    def test_expanded_records_use_standardized_cells(self):
        soup = soup_for('/guides/mobbin-alternatives/')
        record = soup.select_one('details.record')
        self.assertIsNotNone(record)
        labels = [node.get_text(strip=True) for node in record.select('.rec-label')]
        for needed in ('Pricing', 'Best for', 'MCP', 'Free access', 'Clients'):
            if needed == 'MCP' and 'MCP' not in labels:
                continue
            self.assertIn(needed, labels)
        self.assertIsNone(record.select_one('.cell-more'))
        self.assertNotIn('More', record.get_text())
        self.assertNotIn('documented; free access', record.get_text())


if __name__ == '__main__':
    unittest.main()
