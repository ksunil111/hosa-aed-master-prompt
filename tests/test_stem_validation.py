"""Run/session validation checks; every example in this file is SIMULATED."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "analysis"))
import bench_analysis as bench
import make_simulated_bench as sim
import stem_classifier as stem
import stem_validation as val


def test_exact_and_sampled_null_keep_the_session_counts():
    labels = pd.DataFrame({"session": ["a"] * 3 + ["b"] * 3, "positive": [0, 1, 1, 0, 1, 0]})
    for limit, expect in ((1000, True), (5, False)):
        draws, exact = val.restricted_labels(labels, limit, np.random.default_rng(12))
        draws = list(draws)
        assert exact == expect
        assert len(draws) == (9 if expect else 5)
        assert all(y[:3].sum() == 2 and y[3:].sum() == 1 for y in draws)
        if expect:
            assert len({tuple(y) for y in draws}) == 9


def test_holm_includes_untestable_depth_and_preserves_index():
    p = pd.Series([0.02, 0.01], index=[7, 3])
    np.testing.assert_allclose(val.holm_three(p), [0.04, 0.03])


def test_complete_and_drifting_sessions_through_bench_command(tmp_path, monkeypatch):
    # Three real-shaped, wholly synthetic sessions. Invalidate the final control in C.
    sim.make_stem_sessions(tmp_path)
    path = tmp_path / "SIMULATED-sessions.tsv"
    log = pd.read_csv(path, sep="\t")
    bad = log.loc[(log.session == "C") & (log.role == "end"), "file"].item()
    data = pd.read_csv(tmp_path / bad)
    data["rp_raw"] = 100  # no beat for the disc
    data.to_csv(tmp_path / bad, index=False)
    monkeypatch.setattr(bench, "RESULTS", tmp_path / "results")
    monkeypatch.setattr(bench, "FIGS", tmp_path / "figs")
    assert bench.main(["--simulated", "--bench-dir", str(tmp_path)]) == 0
    output = tmp_path / "results" / "daq"
    def table(name):
        return pd.read_csv(output / f"SIMULATED-stem-{name}.csv")
    gates = table("session-controls").groupby("session").session_status.first()
    assert gates.to_dict() == {"A": "pass", "B": "pass", "C": "setup drift"}
    scores = table("scores")
    assert set(scores.session) == {"A", "B"}
    loso = scores[(scores.split == "held-out session") & (scores.model == stem.PRIMARY)]
    assert loso.groupby(["distance_cm", "fold"]).session.nunique().eq(1).all()
    assert loso.groupby(["distance_cm", "run"]).size().eq(1).all()
    perm = table("permutation")
    assert perm.exact.all() and perm.permutations.eq(4).all()
    assert perm.p_raw.between(0.25, 1).all()
    assert perm.p_holm_three_depths.ge(perm.p_raw).all()
    transfer = table("transfer")
    assert set(transfer.role) == {"distilled", "air", "no-phantom"}
    assert set(transfer[transfer.role == "no-phantom"].distance_cm) == {3, 5, 7}
    assert set(transfer.run).isdisjoint(scores.run)
    importance = table("importance")
    assert set(importance.model) == {"Random forest", "SVM"}
    assert set(importance.feature) == set(stem.FEATURES)


def test_independent_simulated_features_have_chance_null_auc():
    rng = np.random.default_rng(104)
    rows = []
    for session in ("A", "B"):
        for i in range(12):
            run = f"{session}-{i:02d}"
            positive = i < 6
            for window in range(3):
                rows.append(dict(run=run, session=session, positive=positive,
                                 rp_snr=rng.normal(), freq_snr=rng.normal()))
    windows = pd.DataFrame(rows)
    labels = windows.drop_duplicates("run").set_index("run").positive.sort_index()
    folds = list(stem.run_folds(labels, seed=7))
    scored = stem.score_folds(windows, folds, models=[stem.PRIMARY, stem.RULE], seed=7)
    observed_auc = stem.summarize(scored, seed=7).set_index("model").loc[stem.PRIMARY, "auc"]
    null = val.permutation_test(windows, observed_auc, limit=100, seed=7)
    assert not null["exact"] and null["permutations"] == 100
    assert abs(null["null_mean_auc"] - 0.5) < 0.1

