# Deliverable 9 — Pilot and Adoption Plan (Phase F)

**Project:** Cashless Claim Turnaround Tracker  
**Guide section covered:** Phase F · Pilot and adoption plan  
**Version:** v2.1 (28 December 2026)  
**Client framing:** Ready for a fictional mid-size private multi-speciality hospital in India; all hospital-specific targets and dates are `[TO BE AGREED WITH SPONSOR]`.

---

## 1. Pilot Design Overview

| Item | Plan | Owner / Gate |
|---|---|---|
| **Scope** | **One ward or speciality**, covering **all** cashless pre-authorisation and final-discharge requests for **4 weeks**. | COO (Sponsor) & TPA Desk Manager |
| **Baseline** | **2 full weeks of manual logging** *before* go-live (Step 8) using [Baseline_Log_Template.xlsx](../deliverables/Baseline_Log_Template.xlsx) with the same columns as `CashlessRequests`. | TPA Desk Manager |
| **Clock rule** | **Written agreement with the sponsor** before Day 1 on how a query affects the 60/180-minute clock (this prototype uses **Option A**: clock keeps running during a query, with `QueryMin` and `QueryAtDeadline` tracked separately — *project rule, not an IRDAI rule*). | COO & Head of Revenue Cycle |
| **Document readiness (OCR check)** | Before relying on the AI checker in a real pilot, **count what share of real hospital PDFs are scanned images**. The prototype uses `pypdf` text extraction only (no OCR) — scans go safely to `NeedsReview`. **If most real PDFs are scans, add OCR or multimodal PDF extraction before relying on the checker.** | TPA Desk Manager & IT |
| **Privacy & DPO gate** | **Mandatory DPO sign-off before any real patient document is processed.** Free-tier Gemini is strictly prohibited for real patient data (Google's unpaid terms allow human review and product improvement). Production requires a paid, contractually protected service approved by the DPO under **DPDP Rules, 2025**. | IT & Data Protection Officer (DPO) |
| **Governance** | **Weekly 15-minute review** every week on **Dashboard Page 1 (Overview)**: median hospital prep, median insurer decision, SLA compliance %, breaches (total vs query open), and first-check completeness %. | COO, TPA Desk Manager, Billing Lead |

---

## 2. One-Page TPA Desk Training Guide *(handout for pilot launch)*

> **Golden rule:** Update the case status **when the event actually happens**, not at the end of the shift — the tracker measures the timestamp you save.

1. **Open the case:** In `CashlessRequests`, click **+ New**. Enter `RequestType`, `InsurerTPA`, and **`PatientRef` only** *(never patient name, policy number, or diagnosis)*. Leave `Status` as **`Preparing`**. Wait for flow `F1` to assign `RequestID` and create the folder in `ClaimDocs`.
2. **Upload documents:** Open the case folder from the Teams alert link and upload PDFs.
3. **Act on AI flags:** When the checker runs, check `AICheckStatus` and `AICheckReason` (or the Teams alert):
   - **`Complete`** → proceed to send the request on the insurer/TPA portal.
   - **`Incomplete`** → add the missing document(s) named in `MissingDocs` / `AICheckReason`.
   - **`NeedsReview`** → **you decide** — open the folder and check the specific issue named (unreadable scan, mismatch, missing detail, unrecognised file).
   - **`NotChecked`** → folder was emptied; re-upload the documents.
   - *Remember: the AI never blocks or submits a request. You are in charge.*
4. **Mark sent (`Submitted`):** The moment you actually upload/send the request on the insurer portal, set `Status = Submitted`. Flow `F2` starts the 60-minute (pre-auth) or 180-minute (final discharge) clock and schedules the 75% warning and deadline breach check.
5. **Handle insurer queries:**
   - When the insurer raises a query → immediately set `Status = Query raised` (`F7` starts query time; the original deadline **does not reset**).
   - After you reply to the insurer → immediately set `Status = Submitted` again (`F7` closes and adds query minutes to `QueryMin`; `F2` does not restart).
6. **Record final decision:** As soon as the insurer responds with a decision, set `Status` to **`Approved`**, **`Partially approved`**, or **`Denied`**. Flows `F3`/`F4` record turnaround, `WithinSLA`, and `Breached`.

### Desk Support & Escalation
- **75% Teams warning:** Check portal status; if a query is open, clear hospital rework immediately.
- **Breach Teams alert:** Desk Manager reviews `QueryAtDeadline` (`Yes` = escalate internal team / `No` = follow up with insurer/TPA).
- **Flow/sync issue:** Do not overwrite calculated timestamp columns manually; log the `RequestID` and notify IT/project owner.

---

## 3. Go / No-Go Criteria to Scale (Agree in Advance with Sponsor)

*All numeric improvement thresholds are left `[TO BE AGREED WITH SPONSOR]` until the 2-week client baseline is measured — never invented.*

| Dimension | Criterion | Evidence source | Target |
|---|---|---|---|
| **Hospital preparation time** | Median `HospitalPrepMin` improves vs 2-week baseline | Dashboard Page 2 (pilot vs baseline) | `[TO BE AGREED WITH SPONSOR]` |
| **First-response query rate** | First-response query rate % improves vs 2-week baseline | Dashboard Page 3 | `[TO BE AGREED WITH SPONSOR]` |
| **Data privacy & security** | **Zero** data-handling incidents; zero patient names/diagnoses stored in SharePoint or sent to unapproved AI | IT/DPO audit log | **0 incidents (hard gate)** |
| **AI checker accuracy on real docs** | Re-measured on real pilot documents (if OCR added or text PDFs validated), including faulty cases wrongly marked `Complete` | Pilot accuracy audit | `[TO BE AGREED WITH SPONSOR]` |
| **Adoption & usability** | TPA desk staff report the workflow is usable without extra headcount and are willing to keep using it | End-of-pilot desk feedback | `[TO BE AGREED WITH SPONSOR]` |
| **Technical reliability** | Flows `F1`–`F7` run reliably within standard M365 connectors; Power BI refreshes cleanly | Power Automate run history | `[TO BE AGREED WITH SPONSOR]` |

### When I would recommend **NOT** scaling after the pilot *(interview Q9)*
- Hospital preparation time and query rate show **no measurable improvement** vs the 2-week baseline.
- Most real documents are low-quality scans and OCR cannot read them reliably enough to reduce desk work.
- Any **data-handling incident** occurs or DPO sign-off is withdrawn.
- Desk staff find manual status updates duplicate portal work and stop updating timestamps in real time (breaking clock accuracy).
