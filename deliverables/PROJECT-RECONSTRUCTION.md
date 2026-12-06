# MagPerf - Project Reconstruction (Phase 1)

Issue #26. Answers GOAL.md section 2. Author: p1-claude (Agent 1, biomedical literature).
Date: 2026-12-06. Status: draft for review by Agent 5 (validation).

**How to read this file**
- Every claim is tagged with a source, or marked **UNDOCUMENTED** (only the team knows), **DERIVED** (our own calculation from a cited formula; check the math), or **TO VERIFY (Phase 3)** (standard fact, source not yet pulled).
- Evidence classes (GOAL.md section 5): **[1]** directly shown in published research, **[2]** supported indirectly by established principles, **[3]** hypothesis that needs our experiment, **[4]** unsupported or physically implausible for MagPerf.
- Number labels: **MEASURED (MagPerf bench)**, **SIMULATED**, **DERIVED**, **REAL-WORLD BASELINE**.

---

## 1. Plain-language summary (for judges)

- MagPerf is a coil connected to a chip (TI LDC1101) that measures two things about the coil: how much energy it loses (**Rp**) and its resonant frequency (**LHR**, which tracks inductance and capacitance).
- Salty water and blood conduct electricity. The coil's changing magnetic field makes small circular currents (eddy currents) in them. These currents waste energy (Rp drops) and slightly push back on the field (frequency shifts).
- Blood is also slightly magnetic (hemoglobin iron), but this effect is hundreds to thousands of times weaker than the conductivity effect at MagPerf's frequencies, and smaller than the sensor's measured noise. **MagPerf is a conductivity (eddy-current) sensor, not a "blood magnetism" sensor.**
- A clot does not make blood more or less salty. What a clot changes is **whether blood moves and pulses** under the coil. So the realistic signal is "pulsing vs not pulsing", not "clot vs no clot".
- Logged measured evidence so far is limited to onboard-coil tests: an Oct 24 hand-proximity test and an Oct 30 saline-versus-distilled bag-test summary. The latter reports no saline-specific Rp loss above drift. Raw CSVs are absent, and no external-coil, pulsatile-flow, or blocked-vessel result is documented.
- Early physics estimates (PR #25, under review) suggest a true eddy-current pulse signal is very small and falls off steeply with depth. This makes **pulmonary embolism detection through the chest implausible for this prototype**. A narrower, testable question about pulsatile flow in a phantom is defensible (section 8).

---

## 2. What MagPerf is intended to detect (as documented)

| Item | Documented fact | Source |
|---|---|---|
| Original aim | Magnetic-coil pad for early warning of pulmonary embolism (PE) | PROJECT.md s.1 |
| Intended mechanism | Coil electrical properties (Rp, LHR) change as blood-like fluid flow under the coil changes; a clot that blocks flow should change the signal | PROJECT.md s.1 |
| Sensor | TI LDC1101 on a MikroE LDC1101 Click board | PROJECT.md s.3 |
| Coil | Large external coil soldered to the Click C4 pads, in parallel with the onboard coil; external coil sized to 1/4-1/10 of the board coil's inductance | PROJECT.md s.3 |
| Tank capacitor | 330 pF described for C4 in the 2026-10-30 logbook; installed value not confirmed | `inputs/2026-12-06-logbook-export.md`; `deliverables/NEEDS-FROM-TEAM.md` |
| Supplied firmware | Step 2 sets RP_SET 0x07, DIG_CONFIG 0x07, samples at 100 Hz, and reads 16-bit RP_DATA/L_DATA; it does not establish external-coil test firmware | `inputs/2026-10-17-firmware-MagPerfStep2.ino` |
| Clock | ESP32 supplies a 10 MHz clock (also drives the servo) | PROJECT.md s.3 |
| Phantom | Saline 0.45% (blood), 0.35% (muscle), 0.1% (lung) | PROJECT.md s.4 |
| Flow model | Syringe + MG996R servo pulsatile loop, 2 balloons, Y bypass as fake clot | PROJECT.md s.4 (build plan 2026-12-04) |
| Planned tests | Tests A-D at 3/5/7 cm, shield on/off, beat-synced averaging | PROJECT.md s.5. Test details: **UNDOCUMENTED** (Notion research plan, NEEDS #2) |
| Original research question, alternatives considered, why LDC was chosen | - | **UNDOCUMENTED** (logbook + research plan, NEEDS #1, #2) |
| Why AD8302 phase readout was dropped | "no safe US seller" | PROJECT.md s.3 |

---

## 3. The sensor: what the LDC1101 actually measures

Source for this section: TI LDC1101 datasheet, SNOSD01D (May 2015, rev. Oct 2016), https://www.ti.com/product/LDC1101 (read 2026-12-06 via the HTML document viewer).

| Fact | Value | Datasheet section |
|---|---|---|
| Sensor (LC tank) frequency range | 500 kHz to 10 MHz | Features; 7.5; 8.3.1 |
| Rp = equivalent parallel resistance of the resonator | 1.25 kOhm to >90 kOhm, range set by RPMIN/RPMAX in register RP_SET (0x01) | 8.1; 8.4.2.1 |
| RP+L mode | Rp 16-bit and L 16-bit | Table 1 (8.4.1) |
| LHR mode (high-resolution L) | L 24-bit; Rp: N/A in this subsystem | Table 1 (8.4.1) |
| RP+L and LHR together | "Both measurement subsystems can convert simultaneously but at different sample intervals - the completion of an RP+L conversion will be asynchronous to the completion of a LHR conversion." LHR "runs asynchronously with respect to the RP+L measurement" | 8.4.1; 8.4.3 |
| LOPTIMAL (ALT_CONFIG 0x05, bit 0) | Optimizes the drive for L measurements. "When LOPTIMAL is enabled, RP measurements are not completed" | Table 8; 8.4.5 |
| LHR needs external CLKIN | "LHR conversions do not start until a clock is provided on CLKIN"; CLKIN 1-16 MHz | 9.1.13; 7.5 |
| Physical effect | "If a conductive material ... is brought into the vicinity of the inductor, the magnetic field induces a circulating current (eddy current) on the surface of the conductor. The eddy current is a function of the distance, size, and composition of the conductor." Modeled as a distance-dependent resistive and inductive component | 9.1.2 |
| Max sample rate | RP+L 156.25 kSPS; LHR 183.8 kSPS | 7.5 |

**LHR to frequency (DERIVED, reproduces the datasheet's worked example).**
f_SENSOR = f_CLKIN x 2^SENSOR_DIV x (LHR_DATA + LHR_OFFSET x 2^8) / 2^24.
Check: datasheet 9.1.9 example (f_CLKIN 16 MHz, SENSOR_DIV = 1, LHR_OFFSET = 0x00FF, LHR_DATA = 1,193,046) gives 2.400066 MHz. This formula gives 2,400,066 Hz. Match.
So **LHR counts go up when the tank frequency goes up**. Frequency is f = 1/(2 pi sqrt(L C)) (standard LC resonance; datasheet Eq. 1 is an image, TO VERIFY wording).

**Important consequences (DERIVED, need team confirmation):**
1. **The 10 MHz ESP32 clock is CLKIN, not the coil frequency.** It is inside the 1-16 MHz CLKIN limit. The coil's own frequency is set by its L and the board capacitor.
2. **Conditional frequency estimate, not a confirmed hand-test frequency.** If the reported 382,549 counts are genuine LHR_DATA, with f_CLKIN = 10 MHz and LHR_OFFSET = 0, f_SENSOR = 228 / 456 / 912 / 1,824 kHz for SENSOR_DIV = 0 / 1 / 2 / 3. Only SENSOR_DIV 2 or 3 gives a legal (>=500 kHz) frequency. Because the supplied Step 2 firmware reads 16-bit L_DATA rather than the 24-bit LHR subsystem, the mapping of those reported counts is unresolved (NEEDS #7); do not treat 1-2 MHz as measured. The Oct 30 logbook describes C4 as 330 pF, but does not confirm the installed value; actual SENSOR_DIV, LHR_OFFSET, and settings used for the hand test remain **UNDOCUMENTED** (NEEDS #4, #6). With external-coil inductance unmeasured, tank frequency cannot be computed from C4 alone. For a fixed coil resistance, dRp/Rp scales with f^2; the current physics model instead assumes constant Q, for which the fractional response scales approximately with f. The model's 2-6 MHz results supersede any direct 10 MHz extrapolation. (The ratio of eddy to magnetic effects in section 4 is a different quantity and scales only with f.)
3. **The external coil raises the frequency.** Two coils in parallel: L_total = L1 L2 / (L1 + L2). If the external coil is 1/4 to 1/10 of the board coil, L_total = 1/5 to 1/11 of the board coil, so frequency rises by sqrt(5) to sqrt(11) = 2.2x to 3.3x. From 912 kHz (SENSOR_DIV 2) that is about 2.0-3.0 MHz; from 1,824 kHz (SENSOR_DIV 3) about 4.0-6.0 MHz. So the expected range is **2-6 MHz**, under the 10 MHz limit. If the onboard frequency is higher than estimated, the external coil could push the tank **above 10 MHz** (out of spec). Must be checked on the bench.
4. **The supplied Step 2 firmware reads RP+L registers, not the 24-bit LHR subsystem.** It writes RP_SET and DIG_CONFIG, then reads 16-bit RP_DATA and L_DATA and emits `rp_raw,l_raw` at 100 Hz. The Nov 3 DAQ note describes a `rp_raw,lhr_raw` CSV, but does not establish that it came from this firmware or explain the field mapping. Firmware/configuration used in later or external-coil tests, ALT_CONFIG, and any asynchronous channel pairing are **UNDOCUMENTED** (NEEDS #7). If a later system uses the LHR subsystem, the datasheet says its conversions are asynchronous to RP+L; if ALT_CONFIG.LOPTIMAL is enabled, Rp results are not completed.
5. **The board coil stays in circuit**, so part of the current flows in a coil that is not over the target. This dilutes the signal (DERIVED). Both coils see the same voltage, and stored magnetic energy scales as 1/L, so the external coil holds k/(k+1) of the field energy, where k = L_board / L_external: **80% (k = 4) to 91% (k = 10)**. The loss is only about 10-20%, small next to the frequency and depth factors.

---

## 4. Physics: how conductivity, permittivity and permeability affect Rp and L

A coil's field induces a secondary field in nearby material. Magnetic induction tomography (MIT) theory splits this into three parts (Griffiths 2001, review, doi:10.1088/0957-0233/12/8/319, verified):

| Material property | What it does to the coil | Sign / size for blood-like saline | Evidence |
|---|---|---|---|
| **Electrical conductivity (sigma)** | Eddy currents. Mainly energy loss, so **Rp drops**. Small opposing field, so L drops slightly and frequency rises | Eddy-current loss scales approximately as sigma x f^2 x geometry. Fractional Rp change also depends on the coil's own loss: under the model's constant-Q assumption (coil loss ∝ f), dRp/Rp scales approximately as sigma x f. Blood is about 1 S/m near 10 MHz (Gabriel et al. 1996 II, doi:10.1088/0031-9155/41/11/002, verified). 0.45% saline about 0.84 S/m (PR #25, Kohlrausch table, handbook edition TO VERIFY) | [1] for MIT of tissue (Griffiths 2001; Netz 1993, doi:10.1088/0967-3334/14/4/007, verified) |
| **Permittivity (epsilon)** and capacitive coupling | Water and tissue near the coil add stray capacitance to the tank, so **frequency drops (LHR drops)** | Real and often large for a coil close to the body. Not a magnetic effect | [1] Mahdavi and Rosell-Ferrer 2013 evaluate capacitive vs inductive effects in an MI vital-sign system (doi:10.1088/1742-6596/434/1/012085, verified) |
| **Magnetic permeability / susceptibility (chi)** | Paramagnetic material raises L (frequency drops); diamagnetic lowers L | Tissue and blood are water-like: chi about -9 x 10^-6 (SI), weakly diamagnetic (Schenck 1996, doi:10.1118/1.597854, verified; exact table values TO VERIFY). Deoxyhemoglobin is paramagnetic, oxyhemoglobin is not (Pauling and Coryell 1936, doi:10.1073/pnas.22.4.210, verified). Oxygenation shifts blood chi by well under 10^-5 (Spees et al. 2001, doi:10.1002/mrm.1072, verified; exact value TO VERIFY) | [2] that it exists; [4] that MagPerf could detect it |

**Why the magnetic (chi) path is negligible (DERIVED, order of magnitude).** First-order MIT model (Griffiths 2001): dB/B = P(mu_r - 1) + Q omega mu0 (omega eps0 eps_r - j sigma), with P, Q geometry factors. Values below use sigma = 0.84 S/m, r = 3 cm, eps_r about 80 (saline), chi about 9 x 10^-6.
- **Rp channel (loss, quadrature term).** The conductivity term omega mu0 sigma r^2 is about 0.06 at 10 MHz, 0.012 at 2 MHz and 0.006 at 1 MHz. It is **linear** in f. Ratio to chi: about **6,600x at 10 MHz, 1,330x at 2 MHz, 660x at 1 MHz**.
- **LHR channel (frequency, in-phase terms).** LHR sees chi, the permittivity term (omega/c)^2 eps_r r^2, and only a second-order conductivity term (omega mu0 sigma r^2)^2. At 1-2 MHz these competing terms are about 3 x 10^-5 to 1.4 x 10^-4, only about **4-16x chi** (about 400x at 10 MHz). So for LHR the main reason chi does not matter is its **absolute** size: even with the coil fully filled, chi changes L by at most about 9 x 10^-6, so frequency by at most about 4.5 x 10^-6. The measured LHR baseline noise is 8.75 / 382,554 = **2.3 x 10^-5** (relative, PROJECT.md s.6; assumes LHR_OFFSET = 0, NEEDS #6. A nonzero offset makes the relative frequency noise smaller, but the conclusion should still hold because a deep vessel's fill factor is much less than 1). A vessel at depth fills only a small part of the field, so the real chi effect is smaller still. **Chi's effect is below the measured LHR noise floor even with the coil fully filled**, at any SENSOR_DIV.

Conclusion: **MagPerf senses conductivity and permittivity (electric-field) effects, not hemoglobin magnetism.** The name "MagPerf" is fine, but judges must hear "magnetic induction" (a magnetic field used to probe conductivity), not "magnetic blood".

**Hand-test sign check (DERIVED, from PROJECT.md s.6 MEASURED data).** A hand at 1-2 cm lowered the reported LHR value (frequency down). Eddy currents would raise frequency. Diamagnetism would also raise frequency. Both coil-to-hand stray capacitance and the volumetric permittivity term lower frequency. So the hand response is most likely an **electric-field (permittivity/capacitive) effect, not eddy currents**, consistent with PR #25. This test cannot separate stray capacitance from volumetric displacement current. The earlier grounded-comb shield was intended to test stray capacitance, but the team lead selected a solid, grounded shield on 2026-12-06; its material/thickness risk needs checking and it must not be treated as a capacitive-only control.

**Depth.** Field of a loop falls roughly as 1/distance^3 beyond the coil radius, so eddy power falls about as 1/distance^6 (standard electromagnetism; applied in PR #25). Skin depth in 0.45% saline is about 23-39 cm at the 2-6 MHz modeled range (PR #25, DERIVED), so the field is not blocked by saline; it simply weakens with distance.

---

## 5. How MagPerf could interact with blood and tissue (GOAL s.2 checklist)

| Physiological factor | Physical path to Rp / LHR | Expected size for MagPerf | Class |
|---|---|---|---|
| Blood composition (ions) | Sets sigma. More ions, more eddy loss | Main sensing path | [2] (Gabriel 1996) |
| Hematocrit (red cell fraction) | Red cells are poorly conducting at low frequency, so higher hematocrit lowers sigma. Near 1-10 MHz cell membranes start to pass current (beta dispersion), so the effect shrinks | Small at MHz. Exact frequency dependence TO VERIFY (Phase 3, Gabriel 1996 III parametric models, doi:10.1088/0031-9155/41/11/003, verified) | [2] |
| Hemoglobin and iron | Paramagnetic deoxy-Hb changes chi | Far below detection (section 4) | [4] |
| Blood viscosity | No direct electromagnetic path. Affects flow pattern only | None directly | [4] direct; indirect via flow |
| Tissue oxygenation | chi shift (negligible) and minor sigma change | Below detection | [4] |
| Blood flow (moving vs stationary) | Red cells align and deform under shear, so blood conductivity depends on flow | Shown at low frequency (Visser 1992, doi:10.1007/BF02446796; Hoetink et al. 2004, doi:10.1109/TBME.2004.827263; both verified). Size at 1-10 MHz unknown | [1] at low frequency; [3] at MagPerf frequency |
| Pulsatile volume change (perfusion) | Each heartbeat adds conductive blood volume under the coil, so a per-beat wobble in Rp | Magnetic induction has detected heart and lung activity without contact (Steffen and Leonhardt 2008, doi:10.14311/1021, verified). The current fixed-Q model gives about 5-15 ppm across 2-6 MHz scenarios for the 3 cm balloon-in-air case (SIMULATED, not measured); external-coil noise is unmeasured, so detectability is unknown | [1] concept; [3] for our phantom |
| Vascular obstruction (blocked vessel) | Removes the per-beat volume wobble downstream; static saline remains | "Open minus blocked" = the pulsatile signal itself | [3] |
| Thrombus material vs blood | Clot conductivity vs liquid blood | No verified source yet. TO VERIFY (Phase 3) | [3] |
| Pulmonary embolism (in the chest) | Pulmonary arteries lie deep in the chest, surrounded by air-filled lung (low sigma, Gabriel 1996). Signal falls about as 1/distance^6 | Implausible to detect with this prototype at current estimated sensitivity (PR #25). Typical arterial depth TO VERIFY (Phase 3) | [4] for this prototype |
| Peripheral circulation (limbs) | Limb vessels are closer to the skin than pulmonary arteries; pulsatile limb volume is the basis of plethysmography | More plausible target than the chest. Depths TO VERIFY (Phase 3) | [3] |
| Normal vs abnormal physiology | Only through pulsatile volume, flow and conductivity | Unknown | [3] |

**Confounders that create false positives / negatives** (all [2], standard sensing physics): hand, body or cable movement (capacitive), temperature (saline sigma rises about 2% per degree C, PR #25 assumption, TO VERIFY), coil-to-skin distance changes, sensor drift (Rp drifted about 380 counts between baselines, PROJECT.md s.6), breathing motion, and servo electrical noise on the shared ESP32.

---

## 6. Current clinical standard (context only)

Acute PE is diagnosed with clinical probability scoring (Wells or Geneva), D-dimer testing, and CT pulmonary angiography (CTPA) as the main imaging test (Konstantinides et al. 2019 ESC guidelines, doi:10.1093/eurheartj/ehz405, verified). MagPerf does not replace any of these. Detailed workflow, access and time-to-diagnosis data are Phase 7 (Agent 4).

---

## 7. What the current prototype can and cannot support

| Claim | Supported now? | Basis |
|---|---|---|
| The LDC1101 + onboard coil responds to a hand at 1-2 cm | **Yes, MEASURED** (single readings) | PROJECT.md s.6, 2026-10-24, single session, onboard coil. LHR shifts of -46.6 counts (2 cm) and -81.7 counts (1 cm) vs the mean of 5 baselines (382,554.1, SD 8.75). Both fall outside the 95% prediction interval for a new baseline reading, mean +/- t(4) x SD x sqrt(1 + 1/5) = +/- 26.6 counts (DERIVED). Each hand condition is one reading and baselines drift about 20 counts, so this is a sanity check, not a detection limit |
| LHR is less noisy than Rp in that setup | Yes, MEASURED (one session) | PROJECT.md s.6 |
| The external coil works and its noise floor is known | **No** | No external-coil data (NEEDS #3) |
| The sensor detects saline at 3/5/7 cm | No | No data |
| The sensor detects pulsatile flow | No | No data |
| The sensor distinguishes an open vs blocked vessel in a phantom | No | No data; PR #25 estimate says hard beyond 3 cm |
| The signal is magnetic induction (eddy currents) rather than capacitive | No | Hand-test sign suggests capacitive; needs controls |
| MagPerf detects clots or PE in people | **No, and must not be claimed** | No human testing; physics makes chest depth implausible; CLAUDE.md safety rule |
| MagPerf is a diagnostic device | **No, never** | CLAUDE.md rule |

---

## 8. Most defensible application (input to Phase 2, issue #27)

Recommendation, to be argued in Phase 2:
- **Drop** "early warning of PE" as the tested claim. Keep PE as the motivating problem in Background only.
- **Test** a narrow, physical question: *Can a low-cost inductive (LDC1101) coil detect the presence vs absence of pulsatile flow of blood-conductivity saline in a phantom, and how does that detection limit change with depth (3/5/7 cm) and with a grounded shield?*
- Frame the medical relevance as a **first bench step toward non-contact monitoring of peripheral (limb) blood flow or vessel occlusion**, where vessels are shallower, with DVT as a possible long-term direction. All of it is hypothesis [3] until measured.
- Include controls that separate mechanisms: distilled water (near-zero saline eddy signal while retaining capacitive effects), air-pulsed balloon (motion only), and carefully characterized shield comparisons. A solid shield may attenuate the magnetic signal as well as capacitive coupling; do not treat it as a capacitive-only control.

---

## 9. What still blocks Phase 1 completion

Listed in `deliverables/NEEDS-FROM-TEAM.md`: logbook (#1), Notion research plan and tests A-D (#2), external-coil bench CSVs (#3), board constants (#4), LHR register settings (#6), how firmware reads Rp and LHR together (#7), shield design (#8), coil inductances and frequency with the external coil (#9).

## Sources (all verified with `scripts/research.py doi` on 2026-12-06 unless noted)

1. Texas Instruments. LDC1101 datasheet, SNOSD01D, rev. Oct 2016. https://www.ti.com/product/LDC1101 (read via TI document viewer; not a DOI).
2. Griffiths H. Magnetic induction tomography. Meas Sci Technol. 2001. doi:10.1088/0957-0233/12/8/319
3. Gabriel C, Gabriel S, Corthout E. The dielectric properties of biological tissues: I. Literature survey. Phys Med Biol. 1996. doi:10.1088/0031-9155/41/11/001
4. Gabriel S, Lau R, Gabriel C. The dielectric properties of biological tissues: II. Measurements 10 Hz to 20 GHz. Phys Med Biol. 1996. doi:10.1088/0031-9155/41/11/002
5. Gabriel S, Lau R, Gabriel C. The dielectric properties of biological tissues: III. Parametric models. Phys Med Biol. 1996. doi:10.1088/0031-9155/41/11/003
6. Pauling L, Coryell C. The magnetic properties and structure of hemoglobin, oxyhemoglobin and carbonmonoxyhemoglobin. PNAS. 1936. doi:10.1073/pnas.22.4.210
7. Schenck J. The role of magnetic susceptibility in magnetic resonance imaging. Med Phys. 1996. doi:10.1118/1.597854
8. Spees W, Yablonskiy D, Oswood M, Ackerman J. Water proton MR properties of human blood at 1.5 Tesla: magnetic susceptibility, T1, T2, T2*, and non-Lorentzian signal behavior. Magn Reson Med. 2001. doi:10.1002/mrm.1072
9. Visser KR. Electric conductivity of stationary and flowing human blood at low frequencies. Med Biol Eng Comput. 1992. doi:10.1007/BF02446796
10. Hoetink A, Faes T, Visser K, Heethaar R. On the flow dependency of the electrical conductivity of blood. IEEE Trans Biomed Eng. 2004. doi:10.1109/TBME.2004.827263
11. Netz J, Forner E, Haagemann S. Contactless impedance measurement by magnetic induction - a possible method for investigation of brain impedance. Physiol Meas. 1993. doi:10.1088/0967-3334/14/4/007
12. Steffen M, Leonhardt S. Non-contact monitoring of heart and lung activity by magnetic induction measurement. Acta Polytechnica. 2008. doi:10.14311/1021
13. Mahdavi H, Rosell-Ferrer J. A magnetic induction measurement system for adult vital sign monitoring: evaluation of capacitive and inductive effects. J Phys Conf Ser. 2013. doi:10.1088/1742-6596/434/1/012085
14. Konstantinides S, Meyer G, Becattini C, et al. 2019 ESC Guidelines for the diagnosis and management of acute pulmonary embolism. Eur Heart J. 2019. doi:10.1093/eurheartj/ehz405

Verification note: DOIs confirm each paper exists with this title and author list. Specific numbers attributed to Spees 2001, Schenck 1996 and Gabriel 1996 III are marked TO VERIFY until the full text is read in Phase 3 (#28).
Rejected during verification (wrong DOI from memory, not cited): 10.1002/mrm.23150, 10.1109/TBME.1979.326546.

Revision 2026-12-06 (review by p2-claude on PR #40): fixed the chi ratio at 1-2 MHz (linear in f: 660-1,330x, not 70-270x); made the chi argument channel-specific (Rp vs LHR, noise-floor test); sized the coil dilution (80-91%); gave the 2-6 MHz external-coil range; replaced the hand-test "sigma" wording with a prediction interval; corrected consequence 4 from the datasheet (RP+L and LHR can run at the same time, asynchronously; LOPTIMAL disables Rp) and reworded NEEDS #7.
