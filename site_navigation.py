"""The site bar's links and a page's breadcrumb, for the pages of this repository.

Pages here are named by their site paths (news/papers/x/index.html). The links come from the site's frame (frame.py),
with News marked; the breadcrumb leads from the map: Map › News › the lists above the page › the page.
"""
from html import escape
import posixpath

from frame import SECTION, shell

SECTIONS = [tuple(s) for s in shell()['sections']]
# Lists a page can sit under, named in the breadcrumb on the way down to it.
LISTS = {'news/articles/index.html': 'Articles', 'news/papers/index.html': 'Papers', 'news/ai-claims/index.html': 'AI claims'}


def site_navigation(source, cls='site-nav', extra=''):
    """The bar's links for the page at site path `source`, with News marked, and any extra links after them."""
    root = '../' * source.count('/')
    nav = shell()['nav'].replace('{root}', root).replace(f'data-section="{SECTION}"', f'data-section="{SECTION}" aria-current="location"')
    nav = nav.replace('class="primary-nav editorial-nav"', f'class="primary-nav {escape(cls, quote=True)}"')
    return nav.replace('</nav>', extra + '</nav>') if extra else nav


def site_crumbs(source, title, middle=()):
    """Map › News › the lists the page sits under › any further steps given as (site path, label) › the page."""
    rel = lambda target: posixpath.relpath(target, posixpath.dirname(source) or '.')
    items = [(rel('map/index.html'), 'Map')] + ([] if source == 'news/index.html' else [(rel('news/index.html'), 'News')])
    parts = source.split('/')
    for i in range(2, len(parts)):
        index = '/'.join(parts[:i]) + '/index.html'
        if index in LISTS and index != source:
            items.append((rel(index), LISTS[index]))
    items += [(rel(path), label) for path, label in middle]
    links = ''.join(f'<li><a href="{escape(h, quote=True)}">{escape(label)}</a></li>' for h, label in items)
    return f'<nav class="breadcrumbs site-crumbs" aria-label="Breadcrumb"><ol>{links}<li><span aria-current="page">{escape(title)}</span></li></ol></nav>'
