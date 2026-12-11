"""Real heartbeat and breathing timing from a public ICU dataset (BIDMC), for the twin (M-13).

Plain words: the twin's virtual patients normally get made-up heart and breathing rhythms
(physiology.py, the "parametric fallback"). Real patients are messier: the heart rate wanders,
breaths come unevenly, some breaths are deep and some shallow. This module takes those rhythms
from 53 real, de-identified ICU recordings (the BIDMC PPG and Respiration Dataset on PhysioNet),
so the virtual cohort inherits real irregularity. We use only the TIMING (when each heartbeat
and each breath happened, and how deep each breath was), never any diagnosis or patient detail.

Source (verified 2026-12-10, row in research/data/SOURCES.md):
- Dataset: BIDMC PPG and Respiration Dataset v1.0.0, https://physionet.org/content/bidmc/1.0.0/
  License: Open Data Commons Attribution License v1.0 (ODC-By 1.0).
- Dataset paper: Pimentel et al., "Toward a Robust Estimation of Respiratory Rate From Pulse
  Oximeters", IEEE Trans Biomed Eng 64(8):1914-1923, doi 10.1109/TBME.2016.2613124 (Crossref
  year 2017; the dataset README says 2016).
- PhysioNet: Goldberger et al., Circulation 2000, doi 10.1161/01.CIR.101.23.e215.

What the data gives (per recording, 8 minutes): ECG lead II, PPG and the impedance breathing
signal at 125 Hz; the bedside monitor's heart rate once per second; and breath marks placed by
two human annotators on the impedance signal.

How we turn it into drivers:
1. Beats: we find each R wave (the tall spike of each heartbeat) in ECG lead II with a simple
   Pan-Tompkins-style detector: band-pass 5-20 Hz, square the slope, smooth over 150 ms, take
   peaks at least 0.3 s apart, then move each mark to the tallest ECG point just before it.
2. Quality check (QC): the detected heart rate must agree with the monitor's own heart rate
   (median within 5 beats/min), and almost every beat-to-beat gap must be physically possible
   (0.3-2.0 s). Recordings that fail are left out and listed, never silently fixed.
3. Breaths: each annotator-1 mark starts one breath; a breath lasts until the next mark, capped
   at 1.5 x the median breath length (a longer gap becomes a breath followed by a pause, which is
   how physiology.py draws an apnea).
4. Breath DEPTH is not taken from BIDMC. The impedance signal in the CSV files is scaled to 0-1
   and sits flat on 0 or 1 (clipped) for more than 1% of samples in most recordings (the QC
   table lists the clipped share per record), so its swing does not measure depth. Depth stays
   parametric in physiology.py (breath_cv, sighs).

Everything the twin builds from these drivers is still SIMULATED; only the timing is borrowed.

Run `python research/ml/twin/drivers_bidmc.py --download` once (about 150 MB into the ignored
folder data/external/bidmc/, SHA-256 checked), then `--qc` prints the per-record QC table.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import sys
import urllib.request
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from numpy.typing import NDArray
from scipy.signal import butter, filtfilt, find_peaks

BASE_URL = "https://physionet.org/files/bidmc/1.0.0/"
FS_HZ = 125.0
N_RECORDS = 53
CACHE_DIR = Path(__file__).resolve().parents[3] / "data" / "external" / "bidmc"
KINDS = ("Signals", "Numerics", "Breaths")

HR_TOLERANCE_BPM = 5.0       # QC: detected vs monitor heart rate, median over the record
RR_RANGE_S = (0.3, 2.0)      # QC: a beat-to-beat gap outside this is not physical (200-30 bpm)
MAX_BAD_RR_FRAC = 0.05       # QC: at most 5% of gaps may fall outside RR_RANGE_S
MAX_BREATH_FACTOR = 1.5      # breath length cap, x median; the rest of a long gap is a pause


def record_ids() -> list[str]:
    return [f"{i:02d}" for i in range(1, N_RECORDS + 1)]


def csv_name(rec: str, kind: str) -> str:
    return f"bidmc_{rec}_{kind}.csv"


def download(cache_dir: Path = CACHE_DIR, records: list[str] | None = None) -> list[Path]:
    """Fetch the CSV files into cache_dir and check each one against PhysioNet's SHA-256 list."""
    cache_dir.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(BASE_URL + "SHA256SUMS.txt", timeout=60) as r:
        sums = {}
        for line in r.read().decode().splitlines():
            digest, _, path = line.strip().partition(" ")
            sums[path.strip()] = digest
    out = []
    for rec in records or record_ids():
        for kind in KINDS:
            name = csv_name(rec, kind)
            dest = cache_dir / name
            want = sums[f"bidmc_csv/{name}"]
            if not (dest.exists() and _sha256(dest) == want):
                with urllib.request.urlopen(BASE_URL + "bidmc_csv/" + name, timeout=120) as r:
                    dest.write_bytes(r.read())
                if _sha256(dest) != want:
                    dest.unlink()
                    raise IOError(f"SHA-256 mismatch for {name}")
            out.append(dest)
    return out


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _read_columns(path: Path) -> dict[str, NDArray[np.float64]]:
    """Read a BIDMC CSV into {column name: values}; blank or 'NaN' cells become nan."""
    with open(path, newline="") as f:
        rows = list(csv.reader(f))
    header = [h.strip() for h in rows[0]]
    cols = list(zip(*rows[1:]))
    return {h: np.array([float(v) if v.strip() not in ("", "NaN") else np.nan for v in c])
            for h, c in zip(header, cols)}


def detect_r_peaks(ecg: NDArray[np.float64], fs: float = FS_HZ) -> NDArray[np.float64]:
    """R-wave times (s) in one ECG lead. Plain-words steps are in the module docstring."""
    ecg = np.nan_to_num(np.asarray(ecg, dtype=float), nan=float(np.nanmedian(ecg)))
    b, a = butter(2, [5.0 / (fs / 2), 20.0 / (fs / 2)], btype="band")
    bp = filtfilt(b, a, ecg)
    energy = np.gradient(bp) ** 2
    win = max(1, int(round(0.150 * fs)))
    smooth = np.convolve(energy, np.ones(win) / win, mode="same")
    # Threshold from a robust "typical beat" height, so one huge artifact cannot hide all beats.
    peaks, _ = find_peaks(smooth, distance=int(0.3 * fs))
    if len(peaks) == 0:
        return np.array([])
    thr = 0.3 * np.median(np.sort(smooth[peaks])[-max(1, len(peaks) // 2):])
    peaks = peaks[smooth[peaks] >= thr]
    # Move each mark to the largest |band-passed ECG| in the 150 ms before to 50 ms after it.
    lo_w, hi_w = int(0.150 * fs), int(0.050 * fs)
    refined = []
    for p in peaks:
        lo, hi = max(0, p - lo_w), min(len(bp), p + hi_w + 1)
        refined.append(lo + int(np.argmax(np.abs(bp[lo:hi]))))
    refined = np.unique(refined)
    # Two marks closer than 0.3 s are one beat: keep the taller one.
    keep = [refined[0]]
    for r in refined[1:]:
        if r - keep[-1] < 0.3 * fs:
            if abs(bp[r]) > abs(bp[keep[-1]]):
                keep[-1] = r
        else:
            keep.append(r)
    return np.array(keep, dtype=float) / fs


def breaths_from_marks(marks_s: NDArray[np.float64], max_factor: float = MAX_BREATH_FACTOR):
    """(onsets, lengths) of breaths from annotator marks (s), as physiology.simulate(breaths=...) takes."""
    marks = np.sort(np.asarray(marks_s, dtype=float))
    marks = marks[~np.isnan(marks)]
    if len(marks) < 3:
        raise ValueError("need at least 3 breath marks")
    gaps = np.diff(marks)
    return marks[:-1], np.minimum(gaps, max_factor * float(np.median(gaps)))


def clipped_fraction(resp: NDArray[np.float64]) -> float:
    """Share of impedance samples stuck at the 0 or 1 rail (why depth is not taken from BIDMC)."""
    x = np.asarray(resp, dtype=float)
    x = x[~np.isnan(x)]
    return float(np.mean((x <= 0.001) | (x >= 0.999))) if len(x) else 1.0


@dataclass(frozen=True)
class BidmcDriver:
    """Real rhythm timing from one BIDMC recording (times in s from the recording start)."""

    record: str
    beats_s: NDArray[np.float64]
    breath_onsets_s: NDArray[np.float64]
    breath_lengths_s: NDArray[np.float64]
    resp_clipped_frac: float
    hr_detected_bpm: float
    hr_monitor_bpm: float
    bad_rr_frac: float
    duration_s: float

    @property
    def passes_qc(self) -> bool:
        return (abs(self.hr_detected_bpm - self.hr_monitor_bpm) <= HR_TOLERANCE_BPM
                and self.bad_rr_frac <= MAX_BAD_RR_FRAC)

    @property
    def rr_bpm(self) -> float:
        return 60.0 / float(np.median(np.diff(self.breath_onsets_s)))

    def window(self, start_s: float, duration_s: float):
        """(beats, (onsets, lengths)) inside [start, start + duration), re-zeroed at start.

        Pass them straight on: physiology.simulate(duration_s=duration_s, beats=..., breaths=...).
        """
        if start_s < 0 or start_s + duration_s > self.duration_s + 1e-9:
            raise ValueError(f"window {start_s}+{duration_s} s is outside the {self.duration_s:.0f}-s record")
        # Keep up to 2 s of beats before the start, so the first pulse is not cut off (the
        # parametric drivers also start a little before t = 0).
        b = self.beats_s[(self.beats_s >= start_s - 2.0) & (self.beats_s < start_s + duration_s)] - start_s
        m = (self.breath_onsets_s >= start_s) & (self.breath_onsets_s < start_s + duration_s)
        return b, (self.breath_onsets_s[m] - start_s, self.breath_lengths_s[m])


def load_record(rec: str, cache_dir: Path = CACHE_DIR) -> BidmcDriver:
    """Build the driver for one record from the cached CSV files (run download() first)."""
    sig = _read_columns(cache_dir / csv_name(rec, "Signals"))
    num = _read_columns(cache_dir / csv_name(rec, "Numerics"))
    marks = _read_columns(cache_dir / csv_name(rec, "Breaths"))
    ann1 = next(v for k, v in marks.items() if k.startswith("breaths ann1"))
    beats = detect_r_peaks(sig["II"])
    rr = np.diff(beats)
    bad = float(np.mean((rr < RR_RANGE_S[0]) | (rr > RR_RANGE_S[1]))) if len(rr) else 1.0
    onsets, lengths = breaths_from_marks(ann1 / FS_HZ)
    hr_mon = num["HR"]
    return BidmcDriver(
        record=rec, beats_s=beats, breath_onsets_s=onsets, breath_lengths_s=lengths,
        resp_clipped_frac=clipped_fraction(sig["RESP"]),
        hr_detected_bpm=60.0 / float(np.median(rr)) if len(rr) else float("nan"),
        hr_monitor_bpm=float(np.nanmedian(hr_mon[hr_mon > 0])) if np.any(hr_mon > 0) else float("nan"),
        bad_rr_frac=bad, duration_s=len(sig["II"]) / FS_HZ,
    )


def qc_table(cache_dir: Path = CACHE_DIR) -> list[dict]:
    rows = []
    for rec in record_ids():
        d = load_record(rec, cache_dir)
        rows.append(dict(record=rec, hr_detected=round(d.hr_detected_bpm, 1), hr_monitor=round(d.hr_monitor_bpm, 1),
                         bad_rr_pct=round(100 * d.bad_rr_frac, 1), rr_bpm=round(d.rr_bpm, 1),
                         resp_clipped_pct=round(100 * d.resp_clipped_frac, 1),
                         n_beats=len(d.beats_s), n_breaths=len(d.breath_onsets_s), passes_qc=d.passes_qc))
    return rows


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--download", action="store_true", help="fetch the 53 x 3 CSV files (about 150 MB)")
    ap.add_argument("--qc", action="store_true", help="print the per-record QC table")
    args = ap.parse_args(argv)
    if args.download:
        print(f"downloaded {len(download())} files to {CACHE_DIR}")
    if args.qc:
        rows = qc_table()
        w = csv.DictWriter(sys.stdout, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
        print(f"# {sum(r['passes_qc'] for r in rows)} of {len(rows)} records pass QC", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
