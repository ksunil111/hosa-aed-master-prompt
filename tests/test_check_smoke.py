"""Smoke test so the tests/ folder exists. Add one test file per analysis module."""
import subprocess
import sys
from pathlib import Path


def test_research_cli_help_runs():
    root = Path(__file__).resolve().parent.parent
    r = subprocess.run([sys.executable, str(root / "scripts" / "research.py"), "--help"], capture_output=True, text=True)
    assert r.returncode == 0
