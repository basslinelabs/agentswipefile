/** Multi-word catalog search: word boundaries, stopwords, and synonyms. */
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import test from 'node:test';
import {getResource, listRecent, searchResources} from '../netlify/functions/tools.mjs';

const catalog = JSON.parse(readFileSync(new URL('../netlify/functions/catalog.json', import.meta.url), 'utf8'));
const source = JSON.parse(readFileSync(new URL('../data/resources.json', import.meta.url), 'utf8'));

function ids(payload) {
  return payload.results.map(record => record.id);
}

test('get_resource og-folio includes pricing and access copied from the record', () => {
  const record = source.find(item => item.slug === 'og-folio');
  const payload = getResource(catalog, {id: 'og-folio'});
  const resource = payload.resource;
  assert.equal(resource.pricing, record.pricing);
  assert.equal(resource.pricingSourceUrl, record.workflow.pricing.sourceUrl);
  assert.ok(Array.isArray(resource.access));
  assert.ok(resource.access.length > 0);
  assert.deepEqual(resource.access, record.access.map(item => ({
    label: item.label,
    url: item.url,
    status: item.status,
  })));
  assert.equal(resource.markdownUrl, 'https://agentswipefile.com/resources/og-folio.md');
  assert.deepEqual(resource.collections, record.collections);
  assert.deepEqual(resource.subcategories, record.subcategories);
});

test('hero image includes unsection', () => {
  const payload = searchResources(catalog, {query: 'hero image', limit: 25});
  assert.ok(payload.results.length > 0);
  assert.ok(ids(payload).includes('unsection'), ids(payload).join(', '));
  assert.deepEqual(payload.query.terms, ['hero', 'image']);
  assert.deepEqual(payload.query.expanded, ['hero', 'landing page', 'section', 'image']);
  const hit = payload.results.find(record => record.id === 'unsection');
  assert.ok(hit.matchedTerms.includes('hero'));
  assert.ok(hit.matchedTerms.includes('section'));
  assert.equal(payload.limit, 25);
  assert.equal(typeof payload.total, 'number');
});

test('og image includes og-folio', () => {
  const payload = searchResources(catalog, {query: 'og image', limit: 25});
  assert.ok(ids(payload).includes('og-folio'), ids(payload).join(', '));
  assert.deepEqual(payload.query.terms, ['og', 'image']);
  assert.deepEqual(payload.query.expanded, ['open graph', 'share image', 'image']);
  assert.equal(payload.query.expanded.includes('og'), false);
  const hit = payload.results.find(record => record.id === 'og-folio');
  assert.ok(hit.matchedTerms.includes('open graph') || hit.matchedTerms.includes('share image'));
});

test('infographic x post includes diagram-design or posts-design', () => {
  const payload = searchResources(catalog, {query: 'infographic x post', limit: 25});
  const found = ids(payload);
  assert.ok(found.includes('diagram-design') || found.includes('posts-design'), found.join(', '));
  assert.deepEqual(payload.query.terms, ['infographic', 'x', 'post']);
  assert.ok(payload.query.expanded.includes('diagram'));
  assert.ok(payload.query.expanded.includes('social'));
  assert.equal(payload.query.expanded.includes('x'), false);
});

test('directory page layout includes the-component-gallery or unsection', () => {
  const payload = searchResources(catalog, {query: 'directory page layout', limit: 25});
  const found = ids(payload);
  assert.ok(found.includes('the-component-gallery') || found.includes('unsection'), found.join(', '));
  assert.deepEqual(payload.query.terms, ['directory', 'layout']);
  assert.ok(payload.query.expanded.includes('gallery'));
  assert.ok(payload.query.expanded.includes('page structure'));
});

test('a nonsense query returns no results', () => {
  const payload = searchResources(catalog, {query: 'zzzznotarealtermqqq', limit: 25});
  assert.equal(payload.results.length, 0);
  assert.equal(payload.total, 0);
  assert.deepEqual(payload.query.terms, ['zzzznotarealtermqqq']);
  assert.deepEqual(payload.query.expanded, ['zzzznotarealtermqqq']);
});

test('limit stays capped at 25', () => {
  const payload = searchResources(catalog, {query: 'directory page layout', limit: 100});
  assert.equal(payload.limit, 25);
  assert.equal(payload.results.length, 25);
  assert.ok(payload.total > 25);
  assert.ok(payload.results.every(record => Array.isArray(record.matchedTerms) && record.matchedTerms.length > 0));
});

test('terms under 3 characters and raw substrings do not match', () => {
  const sample = {
    categories: [],
    resources: [{
      id: 'unsection',
      name: 'Unsection',
      description: 'Many sections in an adspy board',
      kind: 'Library',
      categories: [],
      tags: [],
      bestFor: [],
    }],
  };
  assert.equal(searchResources(sample, {query: 'section'}).total, 0);
  assert.equal(searchResources(sample, {query: 'ad'}).total, 0);
  assert.equal(searchResources(sample, {query: 'og'}).total, 0);
  const sections = searchResources(sample, {query: 'sections'});
  assert.equal(sections.total, 1);
  assert.deepEqual(sections.results[0].matchedTerms, ['sections']);
});

test('added fields match when the record has them', () => {
  const sample = {
    categories: [],
    tags: [{id: 'ws', label: 'Share cards', kinds: ['collection']}],
    resources: [{
      id: 'only-extra',
      name: 'Plain',
      description: 'Nothing relevant here',
      kind: 'Library',
      categories: [],
      tags: ['ws'],
      bestFor: [],
      subcategories: ['billing-tools'],
      sectionTypes: ['pricing-table'],
      editorialNote: 'A note about charts',
      agentPrompt: 'Ask about diagrams',
      workflow: {primaryJob: 'Compare onboarding'},
    }],
  };
  for (const query of ['billing', 'pricing', 'charts', 'diagrams', 'onboarding', 'cards']) {
    const payload = searchResources(sample, {query});
    assert.equal(payload.total, 1, query);
    assert.equal(payload.results[0].id, 'only-extra', query);
  }
});

test('unavailable fixture is flagged and null dates sort last', () => {
  const sample = {
    categories: [],
    tags: [],
    resources: [
      {id: 'old', name: 'Old', url: 'https://agentswipefile.com/resources/old/', lastChecked: null, status: 'unavailable', unavailableSince: '2026-01-02', reason: 'The site no longer resolves.'},
      {id: 'new', name: 'New', url: 'https://agentswipefile.com/resources/new/', lastChecked: '2026-12-14'},
      {id: 'mid', name: 'Mid', url: 'https://agentswipefile.com/resources/mid/', lastChecked: '2026-01-01'},
    ],
  };
  const recent = listRecent(sample, {limit: 10});
  assert.deepEqual(recent.results.map(record => record.id), ['new', 'mid', 'old']);
  const gone = getResource(sample, {id: 'old'}).resource;
  assert.equal(gone.status, 'unavailable');
  assert.equal(gone.unavailableSince, '2026-01-02');
  assert.equal(gone.reason, 'The site no longer resolves.');
  assert.equal(gone.lastChecked, null);
});
