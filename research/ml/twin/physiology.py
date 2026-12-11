"""Heartbeat and breathing drivers for the twin, and the events the ML must find or ignore (M-14).

Plain words: the pad listens for a tiny wiggle that each heartbeat adds to the blood inside the
lungs, on top of a much bigger slow wave from breathing. This module makes those two rhythms for
one virtual patient at 100 samples per second, and turns them into "how much air and how much
extra blood is in each lung region right now". tissue.py and phantom.py turn those fractions into
conductivity, and the coil model turns conductivity into the sensor signal.

What it makes (everything is SIMULATED; every number is a team assumption with a range, listed in
research/ml/twin/ASSUMPTIONS.md, "Physiology (M-14)"):
- Beat times with heart-rate variability (slow random wander plus respiratory sinus arrhythmia:
  the heart speeds up a little on each breath in). This is the parametric fallback of MISSION.md
  8.4. Real beat times from a public dataset (M-13) can be passed in instead.
- Breath cycles with irregular length and depth, occasional sighs (deep breaths) and apneas
  (pauses).
- Per lung region: the air fraction (breathing) and the extra-blood fraction (heartbeat pulse).
- A systemic pulse (later than the lung pulse) for the chest-wall blood that also pulses with
  every beat. It is a confound, not lung signal (see the M-11 notes in ASSUMPTIONS.md).
- Events: the perfusion loss (the "PE" class: one region's pulse is multiplied by 1 - s, breathing
  unchanged) and two physiological hard negatives (global low cardiac output: every region drops
  together; a breathing pattern change). Motion, posture, drift and lift-off look-alikes belong to
  artifacts.py.

Design rule: events never draw random numbers. So a perfusion loss with s = 0 gives exactly the
same output as a normal record with the same seed (MISSION.md 8.8 item 5, the null check).
"""

from __future__ import annotations

from dataclasses import dataclass, field, replace
from typing import Sequence

import numpy as np
from numpy.typing import NDArray

FS_HZ = 100.0
# Same names as phantom.py (M-11 part 2); a test keeps them equal once both are on main.
LUNG_REGIONS = ("lung_left_upper", "lung_left_lower", "lung_right_upper", "lung_right_lower")
SEVERITIES = (0.25, 0.50, 0.75, 1.00)  # MISSION.md 8.4


@dataclass(frozen=True)
class PhysiologyParams:
    """One virtual patient's rhythm settings. Defaults are mid-range team assumptions."""

    hr_bpm: float = 75.0            # 50-120 (MISSION.md 8.4)
    hrv_sd_s: float = 0.04          # SD of beat-to-beat interval wander, 0.02-0.08 s
    hrv_ar: float = 0.9             # AR(1) memory of that wander (slow drift of heart rate)
    rsa_frac: float = 0.03          # interval shortening on a full breath in, 0-0.06
    rr_bpm: float = 15.0            # 10-30 breaths/min (MISSION.md 8.4)
    breath_cv: float = 0.15         # breath length and depth irregularity, 0.05-0.30
    inspiration_frac: float = 0.4   # share of each breath spent breathing in
    sighs_per_hour: float = 6.0     # 0-15
    sigh_gain: float = 2.5          # sigh depth / normal depth, 2-3
    apneas_per_hour: float = 0.0    # 0-20 (0 = none; the cohort sweeps it)
    apnea_s: tuple[float, float] = (10.0, 30.0)
    air_fraction: float = 0.75      # region air fraction at end of breath out (tissue.py)
    tidal_ratio: float = 0.12       # air added by one normal breath / region volume, 0.05-0.25
    pulse_blood_frac: float = 0.005  # extra blood per beat / region volume, 0.002-0.015
    pulse_delay_s: float = 0.10     # beat to start of the lung blood pulse, 0.05-0.20
    pulse_rise_frac: float = 0.30   # share of the beat interval spent rising, 0.2-0.4
    systemic_delay_s: float = 0.20  # beat to start of the chest-wall pulse, 0.15-0.30

    def __post_init__(self) -> None:
        if not 30.0 <= self.hr_bpm <= 200.0 or not 4.0 <= self.rr_bpm <= 60.0:
            raise ValueError("heart rate or breathing rate out of the physiological range")
        if not 0.0 < self.inspiration_frac < 1.0 or not 0.0 < self.pulse_rise_frac < 1.0:
            raise ValueError("inspiration_frac and pulse_rise_frac must be between 0 and 1")
        if not 0.0 <= self.air_fraction < 1.0 or self.tidal_ratio < 0 or self.pulse_blood_frac < 0:
            raise ValueError("air, tidal and pulse fractions must be non-negative (air below 1)")


@dataclass(frozen=True)
class PerfusionLoss:
    """The positive class: one region loses a share `severity` of its heartbeat blood pulse."""

    region: str
    severity: float
    onset_s: float
    ramp_s: float = 0.0             # 0 = sudden (an embolus lodging)
    redistribution: float = 0.0     # share of the lost pulse that the other 3 regions gain, 0-1

    def __post_init__(self) -> None:
        if self.region not in LUNG_REGIONS:
            raise ValueError(f"unknown region {self.region!r}")
        if not 0.0 <= self.severity <= 1.0 or not 0.0 <= self.redistribution <= 1.0:
            raise ValueError("severity and redistribution must be in [0, 1]")


@dataclass(frozen=True)
class LowCardiacOutput:
    """Hard negative: every region's pulse drops by `drop` together (no regional difference)."""

    drop: float
    onset_s: float
    ramp_s: float = 60.0

    def __post_init__(self) -> None:
        if not 0.0 <= self.drop <= 1.0:
            raise ValueError("drop must be in [0, 1]")


@dataclass(frozen=True)
class BreathingChange:
    """Hard negative: breathing rate and depth change mid-record (beats untouched)."""

    onset_s: float
    rr_factor: float = 1.5
    depth_factor: float = 0.7

    def __post_init__(self) -> None:
        if self.rr_factor <= 0.0 or self.depth_factor <= 0.0:
            raise ValueError("rr_factor and depth_factor must be > 0")


Event = PerfusionLoss | LowCardiacOutput | BreathingChange


@dataclass
class Physiology:
    """Time series for one virtual patient (all SIMULATED)."""

    t: NDArray[np.float64]
    beat_times: NDArray[np.float64]
    breath_onsets: NDArray[np.float64]
    breath_volume: NDArray[np.float64]      # air above end-expiration, in units of a normal breath
    lung_pulse: NDArray[np.float64]         # 0-1 lung blood pulse shape, before any event
    systemic_pulse: NDArray[np.float64]     # 0-1 chest-wall pulse shape (confound)
    air: dict[str, NDArray[np.float64]]     # region -> air volume fraction
    blood: dict[str, NDArray[np.float64]]   # region -> extra-blood volume fraction
    pulse_gain: dict[str, NDArray[np.float64]]  # region -> multiplier applied by events
    events: tuple = field(default_factory=tuple)
    params: PhysiologyParams = field(default_factory=PhysiologyParams)


def cycle_shape(u: NDArray[np.float64], rise: float) -> NDArray[np.float64]:
    """Smooth 0 -> 1 -> 0 bump over one cycle u in [0, 1): sine-squared rise, cosine-squared fall.

    It is 0 at both ends (so cycles join without jumps) and 1 at u = rise.
    """
    u = np.asarray(u, dtype=float)
    up = np.sin(0.5 * np.pi * np.clip(u / rise, 0.0, 1.0)) ** 2
    down = np.cos(0.5 * np.pi * np.clip((u - rise) / (1.0 - rise), 0.0, 1.0)) ** 2
    out = np.where(u < rise, up, down)
    return np.where((u >= 0.0) & (u < 1.0), out, 0.0)


def _render_cycles(t, starts, lengths, rise, gains=None):
    """Sum of cycle_shape bumps, one per (start, length), sampled on t."""
    out = np.zeros_like(t)
    for i, (start, length) in enumerate(zip(starts, lengths)):
        lo, hi = np.searchsorted(t, [start, start + length])
        if hi > lo:
            out[lo:hi] += cycle_shape((t[lo:hi] - start) / length, rise) * (1.0 if gains is None else gains[i])
    return out


def breath_cycles(p: PhysiologyParams, duration_s: float, rng: np.random.Generator,
                  change: BreathingChange | None = None):
    """(onsets, lengths, depths) of every breath. Apneas are gaps between breaths with no breath."""
    onsets, lengths, depths = [], [], []
    t = -rng.uniform(0.0, 60.0 / p.rr_bpm)  # random phase at t = 0
    p_sigh = p.sighs_per_hour * (60.0 / p.rr_bpm) / 3600.0
    p_apnea = p.apneas_per_hour * (60.0 / p.rr_bpm) / 3600.0
    while t < duration_s:
        rr, depth = p.rr_bpm, 1.0
        if change is not None and t >= change.onset_s:
            rr, depth = rr * change.rr_factor, depth * change.depth_factor
        length = (60.0 / rr) * max(0.4, 1.0 + p.breath_cv * rng.standard_normal())
        depth *= max(0.2, 1.0 + p.breath_cv * rng.standard_normal())
        if rng.random() < p_sigh:
            depth *= p.sigh_gain
        onsets.append(t)
        lengths.append(length)
        depths.append(depth)
        t += length
        if rng.random() < p_apnea:
            t += rng.uniform(*p.apnea_s)
    return np.array(onsets), np.array(lengths), np.array(depths)


def given_breath_cycles(p: PhysiologyParams, onsets, lengths, rng: np.random.Generator,
                        duration_s: float, change: BreathingChange | None = None):
    """(onsets, lengths, depths) from real breath timing (M-13); depth and sighs stay parametric.

    A BreathingChange still works: after its onset the real breaths are sped up by rr_factor
    (times divided by it) and made deeper by depth_factor. If that leaves the end of the record
    empty, the sped-up pattern repeats, so a faster rate never turns into a fake apnea.
    """
    onsets, lengths = np.asarray(onsets, dtype=float), np.asarray(lengths, dtype=float)
    if onsets.shape != lengths.shape or np.any(np.diff(onsets) <= 0) or np.any(lengths <= 0):
        raise ValueError("breaths must be increasing onsets with positive lengths of the same size")
    p_sigh = p.sighs_per_hour * (60.0 / p.rr_bpm) / 3600.0
    depths = np.array([max(0.2, 1.0 + p.breath_cv * rng.standard_normal()) * (p.sigh_gain if rng.random() < p_sigh else 1.0)
                       for _ in onsets])
    if change is None or not np.any(onsets >= change.onset_s):
        return onsets, lengths, depths
    c, f, after = change.onset_s, change.rr_factor, onsets >= change.onset_s
    rel, post_len, post_depth = (onsets[after] - c) / f, lengths[after] / f, depths[after] * change.depth_factor
    period = max(rel[-1] + post_len[-1] - rel[0], 1e-6)  # copy k starts right where copy k-1 ends
    n_copies = max(1, int(np.ceil((duration_s - c - rel[0]) / period)))
    shifted = np.concatenate([rel + k * period for k in range(n_copies)])
    return (np.concatenate([onsets[~after], c + shifted]),
            np.concatenate([lengths[~after], np.tile(post_len, n_copies)]),
            np.concatenate([depths[~after], np.tile(post_depth, n_copies)]))


def beat_times(p: PhysiologyParams, duration_s: float, rng: np.random.Generator,
               breath_volume_at=None) -> NDArray[np.float64]:
    """Beat (R-wave) times with AR(1) interval wander and respiratory sinus arrhythmia."""
    base = 60.0 / p.hr_bpm
    innovation = p.hrv_sd_s * np.sqrt(1.0 - p.hrv_ar ** 2)
    beats, wander = [], p.hrv_sd_s * rng.standard_normal()
    t = -rng.uniform(0.0, base)
    while t < duration_s + 2.0:
        beats.append(t)
        breath = 0.0 if breath_volume_at is None else min(breath_volume_at(t), 1.5)
        interval = base * (1.0 - p.rsa_frac * breath) + wander
        t += max(interval, 0.3)
        wander = p.hrv_ar * wander + innovation * rng.standard_normal()
    return np.array(beats)


def _gain(t, onset, ramp, target):
    """Multiplier that goes from 1 to `target` starting at onset, linearly over `ramp` seconds."""
    if ramp <= 0.0:
        frac = (t >= onset).astype(float)
    else:
        frac = np.clip((t - onset) / ramp, 0.0, 1.0)
    return 1.0 + (target - 1.0) * frac


def simulate(params: PhysiologyParams | None = None, duration_s: float = 300.0, seed: int = 0,
             events: Sequence[Event] = (), beats: NDArray[np.float64] | None = None,
             fs_hz: float = FS_HZ, breaths: tuple | None = None) -> Physiology:
    """Generate one virtual patient's physiology.

    Pass `beats` (R-wave times, s) and/or `breaths` ((onsets, lengths), s) to use real timing,
    for example from drivers_bidmc.BidmcDriver.window (M-13). Breath depth stays parametric.
    """
    p = params or PhysiologyParams()
    # Breaths and beats get their own random streams, so an event that changes how many breaths
    # are drawn (BreathingChange) cannot shift the heart rhythm before its onset. M-15 pairs records
    # with and without an event on the same patient seed, so the pre-onset part must be identical.
    rng_breath, rng_beat = (np.random.default_rng(s) for s in np.random.SeedSequence(seed).spawn(2))
    t = np.arange(int(round(duration_s * fs_hz))) / fs_hz
    change = next((e for e in events if isinstance(e, BreathingChange)), None)
    if breaths is None:
        onsets, lengths, depths = breath_cycles(p, duration_s, rng_breath, change)
    else:
        onsets, lengths, depths = given_breath_cycles(p, *breaths, rng_breath, duration_s, change)
    breath = _render_cycles(t, onsets, lengths, p.inspiration_frac, depths)

    def breath_at(time):
        i = np.searchsorted(onsets, time, side="right") - 1
        if i < 0 or time >= onsets[i] + lengths[i]:
            return 0.0
        return float(cycle_shape(np.array([(time - onsets[i]) / lengths[i]]), p.inspiration_frac)[0] * depths[i])

    if beats is None:
        beats = beat_times(p, duration_s, rng_beat, breath_at)
    beats = np.asarray(beats, dtype=float)
    intervals = np.diff(np.append(beats, beats[-1] + 60.0 / p.hr_bpm))
    lung_pulse = _render_cycles(t, beats + p.pulse_delay_s, intervals, p.pulse_rise_frac)
    systemic = _render_cycles(t, beats + p.systemic_delay_s, intervals, p.pulse_rise_frac)

    gain = {region: np.ones_like(t) for region in LUNG_REGIONS}
    for e in events:
        if isinstance(e, PerfusionLoss):
            gain[e.region] = gain[e.region] * _gain(t, e.onset_s, e.ramp_s, 1.0 - e.severity)
            for other in LUNG_REGIONS:
                if other != e.region:
                    boost = 1.0 + e.redistribution * e.severity / (len(LUNG_REGIONS) - 1)
                    gain[other] = gain[other] * _gain(t, e.onset_s, e.ramp_s, boost)
        elif isinstance(e, LowCardiacOutput):
            for region in LUNG_REGIONS:
                gain[region] = gain[region] * _gain(t, e.onset_s, e.ramp_s, 1.0 - e.drop)
            systemic = systemic * _gain(t, e.onset_s, e.ramp_s, 1.0 - e.drop)

    # Breathing in adds x = tidal_ratio * breath of air per unit end-expiration volume; fractions
    # are of the current (inflated) volume, so both are divided by 1 + x.
    x = p.tidal_ratio * breath
    air = {region: (p.air_fraction + x) / (1.0 + x) for region in LUNG_REGIONS}
    blood = {region: p.pulse_blood_frac * lung_pulse * gain[region] / (1.0 + x) for region in LUNG_REGIONS}
    return Physiology(t, beats[beats < duration_s], onsets, breath, lung_pulse, systemic, air, blood,
                      gain, tuple(events), p)


def sample_params(rng: np.random.Generator, **overrides) -> PhysiologyParams:
    """Draw one virtual patient's settings uniformly inside every swept range (cohort, M-15)."""
    draw = dict(
        hr_bpm=rng.uniform(50, 120), hrv_sd_s=rng.uniform(0.02, 0.08), rsa_frac=rng.uniform(0.0, 0.06),
        rr_bpm=rng.uniform(10, 30), breath_cv=rng.uniform(0.05, 0.30), sighs_per_hour=rng.uniform(0, 15),
        sigh_gain=rng.uniform(2.0, 3.0), apneas_per_hour=rng.uniform(0, 20),
        air_fraction=rng.uniform(0.60, 0.85), tidal_ratio=rng.uniform(0.05, 0.25),
        pulse_blood_frac=rng.uniform(0.002, 0.015), pulse_delay_s=rng.uniform(0.05, 0.20),
        pulse_rise_frac=rng.uniform(0.2, 0.4), systemic_delay_s=rng.uniform(0.15, 0.30),
    )
    draw.update(overrides)
    return replace(PhysiologyParams(), **draw)
