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


def test_hosa_poster_word_guides_and_font_targets():
    """Verify v1 poster copy stays within HOSA word limits and readability font targets."""
    from pptx import Presentation

    prs = Presentation(ROOT / "deliverables" / "poster" / "Vascera-poster.pptx")
    slide = prs.slides[0]
    by_prefix = {}
    for shape in slide.shapes:
        if not shape.has_text_frame or not shape.text.strip():
            continue
        runs = [r for p in shape.text_frame.paragraphs for r in p.runs if r.font.size]
        size_pt = runs[0].font.size.pt if runs else 0
        by_prefix[shape.text[:25]] = (len(shape.text.split()), size_pt)

    def lookup(prefix):
        matches = [v for k, v in by_prefix.items() if k.startswith(prefix)]
        assert len(matches) == 1, prefix
        return matches[0]

    title_words, title_pt = lookup("Can inductive sensing")
    abstract_words, abstract_pt = lookup("ABSTRACT -")
    methods_words, methods_pt = lookup("PLANNED, NOT COMPLETED")
    hand_words, hand_pt = lookup("2026-10-24 hand-proximity")
    depth_words, depth_pt = lookup("Physics scenarios at")
    shield_words, shield_pt = lookup("Conditional model: if")
    evidence_words, evidence_pt = lookup("2026-10-30 onboard-coil")
    next_words, next_pt = lookup("Next: characterize coil")
    refs_words, refs_pt = lookup("1. CDC. Data and Stat")

    assert title_words <= 100 and title_pt >= 65
    assert abstract_words <= 250 and abstract_pt >= 24
    assert methods_words <= 200 and methods_pt >= 24
    assert hand_words + depth_words + shield_words <= 200
    assert min(hand_pt, depth_pt, shield_pt) >= 24
    assert evidence_words + next_words <= 200
    assert min(evidence_pt, next_pt) >= 24
    assert refs_words <= 100 and refs_pt >= 18

