"""Build an editable, clearly marked MagPerf poster scaffold.

HOSA's verified poster size is 48 x 36 inches. This scaffold contains no
findings or measurements; replace its placeholders only with evidence that is
traceable to project sources or scripts.
"""

import argparse
import math
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt


NAVY = RGBColor(20, 45, 70)
TEAL = RGBColor(0, 115, 125)
PAPER = RGBColor(246, 249, 250)
WHITE = RGBColor(255, 255, 255)
MUTED = RGBColor(77, 91, 103)

SECTIONS = (
    "Abstract",
    "Background and significance",
    "Research question and hypothesis",
    "Methods",
    "Results",
    "Discussion",
    "Limitations",
    "Conclusions and next steps",
    "Acknowledgements",
    "References",
)

SECTION_PROMPTS = {
    "Abstract": (
        "Summarize the research question, design, current findings, and conclusion; "
        "label preliminary and modeled evidence clearly."
    ),
    "Background and significance": (
        "Explain the motivation with verified sources; distinguish the prototype's "
        "research scope from clinical diagnosis."
    ),
    "Research question and hypothesis": (
        "Insert the final reviewed question and hypothesis; identify the endpoint "
        "and any prespecified predictions."
    ),
    "Methods": (
        "Describe the phantom, sensor setup, test conditions, controls, and "
        "replication using the verified protocol."
    ),
    "Results": (
        "Add only traceable evidence; label measured, public-data, modeled, "
        "projected, and simulated results."
    ),
    "Discussion": (
        "Interpret evidence against the question and literature; separate "
        "observations from proposed explanations."
    ),
    "Limitations": (
        "State what the current setup and evidence cannot establish; identify "
        "missing data and validation needs."
    ),
    "Conclusions and next steps": (
        "Answer only what the evidence supports; name the next validation steps "
        "without diagnostic claims."
    ),
    "Acknowledgements": (
        "Acknowledge only confirmed assistance or organizations; do not add "
        "unverified partners or personal identifiers."
    ),
    "References": (
        "List verified literature, datasets, and source records; include citations "
        "for figures and tables."
    ),
}


def add_text(slide, text, x, y, width, height, size, color, bold=False):
    box = slide.shapes.add_textbox(x, y, width, height)
    frame = box.text_frame
    frame.clear()
    frame.margin_left = Inches(0.06)
    frame.margin_right = Inches(0.06)
    frame.margin_top = Inches(0.03)
    frame.margin_bottom = Inches(0.03)
    frame.vertical_anchor = MSO_ANCHOR.MIDDLE
    paragraph = frame.paragraphs[0]
    paragraph.alignment = PP_ALIGN.LEFT
    run = paragraph.add_run()
    run.text = text
    run.font.name = "Aptos"
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    return box


def add_section(slide, title, x, y, width, height, scale):
    card = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, x, y, width, height
    )
    card.fill.solid()
    card.fill.fore_color.rgb = WHITE
    card.line.color.rgb = RGBColor(211, 222, 228)
    heading_size = round(24 * scale)
    heading_height = max(
        Inches(0.56), Inches(heading_size * 1.2 / 72 + 0.08)
    )
    add_text(
        slide,
        title,
        x + Inches(0.12),
        y + Inches(0.08),
        width - Inches(0.24),
        heading_height,
        heading_size,
        NAVY,
        bold=True,
    )
    add_text(
        slide,
        SECTION_PROMPTS[title],
        x + Inches(0.12),
        y + heading_height + Inches(0.18),
        width - Inches(0.24),
        height - heading_height - Inches(0.28),
        round(18 * scale),
        MUTED,
    )


def build_poster(width_in: float, height_in: float, output: Path) -> None:
    if not math.isfinite(width_in) or not math.isfinite(height_in):
        raise ValueError("Poster width and height must be finite numbers.")
    if width_in < 12 or height_in < 12:
        raise ValueError("Poster width and height must each be at least 12 inches.")
    if width_in > 56 or height_in > 56:
        raise ValueError("Poster width and height must not exceed 56 inches.")
    if output.suffix.lower() != ".pptx":
        raise ValueError("Poster output path must use the .pptx extension.")

    presentation = Presentation()
    presentation.slide_width = Inches(width_in)
    presentation.slide_height = Inches(height_in)
    slide = presentation.slides.add_slide(presentation.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = PAPER

    width = presentation.slide_width
    height = presentation.slide_height
    scale = min(width_in, height_in) / 18
    margin = Inches(0.45)
    gap = Inches(0.18)
    header_height = int(height * 0.17)
    footer_height = int(height * 0.07)

    header = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, 0, 0, width, header_height
    )
    header.fill.solid()
    header.fill.fore_color.rgb = NAVY
    header.line.fill.background()

    add_text(
        slide,
        "MagPerf | Research Poster",
        margin,
        Inches(0.2),
        width - 2 * margin,
        int(header_height * 0.48),
        round(72 * scale),
        WHITE,
        bold=True,
    )
    add_text(
        slide,
        "DRAFT TEMPLATE - NOT FOR JUDGING; evidence and final copy pending review",
        margin,
        int(header_height * 0.52),
        width - 2 * margin,
        int(header_height * 0.28),
        round(24 * scale),
        RGBColor(220, 237, 240),
    )

    body_top = header_height + Inches(0.22)
    body_bottom = height - footer_height - Inches(0.16)
    body_height = body_bottom - body_top
    column_width = (width - 2 * margin - 2 * gap) // 3
    columns = (
        SECTIONS[0:3],
        SECTIONS[3:7],
        SECTIONS[7:10],
    )

    for column_index, section_titles in enumerate(columns):
        x = margin + column_index * (column_width + gap)
        row_height = (
            body_height - (len(section_titles) - 1) * gap
        ) // len(section_titles)
        for row_index, title in enumerate(section_titles):
            y = body_top + row_index * (row_height + gap)
            add_section(
                slide, title, x, y, column_width, row_height, scale
            )

    footer_text = (
        "Scaffold only; no results included. Every number and figure must be "
        "traceable to verified sources or reproducible scripts and labeled "
        "PUBLIC DATA, MODELED, PROJECTED, SIMULATED, or MEASURED (bench)."
    )
    add_text(
        slide,
        footer_text,
        margin,
        height - footer_height,
        width - 2 * margin,
        footer_height,
        round(16 * scale),
        TEAL,
        bold=True,
    )

    output.parent.mkdir(parents=True, exist_ok=True)
    presentation.save(output)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Create an editable MagPerf draft poster scaffold."
    )
    parser.add_argument(
        "--width-in",
        type=float,
        required=True,
        help="Verified HOSA poster width in inches; do not guess.",
    )
    parser.add_argument(
        "--height-in",
        type=float,
        required=True,
        help="Verified HOSA poster height in inches; do not guess.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        required=True,
        help="Output .pptx file path.",
    )
    args = parser.parse_args()
    build_poster(args.width_in, args.height_in, args.output)


if __name__ == "__main__":
    main()
