"""Tests for research/ml/models/features.py. Every signal here is SIMULATED toy data made in the test."""
import math
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "research" / "ml" / "models"))

import features as ft  # noqa: E402

FS = 100.0


def coil(seconds, hb, br, hr=1.2, rr=0.25, noise=0.3, seed=0, phase=0.0, drift=None, drift_gain=0.0):
    """A toy coil signal: heartbeat sine + breathing sine + white noise (+ a drift-coil leak)."""
    rng = np.random.default_rng(seed)
    t = np.arange(int(seconds * FS)) / FS
    x = hb * np.sin(2 * np.pi * hr * t + phase) + br * np.sin(2 * np.pi * rr * t) + noise * rng.normal(size=len(t))
    if drift is not None:
        x = x + drift_gain * drift
    return x


def drift_walk(seconds, seed=99, step=0.05):
    return np.cumsum(np.random.default_rng(seed).normal(scale=step, size=int(seconds * FS)))


def window(seconds, region_hb, other_hb=5.0, ref_hb=10.0, br=8.0, ref_br=4.0, seed=0, drift_gain=0.0, l_hb=None):
    d = drift_walk(seconds, seed=seed + 50)
    return {
        "rp": coil(seconds, region_hb, br, seed=seed + 1, drift=d, drift_gain=drift_gain),
        "l": coil(seconds, region_hb if l_hb is None else l_hb, br, seed=seed + 2),
        "other_rp": coil(seconds, other_hb, br, seed=seed + 3),
        "ref_rp": coil(seconds, ref_hb, ref_br, seed=seed + 4, phase=0.3),
        "drift_rp": d,
    }


def test_heart_rate_from_reference_coil():
    ref = coil(60, hb=10, br=4, hr=1.37)
    assert ft.heart_rate_hz(ref, FS) == pytest.approx(1.37, abs=0.05)


def test_band_amplitude_recovers_a_known_sine_within_10_percent():
    """Mirrors SV-T07: a known pulse amplitude must come back within 10%."""
    x = coil(60, hb=5.0, br=8.0, noise=0.5)
    assert ft.heartbeat_amplitude(x, FS, 1.2) == pytest.approx(5.0, rel=0.10)
    assert ft.breathing_amplitude(x, FS) == pytest.approx(8.0, rel=0.10)


def test_no_change_gives_features_near_zero():
    f = ft.region_features(window(60, 5.0, seed=10), window(120, 5.0, seed=20), FS)
    for name in ("hb_norm_change_rp", "br_norm_change_rp", "lr_asym_rp"):
        assert abs(f[name]) < 0.15, (name, f[name])


def test_local_75_percent_pulse_loss_reads_as_log_quarter():
    """The 'lost pulse' class: heartbeat drops to 25% in one region, breathing unchanged."""
    f = ft.region_features(window(60, 1.25, seed=10, l_hb=1.25), window(120, 5.0, seed=20), FS)
    assert f["hb_norm_change_rp"] == pytest.approx(math.log(0.25), abs=0.2)
    assert f["hb_norm_change_l"] == pytest.approx(math.log(0.25), abs=0.2)
    assert abs(f["br_norm_change_rp"]) < 0.15            # still breathes
    assert f["lr_asym_rp"] < -1.0                         # the other lung kept its pulse


def test_reference_normalization_cancels_a_global_drop():
    """Hard negative 'global low cardiac output': every coil's pulse halves. Raw change sees a drop;
    the reference-normalized feature does not. This is why H6 expects normalization to help."""
    now = window(60, 2.5, other_hb=2.5, ref_hb=5.0, seed=10)
    f = ft.region_features(now, window(120, 5.0, seed=20), FS)
    assert f["hb_raw_change_rp"] == pytest.approx(math.log(0.5), abs=0.2)
    assert abs(f["hb_norm_change_rp"]) < 0.2
    assert abs(f["lr_asym_rp"]) < 0.2


def test_drift_correction_removes_a_leaking_drift_coil():
    """A strong drift-coil leak hides the heartbeat amplitude; the baseline fit removes it."""
    now, base = window(60, 5.0, seed=10, drift_gain=40.0), window(120, 5.0, seed=20, drift_gain=40.0)
    with_fix = ft.region_features(now, base, FS, use_drift=True)
    without = ft.region_features(now, base, FS, use_drift=False)
    assert abs(with_fix["hb_norm_change_rp"]) < 0.2
    assert abs(without["hb_norm_change_rp"]) > abs(with_fix["hb_norm_change_rp"])


def test_coherence_falls_when_the_region_pulse_is_gone():
    f = ft.region_features(window(60, 0.0, seed=10), window(120, 5.0, seed=20), FS)
    assert f["coh_change_rp"] < -0.3


def test_primary_feature_names_match_prereg():
    f = ft.region_features(window(60, 5.0, seed=1), window(120, 5.0, seed=2), FS)
    assert set(ft.PRIMARY_FEATURES) <= set(f)
    assert len(ft.PRIMARY_FEATURES) == 5
