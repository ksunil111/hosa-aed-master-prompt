"""Shared statistics for every VasceraTwin ML study (implements research/ml/PREREG.md section 1).

Plain words (for the team and judges):
    - Patient bootstrap: to get a 95% range (confidence interval) for a score like AUC, we redraw
      the virtual PATIENTS with replacement 2,000 times and recompute the score each time. We redraw
      patients, not windows, because windows from one patient are not independent. Redrawing windows
      would make the range look narrower than it really is.
    - Paired bootstrap difference: the same redraw, applied to two models at once. That gives a range
      for "model A minus model B". If the whole range is above 0, A is better (this is how H6 is decided).
    - Conformal threshold: we take the alarm score of many normal patient-days, sort them, and set the
      alarm line just above the right share of them. If new days behave like the old ones
      (exchangeable), at most alpha of new normal days will see a false alarm. That is a guarantee
      from counting, not from a model.
    - Clopper-Pearson: an exact 95% range for a rate like "3 false-alarm days out of 100".
    - CUSUM: a running total of how far the signal has dropped below normal, minus a small allowance
      k each step. Small random dips cancel out; a real, lasting drop keeps adding up until it
      crosses the alarm line h.
    - Censoring: an event the pad never flags counts as "not detected" (time = infinity). It is never
      dropped. If the middle event was never detected, the median time to alarm is "not reached".

Every function is deterministic for a fixed seed. Tests: tests/test_ml_evalkit.py.
"""
from __future__ import annotations

import math

import numpy as np
from scipy import stats
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import GroupKFold


# ---------------------------------------------------------------- bootstrap
def _patient_index(groups, strata=None):
    """Map stratum -> list of row-index arrays, one array per patient."""
    groups = np.asarray(groups)
    strata = np.zeros(len(groups), dtype=int) if strata is None else np.asarray(strata)
    out: dict = {}
    for g in np.unique(groups):
        rows = np.flatnonzero(groups == g)
        s = np.unique(strata[rows])
        if len(s) != 1:
            raise ValueError(f"patient {g!r} has rows in more than one stratum")
        key = s[0].item() if isinstance(s[0], np.generic) else s[0]  # pandas gives plain str objects
        out.setdefault(key, []).append(rows)
    return out


def _resample_rows(index, rng):
    """One stratified patient-level bootstrap draw -> concatenated row indices."""
    parts = []
    for patients in index.values():
        picks = rng.integers(0, len(patients), size=len(patients))
        parts.extend(patients[i] for i in picks)
    return np.concatenate(parts)


def patient_bootstrap(metric, y, scores, groups, strata=None, B=2000, seed=0, level=0.95):
    """Point estimate and percentile CI of metric(y, scores), resampling patients within strata.

    Returns (point, low, high, n_valid). Draws where the metric is undefined (for example only one
    class drawn) are skipped and counted out of n_valid; the caller should report n_valid < B.

    strata = PATIENT type (perfusion-loss / normal / hard-negative), never the row label: in ML-2 one
    patient has both a positive and a negative region, and a patient may sit in only one stratum.
    """
    y, scores = np.asarray(y), np.asarray(scores)
    index = _patient_index(groups, strata)
    rng = np.random.default_rng(seed)
    point = float(metric(y, scores))
    draws = []
    for _ in range(B):
        rows = _resample_rows(index, rng)
        if len(np.unique(y[rows])) < 2:
            continue
        draws.append(metric(y[rows], scores[rows]))
    return (point, *_percentile_ci(draws, level), len(draws))


def _percentile_ci(draws, level):
    if not draws:
        raise ValueError("every bootstrap draw had a single class; the metric is undefined for this data")
    tail = (1 - level) / 2 * 100
    lo, hi = np.percentile(draws, [tail, 100 - tail])
    return float(lo), float(hi)


def paired_bootstrap_diff(y, scores_a, scores_b, groups, strata=None, B=2000, seed=0, level=0.95,
                          metric=roc_auc_score):
    """CI for metric(A) - metric(B) on the SAME patients in every draw (PREREG H6 and the ablations)."""
    y, a, b = np.asarray(y), np.asarray(scores_a), np.asarray(scores_b)
    index = _patient_index(groups, strata)
    rng = np.random.default_rng(seed)
    point = float(metric(y, a) - metric(y, b))
    draws = []
    for _ in range(B):
        rows = _resample_rows(index, rng)
        if len(np.unique(y[rows])) < 2:
            continue
        draws.append(metric(y[rows], a[rows]) - metric(y[rows], b[rows]))
    return (point, *_percentile_ci(draws, level), len(draws))


def hanley_mcneil_halfwidth(auc, n_pos, n_neg, z=1.959964):
    """Approximate 95% CI half-width of an AUC (Hanley & McNeil 1982). Used only to size cohorts."""
    q1, q2 = auc / (2 - auc), 2 * auc**2 / (1 + auc)
    var = (auc * (1 - auc) + (n_pos - 1) * (q1 - auc**2) + (n_neg - 1) * (q2 - auc**2)) / (n_pos * n_neg)
    return z * math.sqrt(var)


# ---------------------------------------------------------------- alarm budget
def conformal_threshold(calibration_scores, alpha):
    """Split-conformal alarm line: the ceil((n + 1)(1 - alpha))-th smallest calibration score.

    A new exchangeable normal day exceeds it with probability at most alpha. Raises if n is too
    small for that alpha (then no finite threshold carries the guarantee).
    """
    s = np.sort(np.asarray(calibration_scores, dtype=float))
    n = len(s)
    k = math.ceil((n + 1) * (1 - alpha))
    if k > n:
        raise ValueError(f"need at least {math.ceil(1 / alpha) - 1} calibration days for alpha={alpha}, got {n}")
    return float(s[k - 1])


def clopper_pearson(k, n, level=0.95):
    """Exact binomial CI for k successes out of n."""
    a = 1 - level
    lo = 0.0 if k == 0 else float(stats.beta.ppf(a / 2, k, n - k + 1))
    hi = 1.0 if k == n else float(stats.beta.ppf(1 - a / 2, k + 1, n - k))
    return lo, hi


def cusum_drop(x, k, h=None):
    """One-sided CUSUM for a DROP in x: S_t = max(0, S_(t-1) - x_t - k), S_0 = 0. Returns the path.

    x must be centred and scaled so that 0 means "same as the self-baseline" (for example
    hb_norm_change_rp); otherwise the allowance k has no fixed meaning across patients.
    If h is given, S is reset to 0 right after it EXCEEDS h (an alarm), as in standard CUSUM, so one
    alarm cannot carry over into the next stretch of signal.
    """
    x = np.asarray(x, dtype=float)
    path = np.empty(len(x))
    s = 0.0
    for t, v in enumerate(x):
        s = max(0.0, s - v - k)
        path[t] = s
        if h is not None and s > h:
            s = 0.0
    return path


def first_crossing(path, h, start=0):
    """Index of the first sample at or after `start` where path EXCEEDS h (strict), or None.

    Strict because the conformal guarantee is P(new day's max > h) <= alpha. CUSUM sits exactly at 0
    on most quiet samples, so with '>=' a threshold of 0 would alarm on every normal day.
    """
    hits = np.flatnonzero(np.asarray(path)[start:] > h)
    return None if len(hits) == 0 else int(hits[0] + start)


def alarm_indices(x, k, h):
    """Every alarm sample of a feature stream (CUSUM with reset after each alarm)."""
    return np.flatnonzero(cusum_drop(x, k, h) > h)


def time_to_alarm_min(x, k, h, onset_idx, step_s):
    """(minutes from onset to the first alarm at or after onset, number of alarms before onset).

    The CUSUM resets after every alarm, so a false alarm shortly before onset is counted as a false
    alarm and can never be scored as an instant detection. math.inf = not detected (censored).
    """
    alarms = alarm_indices(x, k, h)
    pre = int((alarms < onset_idx).sum())
    after = alarms[alarms >= onset_idx]
    minutes = math.inf if len(after) == 0 else (int(after[0]) - onset_idx) * step_s / 60.0
    return minutes, pre


def median_time(times):
    """Median that keeps undetected events (inf). Returns inf ('not reached') when the middle event
    was never detected. This equals the Kaplan-Meier median only when every event has the SAME
    follow-up window (true for PREREG section 4: onset at 15 min of a 60-min record). If onset times
    vary, use a Kaplan-Meier estimate instead."""
    t = np.sort(np.asarray(times, dtype=float))
    if len(t) == 0:
        raise ValueError("no events")
    return float(np.median(t)) if np.isfinite(np.median(t)) else math.inf


# ---------------------------------------------------------------- leakage checks
def assert_disjoint(**splits):
    """Raise if any patient id appears in two splits, e.g. assert_disjoint(train=a, test=b)."""
    names = list(splits)
    for i, first in enumerate(names):
        for second in names[i + 1:]:
            both = set(splits[first]) & set(splits[second])
            if both:
                raise AssertionError(f"{len(both)} patient(s) in both {first} and {second}, e.g. {sorted(both)[:3]}")


def shuffled_label_auc(make_model, X, y, groups, seed=0, n_splits=5):
    """Leakage check: shuffle the labels across all examples (so they move between patients), run
    patient-grouped CV, and return the out-of-fold AUC.

    Should be about 0.5 (PREREG: within 0.50 +/- 0.05). If it is not, information leaks through
    something other than the label (for example a patient id hidden in a feature).
    """
    X, y, groups = np.asarray(X), np.asarray(y), np.asarray(groups)
    rng = np.random.default_rng(seed)
    y_shuf = y[rng.permutation(len(y))]
    oof = np.empty(len(y), dtype=float)
    for train, test in GroupKFold(n_splits=n_splits).split(X, y_shuf, groups):
        model = make_model().fit(X[train], y_shuf[train])
        oof[test] = model.predict_proba(X[test])[:, 1]
    return float(roc_auc_score(y_shuf, oof))
