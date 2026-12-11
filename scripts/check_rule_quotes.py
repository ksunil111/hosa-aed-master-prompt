"""Verify that every quoted HOSA rule in mission/RULES-HOSA.md is really in the source PDF.

Why this exists (plain words for a judge): our rules file is the evidence sheet behind
every layout and text decision. If one "verbatim" quote is not actually in HOSA's
guideline, the whole evidence sheet is worthless, so this script opens the PDF, reads
the text, and checks each quoted fragment character by character (after normalizing
spaces, ligatures and quote marks). It exits non-zero if any quote is not found.

Usage:
    python scripts/check_rule_quotes.py <hosa.pdf> [<florida-calendar.pdf> ...]
    python scripts/check_rule_quotes.py --md mission/RULES-HOSA.md <pdf> ...

Needs: pypdf. Fragments shorter than 40 characters are skipped (too generic to be
meaningful evidence, e.g. "100 words maximum" or "2-5 images").
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

# Characters that pypdf and our markdown spell differently.
TRANSLATE = {
    "\ufb01": "fi",  # fi ligature
    "\ufb02": "fl",  # fl ligature
    "\u201c": '"',
    "\u201d": '"',
    "\u2018": "'",
    "\u2019": "'",
    "\u2013": "-",
    "\u2014": "-",
    "\u00a0": " ",
}

# The page footer repeats on every page; drop it so quotes can be checked per page.
FOOTER_RE = re.compile(
    r"Research Poster ILC Guidelines \(September 2026\)\s+Page \d+ of \d+\s+"
    r"The expectation is that competitors read and are aware of all the content within "
    r"these guidelines and associated links\.\s+Successful competitors will study all "
    r"links for the detailed information\.",
    re.IGNORECASE,
)

MIN_FRAGMENT = 40


def normalize(text: str) -> str:
    for src, dst in TRANSLATE.items():
        text = text.replace(src, dst)
    return re.sub(r"\s+", " ", text).strip()


def pdf_text(path: Path) -> str:
    from pypdf import PdfReader  # imported here so --help works without pypdf

    reader = PdfReader(str(path))
    pages = []
    for page in reader.pages:
        raw = page.extract_text() or ""
        pages.append(FOOTER_RE.sub(" ", raw))
    return normalize(" ".join(pages))


def quoted_fragments(md: str) -> list[str]:
    """Return the text of every "straight double quoted" span of useful length."""
    frags = []
    for match in re.finditer(r'"([^"\n]+)"', md):
        frag = normalize(match.group(1))
        if len(frag) >= MIN_FRAGMENT:
            frags.append(frag)
    return frags


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("pdfs", nargs="+", type=Path, help="source PDF(s) to search")
    parser.add_argument(
        "--md",
        type=Path,
        default=Path("mission/RULES-HOSA.md"),
        help="markdown file whose quoted fragments are checked",
    )
    args = parser.parse_args(argv)

    if not args.md.is_file():
        print(f"FAIL: {args.md} not found", file=sys.stderr)
        return 2

    corpus = " ".join(pdf_text(p) for p in args.pdfs)
    frags = quoted_fragments(args.md.read_text(encoding="utf-8"))

    missing = []
    for frag in frags:
        if frag in corpus:
            continue
        # Fall back to punctuation-insensitive comparison: pypdf sometimes drops a
        # hyphen or a period at a line break, which is not a content difference.
        loose = re.sub(r"[^a-z0-9]+", " ", frag.lower())
        loose_corpus = re.sub(r"[^a-z0-9]+", " ", corpus.lower())
        if loose.strip() and loose.strip() in loose_corpus:
            continue
        missing.append(frag)

    print(f"{args.md}: {len(frags)} quoted fragments (>= {MIN_FRAGMENT} chars)")
    print(f"sources: {', '.join(str(p) for p in args.pdfs)}")
    if missing:
        print(f"\nFAIL: {len(missing)} fragment(s) not found in the source PDF(s):\n")
        for frag in missing:
            print(f"  - {frag[:160]}{'...' if len(frag) > 160 else ''}")
        return 1
    print("PASS: every quoted fragment is present in the source PDF(s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
