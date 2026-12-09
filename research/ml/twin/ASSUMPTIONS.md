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
| Extra blood per beat | set by `physiology.py` (M-14) as a volume fraction of each lung region | M-14 must cite or sweep it | Open |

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
