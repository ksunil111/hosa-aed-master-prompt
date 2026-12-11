"""Tests for research/ml/twin/physiology.py (M-14 part 1). All data here is SIMULATED."""

import hashlib
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "research" / "ml" / "twin"))
import physiology as ph  # noqa: E402


def _digest(phys):
    h = hashlib.sha256()
    for arr in (phys.t, phys.beat_times, phys.breath_volume, phys.lung_pulse, phys.systemic_pulse,
                *phys.air.values(), *phys.blood.values()):
        h.update(np.ascontiguousarray(arr).tobytes())
    return h.hexdigest()


def test_cycle_shape_is_a_smooth_bump():
    u = np.linspace(0, 0.999, 1000)
    g = ph.cycle_shape(u, 0.3)
    assert g[0] == pytest.approx(0.0) and g.max() == pytest.approx(1.0, abs=1e-4)
    assert u[np.argmax(g)] == pytest.approx(0.3, abs=2e-3)
    assert np.all(ph.cycle_shape(np.array([-0.1, 1.0, 1.2]), 0.3) == 0)


def test_heart_and_breathing_rates_match_settings():
    p = ph.PhysiologyParams(hr_bpm=80, rr_bpm=12, sighs_per_hour=0, apneas_per_hour=0)
    phys = ph.simulate(p, duration_s=600, seed=3)
    hr = 60.0 / np.diff(phys.beat_times).mean()
    rr = 60.0 / np.diff(phys.breath_onsets).mean()
    assert hr == pytest.approx(80, rel=0.05)
    assert rr == pytest.approx(12, rel=0.08)
    sdnn = np.diff(phys.beat_times).std()
    assert 0.01 < sdnn < 0.12  # heart-rate variability is present but physiological


def test_respiratory_sinus_arrhythmia_shortens_intervals_on_inspiration():
    p = ph.PhysiologyParams(rsa_frac=0.06, hrv_sd_s=0.005, sighs_per_hour=0, breath_cv=0.05)
    phys = ph.simulate(p, duration_s=600, seed=1)
    beats = phys.beat_times[phys.beat_times > 0]
    rr = np.diff(beats)
    vol = np.interp(beats[:-1], phys.t, phys.breath_volume)
    assert np.corrcoef(vol, rr)[0, 1] < -0.3


def test_fractions_are_valid_and_breathing_raises_air():
    phys = ph.simulate(duration_s=120, seed=0)
    for region in ph.LUNG_REGIONS:
        air, blood = phys.air[region], phys.blood[region]
        assert np.all(air >= 0.75 - 1e-12) and np.all(air < 1) and np.all(blood >= 0)
        assert np.all(air + blood <= 1)
        assert np.corrcoef(air, phys.breath_volume)[0, 1] > 0.99
    peak = phys.blood[ph.LUNG_REGIONS[0]].max()
    assert 0.004 < peak <= 0.005  # pulse_blood_frac, slightly diluted by the inflated volume


def test_null_check_zero_severity_is_identical_to_normal():
    """MISSION.md 8.8 item 5: a perfusion loss with s = 0 is the same signal as normal."""
    normal = ph.simulate(duration_s=180, seed=42)
    null = ph.simulate(duration_s=180, seed=42,
                       events=[ph.PerfusionLoss("lung_left_lower", 0.0, onset_s=60.0)])
    assert _digest(null) == _digest(normal)


def test_reproducible_same_seed_same_hash():
    """MISSION.md 8.8 item 7."""
    a = ph.simulate(duration_s=60, seed=7)
    b = ph.simulate(duration_s=60, seed=7)
    c = ph.simulate(duration_s=60, seed=8)
    assert _digest(a) == _digest(b) != _digest(c)


@pytest.mark.parametrize("severity", ph.SEVERITIES)
def test_perfusion_loss_cuts_only_its_region_and_spares_breathing(severity):
    onset = 60.0
    normal = ph.simulate(duration_s=180, seed=5)
    sick = ph.simulate(duration_s=180, seed=5,
                       events=[ph.PerfusionLoss("lung_right_upper", severity, onset_s=onset)])
    after = normal.t >= onset
    before = ~after
    target = "lung_right_upper"
    ratio = sick.blood[target][after].sum() / normal.blood[target][after].sum()
    assert ratio == pytest.approx(1.0 - severity, abs=1e-9)
    np.testing.assert_array_equal(sick.blood[target][before], normal.blood[target][before])
    for region in ph.LUNG_REGIONS:
        np.testing.assert_array_equal(sick.air[region], normal.air[region])  # ventilation unchanged
        if region != target:
            np.testing.assert_array_equal(sick.blood[region], normal.blood[region])


def test_redistribution_moves_lost_pulse_to_other_regions():
    event = ph.PerfusionLoss("lung_left_upper", 0.75, onset_s=30.0, redistribution=0.6)
    phys = ph.simulate(duration_s=90, seed=2, events=[event])
    late = phys.t >= 30.0
    assert phys.pulse_gain["lung_left_upper"][late] == pytest.approx(0.25)
    assert phys.pulse_gain["lung_right_lower"][late] == pytest.approx(1.0 + 0.6 * 0.75 / 3)


def test_low_cardiac_output_drops_every_region_together():
    event = ph.LowCardiacOutput(drop=0.4, onset_s=30.0, ramp_s=0.0)
    phys = ph.simulate(duration_s=90, seed=2, events=[event])
    late = phys.t >= 30.0
    gains = np.array([phys.pulse_gain[r][late] for r in ph.LUNG_REGIONS])
    assert np.allclose(gains, 0.6)  # no regional difference: a regional detector must not fire


def test_breathing_change_speeds_breaths_and_keeps_beats():
    change = ph.BreathingChange(onset_s=300.0, rr_factor=1.6, depth_factor=0.6)
    p = ph.PhysiologyParams(sighs_per_hour=0)
    phys = ph.simulate(p, duration_s=600, seed=4, events=[change])
    gaps = np.diff(phys.breath_onsets)
    early = gaps[phys.breath_onsets[:-1] < 280].mean()
    late = gaps[phys.breath_onsets[:-1] > 320].mean()
    assert late / early == pytest.approx(1 / 1.6, rel=0.12)


def test_breathing_change_leaves_the_record_before_onset_untouched():
    """Paired records (M-15): same seed with and without the event match exactly before onset."""
    onset = 200.0
    base = ph.simulate(duration_s=300, seed=3)
    changed = ph.simulate(duration_s=300, seed=3, events=[ph.BreathingChange(onset_s=onset)])
    before = base.t < onset
    np.testing.assert_array_equal(changed.breath_volume[before], base.breath_volume[before])
    early = base.beat_times[base.beat_times < onset - 2.0]
    np.testing.assert_array_equal(changed.beat_times[: len(early)], early)
    # the pulse rendered from those beats matches up to the last pre-onset beat
    upto = base.t < early[-1]
    np.testing.assert_array_equal(changed.lung_pulse[upto], base.lung_pulse[upto])


def test_apneas_create_breath_free_gaps():
    p = ph.PhysiologyParams(apneas_per_hour=60, apnea_s=(15.0, 15.0), breath_cv=0.05)
    phys = ph.simulate(p, duration_s=900, seed=9)
    assert np.diff(phys.breath_onsets).max() > 15.0


def test_real_beat_times_can_drive_the_pulse():
    beats = np.arange(0.0, 60.0, 0.8)
    phys = ph.simulate(duration_s=60, seed=0, beats=beats)
    np.testing.assert_array_equal(phys.beat_times, beats)
    peaks = phys.t[1:-1][(phys.lung_pulse[1:-1] > phys.lung_pulse[:-2]) &
                         (phys.lung_pulse[1:-1] >= phys.lung_pulse[2:]) & (phys.lung_pulse[1:-1] > 0.9)]
    assert len(peaks) == pytest.approx(len(beats), abs=2)


def test_sample_params_stays_in_ranges():
    rng = np.random.default_rng(0)
    for _ in range(50):
        p = ph.sample_params(rng)
        assert 50 <= p.hr_bpm <= 120 and 10 <= p.rr_bpm <= 30
        assert 0.002 <= p.pulse_blood_frac <= 0.015


def test_bad_inputs_raise():
    with pytest.raises(ValueError):
        ph.PerfusionLoss("lung_middle", 0.5, 10.0)
    with pytest.raises(ValueError):
        ph.PerfusionLoss("lung_left_upper", 1.5, 10.0)
    with pytest.raises(ValueError):
        ph.PhysiologyParams(hr_bpm=10)
    with pytest.raises(ValueError):
        ph.LowCardiacOutput(drop=1.5, onset_s=10.0)
    with pytest.raises(ValueError):
        ph.BreathingChange(onset_s=10.0, rr_factor=0.0)
