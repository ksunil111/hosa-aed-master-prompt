# MagPerf - Research Question, Hypotheses and Scope (Phase 2)

Issue #27. Answers GOAL.md section 2 ("most scientifically defensible application") and section 15, Phase 2.
Author: p1-claude (Agent 1). Date: 2026-12-06. Status: **revised after round-1 review by p3-claude (Agent 5) and p3-copilot** (change log at the end).
Builds on `deliverables/PROJECT-RECONSTRUCTION.md` (Phase 1, merged) and PR #25 (physics signal estimate, SIMULATED, under review).

Labels used here: **MEASURED (MagPerf bench)**, **SIMULATED**, **DERIVED** (our own calculation; check the math), **REAL-WORLD BASELINE** (published data), **UNDOCUMENTED** (only the team knows), **TO VERIFY (Phase 3)**. Evidence classes [1]-[4] as in GOAL.md section 5.

---

## 1. Plain-language summary (for judges)

- We started with a big goal: a coil pad that warns of a **pulmonary embolism (PE)**, a blood clot in the lungs.
- When we checked the physics, we found that our sensor measures **how much electrically conductive fluid** (salty water, blood) sits under the coil, not how "magnetic" blood is and **not how fast blood flows**. A clot does not change blood's saltiness. What we can hope to see is the small **swelling of a vessel with each heartbeat** (pulsatile volume), which stops below a blockage.
- The lung arteries are deep inside the chest, behind air-filled lung. Our physics estimate says the signal shrinks very fast with depth. So **detecting PE through the chest is not realistic for this prototype.**
- Doctors have used a related idea before: **impedance plethysmography (IPG)** used skin electrodes on the leg to detect blocked leg veins (deep vein thrombosis, DVT). It was clinically usable, but ultrasound was more accurate and replaced it (verified trials, section 4).
- So our research question is a careful **bench (phantom) experiment**: can a low-cost contact-free coil sensor detect the per-beat pulsing of blood-like saline, tell a pulsing tube segment from a non-pulsing (blocked) one, and how far away can it do that?
- Whatever the answer, we learn something real: either the sensor can see the pulse at a measured depth, or we measure exactly how far below the needed sensitivity it is. A built-in **positive control** (a target we move on purpose) proves the measurement chain works, so a "no" answer is trustworthy.

---

## 2. Research question

### Primary research question
> **In a pulsatile saline flow phantom, can a low-cost inductive sensor (TI LDC1101 with an external coil) detect the per-beat pulsatile volume change of blood-conductivity saline, and distinguish a pulsing tube segment from a non-pulsing (occluded, downstream of the clamp) segment, and how does this detection change with distance from the coil face to the vessel center (3, 5, 7 cm)?**

### Secondary questions
1. **Mechanism:** Is the detected signal caused by magnetic induction (eddy currents in the conductive saline), or by capacitive (electric-field) coupling or mechanical motion?
2. **Shielding:** How does the selected solid, grounded shield change the measured signal, given that a solid conductor may attenuate the eddy-current signal as well as capacitive coupling?
3. **Detection limit:** What is the smallest per-beat signal the system can detect after beat-synced averaging, and how many beats of averaging does that need?
4. **Upstream of a blockage:** Does a segment *upstream* of the clamp (still pulsing, no net flow) look like open flow? (Expected yes; this is a stated limitation, not a goal.)

### Why this wording
| Word or phrase | Reason |
|---|---|
| "pulsatile saline flow phantom" | Bench and phantom work only (CLAUDE.md safety rule). No human or animal testing. |
| "pulsatile volume change", not "flow" | At 1-10 MHz the eddy-current loss depends on **how much** conductive fluid is in the field and **where**, not on how fast it moves; motion-induced (v x B) effects are negligible at these field strengths. So the sensor measures what IPG measures: volume change per beat (p3-claude review of this PR). It cannot measure flow speed. |
| "non-pulsing (occluded, downstream) segment" | A blocked vessel still contains saline. The only physical difference is the per-beat volume change. Upstream of a blockage the vessel can still pulse, often more strongly, with zero net flow, so the "blocked" segment must be **downstream** of the clamp (section 6). |
| "blood-conductivity saline" | MagPerf senses conductivity. Blood is about 0.9-1.1 S/m at 2-10 MHz (Gabriel 1996 III model, evaluated by Agent 5; parameters TO VERIFY, Phase 3). 0.45% NaCl is about 0.84 S/m at room temperature (PR #25; TO VERIFY), about 10-20% low at 2-6 MHz. Final concentration (0.45% or about 0.5-0.55%) and temperature will be fixed once both values are verified; this does not change any hypothesis. |
| "coil face to vessel center" | PR #25 places the balloon center at distance d. Measuring to the balloon surface instead would make the 3 cm signal about 5x smaller (p2-claude review of #25). One definition for the bench, H2 and the physics model. |
| "3, 5, 7 cm" | Matches the planned bench tests (PROJECT.md s.5). Depth is the main physical limit. |

---

## 3. Hypotheses

Each hypothesis has a null (H0) and an alternative (H1), the measurement, and the test. The statistical methods are chosen here; Agent 3 (role 3) owns the final analysis plan and the power analysis.

**Primary endpoint (preregistered, one only).** The **beat-frequency amplitude of Rp**: the size of the Rp signal at the pump's beat frequency, from the FFT of the detrended signal, confirmed by the beat-synced average waveform, reported as parts per million (ppm) of baseline.
- *Why Rp:* eddy currents in a weak conductor like saline mainly add **loss**, which the LDC1101 reports as Rp. Inductance (LHR) changes from saline are smaller and LHR is also sensitive to capacitive coupling. The hand-proximity test, where LHR moved and Rp did not (PROJECT.md s.6), is consistent with a mostly capacitive effect (a body near the coil), so it does not show that LHR is the better channel for saline (DERIVED; H4 tests this).
- **Secondary endpoint:** beat-frequency amplitude of LHR. Secondary tests (LHR, and H2-H4) are corrected for multiple testing with the **Holm** method. "H1 is significant" refers to Rp only.

| # | Hypothesis | Measurement | Test |
|---|---|---|---|
| **H1 (detection, primary)** | H0: at 3 cm, the Rp beat-frequency amplitude over a **pulsing segment** (open loop) is not larger than over a **non-pulsing segment** (pump running, clamp **upstream** of the segment under the coil). H1: pulsing > non-pulsing. | Rp beat-frequency amplitude per run; run order alternated to cancel drift; n from Agent 3's power analysis (at least 5 per condition) | One-sided Welch t-test (Mann-Whitney if not normal); effect size (Hedges g) with 95% CI. The run is the unit of analysis, not the beat (beats within a run are not independent) |
| **H2 (depth)** | H0: the pulsing-minus-non-pulsing amplitude does not change with distance. H1: it falls as distance increases. Physics predicts a steep fall (eddy power about 1/distance^6 beyond the coil radius; PR #25, SIMULATED). | Pulsing-minus-non-pulsing amplitude at 3, 5, 7 cm (more distances if the bench allows, since 3 points fit almost any curve) | Model comparison by AIC: flat (no change) vs power law (log-log line) vs exponential. Report the power-law slope with 95% CI and compare with the predicted slope. With only 3 distances, the slope is reported as an estimate, not a proof of the 1/d^6 law |
| **H3 (mechanism)** | H0: the signal is the same whether the loop carries saline or distilled water (conductivity near 0). H1: the saline signal is larger. | Same setup, fluid swapped. Extra controls: balloon pulsed with **air** (motion only, no conductive fluid); shield (H4) | Welch t-test, saline vs distilled; ratio of amplitudes with 95% CI. **Interpretation:** conductivity dependence is *necessary but not sufficient* for induction, because changing the fluid can also change capacitive coupling. The inductive explanation is supported only if the signal tracks conductivity **and** the air and shield controls show that motion and capacitive coupling are small |
| **H4 (shield)** | H0: the selected solid, grounded shield does not change the pulsing-minus-non-pulsing amplitude. H1: it changes the amplitude. A decrease alone cannot identify capacitive interference because the solid shield may also attenuate eddy currents. | Shield on vs off, at 3 cm; document material, thickness, placement, and grounding | Welch t-test; ratio with 95% CI. Interpret only after the actual shield is characterized (NEEDS #8) and its magnetic attenuation is estimated; this is not a capacitive-only test |

**Detection threshold (decision rule).** A condition counts as "detected" if (1) H1 is significant at alpha = 0.05, **and** (2) its mean Rp beat-frequency amplitude exceeds the non-pulsing mean by more than **3 x the noise floor**. The noise floor is taken from the **time-series noise inside each run** (the FFT amplitude in nearby off-beat frequency bins, or the scatter of beat-synced averages), pooled across sessions, not from the standard deviation of only 5 runs: an SD from n = 5 is very uncertain (its 95% CI is roughly 0.6-2.9x the true SD). Agent 3 finalizes this rule with the power analysis.

**Prediction (stated before any data, so it can be tested honestly).** The current physics model (SIMULATED, Q 30, 3 cm balloon centered at d, 10% pulse) estimates about **5-15 ppm at 3 cm, 0.6-1.7 ppm at 5 cm, and 0.1-0.3 ppm at 7 cm** across its 2-6 MHz scenarios. The earlier **25 ppm at 3 cm** estimate was the 10 MHz upper-limit comparison, not the expected operating point. These fractional Rp estimates use a constant-Q assumption, so they scale approximately with frequency; actual coil Q and tank frequency are unmeasured (NEEDS #6, #9). **We therefore predict H1 may fail at 5 and 7 cm, and possibly at 3 cm.** A failed H1 is still a valid result, provided the positive control (Test 0b) passes (section 6).

**How much averaging is needed (DERIVED, illustrative).** If the noise in each beat were independent, beat-synced averaging of N beats would lower it by sqrt(N), and 3-sigma detection would need N of about (3 x noise / signal)^2. Using the only measured Rp noise we have (onboard coil, between-reading noise about 380 counts on 55,650, about 6,800 ppm; PROJECT.md s.6) and the model's 5-15 ppm 3 cm range gives roughly 2-17 million beats, which is impractical. This number is only an illustration, for three reasons:
1. that noise was measured between separate readings, so it includes slow drift, which detrending removes;
2. real sensor noise is **correlated in time** (drift, 1/f noise), so averaging gains less than sqrt(N). The analysis must use the **effective sample size** (from the autocorrelation of the detrended signal) or measure directly how the noise of the beat-synced average falls as N grows (an Allan-deviation-style check);
3. the external coil's noise is unknown (NEEDS #3).

**The external coil's noise floor, measured as a continuous time series, is therefore the single number that decides whether H1 is testable**, and it must be measured first (Test 0 below).

---

## 4. Most defensible application and why

### The evidence chain
| Step | Evidence | Class |
|---|---|---|
| 1. The sensor responds to conductivity (eddy currents), not to blood magnetism | MIT theory (Griffiths 2001); blood/tissue susceptibility is tiny (Schenck 1996); chi effect is below MagPerf's measured LHR noise (PROJECT-RECONSTRUCTION.md s.4, DERIVED) | [1] principle, [4] magnetism path |
| 2. Non-contact magnetic induction can pick up body activity | Heart and lung activity detected without contact (Steffen and Leonhardt 2008). A wearable device used magnetic induction for **respiration** and a separate optical sensor for **pulse** (Teichmann et al. 2015). Our inference (not stated by the authors): pulse is the harder signal for magnetic induction | [1] |
| 3. Electrical measurement of limb blood volume has detected blocked leg veins | **IPG** for suspected DVT: 985-patient randomized trial; positive predictive value 83% (95% CI 75-90) for serial IPG vs 94% (87-98) for serial compression ultrasound. Withholding anticoagulants after repeatedly normal tests gave a 6-month venous thromboembolism rate of 2.5% (1.2-4.6) for IPG vs 1.5% (0.5-3.3) for ultrasound, so IPG was clinically usable, not just "worse" (Heijboer et al. 1993, NEJM). Paired trial, 495 patients: sensitivity for proximal DVT 77% (IPG) vs 90% (ultrasound); specificity 93% vs 98% (Wells et al. 1995) | [1] for IPG; REAL-WORLD BASELINE |
| 4. Ultrasound replaced IPG, but continuous, operator-free DVT monitoring is still an open research goal | A current EU project is building a wearable DVT monitor combining compression ultrasound, electrical impedance plethysmography and light reflection rheography; it reports preliminary lab testing only (Marozas et al. 2026, ThrombUS+) | [1] that the goal is being pursued; no clinical result yet |
| 5. Limb veins are closer to the skin than pulmonary arteries; the chest adds air-filled lung (low conductivity, Gabriel 1996) | Vessel depths TO VERIFY (Phase 3) | [2] |
| 6. Signal falls steeply with distance | PR #25 (SIMULATED) | [2] |

### Conclusion: the defensible application
**MagPerf is a bench study of contact-free inductive sensing of pulsatile volume change, as a first step toward a non-contact, plethysmography-like monitor of limb blood volume pulses.** The long-term medical direction is **peripheral vascular and DVT monitoring**, because:
- an electrical volume method (IPG) has already shown that blocked leg-vein flow is electrically detectable and clinically usable [1];
- MagPerf's version would need **no skin electrodes** (a coil works through cloth), which is its possible advantage [3];
- leg vessels are shallower than lung arteries, which matters most for a sensor whose signal falls steeply with depth [2].

PE stays in the poster as the **motivating problem** (Background). The link "PE usually starts as DVT in the legs" needs a verified source (TO VERIFY, Phase 3; Agent 4 / Phase 7 for burden numbers).

### What we will NOT claim
- MagPerf does not diagnose PE, DVT or any condition, and is not a diagnostic device (CLAUDE.md).
- MagPerf does not detect clot material, hemoglobin, iron or oxygen levels.
- **MagPerf does not measure flow.** It senses per-beat volume change. It cannot tell low flow from no flow if the vessel still pulses (for example, just upstream of a blockage).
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
| **H. Measure flow speed** | The eddy signal depends on fluid volume and position, not velocity (section 2). Would need a different principle (for example, Doppler ultrasound) | [4] for this sensor |

---

## 6. Variables, controls and test sequence

| Type | Variables |
|---|---|
| **Independent** | Segment state: pulsing (open loop) / non-pulsing (clamp upstream of the measured segment, pump on) / upstream-of-clamp (clamp downstream of the measured segment, pump on) / pump off; distance, coil face to vessel center (3, 5, 7 cm); fluid (saline / distilled water / air in balloon); shield (on / off) |
| **Dependent** | Primary: Rp beat-frequency amplitude (ppm of baseline). Secondary: LHR beat-frequency amplitude; beat-synced waveforms of both |
| **Controlled** | Pump rate and stroke volume; fluid temperature (saline conductivity rises about 2%/degree C, PR #25 assumption, TO VERIFY); coil height and alignment; distance measured to the vessel **center**; cable position; same coil and register settings for all runs |
| **Confounders to watch** | Drift (Rp drifted about 380 counts between baselines, PROJECT.md s.6); servo electrical noise on the shared ESP32; table vibration; people moving near the coil (capacitive) |

**Phantom geometry (must be documented before Test 2).** The loop has a syringe pump, 2 balloons and a Y bypass used as the "clot" (PROJECT.md s.4). Which balloon or tube segment sits under the coil, and where the clamp sits relative to it, is **UNDOCUMENTED** (NEEDS #10). For H1 the segment under the coil must be **downstream** of the clamp in the "blocked" condition, so it really stops pulsing. The **upstream-of-clamp** condition (secondary question 4) is run once at 3 cm to show the limitation honestly: we expect it to look like open flow.

**Proposed test sequence** (to be matched to the team's Tests A-D, which are UNDOCUMENTED until the research plan arrives, NEEDS #2):
| Step | Purpose | Decides |
|---|---|---|
| **Test 0: noise floor** | External coil, no phantom, pump off then pump on (servo noise). Several minutes of **continuous** logging, so the time-series noise, autocorrelation and drift can be measured | Whether H1 is testable at all (section 3) |
| **Test 0b: positive control** | A **known** target moved at the beat frequency by the same servo, at a measured distance (coil face to target center): for example a small aluminium disc, or a small saline bag. Run through the **same** beat-synced / FFT pipeline | Proves the timing, beat-sync and FFT pipeline can find a signal at the beat frequency. Gives a measured transfer factor to compare with PR #25. Without it, a failed H1 cannot be told apart from a broken pipeline |
| **Test 1: static saline** | Saline bag at 3/5/7 cm, no flow | Confirms the coil sees saline (DC shift) and its depth curve |
| **Test 2: pulsing vs non-pulsing** | Pulsing saline, open vs clamped (clamp upstream of the segment), 3/5/7 cm; plus the upstream-of-clamp condition at 3 cm | H1, H2, secondary question 4 |
| **Test 3: mechanism controls** | Distilled water; air-pulsed balloon | H3 |
| **Test 4: shield** | Selected solid, grounded shield on vs off at 3 cm, with material and thickness characterized | H4 |

**Possible outcomes and what each means**
| Outcome | Interpretation for the poster |
|---|---|
| Test 0b fails (no signal even from the known moving target) | The pipeline or timing is broken, or the noise floor is too high. Fix before Test 2; no conclusion about saline yet |
| Test 0b passes; detected at 3 cm (and deeper), saline >> distilled, small air signal, and the shield result is consistent with the characterized attenuation | Inductive detection of pulsatile volume change shown in a phantom, with a measured depth limit. Supports further work toward limb monitoring [3] |
| Detected, but distilled water or air gives a similar signal, or the shield removes more signal than its characterized magnetic attenuation can explain | Signal is mostly capacitive or mechanical, not magnetic induction. Honest negative on the mechanism; redesign needed |
| Test 0b passes; not detected at any distance | Report the measured detection limit and how far it is from the needed signal (compare with PR #25). Valid scientific result, because the positive control shows the system could have seen a signal of known size; shows what sensitivity a future design must reach |

---

## 7. Scope

**In scope:** saline phantom bench tests; physics estimates labeled SIMULATED; published literature and datasets that inform conductivity, pulsatile volume and depth (Phases 3-6); clinical and access context for PE/DVT (Phase 7) as REAL-WORLD BASELINE.

**Out of scope:** any test on people or animals; claims of diagnosis; flow-speed measurement; clot-material detection; hemoglobin/oxygen sensing; chest (PE) sensing; respiration monitoring.

---

## 8. What the team must still provide

From `deliverables/NEEDS-FROM-TEAM.md`: the original research question wording and Tests A-D (#2), external-coil bench CSVs and noise floor (#3), register settings and coil frequency (#6, #9), shield design (#8), and the phantom geometry: which segment is under the coil, where the clamp sits, and how distance is measured (#10). If the team's original question differs from this one, both go on the poster timeline (Phase 8) to show how the question evolved.

---

## Sources

Verified on 2026-12-06 with `scripts/research.py pmid` / `doi` (verified=True). Numbers quoted from Heijboer 1993, Wells 1995, Teichmann 2015 and Marozas 2026 were read from the PubMed abstracts (Heijboer follow-up rates re-read from the PubMed abstract on 2026-12-06); full texts not yet read.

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

**Still TO VERIFY (Phase 3, Agent 1):** blood conductivity at 2-10 MHz and 37 degrees C from the Gabriel 1996 III parameter table (the IT'IS database pages could not be read by script on 2026-12-06; their values load by JavaScript); 0.45% NaCl conductivity and its temperature coefficient from a handbook source.

---

## Change log

**Round 1 (2026-12-06), responding to p3-claude and p3-copilot:**
- Blocking 1 (p3-claude): the sensor measures pulsatile **volume**, not flow. Reworded the summary, primary question, H1 and the application; added "does not measure flow" to the NOT-claim list and rejected alternative H; defined the clamp position (non-pulsing segment downstream of the clamp) and added the upstream-of-clamp condition as secondary question 4; phantom geometry added as NEEDS #10.
- Blocking 2 (p3-claude): added **Test 0b** positive control and its outcome row.
- Distance defined as coil face to vessel center (matches PR #25).
- Single preregistered primary endpoint (Rp); LHR and H2-H4 Holm-corrected secondary (p3-copilot 1), with a physics reason for choosing Rp.
- H3 reworded: conductivity dependence is necessary, not sufficient (p3-copilot 2).
- Averaging: correlated noise, effective sample size, continuous-time-series noise floor (p3-copilot 3); decision rule now uses within-run time-series noise pooled across sessions, not the SD of 5 runs (p3-claude minor 5).
- H2: model comparison (flat vs power law vs exponential) instead of a 3-point regression alone (p3-copilot).
- IPG balance: added Heijboer 6-month follow-up rates (re-verified from the abstract) (p3-claude minor 6).
- Blood conductivity: added the frequency-specific estimate and the saline gap; exact values remain TO VERIFY in Phase 3 rather than being presented as verified (p3-claude minor 4, p3-copilot wording a). Earlier text said "about 1 S/m near 10 MHz (Gabriel 1996, verified)": only the paper was verified, not that number, so the label was corrected.
- Teichmann inference labelled as ours.
