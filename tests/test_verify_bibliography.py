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


def test_rejected_ids_are_not_counted_as_citations():
    text = "Cited: doi:10.1002/mrm.1072\nRejected during verification (not cited): 10.1002/mrm.23150."
    _, dois = vb.extract_ids(text)
    assert dois == {"10.1002/mrm.1072"}


def test_dois_are_case_insensitive():
    _, dois = vb.extract_ids("doi:10.1093/EURHEARTJ/ehz405 and 10.1093/eurheartj/ehz405")
    assert dois == {"10.1093/eurheartj/ehz405"}
