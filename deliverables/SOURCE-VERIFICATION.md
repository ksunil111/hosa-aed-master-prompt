# MagPerf Source Verification

All verified sources below passed `python scripts/research.py pmid <PMID>`.

**Complete check (all files):** `python scripts/verify_bibliography.py` re-verifies every PMID and DOI cited anywhere in the deliverables and writes `bibliography/CITATION-CHECK.md` (2026-12-06: 40 of 40 found). The numbered, claim-checked list is `bibliography/BIBLIOGRAPHY.md`. The tables below are the Phase 3 subset from PR #38.

| PMID | Title | Journal | Verification |
|---|---|---|---|
| 28569924 | Is a normal computed tomography pulmonary angiography safe to rule out acute pulmonary embolism in patients with a likely clinical probability? A patient-level meta-analysis | Thrombosis and Haemostasis, 2017 | Verified |
| 30198551 | Lower prevalence of subsegmental pulmonary embolism after application of the YEARS diagnostic algorithm | British Journal of Haematology, 2018 | Verified |
| 39065936 | Technical Principles and Clinical Applications of Electrical Impedance Tomography in Pulmonary Monitoring | Sensors (Basel), 2024 | Verified |
| 38322858 | Bedside electrical impedance tomography to assist the management of pulmonary embolism: A case report | Heliyon, 2024 | Verified |
| 39780173 | Dynamic EIT technology for real-time non-invasive monitoring of acute pulmonary embolism: a porcine model experiment | Respiratory Research, 2025 | Verified |
| 41684371 | Bedside detection and monitoring of pulmonary embolism using electrical impedance tomography | Frontiers in Physiology, 2025 | Verified |
| 34986471 | An efficient and fast multi-band focused bioimpedance solution with EIT-based reconstruction for pulmonary embolism assessment: a simulation study from massive to segmental blockage | Physiological Measurement, 2022 | Verified |
| 39352240 | Simulation study of abdominal hemorrhage based on magnetic induction tomography | Review of Scientific Instruments, 2024 | Verified |
| 41438080 | Machine learning enhanced noninvasive transcranial stroke detection using a portable eddy current damping sensor | iScience, 2025 | Verified |

Additional saved traceability searches:

- `research/sources/pubmed-20261206-162124.json`: PE diagnosis and CTPA/algorithm search.
- `research/sources/crossref-20261206-162148.json`: blood-susceptibility literature search.

Verified tissue-dielectric DOIs:

| DOI | Title | Journal | Verification |
|---|---|---|---|
| 10.1088/0031-9155/41/11/001 | The dielectric properties of biological tissues: I. Literature survey | Physics in Medicine and Biology, 1996 | Verified |
| 10.1088/0031-9155/41/11/002 | The dielectric properties of biological tissues: II. Measurements in the frequency range 10 Hz to 20 GHz | Physics in Medicine and Biology, 1996 | Verified |
| 10.1088/0031-9155/41/11/003 | The dielectric properties of biological tissues: III. Parametric models for the dielectric spectrum of tissues | Physics in Medicine and Biology, 1996 | Verified |
| 10.1002/mrm.28668 | Bulk volume susceptibility difference between deoxyhemoglobin and oxyhemoglobin for HbA and HbS: A comparative study | Magnetic Resonance in Medicine, 2021 | Verified |
| 10.1093/eurheartj/ehz405 | 2019 ESC Guidelines for the diagnosis and management of acute pulmonary embolism developed in collaboration with the European Respiratory Society (ERS) | European Heart Journal, 2019 | Verified |
