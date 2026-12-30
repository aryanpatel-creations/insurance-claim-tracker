# Deliverable 2 — Discovery Notes, Current-Process Map, and Baseline Plan

**Project:** Cashless Claim Turnaround Tracker  
**Guide steps covered:** Step 6 (Discovery interviews) · Step 7 (Current-process map with two clocks) · Step 8 (Baseline measurement plan)  
**Version:** v2.1 (27 December 2026)

> [!IMPORTANT]
> **Interview honesty status:** **`[INTERVIEWS NOT HELD — waiting for real interviewees]`**  
> No real hospital or TPA-desk interviews have been conducted yet. Section 6A is a ready-to-use blank interview guide. Section 6B is an **AI-generated, illustrative walkthrough** grounded only in published pre-2024 studies and IRDAI rules, created solely for learning and process-mapping practice. **Never present Section 6B as real interviews in the executive deck, CV, or an interview.**

---

## Step 6A — Blank 7-Question Interview Guide (`[INTERVIEWS NOT HELD]`)

Target: **3–5 real people** who have worked at a hospital TPA desk or in hospital billing. Record role and date only — **never record real patient names, policy numbers, or diagnoses**.

| # | Question (from v2.1 guide) | Interviewee 1 | Interviewee 2 | Interviewee 3 |
|---|---|---|---|---|
| — | *Role / years of experience / date* | `[TO BE HELD]` | `[TO BE HELD]` | `[TO BE HELD]` |
| 1 | Walk me through a cashless discharge from the doctor's discharge advice to the patient leaving. Where does it wait? | `[TO BE HELD]` | `[TO BE HELD]` | `[TO BE HELD]` |
| 2 | Which documents most often cause an insurer query? How do you find out a document is missing? | `[TO BE HELD]` | `[TO BE HELD]` | `[TO BE HELD]` |
| 3 | How do you track pending requests today (registers, email, insurer portals)? Who chases whom? | `[TO BE HELD]` | `[TO BE HELD]` | `[TO BE HELD]` |
| 4 | How do you know an insurer has missed the 1-hour or 3-hour timeline? What happens then? | `[TO BE HELD]` | `[TO BE HELD]` | `[TO BE HELD]` |
| 5 | When an insurer raises a query, do you treat the clock as running, paused, or restarted? Who decides? | `[TO BE HELD]` | `[TO BE HELD]` | `[TO BE HELD]` |
| 6 | Which documents show the policy number, and how are patient names written on each one? | `[TO BE HELD]` | `[TO BE HELD]` | `[TO BE HELD]` |
| 7 | What would you need on one screen to run the desk? | `[TO BE HELD]` | `[TO BE HELD]` | `[TO BE HELD]` |

---

## Step 6B — Illustrative Walkthrough

> [!WARNING]
> **`[AI-GENERATED / SYNTHETIC — NOT REAL INTERVIEWS]`**  
> The notes below are **not** quotes or findings from real interviewees. They summarise typical friction points documented in published literature (Shukla & Upadhyay 2018 Pune study; `jhpr.ir` discharge time-motion study) and the regulatory rules in IRDAI's Master Circular (29 May 2024), strictly for practising process mapping and design.

1. **Where discharge waits (typical pattern from published studies):** After the treating doctor advises discharge, the file waits for the discharge summary, final hospital bill, and supporting investigation reports to reach the TPA desk. The Pune 2015 study identified *time to send the discharge summary to TPA* and *insurer final bill approval time* as major predictors of total turnaround — showing that delay spans both hospital prep and insurer response.
2. **Document-driven queries (from `jhpr.ir` study & insurer public checklists):** Coordinators reported incomplete uploads trigger insurer queries, further delay, or denials. Common required files include filled/signed pre-auth form, policy e-card, patient photo ID, admission note, lab/diagnostic reports, final detailed bill, discharge summary, and pharmacy bills.
3. **Fragmented tracking (typical manual state):** Without a single case register, teams rely on separate registers, emails, phone calls, and individual insurer/TPA portals, making it hard to see which cases are still preparing vs awaiting insurer action.
4. **SLA visibility:** IRDAI's May 2024 Master Circular mandates **1 hour** for pre-authorisation and **3 hours** for final discharge, shifting extra hospital charges beyond 3 hours to the insurer. Without automated timestamps and reminders, desks discover breaches reactively instead of receiving an early warning at 75%.
5. **Query-clock ambiguity (project design point):** IRDAI's circular does not state whether a query pauses, restarts, or continues the 1-hour/3-hour clock. This project keeps the clock **running** during a query (Option A) while separately recording `QueryMin` and `QueryAtDeadline` — requiring written sponsor sign-off in a real engagement.
6. **Identifier consistency (checklists & AI design point):** Patient names often appear with titles or reordered words (`Mrs. Asha Rao`, `ASHA RAO`, `Rao Asha`), and only some documents carry the policy number (`preauth_form`, `policy_card`, `final_bill`, `discharge_summary` in the example `checklist.yaml`). Confirm per real hospital form during real discovery.
7. **Single-screen desk need:** Desk staff and management benefit from one shared queue showing status, upcoming deadlines, missing/mismatched document reasons, and separate hospital-prep vs insurer-held vs query times.

---

## Step 7 — Current-Process Map with Two Clocks (As-Is)

*(Current manual process before the tracker is introduced — **no automated folder checks, alerts, or split clocks**.)*

```mermaid
flowchart TD
    subgraph DOC["Treating Doctor & Clinical"]
        A["Discharge advised / admission planned"]
        B["Write discharge summary or admission note"]
    end

    subgraph BILL["Billing & Discharge Coordinators"]
        C["Prepare detailed final bill & gather reports"]
        D["Handover packet to TPA desk (manual/email)"]
    end

    subgraph TPA["TPA Desk (Manual Tracking)"]
        E["Open case in paper register / spreadsheet"]
        F["Manually eyeball documents for gaps"]
        G["Upload request to insurer / TPA portal"]
        H["Manual chasing via portal / phone / email"]
        I["Receive query: chase dept, re-upload docs"]
        J["Receive decision: notify billing & patient"]
    end

    subgraph INS["Insurer / TPA"]
        K["Review cashless packet"]
        L{"Complete?"}
        M["Raise query (delay loop)"]
        N["Grant Approved / Partially approved / Denied"]
    end

    A --> B --> C --> D --> E --> F --> G
    G --> K --> L
    L -- "No" --> M --> I --> G
    L -- "Yes" --> N --> J
    G -. "No automated 75% warning" .-> H -.-> K

    subgraph C1["CLOCK 1: Hospital Preparation Time (Hospital controls)"]
        c1note["Case opened (A/E) --> Complete request sent (G) | Target: set by client"]
    end

    subgraph C2["CLOCK 2: Insurer Decision Time (Insurer controls, excl. hospital query rework)"]
        c2note["Request sent (G) --> Final decision (N) | Rule: 60 min pre-auth / 180 min discharge"]
    end
```

### Why separating the two clocks matters

| Clock | Start → End | Controlled by | Benchmark / Rule |
|---|---|---|---|
| **Clock 1: Hospital preparation time** | Case opened (`Created`) → Complete request sent (`SubmittedAt`) | **Hospital** (doctors, billing, TPA desk) | Internal target `[TO BE SET BY CLIENT]` |
| **Clock 2: Insurer decision time** | Request sent (`SubmittedAt`) → Final decision (`DecisionAt`) | **Insurer / TPA** *(except while hospital answers a query)* | **60 min** pre-authorisation · **180 min** final discharge (IRDAI, May 2024) |
| **Tracked inside Clock 2: Query time** | Query raised → Reply submitted (`QueryMin`) | Shared rework loop (starts at insurer query, hospital replies) | Recorded separately; original deadline does **not** reset (project rule) |

---

## Step 8 — Baseline Measurement Plan (2 Weeks Pre-Launch)

Before enabling automation in a real hospital pilot, measure **every** cashless request for **two full weeks** using [Baseline_Log_Template.xlsx](../deliverables/Baseline_Log_Template.xlsx).

- **Template fields:** Mirror the exact Step 13 SharePoint list (`RequestID`, `RequestType`, `PatientRef`, `InsurerTPA`, `Status`, `Created`, `SubmittedAt`, `DueAt`, `FirstResponseAt`, `FirstResponseType`, `QueryOpenedAt`, `QueryMin`, `DecisionAt`, plus automated formula columns for `HospitalPrepMin`, `DecisionTATMin`, `InsurerHeldMin`, `WithinSLA`, `Breached`, and `Notes`).
- **Privacy rule:** Record only the hospital's internal reference number (`PatientRef`) — **never** patient names, policy numbers, or diagnoses.
- **Timezone rule:** Log timestamps consistently in IST (or record UTC and convert cleanly). If the desk logs manually, note whether timestamps come from portal receipts or desk observation.
- **Sample size & reporting:** Log 100% of pre-auth and final-discharge requests on the pilot ward/speciality for 14 consecutive days. Report **medians** (not means, because a few long outlier cases skew means), first-response query rate %, and SLA compliance % against 60 / 180 minutes.

### Current Baseline Status

| Metric | Client baseline value | Status |
|---|---|---|
| Median hospital preparation time (min) | `[TO BE MEASURED]` | Requires 2-week manual log |
| Median insurer decision time (min) | `[TO BE MEASURED]` | Requires 2-week manual log |
| Median query time (min) | `[TO BE MEASURED]` | Requires 2-week manual log |
| SLA compliance % (60 / 180 min) | `[TO BE MEASURED]` | Requires 2-week manual log |
| First-response query rate % | `[TO BE MEASURED]` | Requires 2-week manual log |

**External reference only *(pre-2024 — NOT client baseline)*:**
- Shukla & Upadhyay (*Journal of Health Management*, 2018; May–July 2015 Pune corporate hospital data, *n* = 443 insured in-patients): mean discharge turnaround **390 minutes (±122)**. Pre-dates IRDAI's May 2024 1-hour / 3-hour circular; cited only as proof that discharge delays exist.
