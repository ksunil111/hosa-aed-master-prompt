"""Tests for research/community/hospitals_pos.py (Hillsborough acute-care hospitals, PUBLIC DATA)."""

import copy
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "research" / "community"))

import hospitals_pos as h  # noqa: E402


def test_counts_only_active_short_term_acute_hospitals():
    data = h.load()
    rows = h.acute_hospitals(data)
    assert all(r["PRVDR_CTGRY_SBTYP_CD"] == "01" and r["PGM_TRMNTN_CD"] == "00" for r in rows)
    # closed provider numbers, rehab, long-term acute care and federal hospitals are in the file but not counted
    assert len(data["results"]) > len(rows)
    names = {r["FAC_NAME"] for r in rows}
    assert "TAMPA GENERAL HOSPITAL" in names and not any("KINDRED" in n or "VA HOSPITAL" in n for n in names)


def test_summary_matches_the_rows():
    s = h.summary()
    rows = h.acute_hospitals()
    assert s["hospitals"] == len(rows) == 10
    assert s["beds"] == sum(int(r["BED_CNT"]) for r in rows) == 4716
    assert [int(r["BED_CNT"]) for r in rows] == sorted((int(r["BED_CNT"]) for r in rows), reverse=True)


def test_records_from_another_county_are_refused(tmp_path):
    data = copy.deepcopy(h.load())
    data["results"][0]["FIPS_CNTY_CD"] = "103"   # Pinellas
    path = tmp_path / "pos.json"
    path.write_text(__import__("json").dumps(data), encoding="utf-8")
    with pytest.raises(ValueError, match="not a Hillsborough County hospital"):
        h.load(path)


def test_duplicate_provider_numbers_are_refused():
    data = copy.deepcopy(h.load())
    active = [r for r in data["results"] if r["PRVDR_CTGRY_SBTYP_CD"] == "01" and r["PGM_TRMNTN_CD"] == "00"]
    data["results"].append(dict(active[0]))
    with pytest.raises(ValueError, match="appears twice"):
        h.acute_hospitals(data)
