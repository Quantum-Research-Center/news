"""The Quantum Research Center site's frame, which every page of this repository is built inside.

The site publishes its frame as assets/shell.json (contract 1): the head every page loads, the site bar and its
pieces (logo, navigation links), the footer, the MathJax tags, the six fields of the quantum map with their colours,
and the content versions of its shared scripts and stylesheets. {root} stands where a page puts the path up to the
site's root. The frame is read, in order, from the QRC_SHELL variable, a checkout of the site beside this repository,
or the live site; the quantum map's places likewise, from QRC_PLACES, the checkout, or the live dataset.
This repository is served at <site>/news/, the address news has always had. Its builders work with site paths
(news/articles/x/index.html), so links between its pages and to the site's are written as they always were; a page
is written to its path inside this repository (articles/x/index.html).
"""
import json
import os
import posixpath
import re
import sys
import urllib.request
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MOUNT = 'news'
SECTION = 'news'  # the section of the site bar this repository's pages belong to
CONTRACT = 1
SITE = 'https://quantumresearch.center'
SIBLING = ROOT.parent / 'quantumresearchcenter'


def _text(source):
    if re.match(r'https?://', source):
        request = urllib.request.Request(source, headers={'User-Agent': 'qrc-component-build/1.0'})
        with urllib.request.urlopen(request, timeout=60) as reply:
            return reply.read().decode()
    return Path(source).read_text()


def _read(source):
    return json.loads(_text(source))


@lru_cache(maxsize=None)
def shell():
    local = SIBLING / 'assets/shell.json'
    source = os.environ.get('QRC_SHELL') or (str(local) if local.is_file() else f'{SITE}/assets/shell.json')
    frame = _read(source)
    if frame.get('contract') != CONTRACT:
        raise SystemExit(f'{source}: shell contract {frame.get("contract")}, this build expects {CONTRACT}')
    return frame


@lru_cache(maxsize=None)
def places():
    """id -> place of the quantum map, from its published dataset (the map repository's data/places.json, at /map/)."""
    local = ROOT.parent / 'map/data/places.json'  # a checkout of the map repository beside this one
    source = os.environ.get('QRC_PLACES') or (str(local) if local.is_file() else f'{SITE}/map/data/places.json')
    return {p['id']: p for p in _read(source)['places']}


def site_files():
    """A checkout of the site's repository, for builds that copy its static files (a course's offline edition):
    QRC_SITE, or the checkout beside this repository."""
    path = Path(os.environ.get('QRC_SITE') or SIBLING)
    if not (path / 'styles.css').is_file():
        raise SystemExit(f'no checkout of the site at {path}; set QRC_SITE')
    return path


def _research(name, variable):
    """Where a file the research repository publishes is read from: `variable`, a checkout beside this one, or the site."""
    local = ROOT.parent / 'research' / name
    if not local.is_file() and (ROOT.parent / 'research').is_dir() and not os.environ.get(variable):
        print(f'{local} is not built; reading the live one', file=sys.stderr)
    return os.environ.get(variable) or (str(local) if local.is_file() else f'{SITE}/research/{name}')


@lru_cache(maxsize=None)
def papers():
    """arXiv id -> the page of each selected paper (title, places, and its site path as `path`), from the research
    repository's manifest: the papers are published there, at /research/papers/."""
    return {p['id']: {**p, 'path': 'research/' + p['href']} for p in _read(_research('qrc.json', 'QRC_RESEARCH'))['pages'] if p['kind'] == 'paper'}


@lru_cache(maxsize=None)
def paper_feed():
    """The papers' feed, which this repository goes on serving at its old address."""
    return _text(_research('papers/feed.xml', 'QRC_PAPER_FEED'))
