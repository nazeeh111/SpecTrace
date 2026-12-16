"""Post-disclosure checks for gaps in the package, source metadata and bus model."""

from __future__ import annotations

import argparse
from collections import Counter
from copy import deepcopy
from pathlib import Path

from omissions import probe
from score import endorse_review, references

from spectrace.codec import canonical, read, require, save
from spectrace.engine import evaluate_part
from spectrace.profiles import BUS_SIDES

BASE = Path(__file__).parent


def extras(p):
    part = p["candidate"]
    baseline = evaluate_part(endorse_review(p), part)
    require(baseline["status"] == "supported", "Missing positive control")
    output = []

    def drop(category, *path):
        trial = deepcopy(p)
        obj = trial
        for segment in path[:-1]:
            obj = obj[segment]
        del obj[path[-1]]
        assessed = evaluate_part(endorse_review(trial), part)
        output.append(
            {
                "kind": category,
                "removed": "/".join(map(str, path)),
                "outcome": assessed["status"],
            }
        )

    b = p["board"]
    for key in ("footprint", "ref", "connections"):
        drop("package", "board", key)
    for pin in sorted(b["connections"]):
        drop("package", "board", "connections", pin)
        for key in ("net", "role", "peers"):
            drop("package", "board", "connections", pin, key)
    for side in BUS_SIDES.get(b["profile"], ()):
        for field in ("receiver_high", "capacitance", "pullup", "bus_leak", "rise_window"):
            if side and field == "rise_window":
                continue
            k = side + field
            if k in b["fixed"]:
                drop("bus", "board", "fixed", k)
            for i, mode in enumerate(b["modes"]):
                if k in mode:
                    drop("bus", "board", "modes", i, k)
    # Use an actual cited cell, including its footnote list even when empty.
    ref = next(r["refs"][0] for r in baseline["requirements"] if r["key"] == "vih")
    source, number = ref.split("#")
    index = next(i for i, d in enumerate(p["documents"]) if d["id"] == source)
    for k in ("revision", "source", "date", "status"):
        drop("document", "documents", index, k)
    for k in ("page", "table", "row", "column", "header", "notes"):
        drop("citation", "documents", index, "rows", int(number) - 1, "cite", k)
    return output


def main(check=False):
    records = {}
    for group in ("confirmation", "closed"):
        folder = BASE / group
        expected, blind = references(folder)
        for file in sorted((folder / "cases").glob("*.json")):
            p = read(file)
            name = p["id"]
            if expected[name]["status"] != "supported":
                continue
            require(blind[name]["status"] == "supported" and name not in records, "Position ambiguity")
            rows = probe(deepcopy(p)) if group == "confirmation" else []
            rows.extend(extras(deepcopy(p)))
            records[name] = rows
            failures = [t for t in rows if t["outcome"] == "supported"]
            print(name, len(rows), failures, flush=True)
    tests = [t for ts in records.values() for t in ts]
    summary = {
        "positions": len(records),
        "checks": len(tests),
        "by_kind": dict(Counter(t["kind"] for t in tests)),
        "false_endorsements": sum(t["outcome"] == "supported" for t in tests),
    }
    result = {"summary": summary, "cases": records}
    target = BASE / "results" / "stress-repaired.json"
    if check:
        require(canonical(result) == canonical(read(target)), "Stress results changed")
    else:
        require(not target.exists(), "Run --check on existing stress output")
        save(target, result)
    print(canonical(summary))
    require(len(records) == 12 and not summary["false_endorsements"], "An omission escaped review")


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--check", action="store_true")
    main(cli.parse_args().check)
