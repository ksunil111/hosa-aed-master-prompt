# REAL-WORLD BASELINE: Hillsborough County ACS Tract Statistics

Status date: 2026-12-06

## Scope

This report analyzes the 10 tract records in `research/sources/census-20261206-161420.json`. It is a demographic baseline from the 2023 ACS 5-Year API. It is **not** an analysis of MagPerf accuracy, PE prevalence, CT access, diagnosis delay, or a comparison with measured bench data.

## Methods

The script `research/analysis/analyze_census_hillsborough.py` calculates:

- unweighted mean and median tract-level median-household-income estimates;
- population-weighted mean and median income;
- Pearson correlation and bootstrap 95% confidence interval for population versus income;
- Spearman rank correlation;
- bootstrap 95% confidence interval for the population-weighted median.

The tract-level ACS values are estimates and are used without their margins of error because the saved acquisition did not request or save them. Bootstrap resampling treats this 10-tract result as a small descriptive sample and does not correct ACS measurement error or tract selection uncertainty.

## Results
The script produced `hillsborough-acs-summary.csv` and `hillsborough-acs-tracts.csv`.

The 10 returned tracts contain 41,291 people. Unweighted mean tract median household income is $46,986; the unweighted median is $44,412.50. The population-weighted mean is $46,035.66 and the population-weighted median is $44,255.

Population and tract median household income have Pearson r = -0.238 (p = 0.508) and a bootstrap 95% CI of -0.918 to 0.386. Spearman rho = -0.345 (p = 0.328). In this small, incomplete tract result, neither association is statistically distinguishable from no linear or rank association.

The population-weighted median income bootstrap 95% CI is $31,429 to $54,859. This is a resampling interval for the available 10 tract records, not a Census margin-of-error interval.

Run the script to regenerate the outputs:

```text
python research/analysis/analyze_census_hillsborough.py
```

## Interpretive limits

- The population and income data do not establish healthcare access or PE outcomes.
- The analysis should not be used to assign a MagPerf risk score or diagnosis probability.
- The raw values cover only the 10 records returned by the saved API query, not a complete documented Hillsborough County tract download.
- The result cannot establish geographic disparities in care without tract-level margins of error and independent CT access, diagnosis, and outcome datasets.
