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
- **Grid:** the coil is axisymmetric, so the compact map is cached over radial
  distance and depth. `build_voxel_sensitivity_map()` evaluates the same coil
  kernel at Cartesian voxel centres using `rho = hypot(x - x_coil, y - y_coil)`;
  the result is combined with conductivity and uniform voxel volume by
  `integrate_voxel_loss_power_w()`. This centre-sampled map is MODELED and is
  not an LDC1101 code prediction.
- **Legacy-model consistency check:** `tests/test_twin_sensitivity.py` compares
  the exact vector-potential integral against `research/analysis/signal_estimate.py`
  using that script's own 25 mm single-loop geometry and 15 mm sphere. The
  relative difference is about 12% at 3 cm, 8% at 5 cm, and 5% at 7 cm. The
  existing estimate uses the field at the sphere centre for the whole sphere;
  the full integral resolves the strong field gradient at 3 cm. No gain is fit
  to force agreement. This check is limited to the legacy 25 mm single-loop
  geometry; it does not validate the 93 mm spiral, tissue-weighted F02 map, or
  sensor.
- **MISSION 8.8 item 3 (green, `tests/test_twin_f02.py`):** the legacy formula
  `sigma w^2 B^2 2 pi a^5 / 15` is exact for a sphere in a uniform field, so
  the twin must match it when the sphere is small next to the field's length
  scale. It does: the gap falls with the square of the sphere radius, from
  11.7 / 7.7 / 4.7% (15 mm sphere at 3 / 5 / 7 cm) to 3.1 / 2.0 / 1.2% (8 mm),
  0.7 / 0.4 / 0.2% (4 mm) and 0.4 / 0.2 / 0.1% (3 mm). So the 12% at 3 cm is
  the legacy script's centre-field approximation, not a twin error, and the
  twin's kernel agrees with `signal_estimate.py` wherever that script's own
  assumption holds.

## F02 tissue-weighted map (M-12, `f02_data.py`)

- **What is saved:** `results/MODELED-F02-sensitivity.npz` (x-z slice through
  the left-lung coil at 4 MHz: sensitivity, conductivity, loss density, lung
  fraction for the outline; loss per 2 mm depth slab over the whole 3D
  phantom) and `results/MODELED-F02-sensitivity.json` (loss share per tissue,
  depth that holds 50 / 90 / 99% of the loss). Regenerate with
  `python research/ml/twin/f02_data.py` (about 2 s). Diagnostics, not poster
  numbers until a producer puts them in `mission/NUMBERS.json`.
- **Result (MODELED, default geometry):** muscle 80.9%, skin 9.9%, fat 3.0%,
  bone 2.5%, aortic blood 1.2%, heart 0.6%, lungs 1.5% in total (left 1.1%,
  right 0.5%). Half the coil's tissue loss comes from the first 2.2 cm below
  the skin and 90% from the first 5.7 cm; the lungs start 4.0 cm below the
  skin. This matches the independent `coil_weights` diagnostic above.
- **Validity of `E = -j*omega*A`:** in this quasi-static model the tissue
  currents follow the coil's circular vector potential. That is exact when
  those currents never need to cross a tissue boundary: flat layers parallel
  to the coil (skin, fat, muscle) and bodies centred on the coil axis. It is
  an approximation for curved, off-axis boundaries (lung surface, ribs,
  aorta): there, real currents pile up charge on the boundary and bend around
  the lower-conductivity lung. That boundary charge can raise or lower the
  field inside the lung edge (a low-conductivity inclusion can even carry a
  stronger field than its surroundings), so the sign of the error is not
  known; a charge-corrected (or full-wave) solver would be needed to size it,
  and is not in this repo. Treat the
  lung share as an order-of-magnitude estimate (about 1-2%), not a precise
  number. Skin depth (19 cm at 10 MHz for 0.7 S/m, `tissue.skin_depth_m`) is
  far larger than the 2-8 cm of interest, so the weak-coupling part holds.
