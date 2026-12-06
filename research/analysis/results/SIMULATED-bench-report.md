# SIMULATED bench analysis (pipeline test, NOT measured data)

> Every number below comes from fake data made by `make_simulated_bench.py`. The signal sizes are placeholders, not predictions. Do not cite these results.

Made by `research/analysis/bench_analysis.py`. Units are raw LDC1101 counts.

Sample rate(s): 50 Hz. Mains-hum alias check: OK (50/60 Hz hum and their 2nd harmonics alias outside 0.5-5 Hz).

## 1. Per-run summary (LHR)

noise_std = jitter left after removing drift and the average beat. beat_amp = beat size at the beat rate. beat_amp_noise = noise of that amplitude, MEASURED at frequencies next to the beat (not assumed white). noise_vs_white = measured / white-noise formula; above 1 means low-frequency (drift-like) noise near the beat. lod = smallest beat detectable in this run (3 sigma). snr > 3 = detected. seconds_to_detect assumes noise averages down as 1/sqrt(time); drift does not, so it is a best case.

| run                                                |   distance_cm | shield   | condition   |   beat_hz |   noise_std |   drift_per_min |   beat_amp |   beat_amp_noise |   noise_vs_white |   lod |    snr |   seconds_to_detect |
|:---------------------------------------------------|--------------:|:---------|:------------|----------:|------------:|----------------:|-----------:|-----------------:|-----------------:|------:|-------:|--------------------:|
| SIMULATED-2026-12-06-test-X-3cm-shield-off-clot-r1 |             3 | off      | clot        |       1.2 |        9.2  |           2.43  |      1.35  |            0.385 |            1.15  | 1.15  |  3.51  |           21.9      |
| SIMULATED-2026-12-06-test-X-3cm-shield-off-clot-r2 |             3 | off      | clot        |       1.2 |        9.25 |           0.341 |      1.18  |            0.316 |            0.936 | 0.948 |  3.73  |           19.5      |
| SIMULATED-2026-12-06-test-X-3cm-shield-off-open-r1 |             3 | off      | open        |       1.2 |        9.37 |           4.12  |      3.6   |            0.26  |            0.759 | 0.779 | 13.9   |            1.41     |
| SIMULATED-2026-12-06-test-X-3cm-shield-off-open-r2 |             3 | off      | open        |       1.2 |        9.71 |           2.45  |      3.53  |            0.404 |            1.14  | 1.21  |  8.75  |            3.53     |
| SIMULATED-2026-12-06-test-X-3cm-shield-on-clot-r1  |             3 | on       | clot        |       1.2 |        4.9  |           4.21  |      1.48  |            0.153 |            0.855 | 0.459 |  9.65  |            2.9      |
| SIMULATED-2026-12-06-test-X-3cm-shield-on-clot-r2  |             3 | on       | clot        |       1.2 |        4.97 |           4.83  |      0.84  |            0.179 |            0.988 | 0.538 |  4.69  |           12.3      |
| SIMULATED-2026-12-06-test-X-3cm-shield-on-open-r1  |             3 | on       | open        |       1.2 |        5.14 |           5.17  |      3.7   |            0.216 |            1.15  | 0.649 | 17.1   |            0.924    |
| SIMULATED-2026-12-06-test-X-3cm-shield-on-open-r2  |             3 | on       | open        |       1.2 |        4.98 |           4.3   |      3.5   |            0.195 |            1.07  | 0.585 | 17.9   |            0.84     |
| SIMULATED-2026-12-06-test-X-5cm-shield-off-clot-r1 |             5 | off      | clot        |       1.2 |        9.77 |           4.56  |      0.403 |            0.347 |            0.974 | 1.04  |  1.16  |          201        |
| SIMULATED-2026-12-06-test-X-5cm-shield-off-clot-r2 |             5 | off      | clot        |       1.2 |        9.36 |           4.74  |      0.221 |            0.381 |            1.11  | 1.14  |  0.58  |          804        |
| SIMULATED-2026-12-06-test-X-5cm-shield-off-open-r1 |             5 | off      | open        |       1.2 |        9.59 |           3.32  |      0.703 |            0.382 |            1.09  | 1.15  |  1.84  |           79.8      |
| SIMULATED-2026-12-06-test-X-5cm-shield-off-open-r2 |             5 | off      | open        |       1.2 |        9.63 |           5.32  |      0.97  |            0.337 |            0.959 | 1.01  |  2.88  |           32.6      |
| SIMULATED-2026-12-06-test-X-5cm-shield-on-clot-r1  |             5 | on       | clot        |       1.2 |        4.92 |           3.97  |      0.101 |            0.235 |            1.31  | 0.704 |  0.431 |            1.45e+03 |
| SIMULATED-2026-12-06-test-X-5cm-shield-on-clot-r2  |             5 | on       | clot        |       1.2 |        4.87 |           5.05  |      0.263 |            0.201 |            1.13  | 0.603 |  1.31  |          157        |
| SIMULATED-2026-12-06-test-X-5cm-shield-on-open-r1  |             5 | on       | open        |       1.2 |        4.87 |           3.7   |      0.692 |            0.177 |            0.995 | 0.531 |  3.91  |           17.7      |
| SIMULATED-2026-12-06-test-X-5cm-shield-on-open-r2  |             5 | on       | open        |       1.2 |        4.85 |           2.53  |      0.869 |            0.169 |            0.952 | 0.506 |  5.15  |           10.2      |
| SIMULATED-2026-12-06-test-X-7cm-shield-off-clot-r1 |             7 | off      | clot        |       1.2 |        9.73 |           7.92  |      0.255 |            0.383 |            1.08  | 1.15  |  0.667 |          607        |
| SIMULATED-2026-12-06-test-X-7cm-shield-off-clot-r2 |             7 | off      | clot        |       1.2 |        9.64 |           4.56  |      0.522 |            0.361 |            1.03  | 1.08  |  1.45  |          129        |
| SIMULATED-2026-12-06-test-X-7cm-shield-off-open-r1 |             7 | off      | open        |       1.2 |        9.32 |           3.88  |      1.3   |            0.342 |            1.01  | 1.03  |  3.81  |           18.6      |
| SIMULATED-2026-12-06-test-X-7cm-shield-off-open-r2 |             7 | off      | open        |       1.2 |        9.77 |           5.48  |      0.492 |            0.393 |            1.1   | 1.18  |  1.25  |          172        |
| SIMULATED-2026-12-06-test-X-7cm-shield-on-clot-r1  |             7 | on       | clot        |       1.2 |        4.79 |           4.23  |      0.156 |            0.215 |            1.23  | 0.646 |  0.723 |          516        |
| SIMULATED-2026-12-06-test-X-7cm-shield-on-clot-r2  |             7 | on       | clot        |       1.2 |        4.96 |           3.2   |      0.258 |            0.167 |            0.924 | 0.502 |  1.54  |          114        |
| SIMULATED-2026-12-06-test-X-7cm-shield-on-open-r1  |             7 | on       | open        |       1.2 |        4.94 |           3.86  |      0.318 |            0.169 |            0.937 | 0.507 |  1.88  |           76.1      |
| SIMULATED-2026-12-06-test-X-7cm-shield-on-open-r2  |             7 | on       | open        |       1.2 |        4.99 |           4.59  |      0.437 |            0.203 |            1.11  | 0.608 |  2.15  |           58.2      |

## 2. Per-run summary (Rp)

| run                                                |   distance_cm | shield   | condition   |   beat_hz |   noise_std |   drift_per_min |   beat_amp |   beat_amp_noise |   noise_vs_white |   lod |   snr |   seconds_to_detect |
|:---------------------------------------------------|--------------:|:---------|:------------|----------:|------------:|----------------:|-----------:|-----------------:|-----------------:|------:|------:|--------------------:|
| SIMULATED-2026-12-06-test-X-3cm-shield-off-clot-r1 |             3 | off      | clot        |       1.2 |        90.8 |     -890        |       3.24 |             7.5  |             2.26 |  22.5 | 0.432 |            1.45e+03 |
| SIMULATED-2026-12-06-test-X-3cm-shield-off-clot-r2 |             3 | off      | clot        |       1.2 |        91.3 |       -1.28e+03 |      13.5  |             8.52 |             2.56 |  25.6 | 1.58  |          108        |
| SIMULATED-2026-12-06-test-X-3cm-shield-off-open-r1 |             3 | off      | open        |       1.2 |        83.7 |     -985        |      18    |             6.2  |             2.03 |  18.6 | 2.9   |           32.1      |
| SIMULATED-2026-12-06-test-X-3cm-shield-off-open-r2 |             3 | off      | open        |       1.2 |        89.1 |        2.26e+03 |       9.6  |             6.01 |             1.85 |  18   | 1.6   |          106        |
| SIMULATED-2026-12-06-test-X-3cm-shield-on-clot-r1  |             3 | on       | clot        |       1.2 |        96.4 |        1.85e+03 |       8.49 |             8.07 |             2.29 |  24.2 | 1.05  |          244        |
| SIMULATED-2026-12-06-test-X-3cm-shield-on-clot-r2  |             3 | on       | clot        |       1.2 |        88.7 |        1.4e+03  |      11.6  |             7.32 |             2.26 |  22   | 1.59  |          107        |
| SIMULATED-2026-12-06-test-X-3cm-shield-on-open-r1  |             3 | on       | open        |       1.2 |        90.9 |       -2.58e+03 |      18.4  |             7.58 |             2.28 |  22.7 | 2.43  |           45.6      |
| SIMULATED-2026-12-06-test-X-3cm-shield-on-open-r2  |             3 | on       | open        |       1.2 |        91.3 |       -4.04e+03 |      11    |             8.38 |             2.51 |  25.1 | 1.31  |          157        |
| SIMULATED-2026-12-06-test-X-5cm-shield-off-clot-r1 |             5 | off      | clot        |       1.2 |        94.2 |        3.11e+03 |      13.8  |             8.01 |             2.33 |  24   | 1.73  |           90.7      |
| SIMULATED-2026-12-06-test-X-5cm-shield-off-clot-r2 |             5 | off      | clot        |       1.2 |        91.2 |       -2.61e+03 |       9.19 |             8.46 |             2.54 |  25.4 | 1.09  |          229        |
| SIMULATED-2026-12-06-test-X-5cm-shield-off-open-r1 |             5 | off      | open        |       1.2 |        93.8 |      257        |       9.08 |             9.51 |             2.78 |  28.5 | 0.954 |          297        |
| SIMULATED-2026-12-06-test-X-5cm-shield-off-open-r2 |             5 | off      | open        |       1.2 |        86.2 |     -574        |      13.7  |             8.28 |             2.63 |  24.8 | 1.66  |           98.3      |
| SIMULATED-2026-12-06-test-X-5cm-shield-on-clot-r1  |             5 | on       | clot        |       1.2 |        85.5 |      820        |      24    |             9.14 |             2.93 |  27.4 | 2.63  |           39        |
| SIMULATED-2026-12-06-test-X-5cm-shield-on-clot-r2  |             5 | on       | clot        |       1.2 |        84.7 |        1.49e+03 |       4.8  |             7.3  |             2.36 |  21.9 | 0.658 |          623        |
| SIMULATED-2026-12-06-test-X-5cm-shield-on-open-r1  |             5 | on       | open        |       1.2 |        87.3 |      471        |       4.31 |             8.05 |             2.53 |  24.2 | 0.535 |          944        |
| SIMULATED-2026-12-06-test-X-5cm-shield-on-open-r2  |             5 | on       | open        |       1.2 |        93.5 |      392        |      13.7  |             8.91 |             2.61 |  26.7 | 1.53  |          115        |
| SIMULATED-2026-12-06-test-X-7cm-shield-off-clot-r1 |             7 | off      | clot        |       1.2 |        85.5 |       -2.2e+03  |       7.08 |             6.46 |             2.07 |  19.4 | 1.1   |          225        |
| SIMULATED-2026-12-06-test-X-7cm-shield-off-clot-r2 |             7 | off      | clot        |       1.2 |        90.1 |       -1.2e+03  |      17.3  |             7.3  |             2.22 |  21.9 | 2.37  |           48.2      |
| SIMULATED-2026-12-06-test-X-7cm-shield-off-open-r1 |             7 | off      | open        |       1.2 |        95.7 |        1.56e+03 |       6.04 |             9.52 |             2.72 |  28.6 | 0.635 |          670        |
| SIMULATED-2026-12-06-test-X-7cm-shield-off-open-r2 |             7 | off      | open        |       1.2 |        81.8 |     -206        |       5.16 |             7.3  |             2.45 |  21.9 | 0.707 |          540        |
| SIMULATED-2026-12-06-test-X-7cm-shield-on-clot-r1  |             7 | on       | clot        |       1.2 |        85   |       -1.92e+03 |      11.6  |             8.68 |             2.8  |  26   | 1.34  |          150        |
| SIMULATED-2026-12-06-test-X-7cm-shield-on-clot-r2  |             7 | on       | clot        |       1.2 |        91.8 |      960        |       7.3  |             6.99 |             2.09 |  21   | 1.04  |          248        |
| SIMULATED-2026-12-06-test-X-7cm-shield-on-open-r1  |             7 | on       | open        |       1.2 |        86.9 |     -275        |      10.7  |             8.36 |             2.64 |  25.1 | 1.27  |          166        |
| SIMULATED-2026-12-06-test-X-7cm-shield-on-open-r2  |             7 | on       | open        |       1.2 |        90.6 |     -378        |       6.04 |             9.58 |             2.9  |  28.7 | 0.63  |          679        |

## 3. Shield on vs off (noise)

Windows from one run are not independent (same setup, same drift), so window-level p-values are optimistic (pseudoreplication). The run-level rows are the honest test.

| comparison   |   distance_cm | condition   | shield   | metric    | unit   |   n_a |   n_b |   mean_a |   mean_b |   diff |   ci_low |   ci_high |   welch_p |   mannwhitney_p |   hedges_g |
|:-------------|--------------:|:------------|:---------|:----------|:-------|------:|------:|---------:|---------:|-------:|---------:|----------:|----------:|----------------:|-----------:|
| shield noise |             3 | clot        |          | lhr_noise | window |    14 |    14 |     4.99 |     9.21 | -4.22  |    -4.56 |    -3.91  |  9.52e-15 |        7.47e-06 |    -8.77   |
| shield noise |             3 | clot        |          | rp_noise  | window |    14 |    14 |    90.8  |    89.2  |  1.6   |    -5.83 |     9.07  |  0.69     |        0.909    |     0.148  |
| shield noise |             3 | open        |          | lhr_noise | window |    14 |    14 |     5.47 |     9.71 | -4.24  |    -4.62 |    -3.86  |  9.19e-15 |        7.47e-06 |    -7.65   |
| shield noise |             3 | open        |          | rp_noise  | window |    14 |    14 |    88.6  |    84.6  |  4.04  |    -2.23 |    11     |  0.274    |        0.26     |     0.41   |
| shield noise |             5 | clot        |          | lhr_noise | window |    14 |    14 |     4.86 |     9.52 | -4.66  |    -5.02 |    -4.33  |  1.16e-16 |        7.47e-06 |    -9.57   |
| shield noise |             5 | clot        |          | rp_noise  | window |    14 |    14 |    83.3  |    90.3  | -6.98  |   -14.8  |     0.971 |  0.11     |        0.19     |    -0.609  |
| shield noise |             5 | open        |          | lhr_noise | window |    14 |    14 |     4.9  |     9.65 | -4.75  |    -5.13 |    -4.36  |  6.75e-15 |        7.47e-06 |    -8.71   |
| shield noise |             5 | open        |          | rp_noise  | window |    14 |    14 |    88.7  |    88.2  |  0.493 |    -6.61 |     7.13  |  0.897    |        0.765    |     0.0482 |
| shield noise |             7 | clot        |          | lhr_noise | window |    14 |    14 |     4.91 |     9.58 | -4.67  |    -4.84 |    -4.51  |  3.89e-28 |        7.47e-06 |   -19.7    |
| shield noise |             7 | clot        |          | rp_noise  | window |    14 |    14 |    86.7  |    85    |  1.74  |    -6.32 |     9.37  |  0.677    |        0.696    |     0.155  |
| shield noise |             7 | open        |          | lhr_noise | window |    14 |    14 |     4.97 |     9.52 | -4.55  |    -4.99 |    -4.19  |  3.56e-12 |        7.47e-06 |    -7.73   |
| shield noise |             7 | open        |          | rp_noise  | window |    14 |    14 |    87.6  |    86.3  |  1.3   |    -7.1  |     9.01  |  0.761    |        0.476    |     0.113  |

| comparison   |   distance_cm | condition   | shield   | metric        | unit   |   n_a |   n_b |   mean_a |   mean_b |    diff |   ci_low |   ci_high |   welch_p |   mannwhitney_p |   hedges_g |
|:-------------|--------------:|:------------|:---------|:--------------|:-------|------:|------:|---------:|---------:|--------:|---------:|----------:|----------:|----------------:|-----------:|
| shield noise |             3 | clot        |          | lhr_noise_std | run    |     2 |     2 |     4.93 |     9.23 | -4.29   |    -4.35 |     -4.23 |  0.000214 |           0.333 |  -58.6     |
| shield noise |             3 | open        |          | lhr_noise_std | run    |     2 |     2 |     5.06 |     9.54 | -4.47   |    -4.72 |     -4.22 |  0.008    |           0.333 |  -13.6     |
| shield noise |             5 | clot        |          | lhr_noise_std | run    |     2 |     2 |     4.89 |     9.56 | -4.67   |    -4.9  |     -4.44 |  0.0263   |           0.333 |  -12.8     |
| shield noise |             5 | open        |          | lhr_noise_std | run    |     2 |     2 |     4.86 |     9.61 | -4.75   |    -4.78 |     -4.72 |  8.07e-05 |           0.333 | -144       |
| shield noise |             7 | clot        |          | lhr_noise_std | run    |     2 |     2 |     4.88 |     9.69 | -4.81   |    -4.94 |     -4.68 |  0.00264  |           0.333 |  -27.9     |
| shield noise |             7 | open        |          | lhr_noise_std | run    |     2 |     2 |     4.97 |     9.54 | -4.58   |    -4.83 |     -4.32 |  0.0292   |           0.333 |  -11.5     |
| shield noise |             3 | clot        |          | rp_noise_std  | run    |     2 |     2 |    92.6  |    91    |  1.54   |    -2.53 |      5.61 |  0.756    |           1     |    0.23    |
| shield noise |             3 | open        |          | rp_noise_std  | run    |     2 |     2 |    91.1  |    86.4  |  4.69   |     1.76 |      7.63 |  0.334    |           0.333 |    0.981   |
| shield noise |             5 | clot        |          | rp_noise_std  | run    |     2 |     2 |    85.1  |    92.7  | -7.62   |    -9.52 |     -5.71 |  0.108    |           0.333 |   -2.78    |
| shield noise |             5 | open        |          | rp_noise_std  | run    |     2 |     2 |    90.4  |    90    |  0.421  |    -6.46 |      7.3  |  0.94     |           1     |    0.0492  |
| shield noise |             7 | clot        |          | rp_noise_std  | run    |     2 |     2 |    88.4  |    87.8  |  0.568  |    -5.1  |      6.24 |  0.904    |           1     |    0.0794  |
| shield noise |             7 | open        |          | rp_noise_std  | run    |     2 |     2 |    88.7  |    88.8  | -0.0148 |    -8.85 |      8.82 |  0.999    |           1     |   -0.00117 |

## 4. Open vs clot (beat amplitude)

Windows from one run are not independent (same setup, same drift), so window-level p-values are optimistic (pseudoreplication). The run-level rows are the honest test. With only 2 runs per group, Mann-Whitney cannot give p below 0.33 and the Welch test is fragile.

| comparison   |   distance_cm | condition   | shield   | metric   | unit   |   n_a |   n_b |   mean_a |   mean_b |   diff |   ci_low |   ci_high |   welch_p |   mannwhitney_p |   hedges_g |
|:-------------|--------------:|:------------|:---------|:---------|:-------|------:|------:|---------:|---------:|-------:|---------:|----------:|----------:|----------------:|-----------:|
| open vs clot |             3 |             | off      | lhr_amp  | window |    14 |    14 |    3.5   |    1.44  |  2.06  |   1.48   |     2.64  |  4.91e-07 |        3.92e-05 |      2.44  |
| open vs clot |             3 |             | off      | rp_amp   | window |    14 |    14 |   26.9   |   23.3   |  3.57  |  -5.78   |    13.3   |  0.492    |        0.629    |      0.256 |
| open vs clot |             3 |             | on       | lhr_amp  | window |    14 |    14 |    3.6   |    1.21  |  2.39  |   2.01   |     2.75  |  1.82e-12 |        7.47e-06 |      4.63  |
| open vs clot |             3 |             | on       | rp_amp   | window |    14 |    14 |   29.5   |   23.4   |  6.14  |  -2.05   |    14.6   |  0.175    |        0.26     |      0.512 |
| open vs clot |             5 |             | off      | lhr_amp  | window |    14 |    14 |    1.33  |    1.45  | -0.125 |  -0.642  |     0.349 |  0.638    |        0.505    |     -0.175 |
| open vs clot |             5 |             | off      | rp_amp   | window |    14 |    14 |   24.3   |   21     |  3.32  |  -4.38   |    11.3   |  0.436    |        0.535    |      0.29  |
| open vs clot |             5 |             | on       | lhr_amp  | window |    14 |    14 |    0.98  |    0.747 |  0.232 |  -0.0218 |     0.47  |  0.0949   |        0.135    |      0.636 |
| open vs clot |             5 |             | on       | rp_amp   | window |    14 |    14 |   23.6   |   28.6   | -4.97  | -13.1    |     3.04  |  0.255    |        0.395    |     -0.428 |
| open vs clot |             7 |             | off      | lhr_amp  | window |    14 |    14 |    1.53  |    1.15  |  0.374 |  -0.145  |     0.905 |  0.204    |        0.395    |      0.483 |
| open vs clot |             7 |             | off      | rp_amp   | window |    14 |    14 |   24     |   22.3   |  1.74  |  -5.46   |     8.9   |  0.655    |        0.662    |      0.166 |
| open vs clot |             7 |             | on       | lhr_amp  | window |    14 |    14 |    0.682 |    0.528 |  0.154 |  -0.051  |     0.364 |  0.176    |        0.206    |      0.513 |
| open vs clot |             7 |             | on       | rp_amp   | window |    14 |    14 |   20.4   |   23.4   | -2.98  | -12.1    |     5.94  |  0.535    |        0.476    |     -0.231 |

| comparison   |   distance_cm | condition   | shield   | metric       | unit   |   n_a |   n_b |   mean_a |   mean_b |   diff |   ci_low |   ci_high |   welch_p |   mannwhitney_p |   hedges_g |   runs_needed_per_group |
|:-------------|--------------:|:------------|:---------|:-------------|:-------|------:|------:|---------:|---------:|-------:|---------:|----------:|----------:|----------------:|-----------:|------------------------:|
| open vs clot |             3 |             | off      | lhr_beat_amp | run    |     2 |     2 |    3.57  |    1.26  |  2.3   |   2.18   |     2.42  |    0.0112 |           0.333 |     14.3   |                       2 |
| open vs clot |             3 |             | on       | lhr_beat_amp | run    |     2 |     2 |    3.6   |    1.16  |  2.44  |   2.02   |     2.86  |    0.0613 |           0.333 |      4.17  |                       3 |
| open vs clot |             5 |             | off      | lhr_beat_amp | run    |     2 |     2 |    0.837 |    0.312 |  0.525 |   0.3    |     0.75  |    0.0978 |           0.333 |      1.86  |                       6 |
| open vs clot |             5 |             | on       | lhr_beat_amp | run    |     2 |     2 |    0.78  |    0.182 |  0.598 |   0.428  |     0.767 |    0.0386 |           0.333 |      2.84  |                       4 |
| open vs clot |             7 |             | off      | lhr_beat_amp | run    |     2 |     2 |    0.897 |    0.389 |  0.509 |  -0.03   |     1.05  |    0.416  |           0.667 |      0.681 |                      35 |
| open vs clot |             7 |             | on       | lhr_beat_amp | run    |     2 |     2 |    0.378 |    0.207 |  0.171 |   0.0605 |     0.281 |    0.163  |           0.333 |      1.25  |                      12 |

### Power analysis (80% power, alpha 0.05, two-group t-test)

`runs_needed_per_group` above uses the Hedges g from this pilot. With 2 runs per group that g is very unstable (and a bootstrap CI from 2 points is not meaningful), so treat it as a rough pilot estimate only. Plan the number of runs from this table instead:

|   hedges_g |   runs_needed_per_group |
|-----------:|------------------------:|
|        0.5 |                      64 |
|        0.8 |                      26 |
|        1.2 |                      12 |
|        2   |                       6 |
|        3   |                       4 |

## 5. Does distance matter? (Kruskal-Wallis across distances, LHR amplitude)

Computed on windows, so the same pseudoreplication caution applies: p-values are optimistic.

| shield   | condition   | metric   |   kruskal_p |
|:---------|:------------|:---------|------------:|
| off      | clot        | lhr_amp  |    0.474    |
| off      | open        | lhr_amp  |    1.55e-05 |
| on       | clot        | lhr_amp  |    0.000152 |
| on       | open        | lhr_amp  |    4.59e-07 |

## 6. Clot vs open classifier (grouped cross-validation, clot = positive)

Scope: features include the known coil distance and the absolute beat amplitude, so this only shows the model can tell clot from open at a known, fixed bench setup. In a patient, distance and coupling are unknown and there is no 'open' reference. Bench-only result.

| model               |   folds |   windows |   runs |   accuracy |   sensitivity |   specificity |   auc |
|:--------------------|--------:|----------:|-------:|-----------:|--------------:|--------------:|------:|
| Logistic regression |       5 |       168 |     24 |      0.625 |         0.702 |         0.548 | 0.666 |
| Random forest       |       5 |       168 |     24 |      0.607 |         0.667 |         0.548 | 0.681 |
| SVM                 |       5 |       168 |     24 |      0.518 |         0.595 |         0.44  | 0.536 |

## Figures

- `research/figures/SIMULATED-bench-allan.png`
- `research/figures/SIMULATED-bench-amplitude-vs-distance.png`
- `research/figures/SIMULATED-bench-beat-templates.png`
- `research/figures/SIMULATED-bench-shield-noise.png`
- `research/figures/SIMULATED-bench-roc.png`
- `research/figures/SIMULATED-bench-run-2026-12-06-test-X-3cm-shield-off-clot-r1.png`
