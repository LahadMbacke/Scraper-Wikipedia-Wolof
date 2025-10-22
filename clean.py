#!/usr/bin/env python3
"""
clean.py

Provides `clean_text()` to remove MediaWiki markup and keep readable text and useful punctuation.
Also includes a CLI to process a corpus file produced by `scrap.py`.

Input format: TSV lines of the form: <title>\t<wikitext-with-escaped-\\n>\n
Output format: TSV lines: <title>\t<cleaned_text-with-escaped-\\n>\n
"""
import argparse
import re


def clean_text(text: str) -> str:
    """Clean a wiki page wikitext and return plain text that keeps useful punctuation.

    Steps:
    - Unescape literal "\\n" sequences to newlines
    - Remove HTML comments and ref tags
    - Remove templates {{...}} (iteratively)
    - Remove file/image and category links
    - Convert wiki links [[A|B]] -> B, [[A]] -> A
    - Convert external links [http://... label] -> label
    - Remove tables and table markup
    - Strip remaining HTML tags
    - Remove bold/italic markup and heading markers
    - Keep letters, numbers, whitespace and a small set of punctuation
    - Normalize whitespace and escape newlines back to "\\n" for output
    """

    if not text:
        return ''

    # unescape \n sequences to real newlines
    s = text.replace('\\n', '\n')

    # remove HTML comments
    s = re.sub(r'<!--.*?-->', ' ', s, flags=re.S)

    # remove <ref>...</ref> and self-closing refs
    s = re.sub(r'<ref[^>]*?>.*?</ref>', ' ', s, flags=re.S)
    s = re.sub(r'<ref[^>]*/>', ' ', s)

    # remove tables {| ... |}
    s = re.sub(r'{\|[\s\S]*?\|}', ' ', s)

    # remove file/image and category links entirely
    s = re.sub(r'\[\[(?:File|Image|Kategoriya|Category):[^\]]*\]\]', ' ', s, flags=re.I)

    # iteratively remove templates {{ ... }} (simple nested handling)
    prev = None
    while prev != s:
        prev = s
        s = re.sub(r'\{\{[^{}]*\}\}', ' ', s)

    # replace wiki links [[A|B]] -> B, [[A]] -> A
    s = re.sub(r'\[\[[^\]|]*\|([^\]]+)\]\]', r'\1', s)
    s = re.sub(r'\[\[([^\]]+)\]\]', r'\1', s)

    # external links: [http... label] -> label, [http...] -> ''
    s = re.sub(r'\[https?://[^\s\]]+\s+([^\]]+)\]', r'\1', s)
    s = re.sub(r'\[https?://[^\]]+\]', ' ', s)

    # remove remaining HTML tags
    s = re.sub(r'<[^>]+>', ' ', s)

    # remove bold/italic wiki markup
    s = s.replace("'''", ' ')
    s = s.replace("''", ' ')

    # remove headings markers like ==== heading ====
    s = re.sub(r'^=+\s*(.*?)\s*=+\s*$', r'\1', s, flags=re.M)

    # remove residual braces and brackets
    s = s.replace('{', ' ').replace('}', ' ')
    s = s.replace('[', ' ').replace(']', ' ')

    # Keep letters, digits, whitespace and useful punctuation.
    # 
    # Allowed characters: word characters (unicode letters & digits), whitespace,
    # and punctuation . , ; : ! ? ( ) [ ] " ' – — % - / …
    allowed = r"\w\s\.\,\;\:\!\?\(\)\[\]\"'–—%\-/…"
    s = re.sub(rf"[^{allowed}]+", ' ', s)

    # collapse spaces and normalize newlines to single newline
    s = re.sub(r'[ \t\f\r]+', ' ', s)
    s = re.sub(r'\n{2,}', '\n', s)

    s = s.strip()

    # escape newlines back to literal \n so output remains one TSV line per page
    s = s.replace('\n', '\\n')
    return s


def process_file(in_path: str, out_path: str, limit: int = 0, min_words: int = 10):
    written = 0
    with open(in_path, 'r', encoding='utf-8') as inf, open(out_path, 'w', encoding='utf-8') as outf:
        for line in inf:
            if not line.strip():
                continue
            parts = line.split('\t', 1)
            title = parts[0]
            body = parts[1] if len(parts) > 1 else ''
            cleaned = clean_text(body)

            # Post-process replacements requested by user:
            # replace literal "\\n" with a dot, remove parentheses and specific Hebrew letters
            # replace '\\n' (two-character sequence) with a single dot
            cleaned = cleaned.replace('\\n', '.')

            # remove parentheses
            cleaned = cleaned.replace('(', '').replace(')', '')

            # remove Hebrew letters א מ ן anywhere
            cleaned = re.sub(r'[אמן]', '', cleaned)

            # normalize whitespace after removals
            cleaned = re.sub(r'[ \t\f\r]+', ' ', cleaned).strip()

            # count words (split on whitespace)
            word_count = 0 if not cleaned else len(cleaned.split())
            if word_count < min_words:
                continue

            outf.write(f"{title}\t{cleaned}\n")
            written += 1
            if limit and written >= limit:
                break
    return written


def main():
    parser = argparse.ArgumentParser(description='Clean a Wolof Wikipedia corpus produced by scrap.py')
    parser.add_argument('--in', dest='infile', default='wolof_corpus.txt', help='Input corpus file')
    parser.add_argument('--out', dest='outfile', default='wolof_corpus_clean.txt', help='Output cleaned corpus')
    parser.add_argument('--limit', type=int, default=0, help='Max pages to process (0 = all)')
    parser.add_argument('--min-words', type=int, default=10, help='Minimum words required to keep a line (default 10)')
    args = parser.parse_args()

    written = process_file(args.infile, args.outfile, args.limit, args.min_words)
    print(f"Wrote {written} cleaned pages to {args.outfile}")


if __name__ == '__main__':
    main()
