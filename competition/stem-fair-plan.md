# Vascera - STEM fair track: research + ML plan

Issue #45. Author: p3-claude (Agent 5, scientific validation). Date: 2026-12-06 (revised after review round 1, same day).
Status: **plan, no measured data yet.** Every number below is a design choice, a DERIVED calculation, or comes from a SIMULATED model. Nothing here is a Vascera result.

Labels: **MEASURED** (Vascera bench), **SIMULATED**, **DERIVED** (our own calculation), **UNDOCUMENTED** (only the team knows), **UNCONFIRMED** (fair rule not yet checked, see #23), **TO VERIFY** (needs a cited source before it goes on a board).

## 0. How this file fits with the HOSA track (no duplication)

| Topic | Source of truth (do not copy here) | What this file adds for the STEM fair |
|---|---|---|
| Research question, hypotheses H1-H4, controls, Tests 0/0b/1-4 | `deliverables/RESEARCH-QUESTION.md` (Phase 2, merged; if its wording changes, this file follows it) | The ML question (H5a/H5b), the run matrix, pass/fail rules for the controls, and the fair-board story |
| Physics signal estimate (SIMULATED) | `research/analysis/signal-estimate.md` (#24/#25, merged) | Uses its prediction as the pre-stated expectation |
| Physics models M1-M5 (SIMULATED) | PR #48 (Phase 6, under review) | Uses its upstream/downstream sign prediction (section 3.3 rule 7). **M1-M5 are physics-model IDs; pipeline changes in this file are C1-C9** |
| Bench analysis + classifier code | `research/analysis/bench_analysis.py`, `benchlib.py` (#22, merged in #39) | Required changes C1-C9 so the classifier result is defensible |
| Literature | `deliverables/` Phase 3 (PR #38) | Nothing new; the board cites the same verified sources |
| Fair rules, forms, deadlines | `competition/stem-fair.md` (#23, not written yet) | Only the safety/approval assumptions this plan depends on |

PROJECT.md section 2: HOSA is data-focused and comes first. The STEM fair is research-focused and owns the ML work. **The STEM fair stands or falls on real bench data from the external coil.** Simulated data only tests the code.

## 1. Plain-language summary (for judges)

- We built a coil sensor and a fake blood vessel (salt water pumped in beats). We ask: can the sensor see each "heartbeat" of the salt water, and tell a pulsing tube from a blocked (non-pulsing) one?
- The physics says the signal is tiny and shrinks very fast with distance. So we measure **how far** it works, not just "does it work".
- Then we ask a machine-learning question: from only a few seconds of sensor data, can a computer tell pulsing from non-pulsing **on runs it has never seen**? We also compare it with a simple rule (is the beat bigger than the noise?). If the simple rule is just as good, we say so.
- Built-in checks stop us from fooling ourselves: a known moving target proves the system can find a beat (positive control); distilled water tests whether salt (conductivity) matters; an air-filled balloon tests whether plain motion makes a signal; shuffled labels show what "chance" looks like.
- This is bench work on a salt-water phantom. Vascera is not a diagnostic device.

## 2. Research question and hypotheses for the fair

**Primary question (same as HOSA, `deliverables/RESEARCH-QUESTION.md`):** In a pulsatile saline phantom, can an LDC1101 inductive sensor with an external coil detect the per-beat pulsatile volume change, distinguish a pulsing segment from a non-pulsing segment (downstream of the clamp), and how does this change with distance from coil face to vessel center (3, 5, 7 cm)?

H1-H4 (detection, depth, mechanism, shield) are defined in `RESEARCH-QUESTION.md` and are not repeated. Primary endpoint there: Rp beat-frequency amplitude.

**Why Rp should respond to saline at all (mechanism, cited).** A coil's alternating field induces eddy currents in a conductive material; the energy they absorb shows up as a loss, so the coil's parallel resistance Rp drops, and in the weak-coupling limit the effect scales with conductivity (Griffiths 2001, doi:10.1088/0957-0233/12/8/319, verified with `research.py doi`). Blood and blood-like saline are conductive at MHz frequencies (Gabriel et al. 1996, doi:10.1088/0031-9155/41/11/002, verified). Water near a coil also adds stray capacitance, which can change the sensor reading without any magnetic induction (Mahdavi and Rosell-Ferrer 2013, doi:10.1088/1742-6596/434/1/012085, verified). This is why the controls in section 3.4 are needed. **Assumption, not shown yet:** that the LDC1101's Rp/LHR readings with **our** external coil follow this behaviour at a measurable size. That is exactly what Tests 0b-3 check.

**STEM-fair ML question (new, H5):** Using only short windows (5 beats) of Rp/LHR data, can a classifier separate pulsing from non-pulsing segments on held-out runs? Secondary: does it do better than a one-feature threshold on the beat amplitude?

| | H5a (primary) | H5b (secondary) |
|---|---|---|
| Null | Held-out run-level ROC AUC of the **primary model** = 0.5 (chance) | Primary-model AUC is not higher than the threshold-rule AUC |
| Alternative | AUC > 0.5 | Primary-model AUC > threshold-rule AUC |
| Test | Within-session permutation test (C4), one-sided, at each distance; **Holm correction across the 3 distances** (family alpha 0.05) | Paired difference of AUCs on the same held-out runs, 95% stratified bootstrap CI (C3); descriptive |
| Power | Sized in section 3.2 for 3 cm only | **Almost none at this n.** With about 6 runs per class, if the beat is detectable at all, both AUCs will sit near 1, so the CI of the difference cannot exclude 0. "ML adds nothing" is the **expected** H5b result, not a finding |

- **Primary model (pre-specified, one only):** logistic regression on two per-window features, Rp beat SNR and LHR beat SNR (lock-in amplitude divided by that window's off-beat lock-in noise). Chosen because it is the easiest to explain: it learns one weight per feature.
- **Exploratory only:** random forest and SVM. Reported in a separate table marked EXPLORATORY, no p-values used for conclusions.
- **Threshold rule (baseline for H5b):** score = **minus** Rp beat SNR, because the positive class is non-pulsing (low beat = positive). Using +SNR would flip the AUC to 1 - AUC. The direction is pre-registered, together with the coil-segment rule in section 3.3 rule 7.
- **Unit of analysis:** the **run** (each run gets one score: the mean of its window scores). Windows inside a run are not independent.
- **Report per distance:** 3, 5 and 7 cm separately. Pooling distances would let a strong 3 cm result hide failure at 7 cm.

**Prediction, stated before data (SIMULATED).** The current fixed-Q model estimates about 5-15 ppm Rp per beat at 3 cm and under 2 ppm at 5-7 cm across the 2-6 MHz scenarios. The only measured comparison is the **onboard** coil's roughly 6,800 ppm between-baseline spread, which includes drift; it is not a within-run noise estimate and cannot predict classifier performance or a beat-level detection threshold. External-coil time-series noise is UNDOCUMENTED. Test 0 must measure that noise before H5a performance can be predicted. The model predicts a decreasing signal with distance, but not whether a signal is detectable at any tested depth. A "no" at a measured depth, with the positive control passing, remains a valid result.

## 3. Experimental design

### 3.1 Tests (mapping to the team's Tests A-D)
The team's Tests A-D are UNDOCUMENTED (NEEDS #2). Until the research plan arrives, this plan uses the Test 0-4 sequence from `RESEARCH-QUESTION.md` section 6. When A-D are known, map them in this table; do not rename the team's tests.

| Test | Purpose | Needed for ML? |
|---|---|---|
| Test 0: noise floor (continuous log, pump off then on) | Decides if H1/H5 are testable; gives the noise used to set the Test 0b target size | Yes: also the "null" data for checking false alarms |
| Test 0b: positive control (known target moved by the servo) | Proves the pipeline can find a beat; pass/fail rule in section 3.4 | Yes: gate for every Test 2 result (C7) |
| Test 1: static saline at 3/5/7 cm | DC response and depth curve | No (no beat) |
| Test 2: pulsing vs non-pulsing | H1, H2, **H5 main data** | Yes |
| Test 3a: distilled water, 3b: air-pulsed balloon | H3 mechanism; each control has its own inference (section 3.4) | Yes: transfer tests (C6) |
| Test 4: shield characterization on/off at 3 cm | H4; not a capacitive-only control | Yes: shield as a logged split |

### 3.2 Run matrix and sample size for Test 2 (DERIVED)
- **Cells (8):** 3 cm x 2 states (pulsing, non-pulsing) x 2 shield states (on, off) = 4 cells; plus 5 cm and 7 cm x 2 states x shield **off** = 4 cells. Shield-on runs at 5/7 cm are provisionally dropped to limit the budget, not because their signal attenuation is known: the selected solid shield's material and thickness are undocumented, and its magnetic attenuation is being checked (NEEDS #8, issue #52). The 3 cm shield comparison is also not a capacitive-only test.
- **Pilot:** 4 runs per cell at 3 cm only (2 states x 2 shield x 4 = 16 runs). **Pilot runs are excluded from the confirmatory analysis.**
- **Sizing n from the pilot (conservative).** Hedges g from 4 vs 4 runs is very noisy: at g = 1.2 the 95% CI is about -0.3 to 2.7 (SE about 0.77, from p2-claude review). Sizing from the point estimate would leave the main study underpowered more than half the time. Rule: compute g from the shield-off pilot cells, take the **lower bound of its 80% CI**, and read n per group from the power table in `research/analysis/results/SIMULATED-bench-power.csv` (two-sided, alpha 0.05, power 0.8: g 0.8 needs 26, g 1.2 needs 12, g 2.0 needs 6), capped by the bench budget (UNDOCUMENTED; ask the team). If the lower bound is at or below 0, run the budget cap and report 3 cm as **underpowered / descriptive**.
- **5 and 7 cm are not powered tests.** A 3 cm pilot cannot size 5/7 cm, where #25 predicts a signal about 10x smaller. They are run with the same n as 3 cm and reported as a **depth curve**, with a null result expected.
- **Write n in `data/bench/RUNS.md` before the main runs** (pre-registration in the repo).
- **Example budget if n = 6:** 8 cells x 6 = 48 runs. At about 3 min logging + 2 min reset each, about 4 hours of bench time over several sessions (DERIVED; real time per run is UNDOCUMENTED).
- **Small-n note for judges:** 6 vs 6 runs allow only C(12,6) = 924 distinct labelings, so the smallest possible permutation p is about 0.001. That is enough for alpha 0.05 after Holm.

### 3.3 Rules that make the data trustworthy
1. **Pump runs in both states.** The non-pulsing state is "pump on, clamp upstream of the measured segment" (`RESEARCH-QUESTION.md`). Otherwise the classifier could learn servo electrical noise instead of fluid pulsing.
2. **Alternate or randomize order** within a session (e.g. P, N, N, P, ...). Never all pulsing runs first: drift would then predict the label.
3. **Every session contains both states at every distance it covers.** Then a whole session can be held out (C5) and labels can be shuffled within a session (C4).
4. **Blind the labels at analysis time where possible:** one member records the state in `RUNS.md`; the analysis reads labels only after features are computed.
5. **Record per run:** date, session ID, distance (coil face to vessel center), shield, fluid, temperature, pump rate, clamp position, coil segment, file name. File names follow the #39 pattern, e.g. `2027-01-10-test-2-5cm-shield-off-open-r2.csv` (UNCONFIRMED until the real tests are named).
6. **Sample rate:** check the 50/60 Hz mains alias warning from `benchlib.mains_alias_warnings` before the first real run; pick a rate where the alias is outside 0.5-5 Hz.
7. **Coil segment and expected sign (pre-registered).** PR #48 (SIMULATED) predicts that a block **lowers** the pulse downstream of the clamp but **raises** it upstream. The threshold direction in section 2 (minus SNR) is correct only if the coil sits over the **downstream** segment. Before the main runs, write in `RUNS.md`: which segment is under the coil, and the expected sign (non-pulsing state has lower beat amplitude). If the coil turns out to be over the upstream segment, that is the secondary "upstream-of-clamp" condition, not H5 data.

### 3.4 Control pass/fail rules (fixed before any real data)
All thresholds below are written in `RUNS.md` **before** the first Test 0b / Test 3 run. Changing them later makes the result EXPLORATORY.

**Positive control (Test 0b) gate.**
The pass/fail rule below is fixed and does **not** depend on which distance or servo rate is chosen. The same text is frozen in `data/bench/RUNS.md` ("Pre-registered rules"); if the two ever differ, `RUNS.md` wins and the difference is a bug to fix before data.
- **Target (fixed):** a conductive **metal** disc (e.g. aluminium) moved by the servo. A metal target changes both Rp (eddy loss) and LHR (inductance) strongly, so both channels can be gated. A saline bag is **not** a positive control: that is Test 2, and its LHR eddy part is about 1e-4 counts (`signal-estimate.md` item 6), so it could never pass an LHR gate.
- **Setup guidance (not part of pass/fail):** record target size, distance and servo rate before the run. Pick them so the predicted beat is well above the Test 0 noise (aim for about 10x). This only helps the gate pass; it never changes the gate.
- **Run definition:** each Test 0b run records **at least 30 servo beats** at the set rate. A run with fewer beats is invalid and is repeated (not counted as a fail).
- **Pass** for one run only if **all four** hold:
  - (a) **Rp:** lock-in beat SNR >= 5 (lock-in amplitude at the servo rate / off-beat lock-in noise, `lockin_noise`).
  - (b) **LHR:** lock-in beat SNR >= 5, computed the same way.
  - (c) **Beat frequency:** on both channels, the FFT peak in 0.3-5 Hz is within max(one FFT bin, 2%) of the servo set rate.
  - (d) **Repeating waveform (exact metric):** split the run into its first and second halves (at least 15 beats each); the Pearson correlation between the two halves' Rp beat-synced average waveforms is r >= 0.8. The figure is saved, but the number decides, not the eye.
- **Session gate:** 3 runs at the **start** of the session; all 3 must pass. 1 run at the **end** of the session.
- **Drift guard:** if the start passes and the end run fails, Test 2 runs from that session are flagged "setup drift" and analysed separately. A failure is reported as "setup or pipeline failure", never as "no signal from saline".

**Mechanism controls (Test 3) - each reported separately, never combined.**
Feature for all: run-level Rp beat amplitude (primary) and LHR beat amplitude (secondary), plus the H5 primary-model score (C6). Expected sign written before data:

| Control | What it changes vs saline | Expected if the signal is magnetic induction | Expected if capacitive (permittivity) | Expected if mechanical motion | Inference allowed |
|---|---|---|---|---|---|
| **3a Distilled water** (same tube, same pump) | Removes most conductivity; permittivity stays close to saline (water's relative permittivity is 78.30 at 25 C and 80.10 at 20 C, Malmberg and Maryott 1956, DOI 10.6028/jres.056.001, verified) | Rp beat amplitude falls to near 0 (saline >> distilled, Welch test as in H3) | Little change (distilled about equal to saline) | Little change | **Conductivity response** if saline >> distilled; **not conductivity-driven** if similar; **inconclusive** if the CI of the ratio spans both |
| **3b Air-pulsed balloon** | Removes conductive fluid and most permittivity; keeps the moving balloon wall and servo motion | Near 0 | Near 0 (small) | Beat present at a size similar to saline | **Motion artefact present** if the air beat is detectable (SNR >= 3) and not much smaller than saline; **motion small** if not detectable; **inconclusive** otherwise |

- Conductivity of the team's distilled water is UNDOCUMENTED; measure it with a conductivity meter if one is available, and record it.
- Saline >> distilled with the air control near noise supports a conductivity-dependent, motion-limited signal, which is consistent with induction but does not prove it. Report Test 4 separately as shield characterization: if a conductive metal shield is in the signal path, it can attenuate both magnetic and capacitive responses, so a signal falling toward noise does not identify which path changed. Apply the modeled attenuation only after recording the shield's material, thickness, placement, and grounding. Each control alone supports only its own row.

## 4. ML pipeline (built on #39)

### 4.1 Steps (already in `bench_analysis.py` / `benchlib.py`)
1. Load CSV, resample to an even clock.
2. Noise and drift: std, drift per minute, Allan deviation (on raw minus beat template).
3. Detrend (0.3 Hz high-pass); beat rate from `--beat-hz` (the servo set rate), not from the FFT, so a missing signal cannot fake a beat rate.
4. Lock-in amplitude at the beat rate; noise from off-beat lock-in frequencies (`lockin_noise`).
5. Beat-synced average waveform.
6. Window features (5 beats per window) and three classifiers (logistic regression, random forest, SVM) with `StratifiedGroupKFold` grouped by run.
7. Metrics: accuracy, sensitivity, specificity, ROC AUC; power table.

### 4.2 Changes needed before the ML result goes on a board (Agent 5 requirements)
Follow-up code changes for the analysis owner (Agent 3 / p2-claude), to be tracked as a separate issue. Named **C1-C9** so they do not clash with the physics models M1-M5 in PR #48.

| # | Change | Why (plain words) |
|---|---|---|
| C1 | **Remove `distance_cm` and absolute amplitude scale from the model**; fit one model per distance on SNR features (amplitude divided by that run's own noise) | Distance would be given to the model as a known fact. Per-distance models answer the depth question directly |
| C2 | **Primary model = logistic regression on Rp/LHR beat SNR; threshold baseline = minus Rp beat SNR**, both scored with the same cross-validation; RF/SVM labelled EXPLORATORY | One pre-specified test avoids picking the best of many models; if the simple rule matches, ML adds nothing and we say so |
| C3 | **Run-level scoring**: average window scores per run; run-level AUC with a bootstrap CI that resamples runs **within each class** (stratified, so each resample has both classes). CI is descriptive; the permutation p (C4) is the primary inference | Window-level accuracy counts the same run many times. With 6 or fewer runs per class, percentile bootstrap CIs undercover |
| C4 | **Restricted permutation test**: shuffle labels between runs **within each session** 1,000 times (or all labelings if fewer), rerun the full CV, p = share with AUC >= real AUC; Holm across 3 distances | Shows what chance looks like at this small n, and keeps the session balance the design relies on |
| C5 | **Leave-one-session-out CV** as a second split | Grouping by run stops window leakage but not session leakage (same day, same drift, same setup) |
| C6 | **Transfer tests**: train on saline Test 2, score Test 3a (distilled), Test 3b (air) and Test 0 (no phantom) runs; **report each separately** with the inference rules in section 3.4 | If the model also "detects" pulsing in distilled water or air, it learned capacitance or motion, not induction |
| C7 | **Positive-control gate**: Test 0b must pass the section 3.4 rule (start and end of session) before any Test 2 result from that session is reported | Separates "no signal" from "broken pipeline or setup drift" |
| C8 | **Feature-importance check** (permutation importance on held-out folds) for the exploratory models | Judges will ask "what did the model use?" If it uses noise features more than beat amplitude, that is a red flag for drift leakage |
| C9 | **Freeze the pipeline** (git tag) before running it on the main real dataset; any later change is reported as exploratory | Stops tuning the analysis until it gives the answer we want |

### 4.3 Metrics to report (per distance, run level)
- Primary-model AUC with stratified 95% bootstrap CI (descriptive) and within-session permutation p, Holm-adjusted across distances (H5a).
- Sensitivity and specificity at a threshold chosen **inside** the training folds (never on the test fold), with Wilson 95% CIs.
- Threshold-rule AUC and the paired difference (primary model minus rule) with 95% CI (H5b, low power stated).
- Exploratory RF/SVM table, clearly labelled.
- The number of runs and sessions behind every number.
- Definition used on the board: positive class = **non-pulsing** segment (the "blocked" state). Say "non-pulsing", not "clot": the sensor sees missing pulsation, not clot material (`RESEARCH-QUESTION.md`).

### 4.4 What simulated data may and may not do
- May: test that the code runs, check the CV split has no leakage, check the permutation test gives about AUC 0.5 on shuffled labels, show judges how the pipeline works (stamped SIMULATED).
- May not: appear as a result, set the n per cell, or be mixed with real runs in any model. `find_runs` already keeps them apart.

## 5. Fair-board story (outline)

1. **Problem:** PE motivation (verified burden numbers from Phase 7, PR #44).
2. **Question and hypotheses:** H1-H4 (`RESEARCH-QUESTION.md`) + H5a/H5b.
3. **Physics prediction:** #25 depth curve (SIMULATED, labelled) and the cited mechanism (section 2).
4. **Methods:** phantom, sensor, controls with pass/fail rules, run matrix, pre-registered n and sign.
5. **Results:** depth curve of measured Rp/LHR beat amplitude vs noise floor; ROC per distance; threshold vs ML; permutation null; transfer-test table (one row per control).
6. **Mechanism:** what each control says (conductivity response, motion, capacitive, or inconclusive).
7. **Limitations:** phantom only, known geometry, small n, volume not flow, no diagnostic claim.
8. **Next steps:** better coil (Q, size, frequency), limb-depth phantom, approvals before any human work.

## 6. Safety and approvals (2027 ISEF baseline documented; actual fair requirements unconfirmed)
- Bench and saline phantom only; no human or animal subjects, no human tissue. The 2027 ISEF baseline requires SRC review for all projects and a research plan before experimentation; the Adult Sponsor and fair SRC determine whether this apparatus needs additional forms or pre-approval. See `competition/stem-fair.md`.
- The existing runs must be documented honestly. Do not backdate approvals; consult the Adult Sponsor/SRC before any further experimentation.
- Low-voltage USB/ESP32 electronics; servo pinch points. Record exact electrical specifications and address enclosure, pinch-point protection, and saline near electronics in the risk assessment.
- Vascera is a research prototype, not a diagnostic device.

## 7. What is missing (blocks the fair track)
| Need | Where tracked |
|---|---|
| Team's Tests A-D and research plan | NEEDS #2 |
| External coil noise floor (Test 0) | NEEDS #3 |
| Board constants (f_CLKIN, tank cap, RP range), register settings, tank frequency, sample rate | NEEDS #4, #6, #7, #9 |
| Shield design (lead-selected solid, grounded; material, thickness, and placement unknown) | NEEDS #8 |
| Phantom geometry: which segment is under the coil, clamp position | NEEDS #10 |
| Bench-time budget (caps n per cell) | UNDOCUMENTED; ask the team |
| Which STEM fair, rules, deadlines | NEEDS #5, issue #23 |
| Pipeline changes C1-C9 | follow-up issue for Agent 3 |

## 8. Judge questions this plan prepares for
- *"Isn't the model just memorizing each run?"* No: whole runs (and whole sessions) are held out.
- *"How do you know it isn't the motor?"* The pump runs in both states; Test 0 and the air-balloon control measure motor and motion effects.
- *"Is it really magnetic?"* Saline responding more than distilled water while the air balloon remains near noise is consistent with a conductivity-dependent, motion-limited signal, but does not prove induction. Test 4 reports the shield effect separately: a conductive metal shield in the signal path can attenuate both magnetic and capacitive responses, so it is not a capacitive-only test.
- *"Why use ML if a threshold works?"* We test that directly (H5b) and expected beforehand that, at our sample size, we could not show a difference.
- *"Did you pick the best of many models?"* No: one primary model was fixed in advance; the others are labelled exploratory.
- *"Does it detect clots?"* No. It detects whether a segment is pulsing. It does not measure flow or see clot material.

## 9. Review response log (round 1)
- p2-claude 1: pipeline changes renamed M1-M9 to **C1-C9** (clash with PR #48 physics models).
- p2-claude 2: H5 split into **H5a** (primary, vs chance) and **H5b** (secondary, vs threshold; low power stated).
- p2-claude 3: one primary model (logistic regression on SNR), Holm across 3 distances, RF/SVM exploratory.
- p2-claude 4: n sized from the lower 80% CI bound of the pilot g, capped by budget; pilot excluded; 5/7 cm reported as a depth curve.
- p2-claude 5: threshold score = minus SNR; coil segment and expected sign recorded in `RUNS.md` (rule 7).
- p2-claude S1-S4: within-session permutation (C4), stratified bootstrap and permutation p as primary (C3), shield-on at 3 cm only (8 cells), lock-in noise comparison in section 2.
- p1-copilot 1 / p3-copilot: distilled water and air balloon split into Test 3a/3b with features, expected signs and separate inferences (section 3.4).
- p1-copilot 2 / p3-copilot: positive-control pass/fail thresholds (SNR, beat-frequency match, waveform), fixed before data, with a start/end-of-session drift guard (section 3.4).
- p1-copilot 3: Rp/conductivity mechanism now cited (Griffiths 2001; Gabriel 1996; Mahdavi and Rosell-Ferrer 2013; all DOIs verified with `research.py doi`); Vascera-specific behaviour labelled as an assumption; water permittivity verified from Malmberg and Maryott 1956.
- Branch rebased onto main (PR #42 and #39 merged since round 1).

## 10. Review response log (round 3, p3-copilot)
- 1: exact LHR rule added (LHR lock-in beat SNR >= 5). The positive-control target is fixed to a metal disc so the LHR gate can be met; saline cannot be a positive control.
- 2: "visual check" replaced by an exact count and metric: at least 30 beats per run, and half-run waveform correlation r >= 0.8.
- 3: the 10x target rule is now setup guidance only. Pass/fail uses fixed thresholds (Rp and LHR SNR >= 5, FFT tolerance max(1 bin, 2%), r >= 0.8), independent of target distance and servo rate.
- Section 3.4 and the new "Pre-registered rules" block in `data/bench/RUNS.md` carry the same rule; `RUNS.md` wins if they differ.
