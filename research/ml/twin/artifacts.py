"""Sensor noise, drift and glitches for the twin, calibrated to what the onboard coil showed (M-14).

Plain words: a real sensor never gives a clean line. Its reading jitters from sample to sample,
wanders slowly (temperature, electronics), sometimes jumps (a cable moves), and the ESP32 board
has restarted mid-run. This module makes those imperfections as a fractional change of Rp
(dRp/Rp), the noise unit pre-registered in research/ml/PREREG.md section 1, so a detector trained
on the twin has to cope with them. Everything here is SIMULATED.

Calibration (MISSION.md 8.5): the `onboard-measured` scenario uses the onboard-coil numbers we have:
within-run noise about 9 codes (p3 report of 2026-10-23; raw CSV not in the repo, so it is quoted
as that report, STATE.md reconciliation row 1), a baseline Rp code of about 55,600 (the
2026-10-24 MEASURED rows in data/bench/onboard/), and between-run shifts of 50-400 codes. The two
external-coil scenarios are team assumptions until external-coil data exists.
Cross-check: the spreadsheet's "Rp baseline std about 378" (2026-10-24) is NOT within-run noise. Its
CSV has one value per step, so 378 is the spread between the 5 baselines taken minutes apart. That
matches the slow terms here (random walk + temperature), not the 9-code per-sample term.

Geometry-level artifacts (BCG body motion, breathing motion of the back on the mattress, posture
and lift-off changes) need the coil's depth sensitivity, so they are applied in signals.py
from M-12's map. This module supplies only the sensor-side terms and the event timing.
"""

from __future__ import annotations

from dataclasses import dataclass, replace

import numpy as np
from numpy.typing import NDArray
from scipy.signal import lfilter

FS_HZ = 100.0
RP0_CODE = 55_600.0         # onboard baseline Rp code, 2026-10-24 MEASURED rows (data/bench/onboard)
ONBOARD_WITHIN_RUN_CODES = 9.0  # p3 report 2026-10-23 (raw CSV not in repo)
PPM = 1e-6


@dataclass(frozen=True)
class NoiseScenario:
    """Sensor-side noise, all in ppm of Rp (dRp/Rp x 1e6)."""

    name: str
    white_ppm: float            # per-sample (10 ms) std
    pink_ppm: float             # std of the 1/f component over the record
    walk_ppm_per_sqrt_s: float  # random-walk drift: RMS wander after t seconds = this x sqrt(t)
    temp_ppm: float             # slow temperature term (Ornstein-Uhlenbeck), std
    temp_tau_s: float = 600.0   # its time constant
    rp0_code: float = RP0_CODE  # for quantization: 1 code = 1e6 / rp0_code ppm


SCENARIOS = {
    # 9 codes / 55,600 = 162 ppm per sample. Random walk 150 ppm/sqrt(s) gives about 3,700 ppm
    # (about 200 codes) of RMS wander in 10 min, the middle of the 50-400-code between-run shifts.
    "onboard-measured": NoiseScenario("onboard-measured", 162.0, 80.0, 150.0, 1000.0),
    # Team assumptions (MISSION.md 8.5), until external-coil data lands:
    "external-mid": NoiseScenario("external-mid", 50.0, 25.0, 30.0, 300.0),
    "external-optimistic": NoiseScenario("external-optimistic", 10.0, 5.0, 5.0, 60.0),
}


def noise_level(u: float) -> NoiseScenario:
    """Continuous noise axis for the Detectability Atlas: u = 0 is onboard-measured, u = 1 is
    external-optimistic, geometric (log-spaced) in between, so 7 equal steps of u are the 7
    log-spaced PREREG levels."""
    if not 0.0 <= u <= 1.0:
        raise ValueError("u must be in [0, 1]")
    a, b = SCENARIOS["onboard-measured"], SCENARIOS["external-optimistic"]

    def geo(x, y):
        return float(x * (y / x) ** u)

    return replace(a, name=f"level-{u:.3f}", white_ppm=geo(a.white_ppm, b.white_ppm),
                   pink_ppm=geo(a.pink_ppm, b.pink_ppm),
                   walk_ppm_per_sqrt_s=geo(a.walk_ppm_per_sqrt_s, b.walk_ppm_per_sqrt_s),
                   temp_ppm=geo(a.temp_ppm, b.temp_ppm))


def pink_noise(n: int, rng: np.random.Generator) -> NDArray[np.float64]:
    """Unit-std 1/f noise (power spectrum proportional to 1/f), by shaping white noise in frequency."""
    spectrum = np.fft.rfft(rng.standard_normal(n))
    f = np.fft.rfftfreq(n)
    f[0] = f[1] if n > 1 else 1.0
    x = np.fft.irfft(spectrum / np.sqrt(f), n)
    x -= x.mean()
    sd = x.std()
    return x / sd if sd > 0 else x


def sensor_noise(n: int, scenario: NoiseScenario, rng: np.random.Generator,
                 fs_hz: float = FS_HZ) -> NDArray[np.float64]:
    """Fractional Rp noise (dRp/Rp, not ppm) for n samples: white + 1/f + random walk + temperature."""
    dt = 1.0 / fs_hz
    white = scenario.white_ppm * rng.standard_normal(n)
    pink = scenario.pink_ppm * pink_noise(n, rng)
    walk = np.cumsum(scenario.walk_ppm_per_sqrt_s * np.sqrt(dt) * rng.standard_normal(n))
    a = np.exp(-dt / scenario.temp_tau_s)
    shocks = scenario.temp_ppm * np.sqrt(1.0 - a * a) * rng.standard_normal(n)
    start = scenario.temp_ppm * rng.standard_normal()
    # Ornstein-Uhlenbeck (AR(1)) started in its stationary state, so its std is temp_ppm throughout.
    temp, _ = lfilter([1.0], [1.0, -a], shocks, zi=[a * start])
    return (white + pink + walk + temp) * PPM


def quantize(frac: NDArray[np.float64], rp0_code: float = RP0_CODE) -> NDArray[np.float64]:
    """Round a fractional Rp change to whole sensor codes (1 code = 1 / rp0_code)."""
    return np.round(np.asarray(frac) * rp0_code) / rp0_code


@dataclass(frozen=True)
class DriftStep:
    """Hard negative: the baseline jumps (cable or coil moved). Size in codes (50-400 observed
    between runs on the onboard coil; worst case about 4,200 codes in 10 min on 2026-11-08)."""

    time_s: float
    codes: float


@dataclass(frozen=True)
class MotionBurst:
    """Hard negative: the patient moves. Band-limited bursts of `ppm` std for `duration_s`."""

    time_s: float
    duration_s: float = 10.0
    ppm: float = 5000.0


@dataclass(frozen=True)
class ResetGap:
    """ESP32 restart (two on 2026-10-30): no samples for `duration_s`, then a new baseline offset."""

    time_s: float
    duration_s: float = 5.0
    offset_codes: float = 200.0


def apply_events(frac: NDArray[np.float64], events, rng: np.random.Generator,
                 fs_hz: float = FS_HZ, rp0_code: float = RP0_CODE) -> NDArray[np.float64]:
    """Add sensor events to a fractional Rp series. Reset gaps become NaN (missing samples)."""
    out = np.array(frac, dtype=float)
    n = len(out)
    for e in sorted(events, key=lambda ev: ev.time_s):
        i = int(round(e.time_s * fs_hz))
        if i >= n:
            continue
        if isinstance(e, DriftStep):
            out[i:] += e.codes / rp0_code
        elif isinstance(e, MotionBurst):
            j = min(n, i + int(round(e.duration_s * fs_hz)))
            burst = np.convolve(rng.standard_normal(j - i + 9), np.ones(10) / 10, "valid")[: j - i]
            burst *= e.ppm * PPM / max(burst.std(), 1e-12)
            out[i:j] += burst * np.hanning(j - i)
        elif isinstance(e, ResetGap):
            j = min(n, i + int(round(e.duration_s * fs_hz)))
            out[j:] += e.offset_codes / rp0_code
            out[i:j] = np.nan
    return out


def sample_events(duration_s: float, rng: np.random.Generator, *, drift_steps_per_hour: float = 1.0,
                  motion_per_hour: float = 4.0, resets_per_hour: float = 0.5):
    """Random sensor events for one record (Poisson counts, uniform times). Rates are swept team
    assumptions (ASSUMPTIONS.md, "Artifacts (M-14)")."""
    hours = duration_s / 3600.0
    events = []
    for _ in range(rng.poisson(drift_steps_per_hour * hours)):
        events.append(DriftStep(rng.uniform(0, duration_s), rng.choice([-1, 1]) * rng.uniform(50, 400)))
    for _ in range(rng.poisson(motion_per_hour * hours)):
        events.append(MotionBurst(rng.uniform(0, duration_s), rng.uniform(3, 30), rng.uniform(1e3, 2e4)))
    for _ in range(rng.poisson(resets_per_hour * hours)):
        events.append(ResetGap(rng.uniform(0, duration_s), rng.uniform(2, 10), rng.uniform(-400, 400)))
    return sorted(events, key=lambda ev: ev.time_s)
