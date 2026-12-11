"""Load, check and count the HOSA poster v2 text (MISSION.md 5.2, 5.4, 12.3; gates G04, G10, G12).

Plain words: every word on the poster lives in one Markdown file,
deliverables/poster/v2/POSTER-TEXT.md, with one section per poster shape (`## sec:methods`).
Each sentence sits on its own line and ends with its claim id from mission/CLAIMS.md, written as
an HTML comment (`<!-- C-HOSA-012 -->`), so every sentence can be traced to its evidence.
Numbers are never typed: a sentence says `{{community.us.vte_deaths_per_year}}` and this script
puts in that number's display string from mission/NUMBERS.json. A number that does not exist
yet is written `{{pending:some.id}}` and is reported as pending. The script counts the words in
each section against the MISSION.md 12.3 targets and limits. It fails on a missing or unknown
claim id, an unknown number id, a hand-typed number or a banned phrase. BUILD gets the finished
text from load_sections().

    python scripts/poster_text.py            # report (pending numbers allowed while drafting)
    python scripts/poster_text.py --strict   # also fail on pending numbers (use at freeze)
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEXT = ROOT / "deliverables" / "poster" / "v2" / "POSTER-TEXT.md"
NUMBERS = ROOT / "mission" / "NUMBERS.json"
CLAIMS = ROOT / "mission" / "CLAIMS.md"

# MISSION.md 12.3: section -> (target min, target max, hard limit); None = no limit given
TARGETS = {
    "title": (None, None, 100), "subtitle": (None, None, None),
    "sec:abstract": (150, 180, 250), "sec:problem": (70, 90, None),
    "sec:question": (50, 70, None), "sec:methods": (120, 150, 200),
    "sec:results": (110, 140, 200), "sec:conclusions": (90, 120, 200),
    "sec:impact": (40, 60, None), "sec:refs": (None, 100, 100), "sec:acks": (15, 30, None),
}
NO_CLAIM = {"sec:refs"}  # reference entries are sources, not claims
CLAIM_TAG = re.compile(r"\s*<!--\s*(C-HOSA-\d{3})\s*-->\s*$")
PLACEHOLDER = re.compile(r"\{\{(pending:)?([a-z0-9_.]+)\}\}")
REF_MARK = re.compile(r"\[\d+(?:[,–-]\s*\d+)*\]")
DATE = re.compile(r"\b(?:19|20)\d{2}(?:-\d{2}-\d{2})?\b")
NUMBER = re.compile(r"(?<![A-Za-z\d.,])\d+(?:,\d{3})*(?:\.\d+)?(?![A-Za-z\d])")
SMALL_OK = {str(n) for n in range(1, 11)} | {"48", "36"}  # same whitelist as the G10 gate
BANNED = [  # MISSION.md 5.4 banned claims and section 20 hype words (case-insensitive)
    r"detects? pulmonary embolism", r"diagnos(?:e|es|ed|ing|tic)\b", r"clinically validated",
    r"accuracy for PE", r"first ever", r"\bnovel\b", r"no one has done", r"will save",
    r"AI proves", r"the model knows", r"clot detector", r"revolutionary", r"groundbreaking",
    r"cutting-edge", r"game-changing", r"unprecedented",
]


@dataclass
class Line:
    section: str
    raw: str
    text: str = ""                       # rendered: numbers filled in, claim tag removed
    claim: str | None = None
    pending: list[str] = field(default_factory=list)


def _numbers(path: Path = NUMBERS) -> dict[str, str]:
    data = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    return {e["id"]: e["display"] for e in data.get("numbers", [])}


def _claim_ids(path: Path = CLAIMS) -> set[str]:
    return set(re.findall(r"^\|\s*(C-HOSA-\d{3})\s*\|", Path(path).read_text(encoding="utf-8"),
                          flags=re.M))


def parse(path: Path = TEXT) -> list[Line]:
    """Content lines per section. Skips blank lines, notes (`>`) and the text before `## title`."""
    lines, section = [], None
    for raw in Path(path).read_text(encoding="utf-8").splitlines():
        if raw.startswith("## "):
            section = raw[3:].strip()
        elif section and raw.strip() and not raw.lstrip().startswith(">"):
            lines.append(Line(section, raw.strip()))
    return lines


def render(lines: list[Line], numbers: dict[str, str]) -> list[str]:
    """Fill in numbers and strip claim tags. Returns the list of problems found."""
    errors = []
    for ln in lines:
        tag = CLAIM_TAG.search(ln.raw)
        ln.claim = tag.group(1) if tag else None
        body = CLAIM_TAG.sub("", ln.raw)

        def fill(m, ln=ln):
            if m.group(1):
                ln.pending.append(m.group(2))
                return f"[PENDING {m.group(2)}]"
            if m.group(2) not in numbers:
                errors.append(f"{ln.section}: unknown NUMBERS id {m.group(2)}")
                return "[UNKNOWN]"
            return numbers[m.group(2)]

        ln.text = PLACEHOLDER.sub(fill, body)
        if ln.section in NO_CLAIM:
            continue
        typed = REF_MARK.sub(" ", DATE.sub(" ", PLACEHOLDER.sub(" ", body)))
        for m in NUMBER.finditer(typed):
            if m.group() not in SMALL_OK:
                errors.append(f"{ln.section}: hand-typed number {m.group()!r} (use a NUMBERS id)")
    return errors


def words(text: str) -> int:
    return len(text.split())


def check(path: Path = TEXT, numbers_path: Path = NUMBERS, claims_path: Path = CLAIMS,
          strict: bool = False) -> tuple[list[str], dict[str, int], list[Line]]:
    """(errors, words per section, lines). Errors fail the check; pending fails only if strict."""
    lines = parse(path)
    errors = render(lines, _numbers(numbers_path))
    known = _claim_ids(claims_path)
    counts: dict[str, int] = {}
    for ln in lines:
        counts[ln.section] = counts.get(ln.section, 0) + words(ln.text)
        if ln.section not in TARGETS:
            errors.append(f"unknown section {ln.section!r}")
        if ln.section not in NO_CLAIM:
            if not ln.claim:
                errors.append(f"{ln.section}: line without a claim id: {ln.text[:50]!r}")
            elif ln.claim not in known:
                errors.append(f"{ln.section}: {ln.claim} has no row in mission/CLAIMS.md")
        for pattern in BANNED:
            if re.search(pattern, ln.text, flags=re.I):
                errors.append(f"{ln.section}: banned phrase /{pattern}/ in {ln.text[:50]!r}")
        if strict and ln.pending:
            errors.append(f"{ln.section}: pending numbers {', '.join(ln.pending)}")
    for section, count in counts.items():
        limit = TARGETS.get(section, (None, None, None))[2]
        if limit is not None and count > limit:
            errors.append(f"{section}: {count} words is over the HOSA limit of {limit}")
    return errors, counts, lines


def load_sections(path: Path = TEXT, strict: bool = True) -> dict[str, list[str]]:
    """Finished text per section for BUILD. Raises ValueError if any check fails."""
    errors, _, lines = check(path, strict=strict)
    if errors:
        raise ValueError("poster text check failed:\n  " + "\n  ".join(errors))
    out: dict[str, list[str]] = {}
    for ln in lines:
        out.setdefault(ln.section, []).append(ln.text)
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--strict", action="store_true", help="fail on pending numbers too")
    args = parser.parse_args()
    errors, counts, lines = check(strict=args.strict)
    print(f"{'section':<18}{'words':>6}  target    limit")
    for section, (lo, hi, limit) in TARGETS.items():
        n = counts.get(section, 0)
        target = f"{lo}-{hi}" if lo is not None else (f"<= {hi}" if hi else "-")
        flag = "  over target" if hi is not None and n > hi else ""
        print(f"{section:<18}{n:>6}  {target:<9} {limit if limit else '-'}{flag}")
    pending = sorted({p for ln in lines for p in ln.pending})
    print(f"\npending numbers ({len(pending)}): {', '.join(pending) or 'none'}")
    for error in errors:
        print(f"ERROR {error}")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
