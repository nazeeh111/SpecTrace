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
