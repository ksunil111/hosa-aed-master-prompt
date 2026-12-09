"""Colour-vision check for the palette and for single figures (MISSION.md 10.3, gate G15).

Plain words: some judges and visitors see colour differently. The most common types make red and
green hard to tell apart (protanopia, deuteranopia); a rarer one confuses blue and yellow
(tritanopia). We simulate each type with the Machado, Oliveira and Fernandes (2009) model
(IEEE TVCG, doi:10.1109/TVCG.2009.113, severity 1.0, applied in linear light), the same model as
scripts/render_preview.py. Two modes:

- palette (default): for every pair of accent colours and evidence-chip fills, how far apart they
  stay under each type (CIELAB distance, Delta E). A pair below 20 must never carry meaning by
  colour alone; it needs a text label (chips always carry text; charts use direct labels).
- --image FILE: writes FILE-cvd-prot.png, -deut.png and -trit.png next to it (or into --outdir),
  so a critic can look at a single figure. render_preview.py does the same for the whole poster.

    python design/cvd_check.py
    python design/cvd_check.py --image research/figures/v2/F04-detectability-atlas-SIMULATED.png
"""

from __future__ import annotations

import argparse
import itertools
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from design import vascera_style as vs  # noqa: E402
from scripts.render_preview import (  # noqa: E402
    DEUTERANOPIA, PROTANOPIA, _linear_to_srgb, _srgb_to_linear, simulate_cvd)

# Machado et al. (2009) table, severity 1.0, linear-light RGB (same source as the two above).
TRITANOPIA = np.array([
    [1.255528, -0.076749, -0.178779],
    [-0.078411, 0.930809, 0.147602],
    [0.004733, 0.691367, 0.303900],
])
TYPES = {"prot": PROTANOPIA, "deut": DEUTERANOPIA, "trit": TRITANOPIA}
CLOSE = 20.0  # Delta E (CIE76) below which two colours are easy to confuse at poster scale


def _lab(srgb: np.ndarray) -> np.ndarray:
    """CIELAB (D65) of sRGB rows in [0, 1]."""
    lin = _srgb_to_linear(np.atleast_2d(srgb))
    xyz = lin @ np.array([[0.4124, 0.3576, 0.1805],
                          [0.2126, 0.7152, 0.0722],
                          [0.0193, 0.1192, 0.9505]]).T
    xyz = xyz / np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > (6 / 29) ** 3, np.cbrt(xyz), xyz / (3 * (6 / 29) ** 2) + 4 / 29)
    return np.stack([116 * f[:, 1] - 16, 500 * (f[:, 0] - f[:, 1]), 200 * (f[:, 1] - f[:, 2])], 1)


def simulate_colors(colors: dict[str, str], matrix: np.ndarray | None) -> dict[str, np.ndarray]:
    """{name: sRGB in [0, 1]} as seen with `matrix` (None = normal vision)."""
    out = {}
    for name, value in colors.items():
        rgb = np.array([int(value.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)]) / 255.0
        out[name] = rgb if matrix is None else _linear_to_srgb(_srgb_to_linear(rgb) @ matrix.T)
    return out


def palette_report(theme: str = "noir") -> list[tuple[str, str, str, float, float]]:
    """(type, colour A, colour B, Delta E normal, Delta E simulated) for every close pair."""
    pal = vs.palette(theme)
    colors = {name: pal["color"][name] for name in
              ("field_cyan", "pulse_crimson", "alarm_amber", "lung_violet", "ok_green")}
    colors.update({f"chip:{name}": spec["fill"] for name, spec in pal["chip"].items()
                   if spec["fill"] != "none"})
    by_hex: dict[str, str] = {}  # one entry per distinct colour, e.g. "field_cyan = chip:MODELED"
    for name, value in colors.items():
        key = value.upper()
        by_hex[key] = f"{by_hex[key]} = {name}" if key in by_hex else name
    colors = {label: value for value, label in by_hex.items()}
    base = {name: _lab(rgb)[0] for name, rgb in simulate_colors(colors, None).items()}
    close = []
    for kind, matrix in TYPES.items():
        seen = {name: _lab(rgb)[0] for name, rgb in simulate_colors(colors, matrix).items()}
        for a, b in itertools.combinations(colors, 2):
            simulated = float(np.linalg.norm(seen[a] - seen[b]))
            if simulated < CLOSE:
                close.append((kind, a, b, float(np.linalg.norm(base[a] - base[b])), simulated))
    return close


def simulate_image(path: Path, outdir: Path | None = None) -> list[Path]:
    from PIL import Image

    folder = Path(outdir) if outdir else path.parent
    folder.mkdir(parents=True, exist_ok=True)
    written = []
    with Image.open(path) as image:
        rgb = image.convert("RGB")
        for kind, matrix in TYPES.items():
            target = folder / f"{path.stem}-cvd-{kind}.png"
            simulate_cvd(rgb, matrix).save(target)
            written.append(target)
    return written


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--image", type=Path, nargs="*", default=None)
    parser.add_argument("--outdir", type=Path, default=None)
    parser.add_argument("--theme", choices=("noir", "paper"), default="noir")
    args = parser.parse_args()
    if args.image:
        for path in args.image:
            for target in simulate_image(path, args.outdir):
                print(target)
        return 0
    close = palette_report(args.theme)
    for kind, a, b, normal, simulated in close:
        print(f"CLOSE  {kind}: {a} vs {b}: Delta E {normal:.0f} -> {simulated:.0f}; "
              "label these, never rely on colour alone")
    print(f"{len(close)} close pairs under protanopia/deuteranopia/tritanopia ({args.theme}); "
          f"threshold Delta E {CLOSE:.0f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
