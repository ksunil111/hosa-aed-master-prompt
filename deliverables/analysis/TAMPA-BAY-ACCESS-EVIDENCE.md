# Tampa Bay and Hillsborough PE/access evidence

**Status:** REAL-WORLD BASELINE only. This note summarizes documented regional population and health-system context; it does not establish a local PE burden, diagnostic-access gap, or Vascera benefit.

## Evidence

| Source | Verified finding | What it does not establish |
|---|---|---|
| U.S. Census Bureau, 2023 ACS 5-Year, Hillsborough County | Estimated population: 1,489,634; median household income: $75,011 (margin of error: +/- $1,202). The population estimate is controlled to the Census Bureau's official population estimates, so ACS reports no population MOE (code `-555555555`; see [Census ACS API annotation metadata](https://api.census.gov/data/2023/acs/acs5/variables/B01003_001MA.html)). | ACS demographics do not measure PE/VTE incidence, imaging access, diagnostic delay, or health disparities. |
| CDC, Data and Statistics on Venous Thromboembolism (Jan. 27, 2025) | Estimates up to 900,000 U.S. VTE cases and 60,000-100,000 VTE deaths per year; VTE includes DVT and PE. | These are national estimates, not Florida or Tampa Bay rates and not PE-only counts. |
| CDC, Testing and Diagnosis for Venous Thromboembolism (May 15, 2024) | Describes duplex ultrasonography as the standard imaging test for DVT and CTPA as the standard imaging test for PE. | Clinical guidance does not measure local equipment, capacity, wait times, or geographic availability. |
| Tampa General Hospital, Emergency Services Institute | The health-system page describes hospital-based and freestanding emergency departments, on-site specialists, and air/ground transport in its regional emergency-care network. | The page does not specify CTPA or ultrasound capacity, utilization, patient travel times, or countywide coverage; it is not an independent access audit. |

## Local evidence limits

The package has no extracted Florida or Hillsborough PE/VTE rate, PE-specific hospital count, local CTPA/ultrasound capacity, imaging wait time, transport time, or diagnosis-to-treatment delay. This is an evidence gap in this project, not proof that such data do not exist. The available health-system description documents emergency-care services in the region but cannot establish timely or equitable access for all residents.

### Candidate state and county mortality source (not yet analyzed)

CDC WONDER's Multiple Cause of Death dataset for 2018-2024 provides county-level mortality and population data, with state/county residence, year, and underlying or multiple causes of death. Separate queries could select underlying cause ICD-10 I26 (pulmonary embolism) for Florida and Hillsborough County across 2018-2024. This would describe cause-coded deaths, not PE incidence, hospitalizations, diagnosis delays, or imaging access. No query was submitted, so this package reports no local numerator, denominator, or mortality rate. The request page requires the user to affirm CDC/NCHS data-use restrictions before querying; no team member has reviewed and accepted those terms for this work. Counts of 1-9 are suppressed and some unreliable rates are withheld.

The FLHealthCHARTS dashboard opened to its default Births by Mothers' Age indicator. Guessed report identifiers for [mortality](https://www.flhealthcharts.gov/ChartsDashboards/rdPage.aspx?rdReport=Mortality.Dataviewer) and [acute-care hospitalizations](https://www.flhealthcharts.gov/ChartsDashboards/rdPage.aspx?rdReport=AcuteCareHospitalizations.Dataviewer) returned a site error; those failed URLs are inconclusive and do not show that the measures are unavailable. AHCA's public dashboard overview lists Medicaid quality, licensed-bed, and hospital financial dashboards, but the page reviewed did not identify a PE-specific discharge dataset. These checks do not establish that no such Florida data exist.

Do not infer local disease counts by applying national rates to the ACS population, or infer an access disparity from income or population alone. Do not claim that underserved communities lack imaging or that Vascera could replace CTPA, ultrasound, D-dimer, clinical assessment, or emergency care. Local rates require a documented Florida or county dataset with year, case definition, numerator, denominator, and suppression rules; access claims require facility/capacity and travel or wait-time data.

## Sources

- U.S. Census Bureau, [2023 ACS 5-Year API](https://api.census.gov/data/2023/acs/acs5.html), Hillsborough County query: `B01003_001E,B01003_001M,B19013_001E,B19013_001M|county:057&in=state:12`. Retrieved 2026-12-06 with the configured Census API key; response saved as `research/sources/census-20261206-181427.json`.
- U.S. Census Bureau, [Census Data API User Guide: Core Concepts](https://www.census.gov/data/developers/guidance/api-user-guide.Core_Concepts.html) and [ACS population MOE annotation metadata](https://api.census.gov/data/2023/acs/acs5/variables/B01003_001MA.html). The API documentation identifies annotation fields; the population annotation `-555555555` indicates that a margin of error is not appropriate for this controlled estimate.
- CDC, [Data and Statistics on Venous Thromboembolism](https://www.cdc.gov/blood-clots/data-research/facts-stats/index.html). Published 2025-01-27; reviewed 2026-12-06.
- CDC, [Testing and Diagnosis for Venous Thromboembolism](https://www.cdc.gov/blood-clots/testing-diagnosis/index.html). Published 2024-05-15; reviewed 2026-12-06.
- Tampa General Hospital, [Emergency Services Institute](https://www.tgh.org/institutes-and-services/emergency-services-institute). Reviewed 2026-12-06.
- CDC WONDER, [Multiple Cause of Death, 2018-2024](https://wonder.cdc.gov/mcd-icd10-expanded.html) and [dataset documentation](https://wonder.cdc.gov/wonder/help/mcd-expanded.html). Reviewed 2026-12-07; candidate PE mortality query only, not run.
- Florida Department of Health, [FLHealthCHARTS](https://www.flhealthcharts.gov/ChartsDashboards/). Reviewed 2026-12-07; default dashboard and unsuccessful guessed report identifiers were inconclusive for PE measures.
- Florida Agency for Health Care Administration, [Agency Dashboards](https://ahca.myflorida.com/medicaid/agency-dashboards.html). Reviewed 2026-12-07; the overview lists other dashboard topics but does not establish whether PE-specific discharge data are available elsewhere.
