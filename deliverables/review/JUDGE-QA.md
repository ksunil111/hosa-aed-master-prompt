# Judge Q&A: the 10 hardest questions (Phase 11, issue #36)

Updated by p3-codex takeover, 2026-12-08, against the merged v1 poster, its numbers table, and Round Two script. GOAL.md section 14 asks for the ten questions a skeptical physician or biomedical researcher is most likely to ask, with honest answers. Every number points to the file or script it comes from. **Update the answers if external-coil data is added.** The only bench observations currently documented are onboard-coil tests.

Labels: MEASURED (team bench data), MODELED / SIMULATED (our physics scripts), REAL-WORLD (published sources).

---

### 1. "Does your sensor actually detect a pulmonary embolism?"
**No, and we do not claim it does.** Vascera is a bench study. It asks whether a low-cost coil sensor can measure a per-beat volume pulse in a saline flow phantom and distinguish pulsing from a clamped, non-pulsing segment (`deliverables/RESEARCH-QUESTION.md` s.2). PE is the motivation only. A chest application would require sensing through ribs, muscle, and air-filled lung, while the modeled signal falls steeply with depth (Q3). A possible future research direction is limb blood-volume pulse monitoring; older electrical impedance plethysmography studies evaluated leg DVT, but they do not validate Vascera (RESEARCH-QUESTION.md s.4: Heijboer 1993, 985 patients; Wells 1995, 495 patients).

### 2. "What does the coil actually measure? Is it blood magnetism or iron?"
**It measures conductivity, not magnetism.** The coil's changing field drives tiny circular currents (eddy currents) in salty fluid. These waste energy, and the LDC1101 chip reports the loss as Rp. Blood's magnetism (from hemoglobin iron) is about 660-1,330 times weaker than the conductivity effect at 1-2 MHz (`deliverables/PROJECT-RECONSTRUCTION.md` s.4, DERIVED). A clot does not change how salty blood is, so the sensor cannot "see" the clot itself. It can only see whether the vessel is still pulsing (RESEARCH-QUESTION.md s.4, "What we will NOT claim").

### 3. "How deep can it see? Pulmonary arteries are many centimeters deep."
**Not deep. This is the main physical limit.** The field of a loop falls about as 1/distance^3, so the eddy-current power falls about as 1/distance^6 (PROJECT-RECONSTRUCTION.md s.4). Our best-case model (balloon in air, 5 cm coil, Q = 30) predicts a per-beat Rp change of about **4.9-14.8 ppm at 3 cm** and **0.6-1.7 ppm at 5 cm** for 2-6 MHz (`research/analysis/signal_estimate.py` with the 2/4/6 MHz scenarios from PR #54, SIMULATED). That is why our test distances are 3 / 5 / 7 cm and why we expect detection, if any, only at the shortest distance.

### 4. "Is the signal bigger than the noise?"
**Not yet shown, and the numbers say it will be hard.** On the onboard coil, the Rp spread between baseline steps was about 380 counts, about **6,800 ppm** of Rp (MEASURED, 2026-10-24, PROJECT.md s.6). The modeled per-beat signal at 3 cm is about 5-15 ppm (Q3). Averaging N beats lowers random noise by sqrt(N). *If* the 6,800 ppm spread were random per-beat noise, averaging would need millions of beats. It is not: it is drift between separate baseline steps, so this is **not a detectability result** (MODEL-DOCS.md M5, field 8). The true per-beat noise is **UNMEASURED** (NEEDS-FROM-TEAM #14), for the onboard coil and for the external coil. The first bench test (Test 0, RESEARCH-QUESTION.md s.6) measures exactly this. If the noise floor is too high, we will report a negative result honestly.

### 5. "Your hand test shows a big response. Isn't that the sensor working?"
**It shows a proximity response, but it does not establish the sensing mechanism.** A hand at 2 cm lowered the reported LHR field by about 50 counts, and at 1 cm by about 91 counts (MEASURED, PROJECT.md s.6). The sign is consistent with a possible capacitive contribution, but the firmware mapping for that field is unresolved, so the mechanism is not established (PROJECT-RECONSTRUCTION.md s.4; NEEDS-FROM-TEAM #16). Separately, the 2026-10-30 logbook says saline and distilled-water bags had similar 3-4% Rp drops, with no saline-specific change above drift; the raw CSV is absent and the bag-test mechanism is UNCONFIRMED. These observations do not establish a conductivity-specific response.

### 6. "How do you know the signal is from conductivity and not from motion or capacitance?"
**With planned controls that test different explanations** (RESEARCH-QUESTION.md s.6): distilled water instead of saline, an air-pulsed balloon for motion, and a known metal target moved by the same servo as a positive control (Test 0b). The team lead selected a **solid, grounded** shield; its material and placement are UNDOCUMENTED. A model shows that *if* metal foil lies between coil and phantom, it would also block nearly all of the magnetic signal, retaining about 3.3e-7 to 8.8e-4 across the poster's modeled frequency and distance range (`research/analysis/shield_attenuation.py`, MODELED, PR #59; `deliverables/review/OPEN-DISPUTES.md`). An on/off comparison with in-path metal would therefore not by itself separate capacitive and magnetic effects. The modeled alternatives are a grounded resistive film in the path or metal behind the coil, subject to bench validation. This is a design risk, not a measured result.

### 7. "Saline in a plastic tube is not blood in a body. Why should we believe the phantom?"
**It is a simplified model, chosen to match conductivity, not anatomy.** We use 0.45% saline for blood, 0.35% for muscle and 0.1% for lung (PROJECT.md s.4). Saline has no red cells, so it misses the hematocrit effect: model M1 predicts about -2.2% conductivity per hematocrit point near 45% (`deliverables/models/MODEL-DOCS.md` M1, SIMULATED). What the coil sees is the **contrast** between vessel and surroundings. With 0.45% inside 0.35%, a 2% mixing error changes the pulse signal by about 10% (MODEL-DOCS.md M2). The phantom has no breathing, no body movement, no bone or air, and a servo instead of a heart. Every one of these differences would make a real body harder, not easier.

### 8. "Does a blocked vessel really stop the pulse your coil sees?"
**Only in the right place.** Our two-balloon model of the flow loop predicts that with a full block, the balloon **after** the clot drops to 1-4% of its open pulse, but the balloon **before** the clot **rises** 2.0-3.9 times (MODEL-DOCS.md M4, SIMULATED). A coil over both balloons can see almost no change. So the sensor must sit downstream of the blockage, and the phantom geometry must be documented (NEEDS-FROM-TEAM #10, #12). In a body, a vessel just upstream of a clot can still pulse strongly. This is one reason Vascera cannot be a stand-alone test.

### 9. "How does this compare with D-dimer, CT angiography and ultrasound?"
**It does not compete with them.** CT pulmonary angiography is an established imaging test for PE; D-dimer and clinical scores help determine who needs further testing (`deliverables/LITERATURE-REVIEW.md`, ESC 2019 guideline; citation verification is documented in the merged bibliography). Impedance plethysmography, a related electrical method, was **less accurate than ultrasound** for leg clots: sensitivity 77% vs 90%, specificity 93% vs 98% (Wells 1995, RESEARCH-QUESTION.md s.4). Any future value of Vascera would be a hypothesis about contact-free pulse monitoring, not a finding or replacement for diagnostic tests.

### 10. "Your poster shows simulated data. Isn't that misleading?"
**Every number is labeled MEASURED, SIMULATED, MODELED or PROJECTED, in file names and figure titles** (AGENTS.md research rules; `scripts/check.py` enforces labels on result files). Models are used for three honest jobs: predicting the signal size *before* measuring it, choosing the test distances and number of beats, and testing the analysis code before real data arrives. No simulated value is presented as a bench or patient measurement. The only MEASURED data so far are onboard-coil tests (PROJECT.md s.6); external-coil data are still pending (issue #52).

---

## Weaknesses we say out loud
- No external-coil data yet. The core result is still to come.
- The modeled 3 cm signal (5-15 ppm) is about 450-1,400 times smaller than the measured onboard-coil Rp spread (6,800 ppm; spread between baselines, not per-beat noise) (Q4).
- The hand-test LHR sign is consistent with a possible capacitive contribution, but its mapping and mechanism are unresolved. The Oct 30 bag-test mechanism is UNCONFIRMED; no saline-specific Rp change above drift was reported (Q5).
- The selected solid shield, if it is metal between coil and phantom, would block the signal we want (Q6).
- The firmware that produced the Oct 24-30 numbers is not in the repo. The supplied Step 2 sketch reads 16-bit L_DATA, which cannot give the reported ~382,549 LHR counts (NEEDS-FROM-TEAM #16, PR #59).

See `deliverables/review/LIMITATIONS.md` for the full list.
