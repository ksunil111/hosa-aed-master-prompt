"""Every number in the poster's Results box, computed from files already in the repo.

Run:  python research/analysis/poster_numbers.py
Writes deliverables/poster/POSTER-NUMBERS.md (one row per number, with its data label and source).

Plain-language guide (for the team and judges):
    - MEASURED = read from our own sensor. Today that is only the 2026-10-24 onboard-coil hand test
      (PROJECT.md section 6). We compute the baseline mean and standard deviation (SD) of the five
      "no hand" readings, how far each hand reading moved, and the 95% *prediction interval*: the
      range a NEW baseline reading should fall in 95% of the time, IF the baselines are independent
      and taken under the same conditions as the new reading. A hand reading outside it is unlikely to
      be ordinary baseline scatter, but one reading cannot prove the hand caused it (drift or a
      changed setup could too). Formula: mean +/- t(0.975, n-1) x SD x sqrt(1 + 1/n), with n = 5.
    - MODELED = physics formulas (signal_estimate.py, shield_attenuation.py). They predict sizes;
      they are not measurements.
    - SIMULATED = model outputs from made-up but physically reasonable inputs (Phase 6 models M1, M4).
    - Power analysis (PLANNING) = how many bench runs per group we need to detect a difference of a
      given size with 80% power at p < 0.05 (TWO-sided two-sample t-test, so it slightly overestimates
      the runs our preregistered one-sided test needs). It uses no data at all.

When real external-coil CSVs arrive (issue #52), the bench pipeline (bench_analysis.py) produces the
MEASURED results table; this script's hand-test block stays as the onboard-coil sanity check.
"""
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))
OUT = ROOT / "deliverables" / "poster" / "POSTER-NUMBERS.md"

ROW_RE = re.compile(r"^\|\s*(\d+)\s*\|\s*([^|]+?)\s*\|\s*([\d.]+)\s*\|\s*([\d.]+)\s*\|\s*$")


def read_hand_test(project_md: Path) -> pd.DataFrame:
    """Parse the 2026-10-24 onboard-coil table (Run | Step | Rp | LHR) from PROJECT.md section 6."""
    text = project_md.read_text(encoding="utf-8")
    sec = text.split("## 6.", 1)[1].split("\n## ", 1)[0]
    rows = [m.groups() for m in map(ROW_RE.match, sec.splitlines()) if m]
    df = pd.DataFrame(rows, columns=["run", "step", "rp", "lhr"])
    return df.astype({"run": int, "rp": float, "lhr": float})


def hand_test_stats(df: pd.DataFrame) -> dict:
    """Baseline mean/SD, hand-step shifts and the 95% prediction interval (see module docstring)."""
    base = df[df.step.str.lower() == "baseline"]
    n = len(base)
    out = {"n_baselines": n}
    for ch in ("lhr", "rp"):
        mean, sd = base[ch].mean(), base[ch].std(ddof=1)
        out[f"{ch}_mean"], out[f"{ch}_sd"] = mean, sd
        out[f"{ch}_sd_ppm"] = sd / mean * 1e6
        out[f"{ch}_pi95"] = stats.t.ppf(0.975, n - 1) * sd * np.sqrt(1 + 1 / n)
    for label, step in (("2cm", "Hand 2 cm"), ("1cm", "Hand 1 cm")):
        row = df[df.step == step].iloc[0]
        nb = base[(base.run == row.run - 1) | (base.run == row.run + 1)]  # the two bracketing baselines
        out[f"lhr_shift_{label}_vs_mean"] = row.lhr - out["lhr_mean"]
        out[f"lhr_shift_{label}_vs_neighbors"] = row.lhr - nb.lhr.mean()
        out[f"lhr_z_{label}"] = out[f"lhr_shift_{label}_vs_mean"] / out["lhr_sd"]
    return out


def signal_range(csv: Path, distance_cm: float) -> tuple:
    """Min/max modeled per-beat Rp change (ppm), balloon in air, across the 2-6 MHz scenarios."""
    d = pd.read_csv(csv)
    s = d[(d.distance_cm == distance_cm) & (d.target == "balloon") & (d.case == "in air")]
    return s.pulse_dRp_over_Rp_ppm.min(), s.pulse_dRp_over_Rp_ppm.max(), sorted(s.freq_MHz.unique())


def shield_range(csv: Path, name_starts: tuple) -> tuple:
    """Min/max fraction of the unshielded eddy signal kept, over every material, frequency and depth row."""
    d = pd.read_csv(csv)
    s = d[d.shield.str.startswith(name_starts)]
    if s.empty:
        raise ValueError(f"no shield rows start with {name_starts}")
    return (s.signal_ratio.min(), s.signal_ratio.max(), s.freq_mhz.min(), s.freq_mhz.max(),
            s.depth_cm.min(), s.depth_cm.max())


def build() -> list:
    """Return rows: (topic, value text, label, source)."""
    h = hand_test_stats(read_hand_test(ROOT / "PROJECT.md"))
    rows = [
        ("Hand test: LHR baseline (5 readings)", f"{h['lhr_mean']:,.1f} +/- {h['lhr_sd']:.2f} counts (mean +/- SD)",
         "MEASURED (onboard coil, 2026-10-24)", "PROJECT.md s.6"),
        ("Hand test: 95% prediction interval for a new baseline", f"+/- {h['lhr_pi95']:.1f} counts",
         "DERIVED from MEASURED", "this script (t, n = 5)"),
        ("Hand at 2 cm: LHR shift", f"{h['lhr_shift_2cm_vs_mean']:.1f} vs baseline mean ({h['lhr_z_2cm']:.1f} SD); "
         f"{h['lhr_shift_2cm_vs_neighbors']:.1f} vs the two neighboring baselines", "MEASURED (1 reading)", "PROJECT.md s.6"),
        ("Hand at 1 cm: LHR shift", f"{h['lhr_shift_1cm_vs_mean']:.1f} vs baseline mean ({h['lhr_z_1cm']:.1f} SD); "
         f"{h['lhr_shift_1cm_vs_neighbors']:.1f} vs the two neighboring baselines", "MEASURED (1 reading)", "PROJECT.md s.6"),
        ("Rp spread between baselines", f"SD {h['rp_sd']:.0f} counts = {h['rp_sd_ppm']:,.0f} ppm of Rp "
         "(drift between steps, NOT per-beat noise)", "MEASURED", "PROJECT.md s.6"),
    ]
    for dist in (3, 5):
        lo, hi, freqs = signal_range(HERE / "signal-estimate-SIMULATED.csv", dist)
        rows.append((f"Per-beat Rp change at {dist} cm (balloon in air)", f"{lo:.2f}-{hi:.2f} ppm "
                     f"({freqs[0]:g}-{freqs[-1]:g} MHz scenarios)", "MODELED", "signal_estimate.py"))
    res = HERE / "results" / "MODELED-shield-attenuation.csv"
    for names, label in ((("Al foil", "Cu foil"), "solid metal foil (Al 16-24 um, Cu 35 um)"),
                         (("Resistive film",), "grounded resistive film (10-1000 ohm/sq)")):
        lo, hi, f0, f1, d0, d1 = shield_range(res, names)
        rows.append((f"Eddy signal kept with {label} between coil and phantom",
                     f"{lo:.1e} to {hi:.1e} of unshielded ({f0:g}-{f1:g} MHz, {d0:g}-{d1:g} cm)", "MODELED",
                     "shield_attenuation.py"))
    m1 = pd.read_csv(ROOT / "deliverables" / "models" / "m1-hematocrit-conductivity-SIMULATED.csv")
    s45 = m1.loc[(m1.hematocrit_pct - 45).abs().idxmin(), "pct_sigma_per_hct_point"]
    rows.append(("Blood conductivity vs hematocrit (M1)", f"{s45:.1f}% per hematocrit point at 45%", "SIMULATED",
                 "phase6_models.py / MODEL-DOCS.md M1"))
    m4 = pd.read_csv(ROOT / "deliverables" / "models" / "m4-windkessel-occlusion-SIMULATED.csv")
    full = m4[np.isclose(m4.Rc_over_Rout, 100)]
    rows.append(("Full block (M4): downstream balloon pulse", f"{full.V2_rel_open.min():.1%}-{full.V2_rel_open.max():.1%} "
                 f"of open; upstream balloon {full.V1_rel_open.min():.1f}-{full.V1_rel_open.max():.1f}x", "SIMULATED",
                 "phase6_models.py / MODEL-DOCS.md M4"))
    import benchlib as bl
    need = ", ".join(f"g = {g}: {bl.runs_needed(g):.0f}" for g in (0.8, 1.2, 2.0))
    rows.append(("Runs needed per group (80% power, p < 0.05, two-sided t-test)", need, "PLANNING (no data)",
                 "benchlib.runs_needed"))
    return rows


def render(rows: list) -> str:
    """Turn build() rows into the Markdown document (pure; main() writes it to disk)."""
    lines = ["# Poster numbers (generated; do not edit by hand)", "",
             "Made by `python research/analysis/poster_numbers.py`. Every number in the poster's Results box must "
             "come from this table or from `research/analysis/results/` (bench pipeline). Rerun after any model or "
             "data change.", "", "| Result | Value | Label | Source |", "|---|---|---|---|"]
    lines += [f"| {a} | {b} | {c} | {d} |" for a, b, c, d in rows]
    return "\n".join(lines) + "\n"


def main():
    OUT.write_text(render(build()), encoding="utf-8")
    print(OUT.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
