"""QA-1: the repo gate must accept every evidence class in MISSION.md 5.1, including CONCEPT.

Plain-language guide: MISSION.md 5.1 says every figure carries one evidence label in its file name
(MEASURED, SIMULATED, MODELED, PUBLIC DATA, PROJECTED, CONCEPT). scripts/check.py enforces the
name rule for anything under a figures/ folder, so the first hero figure
(`F01-invisible-pulse-CONCEPT.png`) must not turn CI red. These tests run the real check.py in a
throwaway folder: one case with a correctly labelled CONCEPT figure (must pass) and one with an
unlabelled figure (must still fail, so the gate keeps its teeth).
"""
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent


def run_check_in(tmp_path: Path, figure_name: str) -> subprocess.CompletedProcess:
    """Copy scripts/check.py into tmp_path, add one figure, run the gate there."""
    scripts = tmp_path / "scripts"
    scripts.mkdir()
    shutil.copy(ROOT / "scripts" / "check.py", scripts / "check.py")
    fig_dir = tmp_path / "research" / "figures" / "v2"
    fig_dir.mkdir(parents=True)
    (fig_dir / figure_name).write_bytes(b"not-a-real-png")
    return subprocess.run(
        [sys.executable, str(scripts / "check.py")],
        cwd=tmp_path,
        capture_output=True,
        text=True,
    )


@pytest.mark.parametrize(
    "figure_name",
    [
        "F01-invisible-pulse-CONCEPT.png",
        "F09-bedside-monitor-CONCEPT.png",
        "F04-detectability-atlas-SIMULATED.png",
        "F12-bench-hand-test-MEASURED.png",
    ],
)
def test_labelled_figures_pass(tmp_path, figure_name):
    result = run_check_in(tmp_path, figure_name)
    assert result.returncode == 0, result.stdout + result.stderr


def test_unlabelled_figure_still_fails(tmp_path):
    result = run_check_in(tmp_path, "F01-invisible-pulse.png")
    assert result.returncode == 1
    assert "name must say" in result.stdout


def test_concept_is_named_in_the_fail_message(tmp_path):
    result = run_check_in(tmp_path, "F01-invisible-pulse.png")
    assert "CONCEPT" in result.stdout
