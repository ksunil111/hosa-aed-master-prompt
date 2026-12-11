"""Bench twin (M-16): physics checks behind PREDICTIONS-BENCH.md. SIMULATED.

Each test pins one reason a judge could trust (or attack) a prediction:
- the balloon integral reduces to signal_estimate.py's sphere formula when the balloon is small;
- the bath/air ratio is exactly the conductivity contrast, and the 3/5/7 cm ratios do not depend on
  frequency or Q (that is why P2 and P6 are the sharp predictions);
- signs: more saline lowers Rp, the pulse falls with distance;
- the SNR comes from the team's own bench analysis, and pure noise reads about 1.25, not 0;
- the committed PREDICTIONS-BENCH.md is exactly what the script writes.
"""
import math
import sys
from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "research" / "ml" / "twin"))
import bench_twin as B  # noqa: E402
from coil import spiral_field  # noqa: E402
from signal_estimate import saline_sigma  # noqa: E402


def test_small_balloon_matches_the_uniform_field_sphere_formula():
    # On the axis, |A|^2 = (Bz * rho / 2)^2 near the axis, so the integral over a small sphere is
    # Bz^2 * 2*pi*a^5/15: the formula research/analysis/signal_estimate.py uses.
    a, zc = 2e-3, 0.05
    br, bz = spiral_field(0.0, zc, samples=15, total_turns=15)
    uniform = float(br**2 + bz**2) * 2 * math.pi * a**5 / 15
    assert B.shell_integral(zc, 0.0, a) == pytest.approx(uniform, rel=0.01)


def test_balloon_integral_is_additive_over_shells():
    whole = B.shell_integral(0.05, 0.0, 0.02)
    parts = B.shell_integral(0.05, 0.0, 0.012) + B.shell_integral(0.05, 0.012, 0.02)
    assert parts == pytest.approx(whole, rel=1e-6)


def test_slab_integral_converges():
    coarse = B.slab_integral(0.01, 0.09, 0.14, step=0.5e-3)
    fine = B.slab_integral(0.01, 0.09, 0.14, step=0.25e-3)
    assert coarse == pytest.approx(fine, rel=0.01)


def test_signs_and_fall_off():
    pulses = [B.pulse(B.BenchConfig(distance_m=d))[0] for d in (0.03, 0.05, 0.07)]
    assert all(p < 0 for p in pulses)                      # more saline -> more loss -> Rp falls
    assert abs(pulses[0]) > abs(pulses[1]) > abs(pulses[2])
    assert B.static(B.BenchConfig()) < 0
    assert B.motion_per_mm(B.BenchConfig()) > 0             # moving away: less loss, Rp rises
    salty = replace(B.BenchConfig(), sal_blood_pct=0.9)
    assert abs(B.pulse(salty)[0]) > abs(B.pulse(B.BenchConfig())[0])


def test_bath_over_air_is_the_conductivity_contrast():
    cfg = B.BenchConfig()
    ratio = B.pulse(cfg)[0] / B.pulse(replace(cfg, in_bath=False))[0]
    want = 1.0 - saline_sigma(cfg.sal_bath_pct) / saline_sigma(cfg.sal_blood_pct)
    assert ratio == pytest.approx(want, rel=1e-9)


def test_distance_ratio_does_not_depend_on_frequency_or_q():
    def ratio(**kw):
        c = B.BenchConfig(**kw)
        return B.pulse(replace(c, distance_m=0.07))[0] / B.pulse(replace(c, distance_m=0.03))[0]
    base = ratio()
    assert ratio(freq_hz=4e6) == pytest.approx(base, rel=1e-9)
    assert ratio(q_loaded=60.0) == pytest.approx(base, rel=1e-9)


def test_pulse_scales_with_frequency_times_q():
    c = B.BenchConfig()
    p = B.pulse(c)[0]
    assert B.pulse(replace(c, freq_hz=2 * c.freq_hz))[0] == pytest.approx(2 * p, rel=1e-9)
    assert B.pulse(replace(c, q_loaded=2 * c.q_loaded))[0] == pytest.approx(2 * p, rel=1e-9)


def test_lhr_channel_is_negligible():
    c = B.BenchConfig()
    assert B.pulse(c)[1] == 0.0                              # same permittivity inside the bath
    air = replace(c, in_bath=False)
    rp, lhr = B.pulse(air)
    w = 2 * math.pi * c.freq_hz
    want = (w * B.EPS0 * (c.eps_r_saline - 1) / saline_sigma(c.sal_blood_pct)) / (2 * c.q_loaded)
    assert lhr / rp == pytest.approx(want, rel=1e-9)
    assert abs(lhr / rp) < 1e-3


def test_clamp_downstream_keeps_about_the_leak_share():
    c = B.BenchConfig()
    assert B.clamped(c) / B.pulse(c)[0] == pytest.approx(c.clamp_leak, rel=0.15)
    assert B.clamped(replace(c, clamp_leak=0.0)) / B.pulse(c)[0] < 1e-3   # bypass 40 cm away


def test_shields():
    c = B.BenchConfig()
    film = dict(B.SHIELDS)["resistive film 100 ohm/sq, grounded"]
    foil = dict(B.SHIELDS)["solid Al foil 16 um, grounded (assumed material)"]
    assert B.shield_factor(film, c) > 0.99
    assert B.shield_factor(foil, c) < 1e-3


def test_snr_uses_the_bench_analysis_and_reads_about_1_on_pure_noise():
    c = B.BenchConfig()
    noise_only = B.predicted_snr(c, 0.0, "external-mid", n_seeds=8)[0]
    assert 0.7 < noise_only < 1.8                            # Rayleigh mean is about 1.25
    strong = B.predicted_snr(c, 100e-6, "external-mid", n_seeds=4)[0]
    stronger = B.predicted_snr(c, 200e-6, "external-mid", n_seeds=4)[0]
    assert strong > 10
    assert stronger / strong == pytest.approx(2.0, rel=0.15)


def test_lc_frequency_from_c4():
    assert B.lc_frequency_hz(330e-12) < B.lc_frequency_hz(150e-12)
    assert B.F_C4_330 == pytest.approx(1 / (2 * math.pi * math.sqrt(B._L_H * 330e-12)))


def test_committed_predictions_are_current():
    assert B.main(["--check"]) == 0
