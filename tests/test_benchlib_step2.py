"""Tests for loading Step 2 firmware logs in research/analysis/benchlib.py (SIMULATED data only)."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "research" / "analysis"))
import benchlib as bl  # noqa: E402
import make_simulated_bench as msb  # noqa: E402


def write_step2(tmp_path, name="SIMULATED-test-X-3cm-shield-off-open-r1.csv", seed=1):
    lines = msb.make_step2_run(np.random.default_rng(seed), 3, "off", "open")
    path = tmp_path / name
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def test_unwrap_micros_rollover():
    u32 = 2 ** 32
    t = np.array([u32 - 20_000, u32 - 10_000, 0, 10_000], dtype=float)
    out = bl.unwrap_micros(t)
    assert np.all(np.diff(out) == 10_000)


def test_step2_loads_as_l_data_with_markers(tmp_path):
    run = bl.load_run(write_step2(tmp_path))
    assert run.fmt == "step2"
    assert run.freq_label == "L_DATA"            # never called LHR
    assert run.beat_hz_marker == pytest.approx(1.0, abs=1e-3)   # 60 bpm firmware setting
    assert run.fs == pytest.approx(100.0, rel=0.01)
    assert run.qc["rows_osc_fail"] == 3          # the 3 planted dropouts are counted
    assert run.qc["notes"] == ["SIMULATED note line in the middle of a run"]
    assert run.qc["header_bpm"] == "60"
    assert run.qc["temp_drift_c_per_min"] == pytest.approx(0.05, abs=0.02)
    assert np.all(run.data["lhr"] > 0)           # osc_ok = 0 zeros were removed
    assert (run.distance_cm, run.shield, run.condition, run.repeat) == (3.0, "off", "open", 1)


def test_step2_beat_count_ignores_partial_last_cycle(tmp_path):
    source = write_step2(tmp_path)
    raw = pd.read_csv(source, comment="#")
    raw = raw[raw.t_us <= raw.t_us.iloc[0] + 29_500_000]
    path = tmp_path / "SIMULATED-test-X-3cm-shield-off-open-r2.csv"
    raw.to_csv(path, index=False)
    run = bl.load_run(path)
    assert run.qc["servo_beats"] == 28


def test_step2_trimmed_to_first_beat_so_phase_lines_up(tmp_path):
    run = bl.load_run(write_step2(tmp_path))
    # Firmware's first beat is 1 s after start, so about 1 s of data is trimmed.
    assert run.t[-1] == pytest.approx(msb.DURATION_S - msb.STEP2_FIRST_BEAT_S, abs=0.05)
    res = bl.analyze_channel(run, "lhr", run.beat_hz_marker)
    # The planted beat peaks at phase 0.20 (make_simulated_bench.beat_shape).
    peak_phase = np.argmax(res.template) / len(res.template)
    assert peak_phase == pytest.approx(0.20, abs=0.08)
    assert res.snr > 3


def test_serial_monitor_boot_text_is_skipped(tmp_path):
    path = write_step2(tmp_path)
    text = path.read_text(encoding="utf-8")
    path.write_text("ets Jun  8 2016 00:22:57\nrst:0x1 (POWERON_RESET),boot:0x13\n" + text,
                    encoding="utf-8")
    run = bl.load_run(path)
    assert run.fmt == "step2" and len(run.t) > 2000


def test_daq_format_still_loads(tmp_path):
    t_us, rp, lhr = msb.make_run(np.random.default_rng(2), 5, "on", "clot")
    path = tmp_path / "SIMULATED-test-X-5cm-shield-on-clot-r2.csv"
    path.write_text("timestamp_us,rp_raw,lhr_raw\n"
                    + "".join(f"{a},{b},{c}\n" for a, b, c in zip(t_us, rp, lhr)), encoding="utf-8")
    run = bl.load_run(path)
    assert run.fmt == "daq" and run.freq_label == "LHR" and run.beat_hz_marker is None


def test_unknown_columns_rejected(tmp_path):
    path = tmp_path / "bad.csv"
    path.write_text("a,b,c\n1,2,3\n", encoding="utf-8")
    with pytest.raises(ValueError):
        bl.load_run(path)
