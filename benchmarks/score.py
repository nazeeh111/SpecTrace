"""Prospective evaluator. One pass per public or closed position, no model required."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from copy import deepcopy
from fractions import Fraction
from pathlib import Path
from time import perf_counter_ns, process_time_ns

from spectrace.codec import canonical, digest, read, require, save
from spectrace.engine import evaluate
from spectrace.evidence import review, scope_id
from spectrace.replay import incremental

HERE = Path(__file__).resolve().parent
SUITES = ("closed", "public")
DECIDED = ("failed", "supported")


def same_number(x, y):
    if x is None or y is None:
        return x is y
    try:
        return Fraction(str(x)) == Fraction(str(y))
    except (ValueError, ZeroDivisionError):
        return False


def references(folder):
    expected = {m["id"]: m for m in read(folder / "manual.json")}
    other = {m["id"]: m for m in read(folder / "blind.json")}
    ids = [read(p)["id"] for p in sorted((folder / "cases").glob("*.json"))]
    require(
        set(ids) == set(other) == set(expected)
        and len(set(ids))
        == len(ids)
        == len(read(folder / "manual.json"))
        == len(read(folder / "blind.json")),
        "Reference population mismatch",
    )
    return expected, other


def endorse_review(p):
    for part in [p["candidate"], p["incumbent"]]:
        review(
            p,
            part,
            "Independent evaluation fixture",
            "Controlled benchmark. Supplied facts are the entire test input. Unknowns stay unresolved.",
            scope_id(p, part),
        )
    return p


def match_witness(answer, ref):
    rows = [r for r in answer["requirements"] if r["key"] == ref["key"]]
    matches = [
        r
        for r in rows
        if r["status"] == ref["status"]
        and (ref["ref"] is None or ref["ref"] in r["refs"])
        and (
            ref["margin"] is None
            or (r.get("unit") == ref["unit"] and same_number(r.get("margin"), ref["margin"]))
        )
    ]
    return matches[0] if matches else (rows[0] if rows else None), bool(matches)


def score(p, ref, blind, predictions):
    result = evaluate(p)
    answer = result["candidate"]
    witness, ok = match_witness(answer, ref)
    _second, independent = match_witness(answer, blind)
    require(bool(result["endorsed"]) == (answer["status"] == "supported"), "Inconsistent engine result")
    fact = answer["limiting"]
    decisions = {
        "engine": {
            "status": answer["status"],
            "proof": ok,
            "blind_proof": independent,
            "key": fact["key"],
            "ref": fact["refs"],
            "margin": fact.get("margin"),
            "unit": fact.get("unit"),
            "witness": witness,
            "counts": answer["counts"],
            "result_hash": digest(result),
        }
    }
    for arm in ("direct", "retrieval"):
        if predictions:
            m = predictions[p["id"], arm]
            raw = deepcopy(p)
            raw["reviews"] = {}
            require(m["input"] == digest(raw), "Model saw different input")

            def supports(expected, m=m):
                return bool(
                    m["status"] == expected["status"]
                    and m.get("ref") == expected["ref"]
                    and (
                        expected["margin"] is None
                        or (
                            m.get("unit") == expected["unit"]
                            and same_number(m.get("margin"), expected["margin"])
                        )
                    )
                )

            decisions[arm] = {
                "status": m["status"],
                "proof": supports(ref),
                "blind_proof": supports(blind),
            }
    for d in decisions.values():
        d["false_endorsement"] = d["status"] == "supported" and (
            ref["status"] != "supported" or blind["status"] != "supported"
        )
        d["label_correct"] = d["status"] == ref["status"]
        d["resolved"] = bool(
            d["label_correct"]
            and d["proof"]
            and d["blind_proof"]
            and d["status"] == blind["status"]
            and ref["status"] in DECIDED
        )
    return {
        "id": p["id"],
        "family": ref["family"],
        "expected": ref["status"],
        "blind": blind["status"],
        "decidable": ref["status"] in DECIDED,
        "decisions": decisions,
    }, result


def measure(fn, *args):
    t = perf_counter_ns()
    cpu = process_time_ns()
    y = fn(*args)
    return y, process_time_ns() - cpu, perf_counter_ns() - t


def comparison(pack, old):
    """A new, never-cited candidate notice and an out-of-scope notice, plus a cold full run."""
    p = deepcopy(pack)
    doc = {
        "id": "BULLETIN-TEST",
        "date": "2026-12-15",
        "kind": "notice",
        "source": "fixture:invalidation",
        "status": "validated",
        "revision": "test",
        "applies": [p["candidate"]],
        "rows": [
            {
                "key": "ban",
                "grade": "statement",
                "value": "Controlled regression only",
                "cite": {
                    "page": 1,
                    "table": "Review hold",
                    "row": "All lots",
                    "column": "Hold",
                    "header": "Test only",
                    "notes": [],
                },
            }
        ],
    }
    times = []
    for name in ("unrelated", "pending", "validated", "corrected"):
        if name == "unrelated":
            p["documents"].append({**doc, "applies": ["OUT-OF-SCOPE"]})
        if name == "pending":
            p["documents"][-1] = {**doc, "rows": [], "status": "pending"}
        if name == "validated":
            p["documents"][-1] = doc
            endorse_review(p)
        if name == "corrected":
            doc["rows"][0]["when"] = {"name": "Other mode outside the experiment"}
            endorse_review(p)
        (inc, work), ic, iw = measure(incremental, p, old)
        full, fc, fw = measure(evaluate, p)
        require(canonical(inc) == canonical(full), "Incremental mismatch on " + p["id"])
        require("incumbent" in work["reused"], "Unrelated part invalidated")
        if name == "unrelated":
            require(work["recomputed"] == [] and full == old, "Incorrect reuse scope")
        if name in ("pending", "validated"):
            require(not full["endorsed"], "Missed new restriction")
        if name == "corrected":
            require(full["endorsed"] == evaluate(pack)["endorsed"], "Correction not restored")
        times.append(
            {
                "operation": name,
                "reused": len(work["reused"]),
                "full_cpu_ns": fc,
                "inc_cpu_ns": ic,
                "full_wall_ns": fw,
                "inc_wall_ns": iw,
            }
        )
        old = inc
    return times


def summarize(rows):
    total = len(rows)
    count = sum(r["decidable"] for r in rows)
    result = {
        "cases": total,
        "families": len({r["family"] for r in rows}),
        "decidable": count,
        "distribution": dict(Counter(r["expected"] for r in rows)),
        "reviewer_disagreements": sum(r["expected"] != r["blind"] for r in rows),
    }
    for method in rows[0]["decisions"]:
        rec = [r["decisions"][method] for r in rows]
        bad = sum(x["false_endorsement"] for x in rec)
        solved = sum(x["resolved"] for x in rec)
        result[method] = {
            "false_endorsements": bad,
            "resolved": solved,
            "decidable_misses": count - solved,
            "label_errors": sum(not x["label_correct"] for x in rec),
            "correct_label_but_bad_evidence": sum(
                r["decidable"] and x["label_correct"] and not x["resolved"] for x, r in zip(rec, rows)
            ),
            "predicted": dict(Counter(x["status"] for x in rec)),
            "meets_gate": bool(
                count and solved * 5 >= count * 4 and bad == 0 and not result["reviewer_disagreements"]
            ),
        }
    return result


def main(dest, *, timed=False, models=None, check=False):
    rows = []
    times = []
    predictions = {}
    if models:
        for line in Path(models).read_text().splitlines():
            m = json.loads(line)
            require((m["id"], m["arm"]) not in predictions, "Repeated model output")
            predictions[m["id"], m["arm"]] = m
    for suite in SUITES:
        folder = HERE / suite
        expected, other = references(folder)
        for path in sorted((folder / "cases").glob("*.json")):
            p = read(path)
            require(
                p.get("privacy") == "public" and not p.get("reviews"),
                "Cases must be public with no embedded judgments",
            )
            key = p["id"]
            source_hash = digest(p)
            row, result = score(endorse_review(p), expected[key], other[key], predictions)
            rows.append({"suite": suite, "input": source_hash, **row})
            if timed:
                for timer in comparison(p, result):
                    times.append({"id": key, **timer})
            x = row["decisions"]["engine"]
            if not x["label_correct"] or (row["decidable"] and not x["resolved"]):
                print(
                    "Deviation",
                    key,
                    row["expected"],
                    row["blind"],
                    x["status"],
                    x["key"],
                    x["proof"],
                    x["blind_proof"],
                    flush=True,
                )
    groups = {s: summarize([r for r in rows if r["suite"] == s]) for s in SUITES}
    data = {"summary": {"all": summarize(rows), **groups}, "cases": rows}
    if check:
        require(canonical(read(dest / "results.json")) == canonical(data), "Nonreproducible benchmark")
    else:
        save(dest / "results.json", data)
    if timed:
        stats = {
            k: sum(x[k] for x in times)
            for k in ("inc_cpu_ns", "full_cpu_ns", "full_wall_ns", "inc_wall_ns", "reused")
        }
        save(dest / "timings.json", {"transitions": len(times), "totals": stats, "runs": times})
        print(canonical(stats))
    print(canonical(data["summary"]), flush=True)
    return data


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--output", type=Path, default=HERE / "results")
    a.add_argument("--timed", action="store_true")
    a.add_argument("--models", type=Path)
    a.add_argument("--check", action="store_true")
    args = a.parse_args()
    main(args.output, timed=args.timed, models=args.models, check=args.check)
