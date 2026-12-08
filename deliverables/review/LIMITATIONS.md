# Limitations (Phase 11, issue #36)

Updated by p3-codex takeover, 2026-12-08, against the merged v1 poster and Round Two script. Short, honest list for judges. Each item says what it affects and what evidence would address it. Re-check if external-coil data is added.

## A. Data we do not have yet
| # | Limitation | Effect | What fixes it |
|---|---|---|---|
| A1 | No external-coil bench data in the repo; issue #52 is closed but the data are still absent | The research question (RESEARCH-QUESTION.md s.2) is not yet answered | Bench CSVs from the team (NEEDS-FROM-TEAM #3) |
| A2 | Per-beat noise is UNMEASURED. The 6,800 ppm Rp figure is step-to-step spread on the onboard coil and includes drift (PROJECT.md s.6) | The beats-needed estimates (MODEL-DOCS.md M5) could be off by a large factor in either direction | One steady 5-10 min recording, servo off (Test 0; NEEDS #14) |
| A3 | Coil frequency, coil inductance and installed tank capacitor are unconfirmed. Models use 2/4/6 MHz scenarios (C4 = 330 pF per the 2026-10-30 logbook) | Modeled signal scales about linearly with frequency at fixed Q, so a 3x frequency error is a 3x signal error | Measure L, or log LHR with known SENSOR_DIV (NEEDS #6, #9) |
| A4 | The firmware that produced the Oct 24-30 data is not in the repo. The supplied Step 2 sketch reads 16-bit L_DATA (max 65,535), not the ~382,549 LHR counts reported | The LHR channel's settings and the onboard-coil frequency estimate rest on assumptions | Team uploads that firmware (NEEDS #16, PR #59) |
| A5 | Small sample: the hand test is one session, one person, with one reading per hand condition (PROJECT.md s.6) | No inferential comparison or repeatability estimate for the hand response; the baseline prediction interval does not address this | Repeat hand conditions across runs and days; use the measured Test 0 noise for planning |

## B. Physics limits
| # | Limitation | Effect |
|---|---|---|
| B1 | Signal falls steeply with depth: field about 1/d^3, eddy power about 1/d^6 (PROJECT-RECONSTRUCTION.md s.4) | Modeled 3 cm signal is 5-15 ppm; at 5 cm 0.6-1.7 ppm (signal_estimate.py, SIMULATED). Deep targets such as pulmonary arteries are out of reach for this design |
| B2 | The modeled eddy-current signal is small. The hand-test LHR sign is consistent with a possible capacitive contribution, but the firmware mapping is unresolved and the mechanism is not established. The Oct 30 bag test showed no saline-specific Rp change above drift; its mechanism is UNCONFIRMED and the raw CSV is absent (PROJECT.md s.6; JUDGE-QA Q5) | These observations do not establish the signal mechanism. Compare saline, distilled water, air-motion, and positive-control runs after measuring the external-coil noise floor |
| B3 | The sensor sees per-beat **volume** change, not flow or clot material | Cannot tell low flow from no flow if the vessel still pulses. Upstream of a block, the pulse can **rise** (MODEL-DOCS.md M4) |
| B4 | A solid metal sheet between coil and phantom would block the magnetic signal as well as alter capacitive coupling: modeled retention is 3.3e-7 to 8.8e-4 across 0.9-6 MHz and 3-7 cm (shield_attenuation.py, MODELED, PR #59). Shield material and placement are UNDOCUMENTED | An on/off test with in-path metal does not isolate the two paths. The modeled alternatives are grounded resistive film in the path or metal behind the coil, subject to bench validation. See OPEN-DISPUTES.md |
| B5 | The onboard coil stays in parallel with the external coil | Part of the field energy stays in the board coil, which dilutes the signal (PROJECT-RECONSTRUCTION.md s.3) |

## C. Phantom vs body
| # | Limitation | Effect |
|---|---|---|
| C1 | Saline has no red cells | Misses the hematocrit effect (about -2.2% conductivity per hematocrit point near 45%, MODEL-DOCS.md M1) and flow-dependent blood conductivity (M3, qualitative only) |
| C2 | Signal depends on vessel-to-background contrast | With 0.45% in 0.35% saline, a 2% mixing error changes the pulse signal about 10% (M2). Batch conductivity checks are not documented (NEEDS #13) |
| C3 | No breathing, body motion, bone, air-filled lung, skin or fat | Each adds noise or distance in a real body. Bench results do not transfer to people |
| C4 | Servo-and-syringe beat, two balloons and a clamp | Lumped model of a circulation, not a vascular tree. Geometry and stroke details are undocumented (NEEDS #10, #12) |

## D. Clinical and scope limits
- Vascera is **not a diagnostic device** and makes no diagnostic claim (CLAUDE.md; RESEARCH-QUESTION.md s.4).
- No human or animal testing. Any future human study needs IRB/SRC approval and is out of scope.
- The closest clinical relative, impedance plethysmography, was less accurate than ultrasound for leg clots (sensitivity 77% vs 90%, specificity 93% vs 98%; Wells 1995 in RESEARCH-QUESTION.md s.4). This history does not establish clinical performance for Vascera.
- Local Florida and Tampa Bay PE rates, imaging capacity, wait times, travel times, and diagnostic delays are not established by the evidence in this repo (CLINICAL-DEMOGRAPHICS.md; TAMPA-BAY-ACCESS-EVIDENCE.md). The project makes no local-burden or access-gap claim.

## E. Process limits
- Models are SIMULATED and validated only against textbook formulas and unit tests, not against bench data.
- The completed analysis pipeline has been exercised on simulated data, not on Vascera bench data. Its completion (issue #63) does not validate models or answer the poster's measurement question.
