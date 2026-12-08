# Phase 4 Dataset Inventory

Status date: 2026-12-06

This inventory distinguishes sources that were downloaded or queried from sources that were only identified. "Not obtained" means no raw rows were acquired and that dataset must not be used as measured evidence.

## 1. 2023 ACS 5-Year Population and Median Household Income - Hillsborough County, Florida

| Field | Record |
|---|---|
| 1. Dataset name | 2023 American Community Survey 5-Year, population and median household income |
| 2. Publisher / institution | U.S. Census Bureau |
| 3. Direct dataset URL | https://api.census.gov/data/2023/acs/acs5 |
| 4. Associated publication | 2019-2023 American Community Survey 5-Year Estimates |
| 5. Publication date | 2024-12-12; Census Bureau 2019-2023 ACS 5-Year press kit |
| 6. Collection date | 2019-2023 survey period |
| 7. Sample size | 335 tract records in the saved county query; tract population estimates vary |
| 8. Population studied | Hillsborough County, Florida residents |
| 9. Geographic location | Hillsborough County census tracts |
| 10. Variables available | Tract name; population estimate and margin of error (`B01003_001E`, `B01003_001M`); median household income estimate and margin of error (`B19013_001E`, `B19013_001M`) |
| 11. Units | Population in people; income and income margin of error in U.S. dollars |
| 12. Relevant findings | The saved response contains 335 tract records with both estimates and their margins of error |
| 13. Relevance to Vascera | Supports future demographic and healthcare-access context only; it does not contain Vascera sensor measurements or physiology measurements |
| 14. Limitations | The margins of error (MOEs) are present in the source and retained in the tract output, but are not propagated into the current summary bootstrap. The bootstrap describes tract resampling, not ACS sampling uncertainty. These data do not establish CT access or diagnosis delay. |
| 15. License / usage | U.S. Census public data API; Census terms and API policy apply |
| 16. Download / analysis status | **Obtained and queried**; tract response saved in `research/sources/census-20261206-163001.json`, county response in `research/sources/census-20261206-163015.json`, and reproducible analysis in `research/analysis/analyze_census_hillsborough.py` |

## Publication records screened; not datasets

Zenodo records 5576324 and 5778382 are typed as publications, not datasets. Each record contains one PDF and no confirmed raw-data table; they are not included in the dataset inventory or relationship matrix. The records are discoverable in `research/sources/zenodo-20261206-161335.json`.

| Zenodo record | Publication type | Record date | Record files | Status |
|---|---|---|---|---|
| [5576324](https://zenodo.org/records/5576324), *Measurement of Electrical Conductivity of Human Blood at Frequencies Below 100 kHz with Four-electrode Probe Method* | Conference paper | 2021-10-14 | One PDF; no raw table confirmed | Publication record only; not a dataset |
| [5778382](https://zenodo.org/records/5778382), *Relationship Between the Conductivity of Human Blood and Blood Counts* | Journal article | 2021-12-13 | One PDF; no raw table confirmed | Publication record only; not a dataset |

Both Zenodo records list CC-BY-4.0. They may be considered for the literature review only after their publication metadata and claims are independently verified; no empirical values from them are used here.

## 2. In-Vivo Tissue Bioimpedance Dataset

| Field | Record |
|---|---|
| 1. Dataset name | In-vivo tissue bioimpedance dataset |
| 2. Publisher / institution | Zenodo record; depositor affiliations include the Italian Institute of Technology |
| 3. Direct dataset URL | https://zenodo.org/records/20408128 |
| 4. Associated publication | No associated publication identified in the record metadata |
| 5. Publication date | 2026-05-27 |
| 6. Collection date | Not stated in the record |
| 7. Sample size | Two animals |
| 8. Population studied | In-vivo tissue measurements from two male Yorkshire pigs |
| 9. Geographic location | Not stated |
| 10. Variables available | `Device State`, `Scan Frequency (kHz)`, `Magnitude (Ohm)`, `Phase (degrees)`, `Resistance (Ohm)`, `Reactance (Ohm)`, scaled time, and tissue name |
| 11. Units | Frequency kHz; magnitude/resistance/reactance ohm; phase degrees; time is explicitly scaled; tissue is categorical |
| 12. Relevant findings | No clinical or Vascera-performance result is claimed; `PreparedData.zip` was opened read-only and its README and sample schema were inspected |
| 13. Relevance to Vascera | Context for contact bioimpedance only; it does not contain Vascera sensor measurements and does not demonstrate tissue loading or a signal change in a non-contact inductive coil |
| 14. Limitations | Electrode-based bioimpedance differs from magnetic induction sensing; two-animal scope limits generalization; no clinical or Vascera claims are derived |
| 15. License / usage | CC-BY-4.0 |
| 16. Download / analysis status | **Obtained and read-only inspected**: `data/external/PreparedData.zip` matches Zenodo MD5 `8689563fa249a46c9aec7f2ff717040c`; the 158 `.txt` files and README schema are documented. Supplementary and script archives were not obtained or executed |

## 3. MIMIC-IV Clinical Database

| Field | Record |
|---|---|
| 1. Dataset name | MIMIC-IV |
| 2. Publisher / institution | PhysioNet / MIT Laboratory for Computational Physiology and Beth Israel Deaconess Medical Center |
| 3. Direct dataset URL | https://physionet.org/content/mimiciv/ |
| 4. Associated publication | Johnson et al., *MIMIC-IV, a freely accessible electronic health record dataset*, *Scientific Data*, 2023, doi:10.1038/s41597-022-01899-x |
| 5. Publication date | 2023 (associated article; dataset release is version-dependent) |
| 6. Collection date | Release-dependent |
| 7. Sample size | Not queried; release-specific |
| 8. Population studied | Hospitalized adults and patients at participating institutions |
| 9. Geographic location | United States; participating hospital(s) |
| 10. Variables available | Diagnoses, labs, medications, imaging, vital signs, and procedures; exact PE variables depend on release |
| 11. Units | Variable-dependent |
| 12. Relevant findings | Not acquired |
| 13. Relevance to Vascera | Clinical context only; it contains no Vascera sensor measurements or direct blood-flow measurement and cannot support a sensor-mechanism claim |
| 14. Limitations | Credentialed access and training are required; no credentials are assumed, and hospital cohort findings may not generalize |
| 15. License / usage | PhysioNet credentialed data-use agreement |
| 16. Download / analysis status | **Not obtained**; credentialed source, retained as an access gap rather than sensor evidence |

## Screened-out datasets

| Source | URL | Why excluded |
|---|---|---|
| Cortical microvasculature dataset (mouse RBC flow; Zenodo record 1306230) | https://zenodo.org/records/1306230 | Capillary-scale mouse flow is not a defensible proxy for pulmonary-vessel sensing, and it does not measure inductive coil response. The record includes a `.pkl` file; do not unpickle untrusted data. |
| CDC MIS-C National Surveillance | https://data.cdc.gov/d/qgfq-p8ib | Wrong clinical domain for a PE/flow relationship; not selected as Vascera evidence. |
