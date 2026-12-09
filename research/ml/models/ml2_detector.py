"""ML-2 lost-pulse detector: the models, patient-grouped training and the leakage guards (PREREG section 3).

Plain words (for the team and judges):
    - One example = one lung region of one virtual patient (left or right coil). Its label is 1 if
      that region lost its heartbeat pulse, else 0. Its inputs are the 6 physical numbers from
      features.py (for example "how much did this region's heartbeat wiggle shrink, compared with
      the reference coil and with the patient's own first minutes").
    - Threshold rule: the team's hypothesis with nothing learned. The bigger the drop in the
      heartbeat wiggle, the more suspicious the region. It is the baseline every model must beat.
    - Logistic regression (the primary model): a weighted sum of the 6 numbers, squashed to a
      0-1 score. Each weight belongs to one physical quantity, so a judge can read it.
    - Challengers: gradient-boosted trees and a small neural network. They are reported, but never
      promoted to primary after we see the results (PREREG section 1).
    - Patient-grouped cross-validation: we split by PATIENT, never by region or window. The model
      is always scored on patients it has never seen. A patient's two lungs stay together.
    - Leakage guards: (b) train and test patients never overlap (checked in code every time);
      (c) only pad-signal features may enter a model; a column such as the label, the severity, the
      onset time or a simulator setting is refused by name before anything is fitted.

Every number this produces is SIMULATED (VasceraTwin virtual patients). Tests: tests/test_ml2_detector.py.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score, roc_curve
from sklearn.model_selection import GroupKFold
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

sys.path.insert(0, str(Path(__file__).resolve().parent))
import evalkit  # noqa: E402
from features import PRIMARY_FEATURES  # noqa: E402

PRIMARY_SEVERITY = 0.75
PATIENT_TYPES = ("perfusion_loss", "normal", "hard_negative")
# Pad-derived numbers that region_features() returns besides the 6 primary features. Only these
# (and the primary set) may enter a model: the extended set and the ablations are built from them.
PAD_EXTRA = ("hr_now_hz", "ref_hb_change", "hb_raw_change_rp", "hb_amp_now_rp", "br_amp_now_rp")
ALLOWED_FEATURES = frozenset(PRIMARY_FEATURES) | frozenset(PAD_EXTRA)
# Columns every example table must carry. They describe the example; they are never model inputs.
META = ("patient_id", "patient_type", "region", "label", "severity")


class LeakageError(ValueError):
    """A model input that is not a pad-signal feature (PREREG section 1, leakage rule c)."""


def check_features(features) -> tuple[str, ...]:
    """Return the feature names if every one is a pad-signal feature; raise LeakageError otherwise."""
    features = tuple(features)
    bad = [f for f in features if f not in ALLOWED_FEATURES]
    if bad:
        raise LeakageError(f"not a pad-signal feature (leakage rule c): {bad}")
    if not features:
        raise ValueError("no features given")
    return features


def check_table(df: pd.DataFrame) -> pd.DataFrame:
    """Validate an example table: meta columns present, binary labels, one type per patient."""
    missing = [c for c in META if c not in df.columns]
    if missing:
        raise ValueError(f"example table is missing {missing}")
    if not set(df["label"].unique()) <= {0, 1}:
        raise ValueError("label must be 0 or 1")
    unknown = set(df["patient_type"]) - set(PATIENT_TYPES)
    if unknown:
        raise ValueError(f"unknown patient_type {sorted(unknown)}")
    if (df.groupby("patient_id")["patient_type"].nunique() > 1).any():
        raise ValueError("a patient has more than one patient_type")
    if (df.loc[df["label"] == 1, "patient_type"] != "perfusion_loss").any():
        raise ValueError("a positive region belongs to a patient that is not a perfusion-loss patient")
    return df


# ---------------------------------------------------------------- models (PREREG 1 and 3.3)
def make_model(name: str):
    """A fresh, unfitted model. Settings are fixed by the PREREG; nothing here is tuned."""
    if name == "logreg":
        return make_pipeline(StandardScaler(), LogisticRegression(C=1.0, max_iter=1000))
    if name == "hgb":
        return HistGradientBoostingClassifier(random_state=0)
    if name == "mlp":
        return make_pipeline(StandardScaler(), MLPClassifier(hidden_layer_sizes=(32,), early_stopping=True,
                                                             max_iter=2000, random_state=0))
    raise ValueError(f"unknown model {name!r} (logreg, hgb, mlp)")


def threshold_rule_scores(df: pd.DataFrame) -> np.ndarray:
    """Model (a), the hypothesis as written: score = minus hb_norm_change_rp. Nothing is fitted."""
    return -df["hb_norm_change_rp"].to_numpy(float)


def oof_scores(df: pd.DataFrame, features, model: str = "logreg", n_splits: int = 5) -> np.ndarray:
    """Out-of-fold scores from GroupKFold by patient: every row is scored by a model that never saw
    its patient. Scaling sits inside the pipeline, so it is fit inside each training fold only."""
    features = check_features(features)
    check_table(df)
    X, y = df[list(features)].to_numpy(float), df["label"].to_numpy(int)
    groups = df["patient_id"].to_numpy()
    out = np.full(len(df), np.nan)
    for train, test in GroupKFold(n_splits=n_splits).split(X, y, groups):
        evalkit.assert_disjoint(train=groups[train], test=groups[test])
        out[test] = make_model(model).fit(X[train], y[train]).predict_proba(X[test])[:, 1]
    return out


def fit_score(train: pd.DataFrame, test: pd.DataFrame, features, model: str = "logreg"):
    """Fit on all of `train`, score `test` once (the stress-cohort step). Returns (fitted model, scores)."""
    features = check_features(features)
    check_table(train)
    check_table(test)
    evalkit.assert_disjoint(train=train["patient_id"], test=test["patient_id"])
    fitted = make_model(model).fit(train[list(features)].to_numpy(float), train["label"].to_numpy(int))
    return fitted, fitted.predict_proba(test[list(features)].to_numpy(float))[:, 1]


def shuffled_label_check(df: pd.DataFrame, features, model: str = "logreg", seed: int = 0) -> float:
    """Leakage check (a): out-of-fold AUC after shuffling labels. Must be within 0.50 +/- 0.05."""
    features = check_features(features)
    return evalkit.shuffled_label_auc(lambda: make_model(model), df[list(features)].to_numpy(float),
                                      df["label"].to_numpy(int), df["patient_id"].to_numpy(), seed=seed)


# ---------------------------------------------------------------- evaluation (PREREG 3.4)
def severity_subset(df: pd.DataFrame, severity: float | None = PRIMARY_SEVERITY) -> np.ndarray:
    """Row mask: positives of one severity (None = all severities) plus every negative region."""
    pos = df["label"].to_numpy() == 1
    if severity is None:
        return np.ones(len(df), dtype=bool)
    return ~pos | np.isclose(df["severity"].to_numpy(float), severity)


def sensitivity_at_specificity(y, scores, specificity: float = 0.95) -> float:
    """Highest sensitivity among thresholds whose specificity is at least `specificity`."""
    fpr, tpr, _ = roc_curve(y, scores)
    ok = fpr <= 1.0 - specificity + 1e-12
    return float(tpr[ok].max())


def evaluate(df: pd.DataFrame, scores, severity: float | None = PRIMARY_SEVERITY, B: int = 2000,
             seed: int = 0, probabilities: bool = True) -> dict:
    """AUC with a patient-bootstrap 95% CI (strata = patient type), plus the secondary metrics."""
    check_table(df)
    scores = np.asarray(scores, float)
    if np.isnan(scores).any():
        raise ValueError("scores contain NaN (a row was never scored)")
    keep = severity_subset(df, severity)
    sub, s = df[keep], scores[keep]
    y = sub["label"].to_numpy(int)
    auc, lo, hi, n_valid = evalkit.patient_bootstrap(roc_auc_score, y, s, sub["patient_id"].to_numpy(),
                                                     strata=sub["patient_type"].to_numpy(), B=B, seed=seed)
    out = {"auc": auc, "auc_ci95": [lo, hi], "n_boot_valid": n_valid, "n_pos": int(y.sum()),
           "n_neg": int((y == 0).sum()), "n_patients": int(sub["patient_id"].nunique()),
           "pr_auc": float(average_precision_score(y, s)),
           "sens_at_95spec": sensitivity_at_specificity(y, s, 0.95)}
    if probabilities:
        out["brier"] = float(brier_score_loss(y, s))
    return out


def equivalence_verdict(diff: float, lo: float, hi: float, margin: float = 0.02) -> str:
    """PREREG section 1 "Does the extra ML help?" wording, fixed before any result.

    diff, lo, hi = challenger AUC minus primary AUC and its 95% paired CI on the stress cohort.
    """
    if -margin <= lo and hi <= margin:
        return f"the extra ML adds nothing measurable (equivalent within {margin:.2f} AUC)"
    if lo > 0:
        return f"the challenger scores higher by {diff:.3f} (95% CI {lo:.3f} to {hi:.3f}); the primary model stays primary"
    if hi < 0:  # PREREG v0.2 has no wording for this case; added in v0.3 before the freeze
        return f"the challenger scores lower by {-diff:.3f} (95% CI {lo:.3f} to {hi:.3f})"
    return f"no difference was detected; the CI is compatible with differences from {lo:.3f} to {hi:.3f}"
