"""The checks of TeX, the manifest, and the old addresses of the research papers."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'scripts')]
import build  # noqa: E402
import frame  # noqa: E402
from tex import bare, plain, tex_traps  # noqa: E402


class TexTrapTests(unittest.TestCase):
    def test_swallowed_escapes_and_unloaded_macros_are_found(self):
        self.assertTrue(tex_traps({'math': ['\\(\theta\\)']}))  # a tab where \t of \theta was
        self.assertTrue(tex_traps('\\(\\boldsymbol{v}\\)'))
        self.assertTrue(tex_traps(['\\(\\lambdabar\\)']))

    def test_ordinary_tex_and_paragraph_breaks_pass(self):
        self.assertEqual(tex_traps({'a': '\\(\\theta\\times\\mathbf v\\)', 'b': ['line\nnext']}), [])


class PlainAndBareTests(unittest.TestCase):
    def test_a_formula_has_a_text_form(self):
        self.assertEqual(plain('visibility \\(1/\\sqrt{2}\\), \\(\\ket{T}^{\\otimes n}\\)'), 'visibility 1/√2, |T⟩^(⊗n)')
        self.assertEqual(plain('\\(n^{2.25}\\) and \\(\\mathsf{VP}\\ne\\mathsf{VNP}\\)'), 'n^(2.25) and VP≠VNP')

    def test_maths_outside_tex_is_found_and_ordinary_text_passes(self):
        for text in ('exactly 9/4', 'at most n² steps', 'when p ∈ {3, 7}', 'for L ≥ 36', 'of distance d uses'):
            self.assertTrue(bare({'a': text}), text)
        self.assertEqual(bare({'a': 'Theorem 4(c), 24/7, a 5 m fibre, \\(n=4\\), 2026-12-31', 'url': 'x^2'}, ('url',)), [])


class MovedPapers(unittest.TestCase):
    def test_every_old_paper_address_forwards_to_a_page_research_serves(self):
        pages, served = build.render(), {p['path'] for p in frame.papers().values()}
        moved = json.loads((ROOT / 'content/moved-papers.json').read_text())['papers']
        self.assertGreater(len(moved), 400)
        for pid in moved:
            page = pages[f'news/papers/{pid}/index.html']
            self.assertIn(f'url=../../../research/papers/{pid}/index.html"', page)
            self.assertIn(f'research/papers/{pid}/index.html', served)
        self.assertIn('url=../../research/papers/index.html"', pages['news/papers/index.html'])
        self.assertIn('location.search+location.hash', pages['news/papers/index.html'])  # a filtered list stays filtered

    def test_the_papers_feed_keeps_its_old_address(self):
        self.assertIn('/research/papers/', build.render()['news/feed.xml'])


class Manifest(unittest.TestCase):
    def test_manifest_lists_built_pages_with_known_places(self):
        manifest = json.loads((ROOT / 'qrc.json').read_text())
        self.assertEqual((manifest['contract'], manifest['mount'], manifest['front']), (1, 'news', 'index.html'))
        known = {**{f['id']: f for f in frame.shell()['fields']}, **frame.places()}
        for page in manifest['pages']:
            self.assertTrue((ROOT / page['href']).is_file(), page['href'])
            for pid in page.get('places', []):
                self.assertIn(pid, known, page['href'])
            self.assertNotEqual(page['kind'], 'paper')  # the research repository publishes them
        for name in manifest['files']:
            self.assertTrue((ROOT / name).is_file(), name)


if __name__ == '__main__':
    unittest.main()
