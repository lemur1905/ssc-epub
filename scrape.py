#!/usr/bin/env python3
"""Scrape all Slate Star Codex posts from the archives and save to local cache."""

import json
import os
import re
import sys
import time

import requests
from bs4 import BeautifulSoup

ARCHIVES_URL = "https://slatestarcodex.com/archives/"

# Posts matching these patterns are skipped
SKIP_PATTERNS = [
    re.compile(r'^open thread\b', re.IGNORECASE),       # "Open Thread 144.5" etc.
    re.compile(r'^OT\d+\b', re.IGNORECASE),             # "OT92: Ocean Thread" etc.
    re.compile(r'^classified thread\b', re.IGNORECASE),  # "Classified Thread 8" etc.
]


def fetch_post_list(session):
    """Fetch the archives page and extract all post URLs and titles."""
    print("Fetching archives page...")
    resp = session.get(ARCHIVES_URL, timeout=60)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, 'html.parser')

    posts = []
    for link in soup.select('li a[href]'):
        url = link.get('href', '')
        title = link.get_text(strip=True)

        # Strip leading date prefix like "01/02 - " from link text
        title = re.sub(r'^\d{2}/\d{2}\s*[-–]\s*', '', title)

        # Only include actual post links (match the /YYYY/MM/DD/slug/ pattern)
        if not re.match(r'https?://slatestarcodex\.com/\d{4}/\d{2}/\d{2}/', url):
            continue
        if not title:
            continue

        # Extract date from URL
        match = re.search(r'/(\d{4})/(\d{2})/(\d{2})/', url)
        date_str = f"{match.group(1)}-{match.group(2)}-{match.group(3)}" if match else ""

        posts.append({
            "title": title,
            "url": url,
            "date": date_str,
        })

    # Deduplicate by URL (some posts may appear multiple times)
    seen = set()
    unique = []
    for p in posts:
        if p['url'] not in seen:
            seen.add(p['url'])
            unique.append(p)

    # Sort chronologically by date then title
    unique.sort(key=lambda p: (p['date'], p['title']))

    return unique


def should_skip(title):
    """Return True if this post should be skipped based on title."""
    return any(pat.search(title) for pat in SKIP_PATTERNS)


def fetch_post_content(url, title, session):
    """Fetch a single post and return its HTML content."""
    try:
        resp = session.get(url, timeout=30)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, 'html.parser')

        content_div = soup.find('div', class_='pjgm-postcontent')
        if not content_div:
            content_div = soup.find('div', class_='entry-content')
        if not content_div:
            content_div = soup.find('article')

        if content_div:
            for tag in content_div.find_all(['script', 'style', 'iframe']):
                tag.decompose()
            for div in content_div.find_all('div', class_=re.compile(r'(sharedaddy|jp-relatedposts|wpcnt)')):
                div.decompose()
            return str(content_div)
        else:
            return f"<p>Content could not be extracted from {url}</p>"
    except Exception as e:
        return f"<p>Error fetching {url}: {e}</p>"


def make_filename(index, title):
    """Generate a cache filename from index and title."""
    slug = re.sub(r'[^a-z0-9]+', '-', title.lower()).strip('-')[:60]
    return f"{index:04d}_{slug}.json"


def main():
    data_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data')
    os.makedirs(data_dir, exist_ok=True)

    session = requests.Session()
    session.headers.update({
        'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) EPUB-builder/1.0'
    })

    # Get full post list from archives
    all_posts = fetch_post_list(session)
    print(f"Found {len(all_posts)} total posts on archives page.")

    # Filter out skipped posts
    posts = [(i, p) for i, p in enumerate(all_posts) if not should_skip(p['title'])]
    skipped_filter = len(all_posts) - len(posts)
    print(f"Skipping {skipped_filter} posts (Open Threads, etc.).")
    print(f"Will process {len(posts)} posts.\n")

    scraped = 0
    cached = 0

    for idx, (orig_index, post) in enumerate(posts):
        filename = make_filename(idx, post['title'])
        filepath = os.path.join(data_dir, filename)

        if os.path.exists(filepath):
            print(f"[{idx+1}/{len(posts)}] Cached: {post['title']}")
            cached += 1
            continue

        print(f"[{idx+1}/{len(posts)}] Fetching: {post['title']}")
        sys.stdout.flush()

        content = fetch_post_content(post['url'], post['title'], session)

        post_data = {
            "index": idx,
            "title": post['title'],
            "url": post['url'],
            "date": post['date'],
            "content": content,
        }

        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(post_data, f, ensure_ascii=False, indent=2)

        scraped += 1

        # Be polite - small delay between requests
        time.sleep(0.5)

    print(f"\nDone! Scraped {scraped} posts, {cached} already cached.")
    print(f"Data saved to: {data_dir}/")


if __name__ == '__main__':
    main()
