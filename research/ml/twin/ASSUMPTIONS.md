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
