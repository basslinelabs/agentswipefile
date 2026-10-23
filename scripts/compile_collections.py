"""Apply reviewed, additive taxonomy metadata; never rewrite vendor facts."""
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'research/taxonomy-2026-10-21'
base=json.loads((OUT/'baseline-resources.json').read_text())
judgments=json.loads((OUT/'judgments.json').read_text())
review=json.loads((ROOT/'data/collection-review.json').read_text())
collections=json.loads((ROOT/'data/collections.json').read_text())
sections=json.loads((ROOT/'data/section-types.json').read_text())
assert len(base)==len(judgments)==109
known={r['slug'] for r in base};overrides=[]
for key,members in review['memberships'].items():
 assert key in collections and set(members)<=known and len(members)==len(set(members))
for r in base:
 slug=r['slug']
 r['collections']=[key for key in collections if slug in review['memberships'][key]]
 r['sectionTypes']=review['sectionCoverage'].get(slug,[])
 assert set(r['sectionTypes'])<=set(sections)
 assert not r['sectionTypes'] or 'website-sections' in r['collections']
 for key in collections:
  answer=judgments[slug]['answers']['collection_'+key]
  included=key in r['collections']
  if included!=(answer['choice']=='yes') or (included and answer.get('confidence',0)<.75):
   overrides.append({'resource':slug,'collection':key,'modelChoice':answer['choice'],'confidence':answer.get('confidence'),'reviewedMembership':included,'evidence':review['decisions'].get(slug,review['decisions'].get(key,review['rationale']))})
(ROOT/'data/resources.json').write_text(json.dumps(base,indent=2,ensure_ascii=False)+'\n')
summary={'resources':len(base),'multiCollectionResources':sum(len(r['collections'])>1 for r in base),'collections':{k:sum(k in r['collections'] for r in base) for k in collections},'sectionTypes':{k:sum(k in r['sectionTypes'] for r in base) for k in sections},'reviewedOverrides':overrides}
(OUT/'membership-review.json').write_text(json.dumps(summary,indent=2))
print(json.dumps({k:v for k,v in summary.items() if k!='reviewedOverrides'},indent=2))
