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
