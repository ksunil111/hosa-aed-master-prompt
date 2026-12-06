import tempfile
import unittest
from pathlib import Path

from pptx import Presentation
from pptx.util import Inches

from build_poster import build_poster


class BuildPosterTests(unittest.TestCase):
    def test_rejects_non_finite_dimensions(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            output = Path(temp_dir) / "poster.pptx"
            for width, height in ((float("nan"), 24), (36, float("inf"))):
                with self.subTest(width=width, height=height):
                    with self.assertRaisesRegex(ValueError, "finite numbers"):
                        build_poster(width, height, output)

    def test_rejects_dimensions_below_minimum(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            output = Path(temp_dir) / "poster.pptx"
            with self.assertRaisesRegex(ValueError, "at least 12 inches"):
                build_poster(11.9, 24, output)

    def test_rejects_non_powerpoint_output_path(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            output = Path(temp_dir) / "poster.pdf"
            with self.assertRaisesRegex(ValueError, r"\.pptx extension"):
                build_poster(36, 24, output)

    def test_builds_editable_draft_with_requested_dimensions(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            output = Path(temp_dir) / "poster.pptx"
            build_poster(36, 24, output)

            presentation = Presentation(output)
            self.assertEqual(len(presentation.slides), 1)
            self.assertEqual(presentation.slide_width, Inches(36))
            self.assertEqual(presentation.slide_height, Inches(24))

            slide_text = " ".join(
                shape.text
                for shape in presentation.slides[0].shapes
                if shape.has_text_frame
            )
            self.assertIn("DRAFT TEMPLATE", slide_text)
            self.assertIn("[CONTENT PENDING VERIFIED EVIDENCE]", slide_text)


if __name__ == "__main__":
    unittest.main()
