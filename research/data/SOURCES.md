# Research Dataset Sources

## Hillsborough County ACS 2023 5-Year tract and county data

- **Tract dataset URL:** https://api.census.gov/data/2023/acs/acs5
- **Tract variables:** `B01003_001E`, `B01003_001M`, `B19013_001E`, `B19013_001M`
- **Query:** `B01003_001E,B01003_001M,B19013_001E,B19013_001M|tract:*&in=state:12+county:057`
- **County variables:** `B01003_001E`, `B01003_001M`, `B19013_001E`, `B19013_001M`
- **County query:** `B01003_001E,B01003_001M,B19013_001E,B19013_001M|county:057&in=state:12`
- **Population MOE annotation:** `B01003_001MA` (`-555555555` indicates an MOE is not appropriate for the controlled population estimate); see the [Census API Core Concepts](https://www.census.gov/data/developers/guidance/api-user-guide.Core_Concepts.html) and [ACS annotation metadata](https://api.census.gov/data/2023/acs/acs5/variables/B01003_001MA.html)
- **License:** U.S. Census Bureau public data
- **Publication date:** 2024-12-12; [Census Bureau 2019-2023 ACS 5-Year press kit](https://www.census.gov/newsroom/press-kits/2024/acs-5-year.html)
- **Retrieved:** 2026-12-06
- **Saved tract response:** `research/sources/census-20261206-163001.json`
- **Saved original county income response:** `research/sources/census-20261206-163015.json`
- **Saved county population and income response:** `research/sources/census-20261206-181427.json`

## Candidate datasets and screened records

| Source | Type and URL | License / access | Record or publication date | Status / use |
|---|---|---|---|---|
| CDC WONDER Multiple Cause of Death, 2018-2024 (Single Race) | Official mortality data query; https://wonder.cdc.gov/mcd-icd10-expanded.html; documentation: https://wonder.cdc.gov/wonder/help/mcd-expanded.html | Public interactive query subject to CDC/NCHS data-use restrictions; counts of 1-9 are suppressed and unreliable rates may be withheld | Data years 2018-2024; reviewed 2026-12-07 | Candidate for state/county cause-coded mortality, not incidence or hospitalization. Planned filter: underlying cause ICD-10 I26, Florida and Hillsborough County, 2018-2024. No query output downloaded; no counts or rates used. |
| In-vivo tissue bioimpedance dataset, Zenodo 20408128 | Dataset; https://zenodo.org/records/20408128 | CC-BY-4.0 | 2026-05-27 | Downloaded and inspected 2026-12-07; `data/external/PreparedData.zip` (MD5 `8689563fa249a46c9aec7f2ff717040c`, 2,360,198 bytes); 158 semicolon-delimited text data files, contact bioimpedance context only |
| MIMIC-IV | Clinical dataset; https://physionet.org/content/mimiciv/ | PhysioNet credentialed access and data-use agreement | Associated dataset paper published 2023; dataset version dates vary | Not obtained; clinical context only. Paper DOI 10.1038/s41597-022-01899-x verified 2026-12-06 |
| Cortical microvasculature flow, Zenodo 1306230 | Dataset; https://zenodo.org/records/1306230 | CC-BY-4.0 | 2018-07-05 | Metadata reviewed 2026-12-06; screened out as mouse capillary-flow data with no inductive sensing. Record includes a `.pkl`; do not unpickle untrusted data |
| CDC MIS-C National Surveillance | CDC Socrata dataset; https://data.cdc.gov/d/qgfq-p8ib | CDC/Socrata portal terms | Record last updated 2026-12-04 | Discovery metadata reviewed 2026-12-06; screened out as wrong disease domain |
| Zenodo 5576324, *Measurement of Electrical Conductivity of Human Blood at Frequencies Below 100 kHz with Four-electrode Probe Method* | Conference-paper record; https://zenodo.org/records/5576324 | CC-BY-4.0 | 2021-10-14 | Metadata reviewed 2026-12-06; publication record with one PDF, not a raw dataset |
| Zenodo 5778382, *Relationship Between the Conductivity of Human Blood and Blood Counts* | Journal-article record; https://zenodo.org/records/5778382 | CC-BY-4.0 | 2021-12-13 | Metadata reviewed 2026-12-06; publication record with one PDF, not a raw dataset |

## Public clinical evidence and literature

| Source | Type | URL | License/access | Date reviewed | Role in MagPerf package |
|---|---|---|---|---|---|
| CDC - About Venous Thromboembolism | Federal public-health guidance | https://www.cdc.gov/blood-clots/about/index.html | Public web content | 2026-12-06 | REAL-WORLD BASELINE for PE/DVT severity and prevention |
| CDC - Testing and Diagnosis for Venous Thromboembolism | Federal public-health guidance | https://www.cdc.gov/blood-clots/testing-diagnosis/index.html | Public web content | 2026-12-06 | REAL-WORLD BASELINE for clinical diagnostic pathway |
| CDC - Risk Factors for Blood Clots | Federal public-health guidance | https://www.cdc.gov/blood-clots/risk-factors/index.html | Public web content | 2026-12-06 | REAL-WORLD BASELINE for VTE risk factors |
| CDC - Facts and statistics | Federal public-health data page | https://www.cdc.gov/blood-clots/data-research/facts-stats/index.html | Public web content | 2026-12-06 | REAL-WORLD BASELINE for estimated US VTE burden |
| Tampa General Hospital - Emergency Services Institute | Health-system service description | https://www.tgh.org/institutes-and-services/emergency-services-institute | Public web content | 2026-12-06 | Documents TGH's described regional emergency-care network; does not quantify local CTPA/ultrasound capacity, utilization, wait times, or coverage |
| Bikdeli et al., 2026, PMID 42802155 | Peer-reviewed review | https://pubmed.ncbi.nlm.nih.gov/42802155/ | Abstract and article availability require journal access; PMID verified | 2026-12-06 | Global context; exact estimates require full-text extraction |
| Zhen et al., 2025, PMID 39759425 | Peer-reviewed nationwide hospital-based study | https://pubmed.ncbi.nlm.nih.gov/39759425/ | Publication access varies; PMID verified | 2026-12-06 | China context only; not a US or Florida estimate |
| Nguyen Minh et al., 2022, PMID 34986471 | Peer-reviewed simulation | https://pubmed.ncbi.nlm.nih.gov/34986471/ | Publication access varies; PMID verified | 2026-12-06 | Evidence that bioimpedance/PE obstruction concepts are being explored |
| Li et al., 2025, PMID 39780173 | Peer-reviewed porcine experiment | https://pubmed.ncbi.nlm.nih.gov/39780173/ | Publication access varies; PMID verified | 2026-12-06 | Animal evidence only |
| Deng et al., 2025, PMID 41684371 | Peer-reviewed narrative review | https://pubmed.ncbi.nlm.nih.gov/41684371/ | Publication access varies; PMID verified | 2026-12-06 | Adjacent methodology; not MagPerf validation |

## Model parameter tables (VasceraTwin)

### Gabriel 1996 tissue dielectric parameters (IFAC-CNR web application)

- **What:** four-term Cole-Cole parameters for body tissues (Gabriel C, Gabriel S, Report AL/OE-TR-1996-0037, Brooks AFB, 1996, Appendix C; model of Gabriel et al. 1996 part III, doi:10.1088/0031-9155/41/11/003), and the calculator that evaluates them.
- **URL:** https://webnir.eu/04-Dosimetry/01-webapp.php (IFAC-CNR; the former niremf.ifac.cnr.it tissue-property pages redirect here).
- **License:** website content CC BY 4.0 (IFAC-CNR). The underlying report is marked "Approved for public release, distribution unlimited".
- **Retrieved:** 2026-12-09. 11 tissue rows typed into `research/ml/twin/tissue.py` (`GABRIEL_1996`); 27 calculator outputs at 1, 4 and 10 MHz typed into `tests/test_twin_tissue.py` as reference values. No raw file is stored.
- **Use:** MODELED tissue conductivity and permittivity for the twin (M-11). Not patient data.

## Physiological waveform drivers (VasceraTwin, M-13)

### BIDMC PPG and Respiration Dataset v1.0.0 (PhysioNet)
- **What:** 53 eight-minute recordings from adult ICU stays (extracted from the MIMIC II matched waveform database): ECG, PPG and impedance breathing signal at 125 Hz, monitor numerics at 1 Hz, and manual breath marks from two annotators. De-identified, open access (no credentialing).
- **URL:** https://physionet.org/content/bidmc/1.0.0/ (files: https://physionet.org/files/bidmc/1.0.0/bidmc_csv/)
- **License:** Open Data Commons Attribution License v1.0 (ODC-By 1.0), as stated on the PhysioNet project page (checked 2026-12-10). The dataset's LICENSE file says the files are modified PhysioNet files distributed under PhysioNet's terms for modified data.
- **Citations (verified with `scripts/research.py doi` on 2026-12-10):** dataset paper: Pimentel M, Johnson A, Charlton P, et al. Toward a Robust Estimation of Respiratory Rate From Pulse Oximeters. IEEE Trans Biomed Eng 64(8):1914-1923, doi:10.1109/TBME.2016.2613124 (Crossref year 2017; the dataset README says 2016). PhysioNet: Goldberger A, Amaral L, Glass L, et al. PhysioBank, PhysioToolkit, and PhysioNet. Circulation 2000, doi:10.1161/01.CIR.101.23.e215. The project page now also asks for Pollard T, et al. PhysioNet as a global platform for biomedical research. Nature Health 2026, doi:10.1038/s44360-026-00096-z (verified).
- **Retrieved:** 2026-12-10 by `python research/ml/twin/drivers_bidmc.py --download` (159 CSV files, about 150 MB, each SHA-256 checked against PhysioNet's `SHA256SUMS.txt`). Not committed: the cache `data/external/bidmc/` is git-ignored; the script re-downloads it.
- **Use:** only the TIMING of heartbeats (R waves found in ECG lead II) and of breaths (annotator-1 marks) drives the twin's SIMULATED physiology. Breath depth is not used: the impedance signal is scaled to 0-1 and clipped (stuck on a rail for more than 1% of samples) in most recordings. No diagnosis, age or other patient detail is used. QC (`--qc`): detected heart rate within 5 bpm of the monitor's and at most 5% impossible beat gaps; on 2026-12-10, 53 of 53 records passed (largest heart-rate difference 3.5 bpm).
- **Open rules question (JUDGE, MISSION.md 8.4 and 14):** does using a public, de-identified dataset need any SRC/IRB note for the mock ISEF? Asked on the M-13 issue; not yet answered.
