"""Vascera "Signal Noir" matplotlib theme and figure helpers (MISSION.md 10.3-10.6 and 11).

Plain words: every chart on the poster and on the ISEF board should look like one family,
so no figure script picks its own colours or fonts. This module reads design/tokens.json
(the single source of truth; the Art Director owns it) and gives figure scripts:

- apply_theme("noir" or "paper"): the dark or the light matplotlib theme, from the tokens.
- chip(): the evidence label (MEASURED, SIMULATED, MODELED, PUBLIC DATA, PROJECTED or
  CONCEPT) in the top-left corner of every figure, so a judge always knows what kind of
  evidence they are looking at (MISSION.md 5.1).
- glow_line(): a line drawn three times (wide and faint, medium, thin and bright), so it
  glows like a trace on an ICU monitor.
- stat_tile(): one big number with its unit, a one-line label and its chip.
- finding_title() and caption(): a chart title must be a sentence that states the finding,
  and a caption must stay within 35 words (MISSION.md 10.4).
- number(): reads a value from mission/NUMBERS.json, so figures never hand-type numbers.
- save_figure(): 300 dpi, the required file name (F04-detectability-atlas-SIMULATED.png)
  and no hidden metadata.

Fonts: Bahnschrift, Segoe UI and Consolas ship with Windows 10/11. Bahnschrift is a single
variable font file, and matplotlib can only see its Regular style. ensure_fonts() uses
fontTools (a matplotlib dependency) to cut static SemiBold, Bold and SemiCondensed copies
into a cache folder outside the repo. The Microsoft licence lets us use the font to make
content, not to redistribute it, so the copies are never committed. Without these fonts
(for example on Linux CI) everything still runs with DejaVu Sans and one warning, but
final figures must be rendered on a Windows machine.

Usage from a figure script:
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # repo root
    from design import vascera_style as vs

    vs.apply_theme("noir")
    fig, ax = vs.new_figure(11.0, 9.0)
    vs.glow_line(ax, x, y)
    depth = vs.number("twin.depth.auc80")["display"]
    vs.finding_title(ax, f"The pad hears a missing pulse down to {depth} cm.")
    vs.chip(fig, "SIMULATED", "n = 2,000 virtual patients")
    vs.save_figure(fig, "F04", "detectability-atlas", "SIMULATED")
"""

from __future__ import annotations

import json
import os
import re
import textwrap
import warnings
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOKENS_PATH = Path(__file__).resolve().parent / "tokens.json"
NUMBERS_PATH = ROOT / "mission" / "NUMBERS.json"
FIGURES_DIR = ROOT / "research" / "figures" / "v2"

# Evidence classes (MISSION.md 5.1), strongest first. A figure that mixes classes carries
# the weakest one (weakest() below).
EVIDENCE = ("MEASURED", "PUBLIC DATA", "MODELED", "SIMULATED", "PROJECTED", "CONCEPT")

# Static cuts of the Bahnschrift variable font: file stem -> (family, style, OS/2 weight,
# OS/2 width class, axis coordinates). Regular comes straight from the system file.
BAHNSCHRIFT_CUTS = {
    "Bahnschrift-SemiBold": ("Bahnschrift", "SemiBold", 600, 5, {"wght": 600, "wdth": 100}),
    "Bahnschrift-Bold": ("Bahnschrift", "Bold", 700, 5, {"wght": 700, "wdth": 100}),
    "BahnschriftSemiCondensed-Regular": ("Bahnschrift SemiCondensed", "Regular", 400, 4,
                                         {"wght": 400, "wdth": 87.5}),
    "BahnschriftSemiCondensed-Bold": ("Bahnschrift SemiCondensed", "Bold", 700, 4,
                                      {"wght": 700, "wdth": 87.5}),
}
_ADDED_FONTS: set[str] = set()
_CURRENT = {"theme": "noir"}  # set by apply_theme(); helpers default to it


# ---------------------------------------------------------------- tokens
@lru_cache(maxsize=None)
def load_tokens(path: str | None = None) -> dict:
    """Read design/tokens.json (cached)."""
    return json.loads(Path(path or TOKENS_PATH).read_text(encoding="utf-8"))


def palette(theme: str | None = None) -> dict:
    """Return {"color": {...}, "chip": {...}} for a theme (default: the one apply_theme set)."""
    theme = theme or _CURRENT["theme"]
    tokens = load_tokens()
    colors = dict(tokens["color"])
    chips = {name: dict(spec) for name, spec in tokens["evidence_chip"].items()}
    if theme == "paper":
        paper = tokens["theme_paper"]
        colors.update(paper["color"])
        chips.update({name: dict(spec) for name, spec in paper.get("evidence_chip", {}).items()})
    elif theme != "noir":
        raise ValueError(f"unknown theme {theme!r}; use 'noir' or 'paper'")
    return {"color": colors, "chip": chips}


def evidence_class(label: str) -> str:
    """Normalise an evidence label ('public-data' -> 'PUBLIC DATA'); reject unknown ones."""
    name = re.sub(r"[-_\s]+", " ", str(label).strip().upper())
    if name not in EVIDENCE:
        raise ValueError(f"evidence {label!r} is not one of {', '.join(EVIDENCE)} "
                         "(US spelling: MODELED)")
    return name


def weakest(*labels: str) -> str:
    """The chip class for a figure that mixes evidence types (MISSION.md 5.1)."""
    return max((evidence_class(label) for label in labels), key=EVIDENCE.index)


def number(number_id: str, path: Path | None = None) -> dict:
    """Return one mission/NUMBERS.json entry. Figures print entry["display"], never a typed number."""
    data = json.loads(Path(path or NUMBERS_PATH).read_text(encoding="utf-8-sig"))
    entries = data.get("numbers", []) if isinstance(data, dict) else data
    for entry in entries:
        if entry.get("id") == number_id:
            return entry
    raise KeyError(f"{number_id!r} is not in mission/NUMBERS.json "
                   "(scripts/build_numbers.py writes it from saved results)")


# ---------------------------------------------------------------- fonts
def font_cache_dir() -> Path:
    """Where the static Bahnschrift cuts live (outside the repo; never committed)."""
    base = os.environ.get("VASCERA_FONT_CACHE") or os.environ.get("LOCALAPPDATA") \
        or str(Path.home() / ".cache")
    return Path(base) / "vascera" / "fonts"


def _system_font(filename: str) -> Path | None:
    for folder in (Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts",
                   Path.home() / "AppData" / "Local" / "Microsoft" / "Windows" / "Fonts"):
        if (folder / filename).is_file():
            return folder / filename
    return None


def _cut_static(src: Path, out: Path, family: str, style: str, weight: int, width: int,
                coords: dict) -> None:
    from fontTools.ttLib import TTFont
    from fontTools.varLib import instancer

    font = instancer.instantiateVariableFont(TTFont(str(src)), coords)
    names = font["name"]
    names.names = [rec for rec in names.names
                   if rec.nameID not in (1, 2, 3, 4, 6, 16, 17, 21, 22, 25)]
    postscript = f"{family.replace(' ', '')}-{style}"
    full = family if style == "Regular" else f"{family} {style}"
    for name_id, value in ((1, family), (2, style), (3, f"vascera-cache:{postscript}"),
                           (4, full), (6, postscript)):
        names.setName(value, name_id, 3, 1, 0x409)
    os2 = font["OS/2"]
    os2.usWeightClass, os2.usWidthClass = weight, width
    bold = weight >= 700
    os2.fsSelection = (os2.fsSelection & ~0b1100001) | (1 << 5 if bold else 1 << 6)
    font["head"].macStyle = (font["head"].macStyle & ~1) | int(bold)
    out.parent.mkdir(parents=True, exist_ok=True)
    font.save(str(out))


def ensure_fonts() -> dict[str, bool]:
    """Make the token fonts visible to matplotlib. Returns {family: available}."""
    from matplotlib import font_manager

    source = _system_font("bahnschrift.ttf")
    if source is not None:
        for stem, (family, style, weight, width, coords) in BAHNSCHRIFT_CUTS.items():
            out = font_cache_dir() / f"{stem}.ttf"
            try:
                if not out.is_file() or out.stat().st_mtime < source.stat().st_mtime:
                    _cut_static(source, out, family, style, weight, width, coords)
                if str(out) not in _ADDED_FONTS:
                    font_manager.fontManager.addfont(str(out))
                    _ADDED_FONTS.add(str(out))
            except Exception as exc:  # noqa: BLE001 - a missing cut only costs a style
                warnings.warn(f"vascera_style: could not cut {stem} ({exc})", stacklevel=2)
        cached = getattr(font_manager.fontManager, "_findfont_cached", None)
        if cached is not None and hasattr(cached, "cache_clear"):
            cached.cache_clear()
    installed = {entry.name for entry in font_manager.fontManager.ttflist}
    status = {family: family in installed for family in load_tokens()["font"].values()}
    missing = sorted(family for family, ok in status.items() if not ok)
    if missing:
        warnings.warn("vascera_style: fonts not installed (" + ", ".join(missing)
                      + "); falling back to DejaVu. Render final figures on Windows.",
                      stacklevel=2)
    return status


# ---------------------------------------------------------------- theme
def register_colormaps() -> None:
    """Register noir_ice (sequential) and pulse_field (diverging), plus _r versions."""
    import matplotlib
    from matplotlib.colors import LinearSegmentedColormap

    for name, stops in load_tokens()["colormap"].items():
        if name in matplotlib.colormaps:
            continue
        cmap = LinearSegmentedColormap.from_list(name, stops, N=256)
        matplotlib.colormaps.register(cmap, name=name)
        matplotlib.colormaps.register(cmap.reversed(), name=f"{name}_r")


def apply_theme(theme: str = "noir") -> dict:
    """Set matplotlib rcParams from the tokens. Returns the colour palette."""
    import matplotlib
    from cycler import cycler

    colors = palette(theme)["color"]
    _CURRENT["theme"] = theme
    tokens = load_tokens()
    fonts, fig = tokens["font"], tokens["figure"]
    status = ensure_fonts()
    register_colormaps()
    sans = [name for name in (fonts["body"], fonts["display"]) if status.get(name)]
    matplotlib.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": sans + ["DejaVu Sans"],
        "font.monospace": ([fonts["mono"]] if status.get(fonts["mono"]) else [])
        + ["DejaVu Sans Mono"],
        "font.size": fig["label_pt"],
        "text.color": colors["text_primary"],
        "figure.facecolor": colors["panel"],
        "axes.facecolor": colors["panel"],
        "savefig.facecolor": colors["panel"],
        "savefig.edgecolor": colors["panel"],
        "savefig.dpi": fig["dpi"],
        "axes.edgecolor": colors["panel_line"],
        "axes.linewidth": 1.2,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.titlesize": fig["title_pt"],
        "axes.titleweight": "semibold",
        "axes.titlelocation": "left",
        "axes.titlecolor": colors["text_primary"],
        "axes.titlepad": 18,
        "axes.labelsize": fig["label_pt"],
        "axes.labelcolor": colors["text_secondary"],
        "axes.labelpad": 10,
        "axes.grid": False,
        "axes.axisbelow": True,
        "axes.prop_cycle": cycler(color=[colors["field_cyan"], colors["text_muted"],
                                         colors["lung_violet"], colors["alarm_amber"]]),
        "grid.color": colors["grid"],
        "grid.linewidth": 0.8,
        "xtick.labelsize": fig["tick_pt"],
        "ytick.labelsize": fig["tick_pt"],
        "xtick.color": colors["text_muted"],
        "ytick.color": colors["text_muted"],
        "xtick.labelcolor": colors["text_secondary"],
        "ytick.labelcolor": colors["text_secondary"],
        "legend.fontsize": fig["min_text_pt"],
        "legend.frameon": False,
        "legend.labelcolor": colors["text_secondary"],
        "lines.linewidth": 2.4,
        "lines.solid_capstyle": "round",
        "image.cmap": "noir_ice",
        "pdf.fonttype": 42,
        "svg.fonttype": "path",
    })
    return colors


def new_figure(width_in: float, height_in: float, *, top_in: float = 2.05, left_in: float = 1.3,
               right_in: float = 0.45, bottom_in: float = 1.05):
    """A figure at its final placed size, with room at the top for the chip and a 2-line title."""
    import matplotlib.pyplot as plt

    if top_in + bottom_in >= height_in or left_in + right_in >= width_in:
        raise ValueError(f"a {width_in} x {height_in} in figure is too small for its margins; "
                         "pass smaller top_in/bottom_in/left_in/right_in")
    fig, ax = plt.subplots(figsize=(width_in, height_in))
    fig.subplots_adjust(left=left_in / width_in, right=1 - right_in / width_in,
                        bottom=bottom_in / height_in, top=1 - top_in / height_in)
    return fig, ax


def soft_grid(ax, axis: str = "y", theme: str | None = None) -> None:
    """Faint grid lines behind the data, on one axis only."""
    ax.grid(True, axis=axis, color=palette(theme)["color"]["grid"], linewidth=0.8)
    ax.set_axisbelow(True)


# ---------------------------------------------------------------- signature components
def _family(name: str, fallback: str = "sans-serif") -> str:
    """The token font if matplotlib can find it, else a generic family (no warning spam)."""
    from matplotlib import font_manager

    return name if any(entry.name == name for entry in font_manager.fontManager.ttflist) \
        else fallback


def _inch_transform(target):
    """Transform with (0, 0) at the target's top-left corner and units of inches."""
    from matplotlib.figure import Figure
    from matplotlib.transforms import ScaledTranslation

    fig = target if isinstance(target, Figure) else target.figure
    anchor = fig.transFigure if isinstance(target, Figure) else target.transAxes
    return fig, fig.dpi_scale_trans + ScaledTranslation(0, 1, anchor)


def chip(target, evidence: str, detail: str = "", *, theme: str | None = None,
         x_in: float | None = None, y_in: float | None = None, scale: float = 1.0):
    """Draw the evidence chip (MISSION.md 10.6) in the top-left corner of a figure or axes.

    The class is always upper case; the detail keeps its case ("n = 2,000 virtual patients").
    x_in/y_in move the chip's top-left corner (inches from the target's top-left corner).
    The box is the text's own bbox, so the renderer sizes it at save time for any dpi.
    Returns the text artist (its box: text.get_bbox_patch()).
    """
    name = evidence_class(evidence)
    spec = palette(theme)["chip"][name]
    tokens = load_tokens()
    fig_tokens = tokens["figure"]
    height = fig_tokens["chip_height_in"] * scale
    inset = fig_tokens["chip_inset_in"]
    size = tokens["size_pt"]["chip"] * scale
    fig, trans = _inch_transform(target)
    x0 = inset if x_in is None else x_in
    y0 = inset if y_in is None else y_in
    label = f" {name} \u00b7 {detail} " if detail else f" {name} "
    text = fig.text(0, 0, label, transform=trans, ha="left", va="center", fontsize=size,
                    family=_family(tokens["font"]["mono"], "monospace"), fontweight="bold",
                    color=spec["text"], zorder=10)
    text_h = text.get_window_extent(renderer=fig.canvas.get_renderer()).height / fig.dpi
    pad_in = max(0.02, (height - text_h) / 2)
    text.set_position((x0 + pad_in, -(y0 + height / 2)))
    fill = spec["fill"]
    text.set_bbox({
        "boxstyle": f"round,pad={pad_in * 72 / size:.4f},"
                    f"rounding_size={fig_tokens['chip_radius_in'] * 72 / size:.4f}",
        "facecolor": "none" if fill == "none" else fill,
        "edgecolor": spec.get("stroke", "none"),
        "linewidth": 1.5,
        "linestyle": (0, (4, 3)) if spec.get("dash") else "solid",
    })
    return text


def glow_line(ax, x, y, color: str | None = None, *, theme: str | None = None,
              widths=None, alphas=None, **kwargs):
    """Plot a glowing line: wide faint stroke, medium stroke, then the thin bright line."""
    import matplotlib.patheffects as path_effects

    effects_tokens = load_tokens()["effects"]
    widths = list(widths or effects_tokens["glow_widths"])
    alphas = list(alphas or effects_tokens["glow_alphas"])
    color = color or palette(theme)["color"]["field_cyan"]
    halo = [path_effects.Stroke(linewidth=w, foreground=color, alpha=a)
            for w, a in zip(widths[:-1], alphas[:-1])]
    kwargs.setdefault("solid_capstyle", "round")
    (line,) = ax.plot(x, y, color=color, linewidth=widths[-1], alpha=alphas[-1],
                      path_effects=halo + [path_effects.Normal()], **kwargs)
    return line


def direct_label(ax, x, y, text: str, color: str, *, dx_pt: float = 8, **kwargs):
    """Label a series at its end point instead of using a legend box."""
    kwargs.setdefault("fontsize", load_tokens()["figure"]["min_text_pt"])
    return ax.annotate(text, (x, y), xytext=(dx_pt, 0), textcoords="offset points",
                       va="center", ha="left", color=color, **kwargs)


def stat_tile(ax, display: str, unit: str, label: str, evidence: str, detail: str = "", *,
              color: str | None = None, theme: str | None = None, scale: float = 1.0):
    """Draw a stat tile into an empty axes: big number + unit, one-line label, chip under it.

    Sizes are the poster tokens (number 180 pt); scale < 1 shrinks the tile for slides or
    board figures. Pass display/unit/evidence from number(); stat_tile_from_numbers() does that.
    """
    tokens = load_tokens()
    sizes, fonts = tokens["size_pt"], tokens["font"]
    colors = palette(theme)["color"]
    ax.set_axis_off()
    fig, trans = _inch_transform(ax)
    floor = tokens["figure"]["min_text_pt"]  # no figure text below 20 pt (MISSION.md 11)
    number_pt = max(sizes["stat_number"] * scale, floor)
    unit_pt, label_pt = (max(sizes[key] * scale, floor) for key in ("stat_unit", "stat_label"))
    baseline = -number_pt * 0.74 / 72
    display_family = _family(fonts["display"])
    big = fig.text(0, baseline, display, transform=trans, ha="left", va="baseline",
                   fontsize=number_pt, fontweight="bold", family=display_family,
                   color=color or colors["field_cyan"])
    width = big.get_window_extent(renderer=fig.canvas.get_renderer()).width / fig.dpi
    fig.text(width + 0.1 * scale, baseline, unit, transform=trans, ha="left", va="baseline",
             fontsize=unit_pt, family=display_family, color=colors["text_secondary"])
    label_top = -baseline + 0.25 * scale
    fig.text(0, -label_top, label, transform=trans, ha="left", va="top", fontsize=label_pt,
             color=colors["text_primary"])
    chip(ax, evidence, detail, theme=theme, x_in=0, y_in=label_top + label_pt * 1.3 / 72 + 0.15)
    return big


def stat_tile_from_numbers(ax, number_id: str, label: str, *, detail: str = "",
                           color: str | None = None, theme: str | None = None, scale: float = 1.0):
    """stat_tile() with the value, unit and evidence read from mission/NUMBERS.json."""
    entry = number(number_id)
    return stat_tile(ax, entry["display"], entry.get("unit", ""), label, entry["evidence"],
                     detail, color=color, theme=theme, scale=scale)


def finding_title(target, sentence: str, *, theme: str | None = None, max_chars: int | None = None):
    """Figure title: a sentence that states the finding (MISSION.md 10.4), under the chip.

    It is left-aligned with the chip at the figure's inset, so every figure snaps to the
    same left edge. new_figure() leaves room for a two-line title.
    """
    from matplotlib.figure import Figure

    sentence = " ".join(sentence.split())
    if not sentence.endswith((".", "?")) or len(sentence.split()) < 4:
        raise ValueError("a chart title must be a sentence that states the finding "
                         f"(at least 4 words, ending with a period): {sentence!r}")
    tokens = load_tokens()
    fig_tokens = tokens["figure"]
    fig = target if isinstance(target, Figure) else target.figure
    _, trans = _inch_transform(fig)
    x0 = fig_tokens["chip_inset_in"]
    if max_chars is None:
        max_chars = max(20, int((fig.get_figwidth() - 2 * x0) * 72 / (0.5 * fig_tokens["title_pt"])))
    lines = textwrap.wrap(sentence, max_chars)
    for width in range(-(-len(sentence) // len(lines)), max_chars):  # balance: no lone last word
        balanced = textwrap.wrap(sentence, width)
        if len(balanced) == len(lines):
            lines = balanced
            break
    top = x0 + fig_tokens["chip_height_in"] + 0.18
    return fig.text(x0, -top, "\n".join(lines), transform=trans,
                    ha="left", va="top", fontsize=fig_tokens["title_pt"], fontweight="semibold",
                    family=_family(tokens["font"]["display"]), linespacing=1.15,
                    color=palette(theme)["color"]["text_primary"])


@dataclass
class Caption:
    takeaway: str  # set in bold
    rest: str      # how it was made + chip text + source

    @property
    def text(self) -> str:
        return f"{self.takeaway} {self.rest}"

    @property
    def words(self) -> int:
        return len(self.text.split())


def caption(takeaway: str, method: str, evidence: str, source: str, *, detail: str = "",
            max_words: int | None = None) -> Caption:
    """Caption in the MISSION.md 10.4 order: takeaway, method, chip text, source (<= 35 words)."""
    limit = max_words or load_tokens()["figure"]["caption_max_words"]
    takeaway = " ".join(takeaway.split()).rstrip(".") + "."
    chip_text = evidence_class(evidence) + (f" \u00b7 {detail}" if detail else "")
    result = Caption(takeaway, f"{' '.join(method.split())} {chip_text}. Source: {source}.")
    if result.words > limit:
        raise ValueError(f"caption has {result.words} words; the limit is {limit}")
    return result


def figure_filename(fid: str, slug: str, evidence: str, ext: str = "png") -> str:
    """F04-detectability-atlas-SIMULATED.png (MISSION.md 7 naming)."""
    if not re.fullmatch(r"F\d{2}", fid):
        raise ValueError(f"figure id must look like F04, got {fid!r}")
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug):
        raise ValueError(f"slug must be lower-case words joined by hyphens, got {slug!r}")
    return f"{fid}-{slug}-{evidence_class(evidence).replace(' ', '-')}.{ext}"


def save_figure(fig, fid: str, slug: str, evidence: str, outdir: Path | None = None, *,
                formats=("png",), dpi: int | None = None) -> list[Path]:
    """Save at final size and 300 dpi with the registry file name and no metadata."""
    folder = Path(outdir or FIGURES_DIR)
    folder.mkdir(parents=True, exist_ok=True)
    blank = {"png": {"Software": None}, "svg": {"Creator": None, "Date": None},
             "pdf": {"Creator": None, "Producer": None, "CreationDate": None}}
    paths = []
    for ext in formats:
        path = folder / figure_filename(fid, slug, evidence, ext)
        fig.savefig(path, dpi=dpi or load_tokens()["figure"]["dpi"],
                    facecolor=fig.get_facecolor(), metadata=blank.get(ext))
        paths.append(path)
    return paths
