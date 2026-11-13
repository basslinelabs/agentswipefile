/**
 * Submit sitemap URLs to IndexNow after a production deploy.
 * IndexNow shares the submission with Bing (ChatGPT search and Copilot),
 * Yandex, Seznam, and Naver. The key file is public by design.
 *
 * Netlify's onSuccess hook runs this after the deploy is live. The script
 * exits 0 even when the ping fails, so a network error cannot fail the build.
 * Deploy previews and branch deploys never ping: CONTEXT must be production
 * and URL's host must be agentswipefile.com.
 *
 * The sitemap stamps every URL with one lastmod from data/publication.json.
 * A lastmod diff would skip page edits that do not bump that timestamp,
 * including the SEO pages waiting in open pull requests. A full production
 * sitemap is a few hundred URLs, under the 10,000 URL request cap.
 */
import {existsSync, readFileSync, readdirSync} from 'node:fs';
import {request} from 'node:https';
import {join} from 'node:path';
import {fileURLToPath, pathToFileURL} from 'node:url';

export const HOST = 'agentswipefile.com';
export const ENDPOINT = 'https://api.indexnow.org/indexnow';
export const MAX_URLS = 10000;
const KEY_FILE = /^[0-9a-f]{32}\.txt$/;

export function hostnameOf(value) {
  try {
    return new URL(value || '').hostname;
  } catch {
    return '';
  }
}

export function submissionAllowed(env) {
  const context = env.CONTEXT || '';
  if (context !== 'production') {
    return {ok: false, reason: `CONTEXT is ${context || 'unset'}`};
  }
  if (env.INDEXNOW_IS_LOCAL === '1') {
    return {ok: false, reason: 'local build'};
  }
  const siteHost = hostnameOf(env.URL);
  if (siteHost !== HOST) {
    return {ok: false, reason: `host is ${siteHost || 'unset'}`};
  }
  if (env.DEPLOY_PRIME_URL) {
    const primeHost = hostnameOf(env.DEPLOY_PRIME_URL);
    if (primeHost !== HOST) {
      return {ok: false, reason: `deploy host is ${primeHost || 'unset'}`};
    }
  }
  return {ok: true, host: HOST};
}

export function readKey(publishDir) {
  const names = readdirSync(publishDir).filter(name => KEY_FILE.test(name));
  if (names.length !== 1) {
    throw new Error(`expected one IndexNow key file in ${publishDir}, found ${names.length}`);
  }
  const filename = names[0];
  const key = filename.slice(0, -4);
  const body = readFileSync(join(publishDir, filename), 'utf8');
  if (body !== key) throw new Error('IndexNow key file must contain exactly the key');
  return {key, filename};
}

function decodeXml(value) {
  return value
    .replaceAll('&amp;', '&')
    .replaceAll('&lt;', '<')
    .replaceAll('&gt;', '>')
    .replaceAll('&quot;', '"')
    .replaceAll('&apos;', "'");
}

export function sitemapUrls(xml, host = HOST) {
  const urls = [];
  const seen = new Set();
  let dropped = 0;
  for (const match of xml.matchAll(/<loc>\s*([^<\s]+)\s*<\/loc>/g)) {
    const loc = decodeXml(match[1]);
    let parsed;
    try {
      parsed = new URL(loc);
    } catch {
      dropped += 1;
      continue;
    }
    if (parsed.protocol !== 'https:' || parsed.hostname !== host) {
      dropped += 1;
      continue;
    }
    if (seen.has(parsed.href)) continue;
    seen.add(parsed.href);
    urls.push(parsed.href);
  }
  return {urls, dropped};
}

export function chunkUrls(urls, size = MAX_URLS) {
  if (size < 1) throw new Error('IndexNow chunk size must be at least 1');
  const chunks = [];
  for (let index = 0; index < urls.length; index += size) chunks.push(urls.slice(index, index + size));
  return chunks;
}

function postJson(url, body) {
  const target = new URL(url);
  if (target.protocol !== 'https:' || target.hostname !== 'api.indexnow.org') {
    return Promise.reject(new Error('refusing unexpected IndexNow endpoint'));
  }
  const payload = Buffer.from(JSON.stringify(body));
  return new Promise((resolve, reject) => {
    const req = request({
      hostname: target.hostname,
      port: 443,
      path: `${target.pathname}${target.search}`,
      method: 'POST',
      headers: {
        'Content-Type': 'application/json; charset=utf-8',
        'Content-Length': payload.length,
      },
    }, res => {
      const chunks = [];
      res.on('data', chunk => {
        if (chunks.reduce((sum, item) => sum + item.length, 0) < 240) chunks.push(chunk);
      });
      res.on('end', () => {
        const status = res.statusCode || 0;
        const snippet = Buffer.concat(chunks).subarray(0, 240).toString('utf8').replace(/\s+/g, ' ').trim();
        if (status === 200 || status === 202) resolve(status);
        else reject(new Error(`IndexNow response ${status}${snippet ? `: ${snippet}` : ''}`));
      });
    });
    req.setTimeout(20000, () => req.destroy(new Error('request timed out')));
    req.on('error', error => reject(new Error(`network error: ${error.message}`)));
    req.end(payload);
  });
}

export function postIndexNow(body) {
  if (process.env.INDEXNOW_OFFLINE === '1') {
    return Promise.reject(new Error('offline; IndexNow was not contacted'));
  }
  return postJson(ENDPOINT, body);
}

export async function submit({publishDir, env = process.env, post = postIndexNow, maxUrls = MAX_URLS} = {}) {
  const decision = submissionAllowed(env);
  if (!decision.ok) {
    console.log(`IndexNow skipped: ${decision.reason}.`);
    return {skipped: true, reason: decision.reason};
  }
  const directory = publishDir || process.argv[2] || fileURLToPath(new URL('../dist/', import.meta.url));
  if (!existsSync(join(directory, 'sitemap.xml'))) throw new Error(`sitemap.xml is missing from ${directory}`);
  const {key, filename} = readKey(directory);
  const {urls, dropped} = sitemapUrls(readFileSync(join(directory, 'sitemap.xml'), 'utf8'));
  if (dropped > 0) console.warn(`IndexNow warning: skipped ${dropped} sitemap URL${dropped === 1 ? '' : 's'} outside https://${HOST}.`);
  if (urls.length === 0) {
    console.warn(`IndexNow warning: sitemap has no https://${HOST} URLs.`);
    return {skipped: true, reason: 'empty sitemap'};
  }
  const batches = chunkUrls(urls, maxUrls);
  console.log(`IndexNow submitting ${urls.length} URLs for ${HOST}. Key file: https://${HOST}/${filename}`);
  const statuses = [];
  for (const urlList of batches) {
    const status = await post({
      host: HOST,
      key,
      keyLocation: `https://${HOST}/${filename}`,
      urlList,
    });
    if (status !== 200 && status !== 202) throw new Error(`IndexNow response ${status}`);
    console.log(`IndexNow response ${status} for ${urlList.length} URL${urlList.length === 1 ? '' : 's'}.`);
    statuses.push(status);
  }
  return {skipped: false, count: urls.length, statuses};
}

export async function main(options = {}) {
  try {
    return await submit(options);
  } catch (error) {
    console.warn(`IndexNow warning: ${error.message}`);
    return {warned: true};
  }
}

const isDirectRun = process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href;
if (isDirectRun) {
  main().catch(error => {
    console.warn(`IndexNow warning: ${error.message}`);
  }).finally(() => {
    process.exit(0);
  });
}
