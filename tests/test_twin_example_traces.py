"""Pinned findings from the twin's example traces (example_traces.py, M-14 part 4). SIMULATED.

These are not "the twin is right" tests. They pin three properties of the current twin at its default
assumptions, so that a change to any of them is deliberate and shows up in review:
1. The lost pulse leaves its largest per-MHz mark on its own coil and nothing before onset.
2. BCG body motion, not the lung blood pulse, fills the heartbeat band.
3. The middle coil sees the left lung about as strongly (in relative terms) as the left coil does,
   so normalizing the left coil by the middle coil cancels the loss (PREREG feature 1 / H6).
4 mm voxels for speed.
"""
import sys
from pathlib import Path

import numpy as np
import pytest

TWIN_DIR = Path(__file__).resolve().parent.parent / "research" / "ml" / "twin"
sys.path.insert(0, str(TWIN_DIR))
import example_traces as E  # noqa: E402
import signals as S  # noqa: E402
from phantom import BackGeometry, build_phantom  # noqa: E402


@pytest.fixture(scope="module")
def setup():
    ph = build_phantom(BackGeometry(voxel_m=0.004, supersample=2))
    return ph, S.coil_weights(ph)


def test_loss_signal_starts_at_onset_and_is_largest_per_mhz_on_its_own_side(setup):
    ph, w = setup
    normal, lost, onset = E.example_pair(ph, w, duration_s=60.0, seed=4)
    before, after = normal.t < onset, normal.t > onset + 1
    amp = {}
    for c in E.SHOWN:
        d = lost.clean_rp_frac[c] - normal.clean_rp_frac[c]
        assert np.all(d[before] == 0.0)
        assert np.all(d[after] >= 0.0)  # less blood -> less loss -> Rp up
        amp[c] = np.ptp(d[after]) / w[c].frequency_hz
    assert amp["left"] > 2 * amp["right"]
    assert amp["middle"] > 0.5 * amp["left"]  # the middle coil is not lung-free


def test_bcg_not_the_lung_pulse_fills_the_beat_band(setup):
    ph, w = setup
    rows = {r["source"]: r for r in E.budget(ph, w, duration_s=60.0)}
    for c in E.SHOWN:
        assert rows["BCG body motion"][c] > 5 * rows["lung blood pulse"][c]
        assert rows["all sources"][c] > rows["BCG body motion"][c]


def test_middle_reference_cancels_the_loss_but_contralateral_does_not(setup):
    ph, w = setup
    d = E.loss_response(ph, w, coupling=S.CouplingParams(), duration_s=80.0)
    assert d["left"] < 0
    assert abs(d["left"] - d["middle"]) < 0.25 * abs(d["left"])
    assert abs(d["left"] - d["right"]) > 0.4 * abs(d["left"])
    q = E.loss_response(ph, w, coupling=E.quiet_coupling(), duration_s=80.0)
    assert q["left"] < -20 and q["left"] < q["middle"] < q["right"] < 0
