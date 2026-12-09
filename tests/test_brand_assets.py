"""Tests for design/brand_assets.py (wordmark, pulse ribbon, icons; M-02)."""

import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from design import brand_assets as ba  # noqa: E402


def test_beat_is_one_periodic_heartbeat_with_a_unit_spike():
    phase = np.linspace(0, 1, 4001)
    shape = ba.beat(phase)
    assert abs(np.argmax(shape) / 4000 - 0.31) < 0.005  # the R spike
    assert abs(shape.max() - 1.0) < 0.02
    np.testing.assert_allclose(ba.beat(phase + 1.0), shape, atol=1e-12)
    assert abs(ba.beat(0.9)) < 0.01  # flat between beats


def test_ribbon_is_flat_only_inside_the_span():
    xs, y, mask = ba.ribbon_trace(flat=(20.0, 30.0))
    assert np.all(y[mask] == 0.0)
    assert xs[mask].min() >= 20.0 and xs[mask].max() <= 30.0
    assert y[~mask].max() > 0.9  # real beats outside the flat stretch
    assert ba.ribbon_trace()[0][0] == ba.G["margin"]


def _rgba(path: Path) -> Image.Image:
    image = Image.open(path)
    assert image.mode == "RGBA"
    assert image.getpixel((0, 0))[3] == 0  # transparent background
    assert "Software" not in image.info
    return image


def test_assets_are_transparent_sized_and_metadata_free(tmp_path):
    mark_png, mark_svg = ba.wordmark("noir", tmp_path)
    (ribbon,) = ba.pulse_ribbon("paper", tmp_path, flat=(12.625, 35.375))
    icon_png, icon_svg = ba.icon("coil", "noir", tmp_path)
    assert _rgba(ribbon).size == (round(46 * ba.DPI), round(0.75 * ba.DPI))
    assert _rgba(icon_png).size == (ba.DPI, ba.DPI)
    width, height = _rgba(mark_png).size
    assert height == round(1.6 * ba.DPI) and width > 4 * height
    for svg in (mark_svg, icon_svg):
        text = svg.read_text(encoding="utf-8")
        assert "<svg" in text and "<dc:date>" not in text


def test_every_icon_draws_in_both_themes(tmp_path):
    for name in ba.ICONS:
        for theme in ("noir", "paper"):
            png, _ = ba.icon(name, theme, tmp_path)
            alpha = np.asarray(Image.open(png))[..., 3]
            assert 0.02 < (alpha > 0).mean() < 0.6, name  # some ink, mostly transparent
