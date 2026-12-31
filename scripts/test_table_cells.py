"""Unit tests for standardized comparison-table cell formatters."""
from pathlib import Path
import json
import os
import unittest

import table_cells

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(os.environ.get('BUILD_DIR', str(ROOT / 'dist')))
RES = {record['slug']: record for record in json.loads((ROOT / 'data/resources.json').read_text())}


class TableCellTests(unittest.TestCase):
    def test_pricing_lines_use_verified_compact_notation(self):
        self.assertEqual(
            table_cells.price_lines(RES['inspicado']),
            ['Free library', 'MCP: free account'],
        )
        self.assertEqual(
            table_cells.price_lines(RES['mobbin']),
            ['Free plan', 'Pro: $10/mo (billed yearly)'],
        )
        self.assertEqual(
            table_cells.price_lines(RES['refero'])[:2],
            ['Free preview (3%)', 'Pro: $10/mo ($120/yr)'],
        )
        self.assertIn('MCP: paid plan', table_cells.price_lines(RES['refero']))
        self.assertEqual(
            table_cells.price_lines(RES['ui-sources']),
            ['Pro: $24.92/mo ($299/yr)'],
        )
        self.assertEqual(table_cells.price_lines(RES['nicelydone']), [])
        self.assertEqual(table_cells.price_lines(RES['detail']), [])
        html = table_cells.price_html(RES['mobbin'])
        self.assertIn('class="cell-list"', html)
        self.assertNotIn('More', html)
        self.assertNotIn('The public library', html)

    def test_best_for_splits_into_stacked_items(self):
        lines = table_cells.best_for_lines(RES['inspicado'])
        self.assertEqual(len(lines), 3)
        self.assertTrue(all(';' not in line for line in lines))
        html = table_cells.best_for_html(RES['inspicado'])
        self.assertEqual(html.count('<li>'), 3)
        self.assertNotIn(';', html)
        self.assertEqual(
            table_cells.best_for_md(RES['inspicado']),
            ' · '.join(lines),
        )

    def test_mcp_and_skill_use_stacked_labels(self):
        self.assertEqual(table_cells.capability_lines(RES['inspicado'], 'mcp'), ['Documented', 'Free'])
        self.assertEqual(table_cells.capability_lines(RES['refero'], 'mcp'), ['Documented', 'Paid plan'])
        self.assertEqual(table_cells.capability_lines(RES['mobbin'], 'mcp'), ['Documented'])
        self.assertEqual(table_cells.capability_lines(RES['page-flows'], 'mcp'), [])
        html = table_cells.capability_html(RES['refero'], 'mcp')
        self.assertIn('Documented', html)
        self.assertIn('Paid plan', html)
        self.assertNotIn('Not on free plan', html)
        self.assertNotIn('Documented.', html)

    def test_free_access_uses_closed_labels(self):
        self.assertEqual(table_cells.free_access_label(RES['inspicado']), 'Yes')
        self.assertEqual(table_cells.free_access_label(RES['refero']), 'Limited')
        self.assertEqual(table_cells.free_access_label(RES['foreplay']), 'Trial')
        self.assertEqual(
            table_cells.price_lines(RES['adspy'])[:3],
            ['Free trial', 'Starter: $19/mo', 'Pro: $39/mo'],
        )
        self.assertEqual(table_cells.free_access_label(RES['adspy']), 'Trial')
        self.assertNotIn('Free plan', table_cells.price_lines(RES['adspy']))
        self.assertNotIn('Free preview', table_cells.price_lines(RES['adspy']))
        self.assertEqual(table_cells.free_access_label(RES['mobbin']), 'Yes')
        self.assertEqual(table_cells.free_access_label(RES['page-flows']), '')

    def test_monthly_price_keeps_its_own_billing_cycle(self):
        email = table_cells.price_lines(RES['email-love'])
        self.assertIn(
            'Figma plugin Starter: $19/user/mo, or $15.20/user/mo billed yearly',
            email,
        )
        self.assertNotIn('Figma plugin Starter: $19/user/mo (billed yearly)', email)
        minea = table_cells.price_lines(RES['minea'])
        self.assertEqual(minea, ['Starter: $49/mo, or $39/mo billed quarterly'])
        self.assertNotIn('Starter: $49/mo (quarterly)', minea)
        # Quarterly-only equivalent stays labeled quarterly.
        self.assertEqual(table_cells.price_lines(RES['page-flows']), ['$13/user/mo (quarterly)'])
        # Yearly-equivalent monthly rates still say billed yearly.
        self.assertEqual(
            table_cells.price_lines(RES['mobbin']),
            ['Free plan', 'Pro: $10/mo (billed yearly)'],
        )

    def test_markdown_twins_keep_compact_cells_without_html(self):
        pages = [
            OUT / 'guides/mobbin-alternatives.md',
            OUT / 'guides/choose-ad-inspiration.md',
            OUT / 'guides/ad-swipe-file.md',
        ]
        for path in pages:
            if not path.is_file():
                self.skipTest('build the site before checking twins')
            text = path.read_text()
            self.assertNotIn('<ul', text, path)
            self.assertNotIn('cell-list', text, path)
            self.assertNotIn('Documented. Not on free plan', text, path)
            self.assertNotIn('More</summary>', text, path)

    def test_built_tables_use_shared_cell_lists(self):
        from bs4 import BeautifulSoup
        pages = [
            OUT / 'guides/mobbin-alternatives/index.html',
            OUT / 'guides/choose-ad-inspiration/index.html',
            OUT / 'compare/remotion-vs-hyperframes/index.html',
        ]
        for path in pages:
            if not path.is_file():
                self.skipTest('build the site before checking tables')
            soup = BeautifulSoup(path.read_text(), 'html.parser')
            table = soup.select_one('table.compare-table')
            self.assertIsNotNone(table, path)
            self.assertIsNotNone(table.select_one('thead th[scope="col"]'), path)
            self.assertIsNotNone(table.select_one('tbody'), path)
            self.assertTrue(table.select('.cell-list'), path)
            text = table.get_text(' ', strip=True)
            self.assertNotIn('More', text, path)
            self.assertNotIn('Not on free plan', text, path)
            self.assertNotIn('Not listed', text, path)
            self.assertIsNone(table.select_one('.cell-more'), path)


if __name__ == '__main__':
    unittest.main()
