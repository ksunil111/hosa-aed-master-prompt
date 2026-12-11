# PREDICTIONS-BENCH.md - pre-registered bench predictions (SIMULATED / MODELED)

Written by `python research/ml/twin/bench_twin.py` before any external-coil or phantom data existed (mission/STATE.md reconciliation row 12; MISSION.md 8.7). Do not edit by hand: `--check` fails if this file differs from the script output. After merge the commit is tagged `bench-predictions-v1` and the hash is logged in mission/STATE.md. When real data lands, F19 plots these predictions against it, right or wrong.

Every number below is a model output (label: SIMULATED). The phantom geometry, tank frequency and Q are not documented yet (NEEDS-FROM-TEAM rows 4, 9, 10, 12), so each is a swept assumption; see `BenchConfig` and `SWEEP` in bench_twin.py.

## Nominal set-up
93 mm spiral (15 loops, 27.0-46.5 mm; twin inductance 22.5 uH), 1.85 MHz (the twin L with the logbook C4 = 330 pF; parasitic capacitance would lower it), loaded Q 30. Tub of 0.1% saline (8 cm deep, floor 1 cm above the coil face, the balloon held up inside the bath) with a 1 cm layer of 0.35% saline on the floor. Balloon of 0.45% saline, 3 cm across, on the coil axis; distance = coil face to the balloon's near side. 3.5 mL per stroke at 60 bpm, 300 beats. Sweep: frequency 1.85 / 2.74 / 4.0 MHz (C4 = 330 pF, C4 = 150 pF, the pad plan), Q 15/30/60, 1/3.5/5 mL reaching the balloon, balloon 2.5/3/4 cm across, distance to the near side or to the centre.

## P1. Per-beat Rp dip (pulsing, no shield)
| Distance | Nominal dRp/Rp | Range over the sweep | Nominal, in codes at Rp 55,600 |
|---|---|---|---|
| 3 cm | 6.1 ppm | 0.70 to 230 ppm | 0.34 codes |
| 5 cm | 1.4 ppm | 0.15 to 46 ppm | 0.076 codes |
| 7 cm | 0.38 ppm | 0.041 to 11 ppm | 0.021 codes |

Rp falls when the balloon fills (more saline, more eddy loss). The code column uses the onboard coil's baseline (55,600) only as a scale; the external coil's Rp code is unknown.

## P2. Shape with distance (the sharpest prediction)
The 7 cm pulse is 0.062 x the 3 cm pulse (5 cm: 0.22 x). Over the whole sweep this ratio stays within 0.046 to 0.067: frequency, Q and stroke volume cancel in it, so only the geometry moves it. If the measured 3/5/7 cm pulses fall off much more slowly than this, the signal is not eddy-current loss in the balloon (look at motion or capacitive pickup first).

## P3. Predicted beat SNR after 300 beats (benchlib.analyze_channel, the bench analysis itself)
| Distance | external-mid (primary) | external-optimistic | onboard-measured | clamped, external-mid |
|---|---|---|---|---|
| 3 cm | 3.9 (3.3-5.3) | 20 (15-23) | 1.4 (1.2-1.6) | 1.3 |
| 5 cm | 1.5 (1.0-2.0) | 4.5 (3.6-5.7) | 0.93 (0.55-1.3) | 1.2 |
| 7 cm | 1.3 (0.57-1.5) | 1.7 (1.3-2.5) | 0.92 (0.47-1.3) | 1.2 |

Median (10-90% over 8 noise seeds), nominal set-up. The three noise scenarios are artifacts.py's: `onboard-measured` is calibrated to the onboard coil, the two external ones are team assumptions until SV-T02 measures the real floor. SNR scales with the pulse, so the P1 range moves these numbers by the same factor. Read every SNR against the noise-only value: with no beat at all this estimator gives a median of 1.2 (the lock-in amplitude of pure noise is not zero), so values near it mean no beat.

## P4. Go/no-go criteria (SV-T08 to SV-T11), as predicted
- **SV-T08 (a), pulse at 5 cm, SNR >= 3:** predicted SNR 1.5 with external-mid noise; 0.93 with onboard-measured noise. Prediction at the nominal set-up: FAIL if the external coil reaches the external-mid floor; FAIL at the onboard noise level. With external-mid noise, SNR 3 needs a 5 cm pulse of about 2.8 ppm, inside the P1 range, so the outcome turns on the real Q, frequency and stroke.
- **SV-T09 (b), pulse vs motion:** moving the whole phantom 1 mm away raises Rp by 900 ppm (less loss) at 5 cm, so a 0.1 mm beat-locked motion gives 90 ppm, and the pulse is 0.015 x that (range 0.0082 to 0.29 x over the tub layout, floor gap and layer thickness). Prediction: FAIL (rule: pulse at least the scaled motion signal) whenever the spacer moves the whole tub, because the tub's own loss changes far more per mm than the balloon's pulse. Test B separates the two only if the spacer moves the balloon alone, a protocol question for the team.
- **SV-T10 (c), clamp:** if the measured balloon is downstream of the clamp, the clamped pulse is 4.6% of the open pulse at 5 cm (5% leak assumed; the bypass balloon 40 cm away adds almost nothing). Prediction: PASS (rule: at most 50%). If the measured balloon is upstream of the clamp, the model makes no prediction: the pulse there can stay or grow (NEEDS-FROM-TEAM row 12).
- **SV-T11 (d), shield on/off:** share of the eddy pulse that survives each shield at 5 cm:

| Shield | Pulse kept |
|---|---|
| none | 100% |
| resistive film 100 ohm/sq, grounded | 100% |
| slotted comb (eddy path assumed open; not modeled) | 100% |
| solid Al foil 16 um, grounded (assumed material) | 0.0073% |
| solid Cu 35 um, grounded (assumed material) | 0.00055% |

A solid metal sheet at these frequencies removes almost all of the eddy pulse, so a solid grounded shield is predicted to FAIL SV-T11 (rule: keep at least 50%); a grounded resistive film is predicted to PASS. The team's shield material is UNDOCUMENTED (reconciliation rows 4, 5); the comb is not modeled.

## P5. Which channel carries the pulse
Inside the bath the first-order L/LHR term cancels (balloon and bath saline have the same permittivity, so dLHR/LHR = 0 ppm); for a balloon in air it is 0.00016 x the Rp change, downward. The second-order eddy term is smaller still (about (a / skin depth)^2 / 10 of the loss term, signal_estimate.py). Prediction: the beat shows in Rp, and any eddy beat in L/LHR is below 0.1% of the Rp beat in ppm. A clear beat in L/LHR points to capacitive coupling or motion, not to eddy loss.

## P6. Balloon alone in air vs inside the bath
Inside the 0.1% bath the pulse is 0.76 x the same balloon in air (the stroke pushes aside bath saline, so only the conductivity difference counts). The muscle layer does not change the pulse in this model; it changes only the static reading (placing the whole phantom on the coil, nominal layout: 15,000 ppm).

## What would prove the model wrong
P2 (fall-off shape), P5 (Rp not LHR) and P6 (bath/air ratio) do not depend on the unknown frequency, Q or stroke volume. A clear miss on any of them falsifies the mechanism, not just a parameter. A miss on P1 or P3 alone most likely means a parameter is off (Q, frequency, balloon size or the real noise floor), which the bench values then pin down.

## Limits
Weak-coupling, first-order model; balloon as a sphere on the coil axis (an off-axis balloon gives a smaller pulse); tub as an equal-area cylinder; 25 C conductivities (about +2% per C); no capacitive term (MISSION.md 8.2 keeps it parametric); the solid-shield factor is the on-axis field through an infinite sheet (PR #59 method). Noise scenarios other than `onboard-measured` are assumptions.
