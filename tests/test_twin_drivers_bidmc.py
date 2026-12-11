"""Tests for research/ml/twin/drivers_bidmc.py and physiology.simulate(breaths=...) (M-13).

Most tests use synthetic signals, so CI never needs the network. The last test runs on the real
BIDMC files only if `drivers_bidmc.py --download` has filled the ignored cache folder.
"""

import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "research" / "ml" / "twin"))
import drivers_bidmc as db  # noqa: E402
import physiology as ph  # noqa: E402

FS = db.FS_HZ


def _synthetic_ecg(beats, duration_s, rng, noise=0.02, wander=0.3):
    """Narrow QRS spikes at `beats`, broad T waves, baseline wander and white noise."""
    t = np.arange(int(duration_s * FS)) / FS
    ecg = wander * np.sin(2 * np.pi * 0.25 * t) + noise * rng.standard_normal(len(t))
    for b in beats:
        ecg += 1.0 * np.exp(-0.5 * ((t - b) / 0.010) ** 2)             # R wave
        ecg -= 0.15 * np.exp(-0.5 * ((t - b - 0.03) / 0.008) ** 2)     # S wave
        ecg += 0.30 * np.exp(-0.5 * ((t - b - 0.25) / 0.040) ** 2)     # T wave
    return ecg


def _beats(rng, duration_s, hr_bpm=75.0, sd_s=0.04):
    out, t = [], 0.5
    while t < duration_s - 0.5:
        out.append(t)
        t += 60.0 / hr_bpm + sd_s * rng.standard_normal()
    return np.array(out)


@pytest.mark.parametrize("hr", [50.0, 75.0, 120.0])
def test_r_peaks_found_within_one_sample_with_no_misses(hr):
    rng = np.random.default_rng(int(hr))
    truth = _beats(rng, 120.0, hr_bpm=hr, sd_s=0.02)
    found = db.detect_r_peaks(_synthetic_ecg(truth, 120.0, rng))
    assert len(found) == len(truth)
    assert np.max(np.abs(found - truth)) <= 1.5 / FS


def test_one_huge_artifact_does_not_hide_the_other_beats():
    rng = np.random.default_rng(3)
    truth = _beats(rng, 60.0)
    ecg = _synthetic_ecg(truth, 60.0, rng)
    ecg[int(30.2 * FS):int(30.3 * FS)] += 40.0  # a motion spike 40x the R wave
    found = db.detect_r_peaks(ecg)
    hits = sum(np.min(np.abs(found - b)) < 0.02 for b in truth)
    assert hits >= len(truth) - 2


def test_breaths_from_marks_caps_long_gaps_and_drops_blank_cells():
    marks = np.array([1.0, 4.0, np.nan, 7.0, 10.0, 25.0, 28.0])  # a 15-s pause after 10 s
    onsets, lengths = db.breaths_from_marks(marks)
    assert np.allclose(onsets, [1.0, 4.0, 7.0, 10.0, 25.0])
    assert np.allclose(lengths, [3.0, 3.0, 3.0, 4.5, 3.0])  # 1.5 x median 3 s
    with pytest.raises(ValueError):
        db.breaths_from_marks(np.array([1.0, 2.0]))


def test_clipped_fraction_counts_samples_on_either_rail():
    assert db.clipped_fraction(np.array([0.0, 0.5, 1.0, 0.3, np.nan])) == pytest.approx(0.5)


def _driver():
    beats = np.arange(0.4, 480.0, 0.8)
    onsets = np.arange(1.0, 476.0, 4.0)
    return db.BidmcDriver("xx", beats, onsets, np.full(len(onsets), 4.0), 0.0, 75.0, 75.0, 0.0, 480.0)


def test_window_rezeroes_and_keeps_a_short_lead_in():
    beats, (onsets, lengths) = _driver().window(100.0, 60.0)
    assert beats.min() >= -2.0 and beats.min() < 0.0 and beats.max() < 60.0
    assert onsets.min() >= 0.0 and onsets.max() < 60.0 and len(onsets) == len(lengths) == 15
    assert _driver().rr_bpm == pytest.approx(15.0)
    with pytest.raises(ValueError):
        _driver().window(450.0, 60.0)


def test_qc_flags_a_heart_rate_mismatch():
    d = _driver()
    assert d.passes_qc
    bad = db.BidmcDriver("xx", d.beats_s, d.breath_onsets_s, d.breath_lengths_s, 0.0, 75.0, 90.0, 0.0, 480.0)
    assert not bad.passes_qc


def test_simulate_uses_given_breath_timing_and_is_deterministic():
    beats, breaths = _driver().window(0.0, 120.0)
    a = ph.simulate(duration_s=120.0, seed=5, beats=beats, breaths=breaths)
    b = ph.simulate(duration_s=120.0, seed=5, beats=beats, breaths=breaths)
    assert np.array_equal(a.breath_onsets, breaths[0])
    assert np.array_equal(a.breath_volume, b.breath_volume)
    # Beats come straight from the driver (only those before the end are reported).
    assert np.array_equal(a.beat_times, beats[beats < 120.0])


def test_breathing_change_on_real_timing_speeds_up_without_a_fake_apnea():
    beats, breaths = _driver().window(0.0, 300.0)
    ev = ph.BreathingChange(onset_s=150.0, rr_factor=1.5, depth_factor=0.7)
    base = ph.simulate(duration_s=300.0, seed=2, beats=beats, breaths=breaths)
    chg = ph.simulate(duration_s=300.0, seed=2, beats=beats, breaths=breaths, events=[ev])
    pre = base.t < 150.0
    assert np.array_equal(base.breath_volume[pre], chg.breath_volume[pre])
    after = chg.breath_onsets[chg.breath_onsets >= 150.0]
    assert np.median(np.diff(after)) == pytest.approx(4.0 / 1.5)
    assert after.max() > 300.0 - 4.0 / 1.5  # breaths reach the end of the record
    assert np.max(np.diff(after)) <= 4.0 / 1.5 + 1e-9


def test_given_breaths_must_be_well_formed():
    with pytest.raises(ValueError):
        ph.simulate(duration_s=30.0, breaths=(np.array([1.0, 0.5]), np.array([2.0, 2.0])))


@pytest.mark.skipif(not (db.CACHE_DIR / db.csv_name("01", "Signals")).exists(),
                    reason="BIDMC cache not downloaded (run drivers_bidmc.py --download)")
def test_real_record_matches_the_bedside_monitor():
    d = db.load_record("01")
    assert d.passes_qc and abs(d.hr_detected_bpm - d.hr_monitor_bpm) < 2.0
    beats, breaths = d.window(60.0, 300.0)
    phys = ph.simulate(duration_s=300.0, seed=0, beats=beats, breaths=breaths)
    assert len(phys.beat_times) > 300 and len(phys.breath_onsets) > 50
