"""Tests for design/contrast_check.py and design/cvd_check.py (M-01, MISSION.md 10.3)."""

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import numpy as np  # noqa: E402
import pytest  # noqa: E402
from PIL import Image  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from design import contrast_check as cc  # noqa: E402
from design import cvd_check as cvd  # noqa: E402
from design import vascera_style as vs  # noqa: E402


def test_contrast_and_lightness_reference_values():
    assert cc.contrast("#000000", "#FFFFFF") == pytest.approx(21.0)
    assert cc.contrast("#101B2E", "#101B2E") == pytest.approx(1.0)
    assert cc.lightness(np.array([[0, 0, 0], [1, 1, 1]])).round(3).tolist() == [0.0, 100.0]


def test_current_tokens_pass(capsys):
    assert cc.main() == 0
    out = capsys.readouterr().out
    assert "0 fail" in out
    assert "text_muted on panel" in out  # reported as WARN (4.35:1), never as text


def test_a_bad_token_fails(monkeypatch):
    real = vs.palette

    def broken(theme=None):
        pal = real(theme)
        pal["color"]["text_primary"] = pal["color"]["panel_line"]
        return pal

    monkeypatch.setattr(vs, "palette", broken)
    rows = cc.theme_checks("noir")
    assert any(status == "FAIL" and "text_primary" in msg for status, msg in rows)


def test_cvd_matches_render_preview_reference():
    red = cvd.simulate_colors({"red": "#FF0000"}, cvd.PROTANOPIA)["red"]
    assert np.round(red * 255).astype(int).tolist() == [109, 95, 0]  # same as test_render_preview
    grey = cvd.simulate_colors({"g": "#808080"}, cvd.TRITANOPIA)["g"]
    assert np.allclose(grey, grey[0], atol=0.01)  # neutral greys stay neutral


def test_palette_report_finds_the_tritan_cyan_green_pair():
    close = cvd.palette_report("noir")
    kinds = {kind for kind, *_ in close}
    assert kinds == {"trit"}  # no red-green collapse in the accent set
    names = " ".join(f"{a} {b}" for _, a, b, _, _ in close)
    assert "field_cyan" in names and "ok_green" in names


def test_simulate_image_writes_three_files(tmp_path):
    source = tmp_path / "F99-test-SIMULATED.png"
    Image.new("RGB", (8, 8), (255, 59, 92)).save(source)
    written = cvd.simulate_image(source)
    assert [p.name for p in written] == [f"F99-test-SIMULATED-cvd-{k}.png" for k in ("prot", "deut", "trit")]
    assert all(p.is_file() for p in written)
