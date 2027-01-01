"""An article's timeline of context: what led to the story, the story itself, and what is still to come."""
import re
from datetime import date

from news_page import esc, long_date, relative
from tex import plain

REQUIRED_FROM = '2026-12-28'  # every article published from this day on carries a timeline
DATE = r'\d{4}(?:-\d{2}(?:-\d{2})?)?'


def day_of(when):
    """A date written YYYY, YYYY-MM or YYYY-MM-DD, as a day for ordering and scale."""
    return date.fromisoformat((when + '-01-01')[:10])


def validate(article, public):
    slug, events = article['slug'], article.get('timeline')
    if events is None:
        if article['status'] == 'published' and article['published'] >= REQUIRED_FROM:
            raise ValueError('Article needs a timeline (NEWS.md, "Timeline"): ' + slug)
        return
    if not isinstance(events, list) or not 3 <= len(events) <= 10 or any(not isinstance(e, dict) for e in events):
        raise ValueError('A timeline needs three to ten events: ' + slug)
    for e in events:
        if not isinstance(e.get('text'), str) or not e['text'].strip():
            raise ValueError('Timeline events need a text: ' + slug)
        if e.get('open'):
            if 'date' in e or e.get('now'):
                raise ValueError('An open timeline step has no date and is not the story: ' + slug)
            continue
        if not isinstance(e.get('date'), str) or not re.fullmatch(DATE, e['date']):
            raise ValueError('Timeline events need a date (YYYY, YYYY-MM or YYYY-MM-DD) or "open": true: ' + slug)
        day_of(e['date'])
        refs = e.get('source_refs', [])
        if not isinstance(refs, list) or any(type(r) is not int or not 1 <= r <= len(article['sources']) for r in refs):
            raise ValueError('Invalid timeline source reference: ' + slug)
        if not refs and not e.get('article'):
            raise ValueError('Dated timeline events need source_refs or an article: ' + slug)
        if e.get('article') and e['article'] not in public:
            raise ValueError('Timeline links an article that is not published: ' + slug)
    if sum(bool(e.get('now')) for e in events) != 1:
        raise ValueError('Exactly one timeline event is the story ("now": true): ' + slug)
    opens = [bool(e.get('open')) for e in events]
    days = [day_of(e['date']) for e in events if not e.get('open')]
    if opens != sorted(opens) or days != sorted(days):
        raise ValueError('Timeline events go from earliest to latest, open steps last: ' + slug)


def label(when):
    return long_date(when) if len(when) == 10 else f'{day_of(when):%B %Y}' if len(when) == 7 else when


def elapsed(before, after):
    """How long after the previous event, only as exactly as the two dates allow."""
    a, b = day_of(before), day_of(after)
    years = b.year - a.year
    if len(before) == 4 or len(after) == 4:
        n, unit = years, 'year'
    elif len(before) == 7 or len(after) == 7 or (b - a).days >= 60:
        n, unit = years * 12 + b.month - a.month - (len(before) == len(after) == 10 and b.day < a.day), 'month'
        if n >= 24:
            n, unit = n // 12, 'year'
    else:
        n, unit = (b - a).days, 'day'
    return f'{n} {unit}{"" if n == 1 else "s"} later' if n > 0 else ''


def render(article, source):
    events = article.get('timeline')
    if not events:
        return ''
    dated = [e for e in events if not e.get('open')]
    first, last = day_of(dated[0]['date']), day_of(dated[-1]['date'])
    span = (last - first).days
    scale = ''
    if span:
        dots = ''.join(f'<i{" class=\"is-now\"" if e.get("now") else ""} style="left:{100 * (day_of(e["date"]) - first).days / span:.2f}%"></i>'
                       for e in sorted(dated, key=lambda e: bool(e.get('now'))))
        ends = [dated[0]['date'], dated[-1]['date']]
        ends = [d[:4] for d in ends] if ends[0][:4] != ends[1][:4] else [label(d) for d in ends]
        scale = f'<div class="timeline-scale" aria-hidden="true">{dots}<span>{ends[0]}</span><span>{ends[1]}</span></div>'
    rows, previous = '', None
    for e in events:
        if e.get('open'):
            when, kind = 'Still open', ' class="is-open"'
        else:
            gap = elapsed(previous, e['date']) if previous else ''
            when = f'<time datetime="{e["date"]}">{label(e["date"])}</time>' + (f'<small>{gap}</small>' if gap else '')
            kind, previous = (' class="is-now"' if e.get('now') else ''), e['date']
        text = esc(e['text'])
        if e.get('article'):
            text += f' <a href="{relative("news/articles/" + e["article"] + "/index.html", source)}">Our article</a>'
        if e.get('source_refs'):
            text += ('<sup class="cite"><span aria-hidden="true">[</span>' + ','.join(
                f'<a href="#source-{r}" aria-label="Source {r}: {esc(plain(article["sources"][r - 1]["title"]))}">{r}</a>' for r in e['source_refs'])
                + '<span aria-hidden="true">]</span></sup>')
        rows += f'<li{kind}><span class="timeline-when">{when}</span>{text}</li>'
    return (f'<section class="context-timeline" aria-labelledby="timeline-heading"><h2 id="timeline-heading" class="eyebrow">Timeline</h2>'
            f'{scale}<ol class="timeline-events">{rows}</ol></section>')
