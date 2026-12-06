"""Phase 6 models: what MagPerf might measure (ALL OUTPUTS ARE SIMULATED, not measured).

Issue #31. Full documentation (10 fields per model): deliverables/models/MODEL-DOCS.md.

Run from a clean clone:
    python research/analysis/phase6_models.py

Outputs (every file name and figure is labeled SIMULATED):
    deliverables/models/m1-hematocrit-conductivity-SIMULATED.csv
    deliverables/models/m2-contrast-amplification-SIMULATED.csv
    deliverables/models/m1m2-hematocrit-pulse-scale-SIMULATED.csv
    deliverables/models/m4-windkessel-occlusion-SIMULATED.csv
    deliverables/models/m5-beats-to-detect-SIMULATED.csv
    research/figures/phase6-m1-m2-SIMULATED.png
    research/figures/phase6-m4-m5-SIMULATED.png

Plain-language summary (for judges)
-----------------------------------
These are "what would physics predict" calculations. None of them is a MagPerf
measurement. Each one gives a prediction that our bench tests can check.

M1  Hematocrit -> blood conductivity.
    Red blood cells block slow (low-frequency) electric current, like rocks in a
    stream. More cells (higher hematocrit) means less room for current, so blood
    conducts less. Fricke (1924) gave the formula; Zhao (1993) showed it fits real
    human blood from 20% to 60% hematocrit. We only use RATIOS, so we do not need
    to know the exact plasma conductivity.

M2  Conductivity -> how big the coil's pulse signal is.
    The coil's eddy-current loss is proportional to conductivity (Griffiths 2001).
    When a vessel sits inside other tissue, what the coil "sees" pulsing is the
    DIFFERENCE between the vessel and the tissue around it. If that difference is
    small, a small change in blood conductivity makes a big relative change in the
    signal. We call this the contrast amplification factor.

M3  Flow -> blood conductivity (qualitative only, no numbers).
    Flowing blood lines its red cells up, which changes conductivity in the flow
    direction (Hoetink 2004). Saline has no cells, so our saline phantom CANNOT show
    this effect. We have not verified the size of the effect, so we do not compute it.

M4  Clot -> pulse in each balloon (bench loop model).
    Our loop is a syringe pump, two balloons and a clot. We model it like an
    electric circuit (the "Windkessel" model, Westerhof 2009): balloons store
    volume like capacitors, narrow tubes resist flow like resistors. Prediction:
    a clot makes the balloon AFTER the clot pulse less, but the balloon BEFORE the
    clot pulse MORE. So where the coil sits decides the sign of the change.

M5  How many heartbeats are needed to notice the change.
    If one beat's signal is small compared with the noise, we must average many
    beats. The number grows with 1/(change x signal-to-noise)^2.

Mathematical methods are in each function's docstring.
"""

from __future__ import annotations

import csv
import math
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT_MODELS = ROOT / "deliverables" / "models"
OUT_FIG = ROOT / "research" / "figures"
RNG = np.random.default_rng(31)  # seeded so the Monte Carlo is reproducible
N_MC = 20000

# ---------------------------------------------------------------------------
# ASSUMPTIONS (change and re-run). Each is labeled with its status.
# ---------------------------------------------------------------------------
ASSUMPTIONS = {
    # M1. Fricke form factor gamma. gamma = 2 for non-conducting spheres (Maxwell / Fricke 1924).
    # Red cells are oblate discs; Hoetink 2004 uses oblate ellipsoids and orientation changes gamma.
    # The RANGE below is an ASSUMPTION (not taken from a paper) used for uncertainty.
    "gamma_range": (1.5, 2.0),
    "hct_reference": 0.45,              # reference hematocrit (decimal); illustrative
    "hct_grid": np.round(np.arange(0.20, 0.601, 0.05), 2),  # Zhao 1993 validated range 20-60%
    # M2. Phantom conductivities from the NaCl table used in PR #25 (CRC handbook values,
    # edition/page NOT yet verified). 0.45% "blood", 0.35% "muscle".
    "phantom_vessel_pct": 0.45,
    "phantom_background_pct": 0.35,
    "sigma_rel_uncertainty": 0.05,      # +/-5% (1 sd) per conductivity value: ASSUMPTION
    # M4. Dimensionless loop parameters. Real bench values are UNDOCUMENTED.
    "tau_values": (0.3, 1.0, 3.0),      # omega * R_out * C (beat frequency x loop time constant)
    "c2_over_c1": 1.0,                  # balloon 2 compliance / balloon 1 compliance
    "rc_over_rout_grid": np.logspace(-2, 2, 81),
    # M5. Detection test: two-sided alpha 0.05, power 0.80, independent beats (white noise).
    "z_alpha": 1.959964,
    "z_beta": 0.841621,
    # Per-beat SNR of the open-vessel Rp pulse (pulse amplitude / per-beat noise sd). Rp channel only:
    # the eddy-current part of an LHR pulse is ~1e-4 counts (signal-estimate.md item 6), so any LHR
    # pulse is capacitive/motion and M2 does not apply to it (see MODEL-DOCS M5 field 9).
    # 0.0037 is ILLUSTRATIVE ONLY = best-case 25 ppm pulse (10 MHz upper-limit case, signal-estimate.md, SIMULATED) /
    #          6,828 ppm (380/55,650 counts, PROJECT.md s.6, onboard coil). The 6,828 ppm is the
    #          spread BETWEEN baselines (drift), not per-beat noise. True per-beat noise is UNMEASURED.
    "snr_per_beat_values": (0.0037, 0.1, 0.5, 1.0, 3.0),
    "beat_hz": 1.0,                     # 60 bpm servo beat, BEAT_BPM in inputs/2026-10-17-firmware-MagPerfStep2.ino
}

_NACL_C = np.array([0.0, 0.0005, 0.001, 0.005, 0.01, 0.02, 0.05, 0.1])          # mol/L
_NACL_LAMBDA = np.array([126.4, 124.5, 123.7, 120.6, 118.5, 115.8, 111.1, 106.7])  # S cm^2/mol, 25 C
NACL_MOLAR_MASS = 58.44


def saline_sigma(pct_w_v: float) -> float:
    """Saline conductivity (S/m, 25 C). Same handbook table as PR #25 (UNVERIFIED edition/page).

    sigma = c * Lambda(c); c in mol/L from % w/v; Lambda interpolated from the table.
    """
    c = pct_w_v * 10.0 / NACL_MOLAR_MASS
    lam = float(np.interp(c, _NACL_C, _NACL_LAMBDA))
    return c * lam * 0.1


# ---------------------------------------------------------------------------
# M1  Hematocrit -> relative blood conductivity (Maxwell-Fricke)
# ---------------------------------------------------------------------------
def fricke_ratio(h, gamma):
    """sigma_blood / sigma_plasma for non-conducting particles at volume fraction h.

    Fricke (1924): sigma/sigma_p = (1 - h) / (1 + h/gamma). gamma = 2 gives Maxwell's sphere
    result 2(1-h)/(2+h). Valid at LOW frequency, where cell membranes block current.
    """
    h = np.asarray(h, dtype=float)
    return (1 - h) / (1 + h / gamma)


def m1_relative_sigma(h, h_ref, gamma):
    """Blood conductivity at hematocrit h relative to h_ref. Plasma conductivity cancels."""
    return fricke_ratio(h, gamma) / fricke_ratio(h_ref, gamma)


def run_m1():
    A = ASSUMPTIONS
    g_lo, g_hi = A["gamma_range"]
    gam = RNG.uniform(g_lo, g_hi, N_MC)
    rows = []
    for h in A["hct_grid"]:
        rel = m1_relative_sigma(h, A["hct_reference"], gam)
        rows.append({
            "hematocrit_pct": round(h * 100),
            "sigma_rel_gamma2": float(m1_relative_sigma(h, A["hct_reference"], 2.0)),
            "sigma_rel_median": float(np.median(rel)),
            "sigma_rel_p2_5": float(np.percentile(rel, 2.5)),
            "sigma_rel_p97_5": float(np.percentile(rel, 97.5)),
            # local sensitivity: % change in sigma per +1 hematocrit point (gamma = 2)
            "pct_sigma_per_hct_point": float(
                100 * (m1_relative_sigma(h + 0.005, h, 2.0) - m1_relative_sigma(h - 0.005, h, 2.0))),
        })
    return rows


# ---------------------------------------------------------------------------
# M2  Conductivity contrast -> pulsatile eddy-loss signal
# ---------------------------------------------------------------------------
def m2_amplification(sigma_v, sigma_bg):
    """Contrast amplification factor K = sigma_v / (sigma_v - sigma_bg).

    Weak coupling (skin depth >> vessel; Griffiths 2001): eddy loss ~ sigma * omega^2 * B^2 * volume.
    A pulsing vessel inside background tissue changes the loss by (sigma_v - sigma_bg) * dV * (...)
    (the pulsing volume swaps background for vessel fluid; PR #25 uses the same difference).
    Relative signal change per relative change of vessel conductivity:
        d(signal)/signal = K * d(sigma_v)/sigma_v.
    In air (sigma_bg = 0), K = 1.
    """
    return sigma_v / (sigma_v - sigma_bg)


def run_m2():
    A = ASSUMPTIONS
    s_v = saline_sigma(A["phantom_vessel_pct"])
    s_bg = saline_sigma(A["phantom_background_pct"])
    u = A["sigma_rel_uncertainty"]
    sv_mc = s_v * (1 + u * RNG.standard_normal(N_MC))
    sbg_mc = s_bg * (1 + u * RNG.standard_normal(N_MC))
    k_mc = m2_amplification(sv_mc, sbg_mc)
    k_mc_valid = k_mc[(sv_mc > sbg_mc)]
    summary = {
        "sigma_vessel_S_per_m": s_v,
        "sigma_background_S_per_m": s_bg,
        "K_nominal": m2_amplification(s_v, s_bg),
        "K_median": float(np.median(k_mc_valid)),
        "K_p2_5": float(np.percentile(k_mc_valid, 2.5)),
        "K_p97_5": float(np.percentile(k_mc_valid, 97.5)),
        "frac_mc_contrast_reversed": float(np.mean(sv_mc <= sbg_mc)),
    }
    rows = []
    for ratio in np.round(np.arange(0.0, 0.951, 0.05), 2):  # sigma_bg / sigma_v
        rows.append({"sigma_bg_over_sigma_v": float(ratio),
                     "K_amplification": float(1 / (1 - ratio))})
    # Combined M1 + M2: pulse-signal change for hematocrit 45% -> h, in air and in the phantom.
    # Exact (not a linearization): contrast(h)/contrast(h_ref) = 1 + K * (r - 1), r = sigma_v(h)/sigma_v(h_ref).
    # A negative value means the vessel now conducts LESS than the background: the pulse flips sign.
    combo = []
    for h in A["hct_grid"]:
        d_rel = float(m1_relative_sigma(h, A["hct_reference"], 2.0)) - 1.0
        emb = 1 + summary["K_nominal"] * d_rel
        combo.append({"hematocrit_pct": round(h * 100),
                      "pulse_change_in_air_pct": 100 * d_rel,
                      "pulse_change_embedded_pct": 100 * (emb - 1),
                      "embedded_contrast_sign_reversed": bool(emb < 0)})
    return summary, rows, combo


# ---------------------------------------------------------------------------
# M4  Two-balloon Windkessel model of the bench loop
# ---------------------------------------------------------------------------
def m4_balloon_pulses(rc_over_rout, tau, c2_over_c1=1.0):
    """Pulsatile volume amplitude in balloon 1 (before clot) and balloon 2 (after clot).

    Lumped circuit (Westerhof 2009 Windkessel analogy: pressure ~ voltage, flow ~ current,
    compliance ~ capacitor, resistance ~ resistor). The servo syringe is a FLOW source q*e^{jwt}.
        node 1 (balloon 1, compliance C1)  --R_c (clot)-->  node 2 (balloon 2, C2)  --R_out--> reservoir
    Phasor node equations at angular beat frequency w:
        q            = jwC1 P1 + (P1 - P2)/R_c
        (P1 - P2)/R_c = jwC2 P2 + P2/R_out
    Units: R_out = 1, C1 = 1, w = tau (so tau = w R_out C1), q = 1. Volume pulse V_i = C_i |P_i|.
    Returns (|V1|, |V2|, |V1+V2|) in units of q/w (the full stroke volume amplitude).
    Only the beat-frequency (AC) part is modeled. With net-forward (DC) flow, a full block makes
    balloon 1 fill without limit, so predictions near full block assume a push-pull stroke.
    """
    w = tau
    c1, c2 = 1.0, c2_over_c1
    rc = np.maximum(np.asarray(rc_over_rout, dtype=float), 1e-9)
    # Solve the 2x2 linear system for each rc.
    a11 = 1j * w * c1 + 1 / rc
    a12 = -1 / rc
    a21 = -1 / rc
    a22 = 1 / rc + 1j * w * c2 + 1.0
    det = a11 * a22 - a12 * a21
    p1 = a22 / det
    p2 = -a21 / det
    v1, v2 = c1 * p1, c2 * p2
    scale = w  # express in units of the stroke amplitude q/w
    return np.abs(v1) * scale, np.abs(v2) * scale, np.abs(v1 + v2) * scale


def run_m4():
    A = ASSUMPTIONS
    rows = []
    for tau in A["tau_values"]:
        v1, v2, vt = m4_balloon_pulses(A["rc_over_rout_grid"], tau, A["c2_over_c1"])
        o1, o2, ot = m4_balloon_pulses(np.array([1e-6]), tau, A["c2_over_c1"])
        for i, rc in enumerate(A["rc_over_rout_grid"]):
            rows.append({
                "tau": tau, "Rc_over_Rout": float(rc),
                "V1_rel_open": float(v1[i] / o1[0]), "V2_rel_open": float(v2[i] / o2[0]),
                "Vtotal_rel_open": float(vt[i] / ot[0]),
                "V1_frac_stroke": float(v1[i]), "V2_frac_stroke": float(v2[i]),
            })
    # Sensitivity to balloon size ratio at tau = 1, full block (Rc/Rout = 100)
    sens = []
    for c21 in (0.25, 0.5, 1.0, 2.0, 4.0):
        v1, v2, vt = m4_balloon_pulses(np.array([100.0]), 1.0, c21)
        o1, o2, ot = m4_balloon_pulses(np.array([1e-6]), 1.0, c21)
        sens.append({"c2_over_c1": c21, "V1_rel_open": float(v1[0] / o1[0]),
                     "V2_rel_open": float(v2[0] / o2[0]), "Vtotal_rel_open": float(vt[0] / ot[0])})
    return rows, sens


# ---------------------------------------------------------------------------
# M5  Beats needed to detect a fractional change in pulse amplitude
# ---------------------------------------------------------------------------
def m5_beats_needed(delta_frac, snr_per_beat, z_a=ASSUMPTIONS["z_alpha"], z_b=ASSUMPTIONS["z_beta"]):
    """Beats per condition to detect a change delta (fraction of open pulse amplitude).

    Two-sample comparison of mean per-beat amplitude, N beats each, independent beats with
    noise sd sigma per beat; pulse amplitude A, SNR s = A / sigma:
        N = 2 (z_alpha + z_beta)^2 / (delta * s)^2
    Assumes white (independent) beat-to-beat noise. Drift (red noise) makes the real N larger;
    PR #39 measures the real off-beat noise floor (lockin_noise) to plug in here.
    Note: RESEARCH-QUESTION.md s.6 uses a one-condition 3-sigma rule, N = (3/s)^2, so it gives a
    different (smaller) N from the same SNR. Both are planning illustrations, not results.
    """
    return 2 * (z_a + z_b) ** 2 / (np.asarray(delta_frac) * snr_per_beat) ** 2


def run_m5():
    A = ASSUMPTIONS
    rows = []
    for s in A["snr_per_beat_values"]:
        for d in (0.1, 0.25, 0.5, 1.0):
            n = float(m5_beats_needed(d, s))
            rows.append({"snr_per_beat": s, "delta_frac_of_open_pulse": d, "beats_per_condition": n,
                         "minutes_per_condition": n / A["beat_hz"] / 60})
    return rows


# ---------------------------------------------------------------------------
def write_csv(path: Path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        wr.writeheader()
        for r in rows:
            wr.writerow({k: (f"{v:.6g}" if isinstance(v, float) else v) for k, v in r.items()})
    print(f"wrote {path.relative_to(ROOT)}")


def make_figures(m1, m2_rows, m2_sum, m2_combo, m4, m5):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib missing: figures skipped")
        return
    OUT_FIG.mkdir(parents=True, exist_ok=True)
    stamp = "SIMULATED - model prediction, not MagPerf measurement"

    fig, axs = plt.subplots(1, 2, figsize=(11, 4.3), dpi=300)
    h = [r["hematocrit_pct"] for r in m1]
    axs[0].fill_between(h, [r["sigma_rel_p2_5"] for r in m1], [r["sigma_rel_p97_5"] for r in m1],
                        color="#9ecae1", label="95% range, gamma 1.5-2.0")
    axs[0].plot(h, [r["sigma_rel_gamma2"] for r in m1], color="#08519c", lw=2, label="gamma = 2 (spheres)")
    axs[0].axhline(1, color="grey", lw=0.8, ls=":")
    axs[0].set_xlabel("Hematocrit (%)")
    axs[0].set_ylabel("Blood conductivity / value at 45%")
    axs[0].set_title("M1  Hematocrit -> conductivity (low frequency)")
    axs[0].legend(fontsize=8)
    axs[1].plot(h, [r["pulse_change_in_air_pct"] for r in m2_combo], color="#08519c", lw=2,
                label="vessel in air (K = 1)")
    axs[1].plot(h, [r["pulse_change_embedded_pct"] for r in m2_combo], color="#cb181d", lw=2,
                label=f"vessel in 0.35% saline (K = {m2_sum['K_nominal']:.1f})")
    axs[1].axhline(0, color="grey", lw=0.8, ls=":")
    axs[1].set_xlabel("Hematocrit (%)")
    axs[1].set_ylabel("Change in pulse signal vs 45% (%)")
    axs[1].set_title("M1+M2  Pulse signal scale (upper bound)")
    axs[1].legend(fontsize=8)
    for ax in axs:
        ax.grid(alpha=0.3)
    fig.suptitle(stamp, color="#cb181d", fontsize=10)
    fig.tight_layout()
    p = OUT_FIG / "phase6-m1-m2-SIMULATED.png"
    fig.savefig(p)
    plt.close(fig)
    print(f"wrote {p.relative_to(ROOT)}")

    fig, axs = plt.subplots(1, 2, figsize=(11, 4.3), dpi=300)
    styles = {0.3: ":", 1.0: "-", 3.0: "--"}
    for tau in ASSUMPTIONS["tau_values"]:
        sub = [r for r in m4 if r["tau"] == tau]
        x = [r["Rc_over_Rout"] for r in sub]
        axs[0].plot(x, [r["V1_rel_open"] for r in sub], color="#cb181d", ls=styles[tau])
        axs[0].plot(x, [r["V2_rel_open"] for r in sub], color="#08519c", ls=styles[tau])
        axs[0].plot(x, [r["Vtotal_rel_open"] for r in sub], color="#555555", ls=styles[tau], lw=1)
    axs[0].plot([], [], color="#cb181d", label="balloon 1 (before clot)")
    axs[0].plot([], [], color="#08519c", label="balloon 2 (after clot)")
    axs[0].plot([], [], color="#555555", label="both balloons together")
    for tau, ls in styles.items():
        axs[0].plot([], [], color="black", ls=ls, label=f"tau = {tau}")
    axs[0].set_xscale("log")
    axs[0].axhline(1, color="grey", lw=0.8)
    axs[0].set_xlabel("Clot resistance / outflow resistance")
    axs[0].set_ylabel("Pulse volume / open-vessel value")
    axs[0].set_title("M4  Clot changes each balloon's pulse")
    axs[0].legend(fontsize=7, ncol=2)
    deltas = np.linspace(0.05, 1.0, 100)
    for s, c in zip((0.1, 0.5, 1.0, 3.0), ("#fdae6b", "#e6550d", "#a63603", "#54278f")):
        axs[1].plot(deltas * 100, m5_beats_needed(deltas, s), color=c, label=f"SNR per beat = {s}")
    axs[1].set_yscale("log")
    axs[1].set_xlabel("Change to detect (% of open-vessel pulse)")
    axs[1].set_ylabel("Beats needed per condition")
    axs[1].set_title("M5  Beats needed (alpha 0.05, power 0.8)")
    axs[1].legend(fontsize=8)
    for ax in axs:
        ax.grid(alpha=0.3, which="both")
    fig.suptitle(stamp, color="#cb181d", fontsize=10)
    fig.tight_layout()
    p = OUT_FIG / "phase6-m4-m5-SIMULATED.png"
    fig.savefig(p)
    plt.close(fig)
    print(f"wrote {p.relative_to(ROOT)}")


def main():
    print("PHASE 6 MODELS - SIMULATED (model predictions, not measurements)\n")
    m1 = run_m1()
    m2_sum, m2_rows, m2_combo = run_m2()
    m4, m4_sens = run_m4()
    m5 = run_m5()

    print("M1 hematocrit -> sigma / sigma(45%)  [gamma=2; 95% range over gamma 1.5-2.0]")
    for r in m1:
        print(f"  Hct {r['hematocrit_pct']:2d}%  {r['sigma_rel_gamma2']:.3f}  "
              f"[{r['sigma_rel_p2_5']:.3f}-{r['sigma_rel_p97_5']:.3f}]  "
              f"{r['pct_sigma_per_hct_point']:+.2f}% per Hct point")
    print("\nM2 phantom contrast:")
    for k, v in m2_sum.items():
        print(f"  {k}: {v:.4g}")
    print("  combined M1+M2 (pulse signal change vs Hct 45%):")
    for r in m2_combo:
        print(f"    Hct {r['hematocrit_pct']:2d}%  in air {r['pulse_change_in_air_pct']:+6.1f}%   "
              f"embedded {r['pulse_change_embedded_pct']:+6.1f}%"
              + ("  (contrast reversed: pulse flips sign)" if r["embedded_contrast_sign_reversed"] else ""))
    print("\nM4 full block (Rc/Rout = 100) vs open, by tau:")
    for tau in ASSUMPTIONS["tau_values"]:
        r = [x for x in m4 if x["tau"] == tau][-1]
        print(f"  tau {tau}: balloon1 x{r['V1_rel_open']:.2f}  balloon2 x{r['V2_rel_open']:.3f}  "
              f"both x{r['Vtotal_rel_open']:.2f}")
    print("  balloon-size sensitivity (tau 1, full block):")
    for r in m4_sens:
        print(f"    C2/C1 {r['c2_over_c1']:4.2f}: b1 x{r['V1_rel_open']:.2f}  b2 x{r['V2_rel_open']:.3f}  "
              f"both x{r['Vtotal_rel_open']:.2f}")
    print("\nM5 beats per condition (alpha 0.05 two-sided, power 0.8, white noise):")
    for r in m5:
        print(f"  SNR/beat {r['snr_per_beat']:<6}  delta {r['delta_frac_of_open_pulse']:<4}  "
              f"N = {r['beats_per_condition']:.3g}  ({r['minutes_per_condition']:.3g} min)")
    print()

    write_csv(OUT_MODELS / "m1-hematocrit-conductivity-SIMULATED.csv", m1)
    write_csv(OUT_MODELS / "m2-contrast-amplification-SIMULATED.csv", m2_rows + [
        {"sigma_bg_over_sigma_v": "phantom_0.35_over_0.45",
         "K_amplification": m2_sum["K_nominal"]}])
    write_csv(OUT_MODELS / "m1m2-hematocrit-pulse-scale-SIMULATED.csv", m2_combo)
    write_csv(OUT_MODELS / "m4-windkessel-occlusion-SIMULATED.csv", m4)
    write_csv(OUT_MODELS / "m5-beats-to-detect-SIMULATED.csv", m5)
    make_figures(m1, m2_rows, m2_sum, m2_combo, m4, m5)


if __name__ == "__main__":
    main()
