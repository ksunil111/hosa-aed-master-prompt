# mission/CLAIMS.md - every claim on any deliverable

One row per sentence-level claim on the HOSA poster, the ISEF board, paper, slides or talk (MISSION.md sections 5 and 7). Rows are append-only; update only the status of your own row. INTEGRITY (p3-copilot, or its fallback chain in MISSION.md 6.1) is the verifier.

- **id:** `C-HOSA-001`, `C-ISEF-001`, ...
- **evidence:** the `mission/NUMBERS.json` id, data file or script that supports the claim.
- **label:** MEASURED, SIMULATED, MODELED, PUBLIC DATA, PROJECTED or CONCEPT (MISSION.md 5.1).
- **source:** citation key verified with `scripts/research.py pmid|doi`, or the script path.
- **status:** `DRAFT` -> `VERIFIED` (INTEGRITY) or `REJECTED` (with the reason). Only VERIFIED claims may appear on a frozen deliverable.

| id | text | evidence | label | source | verifier | status |
|---|---|---|---|---|---|---|
