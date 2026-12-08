"""Read-only descriptive loader for the prepared Zenodo bioimpedance archive.

The loader opens ZIP members directly; it never extracts or executes archive code.
It is context tooling only: electrode-based measurements are not used to claim
anything about MagPerf, clot detection, or pulmonary embolism.
"""
from __future__ import annotations

import zipfile
from collections import Counter
from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt


DEFAULT_ARCHIVE = Path("data/external/PreparedData.zip")


def text_members(archive: Path) -> list[str]:
    """List prepared semicolon text members without reading or executing code."""
    with zipfile.ZipFile(archive) as zf:
        bad = [n for n in zf.namelist() if n.startswith("/") or ".." in Path(n).parts]
        if bad:
            raise ValueError("unsafe archive member path")
        return sorted(n for n in zf.namelist() if n.lower().endswith(".txt"))


def summarize(archive: Path) -> dict:
    """Return row/file counts and categorical tissue/frequency values from the archive."""
    members = text_members(archive)
    row_count = 0
    tissues: Counter[str] = Counter()
    frequencies: Counter[float] = Counter()
    for member in members:
        with zipfile.ZipFile(archive) as zf:
            text = zf.read(member).decode("utf-8")
        for line in text.splitlines():
            if not line or line.startswith("%"):
                continue
            if ";" in line:
                parts = line.split(";")
            elif "\t" in line:
                parts = line.split("\t")
            elif "," in line:
                parts = line.split(",")
            else:
                parts = [line]
            fields = [field.strip() for field in parts]
            if len(fields) != 8:
                raise ValueError(f"{member}: expected 8 columns, found {len(fields)}")
            try:
                frequency = float(fields[1])
            except ValueError:
                if fields[0].lower().startswith("mat_") or fields[1].lower().startswith("mat_"):
                    continue
                raise ValueError(f"{member}: non-numeric frequency")
            frequencies[frequency] += 1
            tissues[str(fields[7]).strip()] += 1
            row_count += 1
    return {
        "files": len(members),
        "rows": row_count,
        "frequencies_kHz": sorted(frequencies),
        "tissues": sorted(tissues),
    }


def summarize_resistance_by_frequency(
    archive: Path,
) -> tuple[list[float], list[float], list[float], list[float], list[int]]:
    """Summarize median tissue resistance at each 10-100 kHz frequency."""
    resistance_by_frequency: dict[float, list[float]] = {}
    with zipfile.ZipFile(archive) as zf:
        for member in text_members(archive):
            text = zf.read(member).decode("utf-8")
            for line in text.splitlines():
                if not line or line.startswith("%"):
                    continue
                parts = [field.strip() for field in (line.split(";") if ";" in line else line.split("\t"))]
                if len(parts) != 8:
                    continue
                try:
                    frequency = float(parts[1])
                    resistance = float(parts[4])
                except ValueError:
                    continue
                resistance_by_frequency.setdefault(frequency, []).append(resistance)

    frequencies = sorted(resistance_by_frequency)
    medians = [float(np.median(resistance_by_frequency[f])) for f in frequencies]
    p25 = [float(np.quantile(resistance_by_frequency[f], 0.25)) for f in frequencies]
    p75 = [float(np.quantile(resistance_by_frequency[f], 0.75)) for f in frequencies]
    counts = [len(resistance_by_frequency[f]) for f in frequencies]
    return frequencies, medians, p25, p75, counts


def write_figure(archive: Path, output: Path) -> None:
    frequencies, medians, p25, p75, counts = summarize_resistance_by_frequency(archive)
    fig, ax = plt.subplots(figsize=(8, 5), dpi=100)
    ax.plot(frequencies, medians, marker="o", color="#1f77b4", label="Median resistance")
    ax.fill_between(frequencies, p25, p75, alpha=0.25, color="#1f77b4", label="25th-75th percentile")
    ax.set_xlabel("Frequency (kHz)")
    ax.set_ylabel("Resistance (ohm)")
    ax.set_title("REAL-DATA Zenodo bioimpedance: prepared tissue measurements")
    ax.text(
        0.01,
        -0.16,
        f"106,967 rows; contact bioimpedance context only; not MagPerf coil sensing",
        transform=ax.transAxes,
        fontsize=9,
    )
    ax.legend(loc="best")
    fig.tight_layout()
    output.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output, dpi=300)
    plt.close(fig)


def main() -> None:
    summary = summarize(DEFAULT_ARCHIVE)
    print(summary)
    write_figure(DEFAULT_ARCHIVE, Path("research/figures/REAL-zenodo-bioimpedance-summary.png"))


if __name__ == "__main__":
    main()
