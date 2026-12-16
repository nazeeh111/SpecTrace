from hashlib import sha256

import pytest

from spectrace.app import Session, page
from spectrace.cli import main
from spectrace.codec import Invalid, canonical, loads, save
from spectrace.demo import example
from spectrace.imports import assemble, import_board, import_document, pio_pulses
from spectrace.replay import verify


def test_connections(tmp_path):
    p = tmp_path / "b.kicad_pcb"
    p.write_text("""(kicad_pcb (net 1 "sync out")
    (footprint "logic:5" (property "Reference" "U3") (property "Value" "BUF")
        (pad "1" smd rect (net 1 "sync out") (pinfunction "Y")))
    (footprint "adc:8" (fp_text reference "U4") (pad "2" smd rect (net 1))))""")
    b = import_board(p, "U3")
    assert b["connections"] == {"1": {"net": "sync out", "peers": ["U4.2"], "role": "Y"}}
    assert b["netlist_sha256"] == sha256(p.read_bytes()).hexdigest()
    p = tmp_path / "x.xml"
    p.write_text(
        '<export><components><comp ref="U3"><footprint>logic:5</footprint></comp></components><nets><net name="sync out"><node ref="U3" pin="1"/><node ref="U4" pin="2"/></net></nets></export>'
    )
    assert import_board(p, "U3", {"1": "Y"})["connections"] == b["connections"]
    p.write_text("<!DOCTYPE a><export/>")
    with pytest.raises(Invalid):
        import_board(p, "U3")


def test_assembly(tmp_path):
    p = example("sync")
    b = p["board"]
    csv = ["ref,pin,net,role,footprint,value"]
    for k, x in b["connections"].items():
        csv.append(",".join([b["ref"], k, x["net"], x["role"], b["footprint"], p["incumbent"]]))
        for peer in x["peers"]:
            csv.append(",".join([*peer.split("."), x["net"], "", "", ""]))
    data = tmp_path / "position.csv"
    data.write_text("\n".join(csv))

    def emit(name, d):
        path = tmp_path / name
        save(path, d)
        return path

    identity = {
        **{k: p[k] for k in ("id", "candidate", "incumbent")},
        "profile": b["profile"],
        "ref": b["ref"],
    }
    rebuilt = assemble(
        emit("id", identity),
        data,
        emit("op", {"fixed": b["fixed"], "modes": b["modes"]}),
        emit("fw", b["firmware"]),
        [emit(d["id"], d) for d in p["documents"]],
    )
    for point in b["connections"].values():
        point["peers"].sort()
    assert rebuilt["board"]["connections"] == b["connections"]
    assert rebuilt["privacy"] == "private" and not rebuilt["reviews"]
    with pytest.raises(Invalid):
        import_board(data, "U99")


def test_pio(tmp_path):
    p = tmp_path / "ws2812.pio"
    p.write_text(""".program ws2812
.define public T1 3
.define public T2 3
.define public T3 4
.wrap_target
bitloop:
out x, 1 side 0 [T3 - 1]
jmp !x do_zero side 1 [T1 - 1]
do_one:
jmp bitloop side 1 [T2 - 1]
do_zero:
nop side 0 [T2 - 1]
.wrap""")
    assert pio_pulses(p, "0.8 MHz")["t1l"] == "500 ns"
    p.write_text(p.read_text().replace("nop", "set"))
    with pytest.raises(Invalid):
        pio_pulses(p, "0.8 MHz")


def test_stage_document(tmp_path):
    p = tmp_path / "notice.txt"
    p.write_text("page one\fpage two")
    result = import_document(p, doc_id="T", revision="A", date="2026-01", kind="notice", applies=["*"])
    assert result["document"]["status"] == "pending"
    assert not result["document"]["rows"]
    assert result["pages"][-1]["page"] == 2


def test_report_and_local(tmp_path):
    file = tmp_path / "report.html"
    data = example("sync")
    data["title"] = "</script><script>alert(1)</script>"
    out = page([data])
    assert data["title"] not in out and "data:font/woff2" in out
    assert main(["report", "-o", str(file)]) == 0
    assert "Content-Security-Policy" in file.read_text() and file.stat().st_mode & 0o077 == 0
    assert main(["report", "-o", str(file)]) == 2
    session = Session([data])
    raw = canonical(data).encode()
    host = "127.0.0.1:8888"
    origin = "http://" + host
    updated = loads(session.compute(origin, host, session.token, raw))
    assert verify(updated)["endorsed"]
    assert updated["payload"]["case"]["privacy"] == "private"
    assert updated == loads(session.compute(origin, host, session.token, canonical(updated).encode()))
    with pytest.raises(Invalid):
        session.compute("https://example.org", host, session.token, raw)
    with pytest.raises(Invalid):
        session.compute(origin, host, "wrong", raw)
    with pytest.raises(Invalid):
        session.compute(origin, host, session.token, b"{}")


def test_no_listener_fallback(tmp_path, monkeypatch):
    from spectrace import app

    monkeypatch.chdir(tmp_path)

    def denied(*args):
        raise PermissionError()

    monkeypatch.setattr(app, "ThreadingHTTPServer", denied)
    p = example("corrected")
    p["privacy"] = "private"
    assert Session([p]).route != "/"
    app.serve([p], browser=False)
    files = list((tmp_path / "local").glob("spectrace-*.html"))
    assert len(files) == 1 and "E1#1" in files[0].read_text()
    assert files[0].stat().st_mode & 0o077 == 0


def test_attach_without_silent_approval():
    from spectrace.app import render

    bundle = render(example("sync"))
    s = Session([bundle])
    host = "127.0.0.1:7788"

    def request(action, **data):
        return loads(s.compute("http://" + host, host, s.token, canonical(data).encode(), action))

    author = {
        "role": "candidate",
        "reviewer": "Fixture author",
        "reason": "Inspect corrected limit",
        "checked": True,
    }
    pending = request(
        "/attach", snapshot=bundle, document=canonical({**example("E1"), "status": "pending"})
    )
    assert verify(pending)["candidate"]["status"] == "unknown"
    with pytest.raises(Invalid):
        request("/attest", snapshot=pending, **author)
    new = request("/attach", snapshot=bundle, document=canonical(example("E1")))
    closed = request("/attest", snapshot=new, **author)
    assert not verify(closed)["endorsed"]
    assert verify(closed)["candidate"]["limiting"]["margin"] == "-1.5"
    assert verify(bundle)["endorsed"]
    with pytest.raises(Invalid):
        request("/attest", snapshot=new, **{**author, "checked": False})


def test_only_exact_pending_source_can_be_completed(tmp_path):
    from spectrace.engine import evaluate
    from spectrace.imports import attach

    p = tmp_path / "notice.txt"
    p.write_text("Reviewed fictional E1")
    staged = import_document(
        p, doc_id="E1", revision="1", date="2026-01-02", kind="erratum", applies=["DEMO-G12-Q5"]
    )
    pending = attach(example("sync"), staged)
    validated = {**staged["document"], "rows": example("E1")["rows"], "status": "validated"}
    changed = attach(pending, validated)
    assert pending["documents"][-1]["status"] == "pending"
    assert changed["documents"][-1]["status"] == "validated"
    assert evaluate(pending)["candidate"]["status"] == "unknown"
    assert evaluate(changed)["candidate"]["limiting"]["margin"] == "-1.5"
    assert changed["privacy"] == "private"
    with pytest.raises(Invalid, match="Duplicate"):
        attach(changed, validated)
    for alteration in (
        {"revision": "B"},
        {"applies": ["ANOTHER-PART"]},
        {"kind": "notice"},
        {"date": "2026-03-03"},
        {"source": "local:" + "b" * 64, "sha256": "b" * 64},
        {"status": "pending"},
    ):
        with pytest.raises(Invalid, match="Duplicate"):
            attach(pending, {**validated, **alteration})


def test_in_memory_file_ingest():
    from base64 import b64encode

    from spectrace.app import render

    initial = example("sync")
    host = "127.0.0.1:3909"
    session = Session([initial])
    original = render(initial)

    def submit(fmt, file, **fields):
        raw = file.encode() if isinstance(file, str) else file
        request = {
            "form": {"format": fmt, **fields},
            "content": b64encode(raw).decode(),
            "snapshot": original,
        }
        reply = loads(
            session.compute(
                "http://" + host, host, session.token, canonical(request).encode(), "/import"
            )
        )
        assert not verify(reply["snapshot"])["endorsed"]
        assert reply["snapshot"]["payload"]["case"]["privacy"] == "private"
        return reply

    b = initial["board"]
    op = {"fixed": b["fixed"], "modes": b["modes"]}
    for kind, raw in [("conditions", op), ("firmware", b["firmware"])]:
        preview = submit(kind, canonical(raw))["snapshot"]["payload"]
        assert preview["case"]["board"] == b
        assert preview["case"]["reviews"] == {}
        assert preview["result"]["incumbent"]["status"] == "unknown"
    op["fixed"]["delay_budget"] = "9 ns"
    trial = submit("conditions", canonical(op))
    assert verify(trial["snapshot"])["candidate"]["limiting"]["margin"] == "-0.5"
    source = b"New restriction\fNo support for operation."
    trial = submit(
        "source", source, id="EX", date="2026-10", revision="D", applies="candidate", kind="erratum"
    )
    assert trial["staged"]["document"]["sha256"] == sha256(source).hexdigest()
    assert len(trial["staged"]["pages"]) == 2
    assert trial["staged"]["document"]["applies"] == [initial["candidate"]]
    assert verify(trial["snapshot"])["incumbent"]["status"] == "supported"
    assert verify(trial["snapshot"])["candidate"]["status"] == "unknown"
    csv = "ref,pin,net,role,footprint,value\nU4,1,DATA,A,S5,B\nP1,1,DATA,A,PAD,P"
    conn = submit("connections", csv, ref="U4", suffix=".csv")
    pcb = conn["snapshot"]["payload"]["case"]["board"]
    assert pcb["connections"] == {"1": {"role": "A", "net": "DATA", "peers": ["P1.1"]}}
    assert pcb["netlist_sha256"] == sha256(csv.encode()).hexdigest()
    with pytest.raises(Invalid):
        submit("connections", csv, ref="U4", suffix="../bad")
    with pytest.raises(Invalid):
        submit("firmware", '{"rate":"5 Hz","rate":"100 Hz"}')
    with pytest.raises(Invalid):
        submit("conditions", '{"fixed":{}}')
    with pytest.raises(Invalid):
        submit("pio", "test", rate="800 kHz")
    assert verify(original)["endorsed"]


@pytest.mark.parametrize("profile", ["logic", "pixel", "spi-target", "spi-adc", "i2c", "repeater"])
def test_from_blank_position(profile, tmp_path):
    from spectrace.codec import read
    from spectrace.profiles import FW_FIELDS, PROFILES

    target = tmp_path / "new.json"
    assert (
        main(
            [
                "new",
                "Test position",
                "--ref",
                "U16",
                "--profile",
                profile,
                "--incumbent",
                "Installed Q1",
                "--candidate",
                "Candidate R3",
                "-o",
                str(target),
            ]
        )
        == 0
    )
    case = read(target)
    assert not case["documents"] and not case["reviews"] and case["privacy"] == "private"
    board = case["board"]
    assert board["connections"] == {} and board["footprint"] is None
    assert not any(v is not None for v in (*board["fixed"].values(), *board["firmware"].values()))
    for duty in PROFILES[profile]:
        if duty.field in FW_FIELDS:
            assert duty.field in board["firmware"]
        elif duty.field not in ("footprint", "pins"):
            assert duty.field in board["fixed"] or duty.field in board["modes"][0]
    if profile == "repeater":
        assert {"b_capacitance", "b_receiver_high", "b_bus_leak", "b_pullup", "rise_window"} <= board[
            "fixed"
        ].keys()
    session = Session([example("sync")])
    host = "127.0.0.1:1234"
    raw = canonical(
        {**{k: case[k] for k in ("id", "incumbent", "candidate")}, "profile": profile, "ref": "U16"}
    )
    bundle = loads(session.compute("http://" + host, host, session.token, raw.encode(), "/new"))
    assert bundle["payload"]["case"] == case
    result = verify(bundle)
    assert not result["endorsed"]
    for role in ("candidate", "incumbent"):
        assert result[role]["status"] == "unknown"
        assert result[role]["counts"]["supported"] == 0
    disposition = {
        "snapshot": bundle,
        "role": "candidate",
        "checked": True,
        "reviewer": "Reviewer",
        "reason": "Test",
    }
    with pytest.raises(Invalid, match="datasheet"):
        session.compute(
            "http://" + host, host, session.token, canonical(disposition).encode(), "/attest"
        )


def test_cli_distinguishes_printed_and_pdf_pages(tmp_path, capsys):
    case = tmp_path / "pixel.json"
    save(case, example("pixel"))
    assert main(["check", str(case), "--all"]) == 0
    text = capsys.readouterr().out
    assert "PDF page 593" in text and "#page=593" in text and "p. 592" in text
    save(case, example("corrected"))
    assert main(["check", str(case)]) == 0
    assert "replaces DEMO-G12-Q5#27" in capsys.readouterr().out
