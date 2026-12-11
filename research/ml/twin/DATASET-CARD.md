# DATASET-CARD: VasceraTwin virtual cohorts (SIMULATED)

A "datasheet for datasets" (MISSION.md 8.6, 9.1): what these cohorts are, how they are made, and
what they are **not**. Every record is **SIMULATED** by `research/ml/twin/cohort.py`. No human or
animal data is in it.

## 1. Purpose
Training and testing data for the ML program (PREREG sections 2-6): the lost-pulse detector (ML-2),
time to alarm (ML-3), the alarm budget (ML-6) and the Detectability Atlas (ML-8). The cohorts let us
ask "if the physics and our hypothesis hold, can the pad's signals separate a lung region that lost
its heartbeat blood pulse from a normal one, and from look-alikes?" They cannot show that real lungs
behave this way (PREREG section 0, simulation circularity).

## 2. How to make it
```
python research/ml/twin/cohort.py --fast   # code check: main 200 x 5 min, stress 60 x 5 min
python research/ml/twin/cohort.py --full   # reported: main 2,000 x 10 min, stress 700 x 10 min
```
Output (gitignored, rebuilt from the seed): `research/ml/cohort/<cohort>-<fast|full>-SIMULATED/`
with `manifest.csv` (one row per patient) and one `<patient_id>-SIMULATED.npz` per patient.
Seeds follow PREREG section 1 (main 1, stress 3). Patient i always gets the same draws, whatever the
cohort size. Only `--full` results are reported (PREREG section 1).

## 3. What one record holds
- 100 Hz, 4 coils (`left`, `right` under each lung; `middle` over the spine and aorta, the reference
  and beat clock; `drift`, facing away from the patient, the drift reference).
- Two channels per coil: `rp_<coil>` = dRp/Rp (fractional change of the LDC1101 Rp reading vs the
  patient's own resting state, quantized to whole Rp codes) and `lhr_<coil>` = dLHR/LHR (= df/f).
- NaN = a reset gap (the ESP32 restarted; no samples). Features must handle NaN.
- The values are float32 fractions (1e-6 = 1 ppm).

## 4. Manifest columns
Labels: `type` (normal / perfusion_loss / hard_negative), `hard_negative` (its kind), `region`
(e.g. `lung_left_lower`), `side`, `severity`, `onset_s`, `split`.
Simulator-only settings (**analysis only, never features**, PREREG section 1 leakage rule c):
`depth_mm`, `lift_off_mm`, `posture_dx_mm`, `f0_hz`, `q_loaded`, `noise_u`, `noise_mult`, the
coupling settings, every `phys_*` rhythm setting, `ramp_s`, `redistribution`, `hn_size`,
`hn_extra`, `background_events`, `coverage_left`, `coverage_right` and the seeds.
`coverage_<coil>` = share of that coil's lung sensitivity inside the affected region (PREREG 2.1;
effective severity = severity x coverage of the same-side coil).

## 5. How it is made (one patient)
1. Draw the patient (`sample_patient`): anatomy, tank, noise, rhythm, type and event. Ranges are in
   `ASSUMPTIONS.md`, section "Cohort (M-15)".
2. Build the voxel back (`phantom.py`, 4 mm) and the coil weights (`signals.coil_weights`), cached
   per anatomy.
3. Run the twin (`signals.simulate_pad`): physiology drivers, body motion (breathing, BCG, lift-off),
   lung air and blood mixing (`tissue.py`, Gabriel 1996 based), sensor noise, drift and events.
4. A posture shift runs the same patient twice (body before and after the sideways move), blends
   the two over the move, and adds the step in the resting level between the two positions.

Rules from PREREG 2.1: the first 2 minutes are event-free (self-baseline); onsets are uniform from
3:00 to 7:30 in 10-min records, so the last 60 s always starts at least 90 s after onset; splits are
by patient, stratified by type.

## 6. Parameter distributions
Section "Cohort (M-15)" of `ASSUMPTIONS.md` lists every range. Plots of the drawn distributions
(small multiples for the ISEF data book) come in M-15 part 2.

## 7. Known gaps (what this cohort is NOT)
- No real lung pathology. A "perfusion loss" is the team's hypothesis written into the twin: one
  region's heartbeat blood pulse drops by the severity, and its breathing stays the same.
- Idealized geometry: layered back, superellipsoid lungs, a cylinder aorta; no pleural effusion,
  no obesity or chest-shape extremes, no scoliosis, no arrhythmias.
- Conductivities come from the literature (Gabriel 1996) and a lung mixing rule; the lung mixing
  exponent alone changes the lung pulse about 3x (M-11).
- Rhythms are parametric (M-13 will add real BIDMC timing). The capacitive coil-face term is off
  and shields are not modeled yet.
- BCG size, chest-wall blood pulse and the noise scenarios other than `onboard-measured` are team
  assumptions without a measured source. They set the detection margin, so they are swept.
- The twin is first-order (weak coupling, E = -j w A). It ignores charges at tissue boundaries.
- In this twin, the lost pulse is a small part of the beat band, and at depth the two lung coils
  see each lung almost equally (ASSUMPTIONS.md, "Findings from building the cohort"). Expect a hard
  detection problem, not an easy one.

## 8. Still to come (M-15 part 2)
The 60-min stress subset (onset at 15 min, at least 100 events per severity, PREREG 4), the
normal-monitoring cohort (at least 200 patient-days of 24 h, as feature streams, PREREG 2.3), the
distribution plots, and the measured `--full` run time and n.
