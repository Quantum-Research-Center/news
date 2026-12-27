"""Publishing boundaries, stable paper URLs, and the two independent news feeds."""
import copy
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'scripts')]
import build
import news_articles
import news_editor
import paper_news


class NewsPublishingTests(unittest.TestCase):
    def setUp(self):
        self.book = {'url': 'https://quantumresearch.center', 'email': 'mail.qrc@gmail.com'}
        self.articles = news_articles.load_articles(ROOT)
        self.config = json.loads((ROOT / 'content/news.json').read_text())
        self.papers = paper_news.load_papers(ROOT)['papers']

    def render(self):
        return build.render(self.book)

    def test_paper_urls_and_feed_remain_stable(self):
        output = self.render()
        build.check_output(output)
        feed = ET.fromstring(output['news/feed.xml'])
        for paper in self.papers:
            path = paper_news.paper_path(paper)
            if paper['status'] == 'approved':
                self.assertIn(path, output)
                self.assertTrue(path.startswith('news/papers/'))
                self.assertIn('<a href="../index.html" aria-current="true">Research Papers</a>', output[path])
            else:
                self.assertNotIn(path, output)
        for link in feed.findall('channel/item/link'):
            self.assertIn('/news/papers/', link.text)
        self.assertTrue(feed.findtext('channel/link').endswith('/news/papers/'))
        self.assertIn('<h1>Research Papers</h1>', output['news/papers/index.html'])
        self.assertIn('href="articles/index.html"', output['news/index.html'])  # the front page links the article list

    def test_news_front_is_newest_first_and_lists_stay_reachable(self):
        output = self.render()
        front = output['news/index.html']  # articles and papers together, newest first, month by month
        self.assertNotIn('http-equiv="refresh"', front)
        for link in ('articles/index.html', 'papers/index.html', 'ai-claims/index.html'):
            self.assertIn(f'href="{link}"', front)
        published = sorted((a for a in self.articles if a['status'] == 'published'), key=lambda a: a['published'], reverse=True)
        self.assertIn(f'{published[0]["slug"]}/index.html', front)
        months = [m for m in __import__('re').findall(r'id="month-(\d{4}-\d{2})"', front)]
        self.assertEqual(months, sorted(months, reverse=True))
        self.assertIn('url=index.html', output['news/list.html'])  # the old list address forwards to the front page

    def test_every_page_has_the_one_design(self):
        for name, page in self.render().items():
            if not name.endswith('.html') or 'http-equiv="refresh"' in page:
                continue
            with self.subTest(page=name):
                self.assertIn('<body class="editorial">', page)
                self.assertIn('news/front.css', page)
                self.assertNotIn('breadcrumb', page.lower())
                if name not in build.UNLISTED:  # the editors' review page keeps its form
                    self.assertEqual(page.count('<nav class="stream-nav"'), 1)
                    for old in ('news-layout', 'paper-card', 'story-card', 'problem-claims-grid', 'ai-claims-list'):
                        self.assertNotIn(old, page)

    def test_draft_never_leaks_into_public_outputs(self):
        draft = copy.deepcopy(self.articles[0])
        draft.update(slug='private-draft', title='UNPUBLISHED SENTINEL', status='draft')
        with patch.object(news_articles, 'load_articles', return_value=self.articles + [draft]):
            output = self.render()
        self.assertNotIn('news/articles/private-draft/index.html', output)
        self.assertNotIn('UNPUBLISHED SENTINEL', '\n'.join(output.values()))
        feed = ET.fromstring(output['news/articles/feed.xml'])
        # The article feed carries the 30 newest published articles (NEWS.md).
        self.assertEqual(len(feed.findall('channel/item')), min(30, len(self.articles)))

    def test_rejects_invalid_publishing_metadata(self):
        for changes in ({'slug': '../escape'}, {'status': 'live'}, {'updated': '2020-01-01'},
                        {'related_articles': ['missing']}, {'related_papers': ['9999.00000']},
                        {'sources': [{'title': 'Unsafe URL', 'url': 'javascript:alert(1)'}]}):
            with self.subTest(changes=changes):
                articles = copy.deepcopy(self.articles)
                articles[0].update(changes)
                with self.assertRaises(ValueError):
                    news_articles.validate(articles, self.config, self.papers)
        with self.assertRaises(ValueError):
            news_articles.validate(self.articles, {'featured': 'missing'}, self.papers)

    def test_article_figures_are_inlined_and_sanitized(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            folder = root / 'content/news-articles/figures/demo'
            folder.mkdir(parents=True)
            figure = {'file': 'plot.svg', 'caption': 'A caption', 'alt': 'A description'}
            (folder / 'plot.svg').write_text('<?xml version="1.0"?>\n<svg viewBox="0 0 10 10"><line class="fig-axis"/></svg>')
            html = news_articles.figure_html(root, 'demo', figure)
            self.assertIn('<svg role="img" aria-label="A description" viewBox', html)
            self.assertIn('<figcaption>A caption</figcaption>', html)
            for unsafe in ('<svg><script>x</script></svg>', '<svg onload="x"></svg>', '<svg><g id="a"/></svg>'):
                (folder / 'plot.svg').write_text(unsafe)
                with self.assertRaises(ValueError):
                    news_articles.figure_html(root, 'demo', figure)
        broken = copy.deepcopy(self.articles)
        broken[0]['sections'][0]['figure'] = {'file': 'plot.svg', 'caption': '', 'alt': 'x'}
        with self.assertRaises(ValueError):
            news_articles.validate(broken, self.config, self.papers)

    def test_article_page_layout(self):
        articles = copy.deepcopy(self.articles)
        story = articles[0]
        story['key_points'] = ['KEYPOINT SENTINEL']
        story['sections'] = [{'heading': f'Part {i}', 'paragraphs': [f'Body text {i} ends here.'], 'source_refs': [1]} for i in range(5)]
        story['sections'][1]['paragraphs'] = ['A bound of \\(O(n \\log n)\\)']
        with patch.object(news_articles, 'load_articles', return_value=articles):
            output = self.render()
        page = output[news_articles.article_path(story)]
        self.assertIn('<li>KEYPOINT SENTINEL</li>', page)
        self.assertIn('<details class="article-toc"><summary>In this article</summary>', page)
        self.assertIn('href="#section-5"', page)
        self.assertIn('<span class="cite-tail">here.<sup class="cite">', page)
        # A citation must never split inline TeX.
        self.assertIn('\\(O(n \\log n)\\)<sup class="cite">', page)
        self.assertNotIn('Sources: <a', page)
        build.check_output(output)
        for points in ('one', [''], ['x'] * 6):
            broken = copy.deepcopy(self.articles)
            broken[0]['key_points'] = points
            with self.subTest(points=points), self.assertRaises(ValueError):
                news_articles.validate(broken, self.config, self.papers)

    def test_banners_render_and_validate(self):
        output = self.render()
        for article in self.articles:
            if article.get('status') == 'published' and article.get('banner'):
                page = output[news_articles.article_path(article)]
                self.assertIn('<figure class="article-figure article-banner"><svg role="img" aria-label="', page)
        self.assertIn('card-banner', output['news/articles/index.html'])
        front = output['news/index.html']
        self.assertEqual(front.count('<section class="feature"'), 1)
        for item in front.split('<li class="news-item"')[1:]:  # every article in the stream has its banner; papers have none
            path = item.split('<h3><a href="', 1)[1].split('"', 1)[0]
            article = next((a for a in self.articles if path == f'articles/{a["slug"]}/index.html'), {})
            self.assertEqual('card-banner' in item, bool(article.get('banner')), path)
        for banner in ('x', {'file': 'banner.png', 'alt': 'a'}, {'file': 'banner.svg', 'alt': ' '}):
            broken = copy.deepcopy(self.articles)
            broken[0]['banner'] = banner
            with self.subTest(banner=banner), self.assertRaises(ValueError):
                news_articles.validate(broken, self.config, self.papers)

    def test_structured_section_parts(self):
        articles = copy.deepcopy(self.articles)
        story = articles[0]
        story['sections'][0].update(kicker='Question 1', stats=[{'value': '37%', 'label': 'STAT SENTINEL'}],
                                    table={'columns': ['A', 'B'], 'rows': [['TABLE SENTINEL', 'x']], 'caption': 'Cap'},
                                    asks=['ASK SENTINEL'])
        with patch.object(news_articles, 'load_articles', return_value=articles):
            output = self.render()
        page = output[news_articles.article_path(story)]
        for marker in ('<p class="section-kicker">Question 1</p>', '<dd>37%</dd>', '<th scope="row">TABLE SENTINEL</th>',
                       '<caption>Cap</caption>', '<li>ASK SENTINEL</li>'):
            self.assertIn(marker, page)
        build.check_output(output)
        for bad in ({'kicker': ''}, {'asks': []}, {'stats': [{'value': '1'}]},
                    {'table': {'columns': ['A', 'B'], 'rows': [['only one']]}}):
            broken = copy.deepcopy(self.articles)
            broken[0]['sections'][0].update(bad)
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                news_articles.validate(broken, self.config, self.papers)

    def test_short_articles_omit_reading_time(self):
        short = {'published': '2026-10-26', 'sections': [{'paragraphs': ['word ' * 150]}]}
        self.assertNotIn('min read', news_articles.metadata(short))
        short['sections'][0]['paragraphs'] = ['word ' * 450]
        self.assertIn('3 min read', news_articles.metadata(short))

    def test_cross_stream_links_are_reciprocal(self):
        articles = copy.deepcopy(self.articles)
        paper = next(p for p in self.papers if p['status'] == 'approved')
        articles[0]['related_papers'] = [paper['id']]
        with patch.object(news_articles, 'load_articles', return_value=articles):
            output = self.render()
        self.assertIn('Read the research analysis', output[news_articles.article_path(articles[0])])
        self.assertIn('Read the accessible explanation', output[paper_news.paper_path(paper)])
        build.check_output(output)

    def test_empty_article_collection_has_useful_navigation(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'content').mkdir()
            (root / 'content/news.json').write_text('{"featured": null}')
            paper_news.save_papers(root, {'papers': []})
            output = {}
            news_articles.render_editorial(root, output, self.book, build.social_meta, build.json_ld)
            self.assertIn('No news yet', output['news/index.html'])
            self.assertNotIn('index.html', output)  # the site's landing page is the quantum map, not built here
            self.assertEqual(ET.fromstring(output['news/articles/feed.xml']).findall('channel/item'), [])

    def test_withdrawal_cleanup_preserves_unmanaged_pages(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name, generated in [('articles/withdrawn/index.html', True),
                                    ('2610.12345/index.html', True),
                                    ('papers/2610.54321/index.html', True),
                                    ('articles/manual/index.html', False),
                                    ('papers/index.html', True)]:
                target = root / name
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(build.GENERATED_NOTE if generated else 'Hand-authored page')
            with patch.object(build, 'ROOT', root):
                stale = {p.relative_to(root).as_posix() for p in build.orphaned_news_pages({'news/papers/index.html': ''})}
            self.assertEqual(stale, {'articles/withdrawn/index.html', '2610.12345/index.html', 'papers/2610.54321/index.html'})

    def test_paper_store_round_trips_and_drops_removed_papers(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            data = {'reviewed_on': '2026-10-30', 'papers': copy.deepcopy(self.papers[:2])}
            paper_news.save_papers(root, data)
            self.assertEqual(paper_news.load_papers(root)['reviewed_on'], '2026-10-30')
            self.assertEqual({p['id'] for p in paper_news.load_papers(root)['papers']}, {p['id'] for p in data['papers']})
            data['papers'].pop()
            paper_news.save_papers(root, data)
            self.assertEqual(len(paper_news.load_papers(root)['papers']), 1)
            self.assertEqual(len(list((root / 'content/papers').glob('*.json'))), 2)

    def test_local_paper_approval_rebuilds_the_news(self):
        # Exercise the approval on an isolated copy; never approve real candidates.
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'content').mkdir()
            paper_news.save_papers(root, {'papers': self.papers})
            paper = next(p for p in self.papers if p['status'] == 'approved')
            output = {'news/index.html': 'fresh front', 'news/papers/index.html': 'fresh papers'}
            with patch.object(news_editor, 'ROOT', root), patch.object(build, 'render', return_value=output), \
                 patch.object(build, 'check_output'), patch.object(build, 'write') as write:
                news_editor.approve([paper['id']])
            write.assert_called_once_with(output)

if __name__ == '__main__':
    unittest.main()
