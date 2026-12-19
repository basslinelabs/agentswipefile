"""Publish only the allowlisted public skill package using the personal GitHub account."""
from pathlib import Path
import base64
import json
import os
import subprocess

ROOT=Path(__file__).resolve().parents[1]
PACKAGE=ROOT/'public-skill'
REPO='basslinelabs/agentswipefile-skill'
TOKEN=subprocess.run(['gh','auth','token','--hostname','github.com','--user','ramon-chanco'],capture_output=True,text=True,check=True).stdout.strip()
ENV=dict(os.environ,GH_TOKEN=TOKEN)

def api(path,payload=None,method=None):
    command=['gh','api',path]
    if method:command+=['--method',method]
    if payload is not None:command+=['--input','-']
    result=subprocess.run(command,input=json.dumps(payload) if payload is not None else None,env=ENV,capture_output=True,text=True)
    if result.returncode:
        raise RuntimeError(result.stderr.replace(TOKEN,'[REDACTED]')[:500])
    return json.loads(result.stdout)

def main():
    profile=api('user')
    assert profile['login']=='ramon-chanco'
    try:repo=api('repos/'+REPO)
    except RuntimeError as error:
        if '404' not in str(error):raise
        repo=api('orgs/basslinelabs/repos',{'name':'agentswipefile-skill','description':'Find creative reference libraries by task, budget and documented agent integrations. No authentication required.','homepage':'https://agentswipefile.com','private':False,'auto_init':False},'POST')
    assert repo['full_name']==REPO and not repo['private']
    try:api('repos/'+REPO+'/git/ref/heads/main')
    except RuntimeError as error:
        if not any(code in str(error) for code in ['404','409']):raise
        api('repos/'+REPO+'/contents/README.md',{'message':'Initialize Agent Swipe File skill','branch':'main','content':base64.b64encode((PACKAGE/'README.md').read_bytes()).decode()},'PUT')
    parents=[api('repos/'+REPO+'/git/ref/heads/main')['object']['sha']]
    expected=os.environ.get('ASF_SKILL_EXPECTED_HEAD')
    if expected and parents[0]!=expected:
        raise RuntimeError('The skill repository changed since preflight. Inspect the new head before publishing.')
    base_tree=api('repos/'+REPO+'/git/commits/'+parents[0])['tree']['sha']
    existing=api('repos/'+REPO+'/git/trees/'+base_tree+'?recursive=1')['tree']
    files=[]
    for path in sorted(PACKAGE.rglob('*')):
        if not path.is_file() or '__pycache__' in path.parts or '.git' in path.parts:continue
        relative=str(path.relative_to(PACKAGE))
        assert path.suffix in ['.md','.py','.yaml','.svg','.webp','.png'] or relative=='LICENSE',relative
        raw=path.read_bytes()
        if path.suffix not in ['.webp','.png']:
            text=raw.decode()
            assert not any(secret in text for secret in ['ramon@usebassline.com','OPENROUTER_API_KEY=','SCRAPECREATORS_API_KEY=']),relative
        blob=api('repos/'+REPO+'/git/blobs',{'content':base64.b64encode(raw).decode(),'encoding':'base64'},'POST')
        files.append({'path':relative,'mode':'100644','type':'blob','sha':blob['sha']})
    # Replace the obsolete README art without deleting unrelated remote files.
    if any(entry['path']=='assets/brand-archive.webp' for entry in existing) and not (PACKAGE/'assets/brand-archive.webp').exists():
        files.append({'path':'assets/brand-archive.webp','mode':'100644','type':'blob','sha':None})
    tree=api('repos/'+REPO+'/git/trees',{'base_tree':base_tree,'tree':files},'POST')
    commit=api('repos/'+REPO+'/git/commits',{'message':'Organize creative collections and improve agent discovery','tree':tree['sha'],'parents':parents},'POST')
    if parents:api('repos/'+REPO+'/git/refs/heads/main',{'sha':commit['sha'],'force':False},'PATCH')
    else:api('repos/'+REPO+'/git/refs',{'ref':'refs/heads/main','sha':commit['sha']},'POST')
    receipt={'url':repo['html_url'],'commit':commit['sha'],'files':len(files),'public':True,'owner':profile['login']}
    (ROOT/'research/skill-publication.json').write_text(json.dumps(receipt,indent=2))
    print(json.dumps(receipt,indent=2))

if __name__=='__main__':main()
