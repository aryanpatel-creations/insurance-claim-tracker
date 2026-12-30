"""Create SYNTHETIC claim document sets for testing (never use real patient documents).

Each case folder <RequestID>_<PREAUTH|DISCHARGE> gets one PDF per document. Some cases carry ONE deliberate
fault. The correct answer goes to cases_manifest.csv, so the checker can be scored against known truth.

Two ways to run it:
  With SharePoint (create the list items first, so flow F1 makes the folders):
      python make_synthetic_cases.py "<synced ClaimDocs folder>" --fill
      Fills every EMPTY case folder it finds. IDs and types come from the folders, so they can't go out of step.
  On your laptop only (no SharePoint yet):
      python make_synthetic_cases.py <any folder> 32 [--start 1]
      Creates the folders itself: odd IDs = PREAUTH, even IDs = DISCHARGE.
"""
import argparse
import csv
import random
import re
from pathlib import Path

import yaml
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

TITLES = {"Asha": "Ms.", "Meera": "Mrs.", "Sunita": "Mrs.", "Kavya": "Ms.", "Neha": "Ms.",
          "Rohan": "Mr.", "Vikram": "Mr.", "Arjun": "Mr.", "Imran": "Mr.", "Suresh": "Mr."}
FIRST = list(TITLES)
LAST = ["Sharma", "Nair", "Das", "Reddy", "Khan", "Patil", "Iyer", "Singh", "Mehta", "Rao"]
INSURERS = ["Insurer A", "Insurer B", "Insurer C", "TPA X"]   # placeholders: no real company names
TEXT = {
    "preauth_form": "CASHLESS PRE-AUTHORISATION REQUEST FORM\nPatient name: {n}\nPolicy number: {p}\n"
                    "Treating doctor signature: present\nProvisional diagnosis: {dx}\nEstimated cost: INR {amt}",
    "policy_card": "HEALTH INSURANCE E-CARD\nInsured member: {n}\nPolicy No: {p}\nInsurer: {ins}",
    "id_proof": "GOVERNMENT PHOTO IDENTITY CARD (SPECIMEN)\nName: {n}\nID number: XXXX-XXXX-{id4}",
    "admission_note": "ADMISSION NOTE / CONSULTATION\nPatient: {n}\nAdvised admission for {dx}.\nConsultant: Dr. Specimen",
    "investigation_report": "LABORATORY INVESTIGATION REPORT\nPatient: {n}\nTest: Complete blood count\n"
                            "Result: within reference range",
    "final_bill": "FINAL HOSPITAL BILL - DETAILED BREAK-UP\nPatient: {n}\nPolicy: {p}\nRoom charges, procedure, "
                  "pharmacy, investigations\nTotal: INR {amt}",
    # v2: shows the policy number, so a policy mismatch can also be tested on discharge cases
    "discharge_summary": "DISCHARGE SUMMARY\nPatient: {n}\nPolicy: {p}\nDiagnosis: {dx}\n"
                         "Condition at discharge: stable\nFollow-up advice: review after 7 days",
    "pharmacy_bill": "PHARMACY BILL\nPatient: {n}\nItems dispensed against prescription",
}
DX = ["acute appendicitis", "fracture of radius", "community-acquired pneumonia", "cataract", "kidney stone"]
# One block of faults. Blocks are shuffled separately for each request type, so both types get every fault.
BLOCK = ["none", "none", "none", "missing_doc", "name_mismatch", "policy_mismatch", "unreadable", "missing_detail"]
EXPECTED = {"none": "Complete", "missing_doc": "Incomplete"}   # every other fault -> NeedsReview
FOLDER = re.compile(r"^(CR-\d+)_(PREAUTH|DISCHARGE)$")


def pdf(path: Path, body: str | None):
    """One page of text. body=None draws an image-like page with no text, as a scan would look to the checker."""
    c = canvas.Canvas(str(path), pagesize=A4)
    if body is None:
        c.setFillGray(0.85)
        c.rect(60, 120, 470, 620, fill=1)
    else:
        c.setFont("Helvetica-Bold", 9)
        c.drawString(40, 810, "SYNTHETIC TEST DOCUMENT - NOT A REAL PATIENT - FOR SOFTWARE TESTING ONLY")
        c.setFont("Helvetica", 11)
        for k, line in enumerate(body.split("\n")):
            c.drawString(40, 770 - 18 * k, line)
    c.save()


def written(name: str, rnd: random.Random) -> str:
    """The same person written the way different departments write it. This is NOT a mismatch."""
    first, last = name.split()
    return rnd.choice([name, name, f"{TITLES[first]} {name}", name.upper(), f"{last} {first}"])


def make_case(folder: Path, rtype: str, fault: str, required: list, rnd: random.Random) -> dict:
    name = f"{rnd.choice(FIRST)} {rnd.choice(LAST)}"
    pol = f"POL{rnd.randint(1000000, 9999999)}"
    docs = list(required) + (["pharmacy_bill"] if rtype == "DISCHARGE" else [])
    with_policy = [d for d in docs if "{p}" in TEXT[d]]
    assert len(with_policy) >= 2, f"{rtype}: a policy mismatch needs two documents that show the policy number"
    missing, detail, bad = "", "", ""
    if fault == "missing_doc":
        missing = rnd.choice(required)
        docs.remove(missing)
    elif fault == "policy_mismatch":
        bad = rnd.choice(with_policy)
    elif fault == "missing_detail":
        detail = rnd.choice(["patient_name", "policy_number"])
        bad = rnd.choice(docs if detail == "patient_name" else with_policy)
    elif fault == "unreadable":
        bad = rnd.choice(required)
    elif fault == "name_mismatch":
        bad = rnd.choice(docs)
    folder.mkdir(parents=True, exist_ok=True)
    for k, d in enumerate(docs, 1):
        n_, p_ = written(name, rnd), pol
        if d == bad and fault == "name_mismatch":
            n_ = f"{rnd.choice([f for f in FIRST if f != name.split()[0]])} {name.split()[1]}"
        if d == bad and fault == "policy_mismatch":
            p_ = f"POL{rnd.randint(1000000, 9999999)}"
        if d == bad and detail == "patient_name":
            n_ = ""
        if d == bad and detail == "policy_number":
            p_ = ""
        body = TEXT[d].format(n=n_, p=p_, dx=rnd.choice(DX), amt=rnd.randint(20, 400) * 1000,
                              ins=rnd.choice(INSURERS), id4=rnd.randint(1000, 9999))
        # neutral file names: the checker must read the content
        pdf(folder / f"doc{k:02d}.pdf", None if (d == bad and fault == "unreadable") else body)
    return {"request_id": folder.name.split("_")[0], "request_type": rtype, "fault": fault,
            "fault_document": missing or bad, "fault_detail": detail,
            "expected_status": EXPECTED.get(fault, "NeedsReview"), "expected_missing": missing}


def targets(root: Path, n: int, start: int, fill: bool) -> list:
    """Decide which folders to use, and refuse to mix with documents or folders that are already there."""
    existing = [(m, p) for p in sorted(root.iterdir()) if p.is_dir() and (m := FOLDER.match(p.name))]
    if fill:
        empty = [(p, m.group(2)) for m, p in existing if not any(x.name.lower() != "desktop.ini" for x in p.iterdir())]
        if not empty:
            raise SystemExit("No empty case folders found. Create the list items first, wait for flow F1 to make "
                             "the folders, and let OneDrive finish syncing.")
        return empty
    ids = {m.group(1) for m, _ in existing}
    out = [(root / f"CR-{i:04d}_{'PREAUTH' if i % 2 else 'DISCHARGE'}", "PREAUTH" if i % 2 else "DISCHARGE")
           for i in range(start, start + n)]
    clash = [p.name for p, _ in out if p.name.split("_")[0] in ids]
    if clash:
        raise SystemExit(f"Folders already exist for {len(clash)} of these IDs (first: {clash[0]}). Use --fill for "
                         "empty folders made by flow F1, or choose a new folder or --start number.")
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder")
    ap.add_argument("n", nargs="?", type=int, default=32,
                    help="number of cases; multiples of 16 give every fault equally")
    ap.add_argument("--start", type=int, default=1, help="first ID number (laptop-only mode)")
    ap.add_argument("--fill", action="store_true", help="fill the empty folders that flow F1 created")
    ap.add_argument("--seed", type=int, default=7, help="same seed = same cases")
    a = ap.parse_args(argv)
    rnd = random.Random(a.seed)
    req = yaml.safe_load(Path(__file__).with_name("checklist.yaml").read_text(encoding="utf-8"))["required"]
    root = Path(a.folder)
    root.mkdir(parents=True, exist_ok=True)
    decks, rows = {"PREAUTH": [], "DISCHARGE": []}, []
    for folder, rtype in targets(root, a.n, a.start, a.fill):
        if not decks[rtype]:
            decks[rtype] = rnd.sample(BLOCK, len(BLOCK))
        rows.append(make_case(folder, rtype, decks[rtype].pop(), req[rtype], rnd))
    key = root / "cases_manifest.csv"
    if key.exists():   # keep the answer key of cases made earlier
        with open(key, newline="", encoding="utf-8") as f:
            old = [r for r in csv.DictReader(f) if "fault_document" in r]
        rows = [r for r in old if r["request_id"] not in {x["request_id"] for x in rows}] + rows
    with open(key, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[-1]))
        w.writeheader()
        w.writerows(rows)
    print(f"Answer key now covers {len(rows)} synthetic cases: {key}")


if __name__ == "__main__":
    main()
