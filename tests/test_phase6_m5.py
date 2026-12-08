import csv
import sys
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "research" / "analysis"))

import phase6_models


def test_m5_uses_6mhz_3cm_illustrative_snr():
    csv_path = ROOT / "research" / "analysis" / "signal-estimate-SIMULATED.csv"
    with csv_path.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))

    row = next(
        r for r in rows
        if float(r["freq_MHz"]) == 6
        and float(r["distance_cm"]) == 3
        and r["target"] == "balloon"
        and r["case"] == "in air"
    )
    signal_ppm = float(row["pulse_dRp_over_Rp_ppm"])
    baseline_ppm = 380 / 55650 * 1e6
    expected_snr = signal_ppm / baseline_ppm

    assert signal_ppm == pytest.approx(14.83, abs=0.001)
    assert 0.00216 < expected_snr < 0.00218
    assert phase6_models.ASSUMPTIONS["snr_per_beat_values"][0] == 0.00217
