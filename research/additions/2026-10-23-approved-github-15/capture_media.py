"""Capture public source screenshots and official icons. Does not install or run vendor code."""
import hashlib, io, json, re, subprocess, time
from pathlib import Path
from urllib.parse import urljoin
from urllib.request import Request, urlopen

ROOT = Path('research/additions/2026-10-23-approved-github-15')
MEDIA = ROOT / 'media'
MEDIA.mkdir(parents=True, exist_ok=True)
UA = 'AgentSwipeFile/1.0 (public preview; no install)'
DATE = '2026-10-23T20:05:00Z'

PAGES = [
    ('awesome-claude-code', 'https://github.com/hesreallyhim/awesome-claude-code', 'https://github.com/hesreallyhim.png'),
    ('awesome-agent-skills', 'https://officialskills.sh/', None),
    ('anthropic-skills', 'https://github.com/anthropics/skills', 'https://github.com/anthropics.png'),
    ('awesome-selfhosted', 'https://awesome-selfhosted.net/', None),
    ('free-for-dev', 'https://free-for.dev/', None),
    ('public-apis', 'https://github.com/public-apis/public-apis', 'https://github.com/public-apis.png'),
    ('awesome-llm-apps', 'https://github.com/Shubhamsaboo/awesome-llm-apps', 'https://github.com/Shubhamsaboo.png'),
    ('openalternative', 'https://openalternative.co/', None),
    ('awesome-copilot', 'https://awesome-copilot.github.com/', None),
    ('mcp-reference-servers', 'https://github.com/modelcontextprotocol/servers', 'https://github.com/modelcontextprotocol.png'),
    ('awesome-claude-code-subagents', 'https://github.com/VoltAgent/awesome-claude-code-subagents', 'https://github.com/VoltAgent.png'),
    ('openai-cookbook', 'https://developers.openai.com/cookbook', None),
    ('claude-cookbooks', 'https://github.com/anthropics/claude-cookbooks', 'https://github.com/anthropics.png'),
    ('fabric-patterns', 'https://github.com/danielmiessler/Fabric/tree/main/data/patterns', 'https://github.com/danielmiessler.png'),
    ('raycast-prompt-explorer', 'https://ray.so/prompts', None),
]

def fetch(url, limit=800000):
    req = Request(url, headers={'User-Agent': UA, 'Accept': 'text/html,image/*,*/*'})
    with urlopen(req, timeout=30) as resp:
        return resp.status, resp.geturl(), resp.read(limit), resp.headers.get('content-type', '')

def icon_candidates(page_url):
    try:
        status, final, raw, ctype = fetch(page_url, 250000)
    except Exception as exc:
        return [], str(exc)[:200]
    html = raw.decode('utf-8', 'replace')
    found = []
    for rel, href in re.findall(r'<link[^>]+rel=["\']([^"\']+)["\'][^>]+href=["\']([^"\']+)["\']', html, re.I):
        if any(token in rel.lower() for token in ('apple-touch-icon', 'icon', 'shortcut')):
            found.append(urljoin(final, href))
    for href, rel in re.findall(r'<link[^>]+href=["\']([^"\']+)["\'][^>]+rel=["\']([^"\']+)["\']', html, re.I):
        if any(token in rel.lower() for token in ('apple-touch-icon', 'icon', 'shortcut')):
            found.append(urljoin(final, href))
    # prefer apple-touch, then png/ico, skip svg if a raster exists
    def rank(url):
        low = url.lower()
        score = 0
        if 'apple-touch' in low: score -= 10
        if low.endswith('.svg') or '.svg?' in low: score += 20
        if any(low.endswith(ext) or ext in low for ext in ('.png', '.webp', '.ico', '.jpg')): score -= 3
        return score
    ordered = []
    for url in sorted(dict.fromkeys(found), key=rank):
        if url not in ordered:
            ordered.append(url)
    return ordered, None

def screenshot(slug, url):
    png = MEDIA / f'{slug}-source.png'
    if png.exists() and png.stat().st_size > 20000:
        return png, 0, 'reused'
    if png.exists():
        png.unlink()
    cmd = [
        'google-chrome', '--headless=new', '--no-sandbox', '--disable-gpu', '--disable-dev-shm-usage',
        '--hide-scrollbars', '--force-device-scale-factor=1', '--window-size=1200,850',
        f'--screenshot={png.resolve()}', f'--user-data-dir=/tmp/chrome-{slug}', url,
    ]
    proc = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    deadline = time.time() + 18
    last = -1
    stable = 0
    while time.time() < deadline:
        if png.exists():
            size = png.stat().st_size
            if size > 8000 and size == last:
                stable += 1
                if stable >= 3:
                    break
            else:
                stable = 0
            last = size
        if proc.poll() is not None and png.exists() and png.stat().st_size > 8000:
            break
        time.sleep(0.4)
    if proc.poll() is None:
        proc.kill()
        try:
            proc.wait(timeout=5)
        except Exception:
            pass
    return png, 0, 'captured'

def to_webp_screenshot(png, slug):
    from PIL import Image
    with Image.open(png) as im:
        im = im.convert('RGB')
        if im.size != (1200, 850):
            im = im.resize((1200, 850), Image.Resampling.LANCZOS)
        out = Path('static/images') / f'{slug}.webp'
        out.parent.mkdir(parents=True, exist_ok=True)
        im.save(out, 'WEBP', quality=84, method=6)
        data = out.read_bytes()
        return {
            'image': f'/images/{slug}.webp',
            'sha256': hashlib.sha256(data).hexdigest(),
            'bytes': len(data),
            'width': 1200,
            'height': 850,
            'kind': 'source-page preview',
            'viewport': '1200x850',
            'method': 'Chrome headless screenshot of the public page',
            'checkedAt': '2026-10-23',
            'sourcePng': str(png),
        }

def to_icon(raw, slug, source_url, source_page, note):
    from PIL import Image
    im = Image.open(io.BytesIO(raw))
    im = im.convert('RGBA')
    im = im.resize((80, 80), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, 'WEBP', quality=90, method=6)
    data = buf.getvalue()
    digest = hashlib.sha256(data).hexdigest()
    name = f'{slug}-{digest[:10]}.webp'
    path = Path('static/icons') / name
    path.write_bytes(data)
    return {
        'icon': f'/icons/{name}',
        'sourceUrl': source_url,
        'sourcePage': source_page,
        'checkedAt': DATE,
        'width': 80,
        'height': 80,
        'sha256': digest,
        'bytes': len(data),
        'note': note,
    }

def main():
    shots = {}
    icons = {}
    errors = []
    for slug, url, fallback in PAGES:
        print('shot', slug, flush=True)
        try:
            png, code, err = screenshot(slug, url)
            if not png.exists() or png.stat().st_size < 1000:
                errors.append({'slug': slug, 'stage': 'screenshot', 'code': code, 'err': err})
                continue
            shots[slug] = to_webp_screenshot(png, slug)
            shots[slug]['pageUrl'] = url
        except Exception as exc:
            errors.append({'slug': slug, 'stage': 'screenshot', 'err': str(exc)[:300]})
            continue
        print('icon', slug, flush=True)
        candidates, icon_err = ([], None)
        if fallback is None:
            candidates, icon_err = icon_candidates(url)
        else:
            candidates = [fallback]
        saved = None
        tried = []
        for candidate in candidates[:6]:
            if '.svg' in candidate.lower():
                tried.append({'url': candidate, 'skip': 'svg'})
                continue
            try:
                status, final, raw, ctype = fetch(candidate, 2000000)
                if 'svg' in ctype:
                    tried.append({'url': final, 'skip': 'svg-type'})
                    continue
                note = 'Official icon from the public page.' if fallback is None else 'GitHub owner avatar shown on the repository. No separate product mark was used.'
                saved = to_icon(raw, slug, final, url, note)
                saved['httpStatus'] = status
                break
            except Exception as exc:
                tried.append({'url': candidate, 'err': str(exc)[:180]})
        if not saved and fallback:
            try:
                status, final, raw, ctype = fetch(fallback, 2000000)
                saved = to_icon(raw, slug, final, url, 'GitHub owner avatar shown on the repository. No separate product mark was used.')
            except Exception as exc:
                tried.append({'url': fallback, 'err': str(exc)[:180]})
        if saved:
            icons[slug] = saved
        else:
            errors.append({'slug': slug, 'stage': 'icon', 'tried': tried, 'icon_err': icon_err})
    # extra evidence probes
    probes = {}
    for name, url in [
        ('advertise', 'https://openalternative.co/advertise'),
        ('copilot-llms', 'https://awesome-copilot.github.com/llms.txt'),
    ]:
        try:
            status, final, raw, ctype = fetch(url, 120000)
            text = raw.decode('utf-8', 'replace')
            plain = re.sub(r'<[^>]+>', ' ', text)
            plain = re.sub(r'\s+', ' ', plain).strip()
            probes[name] = {'status': status, 'final': final, 'excerpt': plain[:1500], 'bytes': len(raw)}
        except Exception as exc:
            probes[name] = {'error': str(exc)[:300]}
    out = {'retrievedAt': DATE, 'screenshots': shots, 'icons': icons, 'errors': errors, 'probes': probes}
    (ROOT / 'media.json').write_text(json.dumps(out, indent=2))
    print('screenshots', len(shots), 'icons', len(icons), 'errors', len(errors))

if __name__ == '__main__':
    main()
