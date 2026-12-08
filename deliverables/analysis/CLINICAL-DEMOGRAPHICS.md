# Clinical relevance and demographics

**Scope:** REAL-WORLD baseline evidence for pulmonary embolism (PE), its diagnostic pathway, and possible settings for Vascera research. This document does not claim Vascera is diagnostic, and it makes no measured claim until external-coil bench data exist.

## 1. Public-health burden

### REAL-WORLD BASELINE

- PE is the lung manifestation of venous thromboembolism (VTE). It occurs when a venous clot, often from a deep-vein thrombosis, travels to the lungs and can be fatal. VTE includes DVT and PE and is associated with recurrent disease and long-term complications. [CDC, 2025](https://www.cdc.gov/blood-clots/about/index.html)
- PE is underdiagnosed and can occur with or without DVT symptoms. Clinical signs are nonspecific, while DVT can be silent. [CDC, 2025](https://www.cdc.gov/blood-clots/about/index.html)
- CDC estimates that up to 900,000 people in the United States are affected by VTE each year and that 60,000-100,000 Americans die of VTE each year. Sudden death is the first symptom in about 25% of people who have a PE. These are estimated national totals, not a Florida or Tampa Bay incidence rate. [CDC, facts and statistics](https://www.cdc.gov/blood-clots/data-research/facts-stats/index.html)
- A 2026 Nature Reviews Cardiology review provides a global, current synthesis of DVT/PE incidence and outcome estimates; the exact values should be extracted from the article and regional denominators documented before use in the poster. [PMID:42802155](https://pubmed.ncbi.nlm.nih.gov/42802155/)
- A 2025 nationwide hospital-based study documents PE epidemiology in China, but it is not a United States incidence estimate. [PMID:39759425](https://pubmed.ncbi.nlm.nih.gov/39759425/)

### Evidence gap

No Florida or Tampa Bay PE/VTE results have been extracted for this package, and no team-approved US incidence file is available. CDC WONDER's 2018-2024 Multiple Cause of Death data is a candidate for a county- or state-level PE mortality query, but no query was run and no local mortality result is reported here. It contains death-certificate outcomes, not PE incidence or hospitalization data.

Therefore, the following are not asserted:

- A Tampa Bay PE incidence rate;
- A Florida or Tampa Bay PE mortality rate (CDC WONDER query pending);
- A Florida PE hospitalization rate;
- A Florida CT scanner or CTPA access estimate;
- A local treatment-delay estimate.

These items belong in the real-world baseline only after a documented public dataset or peer-reviewed source is added.

## 2. Diagnostic pathway and urgency

### REAL-WORLD BASELINE

The standard clinical evaluation combines symptom and risk assessment, D-dimer where appropriate, lower-extremity ultrasound for suspected DVT, and CTPA or alternative imaging for suspected PE. CTPA is the standard PE imaging test; V/Q imaging and invasive pulmonary angiography have defined alternative roles. [CDC, 2024](https://www.cdc.gov/blood-clots/testing-diagnosis/index.html)

The diagnostic pathway creates several time-sensitive decisions:

1. Assess symptoms and PE/DVT risk.
2. Use D-dimer or imaging according to clinical probability and patient factors.
3. Confirm PE with CTPA or an appropriate alternative.
4. Begin appropriate treatment; severe PE may require thrombolysis or procedural intervention.

This is a clinical decision support context, not a laboratory or imaging replacement context.

## 3. Access and underserved-population relevance

### REAL-WORLD BASELINE

VTE risk is distributed across many common settings and conditions, including surgery, fracture, hospitalization, prolonged immobility, cancer, heart or lung disease, pregnancy, older age, obesity, previous VTE, and inherited or acquired clotting disorders. [CDC, 2024](https://www.cdc.gov/blood-clots/risk-factors/index.html)

The defensible access-gap claim is narrower than "Vascera can close an access gap":

- CTPA and other confirmatory tests require clinical referral, imaging equipment, contrast access, radiation or alternative-imaging tradeoffs, and interpretation.
- A future, portable, low-cost sensor could only matter if it changes an established workflow, such as earlier escalation or monitoring for deterioration.
- The effect of a Vascera-style signal on triage is unknown until sensing validity, specificity, false-negative risk, and human factors are evaluated.

### Florida and Tampa Bay

**Hillsborough population and income:** The 2023 ACS 5-year county estimate is 1,489,634 people and median household income is $75,011 (MOE +/- $1,202). The population estimate is controlled to the Census Bureau's official population estimates, so ACS reports no population MOE (code `-555555555`). See `deliverables/analysis/TAMPA-BAY-ACCESS-EVIDENCE.md`, `deliverables/analysis/ACS-HILLSBOROUGH-STATISTICS.md`, and `research/data/SOURCES.md`. The 1,480,484 person tract sum is a descriptive result for retained tracts, not a county PE-rate denominator.

**Regional services:** Tampa General Hospital describes a regional network of hospital-based and freestanding emergency departments, on-site specialists, and air/ground transport. Its public service page does not state local CTPA or ultrasound capacity, utilization, wait times, or countywide coverage; this does not establish equitable or timely access. See `deliverables/analysis/TAMPA-BAY-ACCESS-EVIDENCE.md`.

**UNDOCUMENTED:** Florida/Tampa Bay PE/VTE rates or counts, PE-specific hospitalizations and deaths, CTPA/ultrasound capacity and availability, imaging wait times, insurance coverage, transport time, diagnosis delays, and disparities. The national CDC VTE estimates are not local rates. CDC WONDER has a relevant mortality dataset, but the query has not been run; FLHealthCHARTS and AHCA source pages reviewed to date have not yielded a confirmed PE-specific result. See the candidate-source record and limitations in `research/data/SOURCES.md` and `deliverables/analysis/TAMPA-BAY-ACCESS-EVIDENCE.md`.

## 4. Feasible role for Vascera

### PROJECTED (hypothetical)

A defensible research target would be a future adjunct that detects or tracks vascular-flow changes in a controlled phantom or approved clinical workflow. Potential use cases include:

- An additional non-ionizing signal for research in suspected-flow obstruction;
- A monitor for a well-defined, preapproved patient population;
- A rapid escalation tool for existing clinical teams.

These are projected uses, not expected clinical performance.

### What would need to be true

- A measured signal must correlate with a known obstruction or perfusion condition beyond static hand proximity.
- The historical onboard-coil hand-proximity test is most likely capacitive coupling, and it is not evidence of blood or clot sensing. Its onboard-coil response is not comparable to external-coil data, and the modeled inductive Rp effect is below the onboard-coil Rp noise unless external-coil measurements show otherwise.
- The measured signal must exceed the external-coil sensor noise floor, and distilled-water and motion-only controls must rule out non-flow and electromagnetic confounders.
- Sensitivity and specificity must be estimated on independent runs or subjects, not on individual beats from the same run, using a threshold fixed in advance and reported with 95% confidence intervals.
- False negatives must be sufficiently rare for the intended workflow, because PE can be rapidly fatal.
- The device must add information beyond the current clinical pathway (Wells score, D-dimer, and imaging), not merely correlate with flow in a saline phantom.
- Safety, regulatory, and clinical trial requirements must be satisfied.

## 5. Relevant external evidence

### REAL-WORLD BASELINE

Three verified sources show that impedance/perfusion approaches have been explored for PE-related monitoring:

- A 2022 simulation study used multiband focused bioimpedance and electrical-impedance-tomography reconstruction across simulated massive-to-segmental blockage. This is a simulation, not human PE validation. [PMID:34986471](https://pubmed.ncbi.nlm.nih.gov/34986471/)
- A 2025 porcine acute-PE experiment tested dynamic electrical-impedance-tomography monitoring. Animal evidence does not establish human clinical benefit. [PMID:39780173](https://pubmed.ncbi.nlm.nih.gov/39780173/)
- A 2025 narrative review described bedside electrical-impedance-tomography detection and monitoring of PE. This is review-level evidence, not a new patient study, and its applicability to Vascera's inductive architecture requires independent review. [PMID:41684371](https://pubmed.ncbi.nlm.nih.gov/41684371/)

These sources support the general plausibility of using electrical/perfusion signals to study PE-related perfusion changes. They do not validate the LDC1101, its coil geometry, or Vascera.

## 6. MEASURED (Vascera bench)

No external-coil Vascera bench data are currently in the repository. Therefore:

- There is no measured sensitivity or specificity.
- There is no measured clot-versus-no-clot classification result.
- There is no measured time-to-detection estimate.
- The onboard-coil hand-proximity test is historical and is explicitly not comparable to external-coil data.

## 7. Safe conclusion

PE is a serious, time-sensitive condition whose diagnosis is image- and laboratory-assisted and currently requires a clinician. The strongest scientifically defensible role for Vascera is to investigate whether an inductive sensor can provide a non-diagnostic flow/perfusion signal that might support future research. Clinical impact remains projected until measured bench and appropriately approved clinical evidence exist.
