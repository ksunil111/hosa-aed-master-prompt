import tempfile
import unittest
from pathlib import Path

from pptx import Presentation
from pptx.util import Inches, Pt

from build_poster import SECTION_PROMPTS, SECTIONS, build_poster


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

    def test_rejects_dimensions_above_powerpoint_limit(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            output = Path(temp_dir) / "poster.pptx"
            for width, height in ((57, 36), (48, 57)):
                with self.subTest(width=width, height=height):
                    with self.assertRaisesRegex(ValueError, "not exceed 56 inches"):
                        build_poster(width, height, output)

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
            for prompt in SECTION_PROMPTS.values():
                self.assertIn(prompt, slide_text)

    def test_section_heading_boxes_fit_their_text(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            output = Path(temp_dir) / "poster.pptx"
            build_poster(48, 36, output)
            presentation = Presentation(output)
            slide = presentation.slides[0]

            headings = [
                shape
                for shape in slide.shapes
                if shape.has_text_frame and shape.text in SECTIONS
            ]
            self.assertEqual({shape.text for shape in headings}, set(SECTIONS))
            for shape in headings:
                text_frame = shape.text_frame
                font_size_pt = text_frame.paragraphs[0].runs[0].font.size.pt
                text_height_pt = (
                    shape.height - text_frame.margin_top - text_frame.margin_bottom
                ) / Pt(1)
                with self.subTest(heading=shape.text):
                    self.assertGreaterEqual(text_height_pt, font_size_pt * 1.2)

    def test_hosa_size_targets_suggested_font_sizes(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            output = Path(temp_dir) / "poster.pptx"
            build_poster(48, 36, output)
            presentation = Presentation(output)
            self.assertEqual(presentation.slide_width, Inches(48))
            self.assertEqual(presentation.slide_height, Inches(36))
            slide = presentation.slides[0]
            text_shapes = {
                shape.text: shape
                for shape in slide.shapes
                if shape.has_text_frame
            }

            self.assertIn("Abstract", SECTIONS)
            self.assertIn("Acknowledgements", SECTIONS)
            title_size = (
                text_shapes["MagPerf | Research Poster"]
                .text_frame.paragraphs[0]
                .runs[0]
                .font.size.pt
            )
            self.assertGreaterEqual(title_size, 65)
            for heading in SECTIONS:
                heading_size = (
                    text_shapes[heading]
                    .text_frame.paragraphs[0]
                    .runs[0]
                    .font.size.pt
                )
                with self.subTest(heading=heading):
                    self.assertGreaterEqual(heading_size, 48)
            for prompt in SECTION_PROMPTS.values():
                prompt_size = (
                    text_shapes[prompt]
                    .text_frame.paragraphs[0]
                    .runs[0]
                    .font.size.pt
                )
                with self.subTest(prompt=prompt):
                    self.assertGreaterEqual(prompt_size, 24)
            footer = next(
                shape
                for shape in slide.shapes
                if shape.has_text_frame and shape.text.startswith("Scaffold only")
            )
            footer_size = footer.text_frame.paragraphs[0].runs[0].font.size.pt
            self.assertGreaterEqual(footer_size, 24)

    def test_all_shapes_fit_inside_requested_canvas(self):
        for width, height in ((36, 24), (24, 36), (12, 12)):
            with self.subTest(width=width, height=height):
                with tempfile.TemporaryDirectory() as temp_dir:
                    output = Path(temp_dir) / "poster.pptx"
                    build_poster(width, height, output)
                    presentation = Presentation(output)
                    slide = presentation.slides[0]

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


if __name__ == "__main__":
    unittest.main()
