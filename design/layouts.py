"""Three poster layout directions for the M-03 layout vote (MISSION.md 10.5, 12.4, 15.4).

Plain words: before the real poster is built, the Art Director draws three different ways to
arrange it on the same 48 x 36 in grid (12 columns, 1 in margins, 0.5 in gutters). Each direction
is a list of named boxes in inches, with the shape names that BUILD and QA use (sec:abstract,
fig:F04, ...). This script checks every box against the grid rules, measures how many words each
text box can really hold at the token font sizes (design/textfit.py with the real fonts),
estimates the breathing space, and draws a low-fidelity preview. Figures are placeholders and
body text is drawn as grey bars, so nothing in a preview is a result. The team lead picks one
direction; BUILD then reads its boxes from DIRECTIONS.

    python design/layouts.py           # checks, word report and previews -> design/layouts/
    python design/layouts.py --check   # grid checks only (no fonts needed)
"""

from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from design import textfit as tf  # noqa: E402
from design import vascera_style as vs  # noqa: E402

OUT = Path(__file__).resolve().parent / "layouts"
TOK = vs.load_tokens()
G, SIZE = TOK["poster_in"], TOK["size_pt"]
TOL = 0.05          # G07: edges within 0.05 in of a grid line
LEADING_EM = 1.2    # line spacing = 1.2 x the point size (MISSION.md 10.4: 1.15-1.25)
HEADER_GAP = 0.2    # in, between a section header and its body text
REQUIRED = ("title", "sec:abstract", "sec:methods", "sec:results", "sec:conclusions",
            "sec:refs", "sec:acks")  # HOSA sections (MISSION.md 12.1)
TITLE = "Can a Mattress Pad Hear a Lung Lose Its Pulse?"  # STORY proposal (#135), not decided
SUBTITLE = ("A bench and simulation study of contactless pulmonary embolism early warning for "
            "bed-bound patients in Tampa Bay")
ID_SLOTS = (("Team", "[TEAM NAMES]"), ("Division", "[DIVISION]"), ("Chapter", "[CHAPTER #]"),
            ("School", "[SCHOOL]"), ("Association", "[FLORIDA HOSA]"))
# Only used to measure how many words fit (realistic word lengths); never drawn as text.
SAMPLE = ("A pulmonary embolism is a clot that blocks blood flow to part of the lung. Patients "
          "who stay in bed for a long time are at higher risk, and the clot can stay silent "
          "until it is serious. A thin pad of magnetic coils lies under the sheet and watches "
          "the heartbeat pulse in each lung region. When a region still moves with breathing "
          "but loses its pulse, the pad raises an early warning so the care team can decide "
          "whether to order a scan. We tested the sensor on the bench and in a physics "
          "simulation of virtual patients, and we used machine learning to find where it works "
          "and where it does not yet.").split()


def col_x(c: int) -> float:
    """Left edge (in) of grid column c (1-12)."""
    return G["margin"] + (c - 1) * (G["col_w"] + G["gutter"])


def span(c0: int, c1: int) -> tuple[float, float]:
    """(x, width) in inches of the columns c0..c1."""
    return col_x(c0), col_x(c1) + G["col_w"] - col_x(c0)


@dataclass(frozen=True)
class Box:
    name: str
    kind: str        # title subtitle idstrip brand legend ribbon section header figure stat
    x: float
    y: float
    w: float
    h: float
    title: str = ""
    target: tuple[int, int] | None = None   # body-word target (MISSION.md 12.3)
    body_pt: float = SIZE["body"]
    header_pt: float = SIZE["section"]
    evidence: str = ""
    hosa_image: bool = False                # counts toward HOSA's 2-5 images
    on: str = ""                            # box this one may overlap (sits on top of)


def bx(name: str, kind: str, c0: int, c1: int, y0: float, y1: float, **kw) -> Box:
    x, w = span(c0, c1)
    return Box(name, kind, x, y0, w, round(y1 - y0, 4), **kw)


@dataclass(frozen=True)
class Direction:
    key: str
    name: str
    theme: str
    idea: str
    panels: bool     # tinted panels (noir) or hairline rules on paper (editorial)
    pad: float       # in, text inset inside a section
    boxes: tuple[Box, ...]

    def box(self, name: str) -> Box:
        return next(b for b in self.boxes if b.name == name)


def _masthead() -> list[Box]:
    """Title (1 line at 112 pt), subtitle (1 line at 46 pt), identifier strip, brand, chip key."""
    return [bx("title", "title", 1, 9, 1.0, 3.25), bx("subtitle", "subtitle", 1, 9, 3.25, 4.25),
            bx("idstrip", "idstrip", 1, 9, 4.5, 5.25), bx("brand", "brand", 10, 12, 1.0, 3.0),
            bx("legend", "legend", 10, 12, 3.25, 5.25), bx("ribbon", "ribbon", 1, 12, 5.5, 6.25)]


def _fig(fid, c0, c1, y0, y1, title, evidence, hosa=True, **kw):
    return bx(f"fig:{fid}", "figure", c0, c1, y0, y1, title=title, evidence=evidence,
              hosa_image=hosa, **kw)


REF_PT = SIZE["reference"]
MINOR_HEADER_PT = 48  # References and Acknowledgements headers (HOSA heading floor, G03)
SECTIONS = {  # name -> (header, 12.3 target words)
    "abstract": ("Abstract", (150, 180)), "problem": ("01  The Problem at Home", (70, 90)),
    "question": ("02  Research Question", (50, 70)), "methods": ("03  Methods", (120, 150)),
    "results": ("04  Results", None), "conclusions": ("05  Conclusions", (90, 120)),
    "impact": ("06  Tampa Bay Impact", (40, 60)), "refs": ("References", (60, 100)),
    "acks": ("Acknowledgements", (15, 30)),
}


def S(key, c0, c1, y0, y1, **kw):
    """A section box: header (index + words) and body text with a word target."""
    header, target = SECTIONS[key]
    target = kw.pop("target", target)
    minor = key in ("refs", "acks")
    return bx(f"sec:{key}", "header" if target is None else "section", c0, c1, y0, y1,
              title=kw.pop("title", header), target=target,
              body_pt=REF_PT if minor else SIZE["body"],
              header_pt=MINOR_HEADER_PT if minor else SIZE["section"], **kw)


F01 = "F01 The invisible pulse (hero)"
DIRECTIONS = {
    "A": Direction("A", "Signal Noir", "noir",
                   "MISSION.md 12.4 blueprint: dark, luminous, hero in the centre, problem on the "
                   "left, meaning on the right; the pulse ribbon flatlines over the results.",
                   True, 0.35, tuple(_masthead() + [
                       S("abstract", 1, 3, 6.5, 14.75), S("problem", 1, 3, 15.25, 20.0),
                       bx("stat:problem", "stat", 1, 3, 20.25, 23.25, evidence="PUBLIC DATA"),
                       S("question", 1, 3, 23.75, 27.75), S("methods", 1, 3, 28.25, 35.0),
                       _fig("F01", 4, 9, 6.5, 17.5, F01, "CONCEPT"),
                       S("results", 4, 9, 18.0, 19.25),
                       _fig("F04", 4, 6, 19.5, 28.75, "F04 Detectability Atlas", "SIMULATED"),
                       _fig("F07", 7, 9, 19.5, 28.75, "F07 Alarm budget", "SIMULATED"),
                       _fig("F12", 4, 9, 29.25, 35.0, "F12 + F18 mini: what our bench sensor "
                            "measured; go/no-go tests pending", "MEASURED"),
                       S("conclusions", 10, 12, 6.5, 13.25),
                       S("impact", 10, 12, 13.75, 17.5),
                       _fig("F13", 10, 12, 17.75, 23.0, "F13 Our community", "PUBLIC DATA"),
                       bx("stat:impact", "stat", 10, 12, 23.25, 26.25, evidence="PROJECTED"),
                       S("refs", 10, 12, 26.75, 31.75), S("acks", 10, 12, 32.25, 35.0)])),
    "B": Direction("B", "Clinical Editorial", "paper",
                   "Light journal-style page: four equal 3-column bands read top to bottom, "
                   "hairline rules instead of panels, a full band for results, more white space.",
                   False, 0.1, tuple(_masthead() + [
                       S("abstract", 1, 3, 6.5, 15.75), S("problem", 1, 3, 16.25, 22.25),
                       bx("stat:problem", "stat", 1, 3, 22.5, 25.5, evidence="PUBLIC DATA"),
                       S("question", 1, 3, 26.0, 30.75),
                       _fig("F01", 4, 6, 6.5, 17.0, F01, "CONCEPT"),
                       S("methods", 4, 6, 17.5, 26.25),
                       _fig("F12", 4, 6, 26.75, 35.0, "F12 What our bench sensor measured",
                            "MEASURED"),
                       S("results", 7, 9, 6.5, 10.75, target=(60, 90)),
                       _fig("F04", 7, 9, 11.25, 23.0, "F04 Detectability Atlas", "SIMULATED"),
                       _fig("F07", 7, 9, 23.5, 35.0, "F07 Alarm budget", "SIMULATED"),
                       S("conclusions", 10, 12, 6.5, 13.5),
                       S("impact", 10, 12, 14.0, 17.25),
                       _fig("F13", 10, 12, 17.5, 23.5, "F13 Our community", "PUBLIC DATA"),
                       bx("stat:impact", "stat", 10, 12, 23.75, 26.75, evidence="PROJECTED"),
                       S("refs", 10, 12, 27.25, 32.25), S("acks", 10, 12, 32.5, 35.0)])),
    "C": Direction("C", "Giant Hero", "noir",
                   "The hero fills about 40% of the poster; results and community tiles orbit "
                   "it. Fewest words: one text column on the left, conclusions bottom right.",
                   True, 0.35, tuple(_masthead() + [
                       S("abstract", 1, 3, 6.5, 14.25, target=(110, 150)),
                       S("problem", 1, 3, 14.75, 20.25, title="01  Problem and Question",
                         target=(80, 120)),
                       S("methods", 1, 3, 20.75, 27.25, target=(90, 120)),
                       S("refs", 1, 3, 27.75, 31.75), S("acks", 1, 3, 32.25, 35.0),
                       _fig("F01", 4, 12, 6.5, 26.0, F01, "CONCEPT"),
                       bx("stat:impact", "stat", 10, 12, 7.0, 10.0, evidence="PROJECTED",
                          on="fig:F01"),
                       _fig("F12", 10, 12, 19.75, 25.5, "F12 What our bench sensor measured",
                            "MEASURED", on="fig:F01"),
                       S("results", 4, 9, 26.5, 27.75),
                       _fig("F04", 4, 6, 28.0, 35.0, "F04 Detectability Atlas", "SIMULATED"),
                       _fig("F07", 7, 9, 28.0, 35.0, "F07 Alarm budget", "SIMULATED"),
                       S("conclusions", 10, 12, 26.5, 35.0, target=(90, 130))])),
}


# ---------------------------------------------------------------- grid checks (no fonts needed)
def _on_grid(value: float, lines) -> bool:
    return any(abs(value - line) <= TOL for line in lines)


def _overlap(a: Box, b: Box) -> float:
    dx = min(a.x + a.w, b.x + b.w) - max(a.x, b.x)
    dy = min(a.y + a.h, b.y + b.h) - max(a.y, b.y)
    return dx * dy if dx > 1e-6 and dy > 1e-6 else 0.0


def problems(d: Direction) -> list[str]:
    """Rule breaks in one direction: margins (G06), grid (G07), overlaps, sections, images."""
    out: list[str] = []
    m, w, h = G["margin"], G["w"], G["h"]
    lefts = [col_x(c) for c in range(1, 13)]
    rights = [col_x(c) + G["col_w"] for c in range(1, 13)]
    names = [b.name for b in d.boxes]
    out += [f"duplicate name {n}" for n in sorted(set(names)) if names.count(n) > 1]
    for b in d.boxes:
        if b.x < m - 1e-6 or b.y < m - 1e-6 or b.x + b.w > w - m + 1e-6 or b.y + b.h > h - m + 1e-6:
            out.append(f"{b.name} enters the {m} in margin")
        if not (_on_grid(b.x, lefts) and _on_grid(b.x + b.w, rights)):
            out.append(f"{b.name} x edges are off the column grid")
        step = G["baseline"]
        if not all(abs(v - round(v / step) * step) <= TOL for v in (b.y, b.y + b.h)):
            out.append(f"{b.name} y edges are off the {G['baseline']} in baseline")
        if b.h <= 0:
            out.append(f"{b.name} has no height")
    for i, a in enumerate(d.boxes):
        for b in d.boxes[i + 1:]:
            if _overlap(a, b) and a.on != b.name and b.on != a.name:
                out.append(f"{a.name} overlaps {b.name}")
    out += [f"missing HOSA section {n}" for n in REQUIRED if n not in names]
    images = sum(b.hosa_image for b in d.boxes)
    if not 2 <= images <= 5:
        out.append(f"{images} HOSA images (rule: 2-5)")
    return out


# ---------------------------------------------------------------- word capacity (needs the fonts)
def _spacing(family: str, size: float, bold: bool = False) -> float:
    """PowerPoint line-spacing multiple that gives LEADING_EM for this font."""
    path, variation = tf.font_for(family, bold)
    font = tf.load_font(str(path), float(size), variation)
    return LEADING_EM * size / (tf.line_height_px(font) / tf.PX_PER_PT)


def header_height(b: Box) -> float:
    if not b.title:
        return 0.0
    return LEADING_EM * b.header_pt / 72 + HEADER_GAP


MONO_EM = 0.55  # Consolas advance width per character, in em
CHIP_PAD = TOK["figure"]["chip_pad_in"]
CHIP_H = TOK["figure"]["chip_height_in"]


def id_slots(b: Box) -> list[tuple[float, str, str, float]]:
    """(x, label, placeholder, ink width in) for the five identifier slots (MISSION.md 5.5)."""
    step = b.w / len(ID_SLOTS)
    return [(b.x + i * step, label, value, max(len(label), len(value)) * MONO_EM * 24 / 72)
            for i, (label, value) in enumerate(ID_SLOTS)]


def legend_chips(b: Box) -> list[tuple[float, float, str, float]]:
    """(x, y, evidence class, chip width in) for the 6-chip evidence key, 3 per row."""
    out = []
    for i, name in enumerate(TOK["evidence_chip"]):
        width = (len(name) + 2) * MONO_EM * SIZE["chip"] / 72 + 2 * CHIP_PAD
        out.append((b.x + (i % 3) * b.w / 3, b.y + 0.25 + (i // 3) * (CHIP_H + 0.5), name, width))
    return out


def ink_rects(b: Box) -> list[tuple[float, float, float, float]]:
    """Where a masthead item really puts ink (the rest of its box stays background)."""
    if b.kind == "idstrip":
        return [(x, b.y, w, b.h) for x, _, _, w in id_slots(b)]
    if b.kind == "legend":
        return [(x, y, w, CHIP_H) for x, y, _, w in legend_chips(b)]
    if b.kind == "brand":
        return [(b.x, b.y, b.h, b.h), (b.x + b.h + 0.3, b.y + 0.4, 7.5, 1.2)]
    return [(b.x, b.y, b.w, b.h)]


def text_area(b: Box, d: Direction) -> tuple[float, float]:
    """(width, height) in inches left for body text inside a section box."""
    return b.w - 2 * d.pad, b.h - 2 * d.pad - header_height(b)


def body_fit(b: Box, d: Direction, words: int) -> tf.Fit:
    text = " ".join(SAMPLE[i % len(SAMPLE)] for i in range(words))
    return tf.measure(text, "Segoe UI", b.body_pt, text_area(b, d)[0],
                      line_spacing=_spacing("Segoe UI", b.body_pt), inset_lr_in=0, inset_tb_in=0)


@lru_cache(maxsize=None)
def capacity(b: Box, d: Direction) -> int:
    """Most body words that fit the box at its token size, keeping textfit's 5% slack."""
    room = text_area(b, d)[1]
    lo, hi = 0, 400
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if mid and body_fit(b, d, mid).height_in * (1 + tf.SLACK) <= room + 1e-9:
            lo = mid
        else:
            hi = mid - 1
    return lo


def title_fit(b: Box, text: str, size: float, bold: bool) -> tf.Fit:
    return tf.measure(text, "Bahnschrift", size, b.w, bold=bold,
                      line_spacing=_spacing("Bahnschrift", size, bold))


def text_len_in(text: str, family: str, pt: float, bold: bool = False) -> float:
    """Width of one line of text in inches, measured with the real font."""
    path, variation = tf.font_for(family, bold)
    return tf.load_font(str(path), float(pt), variation).getlength(text) / tf.PX_PER_PT / 72


def header_parts(b: Box) -> tuple[str, str]:
    """('01', 'The Problem at Home'): mono index in Consolas, words in Bahnschrift (10.4)."""
    index, _, words = b.title.partition("  ")
    return (index, words) if index.isdigit() else ("", b.title)


def header_width(b: Box) -> float:
    index, words = header_parts(b)
    lead = text_len_in(index + "  ", "Consolas", b.header_pt) if index else 0.0
    return lead + text_len_in(words, "Bahnschrift", b.header_pt, bold=True)


def text_problems(d: Direction) -> list[str]:
    """Text that would not fit at the token sizes (needs the fonts)."""
    out = []
    for b in d.boxes:
        if b.kind in ("section", "header") and b.title and header_width(b) > b.w - 2 * d.pad:
            out.append(f"{b.name} header is wider than its box")
        if b.kind in ("title", "subtitle"):
            fit = title_fit(b, TITLE if b.kind == "title" else SUBTITLE, SIZE[b.kind],
                            b.kind == "title")
            if fit.height_in * (1 + tf.SLACK) > b.h:
                out.append(f"{b.name} needs {len(fit.lines)} lines; its box is too short")
    return out


def words_for(b: Box, d: Direction, end: int = 1) -> int:
    """Body words drawn in a section: its target maximum (end=1) or minimum (end=0), as fits."""
    return min(capacity(b, d), b.target[end])


def breathing(d: Direction, end: int = 1, cells_per_in: int = 20) -> float:
    """Share of the canvas with no text, chart or tile (MISSION.md 10.5 asks at least 30%).

    Sections count only their measured text lines (headers and body at words_for(end)); figures,
    the hero and stat tiles count as full boxes; masthead items count where they put ink.
    """
    import numpy as np

    ink = np.zeros((int(G["h"] * cells_per_in), int(G["w"] * cells_per_in)), dtype=bool)

    def mark(x, y, w, h):
        ink[int(y * cells_per_in):int(np.ceil((y + h) * cells_per_in)),
            int(x * cells_per_in):int(np.ceil((x + w) * cells_per_in))] = True

    for b in d.boxes:
        if b.kind in ("section", "header"):
            mark(b.x + d.pad, b.y + d.pad, b.w - 2 * d.pad, LEADING_EM * b.header_pt / 72)
            if b.kind == "section":
                fit = body_fit(b, d, words_for(b, d, end))
                mark(b.x + d.pad, b.y + d.pad + header_height(b), fit.widest_in,
                     len(fit.lines) * fit.line_pitch_pt / 72)
        elif b.kind in ("title", "subtitle"):
            fit = title_fit(b, TITLE if b.kind == "title" else SUBTITLE,
                            SIZE[b.kind], b.kind == "title")
            mark(b.x, b.y, fit.widest_in, fit.height_in)
        else:
            for rect in ink_rects(b):
                mark(*rect)
    return 1.0 - ink.mean()


def report(dirs=None) -> str:
    """Markdown word-capacity report for the vote (generated; do not hand-edit)."""
    dirs = dirs or list(DIRECTIONS.values())
    rows = ["# M-03 layout directions: word capacity and checks", "",
            "Generated by `python design/layouts.py`. Capacity = body words that fit each box at "
            f"the token sizes (body {SIZE['body']} pt, references {REF_PT} pt, headers "
            f"{SIZE['section']} pt), {LEADING_EM} line spacing and 5% slack, measured with the "
            "real fonts. Target = MISSION.md 12.3 (or the merged-section target). Results text "
            "lives in figure titles and captions, so `sec:results` is a header only.", ""]
    for d in dirs:
        hero = d.box("fig:F01")
        rows += [f"## {d.key}  {d.name} (theme `{d.theme}`)", "", d.idea, "",
                 "| Box | Size (in) | Target words | Capacity | Verdict |", "|---|---|---|---|---|"]
        sections = [b for b in d.boxes if b.kind == "section"]
        for b in sections:
            cap = capacity(b, d)
            verdict = "fits" if cap >= b.target[0] else f"short by {b.target[0] - cap}"
            rows.append(f"| `{b.name}` | {b.w:.3f} x {b.h:.2f} | {b.target[0]}-{b.target[1]} | "
                        f"{cap} | {verdict} |")
        issues = problems(d) + text_problems(d)
        lo, hi = (sum(words_for(b, d, end) for b in sections) for end in (0, 1))
        rows += ["", f"- Body words at the target minimum / maximum: {lo} / {hi}",
                 f"- Breathing space (no text, chart or tile) at those word counts: "
                 f"{breathing(d, 0):.0%} / {breathing(d, 1):.0%} (rule: 30%+)",
                 f"- Hero area: {hero.w * hero.h / (G['w'] * G['h']):.0%} of the canvas",
                 f"- HOSA images: {sum(b.hosa_image for b in d.boxes)} (rule: 2-5)",
                 f"- Grid and text checks: {'pass' if not issues else '; '.join(issues)}", ""]
    return "\n".join(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--check", action="store_true", help="grid checks only")
    args = parser.parse_args()
    bad = {k: problems(d) + ([] if args.check else text_problems(d))
           for k, d in DIRECTIONS.items()}
    for key, issues in bad.items():
        print(f"{key}: {'checks pass' if not issues else '; '.join(issues)}")
    if any(bad.values()):
        raise SystemExit(1)
    if args.check:
        return
    from design import render_layouts

    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "REPORT.md").write_text(report() + "\n", encoding="utf-8")
    for path in render_layouts.render_all():
        print(f"wrote {path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
