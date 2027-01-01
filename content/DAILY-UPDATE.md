# Daily news update

Once a day, this routine looks for two things: news articles about quantum science
and technology, and claims that an AI system solved a known problem. Selecting and
summarizing arXiv papers is not part of it: the `research` repository does that by its
own routine (`content/DAILY-PAPERS.md` there), and neither routine waits for the other.

It extends [NEWS.md](NEWS.md); read that first. The routine
approves its own selections and pushes to `main`, so every check below is a
publishing gate, not a suggestion. If a gate fails and cannot be fixed, publish
nothing (or only the parts that pass) and say so in the final report.

## 0. Start clean

```sh
python3 -m pip install -r requirements.txt
python3 build.py
python3 -m unittest discover -s tests
```

`build.py` builds every news page inside the site's frame and checks the links between them. If any of these fails before you change anything, stop and report: the repository
is already inconsistent and someone must look at it.

Let `TODAY` be today's date (UTC). If `reviewed_on` in `content/ai-claims.json` is
already `TODAY`, the update has already run; stop.

## 1. Quantum news

Search every day for quantum news from the past three days, and go through each
of these, not only the first that gives a result:

- experiments and notable results, from universities, laboratories and journals;
- companies: machines, roadmaps, funding, contracts, listings;
- government programmes, policy and standards, in every region;
- projects and infrastructure: networks, computing centres, facilities.

List the stories found, then judge each one. Publish an article only
if a story is substantive and covered by at least one primary source (a
paper, an official announcement, a company release) plus a reputable report,
and if it is not already covered in `content/news-articles/`. When no
story qualifies, publish none and name the closest ones in the report, each with
the reason it was left out.

Trade news often re-reports old results: check the date on the primary
source itself (the paper, the release) before treating an item as new.
Quantum Computing Report's `/news/` page is a usable dated index.

When writing one, follow the schema in NEWS.md: `status: "published"`,
`published: TODAY`, `author: "Quantum Research Center"`, attributed claims,
explicit announcement dates, a clear line between goals, funding,
demonstrations and products, and `source_refs` on the sections. List in
`related_papers` any paper the `research` repository has already published on the story. Add a banner as NEWS.md
describes (one new function in `draw_banners.py`), and a `timeline` of the story's
context (NEWS.md, "Timeline"; the build requires it): the events that led here,
the story, and what is still open, each dated event with a source you have
read. Do not add other figures.

## 2. AI claims

Update `content/ai-claims.json` (rules in NEWS.md, "AI claims feed"). Add an
entry for each claim of the past three days, from any field, that an AI system solved or
substantially solved a known problem, found by searching news and lab
announcements (OpenAI, Google DeepMind, Anthropic, other labs, Lean and
Mathlib announcements, the Erdős-problems AI-contributions wiki), even if it
is unverified. Read the claimant's own announcement before writing, and give
it as the first source.

A claim often rests on an arXiv preprint. Cite the preprint as a source, and do not
write a paper summary here. Set `paper` only when the `research` repository has already
published that paper: the build reads its published list (`frame.papers()`) and refuses
any other ID. A paper published there later can be linked on a later day.

Watch the three labs every day, whether or not the news search finds
anything. Run `python3 scripts/ai_lab_watch.py`. It lists every item not seen
before from these sources:

- OpenAI: the news feed (which carries its science blog), the preprints in
  `openai/math`, and new `openai` repositories.
- Google: the DeepMind and Google Research blogs, and new `google-deepmind`
  repositories.
- Anthropic: the `/news` and `/research` pages, the projects in
  `anthropics/formal-math`, and new `anthropics` repositories.

Titles about proofs, algorithms, quantum or mathematics are marked `*`. Open
every marked item and every new preprint or formal-math project. Judge each
one: a claim on a known problem goes in the feed, and any other substantial
quantum result is a candidate for an article (step 1). Also check whether the feed already covers it: a
lab blog post often repeats an earlier preprint. Then run it again with `--record`, so tomorrow lists only newer
items. If a source cannot be read, the script says so and keeps that
source's state; name it in the report. GitHub allows 60 anonymous requests
an hour; set `GITHUB_TOKEN` if a run is rate-limited.

Recheck the statuses of entries from the past month that are not yet
`confirmed` or `refuted`, and update them when a review, formalization or
correction has appeared. For a claim about a problem in
`content/ai-problem-claims.json`, update that register entry too. Set
`reviewed_on` to `TODAY`. If nothing new qualifies, still set `reviewed_on`
and say so in the report.

## 3. Gate and publish

```sh
python3 build.py
python3 -m unittest discover -s tests
git status
```

All must pass. The build stops at mathematics outside TeX and names the field: set
it as TeX (NEWS.md, "Mathematics"). `git status` must show changes only under `content/` (and in
`places.json` when a new page was given its places), because the pages are build
output and git ignores them; an unexpected file means something went wrong. Then
commit with the message `news: daily update TODAY` and push to `main` of this
repository. The push publishes the news once its tests pass; the site's
landing page, search and menu show it at once, and the quantum map at its next daily build.

When the update is run by hand in someone's working copy, commit only the
files this update changed, leave any other uncommitted work alone, and leave
the push to the editor.

## 4. Report

End with a short report: the article published, or why none was; the other stories
considered; the AI claims added or updated; the new lab items (OpenAI, Google,
Anthropic) and what was done with each; and any gate that failed or step that was skipped.
