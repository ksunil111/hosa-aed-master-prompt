"""Offline tests for scripts/verify_bibliography.py (ID extraction only; no network)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import verify_bibliography as vb  # noqa: E402


def test_clean_doi_strips_sentence_punctuation():
    assert vb.clean_doi("10.1088/0031-9155/41/11/003).") == "10.1088/0031-9155/41/11/003"
    assert vb.clean_doi("10.1109/TBME.1979.326546.") == "10.1109/TBME.1979.326546"
    # a bracket that belongs to the DOI is kept
    assert vb.clean_doi("10.1016/S0140-6736(20)30183-5).") == "10.1016/S0140-6736(20)30183-5"


def test_extract_ids_finds_pmids_and_dois():
    text = ("Wells 1995 (PMID 8772213); PMID:39759425 and PMIDs 1297019. "
            "Griffiths 2001, doi:10.1088/0957-0233/12/8/319, and (Gabriel, doi:10.1088/0031-9155/41/11/002).")
    pmids, dois = vb.extract_ids(text)
    assert pmids == {"8772213", "39759425", "1297019"}
    assert dois == {"10.1088/0957-0233/12/8/319", "10.1088/0031-9155/41/11/002"}


def test_pmid_lists_with_and_or_commas_find_every_id():
    # the exact form used in LITERATURE-REVIEW.md (p1-codex review on #71)
    pmids, _ = vb.extract_ids("see PMIDs 28569924 and 30198551.")
    assert pmids == {"28569924", "30198551"}
    pmids, _ = vb.extract_ids("PMIDs 1297019, 8772213, and 39759425; unrelated year 2019.")
    assert pmids == {"1297019", "8772213", "39759425"}
    # a bare number not tied to a PMID label is not picked up
    pmids, _ = vb.extract_ids("PMID 8772213 and n = 1234567 runs")
    assert pmids == {"8772213"}


def test_rejected_ids_are_not_counted_as_citations():
    text = "Cited: doi:10.1002/mrm.1072\nRejected during verification (not cited): 10.1002/mrm.23150."
    _, dois = vb.extract_ids(text)
    assert dois == {"10.1002/mrm.1072"}


def test_dois_are_case_insensitive():
    _, dois = vb.extract_ids("doi:10.1093/EURHEARTJ/ehz405 and 10.1093/eurheartj/ehz405")
    assert dois == {"10.1093/eurheartj/ehz405"}


def _fake_get(exc):
    def get(*args, **kwargs):
        raise exc
    return get


def test_registry_404_is_not_found_but_network_error_is_not_checked(monkeypatch):
    import urllib.error
    import research
    monkeypatch.setattr(research, "get", _fake_get(urllib.error.HTTPError("u", 404, "Not Found", {}, None)))
    assert vb.lookup("DOI:10.1/does-not-exist")["status"] == "not_found"
    monkeypatch.setattr(research, "get", _fake_get(urllib.error.URLError("timed out")))
    r = vb.lookup("DOI:10.1088/0957-0233/12/8/319")
    assert r["status"] == "error" and not r["found"]
    monkeypatch.setattr(research, "get", _fake_get(urllib.error.HTTPError("u", 503, "Busy", {}, None)))
    assert vb.lookup("DOI:10.1088/0957-0233/12/8/319")["status"] == "error"


def test_render_separates_not_found_from_errors():
    cited = {"DOI:10.1/a": ["x.md"], "DOI:10.1/b": ["x.md"], "DOI:10.1/c": ["x.md"]}
    res = {"DOI:10.1/a": {"status": "found", "found": True, "title": "A", "year": "2001"},
           "DOI:10.1/b": vb._blank("not_found", "NOT FOUND (HTTP 404)"),
           "DOI:10.1/c": vb._blank("error", "LOOKUP ERROR")}
    md = vb.render(cited, res)
    assert "1 of 3 IDs found" in md and "1 not found" in md and "1 lookup errors" in md
    assert "**NOT FOUND**" in md and "**ERROR** (rerun)" in md
