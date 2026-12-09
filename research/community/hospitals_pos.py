"""Hillsborough County acute-care hospitals and beds (PUBLIC DATA, CMS Provider of Services file).

Plain words: Vascera is meant for patients who lie in a hospital bed for days. This script counts
the general (short-term acute care) hospitals in Hillsborough County and their beds, from the
federal list of Medicare-certified providers. It gives the community panel a sourced "how many beds
could use a pad" number, and the PROJECTED impact model (M-41) its bed input.

Source: CMS "Provider of Services File - Hospital & Non-Hospital Facilities" (release 2025-04-02),
read through the data.cms.gov API. The query, the date and the fields we kept are saved in
research/sources/cms-pos-hillsborough-hospitals-20261209.json.

What counts: provider category 01 (hospital), subtype 01 (short-term acute care), termination code
00 (active), Florida county FIPS 057. Not counted: long-term acute care (subtype 02), rehabilitation
(05), psychiatric (04) and children's (06) hospitals, federal hospitals with no subtype in this file
(the VA hospital and the Air Force hospital), and closed or merged provider numbers.

Limits (say them with the number): BED_CNT is the bed count each hospital reports to CMS. It is
not the number of staffed or occupied beds, and it includes every unit inside the hospital.

Run:  python research/community/hospitals_pos.py
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
POS_FILE = ROOT / "research" / "sources" / "cms-pos-hillsborough-hospitals-20261209.json"
SHORT_TERM_ACUTE, ACTIVE = "01", "00"


def load(path: Path = POS_FILE) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    if data.get("source") != "cms-pos":
        raise ValueError(f"{path.name} is not a saved CMS Provider of Services extract")
    for row in data["results"]:
        if (row["FIPS_STATE_CD"], row["FIPS_CNTY_CD"], row["PRVDR_CTGRY_CD"]) != ("12", "057", "01"):
            raise ValueError(f"{row['FAC_NAME']} is not a Hillsborough County hospital record")
    return data


def acute_hospitals(data: dict | None = None) -> list[dict]:
    """Active short-term acute care hospitals, largest first."""
    data = data or load()
    rows = [r for r in data["results"]
            if r["PRVDR_CTGRY_SBTYP_CD"] == SHORT_TERM_ACUTE and r["PGM_TRMNTN_CD"] == ACTIVE]
    if len({r["PRVDR_NUM"] for r in rows}) != len(rows):
        raise ValueError("a provider number appears twice")
    return sorted(rows, key=lambda r: -int(r["BED_CNT"]))


def summary(data: dict | None = None) -> dict:
    data = data or load()
    rows = acute_hospitals(data)
    return {"hospitals": len(rows), "beds": sum(int(r["BED_CNT"]) for r in rows),
            "release": data["dataset"], "date": data["date"], "url": data["url"]}


def main() -> None:
    s = summary()
    for r in acute_hospitals():
        print(f"  {int(r['BED_CNT']):>5}  {r['FAC_NAME']} ({r['CITY_NAME']})")
    print(f"{s['hospitals']} active short-term acute care hospitals, {s['beds']:,} beds reported to CMS "
          f"({s['release']}; retrieved {s['date']})")


if __name__ == "__main__":
    main()
