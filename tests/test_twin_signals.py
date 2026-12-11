"""Checks for the twin's per-coil signal assembly (signals.py, M-14 part 3). Everything is SIMULATED.

MISSION.md 8.8 items covered here: 5 (null check: s = 0 equals normal), 6 (sign: more conductive
material lowers Rp), 7 (same seed, identical output). The tests use 4 mm voxels for speed; the
phantom's own convergence test (test_twin_phantom.py) covers the grid size.
"""
import hashlib
import math
import sys
from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest

TWIN_DIR = Path(__file__).resolve().parent.parent / "research" / "ml" / "twin"
sys.path.insert(0, str(TWIN_DIR))
import artifacts  # noqa: E402
import physiology as P  # noqa: E402
import signals as S  # noqa: E402
from phantom import COMPARTMENT_TISSUE, LUNG_REGIONS, BackGeometry, build_phantom  # noqa: E402
from tissue import admittivity_contrast, lung_admittivity_contrast  # noqa: E402

GEOM = BackGeometry(voxel_m=0.004, supersample=2)
QUIET = S.CouplingParams(bcg_m=0.0, breath_motion_m=0.0, chest_wall_blood_frac=0.0, aorta_area_pulse=0.0)


@pytest.fixture(scope="module")
def phantom():
    return build_phantom(GEOM)


@pytest.fixture(scope="module")
def weights(phantom):
    return S.coil_weights(phantom)


def digest(rec):
    h = hashlib.sha256()
    for name in S.COILS:
        h.update(np.nan_to_num(rec.rp_frac[name], nan=9.0).tobytes())
        h.update(np.nan_to_num(rec.lhr_frac[name], nan=9.0).tobytes())
    return h.hexdigest()


def test_spiral_inductance_matches_loop_formula_and_wheeler():
    pad = S.PadConfig()
    one = replace(pad, turns=1)
    a = (pad.inner_radius_m + pad.outer_radius_m) / 2
    assert S.spiral_inductance_h(one) == pytest.approx(S.loop_self_inductance_h(a, pad.wire_radius_m))
    # Mutual inductance: symmetric, and below the geometric mean of the two self inductances.
    m = S.coplanar_mutual_inductance_h(0.03, 0.04)
    assert m == pytest.approx(S.coplanar_mutual_inductance_h(0.04, 0.03))
    assert 0 < m < math.sqrt(S.loop_self_inductance_h(0.03, 2.5e-4) * S.loop_self_inductance_h(0.04, 2.5e-4))
    # Independent cross-check: Wheeler's flat-spiral approximation, L[uH] = N^2 r^2 / (8 r + 11 w),
    # with r the mean radius and w the winding width in inches. Within 10%.
    r_in = a / 0.0254
    w_in = (pad.outer_radius_m - pad.inner_radius_m) / 0.0254
    wheeler_h = pad.turns ** 2 * r_in ** 2 / (8 * r_in + 11 * w_in) * 1e-6
    assert S.spiral_inductance_h(pad) == pytest.approx(wheeler_h, rel=0.10)


def test_tissue_loading_is_weak_and_the_drift_coil_sees_no_tissue(phantom, weights):
    f = weights["left"].frequency_hz
    tissue_of = dict(COMPARTMENT_TISSUE, skin=GEOM.skin_tissue)
    for name in ("left", "right", "middle"):
        cw = weights[name]
        z = sum(v * (complex(lung_admittivity_contrast(cw.frequency_hz)) if c in LUNG_REGIONS
                     else complex(admittivity_contrast(tissue_of[c], cw.frequency_hz)))
                for c, v in cw.weights[1].items())
        share = cw.omega ** 2 * z.real / cw.series_r_ohm
        assert 0.001 < share < 0.2  # tissue is a small part of the loaded tank loss at Q = 30
    assert all(v == 0.0 for w in weights["drift"].weights for v in w.values())
    assert f > 0
    # Each lung coil weights its own lung more than the other side.
    lw = weights["left"].weights[1]
    assert lw["lung_left_upper"] + lw["lung_left_lower"] > 2 * (lw["lung_right_upper"] + lw["lung_right_lower"])


def test_mirror_symmetry_left_right(phantom):
    """MISSION 8.8 item 4 (symmetry). The layers and the midline spine are mirror-symmetric, so the
    left and right coils weight them equally. The heart and aorta sit left of the midline and
    displace some lower-lung volume, so the lungs are only roughly symmetric (real anatomy too)."""
    pad = S.PadConfig(frequencies_hz=(4.0e6,) * 4)
    w = S.coil_weights(phantom, pad)
    left, right = w["left"].weights[1], w["right"].weights[1]
    for c in ("air", "skin", "fat", "spinal_canal"):
        assert left[c] == pytest.approx(right[c], rel=1e-9)
    for c in ("muscle", "bone"):
        assert left[c] == pytest.approx(right[c], rel=0.005)
    assert left["lung_left_upper"] == pytest.approx(right["lung_right_upper"], rel=0.02)
    assert left["aorta_blood"] > right["aorta_blood"]  # the aorta is left of the spine


def test_signs_more_blood_lowers_rp_and_lhr_more_air_raises_rp(weights):
    """MISSION 8.8 item 6 and the LHR direction note in ASSUMPTIONS.md."""
    pulse_only = P.simulate(P.PhysiologyParams(tidal_ratio=0.0), 30, 2)
    rp, lhr = S.body_signal(weights["left"], pulse_only, QUIET, np.zeros_like(pulse_only.t))
    peak = np.argmax(pulse_only.blood["lung_left_lower"])
    assert rp[peak] < 0 and lhr[peak] < 0
    assert np.all(rp <= 1e-15)
    # The L/LHR pulse is Im(Y)/Re(Y) / (2 Q) of the Rp pulse: a few thousandths at Q = 30.
    assert 0.001 < lhr[peak] / rp[peak] < 0.01
    breath_only = P.simulate(P.PhysiologyParams(pulse_blood_frac=0.0), 30, 2)
    rp, _ = S.body_signal(weights["left"], breath_only, QUIET, np.zeros_like(breath_only.t))
    assert rp[np.argmax(breath_only.breath_volume)] > 0 and np.all(rp >= -1e-15)
    # Moving the body away from the pad lowers the loss, so Rp rises.
    rp, _ = S.body_signal(weights["left"], breath_only, QUIET, np.full_like(breath_only.t, 0.002))
    assert np.all(rp[breath_only.breath_volume == 0] > 0)


def test_quadratic_lift_off_matches_a_rebuilt_phantom():
    """A 4 mm lift-off change from the 3-point quadratic vs a phantom rebuilt 4 mm higher."""
    g = BackGeometry(voxel_m=0.004, supersample=4)
    base, moved = build_phantom(g), build_phantom(replace(g, lift_off_m=g.lift_off_m + 0.004))
    w0, w1 = S.coil_weights(base)["left"], S.coil_weights(moved)["left"]
    tissue_of = dict(COMPARTMENT_TISSUE, skin=g.skin_tissue)

    def z(w):
        return sum(v * (complex(lung_admittivity_contrast(w0.frequency_hz)) if c in LUNG_REGIONS
                        else complex(admittivity_contrast(tissue_of[c], w0.frequency_hz)))
                   for c, v in w.items()).real

    exact = z(w1.weights[1]) - z(w0.weights[1])
    quad = float(S._quadratic(tuple(z(w) for w in w0.weights), 0.001, np.array(0.004))) - z(w0.weights[1])
    assert exact < 0
    assert quad == pytest.approx(exact, rel=0.10)


def test_default_2mm_grid_does_not_put_a_voxel_on_the_wire():
    """Regression: on the default 2 mm grid the -1 mm motion probe moved a voxel centre to z = 0,
    exactly on a loop radius, and |A| is singular there. Pure-air slices are now skipped."""
    ph = build_phantom(BackGeometry(supersample=1))
    w = S.coil_weights(ph)
    for name in ("left", "right", "middle"):
        assert all(np.isfinite(v) for d in w[name].weights for v in d.values())
        assert w[name].weights[1]["lung_left_lower"] > 0
    with pytest.raises(ValueError, match="motion probe"):
        S.coil_weights(ph, S.PadConfig(motion_probe_m=0.03))


def test_null_check_s0_is_identical_and_reproducible(phantom, weights):
    """MISSION 8.8 items 5 and 7, through the full pipeline including noise and sensor events."""
    events = [artifacts.DriftStep(30.0, 150.0), artifacts.ResetGap(50.0, 3.0, -100.0),
              artifacts.MotionBurst(10.0, 5.0, 2000.0)]
    kw = dict(duration_s=60, seed=7, sensor_events=events, scenario="onboard-measured")
    normal = S.simulate_pad(phantom, weights, **kw)
    null = S.simulate_pad(phantom, weights, phys_events=[P.PerfusionLoss("lung_left_lower", 0.0, 20.0)], **kw)
    assert digest(normal) == digest(null)
    assert digest(normal) == digest(S.simulate_pad(phantom, weights, **kw))
    assert digest(normal) != digest(S.simulate_pad(phantom, weights, **dict(kw, seed=8)))
    # The reset gap is missing on every coil at the same samples (one ESP32).
    gaps = [np.isnan(normal.rp_frac[c]) for c in S.COILS]
    assert gaps[0].sum() == 300 and all(np.array_equal(gaps[0], g) for g in gaps)


def test_perfusion_loss_hits_its_own_coil_after_onset_only(phantom, weights):
    kw = dict(duration_s=60, seed=3)
    normal = S.simulate_pad(phantom, weights, **kw)
    lost = S.simulate_pad(phantom, weights, phys_events=[P.PerfusionLoss("lung_left_lower", 1.0, 30.0)], **kw)
    before = normal.t < 30.0
    diff = {c: lost.clean_rp_frac[c] - normal.clean_rp_frac[c] for c in S.COILS}
    for c in S.COILS:
        assert np.all(diff[c][before] == 0.0)
    # Losing the pulse removes conductive blood, so Rp can only rise, and most on the left coil.
    assert np.all(diff["left"] >= 0)
    assert np.ptp(diff["left"]) > 2 * np.ptp(diff["right"])
    assert np.ptp(diff["drift"]) == 0.0


def test_beat_band_confounds_are_present_and_can_be_switched_off(phantom, weights):
    """BCG, chest-wall blood and the aortic pulse all add beat-locked signal (the reason PREREG
    feature 2 compares phasors and normalizes by the middle coil)."""
    phys = P.simulate(P.PhysiologyParams(tidal_ratio=0.0, pulse_blood_frac=0.0), 30, 5)
    zero = np.zeros_like(phys.t)
    for cp in (replace(QUIET, bcg_m=0.075e-3), replace(QUIET, chest_wall_blood_frac=0.002),
               replace(QUIET, aorta_area_pulse=0.1)):
        rp, _ = S.body_signal(weights["middle"], phys, cp, S.body_offset(phys, cp))
        assert np.ptp(rp) > 0
    rp, lhr = S.body_signal(weights["middle"], phys, QUIET, zero)
    assert np.ptp(rp) == 0.0 and np.ptp(lhr) == 0.0


def test_capacitive_term_lowers_lhr_when_the_body_comes_closer(weights):
    phys = P.simulate(P.PhysiologyParams(), 10, 1)
    cp = replace(QUIET, cap_ppm=500.0)
    _, lhr_close = S.body_signal(weights["left"], phys, cp, np.full_like(phys.t, -0.002))
    _, lhr_far = S.body_signal(weights["left"], phys, cp, np.full_like(phys.t, 0.002))
    assert np.all(lhr_close < lhr_far)
