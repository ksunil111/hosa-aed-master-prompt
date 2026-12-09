"""Tests for research/ml/models/evalkit.py (the PREREG section 1 statistics)."""
import math
import sys
from pathlib import Path

import numpy as np
import pytest
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "research" / "ml" / "models"))

import evalkit as ek  # noqa: E402


def synthetic(n_patients=200, rows_per_patient=2, effect=1.0, seed=0):
    """SIMULATED toy data: one positive and one negative region per patient, Gaussian scores."""
    rng = np.random.default_rng(seed)
    groups = np.repeat(np.arange(n_patients), rows_per_patient)
    y = np.tile([1, 0] + [0] * (rows_per_patient - 2), n_patients)
    scores = rng.normal(size=len(y)) + effect * y
    return y, scores, groups


def test_patient_bootstrap_is_deterministic_and_brackets_the_point():
    y, s, g = synthetic()
    first = ek.patient_bootstrap(roc_auc_score, y, s, g, B=300, seed=1)
    assert first == ek.patient_bootstrap(roc_auc_score, y, s, g, B=300, seed=1)
    point, lo, hi, n_valid = first
    assert lo <= point <= hi and n_valid == 300
    # effect 1.0 SD -> true AUC = Phi(1/sqrt(2)) = 0.760
    assert lo < 0.760 < hi


def test_bootstrap_resamples_patients_not_rows():
    """Copying every row 10 times adds no information. A row-level bootstrap would shrink the CI
    about sqrt(10)-fold; the patient bootstrap must not."""
    y, s, g = synthetic(n_patients=100)
    _, lo1, hi1, _ = ek.patient_bootstrap(roc_auc_score, y, s, g, B=200, seed=2)
    y10, s10, g10 = np.repeat(y, 10), np.repeat(s, 10), np.repeat(g, 10)
    _, lo10, hi10, _ = ek.patient_bootstrap(roc_auc_score, y10, s10, g10, B=200, seed=2)
    assert (hi10 - lo10) > 0.7 * (hi1 - lo1)


def test_patient_in_two_strata_is_rejected():
    with pytest.raises(ValueError, match="more than one stratum"):
        ek.patient_bootstrap(roc_auc_score, [1, 0], [0.9, 0.1], groups=[7, 7], strata=["a", "b"], B=10)


def test_string_strata_and_ids_from_pandas_work():
    """pandas .to_numpy() gives object arrays of plain Python str; numpy gives np.str_. Both must work
    and give the same answer."""
    y, s, g = synthetic(n_patients=60)
    kinds = np.where(g % 2 == 0, "normal", "perfusion_loss")
    ids = np.array([f"p{i}" for i in g])
    as_numpy = ek.patient_bootstrap(roc_auc_score, y, s, ids, strata=kinds, B=50, seed=3)
    as_object = ek.patient_bootstrap(roc_auc_score, y, s, ids.astype(object), strata=kinds.astype(object),
                                     B=50, seed=3)
    assert as_numpy == as_object


def test_single_class_data_gives_a_clear_error():
    with pytest.raises(ValueError, match="single class"):
        ek.patient_bootstrap(lambda yy, ss: 0.5, [1, 1], [0.9, 0.1], groups=[1, 2], B=10)


def test_paired_diff_detects_a_better_model_and_not_an_identical_one():
    y, s, g = synthetic(n_patients=300, effect=1.5, seed=3)
    noisy = s + np.random.default_rng(4).normal(scale=2.0, size=len(s))
    point, lo, hi, _ = ek.paired_bootstrap_diff(y, s, noisy, g, B=200, seed=5)
    assert point > 0 and lo > 0                       # H6-style "supported"
    point, lo, hi, _ = ek.paired_bootstrap_diff(y, s, s, g, B=50, seed=5)
    assert point == 0 and lo == 0 and hi == 0


def test_hanley_mcneil_matches_prereg_sizing():
    # PREREG 2.2: AUC 0.85 with 250 per class -> about +/- 0.034; 100 per class -> about +/- 0.054
    assert ek.hanley_mcneil_halfwidth(0.85, 250, 250) == pytest.approx(0.034, abs=0.001)
    assert ek.hanley_mcneil_halfwidth(0.85, 100, 100) == pytest.approx(0.054, abs=0.001)


def test_conformal_threshold_order_statistic_and_minimum_n():
    cal = np.arange(1, 101)                          # 1..100
    assert ek.conformal_threshold(cal, 0.10) == 91   # ceil(101 * 0.9) = 91st smallest
    with pytest.raises(ValueError, match="at least 9"):
        ek.conformal_threshold(np.arange(8), 0.10)


def test_conformal_guarantee_holds_in_repeated_trials():
    """SIMULATED check of the PREREG ML-6 promise: P(new normal day > threshold) <= alpha."""
    rng = np.random.default_rng(6)
    alpha, trials = 0.10, 4000
    cal, new = rng.exponential(size=(trials, 100)), rng.exponential(size=trials)
    h = np.array([ek.conformal_threshold(row, alpha) for row in cal])
    rate = float((new > h).mean())
    assert rate <= alpha + 0.015                     # finite-sample guarantee (+ Monte Carlo slack)
    assert rate >= alpha - 0.04                      # and not wildly conservative


@pytest.mark.parametrize("k, n, lo, hi", [(0, 10, 0.0, 0.3085), (5, 10, 0.1871, 0.8129), (10, 10, 0.6915, 1.0)])
def test_clopper_pearson_known_values(k, n, lo, hi):
    got = ek.clopper_pearson(k, n)
    assert got == pytest.approx((lo, hi), abs=1e-3)


def test_cusum_ignores_noise_and_accumulates_a_drop():
    flat = ek.cusum_drop(np.zeros(50), k=0.5)
    assert (flat == 0).all()
    x = np.r_[np.zeros(20), -np.ones(20)]            # a drop of 1 starting at index 20
    path = ek.cusum_drop(x, k=0.5)
    assert path[19] == 0 and path[20] == 0.5 and path[23] == 2.0
    assert ek.first_crossing(path, h=2.0) == 24      # strict: first sample ABOVE 2.0 (2.5)
    assert ek.first_crossing(path, h=1.9) == 23


def test_all_quiet_day_never_alarms_at_a_zero_threshold():
    """Review of #201: with '>=' a zero threshold alarmed on every quiet sample."""
    h = ek.conformal_threshold(np.zeros(50), 0.5)
    assert h == 0.0
    assert ek.first_crossing(ek.cusum_drop(np.zeros(10), k=0.5), h) is None


def test_conformal_guarantee_holds_with_a_point_mass_at_zero():
    """Review of #201: most normal days have a daily max CUSUM of exactly 0 (ties)."""
    rng = np.random.default_rng(11)
    alpha = 0.10

    def day_max(n_days):
        return np.array([ek.cusum_drop(rng.normal(scale=0.3, size=500), k=1.0).max() for _ in range(n_days)])

    cal = day_max(200)
    assert (cal == 0).mean() >= 0.5                   # ties really are the common case
    h = ek.conformal_threshold(cal, alpha)
    new = day_max(1000)
    assert (new > h).mean() <= alpha + 0.03


def test_pre_onset_false_alarm_is_not_an_instant_detection():
    """Review of #201: a dip just before onset used to score as a 0.0-min detection."""
    x = np.zeros(100)
    x[10:14] = -3.0
    minutes, pre = ek.time_to_alarm_min(x, k=0.5, h=5.0, onset_idx=13, step_s=10)
    assert pre == 1                                   # counted as a false alarm before onset
    assert minutes == math.inf                        # nothing happens after onset -> censored


def test_time_to_alarm_and_censored_median():
    x = np.r_[np.zeros(30), -np.ones(30)]
    minutes, pre = ek.time_to_alarm_min(x, k=0.5, h=1.9, onset_idx=30, step_s=10)
    assert pre == 0 and minutes == pytest.approx(0.5)  # S = 0.5, 1.0, 1.5, 2.0 -> alarm at step 3 (30 s)
    assert ek.time_to_alarm_min(x, k=0.5, h=1e9, onset_idx=30, step_s=10)[0] == math.inf
    assert ek.median_time([1, 2, math.inf]) == 2
    assert ek.median_time([1, math.inf, math.inf]) == math.inf  # "not reached"


def test_assert_disjoint():
    ek.assert_disjoint(train=[1, 2], test=[3], stress=[4, 5])
    with pytest.raises(AssertionError, match="train and stress"):
        ek.assert_disjoint(train=[1, 2], test=[3], stress=[2])


def test_shuffled_label_auc_is_near_chance_but_real_labels_are_not():
    rng = np.random.default_rng(7)
    groups = np.repeat(np.arange(150), 2)
    y = np.tile([1, 0], 150)
    X = np.c_[y + rng.normal(size=len(y)), rng.normal(size=len(y))]
    shuffled = ek.shuffled_label_auc(lambda: LogisticRegression(), X, y, groups, seed=8)
    assert abs(shuffled - 0.5) < 0.08
    assert roc_auc_score(y, X[:, 0]) > 0.7
