# Vascera fact sheet for the Samsung answers

**Status: VERIFIED by p3-claude 2026-12-07 01:05Z (revised after p1-codex review)** against PROJECT.md (as of commit 84af246), `inputs/2026-12-06-logbook-export.md`, `inputs/2026-12-06-test-data-and-key-facts.md`, `inputs/2026-11-03-findings-note.md`, `research/analysis/signal-estimate.md` and `deliverables/analysis/`. Only facts on this sheet (or with their own verified source in a Q file's NOTES) may appear in an answer. Anything marked TEAM-CONFIRM must stay a `[TEAM-CONFIRM: ...]` placeholder in the answer.

## What Vascera is (PROJECT.md s1, s3)
- A low-cost magnetic-coil sensor pad, built as a research prototype. Motivating problem: early warning of pulmonary embolism (PE), a blood clot in the lungs.
- The team's original concept: a contactless coil pad placed under bed-bound patients to give an early warning of PE, "early warning, not diagnosis" (`inputs/2026-12-06-test-data-and-key-facts.md`, Key facts).
- Sensor: TI LDC1101 inductance-to-digital converter (MikroE LDC1101 Click board, MIKROE-3240), read by an ESP32 microcontroller over SPI. The ESP32 also supplies the sensor's clock and drives the pump servo, so one clock times the beat.
- Coil: a large external coil soldered in parallel with the board's own (onboard) coil. A 93 mm big coil was planned in the logbook (2026-10-30). Whether it is wound and tested yet: TEAM-CONFIRM (no external-coil entry or data in the repo).
- The chip reads changes in the coil's electrical properties (Rp and LHR). We will TEST whether those readings follow a pulse of salt water ("saline") that conducts like blood. Plain words: "a coil whose readings change when something conductive is near it". Do NOT write that it senses salt water or blood: the Oct 30 test found no saline-specific Rp response above drift.
- It is a bench/phantom prototype. It is NOT a diagnostic device and has NOT been tested on people or animals (PROJECT.md s8).

## Research question (PROJECT.md s1, deliverables/RESEARCH-QUESTION.md)
- In a pulsing salt-water model of a blood vessel, can the sensor detect the small volume change with each "heartbeat" and tell a pulsing segment from a blocked (clamped) one, at 3 / 5 / 7 cm from the coil? Primary endpoint: Rp beat-frequency amplitude. The question is about volume change per beat, not flow speed. Whether it can measure that is what the tests will find out.
- Physics makes PE detection through the chest implausible for this prototype. PE stays the motivating problem only. Long-term direction: monitoring blood volume pulses in the limbs (arms/legs), where impedance plethysmography has a published track record for deep vein thrombosis (DVT) (PROJECT.md s1).
- DO NOT write that Vascera will detect PE through the chest, or that it "detects clots" or "works".

## Phantom and tests (PROJECT.md s4, s5)
- Salt-water concentrations: 0.45% (blood), 0.35% (muscle), 0.1% (lung).
- Pulsing loop (build plan dated 2026-12-04): a syringe pushed by an MG996R servo, a saline loop with 2 balloons, and a Y bypass acting as the fake clot. Whether the loop is fully built yet: TEAM-CONFIRM (no logbook entry after 2026-11-11).
- The team's planned Tests A-D are described as 3 / 5 / 7 cm with the shield on and off; the details of each test remain undocumented (NEEDS #2). The agents' proposed run matrix (DERIVED, provisional) compares pulsing vs non-pulsing at 3 / 5 / 7 cm, with shield on/off at 3 cm only and shield off at 5 / 7 cm (`competition/stem-fair-plan.md`, sections 3.1-3.2). This proposal is not a confirmed change to Tests A-D; confirm the intended shield matrix with the team (NEEDS #18). Use beat-synced averaging (averaging many beats lined up to the servo).
- Shield: team lead decision 2026-12-06 is a SOLID, GROUNDED shield. It replaces the grounded comb shield built 2026-11-11. Its material and thickness are unconfirmed (issue #52).

## Data so far (PROJECT.md s6, logbook) - do not overstate
All tests so far used the small ONBOARD coil only:
- 2026-10-24: hand-proximity test. LHR baseline noise about 9 counts; a hand at 2 cm shifted the reported LHR value about -50 (about 6x noise), at 1 cm about -91. Rp responded clearly only to touch. Safe wording: "moving a hand near the coil changed its readings". (How the logged LHR field maps to the firmware output is unresolved, PROJECT.md s3/s6.)
- 2026-10-25 (outdoors, heat drift, unreliable) and 2026-10-28 (indoors repeat): hand range tests with cardboard spacers. Finding: a hand near the coil changed its readings; the team reasoned this could come from two effects (magnetic and electric/capacitive) and could not yet tell them apart.
- 2026-10-30: saline-vs-distilled bag test. No saline-specific Rp signal above drift (both bags lowered Rp about 3-4%). Drift and two ESP32 restarts limit conclusions. Raw CSV not in the repo.
- 2026-11-11: built the grounded comb shield and reran the brine and baseline tests. No numbers or raw data in the repo.
- NO external-coil data yet. NO pulsing-loop data yet. No result yet answers the research question.
- Honest framing allowed: "Moving a hand near the coil changed its readings, but we cannot yet tell how much of that is electric coupling instead of the magnetic signal we want, so we are adding a bigger coil and a grounded shield." Do NOT say the coil "mostly" picks up electric effects: the tests did not separate the two.

## Model estimate (research/analysis/signal-estimate.md) - SIMULATED, not measured
- A physics model estimates a best-case per-beat Rp change of about 5-15 parts per million at 3 cm. Whether that is above the external coil's noise is unknown until it is measured. If used, say "our physics model predicts the signal is very small", not a number presented as a result.

## Analysis and ML (PROJECT.md s2, competition/stem-fair-plan.md)
- Planned: noise/drift analysis, signal-to-noise vs distance, shield on/off comparison, filtering, and a classifier that labels each bench run segment as pulsing vs non-pulsing (clamped) with the pump running in both (competition/stem-fair-plan.md s1-2), with cross-validation. Use these bench labels; do NOT call it "clot detection" (no patient data, no clot material). Any model outputs before bench data are SIMULATED.

## Cost (inputs/2026-12-06-test-data-and-key-facts.md, logbook 2026-10-12 and 2026-10-15)
- Prototype pad: about $230 in parts.
- Team "buy now" budget: $547.88 list price before tax and shipping, split 3 ways.
- Team's own production estimate (not verified): about $65-115 in parts per pad (likely about $85). Label it "our estimate" if used.
- Comparison methods the team researched (logbook 2026-10-12): CTPA (CT scan of the lung arteries), EarlySense (bed sensor), PulmoVista EIT. No verified prices are in the repo; do not quote their prices.

## Timeline and competitions (PROJECT.md s2)
- HOSA Research Poster: finished by 2027-01-01.
- STEM fair, Biomedical Engineering category: whole project finished by end of January 2027 (board and presentation included).
- Most build and test work happens over winter break (Dec 2026).
- ISEF-style forms (1, 1A, 1B, 2A, abstract) were added to the research plan 2026-10-13. Approval status: TEAM-CONFIRM. Soldering is done with adult supervision (Form 3, logbook 2026-10-28, 2026-11-10).

## Community numbers (deliverables/analysis/TAMPA-BAY-ACCESS-EVIDENCE.md)
- CDC (page dated 2025-01-27, re-fetched and quotes checked by p3-claude 2026-12-07): up to 900,000 U.S. VTE cases and 60,000-100,000 VTE deaths per year (VTE = DVT + PE). National, not local. Source: https://www.cdc.gov/blood-clots/data-research/facts-stats/index.html
- CDC, same page (re-fetched by p3-claude 2026-12-07): "Sudden death is the first symptom in about one quarter (25%) of people who have a PE." Good for Q1 (why early warning matters). National.
- Hillsborough County population 1,489,634 (U.S. Census, 2023 ACS 5-year).
- CDC: CTPA (a CT scan) is the standard imaging test for PE (https://www.cdc.gov/blood-clots/testing-diagnosis/index.html).
- CDC risk factors for DVT/PE (https://www.cdc.gov/blood-clots/risk-factors/index.html, page dated 2024-05-15, fetched by p3-claude 2026-12-07), verbatim list items: "Confinement to bed (e.g., due to hospitalization, a medical condition, or after surgery)" and "Major surgery (particularly involving the abdomen, pelvis, hip, or legs)". Safe Q3 wording: "people who must stay in bed, for example in the hospital, have a higher chance of blood clots (CDC)". No numerical risk estimate for bed confinement is given there; do not add one.
- CDC facts-stats page (https://www.cdc.gov/blood-clots/data-research/facts-stats/index.html, fetched by p3-claude 2026-12-07), verbatim: "People are at particularly high risk for VTE during or just after a hospitalization (with or without surgery)"; "More than a third of VTE cases diagnosed each year are related to a recent hospitalization" (sentence continues "and most of these do not occur until after discharge."). National.
- NO verified Florida/Hillsborough PE rate or local imaging-access gap. Do not claim one. Do not apply national rates to the local population (no "X people in Hillsborough get PE").

## Needs-finding the repo documents (for Q3)
- Literature and public-data research: PE diagnosis, current methods and their gaps (CTPA, V/Q, bedside monitors, EIT; logbook 2026-10-06), cost comparison vs current methods (logbook 2026-10-12), Tampa Bay / Hillsborough public data (`deliverables/analysis/`).
- Three design reviews (2026-10-05, 2026-10-06, 2026-10-11) and comfort / pressure-sore safety planning for a bed pad (logbook 2026-10-11).
- NOT documented: any talk with doctors, nurses, patients, families, surveys or hospital visits. These are TEAM-CONFIRM only.

## Team (no names in this repo)
- 3 high-school students. Local community focus: Tampa Bay / Hillsborough County (GOAL.md s8). Competing in HOSA (research poster) and a STEM fair (Biomedical Engineering) this year.
- TEAM-CONFIRM: any outreach (clinicians, patients, families, surveys), mentor, school/club resources, how the budget was paid.
