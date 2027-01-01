"""Fail if a built guide still shows f-string doubled braces."""
from pathlib import Path
import os
import unittest

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(os.environ.get('BUILD_DIR', str(ROOT / 'dist')))
GUIDES = OUT / 'guides'


def guide_files():
    files = []
    if GUIDES.is_dir():
        files.extend(sorted(GUIDES.glob('*/index.html')))
        files.extend(sorted(GUIDES.glob('*.md')))
        files.extend(sorted(GUIDES.glob('*.json')))
    return files


class GuideBraceTests(unittest.TestCase):
    def test_built_guides_do_not_contain_quad_braces(self):
        files = guide_files()
        self.assertTrue(files, 'no built guides found')
        hits = []
        for path in files:
            text = path.read_text(encoding='utf-8', errors='replace')
            if '{{{{' in text:
                hits.append(str(path.relative_to(OUT)))
        self.assertEqual(hits, [], 'quad braces in built guides: ' + ', '.join(hits))

    def test_onboarding_playbook_keeps_revenuecat_variables(self):
        expected = (
            '{{ custom.first_name }}',
            '{{ product.price }}',
            '{{ product.relative_discount }}',
        )
        paths = (
            GUIDES / 'ai-app-onboarding-paywall-workflow' / 'index.html',
            GUIDES / 'ai-app-onboarding-paywall-workflow.md',
            GUIDES / 'ai-app-onboarding-paywall-workflow.json',
        )
        for path in paths:
            text = path.read_text(encoding='utf-8')
            for token in expected:
                self.assertIn(token, text, f'{path.name} is missing {token}')
            self.assertNotIn('{{{{', text, path.name)


if __name__ == '__main__':
    unittest.main()
