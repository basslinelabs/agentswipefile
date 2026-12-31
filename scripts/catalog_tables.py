"""Shared catalog tables for generated alternatives and examples pages.

Cells come from table_cells so Pricing, Free access, MCP, and Best for stay
uniform. Unknown facts stay blank. Filter notes are used only when the
catalog record already names that search or browse path.
"""
from __future__ import annotations

import html
import json

import table_cells

E = lambda x: html.escape(str(x), quote=True)

ALT_COLUMNS = (
    ('name', 'Library'),
    ('price', 'Pricing'),
    ('free', 'Free access'),
    ('mcpapi', 'MCP/API'),
    ('job', 'Best for'),
)
EX_COLUMNS = (
    ('name', 'Library'),
    ('filter', 'Filter or search'),
    ('price', 'Pricing'),
    ('free', 'Free access'),
)


def record_blob(record):
    workflow = record.get('workflow') or {}
    return ' '.join([
        record.get('description') or '',
        record.get('editorialNote') or '',
        record.get('kind') or '',
        ' '.join(record.get('bestFor') or []),
        json.dumps(workflow, ensure_ascii=False),
    ]).lower()


def name_cell(record):
    icon = ''
    if record.get('icon'):
        icon = f'<img class="vendor-icon" src="{E(record["icon"])}" width="27" height="27" alt="">'
    slug = record['slug']
    return f'<span class="name-cell">{icon}<a href="/resources/{slug}/">{E(record["name"])}</a></span>'


def mcp_api_lines(record):
    lines = []
    mcp = table_cells.capability_lines(record, 'mcp')
    api = table_cells.capability_lines(record, 'api')
    if mcp:
        lines.append('MCP: ' + ' · '.join(mcp))
    if api:
        lines.append('API: ' + ' · '.join(api))
    return lines


def cell_html(record, column, filters=None):
    if column == 'name':
        return name_cell(record)
    if column == 'price':
        return table_cells.price_html(record)
    if column == 'free':
        return E(table_cells.free_access_label(record))
    if column == 'mcpapi':
        return table_cells.list_html(mcp_api_lines(record))
    if column == 'job':
        return table_cells.best_for_html(record)
    if column == 'filter':
        note = (filters or {}).get(record['slug'], '')
        return E(note)
    raise SystemExit(column)


def cell_md(record, column, filters=None):
    if column == 'name':
        return record['name']
    if column == 'price':
        return table_cells.price_md(record)
    if column == 'free':
        return table_cells.free_access_label(record)
    if column == 'mcpapi':
        return table_cells.list_md(mcp_api_lines(record))
    if column == 'job':
        return table_cells.best_for_md(record)
    if column == 'filter':
        return (filters or {}).get(record['slug'], '')
    raise SystemExit(column)


def table_html(records, columns, filters=None):
    head = ''.join(f'<th scope="col">{E(label)}</th>' for _key, label in columns)
    rows = []
    for record in records:
        cells = ''.join(
            f'<td>{cell_html(record, key, filters)}</td>' for key, _label in columns
        )
        rows.append(f'<tr id="row-{E(record["slug"])}">{cells}</tr>')
    return (
        '<div class="compare-wrap"><table class="compare-table">'
        f'<thead><tr>{head}</tr></thead><tbody>{"".join(rows)}</tbody></table></div>'
    )


def table_md(records, columns, filters=None):
    header = '| ' + ' | '.join(label for _key, label in columns) + ' |'
    rule = '| ' + ' | '.join('---' for _column in columns) + ' |'
    rows = []
    for record in records:
        values = [cell_md(record, key, filters).replace('|', '/') for key, _label in columns]
        rows.append('| ' + ' | '.join(values) + ' |')
    return '\n'.join([header, rule, *rows])


def require_slugs(catalog, slugs, path):
    missing = [slug for slug in slugs if slug not in catalog]
    if missing:
        raise SystemExit(f'{path} references unknown catalog slugs: {", ".join(missing)}')


def require_filter(catalog, slug, note, path):
    if not note:
        return
    blob = record_blob(catalog[slug])
    tokens = [token for token in note.lower().replace('/', ' ').replace(',', ' ').split() if len(token) > 3]
    if tokens and not any(token in blob for token in tokens):
        raise SystemExit(f'{path} filter note for {slug} is not in the catalog record: {note}')
