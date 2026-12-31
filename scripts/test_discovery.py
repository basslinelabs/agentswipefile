"""Verify additive classification, useful facets and source-faithful agent matching."""
from pathlib import Path
import json
import copy
import importlib.util
import unittest
from bs4 import BeautifulSoup
from test_expansion import copy_facts
import build as site

ROOT=Path(__file__).resolve().parents[1]
RES=json.loads((ROOT/'data/resources.json').read_text())
BASE=json.loads((ROOT/'research/taxonomy-2026-10-21/baseline-resources.json').read_text())
COLLECTIONS=json.loads((ROOT/'data/collections.json').read_text())
SECTIONS=json.loads((ROOT/'data/section-types.json').read_text())
spec=importlib.util.spec_from_file_location('finder',ROOT/'public-skill/skills/agentswipefile/scripts/find_resources.py')
finder=importlib.util.module_from_spec(spec);spec.loader.exec_module(finder)

class DiscoveryTests(unittest.TestCase):
 def test_existing_facts_are_unchanged(self):
  prior=['awesome-mcp-servers','impeccable','taste-skill']
  batch=['awesome-claude-code','awesome-agent-skills','anthropic-skills','awesome-selfhosted','free-for-dev','public-apis','awesome-llm-apps','openalternative','awesome-copilot','mcp-reference-servers','awesome-claude-code-subagents','openai-cookbook','claude-cookbooks','fabric-patterns','raycast-prompt-explorer']
  design=['ui-ux-pro-max','mcp-for-blender','img2threejs','video-shotcraft','hyperframes','penpot','remotion','lemo-opuscar','diagram-design']
  inbound=['adspy','cinematic-ui','provenhits','ugc-formats','inspicado']
  additions=prior+batch+design+inbound
  intentional={'prompts-chat'}
  self.assertEqual(len(RES),len(BASE)+len(additions))
  by={r['slug']:r for r in RES}
  self.assertEqual([r['slug'] for r in BASE],[slug for slug in (r['slug'] for r in RES) if slug not in additions])
  for old in BASE:
   new=by[old['slug']]
   if old['slug'] in intentional:
    self.assertEqual(new['url'],old['url'])
    self.assertEqual(new['slug'],old['slug'])
    self.assertIn('prompts',new['collections'])
    continue
   compare=copy.deepcopy(new)
   shot=compare['workflow']['screenshot']
   extra=set(shot)-{'url','kind','checkedAt'}
   self.assertTrue(extra<= {'thumbnail','sourceUrl','capturedAt','viewport','method'})
   if extra:
    self.assertEqual(shot['sourceUrl'],new['url'])
    self.assertEqual(shot['viewport'],'1280x800')
    self.assertEqual(shot['kind'],'source-page preview')
    self.assertTrue((ROOT/'static'/shot['thumbnail'].lstrip('/')).is_file())
   compare['workflow']['screenshot']={k:shot[k] for k in ('url','kind','checkedAt')}
   if old['slug']=='refero':
    compare['workflow']['capabilities'].pop('skills')
    compare['workflow']['integrations']=[i for i in compare['workflow']['integrations'] if i.get('kind')!='skills']
    compare['workflow']['limitations']=[x for x in compare['workflow']['limitations'] if 'Refero Skill' not in x]
    compare['access']=[a for a in compare['access'] if a.get('label')!='Refero Skill']
    self.assertEqual(new['workflow']['capabilities']['skills'],{'status':'documented','freeAccess':False,'checkedAt':'2026-10-27'})
    self.assertEqual(new['workflow']['pricing']['checkedAt'],old['workflow']['pricing']['checkedAt'])
   if old['slug'] in {'mailcharts', 'saasframe-email-flows'}:
    self.assertEqual(new['slug'], old['slug'])
    if old['slug']=='mailcharts':
     self.assertEqual(new['url'], 'https://www.validity.com/')
    else:
     self.assertEqual(new['url'], 'https://www.saasframe.io/search-screens?format=email')
    continue
   if old['slug']=='skills-sh':
    self.assertEqual(new.get('caveat'),'Fake skills reached the skills.sh Hot list. Read SKILL.md before you install.')
    self.assertEqual(new['checkedAt'],'2026-12-27')
    self.assertEqual(new['workflow']['reviewedAt'],'2026-12-27')
    compare.pop('caveat',None)
    compare['checkedAt']=old['checkedAt']
    compare['workflow']['reviewedAt']=old['workflow']['reviewedAt']
   left={k:v for k,v in old.items() if k not in ('collections','sectionTypes')}
   right={k:v for k,v in compare.items() if k not in ('collections','sectionTypes')}
   self.assertEqual(copy_facts(left),copy_facts(right))
   self.assertFalse(compare.get('reviewBeforeInstalling'))
  for slug in prior:
   self.assertIn(slug,by)
   self.assertIn('repos',by[slug]['collections'])
   self.assertTrue(by[slug]['reviewBeforeInstalling'])
  self.assertEqual(by['impeccable']['url'],'https://impeccable.style/')
  self.assertEqual(by['taste-skill']['url'],'https://github.com/leonxlnx/taste-skill')
  self.assertNotIn('tasteskill.dev',json.dumps(by['taste-skill']))
  self.assertEqual(by['prompts-chat']['url'],'https://prompts.chat/')
  self.assertEqual(by['awesome-mcp-servers']['url'],'https://github.com/punkpeye/awesome-mcp-servers')

 def test_reviewed_multi_membership_and_conservative_boundaries(self):
  self.assertGreater(sum(len(r['collections'])>1 for r in RES),20)
  by_slug={r['slug']:r for r in RES}
  self.assertNotIn('motion-interactions',by_slug['hookest']['collections'])
  self.assertNotIn('design-context',by_slug['mobbin']['collections'])
  self.assertIn('product-ui',by_slug['refero']['collections'])
  for r in RES:
   self.assertTrue(set(r['collections'])<=set(COLLECTIONS))
   self.assertTrue(set(r['sectionTypes'])<=set(SECTIONS))
   if r['sectionTypes']:self.assertIn('website-sections',r['collections'])

 def test_collection_pages_and_facets_match_the_catalog(self):
  studio={slug: index for index, slug in enumerate(site.STUDIO_ORDER)}
  for key in COLLECTIONS:
   members=sorted([r for r in RES if key in r['collections']], key=lambda r: studio.get(r['slug'], len(studio)))
   self.assertGreaterEqual(len(members),3)
   soup=BeautifulSoup((ROOT/f'dist/collections/{key}/index.html').read_text(),'html.parser')
   self.assertEqual([x['data-resource'] for x in soup.select('.studio-card')],[r['slug'] for r in members])
   graph=json.loads(soup.select_one('script[type="application/ld+json"]').string)['@graph']
   page=next(n for n in graph if n['@type']=='CollectionPage')
   listing=next(n for n in graph if n.get('@id')==page['mainEntity']['@id'])
   self.assertEqual(listing['numberOfItems'],len(members))
   self.assertIsNone(soup.select_one('#topic-filter'))
   for option in soup.select('#access-filter option')[1:]:
    key=option['value']
    if key=='free':count=sum(r['workflow']['pricing']['freeAccess'] is True for r in members)
    elif key=='agent':count=sum(any(c['status']=='documented' for c in r['workflow']['capabilities'].values()) for r in members)
    else:count=sum(r['workflow']['capabilities'].get(key,{}).get('status')=='documented' for r in members)
    self.assertGreaterEqual(count,3)
    self.assertLess(count,len(members))
   for option in soup.select('#section-filter option')[1:]:
    count=sum(option['value'] in r['sectionTypes'] for r in members)
    self.assertGreaterEqual(count,3)
    self.assertLess(count,len(members))

 def test_new_helper_filters_intersect(self):
  results=finder.shortlist({'resources':RES},collection='website-sections',section='pricing',limit=50)
  self.assertEqual(len(results),4)
  self.assertTrue(all('website-sections' in r['collections'] and 'pricing' in r['sectionTypes'] for r in results))
  self.assertEqual(finder.shortlist({'resources':RES},collection='brand-identity',section='pricing'),[])

 def test_repos_and_prompts_batch_is_visible(self):
  by={r['slug']:r for r in RES}
  notes={
   'awesome-mcp-servers':'This is a community list, not a security audit.',
   'impeccable':'impeccable.style and github.com/pbakaus/impeccable are the same project',
   'taste-skill':'The catalog link is the public repository',
  }
  for slug,note in notes.items():
   page=(ROOT/f'dist/resources/{slug}/index.html').read_text()
   guide=(ROOT/f'dist/resources/{slug}.md').read_text()
   self.assertNotIn('Review before installing',page)
   self.assertNotIn('review-tag',page)
   self.assertNotIn(note,page)
   self.assertIn(note,guide)
   self.assertIn(note,by[slug]['editorialNote'])
   self.assertTrue(by[slug]['reviewBeforeInstalling'])
   record=by[slug]
   for entry in record['workflow']['integrations']+record['workflow']['platforms']:
    self.assertIs(entry['connectionTested'],False)
  prompts=(ROOT/'dist/resources/prompts-chat/index.html').read_text()
  self.assertIn('$9.99/month',prompts)
  self.assertIn('not content vetting',prompts)
  self.assertNotIn('Review before installing',prompts)
  for entry in by['prompts-chat']['workflow']['integrations']+by['prompts-chat']['workflow']['platforms']:
   self.assertIs(entry['connectionTested'],False)
  repos=BeautifulSoup((ROOT/'dist/collections/repos/index.html').read_text(),'html.parser')
  repo_cards=[card['data-resource'] for card in repos.select('.studio-card')]
  self.assertEqual(repo_cards[:3],['awesome-mcp-servers','impeccable','taste-skill'])
  self.assertEqual(repo_cards,['awesome-mcp-servers','impeccable','taste-skill','awesome-claude-code','awesome-agent-skills','anthropic-skills','awesome-selfhosted','free-for-dev','public-apis','awesome-llm-apps','openalternative','awesome-copilot','mcp-reference-servers','awesome-claude-code-subagents','openai-cookbook','claude-cookbooks','fabric-patterns','ui-ux-pro-max','mcp-for-blender','img2threejs','video-shotcraft','hyperframes','penpot','remotion','lemo-opuscar','diagram-design','cinematic-ui'])
  nav=BeautifulSoup((ROOT/'dist/index.html').read_text(),'html.parser')
  labels=[a.get_text(' ',strip=True) for a in nav.select('.studio-categories a')]
  self.assertTrue(any(label.startswith('Repos') for label in labels))
  self.assertTrue(any(label.startswith('Prompts') for label in labels))

 def test_approved_github_batch_keeps_its_boundaries(self):
  by={r['slug']:r for r in RES}
  review=set(['awesome-claude-code','awesome-agent-skills','anthropic-skills','public-apis','awesome-llm-apps','awesome-copilot','mcp-reference-servers','awesome-claude-code-subagents','fabric-patterns'])
  plain=set(['awesome-selfhosted','free-for-dev','openalternative','openai-cookbook','claude-cookbooks','raycast-prompt-explorer'])
  prompts=set(['openai-cookbook','claude-cookbooks','fabric-patterns','raycast-prompt-explorer'])
  for slug in review|plain:
   record=by[slug]
   self.assertEqual(record.get('reviewBeforeInstalling',False),slug in review)
   self.assertIn('context',record['categories'])
   self.assertFalse(record['featured'])
   self.assertEqual(record['sectionTypes'],[])
   for entry in record['workflow']['integrations']+record['workflow']['platforms']:
    self.assertIs(entry['connectionTested'],False)
   self.assertTrue((ROOT/'static'/record['image'].lstrip('/')).is_file())
   self.assertTrue((ROOT/'static'/record['icon'].lstrip('/')).is_file())
  for slug in review|plain:
   if slug=='raycast-prompt-explorer':
    self.assertNotIn('repos',by[slug]['collections'])
   else:
    self.assertIn('repos',by[slug]['collections'])
  for slug in prompts:
   self.assertIn('prompts',by[slug]['collections'])
  self.assertEqual(by['awesome-agent-skills']['url'],'https://officialskills.sh/')
  self.assertEqual(by['openai-cookbook']['url'],'https://developers.openai.com/cookbook')
  self.assertEqual(by['fabric-patterns']['url'],'https://github.com/danielmiessler/Fabric/tree/main/data/patterns')
  self.assertNotIn('getdesign.md',by['awesome-claude-code-subagents']['url'])

 def test_design_repos_batch_keeps_its_boundaries(self):
  by={r['slug']:r for r in RES}
  added=['ui-ux-pro-max','mcp-for-blender','img2threejs','video-shotcraft','hyperframes','penpot','remotion','lemo-opuscar','diagram-design']
  self.assertEqual(by['impeccable']['url'],'https://impeccable.style/')
  self.assertEqual(by['impeccable']['checkedAt'],'2026-10-24')
  self.assertIn('86,257',json.dumps(by['impeccable']['workflow']['limitations']))
  for slug in added:
   record=by[slug]
   self.assertTrue(record['reviewBeforeInstalling'])
   self.assertFalse(record['featured'])
   self.assertEqual(record['sectionTypes'],[])
   self.assertIn('design',record['categories'])
   self.assertIn('repos',record['collections'])
   for entry in record['workflow']['integrations']+record['workflow']['platforms']:
    self.assertIs(entry['connectionTested'],False)
   self.assertTrue((ROOT/'static'/record['image'].lstrip('/')).is_file())
   self.assertTrue((ROOT/'static'/record['icon'].lstrip('/')).is_file())
  self.assertNotIn('agent-skills',by['mcp-for-blender']['collections'])
  self.assertNotIn('agent-skills',by['penpot']['collections'])
  self.assertEqual(by['mcp-for-blender']['workflow']['capabilities']['mcp']['status'],'documented')
  self.assertEqual(by['penpot']['workflow']['capabilities']['mcp']['status'],'documented')
  self.assertEqual(by['remotion']['workflow']['capabilities']['mcp']['status'],'needs_review')
  self.assertEqual(by['hyperframes']['workflow']['capabilities']['mcp']['status'],'not_established')
  self.assertEqual(by['ui-ux-pro-max']['url'],'https://github.com/nextlevelbuilder/ui-ux-pro-max-skill')
  self.assertEqual(by['mcp-for-blender']['url'],'https://github.com/ahujasid/mcp-for-blender')
  self.assertEqual(by['mcp-for-blender']['discoveryUrl'],'https://github.com/ahujasid/blender-mcp')
  self.assertEqual(by['img2threejs']['url'],'https://github.com/img2threejs/img2threejs')
  self.assertEqual(by['video-shotcraft']['url'],'https://vincentwei1021.github.io/video-shotcraft/')
  self.assertEqual(by['hyperframes']['url'],'https://github.com/heygen-com/hyperframes')
  self.assertEqual(by['penpot']['url'],'https://penpot.app/')
  self.assertEqual(by['remotion']['url'],'https://www.remotion.dev/')
  self.assertEqual(by['lemo-opuscar']['url'],'https://lemomo-ai.github.io/lemo-opuscar/')
  self.assertEqual(by['diagram-design']['url'],'https://diagramdesign.dev/')
  penpot=json.dumps(by['penpot'])
  self.assertNotIn('userToken=',penpot)
  self.assertNotRegex(penpot,r'https://[^"\\]*[?&](?:token|userToken)=')

 def test_non_catalog_pages_do_not_ship_the_entire_search_index(self):
  for path,count in [('resources/mobbin/index.html',1),('about/index.html',0)]:
   soup=BeautifulSoup((ROOT/'dist'/path).read_text(),'html.parser')
   self.assertEqual(len(json.loads(soup.select_one('#resource-metadata').string)),count)

if __name__=='__main__':unittest.main()
