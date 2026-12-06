# PROJECT.md - MagPerf (living project brief)

Single source of truth for the project. Agents keep this file current as new info lands in `inputs/`.
Mark anything not yet confirmed by the team as **(unconfirmed)**.

## 1. What MagPerf is
A magnetic-coil pad for **early warning of pulmonary embolism (PE)**. An inductive sensor reads changes in a coil's electrical properties (Rp and LHR) as blood-like fluid flow under the coil changes. A clot that blocks flow should change the signal.

**Research question (Phase 2, proposed, see `deliverables/RESEARCH-QUESTION.md`):** In a pulsatile saline flow phantom, can a low-cost inductive sensor (LDC1101 + external coil) detect the per-beat pulsatile volume change of blood-conductivity saline and distinguish a pulsing segment from a non-pulsing (occluded, downstream of the clamp) segment, and how does this change with distance from coil face to vessel center (3/5/7 cm)? Primary endpoint: Rp beat-frequency amplitude. The sensor measures volume change per beat, not flow speed. PE is kept as the motivating problem only; physics makes PE detection through the chest implausible for this prototype. Long-term direction: non-contact, plethysmography-like monitoring of limb (peripheral) blood volume pulses, where impedance plethysmography has a published DVT track record.

## 2. Competitions (two tracks, same project)
Team lead's words (2026-12-06): "HOSA is more data focused, can be more as in data can be made ... STEM is more research based with the ML stuff."

| | **HOSA** (research poster) | **STEM / science fair** |
|---|---|---|
| Focus | **Data.** Datasets, numbers, charts, demographics, clinical relevance. The full plan is GOAL.md. | **Research + ML.** Scientific method, experiments, and the machine-learning / modeling work. |
| Data | Public datasets AND data the team generates itself (simulations, physics models, modeled scenarios, bench measurements, surveys). Generated data is allowed and encouraged here, but every generated dataset is labeled SIMULATED / MODELED / PROJECTED with how it was made, and is never presented as real patient or clinical measurements. | Real bench measurements from the MagPerf prototype are the core; ML models (signal processing, clot vs no-clot classification, prediction) trained and validated on them, with simulated data only for testing pipelines. |
| Output | HOSA research poster (PPTX + PDF) + research package in `deliverables/` | Fair board/paper + ML analysis in `research/analysis/`; requirements in `competition/stem-fair.md` |
| Event | **HOSA Research Poster** | **Biomedical Engineering** category |
| Deadline | **Finished by 2027-01-01** | **Whole project finished by end of January 2027, including the display board and the presentation** |

Schedule (team lead, 2026-12-06): most of the work for both happens over **winter break**. HOSA comes first because it is due first.

## 3. Hardware (as of 2026-12-04)
- Shield (team lead decision, 2026-12-06): **SOLID, GROUNDED.** This replaces the comb (slotted) shield in the 2026-11-11 logbook entry. p3 agents are confirming with Member A which shield each existing test used (issue #52). Agents: model and report what a solid grounded sheet does to the eddy-current signal at the real coil frequency (sheet material and thickness vs skin depth), and flag it clearly if it would block the signal.
- Firmware: `inputs/2026-10-17-firmware-MagPerfStep2.ino` (Step 2 logger: RP_SET 0x07, DIG_CONFIG 0x07 = MIN_FREQ 500 kHz + RESP_TIME 6144 cycles, reads RP_DATA and L_DATA (16-bit), 100 Hz, DS18B20 temperature, 60 bpm servo beat). Later firmware may differ.
- Sensor: **TI LDC1101** inductance-to-digital converter on a MikroE LDC1101 Click board. Outputs **Rp** (parallel resistance) and **LHR** (high-resolution inductance) counts.
- Coil: a **large external coil** soldered to the Click's C4 pads, in **parallel** with the onboard coil (the board coil is not cut). The external coil is sized to 1/4 - 1/10 of the board coil's inductance.
- Clock: an **ESP32** supplies the 10 MHz clock and also drives the servo, so one clock times the beat.
- Readout dropped: AD8302 phase-shift readout (no safe US seller).
- Data: serial CSV `timestamp_us,rp_raw,lhr_raw`. A desktop DAQ app streams and exports it (not in this repo).

## 4. Phantom and flow model
- Saline phantom concentrations chosen on purpose: **0.45%** (blood), **0.35%** (muscle), **0.1%** (lung).
- Pulsatile loop (build plan 2026-12-04): syringe + **MG996R servo**, saline loop with **2 balloons** and a **Y bypass** acting as the fake clot.

## 5. Planned bench tests
- Tests **A-D** at **3 / 5 / 7 cm**, with the **shield on and off**, using **beat-synced averaging**.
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

Takeaways: LHR baseline noise about 9 counts (stable); Rp baseline noise about 380 counts (drifts). Hand at 2 cm shifts LHR by about -50 (about 6 sigma); at 1 cm about -91 (about 10 sigma). Rp only responds clearly to touch. So **LHR is the sensitive channel**, Rp is weak.

External-coil data: none in the repo yet. Goes in `data/bench/`.

## 7. Open questions (agents: help answer these)
- Which HOSA event, and which STEM fair (rules, forms, deadlines)?
- Exact research question and hypothesis wording: proposed in `deliverables/RESEARCH-QUESTION.md` (H1 detection, H2 depth, H3 mechanism, H4 shield); final after Agent 5 review. Team's original wording still UNDOCUMENTED (NEEDS #2).
- External-coil noise floor (Test 0, continuous time series) and a positive control (Test 0b): decide whether pulsing-vs-non-pulsing detection is testable at all.
- Phantom geometry: which segment is under the coil and where the clamp sits (NEEDS #10).
- Real board constants (f_CLKIN, sensor capacitor, RP range settings).
- Expected size of the signal change for a blocked vs open vessel at 3 / 5 / 7 cm. Is it above the noise floor?
  - Model estimate (#24, `research/analysis/signal-estimate.md`, SIMULATED): the eddy-current per-beat Rp change is about 25 ppm at 3 cm and under 3 ppm at 5-7 cm (best case). The onboard-coil Rp noise is about 6,800 ppm, so a true inductive signal is likely too small unless the external coil is far quieter. The hand-test LHR response is most likely capacitive coupling. Needed next: external-coil noise floor, a distilled-water control, a motion-only control, and the real shield design (solid vs slotted).
- Real external coil size, turns, Q and tank (sensor) frequency.
- What has been published on inductive / magnetic induction / bioimpedance sensing of blood flow, PE detection, or clot detection?

## 8. Safety and ethics
- Bench and phantom work only. **No human or animal testing** without the fair's required approvals (ISEF-style rules need SRC/IRB pre-approval for human subjects).
- MagPerf is a research prototype. Never describe it as a diagnostic device.
