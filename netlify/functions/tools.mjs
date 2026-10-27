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
  return result;
}

function haystack(record) {
  return [record.id, record.name, record.description, record.kind, ...(record.categories || []), ...(record.tags || []), ...(record.bestFor || [])]
    .join(' ')
    .toLowerCase();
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
  const needle = text.toLowerCase();
  const matches = catalog.resources.filter(record => {
    if (categoryId && !(record.categories || []).includes(categoryId)) return false;
    return haystack(record).includes(needle);
  });
  return {results: matches.slice(0, capped).map(resultShape), limit: capped, total: matches.length};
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
  const ordered = [...catalog.resources].sort((a, b) => {
    if (a.lastChecked !== b.lastChecked) return a.lastChecked < b.lastChecked ? 1 : -1;
    return a.id < b.id ? -1 : a.id > b.id ? 1 : 0;
  });
  return {results: ordered.slice(0, capped).map(resultShape), limit: capped};
}

export function toolText(payload) {
  return JSON.stringify(payload);
}
