# Bench runs

| File | Date | Test | Distance | Shield | Coil | Notes |
|---|---|---|---|---|---|---|
| `onboard/2026-10-24-onboard-hand-test-MEASURED.csv` | 2026-10-24 | Hand-proximity sanity test (8 steps: 5 baselines, hand at 2 cm, hand at 1 cm, touch) | 2 cm, 1 cm, touch | none | onboard PCB coil (not comparable to the external coil) | One value per step, copied exactly from the team spreadsheet export (`inputs/2026-12-06-test-data-and-key-facts.md`, same rows as PROJECT.md s.6). The 100 Hz logs behind each step are not in the repo (NEEDS-FROM-TEAM #3). `lhr_reported` is the reported L/LHR field; its mapping to the firmware register is UNCONFIRMED (MISSION.md 3.9 row 7). It sits in `onboard/` because `bench_analysis.py` loads every top-level CSV as a 100 Hz time series. |

## Pre-registered rules (frozen before the first real Test 0b / Test 2 / Test 3 run)
Source: `competition/stem-fair-plan.md` section 3.4. Any change after the first real run makes the affected result EXPLORATORY; log the change and its date here.

### Test 0b positive-control gate
- Target: conductive metal disc (e.g. aluminium) moved by the servo. Not a saline bag.
- Run: at least 30 servo beats at the set rate; fewer beats = invalid run, repeat it.
- A run passes only if all four hold:
  - (a) Rp lock-in beat SNR >= 5 (amplitude at servo rate / off-beat lock-in noise).
  - (b) LHR lock-in beat SNR >= 5, same method.
  - (c) On both channels, FFT peak in 0.3-5 Hz within max(1 FFT bin, 2%) of the servo set rate.
  - (d) Pearson r >= 0.8 between the Rp beat-synced average waveforms of the first and second half of the run.
- Session: 3 runs at start (all must pass), 1 run at end. Start pass + end fail = Test 2 runs from that session flagged "setup drift".
- A fail is reported as "setup or pipeline failure", never as "no signal from saline".

### Machine-readable session log

Keep `sessions.tsv` beside the raw CSV files. Enter one row per run in acquisition
order with columns `file`, `session`, `role`, `servo_hz`, and `servo_beats`.
Use the recorded servo set rate. For a DAQ control, enter the observed servo beat
count. Step 2 uses its logged beat markers when available. Use a non-identifying
session code shared by runs from the same setup session.

| Role | Record represented |
|---|---|
| start / end | Test 0b moving metal disc before / after the session's study runs |
| saline | Main Test 2 saline run over the downstream segment, pump running |
| distilled / air / no-phantom | Transfer controls, Tests 3a / 3b / 0 respectively |
| exclude | Pilot, upstream-segment run, or other run outside the registered H5 design |

Run `python research/analysis/stem_controls.py --manifest data/bench/sessions.tsv`
for the per-control measurements, session verdicts and overlaid Rp waveforms.
Use a separate manifest and `--simulated` for pipeline tests.

### To fill in before the main runs (UNDOCUMENTED now)
| Item | Value | Date written |
|---|---|---|
| n runs per cell (from pilot, lower 80% CI bound of g, capped by budget) | UNDOCUMENTED | |
| Phantom segment under the coil (downstream / upstream of clamp) | UNDOCUMENTED | |
| Expected sign (non-pulsing state has lower Rp beat amplitude if downstream) | UNDOCUMENTED | |
| Distilled-water conductivity (if a meter is available) | UNDOCUMENTED | |
