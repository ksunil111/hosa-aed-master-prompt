"""Tests for the read-only prepared bioimpedance ZIP loader."""
import zipfile
from pathlib import Path
import sys

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "research" / "analysis"))
import load_bioimpedance as loader


def test_loader_schema(tmp_path: Path):
    archive = tmp_path / "PreparedData.zip"
    with zipfile.ZipFile(archive, "w") as zf:
        zf.writestr(
            "PreparedData/sample.txt",
            "% header\n"
            "mat_blood1,mat_blood2,mat_blood3,mat_blood4,mat_blood5,mat_blood6,mat_blood7,Tissue\n"
            "1;10;6830.2318;-54.964;3921.1554;-5592.5492;0.85517241;skin\n"
            "1;20;7000.0;-50.0;4000.0;-6000.0;1.0;muscle\n"
            "2\t100\t25902.88073\t-15.80795731\t24923.23818\t-7056.304206\t0\tvein\n"
            "2,100,5781.863692,-11.17327467,5672.272214,-1120.390863,0.2249858677,vein\n",
        )
        zf.writestr("PreparedData/README.md", "documentation")
    summary = loader.summarize(archive)
    assert summary == {
        "files": 1,
        "rows": 4,
        "frequencies_kHz": [10.0, 20.0, 100.0],
        "tissues": ["muscle", "skin", "vein"],
    }


def test_loader_rejects_bad_row_width(tmp_path: Path):
    archive = tmp_path / "PreparedData.zip"
    with zipfile.ZipFile(archive, "w") as zf:
        zf.writestr("PreparedData/sample.txt", "1;10;6830\n")
    with pytest.raises(ValueError, match="expected 8 columns"):
        loader.summarize(archive)


def test_write_figure_counts_rows_and_exports_300_dpi(tmp_path: Path):
    from PIL import Image

    archive = tmp_path / "PreparedData.zip"
    with zipfile.ZipFile(archive, "w") as zf:
        zf.writestr(
            "PreparedData/sample.txt",
            "mat_blood1,mat_blood2,mat_blood3,mat_blood4,mat_blood5,mat_blood6,mat_blood7,Tissue\n"
            "1;10;6830;-54;3921;-5592;0.8;skin\n"
            "1;20;7000;-50;4000;-6000;1.0;skin\n"
            "2;100;25902;-15;24923;-7056;0.0;vein\n",
        )
    output = tmp_path / "bioimpedance.png"
    loader.write_figure(archive, output)
    with Image.open(output) as image:
        assert image.size[0] >= 900
        assert image.info["dpi"][0] == pytest.approx(300, abs=1)
