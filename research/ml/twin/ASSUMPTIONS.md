# VasceraTwin assumptions

## Coil geometry (M-10)

- **Team-specified geometry:** the external coil is treated as a 93 mm spiral
  with 15 turns. The modeled turn radii run linearly from 27.0 mm to 46.5 mm,
  matching `MISSION.md` section 3.3.
- **Model approximation:** each turn is represented as an ideal, zero-thickness
  circular loop. A 30-loop convergence run samples the same radial span while
  keeping the total ampere-turns fixed; it is a numerical-resolution check, not
  a claim that the physical coil has 30 turns.
- **Electrical assumption:** every modeled turn carries the same current. The
  field solver does not model the winding's wire width, spacing irregularities,
  resistance, skin effect, coil-tank loading, nearby conductors, or shielding.
- **Scope:** the Biot-Savart field and vector potential are quasi-static ideal
  coil calculations. They are not a calibrated prediction of the LDC1101's
  absolute `Rp` or `L/LHR` code. Later work must add the tissue geometry and
  sensitivity integral, then compare it with the repository's existing
  `research/analysis/signal_estimate.py` model.
- **Sign check:** a conductive target is represented as added positive parallel
  conductance. Circuit theory then requires the effective parallel resistance
  to decrease. This verifies direction only; it does not estimate a real target
  signal size.

## Artifacts and noise (M-14, `artifacts.py`)

All noise is SIMULATED, in the PREREG noise unit: ppm of Rp (dRp/Rp x 1e6) per
10-ms sample. Only the `onboard-measured` anchor comes from our own data. The
external-coil scenarios are team assumptions until external-coil data exists.

| Parameter | onboard-measured | external-mid | external-optimistic | Source / status |
|---|---|---|---|---|
| White noise per sample | 162 ppm | 50 ppm | 10 ppm | onboard = 9 codes (p3 report 2026-10-23, raw CSV not in repo; STATE.md row 1) / 55,600 codes (2026-10-24 MEASURED rows, `data/bench/onboard/`). Others: assumption |
| 1/f component (std over the record) | 80 ppm | 25 ppm | 5 ppm | Assumption |
| Random-walk drift | 150 ppm/sqrt(s) (about 200 codes RMS after 10 min) | 30 | 5 | onboard: chosen to sit mid-range of the 50-400-code between-run shifts (MISSION 3.5/8.5). Others: assumption |
| Temperature term (OU, tau 600 s) | 1,000 ppm | 300 ppm | 60 ppm | Assumption |
| Quantization | 1 code = 18 ppm | same | same | 1 / 55,600 |

- **Continuous axis** (Detectability Atlas): `noise_level(u)` interpolates
  every term geometrically from onboard-measured (u = 0) to
  external-optimistic (u = 1). Seven equal steps of u give the 7 log-spaced
  PREREG levels.
- **Sensor events** (hard negatives, swept rates per hour): drift steps 50-400
  codes (between-run range; the worst single case seen was about 4,200 codes
  in 10 min on 2026-11-08), rate 0-2 per hour; motion bursts 3-30 s at
  1,000-20,000 ppm, rate 0-8 per hour; ESP32 reset gaps 2-10 s of missing
  samples plus a new offset of up to +/-400 codes, rate 0-1 per hour (two
  restarts happened on 2026-10-30).
- **Known calibration gap (slow drift may be too gentle).** The 5 MEASURED
  2026-10-24 baselines (one value per step) have a spread of 378.5 codes
  (sample std). The `onboard-measured` slow terms give a median spread of
  only about 80 codes for 5 baselines 2 min apart and about 170 codes for
  10 min apart; 378 or more happens in under 4% of draws even at 10 min
  (`tests/test_twin_artifacts.py` pins this gap). We do not retune yet: the
  step times are UNDOCUMENTED (NEEDS-FROM-TEAM #3), and the baselines sit
  between hand and touch steps, so hand heating is mixed in. Until the 100 Hz
  logs arrive, the sensor events (drift steps, resets) carry the larger
  shifts, and any HOSA result at the onboard level must say the onboard
  drift model may be optimistic.
- **Not here:** BCG body motion, breathing motion on the mattress, posture and
  lift-off changes. They need the coil's depth sensitivity, so `signals.py`
  applies them with M-12's map.

## Tissue properties (M-11, `tissue.py`)

Every value below is MODELED. "Cited" means taken from a verified source;
"swept" means a team assumption with a range that later studies must sweep.

| Parameter | Value / range | Source | Status |
|---|---|---|---|
| Conductivity and permittivity of blood, muscle, fat, skin, bone, heart, spinal cord, lung (deflated / inflated) at 0.5-10 MHz | Four-term Cole-Cole model, 11 tissues | Gabriel 1996 III (doi:10.1088/0031-9155/41/11/003); parameter table from the Brooks AFB report Appendix C as served by IFAC-CNR (CC BY 4.0, accessed 2026-12-09) | Cited; `tests/test_twin_tissue.py` matches the IFAC-CNR calculator within 0.1% (27 reference rows) |
| Tissue temperature | Body temperature, as in the source data | Gabriel 1996 | Cited |
| Lung model | air + airless lung tissue (Gabriel "lung deflated") + extra blood; wet part mixed linearly, air applied by a power law `(1 - air)^m` | Archie 1942 (doi:10.2118/942054-G); Bruggeman 1935 (doi:10.1002/andp.19354160705); sign supported by Nopp 1993 (doi:10.1088/0031-9155/38/6/005) and Nopp 1997 (doi:10.1007/BF02510980) | Form cited; parameters swept |
| Lung air fraction (region average) | 0.75, range 0.60-0.85 | Team assumption; needs a verified in-vivo lung-density source (the dorsal lung of a supine patient is expected near the low end) | Swept |
| Mixing exponent `m` | 1.5, range 1.0-2.0 (1.0 = parallel upper bound; 1.5 = non-conducting spheres) | Archie 1942; Bruggeman 1935 | Swept |
| Extra blood per beat | 0.5% of each lung region's volume, range 0.2-1.5% | Team assumption (see "Physiology (M-14)" below); a verified source is still needed | Swept |

## Physiology (M-14, `physiology.py`)

Every value is a **team assumption** (no physiology source verified yet) and
is SIMULATED. `sample_params()` draws each one uniformly inside its range for
the cohort (M-15). Real beat times from a public dataset (M-13) can replace
the parametric beats; the ranges then apply only to what the dataset does not
provide.

| Parameter | Default | Range | Status |
|---|---|---|---|
| Heart rate | 75 bpm | 50-120 bpm (MISSION 8.4) | Swept |
| Beat-interval wander (AR(1), memory 0.9) | SD 0.04 s | 0.02-0.08 s | Swept |
| Respiratory sinus arrhythmia (interval shortening on a full breath in) | 3% | 0-6% | Swept |
| Breathing rate | 15 /min | 10-30 /min (MISSION 8.4) | Swept |
| Breath length and depth irregularity (coefficient of variation) | 0.15 | 0.05-0.30 | Swept |
| Share of each breath spent breathing in | 0.4 | - | Assumption |
| Sighs (deep breaths) | 6 per hour, 2.5x depth | 0-15 per hour, 2-3x | Swept |
| Apneas (pauses) | none | 0-20 per hour, 10-30 s each | Swept |
| Air added by one normal breath / region volume at end of breath out | 0.12 | 0.05-0.25 | Swept |
| Extra blood per beat / region volume | 0.005 | 0.002-0.015 | Swept |
| Beat to start of the lung blood pulse | 0.10 s | 0.05-0.20 s | Swept |
| Share of the beat interval spent rising | 0.30 | 0.2-0.4 | Swept |
| Beat to start of the chest-wall (systemic) pulse | 0.20 s | 0.15-0.30 s | Swept |
| Perfusion loss (PE class) | one region's pulse x (1 - s), s in {0.25, 0.5, 0.75, 1.0}; breathing unchanged; sudden onset | optional linear ramp; optional redistribution of 0-100% of the lost pulse to the other 3 regions (MISSION 8.4) | Design |
| Hard negatives here | global low cardiac output (every region and the chest wall drop together); breathing-pattern change | motion, posture, drift and lift-off look-alikes are in `artifacts.py` | Design |

Model notes:
- Both fractions are of the region's **current** volume, so breathing in
  dilutes the blood fraction slightly. Air: `(a0 + x) / (1 + x)` with
  `x = tidal_ratio * breath`. The blood volume itself is not counted in the
  region volume (it is under 1.5%).
- With the defaults, the heartbeat-to-breathing ratio of a region's signal is
  about 2 x 0.005 / 0.12 = 0.08 (from the M-11 note "Pulse vs breath per unit
  volume" below), so breathing is about 12 times larger than the pulse. That
  is why the ML features use the heartbeat band.
- Events never draw random numbers, so `s = 0` reproduces the normal record
  exactly (MISSION 8.8 item 5; `tests/test_twin_physiology.py`).
- Breaths and beats use separate random streams (`SeedSequence(seed).spawn(2)`).
  So with any event, everything before its onset equals the no-event record
  for the same seed, which M-15's paired records rely on. After a breathing
  change, the beats legitimately differ (sinus arrhythmia follows breathing).
- **Perfusion loss removes only the pulsatile blood.** A blocked region
  probably also loses some of its mean blood volume (a slow drop in its
  conductivity, a "DC shift"). That is left out on purpose: it removes a cue a
  detector could use, so ML-2 results are conservative. Any DC-shift feature or
  ablation that compares this parametric model with a mechanism model must
  state this assumption.

Physics notes for the next modules (M-12 sensitivity, M-14 signals, F17):

- **Admittivity contrast.** `admittivity_contrast()` returns
  `sigma + j*w*eps0*(eps' - 1)`. In the weak-coupling first-order model the
  coil impedance change is `dZ = (w^2 / I^2) * sum(Y * |A|^2 * dV)`, using the
  coil's own vector potential `A` (M-10). The real part is the eddy-current loss
  (Rp drops). The imaginary part is the in-phase displacement current inside
  tissue; it adds inductance, so the sensor frequency and the LHR code go
  **down**. At 4 MHz `Im(Y)/Re(Y)` is about 0.17 for blood and 0.20 for the
  default lung mixture, so the heartbeat pulse should also appear in the L/LHR
  channel at roughly a fifth of its Rp size (in conductance units), with the
  frequency falling when more blood arrives.
- **Mechanism sign (for F17 and MISSION 3.1).** Conduction eddy currents change
  the coil inductance only at second order (about `(r/delta)^2`); when they
  dominate, inductance falls and the frequency rises (LHR up). Displacement
  currents in tissue and direct capacitive coupling to the coil both raise the
  effective inductance or capacitance, so the frequency falls (LHR down). The
  twin should therefore label the L channel by frequency direction (LHR up or
  down), not by "L up". The physical inductance and the 16-bit `L_DATA` code
  must not be read as the same direction until the field mapping (MISSION 3.9)
  is confirmed.
- **Gabriel "lung inflated" is not an in-vivo lung.** Inverting the mixing law
  shows that the inflated row equals airless lung with an air fraction of only
  0.36-0.45 (m = 1.5; 0.49-0.59 at m = 1). An in-vivo lung near 0.75 air
  conducts about 3-4 times less in this model (0.050 vs 0.188 S/m at 4 MHz).
  The twin uses the mixture; the inflated row stays as a cross-check only.
- **Pulse vs breath per unit volume.** At 4 MHz, 0.75 air, one unit of volume
  fraction of extra blood that displaces air changes the lung admittivity
  1.8-2.6 times more than the same volume of air does (m = 2 to 1), with the
  opposite sign. The heartbeat-to-breathing signal ratio of a lung region is
  therefore about 2 x (pulsatile blood volume) / (tidal air volume) for that
  region, before any geometry weighting.
- **Weak coupling.** Skin depth at 0.7 S/m is 60, 43, 30, 25, 21 and 19 cm at
  1, 2, 4, 6, 8 and 10 MHz. Targets at 3-7 cm sit inside 0.4 skin depths across
  the band, so the first-order model is reasonable; it degrades toward 10 MHz.

## Back geometry (M-11, `phantom.py`)

An idealized adult upper back, supine, flat on the pad. Every size is a team
assumption (no anatomical source verified yet); the cohort (M-15) sweeps the
ones marked "swept". Depths of the spine, aorta and heart are measured from the
lungs' back surface, so they move with the back-wall thickness.

| Parameter | Default | Range / note | Status |
|---|---|---|---|
| Voxel size; grid | 2 mm; x 30 x y 24 x z 20 cm | 1.5 and 3 mm in the convergence test; the grid rounds up to whole voxels | Numerical |
| Sub-samples per voxel edge (curved shapes) | 3 (27 per voxel) | Planar layers and rib bands use exact overlaps | Numerical |
| Lift-off (sheet, mattress cover, clothing) | 2.0 cm | 1-4 cm (MISSION 8.3) | Swept |
| Skin (Gabriel "skin wet": tangential eddy currents flow in the dermis, not the dry outer layer) | 2 mm | 1.5-3 mm; `skin_dry` selectable | Swept |
| Subcutaneous fat (BMI proxy) | 10 mm | 0-50 mm | Swept |
| Back muscle under the lungs | 18 mm | 10-40 mm | Swept |
| Rib layer (bone bands + intercostal muscle) | 10 mm; ribs 12 mm tall every 27 mm | Ribs stop 2.5 cm from the midline | Assumption |
| Skin-to-lung depth = skin + fat + muscle + rib layer | 4.0 cm | 2-8 cm (MISSION 8.6) | Swept (derived) |
| Lungs: superellipsoids, exponent 3 (flatter than an ellipsoid at the back) | centres x = +/-8.8 cm; semi-axes 5.8 x 13 x 7.5 cm | Whole shape about 3.2 L each; split into upper / lower at y = 0 | Assumption |
| Spine (cancellous bone): posterior arch, canal (spinal-cord tissue; CSF not modeled), vertebral body r = 1.7 cm | canal at the lung-surface depth; body centre 2.5 cm deeper | - | Assumption |
| Descending aorta (blood; wall not modeled) | r = 1.25 cm, x = +2.5 cm, centre 4.5 cm deeper than the lung surface (8.5 cm below the skin) | - | Assumption |
| Heart (Gabriel "heart"; chambers not modeled) | ellipsoid 6 x 6 x 4.5 cm, centre 10 cm deeper than the lung surface | - | Assumption |

Checks (`tests/test_twin_phantom.py`): voxel fractions sum to 1; planar layers
are exact at 1.5, 2 and 3 mm even for thicknesses that are not whole voxels;
coil-weighted tissue contents (the M-10 field, coil under the left lung) change
by under 0.4% from 2 to 1.5 mm (MISSION 8.8 item 2 asks under 5%); deeper lungs
get less coil weight.

Physics notes from the phantom (MODELED, 4 MHz, default geometry, coil under the
left lung; diagnostics for M-12 and M-14, not poster numbers):

- **The lung is a small part of what the coil feels.** Of the coil's tissue
  loss, back muscle gives about 81%, skin 10%, fat 3%, bone 2.5% and the lung
  only about 1.5%. The pulse the pad looks for is a change inside that 1.5%.
- **Sensitivity is a ring, not a cone.** Eddy-current loss weights `|A|^2`,
  which is zero on the coil axis and largest near the winding radius. So the
  left-lung coil gets about 1.2% of its loss from aortic blood 6.3 cm off its
  axis, nearly as much as from the lung, and the aortic pulse can leak into
  that coil's heartbeat band.
- **Chest-wall pulsation is a beat-locked confound.** Skin and muscle blood
  volume also pulse with every heartbeat (the effect a finger pulse sensor
  uses). Per +1% blood volume fraction, the muscle layer changes the coil loss
  by 6.1e-3 of its total, against 1.9e-3 for the lung (blood displacing air).
  The real per-beat fractions are not known to us yet, so M-14 must model a
  chest-wall pulse (with a systemic pulse delay) as a swept assumption, and a
  regional lung perfusion loss leaves it untouched.
- **The middle coil is not an aorta coil.** Centred over the spine, the coil's
  loss comes about 0.9% from aortic blood (2.5 cm off its axis, in the
  low-sensitivity core, 10.5 cm from the coil face) and 2.0% from the medial
  edges of both lungs. A reference coil meant to hear the aorta would sit with
  its winding, not its centre, over the aorta.

## Loss-sensitivity kernel (M-12 independent portion)

- **Definition:** `sensitivity.py` stores `0.5 * (2*pi*f)^2 * |A_phi|^2` per
  unit conductivity. Multiplying by `sigma(r)` and cylindrical voxel volume
  `2*pi*rho*drho*dz` gives modeled average loss power for the supplied peak
  coil current. The model uses the mission's `E = -j*omega*A` approximation.
- **Grid:** the coil is axisymmetric, so its sensitivity is cached over radial
  distance and depth. A later anatomy grid can sample this map by
  `rho = sqrt(x^2 + y^2)` and multiply it by the frequency-dependent `sigma_grid`.
  This map is MODELED and is not an LDC1101 code prediction.
- **Legacy-model consistency check:** `tests/test_twin_sensitivity.py` compares
  the exact vector-potential integral against `research/analysis/signal_estimate.py`
  using that script's own 25 mm single-loop geometry and 15 mm sphere. The
  relative difference is about 12% at 3 cm, 8% at 5 cm, and 5% at 7 cm. The
  existing estimate uses the field at the sphere centre for the whole sphere;
  the full integral resolves the strong field gradient at 3 cm. No gain is fit
  to force agreement. This check is limited to the legacy 25 mm single-loop
  geometry; it does not validate the 93 mm spiral, tissue-weighted F02 map, or
  sensor. Those remain future integration work.
- **Still dependent on tissue-grid integration:** PR #204 adds per-material
  tissue properties and a lung-mixture rule, but not the voxel phantom or
  `sigma_grid(f_hz)`. Saving the tissue-weighted F02 map waits for that follow-up.

## Signals (M-14 part 3, `signals.py`)

Every value is a **team assumption** (SIMULATED or MODELED); M-15 sweeps the
ranges.

| Parameter | Default | Range | Status |
|---|---|---|---|
| Coil centres (x) | left lung +8.8 cm, right lung -8.8 cm, middle 0 (spine), drift reference not facing the patient | layout sweeps in ML-4 | Design assumption |
| Coil frequencies | 4.0 / 4.8 / 5.7 / 6.8 MHz (about 19% apart, MISSION 8.2) | 0.5-10 MHz | Assumption |
| Loaded tank Q | 30 | 15-60 (same as `signal_estimate.py`) | Assumption |
| Wire radius (inductance only) | 0.25 mm | - | Assumption |
| Chest-wall (skin + muscle) extra blood per beat | 0.2% of volume | 0-0.5% | Assumption; needs a source |
| Aortic cross-section increase per beat | 10% | 5-20% | Assumption; needs a source |
| BCG body displacement | 0.075 mm, 3 beat harmonics | 0.05-0.1 mm (MISSION 8.5) | Assumption |
| Back motion on the pad per normal breath | 1 mm | 0.5-3 mm | Assumption |
| Capacitive LHR term at the default lift-off | 0 (off) | swept; decay length 5 mm | Parametric (MISSION 8.2) |
| Coil-to-coil spread of the shared temperature drift | 20% | 0-50% | Assumption |
| LHR noise / Rp noise (ppm) | 1.0 | - | **UNCALIBRATED**: no within-run LHR data |

Model notes:
- **Readout rule.** `dZ = w^2 * sum_c(w_c * Y_c)` with compartment weights
  `w_c = sum(|A|^2 * fraction * dV)`. Rp: `dRp/Rp = -dRs/Rs`, `Rs = w*L/Q`
  (as in `signal_estimate.py`). L/LHR: the LDC1101 LHR code is proportional to
  the sensor frequency, so `dLHR/LHR = -dX/(2*w*L)` (falls when more tissue
  admittivity arrives). The second-order eddy-current inductance drop is left
  out (about `(r/delta)^2` smaller).
- **Coil inductance.** 15 concentric loops in series, self terms
  `mu0*a*(ln(8a/w) - 2)` plus all Neumann mutual terms: 22.5 uH. Wheeler's
  flat-spiral approximation agrees within 10% (test). With C4 = 330 pF alone
  this tank would sit near 1.85 MHz (2.7 MHz with 150 pF), below the 4-6 MHz
  defaults. The onboard coil in parallel raises the frequency; the installed C4
  and the real frequency are UNCONFIRMED (reconciliation rows 3 and 9), so
  frequency stays a swept parameter. The parallel onboard coil would also
  dilute the external coil's fractional signal; Q absorbs that for now.
- **Weak loading.** At Q = 30 the tissue adds 1.3% (left coil) to 2.2% (middle
  coil) of the tank's series resistance, so the first-order model holds.
- **Body motion** is applied as a body offset `d(t)` (breathing + BCG +
  lift-off changes) with the static signal interpolated by a quadratic through
  weights at -1, 0, +1 mm. A 4 mm lift-off change agrees with a rebuilt
  phantom within 10% (test).
- **Sensor events are pad-level.** Drift steps, motion bursts and reset gaps
  hit all 4 coils at the same time (one pad, one cable, one ESP32); the LHR
  channel gets only the reset gaps. The temperature drift is shared by all
  coils with a 20% coil-to-coil coupling spread, which is what lets the
  drift-reference coil (PREREG 3.2) remove it, but not perfectly.

Diagnostics at the defaults (4 mm voxels, 60 s, seed 1; SIMULATED, for the
mechanism story and M-15 checks, **not poster numbers**): peak-to-peak dRp/Rp
in the left-lung coil is about 6.5 ppm from the lung blood pulse, 22 ppm from
the chest-wall pulse, 7 ppm from the aortic pulse and 75 ppm from BCG; in the
breathing band, 44 ppm from lung air against about 800 ppm from 1 mm of back
motion. So **the lung's own heartbeat pulse is a small part of the
beat-locked signal**: BCG and chest-wall blood dominate the heartbeat band,
and back motion dominates the breathing band. This is the physics behind the
PREREG choices (phasor feature 2, normalizing by the middle coil, the
self-baseline). It also means the BCG and chest-wall assumptions above need
sources or wide sweeps before any HOSA result leans on them. The L/LHR
heartbeat pulse is about `Im(Y)/Re(Y)/(2Q)`, roughly 0.3%, of the Rp pulse in
fractional terms, so the L channel is unlikely to carry the lung pulse.

## Example traces and the beat-band budget (M-14 part 4, `example_traces.py`)

`python research/ml/twin/example_traces.py` regenerates
`examples/example-traces-SIMULATED.csv`, `examples/beat-band-budget-SIMULATED.csv` and a plain
preview `research/figures/twin-example-traces-SIMULATED.png` (data for F03, not a poster figure).
Pinned by `tests/test_twin_example_traces.py`. All numbers below are SIMULATED, from the
current defaults, and change whenever an assumption above changes; they are not for display.

- **Footprint is as wide as the depth.** The loss weight is |A|^2, and A_phi of a small loop
  grows with sideways distance before it falls (about rho / r^3; checked against the dipole far
  field to 0.1%). At lung depth (6-20 cm from the coil) a 93 mm coil's footprint covers both lungs:
  the left coil's weight on the right lung is about 40% of its weight on the left lung, and the
  middle coil weighs both lungs about as much as each side coil weighs its own. This is a property
  of eddy-current sensing at depth, not a code artefact; first-order model (scalar-potential
  charges at internal tissue boundaries are left out, see the M-12 notes).
- **Consequence for the reference coil.** A total left-lower loss lowers the left coil's
  beat-band RMS by about 0.9% and the middle coil's by the same 0.9% (with confounds on), so a
  feature that subtracts the middle coil's log change (PREREG feature 1, H6) cancels the loss.
  The left-minus-right difference keeps about 0.55 percentage points. The middle coil remains a
  valid beat clock.
- **Per-coil frequency.** Fractional Rp sensitivity scales with f (dRp/Rp = w^2 W sigma / (w L/Q)),
  so the right coil (4.8 MHz) reads 1.2x the left coil (4.0 MHz) for the same tissue. Left-right
  features must compare relative changes vs self-baseline, never raw amplitudes.
- **What fills the beat band.** At the left coil: BCG body motion about 23 ppm, chest-wall blood
  about 8, breathing harmonics about 6, aortic pulse about 2.5 and the lung blood pulse about 2.3
  (both lungs). So the BCG (0.05-0.1 mm, team assumption, no source yet) and chest-wall
  (team assumption) values set the detection margin and must be swept (PREREG stress cohort and
  Atlas slices already sweep BCG).

## Bench twin (M-16, `bench_twin.py`, PREDICTIONS-BENCH.md)
Every value is a team assumption until the phantom geometry is documented (NEEDS-FROM-TEAM rows
10, 12, 24); each is swept and the predictions report the range.
- **Saline conductivity:** `signal_estimate.saline_sigma` (NaCl molar conductivity at 25 C, table
  in that file). Permittivity 78 (water near 25 C), salt decrement ignored below 1%.
- **Tank frequency:** 1 / (2 pi sqrt(L C)) with the twin's spiral inductance (22.5 uH, `signals.py`)
  and C4 = 330 pF (logbook, 1.85 MHz) or 150 pF (2.74 MHz); 4.0 MHz (pad plan) as the top of the
  sweep. Parasitic capacitance would lower the frequency. Loaded Q 15 / 30 / 60.
- **Balloon:** a sphere on the coil axis, 2.5 / 3 / 4 cm across; 1 / 3.5 / 5 mL reaches it per
  stroke (2-5 mL stroke; 1 mL = half of a 2 mL stroke). Distance = coil face to its near side
  (nominal) or to its centre.
- **Tub:** 25 x 25 cm floor as an equal-area cylinder, 8 cm of 0.1% saline, a 0-2 cm 0.35% layer on
  the floor. Layout "in-bath" (floor 0.5-1.5 cm above the coil, balloon held up in the bath) or
  "on-layer" (balloon resting on the layer). The layout sets the static reading and the motion
  term only.
- **Physics validity:** first-order weak coupling with E = -j w A, exact only for conductors that
  are axisymmetric about the coil axis, so everything near the coil is put on the axis. The bypass
  balloon (30-50 cm away, nominal 40 cm, in air) uses the uniform-field sphere rule instead.
- **Clamp:** 5% of the stroke still reaches the measured balloon (0% gives the bypass-only floor).
  Only the "measured balloon downstream of the clamp" case is predicted.
- **Shields:** on-axis field through an infinite sheet (`shield_attenuation.field_ratio`, PR #59),
  squared for the loss. Solid sheet materials (16 um Al, 35 um Cu) are assumptions; the team's
  shield material is UNDOCUMENTED.
- **Pump waveform and analysis:** 60 bpm, the balloon fills in 0.3 of a beat (`cycle_shape`);
  300 s records at 100 Hz through `benchlib.analyze_channel` (the bench analysis itself) with the
  `artifacts.py` noise scenarios.

## Cohort (M-15 part 1, `cohort.py`, DATASET-CARD.md)
Every range is a **team assumption**, drawn uniformly per virtual patient unless noted. Pinned by
`tests/test_twin_cohort.py`.

| Setting | Main cohort | Stress cohort (PREREG 2.2) | Status |
|---|---|---|---|
| Tissue depth (skin to pleura) | 2-8 cm (MISSION 8.6) | 5-8 cm | Assumption; above 4 cm the extra depth is fat (BMI proxy), below 4 cm every layer shrinks in proportion |
| Lift-off | 1-4 cm | same | MISSION 8.3 |
| Body off-centre on the pad | -1 to +1 cm | same | Assumption |
| Anatomy grid (depth, lift-off, offset) | 5 mm (full), 10 mm (fast) | same | Speed; the draw is snapped to the grid and the snapped value is recorded |
| Voxel size | 4 mm (lung and muscle weights within 0.3% of 2 mm, aorta 1.6%) | same | Tested |
| Coil plan | base f0 3-5 MHz, coils at f0 x 1 / 1.2 / 1.425 / 1.7 (top 8.5 MHz) | same | MISSION 8.2 |
| Loaded Q | 15-60 | same | as `signal_estimate.py` |
| Sensor noise | `noise_level(u)`, u uniform 0-1 (onboard-measured to external-optimistic, log scale) | the same draw x 2 | MISSION 8.5 |
| BCG | 0.05-0.1 mm | 0.1 mm | MISSION 8.5 |
| Chest-wall blood per beat / aortic area pulse / back motion per breath / temperature spread | 0-0.5% / 5-20% / 0.5-3 mm / 0-50% | same | `signals.py` ranges |
| Rhythm | `physiology.sample_params` ranges | same | M-14 |
| Patient types (normal / perfusion loss / hard negative) | 40 / 40 / 20% | 15 / 45 / 40% | PREREG 2.1, 2.2 |
| Severity | 0.25 / 0.5 / 0.75 / 1.0, equal shares | 0.75 only (the primary class) | PREREG 2.1, 3.1 |
| Perfusion-loss ramp / redistribution | 0-30 s / 0-30% of the lost pulse | same | Assumption (PREREG `[M-15: fraction]`) |
| Onset | uniform from max(2:00, 30% of the record) to 2:30 before the end (3:00-7:30 in 10 min) | same | PREREG 2.1 |
| Hard negatives (equal shares) | low cardiac output (drop 25-75%, ramp 30-120 s); posture shift (body moves 1-3 cm sideways over 1-5 s); motion burst (1,000-20,000 ppm, 5-30 s); drift step (50-400 codes); breathing change (rate x 0.6-1.6, depth x 0.5-1.5); lift-off change (2-4 mm over 1-5 s, the tested range) | same | MISSION 8.4 |
| Background sensor events (every patient, after the 2-min baseline) | drift steps 1/h, motion bursts 4/h, reset gaps 0.5/h (`artifacts.sample_events`) | same | M-14 |
| Splits | train 60 / calibration 20 / test 20%, stratified by type, by patient | all `stress` | Default; ML may change it before the PREREG freeze |
| 60-min subset (`stress60`) | - | 400 x 60 min, stress conditions, all perfusion loss, onset 15:00, severities cycled (exactly 100 each), seed 5 | PREREG 4, 5 |
| Monitoring days (`monitoring`) | 200 x 24 h, 50% normal / 50% hard-negative patients, 50/50 calibration / test, seed 4 | - | PREREG 2.3; a hard-negative patient has one look-alike in an hour with probability 0.5 (assumption) |

Not modeled yet: the capacitive LHR term stays off (no measured size; ablation 7 needs a range
from the bag tests first), shields (ablation 8) and real BIDMC rhythms (M-13).

Findings from building the cohort (SIMULATED, defaults, not for display):
- **The lost pulse is small.** With the whole pulse of one region gone (s = 1.0), the affected
  coil's clean signal changes by about 0.15-6 ppm RMS in the beat band, 0.5-10% of that coil's
  beat-band RMS (under 3% in 5 of 6 sampled patients; the 10% one had 2 cm tissue + 1 cm
  lift-off), with BCG and chest-wall blood filling the rest, and often below the in-band sensor
  noise. (Hand check of the first 6 main-cohort patients at s = 1.0, `main-00008` to `main-00045`
  of the fast config, paired same-seed runs with and without the event, 2026-12-11; a scripted
  version comes with the dataset-card plots.)
  One region covers only about 27-44% of a lung coil's lung sensitivity (PREREG "coverage").
- **Depth erases left-right separation.** A loop's induced field is zero on its axis and peaks
  off-axis, so the opposite-side coil's weight on a lung region is under 20% of the own-side coil's
  at 2 cm tissue + 1 cm lift-off, but over 80% at 8 cm + 4 cm.
