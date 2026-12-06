"""
benchlib.py - reusable functions for MagPerf bench data (LDC1101 Rp / LHR).

Used by `bench_analysis.py`. Every function has a short "In plain words" note so
any team member can explain it to a judge.

Input formats (one CSV per run). Both load the same way; the format is detected
from the column names:
    1. DAQ app:          timestamp_us,rp_raw,lhr_raw
       (lhr_raw = 24-bit LHR_DATA, the high-resolution frequency count)
    2. Step 2 firmware (inputs/2026-10-17-firmware-MagPerfStep2.ino, serial log):
       "# ..." header lines (sample_hz, servo on/off, bpm, notes), then
       t_us,rp_raw,l_raw,osc_ok,temp_c,servo_deg,beat_n,beat_t_us
       (l_raw = 16-bit L_DATA, an inverse-frequency (period) count: in RP+L mode
       f_SENSOR = f_CLKIN x RESP_TIME / (3 x L_DATA), LDC1101 datasheet. It is
       coarser than LHR and moves in the OPPOSITE direction: L_DATA rises when
       the sensor frequency falls. It is never called LHR in outputs). Rows with osc_ok = 0 (coil not oscillating) are
       dropped and counted. The servo beat markers (beat_t_us) give the exact
       beat rate and the start of each beat, so no FFT guess is needed.
Internally the frequency channel is always keyed "lhr"; use `run.freq_label`
("LHR" or "L_DATA") for any text a person reads.

Run facts are read from the file name, e.g.
    2027-01-10-test-B-5cm-shield-on-clot-r2.csv
    -> test B, 5 cm, shield on, condition clot, repeat 2.
The condition token (`open` or `clot`) is needed for the clot-vs-open comparison
and the classifier. Files whose name starts with SIMULATED are fake test data.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import signal, stats

CHANNELS = ("lhr", "rp")


# --------------------------------------------------------------------------- loading
@dataclass
class Run:
    path: Path
    name: str
    simulated: bool
    test: str | None
    distance_cm: float | None
    shield: str | None          # "on" / "off" / None
    condition: str | None       # "open" / "clot" / None
    repeat: int | None
    fs: float                   # samples per second after resampling
    t: np.ndarray               # seconds from start, evenly spaced
    data: dict = field(default_factory=dict)   # channel -> np.ndarray
    fmt: str = "daq"            # "daq" or "step2" (see module docstring)
    freq_label: str = "LHR"     # name of the frequency channel for people: "LHR" or "L_DATA"
    beat_hz_marker: float | None = None   # beat rate from servo markers (step2 only)
    qc: dict = field(default_factory=dict)  # data-quality facts (dropped rows, temperature, notes)


def parse_name(name: str) -> dict:
    """Read test letter, distance, shield, condition and repeat from a file name.

    In plain words: the file name is the label on the run, so we read the label.
    """
    low = name.lower()
    out = {"simulated": low.startswith("simulated")}
    m = re.search(r"test[-_]([a-z0-9]+)", low)
    out["test"] = m.group(1).upper() if m else None
    m = re.search(r"(\d+(?:\.\d+)?)\s*cm", low)
    out["distance_cm"] = float(m.group(1)) if m else None
    m = re.search(r"shield[-_ ]?(on|off)", low)
    out["shield"] = m.group(1) if m else None
    if re.search(r"(^|[-_])(clot|blocked|block)([-_.]|$)", low):
        out["condition"] = "clot"
    elif re.search(r"(^|[-_])(open|flow|noclot|no-clot)([-_.]|$)", low):
        out["condition"] = "open"
    else:
        out["condition"] = None
    m = re.search(r"[-_]r(\d+)", low)
    out["repeat"] = int(m.group(1)) if m else None
    return out


U32 = 2 ** 32   # ESP32 micros() is a 32-bit counter: it rolls over to 0 every ~71.6 min


def unwrap_micros(t_us: np.ndarray) -> np.ndarray:
    """Undo the 32-bit micros() rollover so time keeps increasing.

    In plain words: the ESP32 stopwatch counts microseconds in a 32-bit number and
    restarts at 0 after about 71.6 minutes. Each time we see it jump backwards by
    more than half its range, we add one full lap (2^32 us).
    """
    t = np.asarray(t_us, dtype=float)
    jumps = np.diff(t) < -U32 / 2
    return t + U32 * np.concatenate([[0], np.cumsum(jumps)])


def read_header(path: Path) -> dict:
    """Read the "# key=value" lines the Step 2 firmware prints before and during a run."""
    head, notes = {}, []
    with path.open(encoding="utf-8", errors="replace") as fh:
        for line in fh:
            if not line.startswith("#"):
                continue
            body = line[1:].strip()
            if body.lower().startswith("note:"):
                notes.append(body[5:].strip())
                continue
            for key, val in re.findall(r"(\w+)=([^\s]+)", body):
                head[key.lower()] = val
    head["notes"] = notes
    return head


def _read_table(path: Path) -> tuple[pd.DataFrame, str, dict]:
    """Read a run CSV in either supported format -> (columns timestamp_us/rp_raw/lhr_raw, fmt, qc)."""
    # A log copied from a serial monitor can start with ESP32 boot text. Start reading at
    # the real column-header line, skip "#" lines, and turn any garbled value into NaN.
    skip = 0
    with path.open(encoding="utf-8", errors="replace") as fh:
        for i, line in enumerate(fh):
            if line.strip().lower().startswith(("t_us,", "timestamp_us,")):
                skip = i
                break
    df = pd.read_csv(path, skiprows=skip, comment="#", skip_blank_lines=True,
                     encoding_errors="replace", on_bad_lines="skip")
    df.columns = [c.strip().lower() for c in df.columns]
    df = df.apply(pd.to_numeric, errors="coerce")
    qc: dict = {}
    if {"timestamp_us", "rp_raw", "lhr_raw"}.issubset(df.columns):
        return df, "daq", qc
    step2 = {"t_us", "rp_raw", "l_raw"}
    if not step2.issubset(df.columns):
        raise ValueError(f"{path.name}: expected DAQ columns timestamp_us,rp_raw,lhr_raw or "
                         f"Step 2 firmware columns t_us,rp_raw,l_raw,...; got {list(df.columns)}")
    head = read_header(path)
    qc["notes"] = head["notes"]
    for key in ("sample_hz", "bpm", "servo"):
        if key in head:
            qc[f"header_{key}"] = head[key]
    df = df.dropna(subset=["t_us", "rp_raw", "l_raw"]).reset_index(drop=True)
    df["timestamp_us"] = unwrap_micros(df["t_us"].to_numpy(float))
    qc["rows_total"] = len(df)
    if "osc_ok" in df.columns:
        bad = df["osc_ok"].fillna(0).astype(int) != 1
        qc["rows_osc_fail"] = int(bad.sum())
        df = df[~bad]
    if "temp_c" in df.columns:
        tc = pd.to_numeric(df["temp_c"], errors="coerce")
        ok = tc.notna().to_numpy()
        if ok.sum() >= 2:
            tmin = (df["timestamp_us"].to_numpy(float)[ok] - df["timestamp_us"].iloc[0]) / 60e6
            qc["temp_c_mean"] = float(tc[ok].mean())
            qc["temp_c_range"] = float(tc[ok].max() - tc[ok].min())
            qc["temp_drift_c_per_min"] = float(np.polyfit(tmin, tc[ok].to_numpy(float), 1)[0])
    if {"beat_n", "beat_t_us"}.issubset(df.columns):
        beats = df[df["beat_n"] >= 1].drop_duplicates("beat_n")
        if len(beats) >= 3:
            starts = unwrap_micros(beats["beat_t_us"].to_numpy(float))
            qc["beat_starts_us"] = starts
    return df.rename(columns={"l_raw": "lhr_raw"}), "step2", qc


def load_run(path: str | Path) -> Run:
    """Load one CSV (DAQ app or Step 2 firmware format) and put it on an even time grid.

    In plain words: the logger's timestamps wobble a little, so we line the samples
    up on a perfectly even clock (linear interpolation). Even spacing is needed for
    the FFT and for cutting the signal into beats. If the file has servo beat
    markers, the run is trimmed to start exactly at the first full beat, so
    "time 0" is "beat start" and every beat lines up in the averaging.
    """
    path = Path(path)
    df, fmt, qc = _read_table(path)
    need = ["timestamp_us", "rp_raw", "lhr_raw"]
    df = df.dropna(subset=need).sort_values("timestamp_us").drop_duplicates("timestamp_us")
    beat_hz_marker = None
    starts = qc.pop("beat_starts_us", None)
    if starts is not None:
        beat_hz_marker = 1e6 / float(np.median(np.diff(starts)))
        first = starts[starts >= df["timestamp_us"].iloc[0]]
        if len(first):
            df = df[df["timestamp_us"] >= first[0]]
    if len(df) < 10:
        raise ValueError(f"{path.name}: fewer than 10 usable samples after cleaning")
    t_raw = (df["timestamp_us"].to_numpy(float) - df["timestamp_us"].iloc[0]) / 1e6
    raw = {"lhr": df["lhr_raw"].to_numpy(float), "rp": df["rp_raw"].to_numpy(float)}
    dt = np.diff(t_raw)
    if np.all(np.abs(dt - dt.mean()) < 0.5 * dt.mean()):
        # No missing samples: keep every reading as-is, just give it an even clock.
        # (Interpolating here would blend neighbours and hide part of the noise.)
        fs = (len(t_raw) - 1) / t_raw[-1]
        t = np.arange(len(t_raw)) / fs
        data = raw
    else:
        # Gaps (dropped samples): fill them by linear interpolation on an even clock.
        fs = 1.0 / np.median(dt)
        t = np.arange(0, t_raw[-1], 1.0 / fs)
        data = {ch: np.interp(t, t_raw, v) for ch, v in raw.items()}
        qc["gaps_filled"] = True
    meta = parse_name(path.stem)
    return Run(path=path, name=path.stem, fs=fs, t=t, data=data, fmt=fmt,
               freq_label="LHR" if fmt == "daq" else "L_DATA",
               beat_hz_marker=beat_hz_marker, qc=qc, **meta)


def find_runs(folder: str | Path, simulated: bool) -> list[Path]:
    """List bench CSVs. Real and SIMULATED files are never mixed in one analysis."""
    files = sorted(Path(folder).glob("*.csv"))
    return [f for f in files if f.name.lower().startswith("simulated") == simulated]


# --------------------------------------------------------------------------- noise and drift
def drift_per_min(t: np.ndarray, x: np.ndarray) -> float:
    """Slope of a straight-line fit, in counts per minute.

    In plain words: how fast the reading slowly creeps up or down on its own.
    """
    return float(np.polyfit(t, x, 1)[0] * 60.0)


def detrend(x: np.ndarray, fs: float, cutoff_hz: float = 0.3) -> np.ndarray:
    """Remove slow drift with a gentle high-pass filter (keeps the heartbeat).

    In plain words: the sensor wanders slowly (temperature, settling). The heartbeat
    is much faster (about 1 per second), so we filter out anything slower than
    `cutoff_hz` and keep the beat.
    """
    x = signal.detrend(x, type="linear")
    sos = signal.butter(2, cutoff_hz, btype="highpass", fs=fs, output="sos")
    return signal.sosfiltfilt(sos, x)


def bandpass(x: np.ndarray, fs: float, lo: float = 0.5, hi: float = 5.0) -> np.ndarray:
    """Keep only 0.5-5 Hz, the range where a heartbeat and its harmonics live.

    In plain words: throws away slow drift and fast electrical noise. Caution: 60 Hz
    mains hum is only removed if its sampled "alias" lands outside 0.5-5 Hz. A sampled
    tone at 60 Hz shows up at |60 - k * fs|; at fs = 50 that is 10 Hz (removed), but at
    fs near 59 or 61 it is near 1 Hz, right on the beat. `mains_alias_warnings` checks this.
    """
    hi = min(hi, 0.45 * fs)
    sos = signal.butter(3, [lo, hi], btype="bandpass", fs=fs, output="sos")
    return signal.sosfiltfilt(sos, x)


def alias_hz(tone_hz: float, fs: float) -> float:
    """Where a tone at `tone_hz` appears after sampling at `fs` (between 0 and fs/2).

    In plain words: a sensor that samples too slowly sees a fast tone as a slow fake
    one, like a spinning wheel that looks still on video.
    """
    return float(abs(tone_hz - round(tone_hz / fs) * fs))


def mains_alias_warnings(fs: float, lo: float = 0.5, hi: float = 5.0) -> list[str]:
    """Warn if 50 or 60 Hz mains hum (or its 2nd harmonic) aliases into the beat band."""
    out = []
    for mains in (50.0, 60.0, 100.0, 120.0):
        a = alias_hz(mains, fs)
        if lo <= a <= hi:
            out.append(f"{mains:g} Hz mains hum aliases to {a:.2f} Hz at fs = {fs:.2f} Hz, "
                       f"inside the {lo:g}-{hi:g} Hz beat band: the band-pass cannot remove it.")
    return out


def allan_deviation(x: np.ndarray, fs: float, n_taus: int = 30):
    """Overlapping Allan deviation.

    In plain words: average the signal over a window of length tau, then see how much
    neighbouring averages differ. If the curve goes DOWN as tau grows, averaging helps
    (random noise). Where it bottoms out and turns UP, drift takes over: averaging
    longer than that point no longer helps. The bottom is the best stability we can get.
    Returns (taus in seconds, Allan deviation in counts).
    """
    n = len(x)
    max_m = max(1, n // 4)
    ms = np.unique(np.logspace(0, np.log10(max_m), n_taus).astype(int))
    cs = np.concatenate([[0.0], np.cumsum(x)])
    taus, adev = [], []
    for m in ms:
        avg = (cs[m:] - cs[:-m]) / m           # moving averages of length m
        d = avg[m:] - avg[:-m]
        if len(d) < 2:
            continue
        taus.append(m / fs)
        adev.append(np.sqrt(0.5 * np.mean(d ** 2)))
    return np.array(taus), np.array(adev)


# --------------------------------------------------------------------------- beat rate and FFT
def spectrum(x: np.ndarray, fs: float):
    """Amplitude spectrum (FFT) with a Hann window.

    In plain words: splits the signal into pure tones and shows how strong each
    frequency is. A pumping loop should show a spike at the beat rate.
    """
    x = x - np.mean(x)
    w = np.hanning(len(x))
    amp = np.abs(np.fft.rfft(x * w)) * 2 / np.sum(w)
    f = np.fft.rfftfreq(len(x), 1 / fs)
    return f, amp


def estimate_beat_hz(x: np.ndarray, fs: float, lo: float = 0.5, hi: float = 3.0):
    """Find the beat rate as the tallest FFT peak between 0.5 and 3 Hz.

    In plain words: looks for the strongest repeating rhythm in the human heart-rate
    range. Returns (beat_hz, peak_prominence). A prominence near 1 means no clear beat;
    then the estimate is unreliable and you should give --beat-hz from the servo setting.
    """
    f, a = spectrum(detrend(x, fs), fs)
    band = (f >= lo) & (f <= hi)
    i = np.argmax(a[band])
    prominence = float(a[band][i] / np.median(a[band]))
    return float(f[band][i]), prominence


# --------------------------------------------------------------------------- beat-synced averaging
def beat_matrix(x: np.ndarray, t: np.ndarray, beat_hz: float, n_bins: int = 25):
    """Cut the signal into beats and line them up (one row per complete beat).

    In plain words: every beat should look the same, but each one is buried in noise.
    Stacking many beats on top of each other and averaging makes the random noise
    cancel while the real beat shape stays. Noise shrinks by sqrt(number of beats).
    Returns an array (n_beats, n_bins); each row has its own mean removed.
    """
    beat_idx = np.floor(t * beat_hz).astype(int)
    phase_bin = np.floor(((t * beat_hz) % 1.0) * n_bins).astype(int)
    rows = []
    for b in np.unique(beat_idx):
        sel = beat_idx == b
        if np.unique(phase_bin[sel]).size < n_bins:   # skip partial beats at the ends
            continue
        row = np.bincount(phase_bin[sel], weights=x[sel], minlength=n_bins) / np.bincount(
            phase_bin[sel], minlength=n_bins)
        rows.append(row - row.mean())
    return np.array(rows)


def lockin_amplitude(x: np.ndarray, t: np.ndarray, freq: float) -> float:
    """Size of the part of the signal that repeats at exactly `freq` (first harmonic).

    In plain words: like a radio tuned to the beat rate. It measures how much the
    signal goes up and down at the heartbeat rate, ignoring everything else.
    Returned as an amplitude in counts (half the peak-to-peak of a pure sine).
    """
    x = x - np.mean(x)
    c = 2.0 / len(x) * np.sum(x * np.exp(-2j * np.pi * freq * t))
    return float(np.abs(c))


def lockin_noise(resid: np.ndarray, t: np.ndarray, beat_hz: float, fs: float,
                 min_hz: float = 0.4, n_side: int = 8):
    """Noise level of the lock-in measurement, measured next to the beat frequency.

    In plain words: we tune the same "radio" to frequencies just beside the heartbeat
    (beat +/- 0.2 to 0.8 Hz), where there is no beat, and see how big the reading is
    from noise alone. This is honest even when the noise is not "white" (spread
    evenly over all frequencies): Rp drift puts extra noise at low frequencies, near
    the beat, and a white-noise formula would underestimate it about 2x.
    Uses the residual (beat already removed), skips frequencies within 0.1 Hz of any
    beat harmonic and below `min_hz` (the drift filter removes those).
    Returns (sigma per lock-in component, number of frequencies used). If fewer
    than 4 frequencies are usable, returns (nan, n).
    """
    offs = np.linspace(0.2, 0.8, n_side)
    freqs = np.concatenate([beat_hz - offs, beat_hz + offs])
    nyq = 0.45 * fs
    harmonics = beat_hz * np.arange(1, int(nyq / beat_hz) + 2)
    ok = [f for f in freqs if min_hz <= f <= nyq and np.min(np.abs(harmonics - f)) > 0.1]
    if len(ok) < 4:
        return np.nan, len(ok)
    amps = np.array([lockin_amplitude(resid, t, f) for f in ok])
    # For pure noise |c|^2 = re^2 + im^2, with mean 2 sigma^2, so sigma = RMS(|c|) / sqrt(2).
    return float(np.sqrt(np.mean(amps ** 2) / 2.0)), len(ok)


@dataclass
class ChannelResult:
    channel: str
    raw_std: float
    drift_per_min: float
    noise_std: float            # leftover noise after removing drift and the average beat
    beat_amp: float             # lock-in amplitude over the whole run (counts)
    beat_amp_noise: float       # noise of the amplitude measurement (1 sigma, measured off-beat)
    beat_amp_noise_white: float  # same, from the white-noise formula (for comparison only)
    snr: float                  # beat_amp / beat_amp_noise
    lod: float                  # 3-sigma detection limit for beat_amp (counts)
    seconds_to_detect: float    # run length needed for this amplitude to reach SNR 3
    template: np.ndarray        # average beat shape
    template_se: np.ndarray     # its standard error
    n_beats: int
    taus: np.ndarray
    adev: np.ndarray


def analyze_channel(run: Run, channel: str, beat_hz: float) -> ChannelResult:
    """All single-run numbers for one channel (LHR or Rp).

    In plain words:
    - noise_std: how much the reading jitters once drift and the beat are removed.
    - beat_amp: how big the beat is, measured over the whole run.
    - snr: beat_amp divided by what pure noise would give. Above 3 = clearly detected.
    - lod (limit of detection): the smallest beat we could detect with this noise and
      run length (3 x noise level of the amplitude measurement).
    - beat_amp_noise: the noise of the beat_amp measurement, MEASURED at frequencies
      next to the beat (see `lockin_noise`), not assumed from a formula.
    - seconds_to_detect: how long a run must be to detect this beat at SNR 3.
      ASSUMPTION: noise averages down as 1/sqrt(time). That holds for random noise
      but NOT for drift (drift does not average away), so with real Rp drift this is
      a best case. Check the Allan deviation: averaging longer than its minimum does
      not help.
    """
    x, t, fs = run.data[channel], run.t, run.fs
    xd = detrend(x, fs)
    mat = beat_matrix(xd, t, beat_hz)
    n_bins = mat.shape[1]
    template = mat.mean(axis=0)
    template_se = mat.std(axis=0, ddof=1) / np.sqrt(len(mat))

    # Residual noise = detrended signal minus the average beat at each sample's phase.
    phase_bin = np.floor(((t * beat_hz) % 1.0) * n_bins).astype(int)
    resid = xd - template[phase_bin]
    noise_std = float(np.std(resid, ddof=1))

    n = len(xd)
    amp = lockin_amplitude(xd, t, beat_hz)
    amp_noise_white = noise_std * np.sqrt(2.0 / n)   # only right if the noise is white
    amp_noise, _ = lockin_noise(resid, t, beat_hz, fs)
    if not np.isfinite(amp_noise):                   # run too short / band too narrow
        amp_noise = amp_noise_white
    snr = amp / amp_noise if amp_noise > 0 else np.nan
    lod = 3 * amp_noise
    duration = n / fs
    secs = duration * (3 * amp_noise / amp) ** 2 if amp > 0 else np.inf
    # Allan deviation on the raw signal minus the beat (drift kept, beat removed), so the
    # beat's own rise and fall does not put fake bumps in the curve.
    taus, adev = allan_deviation(x - template[phase_bin], fs)
    return ChannelResult(
        channel=channel, raw_std=float(np.std(x, ddof=1)), drift_per_min=drift_per_min(t, x),
        noise_std=noise_std, beat_amp=amp, beat_amp_noise=amp_noise,
        beat_amp_noise_white=amp_noise_white, snr=snr, lod=lod,
        seconds_to_detect=secs, template=template, template_se=template_se, n_beats=len(mat),
        taus=taus, adev=adev)


# --------------------------------------------------------------------------- group statistics
def hedges_g(a: np.ndarray, b: np.ndarray) -> float:
    """Effect size: difference in means divided by the pooled spread (bias-corrected).

    In plain words: how many "typical spreads" apart the two groups are.
    About 0.2 = small, 0.5 = medium, 0.8+ = large.
    """
    a, b = np.asarray(a, float), np.asarray(b, float)
    na, nb = len(a), len(b)
    if na < 2 or nb < 2:
        return np.nan
    sp = np.sqrt(((na - 1) * a.var(ddof=1) + (nb - 1) * b.var(ddof=1)) / (na + nb - 2))
    if sp == 0:
        return np.nan
    d = (a.mean() - b.mean()) / sp
    return float(d * (1 - 3 / (4 * (na + nb) - 9)))


def bootstrap_ci(a, b, n_boot: int = 2000, seed: int = 0):
    """95% confidence interval for mean(a) - mean(b) by resampling.

    In plain words: we re-draw our measurements at random thousands of times and see
    how much the difference moves. The middle 95% of those differences is the CI.
    If it does not include 0, the difference is probably real.
    """
    rng = np.random.default_rng(seed)
    a, b = np.asarray(a, float), np.asarray(b, float)
    diffs = [rng.choice(a, len(a)).mean() - rng.choice(b, len(b)).mean() for _ in range(n_boot)]
    return float(np.percentile(diffs, 2.5)), float(np.percentile(diffs, 97.5))


def compare_groups(a, b, label_a: str, label_b: str) -> dict:
    """Compare two groups: means, difference with 95% CI, Welch t-test, Mann-Whitney, effect size.

    In plain words:
    - Welch t-test: are the averages different? (does not assume equal spreads)
    - Mann-Whitney: same question without assuming a bell curve (uses ranks).
    - p < 0.05 means a difference this big would be unlikely if there were no real effect.
    """
    a, b = np.asarray(a, float), np.asarray(b, float)
    out = {"group_a": label_a, "group_b": label_b, "n_a": len(a), "n_b": len(b),
           "mean_a": a.mean() if len(a) else np.nan, "mean_b": b.mean() if len(b) else np.nan}
    out["diff"] = out["mean_a"] - out["mean_b"]
    if len(a) >= 2 and len(b) >= 2:
        out["ci_low"], out["ci_high"] = bootstrap_ci(a, b)
        out["welch_p"] = float(stats.ttest_ind(a, b, equal_var=False).pvalue)
        out["mannwhitney_p"] = float(stats.mannwhitneyu(a, b, alternative="two-sided").pvalue)
        out["hedges_g"] = hedges_g(a, b)
    else:
        out.update(ci_low=np.nan, ci_high=np.nan, welch_p=np.nan, mannwhitney_p=np.nan, hedges_g=np.nan)
    return out


def runs_needed(effect_size: float, power: float = 0.8, alpha: float = 0.05) -> float:
    """Power analysis: runs per group needed to detect `effect_size` (Hedges g).

    In plain words: if the true difference is this big, how many runs of each kind
    do we need so that 80% of the time our test says "different" (at p < 0.05)?
    """
    g = abs(effect_size)
    if not np.isfinite(g) or g == 0:
        return np.nan
    # Try 2, 3, 4, ... runs per group until the t-test reaches the wanted power.
    for n in range(2, 2001):
        if ttest_power(g, n, alpha) >= power:
            return float(n)
    return np.inf          # more than 2000 runs: effectively undetectable


def ttest_power(g: float, n: int, alpha: float = 0.05) -> float:
    """Power of a two-sided, two-group t-test with n runs per group (noncentral t).

    In plain words: the chance our test says "different" if the true effect is g.
    For very large effects scipy can return NaN (number overflow); the true power
    there is essentially 1, so we use 1.
    """
    df = 2 * n - 2
    nc = g * np.sqrt(n / 2)
    tc = stats.t.ppf(1 - alpha / 2, df)
    p = stats.nct.sf(tc, df, nc) + stats.nct.cdf(-tc, df, nc)
    if not np.isfinite(p):
        p = 1.0 if g >= 3 else 0.0
    return float(p)


# --------------------------------------------------------------------------- classifier
def window_features(run: Run, beat_hz: float, beats_per_window: int = 5) -> pd.DataFrame:
    """Cut a run into windows of a few beats and describe each window with numbers.

    In plain words: the classifier sees short slices of a run (like a few seconds
    of a patient), not the whole run. Features per slice:
    - lhr_amp, rp_amp: size of the beat (lock-in amplitude) in each channel
    - lhr_noise, rp_noise: leftover jitter in each channel
    - distance_cm, shield_on: known setup facts
    """
    win_s = beats_per_window / beat_hz
    xd = {ch: detrend(run.data[ch], run.fs) for ch in CHANNELS}
    t = run.t
    rows = []
    n_win = int(t[-1] // win_s)
    for w in range(n_win):
        sel = (t >= w * win_s) & (t < (w + 1) * win_s)
        row = {"run": run.name, "window": w, "distance_cm": run.distance_cm,
               "shield_on": 1 if run.shield == "on" else 0, "condition": run.condition}
        for ch in CHANNELS:
            seg, ts = xd[ch][sel], t[sel]
            amp = lockin_amplitude(seg, ts, beat_hz)
            row[f"{ch}_amp"] = amp
            # Noise = total variance minus the variance of the beat-rate sine (amp^2 / 2).
            row[f"{ch}_noise"] = float(np.sqrt(max(np.var(seg) - amp ** 2 / 2, 0)))
        rows.append(row)
    return pd.DataFrame(rows)


FEATURES = ["lhr_amp", "rp_amp", "lhr_noise", "rp_noise", "distance_cm", "shield_on"]


def classify(windows: pd.DataFrame, seed: int = 0):
    """Clot vs open classifier with cross-validation grouped by run.

    In plain words: we train a model on some runs and test it on runs it has NEVER
    seen (all windows of a run stay together, so the model cannot cheat by
    memorising one run). Repeat until every run has been tested once.
    - Logistic regression: draws a straight dividing line through the features.
    - Random forest: many small yes/no decision trees that vote.
    - SVM: finds the widest possible gap between the two groups.
    Metrics (clot = positive):
    - sensitivity: of the real clots, how many did we catch?
    - specificity: of the open vessels, how many did we correctly call open?
    - AUC: 0.5 = coin flip, 1.0 = perfect ranking of clot vs open.
    Returns (metrics table, dict of out-of-fold clot scores per model, y_true).
    """
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import accuracy_score, confusion_matrix, roc_auc_score
    from sklearn.model_selection import StratifiedGroupKFold
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    from sklearn.svm import SVC

    df = windows.dropna(subset=["condition"]).reset_index(drop=True)
    y = (df["condition"] == "clot").astype(int).to_numpy()
    X = df[FEATURES].to_numpy(float)
    groups = df["run"].to_numpy()
    runs_per_class = df.groupby("condition")["run"].nunique()
    if len(runs_per_class) < 2 or runs_per_class.min() < 2:
        raise ValueError("Need at least 2 runs of each condition (open and clot) to cross-validate.")
    k = int(min(5, runs_per_class.min()))
    cv = StratifiedGroupKFold(n_splits=k, shuffle=True, random_state=seed)

    models = {
        "Logistic regression": make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)),
        "Random forest": RandomForestClassifier(n_estimators=300, random_state=seed),
        "SVM": make_pipeline(StandardScaler(), SVC(random_state=seed)),
    }
    rows, probs = [], {}
    for name, model in models.items():
        p = np.zeros(len(y))          # score: higher = more clot-like (used for ROC / AUC)
        pred = np.zeros(len(y), int)  # yes/no call (used for accuracy, sensitivity, specificity)
        for tr, te in cv.split(X, y, groups):
            model.fit(X[tr], y[tr])
            if hasattr(model, "predict_proba"):
                p[te] = model.predict_proba(X[te])[:, 1]
            else:
                p[te] = model.decision_function(X[te])
            pred[te] = model.predict(X[te])
        tn, fp, fn, tp = confusion_matrix(y, pred, labels=[0, 1]).ravel()
        rows.append({"model": name, "folds": k, "windows": len(y), "runs": len(set(groups)),
                     "accuracy": accuracy_score(y, pred),
                     "sensitivity": tp / (tp + fn) if tp + fn else np.nan,
                     "specificity": tn / (tn + fp) if tn + fp else np.nan,
                     "auc": roc_auc_score(y, p)})
        probs[name] = p
    return pd.DataFrame(rows), probs, y, df
