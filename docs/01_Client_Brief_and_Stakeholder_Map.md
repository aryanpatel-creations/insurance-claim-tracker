# Deliverable 1 — Client Brief and Stakeholder Map

**Project:** Cashless Claim Turnaround Tracker  
**Client:** Fictional mid-size private multi-speciality hospital in India *(prototype engagement — no real hospital data used)*  
**Consultant:** Aryan Patel, Techno-functional Consultant (BI & AI)  
**Guide steps covered:** Step 4 (Client brief) · Step 5 (Stakeholder map)  
**Version:** v2.1 (27 December 2026)

---

## Part A — One-Page Client Brief (Step 4)

| Field | Detail |
|---|---|
| **Trigger** | The COO sees repeated complaints from insured patients waiting too long at discharge, with no single view showing whether delays happen inside the hospital or at the insurer/TPA. |
| **Sponsor and owner** | **Sponsor:** Chief Operating Officer (COO) — approves the 4-week pilot and any scale-up decision.<br>**Operational owner:** Head of Revenue Cycle / TPA Desk Manager — owns day-to-day adoption and desk process rules. |
| **Problem statement** | Insured patients wait too long at discharge, and cashless requests are sometimes queried by the insurer or TPA because required documents are missing or inconsistent. Current tracking is manual and mixes hospital preparation time with insurer decision time, hiding what the hospital can directly fix. |
| **Objective** | 1. Cut the hospital-controlled part of the wait (case opened to request sent), without adding staff.<br>2. Raise first-check document completeness so requests go out right the first time.<br>3. Measure two clocks separately: hospital preparation time vs insurer decision time (against IRDAI's 60-minute pre-authorisation and 180-minute final-discharge rules), while tracking query time separately.<br>4. Alert the desk before a deadline is missed (75%) and alert the manager on breach.<br>5. Provide management one dashboard and a client-ready value model (benefits kept separate). |
| **Scope** | **In scope:** Cashless pre-authorisation and final-discharge requests handled by the hospital TPA desk (case tracking, document-completeness check, deadline alerts, query clock, dashboard, 4-week pilot plan, value model).<br>**Out of scope:** Reimbursement claims, clinical treatment/care processes, and direct integration with NHCX or the Hospital Information System (HIS) / billing software. *(The tracker sits beside insurer portals and billing systems; integration is a future phase.)* |
| **Constraints** | - **Standard Microsoft 365 tools only** (SharePoint, Power Automate, Teams, Excel Online Business) — no HTTP, Dataverse, or AI Builder.<br>- **Privacy by design:** Internal patient reference number only; no patient names, diagnoses, or real patient documents leave hospital-controlled systems. Prototype uses **synthetic data only**.<br>- **Human in charge:** AI only classifies documents and reads two fields (patient name, policy number); fixed Python rules decide status; the TPA desk makes all submission decisions.<br>- **Pilot window:** 4-week pilot on one ward or speciality after a 2-week baseline measurement.<br>- **Honesty rule:** Current hospital baselines, savings, and accuracy are `[TO BE MEASURED]` in the prototype run / real pilot — never invented. |

### External Context *(why this problem matters — NOT the client's numbers)*
- **Regulatory clock:** IRDAI Master Circular on Health Insurance Business (`IRDAI/HLT/CIR/PRO/84/5/2024`, 29 May 2024) sets **1 hour** for cashless pre-authorisation and **3 hours** for final discharge authorisation; delays beyond 3 hours shift additional hospital charges to the insurer's shareholders' fund. *(Note: the circular does not state how a query affects the clock; keeping the clock running during a query is a **project rule** to agree with the sponsor in writing.)*
- **Pre-2024 published evidence:** A 2015 corporate-hospital study in Pune (443 insured in-patients; *Journal of Health Management*, 2018) reported a mean discharge turnaround of 390 minutes (±122), and a discharge time-motion study (`jhpr.ir`) noted incomplete documents drive delay and denials. These show the problem exists; they pre-date the 2024 rules and are **not** used as this client's baseline.
- **Portfolio framing:** This deliverable set represents *"a prototype tested end-to-end on synthetic cases, with a value model ready for client data."*

> **Baseline status:** Client baseline turnaround, query rate, SLA compliance, and financial values are **`[TO BE MEASURED]`** (planned in Step 8 / Phase G).

---

## Part B — Stakeholder Map (Step 5)

| Stakeholder group | What they care about | Role in project | Engagement | Key watch-out / risk |
|---|---|---|---|---|
| **CEO / COO** | Bed capacity, patient experience, hospital reputation, defensible ROI | **Sponsor** — approves pilot scope, query-clock rule, and scale-up decision | Weekly 15-min review on dashboard Page 1; Phase F go/no-go gate | Must agree on pilot go/no-go criteria and clock rule *before* launch; bed-capacity revenue applies only if freed beds refill. |
| **CFO** | Claim deductions, working-capital cash cycle, cost discipline | **Value-model owner** — supplies financial inputs (occupancy, deduction rates, cost of capital) | Kick-off + Phase G input sign-off | Keep revenue gained, revenue protected, working capital, and staff cost strictly separate — never add into one number. |
| **TPA desk manager and staff** | Daily workload, insurer queries, clear alerts, easy data entry | **Primary users** — co-design workflow, open cases, upload docs, update statuses, respond to alerts | Co-design workshop, 1-page training guide, daily stand-up during pilot | Clock accuracy depends on desk habit (updating `Submitted` / `Query raised` / decision when events happen, not retroactively). |
| **Billing and discharge coordinators** | Final bill and discharge summary readiness, fewer rework loops | **Upstream inputs** — provide final bill and coordinate complete discharge documentation | Discovery walkthrough + pilot briefing | Late bill or missing summary extends **hospital preparation time**, even before the insurer clock starts. |
| **Treating doctors** | Clinical focus, minimal paperwork friction, timely discharge summary | **Upstream clinical document providers** — sign pre-auth requests and complete discharge summaries | Brief communication via COO/medical admin | Process must not add software tasks for doctors; AI never gives clinical opinions or blocks discharges. |
| **IT and Data Protection Officer (DPO)** | Security, access control, DPDP Rules 2025 compliance, licensing cost | **Approvers** — approve M365 access, data-handling guardrails, and any future paid AI vendor | Design review (Step 15) + mandatory sign-off **before any real patient document is processed** | Free-tier Gemini terms allow product-improvement/human review — strictly synthetic data only in prototype; production requires paid, contractually protected service approved by DPO. |
