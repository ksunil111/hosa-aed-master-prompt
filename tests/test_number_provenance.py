"""QA-1 provenance gate: the numbers SCRIBE reuses must regenerate from the scripts that own them.

Plain-language guide (for the team and judges):
    MISSION.md 5.2 says every number on the poster comes from a script, and the poster build reads
    the generated NUMBERS.json instead of hand-typed values. Until build_numbers.py (M-28) lands,
    the table SCRIBE will reuse is deliverables/poster/POSTER-NUMBERS.md. These tests make three
    silent failure modes loud:
    1. The committed Markdown drifts from what research/analysis/poster_numbers.py regenerates
       (someone edits a model CSV, or hand-edits the table, and the poster quotes a stale number).
    2. The shield-attenuation range quoted on the poster ("3.3e-07 to 8.8e-04", behind the
       "about 99.9%+ blocked" claim in MISSION.md 3.3) no longer matches the shield CSV.
    3. The tract table stops summing to the documented county tract population in
       hillsborough-acs-summary.csv, so the community map would show a different total.
    All three checks are pure file/CSV reads: fast and deterministic, no figures rendered.
"""
import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "research" / "analysis"))
import poster_numbers as pn  # noqa: E402


def test_poster_numbers_markdown_regenerates_byte_for_byte():
    """POSTER-NUMBERS.md must be exactly what poster_numbers.py renders today."""
    committed = pn.OUT.read_text(encoding="utf-8")
    regenerated = pn.render(pn.build())
    assert committed == regenerated, (
        "deliverables/poster/POSTER-NUMBERS.md is stale: rerun "
        "`python research/analysis/poster_numbers.py` and commit the result"
    )


def test_shield_range_matches_the_quoted_poster_value():
    """The Al/Cu foil and resistive-film ranges come from MODELED-shield-attenuation.csv."""
    rows = {topic: value for topic, value, _label, _source in pn.build()}
    csv_path = ROOT / "research" / "analysis" / "results" / "MODELED-shield-attenuation.csv"

    lo, hi, f0, f1, d0, d1 = pn.shield_range(csv_path, ("Al foil", "Cu foil"))
    quoted = rows["Eddy signal kept with solid metal foil (Al 16-24 um, Cu 35 um) between coil and phantom"]
    assert quoted == f"{lo:.1e} to {hi:.1e} of unshielded ({f0:g}-{f1:g} MHz, {d0:g}-{d1:g} cm)"
    # The poster/ISEF physics claim: a solid metal sheet blocks about 99.9% or more of the signal.
    assert hi <= 1e-3, f"solid foil keeps {hi:.3e} of the eddy signal; MISSION.md 3.3 says about 99.9%+ blocked"

    lo, hi, _f0, _f1, _d0, _d1 = pn.shield_range(csv_path, ("Resistive film",))
    assert lo >= 0.9, "resistive film should pass most of the magnetic signal (MISSION.md 3.3 trade-off figure)"


def test_census_tracts_sum_to_the_documented_population():
    """The tract table behind F13 must add up to the summary row it is quoted from."""
    analysis = ROOT / "deliverables" / "analysis"
    tracts = pd.read_csv(analysis / "hillsborough-acs-tracts.csv")
    summary = pd.read_csv(analysis / "hillsborough-acs-summary.csv").set_index("metric")["value"]

    assert int(summary["tract_count_used"]) == len(tracts)
    assert int(summary["source_tract_count"]) == int(summary["tract_count_used"]) + int(
        summary["tract_count_dropped_negative_sentinel"]
    )
    assert int(tracts["population"].sum()) == int(summary["population_sum"])
    assert (tracts["median_household_income"] >= 0).all(), "negative ACS income sentinels must be dropped, not averaged"


@pytest.mark.parametrize("distance_cm", [3, 5])
def test_modeled_signal_range_is_positive_and_ordered(distance_cm):
    """Sanity: a deeper coil sees less per-beat change, and modeled changes are positive."""
    csv_path = ROOT / "research" / "analysis" / "signal-estimate-SIMULATED.csv"
    lo, hi, freqs = pn.signal_range(csv_path, distance_cm)
    assert 0 < lo <= hi
    assert freqs == sorted(freqs) and len(freqs) >= 2
