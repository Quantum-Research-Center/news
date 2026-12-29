# News

The news of the [Quantum Research Center](https://quantumresearch.center), served at
[quantumresearch.center/news/](https://quantumresearch.center/news/), the address news has always had.

The front page is one figure of the latest ten weeks: a row for each field of the quantum map, a column for each week, and a
mark for every article, paper and AI claim. Selecting a mark shows it in the panel beside the figure
(`scripts/news_front.py`, `front.js`). Every article published from 28 December 2026 carries a timeline of its context
(`scripts/article_timeline.py`). Behind the front page sit:

- **articles**, each resting on a named paper or announcement;
- **selected arXiv papers**, each with its question, result and transferable methods, and a monthly archive;
- **the AI claims feed** and **the register of AI-assisted claims about open problems**;
- **the two RSS feeds**.

## Layout

| Path | What it holds |
|---|---|
| `content/news-articles/` | the articles, one JSON file each, and their figures and banners (`figures/`) |
| `content/papers/` | the selected papers, one JSON file each, and `_collection.json` |
| `content/ai-claims.json`, `content/ai-problem-claims.json`, `content/ai-lab-watch.json` | the AI claims feed, the register, and the labs watched for new claims |
| `content/news.json` | the featured article |
| `places.json` | the places of the quantum map each page concerns |
| `content/PAPERS.md`, `content/NEWS.md`, `content/DAILY-UPDATE.md`, `content/VIDEO.md` | the procedures: curating papers, writing articles, the daily update, article videos |
| `scripts/paper_news.py`, `scripts/news_articles.py`, `scripts/ai_*.py` | the pages: paper pages and lists, articles and the front page, the AI claims |
| `scripts/arxiv_papers.py` | fetch the latest arXiv announcement, save full texts, approve selections |
| `scripts/news_editor.py` | a local page for reviewing and approving paper candidates |
| `scripts/editorial_pipeline.py`, `scripts/editorial/` | the article pipeline, from a dossier to a published article |
| `scripts/videos.py`, `scripts/templates/video/` | narrated article videos (output in `_video/`, never published) |
| `scripts/citations.py`, `content/citations.json` | what each selected paper cites, from Semantic Scholar |
| `scripts/research_map.py`, `research-map.js` | the research map at the top of the Research Papers page: papers at the rim, the works they share further in, by year; the most cited are named, and the panel beside it opens with an overview |
| `scripts/news_page.py`, `front.css` | the one design of every page: the tabs, the heading, the month sections and the list items |
| `frame.py` | the site's frame round every page (see below) |
| `build.py` | writes every page, the feeds and `qrc.json`; `--publish _site` copies what is served |
| `tests/` | `python3 -m unittest discover -s tests` |

## How this repository joins the site

The site and this repository share a few published files and nothing else.

- **From the site.** `frame.py` reads three files: the frame, `assets/shell.json` (the bar, the footer, MathJax, the six fields
  and their colours, the versions of the site's shared scripts and stylesheets), the quantum map's places
  (`quantum-map/data/places.json`), and its proof moves (`quantum-map/moves.json`). It reads them from a checkout of the site
  beside this one (`../quantumresearchcenter`), else from the live site.
- **To the site.** `build.py` writes `qrc.json`: every page served here with its places, each paper's arXiv id, date and
  method names, and the feeds. The site reads it at every deploy, and keeps a copy in `content/components/news.json`. It uses
  the manifest for:
  - the map's news layer;
  - the proof moves papers share with places;
  - its link checks.
- **Read live by the site.** The build also writes `part.json` and `sitemap.xml`, which the site reads in the reader's browser: the news figure on the site's landing page, the rings on the sky, the research figure's weekly counts, and the news entries in the bar's search and menu. A deploy of this repository reaches them at once, without a build of the site. The format is described in the site's `MAINTAINING.md` ("How the parts join").

The builders name pages by their site paths (`news/papers/<id>/index.html`), so links between news pages and to the site's
pages are written as they always were; each page is written to its path inside this repository (`papers/<id>/index.html`).

## Building and previewing

```sh
python3 build.py
python3 -m unittest discover -s tests
```

The build uses only the Python standard library; the tests also need BeautifulSoup (`requirements.txt`). To see the pages
inside the site, run `python3 scripts/components.py link news` in the site's checkout. That links this repository in as the
site's `news/`, so a local server at the site's root serves both.

Code is under the Apache License 2.0 (`LICENSE`).
