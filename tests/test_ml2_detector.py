"""Tests for research/ml/models/ml2_detector.py (PREREG section 3). All data here is SIMULATED toy data."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "ml" / "models"))
import ml2_detector as m  # noqa: E402
from features import PRIMARY_FEATURES  # noqa: E402

FEATS = list(PRIMARY_FEATURES)


def toy_table(n_patients=300, effect=1.5, seed=0):
    """Two regions per patient. Perfusion-loss patients have one positive region whose heartbeat
    feature drops by `effect` x severity; everything else is noise. 40/40/20 patient types."""
    rng = np.random.default_rng(seed)
    rows = []
    for pid in range(n_patients):
        kind = m.PATIENT_TYPES[0] if pid % 5 < 2 else m.PATIENT_TYPES[1] if pid % 5 < 4 else m.PATIENT_TYPES[2]
        sev = [0.25, 0.5, 0.75, 1.0][pid % 4] if kind == "perfusion_loss" else 0.0
        hit = rng.integers(2) if kind == "perfusion_loss" else -1
        for region in (0, 1):
            x = rng.standard_normal(len(FEATS)) * 0.5
            label = int(region == hit)
            if label:
                x[0] -= effect * sev / 0.75   # hb_norm_change_rp drops
                x[1] += effect * sev / 0.75   # the phasor moves
            rows.append({"patient_id": f"p{pid}", "patient_type": kind, "region": ["left", "right"][region],
                         "label": label, "severity": sev if label else 0.0, **dict(zip(FEATS, x))})
    return pd.DataFrame(rows)


def test_forbidden_columns_are_refused_before_fitting():
    df = toy_table(50)
    for col in ("label", "severity", "onset_s", "coverage", "lift_off_cm", "patient_id"):
        with pytest.raises(m.LeakageError):
            m.oof_scores(df.assign(onset_s=1.0, coverage=0.5, lift_off_cm=2.0), FEATS + [col])
    assert m.check_features(FEATS + ["hb_raw_change_rp"])[-1] == "hb_raw_change_rp"


def test_table_checks():
    df = toy_table(20)
    with pytest.raises(ValueError, match="missing"):
        m.check_table(df.drop(columns="severity"))
    bad = df.copy()
    bad.loc[bad["patient_type"] == "normal", "label"] = 1
    with pytest.raises(ValueError, match="not a perfusion-loss patient"):
        m.check_table(bad)
    mixed = df.copy()
    mixed.loc[0, "patient_type"] = "normal" if mixed.loc[1, "patient_type"] != "normal" else "hard_negative"
    with pytest.raises(ValueError, match="more than one patient_type"):
        m.check_table(mixed)


def test_oof_scores_every_row_from_unseen_patients():
    df = toy_table(200)
    s = m.oof_scores(df, FEATS)
    assert not np.isnan(s).any()
    res = m.evaluate(df, s, B=200)
    assert res["auc"] > 0.9 and res["auc_ci95"][0] < res["auc"] < res["auc_ci95"][1]
    # primary subset = s = 0.75 positives + all negatives
    assert res["n_pos"] == ((df["label"] == 1) & (df["severity"] == 0.75)).sum()
    assert res["n_neg"] == (df["label"] == 0).sum()
    assert m.oof_scores(df, FEATS).tolist() == s.tolist()   # deterministic


def test_threshold_rule_needs_no_fitting_and_ranks_drops_first():
    df = toy_table(200)
    res = m.evaluate(df, m.threshold_rule_scores(df), B=200, probabilities=False)
    assert res["auc"] > 0.9 and "brier" not in res


def test_challengers_run():
    df = toy_table(150)
    for name in ("hgb", "mlp"):
        s = m.oof_scores(df, FEATS, model=name)
        assert 0.0 <= s.min() and s.max() <= 1.0 and m.evaluate(df, s, B=50)["auc"] > 0.8
    with pytest.raises(ValueError):
        m.make_model("svm")


def test_shuffled_labels_give_chance_auc():
    df = toy_table(400)
    assert abs(m.shuffled_label_check(df, FEATS) - 0.5) <= 0.05


def test_train_test_patient_overlap_is_refused():
    df = toy_table(100)
    train, test = df[df["patient_id"].isin([f"p{i}" for i in range(60)])], df.iloc[100:]
    with pytest.raises(AssertionError, match="both train and test"):
        m.fit_score(train, test, FEATS)
    _, s = m.fit_score(train, df.iloc[120:], FEATS)
    assert len(s) == len(df) - 120


def test_sensitivity_at_specificity():
    y = np.array([0, 0, 0, 0, 1, 1])
    assert m.sensitivity_at_specificity(y, np.array([0.1, 0.2, 0.3, 0.4, 0.9, 0.35]), 0.95) == 0.5
    assert m.sensitivity_at_specificity(y, np.array([0.1, 0.2, 0.3, 0.4, 0.9, 0.8]), 0.95) == 1.0


@pytest.mark.parametrize("diff, lo, hi, start", [
    (0.004, -0.010, 0.015, "the extra ML adds nothing measurable"),
    (0.030, 0.010, 0.050, "the challenger scores higher by 0.030"),
    (-0.040, -0.060, -0.020, "the challenger scores lower by 0.040"),
    (0.010, -0.015, 0.035, "no difference was detected"),
])
def test_equivalence_wording(diff, lo, hi, start):
    assert m.equivalence_verdict(diff, lo, hi).startswith(start)
