"""Tests for research/community/acs_age65.py (Hillsborough County 65+, PUBLIC DATA)."""

import csv
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "research" / "community"))

import acs_age65 as a  # noqa: E402


def test_county_count_and_share_match_the_census_data_profile():
    c = a.county_age65()
    assert c["count"] == 221121          # DP05_0024E in the saved profile response
    assert c["pop"] == 1489634           # same as NUMBERS community.hillsborough.pop.2023
    assert f"{c['share_pct']:.1f}" == "14.8"
    lo, hi = c["share_ci95"]
    assert lo < c["share_pct"] < hi and hi - lo == pytest.approx(2 * 0.1 * 1.959964 / 1.644854, rel=1e-6)


def test_tracts_add_up_to_the_county():
    rows = a.tract_rows()
    c = a.county_age65()
    assert len({r["geoid"] for r in rows}) == len(rows) == 335
    assert all(r["geoid"].startswith("12057") and len(r["geoid"]) == 11 for r in rows)
    assert sum(r["age65_plus"] for r in rows) == c["count"]
    assert sum(r["population"] for r in rows) == c["pop"]


def test_zero_population_tracts_have_a_blank_share():
    rows = a.tract_rows()
    empty = [r for r in rows if r["population"] == 0]
    assert empty and all(r["age65_share_pct"] == "" and r["age65_plus"] == 0 for r in empty)


def test_committed_tract_csv_is_up_to_date():
    with a.TRACT_CSV.open(encoding="utf-8", newline="") as fh:
        committed = list(csv.DictReader(fh))
    fresh = [{k: str(v) for k, v in r.items()} for r in a.tract_rows()]
    assert committed == fresh, "run: python research/community/acs_age65.py"


def _saved(tmp_path, name, results):
    path = tmp_path / name
    path.write_text(json.dumps({"source": "census", "query": "q", "date": "2026-12-08",
                                "results": results}), encoding="utf-8")
    return path


def _county_row(**over):
    row = {"NAME": "Hillsborough County, Florida", "state": "12", "county": "057", "B01001_001E": "1000"}
    row.update({f"{cell}E": "10" for cell in a.CELLS_65})
    row.update(over)
    return row


def test_disagreement_with_dp05_stops_the_build(tmp_path):
    est = _saved(tmp_path, "est.json", [_county_row()])          # 12 cells x 10 = 120 of 1,000 = 12.0%
    ok = _saved(tmp_path, "ok.json", [{"state": "12", "county": "057", "DP05_0024E": "120",
                                       "DP05_0024M": "5", "DP05_0024PE": "12.0", "DP05_0024PM": "0.5"}])
    assert a.county_age65(est, ok)["count"] == 120
    bad = _saved(tmp_path, "bad.json", [{"state": "12", "county": "057", "DP05_0024E": "121",
                                         "DP05_0024M": "5", "DP05_0024PE": "12.0", "DP05_0024PM": "0.5"}])
    with pytest.raises(ValueError, match="DP05_0024E"):
        a.county_age65(est, bad)


def test_census_annotation_codes_are_refused():
    with pytest.raises(ValueError, match="annotation"):
        a.age65_count(_county_row(B01001_020E="-666666666"))


def test_wrong_saved_file_is_refused(tmp_path):
    path = tmp_path / "x.json"
    path.write_text(json.dumps({"source": "pubmed", "results": []}), encoding="utf-8")
    with pytest.raises(ValueError, match="not a saved census response"):
        a.load(path)
