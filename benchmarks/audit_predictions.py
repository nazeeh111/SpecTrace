"""Validate raw inferences against public input, prompt and output parser hashes."""

from __future__ import annotations

from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path

from models import inputs, parse, prompt

from spectrace.codec import canonical, digest, loads, require

MODEL = "7f4030143c1c477224c5434f8272c662a8b042079a0a584f0a27a1684fe2e1fa"


def audit(path, balanced):
    rows = [loads(raw) for raw in path.read_text().splitlines()]
    items = list(inputs())
    require(len(items) * 2 == len(rows), "Incomplete prediction set")
    seen = set()
    for i, (suite, p) in enumerate(items):
        for rec in rows[2 * i : 2 * i + 2]:
            arm = rec["arm"]
            require(
                arm in ("direct", "retrieval") and (suite, p["id"], arm) not in seen,
                "Duplicate or missing arm",
            )
            seen.add((suite, p["id"], arm))
            rotation = i % 4 if balanced else None
            require(
                (rec["suite"], rec["id"], rec["input"], rec["model"], rec.get("rotation"))
                == (suite, p["id"], digest(p), MODEL, rotation),
                "Source mismatch",
            )
            source = prompt(p, arm, rotation=rotation).encode()
            require(sha256(source).hexdigest() == rec["prompt"], "Prompt drift")
            parsed = parse(p, rec["reply"], rotation=rotation)
            require(all(rec[k] == v for k, v in parsed.items()), "Parsed prediction mismatch")
            require(
                0 < rec["input_tokens"] <= 8192 and 0 < rec["generated"] <= 48 and rec["ms"] >= 0,
                "Invalid measurement",
            )
    return rows


if __name__ == "__main__":
    a = ArgumentParser()
    a.add_argument("records", type=Path)
    a.add_argument("--balanced", action="store_true")
    args = a.parse_args()
    prefix = "BALANCED" if args.balanced else "INITIAL"
    for r in audit(args.records, args.balanced):
        # Inputs are explicitly limited to the versioned public benchmark.
        print("SpecTrace", prefix, canonical(r))
