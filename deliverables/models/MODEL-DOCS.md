# MODEL-DOCS - Phase 6 models (issue #31)

**Every number in this file is SIMULATED (a model prediction). None of it is a MagPerf measurement or a human measurement.**

- Script: `research/analysis/phase6_models.py` (runs from a clean clone, seeded, about 2 s).
- Tables: `deliverables/models/*-SIMULATED.csv`. Figures: `research/figures/phase6-m1-m2-SIMULATED.png`, `research/figures/phase6-m4-m5-SIMULATED.png`.
- Status date: 2026-12-06. Author role: Agent 3 (statistics and modeling).
- Scope of this version: the models that rest on physics and verified literature. Models that need the Phase 5 outputs (#30, ACS baseline) are **not done yet** and are listed at the end.

## Sources used (all verified with `scripts/research.py` on 2026-12-06)

| Ref | Citation | ID | Verified | What it supports here |
|---|---|---|---|---|
| Fricke 1924 | Fricke H. A mathematical treatment of the electric conductivity and capacity of disperse systems I. Physical Review 1924;24:575. | doi:10.1103/PhysRev.24.575 | yes | M1 formula: conductivity of a suspension of non-conducting spheroids. |
| Zhao 1993 | Zhao TX. Electrical impedance and haematocrit of human blood with various anticoagulants. Physiol Meas 1993;14(3):299-307. | PMID 8401269, doi:10.1088/0967-3334/14/3/008 | yes | Abstract: human blood at 37 C, hematocrit 20-60%; plasma resistance fits the Maxwell-Fricke form `a/(1-h) + b`; anticoagulant type changes the values. |
| Hoetink 2004 | Hoetink AE, Faes TJ, Visser KR, Heethaar RM. On the flow dependency of the electrical conductivity of blood. IEEE Trans Biomed Eng 2004;51(7):1251-61. | PMID 15248541, doi:10.1109/TBME.2004.827263 | yes | Abstract: red-cell orientation and deformation in flow raise conductivity in the flow direction (low frequency, < 1 MHz). M3 mechanism; red cells modeled as oblate ellipsoids. |
| Visser 1992 | Visser KR. Electric conductivity of stationary and flowing human blood at low frequencies. Med Biol Eng Comput 1992;30(6):636-40. | PMID 1297019, doi:10.1007/BF02446796 | yes (record only; **no abstract, full text not read**) | Named as the measurement source for M3's magnitude. No number is taken from it. |
| Griffiths 2001 | Griffiths H. Magnetic induction tomography. Meas Sci Technol 2001;12:1126. | doi:10.1088/0957-0233/12/8/319 | yes | M2: weak-coupling eddy-current loss is proportional to conductivity (also used by PR #25). |
| Westerhof 2009 | Westerhof N, Lankhaar JW, Westerhof BE. The arterial Windkessel. Med Biol Eng Comput 2009;47(2):131-41 (online 2008). | doi:10.1007/s11517-008-0359-2 | yes | M4: lumped resistance-compliance (electrical-analog) model of pulsatile flow. |
| Saline table | NaCl molar conductivity, CRC Handbook (same table as PR #25). | none | **no** (edition and page not verified) | M2 phantom conductivities 0.84 and 0.66 S/m. |

---

## M1 - Hematocrit -> relative blood conductivity

| Field | Content |
|---|---|
| 1. Inputs | Hematocrit h (20-60%); reference hematocrit h_ref = 45% (illustrative); Fricke form factor gamma. |
| 2. Output | sigma_blood(h) / sigma_blood(h_ref): conductivity relative to the reference. Plasma conductivity cancels out, so it is not needed. |
| 3. Data | No dataset. Formula from Fricke 1924; functional form checked against Zhao 1993 (abstract). The Zenodo blood-conductivity sets in `RELATIONSHIP-MATRIX.md` were not obtained, so they were not used. |
| 4. Assumptions | (a) Low frequency: cell membranes block current, so cells act as insulators. (b) Dilute-suspension formula still fits up to 60% (Zhao 1993 reports that it does, for plasma resistance). (c) gamma between 1.5 and 2.0. gamma = 2 is the sphere value; **the 1.5 lower limit is our assumption, not a published red-cell value**. (d) Plasma conductivity is the same at every h. (e) 37 C, no flow. |
| 5. Method | sigma/sigma_p = (1 - h)/(1 + h/gamma) (Fricke 1924; gamma = 2 gives Maxwell's 2(1-h)/(2+h)). The ratio is taken to h_ref. Monte Carlo: 20,000 draws of gamma ~ Uniform(1.5, 2.0), seed 31. |
| 6. Training/testing | None. No fitted parameters. |
| 7. Performance | Not yet measurable. Planned metric: error between predicted and measured relative conductivity in a bead-suspension phantom (see 10). |
| 8. Uncertainty | The gamma range has little effect: at h = 20%, ratio 1.62 (95% range 1.62-1.67); at 60%, 0.685 (0.676-0.685). Local slope: about **-1.7% to -2.9% conductivity per hematocrit point** (-2.2% at 45%). The larger, unquantified uncertainty is frequency (see 9). |
| 9. Limitations | **Upper bound for MagPerf.** The coil runs in the MHz range (about 2-6 MHz with the external coil is the current scenario range, `deliverables/PROJECT-RECONSTRUCTION.md` s.3; the logbook tank capacitor C4 = 330 pF does not fix the frequency without the measured coil inductance, NEEDS-FROM-TEAM #6, #9). At those frequencies cell membranes start to pass current (beta dispersion), so the cells block less and the hematocrit effect is **smaller** than M1 says. We have not quantified how much smaller (that needs the Gabriel 1996 parametric data or a measurement). Anticoagulant type changes the values (Zhao 1993). Not valid for clotted blood: a clot is packed cells plus fibrin, a different structure. |
| 10. Validation needed | Saline plus insulating beads (glass or polystyrene) at volume fractions 0, 10, 20, 30, 40%, kept suspended (stirring). Measure each with a conductivity meter (tests M1 itself) and with the MagPerf coil (tests M1 + M2). Prediction for gamma = 2: 30% beads gives 0.61x the bead-free conductivity. No blood is needed for this. |

**Relationship class (GOAL sec. 5):** hematocrit -> conductivity is **Class 1** at low frequency (Zhao 1993). Hematocrit -> MagPerf output is **Class 3** (hypothesis needing validation).

## M2 - Conductivity contrast -> pulse-signal scale (contrast amplification)

| Field | Content |
|---|---|
| 1. Inputs | Conductivity of the pulsing vessel fluid sigma_v; conductivity of the surrounding medium sigma_bg (0 for air). |
| 2. Output | Amplification factor K = sigma_v / (sigma_v - sigma_bg). A fractional change x in sigma_v changes the pulse signal by K times x. Combined with M1: change in pulse-signal size when hematocrit moves away from 45%. |
| 3. Data | No dataset. Phantom concentrations from PROJECT.md s.4 (0.45% vessel, 0.35% background). Conductivities from the unverified handbook table (same as PR #25): 0.837 and 0.660 S/m. |
| 4. Assumptions | (a) Weak coupling: skin depth (about 17 cm or more) much larger than the vessel, so loss is proportional to sigma (Griffiths 2001). (b) The pulse swaps background fluid for vessel fluid, so the per-beat loss change is proportional to (sigma_v - sigma_bg) (the same difference PR #25 uses for the embedded case). (c) The coil field and the pulse volume do not change with sigma. (d) +/-5% (1 sd) uncertainty on each conductivity value: **assumed**, standing in for the unverified table, mixing error and temperature. |
| 5. Method | Algebra from (a)-(b): signal is proportional to (sigma_v - sigma_bg) dV, so d(signal)/signal = K d(sigma_v)/sigma_v. For M1 + M2 combined (exact, not linearized): contrast(h)/contrast(45%) = 1 + K (r - 1), with r from M1 (gamma = 2). Monte Carlo of K: 20,000 draws, seed 31. |
| 6. Training/testing | None. |
| 7. Performance | Not yet measurable. Planned metric: measured ratio of pulse amplitudes across phantom batches vs predicted K. |
| 8. Uncertainty | Phantom K = **4.7** (95% range **3.2-10.5**). The range is wide and skewed because K blows up as the two conductivities approach each other. In 0.03% of draws the contrast reverses. |
| 9. Limitations | Uses saline numbers for the vessel. The combined M1 + M2 curve (figure right panel) asks "if the vessel fluid's conductivity changed the way blood's does", which is a thought experiment: saline has no cells. **Keep the embedded curve (e.g. +293% at Hct 20%) off the poster.** It inherits M1's upper-bound status. Above about 55% hematocrit at this contrast, the combined model predicts that the vessel conducts **less** than the background, so the pulse flips sign (flagged in the CSV). Ignores permittivity (displacement current) and capacitive pickup. PR #25 found capacitive pickup likely dominates LHR. |
| 10. Validation needed | (1) Measure every phantom batch with a conductivity meter and log the temperature. With K of about 5, a 2% mixing error gives about a 10% change in the pulse signal. (2) Run the same pulse with background fluid at 0, 0.1, 0.35 and 0.45% (contrast to zero): the Rp pulse should scale as (sigma_v - sigma_bg) and vanish at 0.45%. If a pulse remains at zero contrast, it is not eddy-current loss (it could be motion or capacitive pickup). This doubles as a mechanism control. |

**Practical meaning:** what the coil sees is the **contrast** between the vessel and its surroundings, not the vessel's conductivity alone. A small contrast gives a small signal **and** makes it very sensitive to mixing error. A clinician would ask: "Would anemia or dehydration change the reading?" Physics says yes, by changing the size of the pulse. That is a gain change, not a pulse appearing or disappearing, so on its own it should not look like an open/blocked switch. But any classifier that uses absolute amplitude (as in PR #39) could confuse the two.

**Relationship class:** conductivity -> eddy loss is **Class 2** (established principle). Contrast amplification in the MagPerf phantom is **Class 3**.

## M3 - Flow -> blood conductivity (qualitative only; no numbers computed)

| Field | Content |
|---|---|
| 1. Inputs | Flow velocity / shear rate, hematocrit, current direction relative to flow. |
| 2. Output | Direction of the conductivity change only: up along the flow direction (Hoetink 2004 abstract). |
| 3. Data | Mechanism: Hoetink 2004 (abstract). Magnitude: Visser 1992 (full text **not read**). |
| 4. Assumptions | Laminar flow, rigid tube, red cells as oblate ellipsoids (the Hoetink 2004 assumptions). |
| 5. Method | None run. We did not take a magnitude from a paper we have not read. |
| 6-7. Training / performance | Not applicable. |
| 8. Uncertainty | Size of the effect: **unknown in this repo**. |
| 9. Limitations | (a) Shown below 1 MHz; the MagPerf coil is probably about 2-6 MHz with the external coil (scenario range, not measured). (b) Eddy currents loop in planes, so only part of their path runs along the flow. (c) **Saline has no cells, so the phantom cannot show this mechanism at all.** Any pulse seen on the bench must come from volume change (or motion, or capacitive pickup), not from this effect. That point matters when we explain bench results to judges. |
| 10. Validation needed | Read Visser 1992 for the size of the effect. A cell-free phantom cannot test it; a bead suspension is a possible rough analog (beads do not deform). Out of scope for the current bench. |

**Relationship class:** flow -> blood conductivity is **Class 1** (low frequency, published measurements and theory). Flow -> MagPerf output is **Class 3**, and **not testable with the current saline phantom**.

## M4 - Clot -> pulse in each balloon (two-balloon Windkessel model of the bench loop)

| Field | Content |
|---|---|
| 1. Inputs | Clot resistance R_c relative to outflow resistance R_out (0.01-100); tau = omega R_out C1 (beat angular frequency times the loop time constant; 0.3, 1, 3); balloon compliance ratio C2/C1 (0.25-4). |
| 2. Output | Per-beat volume pulse in balloon 1 (before the clot), balloon 2 (after the clot) and both together, relative to the open loop (R_c -> 0). |
| 3. Data | No dataset. Loop layout from PROJECT.md s.4 (servo syringe, 2 balloons, Y bypass as fake clot). **The real R_out, C1, C2 and clot geometry are UNDOCUMENTED**, so the model is dimensionless and sweeps them. |
| 4. Assumptions | (a) The servo syringe is a pulsatile **flow** (displacement) source. (b) Linear balloons (volume proportional to pressure), linear resistances (laminar), no fluid inertia, rigid tubing. (c) Only the beat-frequency component is modeled (a sinusoid at omega). (d) The Y bypass is one effective R_c; a bypass parallel to the clot lowers R_c. (e) The coil signal is proportional to the pulse volume under it (M2). |
| 5. Method | Electrical analog (Westerhof 2009): pressure ~ voltage, flow ~ current, compliance ~ capacitor, resistance ~ resistor. Node equations as phasors: q = j omega C1 P1 + (P1 - P2)/R_c and (P1 - P2)/R_c = j omega C2 P2 + P2/R_out; solve the 2x2 system and take V_i = C_i abs(P_i). |
| 6. Training/testing | None. |
| 7. Performance | Not yet measurable. Planned metric: measured balloon-pulse ratios (camera or pressure) vs predicted, at 3-5 clot settings. |
| 8. Uncertainty | Shown as sweeps, not a single number. Full block (R_c/R_out = 100), C2 = C1: balloon 2 drops to **1-4%** of its open pulse. Balloon 1 **rises 2.0-3.9x**. Both together change by **1.0-2.0x** (tau 3 -> 0.3). With tau = 1, C2/C1 from 0.25 to 4 moves balloon 1 from 1.6x to 5.1x, while balloon 2 stays at 1-2%. |
| 9. Limitations | Lumped linear model: no wave travel, inertia, nonlinear balloon stretch or turbulence. Uses a sinusoid where the real servo beat has harmonics. **Mean (DC) flow is not modeled.** If the servo syringe pushes net-forward flow (one-way stroke), a full block leaves the steady flow nowhere to go: balloon 1 keeps filling and, in this model, its pressure grows without limit. On the bench, a full clamp could then over-inflate balloon 1 or stall the servo. A stalled servo breaks assumption (a) (flow source), so the "balloon 1 rises 2-3.9x" prediction is weakest at full block. A push-pull stroke (no net flow) avoids this. **Bench model only:** in a patient, the lungs, collateral flow and the right heart behave differently, and the clot site is unknown. This model says nothing about PE in people. |
| 10. Validation needed | Place the coil over balloon 1, then balloon 2, then midway, and run open vs clamped. **Testable predictions:** (1) over balloon 2 the pulse falls when blocked; (2) over balloon 1 it **rises**; (3) a coil that sees both balloons can show little or no change, a built-in false negative. **Main test points: partial clamps** with R_c/R_out of about 1-10 (where the model already predicts most of the change and the servo is not fighting a full block); use the full clamp only if the stroke is push-pull or the loop has a pressure relief path. Record whether the stroke is push-pull or one-way (NEEDS-FROM-TEAM #12). Also measure R_out, C1 and C2 (volume vs pressure with a syringe and gauge) to turn the sweep into one prediction. |

**Key consequence for the research question:** "blocked = smaller pulse" is true only **downstream** of the clot. Upstream, the pulse grows. Coil placement relative to the clot must be fixed and reported (this agrees with p3-claude's review of PR #42: the sensor measures pulsatile volume, not flow, and the clamp position must be defined).

**Relationship class:** the Windkessel principle is **Class 2**. Its predictions for the MagPerf loop are **Class 3**.

## M5 - Beats needed to detect a change in pulse amplitude

| Field | Content |
|---|---|
| 1. Inputs | Per-beat SNR s = open-vessel pulse amplitude / per-beat noise sd; fractional change to detect delta (from M4); alpha = 0.05 (two-sided); power = 0.80; beat rate 1.0 Hz (60 bpm, `BEAT_BPM` in the Step 2 firmware `inputs/2026-10-17-firmware-MagPerfStep2.ino`; later firmware may differ). |
| 2. Output | Beats (and minutes) needed **per condition** (open and blocked each). |
| 3. Data | **Illustrative** SNR 0.0037 = best-case 25 ppm Rp pulse (the 10 MHz upper-limit case in `research/analysis/signal-estimate.md`, SIMULATED; the same case is 5-15 ppm at the 2-6 MHz scenarios) / 6,828 ppm (380/55,650 counts, PROJECT.md s.6, onboard coil). **The 6,828 ppm is NOT per-beat noise.** It is the spread between separate baseline readings, i.e. drift (`signal-estimate.md` item 8; PROJECT.md s.6 "drifts"). A per-beat amplitude also averages many samples, so even a true per-sample sd would overstate the per-beat sd (by about the square root of samples per beat). **The true per-beat noise is UNMEASURED** (NEEDS-FROM-TEAM #14). The other SNR values (0.1-3) are a sweep. |
| 4. Assumptions | Independent beats (white noise); normal per-beat amplitude estimates; equal noise in both conditions. **Channel: Rp only** (see 9 for why LHR is not modeled here). |
| 5. Method | Two-sample comparison of means: N = 2 (z_0.975 + z_0.80)^2 / (delta s)^2 = 15.7 / (delta s)^2. |
| 6. Training/testing | None. |
| 7. Performance | Not applicable (planning tool). |
| 8. Uncertainty | N scales as 1/s^2, so a 2x error in noise is a 4x error in N. At s = 1 and a full block (delta = 1), about **16 beats** (about 16 s at 60 bpm) per condition. At s = 0.1, about 1,600 beats (about 26 min). At the illustrative s = 0.0037 the formula gives about 1.15 million beats (about 13 days). **This is not a detectability result**: it treats between-baseline drift as if it were per-beat noise, which it is not (see 3). It only shows that *if* the per-beat noise were that large, beat averaging alone could not close the gap. The real answer waits for the measured per-beat noise (NEEDS-FROM-TEAM #14). **Why RESEARCH-QUESTION.md s.6 gives about 670,000 beats from the same inputs:** it uses a one-condition 3-sigma rule, N = (3/s)^2 = 9/s^2. M5 compares two conditions (open vs blocked, each with its own noise) at alpha 0.05 and power 0.8, N = 15.7/(delta s)^2. Different criteria, same message; both are illustrative. |
| 9. Limitations | Real Rp noise includes drift (red noise), so averaging helps less than this formula assumes. PR #39 found the off-beat noise floor 2.25-2.5x the white-noise value on simulated data, which would mean about 5-6x more beats. The 25 ppm figure is the 10 MHz upper-limit case. Eddy loss scales about with f^2, but the coil's own loss also rises with f (Rs = omega L / Q), so at fixed Q the fractional Rp change scales about with f. At the 2-6 MHz external-coil scenarios the same case is 4.94-14.83 ppm (`signal_estimate.py`, SIMULATED), so N rises by (25/14.83)^2 = about 3x to (25/4.94)^2 = about 26x. The real factor needs the measured frequency and Q (NEEDS-FROM-TEAM #6, #9). **Why Rp only, not LHR:** PROJECT.md s.6 calls LHR the sensitive channel (9/382,549 counts, about 23.5 ppm, also between-baseline). But the eddy-current part of the LHR change is smaller than the Rp part by about (a/delta)^2/10, about 10^-4 counts or less (`signal-estimate.md` item 6), so an eddy-current LHR pulse is effectively zero. Any LHR pulse seen on the bench is most likely capacitive coupling or motion (PR #25; the hand test moved LHR **down**, the capacitive sign). M2's contrast scaling does not apply to such a pulse. The M5 formula itself is generic: plug in a measured LHR per-beat SNR to plan LHR runs, but the result then describes a capacitive/motion signal, not magnetic induction. |
| 10. Validation needed | Record one steady run (phantom still, servo off, 5-10 min; NEEDS-FROM-TEAM #14). Measure the external-coil per-beat SNR for Rp and LHR with the #22 pipeline (`lockin_noise`), plug it in here, and use the result to set the number of beats per run **before** collecting data (pre-registration). |

---

## Not done yet (depends on #30 / other PRs)

- Models that use Phase 5 dataset outputs (#30: Hillsborough ACS baseline). These are population/access projections, not sensor models, and will be labeled PROJECTED. Waiting for #30 to merge.
- Replace the illustrative SNR in M5 with MEASURED external-coil per-beat noise once bench data exists (NEEDS-FROM-TEAM #3, #14).
- Quantify M1's frequency correction (beta dispersion) at the real coil frequency (NEEDS-FROM-TEAM #6, #9).
- Add M1-M4 rows to `deliverables/datasets/RELATIONSHIP-MATRIX.md` together with role 2 (#30 asks for this).

## What MagPerf can and cannot claim from these models

- Can say: "Physics predicts that the coil's pulse signal depends on the conductivity contrast between the vessel and its surroundings, and that a downstream blockage removes the pulse while an upstream position sees it grow. We designed bench tests to check both."
- Cannot say: anything about detecting PE in patients, or any accuracy or sensitivity figure. No model here has been validated against measured data.
