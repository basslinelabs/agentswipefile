"""Install an image-generation comp in the local comparison board with provenance."""
from pathlib import Path
import argparse
import json
import re
import shutil
import subprocess
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser()
parser.add_argument('--source',type=Path,required=True)
parser.add_argument('--name',required=True)
args=parser.parse_args()
assert re.fullmatch('[a-z-]+',args.name)
assert args.source.is_file() and str(args.source).startswith('/Users/ramonchanco/.codex/generated_images/')
target=ROOT/'.impeccable/mocks/decision'/f'{args.name}.png'
sidecar=target.with_name(target.name+'.json')
meta=json.loads(sidecar.read_text())
shutil.copyfile(args.source,target)
subprocess.run(['/Users/ramonchanco/.agents/skills/impeccable/scripts/impeccable','embed-prompt',str(target),'--prompt',meta['prompt']],check=True,capture_output=True,text=True)
with Image.open(target) as im:meta['actualDimensions']=list(im.size)
meta['originalGenerationPath']=str(args.source)
sidecar.write_text(json.dumps(meta,indent=2))
print(json.dumps({'direction':args.name,'path':str(target),'dimensions':meta['actualDimensions']}))
