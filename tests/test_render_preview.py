"""Tests for scripts/render_preview.py (MISSION.md 15.3 preview set)."""
import sys
from pathlib import Path

import numpy as np
import pymupdf as fitz
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import render_preview as rp  # noqa: E402


def _sample_pdf(path: Path) -> Path:
    doc = fitz.open()
    page = doc.new_page(width=200, height=150)
    page.draw_rect(fitz.Rect(0, 0, 100, 150), color=None, fill=(1, 0, 0))
    page.draw_rect(fitz.Rect(100, 0, 200, 150), color=None, fill=(0, 0.6, 0))
    doc.save(path)
    doc.close()
    return path


def test_build_previews_writes_the_whole_critic_set(tmp_path):
    pdf = _sample_pdf(tmp_path / "poster.pdf")
    written = rp.build_previews(pdf, tmp_path / "previews", width=400, dpi=48)

    names = sorted(path.name for path in written)
    assert names == sorted(
        f"poster-preview-{suffix}.png"
        for suffix in ("full", "15ft", "3ft-q1", "3ft-q2", "3ft-q3", "3ft-q4",
                       "squint", "gray", "deut", "prot")
    )
    for path in written:
        assert path.exists() and path.stat().st_size > 0

    full = Image.open(tmp_path / "previews" / "poster-preview-full.png")
    assert full.width == 400
    fifteen = Image.open(tmp_path / "previews" / "poster-preview-15ft.png")
    assert fifteen.width == 600


def test_grayscale_is_neutral_and_cvd_changes_pixels(tmp_path):
    pdf = _sample_pdf(tmp_path / "poster.pdf")
    rp.build_previews(pdf, tmp_path / "previews", width=400, dpi=48)

    full = np.asarray(Image.open(tmp_path / "previews" / "poster-preview-full.png"))
    gray = np.asarray(Image.open(tmp_path / "previews" / "poster-preview-gray.png"))
    deut = np.asarray(Image.open(tmp_path / "previews" / "poster-preview-deut.png"))

    assert np.array_equal(gray[..., 0], gray[..., 1])
    assert np.array_equal(gray[..., 1], gray[..., 2])
    assert not np.array_equal(full, deut)


def test_cvd_runs_in_linear_light():
    """A red pixel must map through linear light, not raw sRGB bytes."""
    red = Image.fromarray(np.array([[[255, 0, 0]]], dtype=np.uint8))
    prot = np.asarray(rp.simulate_cvd(red, rp.PROTANOPIA))[0, 0]
    deut = np.asarray(rp.simulate_cvd(red, rp.DEUTERANOPIA))[0, 0]
    assert abs(int(prot[0]) - 109) <= 1 and abs(int(prot[1]) - 95) <= 1
    assert abs(int(deut[0]) - 163) <= 1 and abs(int(deut[1]) - 144) <= 1
    gray = Image.fromarray(np.array([[[128, 128, 128]]], dtype=np.uint8))
    assert np.array_equal(np.asarray(rp.simulate_cvd(gray, rp.DEUTERANOPIA))[0, 0],
                          np.array([128, 128, 128], dtype=np.uint8))


def test_rejects_both_width_and_dpi(tmp_path):
    pdf = _sample_pdf(tmp_path / "poster.pdf")
    try:
        rp._pixmap_to_image(pdf, width=200, dpi=96)
    except ValueError as error:
        assert "exactly one" in str(error)
    else:
        raise AssertionError("expected ValueError")
