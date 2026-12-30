# Cashless Claim Turnaround Tracker

**A hospital TPA-desk prototype built on standard Microsoft 365 tools, Python, Gemini API, and Power BI — separating hospital-controlled preparation time from insurer decision time.**

> **Portfolio honesty:** This is a **prototype tested end-to-end on 32 synthetic cases**, with a **formula-only value model ready for client data**. No real patient documents, names, diagnoses, interviews, baselines, or invented savings are included.

---

## Business Problem & Key Insight

Insured patients wait too long at discharge, and cashless requests are often queried by insurers/TPAs for missing or inconsistent paperwork. Under IRDAI's Master Circular (`IRDAI/HLT/CIR/PRO/84/5/2024`, 29 May 2024), insurers have **60 minutes** for pre-authorisation and **180 minutes** for final discharge authorisation — and delays past 3 hours shift extra hospital charges to the insurer's shareholders' fund.

**The key insight:** Measuring total discharge turnaround hides who controls the wait. This tracker splits it cleanly into **two clocks** (plus query rework time):

| Clock | Start → End | Controlled by | Benchmark / Rule |
|---|---|---|---|
| **Clock 1: Hospital preparation time** | Case opened (`Created`) → request sent (`SubmittedAt`) | **Hospital** | Internal target set by client |
| **Clock 2: Insurer decision time** | Request sent (`SubmittedAt`) → final decision (`DecisionAt`) | **Insurer / TPA** | **60 min** pre-auth · **180 min** discharge |
| **Tracked inside Clock 2: Query time** | `Query raised` → reply sent (`QueryMin`) | Shared rework loop | Clock keeps running during query *(project rule Option A)* |

---

## Architecture (Standard Microsoft 365 Licences Only)

*No HTTP connector, Dataverse, or AI Builder (Microsoft retired seeded/add-on AI Builder credits on 1 November 2026 in favour of Copilot Credits).*

- **SharePoint (`Cashless Desk`):**
  - `CashlessRequests` list (**26 columns**, internal `PatientRef` only — no names or diagnoses)
  - `ClaimDocs` document library (folders `CR-0001_PREAUTH` … `CR-0032_DISCHARGE`)
- **Power Automate (7 flows, all Standard connectors, 0 Flow checker errors):**
  - **`F1` New case:** Assigns `RequestID`, creates case folder in `ClaimDocs`, posts link to Teams
  - **`F2` Submitted:** Sets `SubmittedAt`, `DueAt` (+60/+180 min), `HospitalPrepMin`; sends 75% warning & deadline breach alert (keeps running during a query)
  - **`F3` First response:** Stamps `FirstResponseAt`, `FirstResponseType`, `FirstResponseMin`
  - **`F4` Final decision:** Stamps `DecisionAt`, `DecisionTATMin`, `WithinSLA`, `Breached` from the same deadline check
  - **`F5` AI check sync (every 10 min):** Reads `AI_Checks.xlsx` (`AIChecks` table, Pagination 5000), updates each new result once, alerts Teams on non-`Complete` checks
  - **`F6` Daily digest (09:00 IST):** Counts yesterday's events by each event's own date (IST→UTC `-330 min` window) + lists open queries
  - **`F7` Query clock:** Records `QueryOpenedAt` and sums cumulative `QueryMin` across multiple queries
- **Python + Gemini API checker (`Cashless_Tracker_Code_v2\`):**
  - **AI classifies, rules decide, humans act:** `gemini-3.5-flash-lite` (`temperature = 0`, structured JSON) only classifies documents and reads `patient_name` & `policy_number`. Plain Python rules (`ai_doc_checker.py` + `checklist.yaml`) verify extracted text actually exists in that PDF and assign `Complete`, `Incomplete`, `NeedsReview`, or `NotChecked`.
- **Microsoft Teams (`TPA Desk` channel):** New case links, 75% warnings, manager breach alerts, document-check alerts, and daily 09:00 IST digest.
- **Power BI Desktop (`.pbix` design — build guide included):** 4 pages (*Overview*, *Two clocks*, *Insurers*, *Documents*) using medians as headlines and a separate `MissingDocs` reference table to prevent double-counting.

---

## Measured Results (Real Live Runs — Zero Mock Accuracy Reported)

### 1. AI Document-Completeness Checker (`gemini` mode, `gemini-3.5-flash-lite`)
*Full output:* [`deliverables/evaluation_report.txt`](deliverables/evaluation_report.txt) · [`docs/06_AI_Checker_Accuracy_Report.md`](docs/06_AI_Checker_Accuracy_Report.md)

- **Cases scored:** **`32 of 32`** (`16 Pre-authorisation` + `16 Final discharge`: 12 clean, 4 of each fault)
- **Faulty cases wrongly marked `Complete`:** **`0 of 20`**
- **Status accuracy:** **`100.0% (32/32)`** (`12 Complete`, `4 Incomplete`, `16 NeedsReview`)
- **Per-problem Precision & Recall (`n = 4` each):** Missing document `100% (4/4)` · Patient name mismatch `100% (4/4)` · Policy number mismatch `100% (4/4)` · Unreadable file `100% (4/4)` · Name/policy number absent `100% (4/4)`
- **Offline regression tests:** `python -m pytest -q` → **`28 passed in 49.12s`**

> **Caveat:** Synthetic **text** PDFs only (`n = 4` per fault → one miss shifts a metric by 25 percentage points). Scanned image PDFs are **not** OCR-read yet — they route safely to `NeedsReview`. Real-world accuracy must be re-measured on real scans in a pilot with DPO sign-off and a paid contractual API.

### 2. End-to-End Live UAT (`T1`–`T18`)
*Full log:* [`deliverables/UAT_Log_T1_to_T18.xlsx`](deliverables/UAT_Log_T1_to_T18.xlsx)

- **`17 PASS · 0 FAIL · 1 PENDING`** (`T17`: Power BI `Requests = 32` check after `.pbix` build)
- **Verified live across all 7 flows (`F1`–`F7`):**
  - `F1`: `32/32` runs `Succeeded`, `0` failed
  - `F2`/`F3`/`F4`/`F7`: Decimal-minute precision verified live (`CR-0005` `2.33 min`; `CR-0008` `1.72 + 1.85 = 3.57 min`; `CR-0009` double-query `QueryMin = 3.22`; `CR-0013` breach `QueryAtDeadline = No`; `CR-0014` breach `QueryAtDeadline = Yes`, `WithinSLA = No`)
  - **`F5` real live bug caught & fixed (`T14`):** SharePoint reformatted ISO UTC `"2026-12-28T13:24:49Z"` stored in `AICheckStamp` as `"12/28/2026 13:24:49"`, causing string comparison to repeat 20 alerts every 10 minutes. Fixed by normalizing both sides in `Condition 1` with `formatDateTime(..., 'yyyy-MM-ddTHH:mm:ssZ')` — runtime dropped from **76s → 26s** with **0 duplicate alerts**.
  - `F6`: Real scheduled 09:00 IST digests verified on **29 Dec** (`New: 32 | Submitted: 5 | Decided: 4 | Breached: 2 | Open now: 28`) and **30 Dec** (`New: 0 | Submitted: 0 | Decided: 0 | Breached: 0 | Open now: 28`).

---

## Repository Structure

```text
├── Cashless_Tracker_Code_v2/         # Python checker, synthetic generator, evaluator & 28 tests
│   ├── ai_doc_checker.py
│   ├── make_synthetic_cases.py
│   ├── evaluate_checker.py
│   ├── checklist.yaml
│   ├── requirements.txt
│   ├── .env.example                  # Copy to .env locally (never commit .env!)
│   ├── CHANGES.md
│   └── tests/test_tracker.py
├── docs/                             # Consulting, BA, design, accuracy, pilot & Q&A docs
│   ├── 01_Client_Brief_and_Stakeholder_Map.md
│   ├── 02_Discovery_Process_and_Baseline.md
│   ├── 03_Requirements_Stories_and_Metrics.md
│   ├── 04_Solution_Design_and_Guardrails.md
│   ├── 06_AI_Checker_Accuracy_Report.md
│   ├── 07_Power_BI_Build_Guide.md
│   ├── 09_Pilot_and_Adoption_Plan.md
│   └── 11_Executive_Deck_and_Interview_Prep.md
├── deliverables/                     # Excel workbooks & saved Gemini evaluation outputs
│   ├── Baseline_Log_Template.xlsx
│   ├── Requirements_Traceability_Matrix.xlsx
│   ├── Value_Model_PhaseG.xlsx       # 13 blank inputs; 4 benefit types strictly separate
│   ├── UAT_Log_T1_to_T18.xlsx        # 17 PASS, 0 FAIL, 1 PENDING
│   ├── evaluation_report.txt
│   └── checker_evaluation.csv
├── PROGRESS.md
├── README.md
└── .gitignore
```

---

## Quick Start (Python Checker & Tests)

```powershell
cd Cashless_Tracker_Code_v2
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env      # add your own Gemini key locally; never commit .env
python -m pytest -q         # runs 28 offline regression tests (no key needed)

# Generate 32 synthetic cases locally and score in gemini mode
python make_synthetic_cases.py test_cases 32
python ai_doc_checker.py test_cases
python evaluate_checker.py test_cases
```

---

## Honesty & Privacy Notes

- **Discovery interviews:** `[INTERVIEWS NOT HELD]` — `docs/02_Discovery_Process_and_Baseline.md` holds a blank 7-question guide plus a clearly stamped AI-generated walkthrough grounded in published studies (never presented as real interviews).
- **Value model:** Keeps **revenue gained**, **revenue protected**, **cost/capacity**, and **working capital** strictly separate — never combined into one ROI total. Additional hospital charges from insurer delays beyond 3 hours are already borne by the insurer under IRDAI's circular and are excluded from hospital savings.
- **Data privacy:** Free-tier Gemini terms allow human review and product improvement, so **only synthetic documents** are used in this prototype. Production requires DPO approval and a paid, contractually protected service under DPDP Rules, 2025.
