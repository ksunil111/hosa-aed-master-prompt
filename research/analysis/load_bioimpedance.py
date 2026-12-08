"""Read-only descriptive loader for the prepared Zenodo bioimpedance archive.

The loader opens ZIP members directly; it never extracts or executes archive code.
It is context tooling only: electrode-based measurements are not used to claim
anything about MagPerf, clot detection, or pulmonary embolism.
"""
from __future__ import annotations

import zipfile
from collections import Counter
from pathlib import Path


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


def main() -> None:
    print(summarize(DEFAULT_ARCHIVE))


if __name__ == "__main__":
    main()
