"""STEM H5 classifier for the saline phantom (competition/stem-fair-plan.md, section 4).

At each distance, train on five-beat windows from some runs and test on different
runs. Give each held-out run one vote by averaging its window scores. A higher
score means more like the non-pulsing segment. Logistic regression learns two
weights, one per channel's beat SNR. The baseline simply ranks quieter Rp beats
higher. Forest and SVM scores are exploratory. The intervals resample entire
runs of each class together for every model. They describe this small sample.
"""
import numpy as np
import pandas as pd
from scipy.stats import binomtest
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_curve
from sklearn.model_selection import StratifiedKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

FEATURES = ["rp_snr", "freq_snr"]  # frequency channel is LHR (DAQ) or L_DATA (Step 2)
PRIMARY = "Logistic regression"
RULE = "Minus Rp SNR"
ROLES = {PRIMARY: "PRIMARY", RULE: "BASELINE", "Random forest": "EXPLORATORY", "SVM": "EXPLORATORY"}


def run_folds(labels, seed):
    """Split unique runs so every training and test fold includes both states."""
    counts = labels.value_counts()
    if len(counts) != 2 or counts.min() < 2:
        raise ValueError("need at least two runs of each state at this distance")
    cv = StratifiedKFold(n_splits=min(5, int(counts.min())), shuffle=True, random_state=seed)
    for train, test in cv.split(labels.index, labels):
        yield labels.index[train], labels.index[test]


def window_scores(train, test, model_name, seed):
    """Fit a rule on training windows and return continuous scores on both sets."""
    if model_name == RULE:
        return -train.rp_snr.to_numpy(), -test.rp_snr.to_numpy()
    if model_name == PRIMARY:
        model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))
    elif model_name == "Random forest":
        model = RandomForestClassifier(n_estimators=300, random_state=seed)
    elif model_name == "SVM":
        model = make_pipeline(StandardScaler(), SVC())
    else:
        raise ValueError(f"unknown model: {model_name}")
    model.fit(train[FEATURES], train.positive)
    if hasattr(model, "predict_proba"):
        return model.predict_proba(train[FEATURES])[:, 1], model.predict_proba(test[FEATURES])[:, 1]
    return model.decision_function(train[FEATURES]), model.decision_function(test[FEATURES])


def score_folds(windows, folds, models=ROLES, seed=0):
    """Average predictions by run. Pick each decision cutoff using training runs only."""
    rows = []
    for fold, (train_runs, test_runs) in enumerate(folds, 1):
        train = windows[windows.run.isin(train_runs)]
        test = windows[windows.run.isin(test_runs)]
        for name in models:
            train_scores, test_scores = window_scores(train, test, name, seed)
            calibration = train.assign(score=train_scores).groupby("run").agg(
                score=("score", "mean"), positive=("positive", "first"))
            fp, tp, thresholds = roc_curve(calibration.positive, calibration.score)
            # Equal weight for sensitivity and specificity. Exclude the no-calls sentinel.
            cutoff = thresholds[1 + np.argmax((tp - fp)[1:])]
            below = calibration.score[calibration.score < cutoff]
            if not below.empty:
                # The whole gap gives identical training calls. Use its midpoint.
                cutoff = (cutoff + below.max()) / 2
            held = test.assign(score=test_scores).groupby("run").agg(
                score=("score", "mean"), positive=("positive", "first"), windows=("score", "size"))
            rows.append(held.reset_index().assign(model=name, role=ROLES[name], fold=fold,
                                                  cutoff=cutoff, predicted=held.score.to_numpy() >= cutoff))
    return pd.concat(rows, ignore_index=True)


def paired_auc(scores, seed=0, n_boot=2000):
    """AUC counts how often a blocked run ranks above an open one, counting ties as half.
    Resample blocked and open runs separately. Keep identical draws for the paired difference.
    """
    wide = scores.pivot(index=["run", "positive"], columns="model", values="score")
    pos = wide.xs(True, level="positive").to_numpy()
    neg = wide.xs(False, level="positive").to_numpy()
    pairs = (pos[:, None] > neg).astype(float) + 0.5 * (pos[:, None] == neg)
    rng = np.random.default_rng(seed)
    # Counts of resampled runs. Multiplication weights each pair by its two run counts.
    a = rng.multinomial(len(pos), np.full(len(pos), 1 / len(pos)), size=n_boot)
    b = rng.multinomial(len(neg), np.full(len(neg), 1 / len(neg)), size=n_boot)
    samples = np.einsum("bi,ijm,bj->bm", a, pairs, b, optimize=True) / (len(pos) * len(neg))
    auc = pd.Series(pairs.mean(axis=(0, 1)), index=wide.columns)
    draws = pd.DataFrame(samples, columns=wide.columns)
    return auc, draws


def summarize(scores, seed=0):
    """Describe run-level rankings and correct calls, with paired and stratified intervals."""
    auc, draws = paired_auc(scores, seed)
    rows = []
    for name, g in scores.groupby("model", sort=False):
        pos = g.positive
        hit = g.predicted == pos
        lo, hi = draws[name].quantile([0.025, 0.975])
        row = dict(model=name, role=ROLES[name], runs=len(g), folds=g.fold.nunique(),
                   windows=g.windows.sum(), auc=auc[name], auc_low=lo, auc_high=hi,
                   accuracy=hit.mean(), sensitivity=hit[pos].mean(), specificity=hit[~pos].mean())
        for metric, mask in (("sensitivity", pos), ("specificity", ~pos)):
            interval = binomtest(int(hit[mask].sum()), int(mask.sum())).proportion_ci(method="wilson")
            row[f"{metric}_low"], row[f"{metric}_high"] = interval.low, interval.high
        if name == PRIMARY:
            diff = draws[name] - draws[RULE]
            row.update(auc_minus_rule=auc[name] - auc[RULE],
                       diff_low=diff.quantile(0.025), diff_high=diff.quantile(0.975))
        rows.append(row)
    return pd.DataFrame(rows)


def classify(windows, seed=0):
    """Score each supported depth independently and give a reason for every skipped depth."""
    metrics, predictions, notes = [], [], []
    for distance in (3, 5, 7):
        d = windows[(windows.distance_cm == distance) & windows.condition.isin(["open", "clot"])].copy()
        if not np.isfinite(d[FEATURES].to_numpy()).all():
            notes.append(f"{distance} cm: undefined window SNR")
            continue
        d["positive"] = d.condition == "clot"
        labels = d[["run", "positive"]].drop_duplicates().set_index("run").positive.sort_index()
        if labels.index.has_duplicates:
            raise ValueError("a run has conflicting states")
        try:
            folds = list(run_folds(labels, seed))
        except ValueError as exc:
            notes.append(f"{distance} cm: {exc}")
            continue
        scored = score_folds(d, folds, seed=seed)
        metrics.append(summarize(scored, seed).assign(distance_cm=distance))
        predictions.append(scored.assign(distance_cm=distance))
    if not metrics:
        return pd.DataFrame(), pd.DataFrame(), notes
    return pd.concat(metrics, ignore_index=True), pd.concat(predictions, ignore_index=True), notes

