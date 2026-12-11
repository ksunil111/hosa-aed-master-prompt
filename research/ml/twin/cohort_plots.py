"""Distributions of the virtual-cohort settings (M-15 part 2, ISEF data book). SIMULATED.

Plain words: before any patient is simulated, cohort.py draws each virtual patient's settings
(tissue depth, how high the body sits on the pad, heart rate, noise level, which event happens and
when). This script draws the full pre-registered cohorts (main 2,000, stress 700, stress60 400,
monitoring 200) and shows what was drawn, so a judge can see the spread of patients the model was
tested on. It only draws the settings; it never runs the physics, so it takes a few seconds.

Outputs (rebuilt from the seeds; `--check` fails if the committed files are stale):
- research/ml/twin/examples/cohort-distributions-SIMULATED.csv: per cohort, per setting: n, min,
  10th percentile, median, 90th percentile, max (numbers); count per value (categories).
- research/figures/twin-cohort-distributions-SIMULATED.png: small multiples (data-book preview,
  not a poster figure).

Method: plain descriptive statistics (percentiles and counts); no model is fitted.
"""

from __future__ import annotations

import argparse
import csv
import io
import sys
from pathlib import Path

import numpy as np

import cohort as C

ROOT = Path(__file__).resolve().parents[3]
CSV_PATH = Path(__file__).resolve().parent / "examples" / "cohort-distributions-SIMULATED.csv"
FIG_PATH = ROOT / "research" / "figures" / "twin-cohort-distributions-SIMULATED.png"
COHORTS = ("main", "stress", "stress60", "monitoring")

# (manifest key, label, scale to display unit)
NUMERIC = (
    ("depth_mm", "Tissue depth, skin to pleura (mm)", 1.0),
    ("lift_off_mm", "Lift-off, pad to skin (mm)", 1.0),
    ("posture_dx_mm", "Body offset on the pad (mm)", 1.0),
    ("f0_hz", "Tank frequency (MHz)", 1e-6),
    ("q_loaded", "Loaded Q", 1.0),
    ("noise_u", "Sensor noise level (0 = low, 1 = high)", 1.0),
    ("bcg_m", "BCG body motion (mm)", 1e3),
    ("breath_motion_m", "Breathing motion (mm)", 1e3),
    ("chest_wall_blood_frac", "Chest-wall pulse blood (%)", 100.0),
    ("aorta_area_pulse", "Aortic area pulse (%)", 100.0),
    ("phys_hr_bpm", "Heart rate (bpm)", 1.0),
    ("phys_rr_bpm", "Breathing rate (breaths/min)", 1.0),
    ("phys_air_fraction", "Lung air fraction", 1.0),
    ("phys_pulse_blood_frac", "Lung pulse blood (%)", 100.0),
    ("onset_s", "Event onset (min)", 1 / 60),
)
CATEGORICAL = (
    ("type", "Patient type"),
    ("severity", "Perfusion-loss severity"),
    ("region", "Lung region"),
    ("hard_negative", "Hard negative"),
)


# A monitoring day draws its look-alike events hour by hour (cohort.monitoring_day), so the
# patient-level onset and hard-negative kind are unused placeholders there: leave them out.
SKIP = {"monitoring": {"onset_s", "hard_negative"}}


def draw(name: str) -> list[dict]:
    """All patient settings of one pre-registered (--full) cohort, without simulating them."""
    specs = C.cohort_specs(C.config(name, fast=False))
    for s in specs:
        s.pop("_bg", None)
    return specs


def summarize(all_specs: dict[str, list[dict]]) -> list[dict]:
    rows = []
    for name, specs in all_specs.items():
        skip = SKIP.get(name, set())
        for key, label, scale in NUMERIC:
            x = np.array([s[key] for s in specs if s.get(key) is not None], float) * scale
            if x.size == 0 or key in skip:
                continue
            p = np.percentile(x, [0, 10, 50, 90, 100])
            rows.append(dict(cohort=name, setting=key, label=label, value="", n=int(x.size),
                             min=f"{p[0]:.4g}", p10=f"{p[1]:.4g}", median=f"{p[2]:.4g}",
                             p90=f"{p[3]:.4g}", max=f"{p[4]:.4g}"))
        for key, label in CATEGORICAL:
            if key in skip:
                continue
            if key == "severity":  # only perfusion-loss patients have a severity
                vals = [s[key] for s in specs if s["type"] == "perfusion_loss"]
            else:
                vals = [s[key] for s in specs if s.get(key) not in (None, "")]
            for v in sorted(set(map(str, vals))):
                rows.append(dict(cohort=name, setting=key, label=label, value=v,
                                 n=sum(str(u) == v for u in vals),
                                 min="", p10="", median="", p90="", max=""))
    return rows


def to_csv(rows: list[dict]) -> str:
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return buf.getvalue()


def plot(all_specs: dict[str, list[dict]], path: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    colors = {"main": "#4c9be8", "stress": "#e8774c"}
    fig, axes = plt.subplots(4, 5, figsize=(17, 11))
    axes = axes.ravel()
    snapped = {"depth_mm", "lift_off_mm", "posture_dx_mm"}  # drawn on the anatomy grid (5 mm)
    for ax, (key, label, scale) in zip(axes, NUMERIC):
        data = {name: np.array([s[key] for s in all_specs[name] if s.get(key) is not None],
                               float) * scale for name in ("main", "stress")}
        both = np.concatenate(list(data.values()))
        if key in snapped:
            bins = np.arange(both.min() - 2.5, both.max() + 5.0, 5.0)
        else:
            lo, hi = both.min(), both.max()
            pad = 0.05 * (hi - lo) if hi > lo else 0.05 * abs(hi) or 1.0
            bins = np.linspace(lo - pad, hi + pad, 25)
        for name, x in data.items():
            ax.hist(x, bins=bins, histtype="stepfilled", alpha=0.45,
                    weights=np.full(x.size, 1.0 / x.size), color=colors[name],
                    label=f"{name} (n={x.size})")
        ax.set_title(label, fontsize=9)
        ax.set_yticks([])
    for ax, (key, label) in zip(axes[len(NUMERIC):], CATEGORICAL[:1] + CATEGORICAL[3:]):
        names = ("main", "stress")
        cats = sorted({str(s[key]) for n in names for s in all_specs[n] if s.get(key)})
        width = 0.4
        for j, name in enumerate(names):
            specs = all_specs[name]
            share = [sum(str(s[key]) == c for s in specs) / len(specs) for c in cats]
            ax.bar(np.arange(len(cats)) + (j - 0.5) * width, share, width, color=colors[name])
        ax.set_xticks(np.arange(len(cats)))
        ax.set_xticklabels([c.replace("_", " ") for c in cats], rotation=35, ha="right",
                           fontsize=7)
        ax.set_title(f"{label} (share of patients)", fontsize=9)
    ax = axes[len(NUMERIC) + 2]
    sev = [s["severity"] for s in all_specs["stress60"]]
    vals = sorted(set(sev))
    ax.bar([f"{v:g}" for v in vals], [sev.count(v) for v in vals], color="#9b8be8")
    ax.set_title("stress60: patients per severity", fontsize=9)
    ax = axes[len(NUMERIC) + 3]
    sev = [s["severity"] for s in all_specs["main"] if s["type"] == "perfusion_loss"]
    ax.bar([f"{v:g}" for v in vals], [sev.count(v) for v in vals], color=colors["main"])
    ax.set_title("main: perfusion-loss patients per severity", fontsize=9)
    fig.text(0.99, 0.01, "Histograms: share of patients per bin. stress uses 2x sensor noise "
             "(noise_mult) on top of the same noise-level draw.", ha="right", fontsize=8)
    for ax in axes[len(NUMERIC) + 4:]:
        ax.axis("off")
    axes[0].legend(fontsize=8)
    fig.suptitle("Virtual cohort settings as drawn (SIMULATED; full pre-registered cohorts, "
                 "settings only, cohort.py seeds)", fontsize=12)
    fig.tight_layout(rect=(0, 0, 1, 0.96))
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=110)
    plt.close(fig)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true", help="fail if the committed CSV is stale")
    args = ap.parse_args(argv)
    all_specs = {name: draw(name) for name in COHORTS}
    text = to_csv(summarize(all_specs))
    if args.check:
        old = CSV_PATH.read_text(encoding="utf-8") if CSV_PATH.exists() else ""
        if old != text:
            print("cohort distributions are stale: run python research/ml/twin/cohort_plots.py")
            return 1
        print("cohort distributions up to date")
        return 0
    CSV_PATH.parent.mkdir(parents=True, exist_ok=True)
    CSV_PATH.write_text(text, encoding="utf-8")
    plot(all_specs, FIG_PATH)
    print(f"wrote {CSV_PATH.relative_to(ROOT)} and {FIG_PATH.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
