/** Pure catalog tools. They read the bundled document and do not touch the network. */

export const MAX_LIMIT = 25;
export const DEFAULT_LIMIT = 10;
const MAX_QUERY = 200;

export function clampLimit(limit) {
  if (limit === undefined || limit === null) return DEFAULT_LIMIT;
  const value = Number(limit);
  if (!Number.isFinite(value)) return DEFAULT_LIMIT;
  return Math.min(MAX_LIMIT, Math.max(1, Math.floor(value)));
}

function accessShape(item) {
  const row = {};
  if (item && item.label) row.label = item.label;
  if (item && item.url) row.url = item.url;
  if (item && item.status) row.status = item.status;
  return row;
}

function resultShape(record) {
  const result = {
    id: record.id,
    name: record.name,
    url: record.url,
    officialUrl: record.officialUrl,
    description: record.description,
    kind: record.kind,
    categories: record.categories,
    tags: record.tags,
    reviewBeforeInstalling: record.reviewBeforeInstalling === true,
    lastChecked: record.lastChecked,
  };
  if (record.pricing !== undefined) result.pricing = record.pricing;
  if (record.pricingSourceUrl !== undefined) result.pricingSourceUrl = record.pricingSourceUrl;
  if (Array.isArray(record.access)) result.access = record.access.map(accessShape);
  if (record.markdownUrl) result.markdownUrl = record.markdownUrl;
  if (Array.isArray(record.collections)) result.collections = record.collections;
  if (Array.isArray(record.subcategories)) result.subcategories = record.subcategories;
  if (record.status) result.status = record.status;
  if (record.unavailableSince) result.unavailableSince = record.unavailableSince;
  if (record.reason) result.reason = record.reason;
  return result;
}

const STOPWORDS = new Set(['a', 'an', 'the', 'for', 'of', 'to', 'and', 'page', 'references', 'examples', 'inspiration']);

const SYNONYMS = {
  og: ['open graph', 'share image'],
  x: ['social', 'post'],
  twitter: ['social', 'post'],
  infographic: ['diagram', 'chart'],
  hero: ['landing page', 'section'],
  layout: ['sections', 'components', 'page structure'],
  directory: ['gallery', 'index'],
};

const SPLIT = /[^\p{L}\p{N}]+/u;

function flatten(value) {
  if (value == null || value === false) return '';
  if (Array.isArray(value)) return value.map(flatten).filter(Boolean).join(' ');
  if (typeof value === 'object') return '';
  return String(value);
}

function collectionLabels(record, catalog) {
  const rows = Array.isArray(catalog?.tags) ? catalog.tags : [];
  const byId = new Map();
  for (const row of rows) {
    if (row && row.id && row.label && Array.isArray(row.kinds) && row.kinds.includes('collection')) byId.set(row.id, String(row.label));
  }
  const labels = [];
  const add = value => {
    if (typeof value === 'string' && value) labels.push(byId.get(value) || value);
    else if (value && typeof value === 'object' && value.label) labels.push(String(value.label));
  };
  for (const value of record.collectionLabels || []) add(value);
  for (const value of record.collections || []) add(value);
  for (const tag of record.tags || []) {
    const label = byId.get(tag);
    if (label) labels.push(label);
  }
  return labels;
}

/** Weighted fields. Name scores 3, kind or tags 2, every other field 1. Missing fields are skipped. */
function haystack(record, catalog) {
  return [
    {weight: 3, text: flatten(record.name)},
    {weight: 2, text: flatten([record.kind, record.tags])},
    {weight: 1, text: flatten(record.id)},
    {weight: 1, text: flatten(record.description)},
    {weight: 1, text: flatten(record.categories)},
    {weight: 1, text: flatten(record.bestFor)},
    {weight: 1, text: flatten(record.subcategories)},
    {weight: 1, text: flatten(collectionLabels(record, catalog))},
    {weight: 1, text: flatten(record.sectionTypes)},
    {weight: 1, text: flatten(record.editorialNote)},
    {weight: 1, text: flatten(record.workflow?.primaryJob)},
    {weight: 1, text: flatten(record.agentPrompt)},
  ];
}

function tokenize(text) {
  return text.toLowerCase().split(SPLIT).filter(term => term && !STOPWORDS.has(term));
}

function expandTerms(terms) {
  const expanded = [];
  const seen = new Set();
  const add = phrase => {
    const value = String(phrase).toLowerCase().trim();
    if (!value || seen.has(value)) return;
    seen.add(value);
    expanded.push(value);
  };
  for (const term of terms) {
    if (term.length >= 3) add(term);
    for (const synonym of SYNONYMS[term] || []) add(synonym);
  }
  return expanded;
}

function phrasePattern(phrase) {
  const words = phrase.toLowerCase().split(SPLIT).filter(Boolean);
  if (!words.length) return null;
  const body = words.map(word => word.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')).join('[^\\p{L}\\p{N}]+');
  return new RegExp(`(?:^|[^\\p{L}\\p{N}])${body}(?![\\p{L}\\p{N}])`, 'iu');
}

function fieldHit(text, pattern) {
  return Boolean(text) && pattern.test(text);
}

export function searchResources(catalog, {query, category, limit} = {}) {
  const text = String(query ?? '').trim();
  if (!text) return {results: [], limit: 0, note: 'Provide a query.'};
  if (text.length > MAX_QUERY) return {results: [], limit: 0, note: `Query is longer than ${MAX_QUERY} characters.`};
  const capped = clampLimit(limit);
  const categoryId = category ? String(category).trim().toLowerCase() : '';
  const known = new Set((catalog.categories || []).map(item => item.id));
  if (categoryId && !known.has(categoryId)) {
    return {results: [], limit: capped, note: `No category with id ${categoryId}.`};
  }
  const terms = tokenize(text);
  const expanded = expandTerms(terms);
  const patterns = new Map(expanded.map(term => [term, phrasePattern(term)]));
  const phrase = text.toLowerCase().split(SPLIT).filter(Boolean).join(' ');
  const exactPattern = terms.length > 0 && phrase.length >= 3 ? phrasePattern(phrase) : null;
  const scored = [];
  for (const record of catalog.resources) {
    if (categoryId && !(record.categories || []).includes(categoryId)) continue;
    const fields = haystack(record, catalog);
    const matchedTerms = [];
    let score = 0;
    for (const term of expanded) {
      const pattern = patterns.get(term);
      let name = 0;
      let kindOrTags = 0;
      let other = 0;
      for (const field of fields) {
        if (!fieldHit(field.text, pattern)) continue;
        if (field.weight === 3) name = 3;
        else if (field.weight === 2) kindOrTags = 2;
        else other = 1;
      }
      const weight = name + kindOrTags + other;
      if (weight > 0) {
        score += weight;
        matchedTerms.push(term);
      }
    }
    if (exactPattern && fields.some(field => fieldHit(field.text, exactPattern))) {
      score += 5;
      if (!matchedTerms.includes(phrase)) matchedTerms.push(phrase);
    }
    if (score > 0) scored.push({record, score, matchedTerms});
  }
  scored.sort((a, b) => b.score - a.score || a.record.name.localeCompare(b.record.name) || a.record.id.localeCompare(b.record.id));
  return {
    results: scored.slice(0, capped).map(hit => ({...resultShape(hit.record), matchedTerms: hit.matchedTerms})),
    limit: capped,
    total: scored.length,
    query: {terms, expanded},
  };
}

export function getResource(catalog, {id} = {}) {
  const key = String(id ?? '').trim();
  const record = catalog.resources.find(item => item.id === key);
  if (!record) return {error: `No resource with id ${key}.`};
  return {resource: resultShape(record)};
}

export function listCategories(catalog) {
  return {categories: catalog.categories, tags: catalog.tags};
}

export function listRecent(catalog, {limit} = {}) {
  const capped = clampLimit(limit);
  const rank = value => (typeof value === 'string' && value ? value : '');
  const ordered = [...catalog.resources].sort((a, b) => {
    const left = rank(a.lastChecked);
    const right = rank(b.lastChecked);
    if (left !== right) {
      if (!left) return 1;
      if (!right) return -1;
      return left < right ? 1 : -1;
    }
    return a.id < b.id ? -1 : a.id > b.id ? 1 : 0;
  });
  return {results: ordered.slice(0, capped).map(resultShape), limit: capped};
}

export function toolText(payload) {
  return JSON.stringify(payload);
}
