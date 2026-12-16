"""Repairs after the explicitly preserved first blind run."""

from copy import deepcopy

from spectrace.demo import example
from spectrace.engine import evaluate
from spectrace.evidence import review, scope_id
from spectrace.profiles import FW_FIELDS


def test_independent_deadlines_can_come_from_conditions():
    assert not FW_FIELDS.intersection({"conversion", "acquisition"})


def test_notice_conflicts_but_never_grants():
    p = example("sync")

    def status():
        part = p["candidate"]
        review(p, part, "test", "test notice", scope_id(p, part))
        return evaluate(p)["candidate"]["status"]

    prior = p["documents"][1]["rows"][26]
    item = deepcopy(prior)
    item["value"] = "10.5 ns"
    p["documents"].append({**example("E1"), "kind": "notice", "rows": [item]})
    assert status() == "conflicting"
    item["value"] = "9.5 ns"
    assert status() == "supported"
    p["documents"][1]["rows"].remove(prior)
    assert status() == "unknown"


def test_incomplete_bulletin_cannot_resurrect_old_limit():
    for kind in ("erratum", "notice"):
        for grade in ("example", "typical", "absolute", "simulated"):
            p = example("sync")
            part = p["candidate"]
            change = example("E1")
            change["kind"] = kind
            row = change["rows"][0]
            del row["replaces"]
            row["grade"] = grade
            p["documents"].append(change)
            review(p, part, "Independent test", "Renewed after a partial correction", scope_id(p, part))
            result = evaluate(p)
            assert not result["endorsed"] and result["incumbent"]["status"] == "supported"
            candidate = result["candidate"]
            item = next(r for r in candidate["requirements"] if r["key"] == "delay_max")
            assert candidate["status"] == item["status"] == "unknown"
            assert set(item["refs"]) == {"DEMO-G12-Q5#27", "E1#1"}
            assert "margin" not in item


def test_matching_guarantee_required_per_bulletin_and_corner():
    p = example("sync")
    part = p["candidate"]
    correction = example("E1")
    row = deepcopy(correction["rows"][0])
    row.pop("replaces")
    row.update(grade="typical", value="7 ns")
    correction["rows"].append(row)
    p["documents"].append(correction)

    def result():
        review(p, part, "Test", "Reviewed both source columns", scope_id(p, part))
        return evaluate(p)["candidate"]

    assert result()["limiting"]["margin"] == "-1.5"
    correction["rows"][0]["value"] = "9.5 ns"
    assert result()["status"] == "supported"
    second = {**correction, "id": "E2", "rows": [deepcopy(row)]}
    p["documents"].append(second)
    assert result()["status"] == "unknown"
    second["rows"][0]["when"] = {"name": "Never active"}
    assert result()["status"] == "supported"
    second["rows"][0].pop("when")
    second["rows"][0].update(grade="max", value="10 ns")
    second["rows"][0]["cite"]["column"] = "Typical"
    assert result()["status"] == "unknown"
