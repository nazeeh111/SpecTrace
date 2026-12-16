"""Rebuild both model comparisons, including forced-choice and formatting controls."""

from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path

from audit_predictions import audit
from models import label_map
from score import main as score

from spectrace.codec import canonical, read, require, save

HERE = Path(__file__).resolve().parent


def breakdown(data, records):
    cases = {item["id"]: item for item in data["cases"]}
    metrics = {}
    for arm in ("direct", "retrieval"):
        predictions = [r for r in records if r["arm"] == arm]
        require(len(cases) == len(predictions), "Sample size mismatch")
        normalized = [
            (label_map(r.get("rotation") or 0)[r["reply"][0]], cases[r["id"]]["expected"])
            for r in predictions
        ]
        metrics[arm] = {
            "input_tokens": sum(r["input_tokens"] for r in predictions),
            "generated_tokens": sum(r["generated"] for r in predictions),
            "decode_and_prefill_ms": sum(r["ms"] for r in predictions),
            "strict_parser": data["summary"]["all"][arm],
            "all_first_tokens": dict(Counter(r["reply"][0] for r in predictions)),
            "first_token_label_errors": sum(p != e for p, e in normalized),
            "first_token_false_endorsements": sum(
                p == "supported" and e != "supported" for p, e in normalized
            ),
        }
    return metrics


def run(check):
    summary = {}
    for balanced in (False, True):
        name = "balanced" if balanced else "initial"
        path = HERE / "comparisons" / (name + ".jsonl")
        results = HERE / "comparisons" / name
        records = audit(path, balanced)
        data = score(results, models=path, check=check)
        summary[name] = breakdown(data, records)
    target = HERE / "comparisons" / "metrics.json"
    if check:
        require(canonical(read(target)) == canonical(summary), "Cost drift")
    else:
        save(target, summary)
    return summary


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--check", action="store_true")
    print(canonical(run(a.parse_args().check)))
