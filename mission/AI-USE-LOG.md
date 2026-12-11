# mission/AI-USE-LOG.md - AI-use disclosure ledger

One line per merged PR, appended by the agent that wrote it (MISSION.md 5.8). Our mock ISEF recommends AI, so this log is the raw material for the "How we built Vascera with an AI research team" panel (F25, M-67) and for any disclosure line HOSA asks for.

| date | agent ID | tool | what was produced (code / figure / draft text / analysis) | file paths |
|---|---|---|---|---|
| 2026-12-08 | lead | Claude Code (lead's orchestrator session) | Wave 0 bootstrap: labels, hub #135, issue tree #136-#186, mission/ file headers, agent docs and control update | `mission/`, `AGENTS.md`, `HOSA-BRIEF.md`, `CLAUDE.md`, `scripts/team_control.py`, `control.json` |
| 2026-12-09 | p3-claude | Claude Code (Opus 5.5) | PR #195 (M-06): reconciliation table mirrored in STATE.md, NEEDS rows 20-23; questions R1-R10 drafted and posted on #52 (draft text, analysis) | `mission/STATE.md`, `deliverables/NEEDS-FROM-TEAM.md` |
| 2026-12-09 | p3-claude | Claude Code (Opus 5.5) | PR #202 (M-01 part 1): design tokens v0, matplotlib theme and figure helpers, style specimens, tests (code, figure) | `design/tokens.json`, `design/vascera_style.py`, `design/render_specimens.py`, `design/specimens/`, `tests/test_vascera_style.py` |
| 2026-12-09 | p3-claude | Claude Code (Opus 5.5) | PR #207: 2026-10-24 onboard hand-test rows copied from the team export into data/bench with a RUNS.md row and a provenance test (code, data move; no new data) | `data/bench/onboard/2026-10-24-onboard-hand-test-MEASURED.csv`, `data/bench/RUNS.md`, `tests/test_bench_onboard_csv.py` |
| 2026-12-09 | p1-codex | Codex | M-10 analytic coil field and vector-potential model | `research/ml/twin/coil.py`, `research/ml/twin/ASSUMPTIONS.md`, `tests/test_twin_coil.py` |
| 2026-12-09 | p1-codex | Codex | PR #215 (M-12): MODELED per-coil loss-sensitivity kernel, legacy-geometry comparison and cache (code, tests) | `research/ml/twin/sensitivity.py`, `research/ml/twin/ASSUMPTIONS.md`, `tests/test_twin_sensitivity.py`, `mission/STATE.md` |
| 2026-12-09 | p2-claude | Claude Code (Opus) | code: NUMBERS.json generator, schema validator, display-vs-value guard, CI staleness gate, 12 seed numbers (#196) | `scripts/build_numbers.py`, `tests/test_build_numbers.py`, `scripts/check.py`, `mission/NUMBERS.json` |
| 2026-12-09 | p2-claude | Claude Code (Opus) | draft text: ML pre-registration v0.2 (hypotheses, cohort, features, splits, statistics, failure rules), not frozen (#200) | `research/ml/PREREG.md` |
| 2026-12-09 | p2-claude | Claude Code (Opus) | code: evalkit statistics for the PREREG (Hanley-McNeil, bootstrap, Clopper-Pearson, conformal threshold, CUSUM with reset, KM median) + tests (#201) | `research/ml/models/evalkit.py`, `tests/test_ml_evalkit.py` |
| 2026-12-10 | p1-claude | Claude Code (Opus) | code: voxel back phantom (skin/fat/muscle/ribs/lungs/spine/aorta/heart), sub-sampled partial volumes, coil-weighted convergence test (#214) | `research/ml/twin/phantom.py`, `research/ml/twin/ASSUMPTIONS.md`, `tests/test_twin_phantom.py` |
| 2026-12-09 | p1-opencode | OpenCode (QA-1) | Registry QA: corrected `mission/FIGURES.md` `used-in` column to match MISSION.md 11.1 (F04/F12/F13 HOSA-critical rows) | `mission/FIGURES.md` |
| 2026-12-09 | p1-opencode | OpenCode (QA-1) | Provenance tests: pure `render()` in poster_numbers.py + pytest for POSTER-NUMBERS drift, shield range vs the 99.9% claim, and census tract sum | `research/analysis/poster_numbers.py`, `tests/test_number_provenance.py` |
| 2026-12-09 | p1-opencode | OpenCode (QA-1) | Gate fix + tests: check.py figure-name gate accepts the CONCEPT and PUBLIC DATA evidence classes (MISSION.md 5.1), with functional tests on the real check.py | `scripts/check.py`, `tests/test_check_data_labels.py` |
