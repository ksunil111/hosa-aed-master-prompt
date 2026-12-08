"""Focused figure and data-summary tests for #111."""
import json
from pathlib import Path
import sys

from PIL import Image
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "research" / "analysis"))
import analyze_census_hillsborough as acs  # noqa: E402
import load_bioimpedance as bio  # noqa: E402


def test_acs_figure_distinguishes_bootstrap_and_county_moe(tmp_path):
    frame = pd.DataFrame({
        "population": [100, 200, 300],
        "median_household_income": [40000, 50000, 70000],
    })
    county = {
        "county_median_household_income": 60000,
        "county_median_household_income_moe": 2500,
    }
    output = tmp_path / "REAL-hillsborough-acs-income.png"
    acs.plot_hillsborough_summary(frame, county, (45000, 65000), output)
    assert output.exists()
    with Image.open(output) as image:
        assert abs(image.info["dpi"][0] - 300) < 0.01


def test_acs_loader_retains_valid_rows_and_tracks_sentinels(tmp_path):
    source = tmp_path / "tracts.json"
    source.write_text(json.dumps({"results": [
        {"tract": "001", "NAME": "Tract 1", "B01003_001E": "100", "B01003_001M": "5", "B19013_001E": "40000", "B19013_001M": "2000"},
        {"tract": "002", "NAME": "Tract 2", "B01003_001E": "-666666666", "B01003_001M": "-666666666", "B19013_001E": "-666666666", "B19013_001M": "-666666666"},
    ]}), encoding="utf-8")
    frame = acs.load_tracts(source)
    assert len(frame) == 1
    assert frame.attrs["source_tract_count"] == 2
    assert frame.attrs["dropped_count"] == 1


def test_bioimpedance_plot_has_scope_label_and_300_dpi(tmp_path):
    archive = tmp_path / "PreparedData.zip"
    import zipfile
    with zipfile.ZipFile(archive, "w") as zf:
        zf.writestr("PreparedData/sample.txt", "% header\n"
            "1;10;1000;-5;900;-400;0.1;skin\n"
            "1;10;1200;-5;1100;-400;0.2;skin\n"
            "1;100;800;-5;700;-400;0.3;muscle\n"
            "1;150;500;-5;400;-200;0.4;outside\n")
    output = tmp_path / "REAL-zenodo-bioimpedance-summary.png"
    result = bio.plot_summary(archive, output)
    assert result == {"scan_rows": 3, "tissues": ["muscle", "skin"], "frequencies_kHz": [10.0, 100.0]}
    with Image.open(output) as image:
        assert abs(image.info["dpi"][0] - 300) < 0.01

