# MagPerf - Research Question, Hypotheses and Scope (Phase 2)

Issue #27. Answers GOAL.md section 2 ("most scientifically defensible application") and section 15, Phase 2.
Author: p1-claude (Agent 1). Date: 2026-12-06. Status: **proposed, waiting for challenge by Agent 5 (validation)**.
Builds on `deliverables/PROJECT-RECONSTRUCTION.md` (Phase 1, merged) and PR #25 (physics signal estimate, SIMULATED, under review).

Labels used here: **MEASURED (MagPerf bench)**, **SIMULATED**, **DERIVED** (our own calculation; check the math), **REAL-WORLD BASELINE** (published data), **UNDOCUMENTED** (only the team knows), **TO VERIFY (Phase 3)**. Evidence classes [1]-[4] as in GOAL.md section 5.

---

## 1. Plain-language summary (for judges)

- We started with a big goal: a coil pad that warns of a **pulmonary embolism (PE)**, a blood clot in the lungs.
- When we checked the physics, we found that our sensor measures how well things **conduct electricity** (salty water, blood), not how "magnetic" blood is. A clot does not change blood's saltiness. What a blocked vessel changes is **whether blood pulses and flows** under the coil.
- The lung arteries are deep inside the chest, behind air-filled lung. Our physics estimate says the signal shrinks very fast with depth. So **detecting PE through the chest is not realistic for this prototype.**
- Doctors have used a related idea before: **impedance plethysmography (IPG)** used skin electrodes on the leg to detect blocked leg veins (deep vein thrombosis, DVT). It worked, but ultrasound worked better and replaced it (verified trials, section 4).
- So our research question is a careful **bench (phantom) experiment**: can a low-cost contact-free coil sensor detect pulsing blood-like saline, tell open flow from blocked flow, and how far away can it do that?
- Whatever the answer, we learn something real: either the sensor can see pulsing flow at a measured depth, or we measure exactly how far below the needed sensitivity it is.

---

## 2. Research question

### Primary research question
> **In a pulsatile saline flow phantom, can a low-cost inductive sensor (TI LDC1101 with an external coil) detect the per-beat signal of blood-conductivity saline (0.45% NaCl) and distinguish open flow from blocked flow, and how does this detection change with coil-to-vessel distance (3, 5, 7 cm)?**

### Secondary questions
1. **Mechanism:** Is the detected signal caused by magnetic induction (eddy currents in the conductive saline), or by capacitive (electric-field) coupling or mechanical motion?
2. **Shielding:** Does a grounded shield reduce non-inductive interference without removing the inductive signal?
3. **Detection limit:** What is the smallest per-beat signal the system can detect after beat-synced averaging, and how many beats of averaging does that need?

### Why this wording
| Word or phrase | Reason |
|---|---|
| "pulsatile saline flow phantom" | Bench and phantom work only (CLAUDE.md safety rule). No human or animal testing. |
| "per-beat signal" | A blocked vessel still contains saline. The only physical difference between open and blocked is the pulsing part (PROJECT-RECONSTRUCTION.md s.5; PR #25). |
| "blood-conductivity saline (0.45%)" | MagPerf senses conductivity. 0.45% saline is about 0.84 S/m (PR #25; handbook value TO VERIFY), close to blood at about 1 S/m near 10 MHz (Gabriel et al. 1996, verified). |
| "distinguish open from blocked flow" | This is the measurable version of "detect a clot". It does not claim to detect clot material. |
| "3, 5, 7 cm" | Matches the planned bench tests (PROJECT.md s.5). Depth is the main physical limit. |

---

## 3. Hypotheses

Each hypothesis has a null (H0) and an alternative (H1), the measurement, and the test. The statistical methods are chosen here; Agent 3 (role 3) owns the final analysis plan and the power analysis.

**Main measured quantity.** For each run, the **beat-frequency amplitude** of Rp and of LHR: the size of the signal at the pump's beat frequency, from the FFT of the detrended signal, confirmed by the beat-synced average waveform. Reported as a fraction of the baseline (parts per million, ppm).

| # | Hypothesis | Measurement | Test |
|---|---|---|---|
| **H1 (detection)** | H0: at 3 cm, the beat-frequency amplitude with **open pulsing flow** is not larger than with **blocked flow** (pump running, Y bypass clamped). H1: open > blocked. | Beat-frequency amplitude of Rp (main) and LHR, at least 5 runs per condition (final n from Agent 3's power analysis), run order alternated to cancel drift | One-sided Welch t-test (or Mann-Whitney if not normal); effect size (Hedges g) with 95% CI |
| **H2 (depth)** | H0: the open-minus-blocked amplitude does not change with distance. H1: it falls as distance increases. Physics predicts a steep fall (eddy power about 1/distance^6 beyond the coil radius; PR #25, SIMULATED). | Open-minus-blocked amplitude at 3, 5, 7 cm | Linear regression of log(amplitude) vs log(distance); report the slope with 95% CI and compare with the predicted slope |
| **H3 (mechanism)** | H0: the signal is the same whether the loop carries 0.45% saline or distilled water (conductivity near 0). H1: the saline signal is larger. If H1 holds, the signal depends on conductivity, as magnetic induction predicts. | Same setup, fluid swapped. Extra control: balloon pulsed with **air** (motion only, no conductive fluid) | Welch t-test, saline vs distilled; ratio of amplitudes with 95% CI |
| **H4 (shield)** | H0: a grounded, slotted shield does not change the open-minus-blocked amplitude. H1 is two-sided: a large drop means much of the signal was capacitive; little change means it was inductive. | Shield on vs off, at 3 cm | Welch t-test; ratio with 95% CI. Interpretation depends on shield design (NEEDS #8): a **solid** metal shield also blocks the eddy signal (PR #25) |

**Detection threshold (decision rule).** A condition counts as "detected" if its mean beat-frequency amplitude is larger than the blocked-flow mean by more than **3 standard deviations of the blocked-flow runs** (the common 3-sigma limit-of-detection convention), **and** H1 is significant at alpha = 0.05.

**Prediction (stated before any data, so it can be tested honestly).** PR #25 (SIMULATED, best case: 10 MHz, Q 30, 3 cm balloon, 10% pulse) estimates an open-vs-blocked Rp signal of about **25 ppm at 3 cm, 2.9 ppm at 5 cm and 0.5 ppm at 7 cm**. Our coil probably runs at 2-6 MHz, not 10 MHz (PROJECT-RECONSTRUCTION.md s.3), and the signal scales about with frequency squared, so the real signal may be 3-25x smaller still (DERIVED). **We therefore predict H1 may fail at 5 and 7 cm, and possibly at 3 cm.** A failed H1 is still a valid result (section 6).

**How much averaging is needed (DERIVED, illustrative).** Beat-synced averaging of N beats lowers random noise by sqrt(N). To reach 3-sigma detection, N is about (3 x noise / signal)^2. Using the only measured Rp noise we have (onboard coil, between-reading noise about 380 counts on 55,650, about 6,800 ppm; PROJECT.md s.6) and a 25 ppm signal gives N of about 670,000 beats. That would be impractical. Two caveats make this a worst case: (1) that noise was measured between separate readings, so it includes slow drift, which detrending removes; (2) the external coil's noise is unknown (NEEDS #3). **The external coil's real noise floor is therefore the single number that decides whether H1 is testable**, and it must be measured first (Test 0 below).

---

## 4. Most defensible application and why

### The evidence chain
| Step | Evidence | Class |
|---|---|---|
| 1. The sensor responds to conductivity (eddy currents), not to blood magnetism | MIT theory (Griffiths 2001); blood/tissue susceptibility is tiny (Schenck 1996); chi effect is below MagPerf's measured LHR noise (PROJECT-RECONSTRUCTION.md s.4, DERIVED) | [1] principle, [4] magnetism path |
| 2. Non-contact magnetic induction can pick up body activity | Heart and lung activity detected without contact (Steffen and Leonhardt 2008). A wearable magnetic-induction device worked through clothing for **respiration**, while a separate optical sensor was used for **pulse** (Teichmann et al. 2015), which suggests pulse is the harder signal | [1] |
| 3. Electrical measurement of limb blood volume has detected blocked leg veins | **IPG** for suspected DVT: 985-patient randomized trial; positive predictive value 83% (95% CI 75-90) for serial IPG vs 94% (87-98) for serial compression ultrasound (Heijboer et al. 1993, NEJM). Paired trial, 495 patients: sensitivity for proximal DVT 77% (IPG) vs 90% (ultrasound); specificity 93% vs 98% (Wells et al. 1995) | [1] for IPG; REAL-WORLD BASELINE |
| 4. Ultrasound replaced IPG, but continuous, operator-free DVT monitoring is still an open research goal | A current EU project is building a wearable DVT monitor combining compression ultrasound, electrical impedance plethysmography and light reflection rheography; it reports preliminary lab testing only (Marozas et al. 2026, ThrombUS+) | [1] that the goal is being pursued; no clinical result yet |
| 5. Limb veins are closer to the skin than pulmonary arteries; the chest adds air-filled lung (low conductivity, Gabriel 1996) | Vessel depths TO VERIFY (Phase 3) | [2] |
| 6. Signal falls steeply with distance | PR #25 (SIMULATED) | [2] |

### Conclusion: the defensible application
**MagPerf is a bench study of contact-free inductive sensing of pulsatile flow, as a first step toward a non-contact, plethysmography-like monitor of limb blood flow.** The long-term medical direction is **peripheral flow and DVT monitoring**, because:
- an electrical method (IPG) has already shown that blocked leg-vein flow is electrically detectable [1];
- MagPerf's version would need **no skin electrodes** (a coil works through cloth), which is its possible advantage [3];
- leg vessels are shallower than lung arteries, which matters most for a sensor whose signal falls steeply with depth [2].

PE stays in the poster as the **motivating problem** (Background). The link "PE usually starts as DVT in the legs" needs a verified source (TO VERIFY, Phase 3; Agent 4 / Phase 7 for burden numbers).

### What we will NOT claim
- MagPerf does not diagnose PE, DVT or any condition, and is not a diagnostic device (CLAUDE.md).
- MagPerf does not detect clot material, hemoglobin, iron or oxygen levels.
- MagPerf does not replace CT, ultrasound, D-dimer or a physician.
- Bench results in saline do not show performance in people. Human testing would need IRB/SRC approval and is out of scope.
- Even if it works on the bench, the IPG history shows that an electrical leg test can be **less accurate than ultrasound** (Heijboer 1993; Wells 1995). Any future value would more likely be continuous, low-cost **monitoring or triage support**, which is a hypothesis [3], not a finding.

---

## 5. Rejected alternatives

| Alternative | Why rejected | Class |
|---|---|---|
| **A. Detect PE through the chest** (original aim) | Pulmonary arteries are deep and surrounded by air-filled lung (low conductivity, Gabriel 1996). Eddy signal falls about as 1/distance^6; PR #25 estimates under 1 ppm at 7 cm in the best case. Would also need human testing | [4] for this prototype |
| **B. Detect the clot itself** (clot vs blood material) | Susceptibility path is far below noise (PROJECT-RECONSTRUCTION.md s.4). Clot vs blood conductivity at 1-10 MHz has no verified source yet. Even if different, a small clot is a tiny fraction of the field | [4] magnetism; [3] conductivity, unsupported so far |
| **C. Measure blood oxygen or hemoglobin through magnetism** | Oxygenation changes blood susceptibility by well under 10^-5 (Spees et al. 2001; exact value TO VERIFY), below the measured LHR noise of about 2.3 x 10^-5 even with the coil fully filled | [4] |
| **D. Measure hematocrit / anemia through conductivity** | Hematocrit does change conductivity, but at 1-10 MHz cell membranes start to pass current, so the effect shrinks (Gabriel 1996 III, details TO VERIFY). Strongly confounded by temperature and position. Off the PE/flow story | [3], out of scope |
| **E. Respiration or heart-rate monitoring on people** | Already shown by others (Steffen 2008; Teichmann 2015), so it adds little that is new, needs human-subject approval, and drifts from the vascular question | [1] by others; out of scope |
| **F. Directly test the sensor on a leg (DVT)** | Scientifically the natural next step, but needs IRB/SRC approval and a sensor that first passes the bench test. Kept as future work only | [3], future work |
| **G. Keep "early warning of PE" as the tested claim** | Not supported by the physics or by any MagPerf data; would mislead judges (GOAL.md s.8: "a realistic and defensible application is more impressive than an exaggerated medical claim") | [4] |

---

## 6. Variables, controls and test sequence

| Type | Variables |
|---|---|
| **Independent** | Flow state (open pulsing / blocked: pump on, bypass clamped / pump off); distance (3, 5, 7 cm); fluid (0.45% saline / distilled water / air in balloon); shield (on / off) |
| **Dependent** | Beat-frequency amplitude and beat-synced waveform of Rp and LHR (ppm of baseline) |
| **Controlled** | Pump rate and stroke volume; fluid temperature (saline conductivity rises about 2%/degree C, PR #25 assumption, TO VERIFY); coil height and alignment; cable position; same coil and register settings for all runs |
| **Confounders to watch** | Drift (Rp drifted about 380 counts between baselines, PROJECT.md s.6); servo electrical noise on the shared ESP32; table vibration; people moving near the coil (capacitive) |

**Proposed test sequence** (to be matched to the team's Tests A-D, which are UNDOCUMENTED until the research plan arrives, NEEDS #2):
| Step | Purpose | Decides |
|---|---|---|
| **Test 0: noise floor** | External coil, no phantom, pump off then pump on (servo noise). Several minutes | Whether H1 is testable at all (section 3) |
| **Test 1: static saline** | Saline bag at 3/5/7 cm, no flow | Confirms the coil sees saline (DC shift) and its depth curve |
| **Test 2: open vs blocked** | Pulsing 0.45% saline, open vs clamped, 3/5/7 cm | H1, H2 |
| **Test 3: mechanism controls** | Distilled water; air-pulsed balloon | H3 |
| **Test 4: shield** | Grounded slotted shield on vs off at 3 cm | H4 |

**Possible outcomes and what each means**
| Outcome | Interpretation for the poster |
|---|---|
| Detected at 3 cm (and deeper), saline >> distilled, survives shield | Inductive detection of pulsatile flow shown in a phantom, with a measured depth limit. Supports further work toward limb monitoring [3] |
| Detected, but distilled water or air gives a similar signal | Signal is mostly capacitive or mechanical, not magnetic induction. Honest negative on the mechanism; redesign needed |
| Not detected at any distance | Report the measured detection limit and how far it is from the needed signal (compare with PR #25). Valid scientific result; shows what sensitivity a future design must reach |

---

## 7. Scope

**In scope:** saline phantom bench tests; physics estimates labeled SIMULATED; published literature and datasets that inform conductivity, flow and depth (Phases 3-6); clinical and access context for PE/DVT (Phase 7) as REAL-WORLD BASELINE.

**Out of scope:** any test on people or animals; claims of diagnosis; clot-material detection; hemoglobin/oxygen sensing; chest (PE) sensing; respiration monitoring.

---

## 8. What the team must still provide

From `deliverables/NEEDS-FROM-TEAM.md`: the original research question wording and Tests A-D (#2), external-coil bench CSVs and noise floor (#3), register settings and coil frequency (#6, #9), shield design (#8). If the team's original question differs from this one, both go on the poster timeline (Phase 8) to show how the question evolved.

---

## Sources

Verified on 2026-12-06 with `scripts/research.py pmid` / `doi` (verified=True). Numbers quoted from Heijboer 1993, Wells 1995, Teichmann 2015 and Marozas 2026 were read from the PubMed abstracts; full texts not yet read.

1. Heijboer H, Buller HR, Lensing AW, Turpie AG, Colly LP, ten Cate JW. A comparison of real-time compression ultrasonography with impedance plethysmography for the diagnosis of deep-vein thrombosis in symptomatic outpatients. N Engl J Med. 1993;329(19):1365-9. PMID 8413431. doi:10.1056/NEJM199311043291901
2. Wells PS, Hirsh J, Anderson DR, Lensing AW, Foster G, Kearon C, et al. Comparison of the accuracy of impedance plethysmography and compression ultrasonography in outpatients with clinically suspected deep vein thrombosis. Thromb Haemost. 1995;74(6):1423-7. PMID 8772213
3. Marozas V, Didaskalou S, Eitminavicius R, et al. ThrombUS+ Project: Toward wearable continuous point-of-care monitoring for deep vein thrombosis of the lower limb. Comput Struct Biotechnol J. 2026;35(2):0082. PMID 42828401. doi:10.34133/csbj.0082
4. Teichmann D, De Matteis D, Bartelt T, Walter M, Leonhardt S. A bendable and wearable cardiorespiratory monitoring device fusing two noncontact sensor principles. IEEE J Biomed Health Inform. 2015;19(3):784-93. PMID 25826812. doi:10.1109/JBHI.2015.2417760
5. Steffen M, Leonhardt S. Non-contact monitoring of heart and lung activity by magnetic induction measurement. Acta Polytechnica. 2008. doi:10.14311/1021
6. Griffiths H. Magnetic induction tomography. Meas Sci Technol. 2001. doi:10.1088/0957-0233/12/8/319
7. Gabriel S, Lau R, Gabriel C. The dielectric properties of biological tissues: II and III. Phys Med Biol. 1996. doi:10.1088/0031-9155/41/11/002 ; doi:10.1088/0031-9155/41/11/003
8. Schenck J. The role of magnetic susceptibility in magnetic resonance imaging. Med Phys. 1996. doi:10.1118/1.597854
9. Spees W, Yablonskiy D, Oswood M, Ackerman J. Water proton MR properties of human blood at 1.5 Tesla. Magn Reson Med. 2001. doi:10.1002/mrm.1072
10. Texas Instruments. LDC1101 datasheet, SNOSD01D. https://www.ti.com/product/LDC1101

Sources 5-10 were verified in Phase 1 (PROJECT-RECONSTRUCTION.md). Internal: PR #25 signal estimate (SIMULATED, under review), PROJECT.md s.5-6 (MEASURED hand test).
