"""Physics estimate: how big should the MagPerf signal be? (MODEL ESTIMATE, not measured)

Question
    How much should the coil's Rp (energy loss) and LHR (inductance / frequency)
    change when saline under the coil is pulsing (open vessel) versus not pulsing
    (blocked vessel), at 3, 5 and 7 cm, with and without a shield? How does that
    modeled signal compare with the 2026-10-24 onboard-coil baseline spread?

Inputs
    None. All inputs are assumptions listed in ASSUMPTIONS below. Change them and re-run.

Outputs
    - Printed tables (stdout).
    - research/analysis/signal-estimate-SIMULATED.csv
    - research/figures/signal-estimate-SIMULATED.png

Run
    python research/analysis/signal_estimate.py

Plain-language explanation (for judges)
    The coil makes a magnetic field that changes direction millions of times a
    second. When that field passes through salty water, it pushes tiny circular
    electric currents ("eddy currents") around inside the water. Those currents
    waste a little energy as heat, and the sensor sees that wasted energy as a
    drop in Rp. More salt, more water, a stronger field, or a higher frequency
    means more wasted energy.

    The field gets weaker very fast with distance (roughly 1/distance^3 for the
    field, so about 1/distance^6 for the wasted energy). That is why 7 cm is much
    harder than 3 cm.

    Key point: a clot does not change how salty the water is. Blocked saline is
    still there, it just stops moving. So the sensor cannot tell "blocked" from
    "open" by a constant reading. What changes is the PULSE: in an open vessel the
    balloon/vessel swells a little with every beat, so the amount of salt water
    under the coil goes up and down. When blocked, that up-and-down stops. The
    signal is therefore the small per-beat wobble, which is why we average many
    beats (beat-synced averaging): averaging N beats cuts independent random noise
    by sqrt(N). The available 380-count variation is between-baseline drift, not
    measured within-run noise, so it cannot establish a detection limit.

Method (textbook physics, low-frequency limit)
    1. Saline conductivity from NaCl molar conductivity at 25 C (Kohlrausch table,
       interpolated). 0.45% NaCl comes out near 0.84 S/m.
    2. Skin depth delta = 1/sqrt(pi f mu0 sigma). For saline at 6 MHz delta is
       about 23 cm, much larger than the vessel, so the "weak coupling" formula
       applies: eddy-current power is proportional to sigma * omega^2 * B^2.
    3. Coil field from the exact circular-loop formula (elliptic integrals).
    4. Eddy power in a sphere (balloon) or a horizontal tube (vessel), turned into
       an added series resistance dRs of the coil; then dRp/Rp = -dRs/Rs with
       Rs = omega*L/Q. The number of turns cancels out.
    5. Pulsatile signal = d(dRs)/dV * pulse volume. Sphere loss scales as a^5, so
       a 10% volume pulse gives about a 5/3 * 10% = 17% change of the vessel's
       own loss. Tube loss scales as a^4 (2x the volume fraction).
    6. Inductance (LHR) part of the eddy effect is smaller than the resistive part
       by about (a/delta)^2/10, so it is printed but expected to be negligible.
    7. C4 was described as 330 pF in the 2026-10-30 logbook. With no measured
       coil inductance, that value alone cannot determine tank frequency; the
       2-6 MHz frequencies below are scenarios, not measurements.
    8. The team lead selected a solid, grounded shield on 2026-12-06. The
       35 um copper calculation below is only an illustrative material /
       thickness scenario, not a measured description of that shield.

Sources (verified with scripts/research.py doi)
    - Griffiths H. Magnetic induction tomography. Meas Sci Technol 2001.
      doi:10.1088/0957-0233/12/8/319  (weak-coupling scaling, signal ~ omega*sigma)
    - Gabriel S, Lau R, Gabriel C. The dielectric properties of biological tissues II.
      Phys Med Biol 1996. doi:10.1088/0031-9155/41/11/002  (tissue conductivity check)
    - NaCl molar conductivity table: standard chemistry handbook values (CRC Handbook
      of Chemistry and Physics, "Equivalent conductivity of electrolytes in aqueous
      solution"). Edition/page NOT yet verified in this repo.

All numbers produced here are a MODEL ESTIMATE (SIMULATED), not bench data.
"""

from __future__ import annotations

import csv
import math
from pathlib import Path

import numpy as np
from scipy.special import ellipe, ellipk

MU0 = 4e-7 * math.pi
ROOT = Path(__file__).resolve().parents[2]

# ---------------------------------------------------------------------------
# ASSUMPTIONS (all unconfirmed; change and re-run)
# ---------------------------------------------------------------------------
ASSUMPTIONS = {
    "coil_radius_m": 0.025,        # external coil radius (5 cm diameter), unknown
    "wire_radius_m": 0.25e-3,      # wire radius, unknown
    "coil_Q": 30.0,                # loaded quality factor of the tank, unknown (sweep 15-60)
    "sensor_freq_hz": [2e6, 4e6, 6e6],  # scenarios; expected 2-6 MHz range, not measured
    "tank_capacitance_f": 330e-12,  # C4 described in the 2026-10-30 logbook; installed value unconfirmed
    "distances_m": [0.03, 0.05, 0.07],
    "balloon_radius_m": 0.015,     # balloon modeled as a sphere, 3 cm diameter
    "balloon_pulse_frac": 0.10,    # volume change per beat, open vessel (10%)
    "tube_radius_m": 0.005,        # vessel tube inner radius (10 mm ID)
    "tube_length_m": 0.10,         # tube length under the coil, centered on axis
    "tube_pulse_frac": 0.05,       # cross-section area change per beat (5%)
    "vessel_saline_pct": 0.45,     # "blood"
    "background_saline_pct": 0.35, # "muscle" around the vessel (embedded case)
    "temp_note": "25 C; conductivity rises ~2%/C",
    # Between-baseline spread from PROJECT.md section 6 (onboard coil, 2026-10-24).
    "rp_counts": 55650.0,
    "rp_baseline_spread_counts": 380.0,
    "lhr_counts": 382549.0,
    "lhr_baseline_spread_counts": 9.0,
    # Shield
    "shield_thickness_m": 35e-6,   # illustrative 1 oz copper; actual shield unknown
    "copper_sigma": 5.8e7,
}

# NaCl molar conductivity at 25 C, S cm^2 / mol, vs concentration mol/L.
_NACL_C = np.array([0.0, 0.0005, 0.001, 0.005, 0.01, 0.02, 0.05, 0.1])
_NACL_LAMBDA = np.array([126.4, 124.5, 123.7, 120.6, 118.5, 115.8, 111.1, 106.7])
NACL_MOLAR_MASS = 58.44  # g/mol


def saline_sigma(pct_w_v: float) -> float:
    """Conductivity (S/m) of NaCl saline at 25 C for a % w/v concentration."""
    c = pct_w_v * 10.0 / NACL_MOLAR_MASS  # g/100 mL -> mol/L
    lam = float(np.interp(c, _NACL_C, _NACL_LAMBDA))  # S cm^2/mol
    return c * lam * 0.1  # (mol/L * S cm^2/mol) = 1e-3 S/cm = 0.1 S/m


def skin_depth(f: float, sigma: float) -> float:
    return 1.0 / math.sqrt(math.pi * f * MU0 * sigma)


def resonant_inductance(f: float, capacitance: float) -> float:
    """LC inductance required for a stated frequency and capacitance."""
    return 1.0 / ((2 * math.pi * f) ** 2 * capacitance)


def loop_field_per_amp(R: float, rho: np.ndarray, z: float):
    """(B_rho, B_z) in tesla per amp for a 1-turn loop of radius R at height z, radius rho."""
    rho = np.asarray(rho, dtype=float)
    rho = np.where(rho < 1e-9, 1e-9, rho)
    alpha2 = R**2 + rho**2 - 2 * R * rho + z**2
    beta2 = R**2 + rho**2 + 2 * R * rho + z**2
    k2 = 1 - alpha2 / beta2
    K, E = ellipk(k2), ellipe(k2)
    C = MU0 / math.pi
    beta = np.sqrt(beta2)
    bz = C / (2 * alpha2 * beta) * ((R**2 - rho**2 - z**2) * E + alpha2 * K)
    brho = C * z / (2 * alpha2 * beta * rho) * ((R**2 + rho**2 + z**2) * E - alpha2 * K)
    return brho, bz


def coil_inductance_1turn(R: float, a_w: float) -> float:
    return MU0 * R * (math.log(8 * R / a_w) - 2)


def drs_sphere(sigma, f, R, d, a):
    """Added series resistance (ohm, per turn^2) from a conductive sphere centered on axis at depth d."""
    w = 2 * math.pi * f
    br, bz = loop_field_per_amp(R, np.array([0.0]), d)
    b2 = float(br[0] ** 2 + bz[0] ** 2)
    return sigma * w**2 * b2 * 2 * math.pi * a**5 / 15


def drs_tube(sigma, f, R, d, a, length, n=401):
    """Added series resistance (ohm, per turn^2) from a horizontal tube under the coil at depth d."""
    w = 2 * math.pi * f
    x = np.linspace(-length / 2, length / 2, n)
    br, bz = loop_field_per_amp(R, np.abs(x), d)  # br is along the tube, bz is transverse
    per_len = bz**2 * math.pi * a**4 / 4 + br**2 * math.pi * a**4 / 8
    return sigma * w**2 * float(np.trapezoid(per_len, x) if hasattr(np, "trapezoid") else np.trapz(per_len, x))


def main():
    A = ASSUMPTIONS
    R, aw, Q = A["coil_radius_m"], A["wire_radius_m"], A["coil_Q"]
    L1 = coil_inductance_1turn(R, aw)
    s_v = saline_sigma(A["vessel_saline_pct"])
    s_bg = saline_sigma(A["background_saline_pct"])

    print("MODEL ESTIMATE (SIMULATED) - not measured data\n")
    print("Saline conductivity at 25 C:")
    for p in (0.1, 0.35, 0.45, 0.9):
        print(f"  {p:4.2f}% NaCl  sigma = {saline_sigma(p):.2f} S/m")
    print("\nSkin depth:")
    for f in A["sensor_freq_hz"]:
        print(f"  {f/1e6:4.1f} MHz  saline 0.45%: {skin_depth(f, s_v)*100:5.1f} cm   "
              f"copper: {skin_depth(f, A['copper_sigma'])*1e6:5.1f} um")
    print(f"\nLC scenarios using C4={A['tank_capacitance_f']*1e12:.0f} pF "
          "(logbook value; installed value unconfirmed):")
    for f in A["sensor_freq_hz"]:
        implied_l = resonant_inductance(f, A["tank_capacitance_f"])
        print(f"  {f/1e6:4.1f} MHz requires L={implied_l*1e6:5.2f} uH; "
              "coil inductance has not been measured")

    rp_spread_fraction = A["rp_baseline_spread_counts"] / A["rp_counts"]
    lhr_baseline_fraction = A["lhr_baseline_spread_counts"] / A["lhr_counts"]
    print(f"\nBaseline reference spread (onboard coil): Rp {rp_spread_fraction*1e6:.0f} ppm, "
          f"LHR {lhr_baseline_fraction*1e6:.1f} ppm. Rp includes drift; neither is "
          "the external coil's measured per-beat noise.")

    rows = []
    for f in A["sensor_freq_hz"]:
        w = 2 * math.pi * f
        Rs1 = w * L1 / Q  # per turn^2; N cancels
        delta = skin_depth(f, s_v)
        for d in A["distances_m"]:
            for case, sig in (("in air", s_v), ("embedded in 0.35%", s_v - s_bg)):
                # Balloon (sphere): static = whole balloon; pulse = d/dV * dV
                a = A["balloon_radius_m"]
                static_b = drs_sphere(sig, f, R, d, a)
                pulse_b = static_b * (5 / 3) * A["balloon_pulse_frac"]
                # Tube: loss ~ a^4 -> d(loss)/loss = 2 * dA/A
                at, lt = A["tube_radius_m"], A["tube_length_m"]
                static_t = drs_tube(sig, f, R, d, at, lt)
                pulse_t = static_t * 2 * A["tube_pulse_frac"]
                for target, static, pulse, size in (("balloon", static_b, pulse_b, a),
                                                    ("tube", static_t, pulse_t, at)):
                    frac_static = static / Rs1          # = |dRp/Rp|
                    frac_pulse = pulse / Rs1
                    lhr_frac = frac_pulse / Q * (size / delta) ** 2 / 10  # reactive part, rough
                    rp_counts = frac_pulse * A["rp_counts"]
                    lhr_counts = lhr_frac * A["lhr_counts"]
                    ratio_to_spread = frac_pulse / rp_spread_fraction
                    hypothetical_beats_snr3 = (
                        math.inf if ratio_to_spread == 0 else (3 / ratio_to_spread) ** 2
                    )
                    rows.append({
                        "freq_MHz": f / 1e6, "distance_cm": d * 100, "target": target, "case": case,
                        "static_dRp_over_Rp_ppm": frac_static * 1e6,
                        "pulse_dRp_over_Rp_ppm": frac_pulse * 1e6,
                        "pulse_Rp_counts": rp_counts,
                        "pulse_LHR_counts_eddy": lhr_counts,
                        "ratio_to_baseline_spread_Rp": ratio_to_spread,
                        "hypothetical_beats_for_SNR3_if_spread_were_random": hypothetical_beats_snr3,
                    })

    print("\nPulsatile (open-vessel) Rp change per beat. Blocked vessel: ~0 (pulse stops).")
    print("freq  dist  target   case                pulse ppm   Rp counts  LHR cnt(eddy)  ratio to spread  hypothetical beats*")
    for r in rows:
        print(f"{r['freq_MHz']:4.0f}  {r['distance_cm']:3.0f}cm {r['target']:8s} {r['case']:18s} "
              f"{r['pulse_dRp_over_Rp_ppm']:10.2f} {r['pulse_Rp_counts']:10.3f} {r['pulse_LHR_counts_eddy']:12.2e} "
              f"{r['ratio_to_baseline_spread_Rp']:14.3g} "
              f"{r['hypothetical_beats_for_SNR3_if_spread_were_random']:18.3g}")
    print("*Illustration only: treats between-baseline spread as independent random noise; "
          "not a per-beat noise or detectability estimate.")

    print("\nShield sensitivity only (solid copper sheet, 35 um; not the confirmed team shield):")
    for f in A["sensor_freq_hz"]:
        dcu = skin_depth(f, A["copper_sigma"])
        # dRs ~ B^2 at the target; B is cut by ~exp(-t/delta) (absorption only, ignores reflection loss)
        att = math.exp(-2 * A["shield_thickness_m"] / dcu)
        print(f"  {f/1e6:4.1f} MHz: eddy signal multiplied by <= ~{att:.1e} "
              f"(illustrative solid sheet). Former slotted-comb design, not selected: "
              "~1x eddy signal, capacitive part reduced.")

    out_csv = ROOT / "research" / "analysis" / "signal-estimate-SIMULATED.csv"
    with out_csv.open("w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        wr.writeheader()
        for r in rows:
            wr.writerow({k: (f"{v:.6g}" if isinstance(v, float) else v) for k, v in r.items()})
    print(f"\nWrote {out_csv.relative_to(ROOT)}")

    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        return
    fig, ax = plt.subplots(figsize=(7, 4.5), dpi=150)
    dd = np.linspace(0.02, 0.08, 61)
    f = 6e6
    Rs1 = 2 * math.pi * f * L1 / Q
    for target, fn, style in (("balloon", lambda d: drs_sphere(s_v, f, R, d, A["balloon_radius_m"]) * (5 / 3) * A["balloon_pulse_frac"], "-"),
                              ("tube", lambda d: drs_tube(s_v, f, R, d, A["tube_radius_m"], A["tube_length_m"]) * 2 * A["tube_pulse_frac"], "--")):
        ax.semilogy(dd * 100, [fn(d) / Rs1 * 1e6 for d in dd], style, label=f"open {target}, per-beat change")
    ax.axhline(
        rp_spread_fraction * 1e6,
        color="k",
        lw=1,
        label="Onboard Rp baseline spread (not per-beat noise)",
    )
    for d in A["distances_m"]:
        ax.axvline(d * 100, color="0.85", lw=0.8)
    ax.set_xlabel("Coil to vessel distance (cm)")
    ax.set_ylabel("|dRp / Rp| (ppm)")
    ax.set_title("SIMULATED estimate, 6 MHz scenario; reference is baseline spread, not noise")
    ax.legend(fontsize=8)
    fig.tight_layout()
    out_png = ROOT / "research" / "figures" / "signal-estimate-SIMULATED.png"
    out_png.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_png)
    print(f"Wrote {out_png.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
