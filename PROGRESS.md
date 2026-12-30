# Progress — Cashless Claim Turnaround Tracker

**Last updated:** 27 December 2026
**Role:** Aryan Patel, techno-functional consultant (BI & AI)
**Source of truth:** Version 2.1 (`Cashless_Claim_Tracker_Guide_v2.1.pdf`, `Cashless_Tracker_Code_v2.1.zip`)
**Older versions removed:** v1 and v2 guide/code files moved to Windows Recycle Bin on 27 December 2026.

---

## Deliverables (9 of 11 complete)

| # | Deliverable | Guide steps | Status | Notes |
|---|---|---|---|---|
| 1 | Client brief and stakeholder map | 4, 5 | **Complete** | [01_Client_Brief_and_Stakeholder_Map.md](docs/01_Client_Brief_and_Stakeholder_Map.md) (fictional client, zero invented metrics) |
| 2 | Discovery notes, current-process map (two clocks), baseline plan | 6, 7, 8 | **Complete** | [02_Discovery_Process_and_Baseline.md](docs/02_Discovery_Process_and_Baseline.md) + [Baseline_Log_Template.xlsx](deliverables/Baseline_Log_Template.xlsx) (`[INTERVIEWS NOT HELD]` + stamped AI walkthrough) |
| 3 | Business requirements (`BR1`–`BR8`), user stories (`US1`–`US5`), metric dictionary, traceability matrix | 9, 10, 11 | **Complete** | [03_Requirements_Stories_and_Metrics.md](docs/03_Requirements_Stories_and_Metrics.md) + [Requirements_Traceability_Matrix.xlsx](deliverables/Requirements_Traceability_Matrix.xlsx) (updated with live Build/UAT) |
| 4 | Future-process map and solution design (data model, flows `F1`–`F7`, AI guardrails) | 12–15 | **Complete** | [04_Solution_Design_and_Guardrails.md](docs/04_Solution_Design_and_Guardrails.md) |
| 5 | SharePoint list/library and Power Automate flows `F1`–`F7` (standard connectors only) | 16–19, 21–22 | **Complete** | Site, 26-col list, `ClaimDocs`, Teams `TPA Desk`, **all 7/7 flows `On`, 0 errors**, standard connectors only; `F5` `AICheckStamp` bug fixed & verified |
| 6 | AI checker, 32 synthetic test cases, accuracy report (`gemini` mode) | 20, 25 | **Complete** | [06_AI_Checker_Accuracy_Report.md](docs/06_AI_Checker_Accuracy_Report.md) — **100.0% (32/32)** `gemini` mode, **0/20** faulty wrongly `Complete` *(synthetic text PDFs only)* |
| 7 | Power BI dashboard (`.pbix`, 4 pages) | 23 | In progress | [07_Power_BI_Build_Guide.md](docs/07_Power_BI_Build_Guide.md) ready — Aryan builds `.pbix` in Power BI Desktop & saves 4 screenshots |
| 8 | Test plan and UAT log (`T1`–`T18` with actual results + screenshots) | 24 | In progress | [UAT_Log_T1_to_T18.xlsx](deliverables/UAT_Log_T1_to_T18.xlsx) — **17 PASS** (`T1`–`T16`, `T18`), **0 FAIL**, **1 PENDING** (`T17`: Power BI `Requests = 32` check). All 7 flows verified live! |
| 9 | Pilot plan with go/no-go criteria | Phase F | **Complete** | [09_Pilot_and_Adoption_Plan.md](docs/09_Pilot_and_Adoption_Plan.md) |
| 10 | Value model (Excel, blank or sourced inputs, separated benefits) | Phase G | **Complete** | [Value_Model_PhaseG.xlsx](deliverables/Value_Model_PhaseG.xlsx) (13 blank inputs, 5 guarded formulas, 4 separated benefit types) |
| 11 | Executive deck / CV / 9 interview Qs | Deliverables | **Skipped (PowerPoint deck)** | User chose not to build a PowerPoint slide deck (30 Dec 2026); written briefing, CV entry & 9 interview Q&As kept in [11_Executive_Deck_and_Interview_Prep.md](docs/11_Executive_Deck_and_Interview_Prep.md) |

**Also at end:** CV entry (measured results only) and practice on the 9 interview questions from v2.1 (page 19).

---

## Decisions & rules locked

- **Version:** v2.1 files renamed to `Cashless_Claim_Tracker_Guide_v2.1.pdf` and `Cashless_Tracker_Code_v2.1.zip`; inner zip folder remains `Cashless_Tracker_Code_v2` to match Step 3.
- **Permission format:** Use the structured `PERMISSION REQUEST: <TAG>` block before every action; deleting/overwriting gets its own separate request.
- **Query clock rule (v2.1 Option A):** Insurer clock keeps running during `Query raised`; `QueryAtDeadline` flags whether a query was open at the deadline, and `F7` tracks `QueryMin` separately. (To be agreed in writing in the client/pilot docs.)
- **Data rule:** Synthetic data only (`Insurer A`, `Insurer B`, `Insurer C`, `TPA X`); internal patient reference only; no `.env` or secrets shared in chat.
- **M365 account:** College ID confirmed opening SharePoint, Power Automate, and Teams cleanly (27 Dec 2026). Private Team site **`Cashless Desk`** created at `https://upesstd.sharepoint.com/sites/CashlessDesk` (with connected M365 group).
  - List **`CashlessRequests`**: `https://upesstd.sharepoint.com/sites/CashlessDesk/Lists/CashlessRequests/AllItems.aspx` (26 columns verified, 0 items)
  - Library **`ClaimDocs`**: `https://upesstd.sharepoint.com/sites/CashlessDesk/ClaimDocs/Forms/AllItems.aspx` (empty)
  - Teams channel **`TPA Desk`**: created & verified (Standard channel under `Cashless Desk` team, `https://teams.cloud.microsoft/`, group `149b8d4c-046a-48a9-8659-d73ceede3e77`)
  - **Step 16:** Complete (27 Dec 2026)
  - **Step 17 (`F1 - New case`):** Complete — `https://make.powerautomate.com/environments/Default-91cc1fb6-1275-4acf-b3ea-c213ec16257b/flows/55bea5fb-22be-403d-8544-5515b4aa6b8d?v3=false` (0 errors, 0 warnings, standard connectors only)
  - **Step 18 (`F2 - Submitted`):** Complete — `https://make.powerautomate.com/environments/Default-91cc1fb6-1275-4acf-b3ea-c213ec16257b/flows/2c1db352-a89b-4405-85de-e2f38990398c?v3=false` (0 errors, 2 loop advisory warnings mitigated by `empty(SubmittedAt)`, `On`, standard connectors only)
  - **Step 19 (`F3`, `F4`, `F7`):** Complete (28 Dec 2026 — all `On`, 0 errors, standard connectors only)
    - `F3 - First response`: `https://make.powerautomate.com/environments/Default-91cc1fb6-1275-4acf-b3ea-c213ec16257b/flows/68954b01-ae7a-4f12-aa46-1717b5b523f1/details` (0 errors, 1 loop warning)
    - `F4 - Final decision`: `https://make.powerautomate.com/environments/Default-91cc1fb6-1275-4acf-b3ea-c213ec16257b/flows/ff43f2d4-45b3-4da3-94b9-1f7e705605b6/details` (0 errors, 1 loop warning)
    - `F7 - Query clock`: `https://make.powerautomate.com/environments/Default-91cc1fb6-1275-4acf-b3ea-c213ec16257b/flows/26b897c2-ef56-4a1a-b1a4-3ef7ed481c9b/details` (0 errors, 2 loop warnings)
  - **Step 22 (`F6 - Daily digest`):** Complete (28 Dec 2026) — `https://make.powerautomate.com/environments/Default-91cc1fb6-1275-4acf-b3ea-c213ec16257b/flows/299c2a58-19ee-420c-8a45-493a78c80de0/details` (0 errors, 0 warnings, `On`, daily 09:00 IST, standard connectors only)
  - **Step 21 (`F5 - AI check sync`):** Complete (28 Dec 2026) — `https://make.powerautomate.com/environments/Default-91cc1fb6-1275-4acf-b3ea-c213ec16257b/flows/3e81594a-3e3b-40d4-9e16-8db3ca3d0589/details` (0 errors, 0 warnings, `On`, Pagination `5000`, exact nesting verified, first run `Succeeded` in 1m19s).
  - **Step 20 & 25 (AI checker):** **Complete** (28 Dec 2026) — 32 synthetic cases generated (`--fill`), mock plumbing check passed (`32 checked, 0 failed`), **real `gemini` mode** (`gemini-3.5-flash-lite`) scored **`100.0% (32/32)`**, **`0 of 20` faulty wrongly marked `Complete`**, 4/4 precision & recall on all 5 fault types *(synthetic text PDFs only — re-measure on real scans in pilot)*.
- **Discovery interviews (Step 6):** Keep blank 7-question Interview Guide (`[INTERVIEWS NOT HELD — waiting for real interviewees]`) alongside a clearly stamped `[AI-GENERATED / SYNTHETIC — NOT REAL INTERVIEWS]` walkthrough grounded only in published studies and IRDAI rules (never cited as real interviews in deck or CV).
- **Gemini API key:** Deferred until right before Step 20 (`gemini` mode run).
- **Connectors:** Standard Microsoft 365 connectors only (no HTTP, Dataverse, or AI Builder).
- **AI guardrail:** Gemini only classifies documents and reads patient name / policy number; Python rules decide `Complete` / `Incomplete` / `NeedsReview` / `NotChecked`; humans decide.

---

## Remaining checks & build traps to watch

1. **Power Query empty-string filter (Step 23):** On the separate `MissingDocs` table, filter out both `null` and `""` (empty text), not just `Remove Blank Rows`.
2. **SharePoint `AICheckReason` (Step 16):** Set to **Multiple lines of text, plain text** (Enhanced rich text OFF, Append changes OFF) so Teams alerts do not show HTML tags.
3. **SharePoint boolean trap (Step 16):** Keep `QueryOpen`, `QueryAtDeadline`, `WithinSLA`, and `Breached` as **Single line of text**, not SharePoint `Yes/No`.
4. **`F5` nesting (Step 21):** Put `Condition 2` and the Teams alert **inside** `Condition 1 → If yes` so alerts do not repeat every 10 minutes (`T14`).
5. **Live verification results (27 Dec 2026):**
   - **Verified on official pages:** `gemini-3.5-flash-lite` Free Tier (free input/output tokens; human-review terms apply on Free Tier so synthetic-only rule stands) on `ai.google.dev`; M365 standard connectors only (SharePoint, Teams, Excel Online, Schedule) on `learn.microsoft.com`; AI Builder seeded credits & standalone add-ons retired effective **1 November 2026** (transitioned to Copilot Credits) on `learn.microsoft.com`.
   - **Still to verify on official pages before quoting in deck:** IRDAI Master Circular (29 May 2024), IRDAI Annual Report 2024-25, exact personal project rate limits at `aistudio.google.com/rate-limit`, and Pune 2015 study original journal page.
6. **Tests & live runs status:** Step 3 Python environment is ready (`Python 3.11.9`, `.venv` created, `requirements.txt` installed, `.env` copied from `.env.example`, offline `pytest -q` passed **`28 passed in 49.12s`** on 27 Dec 2026 — mock mode only). Power Automate flows and real `gemini` mode run have **not** been tested in a live account yet.
7. **Mock vs Gemini honesty:** Never report `mock` mode accuracy as a project result. Report `gemini` mode on 32 synthetic cases with exact counts (`x/4`, faulty cases wrongly marked `Complete`).

---

## Open questions (Step 1 setup)

- [x] **M365 access:** College ID opens SharePoint, Power Automate, and Teams cleanly (confirmed 27 Dec 2026).
- [ ] **Installed tools:** Python 3.11.9 done; confirm Power BI Desktop & OneDrive sync on college ID when we reach Steps 20 & 23. `[TO BE CONFIRMED]`
- [x] **Discovery interviews:** No real interviewees available yet — decision locked: blank 7-question guide + stamped `[AI-GENERATED / SYNTHETIC]` walkthrough.
- [x] **Gemini API key:** Not added yet — Aryan will add right before Step 20.

---

## Setup status

- [x] **Step 1 — Check M365 access:** Done 27 Dec 2026 — SharePoint, Power Automate, and Teams confirmed opening on college ID.
- [ ] **Step 2 — Install tools & Gemini API key:** Python 3.11.9 confirmed & official docs verified 27 Dec 2026; Power BI Desktop check / OneDrive SharePoint sync at Steps 20 & 23; Gemini key deferred until Step 20.
- [x] **Step 3 — Prepare Python environment:** Done 27 Dec 2026 — extracted `Cashless_Tracker_Code_v2\`, created `.venv`, installed `requirements.txt`, copied `.env.example` to `.env`, `pytest -q` → `28 passed in 49.12s`.

## Next step

**Only 1 item remains across the entire project:**
- Build **`deliverables\Cashless_Claim_Tracker_Dashboard.pbix`** in Power BI Desktop using [07_Power_BI_Build_Guide.md](docs/07_Power_BI_Build_Guide.md) (~15 min), verify **`Requests = 32`** (completes **`T17`** → **`18 / 18 UAT PASS`**!), and save the 4 page screenshots into `deliverables\screenshots\`. *(Note: PowerPoint slide deck skipped per your preference.)*
