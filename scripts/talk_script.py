"""Check the HOSA Round Two talk script (M-55) the way the poster gates check the poster.

Plain words: the five-minute talk is a deliverable with the same rules as the poster. It must fit
five minutes, every member must speak, every number must come from `mission/NUMBERS.json`, every
figure it points at must exist in `mission/FIGURES.md`, and it must not use the language MISSION.md
5.4 bans. This script fails the build when any of that is wrong, so a rehearsal never discovers a
problem the repository could have caught.

Run:  python scripts/talk_script.py
      python scripts/talk_script.py --file <script.md> --freeze
      python scripts/talk_script.py --json

Exit code 0 = pass. `--freeze` additionally requires that no `[PENDING: ...]` slot is left in the
script (results that M-21..M-24 have not produced yet) and that every `[claim:...]` id is already in
`mission/CLAIMS.md`, so the frozen talk cannot outrun the frozen evidence.

Format this reads (see deliverables/poster/ROUND2-TALK-SCRIPT.md v2 for the real file):
  ## Part 2 - How we built and modeled it (1:10 - 2:40, Member B)
  > **[1:10 | point at the hero (F01)]**
  > "Spoken text. A number looks like {{model.signal.rp_ppm_per_beat.3cm}}."
Numbers are `{{numbers.id}}`, figures are `[FIG F04]`, claims are `[claim:C-HOSA-012]`, pending
results are `[PENDING: stress-cohort AUC]`. Cue lines (`> **[ ... ]**`) are stage directions and are
not spoken or counted.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SCRIPT = ROOT / "deliverables" / "poster" / "ROUND2-TALK-SCRIPT.md"
NUMBERS = ROOT / "mission" / "NUMBERS.json"
FIGURES = ROOT / "mission" / "FIGURES.md"
CLAIMS = ROOT / "mission" / "CLAIMS.md"

TOTAL_S = 300.0            # HOSA Round Two prepared presentation: 5 minutes
WPM = 140.0                # MISSION.md 12.6 timing drill (about 140 words per minute)
SLOT_SLACK = 0.05          # cue lines and handoffs need a little room inside each slot
MIN_PART_SHARE = 0.50      # every member must carry a real share, not a token line

PART_RE = re.compile(
    r"^##\s+Part\s+(\d)\s*[-\u2013\u2014:]\s*.+?"
    r"\(\s*(\d+):(\d{2})\s*[-\u2013\u2014]\s*(\d+):(\d{2})\s*,\s*Member\s+([A-D])\s*\)\s*$",
    re.M,
)
NUMBER_RE = re.compile(r"\{\{\s*([a-z0-9_.]+)\s*\}\}")
FIG_RE = re.compile(r"\[FIG\s+(F\d{2})\]")
CLAIM_RE = re.compile(r"\[claim:\s*([A-Za-z]+-[A-Za-z]+-\d{3})\s*\]")
PENDING_RE = re.compile(r"\[PENDING:\s*([^\]]+?)\s*\]")
WORD_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9.,%/'’\-]*")
CUE_RE = re.compile(r"^\*\*\[.*\]\*\*\s*$")
INLINE_CUE_RE = re.compile(r"\[[^\]]*\]")

BANNED = [
    # MISSION.md 5.4
    "detects pulmonary embolism", "diagnoses", "clinically validated", "accuracy for pe",
    "first ever", "novel", "no one has done this", "will save", "ai proves", "the model knows",
    "clot detector",
    # MISSION.md 20 hype words
    "revolutionary", "groundbreaking", "cutting-edge", "game-changing", "unprecedented",
]


@dataclass
class Part:
    number: int
    start_s: float
    end_s: float
    member: str
    spoken: list[str] = field(default_factory=list)

    @property
    def slot_s(self) -> float:
        return self.end_s - self.start_s

    @property
    def words(self) -> int:
        return len(WORD_RE.findall(" ".join(self.spoken)))

    @property
    def spoken_s(self) -> float:
        return self.words / WPM * 60.0


def parse_clock(minutes: str, seconds: str) -> float:
    return int(minutes) * 60.0 + int(seconds)


def spoken_lines(body: str) -> list[str]:
    """Quoted (`>`) lines that are not pure stage directions, with inline cues removed."""
    out = []
    for line in body.splitlines():
        line = line.strip()
        if not line.startswith(">"):
            continue
        text = line.lstrip("> ").strip()
        if CUE_RE.match(text):
            continue
        text = INLINE_CUE_RE.sub(" ", text)
        text = text.replace("**", "").replace("*", "").replace("`", "")
        text = re.sub(r'^["\u201c]|["\u201d]$', "", text.strip())
        if text.strip():
            out.append(text.strip())
    return out


def parts_of(text: str) -> list[Part]:
    matches = list(PART_RE.finditer(text))
    parts = []
    for i, m in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        part = Part(
            number=int(m.group(1)),
            start_s=parse_clock(m.group(2), m.group(3)),
            end_s=parse_clock(m.group(4), m.group(5)),
            member=m.group(6),
        )
        part.spoken = spoken_lines(text[m.end():end])
        parts.append(part)
    return parts


def load_number_ids(path: Path) -> set[str]:
    data = json.loads(path.read_text(encoding="utf-8"))
    return {e["id"] for e in data["numbers"]}


def load_figure_ids(path: Path) -> set[str]:
    text = path.read_text(encoding="utf-8")
    return set(re.findall(r"^\|\s*(F\d{2})\s*\|", text, re.M))


def load_claim_ids(path: Path) -> set[str]:
    if not path.is_file():
        return set()
    return set(re.findall(r"^\|\s*(C-[A-Z]+-\d{3})\s*\|", path.read_text(encoding="utf-8"), re.M))


def check(script_path: Path = DEFAULT_SCRIPT, freeze: bool = False,
          numbers_path: Path = NUMBERS, figures_path: Path = FIGURES,
          claims_path: Path = CLAIMS) -> tuple[list[str], list[str], list[Part]]:
    """Return (fails, warnings, parts). Plain function so tests can point it at fixtures."""
    fails: list[str] = []
    warns: list[str] = []
    text = script_path.read_text(encoding="utf-8")
    parts = parts_of(text)

    if len(parts) < 2:
        fails.append("no `## Part n - ... (m:ss - m:ss, Member X)` headings found; the talk cannot be timed")
        return fails, warns, parts

    # 1. The parts must cover 0:00 -> 5:00 with no gap and no overlap.
    ordered = sorted(parts, key=lambda p: p.start_s)
    if ordered[0].start_s != 0.0:
        fails.append(f"Part {ordered[0].number} starts at {ordered[0].start_s:.0f} s, not 0 s")
    for a, b in zip(ordered, ordered[1:]):
        if abs(a.end_s - b.start_s) > 1.0:
            fails.append(
                f"Part {a.number} ends at {a.end_s:.0f} s but Part {b.number} starts at "
                f"{b.start_s:.0f} s: a gap or overlap in the five minutes"
            )
    if abs(ordered[-1].end_s - TOTAL_S) > 1.0:
        fails.append(f"the last part ends at {ordered[-1].end_s:.0f} s, not the 300 s limit")

    # 2. Every member speaks once, with a real share (HOSA: all members active).
    members = [p.member for p in ordered]
    for member in "ABCD":
        if members.count(member) != 1:
            fails.append(f"Member {member} has {members.count(member)} speaking parts; exactly one is required")
    for p in ordered:
        if p.slot_s and p.spoken_s > p.slot_s * (1.0 + SLOT_SLACK):
            fails.append(
                f"Part {p.number} (Member {p.member}) is {p.words} spoken words = {p.spoken_s:.0f} s at "
                f"{WPM:.0f} wpm, over its {p.slot_s:.0f} s slot"
            )
        elif p.slot_s and p.spoken_s > p.slot_s * 0.90:
            warns.append(f"Part {p.number} fills {p.spoken_s / p.slot_s:.0%} of its slot; little room for pauses")
        if p.slot_s and p.spoken_s < p.slot_s * MIN_PART_SHARE:
            fails.append(
                f"Part {p.number} (Member {p.member}) is only {p.spoken_s:.0f} s spoken in a "
                f"{p.slot_s:.0f} s slot; that is not an active role"
            )
        if not p.spoken:
            fails.append(f"Part {p.number} has no quoted (`>`) spoken text")

    total_s = sum(p.spoken_s for p in ordered)
    if total_s > TOTAL_S:
        fails.append(f"the spoken text needs {total_s:.0f} s at {WPM:.0f} wpm, over the 300 s limit")

    # 3. Numbers, figures, claims and pending slots.
    number_ids = load_number_ids(numbers_path) if numbers_path.is_file() else set()
    figure_ids = load_figure_ids(figures_path) if figures_path.is_file() else set()
    claim_ids = load_claim_ids(claims_path)
    pending = []
    for m in NUMBER_RE.finditer(text):
        if m.group(1) not in number_ids:
            fails.append(
                f"unknown NUMBERS.json id `{m.group(1)}`; add it via scripts/build_numbers.py "
                f"(or make the sentence a [PENDING: ...] slot)"
            )
    for m in FIG_RE.finditer(text):
        if m.group(1) not in figure_ids:
            fails.append(f"figure `{m.group(1)}` is not registered in mission/FIGURES.md")
    claim_refs = CLAIM_RE.findall(text)
    if freeze:
        for claim in claim_refs:
            if claim not in claim_ids:
                fails.append(f"claim `{claim}` is not in mission/CLAIMS.md; it cannot be spoken at freeze")
    pending = [p.strip() for p in PENDING_RE.findall(text)]
    if freeze and pending:
        fails.append(f"{len(pending)} [PENDING: ...] slot(s) remain; the frozen talk must use real numbers")
    elif pending:
        warns.append(
            f"{len(pending)} pending result slot(s) (fine before the ML/twin results land; "
            f"`--freeze` fails while any remain): " + "; ".join(sorted(set(pending)))
        )

    # 4. Language rules (MISSION.md 5.4 and 20).
    lower = text.lower()
    for phrase in BANNED:
        if phrase in lower:
            fails.append(f"banned phrase in the talk: `{phrase}`")

    # 5. Member labels only; no names, no residuals of the v1 three-member plan.
    if re.search(r"\bMember\s+[1-4]\b", text):
        fails.append("use Member A-D, not Member 1-4 (privacy and the four-member split)")
    if not re.search(r"\bfive[- ]minute|5:00\b", text, re.I):
        fails.append("the script does not state the five-minute (5:00) limit")
    return fails, warns, parts


def report(parts: list[Part]) -> str:
    rows = ["PART  MEMBER  SLOT(s)  WORDS  SPOKEN(s)  FIT"]
    for p in sorted(parts, key=lambda x: x.start_s):
        fit = "over" if p.spoken_s > p.slot_s else f"{p.spoken_s / p.slot_s:.0%} of slot"
        rows.append(
            f"{p.number:>4}  {p.member:>6}  {p.slot_s:>7.0f}  {p.words:>5}  "
            f"{p.spoken_s:>9.0f}  {fit}"
        )
    total_words = sum(p.words for p in parts)
    total_s = sum(p.spoken_s for p in parts)
    rows.append(
        f"  TOTAL         {TOTAL_S:>7.0f}  {total_words:>5}  {total_s:>9.0f}  "
        f"{total_s / TOTAL_S:.0%} of 5:00 at {WPM:.0f} wpm"
    )
    return "\n".join(rows)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--file", type=Path, default=DEFAULT_SCRIPT)
    ap.add_argument("--freeze", action="store_true", help="also require real numbers, no PENDING slots")
    ap.add_argument("--json", action="store_true", help="machine-readable result")
    args = ap.parse_args(argv)

    if not args.file.is_file():
        print(f"FAIL: no talk script at {args.file}")
        return 1
    fails, warns, parts = check(args.file, freeze=args.freeze)
    if args.json:
        print(json.dumps({"fails": fails, "warnings": warns,
                          "total_words": sum(p.words for p in parts),
                          "total_seconds_140wpm": round(sum(p.spoken_s for p in parts), 1)}, indent=2))
    else:
        print(report(parts))
        for w in warns:
            print(f"  WARN {w}")
        if fails:
            print(f"TALK SCRIPT FAILED ({len(fails)}):")
            for f in fails:
                print(f"  FAIL {f}")
            return 1
        print("TALK SCRIPT PASSED" + (" (freeze gate)" if args.freeze else ""))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
