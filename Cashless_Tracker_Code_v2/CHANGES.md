# Cashless Claim Tracker: changes (27 December 2026)

# v2.1
- The full reason is kept (it was cut at 250 characters). Make AICheckReason a "Multiple lines of text" column.
- Default is 32 test cases, so every fault appears equally often.
- Two folders for one ID: RequestType shows both types.
- 28 automated tests.
- Flows (guide): F5 nesting written out; durations keep decimals; stamps use the time the desk saved the change.
- Power BI (guide): missing documents are split in a separate table.
- Every case is checked again after this update, because the rules version changed.

# v2

## Python code
- Re-checks a case when a file is added, removed or changed, or when the mode, model or checklist changes. File dates are ignored.
- NeedsReview, with a reason, when a name or policy number wasn't read, a file can't be read, or the AI skipped a file.
- A name or number from the AI counts only if it is really written in that document.
- "Mrs. Asha Rao", "ASHA RAO" and "Rao Asha" are treated as the same person.
- Keeps the first check result separately (FirstCheckStatus, FirstMissingDocs).
- One failed case no longer stops the run. It is tried again next time.
- Test data: policy-number faults on discharge cases; new unreadable-page and missing-detail faults; `--fill` for folders made by flow F1; `--start` for a chosen first ID.
- Accuracy report: faulty cases wrongly marked Complete, and precision and recall for each problem.
- Automated tests: `python -m pytest -q`

## SharePoint and flows (build these from the guide)
- New columns: QueryOpen, QueryOpenedAt, QueryMin, QueryAtDeadline, AICheckReason, FirstCheckStatus, FirstMissingDocs, AICheckStamp
- F2: a query doesn't stop the clock. F4: sets WithinSLA and Breached together. F5: posts each result once.
- F6: counts each event by its own date. F7 (new): query clock. F1: unchanged. F3: changed in v2.1 (time stamp and decimals).

## Not tested
- The real Gemini model and the Power Automate flows. Test them in your own account (guide Steps 24 and 25).
- Scanned PDFs are not supported. They go to NeedsReview.

If you have v1 test documents, delete those folders, cases_manifest.csv and AI_Checks.xlsx before you start.
