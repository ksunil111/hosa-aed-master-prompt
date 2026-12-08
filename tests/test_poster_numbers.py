"""Checks that the poster's Results numbers reproduce the values already quoted in reviewed documents."""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "research" / "analysis"))
import poster_numbers as pn  # noqa: E402


def test_hand_test_matches_reviewed_values():
    h = pn.hand_test_stats(pn.read_hand_test(ROOT / "PROJECT.md"))
    assert h["n_baselines"] == 5
    assert h["lhr_mean"] == pytest.approx(382554.12, abs=0.01)
    assert h["lhr_sd"] == pytest.approx(8.75, abs=0.01)      # PROJECT-RECONSTRUCTION.md s.7
    assert h["lhr_pi95"] == pytest.approx(26.6, abs=0.05)    # t(4) x SD x sqrt(1.2)
    assert h["lhr_shift_2cm_vs_mean"] == pytest.approx(-46.6, abs=0.05)
    assert h["lhr_shift_2cm_vs_neighbors"] == pytest.approx(-50.2, abs=0.05)   # JUDGE-QA Q5
    assert h["lhr_shift_1cm_vs_neighbors"] == pytest.approx(-90.75, abs=0.01)
    assert h["rp_sd_ppm"] == pytest.approx(6800, rel=0.01)   # "about 6,800 ppm"


def test_modeled_signal_range_3cm():
    lo, hi, freqs = pn.signal_range(ROOT / "research" / "analysis" / "signal-estimate-SIMULATED.csv", 3)
    assert (round(lo, 2), round(hi, 2)) == (4.94, 14.83)
    assert freqs == [2, 4, 6]


def test_every_row_is_labeled():
    labels = ("MEASURED", "DERIVED", "MODELED", "SIMULATED", "PLANNING")
    for topic, value, label, source in pn.build():
        assert label.startswith(labels), topic
        assert "nan" not in value, topic
        assert source, topic


def test_shield_range_labels_stay_inside_axes():
    poster = ROOT / "deliverables" / "poster"
    sys.path.insert(0, str(poster))
    from build_poster import add_shield_range_labels

    fig, ax = plt.subplots(figsize=(9.5, 4.3))
    ax.set_xlim(1e-8, 2)
    ax.set_yticks([0, 1])
    ranges = [
        ("Solid metal foil", 3.3e-7, 8.8e-4),
        ("Resistive film", 0.980, 1.000),
    ]
    add_shield_range_labels(ax, ranges)
    fig.canvas.draw()

    axes_bbox = ax.get_window_extent()
    for text in ax.texts:
        text_bbox = text.get_window_extent(renderer=fig.canvas.get_renderer())
        assert axes_bbox.contains(*text_bbox.get_points()[0])
        assert axes_bbox.contains(*text_bbox.get_points()[1])
    plt.close(fig)
