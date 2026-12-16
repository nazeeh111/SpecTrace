"""Regression cases include counterexamples from an independent packet review."""

from copy import deepcopy
from fractions import Fraction

import pytest

from spectrace.codec import Invalid, canonical, loads
from spectrace.demo import drill, example
from spectrace.engine import evaluate, rc_rise
from spectrace.evidence import review, scope_id
from spectrace.replay import incremental, replay, seal, verify
from spectrace.units import board_value, quantity


def signed(case):
    for role in ("candidate", "incumbent"):
        part = case[role]
        review(case, part, "Test bench", "Controlled test input", scope_id(case, part))
    return case


def claim(case, key):
    return next(x for x in case["documents"][1]["rows"] if x["key"] == key)


def result(case):
    return evaluate(signed(case))["candidate"]


def row(case, key):
    return next(x for x in result(case)["requirements"] if x["key"] == key)


def restriction(case, when=None):
    entry = deepcopy(claim(case, "boot"))
    entry.update(key="ban", value="Not allowed", when=when or {})
    doc = {**example("E1"), "kind": "notice", "id": "N", "rows": [entry]}
    case["documents"].append(doc)
    return doc


def test_drill(tmp_path):
    d = drill(tmp_path)
    assert [d[s]["margin"] for s in ("before", "after")] == ["0.5", "-1.5"]
    assert d["affected"] == {"reused": ["incumbent"], "recomputed": ["candidate"]}
    assert d["unrelated"]["recomputed"] == []
    assert "1.5 ns" in d["change"]
    assert len(list(tmp_path.glob("*.replay.json"))) == 4


def test_every_required_claim_is_mandatory():
    count = len(example("sync")["documents"][1]["rows"])
    for i in range(count):
        p = example("sync")
        removed = p["documents"][1]["rows"].pop(i)
        assert result(p)["status"] == "unknown", removed["key"]


@pytest.mark.parametrize("field", ["firmware", "fixed", "connections", "ref", "footprint"])
def test_omissions_cannot_shrink_scope(field):
    p = example("sync")
    del p["board"][field]
    assert result(p)["status"] != "supported"


@pytest.mark.parametrize("grade", ["typical", "absolute", "simulated", "example", "min", "guess"])
def test_wrong_grade(grade):
    p = example("sync")
    claim(p, "delay_max")["grade"] = grade
    assert result(p)["status"] == "unknown"


@pytest.mark.parametrize(
    ("key", "value"),
    [
        ("header", "SIMULATED ONLY"),
        ("column", "MIN"),
        ("notes", ["Typical only. No guaranteed maximum."]),
        ("column", "TYP"),
        ("column", ""),
        ("page", 0),
        ("table", "Absolute Maximum Ratings"),
        ("row", ""),
    ],
)
def test_bad_cell(key, value):
    p = example("sync")
    claim(p, "delay_max")["cite"][key] = value
    assert result(p)["status"] == "unknown"


def test_board_cannot_authorize_device():
    p = example("sync")
    r = claim(p, "delay_max")
    p["documents"][1]["rows"].remove(r)
    p["documents"].append({**example("E1"), "rows": [r], "kind": "board"})
    assert result(p)["status"] == "unknown"


def test_conflict_and_equivalence():
    p = example("sync")
    x = deepcopy(claim(p, "delay_max"))
    p["documents"][1]["rows"].append(x)
    x["value"] = "9500 ps"
    assert result(p)["status"] == "supported"
    x["value"] = "11 ns"
    assert result(p)["status"] == "conflicting"
    x["when"] = {"temperature": {"range": "75..85 C", "unit": "C"}}
    assert result(p)["status"] == "supported"
    x["when"]["temperature"]["range"] = "60..85 C"
    assert result(p)["status"] == "unknown"


def test_duplicate_ids_fail():
    case = example("sync")
    case["documents"] *= 2
    with pytest.raises(Invalid):
        evaluate(case)
    with pytest.raises(Invalid):
        loads('{"a":1,"a":2}')


def test_independent():
    p = example("sync")
    p["documents"][0]["rows"][26]["value"] = "99 ns"
    r = evaluate(signed(p))
    assert r["incumbent"]["status"] == "failed" and r["endorsed"]
    p["candidate"] += "R"
    assert not evaluate(p)["endorsed"]


def test_units_and_affine():
    assert quantity("3.3 V", "V") == quantity("3300 mV", "V")
    assert quantity("1000 μA", "mA") == quantity("0.001 A", "mA")
    assert quantity("1 kΩ", "ohm").lo == 1000
    b = {
        "rail": {"nominal": "5 V", "tolerance": "5%"},
        "high": {"of": "rail", "scale": "1", "offset": "-400 mV"},
    }
    gap = board_value(b, "high", "V") - quantity({"of": "rail", "scale": "0.7"}, "V", "threshold", b)
    assert gap.describe() == "1.025..1.175 V"
    for v in ["5 ns", "inf V", "5 v", "7..3 V", None, False]:
        with pytest.raises(Invalid):
            quantity(v, "V")
    b["rail"] = {"of": "high", "scale": "1"}
    with pytest.raises(Invalid):
        board_value(b, "rail", "V")


def test_names_do_not_create_correlation():
    p = example("sync")
    b = p["board"]["fixed"]
    b.update(driver_high={"of": "vdd", "scale": "0", "offset": "2.95..3.05 V"})
    b["driver_high.offset"] = "2.9..3 V"
    claim(p, "vih")["value"] = {"of": "driver_high.offset", "scale": "1"}
    assert row(p, "vih")["margin"] == "-0.05"


def test_joint_modes():
    p = example("sync")
    p["board"]["modes"] = [
        {"name": "Cold", "vdd": "3.4 V", "temperature": "0 C"},
        {"name": "Hot", "vdd": "3.2 V", "temperature": "70 C"},
    ]
    restriction(p, {"vdd": "3.4 V", "temperature": "70 C"})
    assert result(p)["status"] == "supported"
    p["board"]["modes"][1]["vdd"] = "3.4 V"
    assert result(p)["status"] == "failed"


def test_stale_review():
    p = example("sync")
    old = evaluate(p)
    part = p["candidate"]
    stamp = scope_id(p, part)
    p["documents"][1]["sha256"] = "a" * 64
    with pytest.raises(Invalid):
        review(p, part, "X", "old review", stamp)
    assert not evaluate(p)["endorsed"]
    assert incremental(p, old)[0] == evaluate(p)
    signed(p)
    p["reviews"][part]["complete"] = False
    assert not incremental(p, evaluate(example("sync")))[0]["endorsed"]


def test_uncited_changes():
    p = example("sync")
    old = evaluate(signed(p))
    doc = restriction(p, {"name": "Sleep"})
    assert evaluate(p)["candidate"]["status"] == "unknown"
    assert result(p)["limiting"]["key"] == "delay_max"
    doc["rows"][0]["when"] = {}
    new, work = incremental(p, old)
    assert new == evaluate(p) and new["candidate"]["status"] == "failed"
    assert work["reused"] == ["incumbent"]


def test_wildcard():
    p = example("sync")
    old = evaluate(p)
    doc = restriction(p)
    doc["applies"] = ["*"]
    doc["rows"][0]["target"] = "*"
    assert result(p)["status"] == "failed"
    doc["applies"] = ["OTHER"]
    doc["rows"][0]["target"] = p["candidate"]
    with pytest.raises(Invalid):
        incremental(p, old)


@pytest.mark.parametrize(
    ("when", "expected"),
    [
        ({"rate": "2000 kHz"}, "failed"),
        ({"rate": "2 MHz"}, "failed"),
        ({"vdd": "3.3 V"}, "unknown"),
        ({"rate": "2 V"}, "unknown"),
        ({"missing": True}, "unknown"),
        ({"rate": "3 MHz"}, "supported"),
    ],
)
def test_guard(when, expected):
    p = example("corrected")
    p["documents"][2]["rows"][0]["when"] = when
    assert result(p)["status"] == expected


def test_supersession_date():
    p = example("corrected")
    claim(p, "delay_max")["value"] = "11.5 ns"
    p["documents"][2]["rows"][0]["value"] = "9 ns"
    for date in ("20250101", "2025-05", "2025-05-12", "2025-04-20"):
        p["documents"][2]["date"] = date
        assert result(p)["status"] != "supported"


def test_short_and_deterministic_replay():
    p = example("sync")
    c = p["board"]["connections"]
    c["5"] = {**c["3"], "role": "VDD"}
    assert result(p)["status"] != "supported"
    c["2"]["peers"] = []
    c["1"]["peers"] = []
    p["board"]["connections"] = dict(reversed(c.items()))
    assert verify(loads(canonical(seal(replay(p))))) == evaluate(p)


def test_false_counterfactual():
    p = example("sync")
    p["board"]["fixed"].update(driver_high="2.2 V", input_peak="2.205 V")
    assert "clears" not in result(p)["change"]
    p = example("sync")
    claim(p, "delay_max")["value"] = {"of": "delay_budget", "scale": "1", "offset": "-0.01 ns"}
    assert "Decrease" not in result(p)["change"]


def test_bus_leakage():
    assert 130 < rc_rise(Fraction("3.3"), 1000, 100, Fraction("0.5")).hi < 131
    assert 84 < rc_rise(Fraction("3.3"), 1000, 100, 0).hi < 85
    with pytest.raises(Invalid):
        rc_rise(Fraction("3.3"), 1000, 100, 1)


def test_unpowered_strict_load_and_pinout():
    p = example("sync")
    p["board"]["fixed"].update(off_peak="5 V", load_low="5 mA")
    assert row(p, "off_input_max")["margin"] == "-0.5"
    assert row(p, "iol_test")["margin"] == "-1"
    p["board"]["connections"]["1"]["role"] = "NC"
    assert row(p, "pins")["status"] != "supported"
    p = example("sync")
    claim(p, "delay_max")["relation"] = "strict"
    p["board"]["fixed"]["delay_budget"] = "9.5 ns"
    assert result(p)["status"] == "failed" and "more than 0" in result(p)["change"]


def test_real_examples():
    p = example("pixel")
    assert row(p, "vih")["margin"] == "-0.53"
    assert row(p, "t1l_min")["margin"] == "-80"
    assert row(p, "vdd_max")["status"] == "unknown"
    assert row(p, "iih_max")["status"] == "unknown"
    assert evaluate(example("pixel-shifted"))["candidate"]["status"] == "unknown"
    p["board"]["modes"][0]["vdd"] = "4.75..5.25 V"
    assert row(p, "vih")["status"] == "unknown"
    assert row(example("pca-d-plain"), "stretch")["status"] == "unknown"
    p = example("pca-e")
    assert row(p, "stretch")["status"] == "failed"
    assert row(p, "b_vilc")["margin"] == "0.05"
    p["board"]["fixed"]["b_accelerator"] = True
    assert row(p, "b_accelerator")["status"] == "failed"


def test_extra_requirements_survive_review():
    p = example("sync")
    p["board"]["firmware"]["wake_deadline"] = "10 ns"
    assert result(p)["status"] == "unknown"
    p = example("sync")
    p["documents"][1]["new_restriction"] = "Unsafe when disabled"
    assert result(p)["status"] == "unknown"
    p = example("sync")
    p["board"]["connections"]["5"]["net"] = "GND"
    assert result(p)["status"] != "supported"


def test_pixel_period_consistency():
    p = example("pixel-shifted")
    p["board"]["firmware"]["t0h"] = "310 ns"
    assert "bit period" in row(p, "inventory")["detail"]


def test_same_revision_different_bytes():
    initial = example("pca-d-plain")
    changed = example("pca-d")
    assert initial["documents"][1]["revision"] == changed["documents"][1]["revision"] == "D"
    assert row(initial, "stretch")["status"] == "unknown"
    assert row(changed, "stretch")["status"] == "failed"
    changed["reviews"] = initial["reviews"]
    now, work = incremental(changed, evaluate(initial))
    assert now == evaluate(changed) and work == {"recomputed": ["candidate"], "reused": ["incumbent"]}
    assert "stale" in now["candidate"]["requirements"][-1]["detail"]


def test_silicon_revision_clock():
    first = example("clock")
    corrected = example("clock-erratum")
    assert row(first, "sck_high_min")["margin"] == "150"
    assert row(corrected, "sck_high_min")["margin"] == "-112.5"
    assert row(corrected, "sck_low_min")["margin"] == "207.5"
    corrected["board"]["firmware"]["transfer_mode"] = "single-byte"
    assert row(corrected, "sck_high_min")["status"] == "unknown"
