# MagPerf - STEM fair track: research + ML plan

Issue #45. Author: p3-claude (Agent 5, scientific validation). Date: 2026-12-06.
Status: **plan, no measured data yet.** Every number below is a design choice, a DERIVED calculation, or comes from a SIMULATED model. Nothing here is a MagPerf result.

Labels: **MEASURED** (MagPerf bench), **SIMULATED**, **DERIVED** (our own calculation), **UNDOCUMENTED** (only the team knows), **UNCONFIRMED** (fair rule not yet checked, see #23).

## 0. How this file fits with the HOSA track (no duplication)

| Topic | Source of truth (do not copy here) | What this file adds for the STEM fair |
|---|---|---|
| Research question, hypotheses H1-H4, controls, Tests 0/0b/1-4 | `deliverables/RESEARCH-QUESTION.md` (PR #42, Phase 2, not merged yet; if its wording changes, this file follows it) | The ML question (H5), the run matrix, and the fair-board story |
| Physics signal estimate (SIMULATED) | `research/analysis/signal-estimate.md` (#24/#25, merged) | Uses its prediction as the pre-stated expectation |
| Bench analysis + classifier code | `research/analysis/bench_analysis.py`, `benchlib.py` (#22, PR #39) | Required changes so the classifier result is defensible |
| Literature | `deliverables/` Phase 3 (PR #38) | Nothing new; the board cites the same verified sources |
| Fair rules, forms, deadlines | `competition/stem-fair.md` (#23, not written yet) | Only the safety/approval assumptions this plan depends on |

PROJECT.md section 2: HOSA is data-focused and comes first. The STEM fair is research-focused and owns the ML work. **The STEM fair stands or falls on real bench data from the external coil.** Simulated data only tests the code.

## 1. Plain-language summary (for judges)

- We built a coil sensor and a fake blood vessel (salt water pumped in beats). We ask: can the sensor see each "heartbeat" of the salt water, and tell a pulsing tube from a blocked (non-pulsing) one?
- The physics says the signal is tiny and shrinks very fast with distance. So we measure **how far** it works, not just "does it work".
- Then we ask a machine-learning question: from only a few seconds of sensor data, can a computer tell pulsing from non-pulsing **on runs it has never seen**? We compare it with a simple rule (is the beat bigger than the noise?). If the simple rule is just as good, we say so.
- Built-in checks stop us from fooling ourselves: a known moving target proves the system can find a beat (positive control), distilled water and an air-filled balloon show whether the signal is really magnetic induction, and shuffled labels show what "chance" looks like.
- This is bench work on a salt-water phantom. MagPerf is not a diagnostic device.

## 2. Research question and hypotheses for the fair

**Primary question (same as HOSA, from PR #42):** In a pulsatile saline phantom, can an LDC1101 inductive sensor with an external coil detect the per-beat pulsatile volume change, distinguish a pulsing segment from a non-pulsing segment (downstream of the clamp), and how does this change with distance from coil face to vessel center (3, 5, 7 cm)?

H1-H4 (detection, depth, mechanism, shield) are defined in PR #42 and are not repeated. Primary endpoint there: Rp beat-frequency amplitude.

**STEM-fair ML question (new, H5):** Using only short windows (5 beats) of Rp/LHR data, can a classifier separate pulsing from non-pulsing segments on held-out runs, and does it do better than a one-feature threshold on the beat amplitude?

| | Statement |
|---|---|
| H5 null | Held-out ROC AUC of the classifier is 0.5 (chance), **or** it is not higher than the threshold rule |
| H5 alternative | AUC > 0.5 (permutation test, p < 0.05) at a given distance, and the 95% CI of (classifier AUC minus threshold AUC) excludes 0 |
| Unit of analysis | The **run** (each run gets one score: the mean of its window scores). Windows inside a run are not independent |
| Report per distance | 3, 5 and 7 cm separately. Pooling distances would let a strong 3 cm result hide failure at 7 cm |

**Prediction, stated before data (from #25, SIMULATED):** best case about 25 ppm Rp per beat at 3 cm, under 3 ppm at 5-7 cm, against an onboard-coil Rp noise of about 6,800 ppm (MEASURED, onboard coil, not comparable to the external coil). So we predict H5 will be near chance at 5 and 7 cm, and possibly at 3 cm, **unless** the external coil is far quieter or the signal is capacitive. A "no" at a measured depth, with the positive control passing, is a valid result.

## 3. Experimental design

### 3.1 Tests (mapping to the team's Tests A-D)
The team's Tests A-D are UNDOCUMENTED (NEEDS #2). Until the research plan arrives, this plan uses the Test 0-4 sequence from PR #42 section 6. When A-D are known, map them in this table; do not rename the team's tests.

| PR #42 test | Purpose | Needed for ML? |
|---|---|---|
| Test 0: noise floor (continuous log, pump off then on) | Decides if H1/H5 are testable; gives the noise used in the power calculation | Yes: also the "null" data for checking false alarms |
| Test 0b: positive control (known target moved by the servo) | Proves the pipeline can find a beat | Yes: the classifier must succeed here, or the pipeline is broken |
| Test 1: static saline at 3/5/7 cm | DC response and depth curve | No (no beat) |
| Test 2: pulsing vs non-pulsing, 3/5/7 cm | H1, H2, **H5 main data** | Yes |
| Test 3: distilled water, air-pulsed balloon | H3 mechanism | Yes: classifier trained on saline, tested on these, shows what it is really detecting |
| Test 4: shield on/off at 3 cm | H4 | Yes: shield as a feature or a split |

### 3.2 Run matrix for Test 2 (DERIVED)
- Cells: 2 states (pulsing, non-pulsing) x 3 distances x 2 shield states = 12 cells.
- Runs per cell: set by the power analysis in PR #39 (`SIMULATED-bench-power.csv`, two-sided t-test, power 0.8): Hedges g 0.8 needs 26 runs per group; g 1.2 needs 12; g 2.0 needs 6. The real effect size is unknown until a pilot.
- **Plan:** pilot of 4 runs per cell at 3 cm only (16 runs, shield on/off). Compute g from the pilot, then fix n per cell before the main runs and write it in `data/bench/RUNS.md` **before** collecting them (pre-registration in the repo).
- Example budget if n = 6 per cell: 72 runs. At about 3 min logging + 2 min reset each, about 6 hours of bench time over several sessions (DERIVED; real time per run is UNDOCUMENTED).

### 3.3 Rules that make the data trustworthy
1. **Pump runs in both states.** The non-pulsing state is "pump on, clamp upstream of the measured segment" (PR #42). Otherwise the classifier could learn servo electrical noise instead of fluid pulsing.
2. **Alternate or randomize order** within a session (e.g. P, N, N, P, ...). Never all pulsing runs first: drift would then predict the label.
3. **Every session contains both states at every distance it covers.** Then a whole session can be held out (section 4.3).
4. **Blind the labels at analysis time where possible:** one member records the state in `RUNS.md`; the analysis reads labels only after features are computed.
5. **Record per run:** date, session ID, distance (coil face to vessel center), shield, fluid, temperature, pump rate, clamp position, file name. File names follow the PR #39 pattern, e.g. `2027-01-10-test-2-5cm-shield-on-open-r2.csv` (UNCONFIRMED until the real tests are named).
6. **Sample rate:** check the 50/60 Hz mains alias warning from `benchlib.mains_alias_warnings` before the first real run; pick a rate where the alias is outside 0.5-5 Hz.

## 4. ML pipeline (built on PR #39)

### 4.1 Steps (already in `bench_analysis.py` / `benchlib.py`)
1. Load CSV, resample to an even clock.
2. Noise and drift: std, drift per minute, Allan deviation (on raw minus beat template).
3. Detrend (0.3 Hz high-pass); beat rate from `--beat-hz` (the servo set rate), not from the FFT, so a missing signal cannot fake a beat rate.
4. Lock-in amplitude at the beat rate; noise from off-beat lock-in frequencies (`lockin_noise`).
5. Beat-synced average waveform.
6. Window features (5 beats per window) and three classifiers (logistic regression, random forest, SVM) with `StratifiedGroupKFold` grouped by run.
7. Metrics: accuracy, sensitivity, specificity, ROC AUC; power table.

### 4.2 Changes needed before the ML result goes on a board (Agent 5 requirements)
These are follow-up code changes for the analysis owner (Agent 3 / p2-claude). They do not block PR #39.

| # | Change | Why (plain words) |
|---|---|---|
| M1 | **Remove `distance_cm` and absolute amplitude scale from the main model**; fit one model per distance, or use amplitude divided by that run's own noise (SNR) | Distance is given to the model as a known fact. In a real use there is no known distance and no "open" reference. Per-distance models answer the depth question directly |
| M2 | **Baseline: one-feature threshold rule** (Rp beat SNR > 3), scored with the same cross-validation | If a simple rule matches the ML models, ML adds nothing, and we must say so |
| M3 | **Run-level scoring**: average window scores per run, report run-level AUC with a bootstrap CI that resamples **runs** | Window-level accuracy counts the same run many times and looks better than it is |
| M4 | **Permutation test**: shuffle labels between runs (not windows) 1,000 times, rerun the full CV, report p = share of shuffles with AUC >= real AUC | Shows what chance looks like with this small n |
| M5 | **Leave-one-session-out CV** as a second split | Grouping by run stops window leakage but not session leakage (same day, same drift, same setup) |
| M6 | **Transfer tests**: train on saline Test 2, score Test 3 runs (distilled, air) and Test 0 (no phantom) | If the model also "detects" pulsing in distilled water or air, it learned motion or capacitance, not induction (H3) |
| M7 | **Positive-control gate**: the pipeline must detect Test 0b before any Test 2 result is reported | Separates "no signal" from "broken pipeline" |
| M8 | **Feature-importance check** (permutation importance on held-out folds) | Judges will ask "what did the model use?" If it uses noise features more than beat amplitude, that is a red flag for drift leakage |
| M9 | **Freeze the pipeline** (git tag) before running it on the main real dataset; any later change is reported as exploratory | Stops tuning the analysis until it gives the answer we want |

### 4.3 Metrics to report (per distance, run level)
- AUC with 95% bootstrap CI (resampling runs); permutation p-value.
- Sensitivity and specificity at a threshold chosen **inside** the training folds (never on the test fold), with Wilson 95% CIs.
- Threshold-rule AUC and the difference (classifier minus rule) with 95% CI.
- The number of runs and sessions behind every number.
- Definition used on the board: positive class = **non-pulsing** segment (the "blocked" state). Say "non-pulsing", not "clot": the sensor sees missing pulsation, not clot material (PR #42).

### 4.4 What simulated data may and may not do
- May: test that the code runs, check the CV split has no leakage, check the permutation test gives about AUC 0.5 on shuffled labels, show judges how the pipeline works (stamped SIMULATED).
- May not: appear as a result, set the n per cell, or be mixed with real runs in any model. `find_runs` already keeps them apart.

## 5. Fair-board story (outline)

1. **Problem:** PE motivation (verified burden numbers from Phase 7, PR #44).
2. **Question and hypotheses:** H1-H4 (PR #42) + H5.
3. **Physics prediction:** #25 depth curve (SIMULATED, labeled).
4. **Methods:** phantom, sensor, controls (positive control, distilled water, air, shield), run matrix, pre-registered n.
5. **Results:** depth curve of measured Rp/LHR beat amplitude vs noise floor; ROC per distance; threshold vs ML; permutation null; transfer-test table.
6. **Mechanism:** what the controls say (induction vs capacitive vs motion).
7. **Limitations:** phantom only, known geometry, small n, volume not flow, no diagnostic claim.
8. **Next steps:** better coil (Q, size, frequency), limb-depth phantom, approvals before any human work.

## 6. Safety and approvals (UNCONFIRMED until #23 is done)
- Bench and saline phantom only; no human or animal subjects, no human tissue. Under typical ISEF-style rules this usually avoids human-subject (IRB) and vertebrate-animal review, but the exact forms and any SRC review for the electrical device are **UNCONFIRMED**: check against the fair's actual rules in #23.
- Low-voltage USB/ESP32 electronics; servo pinch points. Note saline near electronics in the risk assessment.
- MagPerf is a research prototype, not a diagnostic device.

## 7. What is missing (blocks the fair track)
| Need | Where tracked |
|---|---|
| Team's Tests A-D and research plan | NEEDS #2 |
| External coil noise floor (Test 0) | NEEDS #3 |
| Board constants (f_CLKIN, tank cap, RP range), register settings, tank frequency | NEEDS #4, #6, #7, #9 |
| Shield design (solid vs slotted, grounded) | NEEDS #8 |
| Phantom geometry: which segment is under the coil, clamp position | Added as a NEEDS row in PR #42 (number not final) |
| Which STEM fair, rules, deadlines | NEEDS #5, issue #23 |
| Pipeline changes M1-M9 | follow-up issue for Agent 3 |

## 8. Judge questions this plan prepares for
- *"Isn't the model just memorizing each run?"* No: whole runs (and whole sessions) are held out.
- *"How do you know it isn't the motor?"* The pump runs in both states; Test 0 and the air-balloon control measure motor and motion effects.
- *"Is it really magnetic?"* Only if the signal tracks conductivity (saline vs distilled) and survives the slotted shield (H3, H4).
- *"Why use ML if a threshold works?"* We test that directly (M2) and report whichever is honest.
- *"Does it detect clots?"* No. It detects whether a segment is pulsing. It does not measure flow or see clot material.
