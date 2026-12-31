"""Shared comparison-table cell formatters.

Every guide and compare table reads catalog facts through this module so
Pricing, Best for, MCP, Agent skill, Free access, and Clients stay uniform.
Unknown facts stay blank. Prices and features are never invented.
"""
from __future__ import annotations

import html
import re

E = lambda x: html.escape(str(x), quote=True)

MONEY = re.compile(r'\$\d[\d,]*(?:\.\d+)?k?', re.I)
SKIP_PRICE = re.compile(
    r'check\s*plans?|contact|custom|not stated|quote|regional/cycle',
    re.I,
)
FREE_PRICE = re.compile(r'^(?:free|\$0(?:\.0+)?)$', re.I)
PREVIEW = re.compile(
    r'limited preview|limited free|free preview|limited samples|limited screenshots|'
    r'limited library|limited free library|\bpreview\b|~\s*3\s*%|about\s+3\s*%|\b3\s*%',
    re.I,
)
TRIAL_YES = re.compile(
    r'(?:free trial|\d+-day trial|starts with a \d+-day trial)',
    re.I,
)
TRIAL_NO = re.compile(
    r'(?:no(?:\s+\w+){0,3}\s+trial|does not offer[^.]*trial|not a time-limited trial|'
    r'trial terms|no time-limited trial)',
    re.I,
)
PERCENT = re.compile(r'(?:about\s+|~\s*)?(\d+)\s*%', re.I)
ACCOUNT = re.compile(r'\baccount\b', re.I)
YEARLY = re.compile(r'\b(?:year|yearly|annual|annually)\b', re.I)
QUARTERLY = re.compile(r'\bquarter', re.I)
MONTHLY = re.compile(r'\bmonth', re.I)
GENERIC_PLAN = re.compile(
    r'^(?:quarterly subscription|monthly access|individual access|annual access|'
    r'individual annual|free account|free library|free preview|free plan|free)$',
    re.I,
)


def _pricing(record):
    return (record.get('workflow') or {}).get('pricing') or {}


def _caps(record):
    return (record.get('workflow') or {}).get('capabilities') or {}


def _without_negated_free_plan(text):
    return re.sub(r'\b(?:no|not a|without a)\s+free plan\b', ' ', text or '', flags=re.I)


def _blob(record):
    pricing = _pricing(record)
    display = pricing.get('display') or {}
    parts = [
        record.get('pricing') or '',
        pricing.get('summary') or '',
        display.get('headline') or '',
        display.get('detail') or '',
    ]
    for plan in pricing.get('plans') or []:
        parts.extend([
            plan.get('name') or '',
            plan.get('price') or '',
            plan.get('billing') or '',
            plan.get('limits') or '',
        ])
        parts.extend(plan.get('included') or [])
    return ' '.join(parts)


def _has_trial(blob):
    if TRIAL_NO.search(blob or ''):
        return False
    return bool(TRIAL_YES.search(blob or ''))


def compact_amount(text):
    """Turn a verified catalog price into $X/mo or $X/yr notation."""
    if not text:
        return ''
    value = str(text).strip()
    value = re.sub(r'\s+equivalent\b', '', value, flags=re.I)
    value = re.sub(r'\ba month\b', '/mo', value, flags=re.I)
    value = re.sub(r'\bper month\b', '/mo', value, flags=re.I)
    value = re.sub(r'\bper year\b', '/yr', value, flags=re.I)
    value = re.sub(r'/month\b', '/mo', value, flags=re.I)
    value = re.sub(r'/year\b', '/yr', value, flags=re.I)
    value = re.sub(r'\s+/', '/', value)
    value = re.sub(r'\s+', ' ', value).strip()
    return value


def _amounts(text):
    return MONEY.findall(text or '')


def _is_free_plan(plan):
    price = (plan.get('price') or '').strip()
    name = (plan.get('name') or '').strip()
    if FREE_PRICE.match(price):
        return True
    if re.search(r'\bfree\b', name, re.I) and (not price or FREE_PRICE.match(compact_amount(price).replace('/mo', '').replace('/yr', '')) or price in {'Free', '$0'}):
        return True
    billing = (plan.get('billing') or '').strip().lower()
    return billing in {'free', 'free plan'} and (not price or price in {'Free', '$0'})


def _plan_label(name):
    label = re.sub(r'\s+(?:annual|monthly|yearly)$', '', name or '', flags=re.I).strip()
    if not label or GENERIC_PLAN.match(label):
        return ''
    return label


def _monthly_primary(price, billing):
    """True when the plan price is the monthly rate, not a yearly equivalent."""
    price = price or ''
    billing = billing or ''
    if re.search(r'\bequivalent\b', price, re.I):
        return False
    compact = compact_amount(price)
    if '/mo' not in compact or '/yr' in compact:
        return False
    return bool(re.match(r'\s*monthly\b', billing, re.I))


def _alternate_cycle(price, billing):
    """Alternate billed rate named beside a monthly plan price."""
    if not _monthly_primary(price, billing):
        return ''
    yearly = re.search(
        r'\$\d[\d,]*(?:\.\d+)?(?:/(?:user|seat|editor|member))?/month billed yearly',
        billing or '',
        re.I,
    )
    if yearly:
        return compact_amount(re.sub(r'\s+billed yearly$', '', yearly.group(0), flags=re.I)) + ' billed yearly'
    quarterly = re.search(
        r'\$\d[\d,]*(?:\.\d+)?/month(?: equivalent)? with quarterly(?: payment| billing)?',
        billing or '',
        re.I,
    )
    if quarterly:
        amount = re.sub(r'\s+equivalent\b', '', quarterly.group(0), flags=re.I)
        amount = re.sub(r'\s+with quarterly(?: payment| billing)?$', '', amount, flags=re.I)
        return compact_amount(amount) + ' billed quarterly'
    return ''


def _billing_note(price, billing):
    price = price or ''
    billing = billing or ''
    compact = compact_amount(price)
    if '/yr' in compact or 'quarter' in compact.lower():
        return ''
    if re.search(r'option also listed|alternative', billing, re.I):
        return ''
    # A monthly list price stays monthly when billing only names another cycle.
    if _monthly_primary(price, billing):
        return ''
    if re.search(r'\b(?:were not|not in the captured)\b', billing, re.I):
        return ''
    if QUARTERLY.search(billing) and not YEARLY.search(billing):
        return 'quarterly'
    if YEARLY.search(billing) or YEARLY.search(price):
        return 'billed yearly'
    return ''


def _monthly_from_billing(billing):
    match = re.search(r'\$\d[\d,]*(?:\.\d+)?/month(?:\s+equivalent)?', billing or '', re.I)
    if match:
        return compact_amount(match.group(0))
    return ''


def _yearly_monthly(price, billing):
    blob = f'{price} {billing}'
    match = re.search(r'\$\d[\d,]*(?:\.\d+)?/month(?:\s+equivalent)?\s+yearly', blob, re.I)
    if match:
        return compact_amount(re.sub(r'\s+yearly$', '', match.group(0), flags=re.I))
    match = re.search(r'\$\d[\d,]*(?:\.\d+)?/month yearly', blob, re.I)
    if match:
        return compact_amount(match.group(0).replace(' yearly', ''))
    return _monthly_from_billing(billing)


def _yearly_total(price, billing):
    blob = f'{price} {billing}'
    match = re.search(r'\$\d[\d,]*(?:\.\d+)?/year', blob, re.I)
    if match:
        return compact_amount(match.group(0))
    match = re.search(r'billed \$(\d[\d,]*(?:\.\d+)?) annually', blob, re.I)
    if match:
        return f'${match.group(1)}/yr'
    match = re.search(r'\$(\d[\d,]*(?:\.\d+)?)\s+billed yearly', blob, re.I)
    if match:
        return f'${match.group(1)}/yr'
    match = re.search(r'or \$(\d[\d,]*(?:\.\d+)?) billed yearly', blob, re.I)
    if match:
        return f'${match.group(1)}/yr'
    return ''


def _paid_line(plan):
    price = (plan.get('price') or '').strip()
    billing = (plan.get('billing') or '').strip()
    if not price or SKIP_PRICE.search(price) or SKIP_PRICE.search(billing):
        return ''
    if _is_free_plan(plan):
        return ''
    yearly_monthly = _yearly_monthly(price, billing)
    yearly = _yearly_total(price, billing)
    compact = compact_amount(price)
    if yearly_monthly and yearly:
        amount = f'{yearly_monthly} ({yearly})'
    elif yearly_monthly and YEARLY.search(f'{price} {billing}'):
        amount = f'{yearly_monthly} (billed yearly)'
    elif MONEY.search(compact):
        amount = compact
        # Bare "$9" or "$50k" with a monthly or yearly billing field.
        if re.fullmatch(r'\$\d[\d,]*(?:\.\d+)?k?', amount):
            if YEARLY.search(billing) and not MONTHLY.search(billing):
                amount = f'{amount}/yr'
            elif MONTHLY.search(billing) or 'seat' in billing.lower() or 'editor' in billing.lower() or 'member' in billing.lower() or 'user' in billing.lower():
                unit = ''
                for token in ('seat', 'editor', 'member', 'user'):
                    if token in billing.lower():
                        unit = f'/{token}'
                        break
                amount = f'{amount}{unit}/mo'
        # Prefer the yearly monthly rate when the price lists both cycles.
        yearly_rate = re.search(r'\$\d[\d,]*(?:\.\d+)?/mo(?:nth)? yearly', price, re.I)
        if yearly_rate:
            amount = compact_amount(re.sub(r'\s+yearly$', '', yearly_rate.group(0), flags=re.I))
            yearly_total = _yearly_total(price, billing)
            amount = f'{amount} ({yearly_total})' if yearly_total else f'{amount} (billed yearly)'
        alternate = _alternate_cycle(price, billing)
        if alternate and alternate not in amount:
            amount = f'{amount}, or {alternate}'
        note = _billing_note(price, billing)
        if note and note not in amount and f'({note})' not in amount and '/yr' not in amount:
            amount = f'{amount} ({note})'
    else:
        return ''
    # Keep only verified money tokens.
    if not MONEY.search(amount):
        return ''
    label = _plan_label(plan.get('name') or '')
    return f'{label}: {amount}' if label else amount


def _free_line(record):
    pricing = _pricing(record)
    blob = _blob(record)
    kind = pricing.get('freeAccessType')
    label = (record.get('pricing') or '').strip()
    plans = pricing.get('plans') or []
    if kind == 'limited_preview' or (pricing.get('freeAccess') is True and PREVIEW.search(blob)):
        percent = PERCENT.search(blob)
        if percent:
            return f'Free preview ({percent.group(1)}%)'
        return 'Free preview'
    if kind == 'trial' or label == 'Free trial' or (_has_trial(blob) and pricing.get('freeAccess') is not True):
        return 'Free trial'
    for plan in plans:
        if _is_free_plan(plan):
            name = (plan.get('name') or '').strip()
            if re.search(r'library', name, re.I):
                return 'Free library'
            if re.search(r'preview', name, re.I):
                return 'Free preview'
            return 'Free'
    if pricing.get('freeAccess') is True or label == 'Free':
        return 'Free'
    if re.search(r'\bfree plan\b', _without_negated_free_plan(blob), re.I):
        return 'Free plan'
    if label == 'Open source':
        return 'Open source'
    return ''


def price_lines(record):
    """Stacked pricing lines from verified catalog fields only."""
    pricing = _pricing(record)
    lines = []
    free = _free_line(record)
    if free:
        lines.append(free)
    paid = []
    chosen = {}
    order = []
    for plan in pricing.get('plans') or []:
        name = plan.get('name') or ''
        billing = plan.get('billing') or ''
        if re.search(r'credit|sold out|lifetime', name, re.I):
            continue
        if re.search(r'one-time', billing, re.I) and not YEARLY.search(billing):
            continue
        line = _paid_line(plan)
        if not line:
            continue
        stem = (_plan_label(name) or line).lower()
        yearlyish = bool(YEARLY.search(f'{name} {billing} {plan.get("price") or ""}') or '/yr' in line or 'billed yearly' in line)
        if stem not in chosen:
            chosen[stem] = (line, yearlyish)
            order.append(stem)
        elif yearlyish and not chosen[stem][1]:
            chosen[stem] = (line, True)
    paid = [chosen[stem][0] for stem in order][:2]
    lines.extend(paid)
    mcp = _caps(record).get('mcp') or {}
    if mcp.get('status') == 'documented':
        if mcp.get('freeAccess') is True:
            lines.append('MCP: free account' if ACCOUNT.search(_blob(record)) else 'MCP: free')
        elif mcp.get('freeAccess') is False:
            lines.append('MCP: paid plan')
    # Drop a cell that only repeats an unverified hedge.
    cleaned = []
    for line in lines:
        low = line.lower()
        if 'not established' in low or 'not stated' in low or low in {'unknown', 'not listed'}:
            continue
        cleaned.append(line)
    return cleaned


def best_for_lines(record):
    items = [str(item).strip().rstrip(';') for item in (record.get('bestFor') or []) if str(item).strip()]
    return items[:3]


def free_access_label(record):
    pricing = _pricing(record)
    blob = _blob(record)
    kind = pricing.get('freeAccessType')
    label = (record.get('pricing') or '').strip()
    if kind == 'limited_preview':
        return 'Limited'
    if kind == 'trial' or label == 'Free trial':
        return 'Trial'
    if pricing.get('freeAccess') is True:
        if PREVIEW.search(blob):
            return 'Limited'
        return 'Yes'
    if re.search(r'\bfree plan\b', _without_negated_free_plan(blob), re.I):
        return 'Yes'
    if _has_trial(blob) and label in {'', 'Paid', 'Free trial'}:
        return 'Trial'
    return ''


def capability_lines(record, key):
    fact = _caps(record).get(key) or {}
    if fact.get('status') != 'documented':
        return []
    lines = ['Documented']
    if fact.get('freeAccess') is True:
        lines.append('Free')
    elif fact.get('freeAccess') is False:
        lines.append('Paid plan')
    return lines


def client_names(record):
    names = []
    for platform in (record.get('workflow') or {}).get('platforms') or []:
        if platform.get('status') == 'documented' and platform.get('scope') == 'resource':
            name = (platform.get('platform') or '').strip()
            if name and name not in names:
                names.append(name)
    return names


def list_html(items, extra_class=''):
    if not items:
        return ''
    classes = 'cell-list' + (f' {extra_class}' if extra_class else '')
    body = ''.join(f'<li>{E(item)}</li>' for item in items)
    return f'<ul class="{classes}">{body}</ul>'


def list_md(items):
    return ' · '.join(items)


def price_html(record):
    return list_html(price_lines(record))


def price_md(record):
    return list_md(price_lines(record))


def best_for_html(record):
    return list_html(best_for_lines(record))


def best_for_md(record):
    return list_md(best_for_lines(record))


def capability_html(record, key):
    return list_html(capability_lines(record, key))


def capability_md(record, key):
    return list_md(capability_lines(record, key))


def clients_html(record):
    return list_html(client_names(record), 'cell-tags')


def clients_md(record):
    return list_md(client_names(record))


def save_label(record):
    text = ' '.join([
        record.get('description') or '',
        record.get('editorialNote') or '',
        *list(record.get('bestFor') or []),
    ]).lower()
    return 'Yes' if re.search(r'\bsav(?:e|ing)\b|\borganiz', text) else ''


FACT_STRIP = (
    ('Price', 'price'),
    ('Free access', 'free'),
    ('MCP', 'mcp'),
    ('Agent skill', 'skill'),
    ('Clients', 'clients'),
)


def fact_strip_html(record):
    """Five comparison-table facts for a resource page. Blank when unverified."""
    values = {
        'price': price_html(record),
        'free': E(free_access_label(record)),
        'mcp': capability_html(record, 'mcp'),
        'skill': capability_html(record, 'skills'),
        'clients': clients_html(record),
    }
    cells = []
    for label, key in FACT_STRIP:
        inner = values[key] or ''
        cells.append(
            f'<div class="r-cell"><span class="r-label">{E(label)}</span>'
            f'<span class="r-value">{inner}</span></div>'
        )
    return (
        '<section class="r-glance r-facts page-width" aria-label="At a glance">'
        + ''.join(cells)
        + '</section>'
    )


def fact_strip_md(record):
    rows = [
        ('Price', price_md(record)),
        ('Free access', free_access_label(record)),
        ('MCP', capability_md(record, 'mcp')),
        ('Agent skill', capability_md(record, 'skills')),
        ('Clients', clients_md(record)),
    ]
    lines = ['## Facts', '']
    for label, value in rows:
        if value:
            lines.append(f'- {label}: {value}')
    lines.append('')
    return '\n'.join(lines)
