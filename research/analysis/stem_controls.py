"""STEM positive controls and session eligibility, from data/bench/RUNS.md.

A moving metal disc checks whether the coil and the logger can recover a known
beat. The two channels must see it at the servo's recorded set rate. The Rp
waveform must also repeat between halves. Three passing controls before the
study runs and one after them qualify a session. A short control can be repeated.
Failures and missing records have separate outcomes.

Run: python research/analysis/stem_controls.py --manifest data/bench/sessions.tsv
Use --simulated for a manifest of generated runs. Files and outputs stay separate.
"""
import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import benchlib as bl

ROOT = Path(__file__).resolve().parents[2]
TESTS = {"start": "0B", "end": "0B", "saline": "2", "distilled": "3A",
         "air": "3B", "no-phantom": "0"}


def read_manifest(path, simulated):
    """Read the chronological run log; require distinct files and explicit session identities."""
    data = pd.read_csv(path, sep="\t", dtype=str, keep_default_na=False)
    required = {"file", "session", "role", "servo_hz"}
    if data.empty or not required.issubset(data):
        raise ValueError("session TSV needs rows and columns file, session, role, servo_hz")
    if data.file.str.lower().duplicated().any() or data.session.str.strip().eq("").any():
        raise ValueError("duplicate run file or empty session")
    for row in data.itertuples():
        name = Path(row.file)
        if name.name != row.file or name.suffix.lower() != ".csv":
            raise ValueError(f"{row.file}: expected a bench CSV file name")
        facts = bl.parse_name(name.stem)
        if facts["simulated"] != simulated:
            raise ValueError(f"{row.file}: evidence label conflicts with --simulated")
        if row.role == "exclude":  # document pilots, upstream tests and other non-H5 runs
            continue
        if row.role not in TESTS or facts["test"] != TESTS[row.role]:
            raise ValueError(f"{row.file}: file test does not match role {row.role}")
        hz = float(row.servo_hz)
        if not np.isfinite(hz) or not 0.3 <= hz <= 5:
            raise ValueError(f"{row.file}: servo_hz must be in the registered FFT band (0.3-5 Hz)")
        if row.role == "saline" and (facts["distance_cm"] not in (3, 5, 7)
                                     or facts["condition"] not in ("open", "clot")):
            raise ValueError(f"{row.file}: saline Test 2 needs its distance and pulsing state")
    return data


def phase_mean(signal, times, hz, bins=25):
    """Stack samples by beat phase; the same phase origin is used for both halves."""
    phase = np.floor(np.remainder(times * hz, 1.0) * bins).astype(int)
    count = np.bincount(phase, minlength=bins)
    total = np.bincount(phase, weights=signal, minlength=bins)
    return np.divide(total, count, out=np.full(bins, np.nan), where=count > 0)


def measured_repeatability_rate(run, rp, set_hz, tolerance):
    """Use servo markers, or tune the Rp lock-in within the registered FFT window."""
    marker_hz = run.beat_hz_marker
    if marker_hz is not None and np.isfinite(marker_hz) and marker_hz > 0:
        return float(marker_hz)
    lo, hi = max(0.3, set_hz - tolerance), min(5.0, set_hz + tolerance)
    candidates = np.linspace(lo, hi, 101)
    amplitudes = [bl.lockin_amplitude(rp, run.t, freq) for freq in candidates]
    return float(candidates[int(np.argmax(amplitudes))])


def evaluate_control(run, hz, observed_beats=None):
    """Return the four registered checks, raw numeric evidence, and both Rp waveforms."""
    observed = run.qc.get("servo_beats", observed_beats)
    n = len(run.t)
    duration = n / run.fs
    # Half a sample of tolerance for rounding in the resampled clock.
    cycles_per_half = (min(n // 2, n - n // 2) + 0.5) * hz / run.fs
    row = dict(run=run.name, freq_channel=run.freq_label, servo_hz=hz, observed_beats=observed)
    if observed is None or not np.isfinite(observed):
        return dict(row, status="undocumented beat count"), None
    if observed < 30 or cycles_per_half < 15:
        return dict(row, status="short"), None

    waves = None
    passed = True
    tolerance = max(1 / duration, 0.02 * hz)
    for key, ch in (("rp", "rp"), ("freq", "lhr")):
        x = bl.detrend(run.data[ch], run.fs)
        phase = np.floor(np.remainder(run.t * hz, 1.0) * 25).astype(int)
        wave = phase_mean(x, run.t, hz)
        residual = x - wave[phase]
        noise, _ = bl.lockin_noise(residual, run.t, hz, run.fs)
        snr = bl.lockin_amplitude(x, run.t, hz) / noise if noise > 0 else np.nan
        freqs, amplitudes = bl.spectrum(x, run.fs)
        band = (freqs >= 0.3) & (freqs <= 5.0)
        peak = freqs[band][np.argmax(amplitudes[band])] if band.any() else np.nan
        row.update({f"{key}_snr": snr, f"{key}_peak_hz": peak})
        passed = passed and snr >= 5 and abs(peak - hz) <= tolerance
        if ch == "rp":
            halves = (slice(0, n // 2), slice(n // 2, n))
            fold_hz = measured_repeatability_rate(run, x, hz, tolerance)
            waves = np.array([phase_mean(x[h], run.t[h], fold_hz) for h in halves])
    corr = np.nan
    if np.isfinite(waves).all() and np.all(waves.std(axis=1) > 0):
        corr = np.corrcoef(waves)[0, 1]
    row.update(half_wave_r=corr, fft_tolerance_hz=tolerance,
               status="pass" if passed and corr >= 0.8 else "fail")
    return row, waves


def session_status(rows):
    """Gate each session in acquisition order. A later passing run cannot erase a failed control."""
    valid = rows[(rows.role != "exclude") & (rows.status != "short")]
    starts = valid[valid.role == "start"]
    ends = valid[valid.role == "end"]
    samples = valid[~valid.role.isin(["start", "end"])]
    if starts.status.eq("fail").any():
        return "setup or pipeline failure"
    if len(starts) != 3 or not starts.status.eq("pass").all() or samples.empty:
        return "incomplete session"
    if starts.index.max() >= samples.index.min() or len(ends) != 1 or ends.index.min() <= samples.index.max():
        return "incomplete session"
    if ends.status.iloc[0] == "fail":
        return "setup drift"
    return "pass" if ends.status.iloc[0] == "pass" else "incomplete session"


def evaluate_sessions(manifest, runs):
    """Evaluate controls once and attach their session verdict to every listed study run."""
    rows, waves = [], {}
    for record in manifest.to_dict("records"):
        name = Path(record["file"]).stem
        row = dict(record, run=name, status="study run")
        if record["role"] in ("start", "end"):
            observed = record.get("servo_beats")
            if observed:
                observed = int(observed)
            control, pair = evaluate_control(runs[name], float(record["servo_hz"]), observed or None)
            row.update(control)
            if pair is not None:
                waves[name] = pair
        rows.append(row)
    table = pd.DataFrame(rows)
    for _, group in table.groupby("session", sort=False):
        table.loc[group.index, "session_status"] = session_status(group)
    table.loc[table.role == "exclude", "session_status"] = "excluded"
    return table, waves


def save_controls(table, waves, results, figures, simulated):
    """Save the audit trail and overlaid first/second-half waveform for every evaluated control."""
    label = "SIMULATED" if simulated else "MEASURED"
    results.mkdir(parents=True, exist_ok=True)
    figures.mkdir(parents=True, exist_ok=True)
    table.to_csv(results / f"{label}-stem-session-controls.csv", index=False)
    for run_name, pair in waves.items():
        fig, ax = plt.subplots(figsize=(5.5, 3.5), layout="constrained")
        for wave, label_half in zip(pair, ("First half", "Second half")):
            ax.plot(np.arange(len(wave)) / len(wave), wave - wave.mean(), label=label_half)
        ax.set(xlabel="Beat phase (cycles)", ylabel="Rp change (counts)",
               title=f"{label} positive control: Rp repeatability")
        ax.legend()
        fig.savefig(figures / f"{label}-stem-wave-{run_name}.png", dpi=300)
        plt.close(fig)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", required=True, type=Path)
    parser.add_argument("--simulated", action="store_true")
    args = parser.parse_args(argv)
    manifest = read_manifest(args.manifest, args.simulated)
    controls = manifest[manifest.role.isin(["start", "end"])]
    runs = {Path(f).stem: bl.load_run(args.manifest.parent / f) for f in controls.file}
    table, waves = evaluate_sessions(manifest, runs)
    save_controls(table, waves, ROOT / "research/analysis/results", ROOT / "research/figures", args.simulated)
    print(table[["session", "session_status"]].drop_duplicates().to_string(index=False))


if __name__ == "__main__":
    main()

