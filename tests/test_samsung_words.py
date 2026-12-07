import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location("sw", Path(__file__).resolve().parent.parent / "scripts" / "samsung_words.py")
sw = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sw)


def test_count_ignores_team_confirm():
    assert sw.count_words("We built a coil. [TEAM-CONFIRM: who did we ask?] It works on saline.") == 8


def test_answers_parses_sections():
    md = "# Q1. x\n## ANSWER (3 words)\none two three\n## NOTES (not submitted)\n- a\n"
    got = sw.answers(md)
    assert list(got.values())[0] == "one two three"
