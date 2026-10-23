"""Keep the no-auth skill website files and ZIP aligned with the public package."""
from pathlib import Path
import shutil
import zipfile

ROOT=Path(__file__).resolve().parents[1]
PACKAGE=ROOT/'public-skill'
target=ROOT/'static/skills/agentswipefile'
if target.exists():shutil.rmtree(target)
shutil.copytree(PACKAGE/'skills/agentswipefile',target,ignore=shutil.ignore_patterns('__pycache__','*.pyc','.DS_Store'))
archive_path=ROOT/'static/downloads/agentswipefile-skill.zip'
with zipfile.ZipFile(archive_path,'w',zipfile.ZIP_DEFLATED) as archive:
    for file in sorted(PACKAGE.rglob('*')):
        if not file.is_file() or '__pycache__' in file.parts or file.name=='.DS_Store':continue
        relative=file.relative_to(PACKAGE).as_posix()
        assert file.suffix in {'.md','.py','.yaml','.svg','.webp','.png'} or relative=='LICENSE',relative
        archive.write(file,relative)
with zipfile.ZipFile(archive_path) as archive:
    assert archive.testzip() is None
    assert archive.read('skills/agentswipefile/SKILL.md')==(target/'SKILL.md').read_bytes()
print(f'Packaged public skill and website mirror: {archive_path.stat().st_size:,} bytes.')
