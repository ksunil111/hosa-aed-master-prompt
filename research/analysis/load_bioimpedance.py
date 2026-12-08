"""Read-only descriptive loader and plotter for Zenodo 20408128.

The archive contains in-vivo contact-electrode bioimpedance scans. These plots
provide measurement context only; they do not validate Vascera coil sensing.
"""
from __future__ import annotations

import zipfile
from collections import Counter, defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

DEFAULT_ARCHIVE = Path("data/external/PreparedData.zip")
DEFAULT_OUTPUT = Path("research/figures/REAL-zenodo-bioimpedance-summary.png")


def text_members(archive: Path) -> list[str]:
    """List prepared text members without extracting or executing archive code."""
    with zipfile.ZipFile(archive) as zf:
        bad = [name for name in zf.namelist() if name.startswith("/") or ".." in Path(name).parts]
        if bad:
            raise ValueError("unsafe archive member path")
        return sorted(name for name in zf.namelist() if name.lower().endswith(".txt"))


def read_measurements(archive: Path) -> list[tuple[float, float, str]]:
    """Read (frequency kHz, impedance magnitude ohms, tissue) rows from the ZIP."""
    measurements: list[tuple[float, float, str]] = []
    with zipfile.ZipFile(archive) as zf:
        for member in text_members(archive):
            for line in zf.read(member).decode("utf-8").splitlines():
                if not line or line.startswith("%"):
                    continue
                if ";" in line:
                    fields = [part.strip() for part in line.split(";")]
                elif "\t" in line:
                    fields = [part.strip() for part in line.split("\t")]
                elif "," in line:
                    fields = [part.strip() for part in line.split(",")]
                else:
                    continue
                if len(fields) != 8:
                    raise ValueError(f"{member}: expected 8 columns, found {len(fields)}")
                try:
                    frequency, magnitude = float(fields[1]), float(fields[2])
                except ValueError:
                    if fields[0].lower().startswith("mat_") or fields[1].lower().startswith("mat_"):
                        continue
                    raise ValueError(f"{member}: non-numeric measurement")
                if 10 <= frequency <= 100:
                    measurements.append((frequency, magnitude, fields[7].strip()))
    if not measurements:
        raise ValueError("archive contains no measurements between 10 and 100 kHz")
    return measurements


def summarize(archive: Path) -> dict:
    """Return scan counts and observed tissue/frequency categories (10–100 kHz)."""
    measurements = read_measurements(archive)
    frequencies = Counter(row[0] for row in measurements)
    tissues = Counter(row[2] for row in measurements)
    return {
        "files": len(text_members(archive)),
        "rows": len(measurements),
        "frequencies_kHz": sorted(frequencies),
        "tissues": sorted(tissues),
    }


def plot_summary(archive: Path = DEFAULT_ARCHIVE, output_path: Path = DEFAULT_OUTPUT) -> dict:
    """Plot median impedance magnitude by tissue and frequency; rows are repeated scans."""
    measurements = read_measurements(archive)
    grouped: dict[tuple[str, float], list[float]] = defaultdict(list)
    for frequency, magnitude, tissue in measurements:
        grouped[(tissue, frequency)].append(magnitude)
    tissues = sorted({tissue for tissue, _frequency in grouped})
    frequencies = sorted({frequency for _tissue, frequency in grouped})
    matrix = np.array([
        [float(np.median(grouped[(tissue, frequency)])) if (tissue, frequency) in grouped else np.nan
         for frequency in frequencies]
        for tissue in tissues
    ])
    fig, ax = plt.subplots(figsize=(10, 6.4))
    image = ax.imshow(matrix, aspect="auto", interpolation="nearest", cmap="viridis")
    ax.set_xticks(range(len(frequencies)), labels=[f"{frequency:g}" for frequency in frequencies])
    ax.set_yticks(range(len(tissues)), labels=tissues)
    ax.set_xlabel("Scan frequency (kHz)")
    ax.set_ylabel("Recorded tissue")
    ax.set_title("REAL DATA — Contact bioimpedance by tissue (Zenodo 20408128)")
    fig.colorbar(image, ax=ax, label="Median impedance magnitude (Ω)")
    ax.text(
        0.01, -0.22,
        f"In-vivo contact-electrode dataset; {len(measurements):,} scan rows, {len(tissues)} tissue labels. "
        "Cells show within-dataset median magnitudes across repeated scans, not independent participants.\n"
        "Zenodo 20408128 (retrieved 2026-12-07). Context only: 10–100 kHz electrode bioimpedance is not Vascera coil sensing or device validation.",
        transform=ax.transAxes, fontsize=8.5, va="top",
    )
    fig.tight_layout()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return {"scan_rows": len(measurements), "tissues": tissues, "frequencies_kHz": sorted({row[0] for row in measurements})}


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(description="Summarize REAL contact bioimpedance data.")
    parser.add_argument("--input", type=Path, default=DEFAULT_ARCHIVE)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    print(plot_summary(args.input, args.output))


if __name__ == "__main__":
    main()
