# Poster copy: Statistical analysis + Results (Agent 3, role 3)

**Status:** v1 poster-ready draft for #35 (p3-copilot builds the layout). Every number below comes from `POSTER-NUMBERS.md`, which `python research/analysis/poster_numbers.py` regenerates. External-coil bench data is **not in the repo yet** (#52). The Results box therefore shows the one MEASURED onboard-coil test, the MODELED physics and the plan. It never shows SIMULATED bench numbers as results. When the external-coil CSVs arrive, rerun `research/analysis/bench_analysis.py` on `data/bench/` and swap in block R4 (see bottom).

Labels on the poster: **MEASURED** = our sensor; **MODELED** = physics formula; **SIMULATED** = model with assumed inputs; **PLANNING** = uses no data.

## Methods sub-box: "Statistical analysis" (about 75 words)

> Primary endpoint (chosen before data): the size of the Rp signal at the pump's beat frequency, in ppm of baseline. Each run is one data point; beats within a run are not independent. Pulsing vs non-pulsing flow at 3 cm: one-sided Welch t-test (Mann-Whitney if not normal), with Hedges g and a 95% confidence interval for the mean difference. Secondary tests (LHR, depth, saline vs distilled, shield) use Holm correction. Power analysis (two-sided test, so conservative for our one-sided test): 80% power at p < 0.05 needs 26 runs per group for g = 0.8, 12 for g = 1.2, and 6 for g = 2.0 (PLANNING).

Source: RESEARCH-QUESTION.md s.3 (endpoint, tests); POSTER-NUMBERS.md (power).

Note for the team: the preregistered test above is **not run yet** (no external-coil data, #52). Today `bench_analysis.py` (via `benchlib.compare_groups`) reports **two-sided** Welch and Mann-Whitney p-values, Hedges g (no CI), and a bootstrap 95% CI for the **mean difference**. See step 3 at the bottom for how to get the one-sided p.

## Results box (about 150 words, 4 blocks)

> **R1. The sensor responds to a nearby hand (MEASURED, onboard coil, 1 session).** Five baseline readings: LHR 382,554.1 +/- 8.75 counts (mean +/- SD). A hand at 2 cm moved LHR by -46.6 counts (5.3 SD) and at 1 cm by -81.7 (9.3 SD). Both fall outside the 95% prediction interval for a new baseline reading (+/- 26.6). The reported LHR count went *down*. What that means physically (inductance up or down, eddy currents or capacitive coupling) is not settled, because how this reported field maps to the firmware output is unresolved (PROJECT.md s.2). One reading per condition: a sanity check, not a detection limit, and not proof of cause.
>
> **R2. The target signal is tiny and falls fast with depth (MODELED).** Best case (balloon, 2-6 MHz): a 4.9-14.8 ppm Rp change per heartbeat at 3 cm and 0.6-1.7 ppm at 5 cm. For comparison, Rp drifted by 6,800 ppm (SD) between baseline steps. That is drift, not per-beat noise, so detectability is still unknown.
>
> **R3. Shield design decision under test (MODELED).** A solid metal foil between coil and phantom would keep only 3e-7 to 9e-4 of the eddy-current signal. A grounded resistive film (10-1000 ohm/sq) would keep more than 97%. Next step: bench comparison of the two.
>
> **R4. Bench test: pulsing vs blocked flow (pending: external-coil data, issue #52).**

Optional fifth line, if space allows (SIMULATED, from MODEL-DOCS M4): *If the vessel is fully blocked, the downstream pulse drops to about 1-4% of open, while the upstream pulse grows 2-4x. So "open vs blocked" is a large relative change, even if the absolute signal is small.*

### Exact values and where each comes from

| Poster text | Value in POSTER-NUMBERS.md | Label | Script / source |
|---|---|---|---|
| R1 baseline | 382,554.1 +/- 8.75 | MEASURED | PROJECT.md s.6 table |
| R1 shifts | -46.6 (-5.3 SD), -81.7 (-9.3 SD) vs baseline mean | MEASURED | same; JUDGE-QA uses -50.2 / -90.8 vs the two neighboring baselines, and both are in the table |
| R1 interval | +/- 26.6 counts | DERIVED | t(0.975, 4) x SD x sqrt(1 + 1/5) |
| R2 | 4.94-14.83 ppm (3 cm), 0.57-1.72 ppm (5 cm) | MODELED | `signal_estimate.py` (2/4/6 MHz scenarios) |
| R2 drift | SD 378 counts = 6,821 ppm | MEASURED | PROJECT.md s.6 Rp baselines |
| R3 metal | 3.3e-07 to 8.8e-04 (0.9-6 MHz, 3-7 cm) | MODELED | `shield_attenuation.py` (PR #59) |
| R3 film | 0.977 to 1.0 | MODELED | same |
| Optional M4 line | downstream 0.6-3.7% of open; upstream 2.0-3.9x | SIMULATED | `phase6_models.py` (MODEL-DOCS M4) |
| Power | 26 / 12 / 6 runs per group for g = 0.8 / 1.2 / 2.0 (two-sided t-test) | PLANNING | `benchlib.runs_needed` |

Wording rules for this box: say "responds", not "detects". Never write "detects PE" or "diagnoses". Keep "one session, onboard coil" next to R1. Keep "drift, not per-beat noise" next to the 6,800 ppm.

## Figures (one per result; all already in the repo)

| Block | Figure | File | Title must say |
|---|---|---|---|
| R1 | Bar or dot plot of the 8 hand-test steps (LHR) with the +/- 26.6 band | to be drawn by the poster script from POSTER-NUMBERS.md / PROJECT.md (p3-copilot) | MEASURED |
| R2 | Modeled per-beat signal vs distance | `research/figures/signal-estimate-SIMULATED.png` | MODELED/SIMULATED |
| R3 | Shield attenuation, metal vs resistive film | `research/figures/MODELED-shield-attenuation.png` | MODELED |
| Optional | M4 occlusion model | `research/figures/phase6-m4-m5-SIMULATED.png` | SIMULATED |
| R4 (after #52) | Beat amplitude vs distance, open vs blocked, shield on/off | `research/figures/MEASURED-bench-amplitude-vs-distance.png` (`MEASURED-step2-bench-...` for raw firmware logs) from `bench_analysis.py` | MEASURED |

The SIMULATED bench figures (`research/figures/SIMULATED-bench-*.png`) show the pipeline works. They may go in the research package as "analysis pipeline, fake data". They must **not** go in the Results box.

## When real bench data arrives (one rerun)

1. Put the CSVs in `data/bench/` (format: `research/analysis/benchlib.py`) and add rows to `data/bench/RUNS.md`.
2. `python research/analysis/bench_analysis.py` writes the MEASURED tables to `research/analysis/results/` and the figures to `research/figures/`.
3. Replace R4 with: the Rp beat amplitude, pulsing vs non-pulsing at 3 cm (means, Hedges g, bootstrap 95% CI for the mean difference, and the preregistered **one-sided** Welch p). The pipeline prints a two-sided p. If the difference is in the predicted direction (pulsing > non-pulsing), one-sided p = two-sided p / 2; if it is in the other direction, one-sided p = 1 - two-sided p / 2. Write "one-sided" or "two-sided" next to every p on the poster. Then say whether it passes the detection rule (RESEARCH-QUESTION.md s.3: significant **and** more than 3 x the noise floor). A negative result is reported as a result.
4. Rerun `poster_numbers.py` and the poster build.
