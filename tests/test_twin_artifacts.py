"""Tests for research/ml/twin/artifacts.py (M-14 part 2). All data here is SIMULATED."""

import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "research" / "ml" / "twin"))
import artifacts as ar  # noqa: E402


def _only(**kw):
    base = dict(name="t", white_ppm=0.0, pink_ppm=0.0, walk_ppm_per_sqrt_s=0.0, temp_ppm=0.0)
    base.update(kw)
    return ar.NoiseScenario(**base)


def test_onboard_white_noise_is_the_p3_report_in_ppm():
    """9 codes on a 55,600-code baseline = 162 ppm (PREREG noise unit)."""
    assert ar.ONBOARD_WITHIN_RUN_CODES / ar.RP0_CODE * 1e6 == pytest.approx(
        ar.SCENARIOS["onboard-measured"].white_ppm, rel=0.01)


def test_white_component_std():
    x = ar.sensor_noise(100_000, _only(white_ppm=100.0), np.random.default_rng(0))
    assert x.std() * 1e6 == pytest.approx(100.0, rel=0.02)


def test_random_walk_rms_grows_with_sqrt_time():
    rng = np.random.default_rng(1)
    s = _only(walk_ppm_per_sqrt_s=150.0)
    ends = np.array([ar.sensor_noise(6000, s, rng)[-1] for _ in range(400)]) * 1e6  # 60 s each
    assert np.sqrt(np.mean(ends ** 2)) == pytest.approx(150.0 * np.sqrt(60.0), rel=0.12)


def test_onboard_ten_minute_wander_is_inside_the_between_run_range():
    """RMS wander after 10 min should sit inside the 50-400-code between-run shifts (MISSION 8.5)."""
    s = ar.SCENARIOS["onboard-measured"]
    codes = s.walk_ppm_per_sqrt_s * np.sqrt(600.0) * 1e-6 * ar.RP0_CODE
    assert 50 < codes < 400


def test_pink_noise_has_a_one_over_f_spectrum():
    x = ar.pink_noise(2 ** 16, np.random.default_rng(2))
    f = np.fft.rfftfreq(len(x))[1:]
    p = np.abs(np.fft.rfft(x))[1:] ** 2
    slope = np.polyfit(np.log(f), np.log(p), 1)[0]
    assert slope == pytest.approx(-1.0, abs=0.1)
    assert x.std() == pytest.approx(1.0)


def test_temperature_term_is_stationary_with_its_std():
    rng = np.random.default_rng(3)
    s = _only(temp_ppm=500.0, temp_tau_s=5.0)
    x = np.concatenate([ar.sensor_noise(5000, s, rng) for _ in range(40)]) * 1e6
    assert x.std() == pytest.approx(500.0, rel=0.1)


def test_noise_level_endpoints_and_log_spacing():
    a, b = ar.noise_level(0.0), ar.noise_level(1.0)
    assert a.white_ppm == pytest.approx(ar.SCENARIOS["onboard-measured"].white_ppm)
    assert b.white_ppm == pytest.approx(ar.SCENARIOS["external-optimistic"].white_ppm)
    levels = [ar.noise_level(u).white_ppm for u in np.linspace(0, 1, 7)]
    assert np.allclose(np.diff(np.log(levels)), np.diff(np.log(levels))[0])
    with pytest.raises(ValueError):
        ar.noise_level(1.5)


def test_scenarios_are_ordered_from_noisy_to_quiet():
    names = ("onboard-measured", "external-mid", "external-optimistic")
    for field in ("white_ppm", "pink_ppm", "walk_ppm_per_sqrt_s", "temp_ppm"):
        values = [getattr(ar.SCENARIOS[n], field) for n in names]
        assert values == sorted(values, reverse=True)


def test_quantize_rounds_to_whole_codes():
    frac = np.array([0.0, 0.4, 0.6, -1.4]) / ar.RP0_CODE
    np.testing.assert_allclose(ar.quantize(frac) * ar.RP0_CODE, [0, 0, 1, -1])


def test_events_step_burst_and_reset_gap():
    rng = np.random.default_rng(4)
    x = np.zeros(10_000)
    events = [ar.DriftStep(20.0, 300.0), ar.MotionBurst(40.0, 5.0, 2000.0), ar.ResetGap(70.0, 3.0, -100.0)]
    y = ar.apply_events(x, events, rng)
    assert y[1999] == 0 and y[2000] * ar.RP0_CODE == pytest.approx(300.0)
    burst = y[4000:4500] - 300.0 / ar.RP0_CODE
    assert 500e-6 < burst.std() < 2000e-6
    assert np.all(np.isnan(y[7000:7300]))
    assert y[7300] * ar.RP0_CODE == pytest.approx(200.0)
    assert not np.isnan(y[:7000]).any()


def test_sample_events_reproducible_and_rates_scale():
    a = ar.sample_events(36_000, np.random.default_rng(5))
    b = ar.sample_events(36_000, np.random.default_rng(5))
    assert a == b
    many = ar.sample_events(360_000, np.random.default_rng(6), motion_per_hour=4.0)
    n_motion = sum(isinstance(e, ar.MotionBurst) for e in many)
    assert n_motion == pytest.approx(400, rel=0.2)
    assert all(50 <= abs(e.codes) <= 400 for e in many if isinstance(e, ar.DriftStep))


def test_same_seed_same_noise():
    s = ar.SCENARIOS["external-mid"]
    a = ar.sensor_noise(3000, s, np.random.default_rng(7))
    b = ar.sensor_noise(3000, s, np.random.default_rng(7))
    np.testing.assert_array_equal(a, b)


def test_known_gap_onboard_slow_drift_is_gentler_than_the_measured_baseline_spread():
    """Pins the ASSUMPTIONS.md calibration gap: 5 MEASURED 2026-10-24 baselines spread 378.5 codes,
    but the onboard-measured slow terms give much less for baselines 2 min apart. If someone retunes
    the scenario, this test tells them to update ASSUMPTIONS.md too."""
    rows = Path(__file__).resolve().parent.parent / "data" / "bench" / "onboard"
    csv = rows / "2026-10-24-onboard-hand-test-MEASURED.csv"
    lines = [ln.split(",") for ln in csv.read_text().splitlines()[1:]]
    measured = np.std([float(r[2]) for r in lines if r[1] == "baseline"], ddof=1)
    assert measured == pytest.approx(378.5, abs=0.5)
    s = ar.SCENARIOS["onboard-measured"]
    spreads = [np.std(ar.sensor_noise(48_001, s, np.random.default_rng(k))[::12_000] * ar.RP0_CODE, ddof=1)
               for k in range(40)]
    assert 40 < np.median(spreads) < 150 < measured
