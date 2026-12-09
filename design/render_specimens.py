"""Render two style specimens that exercise every helper in design/vascera_style.py.

Plain words: before anyone draws a real poster figure, these two test images show that the
theme works: the dark panel colour, the glowing line, the evidence chip, direct labels instead
of a legend, a finding-sentence title, the noir_ice colour map with a highlighted contour, and
a stat tile. The signals are synthetic shapes made up for the demo (so the chip says
SIMULATED and "style specimen, not a result"). They are not data and never go on a poster.

    python design/render_specimens.py            # noir theme
    python design/render_specimens.py --theme paper
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from design import vascera_style as vs  # noqa: E402

OUT = Path(__file__).resolve().parent / "specimens"
NOTE = "style specimen, not a result"
DPI = 150  # specimens double as 1650-px PR previews; save_figure() uses 300 dpi for real figures


def _save(fig, name: str) -> Path:
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / name
    fig.savefig(path, dpi=DPI, facecolor=fig.get_facecolor(), metadata={"Software": None})
    plt.close(fig)
    return path


def specimen_traces(theme: str) -> Path:
    """S1: glow lines, direct labels, finding title, chip."""
    colors = vs.apply_theme(theme)
    t = np.linspace(0, 12, 1200)
    breathing = 0.9 * np.sin(2 * np.pi * t / 4.0)
    beat = np.exp(-((t % 1.0) - 0.18) ** 2 / 0.004) - 0.35 * np.exp(-((t % 1.0) - 0.45) ** 2 / 0.01)
    fig, ax = vs.new_figure(11.0, 6.0, right_in=2.6)
    vs.glow_line(ax, t, breathing + 0.6 * beat + 2.6, colors["field_cyan"], theme=theme)
    vs.glow_line(ax, t, breathing - 0.4, colors["alarm_amber"], theme=theme)
    vs.direct_label(ax, t[-1], 2.6 + breathing[-1], "breathes + pulses", colors["field_cyan"])
    vs.direct_label(ax, t[-1], breathing[-1] - 0.4, "breathes, no pulse", colors["alarm_amber"])
    ax.set_xlabel("time (s)")
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    vs.finding_title(ax, "Specimen: a lost pulse leaves only the slow breathing wave.")
    vs.chip(fig, "SIMULATED", NOTE, theme=theme)
    return _save(fig, f"S1-glow-chip-specimen-{theme}-SIMULATED.png")


def specimen_map(theme: str) -> Path:
    """S2: noir_ice heatmap with one glowing highlight contour, plus a stat tile."""
    colors = vs.apply_theme(theme)
    x, y = np.meshgrid(np.linspace(0, 1, 240), np.linspace(0, 1, 180))
    field = 1 / (1 + np.exp(8 * (x + 0.8 * y - 0.9)))
    fig = plt.figure(figsize=(11.0, 8.0))
    ax = fig.add_axes([1.3 / 11, 1.05 / 8, 6.2 / 11, 4.9 / 8])
    image = ax.imshow(field, origin="lower", extent=(0, 1, 0, 1), aspect="auto", cmap="noir_ice")
    contour = ax.contour(x, y, field, levels=[0.5], colors=[colors["alarm_amber"]], linewidths=2.4)
    import matplotlib.patheffects as path_effects

    for collection in getattr(contour, "collections", [contour]):
        collection.set_path_effects([path_effects.Stroke(linewidth=9, foreground=colors["alarm_amber"],
                                                         alpha=0.18), path_effects.Normal()])
    ax.set_xlabel("x (arbitrary units)")
    ax.set_ylabel("y (arbitrary units)")
    bar = fig.colorbar(image, ax=ax, fraction=0.05, pad=0.03)
    bar.outline.set_visible(False)
    vs.finding_title(ax, "Specimen: one highlighted contour carries the message.")
    vs.chip(fig, "SIMULATED", NOTE, theme=theme)
    tile = fig.add_axes([8.45 / 11, 3.0 / 8, 2.4 / 11, 2.95 / 8])
    vs.stat_tile(tile, "##", "unit", "stat tile, no data", "SIMULATED", theme=theme,
                 color=colors["lung_violet"], scale=0.5)
    return _save(fig, f"S2-map-tile-specimen-{theme}-SIMULATED.png")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--theme", choices=("noir", "paper"), default="noir")
    args = parser.parse_args()
    for path in (specimen_traces(args.theme), specimen_map(args.theme)):
        print(path.relative_to(vs.ROOT))


if __name__ == "__main__":
    main()
