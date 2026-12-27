"""Build checks for the guide and comparison pages."""
from pathlib import Path
import json
import os
import re
import unittest
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(os.environ.get('BUILD_DIR', str(ROOT / 'dist')))
SITE = 'https://agentswipefile.com'
RES = json.loads((ROOT / 'data/resources.json').read_text())
BY = {r['slug']: r for r in RES}
PATHS = [
    '/guides/claude-skills-for-marketing/',
    '/guides/ad-swipe-file/',
    '/guides/design-inspiration-mcp/',
    '/compare/remotion-vs-hyperframes/',
    '/compare/impeccable-vs-ui-ux-pro-max/',
    '/guides/design-md/',
    '/guides/frontend-design-skill/',
    '/guides/claude-design/',
    '/guides/stitch-cli-design-skills/',
    '/guides/do-agent-skills-help/',
    '/guides/mobbin-alternatives/',
]
DEFERRED = ['Revideo', 'Motion Canvas', 'adswipefile.com', 'Atria', 'designtaste', 'inspoai', 'Banani', 'Screenlane', 'designmd.co', 'designmd.sh', 'md-design.io']

def words(text):
    return re.findall(r"[A-Za-z0-9][A-Za-z0-9'’.-]*", text)

class LandingTests(unittest.TestCase):
    def test_pages_have_valid_jsonld_and_catalog_prices(self):
        catalog = json.dumps(RES)
        for path in PATHS:
            soup = BeautifulSoup((OUT / path.strip('/') / 'index.html').read_text(), 'html.parser')
            self.assertEqual(len(soup.find_all('h1')), 1, path)
            scripts = soup.select('script[type="application/ld+json"]')
            self.assertEqual(len(scripts), 1, path)
            graph = json.loads(scripts[0].string)['@graph']
            ids = [node['@id'] for node in graph]
            self.assertEqual(len(ids), len(set(ids)), path)
            article = next(node for node in graph if node.get('@type') == 'Article')
            self.assertEqual(article['headline'], soup.h1.get_text())
            publication = json.loads((ROOT / 'data/publication.json').read_text())
            if path.startswith('/guides/'):
                seo = json.loads((ROOT / 'data/page-seo.json').read_text())[path]
                self.assertEqual(article['datePublished'], seo['published'] + 'T00:00:00Z')
                self.assertEqual(article['dateModified'], seo['modified'] + 'T00:00:00Z')
                self.assertNotEqual(article['datePublished'], publication['contentModifiedAt'])
            else:
                self.assertEqual(article['dateModified'], publication['contentModifiedAt'])
            answer = soup.select_one('.direct-answer').get_text(' ', strip=True)
            self.assertEqual(article['description'], answer)
            sentences = [part for part in re.split(r'(?<=[.!?])\s+', answer) if part.strip()]
            self.assertTrue(1 <= len(sentences) <= 2, (path, len(sentences), answer))
            self.assertLessEqual(len(words(answer)), 45, (path, len(words(answer))))
            self.assertNotIn('Last checked', soup.get_text(' ', strip=True))
            self.assertIsNone(soup.select_one('.callout'))
            self.assertIsNone(soup.select_one('.checked-line'))
            self.assertNotIn('We did not', soup.get_text())
            self.assertNotIn('Not stated', soup.get_text())
            faq = next(node for node in graph if node.get('@type') == 'FAQPage')
            visible = soup.get_text()
            for question in faq['mainEntity']:
                self.assertIn(question['name'], visible)
                self.assertIn(question['acceptedAnswer']['text'], visible)
            for listing in [node for node in graph if node.get('@type') == 'ItemList']:
                self.assertEqual(listing['numberOfItems'], len(listing['itemListElement']))
                for item in listing['itemListElement']:
                    self.assertTrue(item['url'].startswith('https://'))
            text = soup.get_text(' ', strip=True)
            for name in DEFERRED:
                self.assertNotIn(name.lower(), text.lower())
            self.assertIsNone(re.search(r'\bstars?\b', text))
            self.assertIsNone(re.search(r'search volume|DataForSEO|\bCPC\b|searches/mo', text))
            self.assertNotIn('Bassline', text)
            linked = {a['href'].strip('/').split('/')[-1] for a in soup.select('a[href^="/resources/"]')}
            self.assertNotIn('Review before installing', text)
            self.assertIsNone(soup.select_one('.review-tag'))
            self.assertTrue(soup.select_one('.quick-pick'))
            self.assertTrue(soup.select_one('.page-toc'))
            self.assertTrue(soup.select_one('.direct-answer.tldr'))
            import landing_pages
            landing_pages.RES = BY
            for slug in linked:
                record = BY.get(slug)
                if not record or not record.get('reviewBeforeInstalling'):
                    continue
                self.assertIn(record['name'], text)
                record_row = soup.select_one(f'details.record[id="{slug}"]')
                if record_row:
                    note = landing_pages.clean(record['editorialNote'])
                    self.assertGreater(len(note), 40)
                    self.assertIn(note[:48], record_row.get_text(' ', strip=True))
            for amount in re.findall(r'\$\d[\d,]*(?:\.\d+)?', text):
                self.assertIn(amount, catalog, (path, amount))
        penpot = (OUT / 'guides/design-inspiration-mcp/index.html').read_text()
        self.assertIn('penpot-mcp', penpot)
        self.assertIn('2026-02-03', penpot)
        self.assertIn('help.penpot.app/mcp/', penpot)
        self.assertIsNone(re.search(r'Penpot MCP(?: server)? is archived|the MCP is archived|MCP is archived', penpot))
        design = (OUT / 'guides/design-md/index.html').read_text()
        self.assertIn('github.com/google-labs-code/design.md', design)
        self.assertIn('utm_source=agentswipefile', design)
        self.assertIn('href="/guides/stitch-cli-design-skills/"', design)
        self.assertNotIn('stitch login', design)
        self.assertNotIn('VALIDATION_ERROR', design)
        front = (OUT / 'guides/frontend-design-skill/index.html').read_text()
        self.assertIn('skills/frontend-design/SKILL.md', front)
        front_text = BeautifulSoup(front, 'html.parser').get_text()
        self.assertIn("don't read as templated defaults", front_text)
        blender = BeautifulSoup((OUT / 'resources/mcp-for-blender/index.html').read_text(), 'html.parser')
        self.assertIn('Blender MCP:', blender.title.get_text())
        blender_answer = blender.select_one('.direct-answer').get_text()
        blender_sentences = [part for part in re.split(r'(?<=[.!?])\s+', blender_answer.strip()) if part.strip()]
        self.assertTrue(1 <= len(blender_sentences) <= 2, blender_answer)
        self.assertLessEqual(len(words(blender_answer)), 45)
        self.assertIn("not a Blender Foundation product", blender.get_text())

    def test_sms_marketing_examples_uses_catalog_records(self):
        path = '/guides/sms-marketing-examples/'
        page = OUT / 'guides/sms-marketing-examples/index.html'
        self.assertTrue(page.is_file(), path)
        soup = BeautifulSoup(page.read_text(), 'html.parser')
        self.assertEqual(len(soup.find_all('h1')), 1)
        self.assertEqual(soup.h1.get_text(), 'SMS marketing examples: libraries for DTC brands')
        self.assertTrue(soup.title.get_text().startswith('SMS Marketing Examples: Libraries for DTC Brands'))
        answer = soup.select_one('.direct-answer.tldr').get_text(' ', strip=True)
        self.assertIn('SMS marketing examples', answer)
        sms_sentences = [part for part in re.split(r'(?<=[.!?])\s+', answer) if part.strip()]
        self.assertTrue(1 <= len(sms_sentences) <= 2, answer)
        self.assertLessEqual(len(words(answer)), 45)
        self.assertGreaterEqual(len(soup.select('.quick-picks .resource-card')), 8)
        self.assertGreaterEqual(len(soup.select('.quick-picks .save-button')), 8)
        for card in soup.select('.quick-picks .resource-card'):
            self.assertTrue(card.select_one('.card-preview img[width][height]'))
            self.assertTrue(card.select_one('.vendor-icon'))
            self.assertTrue(card.select_one('.card-line'))
            self.assertTrue(card.select_one('button.save-button[data-save]'))
        self.assertIsNotNone(soup.select_one('.icon-table'))
        headers = [header.get_text(strip=True) for header in soup.select('.icon-table thead th')]
        for label in ('Welcome', 'Abandoned cart', 'Launch / drop', 'BFCM / promo', 'Win-back', 'Flows'):
            self.assertIn(label, headers)
        text = soup.get_text(' ', strip=True)
        self.assertNotIn('Not stated', text)
        self.assertNotIn('Last checked', text)
        self.assertNotIn('We did not', text)
        self.assertIsNone(soup.select_one('.callout'))
        self.assertIsNone(soup.select_one('.checked-line'))
        self.assertIn('TCPA', text)
        self.assertIn('November 27', text)
        self.assertNotIn('Review before installing', text)
        self.assertIsNone(soup.select_one('.review-tag'))
        self.assertIsNone(re.search(r'\bstars?\b|search volume|DataForSEO|\bCPC\b|searches/mo', text))
        self.assertNotIn('Milled', text)
        linked = {anchor['href'].strip('/').split('/')[-1] for anchor in soup.select('a[href^="/resources/"]')}
        expected = {
            'attentive-texts-we-love', 'recart-campaign-library', 'tiny-texts', 'messageduck',
            'klaviyo-flow-library', 'postscript-flow-templates', 'panoramata-sms', 'mailcharts', 'panoramata',
        }
        self.assertTrue(expected <= linked)
        self.assertNotIn('milled', linked)
        catalog = json.dumps(RES)
        for amount in re.findall(r'\$\d[\d,]*(?:\.\d+)?', text):
            self.assertIn(amount, catalog, amount)
        self.assertIsNotNone(soup.select_one('a[href="/guides/email-inspiration-by-campaign/"]'))
        self.assertIn('DTC retention programs run email and SMS together', text)
        shelf = next(p for p in soup.select('p') if 'different shelf' in p.get_text())
        self.assertIsNotNone(shelf.select_one('a[href="/libraries/emails/"]'))
        self.assertEqual(shelf.select_one('a[href="/libraries/emails/"]').get_text(), 'email libraries')
        graph = json.loads(soup.select_one('script[type="application/ld+json"]').string)['@graph']
        article = next(node for node in graph if node.get('@type') == 'Article')
        self.assertEqual(article['headline'], soup.h1.get_text())
        self.assertEqual(article['description'], answer)
        sitemap = (OUT / 'sitemap.xml').read_text()
        self.assertIn(SITE + path, sitemap)
        self.assertIn(path.rstrip('/'), (OUT / 'llms.txt').read_text())
        index = BeautifulSoup((OUT / 'guides/index.html').read_text(), 'html.parser')
        self.assertIsNotNone(index.select_one(f'a[href="{path}"]'))
        email = BeautifulSoup((OUT / 'guides/email-inspiration-by-campaign/index.html').read_text(), 'html.parser')
        self.assertIsNotNone(email.select_one(f'a[href="{path}"]'))
        sms_library = BeautifulSoup((OUT / 'libraries/sms/index.html').read_text(), 'html.parser')
        self.assertIsNotNone(sms_library.select_one(f'a[href="{path}"]'))
        for slug in expected:
            resource = BeautifulSoup((OUT / 'resources' / slug / 'index.html').read_text(), 'html.parser')
            self.assertIsNotNone(resource.select_one(f'a[href="{path}"]'), slug)

    def test_agent_skills_directory_builds_from_catalog(self):
        path = '/guides/agent-skills-directory/'
        page = OUT / 'guides/agent-skills-directory/index.html'
        self.assertTrue(page.is_file(), path)
        soup = BeautifulSoup(page.read_text(), 'html.parser')
        self.assertEqual(len(soup.find_all('h1')), 1)
        self.assertTrue(soup.h1.get_text().startswith('Agent skills directory'))
        self.assertTrue(soup.title.get_text().startswith('Agent Skills Directory'))
        self.assertIsNotNone(soup.select_one('.direct-answer.tldr'))
        self.assertIsNotNone(soup.select_one('.page-toc a[href^="#"]'))
        self.assertIsNone(soup.select_one('.tldr-kicker'))
        self.assertGreaterEqual(len(soup.select('.quick-pick')), 6)
        for pick in soup.select('.quick-pick'):
            self.assertTrue(pick.select_one('img[width][height]'))
            self.assertIsNone(pick.select_one('.fact-chip'))
            self.assertIsNone(pick.select_one('.asset-tag'))
            self.assertNotIn('Checked', pick.get_text())
        self.assertIsNone(soup.select_one('.resource-card .fact-chip'))
        self.assertIsNone(soup.select_one('.resource-card .asset-tag'))
        self.assertGreaterEqual(len(soup.select('.icon-table .job-band')), 6)
        self.assertIn('Awesome Claude Code', soup.get_text())
        self.assertIn('Awesome MCP Servers', soup.get_text())
        text = soup.get_text(' ', strip=True)
        self.assertNotIn('Review before installing', text)
        self.assertIsNone(soup.select_one('.review-tag'))
        self.assertIsNone(re.search(r'\bstars?\b', text))
        self.assertIsNone(re.search(r'search volume|DataForSEO|\bCPC\b|searches/mo', text))
        linked = []
        for anchor in soup.select('a[href^="/resources/"]'):
            slug = anchor['href'].strip('/').split('/')[-1]
            self.assertIn(slug, BY, slug)
            linked.append(slug)
        expected = {
            'skills-sh', 'awesome-agent-skills', 'anthropic-skills', 'marketing-skills', 'ui-skills',
            'impeccable', 'taste-skill', 'ui-ux-pro-max', 'awesome-claude-code', 'awesome-claude-code-subagents',
            'awesome-mcp-servers', 'awesome-copilot', 'claude-cookbooks', 'inspo-mcp',
        }
        self.assertTrue(expected <= set(linked))
        graph = json.loads(soup.select_one('script[type="application/ld+json"]').string)['@graph']
        article = next(node for node in graph if node.get('@type') == 'Article')
        self.assertEqual(article['headline'], soup.h1.get_text())
        self.assertEqual(article['description'], soup.select_one('.direct-answer').get_text(' ', strip=True))
        self.assertTrue(any(node.get('@type') == 'FAQPage' for node in graph))
        sitemap = (OUT / 'sitemap.xml').read_text()
        self.assertIn(SITE + path, sitemap)
        self.assertIn(path.rstrip('/'), (OUT / 'llms.txt').read_text())
        index = BeautifulSoup((OUT / 'guides/index.html').read_text(), 'html.parser')
        self.assertIsNotNone(index.select_one(f'a[href="{path}"]'))
        for guide in ('claude-skills-for-marketing', 'design-inspiration-mcp', 'frontend-design-skill'):
            other = BeautifulSoup((OUT / 'guides' / guide / 'index.html').read_text(), 'html.parser')
            self.assertIsNotNone(other.select_one(f'a[href="{path}"]'), guide)
        skills = BeautifulSoup((OUT / 'collections/agent-skills/index.html').read_text(), 'html.parser')
        self.assertIsNotNone(skills.select_one(f'a[href="{path}"]'))
        for slug in expected:
            resource = BeautifulSoup((OUT / 'resources' / slug / 'index.html').read_text(), 'html.parser')
            self.assertIsNotNone(resource.select_one(f'a[href="{path}"]'), slug)

    def test_claude_skills_for_marketing_is_grouped_by_job(self):
        path = '/guides/claude-skills-for-marketing/'
        soup = BeautifulSoup((OUT / 'guides/claude-skills-for-marketing/index.html').read_text(), 'html.parser')
        self.assertTrue(soup.h1.get_text().startswith('Claude skills for marketing'))
        self.assertTrue(soup.title.get_text().startswith('Claude Skills for Marketing'))
        self.assertIsNotNone(soup.select_one('.direct-answer.tldr'))
        self.assertGreaterEqual(len(soup.select('.quick-pick')), 6)
        for pick in soup.select('.quick-pick'):
            self.assertTrue(pick.select_one('img[width][height]'))
            self.assertIsNotNone(pick.select_one('.vendor-icon'))
        self.assertGreaterEqual(len(soup.select('.icon-table .job-band')), 6)
        bands = [band.get_text(strip=True) for band in soup.select('.icon-table .job-band')]
        for label in ('Copy and content', 'Landing pages', 'Email', 'Ads and short-form creative', 'Product video'):
            self.assertIn(label, bands)
        text = soup.get_text(' ', strip=True)
        self.assertNotIn('Review before installing', text)
        self.assertIsNone(re.search(r'\bstars?\b|search volume|DataForSEO|\bCPC\b|searches/mo', text))
        linked = {a['href'].strip('/').split('/')[-1] for a in soup.select('a[href^="/resources/"]')}
        featured = {
            'marketing-skills', 'anthropic-skills', 'curated', 'impeccable', 'taste-skill', 'ui-ux-pro-max',
            'email-love', 'before-click', 'gethookd', 'hookest', 'video-shotcraft', 'remotion', 'hyperframes',
            'ui-skills', 'marketing-mcp',
        }
        self.assertTrue(featured <= linked)
        padded = {'skills-sh', 'awesome-agent-skills', 'awesome-copilot', 'refero', 'appllama', 'adpromptlab', 'foreplay', 'lemo-opuscar'}
        self.assertTrue(padded.isdisjoint(linked))
        graph = json.loads(soup.select_one('script[type="application/ld+json"]').string)['@graph']
        self.assertTrue(any(node.get('@type') == 'FAQPage' for node in graph))
        listing = next(node for node in graph if node.get('@type') == 'ItemList' and 'marketing' in node.get('name', '').lower())
        self.assertEqual(listing['numberOfItems'], 13)
        index = BeautifulSoup((OUT / 'guides/index.html').read_text(), 'html.parser')
        self.assertIsNotNone(index.select_one(f'a[href="{path}"]'))
        directory = BeautifulSoup((OUT / 'guides/agent-skills-directory/index.html').read_text(), 'html.parser')
        self.assertIsNotNone(directory.select_one(f'a[href="{path}"]'))
        for slug in featured:
            resource = BeautifulSoup((OUT / 'resources' / slug / 'index.html').read_text(), 'html.parser')
            self.assertIsNotNone(resource.select_one(f'a[href="{path}"]'), slug)

    def test_mobbin_mcp_guide_is_the_setup_page(self):
        path = '/guides/mobbin-mcp/'
        page = OUT / 'guides/mobbin-mcp/index.html'
        self.assertTrue(page.is_file(), path)
        soup = BeautifulSoup(page.read_text(), 'html.parser')
        self.assertEqual(len(soup.find_all('h1')), 1)
        self.assertEqual(soup.h1.get_text(), 'Mobbin MCP: plans, setup, and clients')
        self.assertEqual(soup.title.get_text(), 'Mobbin MCP plans, setup, and clients | Agent Swipe File')
        self.assertLess(len(soup.title.get_text()), 60)
        meta = soup.select_one('meta[name="description"]')['content']
        self.assertLessEqual(len(meta), 155)
        self.assertIn('Mobbin MCP', meta)
        answer = soup.select_one('.direct-answer.tldr').get_text(' ', strip=True)
        sentences = [part for part in re.split(r'(?<=[.!?])\s+', answer) if part.strip()]
        self.assertTrue(1 <= len(sentences) <= 2, answer)
        self.assertLessEqual(len(words(answer)), 45)
        text = soup.get_text(' ', strip=True)
        self.assertIn('https://api.mobbin.com/mcp', text)
        self.assertIn('claude plugin marketplace add mobbin/skills', text)
        self.assertIn('copilot mcp add --transport http mobbin https://api.mobbin.com/mcp', text)
        self.assertIn('$10', text)
        self.assertIn('$16', text)
        self.assertIn('60 requests per 60 seconds', text)
        self.assertNotIn('Not stated', text)
        self.assertNotIn('Last checked', text)
        self.assertNotIn('We did not', text)
        self.assertIsNone(soup.select_one('.callout'))
        self.assertIsNone(re.search(r'search volume|DataForSEO|\bCPC\b|searches/mo', text))
        for heading in ('Claude Desktop and Web', 'Cursor', 'ChatGPT', 'Codex CLI', 'VS Code', 'Zed'):
            self.assertTrue(soup.find(lambda tag: tag.name in ('h2', 'h3') and heading in tag.get_text()))
        linked = {anchor['href'].split('?')[0].rstrip('/').split('/')[-1] for anchor in soup.select('a[href^="/resources/"]')}
        self.assertTrue({'refero', 'ui-sources', 'nicelydone', 'appllama'} <= linked)
        self.assertGreaterEqual(len(soup.select('.quick-pick')), 4)
        self.assertIsNotNone(soup.select_one('.icon-table'))
        graph = json.loads(soup.select_one('script[type="application/ld+json"]').string)['@graph']
        article = next(node for node in graph if node.get('@type') == 'Article')
        self.assertEqual(article['headline'], soup.h1.get_text())
        self.assertEqual(article['description'], answer)
        faq = next(node for node in graph if node.get('@type') == 'FAQPage')
        self.assertGreaterEqual(len(faq['mainEntity']), 3)
        for question in faq['mainEntity']:
            self.assertIn(question['name'], text)
            self.assertIn(question['acceptedAnswer']['text'], text)
        for anchor in soup.select('a[href^="http"]'):
            if 'agentswipefile.' in anchor['href']:
                continue
            self.assertIn('utm_source=agentswipefile', anchor['href'], anchor['href'])
            self.assertNotIn('api.mobbin.com', anchor['href'])
        sitemap = (OUT / 'sitemap.xml').read_text()
        self.assertIn(SITE + path, sitemap)
        self.assertIn(path.rstrip('/'), (OUT / 'llms.txt').read_text())
        index = BeautifulSoup((OUT / 'guides/index.html').read_text(), 'html.parser')
        card = index.select_one(f'a[href="{path}"]')
        self.assertIsNotNone(card)
        self.assertEqual(card.select_one('.gi-title').get_text(), 'Set up the Mobbin MCP')
        listing = BeautifulSoup((OUT / 'resources/mobbin/index.html').read_text(), 'html.parser')
        setup = listing.select_one('a[href="/guides/mobbin-mcp/"]')
        self.assertIsNotNone(setup)
        self.assertEqual(setup.get_text(), 'Set up the Mobbin MCP')
        self.assertEqual(listing.title.get_text(), 'Mobbin: what it is, pricing and free plan | Agent Swipe File')
        self.assertNotIn('How to Connect', listing.title.get_text())
        alternatives = BeautifulSoup((OUT / 'guides/mobbin-alternatives/index.html').read_text(), 'html.parser')
        self.assertIsNotNone(alternatives.select_one('a[href="/guides/mobbin-mcp/"]'))
        alt_meta = alternatives.select_one('meta[name="description"]')['content']
        self.assertIn('Mobbin alternatives', alt_meta)
        self.assertLessEqual(len(alt_meta), 155)
        self.assertLess(len(alternatives.title.get_text()), 60)
        self.assertEqual(alternatives.select_one('meta[property="og:description"]')['content'], alt_meta)
        alt_graph = json.loads(alternatives.select_one('script[type="application/ld+json"]').string)['@graph']
        alt_page = next(node for node in alt_graph if node.get('@id', '').endswith('#webpage'))
        self.assertEqual(alt_page['description'], alt_meta)
        comparison = BeautifulSoup((OUT / 'guides/design-inspiration-mcp/index.html').read_text(), 'html.parser')
        self.assertIsNotNone(comparison.select_one('a[href="/guides/mobbin-mcp/"]'))
        mobbin = BY['mobbin']
        self.assertFalse(mobbin['workflow']['integrations'][0]['connectionTested'])

    def test_resource_pages_keep_agent_facts_off_the_open_page(self):
        import build as site_builder
        self.assertEqual(site_builder.caveat_html({}), '')
        self.assertEqual(site_builder.caveat_html({'caveat': '  '}), '')
        shown = site_builder.caveat_html({'caveat': 'Footage stays with its owners. Link to posts; do not download them.'})
        self.assertIn('class="r-caveat"', shown)
        self.assertIn('Footage stays with its owners.', shown)
        glance = site_builder.glance_html(BY['ugc-formats'])
        self.assertIn('>Price<', glance)
        self.assertIn('>Free access<', glance)
        self.assertIn('>MCP<', glance)
        self.assertIn('>Agent skill<', glance)
        self.assertIn('>Clients<', glance)
        self.assertNotIn('Not stated', glance)
        self.assertNotIn('Unknown', glance)
        removed = (
            'A few things to check',
            'Use the reference. Keep the work yours.',
            'Confirm billing, regional pricing',
            'A GOOD FIT FOR',
            'BEFORE YOU ADD IT',
            'THE PLAN, IN CONTEXT',
            'Windsurf appears only',
            'Filter by hook, style, or a nearby brand.',
        )
        for record in RES:
            slug = record['slug']
            soup = BeautifulSoup((OUT / 'resources' / slug / 'index.html').read_text(), 'html.parser')
            text = soup.get_text(' ', strip=True)
            self.assertEqual(len(soup.select('.r-glance .r-cell')), 5, slug)
            self.assertEqual(
                [cell.select_one('.r-label').get_text() for cell in soup.select('.r-glance .r-cell')],
                ['Price', 'Free access', 'MCP', 'Agent skill', 'Clients'],
                slug,
            )
            self.assertEqual(len(soup.select('.r-best li')), 3, slug)
            titles = [node.get_text(strip=True) for node in soup.select('details.r-more > summary > span')]
            self.assertEqual(titles, ['Pricing, access and clients', 'Agent brief', '3 starter prompts'], slug)
            self.assertTrue(all(not node.has_attr('open') for node in soup.select('details.r-more')), slug)
            self.assertIsNone(soup.select_one('.workflow-limits'), slug)
            self.assertIsNone(soup.select_one('.badge-snippet'), slug)
            self.assertIsNone(soup.select_one('.facts-pricing'), slug)
            self.assertIsNone(soup.select_one('.plan-summary p'), slug)
            self.assertFalse(soup.select('.integration-list p'), slug)
            if not record.get('caveat'):
                self.assertIsNone(soup.select_one('.r-caveat'), slug)
            prompt = soup.select_one('.prompt-copy')
            self.assertIsNotNone(prompt, slug)
            self.assertIn(record['name'], text, slug)
            for phrase in removed:
                if phrase in ('Windsurf appears only', 'Filter by hook, style, or a nearby brand.') and slug != 'ugc-formats':
                    continue
                self.assertNotIn(phrase, text, slug)
            guide = (OUT / 'resources' / f'{slug}.md').read_text()
            self.assertIn('## Practical limits', guide, slug)
            self.assertIn('## Keep the work original', guide, slug)
            self.assertIn('## Editorial note', guide, slug)
        ugc_md = (OUT / 'resources/ugc-formats.md').read_text()
        self.assertIn('Windsurf appears only', ugc_md)
        self.assertIn('Filter by hook, style, or a nearby brand.', ugc_md)
        catalog = json.loads((OUT / 'catalog.json').read_text())
        self.assertTrue(all('caveat' not in record for record in catalog['resources']))

    def test_share_images_and_explainers(self):
        masthead = SITE + '/images/social-masthead-v1.png'
        pages = {
            '/guides/choose-ad-inspiration/': {
                'image': '/images/built-with/og-choose-ad-inspiration.jpg',
                'alt': 'Where to find your next ad reference: official ad libraries, swipe-file tools and creative-strategy collections.',
                'figure': '/images/built-with/explainer-choose-ad-inspiration.webp',
                'figureAlt': 'Three research questions mapped to three source types (official ad libraries, swipe-file tools, creative-strategy collections), then one brief built from three comparable references.',
                'width': '1200',
                'height': '760',
                'caption': 'Three questions, three source types, one brief.',
            },
            '/guides/design-md/': {
                'image': '/images/built-with/og-design-md.jpg',
                'alt': 'DESIGN.md: a YAML token block and Markdown sections for the fictional Northwind Pantry brand.',
                'figure': '/images/built-with/explainer-design-md.webp',
                'figureAlt': "Anatomy of a DESIGN.md: YAML tokens, then eight sections in fixed order (Overview to Do's and Don'ts), with lint, export and status notes.",
                'width': '1200',
                'height': '760',
                'caption': 'YAML tokens, then eight sections in order.',
            },
        }
        for path, expect in pages.items():
            soup = BeautifulSoup((OUT / path.strip('/') / 'index.html').read_text(), 'html.parser')
            graph = json.loads(soup.select_one('script[type="application/ld+json"]').string)['@graph']
            self.assertEqual(soup.select_one('meta[property="og:image"]')['content'], SITE + expect['image'], path)
            self.assertEqual(soup.select_one('meta[property="og:image:width"]')['content'], '1200', path)
            self.assertEqual(soup.select_one('meta[property="og:image:height"]')['content'], '630', path)
            self.assertEqual(soup.select_one('meta[property="og:image:alt"]')['content'], expect['alt'], path)
            self.assertEqual(soup.select_one('meta[name="twitter:image"]')['content'], SITE + expect['image'], path)
            figure = soup.select_one('figure.page-figure')
            self.assertIsNotNone(figure, path)
            image = figure.select_one('img')
            self.assertEqual(image['src'], expect['figure'], path)
            self.assertEqual(image['loading'], 'lazy', path)
            self.assertEqual(image['decoding'], 'async', path)
            self.assertEqual(image['width'], expect['width'], path)
            self.assertEqual(image['height'], expect['height'], path)
            self.assertEqual(image['alt'], expect['figureAlt'], path)
            self.assertNotIn('—', image['alt'] + figure.figcaption.get_text())
            self.assertEqual(figure.figcaption.get_text(strip=True), expect['caption'], path)
            if path.startswith('/guides/'):
                article = next(node for node in graph if node.get('@type') == 'Article')
                self.assertEqual(article['image'], SITE + expect['image'], path)
        choose = (OUT / 'guides/choose-ad-inspiration/index.html').read_text()
        choose_soup = BeautifulSoup(choose, 'html.parser')
        self.assertIsNotNone(choose_soup.select_one('.guide-layout .guide-rail .page-toc'))
        self.assertIsNotNone(choose_soup.select_one('.guide-main .quick-picks'))
        self.assertIsNotNone(choose_soup.select_one('.guide-main figure.page-figure'))
        self.assertIsNone(choose_soup.select_one('.guide-rail figure'))
        self.assertLess(choose.index('class="quick-picks"'), choose.index('class="page-figure"'))
        design = BeautifulSoup((OUT / 'guides/design-md/index.html').read_text(), 'html.parser')
        self.assertIsNotNone(design.select_one('.guide-rail .page-toc'))
        section = design.find('h2', string='What is DESIGN.md?').find_parent('section')
        self.assertIsNotNone(section.select_one('figure.page-figure'))
        self.assertIsNotNone(section.find_parent(class_='guide-main'))
        library_html = (OUT / 'libraries/design/index.html').read_text()
        library = BeautifulSoup(library_html, 'html.parser')
        design_image = '/images/built-with/og-libraries-design.jpg'
        design_alt = 'Design and visual reference libraries, grouped by the job each one does.'
        self.assertEqual(library.select_one('meta[property="og:image"]')['content'], SITE + design_image)
        self.assertEqual(library.select_one('meta[property="og:image:width"]')['content'], '1200')
        self.assertEqual(library.select_one('meta[property="og:image:height"]')['content'], '630')
        self.assertEqual(library.select_one('meta[property="og:image:alt"]')['content'], design_alt)
        self.assertEqual(library.select_one('meta[name="twitter:image"]')['content'], SITE + design_image)
        self.assertIsNone(library.select_one('figure.page-figure'))
        self.assertNotIn('explainer-libraries-design.webp', library_html)
        self.assertEqual(library.h1.get_text(), 'Design and visual reference libraries')
        built = (OUT / 'built-with/index.html').read_text()
        self.assertIn('/images/built-with/explainer-libraries-design.webp', built)
        self.assertTrue((ROOT / 'static/images/built-with/explainer-libraries-design.webp').is_file())
        for path in ['/libraries/ads/', '/guides/ad-swipe-file/', '/about/']:
            soup = BeautifulSoup((OUT / path.strip('/') / 'index.html').read_text(), 'html.parser')
            self.assertEqual(soup.select_one('meta[property="og:image"]')['content'], masthead, path)
            self.assertIsNone(soup.select_one('figure.page-figure'), path)

    def test_design_hub_filters_by_job(self):
        jobs = [
            ('galleries', 'Galleries', [
                'awwwards', 'godly', 'a1-gallery', 'maxibestof', 'detail', 'savee',
                'inspora-design', 'recent-design', 'backgrounds-supply-freebies',
            ]),
            ('systems', 'Systems', ['the-component-gallery', 'design-systems-surf', 'penpot']),
            ('identity', 'Identity', [
                'brand-guidelines-brandguidelines-net', 'brand-new-underconsideration', 'rebrand-gallery',
            ]),
            ('agent-context', 'Agent context', ['devault-design-md', 'katagami', 'ui-skills', 'ui-ux-pro-max']),
            ('code-repos', 'Code repos', [
                'diagram-design', 'cinematic-ui', 'remotion', 'hyperframes',
                'video-shotcraft', 'img2threejs', 'lemo-opuscar', 'mcp-for-blender',
            ]),
        ]
        html = (OUT / 'libraries/design/index.html').read_text()
        soup = BeautifulSoup(html, 'html.parser')
        self.assertLess(html.index('category-description'), html.index('job-filters'))
        self.assertLess(html.index('job-filters'), html.index('class="resource-grid'))
        row = soup.select_one('.job-filters')
        self.assertEqual(row['role'], 'group')
        self.assertEqual(row['aria-label'], 'Job')
        self.assertFalse(row.find(['h2', 'h3', 'p']))
        chips = row.find_all('button')
        labels = [chip.get_text(strip=True) for chip in chips]
        self.assertEqual(labels, ['All 27'] + [f'{label} {len(slugs)}' for _job, label, slugs in jobs])
        self.assertEqual(chips[0]['data-job'], '')
        self.assertEqual(chips[0]['aria-pressed'], 'true')
        for chip, (job_id, _label, _slugs) in zip(chips[1:], jobs):
            self.assertEqual(chip['data-job'], job_id)
            self.assertEqual(chip['aria-pressed'], 'false')
            self.assertEqual(chip['type'], 'button')
        code = row.select_one('[data-job="code-repos"]')
        self.assertEqual(code.get_text(strip=True), 'Code repos 8')
        self.assertNotIn('review', code.get_text(' ', strip=True).casefold())
        self.assertNotIn('install', code.get_text(' ', strip=True).casefold())
        cards = soup.select('.resource-grid .resource-card')
        self.assertEqual(len(cards), 27)
        by_job = {job_id: slugs for job_id, _label, slugs in jobs}
        seen = []
        for card in cards:
            self.assertFalse(card.has_attr('hidden'))
            job_id = card['data-job']
            slug = card['data-resource']
            self.assertIn(slug, by_job[job_id])
            seen.append(slug)
        self.assertEqual(sorted(seen), sorted(slug for _job, _label, slugs in jobs for slug in slugs))
        remotion = soup.select_one('.resource-grid [data-resource="remotion"]')
        self.assertIn('Review before installing', remotion.get_text(' ', strip=True))
        ads = BeautifulSoup((OUT / 'libraries/ads/index.html').read_text(), 'html.parser')
        self.assertIsNone(ads.select_one('.job-filters'))
        self.assertFalse(ads.select_one('.resource-grid .resource-card').has_attr('data-job'))
        guide = (OUT / 'libraries/design.md').read_text()
        self.assertIn('## Jobs\n', guide)
        self.assertNotIn('Design libraries grouped by job.', guide)
        names = {slug: BY[slug]['name'] for _job, _label, slugs in jobs for slug in slugs}
        for job_id, label, slugs in jobs:
            self.assertIn(f'- {label}: {", ".join(names[slug] for slug in slugs)}', guide)
        script = (ROOT / 'assets/site.js').read_text()
        handler = script.split("document.querySelector('.job-filters')", 1)[1].split('function resetFilters', 1)[0]
        self.assertNotIn('track(', handler)
        self.assertNotIn('filterUsed', handler)
        self.assertNotIn('basslineAnalytics', handler)
        self.assertIn('card.dataset.job === job', script)
        self.assertIn("params.get('job')", script)
        self.assertIn("['job',job]", script.replace(' ', ''))

    def test_keyword_guides(self):
        pages = {
            '/guides/what-is-a-swipe-file/': 'what is a swipe file',
            '/guides/creative-brief-template/': 'creative brief template',
            '/guides/facebook-ad-examples/': 'facebook ad examples',
        }
        ads = BeautifulSoup((OUT / 'libraries/ads/index.html').read_text(), 'html.parser')
        ugc = BeautifulSoup((OUT / 'libraries/ugc/index.html').read_text(), 'html.parser')
        swipe = BeautifulSoup((OUT / 'guides/ad-swipe-file/index.html').read_text(), 'html.parser')
        choose = BeautifulSoup((OUT / 'guides/choose-ad-inspiration/index.html').read_text(), 'html.parser')
        brief_guide = BeautifulSoup((OUT / 'guides/ugc-reference-to-brief/index.html').read_text(), 'html.parser')
        for path in pages:
            self.assertIsNotNone(ads.select_one(f'a[href="{path}"]'), path)
            self.assertIsNotNone(swipe.select_one(f'a[href="{path}"]'), path)
            self.assertIsNotNone(choose.select_one(f'a[href="{path}"]'), path)
        self.assertIsNotNone(ugc.select_one('a[href="/guides/creative-brief-template/"]'))
        self.assertIsNotNone(brief_guide.select_one('a[href="/guides/creative-brief-template/"]'))
        template = (OUT / 'briefs/ad-creative-brief.md').read_text()
        self.assertIn('# Creative brief for an ad', template)
        self.assertTrue((OUT / 'briefs/ad-creative-brief.txt').is_file())
        for path, phrase in pages.items():
            soup = BeautifulSoup((OUT / path.strip('/') / 'index.html').read_text(), 'html.parser')
            title = soup.title.get_text()
            h1 = soup.h1.get_text()
            opening = soup.select_one('.direct-answer').get_text(' ', strip=True)
            self.assertLess(len(title), 60, title)
            meta = soup.select_one('meta[name="description"]')['content']
            self.assertLess(len(meta), 155, meta)
            self.assertEqual(title.lower().count(phrase), 1, title)
            self.assertEqual(h1.lower().count(phrase), 1, h1)
            expected = 0 if path == '/guides/what-is-a-swipe-file/' else 1
            self.assertEqual(opening.lower().count(phrase), expected, opening)
            self.assertTrue((OUT / (path.strip('/') + '.md')).is_file(), path)
            self.assertTrue((OUT / (path.strip('/') + '.json')).is_file(), path)
            self.assertIsNotNone(soup.select_one('link[rel="alternate"][type="text/markdown"]'), path)
            self.assertIn('Agent Swipe File', opening if path.endswith('what-is-a-swipe-file/') else title)
        swipe_page = BeautifulSoup((OUT / 'guides/what-is-a-swipe-file/index.html').read_text(), 'html.parser')
        swipe_open = swipe_page.select_one('.direct-answer').get_text(' ', strip=True)
        self.assertTrue(swipe_open.startswith('A swipe file is a saved collection of ads, emails and pages'))
        self.assertIn('Agent Swipe File is a directory of the libraries you build one from.', swipe_open)
        self.assertNotIn('Save is filled when the record describes saving or organizing.', swipe_page.get_text())
        self.assertNotIn('this directory of creative libraries', swipe_page.get_text())
        self.assertIn('Agent Swipe File lists these libraries in one place.', swipe_page.get_text())
        for path in ('/guides/what-is-a-swipe-file/', '/guides/facebook-ad-examples/'):
            page = BeautifulSoup((OUT / path.strip('/') / 'index.html').read_text(), 'html.parser')
            visible = page.get_text(' ', strip=True)
            self.assertNotIn('Free access documented', visible)
            self.assertNotIn('Free access not included', visible)
            self.assertNotIn('Described on the record', visible)
            self.assertNotIn('Not listed', visible)
            self.assertNotIn('Not established', visible)
            twin = (OUT / (path.strip('/') + '.md')).read_text()
            self.assertNotIn('<ul', twin)
            self.assertNotIn('Free access documented', twin)
        brief = BeautifulSoup((OUT / 'guides/creative-brief-template/index.html').read_text(), 'html.parser')
        self.assertIsNotNone(brief.select_one('a[href="/briefs/ad-creative-brief.md"]'))
        self.assertIsNotNone(brief.select_one('a[href="/briefs/ad-creative-brief.txt"]'))
        self.assertIn('Agent Swipe File', BeautifulSoup((OUT / 'guides/what-is-a-swipe-file/index.html').read_text(), 'html.parser').get_text())
        self.assertNotIn('adswipefile.com', (OUT / 'guides/what-is-a-swipe-file/index.html').read_text().lower())

    def test_claude_design_guide(self):
        path = '/guides/claude-design/'
        page = OUT / 'guides/claude-design/index.html'
        self.assertTrue(page.is_file(), path)
        html = page.read_text()
        soup = BeautifulSoup(html, 'html.parser')
        self.assertEqual(soup.h1.get_text(), 'Claude Design moved into Claude')
        self.assertEqual(soup.title.get_text(), 'Claude Design moved into Claude | Agent Swipe File')
        self.assertLess(len(soup.title.get_text()), 60)
        meta = soup.select_one('meta[name="description"]')['content']
        self.assertLess(len(meta), 155)
        answer = soup.select_one('.direct-answer.tldr').get_text(' ', strip=True)
        self.assertTrue(answer.startswith('Claude Design now lives inside Claude.'))
        byline = soup.select_one('.editorial-byline')
        self.assertIn('Updated', byline.get_text())
        self.assertEqual(byline.select_one('time').get_text(), 'Dec 15, 2026')
        self.assertEqual(byline.select_one('time')['datetime'], '2026-12-15T00:00:00Z')
        self.assertGreaterEqual(len(soup.select('.quick-pick')), 6)
        self.assertGreaterEqual(len(soup.select('.icon-table')), 2)
        headers = [header.get_text(strip=True) for header in soup.select('.icon-table')[0].select('thead th')]
        self.assertEqual(headers, ['Tool', 'Format', 'Invoke', 'Scope', 'Plans'])
        framer = soup.select('.icon-table')[0].find('th', string='Framer Agent').find_parent('tr')
        self.assertEqual(framer.find_all('td')[-1].get_text(strip=True), '')
        text = soup.get_text(' ', strip=True)
        for phrase in (
            'December 14, 2026',
            'Output, then Design',
            '/design-sync',
            '2.1.329',
            'Owner or Primary Owner',
            'Agent Skills specification',
            'not available on Government plans',
            'November 30, 2026',
            'December 8, 2026',
            'Content field',
            'Move to Claude',
            'HIPAA-ready',
        ):
            self.assertIn(phrase, text, phrase)
        self.assertNotIn('Not stated', text)
        self.assertNotIn('nateparrott', html)
        self.assertNotIn('\u2014', text)
        for href in (
            '/guides/design-md/',
            '/guides/frontend-design-skill/',
            '/compare/impeccable-vs-ui-ux-pro-max/',
            '/guides/agent-skills-directory/',
            '/collections/agent-skills/',
            '/collections/design-systems/',
            '/collections/design-context/',
        ):
            self.assertIsNotNone(soup.select_one(f'a[href="{href}"]'), href)
        linked = {anchor['href'].strip('/').split('/')[-1] for anchor in soup.select('a[href^="/resources/"]')}
        self.assertEqual(linked, {
            'anthropic-skills', 'impeccable', 'ui-ux-pro-max', 'taste-skill', 'getdesign-md', 'devault-design-md',
        })
        for anchor in soup.select('a[href^="http"]'):
            if 'agentswipefile.' in anchor['href']:
                continue
            self.assertIn('utm_source=agentswipefile', anchor['href'], anchor['href'])
        alternate = soup.select_one('link[rel="alternate"][type="text/markdown"]')
        self.assertEqual(alternate['href'], SITE + '/guides/claude-design.md')
        graph = json.loads(soup.select_one('script[type="application/ld+json"]').string)['@graph']
        article = next(node for node in graph if node.get('@type') == 'Article')
        self.assertEqual(article['dateModified'], '2026-12-15T00:00:00Z')
        self.assertEqual(article['datePublished'], '2026-12-15T00:00:00Z')
        twin = (OUT / 'guides/claude-design.md').read_text()
        self.assertIn('https://x.com/nateparrott/status/2132527775705932024', twin)
        self.assertIn('| Framer Agent |', twin)
        document = json.loads((OUT / 'guides/claude-design.json').read_text())
        self.assertEqual(document['h1'], soup.h1.get_text())
        self.assertEqual(len(document['comparison']), 3)
        self.assertEqual(document['comparison'][2]['plans'], '')
        self.assertTrue(any(source['url'].endswith('2132527775705932024') for source in document['sources']))
        self.assertIn(SITE + path, (OUT / 'sitemap.xml').read_text())
        self.assertIn(path.rstrip('/'), (OUT / 'llms.txt').read_text())
        index = BeautifulSoup((OUT / 'guides/index.html').read_text(), 'html.parser')
        card = index.select_one(f'a[href="{path}"]')
        self.assertIsNotNone(card)
        self.assertEqual(card.select_one('.gi-title').get_text(), 'Claude Design')
        self.assertNotIn('claude-design', BY)
        self.assertNotIn('framer-agent', BY)

    def test_stitch_cli_design_skills_guide(self):
        path = '/guides/stitch-cli-design-skills/'
        page = OUT / 'guides/stitch-cli-design-skills/index.html'
        self.assertTrue(page.is_file(), path)
        html = page.read_text()
        soup = BeautifulSoup(html, 'html.parser')
        self.assertEqual(soup.h1.get_text(), 'Stitch CLI design skills use Google sign-in')
        self.assertEqual(soup.title.get_text(), 'Stitch CLI design skills | Agent Swipe File')
        self.assertLess(len(soup.title.get_text()), 60)
        meta = soup.select_one('meta[name="description"]')['content']
        self.assertLess(len(meta), 155)
        answer = soup.select_one('.direct-answer.tldr').get_text(' ', strip=True)
        self.assertTrue(answer.startswith('Stitch CLI design skills now use one Google sign-in.'))
        self.assertIn('/stitch skill', answer)
        self.assertIn('Stitch MCP', answer)
        byline = soup.select_one('.editorial-byline')
        self.assertIn('Updated', byline.get_text())
        self.assertEqual(byline.select_one('time').get_text(), 'Dec 18, 2026')
        self.assertEqual(byline.select_one('time')['datetime'], '2026-12-18T00:00:00Z')
        self.assertGreaterEqual(len(soup.select('.quick-pick')), 6)
        self.assertGreaterEqual(len(soup.select('.icon-table')), 2)
        headers = [header.get_text(strip=True) for header in soup.select('.icon-table')[0].select('thead th')]
        self.assertEqual(headers, ['Path', 'Auth', 'Canvas', 'Design system'])
        non_canvas = soup.select('.icon-table')[0].find('th', string='Non-Canvas MCP').find_parent('tr')
        self.assertEqual([cell.get_text(strip=True) for cell in non_canvas.find_all('td')], ['stitch mcp start', 'Off', 'After disable canvas'])
        text = soup.get_text(' ', strip=True)
        for phrase in (
            'December 17, 2026',
            'stitch login',
            'one Google OAuth sign-in',
            'one-click agent handoff',
            'Agent on behalf of',
            '@google/stitch',
            'Node.js 20',
            'v0.14.1',
            'VALIDATION_ERROR',
            'stitch disable canvas',
            'design_system',
            'experiments.canvas',
            'stitch_find',
            'stitch_url',
            'flows/review.md',
            'flows/prototype.md',
            'OpenCode',
            'Antigravity',
        ):
            self.assertIn(phrase, text, phrase)
        self.assertNotIn('Not stated', text)
        self.assertNotIn('Ramon', text)
        self.assertNotIn('x.com', html)
        self.assertNotIn('\u2014', text)
        self.assertNotIn('\u2013', text)
        for href in (
            '/guides/design-md/',
            '/guides/design-inspiration-mcp/',
            '/guides/agent-skills-directory/',
            '/collections/design-systems/',
            '/collections/design-context/',
            '/collections/agent-skills/',
        ):
            self.assertIsNotNone(soup.select_one(f'a[href="{href}"]'), href)
        linked = {anchor['href'].strip('/').split('/')[-1] for anchor in soup.select('a[href^="/resources/"]')}
        self.assertEqual(linked, {
            'getdesign-md', 'devault-design-md', 'anthropic-skills', 'impeccable', 'inspo-mcp', 'inspicado',
        })
        for anchor in soup.select('a[href^="http"]'):
            if 'agentswipefile.' in anchor['href']:
                continue
            self.assertIn('utm_source=agentswipefile', anchor['href'], anchor['href'])
        alternate = soup.select_one('link[rel="alternate"][type="text/markdown"]')
        self.assertEqual(alternate['href'], SITE + '/guides/stitch-cli-design-skills.md')
        graph = json.loads(soup.select_one('script[type="application/ld+json"]').string)['@graph']
        article = next(node for node in graph if node.get('@type') == 'Article')
        self.assertEqual(article['dateModified'], '2026-12-18T00:00:00Z')
        self.assertEqual(article['datePublished'], '2026-12-18T00:00:00Z')
        twin = (OUT / 'guides/stitch-cli-design-skills.md').read_text()
        self.assertIn('https://x.com/stitchbygoogle/status/2133637083197776317', twin)
        self.assertIn('https://x.com/stitchbygoogle/status/2133637084443447655', twin)
        self.assertIn('| Non-Canvas MCP |', twin)
        document = json.loads((OUT / 'guides/stitch-cli-design-skills.json').read_text())
        self.assertEqual(document['h1'], soup.h1.get_text())
        self.assertEqual(document['answer'], answer)
        self.assertEqual(len(document['comparison']), 3)
        self.assertEqual(document['comparison'][2]['designSystem'], 'After disable canvas')
        self.assertEqual(document['comparison'][2]['canvas'], 'Off')
        self.assertTrue(any(source['url'].endswith('2133637083197776317') for source in document['sources']))
        self.assertTrue(any(source['url'].endswith('2133637084443447655') for source in document['sources']))
        self.assertIn('stitch login', document['markdown'])
        self.assertIn('VALIDATION_ERROR', document['markdown'])
        self.assertIn(SITE + path, (OUT / 'sitemap.xml').read_text())
        llms = (OUT / 'llms.txt').read_text()
        self.assertIn(path.rstrip('/'), llms)
        full = (OUT / 'llms-full.txt').read_text()
        self.assertNotIn('/guides/stitch-cli-design-skills', full)
        self.assertEqual(len([line for line in full.splitlines() if line.startswith('- [')]), len(BY))
        index = BeautifulSoup((OUT / 'guides/index.html').read_text(), 'html.parser')
        card = index.select_one(f'a[href="{path}"]')
        self.assertIsNotNone(card)
        self.assertEqual(card.select_one('.gi-title').get_text(), 'Stitch CLI')
        group = next(section for section in index.select('.gi-group') if section.h2.get_text(strip=True) == 'Design systems and comparisons')
        self.assertIsNotNone(group.select_one(f'a[href="{path}"]'))
        for other in ('/guides/design-md/', '/guides/design-inspiration-mcp/', '/guides/agent-skills-directory/'):
            page = BeautifulSoup((OUT / other.strip('/') / 'index.html').read_text(), 'html.parser')
            self.assertIsNotNone(page.select_one(f'a[href="{path}"]'), other)
        self.assertNotIn('stitch-cli-design-skills', BY)
        self.assertNotIn('google-stitch', BY)

    def test_do_agent_skills_help_guide(self):
        path = '/guides/do-agent-skills-help/'
        page = OUT / 'guides/do-agent-skills-help/index.html'
        self.assertTrue(page.is_file(), path)
        html = page.read_text()
        soup = BeautifulSoup(html, 'html.parser')
        self.assertEqual(soup.h1.get_text(), 'Do agent skills help on real bug-fix PRs')
        self.assertEqual(soup.title.get_text(), 'Do agent skills help? RELAI scores | Agent Swipe File')
        self.assertLess(len(soup.title.get_text()), 60)
        meta = soup.select_one('meta[name="description"]')['content']
        self.assertLess(len(meta), 155)
        answer = soup.select_one('.direct-answer.tldr').get_text(' ', strip=True)
        self.assertTrue(answer.startswith('Most popular coding-agent skills produced fewer merge-ready fixes than no skills.'))
        self.assertIn('18 of 24', answer)
        byline = soup.select_one('.editorial-byline')
        self.assertIn('Updated', byline.get_text())
        self.assertEqual(byline.select_one('time').get_text(), 'Dec 24, 2026')
        self.assertEqual(byline.select_one('time')['datetime'], '2026-12-24T00:00:00Z')
        self.assertGreaterEqual(len(soup.select('.quick-pick')), 6)
        self.assertGreaterEqual(len(soup.select('.icon-table')), 2)
        headers = [header.get_text(strip=True) for header in soup.select('.icon-table')[0].select('thead th')]
        self.assertEqual(headers, [
            'Agent', 'No skills', 'mattpocock/skills', 'superpowers',
            'andrej-karpathy-skills', 'ponytail', 'agent-skills', 'pstack',
        ])
        opus = soup.select('.icon-table')[0].find('th', string='Claude Code, Opus 5.5').find_parent('tr')
        self.assertEqual([cell.get_text(strip=True) for cell in opus.find_all('td')], ['20/45', '16', '22', '17', '17', '17', '17'])
        text = soup.get_text(' ', strip=True)
        for phrase in (
            'December 17, 2026',
            'MergeReady-Bench',
            '1,260 runs',
            '18 of 24',
            'GPT-6.3 Astra',
            'Gemini 4 Neon',
            '48 percent',
            '138 percent',
            '184 percent',
            '81 percent',
            '94 percent',
            '15 unattended bug-fix tasks',
            'agent-eval-loop',
            'DESIGN.md',
        ):
            self.assertIn(phrase, text, phrase)
        self.assertNotIn('Not stated', text)
        self.assertNotIn('Ramon', text)
        self.assertNotIn('x.com', html)
        self.assertNotIn('\u2014', text)
        self.assertNotIn('\u2013', text)
        self.assertIsNone(re.search(r'\bstars?\b', text))
        for href in (
            '/guides/agent-skills-directory/',
            '/guides/design-md/',
            '/guides/frontend-design-skill/',
            '/compare/impeccable-vs-ui-ux-pro-max/',
            '/guides/stitch-cli-design-skills/',
            '/resources/skills-sh/',
            '/resources/anthropic-skills/',
            '/resources/impeccable/',
            '/resources/ui-ux-pro-max/',
            '/resources/taste-skill/',
            '/resources/ui-skills/',
        ):
            self.assertIsNotNone(soup.select_one(f'a[href="{href}"]'), href)
        linked = {anchor['href'].strip('/').split('/')[-1] for anchor in soup.select('a[href^="/resources/"]')}
        self.assertEqual(linked, {
            'skills-sh', 'anthropic-skills', 'impeccable', 'ui-ux-pro-max', 'taste-skill', 'ui-skills',
        })
        for anchor in soup.select('a[href^="http"]'):
            if 'agentswipefile.' in anchor['href']:
                continue
            self.assertIn('utm_source=agentswipefile', anchor['href'], anchor['href'])
        alternate = soup.select_one('link[rel="alternate"][type="text/markdown"]')
        self.assertEqual(alternate['href'], SITE + '/guides/do-agent-skills-help.md')
        graph = json.loads(soup.select_one('script[type="application/ld+json"]').string)['@graph']
        article = next(node for node in graph if node.get('@type') == 'Article')
        self.assertEqual(article['dateModified'], '2026-12-24T00:00:00Z')
        self.assertEqual(article['datePublished'], '2026-12-19T00:00:00Z')
        twin = (OUT / 'guides/do-agent-skills-help.md').read_text()
        self.assertIn('https://x.com/FeiziSoheil/status/2133615160140992996', twin)
        self.assertIn('348K GitHub stars', twin)
        self.assertIn('| Claude Code, Opus 5.5 |', twin)
        document = json.loads((OUT / 'guides/do-agent-skills-help.json').read_text())
        self.assertEqual(document['h1'], soup.h1.get_text())
        self.assertEqual(document['answer'], answer)
        self.assertEqual(len(document['comparison']), 4)
        self.assertEqual(document['comparison'][0]['superpowers'], '22')
        self.assertEqual(document['comparison'][2]['ponytail'], '24')
        self.assertEqual(document['skills'][0]['githubStarsCited'], '348K')
        self.assertTrue(any(source['url'].endswith('2133615160140992996') for source in document['sources']))
        self.assertIn('MergeReady-Bench', document['markdown'])
        self.assertIn(SITE + path, (OUT / 'sitemap.xml').read_text())
        llms = (OUT / 'llms.txt').read_text()
        self.assertIn(path.rstrip('/'), llms)
        full = (OUT / 'llms-full.txt').read_text()
        self.assertNotIn('/guides/do-agent-skills-help', full)
        self.assertEqual(len([line for line in full.splitlines() if line.startswith('- [')]), len(BY))
        index = BeautifulSoup((OUT / 'guides/index.html').read_text(), 'html.parser')
        card = index.select_one(f'a[href="{path}"]')
        self.assertIsNotNone(card)
        self.assertEqual(card.select_one('.gi-title').get_text(), 'Do agent skills help')
        group = next(section for section in index.select('.gi-group') if section.h2.get_text(strip=True) == 'Connect your agent')
        self.assertIsNotNone(group.select_one(f'a[href="{path}"]'))
        directory = BeautifulSoup((OUT / 'guides/agent-skills-directory/index.html').read_text(), 'html.parser')
        self.assertIsNotNone(directory.select_one(f'a[href="{path}"]'))
        self.assertNotIn('do-agent-skills-help', BY)
        self.assertNotIn('agent-eval-loop', BY)
        self.assertNotIn('relai-ai', BY)

    def test_21st_dev_mcp_guide(self):
        path = '/guides/21st-dev-mcp/'
        page = OUT / 'guides/21st-dev-mcp/index.html'
        self.assertTrue(page.is_file(), path)
        html = page.read_text()
        soup = BeautifulSoup(html, 'html.parser')
        self.assertEqual(soup.h1.get_text(), '21st.dev MCP: setup, pricing, and what changed')
        self.assertEqual(soup.title.get_text(), '21st.dev MCP setup and pricing | Agent Swipe File')
        self.assertLess(len(soup.title.get_text()), 60)
        meta = soup.select_one('meta[name="description"]')['content']
        self.assertLessEqual(len(meta), 155)
        answer = soup.select_one('.direct-answer.tldr').get_text(' ', strip=True)
        sentences = [part for part in re.split(r'(?<=[.!?])\s+', answer) if part.strip()]
        self.assertTrue(1 <= len(sentences) <= 2, answer)
        verdict = soup.select_one('.guide-verdict')
        self.assertIsNotNone(verdict)
        verdict_sentences = [part for part in re.split(r'(?<=[.!?])\s+', verdict.get_text(' ', strip=True)) if part]
        self.assertEqual(len(verdict_sentences), 2, verdict.get_text())
        byline = soup.select_one('.editorial-byline')
        self.assertIn('Updated', byline.get_text())
        self.assertEqual(byline.select_one('time').get_text(), 'Dec 25, 2026')
        self.assertEqual(byline.select_one('time')['datetime'], '2026-12-25T00:00:00Z')
        text = soup.get_text(' ', strip=True)
        for phrase in (
            'December 23, 2026',
            'December 24, 2026',
            'Classic 21st',
            'npx -y @21st-dev/cli@latest setup',
            'https://21st.dev/api/mcp',
            '21st doctor',
            '@21st-dev/magic',
            '$10',
            '$15',
            '$45',
            '$120',
            '20 unlocks a day',
            'Find a pricing section with a yearly switch',
            'Check my last commit for UI bugs',
        ):
            self.assertIn(phrase, text, phrase)
        self.assertNotIn('Not stated', text)
        self.assertNotIn('Last checked', text)
        self.assertNotIn('We did not', text)
        self.assertNotIn('\u2014', text)
        self.assertNotIn('x.com', html)
        figure = soup.select_one('figure.page-figure')
        self.assertIsNotNone(figure)
        self.assertEqual(figure.select_one('img')['src'], '/images/21st-dev-mcp.webp')
        self.assertIn('21st.dev/mcp', figure.figcaption.get_text())
        self.assertIsNotNone(soup.select_one('.best-for-jump'))
        headers = [header.get_text(strip=True) for header in soup.select('.icon-table')[-1].select('thead th')]
        self.assertEqual(headers, ['Library', 'Pricing', 'Best for', 'Free access', 'MCP', 'Agent skill', 'Clients'])
        linked = {anchor['href'].strip('/').split('/')[-1] for anchor in soup.select('a[href^="/resources/"]')}
        self.assertEqual(linked, {'inspicado', 'mobbin', 'refero', 'curated', 'inspo-mcp'})
        for href in ('/guides/design-inspiration-mcp/', '/guides/mobbin-mcp/'):
            self.assertIsNotNone(soup.select_one(f'a[href="{href}"]'), href)
        for anchor in soup.select('a[href^="http"]'):
            if 'agentswipefile.' in anchor['href']:
                continue
            self.assertIn('utm_source=agentswipefile', anchor['href'], anchor['href'])
            self.assertNotIn('21st.dev/api/mcp', anchor['href'])
        graph = json.loads(soup.select_one('script[type="application/ld+json"]').string)['@graph']
        article = next(node for node in graph if node.get('@type') == 'Article')
        self.assertEqual(article['dateModified'], '2026-12-25T00:00:00Z')
        faq = next(node for node in graph if node.get('@type') == 'FAQPage')
        self.assertGreaterEqual(len(faq['mainEntity']), 3)
        for question in faq['mainEntity']:
            self.assertIn(question['name'], text)
            self.assertIn(question['acceptedAnswer']['text'], text)
        twin = (OUT / 'guides/21st-dev-mcp.md').read_text()
        self.assertIn('https://x.com/korablev/status/2135846288990347456', twin)
        document = json.loads((OUT / 'guides/21st-dev-mcp.json').read_text())
        self.assertEqual(document['h1'], soup.h1.get_text())
        self.assertEqual(document['screenshot']['sourceUrl'], 'https://21st.dev/mcp')
        self.assertIn(SITE + path, (OUT / 'sitemap.xml').read_text())
        self.assertIn(path.rstrip('/'), (OUT / 'llms.txt').read_text())
        index = BeautifulSoup((OUT / 'guides/index.html').read_text(), 'html.parser')
        card = index.select_one(f'a[href="{path}"]')
        self.assertIsNotNone(card)
        self.assertEqual(card.select_one('.gi-title').get_text(), '21st.dev MCP')
        for other in ('/guides/design-inspiration-mcp/', '/guides/mobbin-mcp/'):
            other_page = BeautifulSoup((OUT / other.strip('/') / 'index.html').read_text(), 'html.parser')
            self.assertIsNotNone(other_page.select_one(f'a[href="{path}"]'), other)
        self.assertNotIn('21st-dev', BY)
        self.assertNotIn('21st', BY)
        self.assertEqual(len(BY), 141)

    def test_higgsfield_mcp_guide(self):
        path = '/guides/higgsfield-mcp/'
        page = OUT / 'guides/higgsfield-mcp/index.html'
        self.assertTrue(page.is_file(), path)
        html = page.read_text()
        soup = BeautifulSoup(html, 'html.parser')
        self.assertEqual(soup.h1.get_text(), 'Higgsfield MCP: setup, credits, and an ad workflow')
        self.assertEqual(soup.title.get_text(), 'Higgsfield MCP setup and credits | Agent Swipe File')
        self.assertLess(len(soup.title.get_text()), 60)
        meta = soup.select_one('meta[name="description"]')['content']
        self.assertLessEqual(len(meta), 155)
        answer = soup.select_one('.direct-answer.tldr').get_text(' ', strip=True)
        sentences = [part for part in re.split(r'(?<=[.!?])\s+', answer) if part.strip()]
        self.assertTrue(1 <= len(sentences) <= 2, answer)
        byline = soup.select_one('.editorial-byline')
        self.assertIn('Updated', byline.get_text())
        self.assertEqual(byline.select_one('time').get_text(), 'Dec 26, 2026')
        self.assertEqual(byline.select_one('time')['datetime'], '2026-12-26T00:00:00Z')
        text = soup.get_text(' ', strip=True)
        for phrase in (
            'https://mcp.higgsfield.ai/mcp',
            'claude.ai/customize/connectors',
            'chatgpt.com/plugins',
            'npm i -g @higgsfield/cli',
            'higgsfield auth login',
            'npx skills add higgsfield-ai/skills',
            '/plugin marketplace add higgsfield-ai/skills',
            '/plugin install higgsfield@higgsfield',
            'What is my Higgsfield credit balance?',
            'Before generating anything, tell me the credit cost and wait for my confirmation.',
            'Use my free generations for this image.',
            '/ugc-flow',
            '/marketing-resize-ads',
            '1,200',
            '$30/mo',
            '$47 first month, then $59/mo',
            'December 21, 2026',
            'December 24, 2026',
            'December 25, 2026',
        ):
            self.assertIn(phrase, text, phrase)
        headings = [node.get_text(' ', strip=True) for node in soup.find_all('h2')]
        for heading in (
            'Setup',
            'MCP or CLI',
            'Credits and plans',
            'Workflow',
            'Games and 3D',
            'FAQ',
            'Related guides',
            'Sources',
        ):
            self.assertIn(heading, headings, heading)
        self.assertNotIn('Not stated', text)
        self.assertNotIn('Last checked', text)
        self.assertNotIn('We did not', text)
        self.assertNotIn('\u2014', text)
        figure = soup.select_one('figure.page-figure')
        self.assertIsNotNone(figure)
        self.assertEqual(figure.select_one('img')['src'], '/images/higgsfield-mcp.webp')
        self.assertIn('higgsfield.ai/mcp', figure.figcaption.get_text())
        linked = {anchor['href'].strip('/').split('/')[-1] for anchor in soup.select('a[href^="/resources/"]')}
        self.assertEqual(linked, {'meta-ad-library', 'tiktok-creative-center-top-ads', 'ugc-formats', 'foreplay'})
        for href in (
            '/guides/ai-ugc-ad-workflow/',
            '/guides/ugc-reference-to-brief/',
            '/guides/claude-skills-for-marketing/',
            '/libraries/ads/',
        ):
            self.assertIsNotNone(soup.select_one(f'a[href="{href}"]'), href)
        for anchor in soup.select('a[href^="http"]'):
            if 'agentswipefile.' in anchor['href']:
                continue
            self.assertIn('utm_source=agentswipefile', anchor['href'], anchor['href'])
            self.assertNotIn('mcp.higgsfield.ai/mcp', anchor['href'])
        graph = json.loads(soup.select_one('script[type="application/ld+json"]').string)['@graph']
        article = next(node for node in graph if node.get('@type') == 'Article')
        self.assertEqual(article['dateModified'], '2026-12-26T00:00:00Z')
        faq = next(node for node in graph if node.get('@type') == 'FAQPage')
        self.assertGreaterEqual(len(faq['mainEntity']), 5)
        for question in faq['mainEntity']:
            self.assertIn(question['name'], text)
            self.assertIn(question['acceptedAnswer']['text'], text)
        twin = (OUT / 'guides/higgsfield-mcp.md').read_text()
        self.assertIn('https://x.com/higgsfield_ai/status/2136174087902748699', twin)
        self.assertIn('https://x.com/higgsfield_ai/status/2136478641848463818', twin)
        document = json.loads((OUT / 'guides/higgsfield-mcp.json').read_text())
        self.assertEqual(document['h1'], soup.h1.get_text())
        self.assertEqual(document['screenshot']['sourceUrl'], 'https://higgsfield.ai/mcp')
        self.assertEqual(document['serverUrl'], 'https://mcp.higgsfield.ai/mcp')
        self.assertIn(SITE + path, (OUT / 'sitemap.xml').read_text())
        self.assertIn(path.rstrip('/'), (OUT / 'llms.txt').read_text())
        index = BeautifulSoup((OUT / 'guides/index.html').read_text(), 'html.parser')
        card = index.select_one(f'a[href="{path}"]')
        self.assertIsNotNone(card)
        self.assertEqual(card.select_one('.gi-title').get_text(), 'Higgsfield MCP')
        group = next(section for section in index.select('.gi-group') if section.h2.get_text(strip=True) == 'Connect your agent')
        self.assertIsNotNone(group.select_one(f'a[href="{path}"]'))
        ugc = BeautifulSoup((OUT / 'guides/ai-ugc-ad-workflow/index.html').read_text(), 'html.parser')
        self.assertIsNotNone(ugc.select_one(f'a[href="{path}"]'))
        ads = BeautifulSoup((OUT / 'libraries/ads/index.html').read_text(), 'html.parser')
        self.assertIsNotNone(ads.select_one(f'a[href="{path}"]'))
        self.assertNotIn('higgsfield', BY)
        self.assertEqual(len(BY), 141)

    def test_skills_sh_malware_guide(self):
        path = '/guides/skills-sh-malware/'
        page = OUT / 'guides/skills-sh-malware/index.html'
        self.assertTrue(page.is_file(), path)
        html = page.read_text()
        soup = BeautifulSoup(html, 'html.parser')
        self.assertEqual(soup.h1.get_text(), 'skills.sh malware: how to check an agent skill before you install it')
        self.assertEqual(soup.title.get_text(), 'skills.sh malware check | Agent Swipe File')
        self.assertLess(len(soup.title.get_text()), 60)
        meta = soup.select_one('meta[name="description"]')['content']
        self.assertLess(len(meta), 155)
        answer = soup.select_one('.direct-answer.tldr').get_text(' ', strip=True)
        self.assertTrue(answer.startswith('Fake skills on skills.sh told coding agents to run a bundled script.'))
        text = soup.get_text(' ', strip=True)
        for phrase in (
            'LeaderboardCoup',
            '21 December 2026',
            '24 December 2026',
            'dxgibudget.exe',
            'SKILL.md',
            'node_modules',
            'Is skills.sh safe?',
            'skills.sh malware',
        ):
            self.assertIn(phrase, text, phrase)
        self.assertNotIn('Not stated', text)
        self.assertNotIn('Ramon', text)
        self.assertNotIn('x.com', html)
        self.assertNotIn('\u2014', text)
        for href in (
            '/guides/agent-skills-directory/',
            '/collections/agent-skills/',
            '/resources/skills-sh/',
            '/resources/anthropic-skills/',
            '/resources/awesome-agent-skills/',
        ):
            self.assertIsNotNone(soup.select_one(f'a[href="{href}"]'), href)
        twin = (OUT / 'guides/skills-sh-malware.md').read_text()
        self.assertIn('https://x.com/JFrogSecurity/status/2136045810638835742', twin)
        self.assertIn('about 9,100', twin)
        document = json.loads((OUT / 'guides/skills-sh-malware.json').read_text())
        self.assertEqual(document['h1'], soup.h1.get_text())
        self.assertEqual(document['counts']['thnUpdateSkills'], 'about 9,100')
        self.assertIn(SITE + path, (OUT / 'sitemap.xml').read_text())
        self.assertIn(path.rstrip('/'), (OUT / 'llms.txt').read_text())
        directory = BeautifulSoup((OUT / 'guides/agent-skills-directory/index.html').read_text(), 'html.parser')
        self.assertIsNotNone(directory.select_one(f'a[href="{path}"]'))
        listing = BeautifulSoup((OUT / 'resources/skills-sh/index.html').read_text(), 'html.parser')
        self.assertIsNotNone(listing.select_one('.r-caveat'))
        self.assertIn('Fake skills reached the skills.sh Hot list', listing.get_text())
        self.assertIsNotNone(listing.select_one(f'a[href="{path}"]'))
        self.assertNotIn('skills-sh-malware', BY)
        self.assertEqual(len(BY), 141)


if __name__ == '__main__':
    unittest.main()
