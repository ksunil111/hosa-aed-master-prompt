"""The 2026-10-24 hand-test CSV in data/bench/onboard/ must equal the team's spreadsheet export.

Plain words: MISSION.md 5.1 says a MEASURED number needs its raw file in data/bench/. The CSV is a
copy of the team's table in inputs/, so this test fails if anyone edits one without the other.
"""

import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CSV = ROOT / "data" / "bench" / "onboard" / "2026-10-24-onboard-hand-test-MEASURED.csv"
SOURCE = ROOT / "inputs" / "2026-12-06-test-data-and-key-facts.md"
ROW = re.compile(r"\|\s*(\d+)\s*\|\s*([^|]+?)\s*\|\s*([\d.]+)\s*\|\s*([\d.]+)\s*\|")


def test_csv_matches_team_export():
    source = {int(m.group(1)): (m.group(2).lower().replace(" ", "_"), float(m.group(3)), float(m.group(4)))
              for m in map(ROW.match, SOURCE.read_text(encoding="utf-8").splitlines()) if m}
    table = pd.read_csv(CSV)
    assert list(table.columns) == ["run", "condition", "rp", "lhr_reported"]
    assert sorted(source) == table["run"].tolist() == list(range(1, 9))
    for row in table.itertuples():
        condition, rp, lhr = source[row.run]
        assert row.condition == condition.replace("hand_2_cm", "hand_2cm").replace("hand_1_cm", "hand_1cm")
        assert (row.rp, row.lhr_reported) == (rp, lhr)


def test_listed_in_runs_md():
    runs = (ROOT / "data" / "bench" / "RUNS.md").read_text(encoding="utf-8")
    assert f"`onboard/{CSV.name}`" in runs
