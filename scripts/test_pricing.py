"""Regression checks for preview access versus paid plan pricing."""
import importlib.util
from pathlib import Path
import unittest
from bs4 import BeautifulSoup

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('site_builder',ROOT/'scripts/build.py')
builder=importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)

class PricingTests(unittest.TestCase):
    def test_first_free_plan_does_not_hide_paid_product(self):
        resource={'workflow':{'pricing':{
            'scope':'resource','freeAccess':True,
            'plans':[{'name':'Free preview','price':'$0','billing':'Free plan'},
                     {'name':'Pro','price':'$17/month','billing':'Monthly'}],
            'summary':'Limited preview; Pro is paid.'}}}
        soup=BeautifulSoup(builder.pricing_context(resource),'html.parser')
        self.assertEqual(soup.strong.text,'Free preview + paid plans')
        self.assertIn('Limited preview',soup.small.text)

    def test_paid_billing_period_is_visible(self):
        mobbin=next(r for r in builder.RES if r['slug']=='mobbin')
        text=BeautifulSoup(builder.pricing_context(mobbin),'html.parser').text
        self.assertIn('Pro:',text)
        self.assertIn('Billed yearly',text)

    def test_parent_product_price_is_not_gallery_price(self):
        resource={'workflow':{'pricing':{'scope':'vendor_product','freeAccess':True,'display':{'headline':'$0','detail':'Free'}}}}
        text=BeautifulSoup(builder.pricing_context(resource),'html.parser').text
        self.assertIn('Check the source',text)
        self.assertNotIn('$0',text)

    def test_refero_plan_evidence_and_full_tier_display(self):
        refero=next(r for r in builder.RES if r['slug']=='refero')
        plans=refero['workflow']['pricing']['plans']
        text=BeautifulSoup(builder.pricing_plan_details(refero),'html.parser').text
        self.assertGreater(len(plans),1)
        for plan in plans:
            self.assertIn(plan['name'],text)
            self.assertIn(plan['price'],text)
            self.assertIn(plan['billing'],text)
            self.assertEqual(plan['status'],'documented')
            self.assertTrue(plan['sourceUrl'].startswith('https://refero.design/pricing'))
            self.assertEqual(plan['checkedAt'],refero['workflow']['pricing']['checkedAt'])
        guide=(builder.OUT/'resources/refero/index.html').read_text()
        markdown=(builder.OUT/'resources/refero.md').read_text()
        for plan in plans:
            self.assertIn(plan['name'],guide)
            self.assertIn(plan['price'],markdown)

if __name__=='__main__':unittest.main()
