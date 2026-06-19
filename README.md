# SSC EPUB Builder

A small two-step Python pipeline that turns the [Slate Star Codex](https://slatestarcodex.com)
archives into a clean, well-structured EPUB for offline reading. It scrapes the
public archives page, caches each post locally as JSON, and compiles the cache
into an e-reader-friendly book with a table of contents and consistent styling.

The two steps are deliberately separate: scraping is slow and polite (it caches
and skips already-fetched posts), while building is fast and repeatable, so you
can re-style or re-filter the book without hitting the site again.

## Features

- **Archive-wide scrape** — discovers every post from the SSC archives page and
  fetches its content.
- **Local JSON cache** — each post is saved under `data/`; re-runs skip anything
  already cached, so an interrupted scrape resumes where it left off.
- **Noise filtering** — Open Threads, `OT##` threads, and Classified Threads are
  excluded by default.
- **Two TOC layouts** — a flat list of every post, or a nested table of contents
  grouped by year with divider pages (better navigation on Kobo and similar
  readers).
- **Clean typography** — serif body text, sensible spacing, styled blockquotes
  and tables via embedded CSS.

## Requirements

- Python 3.8+
- Dependencies in `requirements.txt` (`beautifulsoup4`, `ebooklib`, `requests`)

## Installation

```sh
git clone https://github.com/lemur1905/ssc-epub.git
cd ssc-epub
pip install -r requirements.txt
```

## Usage

```sh
# 1. Scrape posts into the local cache (data/). Polite, resumable, skips cached.
python3 scrape.py

# 2. Build the EPUB(s) from the cache.
python3 build_epub.py            # builds both flat and nested versions
python3 build_epub.py --flat     # flat TOC only      -> slate_star_codex_flat.epub
python3 build_epub.py --nested   # nested-by-year only -> slate_star_codex_nested.epub
```

Outputs are written to the project root as `.epub` files (git-ignored).

## How it works

| Step | Script | What it does |
| --- | --- | --- |
| Scrape | `scrape.py` | Reads the archives page, extracts post URLs/titles/dates, filters out thread posts, and caches each post's content as `data/NNNN_slug.json`. |
| Build | `build_epub.py` | Loads the cached JSON, wraps each post in styled XHTML, and assembles an EPUB with either a flat or year-nested table of contents. |

## Caveats

- This is a personal-use tool for reading content you can already read for free
  on the public site. The generated EPUB contains Slate Star Codex's text, which
  remains the copyright of its author — **don't redistribute the built book.**
  No book file is included in this repository; you build your own from source.
- The scraper depends on the structure of the live archives/post pages. If the
  site's HTML changes, the content selectors in `scrape.py` may need updating.
- Please scrape responsibly: the script already paces its requests with a delay
  and a descriptive User-Agent.

## Credits

Developed by Ian Kahn, using [Claude Code](https://claude.com/claude-code).

## License

[MIT](LICENSE)
