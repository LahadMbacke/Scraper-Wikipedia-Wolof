#!/usr/bin/env python3
"""
Fetch Wolof Wikipedia pages via MediaWiki API and save contents to a corpus file.

Saves lines in the format: <title>\t<wikitext>\n

Usage: python scrap.py --out wolof_corpus.txt --limit 100
"""
import argparse
import requests
import time
import sys
import os
from typing import Optional

API_URL = "https://wo.wikipedia.org/w/api.php"


def fetch_all_titles(session: requests.Session, limit: int, rccontinue: Optional[str]=None):
    """Generator yielding page titles by querying allpages (or recentchanges for updates).
    Uses the 'allpages' list to iterate over all titles in the namespace 0 (main).
    """
    params = {
        'action': 'query',
        'format': 'json',
        'list': 'allpages',
        'aplimit': 'max',
        'apnamespace': 0,
    }
    if rccontinue:
        params['apcontinue'] = rccontinue

    fetched = 0
    while True:
        resp = session.get(API_URL, params=params, timeout=30)
        resp.raise_for_status()
        data = resp.json()
        pages = data.get('query', {}).get('allpages', [])
        for p in pages:
            yield p['title']
            fetched += 1
            if limit and fetched >= limit:
                return

        cont = data.get('continue', {})
        if not cont:
            return
        params['apcontinue'] = cont.get('apcontinue')


def fetch_page_wikitext(session: requests.Session, title: str):
    params = {
        'action': 'query',
        'format': 'json',
        'prop': 'revisions',
        'rvprop': 'content',
        'rvslots': 'main',
        'titles': title,
    }
    resp = session.get(API_URL, params=params, timeout=30)
    resp.raise_for_status()
    data = resp.json()
    pages = data.get('query', {}).get('pages', {})
    for pageid, page in pages.items():
        revs = page.get('revisions')
        if not revs:
            return ''
        # handle slots
        content = revs[0].get('slots', {}).get('main', {}).get('*') if isinstance(revs[0].get('slots'), dict) else revs[0].get('*')
        return content or ''


def main():
    parser = argparse.ArgumentParser(description='Scrape Wolof Wikipedia pages into a corpus file.')
    parser.add_argument('--out', default='wolof_corpus.txt', help='Output file (tsv with title and wikitext)')
    parser.add_argument('--limit', type=int, default=0, help='Max number of pages to fetch (0 = all)')
    parser.add_argument('--sleep', type=float, default=0.5, help='Seconds to sleep between page fetches')
    parser.add_argument('--resume', action='store_true', help='Append to existing output and skip titles already present')
    args = parser.parse_args()

    session = requests.Session()
    session.headers.update({'User-Agent': 'wolof-scraper/0.1 (https://example.org)'} )

    seen = set()
    if args.resume and os.path.exists(args.out):
        with open(args.out, 'r', encoding='utf-8') as f:
            for line in f:
                title = line.split('\t', 1)[0]
                seen.add(title)

    out_mode = 'a' if args.resume else 'w'
    with open(args.out, out_mode, encoding='utf-8') as out:
        count = 0
        try:
            for title in fetch_all_titles(session, args.limit):
                if title in seen:
                    continue
                tries = 0
                while True:
                    try:
                        wikitext = fetch_page_wikitext(session, title)
                        break
                    except requests.RequestException as e:
                        tries += 1
                        if tries > 3:
                            print(f"Failed to fetch '{title}': {e}", file=sys.stderr)
                            wikitext = ''
                            break
                        time.sleep(2 ** tries)

                # sanitize newlines
                wikitext = wikitext.replace('\n', '\\n')
                out.write(f"{title}\t{wikitext}\n")
                out.flush()
                count += 1
                if args.limit and count >= args.limit:
                    break
                time.sleep(args.sleep)
        except KeyboardInterrupt:
            print('\nInterrupted, exiting...')

    print(f"Wrote {count} pages to {args.out}")


if __name__ == '__main__':
    main()
