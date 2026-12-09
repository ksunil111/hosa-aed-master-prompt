"""Tests for scripts/check_poster.py (MISSION.md 15.2 gates G01-G18).

Each test builds the smallest poster-like file that triggers one gate, so the
gate logic is proven even before the v2 poster exists. The fixtures are artificial
and never enter deliverables/.
"""

import json
import tempfile
import unittest
from pathlib import Path

import pymupdf
from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Pt

import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import check_poster as cp  # noqa: E402


def make_pdf(path: Path, width: float = 3456, height: float = 2592, text: str = "Poster"):
    doc = pymupdf.open()
    page = doc.new_page(width=width, height=height)
    page.insert_text((120, 160), text, fontsize=24)
    doc.save(path)
    doc.close()
    return path


def make_image(path: Path, size=(3000, 2000)) -> Path:
    Image.new("RGB", size, (16, 27, 46)).save(path)
    return path


def make_pptx(path: Path, shapes: list[dict], slide=(48, 36)) -> Path:
    prs = Presentation()
    prs.slide_width = Inches(slide[0])
    prs.slide_height = Inches(slide[1])
    slide_obj = prs.slides.add_slide(prs.slide_layouts[6])
    for spec in shapes:
        if spec.get("picture"):
            shape = slide_obj.shapes.add_picture(
                str(spec["picture"]), Inches(spec["x"]), Inches(spec["y"]),
                Inches(spec["w"]), Inches(spec["h"]))
        else:
            shape = slide_obj.shapes.add_textbox(
                Inches(spec["x"]), Inches(spec["y"]), Inches(spec["w"]), Inches(spec["h"]))
            frame = shape.text_frame
            frame.word_wrap = True
            paragraph = frame.paragraphs[0]
            run = paragraph.add_run()
            run.text = spec.get("text", "")
            run.font.size = Pt(spec.get("size", 24))
            if spec.get("color"):
                from pptx.dml.color import RGBColor
                run.font.color.rgb = RGBColor.from_string(spec["color"].lstrip("#"))
            paragraph.line_spacing = spec.get("spacing", 1.0)
        if spec.get("fill"):
            from pptx.dml.color import RGBColor
            shape.fill.solid()
            shape.fill.fore_color.rgb = RGBColor.from_string(spec["fill"].lstrip("#"))
        if spec.get("name"):
            shape.name = spec["name"]
    prs.save(path)
    return path


def context(tmp: Path, pptx=None, pdf=None, figures=None, numbers=None,
            literature="", previews=None, baseline=None, max_mb=25.0) -> cp.Context:
    return cp.Context(
        pptx=cp.parse_pptx(pptx) if pptx else None,
        pdf=cp.parse_pdf(pdf) if pdf else None,
        figures=figures or {},
        numbers=numbers or [],
        literature=literature,
        previews_dir=previews,
        baseline=baseline,
        max_mb=max_mb,
        tokens={},
        font_dir=Path("C:/Windows/Fonts") if Path("C:/Windows/Fonts").is_dir() else None,
    )


FIGURES = {
    "F04": {"f-id": "F04", "evidence chip": "SIMULATED", "status": "v1"},
    "F12": {"f-id": "F12", "evidence chip": "MEASURED", "status": "planned"},
}
NUMBERS = [{
    "id": "twin.auc.primary", "value": 0.81, "unit": "AUC", "display": "0.81",
    "evidence": "SIMULATED", "source": "tests", "generated_at": "2026-12-09",
    "commit": "abc123",
}]


class PageAndFontTests(unittest.TestCase):
    def test_g01_accepts_48x36_and_rejects_wrong_page(self):
        with tempfile.TemporaryDirectory() as tmp:
            good = make_pdf(Path(tmp) / "good.pdf")
            self.assertEqual(cp.gate_g01_page(context(Path(tmp), pdf=good)).status, "PASS")
            bad = make_pdf(Path(tmp) / "bad.pdf", width=720, height=540)
            self.assertEqual(cp.gate_g01_page(context(Path(tmp), pdf=bad)).status, "FAIL")

    def test_g02_rejects_non_embedded_base14_and_unknown_families(self):
        with tempfile.TemporaryDirectory() as tmp:
            pdf = make_pdf(Path(tmp) / "poster.pdf")
            result = cp.gate_g02_fonts(context(Path(tmp), pdf=pdf))
            self.assertEqual(result.status, "FAIL")
            self.assertTrue(any("not embedded" in m for m in result.messages))

    def test_font_allowed_accepts_token_families_and_subset_prefix(self):
        for name in ("Bahnschrift", "ABCDEE+SegoeUI-Bold", "Consolas"):
            self.assertTrue(cp.font_allowed(name), name)
        self.assertFalse(cp.font_allowed("ArialMT"))


class TypographyAndLayoutTests(unittest.TestCase):
    def test_g03_rejects_named_heading_below_floor(self):
        with tempfile.TemporaryDirectory() as tmp:
            pptx = make_pptx(Path(tmp) / "p.pptx", [
                {"name": "sec:results", "x": 1, "y": 1, "w": 10, "h": 2,
                 "text": "Result", "size": 40},
            ])
            result = cp.gate_g03_sizes(context(Path(tmp), pptx=pptx))
            self.assertEqual(result.status, "FAIL")
            self.assertIn("sec:results", " ".join(result.messages))

    def test_g04_word_limit_and_targets(self):
        with tempfile.TemporaryDirectory() as tmp:
            pptx = make_pptx(Path(tmp) / "p.pptx", [
                {"name": "sec:abstract", "x": 1, "y": 1, "w": 10, "h": 5,
                 "text": "word " * 260, "size": 24},
            ])
            result = cp.gate_g04_words(context(Path(tmp), pptx=pptx))
            self.assertEqual(result.status, "FAIL")
            self.assertIn("hard limit", " ".join(result.messages))

    @unittest.skipUnless(Path("C:/Windows/Fonts/segoeui.ttf").is_file(),
                         "system fonts only on the build machine")
    def test_g05_reports_overflowing_box(self):
        with tempfile.TemporaryDirectory() as tmp:
            pptx = make_pptx(Path(tmp) / "p.pptx", [
                {"name": "sec:methods", "x": 1, "y": 1, "w": 3, "h": 0.5,
                 "text": "word " * 200, "size": 24},
            ])
            result = cp.gate_g05_fit(context(Path(tmp), pptx=pptx))
            self.assertEqual(result.status, "FAIL")
            self.assertIn("sec:methods", " ".join(result.messages))

    def test_g06_rejects_margin_breach_and_allows_chip_on_figure(self):
        with tempfile.TemporaryDirectory() as tmp:
            outside = make_pptx(Path(tmp) / "outside.pptx", [
                {"name": "sec:title", "x": 0.2, "y": 1, "w": 5, "h": 2, "text": "x"},
            ])
            self.assertEqual(cp.gate_g06_layout(context(Path(tmp), pptx=outside)).status, "FAIL")

            picture = make_image(Path(tmp) / "fig.png")
            inside = make_pptx(Path(tmp) / "inside.pptx", [
                {"name": "fig:F04", "picture": picture, "x": 2, "y": 2, "w": 10, "h": 7},
                {"name": "chip:F04", "x": 2.1, "y": 2.1, "w": 2, "h": 0.45,
                 "text": "SIMULATED", "size": 20},
            ])
            self.assertEqual(cp.gate_g06_layout(context(Path(tmp), pptx=inside)).status, "PASS")

    def test_g07_requires_grid_snapping_for_v2_names(self):
        with tempfile.TemporaryDirectory() as tmp:
            good = make_pptx(Path(tmp) / "good.pptx", [
                {"name": "sec:results", "x": 1.0, "y": 7.0, "w": 3.375, "h": 1.0,
                 "text": "text", "size": 24},
            ])
            self.assertEqual(cp.gate_g07_grid(context(Path(tmp), pptx=good)).status, "PASS")
            bad = make_pptx(Path(tmp) / "bad.pptx", [
                {"name": "sec:results", "x": 1.13, "y": 7.0, "w": 3.375, "h": 1.0,
                 "text": "text", "size": 24},
            ])
            self.assertEqual(cp.gate_g07_grid(context(Path(tmp), pptx=bad)).status, "FAIL")


class EvidenceTests(unittest.TestCase):
    def test_g08_requires_registered_approved_figure_at_200_dpi(self):
        with tempfile.TemporaryDirectory() as tmp:
            picture = make_image(Path(tmp) / "fig.png", (3200, 2000))
            pptx = make_pptx(Path(tmp) / "p.pptx", [
                {"name": "fig:F04", "picture": picture, "x": 2, "y": 2, "w": 10, "h": 6.25},
            ])
            result = cp.gate_g08_figures(context(Path(tmp), pptx=pptx, figures=FIGURES))
            self.assertEqual(result.status, "PASS")
            # F12 is still planned, so it must fail registration approval
            pptx2 = make_pptx(Path(tmp) / "p2.pptx", [
                {"name": "fig:F12", "picture": picture, "x": 2, "y": 2, "w": 10, "h": 6.667},
            ])
            self.assertEqual(cp.gate_g08_figures(
                context(Path(tmp), pptx=pptx2, figures=FIGURES)).status, "FAIL")
            # 150 dpi is below the floor
            pptx3 = make_pptx(Path(tmp) / "p3.pptx", [
                {"name": "fig:F04", "picture": picture, "x": 2, "y": 2, "w": 20, "h": 13.333},
            ])
            self.assertEqual(cp.gate_g08_figures(
                context(Path(tmp), pptx=pptx3, figures=FIGURES)).status, "FAIL")

    def test_g09_chip_must_match_evidence_class_and_exist(self):
        with tempfile.TemporaryDirectory() as tmp:
            picture = make_image(Path(tmp) / "fig.png")
            base = {"name": "fig:F04", "picture": picture, "x": 2, "y": 2, "w": 10, "h": 7}
            chip = {"name": "chip:F04", "x": 2.1, "y": 2.1, "w": 2, "h": 0.45,
                    "text": "MEASURED", "size": 20}
            pptx = make_pptx(Path(tmp) / "p.pptx", [base, chip])
            result = cp.gate_g09_chips(context(Path(tmp), pptx=pptx, figures=FIGURES,
                                               numbers=NUMBERS))
            self.assertEqual(result.status, "FAIL")
            self.assertIn("SIMULATED", " ".join(result.messages))
            chip["text"] = "SIMULATED"
            pptx_ok = make_pptx(Path(tmp) / "ok.pptx", [base, chip])
            self.assertEqual(cp.gate_g09_chips(context(
                Path(tmp), pptx=pptx_ok, figures=FIGURES, numbers=NUMBERS)).status, "PASS")

    def test_g10_orphan_number_fails_even_with_empty_numbers(self):
        with tempfile.TemporaryDirectory() as tmp:
            pptx = make_pptx(Path(tmp) / "p.pptx", [
                {"name": "sec:results", "x": 1, "y": 1, "w": 10, "h": 2,
                 "text": "AUC 0.93", "size": 24},
            ])
            ctx = context(Path(tmp), pptx=pptx, numbers=NUMBERS)
            result = cp.gate_g10_numbers(ctx)
            self.assertEqual(result.status, "FAIL")
            self.assertIn("0.93", " ".join(result.messages))
            pptx_ok = make_pptx(Path(tmp) / "ok.pptx", [
                {"name": "sec:results", "x": 1, "y": 1, "w": 10, "h": 2,
                 "text": "AUC 0.81", "size": 24},
            ])
            self.assertEqual(cp.gate_g10_numbers(context(
                Path(tmp), pptx=pptx_ok, numbers=NUMBERS)).status, "PASS")

    def test_g11_unverified_reference_fails_and_verified_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            body = {"name": "sec:results", "x": 1, "y": 1, "w": 10, "h": 2,
                    "text": "The pad flags a region [1].", "size": 24}
            refs_bad = {"name": "sec:refs", "x": 1, "y": 30, "w": 20, "h": 3,
                        "text": "[1] Unverified claim, no identifier.", "size": 18}
            pptx = make_pptx(Path(tmp) / "p.pptx", [body, refs_bad])
            self.assertEqual(cp.gate_g11_citations(
                context(Path(tmp), pptx=pptx, literature="doi:10.1000/xyz")).status, "FAIL")
            refs_ok = {"name": "sec:refs", "x": 1, "y": 30, "w": 20, "h": 3,
                       "text": "[1] Example. doi:10.1000/xyz", "size": 18}
            pptx_ok = make_pptx(Path(tmp) / "ok.pptx", [body, refs_ok])
            self.assertEqual(cp.gate_g11_citations(
                context(Path(tmp), pptx=pptx_ok, literature="doi:10.1000/xyz")).status, "PASS")


class IntegrityTests(unittest.TestCase):
    def test_g12_banned_claim(self):
        with tempfile.TemporaryDirectory() as tmp:
            pptx = make_pptx(Path(tmp) / "p.pptx", [
                {"name": "sec:conclusions", "x": 1, "y": 1, "w": 10, "h": 2,
                 "text": "Our device detects pulmonary embolism.", "size": 24},
            ])
            self.assertEqual(cp.gate_g12_banned(context(Path(tmp), pptx=pptx)).status, "FAIL")

    def test_g13_flags_todo_but_allows_identifier_placeholders(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad = make_pptx(Path(tmp) / "bad.pptx", [
                {"name": "idstrip", "x": 1, "y": 1, "w": 10, "h": 1,
                 "text": "TODO: add reference", "size": 18},
            ])
            self.assertEqual(cp.gate_g13_placeholders(context(Path(tmp), pptx=bad)).status, "FAIL")
            ok = make_pptx(Path(tmp) / "ok.pptx", [
                {"name": "idstrip", "x": 1, "y": 1, "w": 10, "h": 1,
                 "text": "[TEAM NAMES] | [DIVISION] | [CHAPTER #]", "size": 18},
            ])
            self.assertEqual(cp.gate_g13_placeholders(context(Path(tmp), pptx=ok)).status, "PASS")

    def test_g14_contrast(self):
        with tempfile.TemporaryDirectory() as tmp:
            good = make_pptx(Path(tmp) / "good.pptx", [
                {"name": "panel:bg", "x": 1, "y": 1, "w": 20, "h": 10, "fill": "FFFFFF"},
                {"name": "sec:problem", "x": 2, "y": 2, "w": 10, "h": 3,
                 "text": "Problem text", "size": 24, "color": "000000"},
            ])
            self.assertEqual(cp.gate_g14_contrast(context(Path(tmp), pptx=good)).status, "PASS")
            bad = make_pptx(Path(tmp) / "bad.pptx", [
                {"name": "panel:bg", "x": 1, "y": 1, "w": 20, "h": 10, "fill": "FFFFFF"},
                {"name": "sec:problem", "x": 2, "y": 2, "w": 10, "h": 3,
                 "text": "Problem text", "size": 24, "color": "F0F0F0"},
            ])
            self.assertEqual(cp.gate_g14_contrast(context(Path(tmp), pptx=bad)).status, "FAIL")

    def test_g15_preview_set(self):
        with tempfile.TemporaryDirectory() as tmp:
            pdf = make_pdf(Path(tmp) / "Vascera-HOSA-v2.pdf")
            previews = Path(tmp) / "previews"
            previews.mkdir()
            ctx = context(Path(tmp), pdf=pdf, previews=previews)
            self.assertEqual(cp.gate_g15_previews(ctx).status, "FAIL")
            for suffix in ("full", "15ft", "3ft-q1", "3ft-q2", "3ft-q3", "3ft-q4",
                           "squint", "gray", "deut", "prot"):
                Image.new("RGB", (10, 10)).save(
                    previews / f"Vascera-HOSA-v2-preview-{suffix}.png")
            self.assertEqual(cp.gate_g15_previews(ctx).status, "PASS")

    def test_g16_weight_limit(self):
        with tempfile.TemporaryDirectory() as tmp:
            pdf = make_pdf(Path(tmp) / "poster.pdf")
            self.assertEqual(cp.gate_g16_weight(context(Path(tmp), pdf=pdf, max_mb=0.0)).status, "FAIL")

    def test_g17_numbers_schema_and_baseline_diff(self):
        with tempfile.TemporaryDirectory() as tmp:
            pdf = make_pdf(Path(tmp) / "poster.pdf")
            broken = dict(NUMBERS[0])
            broken.pop("commit")
            result = cp.gate_g17_reproducible(
                context(Path(tmp), pdf=pdf, numbers=[broken]))
            self.assertEqual(result.status, "FAIL")
            ok = cp.gate_g17_reproducible(
                context(Path(tmp), pdf=pdf, numbers=NUMBERS, baseline=pdf))
            self.assertEqual(ok.status, "PASS")

    def test_g18_privacy(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad = make_pptx(Path(tmp) / "bad.pptx", [
                {"name": "sec:acks", "x": 1, "y": 1, "w": 10, "h": 2,
                 "text": "Contact " + "student" + "@" + "school.edu", "size": 24},
            ])
            self.assertEqual(cp.gate_g18_privacy(context(Path(tmp), pptx=bad)).status, "FAIL")
            ok = make_pptx(Path(tmp) / "ok.pptx", [
                {"name": "sec:acks", "x": 1, "y": 1, "w": 10, "h": 2,
                 "text": "Thanks to our advisor and lab staff.", "size": 24},
            ])
            self.assertEqual(cp.gate_g18_privacy(context(Path(tmp), pptx=ok)).status, "PASS")


class CliTests(unittest.TestCase):
    def test_main_reports_failure_for_bad_pdf(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad = make_pdf(Path(tmp) / "bad.pdf", width=720, height=540)
            code = cp.main(["--pdf-file", str(bad)])
            self.assertEqual(code, 1)

    def test_run_all_returns_all_18_gates(self):
        with tempfile.TemporaryDirectory() as tmp:
            pdf = make_pdf(Path(tmp) / "poster.pdf")
            results = cp.run_all(context(Path(tmp), pdf=pdf))
            self.assertEqual([r.gate for r in results],
                             [f"G{i:02d}" for i in range(1, 19)])


if __name__ == "__main__":
    unittest.main()
