"""Rendered copy and fact chips. Catalog JSON stays verbatim."""
import html
import re

E = lambda x: html.escape(str(x), quote=True)
LABEL = re.compile(r'(?:^|\s+)Review before installing\.?(?=\s|$)', re.I)
STAR = re.compile(r'GitHub reported ([\d,]+) stars')
# Lucide icons from lucide-static 0.544.0 (ISC). Stroke paths, pinned inline.
PATHS = {
    'check': '<path d="M20 6 9 17l-5-5"/>',
    'minus': '<path d="M5 12h14"/>',
    'star': '<path d="M11.525 2.295a.53.53 0 0 1 .95 0l2.31 4.679a2.123 2.123 0 0 0 1.595 1.16l5.166.756a.53.53 0 0 1 .294.904l-3.736 3.638a2.123 2.123 0 0 0-.611 1.878l.882 5.14a.53.53 0 0 1-.771.56l-4.618-2.428a2.122 2.122 0 0 0-1.973 0L6.396 21.01a.53.53 0 0 1-.77-.56l.881-5.139a2.122 2.122 0 0 0-.611-1.879L2.16 9.795a.53.53 0 0 1 .294-.906l5.165-.755a2.122 2.122 0 0 0 1.597-1.16z"/>',
    'calendar': '<path d="M8 2v4"/><path d="M16 2v4"/><rect width="18" height="18" x="3" y="4" rx="2"/><path d="M3 10h18"/>',
    'tag': '<path d="M12.586 2.586A2 2 0 0 0 11.172 2H4a2 2 0 0 0-2 2v7.172a2 2 0 0 0 .586 1.414l8.704 8.704a2.426 2.426 0 0 0 3.42 0l6.58-6.58a2.426 2.426 0 0 0 0-3.42z"/><circle cx="7.5" cy="7.5" r=".5" fill="currentColor"/>',
    'wallet': '<path d="M19 7V4a1 1 0 0 0-1-1H5a2 2 0 0 0 0 4h15a1 1 0 0 1 1 1v4h-3a2 2 0 0 0 0 4h3a1 1 0 0 0 1-1v-2a1 1 0 0 0-1-1"/><path d="M3 5v14a2 2 0 0 0 2 2h15a1 1 0 0 0 1-1v-4"/>',
}

# Research-method hedges stay in source records and PR notes. Pages state the fact.
HEDGE_SENTENCE = re.compile(
    r"\b(?:"
    r"we did not|this directory did not|this page did not|"
    r"did not (?:sign in|copy a message|install|connect|run|open|render|test|lint|verify|embed)|"
    r"(?:was|were) not (?:run|executed|tested|reviewed|fetched|authenticated|called|opened|audited|checked)|"
    r"not been authenticated|have not been (?:run|authenticated|tested)|"
    r"has not been (?:run|authenticated|tested)|"
    r"connection not tested|not stated|"
    r"public pages? reviewed|public source review only|no authenticated integration|"
    r"neither count was audited|checkout was not opened|"
    r"installer was not run|install was not run|command was not run"
    r")\b",
    re.I,
)
PAGE_BANS = [
    (re.compile(r"Last checked", re.I), "Last checked"),
    (re.compile(r"\bWe did not\b", re.I), "We did not"),
    (re.compile(r"\bThis directory did not\b", re.I), "This directory did not"),
    (re.compile(r"\bThis page did not\b", re.I), "This page did not"),
    (re.compile(r"\bNot stated\b"), "Not stated"),
    (re.compile(r"according to its public page", re.I), "according to its public page"),
    (re.compile(r"\bthe page names\b", re.I), "the page names"),
    (re.compile(r"we did not verify", re.I), "we did not verify"),
    (re.compile(r"\bas stated on\b", re.I), "as stated on"),
    (re.compile(r"have not been authenticated", re.I), "have not been authenticated"),
    (re.compile(r"has not been authenticated", re.I), "has not been authenticated"),
    (re.compile(r"\bwas not run\b", re.I), "was not run"),
    (re.compile(r"\bwere not run\b", re.I), "were not run"),
    (re.compile(r"connection not tested", re.I), "connection not tested"),
    (re.compile(r"Public page reviewed", re.I), "Public page reviewed"),
    (re.compile(r'class="callout"', re.I), "method callout"),
    (re.compile(r'class="checked-line"', re.I), "last-checked line"),
]

TRAILING_HEDGE = re.compile(
    r'(?:,?\s+(?:and|but))?\s+(?:'
    r'this directory did not\b.*|'
    r'(?:was|were) not installed\b.*|'
    r'did not review\b.*'
    r')$',
    re.I,
)

def public_text(text):
    """Drop internal labels and research-method sentences from rendered prose.

    Source records keep the original wording. Pages state the fact.
    """
    if not text:
        return ''
    cleaned = LABEL.sub(' ', str(text))
    cleaned = re.sub(r'\b[Tt]he page names\s+', 'Includes ', cleaned)
    parts = re.split(r'(?<=[.!?])\s+', cleaned.strip())
    kept = []
    for part in parts:
        clauses = []
        for clause in re.split(r';\s+', part):
            clause = TRAILING_HEDGE.sub('', clause).strip(' ,;')
            if clause and not HEDGE_SENTENCE.search(clause):
                clauses.append(clause)
        if not clauses:
            continue
        sentence = '; '.join(clauses)
        if part.rstrip()[-1:] in '.!?' and sentence[-1:] not in '.!?':
            sentence += part.rstrip()[-1]
        kept.append(sentence)
    cleaned = re.sub(r'\s{2,}', ' ', ' '.join(kept))
    return cleaned.strip()

def voice_violations(text):
    return [label for pattern, label in PAGE_BANS if pattern.search(text)]

def glyph(name, size=14):
    body = PATHS.get(name, PATHS['check'])
    return f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.55" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{body}</svg>'

def price_label(record):
    pricing = record.get('workflow', {}).get('pricing', {})
    if (pricing.get('accessLabel') or '').casefold() in {'early access', 'waitlist'}:
        return 'Waitlist'
    free = pricing.get('freeAccess')
    paid = bool(pricing.get('paidPlansAvailable'))
    preview = pricing.get('freeAccessType') == 'limited_preview'
    if free is True and paid and preview:
        return 'Free preview + paid'
    if free is True and paid:
        return 'Free + paid'
    if free is True and preview:
        return 'Free preview'
    if free is True:
        return 'Free'
    if free is False or paid:
        return 'Paid'
    return ''

def star_count(record):
    found = STAR.findall(' '.join(record.get('workflow', {}).get('limitations') or []))
    return found[0] if len(found) == 1 else ''

def fact_chips(record):
    parts = []
    kind = record.get('kind') or ''
    if kind:
        parts.append(f'<span class="fact-chip" title="{E(kind)}">{glyph("tag",13)}<span>{E(kind)}</span></span>')
    price = price_label(record)
    if price:
        parts.append(f'<span class="fact-chip">{glyph("wallet",13)}<span>{E(price)}</span></span>')
    stars = star_count(record)
    if stars:
        parts.append(f'<span class="fact-chip">{glyph("star",13)}<span class="sr-only">GitHub stars reported on the record: </span><span>{E(stars)}</span></span>')
    return f'<div class="fact-chips">{"".join(parts)}</div>' if parts else ''

def mark(value):
    low = re.sub(r'<[^>]+>', '', str(value)).strip().lower()
    if low.startswith('not established') or 'not stated' in low:
        return ''
    if low.startswith('documented') or low.startswith('free access documented') or low == 'described on the record':
        return f'<span class="mark mark-yes">{glyph("check",14)}{value}</span>'
    if low.startswith('free access not included'):
        return f'<span class="mark mark-no">{glyph("minus",14)}{value}</span>'
    return value
