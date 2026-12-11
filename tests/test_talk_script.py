"""Tests for scripts/talk_script.py (M-55): timing, four members, provenance gates, language rules."""
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import talk_script as ts  # noqa: E402

QA = ROOT / "deliverables" / "poster" / "JUDGE-QA.md"


def part(n, member, start, end, body=None, words=60):
    """One `## Part n` block whose single quoted paragraph has `words` words."""
    return (
        f"## Part {n} - Topic {n} ({start}:00 - {end}:00, Member {member})\n"
        f"\n> **[{start}:00 | cue]**\n"
        f"> \"{body if body is not None else ' '.join(['word'] * words)}\"\n\n"
    )


def write(tmp_path, text, numbers=None, figures=None, claims=None):
    tmp_path.mkdir(parents=True, exist_ok=True)
    script = tmp_path / "talk.md"
    script.write_text(text, encoding="utf-8")
    num = tmp_path / "numbers.json"
    num.write_text(
        '{"numbers": ['
        + ", ".join('{"id": "%s"}' % i for i in (numbers or ["model.signal.rp_ppm_per_beat.5cm"]))
        + "]}",
        encoding="utf-8",
    )
    fig = tmp_path / "figures.md"
    fig.write_text(
        "| F-id | t |\n|---|---|\n" + "".join(f"| {i} | t |\n" for i in (figures or ["F04"])),
        encoding="utf-8",
    )
    claim = tmp_path / "claims.md"
    claim.write_text(
        "| id | text |\n|---|---|\n" + "".join(f"| {i} | t |\n" for i in (claims or [])),
        encoding="utf-8",
    )
    return script, num, fig, claim


def run(tmp_path, text, freeze=False, **kw):
    script, num, fig, claim = write(tmp_path, text, **kw)
    return ts.check(script, freeze=freeze, numbers_path=num, figures_path=fig, claims_path=claim)


def good_text(extra=""):
    """4 parts, 0:00 -> 5:00, 80 words each (34 s of a 60 s slot: above the 50% active-role floor)."""
    return (
        "A five-minute talk.\n\n"
        + part(1, "A", 0, 1, words=80)
        + part(2, "B", 1, 3, words=180)
        + part(3, "C", 3, 4, words=80)
        + part(4, "D", 4, 5, words=80)
        + extra
    )


def test_good_script_passes(tmp_path):
    fails, _, parts = run(tmp_path, good_text())
    assert fails == [], fails
    assert [p.member for p in parts] == ["A", "B", "C", "D"]


def test_real_repository_script_passes():
    fails, warns, parts = ts.check(ts.DEFAULT_SCRIPT)
    assert fails == [], fails
    assert len(parts) == 4
    assert [p.member for p in parts] == ["A", "B", "C", "D"]
    # 300 s at 140 wpm means the talk must leave room to breathe
    assert sum(p.spoken_s for p in parts) <= ts.TOTAL_S
    assert any("pending result slot" in w for w in warns), "the repo script still has open result slots"


def test_real_script_holds_the_frozen_gate_until_results_land():
    fails, _, _ = ts.check(ts.DEFAULT_SCRIPT, freeze=True)
    assert any("PENDING" in f for f in fails), "freeze must refuse the script while result slots are open"


def test_gap_in_timing_fails(tmp_path):
    text = good_text().replace("(1:00 - 3:00, Member B)", "(1:10 - 3:00, Member B)")
    fails, _, _ = run(tmp_path, text)
    assert any("gap or overlap" in f for f in fails), fails


def test_wrong_total_end_fails(tmp_path):
    text = good_text().replace("(4:00 - 5:00, Member D)", "(4:00 - 4:40, Member D)")
    fails, _, _ = run(tmp_path, text)
    assert any("300 s limit" in f for f in fails), fails


def test_missing_member_fails(tmp_path):
    text = good_text().replace("Member D", "Member C")
    fails, _, _ = run(tmp_path, text)
    assert any("Member D has 0" in f for f in fails), fails
    assert any("Member C has 2" in f for f in fails), fails


def test_overrun_part_fails(tmp_path):
    text = good_text().replace(part(3, "C", 3, 4, words=80), part(3, "C", 3, 4, words=150))
    fails, _, _ = run(tmp_path, text)
    assert any("Part 3" in f and "over its" in f for f in fails), fails


def test_token_part_fails_as_not_active(tmp_path):
    text = good_text().replace(part(4, "D", 4, 5, words=80), part(4, "D", 4, 5, body="Thanks."))
    fails, _, _ = run(tmp_path, text)
    assert any("not an active role" in f for f in fails), fails


def test_unknown_number_id_fails(tmp_path):
    fails, _, _ = run(tmp_path, good_text('> "We heard {{twin.auc.nope}} today."\n'))
    assert any("unknown NUMBERS.json id" in f for f in fails), fails


def test_known_number_id_passes(tmp_path):
    fails, _, _ = run(
        tmp_path, good_text('> "We heard {{model.signal.rp_ppm_per_beat.5cm}} today."\n')
    )
    assert fails == [], fails


def test_unknown_figure_fails(tmp_path):
    fails, _, _ = run(tmp_path, good_text('> "Look at [FIG F99]."\n'))
    assert any("F99" in f and "not registered" in f for f in fails), fails


def test_banned_phrase_fails(tmp_path):
    fails, _, _ = run(tmp_path, good_text('> "Our pad detects pulmonary embolism."\n'))
    assert any("banned phrase" in f for f in fails), fails


def test_member_number_labels_fail(tmp_path):
    fails, _, _ = run(tmp_path, good_text("Member 1 speaks last.\n"))
    assert any("Member A-D" in f for f in fails), fails


def test_stage_directions_are_not_spoken_or_counted(tmp_path):
    """A cue line is a direction, not words: it must not inflate the 140 wpm estimate."""
    plain = good_text()
    noisy = plain.replace(
        "> **[0:00 | cue]**",
        "> **[0:00 | walk, point, pause, breathe, smile, hand off, wait, look, nod]**",
    )
    fails_a, _, parts_a = run(tmp_path / "a", plain)
    fails_b, _, parts_b = run(tmp_path / "b", noisy)
    assert fails_a == fails_b == []
    assert [p.words for p in parts_a] == [p.words for p in parts_b]


def test_pending_blocks_freeze_and_passes_otherwise(tmp_path):
    text = good_text('> "The AUC is [PENDING: stress-cohort AUC]."\n')
    fails, warns, _ = run(tmp_path, text)
    assert fails == [], fails
    assert any("pending result slot" in w for w in warns)
    fails_frozen, _, _ = run(tmp_path, text, freeze=True)
    assert any("PENDING" in f for f in fails_frozen), fails_frozen


def test_freeze_requires_claims_in_claims_md(tmp_path):
    text = good_text('> "See [claim:C-HOSA-004] and [claim:C-HOSA-005]."\n')
    fails, _, _ = run(tmp_path, text, freeze=True, claims=["C-HOSA-004"])
    assert any("C-HOSA-005" in f for f in fails), fails
    assert not any("C-HOSA-004" in f for f in fails), fails


def test_missing_script_file_is_reported(tmp_path):
    assert ts.main(["--file", str(tmp_path / "nope.md")]) == 1


def test_report_counts_words_and_seconds(tmp_path):
    _, _, parts = run(tmp_path, good_text())
    text = ts.report(parts)
    assert "TOTAL" in text
    assert f"{ts.TOTAL_S:.0f}" in text


def test_main_returns_zero_on_the_real_script():
    assert ts.main(["--file", str(ts.DEFAULT_SCRIPT)]) == 0


def qa_blocks():
    text = QA.read_text(encoding="utf-8")
    return [b for b in re.split(r"^### Q", text, flags=re.M)[1:]]


def test_judge_qa_has_30_questions_numbered_in_order():
    blocks = qa_blocks()
    assert len(blocks) == 30, f"JUDGE-QA.md has {len(blocks)} questions, not 30"
    numbers = [int(b.split(".", 1)[0]) for b in blocks]
    assert numbers == list(range(1, 31))


def test_every_judge_answer_has_a_spoken_answer_and_an_evidence_pointer():
    for block in qa_blocks():
        head = block.splitlines()[0][:60]
        assert "**Answer" in block, f"no spoken answer in question {head}"
        assert "**Evidence:**" in block, f"no evidence pointer in question {head}"


def test_judge_qa_uses_no_banned_phrasing():
    lower = QA.read_text(encoding="utf-8").lower()
    for phrase in ts.BANNED:
        assert phrase not in lower, f"banned phrase in JUDGE-QA.md: {phrase}"


def test_every_judge_qa_number_token_is_a_real_numbers_json_id():
    ids = ts.load_number_ids(ts.NUMBERS)
    tokens = set(ts.NUMBER_RE.findall(QA.read_text(encoding="utf-8")))
    assert tokens, "JUDGE-QA.md quotes numbers but has no {{numbers.id}} tokens"
    assert tokens <= ids, f"unknown NUMBERS.json ids in JUDGE-QA.md: {sorted(tokens - ids)}"

