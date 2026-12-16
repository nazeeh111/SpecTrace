"""Check a revised position against both independent readings and a cold run.

Only evaluation code uses the reference files. A returned review keeps its own
case identifier. Stable positions are matched by the full board and both parts.
"""

from __future__ import annotations

import argparse
from collections import Counter
from copy import deepcopy
from pathlib import Path

from confirm import fingerprint
from omissions import probe
from score import endorse_review, match_witness, references
from stress import extras

from spectrace.codec import canonical, digest, read, require, save
from spectrace.engine import evaluate
from spectrace.replay import incremental

BASE = Path(__file__).resolve().parent


def read_pair(first, second, expected, blind):
    """Check a real transition supplied by the reviewers independently of the drill."""
    require(all(first[x] == second[x] for x in ("candidate", "incumbent", "board")), "Position changed")
    require(first["documents"] != second["documents"], "Expected an evidence change")
    p, q = endorse_review(deepcopy(first)), endorse_review(deepcopy(second))
    old = evaluate(p)
    new, work = incremental(q, old)
    cold = evaluate(q)
    require(canonical(new) == canonical(cold), "Incremental result differs")
    require(
        old["incumbent"] == new["incumbent"]
        and work == {"reused": ["incumbent"], "recomputed": ["candidate"]},
        "Unexpected review scope",
    )
    stale = {**q, "reviews": p["reviews"]}
    stale_result, stale_work = incremental(stale, old)
    require(
        stale_work == work and canonical(stale_result) == canonical(evaluate(stale)),
        "Changed scope misclassified",
    )
    require(
        not stale_result["endorsed"]
        and any(
            row["key"] == "inventory" and row["status"] == "unknown"
            for row in stale_result["candidate"]["requirements"]
        ),
        "Old coverage survived a change",
    )
    readings = []
    for pack, assessment in [(p, old), (q, new)]:
        device = assessment["candidate"]
        ident = pack["id"]
        witnesses = {}
        for key, reader in [("first", expected), ("second", blind)]:
            witness, ok = match_witness(device, reader[ident])
            require(
                ok and reader[ident]["status"] == device["status"],
                "Stored result disagrees with " + key + " reading at " + ident,
            )
            witnesses[key] = {
                k: witness.get(k) for k in ("key", "mode", "status", "margin", "unit", "refs")
            }
        readings.append(
            {
                "id": ident,
                "status": device["status"],
                "witnesses": witnesses,
                "decision": digest(assessment),
            }
        )
    return {
        "board": digest(p["board"]),
        "work": work,
        "readings": readings,
        "full": digest(cold),
        "stale_receipt_endorsed": stale_result["endorsed"],
    }


def run(check):
    fingerprint(BASE.parent)
    folder = BASE / "final"
    expected, blind = references(folder)
    cases = {s["id"]: s for s in (read(f) for f in sorted((folder / "cases").glob("*.json")))}
    pair = read_pair(cases["station01"], cases["station09"], expected, blind)
    rows = {}
    for ident, p in cases.items():
        if expected[ident]["status"] == "supported":
            require(blind[ident]["status"] == "supported", "Ambiguous control")
            rows[ident] = probe(deepcopy(p)) + extras(deepcopy(p))
            print(ident, len(rows[ident]), flush=True)
    flat = [r for values in rows.values() for r in values]
    summary = {
        "positive_controls": len(rows),
        "checks": len(flat),
        "categories": dict(Counter(x["kind"] for x in flat)),
        "statuses": dict(Counter(x["outcome"] for x in flat)),
        "false_endorsements": sum(x["outcome"] == "supported" for x in flat),
    }
    print(canonical(summary))
    record = {"transition": pair, "summary": summary, "cases": rows}
    file = folder / "revisions.json"
    if check:
        require(canonical(read(file)) == canonical(record), "Release revision results differ")
    else:
        require(not file.exists(), "Use --check for an existing release revision run")
        save(file, record)
    require(flat and not summary["false_endorsements"], "An omission was endorsed")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    run(parser.parse_args().check)
