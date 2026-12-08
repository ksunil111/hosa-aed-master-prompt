# PROJECT.md - Vascera (living project brief)

Single source of truth for the project. Agents keep this file current as new info lands in `inputs/`.
Mark anything not yet confirmed by the team as **(unconfirmed)**.

## 1. What Vascera is
A magnetic-coil pad for **early warning of pulmonary embolism (PE)**. An inductive sensor reads changes in a coil's electrical properties (Rp and LHR) as blood-like fluid flow under the coil changes. A clot that blocks flow should change the signal.

**Research question (Phase 2, proposed, see `deliverables/RESEARCH-QUESTION.md`):** In a pulsatile saline flow phantom, can a low-cost inductive sensor (LDC1101 + external coil) detect the per-beat pulsatile volume change of blood-conductivity saline and distinguish a pulsing segment from a non-pulsing (occluded, downstream of the clamp) segment, and how does this change with distance from coil face to vessel center (3/5/7 cm)? Primary endpoint: Rp beat-frequency amplitude. The sensor measures volume change per beat, not flow speed. PE is kept as the motivating problem only; physics makes PE detection through the chest implausible for this prototype. Long-term direction: non-contact, plethysmography-like monitoring of limb (peripheral) blood volume pulses, where impedance plethysmography has a published DVT track record.

## 2. Competitions (two tracks, same project)
Team lead's words (2026-12-06): "HOSA is more data focused, can be more as in data can be made ... STEM is more research based with the ML stuff."

| | **HOSA** (research poster) | **STEM / science fair** |
|---|---|---|
| Focus | **Data.** Datasets, numbers, charts, demographics, clinical relevance. The full plan is GOAL.md. | **Research + ML.** Scientific method, experiments, and the machine-learning / modeling work. |
| Data | Public datasets AND data the team generates itself (simulations, physics models, modeled scenarios, bench measurements, surveys). Generated data is allowed and encouraged here, but every generated dataset is labeled SIMULATED / MODELED / PROJECTED with how it was made, and is never presented as real patient or clinical measurements. | Real bench measurements from the Vascera prototype are the core; ML models (signal processing, clot vs no-clot classification, prediction) trained and validated on them, with simulated data only for testing pipelines. |
| Output | HOSA research poster (PPTX + PDF) + research package in `deliverables/` | Fair board/paper + ML analysis in `research/analysis/`; requirements in `competition/stem-fair.md` |
| Event | **Research Poster or Medical Innovation** are official 2026-27 options; selected event/registration is **UNCONFIRMED** | **Biomedical Engineering** is proposed; actual fair/category is **UNCONFIRMED** |
| Deadline | **Finished by 2027-01-01** | **Whole project finished by end of January 2027, including the display board and the presentation** |

Schedule (team lead, 2026-12-06): most of the work for both happens over **winter break**. HOSA comes first because it is due first.

## 3. Hardware (documented through 2026-12-06)
- Shield (team lead decision, 2026-12-06): **SOLID, GROUNDED.** This replaces the comb (slotted) shield built on 2026-11-11. The material, thickness, exact placement, and which shield each earlier test used remain unconfirmed (issue #52). A solid conductive sheet may attenuate the magnetic signal; the physics model's copper example is not a measurement of the team's shield.
- Firmware: `inputs/2026-10-17-firmware-MagPerfStep2.ino` (Step 2 logger: RP_SET 0x07, DIG_CONFIG 0x07 = MIN_FREQ 500 kHz + RESP_TIME 6144 cycles; reads RP_DATA and 16-bit L_DATA, samples at 100 Hz, logs DS18B20 temperature and a 60 bpm servo beat). The file emits `l_raw`, not 24-bit LHR data; whether later desktop-app `lhr_raw` values map to this field is unresolved. This file is not confirmed as the firmware used in any external-coil test.
- Tank capacitor: the 2026-10-30 logbook describes C4 as **330 pF** and proposes changing it to 150 pF for a frequency comparison. Whether the installed board still has 330 pF is unconfirmed; the actual tank frequency also depends on the coil inductance.
- Sensor: **TI LDC1101** inductance-to-digital converter on a MikroE LDC1101 Click board. Outputs **Rp** (parallel resistance) and **LHR** (high-resolution inductance) counts.
- Coil: a **large external coil** soldered to the Click's C4 pads, in **parallel** with the onboard coil (the board coil is not cut). The external coil is sized to 1/4 - 1/10 of the board coil's inductance.
- Clock: an **ESP32** supplies the 10 MHz clock and also drives the servo, so one clock times the beat.
- Readout dropped: AD8302 phase-shift readout (no safe US seller).
- Data: the supplied Step 2 firmware emits `t_us,rp_raw,l_raw,osc_ok,temp_c,servo_deg,beat_n,beat_t_us`. The Nov 3 DAQ note describes desktop exports as `timestamp_us,rp_raw,lhr_raw`; how `l_raw` maps to the reported `lhr_raw` field, and which firmware produced each dataset, are unconfirmed.

## 4. Phantom and flow model
- Saline phantom concentrations chosen on purpose: **0.45%** (blood), **0.35%** (muscle), **0.1%** (lung).
- Pulsatile loop (build plan 2026-12-04): syringe + **MG996R servo**, saline loop with **2 balloons** and a **Y bypass** acting as the fake clot.

## 5. Planned bench tests
- Tests **A-D** at **3 / 5 / 7 cm**, with the **shield on and off**, using **beat-synced averaging**.
- Agents' proposed run matrix (DERIVED and provisional; not mapped to Tests A-D): pulsing vs non-pulsing at 3 / 5 / 7 cm, with shield on/off at 3 cm only and shield off at 5 / 7 cm. See `deliverables/RESEARCH-QUESTION.md` and `competition/stem-fair-plan.md` sections 3.1-3.2; confirm the intended shield matrix with the team (NEEDS #18).
- Details per test: to be filled in from the research plan (in `inputs/`).

## 6. Data so far
**Onboard coil only (2026-10-24) - NOT comparable to external-coil data.** Hand-proximity sanity test:

| Run | Step | Rp | LHR |
|---|---|---|---|
| 1 | Baseline | 55650.0 | 382549.2 |
| 2 | Baseline | 55666.5 | 382548.3 |
| 3 | Hand 2 cm | 55235.0 | 382507.5 |
| 4 | Baseline | 55161.6 | 382567.1 |
| 5 | Hand 1 cm | 54872.1 | 382472.4 |
| 6 | Baseline | 55032.4 | 382559.2 |
| 7 | Hand touch | 53190.9 | 380203.9 |
| 8 | Baseline | 55936.1 | 382546.8 |

Takeaways from the reported fields: reported LHR baseline noise about 9 counts (stable); Rp baseline noise about 380 counts (drifts). Hand at 2 cm shifts reported LHR by about -50 (about 6 sigma); at 1 cm about -91 (about 10 sigma). Rp only responds clearly to touch. The reported LHR-like field is more proximity-sensitive, but its mapping to the supplied firmware's 16-bit L_DATA output remains unresolved.

**Onboard coil only (2026-10-30) - MEASURED summary in the logbook; raw CSV is not in the repo.** A saline-versus-distilled bag test reported similar Rp reductions (about 3-4%) for both liquids and no significant saline-specific Rp loss above drift. Saline produced about 2.3 times the LHR drop of distilled water; the entry attributes this provisionally to stronger capacitive coupling. Two ESP32 restarts and baseline drift (200-1200 codes between empty runs) limit interpretation. This does not establish a magnetic saline response.

On 2026-11-11, the logbook records a brine and baseline rerun after building the grounded comb shield, but gives no numerical result or raw data. The team lead's 2026-12-06 decision is a solid, grounded shield; do not treat the comb run as a test of that design.

External-coil data: none in the repo yet. Goes in `data/bench/`. The Oct 24 hand test, Oct 30 bag test, and Nov 11 brine rerun used the onboard coil per the logbook.

## 7. Open questions (agents: help answer these)
- HOSA event selection, division, membership, and registration are **UNCONFIRMED**. Florida HOSA lists Research Poster and Medical Innovation for 2026-27; confirm the team's choice and whether its bench/phantom work fits the event with the advisor.
- The STEM fair, ISEF-affiliated status, category, forms, approvals, display rules, and deadlines are **UNCONFIRMED**. `competition/stem-fair.md` records the 2027 ISEF baseline only; obtain the actual fair's rules from the advisor/SRC before further experimentation or display.
- Exact research question and hypothesis wording: proposed in `deliverables/RESEARCH-QUESTION.md` (H1 detection, H2 depth, H3 mechanism, H4 shield); final after Agent 5 review. Team's original wording still UNDOCUMENTED (NEEDS #2).
- External-coil noise floor (Test 0, continuous time series) and a positive control (Test 0b): decide whether pulsing-vs-non-pulsing detection is testable at all.
- Phantom geometry: which segment is under the coil and where the clamp sits (NEEDS #10).
- Actual installed C4 value, sensor register settings, and external-coil tank frequency (the Oct 30 logbook describes C4 as 330 pF; installed value and coil inductance are unconfirmed).
- Expected size of the signal change for a blocked vs open vessel at 3 / 5 / 7 cm. Is it above the noise floor?
  - Model estimate (#24, `research/analysis/signal-estimate.md`, SIMULATED): the current fixed-Q model estimates a best-case balloon-in-air per-beat Rp change of about 5-15 ppm at 3 cm for 2-6 MHz scenarios. The onboard-coil Rp baseline spread is about 6,800 ppm and includes between-reading drift; it is not a measured per-beat noise floor, so this comparison does not establish detectability. The reported hand-test LHR response is most likely capacitive coupling, though its firmware field mapping is unresolved. Needed next: external-coil noise floor, a distilled-water control, a motion-only control, and measurement/characterization of the selected solid grounded shield.
- Real external coil size, turns, Q and tank (sensor) frequency.
- What has been published on inductive / magnetic induction / bioimpedance sensing of blood flow, PE detection, or clot detection?

## 8. Safety and ethics
- Bench and phantom work only. **No human or animal testing** without the fair's required approvals (ISEF-style rules need SRC/IRB pre-approval for human subjects).
- Vascera is a research prototype. Never describe it as a diagnostic device.
