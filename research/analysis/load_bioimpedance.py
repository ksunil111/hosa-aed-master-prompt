"""Read-only descriptive loader for the prepared Zenodo bioimpedance archive.

The loader opens ZIP members directly; it never extracts or executes archive code.
It is context tooling only: electrode-based measurements are not used to claim
anything about Vascera, clot detection, or pulmonary embolism.
"""
from __future__ import annotations

import zipfile
from collections import Counter
from pathlib import Path


DEFAULT_ARCHIVE = Path("data/external/PreparedData.zip")
DEFAULT_FIGURE = Path("research/figures/REAL-zenodo-bioimpedance-summary.png")


def text_members(archive: Path) -> list[str]:
    """List prepared semicolon text members without reading or executing code."""
    with zipfile.ZipFile(archive) as zf:
        bad = [n for n in zf.namelist() if n.startswith("/") or ".." in Path(n).parts]
        if bad:
            raise ValueError("unsafe archive member path")
        return sorted(n for n in zf.namelist() if n.lower().endswith(".txt"))


def records(archive: Path):
    """Yield frequency (kHz) and tissue for each numeric observation row."""
    with zipfile.ZipFile(archive) as zf:
        bad = [n for n in zf.namelist() if n.startswith("/") or ".." in Path(n).parts]
        if bad:
            raise ValueError("unsafe archive member path")
        members = sorted(n for n in zf.namelist() if n.lower().endswith(".txt"))
        for member in members:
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
                yield frequency, fields[7]


def summarize(archive: Path) -> dict:
    """Return row/file counts and categorical tissue/frequency values from the archive."""
    members = text_members(archive)
    row_count = 0
    tissues: Counter[str] = Counter()
    frequencies: Counter[float] = Counter()
    for frequency, tissue in records(archive):
        frequencies[frequency] += 1
        tissues[tissue] += 1
        row_count += 1
    return {
        "files": len(members),
        "rows": row_count,
        "frequencies_kHz": sorted(frequencies),
        "tissues": sorted(tissues),
    }


def write_figure(archive: Path, output_path: Path = DEFAULT_FIGURE) -> None:
    """Write a frequency-by-tissue observation-count heatmap at 300 dpi.

    Counts describe archive rows, not independent people or biological sample
    sizes. This contact-electrode dataset is context only and does not measure
    Vascera's inductive coil response.
    """
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np

    count = Counter(
        (tissue, frequency)
        for frequency, tissue in records(archive)
        if 10 <= frequency <= 100
    )
    tissues = sorted({tissue for tissue, _frequency in count})
    frequencies = sorted({frequency for _tissue, frequency in count})
    matrix = np.array(
        [[count[(tissue, frequency)] for frequency in frequencies] for tissue in tissues],
        dtype=int,
    )
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig_height = max(5.0, 0.36 * len(tissues) + 1.7)
    fig, ax = plt.subplots(figsize=(9, fig_height), constrained_layout=True)
    image = ax.imshow(matrix, aspect="auto", cmap="Blues", interpolation="nearest")
    ax.set_xticks(range(len(frequencies)), [f"{f:g}" for f in frequencies])
    ax.set_yticks(range(len(tissues)), tissues)
    ax.set_xlabel("Measurement frequency (kHz)")
    ax.set_ylabel("Tissue label in dataset")
    ax.set_title("REAL-WORLD BASELINE | Contact bioimpedance dataset coverage", loc="left", weight="bold")
    cbar = fig.colorbar(image, ax=ax, shrink=0.82)
    cbar.set_label("Numeric archive rows")
    for row in range(matrix.shape[0]):
        for col in range(matrix.shape[1]):
            if matrix[row, col]:
                ax.text(col, row, str(matrix[row, col]), ha="center", va="center", fontsize=6,
                        color="white" if matrix[row, col] > matrix.max() * 0.55 else "#17324d")
    fig.text(
        0.01, -0.025,
        "10–100 kHz in-vivo tissue bioimpedance archive (Zenodo record 20408128; CC BY 4.0). "
        "Cell values count numeric archive rows, not participants or independent samples. "
        "Contact-electrode measurements provide context only; they are not Vascera coil sensing, "
        "PE evidence, or device-performance data.",
        ha="left", va="top", fontsize=7, wrap=True,
    )
    fig.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(description="Summarize and plot the prepared contact bioimpedance archive.")
    parser.add_argument("--archive", type=Path, default=DEFAULT_ARCHIVE)
    parser.add_argument("--figure", type=Path, default=DEFAULT_FIGURE)
    args = parser.parse_args()
    print(summarize(args.archive))
    write_figure(args.archive, args.figure)


if __name__ == "__main__":
    main()
