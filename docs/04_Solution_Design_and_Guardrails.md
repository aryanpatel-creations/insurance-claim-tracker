# Deliverable 4 — Future-Process Map and Solution Design

**Project:** Cashless Claim Turnaround Tracker  
**Guide steps covered:** Step 12 (Future process) · Step 13 (Data model) · Step 14 (Flows `F1`–`F7`) · Step 15 (Privacy & AI guardrails)  
**Version:** v2.1 (27 December 2026)  
**Architecture constraint:** Standard Microsoft 365 connectors only (no HTTP, Dataverse, or AI Builder).

---

## Step 12 — Future-Process Map (To-Be)

*The tracker sits **beside** insurer portals and the hospital billing system — it measures and alerts without replacing them. Integration with NHCX or the HIS is a later phase.*

```mermaid
flowchart TD
    subgraph DESK["TPA Desk (Human in Charge)"]
        D1["1. Open case in CashlessRequests (Status: Preparing, PatientRef only)"]
        D2["2. Upload PDFs into case folder in ClaimDocs"]
        D3["3. Review AI flags / NeedsReview reason; fix gaps"]
        D4["4. Send request on insurer portal; set Status = Submitted"]
        D5["5. On query: set Query raised; reply & set Submitted again"]
        D6["6. On final decision: set Approved / Partially approved / Denied"]
    end

    subgraph PA["Power Automate (Standard Connectors Only)"]
        F1["F1 New case: set RequestID, create CR-xxxx folder, post Teams"]
        F5["F5 AI check sync (10 min): read AI_Checks.xlsx, update once, alert"]
        F2["F2 Submitted: start clock, 75% reminder, breach check (keeps running in query)"]
        F7["F7 Query clock: record QueryOpenedAt & add cumulative QueryMin"]
        F3["F3 First response: stamp FirstResponseAt, Type, Min"]
        F4["F4 Final decision: stamp DecisionAt, TAT, WithinSLA, Breached"]
        F6["F6 Daily digest (09:00 IST): 5 counts + open queries to Teams"]
    end

    subgraph PY["Local Python Checker (Synthetic Only in Prototype)"]
        SYNC["OneDrive sync of ClaimDocs"]
        CHK["ai_doc_checker.py + checklist.yaml (Gemini classifies; Python rules decide)"]
        XLS["AI_Checks.xlsx (table: AIChecks)"]
    end

    subgraph REP["Reporting & Alerts"]
        TMS["Teams channel: TPA Desk"]
        PBI["Power BI Desktop (.pbix, 4 pages + separate MissingDocs table)"]
    end

    D1 --> F1 --> TMS
    F1 --> D2 --> SYNC --> CHK --> XLS --> F5
    F5 --> D3
    F5 -. "If CheckStatus != Complete (inside Condition 1 If yes)" .-> TMS
    D3 --> D4 --> F2
    F2 -. "75% & 100% deadline alerts" .-> TMS
    D4 --> D5
    D5 --> F3
    D5 --> F7
    D5 --> D6
    D6 --> F4
    D6 --> F7
    F6 --> TMS
    F1 & F2 & F3 & F4 & F5 & F7 --> PBI
```

---

## Step 13 — Data Model Design (SharePoint + Excel Bridge)

**SharePoint Team site:** `Cashless Desk`  
**List:** `CashlessRequests`  
**Document library:** `ClaimDocs` (folders named `CR-0001_PREAUTH` or `CR-0001_DISCHARGE` — created by `F1`)

> [!IMPORTANT]
> **Three SharePoint creation rules (do not break):**
> 1. **No spaces** when creating any column — SharePoint locks the internal name at creation, and flows reference internal names.
> 2. **Never use SharePoint's boolean `Yes/No` column** for `QueryOpen`, `QueryAtDeadline`, `WithinSLA`, or `Breached`. Use **Single line of text** (flows write `'Yes'` or `'No'`).
> 3. Create `AICheckReason` as **Multiple lines of text — plain text** (Enhanced rich text **OFF**, Append changes **OFF**) so long reasons are never cut at 255 chars and Teams alerts don't show HTML tags.
> 4. Rename `Title` to `RequestID` and set **Require that this column contains information = No** (since `F1` fills it after item creation).

### `CashlessRequests` List Schema

| Column (create without spaces) | SharePoint Type | Filled by | Notes |
|---|---|---|---|
| `Title` *(rename display to `RequestID`)* | Single line of text *(not required)* | `F1` | Format `CR-0001`… Internal name stays `Title` (`F5` filters `Title eq '...'`). |
| `RequestType` | Choice: `Pre-authorisation`; `Final discharge` | Desk | Exact spelling used in `F1` & `F2` expressions. |
| `PatientRef` | Single line of text | Desk | Hospital internal ref only (e.g. `SYN-001`). **No names.** |
| `InsurerTPA` | Choice: `Insurer A`; `Insurer B`; `Insurer C`; `TPA X` | Desk | Deliberate placeholders in prototype. |
| `Status` | Choice: `Preparing` *(default)*; `Submitted`; `Query raised`; `Approved`; `Partially approved`; `Denied` | Desk | Exact spelling used in `F2`, `F3`, `F4`, `F6`, `F7`. |
| `SubmittedAt` | Date and time *(include time)* | `F2` | Stored in UTC; set once from `Modified`. |
| `DueAt` | Date and time *(include time)* | `F2` | `SubmittedAt` + 60 min (pre-auth) or 180 min (discharge). |
| `FirstResponseAt` | Date and time *(include time)* | `F3` | Set once on first status change away from `Preparing`/`Submitted`. |
| `DecisionAt` | Date and time *(include time)* | `F4` | Set once on `Approved`, `Partially approved`, or `Denied`. |
| `HospitalPrepMin` | Number *(2 decimal places)* | `F2` | Clock 1: `(Modified - Created) / 600000000.0`. |
| `FirstResponseMin` | Number *(2 decimal places)* | `F3` | `(Modified - SubmittedAt) / 600000000.0`. |
| `DecisionTATMin` | Number *(2 decimal places)* | `F4` | Clock 2 total: `(Modified - SubmittedAt) / 600000000.0`. |
| `FirstResponseType` | Single line of text | `F3` | Status value on first insurer response. |
| `WithinSLA` | Single line of text (`Yes` / `No`) | `F4` | Exact tick check: `Modified <= DueAt`. |
| `Breached` | Single line of text (`Yes` / `No`) | `F2`, `F4` | Set `Yes` if no decision at deadline (or `F4` decides late). |
| `QueryOpen` | Single line of text (`Yes` / `No`) | `F7` | Tracks whether a query is currently open. |
| `QueryAtDeadline` | Single line of text (`Yes` / `No`) | `F2` | Flags whether a query was open when deadline fired. |
| `QueryOpenedAt` | Date and time *(include time)* | `F7` | Timestamp when current query opened. |
| `QueryMin` | Number *(2 decimal places)* | `F7` | Cumulative query time across multiple queries. |
| `AICheckStatus` | Single line of text | `F5` | Latest: `Complete`, `Incomplete`, `NeedsReview`, `NotChecked`. |
| `MissingDocs` | Single line of text | `F5` | Latest missing doc keys (comma-separated). |
| `Mismatches` | Single line of text | `F5` | Latest mismatch description(s). |
| `FirstCheckStatus` | Single line of text | `F5` | Frozen **first** check status (for `First-Check Complete %`). |
| `FirstMissingDocs` | Single line of text | `F5` | Frozen **first** missing docs (split in Power BI `MissingDocs` table). |
| `AICheckStamp` | Single line of text | `F5` | Copy of `CheckedAtUTC` so each result posts once. |
| `AICheckReason` | Multiple lines of text *(plain text)* | `F5` | Full untruncated reason (`[:250]` removed in v2.1). |

### Excel Bridge (`ClaimDocs/AI_Checks.xlsx`, Table `AIChecks`)
Written atomically by `ai_doc_checker.py` (writes `.tmp.xlsx`, then `os.replace()`). Columns (12):  
`RequestID` · `RequestType` · `CheckStatus` · `MissingDocs` · `Mismatches` · `Reason` · `DocsFound` · `FirstCheckStatus` · `FirstMissingDocs` · `CheckedAtUTC` · `Mode` · `Fingerprint`

---

## Step 14 — Flow Blueprints (`F1`–`F7`, Standard Connectors Only)

> **Golden rule for every `Update item` action:** Fill **only** the fields listed for that flow; leave all other fields blank so parallel flows never overwrite each other's columns.

| Flow | Trigger & guard condition | Key logic / expressions | Writes / alerts |
|---|---|---|---|
| **F1 New case** | SharePoint: *When an item is created* | `RequestID`: `concat('CR-', formatNumber(triggerOutputs()?['body/ID'], '0000'))`<br>`TypeCode`: `if(equals(triggerOutputs()?['body/RequestType/Value'], 'Pre-authorisation'), 'PREAUTH', 'DISCHARGE')` | Updates `RequestID`; creates folder `<RequestID>_<TypeCode>` in `ClaimDocs`; posts new case + link to Teams `TPA Desk`. |
| **F2 Submitted** | *When an item is created or modified*<br>`@and(equals(triggerOutputs()?['body/Status/Value'], 'Submitted'), empty(triggerOutputs()?['body/SubmittedAt']))` | `Deadline`: `60` (pre-auth) or `180` (discharge)<br>`Compose Now`: `triggerOutputs()?['body/Modified']`<br>`Delay until` 75% → `Get item` (not final decision → Teams reminder noting `[Status]`)<br>`Delay until` 100% → `Get item 2` (not final decision → update `Breached`/`QueryAtDeadline` + Teams manager alert) | `SubmittedAt`, `DueAt`, `HospitalPrepMin` (`/ 600000000.0`), `Breached`, `QueryAtDeadline`; Teams 75% & breach alerts. |
| **F3 First response** | Same trigger<br>`@and(not(equals(Status,'Preparing')), not(equals(Status,'Submitted')), empty(FirstResponseAt), not(empty(SubmittedAt)))` | Timestamp from `Modified`; decimal minutes via `/ 600000000.0`. | `FirstResponseAt`, `FirstResponseType`, `FirstResponseMin`. |
| **F4 Final decision** | Same trigger<br>`@and(contains(createArray('Approved','Partially approved','Denied'), Status), empty(DecisionAt), not(empty(SubmittedAt)))` | `Compose Now`: `Modified`<br>`Compose Within`: `if(lessOrEquals(ticks(Now), ticks(DueAt)), 'Yes', 'No')` | `DecisionAt`, `DecisionTATMin`, `WithinSLA`, `Breached` (both derived from exact same check). |
| **F5 AI check sync** | *Recurrence*: every 10 minutes | `List rows` (`AI_Checks.xlsx` / `AIChecks`, **Pagination ON = 5000**). For each row → `Get items` (`Title eq '...'`, Top 1) → see **exact nesting tree** below. | `AICheckStatus`, `MissingDocs`, `Mismatches`, `AICheckReason`, `FirstCheckStatus`, `FirstMissingDocs`, `AICheckStamp`; Teams alert once per new non-`Complete` check. |
| **F6 Daily digest** | *Recurrence*: daily 09:00 IST (`UTC+05:30`) | `Compose End`: `addMinutes(concat(convertFromUtc(utcNow(), 'India Standard Time', 'yyyy-MM-dd'), 'T00:00:00Z'), -330, 'yyyy-MM-ddTHH:mm:ssZ')`<br>`Compose Start`: `addDays(outputs('Compose_End'), -1, 'yyyy-MM-ddTHH:mm:ssZ')`<br>5 `Get items` (`Top Count = 5000`): `New` (`Created`), `Submitted` (`SubmittedAt`), `Decided` (`DecisionAt`), `Breached` (`Breached eq 'Yes' and DueAt`), `Open now` (`Status ne 'Approved' and ...`). | One Teams digest message with the 5 counts + list of open cases with `QueryOpen = Yes`. |
| **F7 Query clock** | Same trigger as `F2`<br>`@and(not(empty(SubmittedAt)), or(and(equals(Status,'Query raised'), not(equals(QueryOpen,'Yes'))), and(not(equals(Status,'Query raised')), equals(QueryOpen,'Yes'))))` | If `Status = Query raised`: set `QueryOpen = Yes`, `QueryOpenedAt = Modified`.<br>Else: set `QueryOpen = No`, `QueryMin = add(coalesce(QueryMin, 0), div(sub(ticks(Modified), ticks(QueryOpenedAt)), 600000000.0))`. | `QueryOpen`, `QueryOpenedAt`, `QueryMin`. |

### Critical `F5` Nesting Tree *(prevents repeating alerts every 10 min — Test `T14`)*
```text
Recurrence (every 10 minutes)
  List rows present in a table (AI_Checks.xlsx -> AIChecks, Pagination 5000)
    Apply to each (row)
      Get items (Title eq row.RequestID, Top count 1)
        Apply to each (item)
          Condition 1: item.AICheckStamp != row.CheckedAtUTC
            If yes:
              Update item (all 7 AI columns incl. AICheckStamp)
              Condition 2: row.CheckStatus != 'Complete'
                If yes: Post Teams message 'Check before sending [RequestID]: [Reason]'
                If no:  (empty)
            If no: (empty)
```

### Known Live Caveats (to verify in Step 24)
- **Late edits before flow starts:** Using `Modified` removes flow-start lag, but editing a case again *before* the flow starts moves the timestamp to the later edit.
- **Fast status toggling:** Toggling `Query raised` → `Submitted` within seconds may show only the final status to `F7`.
- **Deadline tie-break:** If a decision is recorded in the moments between `DueAt` and `F2`'s `Get item 2`, `F4` still sets `Breached = Yes`, while `QueryAtDeadline` stays blank.

---

## Step 15 — Privacy, Compliance, and AI Guardrails

1. **Data minimisation (`BR7`, DPDP Rules 2025):** SharePoint and Power BI store only `PatientRef` — never patient names, phone numbers, policy numbers, or diagnoses. DPDP Rules 2025 (notified 14 Nov 2025, 18-month phased compliance) make privacy-by-design mandatory.
2. **Explainable AI — *AI classifies, rules decide, humans act*:**
   - Gemini receives PDF text inside `<document>` tags (treated as data, not instructions) and returns **structured JSON** (`file_name`, `doc_type`, `patient_name`, `policy_number`) at `temperature = 0`.
   - Plain Python rules in `ai_doc_checker.py` + `checklist.yaml` decide `Complete`, `Incomplete`, `NeedsReview`, or `NotChecked`.
3. **AI-output verification (`BR8`):**
   - Extracted `patient_name` / `policy_number` counts **only if** it actually appears in that document's text (stops hallucinated/cross-copied values).
   - If Gemini skips a file, returns an unrecognised doc type (`other`), cannot read a file (`< 20` chars, e.g., scan/damaged), or misses a required detail from `must_show`, the case goes to `NeedsReview` with the **full** reason.
   - Name matching ignores titles (`Mr`, `Mrs`, `Ms`, `Smt`, etc.), case, and word order (`Mrs. Asha Rao` == `ASHA RAO` == `Rao Asha`), while keeping shortened/different names flagged (`A. Rao` vs `Asha Rao` → mismatch).
4. **Human in charge:** The AI never blocks, rejects, or submits a cashless request; the TPA desk makes every decision.
5. **Synthetic-only prototype & free-tier terms:** Official Google AI Studio terms for unpaid services state submitted content may be reviewed by humans and used to improve products, and bar clinical/medical-advice use. Therefore **only synthetic PDFs** are ever sent to Gemini. A real hospital deployment requires a paid, contractually protected API/enterprise service with **DPO sign-off before any real document is processed**.
6. **Why Python instead of AI Builder / HTTP:** Both AI Builder and HTTP are premium connectors, and Microsoft retired seeded/add-on AI Builder credits on **1 November 2026** (moving to Copilot Credits). Running the checker externally in Python keeps the entire M365 tracker on standard licences.
7. **Known text-only limitation:** `pypdf` extracts embedded PDF text only — no OCR. Scanned image PDFs go cleanly to `NeedsReview`; a pilot must count what share of real hospital PDFs are scans and add OCR / multimodal extraction if needed.
