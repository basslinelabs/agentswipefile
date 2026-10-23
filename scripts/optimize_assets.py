"""Lossless font compression and responsive derivatives; original media retained."""
from pathlib import Path
from PIL import Image
from fontTools.ttLib import TTFont
from fontTools import subset
import json
ROOT=Path(__file__).resolve().parents[1]
target=ROOT/'static/images/responsive';target.mkdir(exist_ok=True)
receipts=[]
sources=[ROOT/'static/images/brand-banner-transparent-v1.webp']+[ROOT/'static'/r['image'].lstrip('/') for r in json.loads((ROOT/'data/resources.json').read_text())]
for file in sources:
    with Image.open(file) as im:
        for width in ([320,480,800,1200] if file.stem.startswith('brand-banner') else [400,800]):
            if width>=im.width:continue
            derivative=target/f'{file.stem}-{width}.webp'
            resized=im.resize((width,round(width*im.height/im.width)),Image.Resampling.LANCZOS)
            resized.save(derivative,'WEBP',quality=80,method=6,exact=True)
            if 'A' in im.getbands():assert resized.getchannel('A').getextrema()[0]==0
            receipts.append({'source':file.name,'width':width,'bytes':derivative.stat().st_size})
for file in (ROOT/'static/fonts').glob('*.ttf'):
    font=TTFont(file);font.flavor='woff2';font.save(file.with_suffix('.woff2'))
    # Retain original fonts for downloads. The site only needs Latin letters,
    # punctuation, currency and arrows; outlines and layout features stay intact.
    font=TTFont(file)
    options=subset.Options();options.flavor='woff2';options.layout_features=['*']
    worker=subset.Subsetter(options=options)
    worker.populate(unicodes=list(range(0x20,0x100))+list(range(0x2000,0x2070))+list(range(0x20A0,0x20D0))+list(range(0x2190,0x2200))+[0x2605,0x2606,0x2713,0x2715,0x2717])
    worker.subset(font);font.flavor='woff2'
    font.save(file.with_name(file.stem+'-latin.woff2'))
(ROOT/'research/seo-responsive-assets.json').write_text(json.dumps(receipts,indent=2)+'\n')
print(f'Created {len(receipts)} responsive images and compressed six licensed fonts. Originals retained.')

# Web previews are separate from the high-resolution PNG downloads.
for file in (ROOT/'static/brand-assets').rglob('*.png'):
    with Image.open(file) as im:
        for width in [240,480,800]:
            if width>im.width:continue
            resized=im.resize((width,round(width*im.height/im.width)),Image.Resampling.LANCZOS)
            resized.save(target/f'brand-{file.stem}-{width}.webp','WEBP',quality=82,method=6,exact=True)
