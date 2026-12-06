# SIMULATED bench analysis (pipeline test, NOT measured data)

> Every number below comes from fake data made by `make_simulated_bench.py`. The signal sizes are placeholders, not predictions. Do not cite these results.

Made by `research/analysis/bench_analysis.py`. Units are raw LDC1101 counts.

## 1. Per-run summary (LHR)

noise_std = jitter left after removing drift and the average beat. beat_amp = beat size at the beat rate. lod = smallest beat detectable in this run (3 sigma). snr > 3 = detected.

| run                                                |   distance_cm | shield   | condition   |   beat_hz |   noise_std |   drift_per_min |   beat_amp |   lod |    snr |   seconds_to_detect |
|:---------------------------------------------------|--------------:|:---------|:------------|----------:|------------:|----------------:|-----------:|------:|-------:|--------------------:|
| SIMULATED-2026-12-06-test-X-3cm-shield-off-clot-r1 |             3 | off      | clot        |       1.2 |        9.17 |           2.31  |      0.794 | 1     |  2.37  |           48.1      |
| SIMULATED-2026-12-06-test-X-3cm-shield-off-clot-r2 |             3 | off      | clot        |       1.2 |        9.27 |           0.432 |      0.987 | 1.02  |  2.92  |           31.8      |
| SIMULATED-2026-12-06-test-X-3cm-shield-off-open-r1 |             3 | off      | open        |       1.2 |        9.39 |           5.1   |      3.49  | 1.03  | 10.2   |            2.61     |
| SIMULATED-2026-12-06-test-X-3cm-shield-off-open-r2 |             3 | off      | open        |       1.2 |        9.69 |           2.17  |      3.65  | 1.06  | 10.3   |            2.54     |
| SIMULATED-2026-12-06-test-X-3cm-shield-on-clot-r1  |             3 | on       | clot        |       1.2 |        4.9  |           4.03  |      0.718 | 0.537 |  4.02  |           16.7      |
| SIMULATED-2026-12-06-test-X-3cm-shield-on-clot-r2  |             3 | on       | clot        |       1.2 |        4.99 |           5.07  |      1.31  | 0.547 |  7.21  |            5.2      |
| SIMULATED-2026-12-06-test-X-3cm-shield-on-open-r1  |             3 | on       | open        |       1.2 |        5.08 |           4.55  |      3.38  | 0.557 | 18.2   |            0.814    |
| SIMULATED-2026-12-06-test-X-3cm-shield-on-open-r2  |             3 | on       | open        |       1.2 |        5.02 |           3.8   |      3.59  | 0.55  | 19.6   |            0.702    |
| SIMULATED-2026-12-06-test-X-5cm-shield-off-clot-r1 |             5 | off      | clot        |       1.2 |        9.77 |           4.6   |      0.244 | 1.07  |  0.683 |          579        |
| SIMULATED-2026-12-06-test-X-5cm-shield-off-clot-r2 |             5 | off      | clot        |       1.2 |        9.36 |           4.72  |      0.662 | 1.03  |  1.94  |           72        |
| SIMULATED-2026-12-06-test-X-5cm-shield-off-open-r1 |             5 | off      | open        |       1.2 |        9.6  |           3.23  |      0.847 | 1.05  |  2.41  |           46.3      |
| SIMULATED-2026-12-06-test-X-5cm-shield-off-open-r2 |             5 | off      | open        |       1.2 |        9.61 |           5.23  |      0.656 | 1.05  |  1.87  |           77.2      |
| SIMULATED-2026-12-06-test-X-5cm-shield-on-clot-r1  |             5 | on       | clot        |       1.2 |        4.92 |           4.03  |      0.365 | 0.539 |  2.03  |           65.5      |
| SIMULATED-2026-12-06-test-X-5cm-shield-on-clot-r2  |             5 | on       | clot        |       1.2 |        4.87 |           5.12  |      0.212 | 0.534 |  1.19  |          189        |
| SIMULATED-2026-12-06-test-X-5cm-shield-on-open-r1  |             5 | on       | open        |       1.2 |        4.89 |           3.78  |      0.845 | 0.536 |  4.73  |           12.1      |
| SIMULATED-2026-12-06-test-X-5cm-shield-on-open-r2  |             5 | on       | open        |       1.2 |        4.86 |           2.74  |      0.776 | 0.532 |  4.38  |           14.1      |
| SIMULATED-2026-12-06-test-X-7cm-shield-off-clot-r1 |             7 | off      | clot        |       1.2 |        9.73 |           7.92  |      0.088 | 1.07  |  0.248 |            4.4e+03  |
| SIMULATED-2026-12-06-test-X-7cm-shield-off-clot-r2 |             7 | off      | clot        |       1.2 |        9.64 |           4.57  |      0.644 | 1.06  |  1.83  |           80.7      |
| SIMULATED-2026-12-06-test-X-7cm-shield-off-open-r1 |             7 | off      | open        |       1.2 |        9.32 |           3.84  |      1.02  | 1.02  |  3.01  |           29.9      |
| SIMULATED-2026-12-06-test-X-7cm-shield-off-open-r2 |             7 | off      | open        |       1.2 |        9.79 |           5.46  |      0.148 | 1.07  |  0.415 |            1.57e+03 |
| SIMULATED-2026-12-06-test-X-7cm-shield-on-clot-r1  |             7 | on       | clot        |       1.2 |        4.79 |           4.23  |      0.246 | 0.525 |  1.41  |          136        |
| SIMULATED-2026-12-06-test-X-7cm-shield-on-clot-r2  |             7 | on       | clot        |       1.2 |        4.96 |           3.2   |      0.103 | 0.544 |  0.569 |          835        |
| SIMULATED-2026-12-06-test-X-7cm-shield-on-open-r1  |             7 | on       | open        |       1.2 |        4.93 |           3.93  |      0.308 | 0.54  |  1.71  |           92.2      |
| SIMULATED-2026-12-06-test-X-7cm-shield-on-open-r2  |             7 | on       | open        |       1.2 |        5    |           4.65  |      0.688 | 0.548 |  3.77  |           19        |

## 2. Per-run summary (Rp)

| run                                                |   distance_cm | shield   | condition   |   beat_hz |   noise_std |   drift_per_min |   beat_amp |   lod |   snr |   seconds_to_detect |
|:---------------------------------------------------|--------------:|:---------|:------------|----------:|------------:|----------------:|-----------:|------:|------:|--------------------:|
| SIMULATED-2026-12-06-test-X-3cm-shield-off-clot-r1 |             3 | off      | clot        |       1.2 |        90.8 |     -890        |       3.24 |  9.94 | 0.979 |              282    |
| SIMULATED-2026-12-06-test-X-3cm-shield-off-clot-r2 |             3 | off      | clot        |       1.2 |        91.3 |       -1.28e+03 |      13.5  | 10    | 4.04  |               16.6  |
| SIMULATED-2026-12-06-test-X-3cm-shield-off-open-r1 |             3 | off      | open        |       1.2 |        83.7 |     -985        |      18    |  9.17 | 5.88  |                7.8  |
| SIMULATED-2026-12-06-test-X-3cm-shield-off-open-r2 |             3 | off      | open        |       1.2 |        89.1 |        2.26e+03 |       9.6  |  9.76 | 2.95  |               31    |
| SIMULATED-2026-12-06-test-X-3cm-shield-on-clot-r1  |             3 | on       | clot        |       1.2 |        96.4 |        1.85e+03 |       8.49 | 10.6  | 2.41  |               46.3  |
| SIMULATED-2026-12-06-test-X-3cm-shield-on-clot-r2  |             3 | on       | clot        |       1.2 |        88.7 |        1.4e+03  |      11.6  |  9.72 | 3.59  |               20.9  |
| SIMULATED-2026-12-06-test-X-3cm-shield-on-open-r1  |             3 | on       | open        |       1.2 |        90.9 |       -2.58e+03 |      18.4  |  9.96 | 5.56  |                8.75 |
| SIMULATED-2026-12-06-test-X-3cm-shield-on-open-r2  |             3 | on       | open        |       1.2 |        91.3 |       -4.04e+03 |      11    | 10    | 3.3   |               24.8  |
| SIMULATED-2026-12-06-test-X-5cm-shield-off-clot-r1 |             5 | off      | clot        |       1.2 |        94.2 |        3.11e+03 |      13.8  | 10.3  | 4.01  |               16.8  |
| SIMULATED-2026-12-06-test-X-5cm-shield-off-clot-r2 |             5 | off      | clot        |       1.2 |        91.2 |       -2.61e+03 |       9.19 |  9.99 | 2.76  |               35.5  |
| SIMULATED-2026-12-06-test-X-5cm-shield-off-open-r1 |             5 | off      | open        |       1.2 |        93.8 |      257        |       9.08 | 10.3  | 2.65  |               38.4  |
| SIMULATED-2026-12-06-test-X-5cm-shield-off-open-r2 |             5 | off      | open        |       1.2 |        86.2 |     -574        |      13.7  |  9.44 | 4.36  |               14.2  |
| SIMULATED-2026-12-06-test-X-5cm-shield-on-clot-r1  |             5 | on       | clot        |       1.2 |        85.5 |      820        |      24    |  9.37 | 7.7   |                4.55 |
| SIMULATED-2026-12-06-test-X-5cm-shield-on-clot-r2  |             5 | on       | clot        |       1.2 |        84.7 |        1.49e+03 |       4.8  |  9.28 | 1.55  |              112    |
| SIMULATED-2026-12-06-test-X-5cm-shield-on-open-r1  |             5 | on       | open        |       1.2 |        87.3 |      471        |       4.31 |  9.56 | 1.35  |              148    |
| SIMULATED-2026-12-06-test-X-5cm-shield-on-open-r2  |             5 | on       | open        |       1.2 |        93.5 |      392        |      13.7  | 10.2  | 4     |               16.9  |
| SIMULATED-2026-12-06-test-X-7cm-shield-off-clot-r1 |             7 | off      | clot        |       1.2 |        85.5 |       -2.2e+03  |       7.08 |  9.37 | 2.27  |               52.6  |
| SIMULATED-2026-12-06-test-X-7cm-shield-off-clot-r2 |             7 | off      | clot        |       1.2 |        90.1 |       -1.2e+03  |      17.3  |  9.87 | 5.25  |                9.79 |
| SIMULATED-2026-12-06-test-X-7cm-shield-off-open-r1 |             7 | off      | open        |       1.2 |        95.7 |        1.56e+03 |       6.04 | 10.5  | 1.73  |               90.3  |
| SIMULATED-2026-12-06-test-X-7cm-shield-off-open-r2 |             7 | off      | open        |       1.2 |        81.8 |     -206        |       5.16 |  8.96 | 1.73  |               90.3  |
| SIMULATED-2026-12-06-test-X-7cm-shield-on-clot-r1  |             7 | on       | clot        |       1.2 |        85   |       -1.92e+03 |      11.6  |  9.31 | 3.75  |               19.2  |
| SIMULATED-2026-12-06-test-X-7cm-shield-on-clot-r2  |             7 | on       | clot        |       1.2 |        91.8 |      960        |       7.3  | 10.1  | 2.18  |               56.9  |
| SIMULATED-2026-12-06-test-X-7cm-shield-on-open-r1  |             7 | on       | open        |       1.2 |        86.9 |     -275        |      10.7  |  9.52 | 3.36  |               23.9  |
| SIMULATED-2026-12-06-test-X-7cm-shield-on-open-r2  |             7 | on       | open        |       1.2 |        90.6 |     -378        |       6.04 |  9.93 | 1.83  |               81    |

## 3. Shield on vs off (noise per 5-beat window)

| comparison   |   distance_cm | condition   | shield   | metric    | unit   |   n_a |   n_b |   mean_a |   mean_b |   diff |   ci_low |   ci_high |   welch_p |   mannwhitney_p |   hedges_g |
|:-------------|--------------:|:------------|:---------|:----------|:-------|------:|------:|---------:|---------:|-------:|---------:|----------:|----------:|----------------:|-----------:|
| shield noise |             3 | clot        |          | lhr_noise | window |    14 |    14 |     4.99 |     9.19 | -4.21  |    -4.55 |    -3.87  |  5.94e-15 |        7.47e-06 |    -8.43   |
| shield noise |             3 | clot        |          | rp_noise  | window |    14 |    14 |    90.8  |    89.2  |  1.6   |    -5.83 |     9.07  |  0.69     |        0.909    |     0.148  |
| shield noise |             3 | open        |          | lhr_noise | window |    14 |    14 |     5.42 |     9.73 | -4.31  |    -4.68 |    -3.98  |  1.34e-17 |        7.47e-06 |    -8.62   |
| shield noise |             3 | open        |          | rp_noise  | window |    14 |    14 |    88.6  |    84.6  |  4.04  |    -2.23 |    11     |  0.274    |        0.26     |     0.41   |
| shield noise |             5 | clot        |          | lhr_noise | window |    14 |    14 |     4.86 |     9.52 | -4.67  |    -5.02 |    -4.34  |  2.07e-16 |        7.47e-06 |    -9.62   |
| shield noise |             5 | clot        |          | rp_noise  | window |    14 |    14 |    83.3  |    90.3  | -6.98  |   -14.8  |     0.971 |  0.11     |        0.19     |    -0.609  |
| shield noise |             5 | open        |          | lhr_noise | window |    14 |    14 |     4.9  |     9.67 | -4.77  |    -5.14 |    -4.38  |  5.92e-15 |        7.47e-06 |    -8.72   |
| shield noise |             5 | open        |          | rp_noise  | window |    14 |    14 |    88.7  |    88.2  |  0.493 |    -6.61 |     7.13  |  0.897    |        0.765    |     0.0482 |
| shield noise |             7 | clot        |          | lhr_noise | window |    14 |    14 |     4.9  |     9.58 | -4.68  |    -4.84 |    -4.52  |  2.78e-28 |        7.47e-06 |   -20      |
| shield noise |             7 | clot        |          | rp_noise  | window |    14 |    14 |    86.7  |    85    |  1.74  |    -6.32 |     9.37  |  0.677    |        0.696    |     0.155  |
| shield noise |             7 | open        |          | lhr_noise | window |    14 |    14 |     4.96 |     9.54 | -4.58  |    -5.03 |    -4.21  |  4.23e-12 |        7.47e-06 |    -7.64   |
| shield noise |             7 | open        |          | rp_noise  | window |    14 |    14 |    87.6  |    86.3  |  1.3   |    -7.1  |     9.01  |  0.761    |        0.476    |     0.113  |

## 4. Open vs clot (beat amplitude)

Window level has many points but windows from one run are not independent, so p-values there are optimistic. The run-level rows are the honest test; `runs_needed_per_group` is the power analysis (80% power, alpha 0.05). With only 2 runs per group, Mann-Whitney cannot give p below 0.33 and the Welch test is fragile: collect at least the runs_needed number before trusting a run-level p-value.

| comparison   |   distance_cm | condition   | shield   | metric   | unit   |   n_a |   n_b |   mean_a |   mean_b |   diff |   ci_low |   ci_high |   welch_p |   mannwhitney_p |   hedges_g |
|:-------------|--------------:|:------------|:---------|:---------|:-------|------:|------:|---------:|---------:|-------:|---------:|----------:|----------:|----------------:|-----------:|
| open vs clot |             3 |             | off      | lhr_amp  | window |    14 |    14 |    3.66  |    1.3   |  2.35  |   1.88   |     2.83  |  3.21e-09 |        7.47e-06 |      3.44  |
| open vs clot |             3 |             | off      | rp_amp   | window |    14 |    14 |   26.9   |   23.3   |  3.57  |  -5.78   |    13.3   |  0.492    |        0.629    |      0.256 |
| open vs clot |             3 |             | on       | lhr_amp  | window |    14 |    14 |    3.52  |    1.13  |  2.39  |   2.06   |     2.71  |  1.82e-13 |        7.47e-06 |      5.13  |
| open vs clot |             3 |             | on       | rp_amp   | window |    14 |    14 |   29.5   |   23.4   |  6.14  |  -2.05   |    14.6   |  0.175    |        0.26     |      0.512 |
| open vs clot |             5 |             | off      | lhr_amp  | window |    14 |    14 |    1.16  |    1.53  | -0.362 |  -0.804  |     0.132 |  0.16     |        0.0849   |     -0.531 |
| open vs clot |             5 |             | off      | rp_amp   | window |    14 |    14 |   24.3   |   21     |  3.32  |  -4.38   |    11.3   |  0.436    |        0.535    |      0.29  |
| open vs clot |             5 |             | on       | lhr_amp  | window |    14 |    14 |    0.941 |    0.738 |  0.203 |  -0.1    |     0.513 |  0.238    |        0.323    |      0.444 |
| open vs clot |             5 |             | on       | rp_amp   | window |    14 |    14 |   23.6   |   28.6   | -4.97  | -13.1    |     3.04  |  0.255    |        0.395    |     -0.428 |
| open vs clot |             7 |             | off      | lhr_amp  | window |    14 |    14 |    1.36  |    1.15  |  0.211 |  -0.324  |     0.761 |  0.474    |        1        |      0.268 |
| open vs clot |             7 |             | off      | rp_amp   | window |    14 |    14 |   24     |   22.3   |  1.74  |  -5.46   |     8.9   |  0.655    |        0.662    |      0.166 |
| open vs clot |             7 |             | on       | lhr_amp  | window |    14 |    14 |    0.757 |    0.527 |  0.23  |   0.0542 |     0.406 |  0.0197   |        0.014    |      0.918 |
| open vs clot |             7 |             | on       | rp_amp   | window |    14 |    14 |   20.4   |   23.4   | -2.98  | -12.1    |     5.94  |  0.535    |        0.476    |     -0.231 |

| comparison   |   distance_cm | condition   | shield   | metric       | unit   |   n_a |   n_b |   mean_a |   mean_b |   diff |   ci_low |   ci_high |   welch_p |   mannwhitney_p |   hedges_g |   runs_needed_per_group |
|:-------------|--------------:|:------------|:---------|:-------------|:-------|------:|------:|---------:|---------:|-------:|---------:|----------:|----------:|----------------:|-----------:|------------------------:|
| open vs clot |             3 |             | off      | lhr_beat_amp | run    |     2 |     2 |    3.57  |    0.89  |  2.68  |  2.5     |     2.85  |   0.00254 |           0.333 |     12.2   |                       2 |
| open vs clot |             3 |             | on       | lhr_beat_amp | run    |     2 |     2 |    3.49  |    1.02  |  2.47  |  2.07    |     2.87  |   0.0518  |           0.333 |      4.47  |                       3 |
| open vs clot |             5 |             | off      | lhr_beat_amp | run    |     2 |     2 |    0.752 |    0.453 |  0.299 | -0.00533 |     0.603 |   0.367   |           0.667 |      0.744 |                      30 |
| open vs clot |             5 |             | on       | lhr_beat_amp | run    |     2 |     2 |    0.811 |    0.289 |  0.522 |  0.412   |     0.632 |   0.0553  |           0.333 |      3.57  |                       3 |
| open vs clot |             7 |             | off      | lhr_beat_amp | run    |     2 |     2 |    0.586 |    0.366 |  0.22  | -0.496   |     0.935 |   0.719   |           0.667 |      0.242 |                     269 |
| open vs clot |             7 |             | on       | lhr_beat_amp | run    |     2 |     2 |    0.498 |    0.175 |  0.323 |  0.0615  |     0.585 |   0.316   |           0.333 |      0.909 |                      21 |

## 5. Does distance matter? (Kruskal-Wallis across distances, LHR amplitude)

| shield   | condition   | metric   |   kruskal_p |
|:---------|:------------|:---------|------------:|
| off      | clot        | lhr_amp  |    0.0793   |
| off      | open        | lhr_amp  |    4.69e-06 |
| on       | clot        | lhr_amp  |    0.0017   |
| on       | open        | lhr_amp  |    9.34e-07 |

## 6. Clot vs open classifier (grouped cross-validation, clot = positive)

| model               |   folds |   windows |   runs |   accuracy |   sensitivity |   specificity |   auc |
|:--------------------|--------:|----------:|-------:|-----------:|--------------:|--------------:|------:|
| Logistic regression |       5 |       168 |     24 |      0.577 |         0.607 |         0.548 | 0.644 |
| Random forest       |       5 |       168 |     24 |      0.637 |         0.714 |         0.56  | 0.709 |
| SVM                 |       5 |       168 |     24 |      0.518 |         0.607 |         0.429 | 0.541 |

## Figures

- `research/figures/SIMULATED-bench-allan.png`
- `research/figures/SIMULATED-bench-amplitude-vs-distance.png`
- `research/figures/SIMULATED-bench-beat-templates.png`
- `research/figures/SIMULATED-bench-shield-noise.png`
- `research/figures/SIMULATED-bench-roc.png`
- `research/figures/SIMULATED-bench-run-2026-12-06-test-X-3cm-shield-off-clot-r1.png`
