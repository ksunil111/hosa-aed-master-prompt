"""Word counts for the Samsung Solve for Tomorrow answers (limit: 200 words each).

Usage: python scripts/samsung_words.py   -> prints the count for every ANSWER section and exits 1 if any is over 200.
Plain-language note: it counts words the simple way (split on spaces), which is how most web forms count.
"""
import re
import sys
from pathlib import Path

LIMIT = 200
DIR = Path(__file__).resolve().parent.parent / "deliverables" / "samsung"


def count_words(text):
    """Count words in an answer, ignoring [TEAM-CONFIRM: ...] placeholders."""
    text = re.sub(r"\[TEAM-CONFIRM:[^\]]*\]", "", text)
    return len(text.split())


def answers(md):
    """Return {heading: answer text} for every ANSWER section (Q files) or Q heading (FINAL-ANSWERS.md)."""
    out = {}
    for m in re.finditer(r"^## (ANSWER[^\n]*|Q\d\.[^\n]*)\n(.*?)(?=^## |\Z)", md, flags=re.S | re.M):
        out[m.group(1).strip()] = m.group(2).strip()
    return out


def main():
    bad = 0
    for f in sorted(DIR.glob("*.md")):
        if f.name in ("README.md", "FACTS.md"):
            continue
        for head, body in answers(f.read_text(encoding="utf-8")).items():
            n = count_words(body)
            flag = "OVER LIMIT" if n > LIMIT else "ok"
            bad += n > LIMIT
            print(f"{f.name:18} {head[:40]:42} {n:4} words  {flag}")
    if any("TEAM-CONFIRM:" in f.read_text(encoding="utf-8") for f in DIR.glob("Q*.md")):
        print("note: TEAM-CONFIRM placeholders present (not counted; the team must fill them in).")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
