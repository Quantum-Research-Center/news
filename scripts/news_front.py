"""The front page of the news: one figure of the latest weeks, a row for each field of the quantum map and a column for
each week, with a mark for every article, paper and AI claim, and one panel that shows the selected mark (front.js)."""
import json
import re
from datetime import date, timedelta

import news_page
from ai_claims import VERIFICATION
from news_page import esc, long_date, relative

SOURCE = 'news/index.html'
WEEKS = 10       # columns of the figure; everything earlier is in the lists
PHONE_WEEKS = 6  # columns a narrow screen keeps
OTHER = {'id': 'other', 'name': 'Policy, mathematics and other', 'colour': '--muted'}
KINDS = {'article': 'Article', 'paper': 'Research paper', 'claim': 'AI claim'}
# The field of a paper that places.json does not yet place on the map.
PAPER_FIELDS = {'foundations': 'quantum-mechanics', 'computing': 'quantum-computing', 'information': 'quantum-information'}
# The field of an AI claim that no approved paper or article of ours places on the map: the start of its `field` text.
CLAIM_FIELDS = (('Quantum information', 'quantum-information'), ('Quantum many-body', 'quantum-matter-and-fields'),
                ('Quantum foundations', 'quantum-mechanics'), ('Physics (quantum foundations', 'quantum-mechanics'),
                ('Physics (Bell', 'quantum-mechanics'), ('Quantum cryptography', 'quantum-communication'),
                ('Quantum optics', 'quantum-technology'), ('Computer science (quantum', 'quantum-computing'),
                ('Quantum', 'quantum-computing'), ('Physics', 'quantum-matter-and-fields'), ('Mathematical physics', 'quantum-matter-and-fields'))


def week_of(day):
    d = date.fromisoformat(day)
    return d - timedelta(d.weekday())


def places_of(root, key):
    return news_page._walk(root).get(key.removeprefix('news/'), [])


def field_of(place_ids, fields):
    """The field of the first place a page concerns, else 'other'."""
    for pid in place_ids:
        field = pid if pid in fields else news_page._places().get(pid, {}).get('field')
        if field in fields:
            return field
    return 'other'


def claim_field(claim):
    return next((field for start, field in CLAIM_FIELDS if claim['field'].startswith(start)), 'other')


def plain(text):
    """Text for a tooltip, without TeX delimiters."""
    return re.sub(r'\\[()\[\]]', '', text)


def entries(root, articles, papers, claims, article_path, paper_path, article_label):
    """Every item the figure can mark, newest first. A claim about an approved paper is told by the paper's own mark."""
    fields = {f['id'] for f in news_page.frame.shell()['fields']}
    approved = {p['id'] for p in papers}
    by_paper = {c['paper']: c for c in claims if c.get('paper') in approved}
    out = []
    for a in articles:
        ids = places_of(root, article_path(a))
        out.append(dict(id=a['slug'], kind='article', day=a['published'], title=a['title'], text=a['summary'], label=article_label(a),
                        href=relative(article_path(a), SOURCE), places=ids, field=field_of(ids, fields)))
    for p in papers:
        ids = places_of(root, paper_path(p))
        claim = by_paper.get(p['id'])
        out.append(dict(id=p['id'].replace('/', '-'), kind='paper', day=p['approved_on'], title=p['title'], text=p['problem'],
                        label='Research paper' + (f' / AI claim: {VERIFICATION[claim["verification"]][0]}' if claim else ''),
                        href=relative(paper_path(p), SOURCE), places=ids, field=field_of(ids, fields) if ids else PAPER_FIELDS[p['topic']]))
    for c in claims:
        if c.get('paper') in approved:
            continue
        ids = places_of(root, f'news/articles/{c["article"]}/index.html') if c.get('article') else []
        field = field_of(ids, fields)
        out.append(dict(id='claim-' + c['id'], kind='claim', day=c['date'], title=c['problem'], text=c['summary'],
                        label=f'AI claim / {VERIFICATION[c["verification"]][0]}', href=f'ai-claims/index.html#{c["id"]}',
                        places=ids, field=field if field != 'other' else claim_field(c)))
    order = list(KINDS)
    return sorted(out, key=lambda x: (x['day'], -order.index(x['kind']), x['id']), reverse=True)


def mark(x, selected):
    return (f'<a class="mark mark-{x["kind"]}{" is-selected" if selected else ""}" href="{esc(x["href"])}" title="{esc(plain(x["title"]))}"'
            f' data-id="{esc(x["id"])}" data-day="{x["day"]}" data-label="{esc(x["label"])}" data-text="{esc(x["text"])}"'
            + (f' data-title="{esc(x["title"])}"' if plain(x['title']) != x['title'] else '')
            + (f' data-places="{esc(" ".join(x["places"]))}"' if x['places'] else '') + '></a>')


def figure(items, chosen):
    """The rows and columns, as a table so that a screen reader names the field and the week of each mark."""
    last = max(week_of(x['day']) for x in items)
    weeks = [last - timedelta(7 * k) for k in range(WEEKS - 1, -1, -1)]
    shown = [x for x in items if week_of(x['day']) >= weeks[0]]
    cells = {}
    for x in shown:
        cells.setdefault((x['field'], week_of(x['day'])), []).append(x)
    order = list(KINDS)
    early = lambda k: ' class="week-early"' if k < WEEKS - PHONE_WEEKS else ''
    head = ''.join(f'<th scope="col"{early(k)}><time datetime="{w}">{w.day} {w:%b}</time></th>' for k, w in enumerate(weeks))
    rows = ''
    for f in [*news_page.frame.shell()['fields'], OTHER]:
        name = esc(f['name'])
        if f is not OTHER:
            name = f'<a href="{relative("map/places/" + f["id"] + ".html", SOURCE)}">{name}</a>'
        tds = ''
        for k, w in enumerate(weeks):
            here = sorted(cells.get((f['id'], w), []), key=lambda x: (order.index(x['kind']), x['day'], x['id']))
            tds += f'<td{early(k)}>' + (f'<div>{"".join(mark(x, x is chosen) for x in here)}</div>' if here else '') + '</td>'
        rows += f'<tr style="--field:var({f["colour"]})"><th scope="row">{name}</th>{tds}</tr>'
    legend = ''.join(f'<span><i class="mark mark-{kind}"></i>{label}</span>' for kind, label in KINDS.items())
    return (f'<figure class="news-figure"><table><caption class="visually-hidden">News of the weeks from {long_date(str(weeks[0]))}, by field of the quantum map and week</caption>'
            f'<thead><tr><td></td>{head}</tr></thead><tbody>{rows}</tbody></table>'
            f'<figcaption>{legend}<span>Each column is a week, starting on the Monday shown.</span></figcaption></figure>'), shown


def panel(root, x, banner):
    """The panel as the page opens. front.js writes the same parts for every other mark."""
    key = 'news/' + x['href']
    return ('<section class="front-panel" aria-label="Selected item">'
            f'<div class="front-banner">{banner}</div><p class="story-label">{esc(x["label"])} · <time datetime="{x["day"]}">{long_date(x["day"])}</time></p>'
            f'<h2><a href="{esc(x["href"])}">{esc(x["title"])}</a></h2><p class="story-summary">{esc(x["text"])}</p>'
            f'<div class="front-places">{news_page.concerns(root, key, SOURCE)}</div>'
            '<p class="front-steps" hidden><button type="button" data-step="-1">← Earlier</button><button type="button" data-step="1">Later →</button></p></section>')


def place_names(shown):
    """The names and colours of the places the marks concern, for front.js."""
    fields = {f['id']: f for f in news_page.frame.shell()['fields']}
    out = {}
    for pid in sorted({p for x in shown for p in x['places']}):
        place = news_page._places().get(pid) or fields.get(pid)
        if place:
            field = fields.get(pid if pid in fields else place.get('field'))
            out[pid] = [place['name'], field['colour'] if field else '--muted']
    return '<script type="application/json" id="front-places">' + json.dumps(out, ensure_ascii=False).replace('</', '<\\/') + '</script>'


def render(root, articles, papers, claims, featured, *, article_path, paper_path, article_label, banner):
    """The body of the front page."""
    body = news_page.list_header(SOURCE, 'all', 'News in quantum science',
                                 'Articles, research papers and AI claims of the latest weeks, by field of the quantum map. Select a mark to read what it is.')
    items = entries(root, articles, papers, claims, article_path, paper_path, article_label)
    if not items:
        return body + '<p>No news yet.</p>'
    # The page opens on the featured article if the figure shows it, else on the newest article, else the newest item.
    since = week_of(items[0]['day']) - timedelta(7 * (WEEKS - 1))
    recent = [x for x in items if week_of(x['day']) >= since]
    recent_articles = [x for x in recent if x['kind'] == 'article']
    chosen = next((x for x in recent_articles if featured and x['id'] == featured['slug']), (recent_articles or recent)[0])
    drawn, shown = figure(items, chosen)
    first = next((banner(a) for a in articles if chosen['kind'] == 'article' and a['slug'] == chosen['id']), '')
    return (body + f'<div class="news-front">{drawn}{panel(root, chosen, first)}</div>{place_names(shown)}'
            '<p class="news-list-more">The same news as lists, with everything earlier: <a href="articles/index.html">articles</a> · <a href="papers/index.html">research papers</a>'
            ' · <a href="ai-claims/index.html">AI claims</a> · <a href="ai-problem-claims/index.html">AI-assisted claims about open problems</a></p>'
            '<script defer src="front.js"></script>')
