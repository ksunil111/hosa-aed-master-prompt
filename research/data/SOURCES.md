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

## Hillsborough County acute-care hospitals and beds (CMS Provider of Services, M-40)

- **Dataset:** CMS "Provider of Services File - Hospital & Non-Hospital Facilities", release 2025-04-02 (the newest release listed in the data.cms.gov catalog on 2026-12-09); dataset id `4bdd6342-510f-42fd-9a75-3068e84d80ec`.
- **Query:** `https://data.cms.gov/data-api/v1/dataset/4bdd6342-510f-42fd-9a75-3068e84d80ec/data?filter[STATE_CD]=FL&filter[FIPS_CNTY_CD]=057&filter[PRVDR_CTGRY_CD]=01&size=500` (34 hospital records). Saved, with 12 kept fields, as `research/sources/cms-pos-hillsborough-hospitals-20261209.json`.
- **License:** U.S. federal government (CMS) public data. **Retrieved:** 2026-12-09.
- **Script:** `research/community/hospitals_pos.py`. It counts active (termination code 00) short-term acute care hospitals (subtype 01): **10 hospitals, 4,716 beds**. NUMBERS ids: `community.hillsborough.acute_hospitals.count` and `community.hillsborough.acute_hospitals.beds`.
- **Caveats:** `BED_CNT` is the count each hospital reports to CMS. It is not staffed or occupied beds, and it covers every unit. Excluded: long-term acute care (2), rehab (3), and the VA and Air Force hospitals (federal, no subtype in this file), plus closed or merged provider numbers.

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
| Barbar et al., 2010 (Padua Prediction Score), PMID 20738765 | Peer-reviewed prospective cohort (1,180 medical inpatients, Italy) | https://pubmed.ncbi.nlm.nih.gov/20738765/ | Abstract public; PMID verified | 2026-12-09 | PUBLIC DATA range for M-41: symptomatic VTE within 90 days in high-risk patients without / with prophylaxis and in low-risk patients (`research/literature/PMID-20738765.md`). VTE, not PE alone; not a US rate |
| Samama et al., 1999 (MEDENOX), PMID 10477777 | Peer-reviewed randomized trial (1,102 acutely ill medical inpatients) | https://pubmed.ncbi.nlm.nih.gov/10477777/ | Abstract public; PMID checked by PubMed efetch | 2026-12-09 | PUBLIC DATA: VTE by day 14 on placebo, mostly silent DVT found by screening (`research/literature/PMID-10477777.md`). Not a PE-only or US rate |
| Heit et al., 2002, PMID 12038942 | Peer-reviewed population-based case-control study (Olmsted County, MN) | https://pubmed.ncbi.nlm.nih.gov/12038942/ | Abstract public; PMID verified | 2026-12-09 | PUBLIC DATA: share of community VTE attributable to hospitalization for medical illness / surgery (`research/literature/PMID-12038942.md`). One county, 1976-1990 |
| Deng et al., 2025, PMID 41684371 | Peer-reviewed narrative review | https://pubmed.ncbi.nlm.nih.gov/41684371/ | Publication access varies; PMID verified | 2026-12-06 | Adjacent methodology; not MagPerf validation |

## Model parameter tables (VasceraTwin)

### Gabriel 1996 tissue dielectric parameters (IFAC-CNR web application)

- **What:** four-term Cole-Cole parameters for body tissues (Gabriel C, Gabriel S, Report AL/OE-TR-1996-0037, Brooks AFB, 1996, Appendix C; model of Gabriel et al. 1996 part III, doi:10.1088/0031-9155/41/11/003), and the calculator that evaluates them.
- **URL:** https://webnir.eu/04-Dosimetry/01-webapp.php (IFAC-CNR; the former niremf.ifac.cnr.it tissue-property pages redirect here).
- **License:** website content CC BY 4.0 (IFAC-CNR). The underlying report is marked "Approved for public release, distribution unlimited".
- **Retrieved:** 2026-12-09. 11 tissue rows typed into `research/ml/twin/tissue.py` (`GABRIEL_1996`); 27 calculator outputs at 1, 4 and 10 MHz typed into `tests/test_twin_tissue.py` as reference values. No raw file is stored.
- **Use:** MODELED tissue conductivity and permittivity for the twin (M-11). Not patient data.
