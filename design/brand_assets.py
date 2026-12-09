"""Draw the Vascera brand assets in code: wordmark, pulse ribbon and line icons (MISSION.md 10.6).

Plain words: the poster's signature pieces come from this script, not from clip-art or an image
generator. They look the same on every machine and need no third-party credits.
- Wordmark: VASCERA in Bahnschrift with wide letter spacing, next to a glyph: a 3-turn spiral
  (our coil) with a heartbeat line running through it.
- Pulse ribbon: a heartbeat line across the full poster width under the header. One stretch goes
  flat inside an amber glow; that is the lung region that lost its pulse. The beat shape is a
  smooth made-up template (CONCEPT, not data) until the public BIDMC waveforms arrive (M-13).
- Icons: seven simple line icons (bed, lung, coil, clock, alarm, dollar, map pin) for stat tiles
  and callouts.
Everything is drawn for the noir (dark) and paper (light) themes. Each asset is saved as a
transparent 300 dpi PNG plus an SVG, into design/assets/.

    python design/brand_assets.py                       # all assets, both themes
    python design/brand_assets.py --flat 24.25 35.375   # ribbon flatline span (poster inches)
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Arc, Circle, Ellipse, FancyBboxPatch  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from design import vascera_style as vs  # noqa: E402

OUT = Path(__file__).resolve().parent / "assets"
DPI = 300
G = vs.load_tokens()["poster_in"]
RIBBON_X = (G["margin"], G["w"] - G["margin"])        # full content width, poster inches
CENTRE = (G["margin"] + 3 * (G["col_w"] + G["gutter"]),  # columns 4-9 (MISSION.md 12.4)
          G["margin"] + 8 * (G["col_w"] + G["gutter"]) + G["col_w"])
BEAT_IN = 1.7      # one heartbeat every 1.7 in along the ribbon
NO_META = {"png": {"Software": None}, "svg": {"Creator": None, "Date": None}}


def beat(phase) -> np.ndarray:
    """One monitor-style heartbeat over phase 0-1 (P wave, QRS spike, T wave); peak = 1."""
    p = np.asarray(phase, dtype=float) % 1.0

    def bump(mu, sd, amp):
        return amp * np.exp(-0.5 * ((p - mu) / sd) ** 2)

    return (bump(0.16, 0.025, 0.12) - bump(0.285, 0.008, 0.10) + bump(0.31, 0.010, 1.0)
            - bump(0.335, 0.010, 0.25) + bump(0.56, 0.045, 0.25))


def ribbon_trace(flat=CENTRE, x=RIBBON_X, n: int = 6000):
    """(x, y, flat_mask): the beat line in poster inches; y is 0 at the baseline, 1 at a peak."""
    xs = np.linspace(x[0], x[1], n)
    mask = (xs >= flat[0]) & (xs <= flat[1])
    return xs, np.where(mask, 0.0, beat((xs - x[0]) / BEAT_IN)), mask


def _canvas(w_in: float, h_in: float):
    fig = plt.figure(figsize=(w_in, h_in))
    fig.patch.set_alpha(0.0)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_axis_off()
    ax.patch.set_alpha(0.0)
    return fig, ax


def _save(fig, stem: str, outdir: Path, formats=("png", "svg")) -> list[Path]:
    outdir.mkdir(parents=True, exist_ok=True)
    paths = []
    for ext in formats:
        path = outdir / f"{stem}.{ext}"
        fig.savefig(path, dpi=DPI, transparent=True, metadata=NO_META[ext])
        paths.append(path)
    plt.close(fig)
    return paths


def pulse_ribbon(theme: str, outdir: Path = OUT, flat=CENTRE, height_in: float = 0.75):
    """Full-width ribbon: crimson beats, then a flat stretch inside an amber glow (PNG only:
    the SVG of 6,000 points per stroke is heavier than the PNG and adds nothing)."""
    c = vs.apply_theme(theme)
    width = RIBBON_X[1] - RIBBON_X[0]
    fig, ax = _canvas(width, height_in)
    xs, y, mask = ribbon_trace(flat)
    ax.set_xlim(*RIBBON_X)
    ax.set_ylim(-0.25, 1.15)
    vs.glow_line(ax, np.where(mask, np.nan, xs), y, c["pulse_crimson"], theme=theme)
    ax.plot(xs[mask], y[mask], color=c["alarm_amber"], lw=26, alpha=0.10, solid_capstyle="round")
    ax.plot(xs[mask], y[mask], color=c["alarm_amber"], lw=12, alpha=0.16, solid_capstyle="round")
    vs.glow_line(ax, xs[mask], y[mask], c["alarm_amber"], theme=theme)
    return _save(fig, f"pulse-ribbon-{theme}", outdir, formats=("png",))


def _spiral(ax, cx, cy, r0, r1, turns, color, theme, lw=None):
    t = np.linspace(0, 2 * np.pi * turns, 600)
    r = r0 + (r1 - r0) * t / t[-1]
    kwargs = {"widths": [w * lw / 2.4 for w in vs.load_tokens()["effects"]["glow_widths"]]} \
        if lw else {}
    vs.glow_line(ax, cx + r * np.cos(t), cy + r * np.sin(t), color, theme=theme, **kwargs)


def wordmark(theme: str, outdir: Path = OUT, height_in: float = 1.6):
    """Glyph (3-turn coil spiral + heartbeat) and VASCERA with 0.3 em letter spacing."""
    c = vs.apply_theme(theme)
    width = height_in * 5.6
    fig, ax = _canvas(width, height_in)
    ax.set_xlim(0, width)
    ax.set_ylim(0, height_in)
    ax.set_aspect("equal")
    h = height_in
    _spiral(ax, h / 2, h / 2, h * 0.05, h * 0.42, 3, c["field_cyan"], theme)
    px = np.linspace(h * 0.02, h * 0.98, 300)
    vs.glow_line(ax, px, h / 2 + h * 0.3 * beat((px - h * 0.02) / (h * 0.96)),
                 c["pulse_crimson"], theme=theme)
    size = h * 72 * 0.5
    family = vs._family(vs.load_tokens()["font"]["display"])
    renderer = fig.canvas.get_renderer()
    x = h * 1.18
    for letter in "VASCERA":
        text = ax.text(x, h / 2, letter, fontsize=size, family=family, fontweight="bold",
                       color=c["text_primary"], va="center", ha="left")
        x += text.get_window_extent(renderer).width / fig.dpi + 0.3 * size / 72
    return _save(fig, f"wordmark-{theme}", outdir)


# ---------------------------------------------------------------- icons (unit box 0-1)
def _bed(ax, k):
    ax.plot([0.08, 0.08, 0.92, 0.92], [0.2, 0.72, 0.72, 0.2], **k)
    ax.plot([0.08, 0.92], [0.46, 0.46], **k)
    ax.add_patch(FancyBboxPatch((0.16, 0.5), 0.2, 0.12, boxstyle="round,pad=0,rounding_size=0.05",
                                fc="none", ec=k["color"], lw=k["lw"]))


def _lung(ax, k):
    ax.plot([0.5, 0.5], [0.95, 0.6], **k)
    for side in (-1, 1):
        ax.plot([0.5, 0.5 + side * 0.13], [0.6, 0.5], **k)
        ax.add_patch(Ellipse((0.5 + side * 0.22, 0.43), 0.3, 0.66, angle=side * 8, fc="none",
                             ec=k["color"], lw=k["lw"]))


def _coil(ax, k):
    t = np.linspace(0, 6 * np.pi, 400)
    r = 0.05 + 0.37 * t / t[-1]
    ax.plot(0.5 + r * np.cos(t), 0.5 + r * np.sin(t), **k)


def _clock(ax, k):
    ax.add_patch(Circle((0.5, 0.5), 0.4, fc="none", ec=k["color"], lw=k["lw"]))
    ax.plot([0.5, 0.5, 0.7], [0.78, 0.5, 0.38], **k)


def _alarm(ax, k):
    t = np.linspace(0, np.pi, 60)
    ax.plot(np.r_[0.18, 0.28, 0.5 + 0.22 * np.cos(t), 0.72, 0.82],
            np.r_[0.25, 0.35, 0.58 + 0.25 * np.sin(t), 0.35, 0.25], **k)
    ax.plot([0.15, 0.85], [0.25, 0.25], **k)
    ax.add_patch(Circle((0.5, 0.14), 0.06, fc=k["color"]))
    for s in (-1, 1):
        ax.add_patch(Arc((0.5, 0.58), 0.95, 0.75, theta1=60 if s > 0 else 100,
                         theta2=80 if s > 0 else 120, color=k["color"], lw=k["lw"]))


def _dollar(ax, k):
    upper = np.radians(np.linspace(20, 270, 80))    # top bowl, counter-clockwise
    lower = np.radians(np.linspace(90, -160, 80))   # bottom bowl, clockwise
    ax.plot(0.5 + 0.19 * np.cos(upper), 0.63 + 0.13 * np.sin(upper), **k)
    ax.plot(0.5 + 0.19 * np.cos(lower), 0.37 + 0.13 * np.sin(lower), **k)
    ax.plot([0.5, 0.5], [0.1, 0.9], **k)


def _pin(ax, k):
    t = np.linspace(-0.25 * np.pi, 1.25 * np.pi, 100)
    ax.plot(np.r_[0.5, 0.5 + 0.28 * np.cos(t), 0.5], np.r_[0.08, 0.62 + 0.28 * np.sin(t), 0.08],
            **k)
    ax.add_patch(Circle((0.5, 0.62), 0.1, fc="none", ec=k["color"], lw=k["lw"]))


ICONS = {"bed": _bed, "lung": _lung, "coil": _coil, "clock": _clock, "alarm": _alarm,
         "dollar": _dollar, "pin": _pin}


def icon(name: str, theme: str, outdir: Path = OUT, size_in: float = 1.0):
    """One line icon in text_secondary, stroke 6% of its size, round caps and joins."""
    c = vs.apply_theme(theme)
    fig, ax = _canvas(size_in, size_in)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.set_aspect("equal")
    k = {"color": c["text_secondary"], "lw": 0.06 * size_in * 72,
         "solid_capstyle": "round", "solid_joinstyle": "round"}
    ICONS[name](ax, k)
    return _save(fig, f"icon-{name}-{theme}", outdir)


def preview(outdir: Path = OUT, width_px: int = 1600) -> Path:
    """One sheet for the PR: wordmarks, a ribbon crop and the icons, in both themes."""
    from PIL import Image

    rows = []
    for theme in ("noir", "paper"):
        bg = vs.palette(theme)["color"]["bg_void"]
        mark = Image.open(outdir / f"wordmark-{theme}.png").convert("RGBA")
        rib = Image.open(outdir / f"pulse-ribbon-{theme}.png").convert("RGBA")
        icons = [Image.open(outdir / f"icon-{n}-{theme}.png").convert("RGBA") for n in ICONS]
        row = Image.new("RGBA", (width_px, 470), bg)
        mark.thumbnail((700, 200))
        row.alpha_composite(mark, (40, 30))
        crop = rib.crop((0, 0, rib.width // 2, rib.height))
        crop = crop.resize((width_px - 80, round(crop.height * (width_px - 80) / crop.width)))
        row.alpha_composite(crop, (40, 250))
        for i, ic in enumerate(icons):
            ic.thumbnail((90, 90))
            row.alpha_composite(ic, (790 + i * 115, 70))
        rows.append(row)
    sheet = Image.new("RGBA", (width_px, sum(r.height for r in rows)))
    for i, row in enumerate(rows):
        sheet.alpha_composite(row, (0, i * rows[0].height))
    path = outdir / "M02-brand-assets-preview-CONCEPT.png"
    sheet.convert("RGB").save(path, optimize=True)
    return path


def build_all(outdir: Path = OUT, flat=CENTRE) -> list[Path]:
    paths: list[Path] = []
    for theme in ("noir", "paper"):
        paths += wordmark(theme, outdir) + pulse_ribbon(theme, outdir, flat)
        for name in ICONS:
            paths += icon(name, theme, outdir)
    return paths + [preview(outdir)]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--flat", nargs=2, type=float, default=CENTRE, metavar=("FROM", "TO"),
                        help="ribbon flatline span in poster inches (default: columns 4-9)")
    args = parser.parse_args()
    for path in build_all(flat=tuple(args.flat)):
        print(f"wrote {path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
