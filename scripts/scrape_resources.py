"""Bounded public-page enrichment. Raw source material stays outside the publish directory."""
import concurrent.futures
import csv
import json
from pathlib import Path
import re
import subprocess
import time
import threading

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / '.firecrawl'
CACHE.mkdir(exist_ok=True)
RATE_LOCK = threading.Lock()
LAST_START = 0.0

def reserve_request():
    global LAST_START
    with RATE_LOCK:
        delay = max(0.0, LAST_START + 8 - time.monotonic())
        if delay:
            time.sleep(delay)
        LAST_START = time.monotonic()

def slug(name):
    return re.sub(r'[^a-z0-9]+', '-', name.lower()).strip('-')

def scrape(row):
    target = CACHE / f'{slug(row["name"])}.json'
    if target.exists():
        return {'name': row['name'], 'result': 'cached'}
    started = time.time()
    for attempt in range(2):
        reserve_request()
        result = subprocess.run(['firecrawl', 'scrape', row['url'], '--format', 'markdown,images,screenshot', '--json', '-o', str(target)], capture_output=True, text=True, timeout=100)
        if 'Rate limit exceeded' not in result.stderr:
            break
        delay = re.search(r'retry after (\d+)s', result.stderr)
        time.sleep(min(60, int(delay.group(1)) + 2) if delay else 55)
    status = 'saved' if target.exists() and result.returncode == 0 else 'failed'
    return {'name': row['name'], 'result': status, 'seconds': round(time.time()-started), 'error': result.stderr[-250:] if status == 'failed' else ''}

if __name__ == '__main__':
    with (ROOT/'research/resource-catalog.csv').open(newline='') as f:
        rows = list(csv.DictReader(f))
    more = ROOT/'research/additional-resources.json'
    if more.exists():
        rows.extend(json.loads(more.read_text()))
    receipts = []
    # Match the configured Firecrawl account's two-job concurrency limit.
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        futures = {pool.submit(scrape, row): row for row in rows}
        for future in concurrent.futures.as_completed(futures):
            try:
                receipt = future.result()
            except Exception as exc:
                receipt = {'name': futures[future]['name'], 'result': 'failed', 'error': str(exc)[:160]}
            receipts.append(receipt)
            print(json.dumps(receipt), flush=True)
            (ROOT/'research/scrape-receipts.json').write_text(json.dumps(receipts, indent=2))
