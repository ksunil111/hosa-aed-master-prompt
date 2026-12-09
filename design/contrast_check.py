"""Contrast and colour-map checks for design/tokens.json (MISSION.md 10.3, gate G14).

Plain words: text must stand out from the panel behind it. The WCAG contrast ratio runs from
1:1 (invisible) to 21:1 (black on white). MISSION.md 10.3 sets the floors: body text at least
7:1, other text at least 4.5:1. This script checks every text colour in the tokens against every
background it can sit on, for both themes. It also checks that the noir_ice colour map only gets
lighter from one end to the other (CIELAB lightness L*), so a brighter cell always means a bigger
value, and that pulse_field gets darker to its middle and lighter again.

    python design/contrast_check.py      # exit 1 on any FAIL; WARN lines do not fail
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from design import vascera_style as vs  # noqa: E402

ACCENTS = ("field_cyan", "pulse_crimson", "alarm_amber", "lung_violet", "ok_green")


def hex_rgb(value: str) -> np.ndarray:
    value = value.lstrip("#")
    return np.array([int(value[i:i + 2], 16) for i in (0, 2, 4)], dtype=float) / 255.0


def _linear(rgb: np.ndarray) -> np.ndarray:
    return np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)


def luminance(color: str) -> float:
    return float(_linear(hex_rgb(color)) @ np.array([0.2126, 0.7152, 0.0722]))


def contrast(a: str, b: str) -> float:
    """WCAG 2 contrast ratio between two hex colours."""
    hi, lo = sorted((luminance(a), luminance(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def lightness(rgb: np.ndarray) -> np.ndarray:
    """CIELAB L* (D65) of sRGB rows in [0, 1]."""
    y = _linear(np.atleast_2d(rgb)) @ np.array([0.2126, 0.7152, 0.0722])
    f = np.where(y > (6 / 29) ** 3, np.cbrt(y), y / (3 * (6 / 29) ** 2) + 4 / 29)
    return 116 * f - 16


def theme_checks(theme: str) -> list[tuple[str, str]]:
    """(status, message) rows for one theme."""
    pal = vs.palette(theme)
    c, chips = pal["color"], pal["chip"]
    floor = vs.load_tokens()["contrast_floor"]
    rows: list[tuple[str, str]] = []

    def rule(fg_name, fg, bg_name, bg, minimum, fail=True, note=""):
        ratio = contrast(fg, bg)
        status = "PASS" if ratio >= minimum else ("FAIL" if fail else "WARN")
        rows.append((status, f"{theme:5} {fg_name} on {bg_name}: {ratio:.2f}:1 (floor {minimum}){note}"))

    for bg in ("panel", "panel_alt", "bg_deep", "bg_void"):
        rule("text_primary", c["text_primary"], bg, c[bg], floor["body"])
    for bg in ("panel", "panel_alt", "bg_deep"):
        rule("text_secondary", c["text_secondary"], bg, c[bg], floor["secondary"])
    for name in ACCENTS:  # stat numbers and direct labels are set in accent colours
        rule(name, c[name], "panel", c["panel"], floor["secondary"])
    rule("text_muted", c["text_muted"], "panel", c["panel"], floor["secondary"], fail=False,
         note=" -> tick marks and hairlines only, never text a judge must read")
    for name, spec in chips.items():
        if spec["fill"] == "none":
            rule(f"chip {name} text", spec["text"], "panel", c["panel"], floor["secondary"])
        else:
            rule(f"chip {name} text", spec["text"], "its fill", spec["fill"], floor["secondary"])
    return rows


def colormap_checks() -> list[tuple[str, str]]:
    import matplotlib

    vs.register_colormaps()
    rows = []
    samples = np.linspace(0, 1, 256)
    ice = lightness(matplotlib.colormaps["noir_ice"](samples)[:, :3])
    ok = bool(np.all(np.diff(ice) > 0))
    rows.append(("PASS" if ok else "FAIL",
                 f"noir_ice L* rises monotonically {ice[0]:.0f} -> {ice[-1]:.0f}"))
    field = lightness(matplotlib.colormaps["pulse_field"](samples)[:, :3])
    mid = int(np.argmin(field))
    ok = bool(np.all(np.diff(field[:mid + 1]) <= 0) and np.all(np.diff(field[mid:]) >= 0))
    rows.append(("PASS" if ok else "FAIL",
                 f"pulse_field L* falls to the centre ({field[mid]:.0f}) and rises again"))
    gap = abs(field[0] - field[-1])
    rows.append(("PASS" if gap <= 10 else "WARN",
                 f"pulse_field end lightness {field[0]:.0f} vs {field[-1]:.0f} (gap {gap:.0f} L*; "
                 "above 10 the two sides look unequally strong)"))
    return rows


def main() -> int:
    rows = theme_checks("noir") + theme_checks("paper") + colormap_checks()
    for status, message in rows:
        print(f"{status}  {message}")
    fails = sum(status == "FAIL" for status, _ in rows)
    warns = sum(status == "WARN" for status, _ in rows)
    print(f"\n{len(rows)} checks: {fails} fail, {warns} warn")
    return 1 if fails else 0


if __name__ == "__main__":
    raise SystemExit(main())
