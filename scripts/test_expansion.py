"""Guard the expansion's evidence boundaries and incumbent data fidelity."""
from pathlib import Path
import json,unittest,copy
from bs4 import BeautifulSoup
ROOT=Path(__file__).resolve().parents[1]
RES=json.loads((ROOT/'data/resources.json').read_text());BY={r['slug']:r for r in RES}
BASE=json.loads((ROOT/'research/catalog-expansion-43/baseline-resources.json').read_text())
TOPICS=json.loads((ROOT/'data/subcategories.json').read_text())
COLLECTIONS=json.loads((ROOT/'data/collections.json').read_text())
SHOT_CORE=('url','kind','checkedAt')
PROVENANCE={'thumbnail','sourceUrl','capturedAt','viewport','method'}
REFERO_SKILL_ACCESS={
 'label':'Refero Skill',
 'url':'https://doc.refero.design/skill/overview?utm_source=agentswipefile&utm_medium=referral&utm_campaign=integration&utm_content=refero',
 'status':'Vendor documented; connection not tested',
}
REFERO_SKILL_CAP={'status':'documented','freeAccess':False,'checkedAt':'2026-10-27'}
REFERO_SKILL_LIMIT='On 2026-10-27 the pricing HTML shell had no plan text. The public JavaScript named Refero Skill, and the Pro included list already says Refero MCP and Refero Skill. The skill was not installed. Pricing amounts were not re-checked that day.'

def without_taxonomy(record):
 return {k:v for k,v in record.items() if k not in ('subcategories','collections','sectionTypes')}

REVIEW_STATUS={
 'Public page reviewed':'public','Public pages reviewed':'public','Sign-in page reviewed':'sign-in',
 'Public repository reviewed':'public','Public docs reviewed':'public','Public license reviewed':'public',
 'Public policy reviewed':'public',
}

def canonical_access(record):
 """Same closed price label the copy cleanup stores, so old and new records compare."""
 pricing=(record.get('workflow') or {}).get('pricing') or {}
 current=(record.get('pricing') or '').strip()
 access=(pricing.get('accessLabel') or '').strip()
 names={current.casefold(),access.casefold()}
 if 'early access' in names or 'waitlist' in names:return 'Waitlist'
 if 'open source' in names:return 'Open source'
 if 'account required' in names:return 'Account required'
 free=pricing.get('freeAccess')
 paid=bool(pricing.get('paidPlansAvailable'))
 if 'free trial' in names and free is not True and not paid:return 'Free trial'
 if free is True and paid:return 'Free + paid'
 if free is True:return 'Free'
 if free is False or paid:return 'Paid'
 return ''

def copy_facts(record):
 """Incumbent fidelity covers URLs, plans, and capabilities, not rewritten prose."""
 data=copy.deepcopy(record)
 status=data.get('sourceStatus')
 data['sourceStatus']=REVIEW_STATUS.get(status,status)
 for access in data.get('access') or []:
  if isinstance(access,dict) and access.get('status') in REVIEW_STATUS:
   access['status']=REVIEW_STATUS[access['status']]
 data['editorialNote']=''
 data['agentPrompt']=''
 workflow=data.get('workflow') or {}
 workflow['limitations']=[]
 pricing=workflow.get('pricing') or {}
 label=canonical_access(data)
 data['pricing']=label
 pricing['accessLabel']=label
 pricing['summary']=''
 pricing['unknowns']=[]
 if isinstance(pricing.get('display'),dict):
  pricing['display']={key:'' for key in pricing['display']}
 for plan in pricing.get('plans') or []:
  plan['billing']=''
  plan['limits']=''
  plan['included']=[]
 for item in workflow.get('integrations') or []:
  item['evidenceSummary']=''
  item['requirements']=''
 return data

class ExpansionTests(unittest.TestCase):
 def assert_screenshot(self,record):
  shot=record['workflow']['screenshot']
  extra=set(shot)-set(SHOT_CORE)
  self.assertTrue(extra<=PROVENANCE,record['slug'])
  self.assertEqual(shot['kind'],'source-page preview')
  self.assertEqual(shot['url'],record['image'])
  self.assertTrue((ROOT/'static'/record['image'].lstrip('/')).is_file(),record['slug'])
  if not extra:return
  self.assertEqual(extra,PROVENANCE,record['slug'])
  self.assertEqual(shot['sourceUrl'],record['url'])
  self.assertEqual(shot['viewport'],'1280x800')
  self.assertEqual(shot['capturedAt'],'2026-10-27')
  self.assertEqual(shot['method'],'headless Chrome')
  self.assertTrue(shot['thumbnail'].startswith('/images/thumbs/'))
  self.assertTrue((ROOT/'static'/shot['thumbnail'].lstrip('/')).is_file(),record['slug'])

 def comparable(self,record):
  data=copy.deepcopy(without_taxonomy(record))
  shot=data['workflow']['screenshot']
  data['workflow']['screenshot']={k:shot[k] for k in SHOT_CORE}
  return data

 def assert_refero_skill_is_the_only_incumbent_change(self,old,new):
  current=self.comparable(new)
  skill_access=[a for a in current['access'] if a['label']=='Refero Skill']
  self.assertEqual(skill_access,[REFERO_SKILL_ACCESS])
  current['access']=[a for a in current['access'] if a['label']!='Refero Skill']
  skill_cap=current['workflow']['capabilities'].pop('skills')
  self.assertEqual(skill_cap,REFERO_SKILL_CAP)
  skill_ints=[i for i in current['workflow']['integrations'] if i['kind']=='skills']
  self.assertEqual(len(skill_ints),1)
  integ=skill_ints[0]
  self.assertEqual(integ['label'],'Refero Skill')
  self.assertEqual(integ['scope'],'resource')
  self.assertEqual(integ['status'],'documented')
  self.assertIs(integ['connectionTested'],False)
  self.assertEqual(integ['checkedAt'],'2026-10-27')
  self.assertTrue(integ['url'].startswith('https://doc.refero.design/skill/overview'))
  self.assertIn('not installed',integ['evidenceSummary'].lower())
  self.assertIn('Pro',integ['requirements'])
  self.assertIn('did not install',integ['requirements'])
  current['workflow']['integrations']=[i for i in current['workflow']['integrations'] if i['kind']!='skills']
  skill_limits=[x for x in current['workflow']['limitations'] if x==REFERO_SKILL_LIMIT]
  self.assertEqual(skill_limits,[REFERO_SKILL_LIMIT])
  self.assertIn('was not installed',skill_limits[0])
  self.assertIn('Pricing amounts were not re-checked',skill_limits[0])
  current['workflow']['limitations']=[x for x in current['workflow']['limitations'] if x!=REFERO_SKILL_LIMIT]
  for plan in current['workflow']['pricing']['plans']:
   if plan['name'].startswith('Pro '):
    self.assertTrue(any('Refero Skill' in item for item in plan['included']))
  self.assertEqual(copy_facts(old),copy_facts(current))

 def test_incumbent_facts_preserved(self):
  for old in BASE:
   new=BY[old['slug']]
   self.assert_screenshot(new)
   if old['slug']=='refero':
    self.assert_refero_skill_is_the_only_incumbent_change(without_taxonomy(old),new)
   else:
    self.assertEqual(copy_facts(without_taxonomy(old)),copy_facts(self.comparable(new)))

 def test_all_candidates_have_evidence_and_local_media(self):
  manifest=json.loads((ROOT/'research/catalog-expansion-43/manifest.json').read_text())
  prior,repos_batch,design_batch=3,15,9
  inbound=['adspy','cinematic-ui','provenhits','ugc-formats','inspicado','good-statics']
  self.assertEqual(len(manifest),43);self.assertEqual(len(RES),len(BASE)+43+prior+repos_batch+design_batch+len(inbound))
  self.assertEqual(BY['adspy']['url'],'https://www.adspy.sh')
  self.assertEqual(BY['provenhits']['url'],'https://provenhits.com/')
  self.assertEqual(BY['provenhits']['categories'],['ads'])
  self.assertEqual(BY['provenhits']['subcategories'],['hooks'])
  self.assertEqual(BY['provenhits']['collections'],[])
  self.assertEqual(BY['provenhits']['workflow']['capabilities']['mcp']['status'],'not_established')
  self.assertEqual(BY['provenhits']['workflow']['capabilities']['api']['status'],'not_established')
  self.assertEqual(BY['provenhits']['workflow']['integrations'],[])
  self.assertEqual(BY['provenhits']['workflow']['platforms'],[])
  self.assertIs(BY['provenhits']['workflow']['pricing']['freeAccess'],True)
  self.assertEqual(BY['provenhits']['workflow']['pricing']['plans'][1]['price'],'$39/month')
  self.assertEqual(BY['provenhits']['workflow']['pricing']['plans'][2]['price'],'$390/year')
  self.assertFalse(BY['provenhits'].get('reviewBeforeInstalling',False))
  self.assertNotIn('Review before installing',BY['provenhits']['editorialNote'])
  self.assertNotEqual(BY['adspy']['url'],BY['minea']['url'])
  self.assertIn('minea.com',BY['minea']['url'])
  self.assertEqual(BY['adspy']['workflow']['capabilities']['mcp']['status'],'documented')
  self.assertIs(BY['adspy']['workflow']['integrations'][0]['connectionTested'],False)
  self.assertEqual([p['platform'] for p in BY['adspy']['workflow']['platforms']],['Claude','Claude Code','Codex'])
  self.assertNotIn('Review before installing',BY['adspy']['editorialNote'])
  self.assertFalse(BY['adspy'].get('reviewBeforeInstalling',False))
  self.assertEqual(BY['cinematic-ui']['url'],'https://cinematicskill.com/')
  self.assertEqual(BY['cinematic-ui']['collections'],['repos','agent-skills'])
  self.assertEqual(BY['cinematic-ui']['categories'],['design','context'])
  self.assertIs(BY['cinematic-ui']['workflow']['integrations'][0]['connectionTested'],False)
  self.assertNotIn('Review before installing',BY['cinematic-ui']['editorialNote'])
  self.assertTrue(BY['cinematic-ui']['reviewBeforeInstalling'])
  self.assertEqual(BY['ugc-formats']['url'],'https://www.ugcformats.com/')
  self.assertEqual(BY['ugc-formats']['categories'],['ugc','social','context'])
  self.assertEqual(BY['ugc-formats']['collections'],['agent-skills'])
  self.assertEqual(BY['ugc-formats']['subcategories'],['hooks','video-motion'])
  self.assertEqual(BY['ugc-formats']['sectionTypes'],[])
  self.assertEqual(BY['ugc-formats']['workflow']['capabilities']['mcp']['status'],'documented')
  self.assertEqual(BY['ugc-formats']['workflow']['capabilities']['figmaPlugin']['status'],'not_established')
  self.assertIs(BY['ugc-formats']['workflow']['integrations'][0]['connectionTested'],False)
  self.assertIs(BY['ugc-formats']['workflow']['pricing']['freeAccess'],True)
  self.assertNotIn('paidPlansAvailable',BY['ugc-formats']['workflow']['pricing'])
  self.assertTrue(BY['ugc-formats']['reviewBeforeInstalling'])
  self.assertNotIn('Review before installing',BY['ugc-formats']['editorialNote'])
  self.assertEqual(BY['inspicado']['url'],'https://inspicado.com/')
  self.assertTrue(BY['inspicado']['featured'])
  self.assertEqual(BY['inspicado']['categories'],['apps','websites','ads','ugc'])
  self.assertEqual(BY['inspicado']['collections'],['product-ui','agent-skills'])
  self.assertEqual(BY['inspicado']['workflow']['capabilities']['mcp']['status'],'documented')
  self.assertEqual(BY['inspicado']['workflow']['capabilities']['api']['status'],'not_established')
  self.assertIs(BY['inspicado']['workflow']['integrations'][0]['connectionTested'],False)
  self.assertIs(BY['inspicado']['workflow']['pricing']['freeAccess'],True)
  self.assertNotIn('paidPlansAvailable',BY['inspicado']['workflow']['pricing'])
  self.assertTrue(BY['inspicado']['reviewBeforeInstalling'])
  self.assertNotIn('Review before installing',BY['inspicado']['editorialNote'])
  self.assertEqual(BY['good-statics']['url'],'https://goodstatics.com/')
  self.assertEqual(BY['good-statics']['categories'],['ads'])
  self.assertEqual(BY['good-statics']['collections'],[])
  self.assertEqual(BY['good-statics']['workflow']['capabilities']['mcp']['status'],'not_established')
  self.assertEqual(BY['good-statics']['workflow']['capabilities']['api']['status'],'not_established')
  self.assertEqual(BY['good-statics']['workflow']['capabilities']['markdown']['status'],'documented')
  self.assertIs(BY['good-statics']['workflow']['integrations'][0]['connectionTested'],False)
  self.assertIs(BY['good-statics']['workflow']['pricing']['freeAccess'],True)
  self.assertFalse(BY['good-statics'].get('reviewBeforeInstalling',False))
  self.assertNotIn('Review before installing',BY['good-statics']['editorialNote'])
  for e in manifest:
   r=BY[e['slug']]
   self.assertEqual(e['home']['status'],200)
   self.assertTrue((ROOT/'static'/r['image'].lstrip('/')).is_file())
   self.assertTrue((ROOT/'static'/r['icon'].lstrip('/')).is_file())
   self.assertEqual(r['workflow']['screenshot']['kind'],'source-page preview')
 def test_taxonomy_is_valid_and_existing_flow_libraries_are_findable(self):
  for r in RES:self.assertTrue(set(r['subcategories'])<=set(TOPICS))
  for key in ['mobbin','refero','page-flows','before-click']:self.assertIn('product-flows',BY[key]['subcategories'])
 def test_free_gallery_does_not_inherit_parent_connectors(self):
  for key in ['sprites-ads-library','adapty-paywall-library']:
   for cap in ['mcp','api']:self.assertNotEqual(BY[key]['workflow']['capabilities'][cap]['status'],'documented')
 def test_trial_does_not_become_free_plan(self):
  self.assertFalse(BY['gethookd']['workflow']['pricing']['freeAccess'])
 def test_known_free_connector_entitlements(self):
  for key in ['inspo-mcp','a1-gallery']:self.assertTrue(BY[key]['workflow']['capabilities']['mcp']['freeAccess'])
 def test_paid_unknown_price_is_still_paid(self):
  for key in ['paywallpro','rebrand-gallery']:self.assertTrue(BY[key]['workflow']['pricing']['paidPlansAvailable'])
 def test_schema_topics_have_visible_labels(self):
  for r in RES:
   soup=BeautifulSoup((ROOT/'dist/resources'/r['slug']/'index.html').read_text(),'html.parser')
   self.assertIsNone(soup.select_one('.resource-hero .resource-topic-tags'), r['slug'])
   self.assertIsNone(soup.select_one('.resource-hero .asset-tags'), r['slug'])
   graph=json.loads(soup.select_one('script[type="application/ld+json"]').string)['@graph']
   work=next(node for node in graph if node.get('@type')=='CreativeWork' and node.get('name')==r['name'])
   for key in r['collections']:
    self.assertIn(COLLECTIONS[key]['label'], work['genre'], r['slug'])
 def test_connection_buttons_use_verified_setup_destinations(self):
  from urllib.parse import urlsplit
  reviews=json.loads((ROOT/'research/catalog-expansion-43/qa/vendor-review.json').read_text())
  for slug,review in reviews.items():
   for kind,url in review.get('integrationUrls',{}).items():
    actual=next(i['url'] for i in BY[slug]['workflow']['integrations'] if i['kind']==kind)
    self.assertEqual(urlsplit(actual)._replace(query=''),urlsplit(url)._replace(query=''))
if __name__=='__main__':unittest.main()
