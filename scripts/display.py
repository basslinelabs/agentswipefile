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

def public_text(text):
    """Drop the internal install label from rendered prose. Source records keep it."""
    if not text:
        return ''
    cleaned = LABEL.sub(' ', str(text))
    cleaned = re.sub(r'[ \t]{2,}', ' ', cleaned)
    return cleaned.strip()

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
    checked = record.get('checkedAt') or ''
    if checked:
        parts.append(f'<span class="fact-chip">{glyph("calendar",13)}<span>Checked {E(checked)}</span></span>')
    return f'<div class="fact-chips">{"".join(parts)}</div>' if parts else ''

def mark(value):
    low = value.lower()
    if low.startswith('not established') or 'not stated' in low:
        return f'<span class="mark mark-no">{glyph("minus",14)}{value}</span>'
    if low.startswith('documented') or low.startswith('free access documented') or low == 'described on the record':
        return f'<span class="mark mark-yes">{glyph("check",14)}{value}</span>'
    if low.startswith('free access not included'):
        return f'<span class="mark mark-no">{glyph("minus",14)}{value}</span>'
    return value
