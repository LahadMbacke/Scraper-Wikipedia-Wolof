
# Wolof Wikipedia scraper

This repository contains tools to fetch and clean content from the Wolof Wikipedia (https://wo.wikipedia.org).

Purpose
-------
Retrieve all (or a subset of) main-namespace pages from Wolof Wikipedia, store the raw wikitext in a TSV file, and provide a cleaner that converts that wikitext to plain text suitable for training or analysis.

Main files
----------
- `scrap.py`: script that iterates over pages via the MediaWiki API and writes each page as a TSV line `title\t<wikitext_with_\\n_escapes>`.
- `clean.py`: script that cleans a TSV produced by `scrap.py` and produces a TSV `title\t<cleaned_text>`.
- `wolof_corpus.txt`: example corpus produced by `scrap.py`.
- `wolof_corpus_clean.txt`: example cleaned output produced by `clean.py`.

Prerequisites
-------------
- Python 3.8+
- Python dependency:

```
pip install requests
```

Usage
-----

1) Fetch pages from Wolof Wikipedia

`scrap.py` calls the API `https://wo.wikipedia.org/w/api.php` and writes each page as a single TSV line:

```
title\twikitext_with_\\n_escapes\n
```

Examples:

Fetch 100 pages into `wolof_corpus.txt`:

```
python3 scrap.py --out wolof_corpus.txt --limit 100
```

Fetch everything (warning: this is long and heavy — use `--sleep` and `--resume`):

```
python3 scrap.py --out wolof_corpus.txt --limit 0 --sleep 1.0 --resume
```

Important `scrap.py` options:
- `--out`: output file path (default `wolof_corpus.txt`)
- `--limit`: max pages to fetch (0 = all)
- `--sleep`: seconds between page fetches to reduce server load (default 0.5)
- `--resume`: append to existing output and skip titles already present

2) Clean the corpus

`clean.py` reads the TSV produced by `scrap.py` and writes a cleaned TSV `title\tcleaned_text`.

Default cleaning behavior:
- removes HTML comments and `<ref>` tags
- attempts to remove templates `{{...}}`, tables and images
- converts wiki links `[[A|B]]` → `B` and `[[A]]` → `A`
- converts external links `[http... label]` → `label`
- strips remaining HTML tags and bold/italic markup
- keeps alphanumeric characters, whitespace and useful punctuation
- normalizes whitespace

Additional post-processing (by request):
- replace literal `\\n` with a dot `.` so each page occupies one TSV line
- remove parentheses `(` and `)`
- remove Hebrew letters `א`, `מ`, `ן`

Example:

```
python3 clean.py --in wolof_corpus.txt --out wolof_corpus_clean.txt --limit 100
```

Important `clean.py` options:
- `--in`: input file (default `wolof_corpus.txt`)
- `--out`: cleaned output file (default `wolof_corpus_clean.txt`)
- `--limit`: max pages to process (0 = all)
- `--min-words`: minimum words required to keep a line (default 10). Lines with fewer words after cleaning are dropped.

Output format
-------------
Both scripts produce a simple TSV format:

```
title<TAB>text_on_a_single_line\n
```

Internal newlines are replaced (post-processing) so each page is contained on one TSV line.

Tips for large runs
-------------------
- Respect the server: use `--sleep 1.0` or higher for large downloads.
- Use `--resume` to continue after interruptions.
- Test with `--limit 100` or `--limit 1000` first.
- For cleaner output consider using MediaWiki's `action=parse` to get parsed HTML/plain text instead of relying on regex heuristics.

Limitations
-----------
- Cleaning relies on regex heuristics. It works well for many pages but can leave artifacts on pages with complex or deeply-nested templates.
- For perfect rendered text extraction, prefer using MediaWiki's parsing API or a MediaWiki instance.

License & contact
-----------------
This code is provided as-is. You're free to modify it. For questions or contributions, open an issue on the repository.


