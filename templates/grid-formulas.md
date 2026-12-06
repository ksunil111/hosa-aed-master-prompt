# Coverage Grid Setup (Google Sheets, step by step)

Source: PLAN.md Section 4.1. Owner: Mapping Lead. Build this on **test data first** (milestone M2, Dec 13). Check it against the expected results in Part B, then switch to the real census.

All coordinates in this file are made up.

---

## Part A. Setup

### Step 1. Import the census sheet

1. Create one Google Sheets file in the team Drive folder.
2. **File → Import → Upload** `templates/census-sheet-aeds.csv` → **Insert new sheet(s)**. Rename the sheet `AEDs`.
3. Do the same with `census-sheet-places.csv`, and rename that sheet `Places_checked`.
4. Delete the EXAMPLE rows before entering real data. For the test in Part B, replace them with the 3 test AEDs.

In `AEDs`, the columns are: G = Latitude, H = Longitude, P = Open_Tue_12PM, Q = Open_Tue_10PM.

### Step 2. Named ranges

**Data → Named ranges → Add a range**, four times. Start at row 2 so the header row is never used.

| Name | Range |
|---|---|
| `AED_LAT` | `AEDs!G2:G` |
| `AED_LON` | `AEDs!H2:H` |
| `AED_DAY` | `AEDs!P2:P` |
| `AED_NIGHT` | `AEDs!Q2:Q` |

### Step 3. Grid sheet and settings

Add a sheet named `Grid`. Type these headers in row 1: A `Point_ID`, B `Lat`, C `Lon`, D `Inside`, E `Dist_day_m`, F `Covered_day`, G `Dist_night_m`, H `Covered_night`.

Settings go in columns J and K:

| Cell | Label (column J) | Value (column K) |
|---|---|---|
| K1 | SW corner latitude | e.g., `28.1000` |
| K2 | SW corner longitude | e.g., `-82.4000` |
| K5 | NE corner latitude | e.g., `28.1090` |
| K6 | NE corner longitude | e.g., `-82.3899` |
| K3 | Rows of points | `=ROUNDUP((K5-K1)/0.000901)+1` |
| K4 | Columns of points | `=ROUNDUP((K6-K2)/0.00102)+1` |

The steps are 0.000901 degrees of latitude (100 m) and 0.00102 degrees of longitude (about 100 m at Tampa's latitude, about 28° N).

**Tip:** if a corner falls exactly on a multiple of the step, rounding can add one extra row or column. Move that corner inward by a small amount, about 0.0001.

### Step 4. Make the points

1. In **B2**, enter:
   ```
   =ARRAYFORMULA(SPLIT(FLATTEN(SEQUENCE(K3,1,K1,0.000901)&","&SEQUENCE(1,K4,K2,0.00102)),","))
   ```
2. Select columns B:C, **copy**, then **Edit → Paste special → Values only**. This freezes the points so they don't change later.
3. In **A2**, enter `1` and fill down a series (1, 2, 3, ...) to the last point. The number of points = K3 × K4.
4. **Inside (column D):**
   - Rectangular study area: type `1` in D2 and fill down to the last point.
   - Any other shape: import the Grid sheet into My Maps, then set `0` for points outside the boundary or in water.

### Step 5. Distance to the nearest accessible AED

In row 2, then fill each formula down to the last point:

- **E2** (meters to the nearest AED open at Tue 12 PM):
  ```
  =ARRAYFORMULA(IFERROR(MIN(FILTER(SQRT(((AED_LON-C2)*111000*COS(RADIANS(B2)))^2+((AED_LAT-B2)*111000)^2),AED_DAY=1)),99999))
  ```
- **F2:** `=IF(E2<=100,1,0)`
- **G2** (the same, at Tue 10 PM):
  ```
  =ARRAYFORMULA(IFERROR(MIN(FILTER(SQRT(((AED_LON-C2)*111000*COS(RADIANS(B2)))^2+((AED_LAT-B2)*111000)^2),AED_NIGHT=1)),99999))
  ```
- **H2:** `=IF(G2<=100,1,0)`

A distance of `99999` means no accessible AED exists at that hour.

### Step 6. Coverage numbers

Put these in a `Results` sheet. Format the first two cells as a percent.

| Result | Formula |
|---|---|
| Daytime coverage | `=AVERAGEIFS(Grid!F2:F,Grid!D2:D,1)` |
| Nighttime coverage | `=AVERAGEIFS(Grid!H2:H,Grid!D2:D,1)` |
| H1: day minus night (percentage points) | `=(B1-B2)*100` (if the two cells above are B1 and B2) |
| Covered area, day (sq mi) | `=COUNTIFS(Grid!F2:F,1,Grid!D2:D,1)*0.003861` |
| Covered area, night (sq mi) | `=COUNTIFS(Grid!H2:H,1,Grid!D2:D,1)*0.003861` |

**Places covered (PLAN.md Section 4.1, Step 4):** in `Places_checked`, columns A-F are already used. Put the four formulas in columns **H-K** instead: H = day distance, I = covered by day, J = night distance, K = covered at night. In the distance formulas, replace `C2` with `D2` (this sheet's longitude) and `B2` with `C2` (its latitude). Then count the 1s in I and K.

### Step 7. Sensitivity checks

Work in a copy of the whole file (**File → Make a copy**), so the real file never changes.

- **S1:** set `Open_Tue_10PM` to 0 for every AED with Cabinet = `code-locked (911)`. Read the new night coverage.
- **S2:** in a copy, change `<=100` to `<=200` in columns F and H.
- **S3:** set both Open columns to 0 for every AED with Hours_source = `unconfirmed`.
- **S4:** for every AED with Restricted_entry = `yes`, set each Open column to 1 if the site is open at that hour (from its Hours columns). Read the new day and night coverage.

### Step 8. Top-5 placement (step by step)

1. Make a copy of the whole file named `Scenario`.
2. In the copy, add a `Candidates` sheet with columns: A `Candidate`, B `Lat`, C `Lon`, D `Gain`.
3. **D2**, filled down:
   ```
   =SUMPRODUCT((Grid!D$2:D=1)*(Grid!H$2:H=0)*(SQRT(((Grid!C$2:C-C2)*111000*COS(RADIANS(B2)))^2+((Grid!B$2:B-B2)*111000)^2)<=100))
   ```
4. Choose the candidate with the largest gain. Add it as a new row in `AEDs` with `Open_Tue_12PM` = 1 and `Open_Tue_10PM` = 1 (a 24/7 AED). Delete it from `Candidates`. The gains recalculate on their own.
5. Repeat until 5 are chosen. Record the night coverage after each pick.
6. **Ties:** if two candidates have the same gain, pick the one with more public places within 100 m. Report the tie in Methods.

---

## Part B. Test case (do this first)

Settings: K1 = `28.1000`, K2 = `-82.4000`, K5 = `28.1090`, K6 = `-82.3899`.

Test AEDs (rows 2-4 of `AEDs`; only the columns used here matter):

| AED_ID | Latitude (G) | Longitude (H) | Open_Tue_12PM (P) | Open_Tue_10PM (Q) |
|---|---|---|---|---|
| T01 | 28.1045 | -82.3949 | 1 | 1 |
| T02 | 28.1020 | -82.3980 | 1 | 0 |
| T03 | 28.1075 | -82.3915 | 1 | 0 |

**Expected results.** If any number differs, check the named ranges and that the grid was pasted as values.

| Check | Expected |
|---|---|
| K3, K4 | 11, 11 (121 points) |
| First point (row 2) | Lat 28.1, Lon -82.4 |
| Last point (row 122) | Lat 28.10901, Lon -82.3898 |
| E2 (day distance, point 1) | about 296.0 m (nearest open AED: T02) |
| G2 (night distance, point 1) | about 706.3 m (only T01 is open at night) |
| Points covered by day | 11: Point_IDs 24, 25, 36, 50, 60, 61, 62, 97, 98, 108, 109 |
| Points covered at night | 4: Point_IDs 50, 60, 61, 62 |
| Daytime coverage | 9.1% (11 / 121) |
| Nighttime coverage | 3.3% (4 / 121) |
| H1 difference | 5.8 percentage points |
| Covered area, day / night | 0.0425 / 0.0154 sq mi |

**Top-5 test (Step 8), using two test candidates:**

| Candidate | Lat | Lon | Expected gain |
|---|---|---|---|
| X1 | 28.1020 | -82.3980 | 3 |
| X2 | 28.1075 | -82.3915 | 4 |

Pick X2 first. After adding X2 as a 24/7 AED, night coverage should be **6.6% (8 / 121)**.

When every check matches, delete the test AEDs and enter the real census.
