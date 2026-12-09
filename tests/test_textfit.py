"""Tests for design/textfit.py (M-50, MISSION.md 12.5). CI-safe: uses matplotlib's DejaVu font;
the Windows-font checks skip where Bahnschrift is not installed."""

import sys
from pathlib import Path

import matplotlib
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from design import textfit  # noqa: E402

DEJAVU = Path(matplotlib.get_data_path()) / "fonts" / "ttf" / "DejaVuSans.ttf"
TEXT = ("A pulmonary embolism is a clot that blocks blood flow to part of the lung. "
        "Bed-bound patients are at high risk.")


def fit(text=TEXT, width=4.0, **kw):
    kw.setdefault("font_path", DEJAVU)
    return textfit.measure(text, "DejaVu Sans", kw.pop("size", 27), width, **kw)


def test_wrap_respects_width_and_keeps_words():
    result = fit()
    font = textfit.load_font(str(DEJAVU), 27.0, None)
    limit = (4.0 - 0.2) * 72 * textfit.PX_PER_PT
    assert len(result.lines) > 1
    assert all(font.getlength(line) <= limit for line in result.lines)
    assert " ".join(result.lines).split() == TEXT.split()


def test_long_word_is_broken():
    result = fit("Supercalifragilisticexpialidocious", width=2.0)
    assert len(result.lines) > 1 and "".join(result.lines) == "Supercalifragilisticexpialidocious"


def test_height_scales_with_lines_spacing_and_paragraphs():
    one = fit("short", width=6.0, inset_tb_in=0)
    two = fit("short\nshort", width=6.0, inset_tb_in=0)
    assert two.height_in == pytest.approx(2 * one.height_in)
    loose = fit("short", width=6.0, inset_tb_in=0, line_spacing=1.5)
    assert loose.height_in == pytest.approx(one.height_in * 1.5 / 1.15)
    gap = fit("short\nshort", width=6.0, inset_tb_in=0, space_after_pt=12)
    assert gap.height_in == pytest.approx(two.height_in + 12 / 72)
    assert two.paragraphs == [1, 1]


def test_check_fit_enforces_five_percent_slack():
    need = fit().height_in
    textfit.check_fit(TEXT, "DejaVu Sans", 27, 4.0, need * 1.06, font_path=DEJAVU)
    with pytest.raises(textfit.TextOverflow, match="never shrink the font"):
        textfit.check_fit(TEXT, "DejaVu Sans", 27, 4.0, need * 1.02, font_path=DEJAVU)


def test_pitch_uses_full_line_height():
    font = textfit.load_font(str(DEJAVU), 27.0, None)
    ascent, descent = font.getmetrics()
    one = fit("short", width=6.0, line_spacing=1.0)
    assert one.line_pitch_pt == pytest.approx(textfit.line_height_px(font) / textfit.PX_PER_PT)
    assert textfit.line_height_px(font) >= ascent + descent


HAS_WINDOWS_FONTS = any((d / "bahnschrift.ttf").is_file() for d in textfit.font_dirs())


@pytest.mark.skipif(not HAS_WINDOWS_FONTS, reason="Windows poster fonts not installed")
@pytest.mark.parametrize("family,bold,em", [("Bahnschrift", False, 1.20), ("Bahnschrift", True, 1.20),
                                            ("Segoe UI", False, 1.33), ("Consolas", False, 1.17)])
def test_windows_line_height_matches_font_tables(family, bold, em):
    """Single spacing = the Windows line height (usWinAscent + usWinDescent), within 1%."""
    from fontTools.ttLib import TTFont

    path, _ = textfit.font_for(family, bold)
    table = TTFont(str(path))
    win_em = (table["OS/2"].usWinAscent + table["OS/2"].usWinDescent) / table["head"].unitsPerEm
    pitch = textfit.measure("Pulse", family, 112, 40.0, bold=bold, line_spacing=1.0).line_pitch_pt
    assert pitch == pytest.approx(win_em * 112, rel=0.01)
    assert pitch == pytest.approx(em * 112, rel=0.01)


def test_unknown_family_and_bad_width():
    with pytest.raises(textfit.FontNotFoundError):
        textfit.font_for("Comic Sans MS")
    with pytest.raises(ValueError):
        fit(width=0.1)


@pytest.mark.skipif(not HAS_WINDOWS_FONTS, reason="Bahnschrift (Windows font) not installed")
def test_bahnschrift_instances():
    regular = textfit.measure("VASCERA 0123", "Bahnschrift", 112, 40.0)
    bold = textfit.measure("VASCERA 0123", "Bahnschrift", 112, 40.0, bold=True)
    narrow = textfit.measure("VASCERA 0123", "Bahnschrift SemiCondensed", 112, 40.0)
    assert bold.widest_in == pytest.approx(regular.widest_in)  # weight keeps widths
    assert narrow.widest_in < 0.9 * regular.widest_in  # the width axis narrows
    path, variation = textfit.font_for("Bahnschrift", bold=True)
    assert path.name.lower() == "bahnschrift.ttf" and variation == "Bold"
