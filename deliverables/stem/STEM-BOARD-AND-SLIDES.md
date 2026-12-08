# STEM Fair Board and Presentation

**Status: DRAFT; PENDING REAL BENCH DATA.** This outline is for the
Vascera bench/phantom project. It does not present predictions or simulations
as experimental results.

## 1. Problem

Pulmonary embolism is the clinical motivation. Vascera is a research
prototype that does not detect PE or clots. The bench question is whether an
inductive coil can detect the per-beat volume pulse in a pulsatile saline
phantom at 3, 5, and 7 cm.

**Display label:** PENDING REAL BENCH DATA.

## 2. Question and hypotheses

Primary HOSA/STEM question: in a pulsatile saline phantom, can the external-coil
sensor detect a per-beat Rp pulse and distinguish a pulsing downstream segment
from a non-pulsing segment?

- H1: detectability of the Rp beat-frequency amplitude.
- H2: change with distance.
- H3: conductivity versus motion/capacitance controls.
- H4: shield effect, with solid/grounded shielding under test.
- H5a: held-out run-level classifier AUC > chance.
- H5b: whether the primary model beats a simple Rp-SNR threshold.

## 3. Physics prediction

The fixed-Q balloon-in-air model predicts roughly 4.94 to 14.83 ppm dRp/Rp at
3 cm across 2, 4, and 6 MHz scenarios. This is a **MODELED** scenario, not a
measurement or detection limit.

The predicted signal falls steeply with distance. The real external-coil noise
floor and coil frequency remain undocumented.

## 4. Methods

- LDC1101 with external coil; saline loop with servo-driven pulse.
- Predefined distances: 3, 5, and 7 cm.
- Pump both pulsing and non-pulsing states; clamp downstream geometry must be
  documented.
- Controls: noise floor, moving metal-disc positive control, distilled water,
  air-pulsed balloon, and shield characterization.
- Positive-control gate: 30 beats per run, Rp and LHR SNR >= 5, frequency
  within the registered tolerance, and Rp half-wave correlation r >= 0.8.

**Display label:** PLAN / PENDING REAL BENCH DATA.

## 5. Results

Leave this panel with one of these outcomes after real runs:

- **MEASURED:** depth curve of Rp/LHR beat amplitude versus noise.
- **MEASURED:** pulsing versus non-pulsing ROC/AUC per distance.
- **MEASURED:** positive/negative controls and session eligibility.
- **PENDING:** no result should be claimed until the external-coil CSVs exist.

No simulated chart may be shown beside measured data without separate labels.

## 6. Mechanism

Report each control separately:

- Distilled water: conductivity response versus capacitance remains uncertain
  if saline and distilled water behave similarly.
- Air-pulsed balloon: motion effect.
- Metal-disc positive control: pipeline and setup response.
- Shield: magnetic and capacitive paths may both change if metal is in the signal
  path; infer shielding only after the material, thickness, placement, and
  grounding are documented.

## 7. Limitations

- External-coil noise floor and real coil frequency: undocumented.
- Phantom geometry and shield configuration: undocumented.
- Salt-water phantom is not blood or a body.
- Small-n and session-level analysis can make conclusions descriptive.
- Sensor measures per-beat volume change, not flow or clot material.
- No diagnostic claim, human testing, or animal testing.

## 8. Next steps and safety

Before further experimentation, identify the selected fair, category, SRC
requirements, forms, and display rules. Document low-voltage supply and exact
electronics, servo pinch points, enclosure, saline/electronics separation, and
spill controls. Do not display liquids or active internet/QR features unless
the actual fair permits them.

Next data steps: external-coil noise floor, positive control, depth curve,
real Test 2 runs, and C1-C9 ML pipeline validation.
