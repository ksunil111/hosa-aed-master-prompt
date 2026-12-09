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
| Layout direction | not chosen yet (M-03 vote) |
| Design tokens | not started (M-01) |
| PREREG | not frozen (M-20; tag `ml-prereg-v1` by 2026-12-14) |
| Bench predictions | not tagged (M-16; tag `bench-predictions-v1` before any external-coil data) |
| External-coil bench data | none yet (M-70 activates when CSVs land in `inputs/`) |
| Reconciliation table (MISSION.md 3.9) | open; INTEGRITY mirrors it here (M-06) |
| HOSA poster v1 | frozen as the fallback: `deliverables/poster/Vascera-poster-v1-FALLBACK.pdf` |

## Log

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
