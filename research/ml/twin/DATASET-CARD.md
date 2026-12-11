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
python research/ml/twin/cohort.py --full --cohort stress60,monitoring   # manifests only
```
`--fast` took about 2 minutes on one laptop core (main 94 s, stress 19 s; 135 MB).
Output (gitignored, rebuilt from the seed): `research/ml/cohort/<cohort>-<fast|full>-SIMULATED/`
with `manifest.csv` (one row per patient) and one `<patient_id>-SIMULATED.npz` per patient.
Seeds follow PREREG section 1 (main 1, stress 3, normal-monitoring 4); the 60-min subset uses
seed 5 (not in PREREG yet). Patient i always gets the same draws, whatever the
cohort size. Only `--full` results are reported (PREREG section 1).

Four cohorts:

| Cohort | n (full) | Record | Use (PREREG) | Stored |
|---|---|---|---|---|
| `main` | 2,000 | 10 min | ML-2 train / calibration / test (2.1) | .npz per patient |
| `stress` | 700 | 10 min | held-out headline test (2.2) | .npz per patient |
| `stress60` | 400 (100 per severity) | 60 min, onset at 15 min | time to alarm, sensitivity at the budget (4, 5) | manifest; `simulate_patient` on demand |
| `monitoring` | 200 patient-days | 24 h in 1-h chunks | conformal alarm budget, 50% calibration / 50% test (2.3) | manifest; `monitoring_day` on demand |

To regenerate any record: `specs = cohort.cohort_specs(cohort.config(name, fast=False))`, then
`cohort.simulate_patient(spec, cache)` or `for start, rec in cohort.monitoring_day(spec, cfg, cache)`.
A monitoring day costs about 2 s per simulated hour on one core (so about 3 h for all 200 days;
run patients in parallel).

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
4. A monitoring day is 24 one-hour chunks. The sensor noise and drift carry over between chunks
   (to within one Rp code), and so do posture and lift-off changes. The heart and breathing rhythm
   restart at each chunk edge: a one-sample jump the size of a normal breath (up to a few thousand
   ppm), once an hour. Hard-negative patients get one look-alike event in an hour with
   probability 0.5.
5. A posture shift runs the same patient twice (body before and after the sideways move), blends
   the two over the move, and adds the step in the resting level between the two positions.

Rules from PREREG 2.1: the first 2 minutes are event-free (self-baseline); onsets are uniform from
3:00 to 7:30 in 10-min records, so the last 60 s always starts at least 90 s after onset; splits are
by patient, stratified by type.

## 6. Parameter distributions
Section "Cohort (M-15)" of `ASSUMPTIONS.md` lists every range. `python research/ml/twin/cohort_plots.py`
draws the settings of all four `--full` cohorts (no physics, about 3 s) and writes
`examples/cohort-distributions-SIMULATED.csv` (n, min, 10th/50th/90th percentile, max per setting;
counts per category) and the small-multiples preview
`research/figures/twin-cohort-distributions-SIMULATED.png` (ISEF data book; not a poster figure).
`--check` and `tests/test_twin_cohort_plots.py` keep the table in step with the seeds.

Drawn counts (types are drawn per patient, so they scatter around the shares):
- `main`: 793 normal, 836 perfusion loss (207 / 195 / 209 / 225 at severity 0.25 / 0.5 / 0.75 / 1.0),
  371 hard negatives.
- `stress`: 94 normal, 332 perfusion loss (all at 0.75), 274 hard negatives (expected from the
  shares: 105 / 315 / 280).
- `stress60`: exactly 100 per severity (cycled), onset at 15 min.
- `monitoring`: 84 normal and 116 hard-negative patient-days. Their look-alike events are drawn
  hour by hour, so the patient-level onset is not used and is left out of the table.
Grid-snapped settings (depth, lift-off, offset; 5 mm) have half-height end bins: rounding a uniform
draw gives the two end values half the share.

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

## 8. Still to come
The measured `--full` run time and n, and real BIDMC rhythms (M-13).
