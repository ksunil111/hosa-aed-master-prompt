"""Build an editable 8-slide STEM-fair board and presentation outline."""

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "deliverables" / "stem" / "MagPerf-stem-slides.pptx"

NAVY = RGBColor(20, 45, 70)
TEAL = RGBColor(0, 115, 125)
WHITE = RGBColor(255, 255, 255)
INK = RGBColor(37, 51, 62)
GOLD = RGBColor(181, 126, 48)


PANELS = [
    ("1. Problem", "PE is the clinical motivation.",
     "PENDING REAL BENCH DATA",
     "MagPerf is a bench research prototype. It does not detect PE or clots."),
    ("2. Question and hypotheses", "Can Rp see per-beat volume change?",
     "PLAN",
     "H1 detectability; H2 depth; H3 mechanism; H4 shield; H5a/H5b classifier questions."),
    ("3. Physics prediction", "Depth-limited conductivity response.",
     "MODELED",
     "3 cm: 4.94-14.83 ppm dRp/Rp in 2/4/6 MHz scenarios.\nNot a detection limit."),
    ("4. Methods", "Phantom, coil, controls, pre-registered gate.",
     "PENDING REAL BENCH DATA",
     "3/5/7 cm; pulsing/non-pulsing; noise, metal target, distilled water, air, shield."),
    ("5. Results", "Leave measured panels empty until CSVs exist.",
     "PENDING REAL BENCH DATA",
     "Report depth curve, ROC/AUC, controls, and session gates only from real runs."),
    ("6. Mechanism", "Each control gets a separate interpretation.",
     "PENDING",
     "Distilled water: conductivity. Air: motion. Metal target: pipeline. Shield: configuration."),
    ("7. Limitations", "The prototype cannot cross the clinical boundary.",
     "LIMITATIONS",
     "Small n; phantom; unknown geometry; unknown noise; volume not flow; no diagnostic claim."),
    ("8. Next steps and safety", "Verify the fair, approvals, apparatus, and data.",
     "UNCONFIRMED RULES",
     "External-coil noise and real runs; exact SRC/forms/display; enclosure and spill controls."),
]


def add_text(slide, text, x, y, w, h, size=24, color=INK, bold=False):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    frame = box.text_frame
    frame.clear()
    frame.word_wrap = True
    frame.margin_left = Inches(0.12)
    frame.margin_right = Inches(0.12)
    paragraph = frame.paragraphs[0]
    paragraph.text = text
    paragraph.alignment = PP_ALIGN.LEFT
    run = paragraph.runs[0]
    run.font.name = "Arial"
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    return box


def build(output=OUT):
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    for title, subtitle, label, body in PANELS:
        slide = prs.slides.add_slide(blank)
        bg = slide.background.fill
        bg.solid()
        bg.fore_color.rgb = RGBColor(248, 251, 252)

        add_text(slide, title, 0.65, 0.45, 8.8, 0.55, 30, NAVY, True)
        add_text(slide, subtitle, 0.68, 1.05, 11.9, 0.55, 22, TEAL, True)

        label_box = slide.shapes.add_shape(
            5, Inches(10.25), Inches(0.55), Inches(2.3), Inches(0.65)
        )
        label_box.fill.solid()
        label_box.fill.fore_color.rgb = GOLD
        label_box.line.color.rgb = GOLD
        tf = label_box.text_frame
        tf.text = label
        tf.paragraphs[0].alignment = PP_ALIGN.CENTER
        tf.paragraphs[0].runs[0].font.name = "Arial"
        tf.paragraphs[0].runs[0].font.size = Pt(12)
        tf.paragraphs[0].runs[0].font.bold = True
        tf.paragraphs[0].runs[0].font.color.rgb = WHITE

        add_text(slide, body, 0.8, 2.05, 11.7, 3.2, 24, INK)
        add_text(
            slide,
            "Source: STEM fair plan and repository requirements.",
            0.8,
            6.75,
            11.7,
            0.35,
            11,
            NAVY,
        )

    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    prs.save(output)
    return output


if __name__ == "__main__":
    print(build())
