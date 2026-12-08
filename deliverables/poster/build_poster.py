"""Build an evidence-labeled, editable 48 x 36 in HOSA poster.

The poster reports the evidence currently in the repository. Planned phantom
work is explicitly marked as not completed; no clinical or diagnostic claim is
made. Charts are regenerated from project source tables when the poster builds.
"""

import argparse
import math
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt


ROOT = Path(__file__).resolve().parents[2]
ANALYSIS = ROOT / "research" / "analysis"
sys.path.insert(0, str(ANALYSIS))
import poster_numbers as poster_numbers  # noqa: E402


NAVY = RGBColor(20, 45, 70)
TEAL = RGBColor(0, 115, 125)
PAPER = RGBColor(248, 251, 252)
WHITE = RGBColor(255, 255, 255)
INK = RGBColor(37, 51, 62)
MUTED = RGBColor(76, 91, 103)
PALE_TEAL = RGBColor(226, 242, 242)
PALE_BLUE = RGBColor(235, 242, 247)
FONT = "Arial"


def add_text(slide, text, x, y, width, height, size, color, bold=False):
    box = slide.shapes.add_textbox(x, y, width, height)
    frame = box.text_frame
    frame.clear()
    frame.word_wrap = True
    frame.margin_left = Inches(0.06)
    frame.margin_right = Inches(0.06)
    frame.margin_top = Inches(0.03)
    frame.margin_bottom = Inches(0.03)
    frame.vertical_anchor = MSO_ANCHOR.TOP
    for index, line in enumerate(text.split("\n")):
        paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        paragraph.alignment = PP_ALIGN.LEFT
        paragraph.space_after = Pt(size * 0.28)
        paragraph.line_spacing = 1.0
        run = paragraph.add_run()
        run.text = line
        run.font.name = FONT
        run.font.size = Pt(size)
        run.font.bold = bold
        run.font.color.rgb = color
    return box


def add_card(slide, x, y, width, height, title, fill=WHITE):
    card = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, x, y, width, height
    )
    card.fill.solid()
    card.fill.fore_color.rgb = fill
    card.line.color.rgb = RGBColor(216, 226, 232)
    add_text(
        slide,
        title,
        x + Inches(0.28),
        y + Inches(0.19),
        width - Inches(0.56),
        Inches(0.75),
        48,
        NAVY,
        bold=True,
    )


def add_picture(slide, path, x, y, width, height, description):
    with Image.open(path) as image:
        image_width, image_height = image.size
    scale = min(width / image_width, height / image_height)
    placed_width = int(image_width * scale)
    placed_height = int(image_height * scale)
    left = x + (width - placed_width) // 2
    top = y + (height - placed_height) // 2
    picture = slide.shapes.add_picture(
        str(path), left, top, width=placed_width, height=placed_height
    )
    picture._element.nvPicPr.cNvPr.set("descr", description)
    return picture


def create_hand_figure(output):
    data = poster_numbers.read_hand_test(ROOT / "PROJECT.md")
    values = poster_numbers.hand_test_stats(data)
    baseline_mean = values["lhr_mean"]
    prediction = values["lhr_pi95"]
    data = data.copy()
    data["delta"] = data["lhr"] - baseline_mean

    fig, ax = plt.subplots(figsize=(10.5, 5.8))
    ax.axhspan(-prediction, prediction, color="#D9EEEB", alpha=0.9,
               label="95% prediction band for new baseline")
    ax.axhline(0, color="#536575", linewidth=1.2)
    styles = {
        "Baseline": ("#137C78", "o", "Baseline"),
        "Hand 2 cm": ("#D26936", "s", "Hand at 2 cm"),
        "Hand 1 cm": ("#A84A48", "D", "Hand at 1 cm"),
    }
    for step, (color, marker, label) in styles.items():
        subset = data[data["step"] == step]
        ax.scatter(subset["run"], subset["delta"], color=color, marker=marker,
                   s=95, zorder=3, label=label)
    touch = data[data["step"] == "Hand touch"].iloc[0]
    touch_delta = touch["delta"]
    ax.annotate(
        f"Run 7 touch: {touch_delta:,.0f} counts (off scale)",
        xy=(7, -121),
        xytext=(4.2, -111),
        fontsize=12,
        color="#6D3D3A",
        arrowprops={"arrowstyle": "->", "color": "#6D3D3A"},
    )
    ax.set(
        xlabel="Recorded step",
        ylabel="LHR change from five-baseline mean (counts)",
        title="MEASURED - onboard coil, one session",
        xticks=range(1, 9),
        ylim=(-130, 38),
    )
    ax.grid(axis="y", alpha=0.25)
    ax.tick_params(labelsize=14)
    ax.xaxis.label.set_size(15)
    ax.yaxis.label.set_size(15)
    ax.title.set_size(16)
    ax.legend(
        loc="lower center", bbox_to_anchor=(0.5, 1.12), ncol=2,
        frameon=False, fontsize=13,
    )
    fig.tight_layout(rect=(0, 0, 1, 0.92))
    fig.savefig(output, dpi=300, facecolor="white")
    plt.close(fig)


def create_signal_figure(output):
    data = pd.read_csv(ANALYSIS / "signal-estimate-SIMULATED.csv")
    selected = data[
        data["target"].eq("balloon")
        & data["case"].eq("in air")
        & data["distance_cm"].isin([3, 5, 7])
    ]
    fig, ax = plt.subplots(figsize=(10.5, 5.8))
    colors = {2.0: "#137C78", 4.0: "#D26936", 6.0: "#5869A4"}
    for frequency in sorted(selected["freq_MHz"].unique()):
        curve = selected[selected["freq_MHz"] == frequency].sort_values(
            "distance_cm"
        )
        ax.plot(
            curve["distance_cm"],
            curve["pulse_dRp_over_Rp_ppm"].abs(),
            marker="o",
            linewidth=3,
            markersize=8,
            color=colors.get(float(frequency), "#596773"),
            label=f"{frequency:g} MHz scenario",
        )
    ax.set_yscale("log")
    ax.set(
        xlabel="Coil face to vessel center (cm)",
        ylabel="MODELED |dRp/Rp| per beat (ppm)",
        title="MODELED - physics estimate, not a detection limit",
        xticks=[3, 5, 7],
    )
    ax.grid(which="both", alpha=0.22)
    ax.tick_params(labelsize=14)
    ax.xaxis.label.set_size(15)
    ax.yaxis.label.set_size(15)
    ax.title.set_size(16)
    ax.legend(frameon=False, fontsize=13)
    fig.tight_layout()
    fig.savefig(output, dpi=300, facecolor="white")
    plt.close(fig)


def add_shield_range_labels(ax, ranges):
    """Place range text in the fixed right edge of the axes, never beyond data bounds."""
    for y, (_, low, high) in enumerate(ranges):
        label_y = 0.25 if y == 0 else 0.75
        ax.text(
            0.96,
            label_y,
            f"{low:.1e} to {high:.1e}",
            transform=ax.transAxes,
            ha="right",
            va="center",
            fontsize=13,
            color="#25333E",
            bbox={"facecolor": "white", "edgecolor": "none",
                  "boxstyle": "round,pad=0.15"},
            zorder=5,
        )


def create_shield_figure(output):
    data = pd.read_csv(ANALYSIS / "results" / "MODELED-shield-attenuation.csv")
    metal = data[data["shield"].str.contains(r"Al foil|Cu foil", case=False)]
    film = data[data["shield"].str.contains("Resistive film", case=False)]
    if metal.empty or film.empty:
        raise ValueError("shield attenuation source is missing metal or film rows")
    ranges = [
        ("Solid metal foil", metal["signal_ratio"].min(), metal["signal_ratio"].max()),
        ("Resistive film", film["signal_ratio"].min(), film["signal_ratio"].max()),
    ]
    fig, ax = plt.subplots(figsize=(9.5, 4.3))
    for y, (label, low, high) in enumerate(ranges):
        ax.hlines(y, low, high, color=["#A84A48", "#137C78"][y], linewidth=9)
        ax.scatter([low, high], [y, y],
                   color=["#A84A48", "#137C78"][y], s=70, zorder=3)
    add_shield_range_labels(ax, ranges)
    ax.set_xscale("log")
    ax.set_yticks([0, 1], [item[0] for item in ranges])
    ax.set_xlim(1e-8, 2)
    ax.set_xlabel("Modeled fraction of unshielded signal retained")
    ax.set_title("MODELED - conditional on shield being in the signal path")
    ax.grid(axis="x", which="both", alpha=0.22)
    ax.tick_params(labelsize=13)
    ax.xaxis.label.set_size(14)
    ax.title.set_size(15)
    ax.yaxis.set_tick_params(labelsize=13)
    fig.tight_layout()
    fig.savefig(output, dpi=300, facecolor="white")
    plt.close(fig)


def make_figures(directory):
    directory.mkdir(parents=True, exist_ok=True)
    paths = {
        "hand": directory / "MEASURED-poster-onboard-hand-test.png",
        "signal": directory / "MODELED-poster-signal-depth.png",
        "shield": directory / "MODELED-poster-shield-range.png",
    }
    create_hand_figure(paths["hand"])
    create_signal_figure(paths["signal"])
    create_shield_figure(paths["shield"])
    return paths


def add_section(slide, x, y, width, height, title, icon_path=None, fill=WHITE):
    """Add a poster card and a 48-point heading, with optional section icon."""
    card = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, x, y, width, height
    )
    card.fill.solid()
    card.fill.fore_color.rgb = fill
    card.line.color.rgb = RGBColor(216, 226, 232)
    if icon_path:
        add_picture(
            slide, icon_path, x + Inches(0.28), y + Inches(0.19),
            Inches(0.64), Inches(0.64), f"{title} section icon",
        )
        title_x = x + Inches(1.02)
    else:
        title_x = x + Inches(0.28)
    add_text(
        slide, title, title_x, y + Inches(0.18),
        x + width - Inches(0.24) - title_x, Inches(0.72),
        48, NAVY, bold=True,
    )
    return card


def build_poster(width_in, height_in, output, figures_dir=None):
    """Build the evidence-labeled, self-contained HOSA poster from repo sources."""
    if not math.isfinite(width_in) or not math.isfinite(height_in):
        raise ValueError("Poster width and height must be finite numbers.")
    if (width_in, height_in) != (48, 36):
        raise ValueError("The verified HOSA poster size is exactly 48 x 36 inches.")
    if output.suffix.lower() != ".pptx":
        raise ValueError("Poster output path must use the .pptx extension.")

    from build_design_assets import main as build_design_assets

    build_design_assets()
    figures = make_figures(figures_dir or ROOT / "research" / "figures")
    assets = ROOT / "deliverables" / "poster" / "figures"
    presentation = Presentation()
    presentation.slide_width = Inches(48)
    presentation.slide_height = Inches(36)
    presentation.core_properties.title = "A Pulse Beneath the Surface"
    presentation.core_properties.subject = (
        "Evidence-labeled Vascera bench and saline-phantom research poster"
    )
    presentation.core_properties.author = ""
    slide = presentation.slides.add_slide(presentation.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = PAPER

    # Full-width title banner; ECG line and lung art are decorative only.
    banner = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, 0, 0, Inches(48), Inches(3.55)
    )
    banner.fill.solid()
    banner.fill.fore_color.rgb = NAVY
    banner.line.fill.background()
    add_picture(
        slide, assets / "REAL-DECOR-ECG-title-line.png",
        Inches(0.5), Inches(1.03), Inches(46.5), Inches(1.55),
        "Decorative ECG line; not measured data.",
    )
    add_picture(
        slide, assets / "REAL-DECOR-lung-vessel-line-art-banner.png",
        Inches(42.3), Inches(0.28), Inches(4.9), Inches(2.95),
        "Decorative lung and vessel line art; not clinical evidence.",
    )
    add_text(
        slide, "A Pulse Beneath the Surface",
        Inches(0.82), Inches(0.28), Inches(40.8), Inches(1.15),
        78, WHITE, bold=True,
    )
    add_text(
        slide, "Can an external coil measure each beat in a saline phantom?",
        Inches(0.86), Inches(1.72), Inches(40.4), Inches(0.62),
        30, WHITE, bold=True,
    )
    add_text(
        slide,
        "[TEAM NAMES]   |   [DIVISION]   |   [CHAPTER #]   |   [SCHOOL]   |   [FLORIDA HOSA]",
        Inches(0.86), Inches(2.83), Inches(40.3), Inches(0.35),
        18, WHITE,
    )

    # The abstract stays concise and reports the main evidence and its limit.
    add_section(
        slide, Inches(0.58), Inches(3.78), Inches(46.84), Inches(2.52),
        "ABSTRACT", fill=PALE_TEAL,
    )
    abstract = (
        "This bench study asks whether an inductive sensor can measure each beat's volume pulse in saline and distinguish open from blocked flow. "
        "An onboard-coil hand check showed a proximity response, while a logbook summary found no saline-specific Rp change above drift. "
        "The external-coil phantom experiment has not been run. Physics models predict a small, depth-sensitive signal, but feasibility remains unknown."
    )
    add_text(
        slide, abstract, Inches(0.9), Inches(4.72), Inches(46.15), Inches(1.3),
        24, INK,
    )

    col_w = Inches(15.35)
    x1, x2, x3 = Inches(0.58), Inches(16.34), Inches(32.10)
    y0 = Inches(6.55)

    # Left column: why the question matters, what is planned, and how it is tested.
    add_section(slide, x1, y0, col_w, Inches(5.0), "TAMPA BAY CONTEXT")
    add_text(
        slide,
        "PUBLIC DATA: Venous thromboembolism (VTE) includes deep-vein thrombosis and pulmonary embolism (PE). The CDC estimates up to 900,000 U.S. VTE cases and 60,000-100,000 related deaths each year [1]. These are national VTE estimates, not local PE counts. Hillsborough County's 2023 population estimate was 1,489,634 [2]; reviewed sources do not give a local PE rate or care-access gap.\n\n"
        "This project tests a health-sensing idea with a bench phantom; it does not study patients.",
        x1 + Inches(0.32), y0 + Inches(1.02), col_w - Inches(0.64), Inches(3.65),
        24, INK,
    )

    yq = Inches(11.78)
    add_section(
        slide, x1, yq, col_w, Inches(4.15), "RESEARCH QUESTION",
        assets / "REAL-ICON-question.png", PALE_BLUE,
    )
    add_text(
        slide,
        "Can a TI LDC1101 with an external coil measure per-beat volume change in a saline phantom and distinguish pulsing from non-pulsing flow at 3, 5, and 7 cm?\n\n"
        "Primary endpoint: Rp amplitude at the beat frequency, as parts per million of baseline.",
        x1 + Inches(0.32), yq + Inches(1.02), col_w - Inches(0.64), Inches(2.92),
        24, INK,
    )

    ym = Inches(16.15)
    add_section(
        slide, x1, ym, col_w, Inches(15.18), "METHODS",
        assets / "REAL-ICON-method.png",
    )
    methods = (
        "The research target is a bench sensor and saline-flow phantom; no people or animals were tested.\n\n"
        "MEASURED check: on 2026-10-24, the onboard coil recorded five baseline readings and one reading each with a hand at 2 cm, 1 cm, and touch. We compared each hand reading with the baseline mean.\n\n"
        "PLANNED phantom test: use a TI LDC1101, external coil, and proposed 0.45% saline loop; compare pulsing and non-pulsing segments at 3/5/7 cm. One run is one data point. The planned 3-cm test uses a one-sided Welch test; secondary comparisons use Holm correction.\n\n"
        "Risks: baseline drift, motion coupling, unverified saline conductivity, and missing external-coil raw data. Source notes and analysis scripts are in this repository."
    )
    add_text(
        slide, methods, x1 + Inches(0.32), ym + Inches(1.02),
        col_w - Inches(0.64), Inches(13.72), 24, INK,
    )

    # Middle column: conceptual setup and the only available measured plot.
    add_section(
        slide, x2, y0, col_w, Inches(9.2), "RESEARCH SETUP",
        assets / "REAL-ICON-method.png", PALE_BLUE,
    )
    add_picture(
        slide, assets / "REAL-SCHEMATIC-device-pad-coils.png",
        x2 + Inches(0.38), y0 + Inches(1.02), col_w - Inches(0.76), Inches(7.15),
        "Conceptual setup: saline phantom above a mattress, external coil pad below, connected to LDC1101 and ESP32. Not to scale.",
    )
    add_text(
        slide, "CONCEPTUAL SCHEMATIC • NOT TO SCALE",
        x2 + Inches(0.35), y0 + Inches(8.25), col_w - Inches(0.7), Inches(0.52),
        18, MUTED, bold=True,
    )

    yr = Inches(16.0)
    add_section(
        slide, x2, yr, col_w, Inches(15.33), "RESULTS",
        assets / "REAL-ICON-results.png",
    )
    add_text(
        slide,
        "MEASURED, onboard coil: the hand at 2 cm shifted LHR by -46.6 counts; at 1 cm, -81.7 counts. Each hand condition was read once in one session, so this is a proximity check, not a detection limit.\n\n"
        "MEASURED, logbook summary: saline and distilled-water bags showed similar 3-4% Rp reductions; no saline-specific change rose above drift. Raw CSV is unavailable.\n\n"
        "MODELED: the estimated beat-linked Rp change is 4.9-14.8 ppm at 3 cm and 0.6-1.7 ppm at 5 cm. These estimates are not measurements or proof of detectability.",
        x2 + Inches(0.32), yr + Inches(1.02), col_w - Inches(0.64), Inches(6.05),
        24, INK,
    )
    add_picture(
        slide, figures["hand"],
        x2 + Inches(0.45), yr + Inches(7.18), col_w - Inches(0.9), Inches(7.25),
        "MEASURED onboard-coil LHR changes relative to five baseline readings. One hand reading per distance.",
    )
    add_text(
        slide,
        "MEASURED • onboard coil, one session. Source: PROJECT.md §6; calculations: poster_numbers.py.",
        x2 + Inches(0.35), yr + Inches(14.48), col_w - Inches(0.7), Inches(0.6),
        18, MUTED,
    )

    # Right column: a transparent model and conclusions with the diagnostic boundary.
    add_section(
        slide, x3, y0, col_w, Inches(14.0), "MODELED SIGNAL",
        assets / "REAL-ICON-results.png", PALE_BLUE,
    )
    add_text(
        slide,
        "MODELED physics scenarios estimate that the per-beat Rp signal gets smaller as coil-to-vessel distance increases. Coil Q and actual tank frequency are unmeasured. MEASURED: the 6,821 ppm spread between onboard-coil Rp baselines is drift, not per-beat noise; detectability is unknown.",
        x3 + Inches(0.32), y0 + Inches(1.02), col_w - Inches(0.64), Inches(3.5),
        24, INK,
    )
    add_picture(
        slide, figures["signal"],
        x3 + Inches(0.45), y0 + Inches(4.7), col_w - Inches(0.9), Inches(8.1),
        "MODELED per-beat Rp signal across three distance and frequency scenarios; not measured performance.",
    )
    add_text(
        slide,
        "MODELED • physics estimate, not a detection limit. Source: signal_estimate.py.",
        x3 + Inches(0.35), y0 + Inches(12.85), col_w - Inches(0.7), Inches(0.75),
        18, MUTED,
    )

    yc = Inches(20.85)
    add_section(
        slide, x3, yc, col_w, Inches(10.63), "CONCLUSIONS",
        assets / "REAL-ICON-conclusion.png",
    )
    conclusions = (
        "The available checks show that the onboard coil responds to nearby objects, but they do not answer whether an external coil can measure a saline heartbeat. The core phantom experiment and its noise floor are still missing.\n\n"
        "For Tampa Bay, the result is a research question—not a clinical finding. Vascera cannot diagnose pulmonary embolism. It is designed as an early-warning indicator that alerts caregivers to check further, such as ordering a CT scan. This concept is unvalidated; no patient data support it."
    )
    add_text(
        slide, conclusions, x3 + Inches(0.32), yc + Inches(1.02),
        col_w - Inches(0.64), Inches(8.7), 24, INK,
    )

    # Narrow footer keeps sources and acknowledgements traceable and private-safe.
    footer = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, 0, Inches(32.0), Inches(48), Inches(4.0)
    )
    footer.fill.solid()
    footer.fill.fore_color.rgb = NAVY
    footer.line.fill.background()
    add_text(
        slide, "REFERENCES",
        Inches(0.72), Inches(32.14), Inches(5.0), Inches(0.72),
        48, WHITE, bold=True,
    )
    refs = (
        "[1] CDC. Data and Statistics on Venous Thromboembolism (2025).  [2] U.S. Census Bureau. 2023 ACS 5-year estimate, Hillsborough County.\n"
        "[3] CDC. Testing and Diagnosis for Venous Thromboembolism (2024).  [4] Heijboer et al. N Engl J Med. 1993; PMID 8413431.  [5] Wells et al. Thromb Haemost. 1995; PMID 8772213."
    )
    add_text(
        slide, refs, Inches(5.55), Inches(32.2), Inches(41.8), Inches(1.55),
        18, WHITE,
    )
    add_text(
        slide,
        "Acknowledgement: project team and mentor (identities held outside this public repository).  |  Evidence labels: MEASURED / PUBLIC DATA / MODELED / PLANNED.",
        Inches(0.76), Inches(34.2), Inches(46.5), Inches(0.72),
        18, WHITE,
    )

    output.parent.mkdir(parents=True, exist_ok=True)
    presentation.save(output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--width-in", type=float, required=True)
    parser.add_argument("--height-in", type=float, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument(
        "--figures-dir",
        type=Path,
        default=ROOT / "research" / "figures",
        help="Directory for reproducible poster figure PNGs.",
    )
    args = parser.parse_args()
    build_poster(args.width_in, args.height_in, args.output, args.figures_dir)


if __name__ == "__main__":
    main()
