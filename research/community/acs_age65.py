"""Hillsborough County residents aged 65 and over (PUBLIC DATA, U.S. Census Bureau ACS 2023 5-year).

Plain words: older adults are the people most often in hospital beds for days at a time, and that is
when a silent clot in the lung is most dangerous. This script counts how many Hillsborough County
residents are 65 or older, for the whole county and for each census tract (a neighborhood of about
4,000 people), so the poster's community panel and map (F13) can show where they live.

Where the numbers come from: ACS table B01001 ("Sex by Age") splits every age group by sex. "65 and
over" is the sum of 6 male cells (B01001_020-025: 65-66, 67-69, 70-74, 75-79, 80-84, 85+) and 6
female cells (B01001_044-049, same ages). The API answers were saved by
`python scripts/research.py census "<variables>|<geography>" --save`, so every number traces back
to a raw file in research/sources/.

Cross-check and uncertainty: ACS numbers are survey estimates with a published 90% margin of error
(MOE). The Census Bureau's own Data Profile (table DP05, "65 years and over") publishes the same
county count and percent with their exact MOEs, so the county result is checked against DP05 (the
build stops if our 12-cell sum or our percent disagrees with it), and the interval uses DP05's MOEs
instead of an approximation. We convert 90% to 95% by multiplying by 1.960 / 1.645. Tract numbers
are much less precise than the county number; the map shows them as shading only, never as quoted
values.

Run:  python research/community/acs_age65.py      (writes the tract CSV and prints the county result)
"""

from __future__ import annotations

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCES = ROOT / "research" / "sources"
COUNTY_EST = SOURCES / "census-20261208-231248.json"   # B01001_001E + the 12 age-65+ cells, county
COUNTY_DP05 = SOURCES / "census-profile-20261208-232500.json"  # DP05 65+ count, %, and their MOEs
TRACT_EST = SOURCES / "census-20261208-231310.json"    # B01001_001E + the 12 cells, every tract
TRACT_CSV = ROOT / "research" / "community" / "data" / "hillsborough-tracts-age65-PUBLIC-DATA.csv"

MALE_65 = [f"B01001_{i:03d}" for i in range(20, 26)]
FEMALE_65 = [f"B01001_{i:03d}" for i in range(44, 50)]
CELLS_65 = MALE_65 + FEMALE_65
TOTAL = "B01001_001E"
Z90, Z95 = 1.6448536269514722, 1.959963984540054
STATE, COUNTY = "12", "057"   # Florida, Hillsborough County


def load(path: Path) -> dict:
    """A saved research.py census response: {"source", "query", "date", "results": [...]}."""
    data = json.loads(path.read_text(encoding="utf-8"))
    if data.get("source") != "census":
        raise ValueError(f"{path.name} is not a saved census response")
    return data


def _int(row: dict, key: str) -> int:
    value = int(row[key])
    if value < 0:   # the API marks missing or suppressed values with large negative codes
        raise ValueError(f"{row.get('NAME')}: {key} = {value} is a Census annotation code, not a count")
    return value


def age65_count(row: dict) -> int:
    """Residents aged 65+ in one API row: the 12 B01001 age cells added up."""
    return sum(_int(row, f"{cell}E") for cell in CELLS_65)


def _county_row(data: dict) -> dict:
    (row,) = [r for r in data["results"] if r.get("state") == STATE and r.get("county") == COUNTY]
    return row


def county_age65(est_path: Path = COUNTY_EST, dp05_path: Path = COUNTY_DP05) -> dict:
    """County 65+ count and share (from B01001), checked against DP05, with DP05's 95% intervals."""
    est, dp05 = load(est_path), load(dp05_path)
    row, prof = _county_row(est), _county_row(dp05)
    count, pop = age65_count(row), _int(row, TOTAL)
    share = 100.0 * count / pop
    if count != _int(prof, "DP05_0024E"):
        raise ValueError(f"B01001 65+ sum {count} != DP05_0024E {prof['DP05_0024E']}")
    if f"{share:.1f}" != prof["DP05_0024PE"]:
        raise ValueError(f"B01001 65+ share {share:.2f}% does not round to DP05_0024PE {prof['DP05_0024PE']}")
    moe95 = float(prof["DP05_0024M"]) * Z95 / Z90
    share_moe95 = float(prof["DP05_0024PM"]) * Z95 / Z90
    return {
        "count": count, "pop": pop, "share_pct": share,
        "count_ci95": [count - moe95, count + moe95],
        "share_ci95": [share - share_moe95, share + share_moe95],
        "query_est": est["query"], "query_dp05": dp05["query"], "date": est["date"],
    }


def tract_rows(path: Path = TRACT_EST) -> list[dict]:
    """One row per tract: GEOID, population, 65+ count and share (blank share for zero-population tracts)."""
    out = []
    for r in load(path)["results"]:
        if r.get("state") != STATE or r.get("county") != COUNTY:
            raise ValueError(f"{r.get('NAME')} is not in Hillsborough County")
        pop, n65 = _int(r, TOTAL), age65_count(r)
        out.append({
            "geoid": f"{r['state']}{r['county']}{r['tract']}",
            "tract_name": r["NAME"].split(";")[0].strip(),
            "population": pop,
            "age65_plus": n65,
            "age65_share_pct": f"{100.0 * n65 / pop:.1f}" if pop else "",
        })
    return sorted(out, key=lambda x: x["geoid"])


def write_tract_csv(rows: list[dict], path: Path = TRACT_CSV) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    rows = tract_rows()
    write_tract_csv(rows)
    c = county_age65()
    print(f"Hillsborough County, ACS 2023 5-year: {c['count']:,} of {c['pop']:,} residents are 65+ "
          f"({c['share_pct']:.1f}%, 95% CI {c['share_ci95'][0]:.1f}-{c['share_ci95'][1]:.1f}%)")
    print(f"{len(rows)} tracts -> {TRACT_CSV.relative_to(ROOT).as_posix()} "
          f"(tract sum {sum(r['age65_plus'] for r in rows):,})")


if __name__ == "__main__":
    main()
