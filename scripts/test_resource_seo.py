"""Search-title overrides for resource pages, and the unchanged title format everywhere else."""
from pathlib import Path
import json
import os
import re
import unittest
from bs4 import BeautifulSoup
import landing_pages

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(os.environ.get('BUILD_DIR', str(ROOT / 'dist')))
SITE = 'https://agentswipefile.com'
RESOURCES = {r['slug']: r for r in json.loads((ROOT / 'data/resources.json').read_text())}
SEO = json.loads((ROOT / 'data/resource-seo.json').read_text())
META = json.loads((ROOT / 'data/resource-meta.json').read_text())
OVERRIDES = ('impeccable', 'mobbin', 'taste-skill', 'remotion', 'penpot', 'mcp-for-blender', 'darkugc')
SAMPLE = ('bassline', 'refero', 'posts-design', 'hyperframes', 'awesome-mcp-servers')
NO_MCP = ('impeccable', 'taste-skill', 'remotion')
VOLUME = re.compile(r'search volume|DataForSEO|searches/mo|\b1,900\b|\b1,300\b|\b5,400\b')


def expected_default_title(name):
    title = name + ' Guide'
    if 'Agent Swipe File' not in title:
        title += ' | Agent Swipe File'
    return title


def page(slug):
    soup = BeautifulSoup((OUT / 'resources' / slug / 'index.html').read_text(), 'html.parser')
    graph = json.loads(soup.select_one('script[type="application/ld+json"]').string)['@graph']
    webpage = next(node for node in graph if node.get('@id', '').endswith('#webpage'))
    article = next(node for node in graph if node.get('@type') == 'Article')
    about = next(node for node in graph if node.get('@id') == webpage['about']['@id'])
    return soup, webpage, article, about


class ResourceSeoTests(unittest.TestCase):
    def test_override_file_is_exactly_the_listed_slugs(self):
        self.assertEqual(list(SEO), list(OVERRIDES))
        for entry in SEO.values():
            self.assertLessEqual(len(entry['description']), 155)
            self.assertNotIn('Agent Swipe File', entry['title'])

    def test_override_pages_render_search_title_and_h1(self):
        for slug in OVERRIDES:
            entry = SEO[slug]
            record = RESOURCES[slug]
            soup, webpage, article, about = page(slug)
            title = soup.title.get_text()
            meta = soup.select_one('meta[name="description"]')['content']
            h1 = soup.h1.get_text()
            self.assertEqual(title, entry['title'] + ' | Agent Swipe File', slug)
            self.assertEqual(soup.select_one('meta[property="og:title"]')['content'], title, slug)
            twitter = soup.select_one('meta[name="twitter:title"]')
            if twitter is not None:
                self.assertEqual(twitter['content'], title, slug)
            self.assertEqual(meta, entry['description'], slug)
            self.assertEqual(soup.select_one('meta[property="og:description"]')['content'], meta, slug)
            self.assertEqual(h1, entry['h1'], slug)
            self.assertEqual(webpage['name'], entry['title'], slug)
            self.assertEqual(article['headline'], entry['title'], slug)
            self.assertEqual(about['name'], record['name'], slug)
            self.assertEqual(article['description'], record['description'], slug)
            hero = soup.select_one('.resource-hero')
            self.assertEqual(hero.p.get_text(), entry.get('subtitle') or record['description'], slug)
            self.assertLessEqual(len(title), 60, slug) if slug in ('mobbin', 'darkugc') else None
            self.assertEqual(soup.select_one('link[rel=canonical]')['href'], f'{SITE}/resources/{slug}/', slug)
            twin = (OUT / 'resources' / f'{slug}.md').read_text()
            if slug == 'mobbin':
                self.assertTrue(twin.startswith(f'# {entry["h1"]}\n'), slug)
                self.assertIn(entry['description'], twin, slug)
                self.assertIn(record['description'], twin, slug)
            else:
                self.assertTrue(twin.startswith(f'# {record["name"]}\n'), slug)
            self.assertIsNone(VOLUME.search(title + '\n' + meta + '\n' + h1), slug)
            if slug == 'mcp-for-blender':
                reviewed_title, reviewed_meta, reviewed_answer = landing_pages.blender_copy()
                self.assertEqual(entry['title'], reviewed_title)
                self.assertEqual(entry['description'], reviewed_meta)
                self.assertEqual(entry['directAnswer'], reviewed_answer)
                answer = hero.select_one('.direct-answer')
                self.assertIsNotNone(answer)
                self.assertEqual(answer.get_text(), reviewed_answer)
                self.assertIn('not a Blender Foundation product', answer.get_text())
                self.assertIn('not a Blender Foundation product', record['description'])
            else:
                self.assertIsNone(hero.select_one('.direct-answer'), slug)
                self.assertNotIn('directAnswer', entry, slug)

    def test_mcp_and_skill_words_follow_the_catalog(self):
        for slug in NO_MCP:
            soup = page(slug)[0]
            head = ' '.join([
                soup.title.get_text(),
                soup.h1.get_text(),
                soup.select_one('meta[name="description"]')['content'],
            ])
            self.assertNotIn('MCP', head, slug)
            self.assertIn('Claude', head, slug)
        for slug in ('penpot', 'mcp-for-blender'):
            soup = page(slug)[0]
            self.assertIn('MCP', soup.title.get_text(), slug)
            self.assertIn('MCP', soup.h1.get_text(), slug)
            head = soup.title.get_text() + '\n' + soup.h1.get_text() + '\n' + soup.select_one('meta[name="description"]')['content']
            self.assertIsNone(re.search(r'\bskills?\b', head, re.I), slug)
        soup = page('mobbin')[0]
        self.assertEqual(soup.title.get_text(), 'Mobbin: what it is, pricing and free plan | Agent Swipe File')
        self.assertEqual(soup.h1.get_text(), 'Mobbin: what it is and what it costs')
        self.assertEqual(
            soup.select_one('meta[name="description"]')['content'],
            'Mobbin is a library of real app screens and flows. It has a free plan, Pro at $10 a month billed yearly, and MCP access on paid plans.',
        )
        self.assertLessEqual(len(soup.title.get_text()), 60)
        glance = soup.select_one('.r-glance').get_text(' ', strip=True)
        self.assertIn('Price', glance)
        self.assertIn('Pro: $10/mo (billed yearly)', glance)
        self.assertIn('Yes', glance)
        self.assertNotIn('Check the source', glance)
        self.assertNotIn('Not stated', glance)
        self.assertIsNotNone(soup.select_one('a[href*="mobbin.com/pricing"]'))
        mentioned = soup.select_one('.r-mentioned').get_text(' ', strip=True)
        self.assertIn('Mentioned in', mentioned)
        self.assertIn(', ', mentioned)
        head = soup.title.get_text() + '\n' + soup.h1.get_text() + '\n' + soup.select_one('meta[name="description"]')['content']
        self.assertIsNone(re.search(r'\bskills?\b', head, re.I))
        self.assertIn('MCP', soup.get_text())

    def test_other_resource_pages_keep_the_catalog_title(self):
        for slug in SAMPLE:
            self.assertNotIn(slug, SEO)
        for slug, record in RESOURCES.items():
            if slug in SEO:
                continue
            soup, webpage, article, about = page(slug)
            self.assertEqual(soup.title.get_text(), expected_default_title(record['name']), slug)
            self.assertEqual(soup.h1.get_text(), record['name'], slug)
            expected_meta = META.get(slug) or record['description']
            self.assertEqual(soup.select_one('meta[name="description"]')['content'], expected_meta, slug)
            self.assertEqual(soup.select_one('meta[property="og:description"]')['content'], expected_meta, slug)
            self.assertEqual(webpage['name'], record['name'] + ' resource guide', slug)
            self.assertEqual(article['headline'], record['name'] + ': reference guide and agent brief', slug)
            self.assertEqual(about['name'], record['name'], slug)
            self.assertIsNone(soup.select_one('.resource-hero .direct-answer'), slug)


if __name__ == '__main__':
    unittest.main()
