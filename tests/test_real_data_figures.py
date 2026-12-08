from pathlib import Path
import sys

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "research" / "analysis"))
import analyze_census_hillsborough as census


def test_hillsborough_real_data_figure(tmp_path: Path):
    frame = census.load_tracts(
        ROOT / "research/sources/census-20261206-163001.json"
    )
    county = census.load_county(
        ROOT / "research/sources/census-20261206-163015.json"
    )
    metrics = census.write_outputs(frame, county, tmp_path)

    figure = ROOT / "research/figures/REAL-hillsborough-acs-income.png"
    assert figure.exists()
    assert metrics["tract_count_used"] == 325
    with Image.open(figure) as image:
        assert image.info["dpi"][0] >= 299
