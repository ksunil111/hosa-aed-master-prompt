"""Render the poster preview set the Visual Critique Loop needs (MISSION.md 15.3).

Plain words: this takes the finished poster PDF and makes the pictures our critics look at:
the whole poster, a small "seen from 15 feet" copy, one-to-one crops of each quarter (what the
text looks like from 3 feet), a blurred "squint" copy, a grayscale copy, and two colour-blind
simulations. It uses PyMuPDF to read the PDF and Pillow to transform the images, so it runs on
any machine with our normal Python requirements (no LibreOffice, no ImageMagick).

Usage:
    python scripts/render_preview.py deliverables/poster/v2/Vascera-HOSA-v2.pdf
    python scripts/render_preview.py <poster.pdf> --out mission/previews --width 2400

Outputs (in the output folder, named after the PDF):
    <stem>-preview-full.png       whole poster, --width pixels wide (default 2400)
    <stem>-preview-15ft.png       same, downscaled to 600 px (roughly a 15-ft glance)
    <stem>-preview-3ft-q1..q4.png four 1:1 quadrant crops at --dpi (default 96, screen 1:1)
    <stem>-preview-squint.png     Gaussian blur, sigma 8 px at 2400 px wide
    <stem>-preview-gray.png       grayscale
    <stem>-preview-deut.png       deuteranopia simulation (Machado 2009, severity 1.0)
    <stem>-preview-prot.png       protanopia simulation (Machado 2009, severity 1.0)

The colour-blind matrices are linear-light RGB transforms: simulate_cvd decodes sRGB to
linear light, applies the Machado matrix, then re-encodes. This is a review aid, not a
colorimetric simulation. The critic sign-off stays human (MISSION.md 15.2 G15).
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pymupdf as fitz
from PIL import Image, ImageFilter, ImageOps

# Machado, Oliveira & Fernandes (2009), severity 1.0. Linear-light RGB matrices;
# simulate_cvd converts sRGB in and out.
PROTANOPIA = np.array([
    [0.152286, 1.052583, -0.204868],
    [0.114503, 0.786281, 0.099216],
    [-0.003882, -0.048116, 1.051998],
])
DEUTERANOPIA = np.array([
    [0.367322, 0.860646, -0.227968],
    [0.280085, 0.672501, 0.047413],
    [-0.011820, 0.042940, 0.968881],
])


def _pixmap_to_image(pdf: Path, page_index: int = 0, width: int | None = None,
                     dpi: float | None = None) -> Image.Image:
    """Rasterise one PDF page. Give either a pixel width or a dpi, not both."""
    if (width is None) == (dpi is None):
        raise ValueError("give exactly one of width or dpi")
    with fitz.open(pdf) as doc:
        if not doc:
            raise ValueError(f"{pdf} has no pages")
        page = doc[page_index]
        if width is not None:
            zoom = width / page.rect.width
        else:
            zoom = dpi / 72.0
        pix = page.get_pixmap(matrix=fitz.Matrix(zoom, zoom), alpha=False)
        return Image.frombytes("RGB", (pix.width, pix.height), pix.samples)


def _srgb_to_linear(values: np.ndarray) -> np.ndarray:
    """Convert sRGB channel values in [0, 1] to linear light."""
    return np.where(values <= 0.04045, values / 12.92,
                    ((values + 0.055) / 1.055) ** 2.4)


def _linear_to_srgb(values: np.ndarray) -> np.ndarray:
    """Convert linear light values in [0, 1] back to sRGB."""
    values = np.clip(values, 0.0, 1.0)
    return np.where(values <= 0.0031308, values * 12.92,
                    1.055 * values ** (1.0 / 2.4) - 0.055)


def simulate_cvd(image: Image.Image, matrix: np.ndarray) -> Image.Image:
    """Apply a 3x3 colour-vision-deficiency matrix in linear light.

    The Machado (2009) matrices are defined on linear-light RGB, so the sRGB
    pixels are decoded first and re-encoded afterwards. Applying them directly
    to sRGB values shifts the simulated colours and breaks the intended
    severity 1.0.
    """
    pixels = np.asarray(image, dtype=np.float32) / 255.0
    linear = _srgb_to_linear(pixels)
    transformed = _linear_to_srgb(linear @ matrix.T)
    return Image.fromarray((transformed * 255.0 + 0.5).astype(np.uint8), "RGB")


def three_foot_crops(pdf: Path, dpi: float = 96.0) -> list[Image.Image]:
    """Render the page once at print scale, then cut it into four overlapping-free quadrants."""
    page = _pixmap_to_image(pdf, dpi=dpi)
    mid_x, mid_y = page.width // 2, page.height // 2
    boxes = [
        (0, 0, mid_x, mid_y),
        (mid_x, 0, page.width, mid_y),
        (0, mid_y, mid_x, page.height),
        (mid_x, mid_y, page.width, page.height),
    ]
    return [page.crop(box) for box in boxes]


def build_previews(pdf: Path, out_dir: Path, width: int = 2400, dpi: float = 96.0) -> list[Path]:
    """Write every preview file for one PDF and return the paths written."""
    if width < 200:
        raise ValueError("width must be at least 200 pixels")
    pdf = Path(pdf)
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = pdf.stem

    full = _pixmap_to_image(pdf, width=width)
    written: list[Path] = []

    def save(image: Image.Image, suffix: str) -> None:
        path = out_dir / f"{stem}-preview-{suffix}.png"
        image.save(path)
        written.append(path)

    save(full, "full")
    save(full.resize((600, round(600 * full.height / full.width)), Image.LANCZOS), "15ft")
    for index, crop in enumerate(three_foot_crops(pdf, dpi=dpi), start=1):
        save(crop, f"3ft-q{index}")
    sigma = 8.0 * full.width / 2400.0
    save(full.filter(ImageFilter.GaussianBlur(sigma)), "squint")
    save(ImageOps.grayscale(full).convert("RGB"), "gray")
    save(simulate_cvd(full, DEUTERANOPIA), "deut")
    save(simulate_cvd(full, PROTANOPIA), "prot")
    return written


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("pdf", type=Path, help="poster PDF (one page)")
    parser.add_argument("--out", type=Path, default=None,
                        help="output folder (default: <pdf folder>/previews)")
    parser.add_argument("--width", type=int, default=2400, help="full preview width in pixels")
    parser.add_argument("--dpi", type=float, default=96.0, help="3-ft crop resolution")
    args = parser.parse_args()

    out_dir = args.out if args.out is not None else args.pdf.parent / "previews"
    for path in build_previews(args.pdf, out_dir, width=args.width, dpi=args.dpi):
        print(path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
