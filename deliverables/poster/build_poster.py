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
CORAL = RGBColor(232, 93, 93)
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
    icon_name = (
        "question" if "QUESTION" in title or "PUBLIC HEALTH" in title else
        "method" if "METHOD" in title else
        "conclusion" if "EVIDENCE" in title or "CONCLUSION" in title else
        "references" if "REFERENCES" in title else
        "results"
    )
    icon_path = (
        ROOT / "deliverables" / "poster" / "figures"
        / f"REAL-ICON-{icon_name}.png"
    )
    add_picture(
        slide, icon_path, x + Inches(0.25), y + Inches(0.18),
        Inches(0.52), Inches(0.52), f"Decorative {icon_name} section icon.",
    )
    add_text(
        slide,
        title,
        x + Inches(0.9),
        y + Inches(0.19),
        width - Inches(1.18),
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


def build_poster(width_in, height_in, output, figures_dir=None):
    if not math.isfinite(width_in) or not math.isfinite(height_in):
        raise ValueError("Poster width and height must be finite numbers.")
    if (width_in, height_in) != (48, 36):
        raise ValueError("The verified HOSA poster size is exactly 48 x 36 inches.")
    if output.suffix.lower() != ".pptx":
        raise ValueError("Poster output path must use the .pptx extension.")

    figures = make_figures(figures_dir or ROOT / "research" / "figures")
    presentation = Presentation()
    presentation.slide_width = Inches(48)
    presentation.slide_height = Inches(36)
    presentation.core_properties.title = (
        "Inductive sensing of pulsatile saline volume change"
    )
    presentation.core_properties.subject = (
        "Evidence-labeled bench and phantom research poster"
    )
    presentation.core_properties.author = "Vascera research team"
    slide = presentation.slides.add_slide(presentation.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = PAPER

    # Decorative ECG and lung art frame the title without implying clinical
    # validation; neither is research data.
    banner = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, 0, 0, Inches(48), Inches(2.42)
    )
    banner.fill.solid()
    banner.fill.fore_color.rgb = NAVY
    banner.line.fill.background()
    header_art = ROOT / "deliverables" / "poster" / "figures"
    add_picture(
        slide, header_art / "REAL-DECOR-ECG-title-line.png",
        Inches(0.6), Inches(0.1), Inches(46.5), Inches(0.22),
        "Decorative heartbeat line; not measured data.",
    )
    accent_rule = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, 0, Inches(2.39), Inches(48), Inches(0.035)
    )
    accent_rule.fill.solid()
    accent_rule.fill.fore_color.rgb = CORAL
    accent_rule.line.fill.background()

    add_text(
        slide,
        "Can inductive sensing resolve a beat-linked pulse in a saline phantom?",
        Inches(0.58),
        Inches(0.28),
        Inches(43.7),
        Inches(1.22),
        72,
        WHITE,
        bold=True,
    )
    add_text(
        slide,
        "A quiet pulse is hard to measure. This bench study asks whether we can.",
        Inches(0.62),
        Inches(1.52),
        Inches(43.7),
        Inches(0.42),
        24,
        RGBColor(226, 242, 242),
        bold=True,
    )
    add_text(
        slide,
        "[TEAM NAMES]  |  [DIVISION]  |  [CHAPTER #]  |  [SCHOOL]  |  [FLORIDA HOSA]",
        Inches(0.62), Inches(2.0), Inches(45.8), Inches(0.32), 18,
        WHITE, bold=True,
    )
    add_picture(
        slide, header_art / "REAL-DECOR-lung-vessel-line-art.png",
        Inches(45.0), Inches(0.35), Inches(2.4), Inches(1.72),
        "Decorative lung and vessel line art; not a clinical image.",
    )
    status_shape = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(0.56),
        Inches(2.48),
        Inches(46.9),
        Inches(1.13),
    )
    status_shape.fill.solid()
    status_shape.fill.fore_color.rgb = PALE_TEAL
    status_shape.line.fill.background()
    add_text(
        slide,
        "ABSTRACT - This Vascera bench study asks whether an inductive sensor can measure per-beat volume change in a saline phantom. A prior onboard-coil hand test showed a proximity response; no external-coil phantom run or per-beat noise floor is available. Modeled signal is small and depth-sensitive. Current feasibility is not established.",
        Inches(0.82),
        Inches(2.58),
        Inches(46.3),
        Inches(0.96),
        24,
        NAVY,
        bold=True,
    )
    add_text(
        slide,
        "HOSA RESEARCH POSTER | EVIDENCE TYPES: MEASURED, PUBLIC DATA, MODELED, PLANNING",
        Inches(0.62),
        Inches(3.75),
        Inches(46.5),
        Inches(0.38),
        18,
        MUTED,
        bold=True,
    )

    margin = Inches(0.56)
    gap = Inches(0.34)
    column_width = Inches(15.4)
    x_left = margin
    x_middle = margin + column_width + gap
    x_right = margin + 2 * (column_width + gap)
    body_y = Inches(4.32)
    for divider_x in (Inches(16.12), Inches(31.86)):
        divider = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE, divider_x, body_y, Inches(0.035), Inches(30.9)
        )
        divider.fill.solid()
        divider.fill.fore_color.rgb = CORAL
        divider.line.fill.background()

    add_card(slide, x_left, body_y, column_width, Inches(7.1),
             "PUBLIC HEALTH CONTEXT", PALE_BLUE)
    hook = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        x_left + Inches(0.32), body_y + Inches(0.94),
        column_width - Inches(0.64), Inches(0.78),
    )
    hook.fill.solid()
    hook.fill.fore_color.rgb = CORAL
    hook.line.fill.background()
    add_text(
        slide,
        "UP TO 900,000 U.S. VTE CASES/YEAR [1]",
        x_left + Inches(0.48), body_y + Inches(1.04),
        column_width - Inches(0.96), Inches(0.58), 30, WHITE,
        bold=True,
    )
    add_text(
        slide,
        "Venous thromboembolism (VTE) includes deep-vein thrombosis and pulmonary embolism. The CDC estimates up to 900,000 U.S. VTE cases and 60,000-100,000 VTE-related deaths each year [1]. These are national estimates, not PE-only or Tampa Bay counts. CT pulmonary angiography (CT) is used in PE assessment [3]. Vascera cannot diagnose pulmonary embolism. It is designed as an early-warning indicator that alerts caregivers to check further, such as ordering a CT scan.\n\nHillsborough County's 2023 ACS 5-year population estimate was 1,489,634 [2]. The reviewed sources do not quantify local PE rates, imaging access, or diagnostic delays. No local-burden inference is made.",
        x_left + Inches(0.32), body_y + Inches(1.82),
        column_width - Inches(0.64), Inches(4.95), 24, INK,
    )

    question_y = body_y + Inches(7.4)
    add_card(slide, x_left, question_y, column_width, Inches(6.4),
             "QUESTION + ENDPOINT")
    add_text(
        slide,
        "Can a TI LDC1101 with an external coil measure per-beat volume change in a saline phantom and distinguish a pulsing segment from a non-pulsing segment downstream of a clamp at 3, 5, and 7 cm?\n\nPrimary endpoint: Rp beat-frequency amplitude (parts per million of baseline). The sensor does not measure flow speed or detect clot material.",
        x_left + Inches(0.32), question_y + Inches(1.02),
        column_width - Inches(0.64), Inches(5.15), 24, INK,
    )

    methods_y = question_y + Inches(6.7)
    add_card(slide, x_left, methods_y, column_width, Inches(17.0),
             "PLANNED METHODS")
    add_text(
        slide,
        "PLANNED, NOT COMPLETED\n"
        "- Proposed 0.45% saline phantom; its conductivity is not independently verified.\n"
        "- Compare pulsing and non-pulsing downstream-of-clamp segments at 3/5/7 cm, measured from coil face to vessel center.\n"
        "- Proposed controls: distilled water, air-driven motion, and a moving-target positive control.\n"
        "- One run is one data point. The preregistered 3-cm comparison uses a one-sided Welch test and Hedges g with a 95% confidence interval; secondary tests use Holm correction.\n"
        "- Exact phantom geometry and shield comparison matrix still need team confirmation; external-coil data are absent.\n\n"
        "- Risks include baseline drift, servo/motion coupling, and unmeasured saline conductivity. Source data and analysis scripts are in the repository; no external-coil raw CSV is available.\n\n"
        "PLANNING ONLY: two-sided 80% power calculations suggest 26, 12, or 6 runs per group for assumed Hedges g values of 0.8, 1.2, or 2.0. No observed effect was used.\n\n"
        "Sources: RESEARCH-QUESTION.md; poster_numbers.py; benchlib.runs_needed.",
        x_left + Inches(0.32), methods_y + Inches(1.02),
        column_width - Inches(0.64), Inches(8.0), 24, INK,
    )
    add_picture(
        slide,
        ROOT / "deliverables" / "poster" / "figures"
        / "REAL-SCHEMATIC-device-pad-coils.png",
        x_left + Inches(1.2), methods_y + Inches(9.0),
        column_width - Inches(2.4), Inches(6.2),
        "Conceptual, not-to-scale diagram of a coil pad below a mattress and a saline phantom tube.",
    )
    add_text(
        slide, "RESEARCH SETUP (CONCEPTUAL; NOT TO SCALE)",
        x_left + Inches(0.5), methods_y + Inches(15.35),
        column_width - Inches(1.0), Inches(0.5), 18, MUTED, bold=True,
    )

    add_card(slide, x_middle, body_y, column_width, Inches(14.8),
             "RESULTS: MEASURED")
    add_text(
        slide,
        "ONBOARD COIL, 2026-10-24 hand-proximity check: five baseline LHR readings averaged 382,554.1 +/- 8.75 counts. One hand reading at 2 cm shifted -46.6 counts (-5.3 baseline SD); one at 1 cm shifted -81.7 (-9.3 SD). The 95% prediction band for a new baseline was +/-26.6 counts (n=5).\n"
        "One session, one reading per hand condition. The reported LHR field mapping is unresolved; this is a proximity sanity check, not saline evidence or a detection limit.",
        x_middle + Inches(0.32), body_y + Inches(1.02),
        column_width - Inches(0.64), Inches(3.45), 24, INK,
    )
    add_picture(
        slide,
        figures["hand"],
        x_middle + Inches(0.48),
        body_y + Inches(4.57),
        column_width - Inches(0.96),
        Inches(8.9),
        "MEASURED onboard-coil LHR changes from the five-baseline mean; touch value is called out off scale.",
    )
    add_text(
        slide,
        "Source: PROJECT.md section 6; prediction interval computed by poster_numbers.py. Hand readings are not independent repeats.",
        x_middle + Inches(0.34), body_y + Inches(13.45),
        column_width - Inches(0.68), Inches(0.9), 18, MUTED,
    )

    model_y = body_y + Inches(15.1)
    add_card(slide, x_middle, model_y, column_width, Inches(15.98),
             "MODELED: SIGNAL VS DEPTH", PALE_BLUE)
    add_text(
        slide,
        "Physics scenarios at 2-6 MHz estimate a per-beat Rp change of 4.94-14.83 ppm at 3 cm and 0.57-1.72 ppm at 5 cm. These are modeled values, not measurements or detection limits. Coil Q and actual tank frequency remain unmeasured.",
        x_middle + Inches(0.32), model_y + Inches(1.02),
        column_width - Inches(0.64), Inches(2.55), 24, INK,
    )
    add_picture(
        slide,
        figures["signal"],
        x_middle + Inches(0.48),
        model_y + Inches(3.58),
        column_width - Inches(0.96),
        Inches(8.9),
        "MODELED per-beat Rp signal across three distance and frequency scenarios.",
    )
    add_text(
        slide,
        "The 6,821 ppm Rp spread between separate onboard-coil baselines is drift, NOT per-beat noise. External-coil noise and detectability remain unmeasured.\n"
        "Source: signal_estimate.py; PROJECT.md section 6; poster_numbers.py.",
        x_middle + Inches(0.34), model_y + Inches(12.55),
        column_width - Inches(0.68), Inches(2.9), 20, MUTED,
    )

    add_card(slide, x_right, body_y, column_width, Inches(11.25),
             "MODELED: SHIELD EFFECT", PALE_BLUE)
    add_text(
        slide,
        "Conditional model: if a solid metal sheet lies between coil and phantom, only 3.3e-7 to 8.8e-4 of the unshielded signal is retained. The modeled grounded resistive-film range is 0.98-1.00. This does not describe the team's hardware: shield material, thickness, and placement are undocumented.",
        x_right + Inches(0.32), body_y + Inches(1.02),
        column_width - Inches(0.64), Inches(2.85), 24, INK,
    )
    add_picture(
        slide,
        figures["shield"],
        x_right + Inches(0.5),
        body_y + Inches(3.9),
        column_width - Inches(1.0),
        Inches(6.15),
        "MODELED signal-retention ranges for in-path metal foil and grounded resistive-film scenarios.",
    )
    add_text(
        slide,
        "Source: shield_attenuation.py; NEEDS-FROM-TEAM.md items 8 and 15.",
        x_right + Inches(0.34), body_y + Inches(10.2),
        column_width - Inches(0.68), Inches(0.65), 18, MUTED,
    )

    interpretation_y = body_y + Inches(11.55)
    add_card(slide, x_right, interpretation_y, column_width, Inches(8.0),
             "CONCLUSION")
    add_text(
        slide,
        "Feasibility is not established. The 2026-10-30 onboard-coil logbook summary reports similar 3-4% Rp reductions for saline and distilled-water bags; no saline-specific Rp change was seen above drift. Raw CSV is absent, so the result and mechanism cannot be checked. The reported 2.3x LHR difference also lacks raw data and resolved firmware mapping.\n\nNo conductivity-specific induction response has been established. Related impedance plethysmography (IPG) was studied for leg DVT [4,5], but that history does not validate Vascera. Vascera cannot diagnose pulmonary embolism. It is designed as an early-warning indicator that alerts caregivers to check further, such as ordering a CT scan. Future limb-monitoring relevance is only a research direction.",
        x_right + Inches(0.32), interpretation_y + Inches(1.02),
        column_width - Inches(0.64), Inches(6.65), 24, INK,
    )

    future_y = interpretation_y + Inches(8.3)
    add_card(slide, x_right, future_y, column_width, Inches(11.0),
             "NEXT STEPS + REFERENCES", PALE_TEAL)
    add_text(
        slide,
        "Next: characterize coil frequency/Q and shield; document phantom geometry; measure 5-10 min external-coil baseline and positive control; then run the saline, distilled-water, air, and pulsing comparisons with repeats. Report uncertainty and treat negative results honestly. No human or animal testing.",
        x_right + Inches(0.32), future_y + Inches(1.02),
        column_width - Inches(0.64), Inches(3.2), 24, INK,
    )
    add_text(
        slide,
        "1. CDC. Data and Statistics on VTE (2025); cdc.gov/blood-clots/data-research/facts-stats/.\n"
        "2. U.S. Census Bureau. 2023 ACS 5-year, Hillsborough County; api.census.gov/data/2023/acs/acs5.html.\n"
        "3. CDC. Testing and Diagnosis for VTE (2024); cdc.gov/blood-clots/testing-diagnosis/.\n"
        "4. Heijboer et al. N Engl J Med (1993); PMID 8413431.\n"
        "5. Wells et al. Thromb Haemost (1995); PMID 8772213.",
        x_right + Inches(0.32), future_y + Inches(4.28),
        column_width - Inches(0.64), Inches(3.65), 18, INK,
    )
    add_text(
        slide,
        "Acknowledgements: [TEAM NAMES] | [EXTERNAL CONTRIBUTIONS: CONFIRM PRIVATELY BEFORE SUBMISSION]. Public identifier fields remain placeholders.",
        x_right + Inches(0.32), future_y + Inches(8.08),
        column_width - Inches(0.64), Inches(1.55), 18, MUTED,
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
