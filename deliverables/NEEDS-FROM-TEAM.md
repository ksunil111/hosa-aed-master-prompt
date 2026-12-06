# Needs from the team

Information the agents cannot find or must not guess. The team lead adds answers via the dashboard (Give the agents info).

| # | Needed | Why | Asked by | Status |
|---|---|---|---|---|
| 1 | MagPerf logbook export (all dated entries since Sept 2026) | Phase 8 timeline needs real dates (GOAL sec. 9) | setup | open |
| 2 | Notion "MagPerf - Research Plan" text | Phase 1-2: original question, tests A-D details | setup | open |
| 3 | Bench data with the external coil (CSV) | Only source of MEASURED results | setup | open |
| 4 | Parts list + board constants (f_CLKIN, sensor capacitor, RP range) | Physics model accuracy | setup | open |
| 5 | Which HOSA event (Research Poster?) and which STEM fair, with deadlines | Rubric + poster size | setup | open |
| 6 | LDC1101 register settings used: SENSOR_DIV, LHR_OFFSET, RCOUNT, RP_SET (RPMIN/RPMAX), RESP_TIME, and the board's tank capacitor value. Ideally the firmware source | LHR = 382,549 at 10 MHz CLKIN implies a coil frequency of about 0.9-1.8 MHz, not 10 MHz; signal size scales with f^2 (PROJECT-RECONSTRUCTION.md s.3) | p1-claude (#26) | open |
| 7 | Which LDC1101 conversions the firmware enables: RP+L, LHR, or both. Is ALT_CONFIG.LOPTIMAL set (if 1, Rp is invalid)? Is each CSV row the latest RP and latest LHR result, read together? (Datasheet 8.4.1: both can run at once, but they finish at different times.) | Decides whether rp_raw is valid and how far apart in time the two channels are sampled | p1-claude (#26) | open |
| 8 | Shield design: solid metal sheet or slotted, grounded or floating, and where it sits | A solid shield blocks the eddy signal; a slotted grounded one blocks only capacitive coupling (PR #25) | p1-claude (#26) | open |
| 9 | Measured inductance (or turns, diameter) of the board coil and the external coil, and the coil frequency with the external coil attached | External coil in parallel raises frequency 2.2-3.3x; must stay under the 10 MHz LDC1101 limit | p1-claude (#26) | open |
| 10 | Phantom geometry: which balloon or tube segment sits under the coil, where the Y-bypass clamp sits relative to it (upstream or downstream), and how coil distance is measured (to the vessel surface or center). A sketch or photo is enough | The sensor sees per-beat volume change, not flow. A segment upstream of the clamp still pulses, so "blocked" only stops the signal if the measured segment is downstream of the clamp. Distance to surface vs center changes the 3 cm signal about 5x (RESEARCH-QUESTION.md s.6, PR #25) | p1-claude (#27) | open |
| 11 | Dated prototype and bench-milestone record: assembly and test dates, hardware revisions, raw run identifiers, and outcomes | `deliverables/timeline/TIMELINE.md` can distinguish verified history from UNDOCUMENTED history only if dated team records are supplied | p3-copilot (#33) | open |
