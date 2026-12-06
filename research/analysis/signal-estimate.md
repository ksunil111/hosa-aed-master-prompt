# Signal estimate: open vs blocked vessel at 3 / 5 / 7 cm (MODEL ESTIMATE)

Issue #24. Reproduce with `python research/analysis/signal_estimate.py`.
Outputs: `signal-estimate-SIMULATED.csv` (this folder), `research/figures/signal-estimate-SIMULATED.png`.
**Every number here is a physics model (SIMULATED), not bench data.** All inputs are assumptions; see "Assumptions".

## Plain-language summary (for judges)
- The coil's changing magnetic field drives tiny circular currents (eddy currents) in salt water. They waste energy, which the sensor reads as a drop in **Rp**.
- A clot does **not** change how salty the water is. Blocked saline is still under the coil; it just stops pulsing. So "open vs blocked" is not a steady difference. It is **whether a per-beat wobble exists**. In an open vessel the balloon/vessel swells each beat; when blocked, that wobble disappears.
- The field weakens about like 1/distance^3, so the wasted energy falls about like 1/distance^6. Going from 3 cm to 7 cm cuts the signal about 50x.
- **Main finding:** at the 2-6 MHz scenario frequencies, the modeled eddy-current per-beat signal for the best-case 3 cm balloon-in-air case is about **5-15 ppm of Rp**. The onboard coil's **6,800 ppm** baseline-to-baseline spread includes drift; it is not measured within-run or per-beat noise. Therefore this comparison does not establish detectability or a required beat count. The external coil's time-series noise is still unmeasured.
- So the LHR response seen in the hand test is almost certainly **not** eddy currents. It is most likely **capacitive coupling** (the body/water acts like a capacitor plate near the coil) and **movement**. That kind of signal is real and may be usable, but we must name it correctly and control for it.

## Method (math)
1. **Saline conductivity** at 25 C from NaCl molar conductivity (Kohlrausch table, interpolated): sigma = c x Lambda(c).
   - 0.10% = 0.20 S/m, 0.35% = 0.66 S/m, 0.45% = 0.84 S/m, 0.9% = 1.64 S/m.
   - The 0.9% value (0.154 M) is above the table's top point (0.1 M), so Lambda is held at 106.7 and sigma is slightly overstated (real value about 1.6 S/m). The 0.45% and 0.35% values are inside the table.
   - Check: Gabriel et al. 1996 (doi:10.1088/0031-9155/41/11/002) give blood about 1 S/m near 10 MHz, so 0.45% saline is a fair "blood" stand-in.
2. **Tank-frequency scenarios:** the 2026-10-30 logbook describes C4 as 330 pF, but the installed value and external-coil inductance are not confirmed. The same logbook says the coil voltage flips "about 2 million times a second"; this is a qualitative frequency hint, not a tank-frequency measurement. C alone does not determine resonance: at 330 pF, 2, 4, and 6 MHz would require about 19.2, 4.80, and 2.13 uH, respectively. The model uses 2/4/6 MHz as scenarios, not measured values. Skin depth in 0.45% saline is about 39 cm at 2 MHz and 23 cm at 6 MHz, much larger than the vessel, so the weak-coupling limit holds.
3. **Coil field**: exact single-loop formula (elliptic integrals), radius R = 2.5 cm.
4. **Eddy loss to coil resistance** (time-averaged, peak current I):
   - Sphere radius a (balloon): dRs = sigma omega^2 b^2 (2 pi a^5 / 15), b = field per amp at the sphere.
   - Horizontal tube radius a: dRs = sigma omega^2 Integral[ b_transverse^2 pi a^4/4 + b_axial^2 pi a^4/8 ] dx.
   - Coil: Rs = omega L / Q, L = mu0 N^2 R (ln(8R/a_wire) - 2). Then **dRp/Rp = -dRs/Rs**. The number of turns N cancels.
5. **Per-beat (pulsatile) signal**: sphere loss ~ a^5, so dLoss/Loss = (5/3) dV/V. Tube loss ~ a^4, so dLoss/Loss = 2 dA/A.
6. **Inductance (LHR) part** of the eddy effect: smaller than the resistive part by about (a/delta)^2/10. Printed in the CSV; it is 10^-4 counts or less (negligible).
7. **Embedded case**: if the vessel sits inside 0.35% "muscle" saline, only the conductivity contrast (0.84 - 0.66 = 0.18 S/m) counts (first-order approximation).
8. **Reference spread** (PROJECT.md section 6, onboard coil): Rp 380 / 55,650 counts = 6,828 ppm; LHR 9 / 382,549 = 23.5 ppm. The Rp value is spread between baseline steps and includes drift, not measured within-run per-beat noise. The CSV's hypothetical SNR ratio and beat-count columns assume this spread acts like independent random noise; they are illustrative only, not detection estimates. Drift does not average down as sqrt(N); external-coil time-series noise must be measured first (see issue #22).
   - The hand-test file reports LHR counts, but the supplied Step 2 firmware reads 16-bit L_DATA rather than the 24-bit LHR subsystem; the mapping of that reported field to the firmware is unresolved. The count-based LHR comparison is therefore provisional.
9. **Distance** means coil face to balloon/tube **center** in this model. If the bench measures to the balloon **surface**, a 3 cm surface distance puts the 3 cm balloon's center at 4.5 cm; rerun the model at that center distance before quoting a signal estimate. The bench team must record which distance they measure.

## Results (6 MHz scenario, Q = 30, 5 cm coil; SIMULATED)

These are selected 6 MHz rows from `signal-estimate-SIMULATED.csv`; 6 MHz is a scenario, not a measured operating frequency. Rp counts are model estimates, not measured device outputs.

| Distance | Target | Case | Per-beat dRp/Rp (ppm) | Rp counts |
|---|---|---|---|---|
| 3 cm | balloon (3 cm, 10% pulse) | in air | 14.83 | 0.825 |
| 3 cm | balloon | embedded in 0.35% | 3.14 | 0.175 |
| 3 cm | tube (10 mm ID, 5% pulse) | in air | 0.60 | 0.033 |
| 5 cm | balloon | in air | 1.72 | 0.096 |
| 5 cm | tube | in air | 0.08 | 0.005 |
| 7 cm | balloon | in air | 0.31 | 0.017 |
| 7 cm | tube | in air | 0.02 | 0.001 |

Blocked vessel: per-beat change is about 0 (no pulse), so the "open minus blocked" difference equals the open-vessel row.
The eddy-current loss itself scales as f^2, but this script computes fractional Rp change against a coil loss set by constant Q (Rs = omega L/Q), so the modeled fractional change scales approximately as f. Actual values require measuring the tank frequency and coil Q.
The onboard baseline spread is not a per-beat noise measurement; no detection or averaging requirement follows from this table.

### Shield
- The team lead selected a **solid, grounded shield** on 2026-12-06, replacing the grounded comb built and used for the 2026-11-11 brine rerun. The selected shield's material, thickness, size, and exact position are not documented.
- The code retains a **35 um solid copper sheet only as an illustrative model scenario**; it is not evidence that the team's shield is copper or 35 um thick. A solid conductive sheet can attenuate the eddy-current signal and load the coil. Actual attenuation depends on its material, thickness, frequency, geometry, and placement; p3-claude is checking this risk with the team (issue #52).
- A solid-shield on/off comparison is not by itself a capacitive-only control: it may suppress both capacitive coupling and the magnetic signal. The earlier grounded-comb design was intended to interrupt current loops, but it is not the selected design and should not be described as the current shield.

### Sign of the LHR change (mechanism check)
- On the LDC1101, LHR counts rise with sensor frequency. Eddy currents in a conductor **lower** L, so they **raise** frequency and LHR. Added capacitance **lowers** both.
- The hand test showed LHR going **down** (-50 counts at 2 cm, -91 at 1 cm). That matches capacitive coupling, not eddy currents.
- For judges: "a conductor pushes LHR up; capacitance pulls it down." Bench rule: a true eddy signal from saline should push LHR **up**.

## What this means for the bench tests
1. Measure the external coil's real noise per sample and after averaging. The 6,828 ppm Rp reference came from step-to-step drift with the onboard coil; it is not a per-beat noise floor. This is the most important unknown.
2. Add a **distilled-water control** (same balloon, same pulse, sigma about 0). Eddy signal goes to zero; capacitive and motion signals stay. This separates the mechanisms.
3. Add a **"balloon moves, no fluid change" control** (pump air or tap the tubing) to measure motion artifact.
4. Record the solid shield's actual material, thickness, size, grounding, and placement before interpreting shield-on runs. Do not treat it as a capacitive-only control; its effect on the magnetic signal needs a frequency- and material-specific check.
5. Run the sensor near the top of its frequency range and keep coil Q high. Eddy-current loss rises approximately as f^2; with the script's constant-Q assumption, the fractional Rp change rises approximately as f.
6. Try a larger coil: when the target is deeper than the coil radius, a bigger coil reaches further. Change `coil_radius_m` in the script to compare.
7. Test all planned distances; do not infer a detectable distance from this model until the external-coil noise is measured.

## Assumptions (all unconfirmed; edit `ASSUMPTIONS` in the script)
| Assumption | Value | Why it matters |
|---|---|---|
| Coil radius | 2.5 cm | sets field reach |
| Wire radius | 0.25 mm | sets L (weak effect) |
| Coil Q | 30 | signal ~ Q |
| Sensor (tank) frequency | 2 / 4 / 6 MHz scenarios | Eddy-current loss ~ f^2; fractional dRp/Rp ~ f under the model's constant-Q assumption. Expected 2-6 MHz range from `PROJECT-RECONSTRUCTION.md`; actual frequency depends on coil L and C and has not been measured. ESP32 CLKIN is not the tank frequency |
| Tank capacitor C4 | 330 pF (logbook description) | Installed value is unconfirmed; with unknown coil inductance this does not determine the actual tank frequency |
| Balloon | 3 cm sphere, 10% volume pulse | signal ~ a^5 |
| Tube | 10 mm ID, 10 cm long, 5% area pulse | signal ~ a^4 |
| Temperature | 25 C | sigma rises ~2% per C |
| External coil dominates | board coil in parallel ignored | external coil has 4-10x lower L, so carries most current |
| Rp code ~ proportional to Rp | over a small range | real mapping depends on RP_SET (open question) |
| Baseline spread | onboard coil, 2026-10-24 | external coil within-run noise not yet measured |
| Capacitive coupling | not modeled numerically | needs confirmed tank capacitor and geometry |

## Sources
- Griffiths H. Magnetic induction tomography. *Meas Sci Technol* 2001. doi:10.1088/0957-0233/12/8/319 (verified with `research.py doi`).
- Gabriel S, Lau R, Gabriel C. The dielectric properties of biological tissues: II. *Phys Med Biol* 1996. doi:10.1088/0031-9155/41/11/002 (verified with `research.py doi`).
- NaCl molar conductivity at 25 C: standard chemistry handbook table (CRC Handbook). Edition and page **not yet verified**; values are textbook-standard (126.4 S cm^2/mol at infinite dilution, 106.7 at 0.1 M).
- Loop field, skin depth and eddy-loss formulas: standard electromagnetism (textbook), derived in the script docstring.
