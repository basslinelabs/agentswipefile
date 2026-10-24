"""Guard the expansion's evidence boundaries and incumbent data fidelity."""
from pathlib import Path
import json,unittest
from bs4 import BeautifulSoup
ROOT=Path(__file__).resolve().parents[1]
RES=json.loads((ROOT/'data/resources.json').read_text());BY={r['slug']:r for r in RES}
BASE=json.loads((ROOT/'research/catalog-expansion-43/baseline-resources.json').read_text())
TOPICS=json.loads((ROOT/'data/subcategories.json').read_text())
COLLECTIONS=json.loads((ROOT/'data/collections.json').read_text())
class ExpansionTests(unittest.TestCase):
 def test_incumbent_facts_preserved(self):
  for old in BASE:self.assertEqual(old,{k:v for k,v in BY[old['slug']].items() if k not in ['subcategories','collections','sectionTypes']})
 def test_all_candidates_have_evidence_and_local_media(self):
  manifest=json.loads((ROOT/'research/catalog-expansion-43/manifest.json').read_text())
  prior,repos_batch,design_batch=3,15,9
  self.assertEqual(len(manifest),43);self.assertEqual(len(RES),len(BASE)+43+prior+repos_batch+design_batch)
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
   for key in r['collections']:self.assertIn(COLLECTIONS[key]['label'],soup.get_text(' ',strip=True))
 def test_connection_buttons_use_verified_setup_destinations(self):
  from urllib.parse import urlsplit
  reviews=json.loads((ROOT/'research/catalog-expansion-43/qa/vendor-review.json').read_text())
  for slug,review in reviews.items():
   for kind,url in review.get('integrationUrls',{}).items():
    actual=next(i['url'] for i in BY[slug]['workflow']['integrations'] if i['kind']==kind)
    self.assertEqual(urlsplit(actual)._replace(query=''),urlsplit(url)._replace(query=''))
if __name__=='__main__':unittest.main()
