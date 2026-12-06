# Phase 4 Dataset Inventory

Status date: 2026-12-06

This inventory distinguishes sources that were downloaded or queried from sources that were only identified. "Not obtained" means no raw rows were acquired and that dataset must not be used as measured evidence.

## 1. 2023 ACS 5-Year Population and Median Household Income - Hillsborough County, Florida

| Field | Record |
|---|---|
| 1. Dataset name | 2023 American Community Survey 5-Year, population and median household income |
| 2. Publisher / institution | U.S. Census Bureau |
| 3. Direct dataset URL | https://api.census.gov/data/2023/acs/acs5 |
| 4. Associated publication | American Community Survey 2023 5-Year Estimates |
| 5. Publication date | 2023 estimates; retrieved 2026-12-06 |
| 6. Collection date | 2019-2023 survey period |
| 7. Sample size | Survey estimate; tract-level total population varies by tract |
| 8. Population studied | Hillsborough County, Florida residents |
| 9. Geographic location | Hillsborough County census tracts |
| 10. Variables available | Tract name; total population (`B01003_001E`); median household income (`B19013_001E`) |
| 11. Units | Population in people; income in U.S. dollars |
| 12. Relevant findings | The saved query returns tract-level population and income observations, including tract-to-tract socioeconomic variation |
| 13. Relevance to MagPerf | Supports future demographic and healthcare-access context only; it does not contain MagPerf or physiology measurements |
| 14. Limitations | ACS estimates have margins of error not requested in this first pass; the data do not establish CT access or diagnosis delay |
| 15. License / usage | U.S. Census public data API; Census terms and API policy apply |
| 16. Download / analysis status | **Obtained and queried**; full tract response saved in `research/sources/census-20261206-163001.json` and direct county response saved in `research/sources/census-20261206-163015.json` |

## 2. Measurement of Electrical Conductivity of Human Blood at Frequencies Below 100 kHz

| Field | Record |
|---|---|
| 1. Dataset name | Measurement of Electrical Conductivity of Human Blood at Frequencies Below 100 kHz with Four-electrode Probe Method |
| 2. Publisher / institution | Zenodo record (publisher/host institution to be confirmed from the record) |
| 3. Direct dataset URL | https://zenodo.org/records/5576324 |
| 4. Associated publication | DOI `10.5281/zenodo.5576324` |
| 5. Publication date | 2021 |
| 6. Collection date | Not stated in the discovery record; must be verified before use |
| 7. Sample size | Not verified |
| 8. Population studied | Human blood conductivity study; participant/sample details must be verified |
| 9. Geographic location | Not stated in the discovery record |
| 10. Variables available | Frequency-dependent electrical conductivity or presentation of conductivity measurements; exact columns unknown |
| 11. Units | Exact units and frequency range must be verified |
| 12. Relevant findings | Not yet extracted; only the publication/title has been identified |
| 13. Relevance to MagPerf | Potentially relevant because electrical conductivity can influence inductive/electrical sensing, but this is a different physical observable from LDC1101 inductance response |
| 14. Limitations | Discovery result does not show that raw observations or deidentified data are downloadable; publication status and sample details are unverified |
| 15. License / usage | Zenodo record license must be read from the record before reuse |
| 16. Download / analysis status | **Not obtained**; only search metadata saved in `research/sources/zenodo-20261206-161335.json` |

## 3. Relationship Between the Conductivity of Human Blood and Blood Counts

| Field | Record |
|---|---|
| 1. Dataset name | Relationship Between the Conductivity of Human Blood and Blood Counts |
| 2. Publisher / institution | Zenodo record (publisher/host institution to be confirmed) |
| 3. Direct dataset URL | https://zenodo.org/records/5778382 |
| 4. Associated publication | DOI `10.5281/zenodo.5778382` |
| 5. Publication date | 2021 |
| 6. Collection date | Not stated in discovery metadata |
| 7. Sample size | Not verified |
| 8. Population studied | Human blood samples; population details not verified |
| 9. Geographic location | Not stated |
| 10. Variables available | Blood conductivity and blood-count variables; exact names and units unknown |
| 11. Units | Not verified |
| 12. Relevant findings | Not yet extracted |
| 13. Relevance to MagPerf | Could support a hypothesis that composition changes are associated with electrical properties, but it does not prove a direct sensor response |
| 14. Limitations | Publication metadata only; no raw table was acquired, and sensor relevance remains untested |
| 15. License / usage | Zenodo record license must be verified |
| 16. Download / analysis status | **Not obtained**; search metadata saved in `research/sources/zenodo-20261206-161335.json` |

## 4. In-Vivo Tissue Bioimpedance Dataset

| Field | Record |
|---|---|
| 1. Dataset name | In-vivo tissue bioimpedance dataset |
| 2. Publisher / institution | Zenodo record (publisher/host institution to be confirmed) |
| 3. Direct dataset URL | https://zenodo.org/records/20408128 |
| 4. Associated publication | DOI `10.5281/zenodo.20408128` |
| 5. Publication date | 2026 |
| 6. Collection date | Not stated in discovery metadata |
| 7. Sample size | Not verified |
| 8. Population studied | In-vivo tissues; species, tissues, and sample count not verified |
| 9. Geographic location | Not stated |
| 10. Variables available | Tissue bioimpedance measurements; exact fields unknown |
| 11. Units | Not verified |
| 12. Relevant findings | No findings extracted |
| 13. Relevance to MagPerf | Potentially informative about tissue frequency response and confounders, not direct evidence of clot or blood-flow sensing |
| 14. Limitations | May be newly deposited and uncertain in scope; no raw data or provenance details were acquired |
| 15. License / usage | Zenodo record license must be verified |
| 16. Download / analysis status | **Not obtained**; search metadata saved in `research/sources/zenodo-20261206-161335.json` |

## 5. Cerebral Blood Flow / Cortical Microvasculature Dataset

| Field | Record |
|---|---|
| 1. Dataset name | Time-averaged simulation results and in vivo measurements for red-blood-cell effects on cortical microvascular flow |
| 2. Publisher / institution | Zenodo / Dryad-associated record (host institution must be confirmed) |
| 3. Direct dataset URL | https://zenodo.org/records/1306230 |
| 4. Associated publication | DOI `10.5281/zenodo.1306230` |
| 5. Publication date | 2018 |
| 6. Collection date | Not stated in discovery metadata |
| 7. Sample size | Not verified |
| 8. Population studied | In vivo microvascular flow measurements and simulation; species and sample details not verified |
| 9. Geographic location | Not stated |
| 10. Variables available | Flow-field and red-blood-cell-related simulation/measurement variables; exact fields unknown |
| 11. Units | Not verified |
| 12. Relevant findings | No findings extracted |
| 13. Relevance to MagPerf | Could inform how red-blood-cell distribution and reduced flow might affect sensing, but it does not measure the MagPerf coil or inductive response |
| 14. Limitations | The discovery record is mixed with simulation; no raw files are yet identified or downloaded, and species transfer limits apply |
| 15. License / usage | Zenodo record license must be verified |
| 16. Download / analysis status | **Not obtained**; search metadata saved in `research/sources/zenodo-20261206-161406.json` |

## 6. MIMIC-IV Clinical Database

| Field | Record |
|---|---|
| 1. Dataset name | MIMIC-IV |
| 2. Publisher / institution | PhysioNet / MIT Laboratory for Computational Physiology and Beth Israel Deaconess Medical Center |
| 3. Direct dataset URL | https://physionet.org/content/mimiciv/ |
| 4. Associated publication | Johnson AEW et al. MIMIC-IV, 2023/selected release documentation |
| 5. Publication date | Release-dependent |
| 6. Collection date | Release-dependent |
| 7. Sample size | Not queried; release-specific |
| 8. Population studied | Hospitalized adults and patients at participating institutions |
| 9. Geographic location | United States; participating hospital(s) |
| 10. Variables available | Diagnoses, labs, medications, imaging, vital signs, and procedures; exact PE variables depend on release |
| 11. Units | Variable-dependent |
| 12. Relevant findings | Not acquired |
| 13. Relevance to MagPerf | Potentially useful for PE outcomes and diagnostic context, but no direct coil or blood-flow measurement |
| 14. Limitations | Credentialed access and training are required; no credentials are assumed, and hospital cohort findings may not generalize |
| 15. License / usage | PhysioNet credentialed data-use agreement |
| 16. Download / analysis status | **Not obtained**; credentialed source, retained as a formal access gap |

## 7. CDC MIS-C National Surveillance

| Field | Record |
|---|---|
| 1. Dataset name | Multisystem Inflammatory Syndrome in Children (MIS-C) National Surveillance |
| 2. Publisher / institution | U.S. CDC |
| 3. Direct dataset URL | https://data.cdc.gov/d/qgfq-p8ib |
| 4. Associated publication | CDC MIS-C national surveillance |
| 5. Publication date | Surveillance record updated 2026-12-04 |
| 6. Collection date | February 2020 - December 2022 (as returned by discovery metadata) |
| 7. Sample size | Not acquired in a row-level download |
| 8. Population studied | Children with MIS-C surveillance reports |
| 9. Geographic location | United States |
| 10. Variables available | Surveillance fields; exact variables not inspected |
| 11. Units | Not verified |
| 12. Relevant findings | No findings extracted |
| 13. Relevance to MagPerf | Low direct relevance; discovered only as an open-data result and not a MagPerf evidence source |
| 14. Limitations | Wrong clinical domain for a PE/flow relationship and limited to surveillance context |
| 15. License / usage | CDC / Socrata data portal terms |
| 16. Download / analysis status | **Not obtained**; discovery metadata only in `research/sources/socrata-20261206-161405.json` |
