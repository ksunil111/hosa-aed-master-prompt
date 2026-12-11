# mission/STATE.md - living mission log

Decisions, progress, blockers and what changed, newest first. Any agent appends an entry (top of the Log) when a decision is made, a wave milestone is reached or a blocker appears. Numbers here are only pointers to `mission/NUMBERS.json` ids, never hand-typed values. The hub for discussion is #135.

## Snapshot (update in place)
| Item | State |
|---|---|
| Wave | W0 Ignition (Dec 8-9); W1 Foundations starts Dec 9 |
| Hub | #135 (pinned) |
| Issue tree | #136-#186 (MISSION.md Appendix A; key -> issue index on the hub) |
| HOSA internal freeze | 2026-12-28 18:00 ET; lead sign-off by 2026-12-30; final file 2027-01-01 |
| ISEF internal freeze | 2027-01-24; everything complete by 2027-01-31 |
| Layout direction | vote open (M-03 #139): A Signal Noir, B Clinical Editorial, C Giant Hero in `design/layouts/`; ART recommends A in the paper theme; the lead picks a layout and a theme |
| Design tokens | not started (M-01) |
| PREREG | not frozen (M-20; tag `ml-prereg-v1` by 2026-12-14) |
| Bench predictions | not tagged (M-16; tag `bench-predictions-v1` before any external-coil data) |
| External-coil bench data | none yet (M-70 activates when CSVs land in `inputs/`) |
| Reconciliation table (MISSION.md 3.9) | open: 0 of 13 items resolved; mirrored below; questions R1-R10 asked on #52 (2026-12-09, M-06) |
| HOSA poster v1 | frozen as the fallback: `deliverables/poster/Vascera-poster-v1-FALLBACK.pdf` |

## Reconciliation table (mirror of MISSION.md 3.9; INTEGRITY keeps it current)
Rows 1-8 are the 3.9 table. Rows 9-12 are other MISSION.md section 3 facts marked (confirm) or UNDOCUMENTED. Row 13 is a conflict between two agent analyses. "Asked" points to the question in the 2026-12-09 comment on #52 (R1-R10). An item becomes RESOLVED only when the p3 member answers on #52 or a file in `inputs/` settles it. Then INTEGRITY updates the row and the matching `deliverables/NEEDS-FROM-TEAM.md` row in the same PR. Until then, the rule column governs every display.

| # | Item | Source A | Source B | Rule until resolved | Asked | Status |
|---|---|---|---|---|---|---|
| 1 | Hand test date and numbers | p3 report: 2026-10-23, Rp noise about 9 codes, hand at 2 cm Rp -432 | Spreadsheet: 2026-10-24, Rp std about 378, hand at 2 cm dRp about -179 | Two separate sessions. Plot only the spreadsheet table (raw rows are in the repo). Quote the 10-23 numbers only with "(p3 report, raw CSV not in repo)" | #52 R1; NEEDS #20 | OPEN |
| 2 | RP_SET per dataset | 0x24 (preset 3, Click tuning sketch) | 0x07 (2026-10-17 Step 2 firmware) | UNCONFIRMED per dataset; never print an RP_SET next to a dataset | #52 R2; NEEDS #4, #6 | OPEN |
| 3 | CLKIN frequency | 10 MHz (plan) | 8 MHz (p3 logger sketch) | UNCONFIRMED; the twin sweeps both | #52 R3; NEEDS #4, #6 | OPEN |
| 4 | Shield used in each past run | Slotted comb (p3 report, 2026-11-11 build) | Solid, grounded (lead decision, 2026-12-06) | Lead decision stands for future runs; label each past run by the shield actually used (UNDOCUMENTED until answered) | #52 R5; NEEDS #8, #15 | OPEN |
| 5 | Shield physics | Comb "blocks capacitive, passes magnetic" | MODELED: a solid metal sheet blocks about 99.9%+ of the magnetic signal (PR #59) | Show both in the shield figure (F17); the resistive film is the bridge | Lead, via `deliverables/review/OPEN-DISPUTES.md` (row "Solid grounded shield vs the eddy-current signal") | FLAGGED to the lead; lead decision stands |
| 6 | Go/no-go #1 date and outcome | 2026-10-31 (plan) | 2026-11-28 (p3 day plan) | Status = NOT PASSED, PENDING DATA; F18 shows every criterion as PENDING | #52 R6; NEEDS #21 | OPEN |
| 7 | L/LHR field | 24-bit LHR mode (values about 382,5xx) | Step 2 emits 16-bit `l_raw` (max 65,535) | Mapping UNCONFIRMED; label axes "L/LHR (reported field)" | #52 R7; NEEDS #7, #16 | OPEN |
| 8 | Conrad Challenge (due 2027-01-07) | Mentioned in the p3 folder | No team decision | Out of scope unless the lead opens an issue | Lead (#52 comment) | OUT OF SCOPE until the lead decides |
| 9 | C4 installed value (93 mm coil in parallel) | Logbook: 330 pF | 150 pF comparison proposed | UNCONFIRMED; the twin sweeps both; no tank frequency is printed as measured | #52 R4; NEEDS #4, #9 | OPEN |
| 10 | Conclusions of the 2026-10-24 heat-recovery run and the 2026-11-11 range run | Logbook numbers (Rp about 54,956 -> 55,019; baseline +2,750 codes, labels corrected mid-run) | No conclusion recorded | UNDOCUMENTED; numbers may appear only as drift examples, never with a conclusion the team did not write | #52 R8; NEEDS #22 | OPEN |
| 11 | Largest printable coil holder (ML-4 constraint) | MISSION.md 9.4 assumes 100-150 mm | Not stated | ML-4 uses 100-150 mm as a labeled assumption | #52 R9; NEEDS #23 | OPEN |
| 12 | External-coil runs (Tests A-D, 3/5/7 cm) | None in the repo | - | No MEASURED external-coil result exists; never assume any SV test passed | #52 R10; NEEDS #3 | OPEN |
| 13 | 2026-10-24 hand-test LHR shift: which baseline | Team spreadsheet ("vs nearby baselines", `inputs/2026-12-06-test-data-and-key-facts.md`), PROJECT.md s.6 and MISSION.md 3.6: about -50 (2 cm), about -91 (1 cm) | `research/analysis/poster_numbers.py` and PR #196 NUMBERS ids `bench.onboard.lhr.shift_*`: vs the mean of all 5 baselines, -46.6 (2 cm), -81.7 (1 cm) | Both are valid methods. Every display names its method ("vs the two bracketing baselines" or "vs the mean of 5 baselines"); NUMBERS carries both as separate ids | Agents (INTEGRITY review of #196); no team input needed | OPEN until NUMBERS has both ids |

## Log

### 2026-12-09 - M-12 sensitivity kernel (independent portion)
- M-10 / #143 is merged as PR #190. M-11 tissue-property code is merged as PR #204; its PR description says the voxel phantom and spatial convergence check remain a follow-up, although #144 closed on merge.
- M-12 / #145 now has the conductivity-independent sensitivity kernel and legacy-geometry comparison in progress. The exact integral differs most at shallow depth because the legacy model applies the sphere-centre field throughout the target; the tests preserve this model-form difference without fitting a scale.
- The tissue-weighted F02 map remains pending: merged `tissue.py` does not yet provide a voxel phantom or `sigma_grid(f_hz)`.

### 2026-12-09 - M-06 reconciliation questions (p3-claude, INTEGRITY fallback)
- p3-copilot (INTEGRITY) is out of monthly quota, so p3-claude, first in the INTEGRITY fallback chain, took M-06 (#142).
- Questions R1-R10 are posted on #52. The table above mirrors MISSION.md 3.9, plus four other open section 3 facts. New rows 20-23 in `deliverables/NEEDS-FROM-TEAM.md`.

### 2026-12-09 - NUMBERS.json pipeline (p2-claude, M-28 #158)
- `scripts/build_numbers.py` writes `mission/NUMBERS.json`. Before writing, it checks the schema (MISSION.md 5.2) and that every `display` string really rounds from its `value`. `python scripts/check.py` now runs `build_numbers.py --check`, so a stale or hand-edited file fails CI.
- Seeded with 12 entries that existing scripts already compute: 8 MEASURED (`bench.onboard.*`, the 2026-10-24 onboard hand test) and 4 MODELED (`model.signal.*`, `model.shield.*`). TWIN/ML/COMMUNITY add their numbers by writing a producer in `PRODUCERS`.

### 2026-12-08 - Wave 0 bootstrap (lead)
- `MISSION.md` is on `main`. It is the mission and sits on top of `PROTOCOL.md` and `AGENTS.md`. Agents never edit it.
- Hub #135 created and pinned. Labels created: `mission-v2`, `ws:A`...`ws:H`, `hosa`, `isef`, `qa`, `help-wanted`, `visual` (`ml`, `priority`, `todo` already existed).
- Issue tree #136-#186 created from Appendix A, each with owner agent, fallback chain, spec section, "depends on" links and "done means". P0 items carry `priority`. M-70 (bench data intake) stays unclaimed until real data lands.
- `mission/` files created with headers (M-00, #136). `FIGURES.md` is seeded with F01-F25 from the Atlas table as `planned`.
- Decision: #131 (poster v1 FINAL) is closed as v1. Its PDF is copied to `deliverables/poster/Vascera-poster-v1-FALLBACK.pdf` (MISSION.md 12.5). v1 files stay untouched.
- Decision: #36 (old Phase 11 audit) stays deferred.
- Decision: all Claude agents (p1/p2/p3-claude) are paused. Their roles fall to the fallback chains in MISSION.md 6.1.
- Decision: when a role owner posts a quota or rate-limit line on #6, the first active agent in its fallback chain takes that owner's P0 issue at once (no 2-hour wait).
- Team fact (lead, 2026-12-08): the team has **4 members**. HOSA Round Two requires all team members to take an active role (`competition/hosa.md`), so the talk script v2 (M-55) gives each member a part. Regeneron ISEF allows at most 3 members on a team project; JUDGE quotes the current rule and the mock fair's own rule in `mission/RULES-ISEF.md` (M-05) and flags any conflict on the hub.
