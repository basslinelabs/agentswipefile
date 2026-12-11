"""Copy-check exceptions and the human-page prose filter."""
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import check_copy  # noqa: E402
import display  # noqa: E402


class SentenceSplitTests(unittest.TestCase):
    def test_domain_dot_is_not_a_sentence_break(self):
        text = 'Look up Deck.gallery, the pattern I can adapt, and a first version of the deliverable.'
        found = check_copy.sentences_of(text)
        self.assertEqual(len(found), 1)
        self.assertIn('Deck.gallery', next(iter(found)))

    def test_a_resource_fact_reprinted_on_cards_is_not_boilerplate(self):
        fact = 'Turn saved ad references and brand context into reusable creative briefs.'
        resources = [
            {'slug': 'alpha', 'description': fact, 'bestFor': []},
            {'slug': 'beta', 'description': 'Another library with its own line of work.', 'bestFor': []},
        ]
        page = f'<html><body><p>{fact}</p></body></html>'
        with tempfile.TemporaryDirectory() as tmp:
            dist = Path(tmp)
            for name in ('one', 'two', 'three', 'four'):
                path = dist / 'guides' / name / 'index.html'
                path.parent.mkdir(parents=True)
                path.write_text(page, encoding='utf-8')
            counts = check_copy.scan(dist, resources, {})
        self.assertEqual(counts['repeated_sentences'], 0)

    def test_a_fill_in_blank_is_not_boilerplate(self):
        sentence = 'I am making [asset and goal] for [brand, audience, and product].'
        page = f'<html><body><p>{sentence}</p></body></html>'
        with tempfile.TemporaryDirectory() as tmp:
            dist = Path(tmp)
            for name in ('one', 'two', 'three', 'four'):
                path = dist / 'guides' / name / 'index.html'
                path.parent.mkdir(parents=True)
                path.write_text(page, encoding='utf-8')
            counts = check_copy.scan(dist, [], {})
        self.assertEqual(counts['repeated_sentences'], 0)

    def test_the_shared_starter_instruction_is_not_counted(self):
        sentence = "Use only facts from the source pages. Don't invent features, integrations, prices or results."
        page = f'<html><body><p>{sentence}</p></body></html>'
        with tempfile.TemporaryDirectory() as tmp:
            dist = Path(tmp)
            for name in ('one', 'two', 'three', 'four'):
                path = dist / 'guides' / name / 'index.html'
                path.parent.mkdir(parents=True)
                path.write_text(page, encoding='utf-8')
            counts = check_copy.scan(dist, [], {})
        self.assertEqual(counts['repeated_sentences'], 0)

    def test_a_sentence_on_four_pages_still_counts(self):
        shared = 'Confirm billing, regional pricing, taxes, and current allowances.'
        with tempfile.TemporaryDirectory() as tmp:
            dist = Path(tmp)
            for name in ('one', 'two', 'three', 'four'):
                path = dist / 'guides' / name / 'index.html'
                path.parent.mkdir(parents=True)
                path.write_text(f'<html><body><p>{shared}</p></body></html>', encoding='utf-8')
            counts = check_copy.scan(dist, [], {})
        self.assertEqual(counts['repeated_sentences'], 1)


class HumanProseTests(unittest.TestCase):
    def test_shared_boilerplate_and_stale_counts_drop(self):
        text = (
            'Use Bassline as a reference for briefs. '
            'A signed-out list returns 24 results. '
            'The API allows 3 requests per minute. '
            'Do not invent features, integrations, prices, or results.'
        )
        plain = display.human_plain(text)
        self.assertIn('Use Bassline as a reference for briefs.', plain)
        self.assertIn('A signed-out list returns 24 results.', plain)
        self.assertNotIn('per minute', plain)
        self.assertNotIn('Do not invent', plain)

    def test_a_kept_date_is_inside_time(self):
        html = display.human_html('The README and the website disagreed on the skill count on 2026-10-23.')
        self.assertIn('<time datetime="2026-10-23">2026-10-23</time>', html)
        self.assertNotIn('>2026-10-23<', html.replace('<time datetime="2026-10-23">2026-10-23</time>', ''))


if __name__ == '__main__':
    unittest.main()
