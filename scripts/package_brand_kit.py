"""Create a curated public bundle without working research or account details."""
from pathlib import Path
from PIL import Image
import hashlib,json,shutil,zipfile
ROOT=Path(__file__).resolve().parents[1]
KIT=ROOT/'branding/brand-kit'
# Read reviewed color metadata without rerunning the layout generator on import.
category_data=json.loads((ROOT/'static/brand-assets/brand.json').read_text())['categories']
TAGS={key:(value['label'],value['background'],value['text']) for key,value in category_data.items()}
assets=[]
for file in sorted(KIT.rglob('*')):
    if not file.is_file() or file.name=='brand.json':continue
    entry={'path':file.relative_to(KIT).as_posix(),'format':file.suffix.lstrip('.'),'bytes':file.stat().st_size,'sha256':hashlib.sha256(file.read_bytes()).hexdigest()}
    if file.suffix=='.png':
        with Image.open(file) as im:
            entry.update(width=im.width,height=im.height,transparent='A' in im.getbands() and im.getchannel('A').getextrema()[0]<255)
    assets.append(entry)
manifest={'name':'Agent Swipe File','version':'1.0','url':'https://agentswipefile.com','tagline':'Good references. Better starting points.','description':'Creative reference libraries for you and your agent.','palette':{'cobalt':'#1646AC','navy':'#223351','canvas':'#FAF8F2','card':'#FFFEFA'},'categories':{k:{'label':label,'background':bg,'text':ink} for k,(label,bg,ink) in TAGS.items()},'formats':{'displayLogos':'Transparent PNG generated artwork; preserve the approved master.','utilityLogos':'Native outlined SVG and PNG; simpler applications of the identity.','launchLayouts':'Authored SVG compositions and editable HTML; PNG logo remains raster within SVG.'},'assets':assets}
(KIT/'brand.json').write_text(json.dumps(manifest,indent=2)+'\n')
public=ROOT/'static/brand-assets'
if public.exists():shutil.rmtree(public)
for folder in ['logos','social','guidelines','icons']:
    shutil.copytree(KIT/folder,public/folder)
shutil.copyfile(KIT/'brand.json',public/'brand.json')
# Browser assets are copied from the same reviewed icon masters as the brand kit.
for name in ['favicon.svg','favicon.ico','favicon-16x16.png','favicon-32x32.png','favicon-48x48.png','apple-touch-icon.png','android-chrome-192x192.png','android-chrome-512x512.png','site.webmanifest']:
    shutil.copyfile(KIT/'icons'/name,ROOT/'static'/name)
with Image.open(KIT/'icons/logo-icon-1024.png') as image:
    image.resize((512,512),Image.Resampling.LANCZOS).save(ROOT/'static/images/publisher-mark-512.png')
shutil.copyfile(KIT/'icons/logo-icon.svg',ROOT/'static/images/publisher-mark-512.svg')
dest=ROOT/'static/downloads/agentswipefile-brand-kit.zip'
with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED) as archive:
    for file in sorted(KIT.rglob('*')):
        if file.is_file():archive.write(file,'agentswipefile-brand-kit/'+file.relative_to(KIT).as_posix())
with zipfile.ZipFile(dest) as archive:assert archive.testzip() is None
print(f'Packaged {len(assets)} brand assets. ZIP: {dest.stat().st_size:,} bytes.')
