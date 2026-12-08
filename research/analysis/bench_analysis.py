"""
bench_analysis.py - full analysis of MagPerf bench runs (LDC1101 Rp / LHR).

Question
    For each setup (distance 3/5/7 cm, shield on/off): how noisy is the sensor, how
    big is the heartbeat signal, is it above the noise, does the shield help, and can
    we tell a clot from an open vessel?

Inputs
    Every CSV in data/bench/, in either format (details in benchlib.py):
      DAQ app          timestamp_us,rp_raw,lhr_raw
      Step 2 firmware  "# ..." header, then t_us,rp_raw,l_raw,osc_ok,temp_c,servo_deg,beat_n,beat_t_us
    A raw Step 2 serial log can be saved as .csv and dropped in as-is. Its frequency
    channel is 16-bit L_DATA, so outputs call it L_DATA, not LHR. One analysis must
    use one format (the two frequency channels are not comparable).
    Run facts come from the file name, e.g. 2027-01-10-test-B-5cm-shield-on-clot-r2.csv.
    Real and SIMULATED files are never mixed: real files by default, or --simulated.

Outputs (prefix "SIMULATED-" with --simulated, otherwise "MEASURED-" (check.py requires a data label);
    then "step2-" for Step 2 logs)
    research/analysis/results/<prefix>bench-*.csv and <prefix>bench-report.md
    research/figures/<prefix>bench-*.png (300 dpi; simulated figures are stamped)

Plain-language explanation of the steps
    1. Load each run, put samples on an even clock.
    2. Noise and drift: how much the reading jitters (std) and creeps (counts/min).
       Allan deviation shows how long we can usefully average before drift wins.
    3. Remove slow drift (high-pass filter) and find the beat rate. Best: the servo
       beat markers in a Step 2 log, or --beat-hz (the servo's set rate). Last resort:
       the tallest FFT peak.
    4. Beat-synced averaging: stack all beats and average them; noise cancels, beat stays.
    5. Signal-to-noise and detection limit: is the beat bigger than what noise alone gives?
    6. Compare groups (shield on vs off, clot vs open, 3 vs 5 vs 7 cm) with t-test,
       Mann-Whitney, effect size and 95% confidence intervals.
    7. Classifier: can a model tell clot from open on runs it never saw?
    8. Power analysis: how many runs we need for a convincing result.

Run
    python research/analysis/make_simulated_bench.py   # SIMULATED CSVs are not committed (gitignored)
    python research/analysis/bench_analysis.py --simulated --beat-hz 1.2
    python research/analysis/make_simulated_bench.py --format step2 --out <folder>
    python research/analysis/bench_analysis.py --simulated --bench-dir <folder>
    python research/analysis/bench_analysis.py                 # real data
    python research/analysis/bench_analysis.py --per-run       # also one figure per run
    python research/analysis/bench_analysis.py --manifest data/bench/sessions.tsv  # STEM H5
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy import stats  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import benchlib as bl  # noqa: E402
import stem_classifier as stem  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
BENCH = ROOT / "data" / "bench"
RESULTS = ROOT / "research" / "analysis" / "results"
FIGS = ROOT / "research" / "figures"

# Colors (validated default categorical palette, slots 1-3) + ink. Color is never the only cue:
# condition also differs by marker, shield by line style.
COND_COLOR = {"open": "#257de0", "clot": "#f47230"}
COND_MARK = {"open": "o", "clot": "s"}
SHIELD_COLOR = {"off": "#666666", "on": "#00b894"}
SHIELD_LS = {"off": "-", "on": "--"}
MODEL_COLOR = ["#257de0", "#444444", "#f47230", "#008f70"]
MODEL_LS = ["-", "--", ":", "-."]
INK, INK2 = "#191919", "#666666"
CONF_PROMINENCE = 4.0          # FFT peak must be 4x the median to trust an auto beat rate


def style():
    plt.rcParams.update({
        "font.size": 9, "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2,
        "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False,
        "axes.grid": True, "grid.color": "#e6e6e6", "grid.linewidth": 0.6, "lines.linewidth": 2,
        "legend.frameon": False, "figure.dpi": 100, "savefig.dpi": 300,
    })


def save(fig, name, simulated):
    prefix = ("SIMULATED-" if simulated else "MEASURED-") + TAG
    if simulated:
        fig.text(0.5, 0.995, "SIMULATED DATA - NOT MEASURED - pipeline test only",
                 ha="center", va="top", fontsize=10, fontweight="bold", color=INK)
    path = FIGS / f"{prefix}bench-{name}.png"
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    return path


def label(run):
    return (f"{run.distance_cm:g} cm, shield {run.shield}, {run.condition}"
            if run.distance_cm is not None else run.name)


# Name of the frequency channel for people ("LHR" for DAQ files, "L_DATA" for Step 2 logs).
# Set once in main() from the loaded runs.
FREQ = "LHR"
TAG = ""    # "step2-" for Step 2 logs, so their outputs never overwrite DAQ-format outputs


def chname(ch: str) -> str:
    return FREQ if ch == "lhr" else ch.upper()


# --------------------------------------------------------------------------- figures
def fig_run_overview(run, res, beat_hz, simulated):
    fig, ax = plt.subplots(2, 2, figsize=(9, 6))
    lhr = run.data["lhr"]
    ax[0, 0].plot(run.t, lhr, color=INK2, lw=0.8)
    ax[0, 0].set(title=f"Raw {FREQ}", xlabel="time (s)", ylabel="counts")
    xd = bl.bandpass(lhr, run.fs)
    ax[0, 1].plot(run.t, xd, color=COND_COLOR.get(run.condition, INK), lw=0.8)
    ax[0, 1].set(title=f"{FREQ} after band-pass 0.5-5 Hz", xlabel="time (s)", ylabel="counts")
    f, a = bl.spectrum(bl.detrend(lhr, run.fs), run.fs)
    ax[1, 0].plot(f, a, color=INK, lw=1)
    ax[1, 0].axvline(beat_hz, color=COND_COLOR["clot"], ls="--", lw=1)
    ax[1, 0].annotate(f"beat {beat_hz:.2f} Hz", (beat_hz, a.max()), xytext=(5, -5),
                      textcoords="offset points", va="top", color=INK, fontsize=8)
    ax[1, 0].set(title=f"FFT of detrended {FREQ}", xlabel="frequency (Hz)", ylabel="amplitude (counts)",
                 xlim=(0, min(12, run.fs / 2)))
    r = res["lhr"]
    ph = np.linspace(0, 1, len(r.template), endpoint=False)
    ax[1, 1].fill_between(ph, r.template - r.template_se, r.template + r.template_se,
                          color=COND_COLOR.get(run.condition, INK), alpha=0.25, lw=0)
    ax[1, 1].plot(ph, r.template, color=COND_COLOR.get(run.condition, INK))
    ax[1, 1].set(title=f"Beat-synced average of {r.n_beats} beats (+/- 1 SE)",
                 xlabel="beat phase (0-1)", ylabel="counts")
    fig.suptitle(f"{run.name}\n{label(run)}  |  {FREQ} SNR {r.snr:.1f}", y=0.97, fontsize=10)
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    return save(fig, f"run-{run.name.removeprefix('SIMULATED-')}", simulated)


def fig_allan(runs, results, simulated):
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.6))
    for ax, ch in zip(axes, bl.CHANNELS):
        for run in runs:
            r = results[run.name][ch]
            sh = run.shield or "off"
            ax.loglog(r.taus, r.adev, color=SHIELD_COLOR[sh], ls=SHIELD_LS[sh], lw=1, alpha=0.8)
        ax.set(title=f"{chname(ch)} Allan deviation, beat removed", xlabel="averaging time tau (s)",
               ylabel="Allan deviation (counts)")
    handles = [plt.Line2D([], [], color=SHIELD_COLOR[s], ls=SHIELD_LS[s], label=f"shield {s}")
               for s in ("off", "on")]
    axes[1].legend(handles=handles, loc="upper right")
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    return save(fig, "allan", simulated)


def fig_amp_vs_distance(run_df, simulated):
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.8))
    for ax, ch in zip(axes, bl.CHANNELS):
        d = run_df[run_df.channel == ch]
        for (cond, sh), g in d.groupby(["condition", "shield"]):
            m = g.groupby("distance_cm")["beat_amp"].mean()
            ax.plot(m.index, m.values, color=COND_COLOR[cond], ls=SHIELD_LS[sh], marker=COND_MARK[cond],
                    ms=8, mec="white", mew=1.5, label=f"{cond}, shield {sh}")
            ax.scatter(g.distance_cm, g.beat_amp, color=COND_COLOR[cond], s=10, alpha=0.5, zorder=3)
        lod = d.groupby("distance_cm")["lod"].median()
        ax.plot(lod.index, lod.values, color=INK2, ls=":", lw=1.5, label="detection limit (3 sigma)")
        ax.set_yscale("log")
        ax.set(title=f"{chname(ch)} beat amplitude vs distance", xlabel="coil-to-vessel distance (cm)",
               ylabel="beat amplitude (counts, log)", xticks=sorted(d.distance_cm.unique()))
    axes[0].legend(fontsize=7, loc="upper right")
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    return save(fig, "amplitude-vs-distance", simulated)


def fig_templates(runs, results, simulated):
    dists = sorted({r.distance_cm for r in runs if r.distance_cm is not None})
    shields = [s for s in ("off", "on") if any(r.shield == s for r in runs)]
    if not dists or not shields:
        return None
    fig, axes = plt.subplots(len(dists), len(shields), figsize=(4.2 * len(shields), 2.4 * len(dists)),
                             squeeze=False, sharex=True)
    for i, d in enumerate(dists):
        for j, s in enumerate(shields):
            ax = axes[i, j]
            for cond in ("open", "clot"):
                tm = [results[r.name]["lhr"].template for r in runs
                      if r.distance_cm == d and r.shield == s and r.condition == cond]
                if not tm:
                    continue
                tm = np.array(tm)
                mean = tm.mean(axis=0)
                ph = np.linspace(0, 1, len(mean), endpoint=False)
                if len(tm) > 1:
                    se = tm.std(axis=0, ddof=1) / np.sqrt(len(tm))
                    ax.fill_between(ph, mean - se, mean + se, color=COND_COLOR[cond], alpha=0.2, lw=0)
                ax.plot(ph, mean, color=COND_COLOR[cond], marker=COND_MARK[cond], markevery=5, ms=5,
                        label=cond)
            ax.set_title(f"{d:g} cm, shield {s}", fontsize=9)
            if j == 0:
                ax.set_ylabel(f"{FREQ} (counts)")
            if i == len(dists) - 1:
                ax.set_xlabel("beat phase (0-1)")
    axes[0, -1].legend(loc="lower right")
    fig.suptitle(f"Beat-synced average {FREQ} beat (mean of runs)", y=0.975, fontsize=10)
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    return save(fig, "beat-templates", simulated)


def fig_shield_noise(win, simulated):
    d = win.dropna(subset=["distance_cm"])
    if d.shield_on.nunique() < 2:
        return None
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.6))
    dists = sorted(d.distance_cm.unique())
    for ax, ch in zip(axes, bl.CHANNELS):
        for k, s in enumerate(("off", "on")):
            vals = [d[(d.distance_cm == x) & (d.shield_on == (s == "on"))][f"{ch}_noise"] for x in dists]
            pos = np.arange(len(dists)) + (k - 0.5) * 0.35
            bp = ax.boxplot(vals, positions=pos, widths=0.3, patch_artist=True, showfliers=False)
            for b in bp["boxes"]:
                b.set(facecolor=SHIELD_COLOR[s], alpha=0.6, edgecolor=INK2,
                      hatch="" if s == "off" else "//")
            for med in bp["medians"]:
                med.set(color=INK)
        ax.set_xticks(range(len(dists)), [f"{x:g} cm" for x in dists])
        ax.set(title=f"{chname(ch)} noise per 5-beat window", ylabel="noise (counts)")
    handles = [plt.Rectangle((0, 0), 1, 1, facecolor=SHIELD_COLOR[s], alpha=0.6,
                             hatch="" if s == "off" else "//", label=f"shield {s}") for s in ("off", "on")]
    axes[1].legend(handles=handles, loc="upper right")
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    return save(fig, "shield-noise", simulated)


def fig_roc(predictions, simulated):
    from sklearn.metrics import roc_curve
    groups = list(predictions.groupby("distance_cm"))
    fig, axes = plt.subplots(1, len(groups), figsize=(4 * len(groups), 4), squeeze=False)
    for ax, (depth, scores) in zip(axes[0], groups):
        for k, (name, g) in enumerate(scores.groupby("model", sort=False)):
            fp, tp, _ = roc_curve(g.positive, g.score)
            label = name + (" (exploratory)" if stem.ROLES[name] == "EXPLORATORY" else "")
            ax.plot(fp, tp, color=MODEL_COLOR[k], ls=MODEL_LS[k], label=label)
        ax.plot([0, 1], [0, 1], color=INK2, ls=":", lw=1)
        ax.set(title=f"{depth:g} cm", xlabel="False-positive rate", ylabel="Sensitivity")
    axes[0, -1].legend(loc="lower right", fontsize=8)
    evidence = "SIMULATED" if simulated else "MEASURED"
    fig.suptitle(f"{evidence}: pulsing vs non-pulsing on held-out runs", y=0.92)
    fig.tight_layout(rect=(0, 0, 1, 0.85))
    return save(fig, "roc", simulated)


# --------------------------------------------------------------------------- main
def choose_beat_hz(runs, fixed):
    if fixed:
        return {r.name: (fixed, np.nan, "given") for r in runs}
    out = {r.name: (r.beat_hz_marker, np.nan, "servo markers") for r in runs if r.beat_hz_marker}
    rest = [r for r in runs if r.name not in out]
    if not rest:
        return out
    est = {r.name: bl.estimate_beat_hz(r.data["lhr"], r.fs) for r in rest}
    good = [f for f, p in est.values() if p >= CONF_PROMINENCE]
    fallback = float(np.median(good)) if good else None
    for name, (f, p) in est.items():
        if p >= CONF_PROMINENCE:
            out[name] = (f, p, "auto")
        elif fallback:
            out[name] = (fallback, p, "median of confident runs")
        else:
            raise SystemExit("No clear beat in any run. Re-run with --beat-hz <servo rate>.")
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--simulated", action="store_true", help="analyze SIMULATED-*.csv only")
    ap.add_argument("--beat-hz", type=float, help="beat rate set on the servo (recommended)")
    ap.add_argument("--per-run", action="store_true", help="save an overview figure for every run")
    ap.add_argument("--bench-dir", default=str(BENCH))
    ap.add_argument("--manifest", type=Path, help="chronological STEM session TSV (RUNS.md)")
    args = ap.parse_args(argv)

    manifest = args.manifest or Path(args.bench_dir) / ("SIMULATED-sessions.tsv" if args.simulated else "sessions.tsv")
    if args.manifest or manifest.is_file():
        from stem_validation import run_analysis
        outputs = run_analysis(manifest, args.simulated, RESULTS, FIGS)
        print(outputs["permutation"].to_string(index=False))
        return 0
    files = bl.find_runs(args.bench_dir, args.simulated)
    if not args.simulated and any(bl.parse_name(f.stem)["test"] == "2" for f in files):
        ap.error("measured Test 2 requires the session manifest in RUNS.md for the Test 0b gate")
    if not files:
        print(f"No {'SIMULATED ' if args.simulated else ''}CSVs in {args.bench_dir}.")
        return 0
    style()
    RESULTS.mkdir(parents=True, exist_ok=True)
    FIGS.mkdir(parents=True, exist_ok=True)
    sim = args.simulated

    runs = [bl.load_run(f) for f in files]
    fmts = {r.fmt for r in runs}
    if len(fmts) > 1:
        raise SystemExit(f"Mixed file formats {sorted(fmts)} in {args.bench_dir}: LHR (DAQ) and L_DATA "
                         "(Step 2) counts are not comparable. Put each format in its own folder.")
    global FREQ, TAG
    FREQ = runs[0].freq_label
    TAG = "step2-" if runs[0].fmt == "step2" else ""
    prefix = ("SIMULATED-" if sim else "MEASURED-") + TAG
    beat = choose_beat_hz(runs, args.beat_hz)
    results, rows, wins = {}, [], []
    for run in runs:
        bhz, prom, src = beat[run.name]
        results[run.name] = {ch: bl.analyze_channel(run, ch, bhz) for ch in bl.CHANNELS}
        for ch, r in results[run.name].items():
            rows.append({"run": run.name, "channel": ch, "test": run.test, "distance_cm": run.distance_cm,
                         "shield": run.shield, "condition": run.condition, "repeat": run.repeat,
                         "fs_hz": run.fs, "duration_s": run.t[-1], "beat_hz": bhz, "beat_source": src,
                         "fft_prominence": prom, "n_beats": r.n_beats, "raw_std": r.raw_std,
                         "drift_per_min": r.drift_per_min, "noise_std": r.noise_std,
                         "beat_amp": r.beat_amp, "beat_amp_noise": r.beat_amp_noise,
                         "beat_amp_noise_white": r.beat_amp_noise_white,
                         "noise_vs_white": r.beat_amp_noise / r.beat_amp_noise_white,
                         "lod": r.lod, "snr": r.snr,
                         "seconds_to_detect": r.seconds_to_detect,
                         "allan_min": float(r.adev.min()), "allan_min_tau_s": float(r.taus[np.argmin(r.adev)]),
                         "format": run.fmt, "freq_channel": run.freq_label,
                         "rows_osc_fail": run.qc.get("rows_osc_fail", 0),
                         "temp_c_mean": run.qc.get("temp_c_mean", np.nan),
                         "temp_drift_c_per_min": run.qc.get("temp_drift_c_per_min", np.nan)})
        wins.append(bl.window_features(run, bhz))
    run_df = pd.DataFrame(rows)
    win = pd.concat(wins, ignore_index=True)
    run_df.to_csv(RESULTS / f"{prefix}bench-runs.csv", index=False)
    win.to_csv(RESULTS / f"{prefix}bench-windows.csv", index=False)

    # ---- group comparisons (unit = 5-beat window, plus run level where possible)
    comps = []
    has_meta = win.distance_cm.notna().any()
    if has_meta:
        for (d, cond), g in win.groupby(["distance_cm", "condition"]):
            for ch in bl.CHANNELS:
                c = bl.compare_groups(g[g.shield_on == 1][f"{ch}_noise"], g[g.shield_on == 0][f"{ch}_noise"],
                                      "shield on", "shield off")
                comps.append({"comparison": "shield noise", "distance_cm": d, "condition": cond,
                              "shield": "", "metric": f"{ch}_noise", "unit": "window", **c})
        for (d, sh), g in win.groupby(["distance_cm", "shield_on"]):
            for ch in bl.CHANNELS:
                c = bl.compare_groups(g[g.condition == "open"][f"{ch}_amp"], g[g.condition == "clot"][f"{ch}_amp"],
                                      "open", "clot")
                comps.append({"comparison": "open vs clot", "distance_cm": d, "condition": "",
                              "shield": "on" if sh else "off", "metric": f"{ch}_amp", "unit": "window", **c})
        # Run level shield noise: one noise number per run (the honest unit).
        for ch in bl.CHANNELS:
            rc = run_df[run_df.channel == ch]
            for (d, cond), g in rc.groupby(["distance_cm", "condition"]):
                c = bl.compare_groups(g[g.shield == "on"].noise_std, g[g.shield == "off"].noise_std,
                                      "shield on", "shield off")
                comps.append({"comparison": "shield noise", "distance_cm": d, "condition": cond,
                              "shield": "", "metric": f"{ch}_noise_std", "unit": "run", **c})
        lr = run_df[run_df.channel == "lhr"]
        for (d, sh), g in lr.groupby(["distance_cm", "shield"]):
            c = bl.compare_groups(g[g.condition == "open"].beat_amp, g[g.condition == "clot"].beat_amp,
                                  "open", "clot")
            c["runs_needed_per_group"] = bl.runs_needed(c["hedges_g"])
            comps.append({"comparison": "open vs clot", "distance_cm": d, "condition": "", "shield": sh,
                          "metric": "lhr_beat_amp", "unit": "run", **c})
    comp_df = pd.DataFrame(comps)
    comp_df.to_csv(RESULTS / f"{prefix}bench-comparisons.csv", index=False)

    kw_rows = []
    if has_meta and win.distance_cm.nunique() >= 2:
        for (sh, cond), g in win.groupby(["shield_on", "condition"]):
            groups = [x.lhr_amp.to_numpy() for _, x in g.groupby("distance_cm")]
            if len(groups) >= 2:
                kw_rows.append({"shield": "on" if sh else "off", "condition": cond, "metric": "lhr_amp",
                                "kruskal_p": float(stats.kruskal(*groups).pvalue)})
    kw_df = pd.DataFrame(kw_rows)

    # The STEM design requires Test 0b eligibility before reporting measured H5 scores.
    metrics, predictions = pd.DataFrame(), pd.DataFrame()
    if not sim:
        notes = ["Measured H5 scores await documented session controls (Test 0b)."]
    elif any(src not in {"given", "servo markers"} for _, _, src in beat.values()):
        notes = ["H5 needs the set servo rate (--beat-hz) or recorded beat markers."]
    else:
        metrics, predictions, notes = stem.classify(win)
    if not metrics.empty:
        metrics.to_csv(RESULTS / f"{prefix}bench-classifier.csv", index=False)
        predictions.to_csv(RESULTS / f"{prefix}bench-classifier-runs.csv", index=False)
    clf_note = " ".join(notes)

    # ---- figures
    figs = [fig_allan(runs, results, sim)]
    if has_meta:
        figs += [fig_amp_vs_distance(run_df, sim), fig_templates(runs, results, sim), fig_shield_noise(win, sim)]
    if not predictions.empty:
        figs.append(fig_roc(predictions, sim))
    for run in (runs if args.per_run else runs[:1]):
        figs.append(fig_run_overview(run, results[run.name], beat[run.name][0], sim))
    figs = [f for f in figs if f is not None]

    # ---- power table for a range of effect sizes (the n=2 pilot g is too unstable to rely on)
    power_df = pd.DataFrame([{"hedges_g": g, "runs_needed_per_group": bl.runs_needed(g)}
                             for g in (0.5, 0.8, 1.2, 2.0, 3.0)])
    power_df.to_csv(RESULTS / f"{prefix}bench-power.csv", index=False)

    # ---- mains alias check (real sample rate is still UNDOCUMENTED)
    alias_warn = sorted({w for run in runs for w in bl.mains_alias_warnings(run.fs)})
    for w in alias_warn:
        print("WARNING:", w)

    # ---- report
    write_report(prefix, sim, run_df, comp_df, kw_df, metrics, clf_note, figs, power_df, alias_warn,
                 sorted({round(r.fs, 1) for r in runs}))
    print(f"Analyzed {len(runs)} runs. Report: {RESULTS / (prefix + 'bench-report.md')}")
    return 0


def md(df, cols=None, digits=3):
    if df is None or len(df) == 0:
        return "_none_\n"
    d = df[cols] if cols else df
    return d.to_markdown(index=False, floatfmt=f".{digits}g") + "\n"


def write_report(prefix, sim, run_df, comp_df, kw_df, metrics, clf_note, figs, power_df, alias_warn,
                 rates):
    L = []
    title = "SIMULATED bench analysis (pipeline test, NOT measured data)" if sim else "Bench analysis"
    L.append(f"# {title}\n")
    if sim:
        L.append("> Every number below comes from fake data made by `make_simulated_bench.py`. "
                 "The signal sizes are placeholders, not predictions. Do not cite these results.\n")
    L.append("Made by `research/analysis/bench_analysis.py`. Units are raw LDC1101 counts.\n")
    L.append(f"Sample rate(s): {', '.join(f'{r:g}' for r in rates)} Hz. Mains-hum alias check: "
             + ("**WARNING** " + " ".join(alias_warn) if alias_warn else
                "OK (50/60 Hz hum and their 2nd harmonics alias outside 0.5-5 Hz).") + "\n")

    if (run_df["format"] == "step2").any():
        lr = run_df[run_df.channel == "lhr"]
        L.append("**Data quality (Step 2 firmware logs).** Frequency channel = 16-bit L_DATA (not 24-bit "
                 "LHR). L_DATA is a period count, so it rises when the sensor frequency falls (opposite to "
                 "LHR); amplitudes below do not depend on the sign, but any up/down reading does. "
                 f"Beat rate source: {', '.join(sorted(lr.beat_source.unique()))}. "
                 f"Rows dropped because the coil was not oscillating (osc_ok = 0): "
                 f"{int(lr.rows_osc_fail.sum())} in {int((lr.rows_osc_fail > 0).sum())} of {len(lr)} runs. "
                 f"Temperature: mean {lr.temp_c_mean.min():.1f}-{lr.temp_c_mean.max():.1f} C across runs, "
                 f"drift {lr.temp_drift_c_per_min.min():+.3f} to {lr.temp_drift_c_per_min.max():+.3f} C/min "
                 "(saline conductivity rises about 2% per C, so temperature drift becomes signal drift).\n")

    L.append(f"## 1. Per-run summary ({FREQ})\n")
    L.append("noise_std = jitter left after removing drift and the average beat. beat_amp = beat size at "
             "the beat rate. beat_amp_noise = noise of that amplitude, MEASURED at frequencies next to "
             "the beat (not assumed white). noise_vs_white = measured / white-noise formula; above 1 means "
             "low-frequency (drift-like) noise near the beat. lod = smallest beat detectable in this run "
             "(3 sigma). snr > 3 = detected. seconds_to_detect assumes noise averages down as "
             "1/sqrt(time); drift does not, so it is a best case.\n")
    cols = ["run", "distance_cm", "shield", "condition", "beat_hz", "noise_std", "drift_per_min",
            "beat_amp", "beat_amp_noise", "noise_vs_white", "lod", "snr", "seconds_to_detect"]
    L.append(md(run_df[run_df.channel == "lhr"], cols))
    L.append("## 2. Per-run summary (Rp)\n")
    L.append(md(run_df[run_df.channel == "rp"], cols))

    pseudo = ("Windows from one run are not independent (same setup, same drift), so window-level "
              "p-values are optimistic (pseudoreplication). The run-level rows are the honest test.")
    if len(comp_df):
        cc = ["comparison", "distance_cm", "condition", "shield", "metric", "unit", "n_a", "n_b",
              "mean_a", "mean_b", "diff", "ci_low", "ci_high", "welch_p", "mannwhitney_p", "hedges_g"]
        sh = comp_df[comp_df.comparison == "shield noise"]
        L.append("## 3. Shield on vs off (noise)\n")
        L.append(pseudo + "\n")
        L.append(md(sh[sh.unit == "window"], cc))
        L.append(md(sh[sh.unit == "run"], cc))
        L.append("## 4. Open vs clot (beat amplitude)\n")
        L.append(pseudo + " With only 2 runs per group, Mann-Whitney cannot give p below 0.33 and the "
                 "Welch test is fragile.\n")
        L.append(md(comp_df[(comp_df.comparison == "open vs clot") & (comp_df.unit == "window")], cc))
        L.append(md(comp_df[(comp_df.comparison == "open vs clot") & (comp_df.unit == "run")],
                    cc + ["runs_needed_per_group"]))
    L.append("### Power analysis (80% power, alpha 0.05, two-group t-test)\n")
    L.append("`runs_needed_per_group` above uses the Hedges g from this pilot. With 2 runs per group that g "
             "is very unstable (and a bootstrap CI from 2 points is not meaningful), so treat it as a rough "
             "pilot estimate only. Plan the number of runs from this table instead:\n")
    L.append(md(power_df))
    if len(kw_df):
        L.append(f"## 5. Does distance matter? (Kruskal-Wallis across distances, {FREQ} amplitude)\n")
        L.append("Computed on windows, so the same pseudoreplication caution applies: p-values are "
                 "optimistic.\n")
        L.append(md(kw_df))
    L.append("## 6. Pulsing vs non-pulsing by distance (held-out runs)\n")
    L.append(f"Positive = non-pulsing. The two inputs are Rp and {FREQ} beat SNR. Each run contributes "
             "one mean score. AUC intervals resample runs within each class and are descriptive. "
             "Decision thresholds use training runs only.\n")
    if clf_note:
        L.append(clf_note + "\n")
    if not metrics.empty:
        for exploratory in (False, True):
            L.append("### Exploratory models\n" if exploratory else "### Primary model and baseline\n")
            L.append(md(metrics[(metrics.role == "EXPLORATORY") == exploratory]))
    L.append("## Figures\n")
    for f in figs:
        rel = Path(f).relative_to(ROOT).as_posix()
        L.append(f"- `{rel}`")
    L.append("")
    (RESULTS / f"{prefix}bench-report.md").write_text("\n".join(L), encoding="utf-8")


if __name__ == "__main__":
    sys.exit(main())
