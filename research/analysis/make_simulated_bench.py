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
    Format: timestamp_us,rp_raw,lhr_raw  (same as the real serial CSV).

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
    5-7 cm across 2-6 MHz scenarios; the earlier 25 ppm value was a 10 MHz
    upper-limit case. The planted Rp bump here (24 counts of ~55,650, about
    430 ppm) is far larger, so these files are OPTIMISTIC on purpose: they test
    that the pipeline can find a signal, not whether MagPerf can. Do not read
    the simulated SNR or classifier scores as a prediction.

Run
    python research/analysis/make_simulated_bench.py
"""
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


def main():
    rng = np.random.default_rng(20261206)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    count = 0
    for d in DISTANCES_CM:
        for shield in ("off", "on"):
            for condition in ("open", "clot"):
                for r in range(1, REPEATS + 1):
                    t_us, rp, lhr = make_run(rng, d, shield, condition)
                    name = f"SIMULATED-2026-12-06-test-X-{d}cm-shield-{shield}-{condition}-r{r}.csv"
                    with open(OUT_DIR / name, "w", newline="") as f:
                        f.write("timestamp_us,rp_raw,lhr_raw\n")
                        for a, b, c in zip(t_us, rp, lhr):
                            f.write(f"{a},{b},{c}\n")
                    count += 1
    print(f"Wrote {count} SIMULATED files to {OUT_DIR}")


if __name__ == "__main__":
    main()
