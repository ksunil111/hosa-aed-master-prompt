"""Checks for cohort_plots.py (M-15 part 2): the committed distribution table matches the seeds,
and the drawn settings respect the pre-registered ranges. Everything is SIMULATED."""
import csv
import sys
from pathlib import Path

import pytest

TWIN_DIR = Path(__file__).resolve().parent.parent / "research" / "ml" / "twin"
sys.path.insert(0, str(TWIN_DIR))
import cohort_plots as CP  # noqa: E402


@pytest.fixture(scope="module")
def rows():
    with open(CP.CSV_PATH, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _get(rows, cohort, setting, value=""):
    hit = [r for r in rows if r["cohort"] == cohort and r["setting"] == setting and r["value"] == value]
    assert len(hit) == 1, (cohort, setting, value)
    return hit[0]


def test_committed_table_is_current():
    assert CP.main(["--check"]) == 0


def test_cohort_sizes_match_prereg(rows):
    for cohort, n in (("main", 2000), ("stress", 700), ("stress60", 400), ("monitoring", 200)):
        assert int(_get(rows, cohort, "depth_mm")["n"]) == n


def test_stress_cohorts_are_deep_and_stress60_is_balanced(rows):
    for cohort in ("stress", "stress60"):
        assert float(_get(rows, cohort, "depth_mm")["min"]) >= 50.0
    assert float(_get(rows, "main", "depth_mm")["min"]) >= 20.0
    assert float(_get(rows, "main", "depth_mm")["max"]) <= 80.0
    for sev in ("0.25", "0.5", "0.75", "1.0"):
        assert int(_get(rows, "stress60", "severity", sev)["n"]) == 100
    onset = _get(rows, "stress60", "onset_s")
    assert float(onset["min"]) == float(onset["max"]) == 15.0  # minutes
    assert int(_get(rows, "stress", "severity", "0.75")["n"]) == int(
        _get(rows, "stress", "type", "perfusion_loss")["n"])


def test_main_type_shares_are_within_sampling_noise(rows):
    # Type shares 0.4 / 0.4 / 0.2 (PREREG 2.1), drawn per patient: within 4 binomial SDs.
    for kind, p in (("normal", 0.4), ("perfusion_loss", 0.4), ("hard_negative", 0.2)):
        n = int(_get(rows, "main", "type", kind)["n"])
        assert abs(n - 2000 * p) <= 4 * (2000 * p * (1 - p)) ** 0.5


def test_monitoring_has_no_perfusion_loss_and_no_placeholder_onsets(rows):
    assert not [r for r in rows if r["cohort"] == "monitoring" and r["value"] == "perfusion_loss"]
    assert not [r for r in rows if r["cohort"] == "monitoring"
                and r["setting"] in ("onset_s", "hard_negative")]
