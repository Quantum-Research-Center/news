# News

The news of the [Quantum Research Center](https://quantumresearch.center), served at
[quantumresearch.center/news/](https://quantumresearch.center/news/), the address news has always had.

The front page is one figure of the latest ten weeks: a row for each field of the quantum map, a column for each week, and a
mark for every article and AI claim. Selecting a mark shows it in the panel beside the figure
(`scripts/news_front.py`, `front.js`). Every article published from 28 December 2026 carries a timeline of its context
(`scripts/article_timeline.py`). Behind the front page sit:

- **articles**, each resting on a named paper or announcement;
- **the AI claims feed** and **the register of AI-assisted claims about open problems**;
- **the articles' RSS feed**.

The selected arXiv papers moved to the [research](https://github.com/Quantum-Research-Center/research) repository on 31 December
2026, with their tools and procedure. Their old addresses under `/news/papers/` forward to `/research/papers/`, and
`/news/feed.xml` still serves their feed.

## Layout

| Path | What it holds |
|---|---|
| `content/news-articles/` | the articles, one JSON file each, and their figures and banners (`figures/`) |
| `content/moved-papers.json` | the papers and months whose old addresses here forward to research; it never grows |
| `content/ai-claims.json`, `content/ai-problem-claims.json`, `content/ai-lab-watch.json` | the AI claims feed, the register, and the labs watched for new claims |
| `content/news.json` | the featured article |
| `places.json` | the places of the quantum map each page concerns |
| `content/NEWS.md`, `content/DAILY-UPDATE.md`, `content/VIDEO.md` | the procedures: writing articles, the daily update (quantum news and AI claims), article videos |
| `scripts/news_articles.py`, `scripts/ai_*.py` | the pages: articles and the front page, the AI claims |
| `scripts/tex.py` | the checks for TeX that would break a page and for maths outside TeX, and the plain-text form of a formula (the research repository has the same file) |
| `scripts/editorial_pipeline.py`, `scripts/editorial/` | the article pipeline, from a dossier to a published article |
| `scripts/videos.py`, `scripts/templates/video/` | narrated article videos (output in `_video/`, never published) |
| `scripts/news_page.py`, `front.css` | the one design of every page: the tabs, the heading, the month sections and the list items |
| `frame.py` | the site's frame round every page (see below) |
| `build.py` | writes every page, the feeds and `qrc.json`; `--publish _site` copies what is served |
| `tests/` | `python3 -m unittest discover -s tests` |

## How this repository joins the site

The site and this repository share a few published files and nothing else.

- **From the site.** `frame.py` reads two files: the frame, `assets/shell.json` (the bar, the footer, MathJax, the six fields
  and their colours, the versions of the site's shared scripts and stylesheets), and the quantum map's places
  (`map/data/places.json`). It reads them from a checkout of the site
  beside this one (`../quantumresearchcenter`), else from the live site.
- **From research.** `frame.py` also reads the published papers from the research repository's `qrc.json` (titles, addresses
  and places, for the links from articles and AI claims) and their feed: from a built checkout beside this one, else from the
  live site. Publish a paper there before a claim or article here names it.
- **To the site.** `build.py` writes `qrc.json`: every page served here with its places, the papers each article is about, and the feeds. The site reads it at every deploy, and keeps a copy in `content/components/news.json`. It uses
  the manifest for:
  - the map's news layer;
  - its link checks.
- **Read live by the site.** The build also writes `part.json` and `sitemap.xml`, which the site reads in the reader's browser: the news figure on the site's landing page, the rings on the sky, the research figure's weekly counts, and the news entries in the bar's search and menu. A deploy of this repository reaches them at once, without a build of the site. The format is described in the site's `MAINTAINING.md` ("How the parts join").

The builders name pages by their site paths (`news/articles/<slug>/index.html`), so links between news pages and to the site's
pages are written as they always were; each page is written to its path inside this repository (`articles/<slug>/index.html`).

## Building and previewing

```sh
python3 build.py
python3 -m unittest discover -s tests
```

The build uses only the Python standard library; the tests also need BeautifulSoup (`requirements.txt`). To see the pages
inside the site, run `python3 scripts/components.py link news` in the site's checkout. That links this repository in as the
site's `news/`, so a local server at the site's root serves both.

Code is under the Apache License 2.0 (`LICENSE`).
