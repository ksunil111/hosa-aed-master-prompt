"""Tests for design/tokens.json and design/vascera_style.py (M-01, MISSION.md 10.3-10.6)."""

import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pytest  # noqa: E402
from PIL import Image  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from design import vascera_style as vs  # noqa: E402


@pytest.fixture(autouse=True)
def _font_cache(tmp_path_factory, monkeypatch):
    monkeypatch.setenv("VASCERA_FONT_CACHE", str(tmp_path_factory.getbasetemp() / "fonts"))
    yield
    plt.close("all")
    vs.apply_theme("noir")


def test_tokens_match_mission_10_3():
    tokens = json.loads((ROOT / "design" / "tokens.json").read_text(encoding="utf-8"))
    assert tokens["color"]["bg_void"] == "#05080F"
    assert tokens["color"]["field_cyan"] == "#2EE6FF"
    assert tokens["evidence_chip"]["SIMULATED"] == {"fill": "#9F8CFF", "text": "#05080F"}
    assert tokens["evidence_chip"]["CONCEPT"]["dash"] is True
    assert tokens["font"] == {"display": "Bahnschrift", "display_condensed": "Bahnschrift SemiCondensed",
                              "body": "Segoe UI", "mono": "Consolas"}
    assert tokens["size_pt"]["title"] == 112 and tokens["size_pt"]["chip"] == 20
    assert tokens["poster_in"]["w"] == 48 and tokens["poster_in"]["h"] == 36
    assert tokens["effects"]["glow_widths"] == [9, 5, 2.4]
    assert tokens["colormap"]["noir_ice"][0] == "#0B1220"
    assert set(tokens["evidence_chip"]) == set(vs.EVIDENCE)


def test_palette_themes():
    assert vs.palette("noir")["color"]["panel"] == "#101B2E"
    paper = vs.palette("paper")
    assert paper["color"]["panel"] == "#FFFFFF"
    assert paper["chip"]["CONCEPT"]["text"] == "#34435C"
    assert paper["chip"]["SIMULATED"]["fill"] == "#9F8CFF"  # filled chips are shared
    with pytest.raises(ValueError):
        vs.palette("neon")


def test_evidence_classes_and_weakest():
    assert vs.evidence_class("public-data") == "PUBLIC DATA"
    assert vs.evidence_class(" simulated ") == "SIMULATED"
    for bad in ("MODELLED", "REAL", "ESTIMATE"):
        with pytest.raises(ValueError):
            vs.evidence_class(bad)
    assert vs.weakest("MEASURED", "SIMULATED") == "SIMULATED"  # F19
    assert vs.weakest("MODELED", "SIMULATED") == "SIMULATED"  # F10
    assert vs.weakest("CONCEPT", "MODELED") == "CONCEPT"  # F01


def test_figure_filename():
    assert vs.figure_filename("F04", "detectability-atlas", "SIMULATED") == \
        "F04-detectability-atlas-SIMULATED.png"
    assert vs.figure_filename("F13", "community-map", "public data") == \
        "F13-community-map-PUBLIC-DATA.png"
    for fid, slug in (("F4", "atlas"), ("F04", "Atlas"), ("F04", "atlas_map")):
        with pytest.raises(ValueError):
            vs.figure_filename(fid, slug, "SIMULATED")


def test_caption_order_and_limit():
    cap = vs.caption("The pad hears a missing pulse in shallow tissue", "Logistic regression on "
                     "twin features.", "simulated", "research/ml/run_all.py", detail="n = 200")
    assert cap.takeaway.endswith(".")
    assert cap.text.startswith("The pad hears")
    assert "SIMULATED · n = 200." in cap.text and cap.text.endswith("run_all.py.")
    assert cap.words <= 35
    with pytest.raises(ValueError):
        vs.caption("word " * 30, "more words " * 5, "SIMULATED", "x")


def test_finding_title_rules_and_balance():
    fig, ax = vs.new_figure(11.0, 6.0)
    with pytest.raises(ValueError):
        vs.finding_title(ax, "AUC heatmap")  # a label, not a finding
    title = vs.finding_title(fig, "Specimen: a lost pulse leaves only the slow breathing wave.")
    lines = title.get_text().split("\n")
    assert len(lines) == 2 and len(lines[-1].split()) > 1  # balanced, no lone word


def test_chip_size_and_text():
    vs.apply_theme("noir")
    fig, _ = vs.new_figure(11.0, 6.0)
    text = vs.chip(fig, "simulated", "n = 2,000 virtual patients")
    assert text.get_text().strip() == "SIMULATED · n = 2,000 virtual patients"
    fig.canvas.draw()
    box = text.get_bbox_patch().get_window_extent(fig.canvas.get_renderer())
    assert box.height / fig.dpi == pytest.approx(0.45, abs=0.03)
    assert box.x0 / fig.dpi == pytest.approx(0.15, abs=0.03)
    assert box.x1 > text.get_window_extent(fig.canvas.get_renderer()).x1  # text fits inside
    dashed = vs.chip(fig, "CONCEPT", y_in=1.0)
    assert dashed.get_bbox_patch().get_facecolor()[3] == 0  # outline-only chip


def test_glow_line_has_halo():
    fig, ax = vs.new_figure(6.0, 4.0)
    line = vs.glow_line(ax, [0, 1, 2], [0, 1, 0])
    effects = line.get_path_effects()
    assert len(effects) == 3 and line.get_linewidth() == pytest.approx(2.4)


def test_apply_theme_sets_panel_and_colormaps():
    colors = vs.apply_theme("paper")
    assert matplotlib.rcParams["figure.facecolor"] == colors["panel"] == "#FFFFFF"
    assert vs.palette()["color"]["panel"] == "#FFFFFF"  # helpers follow the current theme
    vs.apply_theme("noir")
    cmap = matplotlib.colormaps["noir_ice"]
    assert matplotlib.colors.to_hex(cmap(0.0)).upper() == "#0B1220"
    assert matplotlib.colors.to_hex(cmap(1.0)).upper() == "#EAFBFF"
    assert "pulse_field_r" in matplotlib.colormaps


def test_number_reads_numbers_json(tmp_path):
    path = tmp_path / "NUMBERS.json"
    path.write_text(json.dumps({"numbers": [{"id": "twin.n", "value": 200, "unit": "patients",
                                             "display": "200", "evidence": "SIMULATED"}]}))
    assert vs.number("twin.n", path)["display"] == "200"
    with pytest.raises(KeyError):
        vs.number("twin.missing", path)


def test_save_figure_name_dpi_and_no_metadata(tmp_path):
    with pytest.raises(ValueError):
        vs.new_figure(4.0, 3.0)  # default chip + title margins need more height
    fig, ax = vs.new_figure(4.0, 3.0, top_in=0.8, bottom_in=0.5)
    vs.glow_line(ax, [0, 1], [0, 1])
    (path,) = vs.save_figure(fig, "F99", "unit-test", "SIMULATED", tmp_path)
    assert path.name == "F99-unit-test-SIMULATED.png"
    with Image.open(path) as image:
        assert image.size == (1200, 900)  # 4 x 3 in at 300 dpi
        assert "Software" not in image.info
        assert round(image.info["dpi"][0]) == 300
