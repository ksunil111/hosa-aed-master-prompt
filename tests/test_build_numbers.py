"""Tests for scripts/build_numbers.py (M-28): schema, display-vs-value rounding, stamping, staleness."""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import build_numbers as bn  # noqa: E402


def good(**over):
    e = {"id": "twin.auc.primary.3cm", "value": 0.913, "unit": "AUC", "display": "0.91",
         "evidence": "SIMULATED", "source": "scripts/build_numbers.py::validate",
         "generated_at": "2026-12-09T00:00:00Z", "commit": "abc1234"}
    e.update(over)
    return e


def problems(*entries):
    return bn.validate({"numbers": list(entries)})


def test_valid_entry_passes():
    assert problems(good()) == []
    assert problems(good(n=200, ci95=[0.88, 0.94], note="stress cohort")) == []


@pytest.mark.parametrize("key", bn.REQUIRED)
def test_missing_required_field_fails(key):
    e = good()
    del e[key]
    assert any("missing" in p and key in p for p in problems(e))


@pytest.mark.parametrize("over, needle", [
    ({"evidence": "DERIVED"}, "evidence"),
    ({"evidence": "measured"}, "evidence"),
    ({"id": "Twin AUC"}, "lowercase dotted"),
    ({"id": "twin"}, "lowercase dotted"),
    ({"value": "0.91"}, "finite number"),
    ({"value": float("nan")}, "finite number"),
    ({"value": [0.9, 0.8], "display": "0.9-0.8"}, "low <= high"),
    ({"n": 0}, "positive integer"),
    ({"ci95": [0.95, 0.99]}, "outside its ci95"),
    ({"source": "research/ml/does_not_exist.py::f"}, "does not exist"),
    ({"surprise": 1}, "unknown field"),
])
def test_bad_fields_fail(over, needle):
    assert any(needle in p for p in problems(good(**over))), problems(good(**over))


def test_duplicate_ids_fail():
    assert any("duplicate" in p for p in problems(good(), good()))


@pytest.mark.parametrize("value, display", [
    (0.913, "0.91"), (382554.12, "382,554.1"), (6820.84, "6,821"), (-46.62, "-46.6"),
    (-46.62, "−46.6"), (99.912, "99.9"), (3.316e-07, "3.3e-07"), ([4.94355, 14.8306], "4.94–14.83"),
    ([4.94355, 14.8306], "4.94-14.83"), (2000, "n = 2,000"),
])
def test_display_that_rounds_from_value_passes(value, display):
    assert problems(good(value=value, display=display)) == []


@pytest.mark.parametrize("value, display, needle", [
    (0.913, "0.93", "does not round"),          # typo / invented digit
    (1999.0, "2,000", "does not round"),        # rounded too far for the digits shown
    (382554.12, "382,555.1", "does not round"),
    (46.62, "-46.6", "does not round"),         # sign flipped
    (0.913, "AUC", "shows 0 number"),           # display hides the value
    (0.913, "0.91 (95% CI 0.88-0.94)", "shows 4 number"),  # extra numbers must be their own entries
    ([4.94, 14.83], "4.94", "shows 1 number"),
])
def test_display_that_does_not_match_value_fails(value, display, needle):
    assert any(needle in p for p in problems(good(value=value, display=display)))


def test_top_level_shape():
    assert bn.validate([]) and bn.validate({"numbers": {}})
    assert bn.validate({"numbers": []}) == []


def test_real_build_is_valid_and_deterministic():
    first, second = bn.build_entries(), bn.build_entries()
    assert first == second
    stamped = bn.stamp(first, [], "2026-12-09T00:00:00Z", "abc1234")
    assert bn.validate({"numbers": stamped}) == []
    ids = {e["id"] for e in first}
    assert {"bench.onboard.lhr.baseline_sd", "model.signal.rp_ppm_per_beat.3cm",
            "model.shield.metal.blocked_min_pct"} <= ids
    by_id = {e["id"]: e for e in first}
    # End-to-end: the five 2026-10-24 baseline LHR readings in PROJECT.md s.6 average 382,554.12.
    assert by_id["bench.onboard.lhr.baseline_mean"]["value"] == pytest.approx(382554.12)
    assert by_id["bench.onboard.lhr.baseline_mean"]["n"] == 5
    assert all(e["evidence"] in ("MEASURED", "MODELED", "PUBLIC DATA") for e in first)
    # "blocks at least" must never be rounded up past the real value
    metal = by_id["model.shield.metal.blocked_min_pct"]
    assert float(metal["display"]) <= metal["value"]


def test_stamp_keeps_old_stamps_only_when_content_unchanged():
    e = {k: v for k, v in good().items() if k not in bn.STAMP_FIELDS}
    old = [good(generated_at="2026-12-01T00:00:00Z", commit="old0000")]
    same = bn.stamp([e], old, "2026-12-09T09:09:09Z", "new1111")[0]
    assert (same["generated_at"], same["commit"]) == ("2026-12-01T00:00:00Z", "old0000")
    changed = bn.stamp([{**e, "value": 0.914}], old, "2026-12-09T09:09:09Z", "new1111")[0]
    assert (changed["generated_at"], changed["commit"]) == ("2026-12-09T09:09:09Z", "new1111")


def test_stale_report():
    e = {k: v for k, v in good().items() if k not in bn.STAMP_FIELDS}
    assert bn.stale_report([e], [good()]) == []
    assert bn.stale_report([e], []) == ["missing from NUMBERS.json: twin.auc.primary.3cm"]
    assert bn.stale_report([], [good()]) == ["no producer makes: twin.auc.primary.3cm"]
    assert bn.stale_report([{**e, "display": "0.9"}], [good()]) == ["out of date: twin.auc.primary.3cm"]


def test_main_writes_then_check_passes_then_detects_hand_edit(tmp_path, capsys):
    out = tmp_path / "NUMBERS.json"
    assert bn.main(["--check", "--out", str(out)]) == 1          # no file yet = stale
    assert bn.main(["--out", str(out)]) == 0
    text = out.read_text(encoding="utf-8")
    assert bn.main(["--out", str(out)]) == 0
    assert out.read_text(encoding="utf-8") == text               # rebuild is byte-identical
    assert bn.main(["--check", "--out", str(out)]) == 0
    doc = json.loads(text)
    doc["numbers"][0]["display"] = "123"                         # a hand edit
    out.write_text(json.dumps(doc), encoding="utf-8")
    capsys.readouterr()
    assert bn.main(["--check", "--out", str(out)]) == 1
    assert "FAIL" in capsys.readouterr().out


def test_committed_numbers_file_is_up_to_date():
    assert bn.main(["--check"]) == 0


# ---------------------------------------------------------------- follow-ups to #196 (PUBLIC DATA, nearby baselines)
CDC_URL = "https://www.cdc.gov/blood-clots/data-research/facts-stats/index.html"


def test_citation_source_only_allowed_for_public_data():
    cite = "CDC-VTE-FACTS-2025 " + CDC_URL
    assert problems(good(evidence="PUBLIC DATA", source=cite)) == []
    assert any("path::function" in p for p in problems(good(evidence="MEASURED", source=cite)))
    assert any("needs a URL" in p for p in problems(good(evidence="PUBLIC DATA", source="CDC-VTE-FACTS-2025")))


def test_public_numbers_match_their_verbatim_quotes():
    by_id = {e["id"]: e for e in bn.build_entries()}
    assert by_id["community.us.vte_affected_per_year_max"]["value"] == 900000
    assert by_id["community.us.vte_deaths_per_year"]["value"] == [60000, 100000]
    assert by_id["community.hillsborough.pop.2023"]["value"] == 1489634
    assert by_id["community.hillsborough.pop.2023"]["display"] == "1,489,634"
    assert all(by_id[i]["evidence"] == "PUBLIC DATA" for i in by_id if i.startswith("community."))


def test_public_row_whose_display_is_not_in_its_quote_is_refused(tmp_path, monkeypatch):
    table = tmp_path / "PUBLIC-NUMBERS.csv"
    header = "id,value_low,value_high,unit,display,source_key,url,accessed,quote\n"
    row = 'community.us.x,950000,,people,"950,000",K,https://example.org,2026-12-09,"Up to 900,000 people."\n'
    table.write_text(header + row, encoding="utf-8")
    monkeypatch.setattr(bn, "PUBLIC_TABLE", table)
    with pytest.raises(ValueError, match="not in its source quote"):
        bn.public_table()


def _public_table_with(tmp_path, monkeypatch, display, quote, scope="One test cohort"):
    table = tmp_path / "PUBLIC-NUMBERS.csv"
    header = "id,value_low,value_high,unit,display,source_key,url,accessed,scope,quote\n"
    value = display.replace(",", "")
    row = f'community.x.y,{value},,%,"{display}",K,https://example.org,2026-12-09,"{scope}","{quote}"\n'
    table.write_text(header + row, encoding="utf-8")
    monkeypatch.setattr(bn, "PUBLIC_TABLE", table)
    return bn.public_table


@pytest.mark.parametrize("display, quote", [
    ("11.0", "in 31 of the 283 (110%) who did not"),     # same digits, different number
    ("11.0", "in 31 of the 283 (11.05%) who did not"),   # longer decimal
    ("0.3", "two of the 711 (10.3%) low-risk patients"),  # digit before the match
    ("000", "Up to 900,000 people"),                      # a fragment of a bigger number
])
def test_public_quote_check_needs_the_exact_number(tmp_path, monkeypatch, display, quote):
    with pytest.raises(ValueError, match="not in its source quote"):
        _public_table_with(tmp_path, monkeypatch, display, quote)()


def test_public_row_without_scope_is_refused(tmp_path, monkeypatch):
    build = _public_table_with(tmp_path, monkeypatch, "11.0", "in 31 of the 283 (11.0%) who did not", scope="")
    with pytest.raises(ValueError, match="scope is empty"):
        build()


def test_hospital_vte_ranges_carry_their_scope():
    """M-40: cohort rates are VTE (DVT or PE), from one cohort or trial, never a US or Florida PE rate."""
    by_id = {e["id"]: e for e in bn.build_entries()}
    padua = "community.hospital.medical.vte_90d_"
    assert by_id[padua + "high_risk_no_prophylaxis_pct"]["value"] == 11
    assert by_id[padua + "high_risk_no_prophylaxis_pct"]["display"] == "11.0"
    assert by_id[padua + "high_risk_with_prophylaxis_pct"]["value"] == 2.2
    assert by_id[padua + "low_risk_pct"]["value"] == 0.3
    assert by_id["community.hospital.medical.vte_14d_placebo_pct"]["value"] == 14.9
    for i, e in by_id.items():
        if i.startswith("community.hospital."):
            assert "not PE alone" in e["note"] and "pubmed.ncbi.nlm.nih.gov" in e["source"]
    assert by_id["community.us.vte_deaths_per_year"]["note"].startswith("National estimate")


def test_nearby_baseline_shifts_match_the_team_spreadsheet():
    """The team spreadsheet and PROJECT.md quote -50.2 and -90.75 ('dLHR vs nearby baselines')."""
    by_id = {e["id"]: e for e in bn.build_entries()}
    assert by_id["bench.onboard.lhr.shift_2cm_nearby"]["value"] == pytest.approx(-50.2)
    assert by_id["bench.onboard.lhr.shift_1cm_nearby"]["value"] == pytest.approx(-90.75)
    assert "all 5 baselines" in by_id["bench.onboard.lhr.shift_2cm"]["note"]
    assert "bracketing" in by_id["bench.onboard.lhr.shift_2cm_nearby"]["note"]
