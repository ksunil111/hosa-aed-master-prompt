"""Quality gate for every PR. Run before you push:  python scripts/check.py
GitHub Actions runs the same script on every PR (.github/workflows/check.yml).
Exit code 0 = pass. Any FAIL line must be fixed before merging.

Checks:
  1. Every .py file compiles.
  2. Every .json file parses.
  3. Tests in tests/ pass (pytest), if that folder exists.
  4. No personal info: email addresses or phone numbers in text files.
  5. Every file in research/analysis/results/ and any figures/ folder says in its NAME what kind of
     data it is: MEASURED, SIMULATED, MODELED, PROJECTED or REAL (GOAL.md integrity rules).
  6. No leftover merge-conflict markers.
  7. No file over 25 MB.
  8. If deliverables/poster/v2/Vascera-HOSA-v2.pdf exists, poster gates G01-G18 pass
     (scripts/check_poster.py, MISSION.md 15.2).
"""
import json
import py_compile
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKIP = {".git", "archive", "__pycache__", ".agent-control", "node_modules", ".venv", "venv"}
TEXT = {".py", ".md", ".json", ".csv", ".txt", ".html", ".js", ".ps1", ".sh", ".yml", ".yaml", ".ino", ".tex"}
LABELS = re.compile(r"MEASURED|SIMULATED|MODELED|MODELLED|PROJECTED|REAL", re.I)
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}")
EMAIL_OK = re.compile(r"noreply|no-reply|example\.(com|org|net)|@users\.noreply\.github\.com", re.I)
PHONE = re.compile(r"(?<![\d.])(?:\+?1[ .-]?)?\(?\d{3}\)?[ .-]\d{3}[ .-]\d{4}(?![\d.])")
CONFLICT = re.compile(r"^(<{7}|>{7}) ", re.M)

fails = []


def files():
    for p in ROOT.rglob("*"):
        if p.is_file() and not (set(p.relative_to(ROOT).parts) & SKIP):
            yield p


def rel(p):
    return p.relative_to(ROOT).as_posix()


for p in files():
    r = rel(p)
    if p.stat().st_size > 25 * 1024 * 1024:
        fails.append(f"{r}: over 25 MB; keep big raw data out of git or compress it")
    if p.suffix == ".py":
        try:
            py_compile.compile(str(p), doraise=True)
        except py_compile.PyCompileError as e:
            fails.append(f"{r}: does not compile: {e.msg.strip().splitlines()[-1]}")
    if p.suffix == ".json":
        try:
            json.loads(p.read_text(encoding="utf-8-sig"))
        except Exception as e:
            fails.append(f"{r}: invalid JSON: {e}")
    parts = p.relative_to(ROOT).parts
    if (r.startswith("research/analysis/results/") or "figures" in parts) and not LABELS.search(p.name) \
            and p.name.lower() not in {"readme.md", ".gitkeep"}:
        fails.append(f"{r}: name must say MEASURED, SIMULATED, MODELED, PROJECTED or REAL")
    if p.suffix.lower() in TEXT and p.stat().st_size < 5 * 1024 * 1024:
        t = p.read_text(encoding="utf-8", errors="ignore")
        if CONFLICT.search(t):
            fails.append(f"{r}: leftover merge-conflict markers")
        if r == "scripts/check.py":
            continue
        for m in EMAIL.finditer(t):
            if not EMAIL_OK.search(m.group()) and not re.search(r"\.(png|jpg|svg|gif|webp)$", m.group(), re.I):
                fails.append(f"{r}: personal info? email address '{m.group()}'")
        if p.suffix.lower() in {".md", ".txt", ".html"}:
            for m in PHONE.finditer(t):
                fails.append(f"{r}: personal info? phone number '{m.group()}'")

tests = ROOT / "tests"
if tests.is_dir():
    res = subprocess.run([sys.executable, "-m", "pytest", "-q", str(tests)], cwd=ROOT, capture_output=True, text=True)
    if res.returncode not in (0, 5):  # 5 = no tests collected
        tail = (res.stdout + res.stderr).strip().splitlines()[-15:]
        fails.append("tests/ failed:\n    " + "\n    ".join(tail))

# 8. Poster gates G01-G18 on the v2 poster, once the v2 build exists (MISSION.md 15.2).
poster_v2 = ROOT / "deliverables" / "poster" / "v2"
poster_pdf = poster_v2 / "Vascera-HOSA-v2.pdf"
if poster_pdf.is_file():
    poster_pptx = poster_v2 / "Vascera-HOSA-v2.pptx"
    cmd = [sys.executable, str(ROOT / "scripts" / "check_poster.py"),
           str(poster_pptx), str(poster_pdf)]
    res = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    if res.returncode != 0:
        tail = (res.stdout + res.stderr).strip().splitlines()[-18:]
        fails.append("poster gates G01-G18 failed:\n    " + "\n    ".join(tail))

if fails:
    print(f"CHECK FAILED ({len(fails)}):")
    for f in fails:
        print("  FAIL " + f)
    sys.exit(1)
print("CHECK PASSED: code compiles, JSON valid, tests pass, no personal info, data labels present, no conflict markers.")
