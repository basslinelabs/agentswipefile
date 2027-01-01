"""Search-title override for the email library hub, and the unchanged titles everywhere else."""
from pathlib import Path
import json
import os
import re
import unittest
from bs4 import BeautifulSoup
import build

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(os.environ.get('BUILD_DIR', str(ROOT / 'dist')))
SITE = 'https://agentswipefile.com'
SEO = json.loads((ROOT / 'data/page-seo.json').read_text())
LIBRARY = '/libraries/emails/'
UGC = '/libraries/ugc/'
GUIDE = '/guides/email-inspiration-by-campaign/'
PHRASE = 'email design inspiration'
VOLUME = re.compile(r'search volume|DataForSEO|searches/mo|\bCPC\b')
UNCHANGED = ('ads', 'sms', 'apps')


def graph_of(path):
    soup = BeautifulSoup((OUT / path.strip('/') / 'index.html').read_text(), 'html.parser')
    graph = json.loads(soup.select_one('script[type="application/ld+json"]').string)['@graph']
    return soup, graph


class PageSeoTests(unittest.TestCase):
    def test_override_file_is_the_email_hub_and_the_campaign_guide(self):
        guides = {
            GUIDE,
            '/guides/choose-ad-inspiration/',
            '/guides/design-md/',
            '/guides/ugc-reference-to-brief/',
            '/guides/sms-marketing-examples/',
            '/guides/agent-skills-directory/',
            '/guides/mobbin-mcp/',
            '/guides/claude-skills-for-marketing/',
            '/guides/ad-swipe-file/',
            '/guides/design-inspiration-mcp/',
            '/guides/frontend-design-skill/',
            '/guides/claude-design/',
            '/guides/stitch-cli-design-skills/',
            '/guides/do-agent-skills-help/',
            '/guides/mobbin-alternatives/',
            '/guides/what-is-a-swipe-file/',
            '/guides/facebook-ad-examples/',
            '/guides/creative-brief-template/',
            '/guides/21st-dev-mcp/',
            '/guides/ai-ugc-ad-workflow/',
            '/guides/static-meta-ad-workflow/',
            '/guides/ai-lifecycle-email-workflow/',
            '/guides/ai-landing-page-workflow/',
            '/guides/ai-video-product-ad-workflow/',
            '/guides/ai-app-onboarding-paywall-workflow/',
            '/guides/higgsfield-mcp/',
            '/guides/skills-sh-malware/',
            '/guides/email-marketing-examples/',
            '/guides/tiktok-ad-examples/',
            '/guides/ugc-ad-examples/',
            '/guides/saas-landing-page-examples/',
            '/guides/social-media-ad-examples/',
        }
        self.assertEqual(set(SEO), {LIBRARY, UGC, '/libraries/design/'} | guides)
        for path in guides:
            entry = SEO[path]
            self.assertRegex(entry['published'], r'^\d{4}-\d{2}-\d{2}$', path)
            self.assertRegex(entry['modified'], r'^\d{4}-\d{2}-\d{2}$', path)
            self.assertLessEqual(entry['published'], entry['modified'], path)
        library = SEO[LIBRARY]
        self.assertEqual(set(library), {'title', 'description', 'h1'})
        self.assertLessEqual(len(library['description']), 155)
        self.assertLess(len(library['title'] + ' | Agent Swipe File'), 60)
        self.assertNotIn('Agent Swipe File', library['title'])
        self.assertEqual(library['title'].lower().count(PHRASE), 1)
        self.assertEqual(library['h1'].lower().count(PHRASE), 1)
        self.assertEqual(library['description'].lower().count(PHRASE), 1)
        ugc = SEO[UGC]
        self.assertEqual(set(ugc), {'title', 'description', 'h1'})
        self.assertLessEqual(len(ugc['description']), 155)
        self.assertLess(len(ugc['title'] + ' | Agent Swipe File'), 60)
        self.assertEqual(ugc['title'].lower().count('ugc examples'), 1)
        self.assertEqual(ugc['h1'].lower().count('ugc examples'), 1)
        self.assertEqual(ugc['description'].lower().count('ugc examples'), 1)
        guide = SEO[GUIDE]
        self.assertEqual(set(guide), {'description', 'published', 'modified'})
        self.assertEqual(guide['description'].lower().count(PHRASE), 1)
        self.assertLessEqual(len(guide['description']), 155)
        self.assertEqual(build.CATEGORIES['emails'][1], 'Email inspiration libraries')
        self.assertTrue(build.CATEGORIES['emails'][2].startswith('Explore campaign archives'))
        builtin = next(item for item in build.GUIDES if item[0] == 'email-inspiration-by-campaign')
        self.assertEqual(builtin[1], 'Email design inspiration by campaign')
        self.assertEqual(builtin[2], 'Choose email inspiration by the job the message needs to do, not just the visual style.')

    def test_email_library_uses_the_search_title(self):
        entry = SEO[LIBRARY]
        soup, graph = graph_of(LIBRARY)
        title = entry['title'] + ' | Agent Swipe File'
        webpage = next(node for node in graph if node.get('@id', '').endswith('#webpage'))
        topic = next(node for node in graph if node.get('@id', '').endswith('#topic'))
        self.assertEqual(soup.title.get_text(), title)
        self.assertEqual(soup.select_one('meta[property="og:title"]')['content'], title)
        twitter = soup.select_one('meta[name="twitter:title"]')
        if twitter is not None:
            self.assertEqual(twitter['content'], title)
        meta = soup.select_one('meta[name="description"]')['content']
        self.assertEqual(meta, entry['description'])
        self.assertEqual(soup.select_one('meta[property="og:description"]')['content'], meta)
        self.assertEqual(soup.h1.get_text(), entry['h1'])
        intro = soup.select_one('.studio-collection-heading .category-description')
        self.assertEqual(intro.get_text(), meta)
        self.assertEqual(webpage['@type'], 'CollectionPage')
        self.assertEqual(webpage['name'], entry['title'])
        self.assertEqual(webpage['description'], meta)
        self.assertEqual(topic['@type'], 'DefinedTerm')
        self.assertEqual(topic['name'], 'Emails')
        self.assertEqual(topic['description'], meta)
        crumbs = soup.select_one('nav.breadcrumbs').get_text(' ', strip=True)
        self.assertIn('Emails', crumbs)
        self.assertNotIn(PHRASE, crumbs.lower())
        self.assertEqual(soup.select_one('link[rel=canonical]')['href'], SITE + LIBRARY)
        self.assertNotIn('Email inspiration libraries', soup.get_text(' ', strip=True))
        self.assertNotIn('Explore campaign archives, lifecycle examples, and email-design collections.', str(soup))
        guide = soup.select_one('.category-guide')
        self.assertEqual(guide.select_one('a[href="/guides/sms-marketing-examples/"]').get_text(), 'SMS marketing examples')
        self.assertIn('DTC retention programs run email and SMS together', guide.get_text())
        self.assertIsNotNone(guide.select_one('a[href="/guides/email-inspiration-by-campaign/"]'))
        self.assertIsNone(VOLUME.search(soup.get_text(' ', strip=True)))
        self.assertIsNone(VOLUME.search(soup.title.get_text() + meta))

    def test_campaign_guide_keeps_its_title_and_adds_the_phrase_once(self):
        entry = SEO[GUIDE]
        soup, graph = graph_of(GUIDE)
        webpage = next(node for node in graph if node.get('@id', '').endswith('#webpage'))
        article = next(node for node in graph if node.get('@type') == 'Article')
        self.assertEqual(soup.title.get_text(), 'Email design inspiration by campaign | Agent Swipe File')
        self.assertEqual(soup.h1.get_text(), 'Email design inspiration by campaign')
        self.assertLess(len(soup.title.get_text()), 60)
        self.assertEqual(article['headline'], soup.h1.get_text())
        meta = soup.select_one('meta[name="description"]')['content']
        self.assertEqual(meta, entry['description'])
        self.assertEqual(soup.select_one('meta[property="og:description"]')['content'], meta)
        self.assertEqual(soup.select_one('meta[property="og:title"]')['content'], soup.title.get_text())
        self.assertEqual(webpage['description'], meta)
        self.assertEqual(article['description'], meta)
        tldr = soup.select_one('.text-hero .tldr')
        self.assertEqual(tldr.get_text(), meta)
        self.assertEqual(tldr.get_text().lower().count(PHRASE), 1)
        link = tldr.select_one('a')
        self.assertEqual(link['href'], LIBRARY)
        self.assertEqual(link.get_text(), PHRASE)
        for section in soup.select('.guide-main > section'):
            heading = section.find('h2')
            if heading and heading.get('id', '').startswith('note-') and heading.get_text().startswith(('Name', 'Look', 'Read', 'Turn')):
                self.assertNotIn(PHRASE, section.get_text().lower())
        self.assertIsNotNone(soup.select_one('a[href="/guides/sms-marketing-examples/"]'))
        self.assertEqual(soup.select_one('link[rel=canonical]')['href'], SITE + GUIDE)
        self.assertNotIn('Choose email inspiration by the job the message needs to do, not just the visual style.', str(soup))
        self.assertIsNone(VOLUME.search(soup.get_text(' ', strip=True)))
        index = BeautifulSoup((OUT / 'guides/index.html').read_text(), 'html.parser')
        card = index.select_one(f'a[href="{GUIDE}"]')
        self.assertEqual(card.select_one('.gi-desc').get_text(), meta)
        llms = (OUT / 'llms.txt').read_text()
        self.assertIn(SEO[LIBRARY]['description'], llms)
        self.assertIn(meta, llms)
        self.assertNotIn('Explore campaign archives, lifecycle examples, and email-design collections.', llms)
        self.assertNotIn('Choose email inspiration by the job the message needs to do, not just the visual style.', llms)

    def test_other_library_pages_keep_the_built_in_title(self):
        for key in UNCHANGED:
            self.assertNotIn(f'/libraries/{key}/', SEO)
            label, title, desc, _glyph = build.CATEGORIES[key]
            soup, graph = graph_of(f'/libraries/{key}/')
            webpage = next(node for node in graph if node.get('@id', '').endswith('#webpage'))
            topic = next(node for node in graph if node.get('@id', '').endswith('#topic'))
            self.assertEqual(soup.title.get_text(), title + ' | Agent Swipe File', key)
            self.assertEqual(soup.h1.get_text(), title, key)
            self.assertEqual(soup.select_one('meta[name="description"]')['content'], desc, key)
            self.assertEqual(soup.select_one('.category-description').get_text(), desc, key)
            self.assertEqual(webpage['name'], title, key)
            self.assertEqual(webpage['description'], desc, key)
            self.assertEqual(topic['name'], label, key)
            self.assertIsNone(soup.select_one('.category-guide a[href="/guides/sms-marketing-examples/"]'), key)
        ad = next(item for item in build.GUIDES if item[0] == 'choose-ad-inspiration')
        soup, _graph = graph_of('/guides/choose-ad-inspiration/')
        self.assertEqual(soup.select_one('meta[name="description"]')['content'], ad[2])
        self.assertIsNone(soup.select_one('.tldr a'))
        sitemap = (OUT / 'sitemap.xml').read_text()
        self.assertIn(SITE + LIBRARY, sitemap)
        self.assertIn(SITE + GUIDE, sitemap)
        self.assertEqual(sitemap.count('/libraries/'), len(build.CATEGORIES))

    def test_guide_faq_matches_jsonld_and_has_a_markdown_twin(self):
        for path in ('/guides/ad-swipe-file/', '/guides/mobbin-alternatives/'):
            soup, graph = graph_of(path)
            alternate = soup.select_one('link[rel="alternate"][type="text/markdown"]')
            self.assertIsNotNone(alternate, path)
            self.assertEqual(alternate['href'], SITE + path.rstrip('/') + '.md', path)
            twin = OUT / (path.strip('/') + '.md')
            self.assertTrue(twin.is_file(), path)
            faq = next(node for node in graph if node.get('@type') == 'FAQPage')
            rows = soup.select('details.faq-item')
            self.assertEqual(len(rows), len(faq['mainEntity']), path)
            self.assertTrue(rows[0].has_attr('open'), path)
            self.assertTrue(all(not row.has_attr('open') for row in rows[1:]), path)
            for row, question in zip(rows, faq['mainEntity']):
                self.assertEqual(row.select_one('summary').get_text(strip=True), question['name'], path)
                visible = re.sub(r'\s+', ' ', row.select_one('p').get_text(' ', strip=True))
                self.assertEqual(visible, question['acceptedAnswer']['text'], path)
            self.assertIsNotNone(soup.select_one('.guide-rail .page-toc a[href^="#"]'), path)

    def test_homepage_links_priority_pages_from_main_content(self):
        soup = BeautifulSoup((OUT / 'index.html').read_text(), 'html.parser')
        main = soup.select_one('main')
        section = main.select_one('section.directory-pages')
        self.assertIsNotNone(section)
        self.assertIsNone(section.find_parent('footer'))
        self.assertIsNone(section.find_parent('nav'))
        self.assertIsNone(section.find_parent('header'))
        self.assertLess(str(main).find('directory-pages'), str(main).find('studio-footer'))
        expected = [
            ('/libraries/presentations/', 'Presentation inspiration libraries'),
            ('/agents/', 'The catalog, for agents'),
            ('/guides/mobbin-alternatives/', 'Mobbin alternatives for screens and flows'),
            ('/guides/mobbin-mcp/', 'Mobbin MCP plans, setup, and clients'),
            ('/guides/design-inspiration-mcp/', 'Design inspiration MCP servers'),
            ('/guides/sms-marketing-examples/', 'SMS marketing examples for DTC brands'),
            ('/guides/claude-skills-for-marketing/', 'Claude skills for marketing, by job'),
            ('/guides/ad-swipe-file/', 'Ad swipe file: where to find DTC ad examples and how to keep your own'),
            ('/guides/agent-skills-directory/', 'Agent skills directory: browse skills, Claude Code lists, and MCP servers'),
            ('/guides/email-inspiration-by-campaign/', 'Email design inspiration by campaign'),
            ('/guides/frontend-design-skill/', 'Frontend design skill for interface work'),
            ('/guides/design-md/', 'DESIGN.md examples and the spec'),
            ('/guides/claude-design/', 'Claude Design moved into Claude'),
        ]
        links = [(anchor['href'], anchor.get_text(strip=True)) for anchor in section.select('a')]
        self.assertEqual(links, expected)
        for anchor in section.select('a'):
            self.assertIsNone(anchor.find('svg'))
            self.assertNotIn('→', anchor.get_text())
        guides = BeautifulSoup((OUT / 'guides/index.html').read_text(), 'html.parser')
        guide_main = guides.select_one('main')
        slugs = sorted(path.parent.name for path in (OUT / 'guides').glob('*/index.html'))
        self.assertGreaterEqual(len(slugs), 16)
        for slug in slugs:
            anchor = guide_main.select_one(f'a[href="/guides/{slug}/"]')
            self.assertIsNotNone(anchor, slug)
            self.assertIsNone(anchor.find_parent('footer'), slug)
            self.assertIsNone(anchor.find_parent('header'), slug)
        self.assertIsNone(guide_main.select_one('a[href="/libraries/presentations/"]'))
