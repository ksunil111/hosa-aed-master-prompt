# Bench test data: hand proximity, onboard coil (2026-10-24)

MEASURED by the team, onboard coil only (not comparable to external-coil data). From the team spreadsheet.

| Run | Condition | Rp | LHR | dRp vs nearby baselines | dLHR vs nearby baselines |
|---|---|---|---|---|---|
| 1 | Baseline | 55650 | 382549.2 |  |  |
| 2 | Baseline | 55666.5 | 382548.3 |  |  |
| 3 | Hand 2 cm | 55235 | 382507.5 | -179.05 | -50.2 |
| 4 | Baseline | 55161.6 | 382567.1 |  |  |
| 5 | Hand 1 cm | 54872.1 | 382472.4 | -224.9 | -90.75 |
| 6 | Baseline | 55032.4 | 382559.2 |  |  |
| 7 | Hand touch | 53190.9 | 380203.9 | -2293.35 | -2349.1 |
| 8 | Baseline | 55936.1 | 382546.8 |  |  |
| | Baseline std dev | 378.48364165443076 | 8.745684650153258 | | |

Note: First hand-proximity test, onboard coil (data from Member C). LHR sees 2 cm and 1 cm well above baseline noise; Rp only clearly responds to touch.

# Key facts (team spreadsheet, as of early November)

- **Project**: MagPerf – contactless magnetic-coil pad under bed-bound patients to flag pulmonary embolism (early warning, not diagnosis)
- **Status (Oct 30)**: Onboard-coil bench tests done: range tests Oct 25 (outdoors, heat drift) and Oct 28 (indoors); saline vs distilled bag test Oct 30 showed no saline-specific Rp signal above drift. Next: grounded comb shield test, wind the 93 mm big coil with Member B, tap-water control with repeats.
- **Coil reader**: LDC1101 Click (MIKROE-3240), read by ESP32 over SPI
- **Cost**: Buy now $547.88 list price (Oct 15 budget review; Oct 12 plan was ~$527.91), split 3 ways; everything $684.44; +10–15% tax and shipping. Prototype pad ~$230 parts.
- **Production estimate**: ~$65–115 parts per pad (likely ~$85); 9 coils; ~100 pads
- **Go/no-go #1**: Bench tests A–D, decide by Oct 31, 2026 (decision not logged yet)
- **Target**: Working prototype + data by mid-December 2026; write-up Dec 1–15
- **Sources**: This shared app is the master copy. Notion (CLUTCH TIME): MagPerf – Research Plan, MagPerf Logbook (entries through Oct 15), MagPerf Parts List. Excel copy: MagPerf_Documentation.xlsx (export from the app).
