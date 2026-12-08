import tempfile
import unittest
from pathlib import Path

from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE
from pptx.util import Inches, Pt

from build_poster import build_poster


class BuildPosterTests(unittest.TestCase):
    def test_rejects_non_finite_dimensions(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            output = Path(temp_dir) / "poster.pptx"
            for width, height in ((float("nan"), 36), (48, float("inf"))):
                with self.subTest(width=width, height=height):
                    with self.assertRaisesRegex(ValueError, "finite numbers"):
                        build_poster(width, height, output, Path(temp_dir) / "figures")

    def test_requires_verified_hosa_dimensions(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            with self.assertRaisesRegex(ValueError, "exactly 48 x 36 inches"):
                build_poster(
                    36, 24, Path(temp_dir) / "poster.pptx",
                    Path(temp_dir) / "figures",
                )

    def test_rejects_non_powerpoint_output_path(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            with self.assertRaisesRegex(ValueError, r"\.pptx extension"):
                build_poster(
                    48, 36, Path(temp_dir) / "poster.pdf",
                    Path(temp_dir) / "figures",
                )

    def test_builds_editable_evidence_labeled_poster(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            temp = Path(temp_dir)
            output = temp / "poster.pptx"
            figures = temp / "figures"
            build_poster(48, 36, output, figures)

            presentation = Presentation(output)
            self.assertEqual(len(presentation.slides), 1)
            self.assertEqual(presentation.slide_width, Inches(48))
            self.assertEqual(presentation.slide_height, Inches(36))
            slide = presentation.slides[0]
            texts = [
                shape.text for shape in slide.shapes if shape.has_text_frame
            ]
            poster_text = "\n".join(texts)

            for required in (
                "Can inductive sensing resolve a beat-linked pulse",
                "ABSTRACT -",
                "feasibility is not established",
                "PUBLIC HEALTH CONTEXT",
                "QUESTION + ENDPOINT",
                "PLANNED METHODS",
                "RESULTS: MEASURED",
                "ONBOARD COIL",
                "MODELED: SIGNAL VS DEPTH",
                "MODELED: SHIELD EFFECT",
                "382,554.1 +/- 8.75",
                "6,821 ppm",
                "Vascera cannot diagnose pulmonary embolism.",
                "alerts caregivers to check further, such as ordering a CT scan",
                "[TEAM NAMES]",
                "Vascera bench study",
                "PMID 8413431",
                "PMID 8772213",
            ):
                with self.subTest(required=required):
                    self.assertIn(required, poster_text)
            self.assertNotIn("DRAFT TEMPLATE", poster_text)
            self.assertNotIn("Lorem ipsum", poster_text)
            self.assertNotIn("MagPerf", poster_text)

            pictures = [
                shape for shape in slide.shapes
                if shape.shape_type == MSO_SHAPE_TYPE.PICTURE
            ]
            self.assertGreaterEqual(len(pictures), 10)
            self.assertTrue(all(
                picture._element.nvPicPr.cNvPr.get("descr")
                for picture in pictures
            ))
            self.assertEqual(len(list(figures.glob("*.png"))), 3)

            for shape in slide.shapes:
                with self.subTest(shape=shape.name):
                    self.assertGreaterEqual(shape.left, 0)
                    self.assertGreaterEqual(shape.top, 0)
                    self.assertLessEqual(
                        shape.left + shape.width, presentation.slide_width
                    )
                    self.assertLessEqual(
                        shape.top + shape.height, presentation.slide_height
                    )

            heading = next(
                shape for shape in slide.shapes
                if shape.has_text_frame and shape.text == "PLANNED METHODS"
            )
            size = heading.text_frame.paragraphs[0].runs[0].font.size.pt
            self.assertGreaterEqual(size, 48)


if __name__ == "__main__":
    unittest.main()
