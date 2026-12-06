"""Analyze the acquired Hillsborough County ACS tract baseline.

This script is for three purposes:
1. summarize the real population and income observations,
2. estimate a simple population-weighted income summary, and
3. measure the linear and rank relationship between tract population and income.

No inference is made about MagPerf, PE, CT access, or diagnosis delay. This is
REAL-WORLD BASELINE context only. Students can explain the main methods simply:
a mean uses the average, a median splits observations at the middle, a correlation
describes whether two variables move together, and a confidence interval gives a
range that reflects sampling uncertainty.
"""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats


def weighted_median(values: np.ndarray, weights: np.ndarray) -> float:
    order = np.argsort(values)
    values = values[order]
    weights = weights[order]
    cumulative = np.cumsum(weights)
    cutoff = 0.5 * weights.sum()
    return float(values[np.searchsorted(cumulative, cutoff)])


def bootstrap_weighted_median(
    values: np.ndarray,
    weights: np.ndarray,
    seed: int,
    resamples: int = 2000,
) -> tuple[float, float]:
    rng = np.random.default_rng(seed)
    estimates = np.empty(resamples)
    for i in range(resamples):
        indices = rng.integers(0, len(values), size=len(values))
        estimates[i] = weighted_median(values[indices], weights[indices])
    return (float(np.quantile(estimates, 0.025)), float(np.quantile(estimates, 0.975)))


def bootstrap_correlation(
    population: np.ndarray,
    income: np.ndarray,
    seed: int,
    resamples: int = 2000,
) -> tuple[float, float]:
    rng = np.random.default_rng(seed)
    estimates = np.empty(resamples)
    for i in range(resamples):
        indices = rng.integers(0, len(population), size=len(population))
        estimates[i] = stats.pearsonr(
            population[indices], income[indices]
        ).statistic
    return (float(np.quantile(estimates, 0.025)), float(np.quantile(estimates, 0.975)))


def load_tracts(path: Path) -> pd.DataFrame:
    payload = json.loads(path.read_text(encoding="utf-8"))
    frame = pd.DataFrame(payload["results"])
    frame["population"] = pd.to_numeric(frame["B01003_001E"], errors="raise")
    frame["median_household_income"] = pd.to_numeric(
        frame["B19013_001E"], errors="raise"
    )
    return frame[["tract", "NAME", "population", "median_household_income"]]


def write_outputs(frame: pd.DataFrame, output_dir: Path) -> dict[str, object]:
    population = frame["population"].to_numpy(dtype=float)
    income = frame["median_household_income"].to_numpy(dtype=float)

    pearson_r, pearson_p = stats.pearsonr(population, income)
    spearman_rho, spearman_p = stats.spearmanr(population, income)
    income_weighted_median = weighted_median(income, population)
    income_weighted_mean = float(np.average(income, weights=population))
    median_ci = bootstrap_weighted_median(income, population, seed=3005)
    correlation_ci = bootstrap_correlation(population, income, seed=3006)

    metrics = {
        "tract_count": int(len(frame)),
        "population_sum": int(population.sum()),
        "income_unweighted_mean": float(income.mean()),
        "income_unweighted_median": float(np.median(income)),
        "income_population_weighted_mean": income_weighted_mean,
        "income_population_weighted_median": income_weighted_median,
        "income_weighted_median_bootstrap_ci_95": median_ci,
        "pearson_r": float(pearson_r),
        "pearson_p": float(pearson_p),
        "pearson_bootstrap_ci_95": correlation_ci,
        "spearman_rho": float(spearman_rho),
        "spearman_p": float(spearman_p),
    }

    output_dir.mkdir(parents=True, exist_ok=True)
    frame.to_csv(output_dir / "hillsborough-acs-tracts.csv", index=False)

    with (output_dir / "hillsborough-acs-summary.csv").open(
        "w", newline="", encoding="utf-8"
    ) as handle:
        writer = csv.writer(handle)
        writer.writerow(["metric", "value"])
        for key, value in metrics.items():
            if isinstance(value, tuple):
                value = f"{value[0]:.3f} to {value[1]:.3f}"
            elif isinstance(value, float):
                value = f"{value:.6f}"
            writer.writerow([key, value])

    return metrics


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Produce REAL-WORLD BASELINE statistics for the acquired ACS tract JSON."
    )
    parser.add_argument(
        "--input",
        type=Path,
        default=Path("research/sources/census-20261206-161420.json"),
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("deliverables/analysis"),
    )
    args = parser.parse_args()

    frame = load_tracts(args.input)
    metrics = write_outputs(frame, args.output)
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()
