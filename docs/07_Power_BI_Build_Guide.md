# Deliverable 7 — Power BI Dashboard Copy-Paste Build Guide (Step 23)

**Project:** Cashless Claim Turnaround Tracker  
**Output file to save:** `deliverables\Cashless_Claim_Tracker_Dashboard.pbix`  
**Version:** v2.1 (28 December 2026)  
**Estimated time:** ~15–20 minutes in Power BI Desktop (sign in with your college M365 ID)

---

## 1. Connect to SharePoint Online List

1. Open **Power BI Desktop**.
2. **Home → Get data → More → Online Services → SharePoint Online list → Connect**.
3. **Site URL:** `https://upesstd.sharepoint.com/sites/CashlessDesk`
4. **Implementation:** **`2.0`** *(important — gives clean column names and values)*.
5. Sign in with your **Organizational account** (college ID) if prompted.
6. Check **`CashlessRequests`** → click **Transform Data** *(opens Power Query Editor)*.

---

## 2. Power Query Transformations (`CashlessRequests`)

1. **Keep only the model columns:** `ID`, `Title` *(rename to `RequestID`)*, `RequestType`, `PatientRef`, `InsurerTPA`, `Status`, `Created`, `SubmittedAt`, `DueAt`, `FirstResponseAt`, `DecisionAt`, `QueryOpenedAt`, `HospitalPrepMin`, `FirstResponseMin`, `DecisionTATMin`, `QueryMin`, `FirstResponseType`, `WithinSLA`, `Breached`, `QueryOpen`, `QueryAtDeadline`, `AICheckStatus`, `MissingDocs`, `Mismatches`, `FirstCheckStatus`, `FirstMissingDocs`, `AICheckStamp`, `AICheckReason`.
2. **Data types:**
   - Date/Time columns (`Created`, `SubmittedAt`, `DueAt`, `FirstResponseAt`, `DecisionAt`, `QueryOpenedAt`): **Date/Time** *(remove timezone if needed so arithmetic works)*.
   - Duration columns (`HospitalPrepMin`, `FirstResponseMin`, `DecisionTATMin`, `QueryMin`): **Decimal Number**.
3. **Add IST display columns** *(SharePoint arrives in UTC)* — **Add Column → Custom Column** for each:
   - `CreatedIST` = `[Created] + #duration(0,5,30,0)`
   - `SubmittedAtIST` = `[SubmittedAt] + #duration(0,5,30,0)`
   - `DueAtIST` = `[DueAt] + #duration(0,5,30,0)`
   - `FirstResponseAtIST` = `[FirstResponseAt] + #duration(0,5,30,0)`
   - `DecisionAtIST` = `[DecisionAt] + #duration(0,5,30,0)`
   *(Set each new column to **Date/Time**.)*

---

## 3. Separate `MissingDocs` Table *(prevents double-counting!)*

> [!IMPORTANT]
> **Never split `FirstMissingDocs` into rows on the main `CashlessRequests` table!** A case with two missing documents would become two rows and double-count `Requests`, `Breaches`, and `SLA Compliance %`.

1. In Power Query's **Queries** pane (left side), **right-click `CashlessRequests` → Reference** (rename new query to **`MissingDocs`**).
2. **Keep columns:** ONLY **`ID`** and **`FirstMissingDocs`**.
3. **Filter `FirstMissingDocs`:** Uncheck **`(null)`** AND uncheck **empty text `""`** *(critical catch — `Remove Blank Rows` alone misses empty strings `""`!)*.
4. **Split Column → By Delimiter → Comma** → click **Advanced options → Split into: Rows**.
5. **Transform → Format → Trim** (on `FirstMissingDocs`) and remove any leftover `null`/empty rows.
6. Click **Home → Close & Apply**.

---

## 4. Model View Relationships + Date Table

1. **Model view:** Drag **`MissingDocs[ID]`** → **`CashlessRequests[ID]`**.
   - Cardinality: **Many to one (`*:1`)** | Cross filter direction: **Single**.
2. **Modeling → New table** (`Date` table):
   ```dax
   Date =
   ADDCOLUMNS (
       CALENDAR ( DATE ( 2026, 12, 1 ), DATE ( 2027, 12, 31 ) ),
       "Year", YEAR ( [Date] ),
       "Month", FORMAT ( [Date], "MMM YYYY" ),
       "Week Start", [Date] - WEEKDAY ( [Date], 2 ) + 1,
       "Week Label", "Wk " & FORMAT ( [Date] - WEEKDAY ( [Date], 2 ) + 1, "dd MMM" )
   )
   ```
   *(Mark as Date table on `Date[Date]`; link `Date[Date]` (one) → `CashlessRequests[CreatedIST]` date-only column (many), e.g., add calculated column `CreatedDate = INT ( CashlessRequests[CreatedIST] )`.)*

---

## 5. Copy-Paste DAX Measures *(all 10 v2.1 measures)*

Create a blank measure table (`_Measures`) or add to `CashlessRequests`:

```dax
Requests = COUNTROWS ( CashlessRequests )

Decided = CALCULATE ( [Requests], NOT ISBLANK ( CashlessRequests[DecisionAt] ) )

SLA Compliance % =
DIVIDE ( CALCULATE ( [Requests], CashlessRequests[WithinSLA] = "Yes" ), [Decided] )

Median Insurer Decision (min) = MEDIAN ( CashlessRequests[DecisionTATMin] )

Median Insurer-Held (min) =
MEDIANX (
    FILTER ( CashlessRequests, NOT ISBLANK ( CashlessRequests[DecisionTATMin] ) ),
    CashlessRequests[DecisionTATMin] - COALESCE ( CashlessRequests[QueryMin], 0 )
)

Median Query Time (min) = MEDIAN ( CashlessRequests[QueryMin] )

Median Hospital Prep (min) = MEDIAN ( CashlessRequests[HospitalPrepMin] )

First-Response Query Rate % =
DIVIDE (
    CALCULATE ( [Requests], CashlessRequests[FirstResponseType] = "Query raised" ),
    CALCULATE ( [Requests], NOT ISBLANK ( CashlessRequests[FirstResponseAt] ) )
)

First-Check Complete % =
DIVIDE (
    CALCULATE ( [Requests], CashlessRequests[FirstCheckStatus] = "Complete" ),
    CALCULATE (
        [Requests],
        CashlessRequests[FirstCheckStatus] IN { "Complete", "Incomplete", "NeedsReview" }
    )
)

Breaches = CALCULATE ( [Requests], CashlessRequests[Breached] = "Yes" )

Breaches With Query Open =
CALCULATE ( [Breaches], CashlessRequests[QueryAtDeadline] = "Yes" )

Missing Documents = COUNTROWS ( MissingDocs )
```

*(Formatting: `%` measures to `0.0%`; duration measures to **`0.0` (1 decimal place)**; count measures to whole numbers.)*

---

## 6. Four Dashboard Pages *(exact v2.1 layout)*

| Page | Tab name | Visuals to place | Important note |
|---|---|---|---|
| **1** | **Overview** | KPI Cards: `Requests`, `SLA Compliance %`, `Median Insurer Decision (min)`, `Median Hospital Prep (min)`, `Breaches` · Weekly trend line (`Week Start` axis) | **`T17 check`:** `Requests` card **must equal `32`** (same as SharePoint list — if higher, check `MissingDocs` split!). |
| **2** | **Two clocks** | **Clustered (side-by-side) column/bar chart** per week (`Week Label`): `Median Hospital Prep (min)`, `Median Insurer-Held (min)`, `Median Query Time (min)` — slicer/legend or small multiples by `RequestType` | **Do NOT stack medians!** Medians do not add up to the median total. Add subtitle: *"Median query time covers only cases that had a query."* |
| **3** | **Insurers** | Table by **`InsurerTPA`**: `Requests`, `SLA Compliance %`, `Median Insurer Decision (min)`, `First-Response Query Rate %`, `Breaches`, `Breaches With Query Open` | Notice placeholder labels (`Insurer A`, `Insurer B`, `Insurer C`, `TPA X`). |
| **4** | **Documents** | Card: `First-Check Complete %` · Bar chart: `Missing Documents` by `MissingDocs[FirstMissingDocs]` · Table: Current **`NeedsReview`** cases (`AICheckStatus = "NeedsReview"`) showing `RequestID`, `RequestType`, `AICheckReason` | Keep `AICheckReason` text wrap **ON** so full untruncated reasons show cleanly. |

## 7. Screenshots to Save *(for Deliverable 11 Executive Deck Slide 6)*
Save PNG screenshots of all 4 pages inside `deliverables\screenshots\` as:
- `pbi_page1_overview.png`
- `pbi_page2_two_clocks.png`
- `pbi_page3_insurers.png`
- `pbi_page4_documents.png`
