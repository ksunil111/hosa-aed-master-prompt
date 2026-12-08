# MagPerf Preliminary Literature Review

## Scope

This review is a starting evidence map for MagPerf's bench-phantom phase. It covers pulmonary embolism (PE), electrical/bioimpedance sensing, magnetic induction tomography, and portable eddy-current sensing. It does not claim clinical validity for MagPerf. Electrical impedance tomography (EIT) papers use imaging arrays or multiple measurement locations to estimate regional perfusion distribution; that is evidence for the plausibility of perfusion sensing, not a demonstration of a single-point coil signal.

## What the literature supports

1. **PE changes lung perfusion, so an electrical measurement of perfusion distribution is a credible research target.** The porcine model, bedside evidence, and EIT review listed below examine PE-related impedance/perfusion changes (PMIDs 39780173, 41684371, 38322858, 39065936). These papers support continued investigation of noninvasive perfusion sensing, not a specific coil design.

2. **Bioimpedance/EIT methods have been used to study PE at clinical or preclinical levels.** A 2025 porcine model describes dynamic EIT monitoring of acute PE in 12 anesthetized pigs using a before/after self-control design (PMID 39780173). A 2025 review summarizes bedside EIT applications, while a 2024 case report describes detection or monitoring in one patient (PMIDs 41684371 and 38322858). A 2022 simulation compares massive and segmental blockage with multi-band bioimpedance and EIT reconstruction (PMID 34986471).

3. **Magnetic and eddy-current sensing has also been investigated for tissue and blood-related abnormalities.** A 2024 magnetic-induction-tomography simulation examines abdominal hemorrhage (PMID 39352240), while a 2025 eddy-current-damping study examines transcranial stroke detection (PMID 41438080). These results show that magnetic sensing can be explored beyond conventional electrical-contact impedance, but they do not establish that a small coil can detect a pulmonary clot.

## Evidence table

| Study | Design | n | Sensing modality | Key quantitative result | Relevance to MagPerf |
|---|---|---:|---|---|---|
| Porcine acute-PE EIT model (2025) | Preclinical animal model; pulsatile, before/after acute-PE self-control design | 12 pigs (20.75 ± 2.56 kg) | Dynamic electrical impedance tomography | Pulsatility method vs hypertonic-saline reference: Kappa = 0.75 (P < 0.05); amplitude and SARC, both P < 0.001 | Closest perfusion analog to beat-synced sensing; does not validate a single coil |
| Bedside PE EIT review (2025) | Narrative review of bedside applications | Review; no new patient n | Electrical impedance tomography | Summarizes bedside PE detection and monitoring evidence | Shows clinical interest, but uses imaging arrays or multiple measurements |
| Bedside PE EIT case report (2024) | Case report | 1 | Electrical impedance tomography | Reports monitoring in a patient | Low generalizability; analogy only |
| PE simulation (2022) | Computational simulation | Not applicable | Multi-band bioimpedance + EIT reconstruction | Estimator vs perfusion: R = 0.91, errors < 6% (simulation); 3-5% errors under varied respiration | Shows reconstruction approach; not measured bench data |
| Abdominal hemorrhage MIT (2024) | Simulation + phantom experiment | Not applicable | Magnetic induction tomography | Phase-difference sensitivity rises roughly linearly as bleed radius grows from 10 to 30 mm | Related sensing physics; includes phantom work, but not pulmonary flow |
| Portable stroke eddy-current study (2025) | Experimental/model-development study; target is transcranial stroke | Human testing reported in hemorrhagic-stroke patients vs healthy individuals; n not reported in abstract | Eddy-current damping sensor | Abstract reports high accuracy and specificity but gives no numerical values | Hardware analog for eddy-current damping; target is a static brain bleed, not blocked flow. No result transfers to PE or validates MagPerf. Abstract reports a provisional patent (COI) |

Numbers are from the abstracts. Rows without numbers have none in the abstract.

## Clinical relevance and current pathway

PE can be life-threatening and diagnosis depends on clinical probability assessment, D-dimer testing in selected low-to-intermediate-probability patients, and imaging when indicated; computed tomography pulmonary angiography (CTPA) is a central diagnostic tool (doi:10.1093/eurheartj/ehz405). A patient-level meta-analysis found that after a normal CTPA, patients with likely clinical probability had 3-month VTE and fatal PE incidences of 2.0% and 0.48%; VTE incidence was 6.3% in the subgroup with a Wells score above 6 (PMID 28569924). In the YEARS cohort comparison, CTPA was avoided in 52% versus 32% of Wells-score controls, with 3-month diagnostic failure of 0.35% versus 0.73% (PMID 30198551). These sources describe established diagnostic pathways and residual uncertainty; they do not establish a role for MagPerf.

## Tissue properties and magnetic susceptibility

For an inductive coil operating in the MHz range, tissue contrast cannot be inferred from phantom saline conductivity alone. The Gabriel tissue-dielectric series provides measured/parametric tissue permittivity and conductivity data across the frequency spectrum; the 1996 series and its measured and parametric components should be used for MHz tissue estimates (doi:10.1088/0031-9155/41/11/001, doi:10.1088/0031-9155/41/11/002, doi:10.1088/0031-9155/41/11/003).

Oxy- and deoxyhemoglobin differ in bulk magnetic susceptibility, so blood oxygenation can contribute to magnetic measurements; a 2021 comparative study reports the susceptibility difference for HbA and HbS (doi:10.1002/mrm.28668). The magnitude and phase relevance to a 1-10 MHz LDC1101 coil remain to be estimated and must not be assumed from MRI-frequency susceptometry.

## What the literature does not establish

- It does not show that an external LDC1101 coil can detect a clot in a deep pulmonary vessel.
- It does not establish a 3, 5, or 7 cm detection limit for MagPerf.
- It does not justify the physiological concentrations or phantom geometry in PROJECT.md as measured from the literature.
- It does not establish a diagnostic cutoff, sensitivity, specificity, or clinical accuracy.
- It does not establish that EIT success transfers to inductive eddy-current sensing, because the source papers use different sensing physics and imaging arrangements.
- It does not establish that MagPerf can measure flow passively. An EIT perfusion strategy using an injected hypertonic-saline bolus as contrast is described in PMID 41684371. PMID 39780173 reports a passive, beat-synced pulsatility method and uses saline as an invasive reference. Both rely on electrode-array EIT; neither proves that a passive single coil detects flow.

## Implications for the bench work

The first research goal is to test whether the sensor can produce a reproducible, distance-dependent signal from an open versus blocked saline-flow state. The next goal is to compare shield and no-shield measurements with baseline drift and random noise. The bench evidence must stand on measured external-coil data before any performance claim is made.

## Recommended next questions

- Is magnetic-induction-tomography sensitivity commonly reported in a way that can be compared with the LDC1101 channel units?
- Which tissue and blood properties are relevant at the sensor's operating frequency?
- What phantom geometry and conductivity contrast are justified for a small external coil?
- Can a blocked-flow state produce a signal above both Rp and LHR baseline noise at 3, 5, and 7 cm?

## Evidence standard

No citation is used for a measured claim unless a source is verified through the repository's PMID or DOI tools and the claim is consistent with the verified paper title and abstract. EIT and magnetic sensing are separated from MagPerf's bench results.
