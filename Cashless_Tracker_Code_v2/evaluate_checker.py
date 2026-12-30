"""Score the checker against the synthetic answer key (cases_manifest.csv).

Usage: python evaluate_checker.py "<folder with the cases and AI_Checks.xlsx>"
Prints the results and saves evaluation_report.txt and checker_evaluation.csv in the same folder.

Precision = of the problems the checker reported, how many were real.
Recall    = of the real problems, how many the checker found.
"""
import sys
from pathlib import Path

import pandas as pd


def pr_row(label, truth, pred):
    tp, fp, fn = int((truth & pred).sum()), int((~truth & pred).sum()), int((truth & ~pred).sum())
    pct = lambda a, b: f"{a / b:.0%} ({a}/{b})" if b else "n/a"
    return [label, int(truth.sum()), pct(tp, tp + fp), pct(tp, tp + fn)]


def report(folder: str) -> tuple[str, pd.DataFrame]:
    f = Path(folder)
    truth = pd.read_csv(f / "cases_manifest.csv", keep_default_na=False)
    got = pd.read_excel(f / "AI_Checks.xlsx", sheet_name="AIChecks", keep_default_na=False)
    d = truth.merge(got, left_on="request_id", right_on="RequestID", how="left")
    unscored = d[d["CheckStatus"].isna()]["request_id"].tolist()
    d = d[d["CheckStatus"].notna()].copy()
    if d.empty:
        raise SystemExit("No overlapping cases; run ai_doc_checker.py first.")
    modes = sorted(d["Mode"].unique())
    if len(modes) > 1:
        raise SystemExit("Results mix mock and gemini. Run ai_doc_checker.py again in one mode, then score.")
    ok = d["expected_status"] == d["CheckStatus"]
    faulty = d["fault"] != "none"
    false_ok = d[faulty & (d["CheckStatus"] == "Complete")]["request_id"].tolist()
    has = lambda col, text: d[col].str.contains(text, regex=False)
    right_doc = pd.Series([m != "" and m in str(x).split(", ") for m, x in zip(d["expected_missing"], d["MissingDocs"])],
                          index=d.index)
    miss_true = d["fault"] == "missing_doc"
    # a missing-document alert counts as right only if it names the right document and nothing else
    miss_pred = d["MissingDocs"] != ""
    exact = right_doc & ~d["MissingDocs"].str.contains(",")
    tp, npred, ntrue = int((exact & miss_true).sum()), int(miss_pred.sum()), int(miss_true.sum())
    pct = lambda a, b: f"{a / b:.0%} ({a}/{b})" if b else "n/a"
    table = pd.DataFrame([
        ["Missing document (right one named)", ntrue, pct(tp, npred), pct(tp, ntrue)],
        pr_row("Patient name mismatch", d["fault"] == "name_mismatch", has("Mismatches", "patient name differs")),
        pr_row("Policy number mismatch", d["fault"] == "policy_mismatch", has("Mismatches", "policy number differs")),
        pr_row("Unreadable file", d["fault"] == "unreadable", has("Reason", "could not read")),
        pr_row("Name or policy number absent", d["fault"] == "missing_detail",
               has("Reason", "patient name not found") | has("Reason", "policy number not found")),
    ], columns=["Problem", "Cases", "Precision", "Recall"])
    out = [f"Mode: {modes[0]}", f"Cases scored: {len(d)} of {len(truth)} in the answer key"]
    if unscored:
        out.append(f"NOT SCORED (no check result): {', '.join(unscored)}")
    out += [f"Status accuracy: {ok.mean():.1%} ({int(ok.sum())}/{len(d)})",
            f"Faulty cases wrongly marked Complete: {len(false_ok)} of {int(faulty.sum())}"
            + (f" -> {', '.join(false_ok)}" if false_ok else ""), "",
            pd.crosstab(d["expected_status"], d["CheckStatus"], rownames=["expected"], colnames=["checker"]).to_string(),
            "", table.to_string(index=False), "",
            "Synthetic text PDFs only: measure again on real scans in a pilot before relying on this."]
    if modes[0] == "mock":
        out.append("WARNING: mock results test the pipeline only; do not report them.")
    return "\n".join(out), d


def main(folder: str):
    text, d = report(folder)
    print(text)
    (Path(folder) / "evaluation_report.txt").write_text(text + "\n", encoding="utf-8")
    d.to_csv(Path(folder) / "checker_evaluation.csv", index=False)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit('Usage: python evaluate_checker.py "<folder>"')
    main(sys.argv[1])
