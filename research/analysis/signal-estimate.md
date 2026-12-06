# Signal estimate: open vs blocked vessel at 3 / 5 / 7 cm (MODEL ESTIMATE)

Issue #24. Reproduce with `python research/analysis/signal_estimate.py`.
Outputs: `signal-estimate-SIMULATED.csv` (this folder), `research/figures/signal-estimate-SIMULATED.png`.
**Every number here is a physics model (SIMULATED), not bench data.** All inputs are assumptions; see "Assumptions".

## Plain-language summary (for judges)
- The coil's changing magnetic field drives tiny circular currents (eddy currents) in salt water. They waste energy, which the sensor reads as a drop in **Rp**.
- A clot does **not** change how salty the water is. Blocked saline is still under the coil; it just stops pulsing. So "open vs blocked" is not a steady difference. It is **whether a per-beat wobble exists**. In an open vessel the balloon/vessel swells each beat; when blocked, that wobble disappears.
- The field weakens about like 1/distance^3, so the wasted energy falls about like 1/distance^6. Going from 3 cm to 7 cm cuts the signal about 50x.
- **Main finding:** with our current assumptions, the eddy-current (true "magnetic induction") per-beat signal is about **25 ppm of Rp at 3 cm** and under **3 ppm at 5-7 cm** (best case, 10 MHz, balloon in air). The Rp noise we measured (onboard coil) is about **6,800 ppm**. Beat averaging cannot close a gap that large (it would need ~10^6 beats or more).
- So the LHR response seen in the hand test is almost certainly **not** eddy currents. It is most likely **capacitive coupling** (the body/water acts like a capacitor plate near the coil) and **movement**. That kind of signal is real and may be usable, but we must name it correctly and control for it.

## Method (math)
1. **Saline conductivity** at 25 C from NaCl molar conductivity (Kohlrausch table, interpolated): sigma = c x Lambda(c).
   - 0.10% = 0.20 S/m, 0.35% = 0.66 S/m, 0.45% = 0.84 S/m, 0.9% = 1.64 S/m.
   - The 0.9% value (0.154 M) is above the table's top point (0.1 M), so Lambda is held at 106.7 and sigma is slightly overstated (real value about 1.6 S/m). The 0.45% and 0.35% values are inside the table.
   - Check: Gabriel et al. 1996 (doi:10.1088/0031-9155/41/11/002) give blood about 1 S/m near 10 MHz, so 0.45% saline is a fair "blood" stand-in.
2. **Skin depth** delta = 1 / sqrt(pi f mu0 sigma). For 0.45% saline: 39 cm at 2 MHz, 25 cm at 5 MHz, 17 cm at 10 MHz. Much larger than the vessel, so the **weak-coupling** limit holds: eddy power P ~ sigma omega^2 B^2 (Griffiths 2001, doi:10.1088/0957-0233/12/8/319).
3. **Coil field**: exact single-loop formula (elliptic integrals), radius R = 2.5 cm.
4. **Eddy loss to coil resistance** (time-averaged, peak current I):
   - Sphere radius a (balloon): dRs = sigma omega^2 b^2 (2 pi a^5 / 15), b = field per amp at the sphere.
   - Horizontal tube radius a: dRs = sigma omega^2 Integral[ b_transverse^2 pi a^4/4 + b_axial^2 pi a^4/8 ] dx.
   - Coil: Rs = omega L / Q, L = mu0 N^2 R (ln(8R/a_wire) - 2). Then **dRp/Rp = -dRs/Rs**. The number of turns N cancels.
5. **Per-beat (pulsatile) signal**: sphere loss ~ a^5, so dLoss/Loss = (5/3) dV/V. Tube loss ~ a^4, so dLoss/Loss = 2 dA/A.
6. **Inductance (LHR) part** of the eddy effect: smaller than the resistive part by about (a/delta)^2/10. Printed in the CSV; it is 10^-4 counts or less (negligible).
7. **Embedded case**: if the vessel sits inside 0.35% "muscle" saline, only the conductivity contrast (0.84 - 0.66 = 0.18 S/m) counts (first-order approximation).
8. **Noise floor** (PROJECT.md section 6, onboard coil): Rp 380 / 55,650 counts = 6,828 ppm; LHR 9 / 382,549 = 23.5 ppm. Averaging N beats lowers random noise by sqrt(N). Beats for SNR 3 = (3 x noise / signal)^2.
   - Caution: the 380-count Rp figure is the spread between baselines (drift), not random noise within one reading. Drift does not average down as sqrt(N). The beats-for-SNR column assumes random noise; drift must first be removed by detrending or beat-synced differencing (see issue #22).
9. **Distance** means coil face to balloon/tube **center** in this model. If the bench measures to the balloon **surface**, a 3 cm surface distance puts the 3 cm balloon's center at 4.5 cm, and the 3 cm best case drops about 5x (about 5 ppm, not 25). The bench team must record which one they measure.

## Results (10 MHz, Q = 30, 5 cm coil; full table for 2/5/10 MHz in the CSV)

| Distance | Target | Case | Per-beat dRp/Rp (ppm) | Rp counts | Beats for SNR 3 |
|---|---|---|---|---|---|
| 3 cm | balloon (3 cm, 10% pulse) | in air | 24.7 | 1.4 | ~7 x 10^5 |
| 3 cm | balloon | embedded in 0.35% | 5.2 | 0.3 | ~1.5 x 10^7 |
| 3 cm | tube (10 mm ID, 5% pulse) | in air | 1.0 | 0.06 | ~4 x 10^8 |
| 5 cm | balloon | in air | 2.9 | 0.16 | ~5 x 10^7 |
| 5 cm | tube | in air | 0.14 | 0.008 | ~2 x 10^10 |
| 7 cm | balloon | in air | 0.52 | 0.03 | ~1.6 x 10^9 |
| 7 cm | tube | in air | 0.03 | 0.002 | ~5 x 10^11 |

Blocked vessel: per-beat change is about 0 (no pulse), so the "open minus blocked" difference equals the open-vessel row.
Signal scales as f^2: 5 MHz gives 1/4 and 2 MHz gives 1/25 of these values.

### Shield
- **Solid metal sheet** (e.g. 35 um copper) is 1.7 skin depths thick at 10 MHz (copper delta = 21 um). It cuts the eddy signal to about 3.5% or less (9% at 5 MHz, 22% at 2 MHz). A solid shield between coil and phantom would kill the inductive signal.
- **Slotted or thin electrostatic shield** (grounded, with slits so eddy currents cannot circle): passes the magnetic field (~1x) but blocks capacitive coupling.
- So **shield on vs off is a useful control**: if the pulse signal disappears with a slotted grounded shield, the signal was capacitive, not inductive.
- A solid shield close to the coil also loads the coil itself (large Rp/Q drop), not just blocks the field. Expect the baseline to shift when a solid shield is added.

### Sign of the LHR change (mechanism check)
- On the LDC1101, LHR counts rise with sensor frequency. Eddy currents in a conductor **lower** L, so they **raise** frequency and LHR. Added capacitance **lowers** both.
- The hand test showed LHR going **down** (-50 counts at 2 cm, -91 at 1 cm). That matches capacitive coupling, not eddy currents.
- For judges: "a conductor pushes LHR up; capacitance pulls it down." Bench rule: a true eddy signal from saline should push LHR **up**.

## What this means for the bench tests
1. Measure the external coil's real noise per sample and after averaging. The 6,828 ppm Rp floor came from step-to-step drift with the onboard coil, so the external coil may be much better. This is the most important unknown.
2. Add a **distilled-water control** (same balloon, same pulse, sigma about 0). Eddy signal goes to zero; capacitive and motion signals stay. This separates the mechanisms.
3. Add a **"balloon moves, no fluid change" control** (pump air or tap the tubing) to measure motion artifact.
4. Use the shield (slotted, grounded) as the capacitive-coupling control, not as a noise fix. Confirm the shield's design (solid vs slotted) with the team.
5. Run the sensor near the top of its frequency range (signal ~ f^2) and keep coil Q high (signal ~ Q).
6. Try a larger coil: when the target is deeper than the coil radius, a bigger coil reaches further. Change `coil_radius_m` in the script to compare.
7. Expect 3 cm to be the only distance with a chance for a true inductive signal. Frame 5 and 7 cm as "find the limit".

## Assumptions (all unconfirmed; edit `ASSUMPTIONS` in the script)
| Assumption | Value | Why it matters |
|---|---|---|
| Coil radius | 2.5 cm | sets field reach |
| Wire radius | 0.25 mm | sets L (weak effect) |
| Coil Q | 30 | signal ~ Q |
| Sensor (tank) frequency | 2 / 5 / 10 MHz | signal ~ f^2. The 10 MHz ESP32 clock is the LDC reference clock, not necessarily the tank frequency |
| Balloon | 3 cm sphere, 10% volume pulse | signal ~ a^5 |
| Tube | 10 mm ID, 10 cm long, 5% area pulse | signal ~ a^4 |
| Temperature | 25 C | sigma rises ~2% per C |
| External coil dominates | board coil in parallel ignored | external coil has 4-10x lower L, so carries most current |
| Rp code ~ proportional to Rp | over a small range | real mapping depends on RP_SET (open question) |
| Noise floor | onboard coil, 2026-10-24 | external coil not yet measured |
| Capacitive coupling | not modeled numerically | needs real tank capacitor and geometry |

## Sources
- Griffiths H. Magnetic induction tomography. *Meas Sci Technol* 2001. doi:10.1088/0957-0233/12/8/319 (verified with `research.py doi`).
- Gabriel S, Lau R, Gabriel C. The dielectric properties of biological tissues: II. *Phys Med Biol* 1996. doi:10.1088/0031-9155/41/11/002 (verified with `research.py doi`).
- NaCl molar conductivity at 25 C: standard chemistry handbook table (CRC Handbook). Edition and page **not yet verified**; values are textbook-standard (126.4 S cm^2/mol at infinite dilution, 106.7 at 0.1 M).
- Loop field, skin depth and eddy-loss formulas: standard electromagnetism (textbook), derived in the script docstring.
