# Poster numbers (generated; do not edit by hand)

Made by `python research/analysis/poster_numbers.py`. Every number in the poster's Results box must come from this table or from `research/analysis/results/` (bench pipeline). Rerun after any model or data change.

| Result | Value | Label | Source |
|---|---|---|---|
| Hand test: LHR baseline (5 readings) | 382,554.1 +/- 8.75 counts (mean +/- SD) | MEASURED (onboard coil, 2026-10-24) | PROJECT.md s.6 |
| Hand test: 95% prediction interval for a new baseline | +/- 26.6 counts | DERIVED from MEASURED | this script (t, n = 5) |
| Hand at 2 cm: LHR shift | -46.6 vs baseline mean (-5.3 SD); -50.2 vs the two neighboring baselines | MEASURED (1 reading) | PROJECT.md s.6 |
| Hand at 1 cm: LHR shift | -81.7 vs baseline mean (-9.3 SD); -90.8 vs the two neighboring baselines | MEASURED (1 reading) | PROJECT.md s.6 |
| Rp spread between baselines | SD 378 counts = 6,821 ppm of Rp (drift between steps, NOT per-beat noise) | MEASURED | PROJECT.md s.6 |
| Per-beat Rp change at 3 cm (balloon in air) | 4.94-14.83 ppm (2-6 MHz scenarios) | MODELED | signal_estimate.py |
| Per-beat Rp change at 5 cm (balloon in air) | 0.57-1.72 ppm (2-6 MHz scenarios) | MODELED | signal_estimate.py |
| Eddy signal kept with solid metal foil (Al 16-24 um, Cu 35 um) between coil and phantom | 3.3e-07 to 8.8e-04 of unshielded (0.9-6 MHz, 3-7 cm) | MODELED | shield_attenuation.py |
| Eddy signal kept with grounded resistive film (10-1000 ohm/sq) between coil and phantom | 9.8e-01 to 1.0e+00 of unshielded (0.9-6 MHz, 3-7 cm) | MODELED | shield_attenuation.py |
| Blood conductivity vs hematocrit (M1) | -2.2% per hematocrit point at 45% | SIMULATED | phase6_models.py / MODEL-DOCS.md M1 |
| Full block (M4): downstream balloon pulse | 0.6%-3.7% of open; upstream balloon 2.0-3.9x | SIMULATED | phase6_models.py / MODEL-DOCS.md M4 |
| Runs needed per group (80% power, p < 0.05, two-sided t-test) | g = 0.8: 26, g = 1.2: 12, g = 2.0: 6 | PLANNING (no data) | benchlib.runs_needed |
