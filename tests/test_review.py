"""Prompts and reviewed facts are different data products."""

import json
import subprocess
import sys
from copy import deepcopy

import pytest

from spectrace.cli import main
from spectrace.codec import Invalid, canonical, read, save
from spectrace.demo import example
from spectrace.engine import evaluate
from spectrace.extract import extract, extract_tables, request_material
from spectrace.imports import import_document
from spectrace.workflow import adjudicate, proposal_id


def stage(root):
    raw = root / "F1.txt"
    raw.write_text(
        "Table 2\nSymbol | Min | Typ | Max | Unit | Conditions\nTpd | | 7 | 11.5 | ns | CL at most 35 pF\n\fFootnote (1): entire envelope"
    )
    return import_document(
        raw, doc_id="E2", revision="2", date="2026-01-04", kind="erratum", applies=["DEMO-G12-Q5"]
    )


def get_decision(pending):
    accepted = deepcopy(pending["proposals"][1]["claim"])
    accepted["replaces"] = "DEMO-G12-Q5#27"
    accepted["cite"].update(table="Table 2", notes=["p. 2 (1) · entire envelope"])
    return {
        "proposal": pending["proposal"],
        "reviewer": "Test engineer",
        "reason": "Checked the staged fixture and footnote",
        "coverage_checked": True,
        "rows": [
            {"id": 1, "action": "reject", "reason": "Typical"},
            {
                "id": 2,
                "action": "correct",
                "reason": "Attach the prior cell and footnote",
                "claim": accepted,
            },
        ],
    }


def test_guard_consent(tmp_path, monkeypatch):
    data = stage(tmp_path)
    url = "https://example.invalid/v1/chat/completions"
    raw, token = request_material(data, url, "model")
    assert data["pages"][0]["text"] in json.loads(raw)["messages"][0]["content"].replace("\\n", "\n")

    def fail(*args):
        raise AssertionError("Network call reached")

    monkeypatch.setattr("spectrace.extract._post", fail)
    for target, model, auth in [
        (url, "model", None),
        (url + "2", "model", token),
        (url, "other", token),
    ]:
        with pytest.raises(Invalid, match="consent"):
            extract(data, endpoint=target, model=model, consent=auth)
    data["pages"][-1]["text"] += " changed"
    with pytest.raises(Invalid, match="consent"):
        extract(data, endpoint=url, model="model", consent=token)
    for uri in (
        "http://example.org/api",
        "https://user:key@example.org/api",
        "https://example.org/api?secret=x",
    ):
        with pytest.raises(Invalid):
            request_material(data, uri, "model")


def test_table_review(tmp_path):
    data = stage(tmp_path)
    rows = extract_tables(data["pages"])
    assert [r["grade"] for r in rows] == ["typical", "max"]
    props = {
        "document": data["document"],
        "source": "fixture",
        "proposals": [{"claim": r, "id": i} for i, r in enumerate(rows, 1)],
    }
    d = get_decision({**props, "proposal": proposal_id(props)})
    assert adjudicate(props, d)["rows"][0]["value"] == "11.5 ns"
    for bad in ({"proposal": "old"}, {"coverage_checked": False}, {"rows": []}, {"reviewer": ""}):
        with pytest.raises(Invalid):
            adjudicate(props, {**d, **bad})


def test_refresh_uncited(tmp_path):
    p = example("sync")
    data = tmp_path / "changed.txt"
    data.write_text("An uncited new restriction on another page")
    source = tmp_path / "original.json"
    save(source, p)
    updated = tmp_path / "out.json"
    assert (
        main(
            [
                "refresh",
                str(source),
                p["candidate"],
                str(data),
                "--revision",
                "A",
                "--date",
                "2025-05-12",
                "-o",
                str(updated),
            ]
        )
        == 0
    )
    assert read(source) == p
    assert evaluate(read(updated))["candidate"]["status"] == "unknown"
    assert evaluate(read(updated))["incumbent"]["status"] == "supported"


def test_interrupt_in_another_process(tmp_path):
    pytest.importorskip("langgraph.checkpoint.sqlite")
    staged = tmp_path / "source.json"
    db = tmp_path / "graph.sqlite"
    data = stage(tmp_path)
    save(staged, data)

    def invoke(*args, name="state", success=True):
        file = tmp_path / (name + ".json")
        r = subprocess.run(
            [sys.executable, "-m", "spectrace", *map(str, args), "-o", str(file)],
            text=True,
            capture_output=True,
            check=False,
        )
        if not success:
            assert r.returncode != 0
            return
        assert r.returncode == 0, r.stderr
        return read(file)

    pending = invoke("propose", staged, db, "review-A")
    assert pending == invoke("resume", db, "review-A")
    assert pending["document"]["status"] == "pending" and pending["document"]["rows"] == []
    assert len(pending["proposals"]) == 2
    data["pages"][1]["text"] += "more"
    save(staged, data)
    invoke("propose", staged, db, "review-A", success=False)
    receipt = get_decision(pending)
    path = tmp_path / "review.json"
    save(path, {**receipt, "proposal": "wrong"})
    invoke("resume", db, "review-A", "--decision", path, success=False)
    assert pending == invoke("resume", db, "review-A")
    save(path, receipt)
    doc = invoke("resume", db, "review-A", "--decision", path)
    assert doc == invoke("resume", db, "review-A")
    assert doc["status"] == "validated" and len(doc["rows"]) == 1
    p = example("sync")
    p["documents"].append(doc)
    assert evaluate(p)["candidate"]["limiting"]["margin"] == "-1.5"
    save(path, {**receipt, "reviewer": "Different reviewer"})
    invoke("resume", db, "review-A", "--decision", path, success=False)


def test_consent_model_invocation(tmp_path, monkeypatch):
    pytest.importorskip("langchain_core")
    data = stage(tmp_path)
    endpoint = "https://example.invalid/v1/chat/completions"
    raw, consent = request_material(data, endpoint, "local-test")
    seen = []

    def mock(url, body, key):
        seen.append((url, body))
        return canonical(extract_tables(data["pages"]))

    monkeypatch.setattr("spectrace.extract._post", mock)
    proposals = extract(data, endpoint=endpoint, model="local-test", consent=consent)
    assert seen == [(endpoint, raw)] and len(proposals["proposals"]) == 2


def test_actual_pdf(tmp_path):
    pytest.importorskip("pdfplumber")
    # Construct a valid single-page test PDF from a minimal set of PDF objects.
    body = b"BT /F1 10 Tf 10 140 Td (Symbol | Min | Max | Unit | Conditions) Tj 0 -14 Td (Tpd | | 11.5 | ns | CL 35 pF) Tj ET"
    objs = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 430 200] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>",
        b"<< /Length %d >>\nstream\n%s\nendstream" % (len(body), body),
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Courier >>",
    ]
    raw = b"%PDF-1.4\n"
    offsets = []
    for i, blob in enumerate(objs, 1):
        offsets.append(len(raw))
        raw += b"%d 0 obj\n%s\nendobj\n" % (i, blob)
    at = len(raw)
    raw += b"xref\n0 6\n0000000000 65535 f \n"
    for pos in offsets:
        raw += b"%010d 00000 n \n" % pos
    raw += b"trailer\n<< /Size 6 /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % at
    path = tmp_path / "test.pdf"
    path.write_bytes(raw)
    data = import_document(
        path, doc_id="F2", revision="B", date="2025-01", kind="datasheet", applies=["X"]
    )
    assert "11.5" in data["pages"][0]["text"]
    assert extract_tables(data["pages"])[0]["value"] == "11.5 ns"


def test_unruled_table_and_uncited_warning():
    from spectrace.layout import flags

    pg = {
        "page": 4,
        "text": "Electrical Characteristics\nParameter              MIN      TYP       MAX   UNIT\nVDD     Supply         1.65     1.8       1.95  V\n(1) Check start-up.\nThis variant does not\nsupport stretching.",
    }
    proposals = extract_tables([pg])
    assert [x["value"] for x in proposals] == ["1.65 V", "1.8 V", "1.95 V"]
    assert proposals[-1]["cite"]["notes"] == ["(1) Check start-up."]
    assert flags([pg])[0]["line"] == 5
    assert flags([{"page": 2, "text": ""}])[0]["line"] == 0


def test_blank_form_cannot_authorize(tmp_path):
    from spectrace.workflow import review_form

    data = stage(tmp_path)
    props = {
        "document": data["document"],
        "source": "fixture",
        "proposals": [{"claim": r, "id": i} for i, r in enumerate(extract_tables(data["pages"]), 1)],
    }
    pending = {**props, "proposal": proposal_id(props)}
    form = review_form(pending)
    assert len(form["rows"]) == 2 and not form["coverage_checked"]
    with pytest.raises(Invalid):
        adjudicate(props, form)
    resolved = get_decision(pending)
    resolved["rows"][1]["action"] = "accept"
    with pytest.raises(Invalid, match="correct"):
        adjudicate(props, resolved)


def test_warning_needs_a_separate_decision(tmp_path):
    from spectrace.layout import flags
    from spectrace.workflow import review_form

    data = stage(tmp_path)
    data["pages"][1]["text"] += "\nDo not use the part with the trigger enabled."
    props = {
        "document": data["document"],
        "source": "fixture",
        "proposals": [{"claim": r, "id": i} for i, r in enumerate(extract_tables(data["pages"]), 1)],
        "review_flags": flags(data["pages"]),
    }
    assert len(props["review_flags"]) == 1
    pause = {**props, "proposal": proposal_id(props)}
    decision = get_decision(pause)
    with pytest.raises(Invalid, match="restriction"):
        adjudicate(props, decision)
    flag = review_form(pause)["flags"][0]
    response = {**flag, "action": "included", "row": 2, "reason": "Added the overlooked restriction"}
    for bad in (
        flag,
        {**response, "id": "old"},
        {**response, "row": True},
        {**response, "row": 0},
        response,
    ):
        with pytest.raises(Invalid):
            adjudicate(props, {**decision, "flags": [bad]})
    ban = {
        "key": "ban",
        "grade": "statement",
        "value": "Trigger mode prohibited",
        "cite": {
            "page": 2,
            "table": "Application restrictions",
            "column": "Text",
            "header": "Operation",
            "row": "Trigger mode",
            "notes": [],
        },
    }
    doc = adjudicate(props, {**decision, "flags": [response], "additional": [ban]})
    assert doc["review_record"]["decision"]["flags"][0]["row"] == 2
    pack = example("sync")
    pack["documents"].append(doc)
    failed = evaluate(pack)["candidate"]["limiting"]
    assert (failed["key"], failed["refs"]) == ("ban", ["E2#2"])
    excluded = {
        **flag,
        "action": "excluded",
        "reason": "Feature excluded on a separately inspected build",
    }
    assert adjudicate(props, {**decision, "flags": [excluded]})["rows"] == doc["rows"][:1]
