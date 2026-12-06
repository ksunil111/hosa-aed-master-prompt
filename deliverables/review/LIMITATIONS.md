# Limitations (Phase 11, issue #36)

Draft by Agent 5 (p3-claude), 2026-12-06. Short, honest list for the poster's Limitations box and for judges. Grouped by type. Each item says what it affects and what would fix it. Re-check after external-coil data arrives (issue #52).

## A. Data we do not have yet
| # | Limitation | Effect | What fixes it |
|---|---|---|---|
| A1 | No external-coil bench data in the repo | The research question (RESEARCH-QUESTION.md s.2) is not yet answered | Bench CSVs from the team (#52, NEEDS-FROM-TEAM #3) |
| A2 | Per-beat noise is UNMEASURED. The 6,800 ppm Rp figure is step-to-step spread on the onboard coil and includes drift (PROJECT.md s.6) | The beats-needed estimates (MODEL-DOCS.md M5) could be off by a large factor in either direction | One steady 5-10 min recording, servo off (Test 0; NEEDS #14) |
| A3 | Coil frequency, coil inductance and installed tank capacitor are unconfirmed. Models use 2/4/6 MHz scenarios (C4 = 330 pF per the 2026-10-30 logbook) | Modeled signal scales about linearly with frequency at fixed Q, so a 3x frequency error is a 3x signal error | Measure L, or log LHR with known SENSOR_DIV (NEEDS #6, #9) |
| A4 | The firmware that produced the Oct 24-30 data is not in the repo. The supplied Step 2 sketch reads 16-bit L_DATA (max 65,535), not the ~382,549 LHR counts reported | The LHR channel's settings and the onboard-coil frequency estimate rest on assumptions | Team uploads that firmware (NEEDS #16, PR #59) |
| A5 | Small samples: the hand test is 8 steps, one session, one person (PROJECT.md s.6) | No confidence intervals or repeatability yet | Repeats across days; power analysis from Test 0 noise |

## B. Physics limits
| # | Limitation | Effect |
|---|---|---|
| B1 | Signal falls steeply with depth: field about 1/d^3, eddy power about 1/d^6 (PROJECT-RECONSTRUCTION.md s.4) | Modeled 3 cm signal is 5-15 ppm; at 5 cm 0.6-1.7 ppm (signal_estimate.py, SIMULATED). Deep targets such as pulmonary arteries are out of reach for this design |
| B2 | Saline and tissue conduct weakly | The eddy-current signal is small compared with capacitive coupling, which dominated the hand and bag tests (JUDGE-QA Q5) |
| B3 | The sensor sees per-beat **volume** change, not flow or clot material | Cannot tell low flow from no flow if the vessel still pulses. Upstream of a block, the pulse can **rise** (MODEL-DOCS.md M4) |
| B4 | A solid metal shield between coil and phantom blocks the magnetic signal as well as capacitive coupling: foil keeps about 1e-3 to 3e-7 of it at 0.9-6 MHz (shield_attenuation.py, MODELED, PR #59). Shield material and placement are UNDOCUMENTED | A shield on/off test with in-path metal foil cannot separate the two paths. Grounded resistive film (10-100 ohm/sq) in the path would; metal behind the coil stays out of the path. See OPEN-DISPUTES.md |
| B5 | The onboard coil stays in parallel with the external coil | Part of the field energy stays in the board coil, which dilutes the signal (PROJECT-RECONSTRUCTION.md s.3) |

## C. Phantom vs body
| # | Limitation | Effect |
|---|---|---|
| C1 | Saline has no red cells | Misses the hematocrit effect (about -2.2% conductivity per hematocrit point near 45%, MODEL-DOCS.md M1) and flow-dependent blood conductivity (M3, qualitative only) |
| C2 | Signal depends on vessel-to-background contrast | With 0.45% in 0.35% saline, a 2% mixing error changes the pulse signal about 10% (M2). Batch conductivity checks are not documented (NEEDS #13) |
| C3 | No breathing, body motion, bone, air-filled lung, skin or fat | Each adds noise or distance in a real body. Bench results do not transfer to people |
| C4 | Servo-and-syringe beat, two balloons and a clamp | Lumped model of a circulation, not a vascular tree. Geometry and stroke details are undocumented (NEEDS #10, #12) |

## D. Clinical and scope limits
- MagPerf is **not a diagnostic device** and makes no diagnostic claim (CLAUDE.md; RESEARCH-QUESTION.md s.4).
- No human or animal testing. Any future human study needs IRB/SRC approval and is out of scope.
- The closest clinical relative, impedance plethysmography, was less accurate than ultrasound for leg clots (sensitivity 77% vs 90%, specificity 93% vs 98%; Wells 1995 in RESEARCH-QUESTION.md s.4). A coil version would likely share that limit.
- Local (Florida, Tampa Bay) PE rates, imaging access and diagnostic delays are UNDOCUMENTED in this repo (CLINICAL-DEMOGRAPHICS.md). The project makes no local-burden or access-gap claim.

## E. Process limits
- Models are SIMULATED and validated only against textbook formulas and unit tests, not against bench data.
- The bench analysis pipeline has been run only on SIMULATED data so far (`research/analysis/bench_analysis.py`).
- RESEARCH-QUESTION.md H4 and Test 4 still describe a **slotted** grounded shield. The team lead's 2026-12-06 decision is a **solid** grounded shield. H4 needs rewording to match (see B4).
