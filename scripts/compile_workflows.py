"""Publish reviewed workflow facts from source-span judgments, preserving uncertainty."""
from pathlib import Path
import json
import re
from enrich_catalog import tracked

ROOT=Path(__file__).resolve().parents[1]
LABELS={'mcp':'MCP','api':'API','figmaPlugin':'Figma plugin','browserExtension':'Browser extension','markdown':'Markdown / agent context'}
JOBS={'inspiration':'Browse creative references','organize':'Save and organize references','create':'Create or adapt creative work','context':'Give an agent reusable context','analytics':'Research competitors and creative patterns','none':'Explore the source for fit'}

def main():
    resources=json.loads((ROOT/'data/resources.json').read_text())
    judgments=json.loads((ROOT/'research/workflow-judgments.json').read_text())
    scopes=json.loads((ROOT/'research/workflow-scopes.json').read_text())
    evidence=json.loads((ROOT/'research/workflow-evidence.json').read_text())
    reviews=json.loads((ROOT/'data/workflow-review.json').read_text())
    for r in resources:
        slug=r['slug'];j=judgments[slug];scope=scopes[slug];review=reviews.get(slug,{})
        blocks={b['id']:b for b in j['blocks']}
        capabilities={};integrations=[];platforms=[]
        for key,label in LABELS.items():
            answer=j['answers'].get(key,{})
            block=blocks.get(answer.get('choice'))
            applies=review.get('scope',{}).get(key,scope.get(key,{}).get('choice','unclear'))
            rejected=key in review.get('reject',[])
            status='documented' if block and applies=='resource' and not rejected else 'not_established'
            if block and applies=='unclear' and not rejected:status='needs_review'
            status=review.get('capabilityStatus',{}).get(key,status)
            capabilities[key]={'status':status,'freeAccess':review.get('capabilityFree',{}).get(key),'checkedAt':r['checkedAt']}
            if not block or rejected:continue
            source=block['sourceUrl']
            pattern={'mcp':r'/mcp(?:/|$)','api':r'/api(?:/|$)','figmaPlugin':r'figma.*plugin|figma.com/community/plugin','browserExtension':r'chromewebstore.google.com/detail','markdown':r'llms.txt|design.md'}[key]
            candidates=[x['url'] for x in evidence[slug]['links'] if re.search(pattern,x['url'],re.I)]
            doc=candidates[0] if candidates else source
            integration={'kind':key,'label':label,'url':tracked(doc,slug,'integration'),'sourceUrl':tracked(source,slug,'workflow-source'),'scope':'resource' if applies=='resource' else 'vendor_product' if applies=='parent_product' else 'unclear','status':status if applies=='resource' else 'documented' if applies=='parent_product' else 'needs_review','connectionTested':False,'checkedAt':r['checkedAt'],'evidenceSummary':f'{label} is described on the linked vendor page.','requirements':'Check the vendor for account, plan, permissions and usage limits.'}
            if status=='planned':integration['requirements']='Announced or forthcoming; current general access is not established.'
            if 'private beta' in block['text'].lower():integration['requirements']='Private beta or restricted access; availability is not established for every user.'
            if key in review.get('integrationRequirements',{}):integration['requirements']=review['integrationRequirements'][key]
            integrations.append(integration)
        for key,answer in j['answers'].items():
            if not key.startswith('platform_') or key in review.get('reject',[]):continue
            block=blocks.get(answer.get('choice'))
            if not block:continue
            applies=review.get('scope',{}).get(key,scope.get(key,{}).get('choice','unclear'))
            if applies not in ['resource','parent_product']:continue
            platforms.append({'platform':key.removeprefix('platform_'),'status':'documented','scope':'resource' if applies=='resource' else 'vendor_product','sourceUrl':tracked(block['sourceUrl'],slug,'platform-source'),'connectionTested':False,'freeAccess':review.get('platformFree',{}).get(key.removeprefix('platform_')),'checkedAt':r['checkedAt']})
        for extra in review.get('additionalIntegrations',[]):
            key=extra['kind']
            capabilities[key]={'status':'documented','checkedAt':r['checkedAt']}
            integrations.append(dict(extra,url=tracked(extra['url'],slug,'integration'),sourceUrl=tracked(extra['sourceUrl'],slug,'workflow-source'),scope='resource',status='documented',connectionTested=False,checkedAt=r['checkedAt'],requirements=extra.get('requirements','Check the vendor for current installation and plan requirements.')))
        price_answer=j['answers']['priceEvidence'];price_block=blocks.get(price_answer['choice'])
        price_scope=scope.get('priceEvidence',{}).get('choice','unclear')
        price_sources=[s['url'] for s in evidence[slug]['sources'] if s.get('kind')=='pricing' and len(s.get('text',''))>100]
        price_url=price_sources[0] if price_sources else price_block['sourceUrl'] if price_block else r['url']
        free=scope['freeAccess']['noul']>=.8 or r['pricing'] in ['Free','Free access','Open source']
        free=review.get('freeAccess',True if free else None)
        summary=review.get('pricingSummary') or ('A free access option is supported by the reviewed source. Check the vendor for account requirements, paid upgrades and usage limits.' if free else 'Current amounts, billing terms and plan entitlements were not established in the published review. Check the official source before choosing a plan.')
        pricing={'accessLabel':r['pricing'],'freeAccess':free,'summary':summary,'plans':review.get('plans',[]),'sourceUrl':tracked(price_url,slug,'pricing'),'checkedAt':r['checkedAt'],'status':'reviewed' if review.get('plans') or free else 'not_established','scope':'vendor_product' if price_scope=='parent_product' else 'resource' if price_scope=='resource' else 'not_established','unknowns':['Taxes, regional currency and current checkout terms','Plan-specific integration quotas and permissions']}
        pricing.update(review.get('pricingMetadata',{}))
        limitations=['Public vendor documentation reviewed; no authenticated integration test.','A screenshot is a preview of the source page, not proof of access to its private library.']
        if any(x['scope']=='vendor_product' for x in integrations+platforms):limitations.append('Some documented integrations belong to the wider vendor product; they are not established as access to this reference gallery.')
        if not any(x['status']=='documented' for x in capabilities.values()):limitations.append('Native agent connectors and plugins were not established by the reviewed evidence. Browser research may still be useful.')
        limitations+=review.get('extraLimitations',[])
        r['workflow']={'primaryJob':JOBS[j['answers']['workflow']['choice']],'included':r['description'],'capabilities':capabilities,'integrations':integrations,'platforms':platforms,'pricing':pricing,'limitations':limitations,'reviewedAt':r['checkedAt'],'screenshot':{'url':r['image'],'kind':'source-page preview','checkedAt':r['checkedAt']}}
        # Keep the older entry point list aligned with the reviewed capability scope.
        r['access']=[{'label':'Browser','url':r['url'],'status':r['sourceStatus']}]+[{'label':x['label'],'url':x['url'],'status':'Vendor documented; connection not tested'} for x in integrations if x['scope']=='resource' and x['status']=='documented']
    (ROOT/'data/resources.json').write_text(json.dumps(resources,indent=2,ensure_ascii=False))
    print(json.dumps({'resources':len(resources),'documentedCapabilities':sum(sum(v['status']=='documented' for v in r['workflow']['capabilities'].values()) for r in resources),'pricedProfiles':sum(bool(r['workflow']['pricing']['plans']) for r in resources),'freeAccessEstablished':sum(r['workflow']['pricing']['freeAccess'] is True for r in resources)},indent=2))

if __name__=='__main__':main()
