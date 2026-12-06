"""research.py - one CLI for every free research source the agents can use.

No API keys needed (optional: CENSUS_API_KEY required for census, S2_API_KEY avoids
semanticscholar rate limits, DATAGOV_API_KEY). Python 3 standard library only.
Usage:  python scripts/research.py <source> "<query>" [-n 10] [--save]
        python scripts/research.py list            (show all sources)
--save writes raw results to research/sources/<source>-<time>.json so findings are traceable.

Sources
  Literature : pubmed, europepmc, openalex, semanticscholar, crossref, arxiv, preprints
  Clinical   : trials (ClinicalTrials.gov), reporter (NIH-funded projects)
  Data hubs  : datagov, socrata (all US open-data portals incl. CDC, Florida, Tampa),
               huggingface, zenodo, kaggle (search page link only), who (WHO GHO indicators)
  Geo / pop  : osm-aed (OpenStreetMap AEDs in a bbox), geocode (Nominatim), census (ACS)
  General    : wikipedia, doi (verify a DOI), pmid (verify a PubMed ID), fetch (download a URL)
"""
import argparse
import datetime as dt
import json
import os
import ssl
import sys
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "research" / "sources"
DATA = ROOT / "research" / "data"
try:
    import certifi  # fixes SSL errors on some Windows Python installs
    CTX = ssl.create_default_context(cafile=certifi.where())
except ImportError:
    CTX = ssl.create_default_context()
_keys_file = ROOT / "research" / "api_keys.json"
_keys = json.loads(_keys_file.read_text(encoding="utf-8")) if _keys_file.exists() else {}
for _k, _v in _keys.items():
    if _v and not _k.startswith("_") and not os.environ.get(_k):
        os.environ[_k] = _v
UA = "hosa-aed-research-agents/1.0 (student research; github.com/ksunil111/hosa-aed-master-prompt)"


def get(url, params=None, data=None, headers=None, raw=False):
    if params:
        url += ("&" if "?" in url else "?") + urllib.parse.urlencode(params)
    h = {"User-Agent": UA, "Accept": "application/json"}
    h.update(headers or {})
    body = json.dumps(data).encode() if data is not None else None
    if body:
        h["Content-Type"] = "application/json"
    for attempt in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, body, h), timeout=90, context=CTX) as r:
                b = r.read()
                return b if raw else json.loads(b)
        except urllib.error.HTTPError as e:
            if e.code in (429, 502, 503, 504) and attempt < 3:
                time.sleep(3 * 2 ** attempt)
                continue
            raise


# ---------- literature ----------
def pubmed(q, n):
    ids = get("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi",
              {"db": "pubmed", "term": q, "retmax": n, "retmode": "json", "tool": "hosa-aed-agents"})["esearchresult"]["idlist"]
    if not ids:
        return []
    s = get("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi",
            {"db": "pubmed", "id": ",".join(ids), "retmode": "json", "tool": "hosa-aed-agents"})["result"]
    return [{"title": s[i]["title"], "year": s[i].get("pubdate", "")[:4], "journal": s[i].get("source"),
             "authors": ", ".join(a["name"] for a in s[i].get("authors", [])[:3]),
             "id": f"PMID:{i}", "url": f"https://pubmed.ncbi.nlm.nih.gov/{i}/"} for i in ids]


def europepmc(q, n, preprints=False):
    query = f"({q}) AND SRC:PPR" if preprints else q
    r = get("https://www.ebi.ac.uk/europepmc/webservices/rest/search",
            {"query": query, "format": "json", "pageSize": n, "resultType": "lite"})
    return [{"title": x.get("title"), "year": x.get("pubYear"), "journal": x.get("journalTitle") or x.get("bookOrReportDetails", {}).get("publisher"),
             "authors": x.get("authorString", "")[:80], "open_access": x.get("isOpenAccess") == "Y",
             "id": f"PMID:{x['pmid']}" if x.get("pmid") else x.get("doi") or x.get("id"),
             "url": f"https://europepmc.org/article/{x.get('source')}/{x.get('id')}"} for x in r["resultList"]["result"]]


def preprints(q, n):
    return europepmc(q, n, preprints=True)  # covers medRxiv, bioRxiv, Research Square, SSRN


def openalex(q, n):
    r = get("https://api.openalex.org/works", {"search": q, "per-page": n})
    return [{"title": w.get("title"), "year": w.get("publication_year"), "cited_by": w.get("cited_by_count"),
             "open_access": (w.get("open_access") or {}).get("is_oa"), "id": w.get("doi") or w["id"],
             "url": (w.get("open_access") or {}).get("oa_url") or w.get("doi") or w["id"]} for w in r["results"]]


def semanticscholar(q, n):
    key = os.environ.get("S2_API_KEY")  # optional; keyless calls are often rate-limited (HTTP 429)
    r = get("https://api.semanticscholar.org/graph/v1/paper/search",
            {"query": q, "limit": n, "fields": "title,year,citationCount,externalIds,url,openAccessPdf,tldr"},
            headers={"x-api-key": key} if key else None)
    return [{"title": p.get("title"), "year": p.get("year"), "cited_by": p.get("citationCount"),
             "tldr": (p.get("tldr") or {}).get("text"), "id": (p.get("externalIds") or {}).get("DOI"),
             "pdf": (p.get("openAccessPdf") or {}).get("url"), "url": p.get("url")} for p in r.get("data", [])]


def crossref(q, n):
    r = get("https://api.crossref.org/works", {"query": q, "rows": n})
    return [{"title": (i.get("title") or [""])[0], "year": (i.get("issued", {}).get("date-parts") or [[None]])[0][0],
             "journal": (i.get("container-title") or [""])[0], "id": i.get("DOI"),
             "url": f"https://doi.org/{i.get('DOI')}"} for i in r["message"]["items"]]


def arxiv(q, n):
    x = get("http://export.arxiv.org/api/query", {"search_query": f"all:{q}", "max_results": n}, raw=True)
    ns = {"a": "http://www.w3.org/2005/Atom"}
    return [{"title": " ".join(e.findtext("a:title", "", ns).split()), "year": e.findtext("a:published", "", ns)[:4],
             "id": e.findtext("a:id", "", ns), "url": e.findtext("a:id", "", ns)} for e in ET.fromstring(x).findall("a:entry", ns)]


# ---------- clinical / funding ----------
def trials(q, n):
    r = get("https://clinicaltrials.gov/api/v2/studies", {"query.term": q, "pageSize": n})
    out = []
    for s in r.get("studies", []):
        p = s["protocolSection"]
        nct = p["identificationModule"]["nctId"]
        out.append({"title": p["identificationModule"].get("briefTitle"), "status": p.get("statusModule", {}).get("overallStatus"),
                    "id": nct, "url": f"https://clinicaltrials.gov/study/{nct}"})
    return out


def reporter(q, n):
    r = get("https://api.reporter.nih.gov/v2/projects/search",
            data={"criteria": {"advanced_text_search": {"operator": "and", "search_field": "projecttitle,abstracttext", "search_text": q}},
                  "limit": n, "include_fields": ["ProjectTitle", "FiscalYear", "Organization", "ProjectNum", "AwardAmount"]})
    return [{"title": p.get("project_title"), "year": p.get("fiscal_year"), "org": (p.get("organization") or {}).get("org_name"),
             "award": p.get("award_amount"), "id": p.get("project_num"),
             "url": f"https://reporter.nih.gov/project-details/{p.get('project_num')}"} for p in r.get("results", [])]


# ---------- data hubs ----------
def datagov(q, n):
    r = None
    for url in ("https://catalog.data.gov/api/3/action/package_search",
                "https://api.gsa.gov/technology/datagov/v3/action/package_search"):
        try:
            r = get(url, {"q": q, "rows": n, "api_key": os.environ.get("DATAGOV_API_KEY", "DEMO_KEY")})
            break
        except Exception:
            continue
    if r is None:
        return [{"title": "data.gov API unavailable right now; use socrata, or open this search in a browser",
                 "url": "https://catalog.data.gov/dataset?q=" + urllib.parse.quote(q)}]
    return [{"title": d.get("title"), "org": (d.get("organization") or {}).get("title"),
             "formats": sorted({(x.get("format") or "").upper() for x in d.get("resources", []) if x.get("format")}),
             "id": d.get("name"), "url": f"https://catalog.data.gov/dataset/{d.get('name')}"} for d in r["result"]["results"]]


def socrata(q, n):
    r = get("https://api.us.socrata.com/api/catalog/v1", {"q": q, "limit": n, "only": "dataset"})
    return [{"title": x["resource"]["name"], "portal": x["metadata"]["domain"], "updated": x["resource"].get("updatedAt", "")[:10],
             "id": x["resource"]["id"], "api": f"https://{x['metadata']['domain']}/resource/{x['resource']['id']}.json",
             "url": x.get("permalink")} for x in r["results"]]


def huggingface(q, n):
    r = get("https://huggingface.co/api/datasets", {"search": q, "limit": n, "sort": "downloads"})
    return [{"title": d["id"], "downloads": d.get("downloads"), "id": d["id"],
             "url": f"https://huggingface.co/datasets/{d['id']}"} for d in r]


def zenodo(q, n):
    r = get("https://zenodo.org/api/records", {"q": q, "size": n})
    return [{"title": h["metadata"].get("title"), "type": h["metadata"].get("resource_type", {}).get("type"),
             "year": h["metadata"].get("publication_date", "")[:4], "id": h.get("doi"),
             "url": h["links"].get("self_html") or h["links"].get("html")} for h in r["hits"]["hits"]]


def kaggle(q, n):
    return [{"title": f"Kaggle search for '{q}' (needs browser or Kaggle API key to download)",
             "url": "https://www.kaggle.com/datasets?search=" + urllib.parse.quote(q)}]


def who(q, n):
    r = get("https://ghoapi.azureedge.net/api/Indicator",
            {"$filter": f"contains(IndicatorName,'{q.replace(chr(39), '')}')"})
    return [{"title": i["IndicatorName"], "id": i["IndicatorCode"],
             "api": f"https://ghoapi.azureedge.net/api/{i['IndicatorCode']}"} for i in r.get("value", [])[:n]]


# ---------- geo / population ----------
def osm_aed(bbox, n):
    """bbox = 'south,west,north,east' e.g. '27.93,-82.47,27.97,-82.44'"""
    q = f'[out:json][timeout:60];(node["emergency"="defibrillator"]({bbox});way["emergency"="defibrillator"]({bbox}););out center;'
    r = None
    for mirror in ("https://overpass-api.de/api/interpreter", "https://overpass.kumi.systems/api/interpreter",
                   "https://maps.mail.ru/osm/tools/overpass/api/interpreter"):
        try:
            r = get(mirror, {"data": q})
            break
        except Exception as e:
            err = e
    if r is None:
        raise RuntimeError(f"all Overpass mirrors failed ({err}); try again in a few minutes")
    out = []
    for e in r["elements"][:n]:
        t = e.get("tags", {})
        out.append({"title": t.get("defibrillator:location") or t.get("name") or "AED", "lat": e.get("lat") or e.get("center", {}).get("lat"),
                    "lon": e.get("lon") or e.get("center", {}).get("lon"), "indoor": t.get("indoor"), "access": t.get("access"),
                    "opening_hours": t.get("opening_hours"), "id": f"osm:{e['type']}/{e['id']}",
                    "url": f"https://www.openstreetmap.org/{e['type']}/{e['id']}"})
    return out


def geocode(q, n):
    r = get("https://nominatim.openstreetmap.org/search", {"q": q, "format": "json", "limit": n})
    return [{"title": x["display_name"], "lat": x["lat"], "lon": x["lon"], "bbox": x.get("boundingbox"), "id": f"osm:{x['osm_type']}/{x['osm_id']}"} for x in r]


def census(q, n):
    """q = 'VARIABLES|GEO' e.g. 'B01003_001E,B19013_001E|tract:*&in=state:12+county:057' (Hillsborough tracts)."""
    vars_, geo = q.split("|")
    forc, _, inn = geo.partition("&in=")
    p = {"get": "NAME," + vars_, "for": forc}
    if inn:
        p["in"] = inn.replace("+", " ")
    if os.environ.get("CENSUS_API_KEY"):
        p["key"] = os.environ["CENSUS_API_KEY"]
    try:
        rows = get("https://api.census.gov/data/2023/acs/acs5", p)
    except ValueError:
        raise RuntimeError("Census API wants a free key: get one at https://api.census.gov/data/key_signup.html "
                           "and set env var CENSUS_API_KEY")
    head = rows[0]
    return [dict(zip(head, r)) for r in rows[1:n + 1]]


# ---------- general ----------
def wikipedia(q, n):
    r = get("https://en.wikipedia.org/w/api.php", {"action": "query", "list": "search", "srsearch": q, "srlimit": n, "format": "json"})
    return [{"title": x["title"], "url": "https://en.wikipedia.org/wiki/" + urllib.parse.quote(x["title"].replace(" ", "_"))} for x in r["query"]["search"]]


def doi(q, n):
    m = get("https://api.crossref.org/works/" + urllib.parse.quote(q))["message"]
    return [{"title": (m.get("title") or [""])[0], "journal": (m.get("container-title") or [""])[0],
             "year": (m.get("issued", {}).get("date-parts") or [[None]])[0][0],
             "authors": ", ".join(f"{a.get('family')} {a.get('given', '')[:1]}" for a in m.get("author", [])[:6]),
             "id": m.get("DOI"), "url": f"https://doi.org/{m.get('DOI')}", "verified": True}]


def pmid(q, n):
    s = get("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi", {"db": "pubmed", "id": q, "retmode": "json"})["result"]
    if q not in s or "error" in s[q]:
        return [{"title": "NOT FOUND - do not cite", "id": q, "verified": False}]
    d = s[q]
    return [{"title": d["title"], "journal": d.get("source"), "year": d.get("pubdate", "")[:4],
             "authors": ", ".join(a["name"] for a in d.get("authors", [])[:6]), "id": f"PMID:{q}",
             "url": f"https://pubmed.ncbi.nlm.nih.gov/{q}/", "verified": True}]


def fetch(url, n):
    DATA.mkdir(parents=True, exist_ok=True)
    name = urllib.parse.urlparse(url).path.rstrip("/").split("/")[-1] or "download"
    dest = DATA / name
    dest.write_bytes(get(url, raw=True))
    log = DATA / "SOURCES.md"
    if not log.exists():
        log.write_text("# Downloaded data sources\n\n| File | URL | Downloaded |\n|---|---|---|\n", encoding="utf-8")
    with log.open("a", encoding="utf-8") as f:
        f.write(f"| {name} | {url} | {dt.date.today()} |\n")
    return [{"title": f"saved {dest.relative_to(ROOT)} ({dest.stat().st_size} bytes)", "url": url}]


SOURCES = {f.__name__.replace("_", "-"): f for f in [
    pubmed, europepmc, preprints, openalex, semanticscholar, crossref, arxiv, trials, reporter,
    datagov, socrata, huggingface, zenodo, kaggle, who, osm_aed, geocode, census, wikipedia, doi, pmid, fetch]}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("source", help="source name, or 'list'")
    ap.add_argument("query", nargs="?", default="")
    ap.add_argument("-n", type=int, default=10)
    ap.add_argument("--save", action="store_true")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    if a.source == "list":
        print(__doc__)
        return
    if a.source not in SOURCES:
        sys.exit(f"unknown source '{a.source}'. Run: python scripts/research.py list")
    try:
        res = SOURCES[a.source](a.query, a.n)
    except Exception as e:
        sys.exit(f"{a.source} failed: {e}")
    if a.save:
        OUT.mkdir(parents=True, exist_ok=True)
        f = OUT / f"{a.source}-{dt.datetime.now():%Y%m%d-%H%M%S}.json"
        f.write_text(json.dumps({"source": a.source, "query": a.query, "date": str(dt.date.today()), "results": res}, indent=2), encoding="utf-8")
        print(f"saved {f.relative_to(ROOT)}", file=sys.stderr)
    if a.json:
        print(json.dumps(res, indent=2))
        return
    for i, r in enumerate(res, 1):
        main_ = r.get("title") or r.get("NAME") or ""
        extra = " | ".join(f"{k}={v}" for k, v in r.items() if k not in ("title", "NAME") and v not in (None, "", []))
        print(f"{i}. {main_}\n   {extra}")
    if not res:
        print("no results")


if __name__ == "__main__":
    main()
