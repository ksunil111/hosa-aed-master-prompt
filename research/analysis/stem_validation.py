"""Validate the STEM classifier on whole runs and sessions (fair plan, section 4).

Shuffle whole-run labels only among runs from the same session. Refit the primary
model in every split on every shuffle. A second check holds out an entire session.
Distilled water, air and no-phantom scores show how the saline-trained model reacts
to controls. They cannot identify the physical mechanism on their own.
"""
from itertools import combinations, product
from math import comb, prod
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

import benchlib as bl
import stem_classifier as stem
import stem_controls as controls


def restricted_labels(run_info, limit, rng):
    """Preserve the number of non-pulsing runs in every session on every shuffle."""
    blocks = list(run_info.groupby("session", sort=True).indices.values())
    labels = run_info.positive.to_numpy(bool)
    counts = [int(labels[ix].sum()) for ix in blocks]
    if any(k in (0, len(ix)) for ix, k in zip(blocks, counts)):
        raise ValueError("each included session must contain both states at this distance")
    total = prod(comb(len(ix), k) for ix, k in zip(blocks, counts))
    if total <= limit:
        choices = [combinations(ix, k) for ix, k in zip(blocks, counts)]
        def exact():
            for assignment in product(*choices):
                y = np.zeros(len(labels), dtype=bool)
                for positives in assignment:
                    y[list(positives)] = True
                yield y
        return exact(), True
    def sample():
        for _ in range(limit):
            y = labels.copy()
            for ix in blocks:
                y[ix] = rng.permutation(labels[ix])
            yield y
    return sample(), False


def permutation_test(windows, observed_auc, limit=1000, seed=0):
    """Compare the held-out AUC with all legal shuffles, or a fixed Monte Carlo sample."""
    info = windows.drop_duplicates("run").set_index("run").sort_index()
    shuffles, exact = restricted_labels(info, limit, np.random.default_rng(seed))
    null = []
    for y in shuffles:
        labels = pd.Series(y, index=info.index)
        trial = windows.assign(positive=windows.run.map(labels))
        # The same run-stratified partition algorithm and seed as the observed model.
        parts = []
        for tr, te in stem.run_folds(labels, seed):
            train, test = trial[trial.run.isin(tr)], trial[trial.run.isin(te)]
            rule = stem.fit_scorer(train, stem.PRIMARY, seed)
            parts.append(test.assign(score=rule(test)).groupby("run").agg(
                positive=("positive", "first"), score=("score", "mean")))
        scored = pd.concat(parts)
        null.append(roc_auc_score(scored.positive, scored.score))
    hits = np.count_nonzero(np.asarray(null) >= observed_auc - 1e-12)
    offset = int(not exact)
    return dict(p_raw=(hits + offset) / (len(null) + offset), permutations=len(null),
                exact=exact, null_mean_auc=np.mean(null))


def holm_three(raw):
    """Keep the family of three planned depths even when a depth could not be tested."""
    ranked = raw.sort_values()
    values = np.maximum.accumulate(ranked.to_numpy() * (3 - np.arange(len(ranked))))
    return pd.Series(np.minimum(values, 1), index=ranked.index).reindex(raw.index)


def heldout_importance(data, folds, seed=0, repeats=10):
    """Shuffle one SNR in held-out windows, then measure the loss in run-level ranking.
    These are exploratory checks on the forest and SVM. Training data stays intact.
    """
    rows = []
    rng = np.random.default_rng(seed)
    for fold, (tr, te) in enumerate(folds, 1):
        train, test = data[data.run.isin(tr)], data[data.run.isin(te)]
        for name in ("Random forest", "SVM"):
            score = stem.fit_scorer(train, name, seed)
            def auc(frame):
                means = frame.assign(score=score(frame)).groupby("run").agg(
                    score=("score", "mean"), positive=("positive", "first"))
                return roc_auc_score(means.positive, means.score)
            original = auc(test)
            for feature in stem.FEATURES:
                losses = [original - auc(test.assign(**{feature: rng.permutation(test[feature])}))
                          for _ in range(repeats)]
                rows.append(dict(model=name, role="EXPLORATORY", fold=fold, feature=feature,
                                 runs=test.run.nunique(), mean_auc_drop=np.mean(losses)))
    return pd.DataFrame(rows)


def analyze_depth(data, transfer, seed=0, limit=1000):
    """Evaluate one depth. No control run enters the training folds."""
    info = data.drop_duplicates("run").set_index("run").sort_index()
    folds = list(stem.run_folds(info.positive, seed))
    scored = stem.score_folds(data, folds, seed=seed).assign(split="held-out run")
    metrics = stem.summarize(scored, seed).assign(split="held-out run")
    primary = metrics.loc[metrics.model == stem.PRIMARY, "auc"].item()
    inference = permutation_test(data, primary, limit, seed)
    sessions = info.session.unique()
    if len(sessions) >= 2:
        splits = [(info.index[info.session != s], info.index[info.session == s]) for s in sessions]
        loso = stem.score_folds(data, splits, models=[stem.PRIMARY, stem.RULE], seed=seed)
        additional = stem.summarize(loso, seed).assign(split="held-out session")
        metrics = pd.concat([metrics, additional], ignore_index=True)
        scored = pd.concat([scored, loso.assign(split="held-out session")], ignore_index=True)
    scored["session"] = scored.run.map(info.session)
    metrics["sessions"] = len(sessions)
    importance = heldout_importance(data, folds, seed)
    transfer_scores = pd.DataFrame()
    if not transfer.empty:
        model = stem.fit_scorer(data, stem.PRIMARY, seed)
        transfer_scores = transfer.assign(score=model(transfer)).groupby(
            ["role", "session", "run"], as_index=False).agg(
                nonpulsing_score=("score", "mean"), windows=("score", "size"),
                mean_rp_window_amp=("rp_amp", "mean"), mean_freq_window_amp=("lhr_amp", "mean"))
    return metrics, scored, inference, importance, transfer_scores


def run_analysis(path, simulated, results, figures, *, limit=1000):
    """Analyze eligible sessions and write labeled tables, including reasons for missing depths."""
    manifest = controls.read_manifest(path, simulated)
    runs = {Path(r.file).stem: bl.load_run(path.parent / r.file) for r in manifest.itertuples()
            if r.role != "exclude"}
    fmts = {r.fmt for r in runs.values()}
    if len(fmts) != 1:
        raise ValueError("one manifest must contain runs from exactly one logger format")
    table, waves = controls.evaluate_sessions(manifest, runs)
    selected = table[(table.session_status == "pass") & table.role.isin(
        ["saline", "distilled", "air", "no-phantom"])]
    frames = []
    for row in selected.itertuples():
        win = bl.window_features(runs[row.run], float(row.servo_hz))
        if win.empty or not np.isfinite(win[stem.FEATURES].to_numpy()).all():
            raise ValueError(f"{row.file}: no complete usable five-beat windows or undefined SNR")
        frames.append(win.assign(session=row.session, role=row.role, positive=win.condition == "clot"))
    windows = pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()
    outputs = {"metrics": [], "scores": [], "permutation": [], "importance": [], "transfer": []}
    for depth in (3, 5, 7):
        if windows.empty:
            outputs["permutation"].append(dict(distance_cm=depth, status="no eligible sessions"))
            continue
        at_depth = windows.distance_cm == depth
        saline = windows[at_depth & (windows.role == "saline")]
        # A no-phantom control has no vessel depth; apply each fitted depth model to it.
        controls_here = windows[(at_depth | (windows.distance_cm.isna() & (windows.role == "no-phantom")))
                                & (windows.role != "saline")]
        try:
            metric, scored, perm, importance, transfer = analyze_depth(saline, controls_here, limit=limit)
        except ValueError as exc:
            if str(exc) not in {"need at least two runs of each state at this distance",
                                "each included session must contain both states at this distance"}:
                raise
            outputs["permutation"].append(dict(distance_cm=depth, status=str(exc)))
            continue
        if metric.sessions.iloc[0] == 1:
            perm["session_cv_note"] = "requires at least two sessions"
        outputs["permutation"].append(dict(distance_cm=depth, status="tested", **perm))
        for key, frame in (("metrics", metric), ("scores", scored), ("importance", importance),
                           ("transfer", transfer)):
            if not frame.empty:
                outputs[key].append(frame.assign(distance_cm=depth))
    gates = pd.DataFrame(outputs.pop("permutation"))
    tested = gates.status == "tested"
    if tested.any():
        gates.loc[tested, "p_holm_three_depths"] = holm_three(gates.loc[tested, "p_raw"])
    evidence = "SIMULATED" if simulated else "MEASURED"
    kind = fmts.pop()
    results = results / kind
    figures = figures / kind
    controls.save_controls(table, waves, results, figures, simulated)
    outputs = {key: pd.concat(frames, ignore_index=True) if frames else pd.DataFrame(
        columns=["distance_cm", "run"] if key != "metrics" else ["distance_cm", "model"])
        for key, frames in outputs.items()}
    outputs["permutation"] = gates
    for name, frame in outputs.items():
        frame.to_csv(results / f"{evidence}-stem-{name}.csv", index=False)
    return outputs

