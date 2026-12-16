"""Post-disclosure stress test. The prospective sample size stays at 42."""

from __future__ import annotations

import argparse
from copy import deepcopy
from pathlib import Path

from score import endorse_review

from spectrace.codec import canonical, read, require, save
from spectrace.engine import evaluate_part
from spectrace.profiles import PROFILES

HERE = Path(__file__).resolve().parent


def drop_witness(p, ref):
    key, num = ref.split("#")
    doc = next(d for d in p["documents"] if d["id"] == key)
    # Preserve every other reference address. Remove the row's content and
    # insert a valid but unrelated, explicitly ineligible example.
    row = doc["rows"][int(num) - 1]
    doc["rows"][int(num) - 1] = {
        "key": row["key"],
        "grade": "example",
        "value": "Omitted",
        "cite": {
            "page": 1,
            "row": "Blank",
            "column": "None",
            "header": "No guarantee",
            "table": "Omission probe",
            "notes": [],
        },
    }


def probe(p):
    part = p["candidate"]
    decision = evaluate_part(endorse_review(p), part)
    require(decision["status"] == "supported", "Positive control failed")
    witnesses = {
        r["refs"][0] for r in decision["requirements"] if len(r["refs"]) == 1 and "#" in r["refs"][0]
    }
    probes = []

    def run(case, kind, location):
        # Renew the receipt so that missing data, not simply changed hashes, must block.
        r = evaluate_part(endorse_review(case), part)
        probes.append({"kind": kind, "removed": location, "outcome": r["status"]})

    for ref in sorted(witnesses):
        case = deepcopy(p)
        drop_witness(case, ref)
        run(case, "evidence", ref)
    board = p["board"]
    fields = {d.field for d in PROFILES[board["profile"]]}
    for owner in ("firmware", "fixed"):
        for field in sorted(fields & board[owner].keys()):
            case = deepcopy(p)
            del case["board"][owner][field]
            run(case, "input", owner + "." + field)
    for i, mode in enumerate(board["modes"]):
        for field in sorted(fields & mode.keys()):
            case = deepcopy(p)
            del case["board"]["modes"][i][field]
            run(case, "input", mode["name"] + "." + field)
    return probes


def main(check):
    folder = HERE / "closed"
    positive = {x["id"] for x in read(folder / "blind.json") if x["status"] == "supported"}
    results = {}
    for f in sorted((folder / "cases").glob("*.json")):
        p = read(f)
        if p["id"] in positive:
            results[p["id"]] = probe(p)
            print(p["id"], len(results[p["id"]]), flush=True)
    flat = [row for items in results.values() for row in items]
    summary = {
        "original_positions": len(results),
        "omissions": len(flat),
        "missing_input": sum(x["kind"] == "input" for x in flat),
        "missing_guarantee": sum(x["kind"] == "evidence" for x in flat),
        "false_endorsements": sum(x["outcome"] == "supported" for x in flat),
    }
    result = {**summary, "cases": results}
    print(canonical(summary))
    path = HERE / "results" / "omissions-repaired.json"
    if check:
        require(canonical(read(path)) == canonical(result), "Omission results differ")
    else:
        require(not path.exists(), "Use --check for an existing omission run")
        save(path, result)
    require(len(results) == 7 and not summary["false_endorsements"], "Omission gate failed")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    main(parser.parse_args().check)
