"""Checks for the virtual cohort builder (cohort.py, M-15). Everything is SIMULATED.

Covers the PREREG section 2 rules (event-free 2-min baseline, onset window, stress-cohort sizes,
patient-level splits), MISSION.md 8.8 item 5 (s = 0 equals normal) and item 7 (same seed, same
record), the 4 mm voxel choice, and the posture-shift splice.
"""
import sys
from collections import Counter
from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest

TWIN_DIR = Path(__file__).resolve().parent.parent / "research" / "ml" / "twin"
sys.path.insert(0, str(TWIN_DIR))
import cohort as C  # noqa: E402
import physiology as P  # noqa: E402
import signals as S  # noqa: E402
from phantom import LUNG_REGIONS, build_phantom  # noqa: E402

MAIN_FULL = C.config("main", fast=False)
STRESS_FULL = C.config("stress", fast=False)


@pytest.fixture(scope="module")
def cache():
    return C.AnatomyCache()


@pytest.fixture(scope="module")
def main_specs():
    specs = [C.sample_patient(MAIN_FULL, i) for i in range(MAIN_FULL.n)]
    C.assign_splits(specs, MAIN_FULL)
    return specs


def _spec(cfg, kind, hard=None, start=0):
    return next(s for s in (C.sample_patient(cfg, i) for i in range(start, start + 500))
                if s["type"] == kind and (hard is None or s["hard_negative"] == hard))


def test_4mm_voxels_match_the_2mm_default_weights():
    """Lung and muscle within 1%; the thin aorta cylinder within 2% (1.6% at 4 mm)."""
    coarse = S.coil_weights(build_phantom(C.AnatomyCache.geometry(40.0, 20.0, 0.004)))
    fine = S.coil_weights(build_phantom(C.AnatomyCache.geometry(40.0, 20.0, 0.002)))
    for coil, comp, tol in (("left", "lung_left_lower", 0.01), ("left", "muscle", 0.01),
                            ("middle", "aorta_blood", 0.02)):
        a, b = coarse[coil].weights[1][comp], fine[coil].weights[1][comp]
        assert abs(a / b - 1) < tol, (coil, comp, a / b)


@pytest.mark.parametrize("depth_mm", [20.0, 35.0, 40.0, 80.0])
def test_geometry_hits_the_requested_tissue_depth(depth_mm):
    g = C.AnatomyCache.geometry(depth_mm, 25.0, 0.004)
    assert g.depth_to_lung_m == pytest.approx(depth_mm * 1e-3)
    assert g.lift_off_m == pytest.approx(0.025)


def test_onset_window_matches_prereg():
    assert C.onset_window(600.0) == (180.0, 450.0)       # 3:00-7:30 (PREREG 2.1)
    lo, hi = C.onset_window(300.0)
    assert lo >= C.BASELINE_S and hi + C.MIN_AFTER_ONSET_S + C.DECISION_S <= 300.0
    with pytest.raises(ValueError):
        C.onset_window(200.0)


def test_a_patient_does_not_depend_on_cohort_size():
    small = replace(MAIN_FULL, n=5)
    a, b = C.sample_patient(small, 3), C.sample_patient(MAIN_FULL, 3)
    assert {k: v for k, v in a.items() if k != "_bg"} == {k: v for k, v in b.items() if k != "_bg"}


def test_main_cohort_follows_prereg_2_1(main_specs):
    n = len(main_specs)
    kinds = Counter(s["type"] for s in main_specs)
    for kind, share in zip(C.TYPES, MAIN_FULL.type_shares):
        assert abs(kinds[kind] / n - share) < 0.04
    lo, hi = C.onset_window(MAIN_FULL.duration_s)
    for s in main_specs:
        for e in s["_bg"]:
            assert e.time_s >= C.BASELINE_S          # event-free self-baseline
        if s["type"] != "normal":
            assert lo <= s["onset_s"] <= hi
        assert 20.0 <= s["depth_mm"] <= 80.0 and 10.0 <= s["lift_off_mm"] <= 40.0
    pe = [s for s in main_specs if s["type"] == "perfusion_loss"]
    sev = Counter(s["severity"] for s in pe)
    assert set(sev) == set(P.SEVERITIES) and min(sev.values()) > 0.2 * len(pe)
    assert set(s["region"] for s in pe) == set(LUNG_REGIONS)
    hn = Counter(s["hard_negative"] for s in main_specs if s["type"] == "hard_negative")
    assert set(hn) == set(C.HARD_NEGATIVES) and min(hn.values()) > 40


def test_splits_are_by_patient_and_stratified(main_specs):
    ids = {}
    for s in main_specs:
        ids.setdefault(s["split"], set()).add(s["patient_id"])
    assert set(ids) == {"train", "calibration", "test"}
    assert sum(len(v) for v in ids.values()) == len({s["patient_id"] for s in main_specs})
    for kind in C.TYPES:
        group = [s for s in main_specs if s["type"] == kind]
        share = sum(s["split"] == "train" for s in group) / len(group)
        assert abs(share - 0.6) < 0.01


def test_stress_cohort_meets_prereg_2_2_sizes():
    specs = [C.sample_patient(STRESS_FULL, i) for i in range(STRESS_FULL.n)]
    pos = [s for s in specs if s["type"] == "perfusion_loss"]
    neg = [s for s in specs if s["type"] != "perfusion_loss"]
    assert len(pos) >= 250 and all(s["severity"] == 0.75 for s in pos)
    assert len(neg) >= 250 and sum(s["type"] == "hard_negative" for s in neg) >= 100
    assert all(s["depth_mm"] >= 50.0 and s["bcg_m"] == pytest.approx(1e-4) for s in specs)
    assert all(s["noise_mult"] == 2.0 for s in specs)


def test_zero_severity_equals_normal_and_same_seed_repeats(cache):
    cfg = replace(MAIN_FULL, duration_s=300.0)
    s = _spec(cfg, "perfusion_loss")
    zero = dict(s, severity=0.0)
    normal = dict(s, type="normal", region=None, severity=0.0)
    a, b = C.simulate_patient(zero, cache), C.simulate_patient(normal, cache)
    again = C.simulate_patient(zero, cache)
    for c in S.COILS:
        np.testing.assert_array_equal(a.rp_frac[c], b.rp_frac[c])
        np.testing.assert_array_equal(a.rp_frac[c], again.rp_frac[c])


def test_lost_pulse_lands_on_its_own_side_in_a_shallow_back(cache):
    """Shallow back (2 cm tissue, 1 cm lift-off): the coil under the lung sees its loss most."""
    cfg = replace(MAIN_FULL, duration_s=300.0)
    s = dict(_spec(cfg, "perfusion_loss"), severity=1.0, ramp_s=0.0, redistribution=0.0,
             depth_mm=20.0, lift_off_mm=10.0, posture_dx_mm=0.0)
    normal = dict(s, type="normal", region=None, severity=0.0)
    a, b = C.simulate_patient(s, cache), C.simulate_patient(normal, cache)
    post = a.t > s["onset_s"] + 5
    pre = a.t < s["onset_s"]
    other = "right" if s["side"] == "left" else "left"
    own = np.abs(a.clean_rp_frac[s["side"]] - b.clean_rp_frac[s["side"]])[post].max()
    far = np.abs(a.clean_rp_frac[other] - b.clean_rp_frac[other])[post].max()
    assert own > 2 * far > 0
    assert np.all(a.clean_rp_frac[s["side"]][pre] == b.clean_rp_frac[s["side"]][pre])


def test_deep_back_loses_left_right_separation(cache):
    """Known physics, pinned so nobody is surprised: a loop's induced E-field (-j*w*A) is zero on
    its axis and peaks off-axis, so when the lungs sit deep (8 cm tissue + 4 cm lift-off) the
    opposite-side coil sees a lung region about as well as the coil under it (ML-2 lr_asym and
    ML-4 layout must live with this). At 2 cm + 1 cm the own-side coil sees it over 5x more."""
    def ratio(depth, lift):
        w = cache.weights(depth, lift, 0.0)
        return w["right"].weights[1]["lung_left_upper"] / w["left"].weights[1]["lung_left_upper"]
    assert ratio(20.0, 10.0) < 0.2
    assert ratio(80.0, 40.0) > 0.8


def test_posture_shift_is_a_smooth_step_of_the_rest_level(cache):
    cfg = replace(MAIN_FULL, duration_s=300.0)
    s = _spec(cfg, "hard_negative", "posture_shift")
    still = dict(s, type="normal", hard_negative=None)
    a, b = C.simulate_patient(s, cache), C.simulate_patient(still, cache)
    pre = a.t < s["onset_s"]
    after = a.t > s["onset_s"] + s["hn_extra"]
    w1 = C._tuned(cache.weights(s["depth_mm"], s["lift_off_mm"], s["posture_dx_mm"]), s)
    w2 = C._tuned(cache.weights(s["depth_mm"], s["lift_off_mm"], s["posture_dx_mm"] + s["hn_size"]), s)
    params = replace(P.PhysiologyParams(), **{k[5:]: v for k, v in s.items() if k.startswith("phys_")})
    for c in ("left", "right"):
        np.testing.assert_array_equal(a.clean_rp_frac[c][pre], b.clean_rp_frac[c][pre])
        step, _ = S.rest_readout_shift(w1[c], w2[c], params)
        moved = (a.clean_rp_frac[c] - b.clean_rp_frac[c])[after]
        assert abs(np.median(moved) - step) < 0.2 * abs(step)
        assert np.all(np.isfinite(a.clean_rp_frac[c]))


def test_write_cohort_round_trip(tmp_path, cache):
    cfg = replace(MAIN_FULL, n=4, duration_s=300.0)
    manifest = C.write_cohort(cfg, tmp_path, cache)
    rows = manifest.read_text().splitlines()
    assert len(rows) == 5 and "coverage_left" in rows[0] and "split" in rows[0]
    rec = C.load_record(tmp_path / "main-00000-SIMULATED.npz")
    assert rec["fs_hz"] == 100.0 and set(rec) >= {f"rp_{c}" for c in S.COILS}
    assert len(rec["rp_left"]) == 30000


def test_stress60_subset_follows_prereg_4():
    cfg = C.config("stress60", fast=False)
    specs = C.cohort_specs(cfg)
    assert cfg.duration_s == 3600.0 and all(s["type"] == "perfusion_loss" for s in specs)
    assert all(s["onset_s"] == 900.0 for s in specs)                  # onset at 15 min
    assert Counter(s["severity"] for s in specs) == {v: 100 for v in P.SEVERITIES}
    assert all(s["depth_mm"] >= 50.0 and s["noise_mult"] == 2.0 for s in specs)


def test_monitoring_cohort_is_event_free_and_split_in_half():
    cfg = C.config("monitoring", fast=False)
    specs = C.cohort_specs(cfg)
    assert cfg.n * cfg.duration_s / 86400.0 >= 200                     # patient-days (PREREG 2.3)
    assert {s["type"] for s in specs} <= {"normal", "hard_negative"}
    assert Counter(s["split"] for s in specs) == {"calibration": 100, "test": 100}


def test_monitoring_day_is_continuous_across_chunks(cache):
    cfg = replace(C.config("monitoring", fast=True), duration_s=3600.0, hard_negatives_per_hour=1.0)
    spec = next(s for s in C.cohort_specs(cfg) if s["type"] == "hard_negative")
    code = 1.0 / C.A.RP0_CODE
    prev, total = None, 0.0
    for start, rec in C.monitoring_day(spec, cfg, cache, chunk_s=720.0):
        assert rec.t[0] == pytest.approx(start)
        noise = rec.rp_frac["left"] - rec.clean_rp_frac["left"]
        ok = np.flatnonzero(np.isfinite(noise))
        if prev is None:       # the first 2 minutes of the day are event-free
            assert np.all(np.isfinite(rec.rp_frac["left"][: int(C.BASELINE_S * S.FS_HZ)]))
        else:                  # sensor noise and drift carry over; at most one code of rounding
            assert abs(noise[ok[0]] - prev) <= 1.01 * code
        prev = noise[ok[-1]]
        total += len(rec.t) / S.FS_HZ
    assert total == pytest.approx(3600.0)
