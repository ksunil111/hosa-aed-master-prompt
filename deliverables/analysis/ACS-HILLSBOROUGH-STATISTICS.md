# REAL-WORLD BASELINE: Hillsborough County ACS Statistics

Status date: 2026-12-06

## Scope

This report analyzes the 335-record 2023 ACS 5-Year tract pull in `research/sources/census-20261206-163001.json` and the direct county estimate in `research/sources/census-20261206-163015.json`. It is a demographic baseline. It is **not** an analysis of MagPerf accuracy, PE prevalence, CT access, diagnosis delay, or a comparison with measured bench data.

## Methods

The script `research/analysis/analyze_census_hillsborough.py` calculates:

- unweighted mean and median tract-level median-household-income estimates;
- population-weighted mean and median tract income;
- a bootstrap 95% resampling interval for the population-weighted median.

The tract-level ACS values include margins of error. Values below zero are ACS negative sentinels and are treated as missing. The 335-record pull contained 10 records with negative median-income sentinels; 325 tract records were used.

The county-level median household income is reported with the Census ACS margin of error. The tract bootstrap treats the acquired tract list as a descriptive resampling population and does not correct ACS measurement error or establish county sampling uncertainty.

## Results

The script produced `hillsborough-acs-summary.csv` and `hillsborough-acs-tracts.csv`.

The 325 retained tracts contain 1,480,484 people. Unweighted mean tract median household income is $78,407.52 and the unweighted median is $71,750. The population-weighted mean is $83,623.00 and the population-weighted median is $79,444.

The tract population-weighted median bootstrap 95% resampling interval is $71,975 to $84,097. This is not a Census margin-of-error interval.

The direct Hillsborough County estimates are 1,489,634 residents and $75,011 median household income, with a Census-reported income margin of error of +/- $1,202. The population estimate is controlled to the Census Bureau's official population estimates, so ACS reports no margin of error (code `-555555555`; see the [Census ACS API annotation metadata](https://api.census.gov/data/2023/acs/acs5/variables/B01003_001MA.html)).

Run the script to regenerate the outputs:

```text
python research/analysis/analyze_census_hillsborough.py
```

## Interpretive limits

- The population and income data do not establish healthcare access or PE outcomes.
- The analysis should not be used to assign a MagPerf risk score or diagnosis probability.
- Negative income sentinels were excluded after an explicit count of 10 records.
- The tract statistics describe the tract distribution and weighted tract medians; they do not replace the direct county median estimate.
