"""Tests for design/layouts.py, the three M-03 poster layout directions.

The grid tests need no fonts and run everywhere (CI too). The word-capacity tests need the
Windows poster fonts and skip without them.
"""

import sys
from dataclasses import replace
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from design import layouts as L  # noqa: E402
from design import textfit as tf  # noqa: E402

PREFIXES = ("title", "subtitle", "idstrip", "brand", "legend", "ribbon", "sec:", "fig:F", "stat:")


def _fonts_present() -> bool:
    try:
        for family in ("Segoe UI", "Bahnschrift", "Consolas"):
            tf.font_for(family)
        return True
    except tf.FontNotFoundError:
        return False


needs_fonts = pytest.mark.skipif(not _fonts_present(), reason="Windows poster fonts not installed")


def test_column_grid_matches_the_tokens():
    assert L.span(1, 3) == pytest.approx((1.0, 11.125))     # left column (MISSION.md 12.4)
    assert L.span(4, 9) == pytest.approx((12.625, 22.75))   # centre column
    assert L.span(10, 12) == pytest.approx((35.875, 11.125))
    assert L.span(1, 12) == pytest.approx((1.0, 46.0))      # 48 in minus two 1 in margins


@pytest.mark.parametrize("key", sorted(L.DIRECTIONS))
def test_every_direction_passes_the_grid_rules(key):
    assert L.problems(L.DIRECTIONS[key]) == []


@pytest.mark.parametrize("key", sorted(L.DIRECTIONS))
def test_shape_names_follow_the_build_convention(key):
    d = L.DIRECTIONS[key]
    names = [b.name for b in d.boxes]
    assert len(names) == len(set(names))
    assert all(name.startswith(PREFIXES) for name in names)
    assert set(L.REQUIRED) <= set(names)
    assert 2 <= sum(b.hosa_image for b in d.boxes) <= 5
    assert all(b.target and b.target[0] <= b.target[1] for b in d.boxes if b.kind == "section")


def test_checks_catch_each_kind_of_break():
    d = L.DIRECTIONS["A"]
    title = d.box("title")
    boxes = [b for b in d.boxes if b.name not in ("sec:acks", "fig:F13")]
    boxes += [replace(title, name="stat:margin", y=0.5, h=0.25),           # enters the margin
              replace(title, name="stat:offgrid", x=title.x + 0.3, y=34.0, h=0.5),
              replace(title, name="stat:overlap", w=3.375)]                 # sits on the title
    bad = L.Direction("X", "broken", "noir", "", True, 0.35, tuple(boxes))
    found = " | ".join(L.problems(bad))
    for message in ("stat:margin enters the", "stat:offgrid x edges are off",
                    "title overlaps stat:overlap", "missing HOSA section sec:acks"):
        assert message in found
    off_baseline = replace(d, boxes=d.boxes[:-1] + (replace(d.boxes[-1], y=d.boxes[-1].y + 0.1),))
    assert any("baseline" in p for p in L.problems(off_baseline))


def test_allowed_overlap_needs_on():
    c = L.DIRECTIONS["C"]
    tile = c.box("stat:impact")
    assert tile.on == "fig:F01" and L._overlap(tile, c.box("fig:F01")) > 0
    stripped = replace(c, boxes=tuple(replace(b, on="") if b is tile else b for b in c.boxes))
    assert "fig:F01 overlaps stat:impact" in L.problems(stripped)


@needs_fonts
@pytest.mark.parametrize("key", sorted(L.DIRECTIONS))
def test_text_fits_at_the_token_sizes(key):
    d = L.DIRECTIONS[key]
    assert L.text_problems(d) == []
    for b in d.boxes:
        if b.kind == "section":
            assert L.capacity(b, d) >= b.target[0], b.name


@needs_fonts
def test_capacity_grows_with_box_height_and_matches_textfit():
    d = L.DIRECTIONS["A"]
    box = d.box("sec:methods")
    taller = replace(box, h=box.h + 2.0)
    assert L.capacity(taller, d) > L.capacity(box, d)
    words = L.capacity(box, d)
    room = L.text_area(box, d)[1]
    assert L.body_fit(box, d, words).height_in * (1 + tf.SLACK) <= room + 1e-9
    assert L.body_fit(box, d, words + 15).height_in * (1 + tf.SLACK) > room


@needs_fonts
def test_breathing_space_and_report():
    for d in L.DIRECTIONS.values():
        fewer, more = L.breathing(d, 0), L.breathing(d, 1)
        assert 0.0 < more <= fewer < 1.0
    text = L.report()
    assert text.count("Grid and text checks: pass") == len(L.DIRECTIONS)
