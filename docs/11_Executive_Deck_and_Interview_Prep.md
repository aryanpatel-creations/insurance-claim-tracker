# Deliverable 11 — 8-Slide Executive Deck, CV Entry & Interview Prep

**Project:** Cashless Claim Turnaround Tracker  
**Version:** v2.1 (28 December 2026)  
**Portfolio framing:** *"A prototype tested end-to-end on 32 synthetic cases across live SharePoint, Power Automate (7 standard flows), Teams, and Gemini API, with a value model ready for client data."*

> [!IMPORTANT]
> **Honesty rules baked into this deck:**  
> - **No invented client baselines, interviews, or financial savings.** Pre-2024 published studies are labelled external context only.  
> - **Never report `mock` mode accuracy.** Quote only real **`gemini` mode (`100.0%, 32/32`)** with counts (`4/4`) and the synthetic-text/no-OCR caveat.  
> - **Never add** revenue gained, revenue protected, working capital, and staff cost into one ROI total.

---

## Part A — 8-Slide Executive Deck *(exact v2.1 action titles)*

### Slide 1 — The insurer has 1 hour and 3 hours; how long do we take before we even ask?
- **Visual:** Clean title banner + headline contrast: *Insurer clock (IRDAI May 2024): 60 min pre-auth / 180 min final discharge* vs *Hospital preparation clock: `[TO BE MEASURED]` in 2-week client baseline*.
- **Key message:** Insured patients wait too long at discharge, and queries stall approvals. Measuring only total wait hides what the hospital directly controls.
- **Speaker note:** Start with the COO's pain, not the tool. Mention this is a prototype tested end-to-end on 32 synthetic cases, ready for a 4-week pilot.

### Slide 2 — Cashless is the majority of claims (IRDAI 2024-25), so discharge speed is a revenue and reputation issue.
- **Visual:** 3 crisp KPI callouts (with exact source line on slide):
  - **58%** of claims by number (**66.35%** by amount) settled **cashless** *(IRDAI Annual Report 2024-25 — verify official PDF before final presentation)*
  - **69%** settled through **TPAs**; **3.26 crore** claims / **₹94,248 crore** paid *(2024-25)*
  - **8%** repudiated by number *(2024-25 press coverage)*; **11%** rejected / ~₹26,000 crore disallowed *(2023-24, Business Standard, 27 Dec 2024)*
- **External operational context *(pre-2024 — NOT client baseline)*:** Pune 2015 corporate-hospital study (*n* = 443; Shukla & Upadhyay, 2018): mean **390 min (±122)** discharge wait; `jhpr.ir` study flagged incomplete uploads as a delay/denial driver.
- **Regulatory note:** IRDAI Master Circular (`IRDAI/HLT/CIR/PRO/84/5/2024`, 29 May 2024): **1 hr** pre-auth, **3 hrs** final discharge; extra charges past 3 hrs borne by insurer's shareholders' fund.

### Slide 3 — Two clocks: what the hospital controls vs what the insurer controls (process map).
- **Visual:** Simplified diagram from [02_Discovery_Process_and_Baseline.md](02_Discovery_Process_and_Baseline.md) & [04_Solution_Design_and_Guardrails.md](04_Solution_Design_and_Guardrails.md):
  - **Clock 1 — Hospital preparation time:** Case opened → complete request sent *(hospital controls)*
  - **Clock 2 — Insurer decision time:** Request sent → final decision *(60/180 min rule)*
  - **Tracked inside Clock 2 — Query time (`QueryMin`):** Clock keeps running during a query *(project rule Option A — to agree in writing with sponsor)*; `QueryAtDeadline` flags whether a query was open at breach.

### Slide 4 — The solution: case register, document check, deadline alerts, dashboard; all on tools the hospital already owns.
- **Visual:** Architecture strip across 4 boxes:
  1. **SharePoint (`Cashless Desk`):** `CashlessRequests` (26 columns, `PatientRef` only) + `ClaimDocs` library
  2. **7 Power Automate flows (`F1`–`F7`, Standard connectors only — 0 errors):** Folder creation, clocks, 75% & breach alerts, query clock, AI sync (every 10 min), daily 09:00 IST digest *(no HTTP, Dataverse, or AI Builder — credits retired 1 Nov 2026)*
  3. **Python + Gemini API checker:** Classifies docs & extracts name/policy number; plain Python rules decide status
  4. **Teams (`TPA Desk`) + 4-page Power BI dashboard**
- **Live prototype proof:** `32/32` `F1` runs succeeded; `T1`, `T2`, `T5`, `T6`, `T7*`, `T8*`, `T10`, `T14*`, `T18` verified live *(incl. real `T14` `AICheckStamp` date-format bug caught & fixed — runtime dropped from 76s to 26s, 0 duplicate alerts!)*.

### Slide 5 — Can we trust the AI? Accuracy on 32 test cases, and why a human stays in charge.
- **Visual:** Confusion matrix + precision/recall table from [06_AI_Checker_Accuracy_Report.md](06_AI_Checker_Accuracy_Report.md):
  - **Faulty cases wrongly marked `Complete`:** **`0 of 20`** *(most serious error — shown first!)*
  - **Status accuracy (`gemini` mode, `gemini-3.5-flash-lite`):** **`100.0% (32/32)`** (`12 Complete`, `4 Incomplete`, `16 NeedsReview`)
  - **Per-problem Precision & Recall (`n = 4` each):** Missing doc **100% (4/4)** · Name mismatch **100% (4/4)** · Policy mismatch **100% (4/4)** · Unreadable scan **100% (4/4)** · Missing detail **100% (4/4)**
- **3 guardrails:** (1) AI only classifies & reads 2 fields — Python rules decide; (2) extracted values verified against actual document text; (3) synthetic-only free tier, human stays in charge.
- **Mandatory caveat:** *Synthetic text PDFs only (`n = 4` per fault → 1 miss = 25 pts). No OCR yet — scans go to `NeedsReview`. Must be re-measured on real scans in a pilot before relying on it.*

### Slide 6 — What the dashboard shows management (screenshots).
- **Visual:** 2×2 grid inserting Aryan's 4 screenshots from Power BI Desktop ([07_Power_BI_Build_Guide.md](07_Power_BI_Build_Guide.md)):
  - Top-left: **Page 1 — Overview** `[INSERT deliverables/screenshots/pbi_page1_overview.png]`
  - Top-right: **Page 2 — Two clocks** *(side-by-side medians, never stacked)* `[INSERT deliverables/screenshots/pbi_page2_two_clocks.png]`
  - Bottom-left: **Page 3 — Insurers** `[INSERT deliverables/screenshots/pbi_page3_insurers.png]`
  - Bottom-right: **Page 4 — Documents** *(separate `MissingDocs` table)* `[INSERT deliverables/screenshots/pbi_page4_documents.png]`
- **Caption:** *"Live prototype data shown from synthetic test runs (e.g., `CR-0005` 2.33 min direct approval, `CR-0008` 1.85 min query / 3.57 min decision). Not a real hospital baseline."*

### Slide 7 — The value model and what we'll measure in the pilot.
- **Visual:** 4 **separate** benefit boxes (from [Value_Model_PhaseG.xlsx](../deliverables/Value_Model_PhaseG.xlsx) — **NO combined total!**):
  1. **Revenue gained** *(bed capacity — ONLY if freed beds refill)*
  2. **Revenue protected** *(prevented document-related deductions)*
  3. **Cost / capacity** *(staff hours released)*
  4. **Working capital (NOT revenue)** *(cash-flow financing benefit)*
- **Status:** **13 blank client inputs** — formulas ready, zero assumed values.
- **Exclusion note:** Additional hospital charges from insurer delays beyond 3 hours are already borne by the insurer under the circular — **not** counted as hospital savings.

### Slide 8 — Decision asked: approve a 4-week pilot on one ward with these go/no-go criteria.
- **Ask:** Approve a **4-week pilot** on one ward/speciality after a **2-week manual baseline** *(no extra staff required)*.
- **Prerequisites before Day 1:** Written sponsor sign-off on query-clock rule · Share of real PDFs that are scans counted (add OCR if needed) · **DPO sign-off** before any real patient document touches AI (paid contractual API only).
- **Go / No-Go criteria:** `[TO BE AGREED WITH SPONSOR]` improvement in median `HospitalPrepMin` & first-response query rate vs baseline · **0 data-handling incidents** (hard gate) · pilot accuracy audit on real scans · desk willingness to keep using it.
- **Governance:** Weekly 15-minute review on Dashboard Page 1.

---

## Part B — Final CV Entry *(measured results only — replace `[Month Year]`)*

```text
Cashless Claim Turnaround Tracker - Hospital TPA Desk | Self-initiated | December 2026
Techno-functional consultant (BI & AI) · SharePoint, Power Automate, Power BI, Python, Gemini API
- Mapped the cashless discharge process into hospital-controlled vs insurer-controlled time
  against IRDAI's 1-hour and 3-hour authorisation rules (Master Circular, May 2024)
- Built a case register (26-column SharePoint list, ClaimDocs library, Teams alerts) and
  7 Power Automate flows with deadline alerts and query tracking on standard Microsoft 365
  licences (0 Flow checker errors; caught and fixed a SharePoint timestamp-format bug during UAT)
- Built an AI document-completeness checker (gemini-3.5-flash-lite + deterministic Python rules):
  100.0% status accuracy on 32 synthetic test cases (32/32), 0 of 20 faulty cases wrongly
  marked Complete (synthetic text PDFs only; re-measurement on real scans planned for pilot)
- Delivered BR1-BR8, RTM, 18-case UAT log (17/18 passed live, 0 failed; T17 Power BI pending), 4-page Power BI build guide,
  4-week pilot plan, and a client-ready Excel value model keeping 4 benefit types separate
```

---

## Part C — 9 Interview Questions (+ Real Bonus Bug Story!)

1. **Why measure two clocks instead of total discharge time?**  
   Total time mixes what the hospital controls (bill, discharge summary, sending a complete request) with what the insurer controls (60/180 min IRDAI rule). Separating `HospitalPrepMin` from `DecisionTATMin` (and `QueryMin`) tells the COO exactly what to fix internally instead of blaming insurers — and lets management compare insurers fairly.
2. **The insurer pays for delays beyond three hours. So why should the hospital care?**  
   Three reasons: (a) the 3-hour clock only starts **after** the hospital sends the request, so internal prep delays aren't covered; (b) occupied beds waiting on discharge block new admissions and hurt patient experience/NPS; (c) incomplete requests trigger queries and deductions (*revenue protected*), and we explicitly do **not** double-count the insurer-borne >3-hr charges as hospital savings.
3. **Why does the AI not decide completeness itself?**  
   *AI classifies, rules decide, humans act.* LLMs can hallucinate or drift; plain Python rules over `checklist.yaml` make every status (`Complete`, `Incomplete`, `NeedsReview`, `NotChecked`) **100% deterministic, auditable, and explainable** with an exact reason — and extracted values count only if they actually exist in that PDF's text.
4. **Your accuracy is on synthetic documents. How would you validate it on real scans?**  
   Start with DPO approval and a paid, contractually protected API (never free tier). First measure what % of real packets are scanned images; add OCR or multimodal PDF extraction if needed. Build a real labelled sample stratified by insurer and doc type (much larger than `n = 4` per fault), track **faulty cases wrongly marked `Complete`** first, and shadow-run alongside the desk before trusting flags.
5. **Why does your clock keep running during a query? What would change if it paused?**  
   Because IRDAI's circular sets 1-hr and 3-hr limits without defining query pauses, keeping the clock running (Option A) hides nothing: every late case is flagged `Breached = Yes`, while `QueryAtDeadline` and `QueryMin` split responsibility transparently. If a client chose to pause the clock, we'd need a written rule, a `ResubmittedAt`/adjusted-due-date field, and we'd risk silently masking stalled queries.
6. **An early version could mark a case `Complete` without reading a name. Why is that dangerous, and what stops it now?**  
   If an AI returns `null` for `patient_name` on one doc (e.g., an ID proof), a naive mismatch check compares only non-null names and sees zero conflict — silently passing a potential wrong-patient file! Now `checklist.yaml`'s `must_show` requires expected fields on each doc type, verifies extracted values appear in that document's text, and routes any missing/unverified detail to **`NeedsReview`** with the exact reason.
7. **Why SharePoint and not Dataverse? When would you switch?**  
   Standard Microsoft 365 plans include SharePoint, Teams, Excel Online, and standard Power Automate connectors with **zero extra licensing** (unlike Dataverse, HTTP, or AI Builder, whose included credits ended 1 Nov 2026). I would switch to Dataverse at high volume (approaching SharePoint's 5,000-item view threshold / delegation limits), complex relational tables, row-level security, or multi-hospital rollout.
8. **How does NHCX change this solution in two years?**  
   As hospitals and insurers exchange claims digitally via NHCX (standardised FHIR payloads), manual portal re-entry and scanned PDFs shrink. The tracker's **data model, two-clock metrics, query tracking, SLA dashboard, and governance** stay valuable — only the intake layer evolves from folder uploads / Python checker to structured NHCX API webhooks and pre-submission schema validation.
9. **What would make you recommend NOT scaling after the pilot?**  
   (1) No measurable improvement in median `HospitalPrepMin` or query rate vs the 2-week baseline; (2) real scans are too messy for OCR to add value; (3) any data-handling/privacy incident or loss of DPO sign-off; or (4) desk staff stop updating statuses in real time because of duplicate effort.
10. **Bonus — Tell me about a real bug you caught in live testing and fixed (`T14`)!**  
    During live UAT (`T14`), `F5 - AI check sync` repeated all 20 Teams alerts on every 10-minute run (`60` alerts across 3 runs). Inspecting the run payload showed Excel returned `CheckedAtUTC` as ISO `"2026-12-28T13:24:49Z"`, while SharePoint reformatted the stored text `AICheckStamp` as `"12/28/2026 13:24:49"`, so string comparison always returned `true`. Normalising both sides inside `Condition 1` with `formatDateTime(..., 'yyyy-MM-ddTHH:mm:ssZ')` (with an `empty(...)` guard) dropped runtime from **76s to 26s**, evaluated `false` across spot-checked cases, skipped `Update item`/Teams, and produced **0 duplicate alerts**!
