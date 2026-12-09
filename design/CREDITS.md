# design/CREDITS.md - every graphic asset and where it comes from

MISSION.md 7 and 10.6: every non-team graphic asset needs its source, licence and attribution text here. Team-made assets are listed too, so a judge can see that nothing was borrowed. Add one row per asset or asset family when it is added.

| Asset | Files | Source | Licence | Attribution needed |
|---|---|---|---|---|
| Wordmark (VASCERA + coil-spiral glyph) | `design/assets/wordmark-{noir,paper}.{png,svg}` | Original. Drawn in code by `design/brand_assets.py` (AI-assisted, see `mission/AI-USE-LOG.md`) | Team-owned | None |
| Pulse ribbon | `design/assets/pulse-ribbon-{noir,paper}.png` | Original. A made-up beat template drawn in code by `design/brand_assets.py`. It is not patient data, and it becomes a BIDMC-based template after M-13 | Team-owned | None |
| Line icons (bed, lung, coil, clock, alarm, dollar, map pin) | `design/assets/icon-*-{noir,paper}.{png,svg}` | Original. Geometric shapes drawn in code by `design/brand_assets.py` | Team-owned | None |

## Fonts (used, not redistributed)
Bahnschrift, Segoe UI and Consolas are Microsoft fonts that ship with Windows 10/11. We use them to render the poster, figures and PDFs. The font files are never committed. `design/vascera_style.py` writes the static Bahnschrift cuts to a cache folder outside the repo, and PDF export embeds only the glyphs it uses.
