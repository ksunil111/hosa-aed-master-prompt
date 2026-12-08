"""Fast checks for the STEM-fair board and editable slide package."""

from pathlib import Path
import sys

from pptx import Presentation


ROOT = Path(__file__).resolve().parents[1]
STEM = ROOT / "deliverables" / "stem"
sys.path.insert(0, str(STEM))
import build_stem_slides as builder  # noqa: E402


def test_board_outline_covers_all_eight_sections():
    text = (STEM / "STEM-BOARD-AND-SLIDES.md").read_text(encoding="utf-8")
    for number in range(1, 9):
        assert f"## {number}." in text
    assert "PENDING REAL BENCH DATA" in text
    assert "No diagnostic claim" in text


def test_slide_builder_is_editable_and_evidence_labeled(tmp_path):
    output = tmp_path / "Vascera-stem-slides.pptx"
    result = builder.build(output)
    presentation = Presentation(result)
    assert len(presentation.slides) == 8
    text = "\n".join(
        shape.text
        for slide in presentation.slides
        for shape in slide.shapes
        if hasattr(shape, "text")
    )
    assert "PENDING REAL BENCH DATA" in text
    assert "MODELED" in text
    assert "UNCONFIRMED RULES" in text
    assert "Vascera" in text
    assert "MagPerf" not in text
