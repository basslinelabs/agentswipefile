"""Deterministic related-resource picks for resource pages.

Each page still shows three cards. Candidates must share a category or a
collection. Ranking uses catalog fields already on the record. A second pass
spreads inbound links so published resources are not left without them.
"""
from collections import Counter
import re

RELATED_COUNT = 3
MIN_INBOUND = 2
MAX_INBOUND = 8
# Repos is a packaging collection, not a topic. Keep it weaker than topical collections.
COLLECTION_WEIGHT = {'repos': 5}
STOP = {
    'a', 'an', 'the', 'and', 'or', 'of', 'for', 'to', 'in', 'on', 'with', 'from',
    'by', 'your', 'you', 'this', 'that', 'is', 'are', 'as', 'at', 'be', 'it',
    'its', 'into', 'over', 'than', 'then', 'their', 'them', 'they', 'we', 'our',
}


def tokens(text):
    return {token for token in re.findall(r'[a-z0-9]+', (text or '').lower()) if token not in STOP and len(token) > 2}


def documented_caps(record):
    caps = (record.get('workflow') or {}).get('capabilities') or {}
    return {key for key, value in caps.items() if isinstance(value, dict) and value.get('status') == 'documented'}


def documented_platforms(record):
    platforms = (record.get('workflow') or {}).get('platforms') or []
    return {
        (item.get('platform') or '').lower()
        for item in platforms
        if item.get('status') == 'documented' and item.get('scope') == 'resource'
    }


def is_linkable(record):
    """Unavailable or unpublished records stay out of Related cards."""
    status = str(record.get('status') or '').strip().lower()
    if status in {'unavailable', 'unpublished', 'draft'}:
        return False
    if record.get('published') is False or record.get('available') is False:
        return False
    return True


def shares_category_or_collection(page, candidate):
    if set(page.get('categories') or []) & set(candidate.get('categories') or []):
        return True
    if set(page.get('collections') or []) & set(candidate.get('collections') or []):
        return True
    return False


def is_related_candidate(page, candidate):
    if page.get('slug') == candidate.get('slug'):
        return False
    if not is_linkable(candidate):
        return False
    return shares_category_or_collection(page, candidate)


def similarity(page, candidate):
    score = 0
    page_cats = set(page.get('categories') or [])
    cand_cats = set(candidate.get('categories') or [])
    score += 7 * len(page_cats & cand_cats)
    if page.get('categories') and candidate.get('categories') and page['categories'][0] == candidate['categories'][0]:
        score += 4
    for collection in set(page.get('collections') or []) & set(candidate.get('collections') or []):
        score += COLLECTION_WEIGHT.get(collection, 16)
    score += 16 * len(set(page.get('subcategories') or []) & set(candidate.get('subcategories') or []))
    score += 6 * len(set(page.get('sectionTypes') or []) & set(candidate.get('sectionTypes') or []))
    page_job = (page.get('workflow') or {}).get('primaryJob')
    cand_job = (candidate.get('workflow') or {}).get('primaryJob')
    if page_job and page_job == cand_job:
        score += 5
    score += 4 * len(tokens(page.get('kind')) & tokens(candidate.get('kind')))
    score += 2 * len(documented_caps(page) & documented_caps(candidate))
    score += 1 * len(documented_platforms(page) & documented_platforms(candidate))
    page_best = tokens(' '.join(page.get('bestFor') or []))
    cand_best = tokens(' '.join(candidate.get('bestFor') or []))
    score += min(4, len(page_best & cand_best))
    return score


def ranked_candidates(page, records):
    scored = []
    for candidate in records:
        if not is_related_candidate(page, candidate):
            continue
        scored.append((similarity(page, candidate), candidate['slug'], candidate))
    scored.sort(key=lambda item: (-item[0], item[1]))
    return scored


def assign(records, count=RELATED_COUNT, min_inbound=MIN_INBOUND, max_inbound=MAX_INBOUND):
    """Return {page_slug: [related_slug, ...]} for every record.

    Same input always yields the same picks. Page order in `records` does not
    change the result.
    """
    by_slug = {record['slug']: record for record in records}
    pages = sorted(records, key=lambda record: record['slug'])
    ranked = {}
    scores = {}
    for page in pages:
        rows = ranked_candidates(page, records)
        ranked[page['slug']] = rows
        for score, slug, _candidate in rows:
            scores[(page['slug'], slug)] = score

    picks = {}
    inbound = Counter()
    for page in pages:
        chosen = [slug for _score, slug, _candidate in ranked[page['slug']][:count]]
        picks[page['slug']] = chosen
        inbound.update(chosen)

    def current_score(page_slug, related_slug):
        return scores.get((page_slug, related_slug), -1)

    def raise_mins():
        guard = 0
        while guard < 8000:
            guard += 1
            needy = sorted(
                (record['slug'] for record in pages if is_linkable(record) and inbound[record['slug']] < min_inbound),
                key=lambda slug: (inbound[slug], slug),
            )
            if not needy:
                return
            progressed = False
            for target in needy:
                if inbound[target] >= min_inbound:
                    continue
                best = None
                for page in pages:
                    page_slug = page['slug']
                    if page_slug == target or target in picks[page_slug]:
                        continue
                    if (page_slug, target) not in scores:
                        continue
                    current = picks[page_slug]
                    if not current:
                        continue
                    above = [slug for slug in current if inbound[slug] > min_inbound]
                    pool = above or (current if inbound[target] == 0 else [])
                    if not pool:
                        continue
                    victim = sorted(pool, key=lambda slug: (current_score(page_slug, slug), -inbound[slug], slug))[0]
                    drop = current_score(page_slug, victim) - current_score(page_slug, target)
                    key = (drop, -current_score(page_slug, target), page_slug, victim)
                    if best is None or key < best[0]:
                        best = (key, page_slug, victim)
                if not best:
                    continue
                _key, page_slug, victim = best
                picks[page_slug] = [target if slug == victim else slug for slug in picks[page_slug]]
                inbound[victim] -= 1
                inbound[target] += 1
                progressed = True
            if not progressed:
                return

    def enforce_cap():
        guard = 0
        while guard < 8000:
            guard += 1
            over = sorted(
                (record['slug'] for record in pages if inbound[record['slug']] > max_inbound),
                key=lambda slug: (-inbound[slug], slug),
            )
            if not over:
                return
            progressed = False
            for slug in over:
                if inbound[slug] <= max_inbound:
                    continue
                donors = [page for page in pages if slug in picks[page['slug']]]
                donors.sort(key=lambda page: (current_score(page['slug'], slug), page['slug']))
                placed = False
                for page in donors:
                    page_slug = page['slug']
                    alts = [
                        candidate_slug
                        for _score, candidate_slug, _candidate in ranked[page_slug]
                        if candidate_slug not in picks[page_slug] and inbound[candidate_slug] < max_inbound
                    ]
                    if not alts:
                        continue
                    alts.sort(key=lambda candidate_slug: (
                        0 if inbound[candidate_slug] < min_inbound else 1,
                        -current_score(page_slug, candidate_slug),
                        inbound[candidate_slug],
                        candidate_slug,
                    ))
                    replacement = alts[0]
                    picks[page_slug] = [replacement if item == slug else item for item in picks[page_slug]]
                    inbound[slug] -= 1
                    inbound[replacement] += 1
                    placed = True
                    progressed = True
                    break
                if placed:
                    break
            if not progressed:
                return

    def restore_relevance():
        guard = 0
        changed = True
        while changed and guard < 2000:
            guard += 1
            changed = False
            for page in pages:
                page_slug = page['slug']
                current = picks[page_slug]
                droppable = [slug for slug in current if inbound[slug] > min_inbound]
                if not droppable:
                    continue
                worst = sorted(droppable, key=lambda slug: (current_score(page_slug, slug), slug))[0]
                better = [
                    candidate_slug
                    for _score, candidate_slug, _candidate in ranked[page_slug]
                    if candidate_slug not in current
                    and inbound[candidate_slug] < max_inbound
                    and current_score(page_slug, candidate_slug) > current_score(page_slug, worst)
                ]
                if not better:
                    continue
                better.sort(key=lambda slug: (-current_score(page_slug, slug), inbound[slug], slug))
                replacement = better[0]
                picks[page_slug] = [replacement if slug == worst else slug for slug in current]
                inbound[worst] -= 1
                inbound[replacement] += 1
                changed = True

    raise_mins()
    enforce_cap()
    raise_mins()
    restore_relevance()
    raise_mins()
    enforce_cap()

    for page_slug, chosen in picks.items():
        picks[page_slug] = sorted(chosen, key=lambda slug: (-current_score(page_slug, slug), slug))
        # Keep only slugs that still exist, in case a caller passed a partial catalog.
        picks[page_slug] = [slug for slug in picks[page_slug] if slug in by_slug]
    return picks


def related_records(page, records, picks=None):
    chosen = (picks or assign(records)).get(page['slug'], [])
    by_slug = {record['slug']: record for record in records}
    return [by_slug[slug] for slug in chosen if slug in by_slug]


def inbound_counts(picks):
    counts = Counter()
    for chosen in picks.values():
        counts.update(chosen)
    return counts


def unmet_inbound(records, picks=None, min_inbound=MIN_INBOUND):
    """Published resources that still have fewer than min_inbound related links."""
    picks = picks or assign(records)
    inbound = inbound_counts(picks)
    unmet = []
    for record in sorted(records, key=lambda item: item['slug']):
        if not is_linkable(record):
            continue
        sources = [
            page['slug']
            for page in records
            if is_related_candidate(page, record)
        ]
        if inbound[record['slug']] < min_inbound:
            unmet.append({
                'slug': record['slug'],
                'inbound': inbound[record['slug']],
                'possibleSources': len(sources),
            })
    return unmet
