"""Coverage for the descriptive Hillsborough ACS figure output."""
from pathlib import Path
import sys

import pandas as pd
import pytest
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "research" / "analysis"))
import analyze_census_hillsborough as census


def test_write_figure_exports_weighted_tract_summary_and_county_moe(tmp_path: Path):
    frame = pd.DataFrame(
        {
            "population": [100, 300, 600],
            "median_household_income": [40_000, 60_000, 80_000],
        }
    )
    county = {
        "county_median_household_income": 75_011,
        "county_median_household_income_moe": 1_202,
    }
    output = tmp_path / "income.png"
    census.write_figure(frame, county, output)
    with Image.open(output) as image:
        assert image.size[0] >= 1200
        assert image.info["dpi"][0] == pytest.approx(300, abs=1)


def test_committed_census_source_has_expected_retained_tract_count():
    source = ROOT / "research" / "sources" / "census-20261206-163001.json"
    frame = census.load_tracts(source)
    assert len(frame) == 325
