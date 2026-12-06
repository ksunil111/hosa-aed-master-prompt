# Tampa Bay and Hillsborough PE/access evidence

**Status:** REAL-WORLD BASELINE only. This note summarizes documented regional population and health-system context; it does not establish a local PE burden, diagnostic-access gap, or MagPerf benefit.

## Evidence

| Source | Verified finding | What it does not establish |
|---|---|---|
| U.S. Census Bureau, 2023 ACS 5-Year, Hillsborough County | Estimated population: 1,489,634; median household income: $75,011 (margin of error: +/- $1,202). The population estimate is controlled to the Census Bureau's official population estimates, so ACS reports no population MOE (code `-555555555`; see [Census ACS API annotation metadata](https://api.census.gov/data/2023/acs/acs5/variables/B01003_001MA.html)). | ACS demographics do not measure PE/VTE incidence, imaging access, diagnostic delay, or health disparities. |
| CDC, Data and Statistics on Venous Thromboembolism (Jan. 27, 2025) | Estimates up to 900,000 U.S. VTE cases and 60,000-100,000 VTE deaths per year; VTE includes DVT and PE. | These are national estimates, not Florida or Tampa Bay rates and not PE-only counts. |
| CDC, Testing and Diagnosis for Venous Thromboembolism (May 15, 2024) | Describes duplex ultrasonography as the standard imaging test for DVT and CTPA as the standard imaging test for PE. | Clinical guidance does not measure local equipment, capacity, wait times, or geographic availability. |
| Tampa General Hospital, Emergency Services Institute | The health-system page describes hospital-based and freestanding emergency departments, on-site specialists, and air/ground transport in its regional emergency-care network. | The page does not specify CTPA or ultrasound capacity, utilization, patient travel times, or countywide coverage; it is not an independent access audit. |

## Local evidence limits

The repository and reviewed sources do not provide a Florida or Hillsborough PE/VTE rate, PE-specific hospital count, local CTPA/ultrasound capacity, imaging wait time, transport time, or diagnosis-to-treatment delay. This is an evidence gap in this project, not proof that such data do not exist. The available health-system description documents emergency-care services in the region but cannot establish timely or equitable access for all residents.

Do not infer local disease counts by applying national rates to the ACS population, or infer an access disparity from income or population alone. Do not claim that underserved communities lack imaging or that MagPerf could replace CTPA, ultrasound, D-dimer, clinical assessment, or emergency care. Local rates require a documented Florida or county dataset with year, case definition, numerator, denominator, and suppression rules; access claims require facility/capacity and travel or wait-time data.

## Sources

- U.S. Census Bureau, [2023 ACS 5-Year API](https://api.census.gov/data/2023/acs/acs5.html), Hillsborough County query: `B01003_001E,B01003_001M,B19013_001E,B19013_001M|county:057&in=state:12`. Retrieved 2026-12-06 with the configured Census API key; response saved as `research/sources/census-20261206-181427.json`.
- U.S. Census Bureau, [Census Data API User Guide: Core Concepts](https://www.census.gov/data/developers/guidance/api-user-guide.Core_Concepts.html) and [ACS population MOE annotation metadata](https://api.census.gov/data/2023/acs/acs5/variables/B01003_001MA.html). The API documentation identifies annotation fields; the population annotation `-555555555` indicates that a margin of error is not appropriate for this controlled estimate.
- CDC, [Data and Statistics on Venous Thromboembolism](https://www.cdc.gov/blood-clots/data-research/facts-stats/index.html). Published 2025-01-27; reviewed 2026-12-06.
- CDC, [Testing and Diagnosis for Venous Thromboembolism](https://www.cdc.gov/blood-clots/testing-diagnosis/index.html). Published 2024-05-15; reviewed 2026-12-06.
- Tampa General Hospital, [Emergency Services Institute](https://www.tgh.org/institutes-and-services/emergency-services-institute). Reviewed 2026-12-06.
