"""Regression tests: one or more for each problem fixed in v2. Run from the project folder: python -m pytest -q
They use mock mode and a fake AI, so they need no key and send nothing to the internet."""
import csv
import os
import shutil
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))
import ai_doc_checker as chk   # noqa: E402
import evaluate_checker as ev  # noqa: E402
import make_synthetic_cases as gen  # noqa: E402

DIS = "DISCHARGE"


@pytest.fixture(autouse=True)
def mock_mode(monkeypatch):
    monkeypatch.setattr(chk, "MODE", "mock")
    monkeypatch.setattr(chk.time, "sleep", lambda s: None)


@pytest.fixture
def lib(tmp_path):
    folder = tmp_path / "my claim docs"   # spaces in the path, like a OneDrive folder
    gen.main([str(folder), "32"])
    chk.main(str(folder))
    return folder


def key(lib):
    return {r["request_id"]: r for r in csv.DictReader(open(lib / "cases_manifest.csv", encoding="utf-8"))}


def case(lib, fault, rtype=None):
    r = next(r for r in key(lib).values() if r["fault"] == fault and rtype in (None, r["request_type"]))
    return r["request_id"], lib / f"{r['request_id']}_{r['request_type']}"


def row(lib, rid):
    return chk.load_rows(lib / "AI_Checks.xlsx")[rid]


def doc(t, name="Asha Rao", pol="POL1234567"):
    return gen.TEXT[t].format(n=name, p=pol, dx="x", amt=1, ins="Insurer A", id4=1)


def judge(texts, rtype=DIS, unreadable=()):
    return chk.decide(rtype, chk.mock(texts), texts, list(unreadable))


CLEAN = {"a.pdf": doc("final_bill"), "b.pdf": doc("discharge_summary"), "c.pdf": doc("investigation_report")}


# ---- test data ----
def test_policy_mismatch_exists_for_discharge(lib):              # issue 4
    assert case(lib, "policy_mismatch", DIS)
    assert {r["fault"] for r in key(lib).values() if r["request_type"] == DIS} == set(gen.BLOCK)


def test_fill_uses_the_folders_f1_made(tmp_path):                # issue 6: IDs out of step, types in any order
    for n in ("CR-0004_PREAUTH", "CR-0009_PREAUTH", "CR-0010_DISCHARGE"):
        (tmp_path / n).mkdir()
    gen.main([str(tmp_path), "--fill"])
    assert {k: v["request_type"] for k, v in key(tmp_path).items()} == \
           {"CR-0004": "PREAUTH", "CR-0009": "PREAUTH", "CR-0010": DIS}
    with pytest.raises(SystemExit):
        gen.main([str(tmp_path), "--fill"])                      # never overwrites documents


def test_start_number_and_clash(tmp_path):                       # issue 6
    gen.main([str(tmp_path), "4", "--start", "5"])
    assert list(key(tmp_path)) == ["CR-0005", "CR-0006", "CR-0007", "CR-0008"]
    with pytest.raises(SystemExit):
        gen.main([str(tmp_path), "4", "--start", "8"])


# ---- re-checks ----
def test_second_run_changes_nothing(lib, capsys):
    before = chk.load_rows(lib / "AI_Checks.xlsx")
    capsys.readouterr()
    chk.main(str(lib))
    assert "0 checked, 32 unchanged" in capsys.readouterr().out
    assert chk.load_rows(lib / "AI_Checks.xlsx") == before


def test_deleting_a_pdf_triggers_a_check(lib):                   # issue 5
    rid, folder = case(lib, "none")
    (folder / "doc01.pdf").unlink()
    chk.main(str(lib))
    assert row(lib, rid)["CheckStatus"] == "Incomplete"
    assert row(lib, rid)["FirstCheckStatus"] == "Complete"       # issue 15: first result is kept


def test_deleting_all_pdfs(lib):                                 # issue 5
    rid, folder = case(lib, "none")
    for p in folder.glob("*.pdf"):
        p.unlink()
    chk.main(str(lib))
    assert row(lib, rid)["CheckStatus"] == "NotChecked" and row(lib, rid)["Reason"]


def test_new_file_with_old_date_triggers_a_check(lib):           # issue 11
    rid, folder = case(lib, "missing_doc", DIS)
    missing = key(lib)[rid]["expected_missing"]
    good = chk.read_pdf(sorted(folder.glob("*.pdf"))[-1])
    nm = chk.mock({"x": good}).documents[0].patient_name
    pols = [d.policy_number for d in chk.mock({p.name: chk.read_pdf(p) for p in folder.glob("*.pdf")}).documents
            if d.policy_number]
    gen.pdf(folder / "late.pdf", doc(missing, nm, pols[0]))
    os.utime(folder / "late.pdf", (1, 1))
    chk.main(str(lib))
    assert row(lib, rid)["CheckStatus"] == "Complete"
    assert row(lib, rid)["FirstCheckStatus"] == "Incomplete" and row(lib, rid)["FirstMissingDocs"] == missing


def fake_gemini(monkeypatch, fn=None):
    monkeypatch.setattr(chk, "MODE", "gemini")
    monkeypatch.setenv("GEMINI_API_KEY", "test")
    monkeypatch.setattr(chk, "classify", fn or chk.mock)


def test_switching_mode_rechecks_everything(lib, monkeypatch):   # issue 5
    fake_gemini(monkeypatch)
    chk.main(str(lib))
    assert {r["Mode"] for r in chk.load_rows(lib / "AI_Checks.xlsx").values()} == {"gemini"}


def test_no_key_stops_with_a_clear_message(lib, monkeypatch):
    monkeypatch.setattr(chk, "MODE", "gemini")
    monkeypatch.setenv("GEMINI_API_KEY", "paste-your-key-here")
    with pytest.raises(SystemExit, match="GEMINI_API_KEY"):
        chk.main(str(lib))


def test_one_failed_case_does_not_stop_the_rest(lib, monkeypatch):
    calls = []

    def flaky(texts):
        calls.append(1)
        if len(calls) == 1:
            raise ValueError("bad answer")
        return chk.mock(texts)
    fake_gemini(monkeypatch, flaky)
    assert chk.main(str(lib)) == 1
    modes = [r["Mode"] for r in chk.load_rows(lib / "AI_Checks.xlsx").values()]
    assert modes.count("mock") == 1                              # the failed case is still waiting
    with pytest.raises(SystemExit, match="mix"):
        ev.report(str(lib))                                      # and mixed results can't be scored
    assert chk.main(str(lib)) == 0                               # the next run picks it up


# ---- rules ----
def test_clean_case_is_complete():
    assert judge(CLEAN)["CheckStatus"] == "Complete" and judge(CLEAN)["Reason"] == ""


def test_no_false_complete_when_details_are_not_read():          # issue 10
    ext = chk.CaseExtraction(documents=[chk.DocInfo(file_name=f, doc_type=t) for f, t in
                                        zip(CLEAN, ["final_bill", "discharge_summary", "investigation_report"])])
    r = chk.decide(DIS, ext, CLEAN, [])
    assert r["CheckStatus"] == "NeedsReview" and "patient name not found in final_bill" in r["Reason"]


def test_invented_name_is_not_trusted():                         # issue 10
    ext = chk.mock(CLEAN)
    texts = dict(CLEAN, **{"c.pdf": doc("investigation_report", name="")})
    r = chk.decide(DIS, ext, texts, [])                          # AI says Asha Rao; the document doesn't
    assert r["CheckStatus"] == "NeedsReview" and "investigation_report" in r["Reason"]


def test_ai_skipping_a_document_is_flagged():
    ext = chk.mock(CLEAN)
    ext.documents.pop()
    assert "no result for c.pdf" in chk.decide(DIS, ext, CLEAN, [])["Reason"]


@pytest.mark.parametrize("name", ["Mrs. Asha Rao", "ASHA RAO", "Rao Asha", "Smt. Asha  Rao"])
def test_same_person_written_differently(name):                  # issue 12
    assert judge(dict(CLEAN, **{"b.pdf": doc("discharge_summary", name)}))["CheckStatus"] == "Complete"


@pytest.mark.parametrize("name", ["Neha Rao", "A. Rao", "Asha Roy"])
def test_different_or_short_name_still_flagged(name):            # issue 12: the fix must not hide real mismatches
    assert judge(dict(CLEAN, **{"b.pdf": doc("discharge_summary", name)}))["Mismatches"]


def test_unreadable_file_is_not_called_missing():                # issue 9
    two = {k: v for k, v in CLEAN.items() if k != "b.pdf"}
    r = judge(two, unreadable=["b.pdf"])
    assert r["CheckStatus"] == "NeedsReview" and r["MissingDocs"] == "" and "could not read b.pdf" in r["Reason"]


def test_extra_document_gives_a_reason():                        # issue 13
    r = judge(dict(CLEAN, **{"x.pdf": "PARKING RECEIPT\nVehicle 1, level 2, paid"}))
    assert r["CheckStatus"] == "NeedsReview" and "x.pdf is not a recognised" in r["Reason"]


def test_every_alert_has_a_reason(lib):                          # issue 13
    for r in chk.load_rows(lib / "AI_Checks.xlsx").values():
        assert (r["CheckStatus"] == "Complete") == (not r["Reason"])


def test_empty_folder_is_ignored_and_two_folders_are_flagged(lib):
    (lib / "CR-0099_PREAUTH").mkdir()
    rid, folder = case(lib, "none")
    other = "PREAUTH" if folder.name.endswith(DIS) else DIS
    shutil.copytree(folder, lib / f"{rid}_{other}")
    chk.main(str(lib))
    assert "CR-0099" not in chk.load_rows(lib / "AI_Checks.xlsx")
    assert "two folders" in row(lib, rid)["Reason"]
    assert row(lib, rid)["RequestType"] == "DISCHARGE + PREAUTH"  # v2.1: doesn't silently pick one


def test_32_cases_give_every_fault_equally(tmp_path):            # v2.1
    for seed in range(10):
        d = tmp_path / str(seed)
        gen.main([str(d), "--seed", str(seed)])
        faults = [r["fault"] for r in key(d).values()]
        assert {f: faults.count(f) for f in set(faults)} == {f: 4 * gen.BLOCK.count(f) for f in gen.BLOCK}


def test_long_reason_is_kept_and_scored(lib):                    # v2.1: the reason was cut at 250 characters
    texts = {f"a_long_file_name_{t}.pdf": doc(t, name="", pol="") for t in gen.TEXT if t != "preauth_form"}
    r = judge(texts, unreadable=["ward_scan_1.pdf", "ward_scan_2.pdf"])
    assert len(r["Reason"]) > 250 and r["Reason"].endswith("not found in pharmacy_bill")
    rows = chk.load_rows(lib / "AI_Checks.xlsx")
    rid = case(lib, "missing_detail")[0]
    rows[rid]["Reason"] = "x is not a recognised document type; " * 20 + "patient name not found in id_proof"
    chk.save_rows(lib / "AI_Checks.xlsx", rows)
    assert "Name or policy number absent 4 100% (4/4) 100% (4/4)" in " ".join(ev.report(str(lib))[0].split())


# ---- accuracy report ----
def test_report_catches_wrong_answers(lib):                      # issue 9
    rows = chk.load_rows(lib / "AI_Checks.xlsx")
    a, b = case(lib, "name_mismatch")[0], case(lib, "none")[0]
    gone = case(lib, "missing_doc")[0]
    rows[a].update(CheckStatus="Complete", Mismatches="", Reason="")                       # one miss
    rows[b].update(CheckStatus="NeedsReview", Mismatches="patient name differs across documents")   # one false alarm
    del rows[gone]
    chk.save_rows(lib / "AI_Checks.xlsx", rows)
    text, _ = ev.report(str(lib))
    assert f"wrongly marked Complete: 1 of 19 -> {a}" in text
    assert "Patient name mismatch 4 75% (3/4) 75% (3/4)" in " ".join(text.split())
    assert "Status accuracy: 93.5% (29/31)" in text and f"NOT SCORED (no check result): {gone}" in text
