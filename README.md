# Wolof Wikipedia scraper

This repository contains a simple Python script to fetch pages from Wolof Wikipedia (https://wo.wikipedia.org) and save their wikitext into a corpus file.

Usage

1. Install dependencies:

```
pip install requests
```

2. Run the scraper (fetch 100 pages):

```
python scrap.py --out wolof_corpus.txt --limit 100
```

Options

- --out: output file path (default `wolof_corpus.txt`)
- --limit: maximum pages to fetch (0 = all)
- --sleep: delay between requests (seconds)
- --resume: append and skip titles already present in output

Notes

- The script uses the MediaWiki API and returns wikitext. Newlines are escaped as `\n` in the output file.
- If you plan to download the entire wiki, be considerate: increase `--sleep` and use `--resume`.
# Scraper-Wikipedia-Wolof
