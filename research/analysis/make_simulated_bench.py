"""
make_simulated_bench.py - build SIMULATED bench CSVs to test the analysis pipeline.

THIS DATA IS FAKE. It exists only so we can check that `bench_analysis.py` works
before real external-coil data arrives. Every file is named `SIMULATED-*.csv` and
every figure made from it is stamped "SIMULATED". Never report these numbers as results.

Question it answers
    "Does the analysis pipeline run end to end and recover a signal we planted on purpose?"

Inputs
    None (all settings are constants at the top of this file).

Outputs
    data/bench/SIMULATED-2026-12-06-test-X-<3|5|7>cm-shield-<on|off>-<open|clot>-r<1|2>.csv
    Format: timestamp_us,rp_raw,lhr_raw  (DAQ app format).
    With --format step2 --out <folder>: the same runs in the Step 2 firmware serial
    format (inputs/2026-10-17-firmware-MagPerfStep2.ino): "# ..." header, then
    t_us,rp_raw,l_raw,osc_ok,temp_c,servo_deg,beat_n,beat_t_us at 100 Hz, 60 bpm.
    These files also contain the messy parts of a real log on purpose: a "# note:"
    line, a few osc_ok = 0 rows, a slow temperature rise and a micros() start value
    that is not 0, so the loader is tested against them.

Plain-language explanation
    We fake what the LDC1101 might print. Each sample is:
        baseline + slow drift + heartbeat-shaped bump + random noise.
    - The noise sizes come from our real onboard-coil test (PROJECT.md section 6):
      LHR noise about 9 counts, Rp noise about 380 counts with drift.
    - The heartbeat bump is made up (ASSUMPTION). It gets smaller with distance
      (falls off like 1/distance^3, a common rule for a small coil's field),
      and a "clot" makes the bump 70% smaller because the bypass sends flow
      around the vessel under the coil.
    - A metal shield is ASSUMED to cut random noise and remove 60 Hz mains hum.
    All of these are placeholders. The updated physics estimate gives a
    per-beat eddy signal of about 5-15 ppm of Rp at 3 cm and under 2 ppm at
    5-7 cm across 2-6 MHz scenarios. The planted Rp bump here (24 counts of ~55,650, about
    430 ppm) is far larger, so these files are OPTIMISTIC on purpose: they test
    that the pipeline can find a signal, not whether MagPerf can. Do not read
    the simulated SNR or classifier scores as a prediction.

Run
    python research/analysis/make_simulated_bench.py
    python research/analysis/make_simulated_bench.py --format step2 --out <folder>
"""
import argparse
import csv
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "data" / "bench"

# ---------------- sampling (ASSUMPTION: real rate not known yet) ----------------
FS_HZ = 50.0            # samples per second
DURATION_S = 30.0       # seconds per run
BEAT_HZ = 1.2           # servo "heart rate" (72 beats per minute)
REPEATS = 2             # runs per condition

# ---------------- noise (from PROJECT.md section 6, onboard coil) ----------------
LHR_BASE, RP_BASE = 382550.0, 55650.0
LHR_NOISE = {"off": 9.0, "on": 5.0}      # counts; "on" value is an ASSUMPTION
RP_WHITE_NOISE = 60.0                    # counts, ASSUMPTION (fast part of Rp noise)
RP_WALK_STEP = 25.0                      # counts per sample random walk -> ~380 counts drift
LHR_DRIFT_PER_MIN = 4.0                  # counts/min slow drift, ASSUMPTION
HUM_COUNTS = {"off": 4.0, "on": 0.0}     # 60 Hz mains pickup, ASSUMPTION

# ---------------- signal (ALL ASSUMPTIONS, replace after #24) ----------------
LHR_PULSE_AT_3CM = 12.0                  # counts, open vessel, peak of beat bump
RP_PULSE_RATIO = 2.0                     # Rp bump = 2 x LHR bump (still buried in Rp noise)
CLOT_FACTOR = 0.3                        # clot keeps 30% of the pulsatile signal
DISTANCES_CM = [3, 5, 7]


def beat_shape(phase):
    """One heartbeat shape, peak = 1: a fast main bump plus a smaller second bump."""
    main = np.exp(-((phase - 0.20) / 0.08) ** 2)
    second = 0.4 * np.exp(-((phase - 0.45) / 0.10) ** 2)
    return main + second


def make_run(rng, distance_cm, shield, condition):
    n = int(FS_HZ * DURATION_S)
    t = np.arange(n) / FS_HZ
    # Small timing jitter, like a real serial logger.
    t_us = np.round(t * 1e6 + rng.normal(0, 200, n)).astype(np.int64)
    t_us = np.maximum.accumulate(t_us)

    amp = LHR_PULSE_AT_3CM * (3.0 / distance_cm) ** 3
    if condition == "clot":
        amp *= CLOT_FACTOR
    pulse = beat_shape((t * BEAT_HZ + rng.uniform()) % 1.0)

    hum = HUM_COUNTS[shield] * np.sin(2 * np.pi * 60.0 * t + rng.uniform(0, 2 * np.pi))
    # LHR: more saline under the coil -> more eddy currents -> LOWER inductance -> HIGHER
    # resonant frequency -> HIGHER LHR. (The LHR DROP in the hand test is a different effect:
    # capacitive coupling to the hand, not eddy currents. See review on PR #25.)
    # The sign does not change the analysis: the lock-in uses the size |amplitude| only.
    lhr = (LHR_BASE + rng.normal(0, 20)
           + LHR_DRIFT_PER_MIN * t / 60.0
           + amp * pulse
           + hum
           + rng.normal(0, LHR_NOISE[shield], n))
    # Rp: eddy currents add loss, so the coil's parallel resistance Rp goes DOWN. Whether the
    # rp_raw count goes up or down with Rp depends on the LDC1101 RP_DATA conversion; check
    # the datasheet before reading meaning into the sign. Placeholder sign; |amplitude| only.
    rp = (RP_BASE + rng.normal(0, 200)
          + np.cumsum(rng.normal(0, RP_WALK_STEP, n))
          - RP_PULSE_RATIO * amp * pulse
          + rng.normal(0, RP_WHITE_NOISE, n))
    return t_us, np.round(rp, 1), np.round(lhr, 1)


# ---------------- Step 2 firmware format (ALL ASSUMPTIONS except the firmware constants) ----------
STEP2_FS_HZ = 100.0        # SAMPLE_HZ in the Step 2 firmware
STEP2_BPM = 60             # BEAT_BPM in the Step 2 firmware
STEP2_PUSH_S = 0.150       # PUSH_MS in the Step 2 firmware
STEP2_FIRST_BEAT_S = 1.0   # firmware: nextBeatMs = millis() + 1000
L_BASE = 30000.0           # 16-bit L_DATA level, ASSUMPTION (real value unknown)
L_NOISE = {"off": 2.0, "on": 1.5}   # counts, ASSUMPTION
L_PULSE_AT_3CM = 4.0       # counts, ASSUMPTION (planted so the pipeline has something to find)


def make_step2_run(rng, distance_cm, shield, condition):
    """One SIMULATED run as the Step 2 firmware would print it (list of text lines)."""
    n = int(STEP2_FS_HZ * DURATION_S)
    t = np.arange(n) / STEP2_FS_HZ
    t0_us = int(rng.integers(2_000_000, 9_000_000))          # micros() at the first sample
    t_us = t0_us + np.round(t * 1e6 + rng.normal(0, 150, n)).astype(np.int64)
    t_us = np.maximum.accumulate(t_us)
    period = 60.0 / STEP2_BPM
    since_first = t - STEP2_FIRST_BEAT_S
    beat_n = np.where(since_first >= 0, np.floor(since_first / period) + 1, 0).astype(int)
    beat_start_s = STEP2_FIRST_BEAT_S + (beat_n - 1) * period
    beat_t_us = np.where(beat_n > 0, t0_us + np.round(beat_start_s * 1e6), 0).astype(np.int64)
    servo_deg = np.where((beat_n > 0) & (t - beat_start_s < STEP2_PUSH_S), 60, 0)
    phase = np.where(beat_n > 0, (since_first / period) % 1.0, 0.0)

    amp = L_PULSE_AT_3CM * (3.0 / distance_cm) ** 3 * (CLOT_FACTOR if condition == "clot" else 1.0)
    pulse = np.where(beat_n > 0, beat_shape(phase), 0.0)
    l_raw = np.round(L_BASE + rng.normal(0, 5) + amp * pulse + rng.normal(0, L_NOISE[shield], n))
    rp_raw = np.round(RP_BASE + rng.normal(0, 200) + np.cumsum(rng.normal(0, RP_WALK_STEP, n))
                      - RP_PULSE_RATIO * 6 * amp * pulse + rng.normal(0, RP_WHITE_NOISE, n))
    temp_c = 22.0 + 0.05 * t / 60.0 + rng.normal(0, 0.02, n)   # slow warm-up, ASSUMPTION
    osc_ok = np.ones(n, dtype=int)
    osc_ok[rng.choice(n, 3, replace=False)] = 0                 # a few dropouts
    l_raw[osc_ok == 0] = 0
    rp_raw[osc_ok == 0] = 0

    lines = ["# SIMULATED file: not measured data",
             "# LDC1101 chip id 0xD4 (expected 0xD4): OK",
             "# DS18B20 sensors found: 1",
             f"# sample_hz={int(STEP2_FS_HZ)} servo=on bpm={STEP2_BPM} push_deg=60",
             "t_us,rp_raw,l_raw,osc_ok,temp_c,servo_deg,beat_n,beat_t_us"]
    for i in range(n):
        if i == n // 2:
            lines.append("# note: SIMULATED note line in the middle of a run")
        lines.append(f"{t_us[i]},{int(rp_raw[i])},{int(l_raw[i])},{osc_ok[i]},{temp_c[i]:.2f},"
                     f"{servo_deg[i]},{beat_n[i]},{beat_t_us[i]}")
    return lines


def make_stem_sessions(out_dir):
    """Plant passing metal controls and balanced saline runs to exercise the session workflow.
    The three sessions, planted signals and control responses are entirely SIMULATED.
    """
    rng = np.random.default_rng(63)
    records = []
    for session in ("A", "B", "C"):
        schedule = [("start", "0B", 3, "disc")] * 3
        schedule += [("saline", "2", d, c) for d in DISTANCES_CM for c in ("open", "clot")]
        schedule += [("distilled", "3a", 3, "open"), ("air", "3b", 3, "open"),
                     ("no-phantom", "0", None, "empty"), ("end", "0B", 3, "disc")]
        for i, (role, test, depth, condition) in enumerate(schedule, 1):
            dist = f"-{depth}cm" if depth else ""
            name = f"SIMULATED-{session}-test-{test}{dist}-shield-off-{condition}-r{i}.csv"
            t_us, rp, freq = make_run(rng, depth or 3, "off", condition)
            if role in ("start", "end"):
                known = np.sin(2 * np.pi * t_us / 1e6 * BEAT_HZ)
                rp = RP_BASE + 100 * known + rng.normal(size=len(known))
                freq = LHR_BASE + 50 * known + rng.normal(size=len(known))
            np.savetxt(out_dir / name, np.column_stack((t_us, rp, freq)), delimiter=",",
                       fmt=["%d", "%.4f", "%.4f"], header="timestamp_us,rp_raw,lhr_raw", comments="")
            records.append([name, session, role, BEAT_HZ, int(DURATION_S * BEAT_HZ)])
    with (out_dir / "SIMULATED-sessions.tsv").open("w", newline="") as fh:
        writer = csv.writer(fh, delimiter="\t")
        writer.writerow(["file", "session", "role", "servo_hz", "servo_beats"])
        writer.writerows(records)
    print(f"Wrote {len(records)} SIMULATED runs and session log to {out_dir}")


def main(argv=None):
    ap = argparse.ArgumentParser(description="Write SIMULATED bench CSVs (fake data for pipeline tests).")
    ap.add_argument("--format", choices=("daq", "step2"), default="daq")
    ap.add_argument("--out", default=None, help="output folder (default data/bench for daq)")
    ap.add_argument("--stem-sessions", action="store_true", help="generate the labeled H5 session example")
    args = ap.parse_args(argv)
    if args.format == "step2" and args.out is None:
        ap.error("--format step2 needs --out <folder>: one analysis folder must hold one format")
    out_dir = Path(args.out) if args.out else OUT_DIR
    rng = np.random.default_rng(20261206)
    out_dir.mkdir(parents=True, exist_ok=True)
    if args.stem_sessions:
        if args.format != "daq":
            ap.error("--stem-sessions generates DAQ-format examples")
        make_stem_sessions(out_dir)
        return
    count = 0
    for d in DISTANCES_CM:
        for shield in ("off", "on"):
            for condition in ("open", "clot"):
                for r in range(1, REPEATS + 1):
                    name = f"SIMULATED-2026-12-06-test-X-{d}cm-shield-{shield}-{condition}-r{r}.csv"
                    with open(out_dir / name, "w", newline="") as f:
                        if args.format == "step2":
                            f.write("\n".join(make_step2_run(rng, d, shield, condition)) + "\n")
                        else:
                            t_us, rp, lhr = make_run(rng, d, shield, condition)
                            f.write("timestamp_us,rp_raw,lhr_raw\n")
                            for a, b, c in zip(t_us, rp, lhr):
                                f.write(f"{a},{b},{c}\n")
                    count += 1
    print(f"Wrote {count} SIMULATED {args.format} files to {out_dir}")


if __name__ == "__main__":
    main()
