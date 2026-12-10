"""Tests for scripts/check_rule_quotes.py (the HOSA quote verifier).

Plain language: this locks in the two behaviours that make the quote checker
trustworthy. It must (1) recognize text even when pypdf and our markdown spell
quotes/ligatures differently, and (2) only check fragments long enough to be real
evidence, so short generic phrases cannot create false confidence.
"""

from __future__ import annotations

import importlib.util
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "check_rule_quotes.py"
spec = importlib.util.spec_from_file_location("check_rule_quotes", SCRIPT)
mod = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(mod)


def test_normalize_folds_ligatures_and_curly_quotes():
    raw = "the \ufb01rst \u201cquoted\u201d  line\n\nwith   spaces"
    assert mod.normalize(raw) == 'the first "quoted" line with spaces'


def test_normalize_folds_dashes_and_nbsp():
    assert mod.normalize("48\u201d x 36\u201d\u00a0landscape") == '48" x 36" landscape'


def test_quoted_fragments_keeps_only_long_evidence():
    md = '> "Poster is 48” x 36” landscape orientation." (p.10)\n> "2-5 images"\n'
    frags = mod.quoted_fragments(md)
    assert frags == ['Poster is 48" x 36" landscape orientation.']


def test_quoted_fragments_finds_multiple_quotes_on_one_line():
    md = '> "The title should highlight the research to be conducted by the team." / "100 words maximum"\n'
    frags = mod.quoted_fragments(md)
    assert len(frags) == 1  # the short "100 words maximum" is intentionally skipped
    assert frags[0].startswith("The title should highlight")


def test_missing_quote_fails(tmp_path, monkeypatch):
    """A quote that is not in the source must make the checker exit non-zero."""
    md = tmp_path / "rules.md"
    md.write_text('> "This sentence was invented and is not in any HOSA guideline at all."\n', encoding="utf-8")

    class FakePage:
        def extract_text(self):
            return "Some unrelated guideline text that is long enough to be a corpus."

    class FakeReader:
        def __init__(self, _path):
            self.pages = [FakePage()]

    monkeypatch.setattr(mod, "pdf_text", lambda _p: mod.normalize(FakePage().extract_text()))
    assert mod.main(["--md", str(md), "fake.pdf"]) == 1


def test_present_quote_passes(tmp_path, monkeypatch):
    md = tmp_path / "rules.md"
    md.write_text('> "Poster must be readable 3 feet away"\n', encoding="utf-8")
    monkeypatch.setattr(
        mod,
        "pdf_text",
        lambda _p: mod.normalize("Unrelated words. Poster must be readable 3 feet away. More words."),
    )
    assert mod.main(["--md", str(md), "fake.pdf"]) == 0
