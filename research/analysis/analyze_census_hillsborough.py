"""Analyze the acquired Hillsborough County ACS baseline.

This script summarizes real county and census-tract observations. It does not
infer MagPerf accuracy, pulmonary embolism prevalence, diagnosis delay, or care
access.

Plain-language methods:
- A mean is the average; a median is the middle value.
- A population-weighted mean gives larger-population tracts more influence.
- A bootstrap resamples the tract records and repeats a calculation to show how
  much that descriptive tract result moves under resampling.
- An ACS margin of error is an estimate of uncertainty in the Census survey.
"""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt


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


def load_tracts(path: Path) -> pd.DataFrame:
    payload = json.loads(path.read_text(encoding="utf-8"))
    frame = pd.DataFrame(payload["results"])
    frame["population"] = pd.to_numeric(frame["B01003_001E"], errors="raise")
    frame["population_moe"] = pd.to_numeric(frame["B01003_001M"], errors="raise")
    frame["median_household_income"] = pd.to_numeric(
        frame["B19013_001E"], errors="raise"
    )
    frame["median_household_income_moe"] = pd.to_numeric(
        frame["B19013_001M"], errors="raise"
    )
    valid = (
        (frame["population"] >= 0)
        & (frame["median_household_income"] >= 0)
        & (frame["population_moe"] >= 0)
        & (frame["median_household_income_moe"] >= 0)
    )
    frame.attrs["dropped_count"] = int((~valid).sum())
    frame.attrs["source_tract_count"] = int(len(frame))
    frame = frame.loc[
        valid,
        [
            "tract",
            "NAME",
            "population",
            "population_moe",
            "median_household_income",
            "median_household_income_moe",
        ],
    ].copy()
    return frame


def load_county(path: Path) -> dict[str, object]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    row = payload["results"][0]
    return {
        "county_median_household_income": float(row["B19013_001E"]),
        "county_median_household_income_moe": float(row["B19013_001M"]),
    }


def write_outputs(
    frame: pd.DataFrame,
    county_metrics: dict[str, object],
    output_dir: Path,
) -> dict[str, object]:
    population = frame["population"].to_numpy(dtype=float)
    income = frame["median_household_income"].to_numpy(dtype=float)

    income_weighted_median = weighted_median(income, population)
    income_weighted_mean = float(np.average(income, weights=population))
    median_ci = bootstrap_weighted_median(income, population, seed=3005)

    metrics = {
        "source_tract_count": int(frame.attrs["source_tract_count"]),
        "tract_count_used": int(len(frame)),
        "tract_count_dropped_negative_sentinel": int(frame.attrs["dropped_count"]),
        "population_sum": int(population.sum()),
        "income_unweighted_mean": float(income.mean()),
        "income_unweighted_median": float(np.median(income)),
        "income_population_weighted_mean": income_weighted_mean,
        "income_population_weighted_median": income_weighted_median,
        "income_weighted_median_bootstrap_ci_95": median_ci,
    }
    metrics.update(county_metrics)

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

    figures_dir = Path("research/figures")
    figures_dir.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(8, 5), dpi=100)
    weighted_median_ci = median_ci
    labels = ["Population-weighted\ntract median", "County median"]
    values = [income_weighted_median, county_metrics["county_median_household_income"]]
    y_positions = np.arange(len(labels))
    ax.errorbar(
        [values[0]],
        [y_positions[0]],
        xerr=[[
            income_weighted_median - weighted_median_ci[0],
        ], [
            weighted_median_ci[1] - income_weighted_median,
        ]],
        fmt="o",
        capsize=5,
        color="#1f77b4",
        label="Bootstrap 95% interval",
    )
    ax.errorbar(
        [values[1]],
        [y_positions[1]],
        xerr=[county_metrics["county_median_household_income_moe"]],
        fmt="o",
        capsize=5,
        color="#d55e00",
        label="ACS +/- MOE",
    )
    ax.set_yticks(y_positions, labels)
    ax.invert_yaxis()
    ax.xaxis.set_major_formatter(lambda x, _: f"${x/1000:.0f}k")
    ax.set_xlabel("Median household income (2024 dollars)")
    ax.set_title("REAL-DATA Hillsborough ACS: tract median and county median")
    ax.text(
        0.01,
        -0.16,
        "Community demographics only; 325 retained tracts; not PE rates or care access",
        transform=ax.transAxes,
        fontsize=9,
    )
    ax.legend(loc="lower right")
    fig.tight_layout()
    fig.savefig(figures_dir / "REAL-hillsborough-acs-income.png", dpi=300)
    plt.close(fig)

    return metrics


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Produce REAL-WORLD BASELINE statistics for the acquired ACS tract JSON."
    )
    parser.add_argument(
        "--input",
        type=Path,
        default=Path("research/sources/census-20261206-163001.json"),
    )
    parser.add_argument(
        "--county-input",
        type=Path,
        default=Path("research/sources/census-20261206-163015.json"),
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("deliverables/analysis"),
    )
    args = parser.parse_args()

    frame = load_tracts(args.input)
    county_metrics = load_county(args.county_input)
    metrics = write_outputs(frame, county_metrics, args.output)
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()
