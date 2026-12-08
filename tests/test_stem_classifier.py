"""Run-level checks for the pre-specified STEM classifier, using only synthetic windows."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "analysis"))
import benchlib as bl
import stem_classifier as stem


def synthetic_windows():
    rows = []
    for distance in (3, 5):
        for repeat in range(3):
            for condition in ("open", "clot"):
                for window in range(2 + repeat):
                    snr = (4 if condition == "open" else 1) + 0.1 * (repeat + window)
                    rows.append(dict(distance_cm=distance, run=f"{distance}-{repeat}-{condition}",
                                     condition=condition, rp_snr=snr, freq_snr=snr / 2))
    return pd.DataFrame(rows)


def test_run_folds_and_paired_scores():
    data = synthetic_windows()
    metrics, predictions, notes = stem.classify(data)
    assert notes == ["7 cm: need at least two runs of each state at this distance"]
    assert set(metrics.distance_cm) == {3, 5}
    assert metrics.runs.eq(6).all()
    assert metrics[metrics.model == stem.PRIMARY].auc_minus_rule.eq(0).all()
    assert metrics[metrics.model == stem.RULE].auc.eq(1).all()
    assert metrics[metrics.model == stem.RULE].sensitivity_low.between(0.43, 0.45).all()
    assert metrics[metrics.model.isin(["Random forest", "SVM"])].role.eq("EXPLORATORY").all()
    rule = predictions[predictions.model == stem.RULE].set_index("run")
    expected = -data.groupby("run").rp_snr.mean()
    np.testing.assert_allclose(rule.score.sort_index(), expected.sort_index())
    for distance, group in data.groupby("distance_cm"):
        labels = group.drop_duplicates("run").set_index("run").condition.sort_index()
        tested = []
        for tr, te in stem.run_folds(labels, 0):
            assert set(tr).isdisjoint(te)
            assert labels[tr].nunique() == labels[te].nunique() == 2
            tested.extend(te)
        assert sorted(tested) == sorted(labels.index)
        assert set(rule[rule.distance_cm == distance].index) == set(tested)


def test_bootstrap_matches_independent_auc_and_handles_ties():
    y = [False, False, True, True]
    scores = pd.DataFrame(dict(run=list("abcd"), positive=y, score=[0, 1, 1, 2]))
    together = pd.concat([scores.assign(model=name) for name in (stem.RULE, stem.PRIMARY)])
    auc, boot = stem.paired_auc(together)
    assert auc[stem.PRIMARY] == roc_auc_score(y, scores.score)
    np.testing.assert_array_equal(boot[stem.PRIMARY], boot[stem.RULE])
    assert boot[stem.PRIMARY].min() < auc[stem.PRIMARY]


def test_bad_window_prevents_reporting_only_affected_distance():
    data = synthetic_windows()
    data.loc[data.distance_cm == 3, "rp_snr"] = np.nan
    result, _, notes = stem.classify(data)
    assert set(result.distance_cm) == {5}
    assert "3 cm: undefined window SNR" in notes


def test_window_snr_independent_of_scale_and_period_sign():
    rng = np.random.default_rng(24)
    t = np.arange(1500) / 50
    x = 2 * np.sin(2 * np.pi * t) + rng.normal(size=len(t))
    run = bl.Run(Path("SIMULATED.csv"), "SIMULATED", True, "2", 3, "off",
                 "open", 1, 50, t, {"rp": x, "lhr": -3 * x + 50})
    win = bl.window_features(run, 1)
    assert len(win) == 6
    assert np.isfinite(win.rp_snr).all()
    np.testing.assert_allclose(win.rp_snr, win.freq_snr)
    assert win.rp_snr.mean() > 3


def test_window_score_cutoff_uses_only_training_labels():
    data = synthetic_windows().query("distance_cm == 3").copy()
    data["positive"] = data.condition == "clot"
    labels = data.drop_duplicates("run").set_index("run").positive
    tr, te = next(stem.run_folds(labels, 0))
    first = stem.score_folds(data, [(tr, te)], models=[stem.PRIMARY, stem.RULE])
    data.loc[data.run.isin(te), "positive"] = ~data.loc[data.run.isin(te), "positive"]
    second = stem.score_folds(data, [(tr, te)], models=[stem.PRIMARY, stem.RULE])
    np.testing.assert_array_equal(first.score, second.score)
    np.testing.assert_array_equal(first.cutoff, second.cutoff)

