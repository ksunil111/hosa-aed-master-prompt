"""Bench twin: the twin's physics applied to the saline phantom, and the pre-registered bench
predictions (M-16, MISSION.md 8.7). Everything here is SIMULATED / MODELED. No external-coil data
existed when these predictions were written (mission/STATE.md reconciliation row 12).

Plain words: before the team runs the real phantom test, we write down what the physics says it
should see: how much the coil's Rp should dip with every pump stroke at 3, 5 and 7 cm, how much of
that dip should survive a clamp, a shield, or 1 mm of motion, and how clearly 300 beats should
show it. Then the bench result is a real test of the model, not a fit to it (figure F19).

Phantom (MISSION.md 3.4): a tub of 0.1% saline ("lung bath"), a 0.35% layer ("muscle"), a 0.45%
balloon ("blood") filled by a servo-driven syringe at 60 bpm, 2-5 mL per stroke, and a clamp that
diverts the stroke to a bypass balloon 30-50 cm away. The geometry details are not documented
(deliverables/NEEDS-FROM-TEAM.md rows 10 and 12), so every one of them is a swept assumption.

Physics (the same weak-coupling rule as signals.py): dZ = w^2 * sum(Y * |A|^2 dV) with Y = sigma +
j*w*eps0*(eps' - 1) the admittivity contrast and A the 93 mm spiral's own vector potential at 1 A.
Rp channel: dRp/Rp = -Re(dZ) / Rs with Rs = w*L/Q. L/LHR channel: dLHR/LHR = -Im(dZ) / (2*w*L).
Using E = -j*w*A is exact (to first order) only when the conductors are axisymmetric about the coil
axis, so the model puts the tub (as an equal-area cylinder), the layers and the balloon on the
axis. The bypass balloon is far off axis, so it uses the uniform-field sphere rule of
research/analysis/signal_estimate.py instead (B^2 * 2*pi*a^5/15).

The per-beat signal is the loss of the thin shell of saline that the stroke adds to the balloon,
times the contrast (balloon saline minus the bath it pushes aside). In weak coupling the muscle
layer and the bath do not screen anything (skin depth about 25 cm), so they set the static reading
and the motion artifact, not the pulse.

Run:  python research/ml/twin/bench_twin.py          (writes PREDICTIONS-BENCH.md + CSV)
      python research/ml/twin/bench_twin.py --check  (fails if the committed files are stale)
"""

from __future__ import annotations

import argparse
import csv
import io
import itertools
import math
import sys
from dataclasses import dataclass, replace
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "research" / "analysis"))

import artifacts  # noqa: E402
import benchlib  # noqa: E402
import shield_attenuation  # noqa: E402
from coil import spiral_field, spiral_vector_potential_phi  # noqa: E402
from physiology import cycle_shape  # noqa: E402
from signal_estimate import saline_sigma  # noqa: E402
from signals import PadConfig, spiral_inductance_h  # noqa: E402

EPS0 = 8.8541878128e-12
_PAD = PadConfig()
_L_H = spiral_inductance_h(_PAD)


def lc_frequency_hz(c_f: float, l_h: float = _L_H) -> float:
    """Tank frequency 1 / (2 pi sqrt(L C)) with the twin's modeled coil inductance."""
    return 1.0 / (2 * math.pi * math.sqrt(l_h * c_f))


F_C4_330 = lc_frequency_hz(330e-12)  # logbook C4 (reconciliation row 9), parasitics ignored
F_C4_150 = lc_frequency_hz(150e-12)  # the proposed alternative value
PRED_MD = HERE / "PREDICTIONS-BENCH.md"
PRED_CSV = HERE / "predictions" / "bench-predictions-SIMULATED.csv"
DISTANCES_CM = (3.0, 5.0, 7.0)


@dataclass(frozen=True)
class BenchConfig:
    """One bench set-up. Defaults are the nominal case; SWEEP lists the range of each assumption."""

    distance_m: float = 0.05            # coil face to the balloon (see convention)
    convention: str = "surface"         # "surface": to the balloon's near side; "centre": to its centre
    balloon_radius_m: float = 0.015     # resting balloon as a sphere (3 cm across), size UNDOCUMENTED
    stroke_ml: float = 3.5              # volume the measured balloon gains per beat (2-5 mL stroke)
    freq_hz: float = F_C4_330           # tank frequency from L and the logbook C4 (STATE row 9)
    q_loaded: float = 30.0              # tank Q with the phantom in place, unmeasured
    layout: str = "in-bath"             # "in-bath": tub floor fixed at floor_m, balloon held up in the
                                        # bath; "on-layer": balloon rests on the layer, so the tub
                                        # rises with the distance
    floor_m: float = 0.010              # in-bath: coil face to the tub's inner floor
    muscle_m: float = 0.010             # 0.35% layer on the tub floor, thickness UNDOCUMENTED
    water_depth_m: float = 0.08         # bath depth in the 25 x 25 x 10 cm tub
    tub_side_m: float = 0.25            # modeled as a cylinder of equal floor area
    in_bath: bool = True                # False: balloon alone in air (no tub), as in a pulse-only test
    sal_bath_pct: float = 0.10
    sal_muscle_pct: float = 0.35
    sal_blood_pct: float = 0.45
    eps_r_saline: float = 78.0          # water near 25 C; the salt decrement at <1% is ignored
    bypass_distance_m: float = 0.40     # clamp sends the stroke to a balloon 30-50 cm away (in air)
    clamp_leak: float = 0.05            # share of the stroke that still reaches the measured balloon
    beat_hz: float = 1.0                # servo at 60 bpm
    rise: float = 0.3                   # stroke fills the balloon in 0.3 of a beat, drains in the rest

    @property
    def centre_m(self) -> float:
        return self.distance_m + (self.balloon_radius_m if self.convention == "surface" else 0.0)

    @property
    def tub_floor_m(self) -> float:
        if self.layout == "on-layer":
            return self.centre_m - self.balloon_radius_m - self.muscle_m
        return self.floor_m


SWEEP = {
    "freq_hz": (F_C4_330, F_C4_150, 4.0e6),  # C4 = 330 / 150 pF with the twin L; 4 MHz pad plan
    "q_loaded": (15.0, 30.0, 60.0),
    "stroke_ml": (1.0, 3.5, 5.0),         # 1 mL = a 2 mL stroke with half of it reaching this balloon
    "balloon_radius_m": (0.0125, 0.015, 0.020),
    "convention": ("surface", "centre"),
}
MOTION_SWEEP = {  # the motion term depends on the tub, not the balloon
    "layout": ("in-bath", "on-layer"),
    "floor_m": (0.005, 0.010, 0.015),
    "muscle_m": (0.0, 0.010, 0.020),
}
SHIELDS = (  # (name, conductivity S/m, thickness m) or None for a shield that passes the field
    ("none", None),
    ("resistive film 100 ohm/sq, grounded", (1.0 / (100.0 * shield_attenuation.FILM_T), shield_attenuation.FILM_T)),
    ("slotted comb (eddy path assumed open; not modeled)", None),
    ("solid Al foil 16 um, grounded (assumed material)", (3.5e7, 16e-6)),
    ("solid Cu 35 um, grounded (assumed material)", (5.8e7, 35e-6)),
)
NOISE = ("external-mid", "external-optimistic", "onboard-measured")


# --------------------------------------------------------------------------- field integrals
_GL_R = np.polynomial.legendre.leggauss(12)
_GL_T = np.polynomial.legendre.leggauss(96)


def a2(rho, z) -> np.ndarray:
    """|A_phi|^2 of the 93 mm spiral at 1 A (T^2 m^2)."""
    a = spiral_vector_potential_phi(rho, z, samples=_PAD.turns, total_turns=_PAD.turns)
    return a * a


def shell_integral(zc: float, r0: float, r1: float) -> float:
    """Integral of |A|^2 over the spherical shell r0 < r < r1 around (0, zc), in T^2 m^5."""
    if r1 <= r0:
        return 0.0
    xr, wr = _GL_R
    xt, wt = _GL_T
    r = 0.5 * (r1 - r0) * xr + 0.5 * (r1 + r0)
    th = 0.5 * math.pi * (xt + 1.0)
    rr, tt = np.meshgrid(r, th, indexing="ij")
    vals = a2(rr * np.sin(tt), zc + rr * np.cos(tt)) * 2 * math.pi * rr**2 * np.sin(tt)
    return float(0.5 * (r1 - r0) * 0.5 * math.pi * np.einsum("i,j,ij->", wr, wt, vals))


def slab_integral(z0: float, z1: float, radius: float, step: float = 0.5e-3) -> float:
    """Integral of |A|^2 over the cylinder rho < radius, z0 < z < z1 (midpoint rule)."""
    if z1 <= z0:
        return 0.0
    nr, nz = max(2, int(round(radius / step))), max(2, int(round((z1 - z0) / step)))
    rho = (np.arange(nr) + 0.5) * radius / nr
    z = z0 + (np.arange(nz) + 0.5) * (z1 - z0) / nz
    vals = a2(rho[:, None], z[None, :]) * 2 * math.pi * rho[:, None]
    return float(vals.sum() * (radius / nr) * ((z1 - z0) / nz))


def admittivity(pct: float, f_hz: float, eps_r: float) -> complex:
    return complex(saline_sigma(pct), 2 * math.pi * f_hz * EPS0 * (eps_r - 1.0))


def to_fractions(dz_ohm: complex, cfg: BenchConfig) -> tuple[float, float]:
    """(dRp/Rp, dLHR/LHR) for an impedance change dZ (signals.body_signal rule)."""
    w = 2 * math.pi * cfg.freq_hz
    return -dz_ohm.real / (w * _L_H / cfg.q_loaded), -dz_ohm.imag / (2 * w * _L_H)


def _r_after(cfg: BenchConfig, ml: float) -> float:
    v = 4.0 / 3.0 * math.pi * cfg.balloon_radius_m**3 + ml * 1e-6
    return (v / (4.0 / 3.0 * math.pi)) ** (1.0 / 3.0)


def pulse(cfg: BenchConfig, ml: float | None = None) -> tuple[float, float]:
    """Per-beat (dRp/Rp, dLHR/LHR) of the measured balloon gaining `ml` (default: one stroke)."""
    ml = cfg.stroke_ml if ml is None else ml
    y_b = admittivity(cfg.sal_blood_pct, cfg.freq_hz, cfg.eps_r_saline)
    y_out = admittivity(cfg.sal_bath_pct, cfg.freq_hz, cfg.eps_r_saline) if cfg.in_bath else 0j
    shell = shell_integral(cfg.centre_m, cfg.balloon_radius_m, _r_after(cfg, ml))
    w = 2 * math.pi * cfg.freq_hz
    return to_fractions(w**2 * (y_b - y_out) * shell, cfg)


def static(cfg: BenchConfig, shift_m: float = 0.0) -> float:
    """dRp/Rp of placing the whole phantom on the coil (vs empty), with the phantom raised by shift_m."""
    w = 2 * math.pi * cfg.freq_hz
    f, e = cfg.freq_hz, cfg.eps_r_saline
    y_b, y_bath, y_m = (admittivity(p, f, e) for p in (cfg.sal_blood_pct, cfg.sal_bath_pct,
                                                        cfg.sal_muscle_pct))
    zc = cfg.centre_m + shift_m
    ball = shell_integral(zc, 0.0, cfg.balloon_radius_m)
    if not cfg.in_bath:
        return to_fractions(w**2 * y_b * ball, cfg)[0]
    radius = cfg.tub_side_m / math.sqrt(math.pi)
    z0 = cfg.tub_floor_m + shift_m
    zm = z0 + cfg.muscle_m
    top = z0 + cfg.water_depth_m
    dz = (y_m * slab_integral(z0, zm, radius) + y_bath * slab_integral(zm, top, radius)
          + (y_b - y_bath) * ball)
    return to_fractions(w**2 * dz, cfg)[0]


def motion_per_mm(cfg: BenchConfig, h: float = 0.5e-3) -> float:
    """dRp/Rp change when the coil-to-phantom gap grows by 1 mm (central difference)."""
    return (static(cfg, +h) - static(cfg, -h)) / (2 * h) * 1e-3


def bypass_pulse(cfg: BenchConfig, ml: float) -> float:
    """dRp/Rp per beat of the bypass balloon (in air, off axis), uniform-field sphere rule."""
    br, bz = spiral_field(cfg.bypass_distance_m, cfg.centre_m, samples=_PAD.turns,
                          total_turns=_PAD.turns)
    b2 = float(br**2 + bz**2)
    sig = saline_sigma(cfg.sal_blood_pct)
    w = 2 * math.pi * cfg.freq_hz
    a0, a1 = cfg.balloon_radius_m, _r_after(cfg, ml)
    dz = sig * w**2 * b2 * 2 * math.pi * (a1**5 - a0**5) / 15
    return to_fractions(complex(dz, 0.0), cfg)[0]


def clamped(cfg: BenchConfig) -> float:
    """Per-beat dRp/Rp with the clamp on, if the measured balloon is downstream of the clamp."""
    return pulse(cfg, cfg.clamp_leak * cfg.stroke_ml)[0] + bypass_pulse(cfg, (1 - cfg.clamp_leak) * cfg.stroke_ml)


def shield_factor(spec, cfg: BenchConfig) -> float:
    """Multiplier on the eddy signal: (|B| behind the shield / |B| without)^2 on the axis."""
    if spec is None:
        return 1.0
    sigma, t = spec
    mean_radius = 0.5 * (_PAD.inner_radius_m + _PAD.outer_radius_m)
    return shield_attenuation.field_ratio(cfg.freq_hz, mean_radius, cfg.centre_m, sigma, t) ** 2


# --------------------------------------------------------------------------- SNR through benchlib
def simulated_run(cfg: BenchConfig, amp_frac: float, scenario: str, seed: int,
                  duration_s: float = 300.0) -> benchlib.Run:
    """A SIMULATED Rp record: the stroke waveform (peak = amp_frac) + sensor noise, in codes."""
    sc = artifacts.SCENARIOS[scenario]
    t = np.arange(int(duration_s * artifacts.FS_HZ)) / artifacts.FS_HZ
    u = (t * cfg.beat_hz) % 1.0
    x = -amp_frac * cycle_shape(u, cfg.rise)
    x = x + artifacts.sensor_noise(len(t), sc, np.random.default_rng(seed))
    codes = sc.rp0_code * (1.0 + artifacts.quantize(x, sc.rp0_code))
    return benchlib.Run(path=Path("SIMULATED"), name=f"SIMULATED-bench-twin-{seed}", simulated=True,
                        test="A", distance_cm=cfg.distance_m * 100, shield=None, condition="open",
                        repeat=seed, fs=artifacts.FS_HZ, t=t, data={"rp": codes})


def predicted_snr(cfg: BenchConfig, amp_frac: float, scenario: str, n_seeds: int = 8,
                  duration_s: float = 300.0) -> tuple[float, float, float]:
    """Median and 10-90% range of the SNR that benchlib.analyze_channel (the team's own bench
    analysis) reports for 300 beats of this signal under the named noise scenario."""
    snr = [benchlib.analyze_channel(simulated_run(cfg, amp_frac, scenario, s, duration_s), "rp",
                                    cfg.beat_hz).snr for s in range(n_seeds)]
    lo, med, hi = np.percentile(snr, [10, 50, 90])
    return float(med), float(lo), float(hi)


# --------------------------------------------------------------------------- predictions
def sweep_range(fn, base: BenchConfig, sweep: dict | None = None) -> tuple[float, float]:
    """Min and max of fn(cfg) over every combination of the swept assumptions."""
    sweep = SWEEP if sweep is None else sweep
    keys = list(sweep)
    vals = [fn(replace(base, **dict(zip(keys, combo)))) for combo in itertools.product(*sweep.values())]
    return float(min(vals)), float(max(vals))


def predictions(n_seeds: int = 8) -> dict:
    rows, ratios = [], {}
    for d_cm in DISTANCES_CM:
        cfg = BenchConfig(distance_m=d_cm / 100)
        rp, lhr = pulse(cfg)
        lo, hi = sweep_range(lambda c: -pulse(c)[0], cfg)
        air = pulse(replace(cfg, in_bath=False))[0]
        clamp = clamped(cfg)
        mot = motion_per_mm(cfg)
        mlo, mhi = sweep_range(lambda c: abs(pulse(c)[0] / (motion_per_mm(c) * 0.1)), cfg, MOTION_SWEEP)
        air_cfg = replace(cfg, in_bath=False)
        row = {
            "distance_cm": d_cm,
            "pulse_rp_ppm": -rp * 1e6, "pulse_rp_ppm_lo": lo * 1e6, "pulse_rp_ppm_hi": hi * 1e6,
            "pulse_rp_codes": -rp * artifacts.RP0_CODE,
            "pulse_lhr_ppm": lhr * 1e6 + 0.0,  # + 0.0 turns -0.0 into 0.0
            "lhr_over_rp": lhr / rp,
            "lhr_over_rp_air": pulse(air_cfg)[1] / air,
            "static_rp_ppm": -static(cfg) * 1e6,
            "clamp_ratio": clamp / rp,
            "bath_over_air": rp / air,
            "motion_ppm_per_mm": mot * 1e6,  # positive: Rp rises as the gap grows (less loss)
            "pulse_over_motion_0p1mm": abs(rp / (mot * 0.1)),
            "pulse_over_motion_lo": mlo, "pulse_over_motion_hi": mhi,
        }
        for name, spec in SHIELDS:
            row[f"shield:{name}"] = shield_factor(spec, cfg)
        row["snr:noise-only"] = predicted_snr(cfg, 0.0, "external-mid", n_seeds)[0]
        for sc in NOISE:
            med, slo, shi = predicted_snr(cfg, -rp, sc, n_seeds)
            row[f"snr:{sc}"], row[f"snr_lo:{sc}"], row[f"snr_hi:{sc}"] = med, slo, shi
            row[f"snr_clamped:{sc}"] = predicted_snr(cfg, -clamp, sc, n_seeds)[0]
        rows.append(row)
    ratios["7cm_over_3cm"] = rows[2]["pulse_rp_ppm"] / rows[0]["pulse_rp_ppm"]
    ratios["7cm_over_3cm_range"] = sweep_range(
        lambda c: pulse(replace(c, distance_m=0.07))[0] / pulse(replace(c, distance_m=0.03))[0],
        BenchConfig())
    ratios["5cm_over_3cm"] = rows[1]["pulse_rp_ppm"] / rows[0]["pulse_rp_ppm"]
    return {"rows": rows, "ratios": ratios, "inductance_uh": _L_H * 1e6, "n_seeds": n_seeds}


def _fmt(x: float, sig: int = 2) -> str:
    if x == 0 or not math.isfinite(x):
        return f"{x:g}"
    mag = math.floor(math.log10(abs(x)))
    return f"{round(x, -mag + sig - 1):,.{max(0, sig - 1 - mag)}f}"


def render_md(p: dict) -> str:
    r = p["rows"]
    by = {row["distance_cm"]: row for row in r}
    nom = BenchConfig()
    out = io.StringIO()
    w = out.write
    w("# PREDICTIONS-BENCH.md - pre-registered bench predictions (SIMULATED / MODELED)\n\n")
    w("Written by `python research/ml/twin/bench_twin.py` before any external-coil or phantom data "
      "existed (mission/STATE.md reconciliation row 12; MISSION.md 8.7). Do not edit by hand: "
      "`--check` fails if this file differs from the script output. After merge the commit is "
      "tagged `bench-predictions-v1` and the hash is logged in mission/STATE.md. When real data "
      "lands, F19 plots these predictions against it, right or wrong.\n\n")
    w("Every number below is a model output (label: SIMULATED). The phantom geometry, tank "
      "frequency and Q are not documented yet (NEEDS-FROM-TEAM rows 4, 9, 10, 12), so each is a "
      "swept assumption; see `BenchConfig` and `SWEEP` in bench_twin.py.\n\n")
    w("## Nominal set-up\n")
    w(f"93 mm spiral (15 loops, 27.0-46.5 mm; twin inductance {p['inductance_uh']:.1f} uH), "
      f"{nom.freq_hz/1e6:.2f} MHz (the twin L with the logbook C4 = 330 pF; parasitic capacitance "
      f"would lower it), loaded Q {nom.q_loaded:g}. Tub of {nom.sal_bath_pct}% saline "
      f"({nom.water_depth_m*100:g} cm deep, floor {nom.floor_m*100:g} cm above the coil face, the "
      "balloon held up inside the bath) with a "
      f"{nom.muscle_m*100:g} cm layer of {nom.sal_muscle_pct}% saline on the floor. Balloon of "
      f"{nom.sal_blood_pct}% saline, {nom.balloon_radius_m*200:g} cm across, on the coil axis; distance "
      f"= coil face to the balloon's near side. {nom.stroke_ml:g} mL per stroke at 60 bpm, 300 beats. "
      f"Sweep: frequency {F_C4_330/1e6:.2f} / {F_C4_150/1e6:.2f} / 4.0 MHz (C4 = 330 pF, C4 = 150 pF, "
      "the pad plan), Q 15/30/60, 1/3.5/5 mL reaching the balloon, balloon 2.5/3/4 cm across, "
      "distance to the near side or to the centre.\n\n")
    w("## P1. Per-beat Rp dip (pulsing, no shield)\n")
    w("| Distance | Nominal dRp/Rp | Range over the sweep | Nominal, in codes at Rp 55,600 |\n|---|---|---|---|\n")
    for row in r:
        w(f"| {row['distance_cm']:g} cm | {_fmt(row['pulse_rp_ppm'])} ppm | "
          f"{_fmt(row['pulse_rp_ppm_lo'])} to {_fmt(row['pulse_rp_ppm_hi'])} ppm | "
          f"{_fmt(row['pulse_rp_codes'])} codes |\n")
    w("\nRp falls when the balloon fills (more saline, more eddy loss). The code column uses the "
      "onboard coil's baseline (55,600) only as a scale; the external coil's Rp code is unknown.\n\n")
    a = p["ratios"]
    lo, hi = a["7cm_over_3cm_range"]
    w("## P2. Shape with distance (the sharpest prediction)\n")
    w(f"The 7 cm pulse is {_fmt(a['7cm_over_3cm'])} x the 3 cm pulse (5 cm: "
      f"{_fmt(a['5cm_over_3cm'])} x). Over the whole sweep this ratio stays within {_fmt(lo)} to "
      f"{_fmt(hi)}: frequency, Q and stroke volume cancel in it, so only the geometry moves it. "
      "If the measured 3/5/7 cm pulses fall off much more slowly than this, the signal is not "
      "eddy-current loss in the balloon (look at motion or capacitive pickup first).\n\n")
    w("## P3. Predicted beat SNR after 300 beats (benchlib.analyze_channel, the bench analysis itself)\n")
    w("| Distance | external-mid (primary) | external-optimistic | onboard-measured | clamped, external-mid |\n|---|---|---|---|---|\n")
    for row in r:
        cells = [f"{_fmt(row['snr:' + sc])} ({_fmt(row['snr_lo:' + sc])}-{_fmt(row['snr_hi:' + sc])})"
                 for sc in NOISE]
        w(f"| {row['distance_cm']:g} cm | {' | '.join(cells)} | {_fmt(row['snr_clamped:external-mid'])} |\n")
    w(f"\nMedian (10-90% over {p['n_seeds']} noise seeds), nominal set-up. The three noise scenarios "
      "are artifacts.py's: `onboard-measured` is calibrated to the onboard coil, the two external "
      "ones are team assumptions until SV-T02 measures the real floor. SNR scales with the pulse, so "
      "the P1 range moves these numbers by the same factor. Read every SNR against the noise-only "
      f"value: with no beat at all this estimator gives a median of {_fmt(r[1]['snr:noise-only'])} "
      "(the lock-in amplitude of pure noise is not zero), so values near it mean no beat.\n\n")
    m5 = by[5.0]
    w("## P4. Go/no-go criteria (SV-T08 to SV-T11), as predicted\n")
    w(f"- **SV-T08 (a), pulse at 5 cm, SNR >= 3:** predicted SNR {_fmt(m5['snr:external-mid'])} with "
      f"external-mid noise; {_fmt(m5['snr:onboard-measured'])} with onboard-measured noise. "
      f"Prediction at the nominal set-up: {'PASS' if m5['snr:external-mid'] >= 3 else 'FAIL'} if the "
      "external coil reaches the external-mid floor; "
      f"{'PASS' if m5['snr:onboard-measured'] >= 3 else 'FAIL'} at the onboard noise level. With "
      "external-mid noise, SNR 3 needs a 5 cm pulse of about "
      f"{_fmt(3 / m5['snr:external-mid'] * m5['pulse_rp_ppm'])} ppm, inside the P1 range, so the "
      "outcome turns on the real Q, frequency and stroke.\n")
    w(f"- **SV-T09 (b), pulse vs motion:** moving the whole phantom 1 mm away raises Rp by "
      f"{_fmt(m5['motion_ppm_per_mm'])} ppm (less loss) at 5 cm, so a 0.1 mm beat-locked motion gives "
      f"{_fmt(m5['motion_ppm_per_mm'] * 0.1)} ppm, and the pulse is {_fmt(m5['pulse_over_motion_0p1mm'])} x "
      f"that (range {_fmt(m5['pulse_over_motion_lo'])} to {_fmt(m5['pulse_over_motion_hi'])} x over "
      "the tub layout, floor gap and layer thickness). Prediction: FAIL (rule: pulse at least the "
      "scaled motion signal) whenever the spacer moves the whole tub, because the tub's own loss "
      "changes far more per mm than the balloon's pulse. Test B separates the two only if the spacer "
      "moves the balloon alone, a protocol question for the team.\n")
    w(f"- **SV-T10 (c), clamp:** if the measured balloon is downstream of the clamp, the clamped "
      f"pulse is {_fmt(m5['clamp_ratio'] * 100)}% of the open pulse at 5 cm ({nom.clamp_leak:.0%} leak "
      "assumed; the bypass balloon 40 cm away adds almost nothing). Prediction: PASS (rule: at most "
      "50%). If the measured balloon is upstream of the clamp, the model makes no prediction: the "
      "pulse there can stay or grow (NEEDS-FROM-TEAM row 12).\n")
    w("- **SV-T11 (d), shield on/off:** share of the eddy pulse that survives each shield at 5 cm:\n\n")
    w("| Shield | Pulse kept |\n|---|---|\n")
    for name, _ in SHIELDS:
        w(f"| {name} | {_fmt(m5['shield:' + name] * 100)}% |\n")
    w("\nA solid metal sheet at these frequencies removes almost all of the eddy pulse, so a solid "
      "grounded shield is predicted to FAIL SV-T11 (rule: keep at least 50%); a grounded resistive "
      "film is predicted to PASS. The team's shield material is UNDOCUMENTED (reconciliation rows 4, "
      "5); the comb is not modeled.\n\n")
    w("## P5. Which channel carries the pulse\n")
    w("Inside the bath the first-order L/LHR term cancels (balloon and bath saline have the same "
      f"permittivity, so dLHR/LHR = {_fmt(abs(m5['pulse_lhr_ppm']))} ppm); for a balloon in air it is "
      f"{_fmt(abs(m5['lhr_over_rp_air']))} x the Rp change, downward. The second-order eddy term is "
      "smaller still (about (a / skin depth)^2 / 10 of the loss term, signal_estimate.py). "
      "Prediction: the beat shows in Rp, and any eddy beat in L/LHR is below 0.1% of the Rp beat in "
      "ppm. A clear beat in L/LHR points to capacitive coupling or motion, not to eddy loss.\n\n")
    w("## P6. Balloon alone in air vs inside the bath\n")
    w(f"Inside the 0.1% bath the pulse is {_fmt(by[5.0]['bath_over_air'])} x the same balloon in air "
      "(the stroke pushes aside bath saline, so only the conductivity difference counts). The muscle "
      "layer does not change the pulse in this model; it changes only the static reading "
      f"(placing the whole phantom on the coil, nominal layout: {_fmt(by[5.0]['static_rp_ppm'])} "
      "ppm).\n\n")
    w("## What would prove the model wrong\n")
    w("P2 (fall-off shape), P5 (Rp not LHR) and P6 (bath/air ratio) do not depend on the unknown "
      "frequency, Q or stroke volume. A clear miss on any of them falsifies the mechanism, not just a "
      "parameter. A miss on P1 or P3 alone most likely means a parameter is off (Q, frequency, "
      "balloon size or the real noise floor), which the bench values then pin down.\n\n")
    w("## Limits\n")
    w("Weak-coupling, first-order model; balloon as a sphere on the coil axis (an off-axis balloon "
      "gives a smaller pulse); tub as an equal-area cylinder; 25 C conductivities (about +2% per C); "
      "no capacitive term (MISSION.md 8.2 keeps it parametric); the solid-shield factor is the "
      "on-axis field through an infinite sheet (PR #59 method). Noise scenarios other than "
      "`onboard-measured` are assumptions.\n")
    return out.getvalue()


def render_csv(p: dict) -> str:
    out = io.StringIO()
    keys = list(p["rows"][0])
    wr = csv.DictWriter(out, fieldnames=keys, lineterminator="\n")
    wr.writeheader()
    for row in p["rows"]:
        wr.writerow({k: (f"{v:.6g}" if isinstance(v, float) else v) for k, v in row.items()})
    return out.getvalue()


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true", help="fail if the committed outputs are stale")
    args = ap.parse_args(argv)
    p = predictions()
    md, table = render_md(p), render_csv(p)
    if args.check:
        stale = [str(f.relative_to(ROOT)) for f, txt in ((PRED_MD, md), (PRED_CSV, table))
                 if not f.exists() or f.read_text(encoding="utf-8") != txt]
        if stale:
            print("stale: " + ", ".join(stale) + " (run python research/ml/twin/bench_twin.py)")
            return 1
        print("bench predictions up to date")
        return 0
    PRED_CSV.parent.mkdir(parents=True, exist_ok=True)
    PRED_MD.write_text(md, encoding="utf-8")
    PRED_CSV.write_text(table, encoding="utf-8")
    print(md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
