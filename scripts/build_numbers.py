"""Build mission/NUMBERS.json: the only place a poster, board or slide may take a number from.

Plain words (for the team and judges):
    Every number we show is computed by a script in this repo. This file runs those scripts and
    writes each result into mission/NUMBERS.json with:
      - id            a stable name, for example "bench.onboard.lhr.baseline_sd"
      - value         the full-precision number (or [low, high] for a range)
      - unit          what the number counts ("counts", "ppm", "%")
      - display       the rounded text that goes on the poster, for example "8.75"
      - evidence      one of MEASURED, SIMULATED, MODELED, PUBLIC DATA, PROJECTED, CONCEPT
      - source        the script and function that made it ("research/analysis/x.py::func")
      - generated_at  when the value last changed (UTC)
      - commit        the git commit it was built from
    Optional: n (how many samples), ci95 ([low, high] 95% interval), note (conditions, caveats).

    Before writing anything the script checks every entry (validate()). One check matters most:
    the digits in `display` must be the real value rounded, so "382,554.1" can only appear if the
    computed value is 382,554.05 to 382,554.15. A typo or invented number fails the build.

    Nobody edits NUMBERS.json by hand. `python scripts/build_numbers.py --check` (run by
    scripts/check.py on every PR) fails if the file is out of date with the scripts that feed it.

Usage:
    python scripts/build_numbers.py           # rebuild mission/NUMBERS.json
    python scripts/build_numbers.py --check   # exit 1 if the file is stale or invalid; writes nothing

Adding numbers (TWIN, ML, COMMUNITY): write a producer function that reads SAVED results (a CSV or
JSON your pipeline wrote) and returns entries made with `entry(...)`, then add it to PRODUCERS.
Producers must be deterministic and fast: they read results, they do not re-run a cohort.

Spec: MISSION.md 5.1 (evidence classes), 5.2 (numbers), 7 (conventions), Appendix A M-28.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "mission" / "NUMBERS.json"
ANALYSIS = ROOT / "research" / "analysis"

SCHEMA_VERSION = 1
EVIDENCE = ("MEASURED", "SIMULATED", "MODELED", "PUBLIC DATA", "PROJECTED", "CONCEPT")
REQUIRED = ("id", "value", "unit", "display", "evidence", "source", "generated_at", "commit")
OPTIONAL = ("n", "ci95", "note")
STAMP_FIELDS = ("generated_at", "commit")
ID_RE = re.compile(r"^[a-z][a-z0-9_]*(\.[a-z0-9][a-z0-9_]*)+$")
# A number as written in a display string. A leading minus counts only when it is not a range dash
# right after a digit ("4.94-14.83" is two positive numbers; ranges should use an en dash anyway).
DISPLAY_NUM_RE = re.compile(
    r"(?<![\d.])(?P<sign>[-−])?(?P<mant>\d[\d,]*(?:\.(?P<dec>\d+))?)"
    r"(?:[eE](?P<exp>[-+]?\d+))?")
NOTE = ("Generated only by scripts/build_numbers.py (M-28). Never hand-edit. Rebuild with "
        "`python scripts/build_numbers.py`; `--check` fails CI when this file is stale. "
        "Fields per MISSION.md 5.2: id, value, unit, display, evidence, source, generated_at, "
        "commit; optional n, ci95, note. `value` is a number or [low, high].")


# ---------------------------------------------------------------- entries + validation
def entry(id: str, value, unit: str, display: str, evidence: str, source: str, *,
          n: int | None = None, ci95=None, note: str | None = None) -> dict:
    """Make one NUMBERS entry (stamps are added later by stamp())."""
    def clean(v):
        # 10 significant digits: far beyond any display, and it hides float noise such as
        # -81.71999999997206 so the file stays identical across numpy/pandas versions.
        if isinstance(v, (list, tuple)):
            return [clean(x) for x in v]
        return int(v) if isinstance(v, int) else float(f"{float(v):.10g}")
    e = {"id": id, "value": clean(value), "unit": unit, "display": display,
         "evidence": evidence, "source": source}
    if n is not None:
        e["n"] = int(n)
    if ci95 is not None:
        e["ci95"] = clean(ci95)
    if note:
        e["note"] = note
    return e


def display_numbers(display: str) -> list[tuple[float, float]]:
    """Return (number, rounding tolerance) for every number written in a display string.

    The tolerance is half of the last shown digit: "8.75" -> 0.005, "6,821" -> 0.5, "3.3e-07" -> 5e-09.
    """
    out = []
    for m in DISPLAY_NUM_RE.finditer(display):
        mant = m.group("mant").replace(",", "")
        decimals = len(m.group("dec") or "")
        exp = int(m.group("exp") or 0)
        value = float(mant) * 10.0 ** exp
        if m.group("sign"):
            value = -value
        out.append((value, 0.5 * 10.0 ** (exp - decimals)))
    return out


def _is_num(v) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def validate(doc) -> list[str]:
    """Return a list of problems (empty = valid). Checks the schema and that display == rounded value."""
    if not isinstance(doc, dict) or not isinstance(doc.get("numbers"), list):
        return ["top level must be an object with a 'numbers' list"]
    problems: list[str] = []
    seen: set[str] = set()
    for i, e in enumerate(doc["numbers"]):
        where = f"numbers[{i}]"
        if not isinstance(e, dict):
            problems.append(f"{where}: not an object")
            continue
        eid = e.get("id")
        where = f"{eid or where}"
        missing = [k for k in REQUIRED if e.get(k) in (None, "", [])]
        if missing:
            problems.append(f"{where}: missing {', '.join(missing)}")
        unknown = sorted(set(e) - set(REQUIRED) - set(OPTIONAL))
        if unknown:
            problems.append(f"{where}: unknown field(s) {', '.join(unknown)}")
        if isinstance(eid, str):
            if not ID_RE.match(eid):
                problems.append(f"{where}: id must be lowercase dotted, like 'twin.auc.primary.3cm'")
            if eid in seen:
                problems.append(f"{where}: duplicate id")
            seen.add(eid)
        if e.get("evidence") not in EVIDENCE:
            problems.append(f"{where}: evidence {e.get('evidence')!r} is not one of {', '.join(EVIDENCE)}")
        value = e.get("value")
        if _is_num(value):
            values = [value]
        elif (isinstance(value, list) and len(value) == 2 and all(_is_num(v) for v in value)
              and value[0] <= value[1]):
            values = list(value)
        else:
            problems.append(f"{where}: value must be a finite number or [low, high] with low <= high")
            values = []
        if "n" in e and not (isinstance(e["n"], int) and not isinstance(e["n"], bool) and e["n"] > 0):
            problems.append(f"{where}: n must be a positive integer")
        if "ci95" in e:
            ci = e["ci95"]
            if not (isinstance(ci, list) and len(ci) == 2 and all(_is_num(v) for v in ci) and ci[0] <= ci[1]):
                problems.append(f"{where}: ci95 must be [low, high] with low <= high")
            elif len(values) == 1 and not ci[0] <= values[0] <= ci[1]:
                problems.append(f"{where}: value lies outside its ci95")
        source = e.get("source")
        if isinstance(source, str) and "::" in source:
            path = source.split("::", 1)[0]
            if not (ROOT / path).is_file():
                problems.append(f"{where}: source file {path} does not exist")
        elif isinstance(source, str) and source:
            # A citation (key + URL) instead of a script is allowed ONLY for third-party public data.
            # Our own MEASURED/SIMULATED/MODELED/PROJECTED numbers must always come from a script.
            if e.get("evidence") != "PUBLIC DATA":
                problems.append(f"{where}: source must be 'path::function' unless evidence is PUBLIC DATA")
            elif "http" not in source:
                problems.append(f"{where}: a PUBLIC DATA citation source needs a URL")
        display = e.get("display")
        if isinstance(display, str) and values:
            shown = display_numbers(display)
            if len(shown) != len(values):
                problems.append(f"{where}: display {display!r} shows {len(shown)} number(s), "
                                f"value has {len(values)}")
            else:
                for (num, tol), real in zip(shown, values):
                    if abs(num - real) > tol * (1 + 1e-9) + 1e-12:
                        problems.append(f"{where}: display {display!r} does not round from value {real!r}")
    return problems


# ---------------------------------------------------------------- producers
def _analysis():
    """Import the v1 analysis module that already computes the onboard and modeled numbers."""
    if str(ANALYSIS) not in sys.path:
        sys.path.insert(0, str(ANALYSIS))
    import poster_numbers  # noqa: PLC0415 - path set above
    return poster_numbers


HAND_TEST_CSV = ROOT / "data" / "bench" / "onboard" / "2026-10-24-onboard-hand-test-MEASURED.csv"


def bench_onboard_hand_test() -> list[dict]:
    """MEASURED: the 2026-10-24 onboard-coil hand test, read from its raw file in data/bench/
    (MISSION.md 5.1). The same 8 rows are in PROJECT.md section 6; tests/test_bench_onboard_csv.py
    keeps the two identical.

    MISSION.md 3.9: this spreadsheet session is the one we plot; the 2026-10-23 p3-report numbers have
    no raw CSV in the repo and are not included here.
    """
    import pandas as pd  # noqa: PLC0415

    pn = _analysis()
    raw = pd.read_csv(HAND_TEST_CSV)
    steps = {"baseline": "Baseline", "hand_2cm": "Hand 2 cm", "hand_1cm": "Hand 1 cm", "hand_touch": "Hand touch"}
    df = pd.DataFrame({"run": raw["run"], "step": raw["condition"].map(steps), "rp": raw["rp"],
                       "lhr": raw["lhr_reported"]})
    if df["step"].isna().any():
        raise ValueError(f"unknown condition in {HAND_TEST_CSV.name}")
    h = pn.hand_test_stats(df)
    src = "research/analysis/poster_numbers.py::hand_test_stats"
    cond = ("onboard PCB coil, 2026-10-24 hand test, raw file "
            "data/bench/onboard/2026-10-24-onboard-hand-test-MEASURED.csv (RUNS.md)")
    n = int(h["n_baselines"])
    out = [
        entry("bench.onboard.lhr.baseline_mean", h["lhr_mean"], "counts", f"{h['lhr_mean']:,.1f}",
              "MEASURED", src, n=n, note=f"Mean of the 'no hand' LHR readings; {cond}"),
        entry("bench.onboard.lhr.baseline_sd", h["lhr_sd"], "counts", f"{h['lhr_sd']:.2f}",
              "MEASURED", src, n=n, note=f"Sample SD (ddof 1) of the baseline LHR readings; {cond}"),
        entry("bench.onboard.lhr.pi95_halfwidth", h["lhr_pi95"], "counts", f"{h['lhr_pi95']:.1f}",
              "MEASURED", src, n=n,
              note=f"Half-width of the 95% prediction interval for one new baseline, "
                   f"t(0.975, n-1) x SD x sqrt(1 + 1/n); assumes independent baselines; {cond}"),
        entry("bench.onboard.rp.baseline_sd_ppm", h["rp_sd_ppm"], "ppm of Rp", f"{h['rp_sd_ppm']:,.0f}",
              "MEASURED", src, n=n,
              note=f"Rp spread between baseline steps; this is drift between steps, NOT per-beat noise; {cond}"),
    ]
    # Two valid baselines exist for each hand reading (INTEGRITY review of #196). The team's own
    # spreadsheet and PROJECT.md quote the "nearby" version, so every caption must say which one it uses.
    for cm in ("2cm", "1cm"):
        shift, z = h[f"lhr_shift_{cm}_vs_mean"], h[f"lhr_z_{cm}"]
        nearby = h[f"lhr_shift_{cm}_vs_neighbors"]
        out += [
            entry(f"bench.onboard.lhr.shift_{cm}", shift, "counts", f"{shift:.1f}", "MEASURED", src, n=1,
                  note=f"Hand at {cm[:-2]} cm minus the mean of all 5 baselines; one reading; {cond}"),
            entry(f"bench.onboard.lhr.shift_{cm}_nearby", nearby, "counts", f"{nearby:.1f}", "MEASURED", src,
                  n=1, note=(f"Hand at {cm[:-2]} cm minus the mean of the two bracketing baselines (the team "
                             f"spreadsheet's 'dLHR vs nearby baselines'); one reading; {cond}")),
            entry(f"bench.onboard.lhr.z_{cm}", z, "baseline SDs", f"{z:.1f}", "MEASURED", src, n=1,
                  note=f"Hand at {cm[:-2]} cm shift vs the mean of all 5 baselines, divided by the baseline SD; "
                       f"one reading; {cond}"),
        ]
    return out


PUBLIC_TABLE = ROOT / "research" / "data" / "PUBLIC-NUMBERS.csv"
CENSUS_FILE = ROOT / "research" / "sources" / "census-20261208-224659.json"


def public_table() -> list[dict]:
    """PUBLIC DATA: third-party numbers we quote, each with its verbatim source sentence.

    research/data/PUBLIC-NUMBERS.csv holds one row per number: value, display, citation key, URL, the
    date we checked the page, and the exact sentence it came from. The build refuses any row whose
    displayed numbers do not appear in that sentence, so a value cannot drift away from its quote.
    """
    import csv  # noqa: PLC0415

    out = []
    with PUBLIC_TABLE.open(encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            quote = row["quote"].replace("−", "-")
            for num, _tol in display_numbers(row["display"]):
                written = f"{abs(num):,.0f}" if float(num).is_integer() else f"{abs(num):,}"
                if written not in quote:
                    raise ValueError(f"{row['id']}: {written} is not in its source quote")
            def num(text):
                v = float(text)
                return int(v) if v.is_integer() else v
            value = [num(row["value_low"]), num(row["value_high"])] if row["value_high"] else num(row["value_low"])
            out.append(entry(
                row["id"], value, row["unit"], row["display"], "PUBLIC DATA",
                f"{row['source_key']} {row['url']} (accessed {row['accessed']})",
                note=f'National estimate, not a Florida or Tampa Bay rate. Source sentence: "{row["quote"]}"'))
    return out


def public_census() -> list[dict]:
    """PUBLIC DATA: Hillsborough County population, read from the saved Census API response."""
    data = json.loads(CENSUS_FILE.read_text(encoding="utf-8"))
    (row,) = [r for r in data["results"] if r.get("state") == "12" and r.get("county") == "057"]
    pop = int(row["B01003_001E"])
    rel = CENSUS_FILE.relative_to(ROOT).as_posix()
    return [entry(
        "community.hillsborough.pop.2023", pop, "residents", f"{pop:,}", "PUBLIC DATA",
        f"{rel}::B01003_001E",
        note=("U.S. Census Bureau, 2023 ACS 5-year estimate, Hillsborough County, FL (B01003_001E); "
              f"query '{data['query']}' saved {data['date']} by scripts/research.py census; no MOE "
              "because the estimate is controlled to official population estimates"))]


def modeled_pulse_signal() -> list[dict]:
    """MODELED: per-beat Rp change of the blood balloon from the fixed-Q physics model."""
    pn = _analysis()
    csv = ANALYSIS / "signal-estimate-SIMULATED.csv"
    out = []
    for cm in (3, 5):
        lo, hi, freqs = pn.signal_range(csv, cm)
        out.append(entry(
            f"model.signal.rp_ppm_per_beat.{cm}cm", [lo, hi], "ppm of Rp", f"{lo:.2f}–{hi:.2f}",
            "MODELED", "research/analysis/poster_numbers.py::signal_range",
            note=(f"Range over the {freqs[0]:g}-{freqs[-1]:g} MHz scenarios, balloon in air, coil face to "
                  f"balloon {cm} cm; made by research/analysis/signal_estimate.py (fixed-Q model)")))
    return out


def modeled_shield() -> list[dict]:
    """MODELED: how much of the eddy-current signal each shield option lets through."""
    pn = _analysis()
    csv = ANALYSIS / "results" / "MODELED-shield-attenuation.csv"
    src = "research/analysis/poster_numbers.py::shield_range"
    lo, hi, f0, f1, d0, d1 = pn.shield_range(csv, ("Al foil", "Cu foil"))
    cond = f"{f0:g}-{f1:g} MHz, {d0:g}-{d1:g} cm; made by research/analysis/shield_attenuation.py"
    blocked = (1.0 - hi) * 100.0
    # Floor, not round: the display is a "blocks at least" statement and must never overstate.
    blocked_shown = math.floor(blocked * 10) / 10
    film_lo, film_hi, *_ = pn.shield_range(csv, ("Resistive film",))
    kept = film_lo * 100.0
    kept_shown = math.floor(kept * 10) / 10
    # F17's caption (MISSION.md 11.1) quotes the metal range as "3.3e-7 to 8.8e-4 of the signal
    # retained", so the same grid is also published as a fraction in that notation. Two significant
    # digits, floored for the "at least" end and ceiled for the "at most" end, so the caption can
    # never overstate what gets through a foil.
    def sci(v: float, floor: bool) -> float:
        scale = 10.0 ** (math.floor(math.log10(abs(v))) - 1)
        return (math.floor if floor else math.ceil)(v / scale) * scale

    metal_kept_min = sci(lo, floor=True)
    metal_kept_max = sci(hi, floor=False)

    def sci_text(v: float) -> str:
        text = f"{v:.1e}"
        return text.replace("e-0", "e-").replace("e+0", "e")

    return [
        entry("model.shield.metal.blocked_min_pct", blocked, "% of unshielded eddy signal",
              f"{blocked_shown:.1f}", "MODELED", src,
              note=f"Smallest share blocked by a solid metal foil (Al 16-24 um, Cu 35 um) over {cond}"),
        entry("model.shield.film.kept_min_pct", kept, "% of unshielded eddy signal",
              f"{kept_shown:.1f}", "MODELED", src,
              note=f"Smallest share kept by a grounded resistive film (10-1000 ohm/sq) over {cond}"),
        entry("model.shield.film.kept_range_pct", [kept, film_hi * 100.0],
              "% of unshielded eddy signal", f"{kept_shown:.1f}–{film_hi * 100.0:.0f}",
              "MODELED", src,
              note=(f"Share kept by a grounded resistive film (10-1000 ohm/sq) over {cond}; "
                    f"the low end is floored, so a caption may say 'keeps at least {kept_shown:.1f}%'")),
        entry("model.shield.metal.kept_min_fraction", lo,
              "fraction of unshielded eddy signal", sci_text(metal_kept_min), "MODELED", src,
              note=(f"Smallest share of the eddy signal that reaches the coil through a metal foil "
                    f"(Cu 35 um at 6 MHz is the worst row); F17's '3.3e-7' end; over {cond}")),
        entry("model.shield.metal.kept_max_fraction", hi,
              "fraction of unshielded eddy signal", sci_text(metal_kept_max), "MODELED", src,
              note=(f"Largest share that reaches the coil through a metal foil (Al 16 um at 0.9 MHz, "
                    f"3 cm); F17's '8.8e-4' end; over {cond}")),
    ]


# Order does not matter (output is sorted by id). Each producer returns a list of entry() dicts.
PRODUCERS = [bench_onboard_hand_test, modeled_pulse_signal, modeled_shield, public_table, public_census]


# ---------------------------------------------------------------- build, stamp, write
def build_entries(producers=None) -> list[dict]:
    """Run every producer and return unstamped entries sorted by id."""
    entries = []
    for producer in producers or PRODUCERS:
        entries.extend(producer())
    return sorted(entries, key=lambda e: e["id"])


def _content(e: dict) -> dict:
    return {k: v for k, v in e.items() if k not in STAMP_FIELDS}


def _git_commit() -> str:
    try:
        res = subprocess.run(["git", "rev-parse", "--short=7", "HEAD"], cwd=ROOT,
                             capture_output=True, text=True, timeout=10)
        return res.stdout.strip() or "unknown"
    except (OSError, subprocess.SubprocessError):
        return "unknown"


def stamp(entries: list[dict], old: list[dict], now: str, commit: str) -> list[dict]:
    """Add generated_at + commit. An entry whose content did not change keeps its old stamps,
    so a rebuild with no real change leaves NUMBERS.json byte-identical (MISSION.md G17)."""
    previous = {e.get("id"): e for e in old if isinstance(e, dict)}
    stamped = []
    for e in entries:
        prior = previous.get(e["id"])
        if prior is not None and _content(prior) == e and all(prior.get(k) for k in STAMP_FIELDS):
            stamps = {k: prior[k] for k in STAMP_FIELDS}
        else:
            stamps = {"generated_at": now, "commit": commit}
        stamped.append({**e, **stamps})
    return stamped


def load(path: Path) -> dict:
    if not path.is_file():
        return {"numbers": []}
    return json.loads(path.read_text(encoding="utf-8-sig"))


def render(numbers: list[dict]) -> str:
    doc = {"_note": NOTE, "schema_version": SCHEMA_VERSION, "numbers": numbers}
    return json.dumps(doc, indent=2, ensure_ascii=False) + "\n"


def stale_report(fresh: list[dict], current: list[dict]) -> list[str]:
    """Differences between freshly built entries and the file, ignoring stamps."""
    cur = {e.get("id"): _content(e) for e in current if isinstance(e, dict)}
    new = {e["id"]: e for e in fresh}
    lines = [f"missing from NUMBERS.json: {i}" for i in sorted(set(new) - set(cur))]
    lines += [f"no producer makes: {i}" for i in sorted(set(cur) - set(new), key=str)]
    lines += [f"out of date: {i}" for i in sorted(set(new) & set(cur)) if new[i] != cur[i]]
    return lines


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true", help="validate and compare only; write nothing")
    ap.add_argument("--out", type=Path, default=OUT, help=argparse.SUPPRESS)
    args = ap.parse_args(argv)

    fresh = build_entries()
    current = load(args.out)
    if args.check:
        problems = [f"file: {p}" for p in validate(current)] if current.get("numbers") else []
        stamped = stamp(fresh, current.get("numbers", []), "1970-01-01T00:00:00Z", "check")
        problems += [f"build: {p}" for p in validate({"numbers": stamped})]
        problems += stale_report(fresh, current.get("numbers", []))
        for p in problems:
            print(f"FAIL {p}")
        if problems:
            print("Run: python scripts/build_numbers.py   (then commit mission/NUMBERS.json)")
            return 1
        print(f"NUMBERS.json OK: {len(fresh)} entries, up to date")
        return 0

    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    numbers = stamp(fresh, current.get("numbers", []), now, _git_commit())
    problems = validate({"numbers": numbers})
    if problems:
        for p in problems:
            print(f"FAIL {p}")
        print("NUMBERS.json NOT written")
        return 1
    text = render(numbers)
    old_text = args.out.read_text(encoding="utf-8") if args.out.is_file() else ""
    if text != old_text:
        args.out.write_text(text, encoding="utf-8")
        print(f"wrote {args.out}: {len(numbers)} entries")
    else:
        print(f"{args.out} unchanged: {len(numbers)} entries")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
