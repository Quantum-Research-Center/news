"""The one design of the news pages: the tabs, the heading, the month sections and the items every list is made of."""
import html
import json
import os
from datetime import date
from functools import lru_cache
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # frame.py sits at the repository's root
import frame  # noqa: E402

TABS = [('all', 'news/index.html', 'All news'), ('articles', 'news/articles/index.html', 'Quantum News'),
        ('papers', 'news/papers/index.html', 'Research Papers'), ('ai-claims', 'news/ai-claims/index.html', 'AI Claims')]


def esc(value):
    return html.escape(str(value), quote=True)


def relative(target, source):
    return os.path.relpath(target, Path(source).parent).replace(os.sep, '/')


def long_date(value):
    d = date.fromisoformat(value)
    return f'{d.day} {d:%B %Y}'


def month_label(month):
    return f'{date.fromisoformat(month[:7] + "-01"):%B %Y}'


def stream_nav(source, active=''):
    """The tabs every news page carries. `active` is the page's tab: the page itself, or the list the page belongs to."""
    def current(key, path):
        return '' if key != active else ' aria-current="page"' if path == source else ' aria-current="true"'
    return ('<nav class="stream-nav" aria-label="News streams">'
            + ''.join(f'<a href="{relative(path, source)}"{current(key, path)}>{label}</a>' for key, path, label in TABS) + '</nav>')


def list_header(source, active, title, text):
    """The heading and tabs a list page opens with."""
    return (f'<header class="editorial-intro compact"><p class="eyebrow">News</p><h1>{esc(title)}</h1><p>{esc(text)}</p></header>'
            + stream_nav(source, active))


def item(label, title, href, text, day=None, banner='', extra='', attributes=''):
    """One entry of a list: its banner if it has one, its kind and day, its title, a summary, and anything more in `extra`."""
    when = f'<span> · </span><time datetime="{day}">{long_date(day)}</time>' if day else ''
    return (f'<li class="news-item"{attributes}>{banner}<p class="story-label">{esc(label)}{when}</p>'
            f'<h3><a href="{esc(href)}">{esc(title)}</a></h3><p class="story-summary">{esc(text)}</p>{extra}</li>')


def stream(items):
    return '<ol class="news-stream">' + ''.join(items) + '</ol>'


def by_month(dated):
    """[(day, item)], newest first, as one section per month."""
    months = {}
    for day, entry in dated:
        months.setdefault(day[:7], []).append(entry)
    return ''.join(f'<section class="news-month" id="month-{month}"><h2 class="news-list-heading">{month_label(month)}</h2>{stream(entries)}</section>'
                   for month, entries in months.items())


@lru_cache(maxsize=None)
def _walk(root):
    path = root / 'places.json'
    return json.loads(path.read_text()) if path.is_file() else {}


@lru_cache(maxsize=None)
def _places():
    try:
        return frame.places()
    except OSError:
        return {}


def concerns(root, key, source):
    """The places of the quantum map the page at site path `key` concerns, linked from `source`."""
    fields = {f['id']: f for f in frame.shell()['fields']}
    places = _places()
    links = ''
    for pid in _walk(root).get(key.removeprefix('news/'), []):
        place = places.get(pid) or fields.get(pid)
        if not place:
            continue
        field = fields.get(pid if pid in fields else place.get('field'))
        colour = f'var({field["colour"]})' if field else 'var(--muted)'
        links += (f'<a href="{relative("map/places/" + pid + ".html", source)}"><span class="dot" style="background:{colour}"></span>'
                  f'{esc(place["name"])}</a>')
    return f'<p class="project-places"><span class="project-places-head">Concerns</span> {links}</p>' if links else ''


def document(source, title, description, canonical, head, body):
    """A whole page inside the site's frame. `head` is the page's own metadata; MathJax is loaded only where there is TeX."""
    up = '../' * source.count('/')
    f = frame.shell()
    fill = lambda text: text.replace('{root}', up)
    mathjax = fill(f['mathjax']) if '\\(' in body or '\\[' in body else ''
    bar = fill(f['bar']).replace('data-section="news"', 'data-section="news" aria-current="location"')
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{esc(title)} | Quantum Research Center</title><meta name="description" content="{esc(description)}"><link rel="canonical" href="{esc(canonical)}">{head}{fill(f['head'])}{mathjax}<link rel="stylesheet" href="{up}news/front.css">{fill(f['refinements'])}</head>
<body class="editorial">{bar}<main id="main" tabindex="-1" class="editorial-main">{body}</main>{fill(f['footer'])}</body></html>'''
