#!/usr/bin/env python3
"""Build an EPUB from cached SSC post data in data/ directory.

Usage:
  python3 build_epub.py           # Build both versions
  python3 build_epub.py --flat    # Flat TOC only
  python3 build_epub.py --nested  # Nested TOC with year dividers only
"""

import argparse
import glob
import json
import os
import re
from collections import OrderedDict

from ebooklib import epub

STYLE = '''
body { font-family: Georgia, serif; line-height: 1.6; margin: 1em; }
h1 { font-size: 1.4em; margin-bottom: 0.5em; }
h2 { font-size: 1.2em; }
img { max-width: 100%; height: auto; }
blockquote { margin-left: 1em; padding-left: 1em; border-left: 3px solid #ccc; color: inherit; }
a { color: #0066cc; }
table { border-collapse: collapse; width: 100%; }
td, th { border: 1px solid #ddd; padding: 0.5em; }
'''


def load_posts():
    data_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data')
    json_files = sorted(glob.glob(os.path.join(data_dir, '*.json')))
    if not json_files:
        print(f"No cached posts found in {data_dir}/")
        print("Run scrape.py first to fetch posts.")
        return None
    posts = []
    for path in json_files:
        with open(path, 'r', encoding='utf-8') as f:
            posts.append(json.load(f))
    posts.sort(key=lambda p: p['index'])
    return posts


def make_chapter(post, css):
    title = post['title']
    date_str = post.get('date', '')
    content = post['content']
    chapter_html = f'''<?xml version="1.0" encoding="utf-8"?>
<html xmlns="http://www.w3.org/1999/xhtml">
<head><link rel="stylesheet" href="style/default.css"/></head>
<body>
<h1>{title}</h1>
<p><em>{date_str}</em></p>
<hr/>
{content}
</body></html>'''
    slug = re.sub(r'[^a-z0-9]+', '-', title.lower()).strip('-')[:60]
    chapter = epub.EpubHtml(title=title,
                            file_name=f'ch_{post["index"]:04d}_{slug}.xhtml',
                            lang='en', content=chapter_html.encode('utf-8'))
    chapter.add_item(css)
    return chapter


def build_flat(posts):
    """Build EPUB with flat TOC — all posts in one list."""
    print("Building flat version...")
    book = epub.EpubBook()
    book.set_identifier('ssc-complete-flat')
    book.set_title('Slate Star Codex - Complete Posts')
    book.set_language('en')
    book.add_author('Scott Alexander')

    css = epub.EpubItem(uid="style", file_name="style/default.css",
                        media_type="text/css", content=STYLE.encode())
    book.add_item(css)

    chapters = []
    spine = ['nav']
    toc = []

    for post in posts:
        chapter = make_chapter(post, css)
        book.add_item(chapter)
        chapters.append(chapter)
        spine.append(chapter)
        toc.append(chapter)

    book.toc = toc
    book.spine = spine
    book.add_item(epub.EpubNcx())
    book.add_item(epub.EpubNav())

    output = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                          'slate_star_codex_flat.epub')
    epub.write_epub(output, book)
    print(f"  Done! {output} ({len(chapters)} posts)")


def build_nested(posts):
    """Build EPUB with nested TOC — year divider pages grouping posts."""
    print("Building nested version...")
    book = epub.EpubBook()
    book.set_identifier('ssc-complete-nested')
    book.set_title('Slate Star Codex - Complete Posts')
    book.set_language('en')
    book.add_author('Scott Alexander')

    css = epub.EpubItem(uid="style", file_name="style/default.css",
                        media_type="text/css", content=STYLE.encode())
    book.add_item(css)

    chapters = []
    spine = ['nav']
    toc = []

    years = OrderedDict()
    for post in posts:
        year = post.get('date', '')[:4] or 'Unknown'
        years.setdefault(year, []).append(post)

    for year, year_posts in years.items():
        year_page = epub.EpubHtml(
            title=str(year),
            file_name=f'year_{year}.xhtml',
            lang='en',
            content=f'''<?xml version="1.0" encoding="utf-8"?>
<html xmlns="http://www.w3.org/1999/xhtml">
<head><link rel="stylesheet" href="style/default.css"/></head>
<body>
<h1>{year}</h1>
<p>{len(year_posts)} posts</p>
</body></html>'''.encode('utf-8'))
        year_page.add_item(css)
        book.add_item(year_page)
        spine.append(year_page)

        year_chapters = []
        for post in year_posts:
            chapter = make_chapter(post, css)
            book.add_item(chapter)
            chapters.append(chapter)
            spine.append(chapter)
            year_chapters.append(chapter)

        toc.append((year_page, year_chapters))
        print(f"    {year}: {len(year_chapters)} posts")

    book.toc = toc
    book.spine = spine
    book.add_item(epub.EpubNcx())
    book.add_item(epub.EpubNav())

    output = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                          'slate_star_codex_nested.epub')
    epub.write_epub(output, book)
    print(f"  Done! {output} ({len(chapters)} posts)")


def main():
    parser = argparse.ArgumentParser(description='Build SSC EPUB from cached data')
    parser.add_argument('--flat', action='store_true', help='Build flat TOC version only')
    parser.add_argument('--nested', action='store_true', help='Build nested TOC version only')
    args = parser.parse_args()

    posts = load_posts()
    if posts is None:
        return

    print(f"Found {len(posts)} cached posts.\n")

    build_both = not args.flat and not args.nested

    if args.flat or build_both:
        build_flat(posts)
    if args.nested or build_both:
        build_nested(posts)


if __name__ == '__main__':
    main()
