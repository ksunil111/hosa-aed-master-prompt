"""Measure poster text before it goes into PowerPoint, and fail the build if it would overflow.

Plain words: python-pptx can write text into a box, but it cannot tell how many lines the text
will need. If a paragraph is too long, PowerPoint or LibreOffice silently lets it spill out of
its panel. This module measures the text with the real font files (the same TrueType fonts the
poster uses), wraps it the way PowerPoint does (break at spaces; break a too-long word), adds up
the line heights, and compares the result with the box. It keeps 5% slack, because LibreOffice
spaces lines a little differently from PowerPoint (MISSION.md 12.5). The build calls check_fit()
for every text box and stops on the first overflow, so a judge never sees cut-off text.

Fonts: Bahnschrift is one variable font file. Its named styles (Bold, SemiCondensed, ...) are
selected with Pillow's set_variation_by_name(). Bahnschrift keeps the same letter widths at every
weight (only the width axis changes them), so Bold text wraps exactly like Regular text.

Line height: one "single" line is the font's ascent + descent + line gap, the way Windows,
PowerPoint and DirectWrite space lines. That is 1.20 x the point size for Bahnschrift, 1.33 for
Segoe UI and 1.17 for Consolas (from each font's OS/2 and hhea tables). Pillow's getmetrics()
leaves the line gap out, which would under-count a Bahnschrift title by about 17%, so this module
uses FreeType's full line height instead (see line_height_px).

    python design/textfit.py "Some text" --family "Segoe UI" --size 27 --width 10.125 --height 2
"""

from __future__ import annotations

import argparse
import os
import re
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

PX_PER_PT = 10  # measure at 10 px per point (720 dpi) so rounding stays far below 0.1 pt
SLACK = 0.05

# (family, bold) -> (file name, Bahnschrift named instance or None)
FONT_FILES = {
    ("bahnschrift", False): ("bahnschrift.ttf", "Regular"),
    ("bahnschrift", True): ("bahnschrift.ttf", "Bold"),
    ("bahnschrift semibold", False): ("bahnschrift.ttf", "SemiBold"),
    ("bahnschrift semibold", True): ("bahnschrift.ttf", "Bold"),
    ("bahnschrift light", False): ("bahnschrift.ttf", "Light"),
    ("bahnschrift semicondensed", False): ("bahnschrift.ttf", "SemiCondensed"),
    ("bahnschrift semicondensed", True): ("bahnschrift.ttf", "Bold SemiCondensed"),
    ("segoe ui", False): ("segoeui.ttf", None),
    ("segoe ui", True): ("segoeuib.ttf", None),
    ("segoe ui semibold", False): ("seguisb.ttf", None),
    ("segoe ui semibold", True): ("segoeuib.ttf", None),
    ("segoe ui light", False): ("segoeuil.ttf", None),
    ("consolas", False): ("consola.ttf", None),
    ("consolas", True): ("consolab.ttf", None),
}


class FontNotFoundError(RuntimeError):
    """A token font is missing: build only on a machine that has it (MISSION.md 19)."""


class TextOverflow(ValueError):
    """The text needs more height than its box (after the 5% slack)."""


@dataclass
class Fit:
    lines: list[str]
    line_pitch_pt: float
    height_in: float          # needed height including the top and bottom insets
    widest_in: float          # widest wrapped line
    box_h_in: float | None = None
    slack: float = SLACK
    paragraphs: list[int] = field(default_factory=list)  # lines per paragraph

    @property
    def fits(self) -> bool:
        return self.box_h_in is None or self.height_in * (1 + self.slack) <= self.box_h_in + 1e-9


def font_dirs() -> list[Path]:
    windows = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts"
    user = Path.home() / "AppData" / "Local" / "Microsoft" / "Windows" / "Fonts"
    return [path for path in (windows, user) if path.is_dir()]


def font_for(family: str, bold: bool = False) -> tuple[Path, str | None]:
    """Return (font file, variable-font instance name) for a token family."""
    key = (re.sub(r"\s+", " ", family.strip().lower()), bool(bold))
    if key not in FONT_FILES:
        raise FontNotFoundError(f"no font file mapping for {family!r} (bold={bold})")
    filename, variation = FONT_FILES[key]
    for folder in font_dirs():
        if (folder / filename).is_file():
            return folder / filename, variation
    raise FontNotFoundError(f"{filename} ({family}) is not installed; the poster fonts ship "
                            "with Windows 10/11, so build on a Windows machine")


@lru_cache(maxsize=64)
def load_font(path: str, size_pt: float, variation: str | None = None):
    """A Pillow font at size_pt (measured at PX_PER_PT pixels per point)."""
    from PIL import ImageFont

    font = ImageFont.truetype(path, size=max(1, round(size_pt * PX_PER_PT)))
    if variation:
        font.set_variation_by_name(variation)
    return font


def line_height_px(font) -> float:
    """Single-spaced line pitch in px: ascent + descent + the font's line gap.

    FreeType's size height includes the hhea line gap; getmetrics() does not. For the poster fonts
    this equals the Windows line height (usWinAscent + usWinDescent) to within 0.1%. The max()
    keeps the result safe for a font whose height field is smaller than its ascent + descent.
    """
    ascent, descent = font.getmetrics()
    return max(float(font.font.height), float(ascent + descent))


def wrap(text: str, font, width_px: float) -> list[str]:
    """Greedy word wrap like PowerPoint: break at spaces; split a word only if it alone is too wide."""
    lines: list[str] = []
    current = ""
    for word in text.split():
        candidate = f"{current} {word}" if current else word
        if font.getlength(candidate) <= width_px:
            current = candidate
            continue
        if current:
            lines.append(current)
        current = ""
        while font.getlength(word) > width_px and len(word) > 1:  # break an over-long word
            cut = len(word) - 1
            while cut > 1 and font.getlength(word[:cut]) > width_px:
                cut -= 1
            lines.append(word[:cut])
            word = word[cut:]
        current = word
    lines.append(current)
    return lines


def measure(text: str, family: str, size_pt: float, box_w_in: float, *, bold: bool = False,
            line_spacing: float = 1.15, space_after_pt: float = 0.0, inset_lr_in: float = 0.1,
            inset_tb_in: float = 0.05, font_path: str | Path | None = None,
            variation: str | None = None) -> Fit:
    """Wrap `text` (paragraphs split on newlines) into a box `box_w_in` wide; return the Fit.

    line_spacing is PowerPoint's proportional spacing (1.0 = single = ascent + descent + line gap,
    for example 1.20 x size for Bahnschrift).
    """
    if font_path is None:
        path, variation = font_for(family, bold)
    else:
        path = Path(font_path)
    font = load_font(str(path), float(size_pt), variation)
    width_px = (box_w_in - 2 * inset_lr_in) * 72 * PX_PER_PT
    if width_px <= 0:
        raise ValueError(f"box width {box_w_in} in leaves no room after the insets")
    pitch_pt = line_spacing * line_height_px(font) / PX_PER_PT
    lines: list[str] = []
    counts: list[int] = []
    for paragraph in text.split("\n"):
        wrapped = wrap(paragraph, font, width_px)
        lines.extend(wrapped)
        counts.append(len(wrapped))
    gaps = space_after_pt * (len(counts) - 1)
    height_in = 2 * inset_tb_in + (len(lines) * pitch_pt + gaps) / 72
    widest = max((font.getlength(line) for line in lines), default=0.0) / PX_PER_PT / 72
    return Fit(lines, pitch_pt, height_in, widest, paragraphs=counts)


def check_fit(text: str, family: str, size_pt: float, box_w_in: float, box_h_in: float, *,
              slack: float = SLACK, name: str = "text box", **kwargs) -> Fit:
    """measure() and raise TextOverflow unless the text fits with `slack` to spare."""
    fit = measure(text, family, size_pt, box_w_in, **kwargs)
    fit.box_h_in, fit.slack = box_h_in, slack
    if not fit.fits:
        raise TextOverflow(f"{name}: needs {fit.height_in:.2f} in (+{slack:.0%} slack = "
                           f"{fit.height_in * (1 + slack):.2f} in) but the box is {box_h_in:.2f} in; "
                           f"{len(fit.lines)} lines at {size_pt} pt. Cut words; never shrink the font.")
    return fit


def main() -> None:
    parser = argparse.ArgumentParser(description="Measure wrapped text with the poster fonts.")
    parser.add_argument("text")
    parser.add_argument("--family", default="Segoe UI")
    parser.add_argument("--size", type=float, default=27.0, help="points")
    parser.add_argument("--width", type=float, required=True, help="box width, inches")
    parser.add_argument("--height", type=float, default=None, help="box height, inches")
    parser.add_argument("--bold", action="store_true")
    parser.add_argument("--line-spacing", type=float, default=1.15)
    args = parser.parse_args()
    fit = measure(args.text, args.family, args.size, args.width, bold=args.bold,
                  line_spacing=args.line_spacing)
    fit.box_h_in = args.height
    for line in fit.lines:
        print(f"  | {line}")
    verdict = "" if args.height is None else ("  FITS" if fit.fits else "  OVERFLOW")
    print(f"{len(fit.lines)} lines, needs {fit.height_in:.2f} in (with 5% slack "
          f"{fit.height_in * 1.05:.2f} in){verdict}")


if __name__ == "__main__":
    main()
