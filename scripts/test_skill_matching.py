"""Behavioral checks for requirements that affect a real resource recommendation."""
from pathlib import Path
import importlib.util
import json
import unittest

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('finder',ROOT/'public-skill/skills/agentswipefile/scripts/find_resources.py')
finder=importlib.util.module_from_spec(spec);spec.loader.exec_module(finder)
CATALOG={'resources':json.loads((ROOT/'data/resources.json').read_text())}

class MatchingTests(unittest.TestCase):
    def test_topic_filter_intersects_primary_asset(self):
        results=finder.shortlist(CATALOG,asset='apps',subcategory='product-flows',limit=20)
        self.assertTrue(results)
        self.assertTrue(all('apps' in r['categories'] and 'product-flows' in r['subcategories'] for r in results))

    def test_topic_does_not_prove_native_integration(self):
        synthetic={'resources':[{'name':'Skill directory','subcategories':['agent-skills'],'categories':['context'],'workflow':{'capabilities':{'mcp':{'status':'not_established'}}}}]}
        self.assertEqual(finder.shortlist(synthetic,subcategory='agent-skills',requires='mcp'),[])

    def test_unknown_topic_is_not_silently_relaxed(self):
        self.assertEqual(finder.shortlist(CATALOG,subcategory='missing-topic'),[])

    def test_free_figma_email_workflow(self):
        results=finder.shortlist(CATALOG,'email',asset='emails',requires='figmaPlugin',free=True)
        self.assertEqual([r['slug'] for r in results],['email-love'])

    def test_free_preview_does_not_imply_free_mcp(self):
        results=finder.shortlist(CATALOG,'design',requires='mcp',free=True,limit=20)
        self.assertNotIn('refero',[r['slug'] for r in results])

    def test_refero_free_preview_is_returned_with_paid_plan_context(self):
        results=finder.shortlist(CATALOG,'Refero',free=True,limit=20)
        refero=next(r for r in results if r['slug']=='refero')
        pricing=refero['workflow']['pricing']
        self.assertEqual(pricing['freeAccessType'],'limited_preview')
        self.assertTrue(pricing['paidPlansAvailable'])
        self.assertIn('Pro annual',[p['name'] for p in pricing['plans']])

    def test_free_figma_does_not_include_refero_paid_plugin(self):
        results=finder.shortlist(CATALOG,'Refero',requires='figmaPlugin',free=True,limit=20)
        self.assertNotIn('refero',[r['slug'] for r in results])

    def test_a_gallery_example_is_not_an_integration(self):
        results=finder.shortlist(CATALOG,'',platform='Webflow',limit=20)
        self.assertNotIn('saasframe',[r['slug'] for r in results])

    def test_parent_product_integration_does_not_satisfy_gallery_requirement(self):
        results=finder.shortlist(CATALOG,'',platform='Klaviyo',asset='sms',limit=20)
        self.assertNotIn('recart-campaign-library',[r['slug'] for r in results])

    def test_featured_does_not_determine_rank(self):
        original=finder.shortlist(CATALOG,'mobile onboarding',asset='apps',limit=3)
        changed=json.loads(json.dumps(CATALOG))
        for r in changed['resources']:r['featured']=not r['featured']
        self.assertEqual([r['slug'] for r in original],[r['slug'] for r in finder.shortlist(changed,'mobile onboarding',asset='apps',limit=3)])

if __name__=='__main__':unittest.main()
