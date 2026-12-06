"""Solid grounded shield: does it also block the magnetic (eddy-current) signal? (MODELED)

Question (issue #52, team lead directive 2026-12-06)
    The team lead chose a SOLID, GROUNDED shield. Its placement is UNDOCUMENTED;
    this model takes the worst case, a sheet in the signal path (between the coil
    and the phantom). A sheet BEHIND the coil is not modeled here.
    At the coil's real frequency, compare the sheet thickness with the skin depth
    of its metal, and estimate how much of the eddy-current signal gets through.

Inputs
    None. Every input is an assumption in ASSUMPTIONS below. The real shield's
    material, thickness and size are UNDOCUMENTED (NEEDS-FROM-TEAM.md). Change the
    values and re-run once the team reports them.

Outputs
    - Printed tables (stdout).
    - research/analysis/results/MODELED-shield-attenuation.csv
    - research/figures/MODELED-shield-attenuation.png

Run
    python research/analysis/shield_attenuation.py

Plain-language explanation (for judges)
    The coil's magnetic field changes direction millions of times a second. A
    solid metal sheet in that field is one big closed loop, so the changing field
    drives a circulating current in the sheet. That current makes its own field,
    which points the opposite way and cancels most of the coil's field on the far
    side. This is the same eddy-current effect we want to see in salt water, but
    metal conducts about 50 million times better than saline, so the cancellation
    is almost total.

    A common mistake is to say "the foil is thinner than its skin depth, so the
    field goes through." That rule is for a plane wave. Our coil is a small loop
    a few cm away (near field), and for that case what matters is the sheet's
    total conductance (conductivity x thickness) times the frequency times the
    coil size. Even foil much thinner than a skin depth blocks almost all of the
    field.

    Our sensor measures energy lost in the salt water, which scales with the
    field squared. So if the sheet lets through 1% of the field, we keep only
    0.01% of the signal.

    A grounded sheet with HIGH resistance (a resistive film, for example carbon
    conductive paint or anti-static film) can still drain the electric charge
    that causes capacitive coupling, but it is too resistive to carry the big
    circulating current. That kind of sheet is "solid and grounded" and still
    lets the magnetic field through. The script computes how resistive it must be.

Method (quasi-static electromagnetism, DERIVED)
    1. Skin depth delta = 1 / sqrt(pi f mu0 sigma).
    2. Split the field of a circular loop (radius a) into spatial frequencies k
       (Hankel transform). On the coil axis at distance d:
           Bz(d) ~ integral_0^inf k J1(k a) T(k) exp(-k d) dk
       with T(k) = 1 with no shield.
    3. A flat conducting slab (thickness t, conductivity sigma, non-magnetic)
       transmits each k with (exact quasi-static slab solution)
           T(k) = 4 k g exp(-g t) / ((k + g)^2 - (k - g)^2 exp(-2 g t)),
           g = sqrt(k^2 + j omega mu0 sigma).
       For t << delta this becomes T = 1 / (1 + j omega mu0 sigma t / (2 k)),
       so the sheet conductance sigma*t (= 1 / sheet resistance) controls it,
       not t/delta.
    4. Field ratio = |Bz with shield| / |Bz without|. Eddy-current signal
       (power lost in the target) scales with field^2, so signal ratio =
       field ratio^2. Uses the on-axis field as a proxy for the field over the
       target; the sheet is assumed much wider than the coil (worst case).
    5. Resistive-film threshold: the film passes the field when
       omega mu0 a / (2 R_s) << 1. For >= 90% field (>= 81% signal) we
       solve for R_s numerically.

Limits (say these to judges)
    - Infinite flat sheet; a sheet only as wide as the coil blocks a bit less.
    - Does not model how the sheet loads the coil itself (it lowers L and Rp at
      baseline). Expect a big baseline jump when a metal sheet is added.
    - Conductivities are handbook values; foil alloys are slightly lower.
    - The 93 mm coil value is the logbook's "93 mm coil", read as diameter.
"""
from __future__ import annotations

import csv
import math
from pathlib import Path

import numpy as np
from scipy import integrate, special

MU0 = 4e-7 * math.pi
ROOT = Path(__file__).resolve().parents[2]

ASSUMPTIONS = {
    # Frequencies: 0.9-1.8 MHz onboard-coil estimate (PROJECT-RECONSTRUCTION.md s.3,
    # derived from LHR=382,549 and SENSOR_DIV 2-3); 2-6 MHz external-coil scenarios
    # (same file). None is measured.
    "freqs_hz": [0.9e6, 1.8e6, 2e6, 4e6, 6e6],
    # Coil radii: 2.5 cm = the 5 cm coil in signal_estimate.py; 4.65 cm = the
    # logbook's 93 mm coil, read as diameter (UNDOCUMENTED).
    "coil_radii_m": [0.025, 0.0465],
    "depths_m": [0.03, 0.05, 0.07],
}

# Candidate shields. Conductivities are handbook values (copper: IACS 5.8e7 S/m;
# aluminum foil alloy: assumed 3.5e7 S/m). Thicknesses are typical products, NOT
# the team's shield, which is UNDOCUMENTED.
SHIELDS = [
    {"name": "Al foil, household (16 um, assumed)", "sigma": 3.5e7, "t": 16e-6},
    {"name": "Al foil, heavy duty (24 um, assumed)", "sigma": 3.5e7, "t": 24e-6},
    {"name": "Cu foil/tape (35 um, assumed)", "sigma": 5.8e7, "t": 35e-6},
    {"name": "Resistive film 10 ohm/sq", "rs": 10.0},
    {"name": "Resistive film 100 ohm/sq", "rs": 100.0},
    {"name": "Resistive film 1000 ohm/sq", "rs": 1000.0},
]

FILM_T = 10e-6  # nominal film thickness used to turn sheet resistance into sigma


def skin_depth(f: float, sigma: float) -> float:
    """Skin depth in metres for a non-magnetic conductor."""
    return 1.0 / math.sqrt(math.pi * f * MU0 * sigma)


def slab_transmission(k, f: float, sigma: float, t: float):
    """Quasi-static transmission of spatial frequency k through a conducting slab.

    Returned relative to the same thickness of empty space (factor exp(k t)),
    so sigma -> 0 gives exactly 1.
    """
    k = np.asarray(k, dtype=complex)
    g = np.sqrt(k**2 + 1j * 2 * math.pi * f * MU0 * sigma)
    e1 = np.exp(-g * t)
    return 4 * k * g * e1 * np.exp(k * t) / ((k + g) ** 2 - (k - g) ** 2 * e1**2)


def _axial_field(a: float, d: float, trans=None) -> complex:
    """Relative on-axis Bz of a loop at distance d, optionally through a slab."""
    def integrand(k, part):
        val = k * special.j1(k * a) * math.exp(-k * d)
        if trans is not None:
            val = val * complex(trans(k))
        return val.real if part == 0 else val.imag

    upper = 60.0 / d
    re = integrate.quad(integrand, 0, upper, args=(0,), limit=400)[0]
    im = integrate.quad(integrand, 0, upper, args=(1,), limit=400)[0] if trans else 0.0
    return complex(re, im)


def field_ratio(f: float, a: float, d: float, sigma: float, t: float) -> float:
    """|B with shield| / |B without| on the coil axis at distance d."""
    free = _axial_field(a, d)
    shielded = _axial_field(a, d, lambda k: slab_transmission(k, f, sigma, t))
    return abs(shielded) / abs(free)


def shield_sigma_t(shield: dict) -> tuple[float, float]:
    if "rs" in shield:
        return 1.0 / (shield["rs"] * FILM_T), FILM_T
    return shield["sigma"], shield["t"]


def min_film_resistance(f: float, a: float, d: float, target_field: float = 0.9) -> float:
    """Smallest sheet resistance (ohm/sq) that still passes target_field of the field."""
    lo, hi = 1e-3, 1e6  # ohm/sq, log bisection
    for _ in range(60):
        mid = math.sqrt(lo * hi)
        r = field_ratio(f, a, d, 1.0 / (mid * FILM_T), FILM_T)
        if r >= target_field:
            hi = mid
        else:
            lo = mid
    return hi


def capacitive_drain_ratio(rs: float, f: float, squares: float = 5.0, c_couple: float = 10e-12) -> float:
    """Film resistance to ground divided by the coupling capacitor's reactance.

    Rough electrostatic check: the grounded film blocks capacitive coupling well
    when the resistance from any point of the film to ground (rs x number of
    squares along the path) is much smaller than 1 / (omega C) of the stray
    coil-to-body capacitance. Ratio << 1 means the film still drains the charge.
    c_couple = 10 pF and 5 squares are ASSUMED round numbers (UNMEASURED).
    """
    return rs * squares * 2 * math.pi * f * c_couple


def run():
    A = ASSUMPTIONS
    rows = []
    print("MODELED (physics estimate, not measured). Team shield material/thickness UNDOCUMENTED.\n")

    print("Skin depth (um):")
    for f in A["freqs_hz"]:
        print(f"  {f/1e6:3.1f} MHz  copper {skin_depth(f, 5.8e7)*1e6:6.1f}   aluminum {skin_depth(f, 3.5e7)*1e6:6.1f}")

    print("\nSignal kept (eddy power ratio = field ratio^2), d = 3 cm:")
    for s in SHIELDS:
        sigma, t = shield_sigma_t(s)
        for a in A["coil_radii_m"]:
            for f in A["freqs_hz"]:
                for d in A["depths_m"]:
                    fr = field_ratio(f, a, d, sigma, t)
                    rows.append({
                        "shield": s["name"],
                        "sheet_resistance_ohm_sq": round(1.0 / (sigma * t), 6),
                        "t_over_skin_depth": round(t / skin_depth(f, sigma), 4),
                        "coil_radius_cm": round(a * 100, 2),
                        "freq_mhz": f / 1e6,
                        "depth_cm": round(d * 100, 2),
                        "field_ratio": f"{fr:.3e}",
                        "signal_ratio": f"{fr**2:.3e}",
                        "signal_loss_db": round(-20 * math.log10(fr), 1),
                    })
                    if d == 0.03:
                        print(f"  {s['name']:<38} a={a*100:4.2f} cm {f/1e6:3.1f} MHz "
                              f"t/delta={t/skin_depth(f, sigma):6.3f}  field {fr:8.2e}  signal {fr**2:8.2e}")

    print("\nMinimum resistive-film sheet resistance to keep >= 90% of field (>= 81% signal), d = 3 cm:")
    film = []
    for a in A["coil_radii_m"]:
        for f in A["freqs_hz"]:
            rs = min_film_resistance(f, a, 0.03)
            film.append((a, f, rs))
            print(f"  a={a*100:4.2f} cm  {f/1e6:3.1f} MHz  R_s >= {rs:7.1f} ohm/sq")

    print("\nElectrostatic drain check (film R to ground / coupling reactance; ASSUMED 10 pF, 5 squares):")
    for rs in (10.0, 100.0, 1000.0, 10000.0):
        ratios = "  ".join(f"{f/1e6:3.1f} MHz {capacitive_drain_ratio(rs, f):6.3f}"
                           for f in (0.9e6, 2e6, 6e6))
        print(f"  {rs:7.0f} ohm/sq: {ratios}")

    out = ROOT / "research" / "analysis" / "results" / "MODELED-shield-attenuation.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"\nWrote {out.relative_to(ROOT)}")
    plot(film)
    return rows, film


def plot(film):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    rs_grid = np.logspace(-4, 4, 70)
    fig, ax = plt.subplots(figsize=(7, 4.5), dpi=300)
    for a, f, ls in [(0.0465, 2e6, "-"), (0.0465, 6e6, "--"), (0.025, 2e6, ":")]:
        sig = [field_ratio(f, a, 0.03, 1.0 / (r * FILM_T), FILM_T) ** 2 for r in rs_grid]
        ax.loglog(rs_grid, sig, ls, color="#1f5f8b",
                  label=f"coil radius {a*100:.2f} cm, {f/1e6:.0f} MHz")
    for s in SHIELDS[:3]:
        r = 1.0 / (s["sigma"] * s["t"])
        ax.axvline(r, color="#b04a2f", lw=0.8)
        ax.text(r * 1.15, 2e-7, s["name"].split(" (")[0], rotation=90, fontsize=6, color="#b04a2f")
    ax.set_xlabel("Shield sheet resistance (ohm per square)")
    ax.set_ylabel("Eddy-current signal kept (fraction)")
    ax.set_ylim(1e-7, 1.5)
    ax.set_title("MODELED: signal kept through a solid grounded shield, target at 3 cm", fontsize=9)
    ax.legend(fontsize=7, loc="lower right")
    ax.grid(True, which="both", lw=0.3, alpha=0.5)
    fig.tight_layout()
    out = ROOT / "research" / "figures" / "MODELED-shield-attenuation.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out)
    print(f"Wrote {out.relative_to(ROOT)}")


if __name__ == "__main__":
    run()
