# SSC EPUB Builder

A two-step Python pipeline that turns the [Slate Star Codex](https://slatestarcodex.com)
archives into an EPUB for offline reading. The first step scrapes the public
archives page and caches each post locally as JSON. The second compiles the
cache into an e-reader-friendly book with a table of contents and a small
embedded stylesheet.

The two steps are separate so the book can be rebuilt without re-scraping.
Scraping is slow because it paces its requests, but every fetched post is
cached and re-runs skip anything already on disk, so an interrupted scrape
resumes where it left off. Building reads only the local cache, which means
the book can be restyled or refiltered without hitting the site again.

The scraper discovers every post from the SSC archives page and excludes
Open Threads, `OT##` threads, and Classified Threads by default. The builder
produces two TOC layouts: a flat list of every post, or a nested table of
contents grouped by year with divider pages, which navigates better on Kobo
and similar readers. Posts are rendered with serif body text and styled
blockquotes and tables via embedded CSS.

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

- This is a personal-use tool for reading content that is already public on
  the site. The generated EPUB contains Slate Star Codex's text, which remains
  the copyright of its author, so the built book must not be redistributed.
  No book file is included in this repository. Each user builds their own
  copy from source.
- The scraper depends on the structure of the live archives and post pages,
  so the content selectors in `scrape.py` may need updating if the site's
  HTML changes.
- The script paces its requests with a delay between fetches and identifies
  itself in its User-Agent string.

## Credits

Developed by Ian Kahn, using [Claude Code](https://claude.com/claude-code).

## License

[MIT](LICENSE)
