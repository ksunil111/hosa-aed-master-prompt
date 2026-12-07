# MagPerf fact sheet for the Samsung answers

**Status: SEED written by the team lead's setup from PROJECT.md (2026-12-06). p3-claude must verify every line against PROJECT.md, inputs/ and the logbook, fix anything wrong, and change this line to "VERIFIED by p3-<tool> <time>".** Only facts on this sheet (or with their own verified source in a Q file's NOTES) may appear in an answer.

## What MagPerf is (PROJECT.md s1, s3)
- A low-cost magnetic-coil sensor pad, built as a research prototype. Motivating problem: early warning of pulmonary embolism (PE), a blood clot in the lungs.
- Sensor: TI LDC1101 inductance-to-digital converter (MikroE Click board) with a large external coil; ESP32 microcontroller supplies the clock and drives the servo.
- It reads how a coil's electrical properties (Rp and LHR) change when blood-like saline under it moves.
- It is a bench/phantom prototype. It is NOT a diagnostic device and has NOT been tested on people.

## Research question (PROJECT.md s1, deliverables/RESEARCH-QUESTION.md)
- In a pulsatile saline flow phantom, can the sensor detect the per-beat volume change of blood-conductivity saline and tell a pulsing segment from a blocked (clamped) one, at 3 / 5 / 7 cm? Primary endpoint: Rp beat-frequency amplitude.
- Physics makes PE detection through the chest implausible for this prototype. Long-term direction: monitoring blood volume pulses in the limbs (where impedance plethysmography has a published DVT track record).

## Phantom and tests (PROJECT.md s4, s5)
- Saline 0.45% (blood), 0.35% (muscle), 0.1% (lung). Pulsatile loop: syringe + MG996R servo, 2 balloons, Y bypass as the fake clot (build plan 2026-12-04).
- Planned tests A-D at 3 / 5 / 7 cm, shield on and off, beat-synced averaging. Shield decision: solid, grounded.

## Data so far (PROJECT.md s6) - do not overstate
- Only onboard-coil sanity tests: 2026-10-24 hand-proximity test; 2026-10-30 saline-vs-distilled bag test (summary only, raw CSV not in repo).
- NO external-coil data yet. No result yet answers the research question.

## Analysis and ML (PROJECT.md s2, competition/stem-fair-plan.md)
- Planned: noise/drift analysis, signal-to-noise vs distance, shield on/off comparison, filtering, and clot vs no-clot classification with cross-validation. Model estimates are SIMULATED, not measured.

## Community numbers (deliverables/analysis/TAMPA-BAY-ACCESS-EVIDENCE.md)
- CDC: up to 900,000 U.S. VTE cases and 60,000-100,000 VTE deaths per year (VTE = DVT + PE). National, not local.
- Hillsborough County population 1,489,634 (2023 ACS 5-year).
- NO verified Florida/Hillsborough PE rate or local imaging-access gap. Do not claim one; do not apply national rates to local population.

## Team (no names in this repo)
- 3 high-school students (team), Tampa Bay area. Competing in HOSA (research poster) and a STEM fair (Biomedical Engineering) this year.
- TEAM-CONFIRM: any outreach done (talks with clinicians, patients, families, surveys), school/club resources, mentor, budget.
