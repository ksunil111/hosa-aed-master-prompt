"""Synthetic metal-disc checks for the preregistered Test 0b gate."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "analysis"))
import benchlib as bl
import stem_controls as sc


def simulated_control(freq=1, seconds=34, inverted=False):
    rng = np.random.default_rng(46)
    t = np.arange(seconds * 100) / 100
    wave = 10 * np.cos(2 * np.pi * freq * t)
    if inverted:
        wave[len(wave) // 2:] *= -1
    return bl.Run(Path("SIMULATED.csv"), "SIMULATED", True, "0B", 3, "off",
                  None, 1, 100, t, {"rp": wave + rng.normal(size=len(t)),
                                     "lhr": -8 * np.cos(2 * np.pi * freq * t) + rng.normal(size=len(t))})


@pytest.mark.parametrize("freq,seconds,inverted,count,expected", [
    (1, 34, False, 34, "pass"), (1.4, 34, False, 34, "fail"),
    (1, 34, True, 34, "fail"), (1, 29, False, 34, "short"),
    (1, 34, False, 28, "short"), (1, 34, False, None, "undocumented beat count"),
])
def test_registered_control_checks(freq, seconds, inverted, count, expected):
    result, waves = sc.evaluate_control(simulated_control(freq, seconds, inverted), 1, count)
    assert result["status"] == expected
    if expected == "pass":
        assert result["half_wave_r"] >= 0.8 and result["freq_snr"] >= 5
        assert waves.shape == (2, 25)
    if inverted:
        assert result["half_wave_r"] < 0.8


def test_one_percent_servo_error_uses_measured_rate_for_repeatability():
    result, waves = sc.evaluate_control(simulated_control(freq=1.01), 1, 34)
    assert result["status"] == "pass"
    assert result["fft_tolerance_hz"] >= abs(result["rp_peak_hz"] - 1)
    assert result["half_wave_r"] >= 0.8
    assert waves.shape == (2, 25)


def test_step2_markers_set_repeatability_rate():
    run = simulated_control(freq=1.01)
    run.beat_hz_marker = 1.01
    assert sc.measured_repeatability_rate(run, run.data["rp"], 1, 0.03) == 1.01


def test_log_roles_and_control_order(tmp_path):
    names = [f"SIMULATED-test-0B-r{i}.csv" for i in range(4)]
    rows = [(n, "A", "start", 1, 34) for n in names[:3]]
    rows.append(("SIMULATED-test-2-3cm-shield-off-open-r1.csv", "A", "saline", 1, ""))
    rows.append((names[3], "A", "end", 1, 34))
    manifest = tmp_path / "sessions.tsv"
    pd.DataFrame(rows, columns=["file", "session", "role", "servo_hz", "servo_beats"]).to_csv(
        manifest, sep="\t", index=False)
    log = sc.read_manifest(manifest, True)
    runs = {Path(n).stem: simulated_control() for n in names}
    for key, run in runs.items():
        run.name = key
    table, waves = sc.evaluate_sessions(log, runs)
    assert table.session_status.eq("pass").all()
    assert len(waves) == 4
    sc.save_controls(table, waves, tmp_path / "results", tmp_path / "figs", True)
    assert len(list((tmp_path / "figs").glob("SIMULATED*.png"))) == 4
    with pytest.raises(ValueError, match="evidence label"):
        sc.read_manifest(manifest, False)
    log.loc[0, "role"] = "saline"
    log.to_csv(manifest, sep="\t", index=False)
    with pytest.raises(ValueError, match="does not match"):
        sc.read_manifest(manifest, True)


def test_excluded_rows_do_not_receive_a_session_verdict():
    rows = pd.DataFrame([{"file": "SIMULATED-test-2-3cm-shield-off-open-r1.csv",
                          "session": "A", "role": "exclude", "servo_hz": "1"}])
    table, _ = sc.evaluate_sessions(rows, {})
    assert table.session_status.item() == "excluded"


@pytest.mark.parametrize("pattern,expected", [
    ("sssxE", "setup drift"), ("Fssxe", "setup or pipeline failure"),
    ("ssxe", "incomplete session"), ("sssxe", "pass"), ("sssxeT", "pass"),
    ("sTssxe", "pass"), ("esssx", "incomplete session"), ("sssxx", "incomplete session"),
    ("sssxeE", "incomplete session"), ("sssxeu", "incomplete session"),
])
def test_no_result_from_failed_incomplete_or_unbracketed_session(pattern, expected):
    events = {"s": ("start", "pass"), "e": ("end", "pass"), "x": ("saline", "study run"),
              "E": ("end", "fail"), "F": ("start", "fail"), "T": ("end", "short"),
              "u": ("end", "undocumented beat count")}
    rows = pd.DataFrame([events[c] for c in pattern], columns=["role", "status"])
    assert sc.session_status(rows) == expected


def test_marker_count_takes_precedence_over_manual_count():
    run = simulated_control()
    run.qc["servo_beats"] = 28
    assert sc.evaluate_control(run, 1, 99)[0]["status"] == "short"

