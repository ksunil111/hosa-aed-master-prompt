"""Draw the M-03 layout directions as low-fidelity previews for the layout vote.

Plain words: this turns the boxes in design/layouts.py into pictures the team lead can compare.
Panels, headers, the title, the chips and the pulse ribbon use the real token colours, fonts and
sizes. Body text is drawn as grey bars ("greeked") on its measured lines, and every figure is a
labelled placeholder sketch, so no preview can be mistaken for a result. Each preview is 1600 px
wide (MISSION.md 16.3); a contact sheet puts all of them side by side.

    python design/layouts.py      # runs the checks, then calls render_all()
"""

from __future__ import annotations

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.collections import PatchCollection  # noqa: E402
from matplotlib.colors import to_rgb  # noqa: E402
from matplotlib.patches import Circle, Ellipse, FancyBboxPatch, Rectangle  # noqa: E402

from design import layouts as L  # noqa: E402
from design import textfit as tf  # noqa: E402
from design import vascera_style as vs  # noqa: E402

PREVIEW_PX = 1600
NOTE = "Layout preview: placeholder figures, body text greeked, not results"
STAT_PT = 160  # the floor of the 160-200 pt stat-number range (MISSION.md 10.6)
RENDERS = (("A", None), ("B", None), ("C", None), ("A", "paper"))  # (direction, theme override)


def _panel(ax, x, y, w, h, d, c, fill=None, dash=False):
    if d.panels or fill:
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size="
                                    f"{L.G['panel_radius']}", fc=fill or c["panel"], alpha=0.85,
                                    ec=c["panel_line"], lw=1.0, ls=(0, (4, 3)) if dash else "-"))
    else:  # editorial: a hairline rule over the section instead of a panel
        ax.plot([x, x + w], [y, y], color=c["text_secondary"], lw=1.0)


def _greek(ax, lines, x, y, pt, pitch_in, color):
    """One bar per word, where the word would sit on its measured line."""
    rects, space, xh = [], L.text_len_in(" ", "Segoe UI", pt), 0.45 * pt / 72
    for i, line in enumerate(lines):
        base, cx = y + (i + 0.78) * pitch_in, x
        for word in line.split():
            width = L.text_len_in(word, "Segoe UI", pt)
            rects.append(Rectangle((cx, base - xh), width, xh))
            cx += width + space
    ax.add_collection(PatchCollection(rects, facecolor=color, edgecolor="none", alpha=0.5))


def _header(ax, b, x, y, c):
    index, words = L.header_parts(b)
    if index:
        ax.text(x, y, index, fontsize=b.header_pt, family="Consolas", color=c["field_cyan"],
                va="top")
        x += L.text_len_in(index + "  ", "Consolas", b.header_pt)
    ax.text(x, y, words, fontsize=b.header_pt, family="Bahnschrift", fontweight="semibold",
            color=c["text_primary"], va="top")


def _section(ax, fig, b, d, c):
    _panel(ax, b.x, b.y, b.w, b.h, d, c)
    x, y = b.x + d.pad, b.y + d.pad
    if b.title:
        _header(ax, b, x, y + (0 if d.panels else 0.15), c)
    if b.kind == "header":
        return
    words, cap = L.words_for(b, d), L.capacity(b, d)
    fit = L.body_fit(b, d, words)
    _greek(ax, fit.lines, x, y + L.header_height(b), b.body_pt, fit.line_pitch_pt / 72,
           c["text_secondary"])
    short = cap < b.target[0]
    ax.text(b.x + b.w - d.pad, b.y + b.h - 0.1, f"{words} words" + (
        f" (target {b.target[0]}+)" if short else ""), ha="right", va="bottom", fontsize=20,
        family="Consolas", color=c["alarm_amber"] if short else c["text_muted"])


def _arc(ax, x0, x1, base, height, color):
    t = np.linspace(0, np.pi, 80)
    vs.glow_line(ax, (x0 + x1) / 2 + (x1 - x0) / 2 * np.cos(t), base - height * np.sin(t), color)


def _hero(ax, r, c):
    """Placeholder sketch of F01: chest on a mattress, pad with 4 coils, field arcs, one dim lung
    region. The arcs are drawn, not computed; the real hero uses computed field lines (11.2)."""
    x, y, w, h = r
    cx, floor = x + w / 2, y + h * 0.86
    ax.add_patch(Rectangle((x + w * 0.1, floor), w * 0.8, h * 0.05, fc=c["panel_line"]))
    ax.add_patch(Ellipse((cx, y + h * 0.5), w * 0.56, h * 0.66, fc=c["panel"], ec=c["panel_line"],
                         lw=2, alpha=0.9))
    for side in (-1, 1):
        ax.add_patch(Ellipse((cx + side * w * 0.12, y + h * 0.47), w * 0.17, h * 0.44,
                             fc=c["lung_violet"], alpha=0.28))
    pad_x = [cx + w * k for k in (-0.18, -0.06, 0.06, 0.18)]
    for px in pad_x:
        ax.add_patch(Ellipse((px, floor - h * 0.02), w * 0.07, h * 0.03, fc="none",
                             ec=c["field_cyan"], lw=2))
    for k in range(1, 4):
        for px in pad_x[1:3]:
            _arc(ax, px - w * 0.03 * k, px + w * 0.03 * k, floor - h * 0.03, h * 0.12 * k,
                 c["field_cyan"])
    halo = (cx + w * 0.12, y + h * 0.36)
    ax.add_patch(Ellipse(halo, w * 0.1, h * 0.16, fc=c["alarm_amber"], alpha=0.2,
                         ec=c["alarm_amber"], lw=2))
    for (px, py), (lx, ly), text in (
            (halo, (x + w * 0.72, y + h * 0.12), "Breathes, but no pulse"),
            ((pad_x[3], floor - h * 0.02), (x + w * 0.72, y + h * 0.99),
             "Pad under the sheet, no skin contact")):
        lx = min(lx, x + w - L.text_len_in(text, "Consolas", 22) - 0.3)
        ax.plot([px, lx], [py, ly], color=c["text_secondary"], lw=1.5)
        ax.add_patch(Circle((px, py), 0.08, fc=c["text_secondary"]))
        ax.text(lx + 0.1, ly, text, fontsize=22, family="Consolas", color=c["text_secondary"],
                va="center")


def _atlas(ax, r, c):
    x, y, w, h = r
    u, v = np.meshgrid(np.linspace(0, 1, 160), np.linspace(0, 1, 120))
    ax.imshow(1 / (1 + np.exp(10 * (u + 0.5 * v - 0.8))), extent=[x, x + w, y + h, y],
              cmap="noir_ice", vmin=0, vmax=1, aspect="auto", zorder=1)
    for shift in (0.0, 0.18):
        vv = np.linspace(0, 1, 50)
        vs.glow_line(ax, x + w * (0.65 - shift - 0.5 * vv + 0.4), y + h * vv, c["field_cyan"])


def _curve(ax, r, c):
    x, y, w, h = r
    s = np.linspace(0, 1, 200)
    ax.plot([x, x, x + w], [y, y + h, y + h], color=c["panel_line"], lw=1.5)
    ax.plot(x + w * s, y + h - h * 0.8 * (1 - np.exp(-1.8 * s)), color=c["data_grey"], lw=2.4)
    vs.glow_line(ax, x + w * s, y + h - h * 0.9 * (1 - np.exp(-4 * s)), c["field_cyan"])
    k = 70
    ax.add_patch(Circle((x + w * s[k], y + h - h * 0.9 * (1 - np.exp(-4 * s[k]))), 0.35,
                        fc="none", ec=c["alarm_amber"], lw=3))


def _bench(ax, r, c, pending: bool = False):
    x, y, w, h = r
    span = w * (0.62 if pending else 1.0)
    ax.add_patch(Rectangle((x, y + h * 0.42), span, h * 0.14, fc=c["data_grey"], alpha=0.45))
    for k, dy in enumerate((0.15, 0.32, 0.7, 0.85)):
        ax.add_patch(Circle((x + span * (0.15 + 0.22 * k), y + h * dy), 0.16, fc=c["ok_green"]))
    if pending:
        side = min(h * 0.38, w * 0.08)
        for k in range(4):
            ax.add_patch(Rectangle((x + w * 0.68 + (k % 2) * (side + 0.3),
                                    y + h * 0.1 + (k // 2) * (side + 0.3)), side, side,
                                   fc="none", ec=c["text_muted"], lw=1.5, ls=(0, (3, 3))))


def _map(ax, r, c):
    x, y, w, h = r
    t = np.linspace(0, 2 * np.pi, 9)[:-1]
    rad = np.array([0.42, 0.47, 0.39, 0.5, 0.44, 0.36, 0.48, 0.4])
    ax.fill(x + w / 2 + w * rad * np.cos(t), y + h / 2 + h * rad * np.sin(t),
            fc=c["panel_line"], ec=c["text_muted"], lw=1.5)
    for px, py in ((0.4, 0.4), (0.55, 0.6), (0.62, 0.35), (0.35, 0.62)):
        ax.add_patch(Circle((x + w * px, y + h * py), 0.13, fc=c["text_primary"]))


MOTIFS = {"F01": _hero, "F04": _atlas, "F07": _curve, "F12": _bench, "F13": _map}


def _figure(ax, fig, b, d, c):
    fid = b.name.split(":")[1]
    if fid != "F01" or not d.panels:
        _panel(ax, b.x, b.y, b.w, b.h, d, c, fill=c["panel_alt"], dash=True)
    right = min([o.x for o in d.boxes if o.on == b.name] + [b.x + b.w]) - 0.5
    inner = (b.x + 0.5, b.y + 1.65, right - b.x - 0.5, b.h - 2.4)
    if fid == "F12" and "F18" in b.title:
        _bench(ax, inner, c, pending=True)
    else:
        MOTIFS[fid](ax, inner, c)
    vs.chip(fig, b.evidence, "placeholder", x_in=b.x + 0.15, y_in=b.y + 0.15)
    ax.text(b.x + 0.15, b.y + 0.8, b.title, fontsize=24, family="Bahnschrift",
            color=c["text_primary"], va="top")
    ax.text(b.x + 0.15, b.y + b.h - 0.12, "Placeholder, not data", fontsize=20,
            family="Consolas", color=c["text_muted"], va="bottom")


def _stat(ax, fig, b, d, c):
    tile = (b.w - L.G["gutter"]) / 2
    accent = c["alarm_amber"] if b.evidence == "PROJECTED" else c["field_cyan"]
    for k in range(2):
        x = b.x + k * (tile + L.G["gutter"])
        _panel(ax, x, b.y, tile, b.h, d, c)
        base = b.y + 0.2 + 0.7 * STAT_PT / 72  # cap height of Bahnschrift is about 0.7 em
        ax.text(x + 0.25, base, "##", fontsize=STAT_PT, family="Bahnschrift",
                fontweight="bold", color=accent, va="baseline")
        ax.add_patch(Rectangle((x + 0.25, base + 0.2), tile * 0.6, 0.16,
                               fc=c["text_secondary"], alpha=0.5))
        vs.chip(fig, b.evidence, "", x_in=x + 0.25, y_in=base + 0.5)


def _ribbon(ax, fig, b, d, c):
    res = d.box("sec:results")
    x = np.linspace(b.x, b.x + b.w, 3000)
    phase = ((x - b.x) % 1.7) / 1.7
    beat = (np.exp(-((phase - 0.3) / 0.02) ** 2) - 0.3 * np.exp(-((phase - 0.35) / 0.025) ** 2)
            + 0.18 * np.exp(-((phase - 0.6) / 0.06) ** 2))
    flat = (x > res.x + 1.0) & (x < res.x + res.w - 1.0)
    y = b.y + b.h * 0.8 - b.h * 0.7 * np.where(flat, 0.0, beat)
    vs.glow_line(ax, np.where(flat, np.nan, x), y, c["pulse_crimson"])
    ax.plot(x[flat], y[flat], color=c["alarm_amber"], lw=22, alpha=0.12, solid_capstyle="round")
    vs.glow_line(ax, x[flat], y[flat], c["alarm_amber"])


def _masthead(ax, fig, b, d, c):
    if b.kind in ("title", "subtitle"):
        title = b.kind == "title"
        text, pt = (L.TITLE, L.SIZE["title"]) if title else (L.SUBTITLE, L.SIZE["subtitle"])
        fit = L.title_fit(b, text, pt, title)
        ax.text(b.x + 0.1, b.y + 0.05, "\n".join(fit.lines), fontsize=pt, family="Bahnschrift",
                fontweight="bold" if title else "normal", va="top", linespacing=L.LEADING_EM,
                color=c["text_primary"] if title else c["text_secondary"])
    elif b.kind == "idstrip":
        for x, label, value, _ in L.id_slots(b):
            ax.text(x, b.y, label, fontsize=20, family="Consolas", color=c["text_muted"], va="top")
            ax.text(x, b.y + 0.33, value, fontsize=24, family="Consolas",
                    color=c["text_secondary"], va="top")
    elif b.kind == "legend":
        for x, y, name, _ in L.legend_chips(b):
            vs.chip(fig, name, "", x_in=x, y_in=y)
    elif b.kind == "brand":
        t = np.linspace(0, 6 * np.pi, 400)
        rad = b.h * 0.08 + b.h * 0.4 * t / t[-1]
        cx, cy = b.x + b.h / 2, b.y + b.h / 2
        vs.glow_line(ax, cx + rad * np.cos(t), cy + rad * np.sin(t), c["field_cyan"])
        ax.text(b.x + b.h + 0.3, cy, "V A S C E R A", fontsize=64, family="Bahnschrift",
                fontweight="bold", color=c["text_primary"], va="center")


DRAW = {"section": _section, "header": _section, "figure": _figure, "stat": _stat,
        "ribbon": _ribbon}


def _background(ax, d, c, theme):
    w, h = L.G["w"], L.G["h"]
    if theme == "noir":  # radial vignette: bg_deep in the middle, bg_void at the edges
        yy, xx = np.mgrid[0:1:180j, 0:1:240j]
        r = np.clip(np.hypot((xx - 0.5) / 0.75, (yy - 0.45) / 0.75), 0, 1)[..., None]
        rgb = (1 - r) * np.array(to_rgb(c["bg_deep"])) + r * np.array(to_rgb(c["bg_void"]))
        ax.imshow(rgb, extent=[0, w, h, 0], interpolation="bilinear", aspect="auto", zorder=-10)
    else:
        ax.add_patch(Rectangle((0, 0), w, h, fc=c["bg_void"], zorder=-10))
    for k in range(1, 13):  # faint column guides, so reviewers can see the grid
        ax.add_patch(Rectangle((L.col_x(k), L.G["margin"]), L.G["col_w"],
                               h - 2 * L.G["margin"], fc=c["field_cyan"],
                               alpha=0.025 if theme == "noir" else 0.012, zorder=-9))


def render(d: L.Direction, theme: str | None = None, out=None, width_px: int = PREVIEW_PX):
    """Draw one direction (optionally in the other theme) and save a PNG preview."""
    theme = theme or d.theme
    colors = vs.apply_theme(theme)
    w, h = L.G["w"], L.G["h"]
    fig = plt.figure(figsize=(w, h))
    ax = fig.add_axes([0, 0, 1, 1])
    _background(ax, d, colors, theme)
    for b in d.boxes:
        DRAW.get(b.kind, _masthead)(ax, fig, b, d, colors)
    ax.text(w - L.G["margin"], h - 0.4, f"M-03 direction {d.key}: {d.name} ({theme} theme). "
            f"{NOTE}", ha="right", va="center", fontsize=20, family="Consolas",
            color=colors["text_muted"])
    ax.set_xlim(0, w)
    ax.set_ylim(h, 0)
    ax.set_axis_off()
    out = out or L.OUT / f"M03-{d.key}-{d.name.lower().replace(' ', '-')}-{theme}-CONCEPT.png"
    fig.savefig(out, dpi=width_px / w, metadata={"Software": None})
    plt.close(fig)
    return out


def contact_sheet(paths, out, thumb_px: int = 1200):
    """2 x 2 grid of the previews with a label strip above each."""
    from PIL import Image, ImageDraw, ImageFont

    thumbs = [Image.open(p).convert("RGB") for p in paths]
    tw = thumb_px
    th = round(thumbs[0].height * tw / thumbs[0].width)
    label_h, gap = 56, 24
    sheet = Image.new("RGB", (2 * tw + 3 * gap, 2 * (th + label_h) + 3 * gap), "#05080F")
    path, variation = tf.font_for("Bahnschrift", True)
    font = ImageFont.truetype(str(path), 34)
    font.set_variation_by_name(variation)
    draw = ImageDraw.Draw(sheet)
    for i, (img, p) in enumerate(zip(thumbs, paths)):
        x = gap + (i % 2) * (tw + gap)
        y = gap + (i // 2) * (th + label_h + gap)
        key, theme = RENDERS[i]
        d = L.DIRECTIONS[key]
        draw.text((x, y + 8), f"{d.key}  {d.name} ({theme or d.theme} theme)", fill="#EAF1FB",
                  font=font)
        sheet.paste(img.resize((tw, th), Image.LANCZOS), (x, y + label_h))
    sheet.save(out, optimize=True)
    return out


def render_all() -> list:
    L.OUT.mkdir(parents=True, exist_ok=True)
    paths = [render(L.DIRECTIONS[key], theme) for key, theme in RENDERS]
    return paths + [contact_sheet(paths, L.OUT / "M03-contact-sheet-CONCEPT.png")]
