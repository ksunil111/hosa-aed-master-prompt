"""Per-coil Rp and L/LHR time series for one virtual patient on the Vascera pad (M-14 part 3).

Plain words: this is where the twin's pieces meet. phantom.py says what tissue sits above each
coil, coil.py says how strongly each coil's field reaches every small cube of that tissue,
physiology.py says how much air and extra blood each lung region holds at every moment, and
artifacts.py adds the sensor's jitter, drift and glitches. This module adds them up into what each
of the 4 coils would report, 100 times a second. Everything it makes is SIMULATED.

Physics (weak coupling, first order; MISSION.md 8.2 and the "Admittivity contrast" note in
ASSUMPTIONS.md): the coil impedance changes by dZ = (w^2 / I^2) * sum(Y * |A|^2 * dV), where Y is
the voxel admittivity contrast sigma + j*w*eps0*(eps' - 1) and A the coil's own vector potential.
- Real part = eddy-current loss. The Rp channel reports dRp/Rp = -dRs/Rs with Rs = w*L/Q
  (the same rule as research/analysis/signal_estimate.py).
- Imaginary part = displacement current in tissue. It adds inductance, so the tank frequency and
  the LHR code fall: dLHR/LHR = df/f = -dX/(2*w*L). The second-order eddy term (which would raise
  the frequency) is about (r/delta)^2 smaller and is left out.
- A separate, parametric capacitive term (electric-field coupling at the coil face, LHR down,
  steep decay with lift-off) is off by default and swept (MISSION.md 8.2, F17).

Linearity makes this fast: dZ is a weighted sum over tissue compartments, so each coil needs only
one weight per compartment (sum of |A|^2 x volume fraction x voxel volume). Only the lung regions,
the chest-wall blood and the aorta change with time, so a 10-minute record costs a few array
operations, not a voxel sum per sample.

Body motion (BCG, breathing motion on the mattress, lift-off changes) moves the whole body relative
to the pad. The weights are computed at three body offsets (-h, 0, +h) and the static signal is
interpolated with a quadratic in the offset (fine for BCG and breathing at mm scale; a few-mm
lift-off step is an extrapolation that the tests bound).

Every parameter is a team assumption listed in ASSUMPTIONS.md, "Signals (M-14)".
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np
from numpy.typing import NDArray
from scipy.special import ellipe, ellipk

import artifacts
import physiology
from coil import DEFAULT_INNER_RADIUS_M, DEFAULT_OUTER_RADIUS_M, DEFAULT_TURNS, spiral_radii, \
    spiral_vector_potential_phi
from phantom import COMPARTMENT_TISSUE, LUNG_REGIONS, Phantom
from tissue import admittivity_contrast, lung_admittivity_contrast

MU0 = 4e-7 * math.pi
FS_HZ = physiology.FS_HZ
COILS = ("left", "right", "middle", "drift")
CHEST_WALL = ("skin", "muscle")  # tissues whose own blood volume pulses with every beat


@dataclass(frozen=True)
class PadConfig:
    """Where the 4 coils sit and how each tank is tuned (team assumptions, ASSUMPTIONS.md)."""

    coil_x_m: tuple[float, ...] = (0.088, -0.088, 0.0, 0.0)  # under each lung centre; spine
    coil_y_m: tuple[float, ...] = (0.0, 0.0, 0.0, 0.0)
    faces_patient: tuple[bool, ...] = (True, True, True, False)  # drift coil sees no tissue
    frequencies_hz: tuple[float, ...] = (4.0e6, 4.8e6, 5.7e6, 6.8e6)  # 15-20% apart (MISSION 8.2)
    q_loaded: float = 30.0        # tank Q with the patient on the pad, 15-60
    wire_radius_m: float = 0.25e-3
    turns: int = DEFAULT_TURNS
    inner_radius_m: float = DEFAULT_INNER_RADIUS_M
    outer_radius_m: float = DEFAULT_OUTER_RADIUS_M
    rho_step_m: float = 0.25e-3   # radial table step for |A|^2 (interpolated onto voxels)
    motion_probe_m: float = 1.0e-3  # body offset h for the motion derivative

    def __post_init__(self) -> None:
        n = len(COILS)
        if not all(len(v) == n for v in (self.coil_x_m, self.coil_y_m, self.faces_patient,
                                          self.frequencies_hz)):
            raise ValueError(f"every per-coil setting needs {n} values ({', '.join(COILS)})")
        if self.q_loaded <= 0 or min(self.frequencies_hz) <= 0 or self.motion_probe_m <= 0:
            raise ValueError("Q, frequencies and the motion probe must be positive")


@dataclass(frozen=True)
class CouplingParams:
    """Body-side signal sources that are not lung air/blood (team assumptions, swept by M-15)."""

    chest_wall_blood_frac: float = 0.002  # extra blood per beat in skin + muscle, 0-0.005
    aorta_area_pulse: float = 0.10        # aortic cross-section increase per beat, 0.05-0.20
    bcg_m: float = 0.075e-3               # beat-locked body displacement, 0.05-0.1 mm (MISSION 8.5)
    breath_motion_m: float = 1.0e-3       # back rises off the pad per normal breath, 0.5-3 mm
    cap_ppm: float = 0.0                  # capacitive LHR term at the default lift-off (off; swept)
    cap_decay_m: float = 0.005            # its decay length with extra lift-off
    temp_coupling_sd: float = 0.2         # coil-to-coil spread of the shared temperature drift
    lhr_noise_scale: float = 1.0          # LHR noise / Rp noise in ppm (UNCALIBRATED: no LHR data)


@dataclass(frozen=True)
class LiftOffChange:
    """Hard negative: the patient settles or shifts, so the body-to-pad gap changes by delta_m."""

    time_s: float
    delta_m: float
    ramp_s: float = 2.0


def loop_self_inductance_h(radius_m: float, wire_radius_m: float) -> float:
    """Thin circular loop, high-frequency current: mu0 * a * (ln(8a/w) - 2)."""
    return MU0 * radius_m * (math.log(8.0 * radius_m / wire_radius_m) - 2.0)


def coplanar_mutual_inductance_h(a_m: float, b_m: float) -> float:
    """Neumann mutual inductance of two concentric coplanar circular loops."""
    m = 4.0 * a_m * b_m / (a_m + b_m) ** 2
    k = math.sqrt(m)
    return MU0 * math.sqrt(a_m * b_m) * ((2.0 / k - k) * ellipk(m) - (2.0 / k) * ellipe(m))


def spiral_inductance_h(pad: PadConfig) -> float:
    """Spiral modeled as concentric loops in series (MISSION 8.2): sum of all self and mutual terms."""
    radii = spiral_radii(pad.turns, pad.inner_radius_m, pad.outer_radius_m)
    total = 0.0
    for i, a in enumerate(radii):
        total += loop_self_inductance_h(a, pad.wire_radius_m)
        for b in radii[i + 1:]:
            total += 2.0 * coplanar_mutual_inductance_h(a, b)
    return total


@dataclass
class CoilWeights:
    """One coil's compartment weights w_c = sum(|A|^2 * fraction_c * dV) at 1 A, for body offsets
    (-h, 0, +h). Units: T^2 m^5. dZ = w^2 * sum_c(w_c * Y_c)."""

    name: str
    frequency_hz: float
    inductance_h: float
    q_loaded: float
    offsets_m: tuple[float, float, float]
    weights: list[dict[str, float]] = field(default_factory=list)

    @property
    def omega(self) -> float:
        return 2.0 * math.pi * self.frequency_hz

    @property
    def series_r_ohm(self) -> float:
        return self.omega * self.inductance_h / self.q_loaded


def coil_weights(phantom: Phantom, pad: PadConfig | None = None) -> dict[str, CoilWeights]:
    """Compartment weights for every coil. |A|^2 is tabulated on (rho, z) once and interpolated."""
    pad = pad or PadConfig()
    inductance = spiral_inductance_h(pad)
    xc, yc, zc = phantom.centers
    h = pad.motion_probe_m
    offsets = (-h, 0.0, h)
    dv = phantom.voxel_volume_m3
    # Air has zero admittivity contrast, so pure-air slices (the mattress gap) add nothing to dZ.
    # Skipping them also keeps the field evaluation off the coil plane, where |A| is singular on
    # the ideal wire (a 2 mm grid moved by -h puts a voxel centre exactly at z = 0).
    tissue = np.zeros(len(zc), dtype=bool)
    for c, f in phantom.fractions.items():
        if c != "air":
            tissue |= np.any(f > 0, axis=(0, 1))
    if not tissue.any():
        raise ValueError("the phantom has no tissue")
    if zc[tissue].min() - h <= 0.0:
        raise ValueError("tissue sits within the motion probe distance of the coil plane")
    zc = zc[tissue]
    fractions = {c: f[:, :, tissue] for c, f in phantom.fractions.items()}
    out = {}
    for i, name in enumerate(COILS):
        cw = CoilWeights(name, pad.frequencies_hz[i], inductance, pad.q_loaded, offsets)
        if not pad.faces_patient[i]:
            cw.weights = [{c: 0.0 for c in fractions} for _ in offsets]
            out[name] = cw
            continue
        rho = np.hypot(xc[:, None] - pad.coil_x_m[i], yc[None, :] - pad.coil_y_m[i])
        rho_table = np.arange(0.0, rho.max() + 2 * pad.rho_step_m, pad.rho_step_m)
        j = rho / pad.rho_step_m
        j0 = np.minimum(j.astype(int), len(rho_table) - 2)
        frac = (j - j0)[:, :, None]
        for d in offsets:
            # A body moved up by d puts each tissue voxel at z + d in the coil's frame.
            a = spiral_vector_potential_phi(rho_table[:, None], (zc + d)[None, :], samples=pad.turns,
                                            total_turns=pad.turns, current_a=1.0,
                                            inner_radius_m=pad.inner_radius_m,
                                            outer_radius_m=pad.outer_radius_m)
            a2 = a * a
            a2_vox = (1.0 - frac) * a2[j0] + frac * a2[j0 + 1]
            cw.weights.append({c: float(np.sum(a2_vox * f, dtype=np.float64) * dv)
                               for c, f in fractions.items()})
        out[name] = cw
    return out


def _quadratic(values: tuple[float, float, float], h: float, d: NDArray[np.float64]):
    """Value at offset d from samples at (-h, 0, +h)."""
    lo, mid, hi = values
    return mid + d * (hi - lo) / (2 * h) + 0.5 * d * d * (hi - 2 * mid + lo) / (h * h)


@dataclass
class PadRecord:
    """One virtual patient's pad output (all SIMULATED). Fractions are vs the patient's own
    resting state (end of breath out, between beats, nominal lift-off)."""

    t: NDArray[np.float64]
    rp_frac: dict[str, NDArray[np.float64]]     # dRp/Rp, with noise, events and quantization
    lhr_frac: dict[str, NDArray[np.float64]]    # dLHR/LHR (= df/f), with noise and events
    clean_rp_frac: dict[str, NDArray[np.float64]]  # body signal only (no sensor noise/events)
    clean_lhr_frac: dict[str, NDArray[np.float64]]
    physiology: physiology.Physiology
    body_offset_m: NDArray[np.float64]
    sensor_events: tuple = ()


def _beat_locked_displacement(t, beat_times, amp_m):
    """BCG: a beat-locked wave with three harmonics, unit peak scaled to amp_m."""
    if len(beat_times) < 2 or amp_m == 0.0:
        return np.zeros_like(t)
    idx = np.clip(np.searchsorted(beat_times, t, side="right") - 1, 0, len(beat_times) - 2)
    phase = np.clip((t - beat_times[idx]) / np.diff(beat_times)[idx], 0.0, 1.0)
    w = 2 * np.pi * phase
    wave = np.sin(w) + 0.5 * np.sin(2 * w + 1.0) + 0.25 * np.sin(3 * w + 2.0)
    return amp_m * wave / 1.6


def body_offset(phys: physiology.Physiology, coupling: CouplingParams, events=()) -> NDArray:
    """Body displacement away from the pad (m): breathing + BCG + lift-off changes."""
    t = phys.t
    d = coupling.breath_motion_m * phys.breath_volume
    d = d + _beat_locked_displacement(t, phys.beat_times, coupling.bcg_m)
    for e in events:
        if isinstance(e, LiftOffChange):
            ramp = np.clip((t - e.time_s) / e.ramp_s, 0.0, 1.0) if e.ramp_s > 0 else (t >= e.time_s) * 1.0
            d = d + e.delta_m * ramp
    return d


def _rest_admittivity(cw: CoilWeights, p: physiology.PhysiologyParams, skin_tissue: str) -> dict:
    """Admittivity contrast of every compartment at rest (end of breath out, between beats)."""
    f = cw.frequency_hz
    tissue_of = dict(COMPARTMENT_TISSUE, skin=skin_tissue)
    return {c: (complex(lung_admittivity_contrast(f, p.air_fraction, 0.0)) if c in LUNG_REGIONS
                else complex(admittivity_contrast(tissue_of[c], f))) for c in cw.weights[1]}


def rest_readout_shift(cw_from: CoilWeights, cw_to: CoilWeights, p: physiology.PhysiologyParams,
                       skin_tissue: str = "skin_wet") -> tuple[float, float]:
    """(dRp/Rp, dLHR/LHR) step when the resting body moves from one pad position to another
    (posture shift). Both weight sets must belong to the same coil and tank."""
    y = _rest_admittivity(cw_from, p, skin_tissue)
    dz = cw_from.omega ** 2 * sum((cw_to.weights[1][c] - cw_from.weights[1][c]) * y[c] for c in y)
    return -dz.real / cw_from.series_r_ohm, -dz.imag / (2.0 * cw_from.omega * cw_from.inductance_h)


def body_signal(cw: CoilWeights, phys: physiology.Physiology, coupling: CouplingParams,
                offset_m: NDArray[np.float64], skin_tissue: str = "skin_wet"):
    """Clean (dRp/Rp, dLHR/LHR) of one coil vs the resting state."""
    f = cw.frequency_hz
    w0 = cw.weights[1]
    y_rest = _rest_admittivity(cw, phys.params, skin_tissue)
    # Static part with body motion: quadratic in the offset.
    z_static = [sum(w[c] * y_rest[c] for c in w) for w in cw.weights]
    dz = _quadratic(tuple(z_static), cw.offsets_m[2], offset_m) - z_static[1]
    # Lung regions: breathing and the heartbeat blood pulse change the mixture.
    for r in LUNG_REGIONS:
        if r in w0 and w0[r] > 0:
            dz = dz + w0[r] * (lung_admittivity_contrast(f, phys.air[r], phys.blood[r]) - y_rest[r])
    # Chest wall: skin and muscle blood volume pulse (systemic delay); a confound.
    y_blood = complex(admittivity_contrast("blood", f))
    b = coupling.chest_wall_blood_frac * phys.systemic_pulse
    for c in CHEST_WALL:
        if c in w0:
            dz = dz + w0[c] * b * (y_blood - y_rest[c])
    # Aorta: the vessel widens with each beat, displacing surrounding (muscle-like) tissue.
    if "aorta_blood" in w0:
        y_muscle = complex(admittivity_contrast("muscle", f))
        dz = dz + w0["aorta_blood"] * coupling.aorta_area_pulse * phys.systemic_pulse * (y_blood - y_muscle)
    dz = cw.omega ** 2 * np.asarray(dz, dtype=complex)  # ohms
    rp = -dz.real / cw.series_r_ohm
    lhr = -dz.imag / (2.0 * cw.omega * cw.inductance_h)
    if coupling.cap_ppm:
        lhr = lhr - coupling.cap_ppm * 1e-6 * (np.exp(-offset_m / coupling.cap_decay_m) - 1.0)
    return rp, lhr


def simulate_pad(phantom: Phantom, weights: dict[str, CoilWeights] | None = None, *,
                 duration_s: float = 300.0, seed: int = 0,
                 phys_params: physiology.PhysiologyParams | None = None,
                 phys_events=(), body_events=(), sensor_events=(),
                 scenario: artifacts.NoiseScenario | str = "external-mid",
                 coupling: CouplingParams | None = None, pad: PadConfig | None = None,
                 beats=None, quantize: bool = True) -> PadRecord:
    """One record. Random streams (from `seed`): physiology, then one per coil for sensor noise, then
    one shared temperature stream, then the motion bursts, so events never shift other draws."""
    coupling = coupling or CouplingParams()
    weights = weights or coil_weights(phantom, pad)
    sc = artifacts.SCENARIOS[scenario] if isinstance(scenario, str) else scenario
    seeds = np.random.SeedSequence(seed).spawn(3 + len(COILS))
    phys = physiology.simulate(phys_params, duration_s, int(seeds[0].generate_state(1)[0]),
                               phys_events, beats=beats)
    offset = body_offset(phys, coupling, body_events)
    n = len(phys.t)
    # Shared temperature drift (all coils sit in one pad), each coil with its own coupling.
    rng_temp = np.random.default_rng(seeds[1])
    temp_only = artifacts.NoiseScenario("temp", 0.0, 0.0, 0.0, sc.temp_ppm, sc.temp_tau_s)
    temp = artifacts.sensor_noise(n, temp_only, rng_temp)
    gains = 1.0 + coupling.temp_coupling_sd * rng_temp.standard_normal((len(COILS), 2))
    own = artifacts.NoiseScenario("own", sc.white_ppm, sc.pink_ppm, sc.walk_ppm_per_sqrt_s, 0.0,
                                  sc.temp_tau_s, sc.rp0_code)
    lhr_own = artifacts.NoiseScenario("own-lhr", *(coupling.lhr_noise_scale * v for v in
                                                   (sc.white_ppm, sc.pink_ppm, sc.walk_ppm_per_sqrt_s)),
                                      0.0, sc.temp_tau_s, sc.rp0_code)
    rp, lhr, clean_rp, clean_lhr = {}, {}, {}, {}
    for i, name in enumerate(COILS):
        crp, clhr = body_signal(weights[name], phys, coupling, offset, phantom.geometry.skin_tissue)
        clean_rp[name], clean_lhr[name] = crp, clhr
        rng = np.random.default_rng(seeds[3 + i])
        x_rp = crp + artifacts.sensor_noise(n, own, rng) + gains[i, 0] * temp
        x_lhr = clhr + artifacts.sensor_noise(n, lhr_own, rng) + gains[i, 1] * coupling.lhr_noise_scale * temp
        # Sensor events are pad-level: every coil gets the same step, the same burst shape (one
        # shared stream) and the same reset gap (one ESP32). LHR gets only the reset gaps.
        x_rp = artifacts.apply_events(x_rp, sensor_events, np.random.default_rng(seeds[2]),
                                      rp0_code=sc.rp0_code)
        x_lhr = artifacts.apply_events(x_lhr, [e for e in sensor_events
                                               if isinstance(e, artifacts.ResetGap)],
                                       np.random.default_rng(seeds[2]), rp0_code=sc.rp0_code)
        rp[name] = artifacts.quantize(x_rp, sc.rp0_code) if quantize else x_rp
        lhr[name] = x_lhr
    return PadRecord(phys.t, rp, lhr, clean_rp, clean_lhr, phys, offset, tuple(sensor_events))
