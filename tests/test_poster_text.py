"""Tests for scripts/poster_text.py (HOSA poster v2 text checks, M-52)."""

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import poster_text as pt  # noqa: E402

CLAIMS = "| id | text | evidence | label | source | verifier | status |\n|---|---|---|---|---|---|---|\n" \
    + "".join(f"| C-HOSA-00{i} | x | x | CONCEPT | x |  | DRAFT |\n" for i in range(1, 4))
NUMBERS = {"numbers": [{"id": "community.us.vte_deaths_per_year", "display": "60,000–100,000"}]}


def _run(tmp_path, body: str, strict: bool = False):
    text = tmp_path / "POSTER-TEXT.md"
    text.write_text("# header lines are ignored 123\n\n" + body, encoding="utf-8")
    numbers = tmp_path / "NUMBERS.json"
    numbers.write_text(json.dumps(NUMBERS), encoding="utf-8")
    claims = tmp_path / "CLAIMS.md"
    claims.write_text(CLAIMS, encoding="utf-8")
    return pt.check(text, numbers, claims, strict=strict)


def test_the_real_poster_text_passes():
    errors, counts, lines = pt.check()
    assert errors == []
    for section, count in counts.items():
        limit = pt.TARGETS[section][2]
        assert limit is None or count <= limit
    assert all(ln.claim for ln in lines if ln.section not in pt.NO_CLAIM)


def test_numbers_are_filled_in_and_tags_stripped(tmp_path):
    errors, counts, lines = _run(tmp_path, "## sec:problem\n"
                                 "About {{community.us.vte_deaths_per_year}} die each year [1]. "
                                 "<!-- C-HOSA-001 -->\n> a note with 999 is skipped\n")
    assert errors == []
    assert lines[0].text == "About 60,000–100,000 die each year [1]."
    assert counts["sec:problem"] == 6


def test_hand_typed_numbers_fail_but_names_dates_refs_and_small_integers_pass(tmp_path):
    ok = ("## sec:methods\nA TI LDC1101 on an ESP32, tested 2026-10-24 at 2 cm [3,4]. "
          "<!-- C-HOSA-001 -->\n")
    assert _run(tmp_path, ok)[0] == []
    errors = _run(tmp_path, "## sec:methods\nThe coil is 93 mm wide. <!-- C-HOSA-001 -->\n")[0]
    assert any("hand-typed number '93'" in e for e in errors)


def test_missing_or_unknown_claims_and_numbers_fail(tmp_path):
    errors = _run(tmp_path, "## sec:question\nNo tag here.\nTagged. <!-- C-HOSA-009 -->\n"
                            "Uses {{no.such.id}}. <!-- C-HOSA-001 -->\n")[0]
    joined = " | ".join(errors)
    assert "line without a claim id" in joined
    assert "C-HOSA-009 has no row" in joined
    assert "unknown NUMBERS id no.such.id" in joined


def test_banned_phrases_fail(tmp_path):
    errors = _run(tmp_path, "## sec:conclusions\nThe pad detects pulmonary embolism. "
                            "<!-- C-HOSA-001 -->\n")[0]
    assert any("banned phrase" in e for e in errors)


def test_pending_numbers_fail_only_in_strict_mode(tmp_path):
    body = "## sec:results\nAUC was {{pending:twin.auc.primary}}. <!-- C-HOSA-002 -->\n"
    errors, _, lines = _run(tmp_path, body)
    assert errors == [] and lines[0].pending == ["twin.auc.primary"]
    assert "[PENDING twin.auc.primary]" in lines[0].text
    assert any("pending numbers" in e for e in _run(tmp_path, body, strict=True)[0])


def test_word_limit(tmp_path):
    long = " ".join(["word"] * 120)
    errors = _run(tmp_path, f"## sec:refs\n[1] {long}\n")[0]
    assert any("over the HOSA limit of 100" in e for e in errors)


def test_load_sections_gives_build_the_finished_text(tmp_path):
    text = tmp_path / "t.md"
    text.write_text("## sec:results\nAUC {{pending:x.y}}. <!-- C-HOSA-001 -->\n", encoding="utf-8")
    with pytest.raises(ValueError):
        pt.load_sections(text, strict=True)
    assert pt.load_sections(text, strict=False) == {"sec:results": ["AUC [PENDING x.y]."]}
    title = pt.load_sections(strict=False)["title"]
    assert len(title) == 1 and "<!--" not in title[0]
