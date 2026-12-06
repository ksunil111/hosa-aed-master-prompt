"""Verify every citation (PMID or DOI) used anywhere in the MagPerf deliverables.

Run:  python scripts/verify_bibliography.py          (needs internet)
      python scripts/verify_bibliography.py --offline (re-use the saved results, no internet)

What it does, in plain language:
    1. Reads every Markdown/Python file in deliverables/, research/analysis/, research/literature/,
       competition/ and PROJECT.md, and finds every PubMed ID ("PMID 1234567") and DOI ("10.xxxx/...").
    2. Looks each one up in the official registry: PubMed (NCBI E-utilities) for PMIDs, and doi.org
       (which covers Crossref journals and DataCite/Zenodo datasets) for DOIs.
    3. Writes a table, deliverables/bibliography/CITATION-CHECK.md, that lists each ID, the title the
       registry returns, the year, whether it was found, and every file that cites it.
    4. Saves the raw registry answers to research/sources/bibliography-verification.json so a judge
       (or another agent) can re-check without trusting our summary.

An ID that is NOT FOUND must be fixed or removed before it goes on the poster.
"Found" only proves the paper exists with that title. Whether the paper supports the sentence it
is cited for is checked by a person or the reviewing agent (see the 'Supports' notes in BIBLIOGRAPHY.md).
"""
import html
import json
import re
import sys
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

SCAN_DIRS = ["deliverables", "research/analysis", "research/literature", "competition"]
SCAN_FILES = ["PROJECT.md"]
SKIP_PARTS = {"__pycache__", "archive", "sources"}
OUT_MD = ROOT / "deliverables" / "bibliography" / "CITATION-CHECK.md"
OUT_JSON = ROOT / "research" / "sources" / "bibliography-verification.json"
BIB = "deliverables/bibliography/BIBLIOGRAPHY.md"

PMID_RE = re.compile(r"PMID[s]?[:\s]*(\d{6,9})", re.I)
DOI_RE = re.compile(r"\b(10\.\d{4,9}/[^\s\"'<>|`,;]+)")
REJECT_RE = re.compile(r"\brejected\b", re.I)


def clean_doi(raw):
    """Strip trailing punctuation that is part of the sentence, not the DOI.

    A closing ')' is kept only when the DOI itself opened a '(' (some DOIs contain brackets)."""
    d = raw
    while d and d[-1] in ".:]*":
        d = d[:-1]
    while d.endswith(")") and d.count("(") < d.count(")"):
        d = d[:-1]
        while d and d[-1] in ".:]*":
            d = d[:-1]
    return d


def extract_ids(text):
    """Return (set of PMIDs, set of DOIs) cited in a block of text. DOIs are lower-cased.

    Lines that record a REJECTED ID (e.g. 'Rejected during verification ... not cited') are skipped,
    because those IDs are documented as wrong, not cited."""
    text = "\n".join(ln for ln in text.splitlines() if not REJECT_RE.search(ln))
    pmids = set(PMID_RE.findall(text))
    dois = {clean_doi(m).lower() for m in DOI_RE.findall(text)}
    return pmids, {d for d in dois if "/" in d}


def scan():
    """Map each ID ('PMID:123' or 'DOI:10.x/y') to the sorted list of files that cite it."""
    files = [ROOT / f for f in SCAN_FILES]
    for d in SCAN_DIRS:
        files += [p for p in (ROOT / d).rglob("*") if p.suffix in {".md", ".py"}]
    cited = {}
    for p in files:
        if not p.is_file() or set(p.relative_to(ROOT).parts) & SKIP_PARTS or p == OUT_MD:
            continue
        pmids, dois = extract_ids(p.read_text(encoding="utf-8", errors="ignore"))
        r = p.relative_to(ROOT).as_posix()
        for key in [f"PMID:{x}" for x in pmids] + [f"DOI:{x}" for x in dois]:
            cited.setdefault(key, set()).add(r)
    return {k: sorted(v) for k, v in sorted(cited.items())}


def lookup(key):
    """Ask the official registry about one ID. Returns a small dict; found=False if it does not exist."""
    import research  # scripts/research.py (standard library only)
    kind, val = key.split(":", 1)
    try:
        if kind == "PMID":
            r = research.pmid(val, 1)[0]
            return {"found": bool(r.get("verified")), "title": r.get("title", ""), "year": str(r.get("year") or ""),
                    "venue": r.get("journal") or "", "authors": r.get("authors", "")}
        m = research.get("https://doi.org/" + urllib.parse.quote(val, safe="/()._-;:"),
                         headers={"Accept": "application/vnd.citationstyles.csl+json"})
        year = ((m.get("issued") or {}).get("date-parts") or [[None]])[0][0]
        authors = ", ".join(f"{a.get('family', a.get('literal', ''))} {a.get('given', '')[:1]}".strip()
                            for a in (m.get("author") or [])[:6])
        venue = m.get("container-title") or m.get("publisher") or ""
        if isinstance(venue, list):
            venue = venue[0] if venue else ""
        title = m.get("title") or ""
        if isinstance(title, list):
            title = title[0] if title else ""
        return {"found": bool(title), "title": title, "year": str(year or ""), "venue": venue, "authors": authors}
    except Exception as e:  # 404 = the DOI/PMID does not exist; anything else = network problem
        return {"found": False, "title": f"LOOKUP FAILED: {type(e).__name__}: {e}"[:200], "year": "", "venue": "",
                "authors": ""}


def render(cited, results):
    found = sum(1 for k in cited if results[k]["found"])
    lines = [
        "# Citation check (every PMID/DOI in the deliverables)",
        "",
        "Generated by `python scripts/verify_bibliography.py` (do not edit by hand; rerun the script).",
        "Raw registry answers: `research/sources/bibliography-verification.json`.",
        "",
        f"**{found} of {len(cited)} IDs found in PubMed / doi.org.** Found = the paper exists with this title.",
        "Whether it supports the claim it is cited for is reviewed in `BIBLIOGRAPHY.md`.",
        "",
        "| ID | Found | Year | Title (from registry) | Cited in |",
        "|---|---|---|---|---|",
    ]
    for k, where in cited.items():
        r = results[k]
        title = " ".join(html.unescape(re.sub(r"<[^>]+>", "", r["title"])).split()).replace("|", "/")
        lines.append(f"| {k} | {'yes' if r['found'] else '**NO**'} | {r['year']} | {title} | {', '.join(where)} |")
    return "\n".join(lines) + "\n"


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # Windows consoles default to cp1252
    offline = "--offline" in sys.argv
    cited = scan()
    saved = json.loads(OUT_JSON.read_text(encoding="utf-8")) if OUT_JSON.exists() else {}
    results = {}
    for k in cited:
        if offline or (k in saved and saved[k].get("found")):
            results[k] = saved.get(k, {"found": False, "title": "NOT CHECKED (offline)", "year": "", "venue": "",
                                       "authors": ""})
        else:
            results[k] = lookup(k)
            print(("ok  " if results[k]["found"] else "FAIL") + f"  {k}  {results[k]['title'][:80]}")
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(results, indent=1, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8")
    OUT_MD.write_text(render(cited, results), encoding="utf-8")
    bad = [k for k in cited if not results[k]["found"]]
    print(f"{len(cited) - len(bad)}/{len(cited)} found. Not found: {', '.join(bad) or 'none'}")
    missing = [k for k, where in cited.items() if BIB not in where]
    if missing:
        print(f"WARNING: cited but not yet in {BIB} (add them there): {', '.join(missing)}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
