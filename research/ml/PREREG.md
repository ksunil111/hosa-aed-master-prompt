# VasceraTwin ML pre-registration (PREREG)

**Status: v0.3 DRAFT, NOT FROZEN.** It will be frozen with the git tag `ml-prereg-v1` once M-15 (#148) merges the cohort values written in below (each marked `(M-15)`) and ML-REVIEW + INTEGRITY have reviewed it (section 9). The target is 2026-12-14 (MISSION.md 9.0). What changed in v0.3 and why: section 9, "Changes before the freeze". After the tag, every change goes in the Amendments log (section 9), and any result it affects is labeled EXPLORATORY.

**What this file is, in plain words.** Before we run the full experiments, we write down what we will measure, how we will measure it, and what result would count as success or failure. Then we cannot (even by accident) keep trying analyses until one looks good. Judges call this pre-registration. It is the main defense against the statistician's question: "Did you pick the analysis after seeing the results?"

**Evidence class.** Every result in this file is `SIMULATED` (VasceraTwin virtual patients) or `MODELED` (deterministic physics, ML-4). Bench results (ML-5, ML-9) are `MEASURED` and follow `competition/stem-fair-plan.md`.

---

## 0. The one limitation we state first (simulation circularity)

The twin builds the team's hypothesis into the virtual patients: a perfusion-loss region keeps its breathing signal and loses part of its heartbeat signal (MISSION.md 8.4). So a high AUC in the twin shows that **our signal processing and features can separate the classes if the physics and the hypothesis hold**. It does **not** show that real lungs behave this way. Every headline sentence carries "in simulation", and the poster limitation line says this in plain words. The hard negatives (8.4), the stress cohort (2.2) and the bench predictions (ML-5) exist to make this limitation smaller, not to hide it.

---

## 1. Rules for every study

| Rule | Setting |
|---|---|
| Unit of resampling | The **virtual patient**. Patients, not windows, are split, bootstrapped and permuted. A patient appears in exactly one of: train, calibration, test, stress. Main-cohort split (M-15): **train 60% / calibration 20% / test 20%**, by patient, stratified by patient type. |
| Confidence intervals | Patient-level bootstrap, stratified by patient type (perfusion-loss / normal / hard-negative), percentile 95% CI. B = 2,000 for headline numbers, B = 500 for atlas cells. |
| Seeds | Global seed `20261214`. Cohort seeds: main 1, calibration 2, stress 3, normal-monitoring 4, 60-min stress subset 5, atlas 100 + cell index. (The calibration part is drawn from the main cohort with seed 1; seed 2 stays reserved.) Model seeds 0. |
| Fitting | Scaling, feature selection, thresholds and calibration are fit inside training folds only (scikit-learn `Pipeline`). |
| Primary model | Logistic regression, L2, `C = 1.0`, no tuning, on the 6 primary features (3.2). Simple and explainable: each weight is one physical quantity. |
| Challengers | `HistGradientBoostingClassifier` (defaults, `random_state=0`) and `MLPClassifier` (one hidden layer of 32, `early_stopping=True`, `random_state=0`) on the extended feature set (3.2). Reported, never promoted to primary after seeing results. |
| "Does the extra ML help?" rule | Equivalence margin fixed now: **0.02 AUC**. With the 95% paired CI of (challenger AUC minus primary AUC) on the stress cohort, the first matching case applies: entirely inside -0.02 to +0.02 -> "the extra ML adds nothing measurable (equivalent within 0.02 AUC)"; entirely above 0 -> "the challenger scores higher by X (CI)", reported, and the primary model stays primary; entirely below 0 -> "the challenger scores lower by X (CI)"; any other case -> "no difference was detected; the CI is compatible with differences from X to Y", with X and Y stated. A CI that merely includes 0 is never reported as "adds nothing". |
| Too-good rule | Any AUC above 0.99 on the main cohort triggers a leakage and realism audit (MISSION.md 9.0) before the number is used anywhere. The stress-cohort AUC is always shown next to it. |
| Leakage checks (must pass before any result is reported) | (a) Shuffled-label run (labels permuted between patients): AUC within 0.50 +/- 0.05. (b) Patient-ID sets of all splits are disjoint (asserted in code). (c) No feature uses the label, the severity, the onset time or any simulator-only parameter (lift-off, true depth, noise scenario, coverage). |
| Confirmatory claims and multiplicity | Hypothesis tests: **H6 and H8** form one family. Each is judged with a **97.5%** CI (Bonferroni over 2 tests, family-wise alpha 0.05). **H7** is a deterministic decision rule over the MODELED assumption sweep, with no sampling error, so it is not in the family. The ML-2 primary AUC is an **estimate** with a 95% CI, not a test. Everything else is descriptive or EXPLORATORY and says so. |
| Geometry words (used the same way everywhere) | **Tissue depth** = skin to the posterior pleura of the lung region (MISSION.md 8.6 "back-tissue depth", 2-8 cm). **Lift-off** = coil face to skin (mattress, sheet; 1-4 cm), a separate parameter. Default lift-off **2.0 cm** (the twin default, M-11). Coil face to pleura = lift-off + tissue depth. |
| Noise unit | Standard deviation of the fractional Rp change (dRp/Rp) per 10-ms sample after the drift model, in ppm. `onboard-measured` = within-run std of about 9 codes over 30 s divided by the onboard baseline Rp code (p3 report; raw CSV not in the repo, MISSION.md 3.9), labeled "calibrated to MEASURED onboard data". |
| Minimum n | Main cohort at least 1,000 patients and the stress cohort sizes in 2.2. A smaller run is reported as **underpowered** and is not used for any confirmatory claim. |
| Numbers | Every number shown anywhere goes through `scripts/build_numbers.py` into `mission/NUMBERS.json` from saved results files (MISSION.md 5.2). |
| Runs | `run_all.py --fast` checks the code in CI only. **Only `--full` results are reported.** |

---

## 2. Cohorts (generated by M-15, `research/ml/twin/cohort.py`; `(M-15)` = value fixed there, every range listed in `research/ml/twin/ASSUMPTIONS.md`, section "Cohort (M-15)", and in `DATASET-CARD.md`)

### 2.1 Main cohort (train + calibration + test)
- n = 2,000 virtual patients x 10 min at 100 Hz, 4 coils (left, right, middle reference, drift reference), Rp and L/LHR channels. The minimum n rule (section 1) applies.
- Patient types (drawn per patient with these probabilities): 40% normal, 40% perfusion loss, 20% hard negative (M-15).
- Perfusion loss: one anatomical region (left or right lung, upper or middle-lower), severity s in {0.25, 0.50, 0.75, 1.00} with equal shares. Ventilation is unchanged. Onset time is uniform between 3:00 and 7:30 (M-15). The loss ramps in over 0-30 s (uniform). Redistribution of flow to the other regions (MISSION.md 8.4): 0-30% of the lost pulse, uniform per patient (M-15). Both are team assumptions.
- Every patient also gets background sensor events after the 2-min baseline (drift steps about 1/h, motion bursts about 4/h, reset gaps about 0.5/h, M-14), so a detector must cope with them in every class.
- **Coverage** (per event, computed by M-12 from the sensitivity maps): the share of the coil's lung pulsatile sensitivity that lies inside the affected region. The coil does not see an anatomical region exactly, so the **effective severity = s x coverage**. Coverage is recorded for analysis only and is never a feature.
- Hard negatives (MISSION.md 8.4): global low cardiac output, posture shift, motion bursts, drift steps, breathing pattern change, coil lift-off change. Equal shares within the hard-negative group.
- The first 2 minutes of every recording are event-free. They form the patient's **self-baseline** (policy in 3.2).

### 2.2 Stress cohort (held out completely; evaluated once, after the analysis code is tagged)
- Same generator, shifted toward harder conditions (M-15): tissue depth **5-8 cm** (main: 2-8 cm), the patient's noise draw **x 2**, BCG **0.1 mm** (the top of the 0.05-0.1 mm range), patient types **15% normal / 45% perfusion loss / 40% hard negative**, and every perfusion loss at s = 0.75.
- Size: **at least 250 positive regions at s = 0.75 and at least 250 negative patients**, of which at least 100 are hard negatives. M-15 sets **n = 700 patients** (expected 315 positives and 385 negative patients, 280 of them hard negatives). Types are drawn per patient, so realized counts scatter; with seed 3 the realized draw is 94 normal / 332 perfusion loss / 274 hard negative (DATASET-CARD.md section 6, settings only, no signals simulated), which meets every minimum.
- **Sizing vs reporting.** The analysis unit is the patient-region, and regions are clustered within patients (a perfusion-loss patient gives one positive and one negative region; other patients give two negatives). Sizing uses Hanley-McNeil [R1], which assumes independent observations: at AUC 0.85 with 250 per class the 95% CI half-width is about 0.034; at 100 per class it is about 0.054, too wide to rank the ablations. The CI we **report** is the patient-bootstrap one, which accounts for clustering and will be somewhat wider.

### 2.3 Normal-monitoring cohort (for the alarm budget, ML-3/ML-6)
- A false-alarm rate per bed-day cannot be estimated from 10-minute recordings: 2,000 x 10 min is only about 14 bed-days in total. So M-15 also generates **200 patient-days of monitoring without perfusion loss** (normal or hard-negative patient with probability 0.5 each, realized 84 / 116 with seed 4; 24 h each, built as 24 one-hour chunks; a hard-negative patient gets one look-alike event in an hour with probability 0.5, an assumption) (M-15). These can be produced as feature streams (one feature vector per 10 s), so the raw 100 Hz signal does not have to be stored.
- Split by patient: 50% conformal calibration, 50% test.

---

## 3. ML-2: lost-pulse detector (HOSA-critical)

**Question.** From 60 s of pad signals, can we tell a lung region that lost its heartbeat pulse (but still breathes) from a normal region, including hard negatives?

### 3.1 Unit and labels
- One example = one **patient-region** (left lung coil, right lung coil). The decision window is the last 60 s of the recording, which is always at least 90 s after onset in perfusion-loss patients.
- Positive: the affected region. Negative: every other region (the unaffected lung of a perfusion-loss patient, both lungs of normal and hard-negative patients).
- **Primary positive class: s = 0.75.** The other severities are secondary: we report each one separately and all of them pooled.
- **Coverage analysis (pre-registered, descriptive):** AUC by coverage tertile, and AUC vs effective severity (s x coverage).

### 3.2 Features (computed only from pad signals)
Beat clock: the heart rate is taken from the **middle reference coil** (the pad's own beat clock). The fallback (known beat times) is an ablation and is labeled as an assumption.
Drift correction: each region signal is regressed on the drift-reference coil over the self-baseline, and that fit is applied to later samples.

**Which coil a region is compared with (changed in v0.3, CHIEF-SCI).** A region is normalized by the **other lung coil** (left vs right), not by the middle coil. Reason, from the twin (SIMULATED, default assumptions; `research/ml/twin/example_traces.py`, pinned by `tests/test_twin_example_traces.py`, on branch `p1-claude/147-examples` at commit 0828619 until its PR merges after #224; details on hub #135): a coil's loss weight is |A|^2, and a loop's induced field is zero on its axis and largest off-axis, so at lung depth the middle coil sees each lung about as strongly as the side coil sees its own. A total left-lower loss lowers the beat-band RMS by -0.91% on the left coil and -0.90% on the middle coil (3 seeds), so "region minus middle coil" cancels the loss by construction, while "left minus right" keeps -0.55 points. The middle coil stays the beat clock (a beat clock does not need to be lung-free) and the phase reference. Expected consequence, stated now: the other lung coil also sees the affected region more as depth grows (under 20% of the own-side weight at 2 cm tissue + 1 cm lift-off, over 80% at 8 cm + 4 cm; `research/ml/twin/ASSUMPTIONS.md`, "Findings from building the cohort", branch `p1-claude/148-cohort`), so left-right separation should fall with depth. That is a physical limit the Atlas (section 6) is meant to show, not a defect to tune away.
**Per-coil gain.** The coils run at different frequencies (f0 x 1 / 1.2 / 1.425 / 1.7), and the fractional Rp response grows with frequency, so the same tissue change reads larger on a higher-frequency coil. Every cross-coil feature therefore compares **changes vs each coil's own self-baseline** (log ratios), never raw amplitudes across coils.

**Self-baseline policy (fixed now; it matters most for long records).** In the first 60 min of a record, the baseline is the fixed first 2 min. After that, it is a **rolling baseline = minutes [t - 60, t - 30]**. It lags by 30 min, so a sudden perfusion loss is not absorbed into the baseline for 30 min after onset, and is fully absorbed only after 60 min. While an alarm is active, the baseline is frozen at its pre-alarm value. For the alarm-budget guarantee (section 4), the first alarm of a patient-day is what counts. For descriptive alarm counts, the CUSUM resets after an alarm, and the baseline re-anchors 30 min later.

Primary features (per region, Rp unless marked). "Other lung coil" = the right coil for the left region and the left coil for the right region:
1. `hb_norm_change_rp`: log of [region heartbeat-band amplitude now / at self-baseline] minus the same log ratio for the **other lung coil**.
2. `hb_complex_change_rp`: the heartbeat-band component as an **arrow** (amplitude and timing): the region's lock-in phasor at the heart rate (from the middle-coil beat clock) divided by the **other lung coil's** phasor (R = Z_region / Z_other). Feature = |R_now - R_base| / |R_base|. Reason (CHIEF-SCI review): BCG is beat-locked, so it sits in the same band. If BCG dominates and the lung pulse is near quadrature, a 75% loss changes the magnitude by only about 4% but the phasor by about 22%. Plain words: "we compare the heartbeat wiggle as an arrow, size and timing, not just its size".
3. `hb_norm_change_l`: feature 1 on the L/LHR channel.
4. `br_norm_change_rp`: feature 1 for the breathing-band amplitude. The hypothesis predicts this stays near 0.
5. `hb_self_change_rp`: log of [region heartbeat-band amplitude now / at self-baseline], with **no** other-coil term. (In v0.2 feature 5 was the left-right difference, which is now feature 1. Feature 5 lets the model separate a one-sided drop from a whole-body drop such as low cardiac output.)
6. `coh_change_rp`: heartbeat-band coherence with the **middle coil**, now minus at self-baseline.

Extended set (challengers only): all of the above plus the raw band amplitudes, the heartbeat/breathing ratio, the phase lag to the middle coil, feature 1 computed against the middle coil instead (the v0.2 definition), and the L/LHR versions of features 3-5.

Sign convention: a lost pulse makes features 1, 3 and 5 **negative** and feature 2 **positive**.

### 3.3 Models
(a) **Threshold rule** = the team's hypothesis as written: score = minus `hb_norm_change_rp` (a bigger drop means more likely lost pulse). Nothing is fitted; its AUC is computed directly. (b) **Logistic regression (primary).** (c) HistGradientBoosting. (d) MLP.
Training: GroupKFold(5) by patient on the main cohort's train part. The final models are refit on the whole train part and scored once on the stress cohort.

### 3.4 Metrics
- **Primary:** ROC AUC on the stress cohort, s = 0.75 vs all negatives, with a 95% patient-bootstrap CI.
- Secondary: the same on the main-cohort test part; AUC per severity; PR AUC; sensitivity at 95% specificity; Brier score and a reliability diagram (10 bins); AUC within each hard-negative type (which look-alike fools it most).

### 3.5 Ablations (each reported as stress-cohort AUC change vs the full primary model, with a 95% paired patient-bootstrap CI; F24)
1. No other-coil normalization (features 1-3 use the region's own change only; feature 2 uses the region phasor with the middle-coil beat-clock phase). 2. No self-baseline (absolute current amplitudes). 3. No drift-coil correction. 4. Rp only. 5. L/LHR only. 6. BCG off in the twin (how much BCG costs). 7. Parametric coil-face capacitive coupling term off (MISSION.md 8.2) only. The L channel's computed in-tissue displacement-current pulse (from Gabriel permittivity) stays on. 8. Shield type: none / solid metal / resistive film. 9. Known beat times instead of the reference-coil beat clock. 10. Magnitude features only (drop feature 2). 11. Middle coil as the normalizing coil for features 1-3 (the v0.2 design). Expected from the twin (section 3.2): close to ablation 1, because the middle coil loses about as much pulse as the affected-side coil.

**Mechanism decomposition (descriptive).** For each coil, the share of heartbeat-band power that comes from lung perfusion, the aortic pulse, BCG and noise, computed by switching twin components off one at a time. It answers "why a reference coil over the aorta?" honestly: if the middle coil's beat band is mostly BCG, it is still a valid beat clock, and we say so when interpreting H6.

### 3.6 H6 (confirmatory)
**H6:** normalizing by the other lung coil **and** by the self-baseline raises stress-cohort AUC compared with raw features.
Test: full primary model vs the same model on raw features (ablations 1 + 2 together). **Supported** if the paired-bootstrap **97.5%** CI (section 1, multiplicity) of (full AUC minus raw AUC) is entirely above 0. **Not supported** otherwise, and we report that just as prominently. The single ablations 1 and 2 are descriptive.

---

## 4. ML-6: alarm budget with a guarantee (HOSA-critical candidate)

**Question.** If a hospital accepts a fixed false-alarm budget, what share of perfusion losses does the pad flag?

- **Alarm statistic:** one-sided CUSUM for a **drop** in `hb_norm_change_rp` (`evalkit.cusum_drop`), computed every 10 s over a sliding 60-s window, against the self-baseline policy in 3.2. It runs on each lung coil; a patient-day alarms when either coil's CUSUM exceeds `h`, and the "largest value of the day" below is the larger of the two coils' maxima. Reference value `k` = 0.5 x the median within-patient SD of the feature during the self-baseline in the training cohort (fit once, then frozen). An alarm happens when CUSUM **exceeds** threshold `h` (strictly greater: CUSUM sits exactly at 0 on most quiet samples, so ties are common, and the guarantee is about exceeding). After an alarm, the statistic resets (3.2). An alarm before onset is a false alarm; it never counts as a detection.
- **Unit of the guarantee: the patient-day.** For each calibration patient-day, take the largest CUSUM value of the day (before any reset). The threshold `h` is the ceil((n + 1)(1 - alpha))-th smallest of these n values (split conformal). A new normal day alarms if its largest value exceeds `h`. Code: `research/ml/models/evalkit.py` (#201).
- **Guarantee, in plain words:** if new patient-days are exchangeable with the calibration days, the share of normal bed-days with **any** false alarm is at most alpha. This bounds false-alarm *days*, not alarms per day. We state that, together with the exchangeability assumption, in every caption.
- **Primary operating point: alpha = 0.10** ("at most 1 in 10 normal bed-days has a false alarm", in simulation). The curve also shows alpha = 0.02, 0.05, 0.20 and 0.50 (F07).
- **Check:** the observed false-alarm-day rate on the test half of the normal-monitoring cohort, with a Clopper-Pearson 95% CI. **Failure rule: the guarantee counts as failed only if the CI's lower bound is above alpha.** Reason (CHIEF-SCI): even with an exactly valid threshold (100 calibration days, alpha 0.10), the observed rate on 100 test days is above 0.10 in about 40% of runs just by chance. The lower-bound rule fires in about 7% of valid runs (20,000 simulated runs, 2026-12-09). We report the observed rate and CI either way.
- **Sensitivity at the operating point:** share of stress-cohort perfusion-loss regions flagged within 30 min of onset, per severity, with a 95% CI. This needs at least 30 min between onset and the end of the recording. So M-15 generates a 60-min perfusion-loss subset under stress-cohort conditions for ML-3/ML-6 (M-15: `stress60`, **400 patients x 60 min, exactly 100 per severity, onset at 15:00, seed 5**).

- **EXPLORATORY arm (fixed now, never promoted to primary):** the same procedure (same `k` rule, same conformal `h` from the same calibration days, same checks) with a CUSUM for a **rise** in `hb_complex_change_rp` (feature 2), i.e. `cusum_drop` applied to minus the feature after subtracting its self-baseline median. Reason (CHIEF-SCI): when beat-locked BCG dominates the beat band, the arrow can change much more than the amplitude (section 3.2, feature 2). Its false-alarm-day rate, sensitivity and time to alarm are reported next to the primary ones and labeled EXPLORATORY.

## 5. ML-3: time to alarm (HOSA-critical candidate)

**Question.** After a regional perfusion drop begins, how many minutes until the pad flags it, at the alpha = 0.10 budget?

- **Primary method:** the ML-6 CUSUM at the ML-6 threshold (one alarm system, not two). **Challenger:** Bayesian online change-point detection [R2], in numpy, with its threshold set the same way on the same calibration days.
- **Outputs:** cumulative-detection curves by severity (F06); median minutes to alarm, taken from the **Kaplan-Meier** curve, with a patient-bootstrap CI. Events not flagged within the window count as **not detected**: they are censored at the end of the window, never dropped. If the Kaplan-Meier curve never reaches 50% detected, the median is "not reached".
- **H8 (confirmatory):** at alpha = 0.10, the median time to alarm for s = 0.75 in the 60-min stress subset (section 4) is **under 15 minutes**. Supported if the upper end of the **97.5%** CI (section 1, multiplicity) is below 15 min. The 15 minutes is a team engineering target chosen before any result, **not** a clinical benchmark.

## 6. ML-8: Detectability Atlas (HOSA-critical; likely the poster's main result)

- **Grid:** **tissue depth** (section 1) 2-8 cm in 1-cm steps (7 values) at lift-off 2.0 cm x sensor noise (section 1 unit) at 7 log-spaced levels from `onboard-measured` to `external-optimistic` (MISSION.md 8.5). Slices at the middle noise level and a tissue depth of 5 cm: BCG amplitude (0.05 / 0.075 / 0.1 mm) and lift-off (1 / 2.5 / 4 cm).
- **Per cell:** 100 fresh perfusion-loss patients (s = 0.75; one positive region each) and 100 fresh negative patients (30% hard negatives; **one randomly chosen region each**), so a cell has 100 independent positives and 100 independent negatives. Each cell has its own seed.
- **Model:** the frozen primary model trained on the main cohort, so the atlas measures how a single frozen detector generalizes. Secondary: a model retrained per cell, as an upper bound, labeled as such.
- **Cell value:** AUC with a B = 500 bootstrap CI. Contours at **AUC 0.80 and 0.90**.
- **Headline derived number:** for each noise level, the largest tissue depth at which the **lower** CI bound of AUC is still at least 0.80 (so the boundary is not drawn from lucky cells).
- **Assumption band (CHIEF-SCI):** the lung pulse depends on swept twin assumptions; for example, the lung mixing exponent alone changes it about 3x (M-11). We recompute the headline boundary one assumption at a time at the low and high end of the **3 most influential twin assumptions** (ranked by M-12/M-14), and draw the result as a band on F04. The headline sentence quotes the band, not one line.
- Markers: onboard coil (noise calibrated to MEASURED onboard data), 93 mm coil (MODELED), ML-4 coil (MODELED). Every marker carries its own evidence word.

## 7. ML-4: AI-guided coil design (ISEF, MODELED)

- **Search space:** coil outer diameter 60-150 mm, turns 5-30, operating frequency inside the LDC1101 range (cited from the TI datasheet by TWIN), lift-off 1-4 cm. Array: 3-5 coils, spacing, and a frequency plan with neighbours at least 15% apart. The 150 mm upper bound is an **assumption** pending #52 R9 / NEEDS #23. MISSION.md 9.4 assumes a 100-150 mm printable *holder*, and the largest printable holder is UNDOCUMENTED (STATE.md reconciliation row 11). The 60 mm lower bound deliberately explores coils smaller than that holder assumption.
- **Objectives:** (1) maximize predicted per-beat SNR at a **tissue depth of 7 cm at lift-off 2.0 cm** (section 1) under `external-mid` noise; (2) minimize worst-neighbour crosstalk (mutual inductance); (3) minimize parts cost.
- **Method:** 40-point Latin hypercube, then Gaussian-process + expected-improvement steps (or `optuna` multi-objective if it installs cleanly) up to **300 twin evaluations total**. Fixed seed.
- **H7 (confirmatory decision rule, MODELED):** the recommended coil raises predicted SNR at a 7 cm tissue depth by **at least 2x** over the 93 mm coil. Evaluated over the TWIN assumption sweep (conductivities, lung mixing rule, capacitive coefficient). **Supported** if the median ratio over the sweep is at least 2.0 **and** the 10th percentile is at least 1.0 (it never makes things worse in most plausible worlds). If the team builds the coil, the measured ratio is reported next to it as MEASURED.

## 8. Other studies (descriptive)

- **ML-7 explainability:** permutation importance (stress cohort, 20 repeats) and partial dependence for the top 2 features of each model. **Red-flag rule:** if a challenger's top-2 features include a non-physical quantity (noise level, drift magnitude, the time index), we investigate it and report it before any challenger result is used.
- **ML-5 sim-to-real (MEASURED vs SIMULATED):** when bench data lands, we compare it with `research/ml/twin/PREDICTIONS-BENCH.md` (tag `bench-predictions-v1`). We fit at most 2 parameters (gain, noise level) on 3 cm data only and predict 5 and 7 cm **before** opening those files. Metric: log10(predicted / measured) per-beat amplitude. A prediction counts as correct if the measured value falls inside the predicted 90% band. The twin-trained detector applied to real runs is EXPLORATORY. F19 plots MEASURED points against SIMULATED bands, so its chip is **`SIMULATED`** (the weaker class, MISSION.md 5.1), with "bench points MEASURED" in the caption.
- **ML-9 bench classifier:** H5a/H5b and C1-C9 exactly as in `competition/stem-fair-plan.md` sections 2-4. It is not re-registered here, to avoid two versions.

---

## 9. Freeze checklist and amendments

Before the tag `ml-prereg-v1`:
- [ ] Every `(M-15)` value matches the merged cohort spec. v0.3 filled them from branch `p1-claude/148-cohort` (DATASET-CARD.md, ASSUMPTIONS.md "Cohort (M-15)"); re-check after #148 merges.
- [ ] `research/ml/features.py` (#205) implements the v0.3 feature definitions (other-lung-coil normalization, feature 5 = `hb_self_change_rp`).
- [ ] `research/ml/run_all.py --fast` runs every study end to end on the fast cohort (code check only; no fast result is reported).
- [ ] The leakage checks (section 1) are implemented as tests.
- [ ] Reviewed: v0.2 by CHIEF-SCI (p1-claude; written by ML-REVIEW as the ML fallback). v0.3 was written by CHIEF-SCI (taking over #150 from a silent ML owner), so it needs ML-REVIEW (p2-claude) and INTEGRITY (p3-copilot or its fallback); CHIEF-SCI cannot review its own changes.
- [ ] Tag commit hash logged in `mission/STATE.md`.

**Changes before the freeze** (review rounds, not amendments; no result existed yet):
- v0.2 (PR #200): review rounds from CHIEF-SCI, INTEGRITY and QA-1.
- v0.3 (2026-12-11, CHIEF-SCI): (1) `(M-15)` values filled (2.1-2.3, section 4 subset, split, seed 5); (2) normalizing coil changed from the middle coil to the other lung coil, old feature 5 merged into feature 1, new feature 5 = `hb_self_change_rp`, ablation 11 added (reason: section 3.2, the twin shows the middle coil loses about as much pulse as the affected-side coil); (3) EXPLORATORY CUSUM arm on feature 2 (section 4); (4) equivalence rule gained the "challenger scores lower" case, applied in order (section 1); (5) CUSUM direction and the two-coil day maximum written out (section 4).

| # | Date | Change | Reason | Results affected (now EXPLORATORY) |
|---|---|---|---|---|
| - | - | none yet (the tag has not been made) | - | - |

---

## 10. References (each verified with `scripts/research.py` before it entered this file)

- [R1] Hanley JA, McNeil BJ. The meaning and use of the area under a receiver operating characteristic (ROC) curve. *Radiology*. 1982. PMID 7063747 (verified 2026-12-09, `research.py pmid 7063747`).
- [R2] Bayesian Online Changepoint Detection. 2007. arXiv:0710.3742 (title, year and ID verified 2026-12-09, `research.py arxiv`). The tools did not print an author list, so no author names are given until a tool shows them.
