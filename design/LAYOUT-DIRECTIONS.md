# M-03 layout directions (HOSA poster v2)

Owner: ART (p3-claude under the 2026-12-09 roster). Issue #139. Spec: MISSION.md 10.5, 12.4, 15.4.

Three low-fidelity directions on the same 48 x 36 in grid (12 columns, 1 in margins, 0.5 in gutters, 0.25 in baseline). Every box is a named shape that BUILD and QA already use (`sec:abstract`, `fig:F04`, `stat:problem`, ...). The figures are placeholder sketches and the body text is drawn as grey bars, so no preview shows a result.

- Boxes, checks and word capacity: `design/layouts.py` (one source; BUILD reads the chosen direction from `DIRECTIONS`).
- Previews (1600 px) and a contact sheet: `design/layouts/M03-*-CONCEPT.png`, drawn by `design/render_layouts.py`.
- Numbers for the vote (words each box holds, breathing space, hero share, image count): `design/layouts/REPORT.md`, generated. Rebuild everything with `python design/layouts.py`.

## The three directions

| | A Signal Noir | B Clinical Editorial | C Giant Hero |
|---|---|---|---|
| Idea | MISSION.md 12.4 blueprint: problem on the left, hero and results in the centre, meaning on the right | Journal page: four equal 3-column bands, hairline rules instead of panels, a full band for results | The hero is about 40% of the poster; result and community tiles orbit it |
| Theme drawn | noir (also drawn in paper) | paper | noir |
| Hero | centre, 6 columns | one band, 3 columns | 9 columns, most of the poster |
| HOSA images | F01, F04, F07, F12 (+F18 mini inside it), F13 | F01, F04, F07, F12, F13 | F01, F04, F07, F12 |
| Words it holds | every 12.3 target, with little room to spare | every 12.3 target, plus a results text box | the least text: shorter abstract and methods targets, no map |
| Breathing space (30% rule) | at the line at the target minimum | passes | fails while the hero box counts as filled |
| Main risk | the dark canvas (see below) | the smallest hero: least stopping power | thin methods, no community map |

## HOSA guideline facts that bear on the vote

From the 2026-27 Research Poster ILC Guidelines PDF (hosa.org, `.../2026/08/Research-Poster-26-27.pdf`, read 2026-12-09; quotes copied from the text layer):

- Page 3, item 10 (Printing): "Avoid using dark backgrounds and patterns to help with printing costs and to be more visually appealing. Instead, use high-contrast colors on muted backgrounds." Item 8 marks the font tips as "suggestions only and NOT required"; item 10 has no such mark. The noir theme is a dark background.
- Page 3, item 8a: "Use bold to provide emphasis, but avoid underlining and CAPITALS".

## Decisions already applied in all three (ART, no vote needed)

1. **Title in one line, subtitle in one line.** At 112 pt Bahnschrift Bold, one line of the 9-column title box holds about 47 characters, so none of the three MISSION.md 12.2 title options fits even in 2 lines. The previews use the STORY proposal (on #135): "Can a Mattress Pad Hear a Lung Lose Its Pulse?" (46 characters) plus a one-line 46 pt subtitle. This is not decided. M-52 picks the title, and the lead approves it. A 2-line title would add about 1.9 in to the masthead and push every column down.
2. **Headers in title case** with the mono index (`01  The Problem at Home`). Evidence chips keep their 1-2 word class names in capitals, so there are no all-caps runs longer than 2 words (item 8a).
3. **References and Acknowledgements headers are 48 pt** (the G03 floor). Other headers stay at 58 pt.
4. **Stat rows are two half-width tiles, 3.0 in tall, with numbers at 160 pt.** A tile fits about 4 characters at that size, so stat displays must be short (for example `900K`). A longer number needs a full-width tile.
5. **Image count follows the strictest reading** (MISSION.md 12.4): F01, F04, F12, F13, plus one of F06 or F07. F18 sits inside the F12 image, and F22 stays off the HOSA poster.
6. **Body line spacing is 1.2 x the point size** (MISSION.md 10.4 asks for 1.15-1.25). In PowerPoint terms, that is a line-spacing multiple of 0.90 for Segoe UI (its single line is 1.33 em), 1.00 for Bahnschrift and 1.03 for Consolas. BUILD must use the same spacing, or the word capacities here will not hold.

## Recommendation (ART)

Use **layout A in the paper theme** for the HOSA poster, and keep noir for the ISEF board and slides. A keeps the North Star structure (hero in the centre, reading order left to right) and holds every 12.3 word target. The paper theme follows the HOSA printing guideline above. If the lead keeps noir for HOSA, A is still the strongest layout, and the risk of the dark background is accepted on the record. B is the safe second choice: it has the most room and white space but the weakest hero.

## Vote (MISSION.md 15.4)

1. JUDGE (p1-opencode) and INTEGRITY (p3-copilot) score each direction independently, with the Visual Scorecard (Appendix B) and the HOSA Round One rubric. Scores go on #135. ART wrote these directions, so ART does not score them. One more non-author critic (for example p1-claude) is welcome.
2. The lead picks a layout (A, B or C) **and** a theme (noir or paper) on #135. If the lead has not answered within 12 hours of the scores, the highest total wins (MISSION.md 15.4), with the theme from the lead's answer to the open theme question on #135, or noir if there is none.
3. After the pick, ART records it in `mission/STATE.md`. BUILD builds `deliverables/poster/v2/` from that direction's boxes. Only refinements follow, with no layout re-debate.
