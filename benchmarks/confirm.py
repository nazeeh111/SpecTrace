"""Independently score a new family set against the frozen release evaluator."""

from __future__ import annotations

from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path

from score import endorse_review, references, score, summarize

from spectrace.codec import canonical, digest, read, require, save


def fingerprint(root):
    pairs = (root / "benchmarks" / "release.sha256").read_text().splitlines()
    require(len(pairs) == 7, "Expected the seven frozen evaluator files")
    for line in pairs:
        expected, path = line.split(maxsplit=1)
        require(
            sha256((root / path).read_bytes()).hexdigest() == expected, f"Evaluator changed at {path}"
        )


def run(check, final=False):
    folder = Path(__file__).resolve().parent / ("final" if final else "confirmation")
    root = folder.parents[1]
    fingerprint(root)
    expected, other = references(folder)
    records = []
    for path in sorted((folder / "cases").glob("*.json")):
        p = read(path)
        require(
            p.get("privacy") == "public" and not p.get("reviews"), "Unreviewed public input required"
        )
        orig = digest(p)
        e = expected[p["id"]]
        row, _ = score(endorse_review(p), e, other[p["id"]], {})
        require(e["source_class"] in ("synthetic", "public"), "Unexpected source class")
        records.append({"input": orig, "suite": e["source_class"], **row})
    summary = {"all": summarize(records)}
    for source in ("synthetic", "public"):
        group = [x for x in records if x["suite"] == source]
        if group:
            summary[source] = summarize(group)
    packet = {"summary": summary, "cases": records}
    target = folder / "results.json"
    if check:
        require(canonical(read(target)) == canonical(packet), "Confirmation results changed")
    else:
        require(not target.exists(), "Use --check on the frozen confirmation run")
        save(target, packet)
    print(canonical(summary))
    for r in records:
        verdict = r["decisions"]["engine"]
        if not verdict["label_correct"] or r["decidable"] and not verdict["resolved"]:
            print("Deviation", r["id"], r["expected"], r["blind"], verdict["status"], verdict["key"])
    require(summary["all"]["engine"]["meets_gate"], "Confirmation gate failed")


if __name__ == "__main__":
    ap = ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--final", action="store_true", help="Use the fresh release assessment")
    args = ap.parse_args()
    run(args.check, args.final)
