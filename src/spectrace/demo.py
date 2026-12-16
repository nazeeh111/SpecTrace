"""Installable public examples and a deterministic erratum drill."""

from copy import deepcopy
from importlib.resources import files

from .codec import loads, require, save
from .engine import evaluate
from .replay import incremental, replay, seal, verify

NAMES = (
    "sync",
    "corrected",
    "control",
    "pixel",
    "pixel-shifted",
    "pca-d-plain",
    "pca-d",
    "pca-e",
    "clock",
    "clock-erratum",
)


def example(name):
    require(name in (*NAMES, "E1"), "Unknown example")
    return loads(files("spectrace").joinpath("examples", name + ".json").read_bytes())


def drill(directory=None):
    before = example("sync")
    after = example("corrected")
    bulletin = example("E1")
    require(
        after["documents"] == before["documents"] + [bulletin] and before["board"] == after["board"],
        "Bulletin drill includes unexpected changes",
    )
    old = evaluate(before)
    new, work = incremental(after, old)
    require(new == evaluate(after), "Incremental and full correction disagree")
    pending = deepcopy(before)
    pending["documents"].append({**bulletin, "status": "pending"})
    pending_result = evaluate(pending)
    require(pending_result["candidate"]["status"] == "unknown", "Unreviewed bulletin failed to block")
    other = example("control")
    other_result = evaluate(other)
    other["documents"].append(bulletin)
    retained, reuse = incremental(other, other_result)
    require(retained == other_result == evaluate(other) and retained["endorsed"], "Control changed")
    a, b = old["candidate"]["limiting"], new["candidate"]["limiting"]
    require(
        a["margin"] == "0.5" and b["margin"] == "-1.5" and old["endorsed"] and not new["endorsed"],
        "Unexpected propagation delay margins",
    )
    for name, pack in (("before", before), ("pending", pending), ("after", after), ("control", other)):
        bundle = seal(replay(pack))
        verify(bundle)
        if directory:
            save(directory / (name + ".replay.json"), bundle)
    return {
        "continuous_spi": clock_change(),
        "before": a,
        "pending": "unknown",
        "after": b,
        "change": new["candidate"]["change"],
        "affected": work,
        "control": retained["candidate"]["status"],
        "unrelated": reuse,
    }


def citation(case, ref):
    name, sep, index = ref.partition("#")
    doc = next(d for d in case["documents"] if d["id"] == name)
    out = {k: doc.get(k) for k in ("id", "revision", "date", "source", "sha256")}
    if sep:
        row = doc["rows"][int(index) - 1]
        out.update(row)
    return out


def clock_change():
    first = evaluate(example("clock"))
    after, work = incremental(example("clock-erratum"), first)
    require(
        after == evaluate(example("clock-erratum")) and first["incumbent"] == after["incumbent"],
        "SPI correction drift",
    )

    def pulse(r):
        return next(row for row in r["candidate"]["requirements"] if row["key"] == "sck_high_min")

    before = pulse(first)
    amended = pulse(after)
    require(
        before.get("margin") == "150" and amended.get("margin") == "-112.5", "Unexpected SCK margins"
    )
    require(
        not (first["endorsed"] or after["endorsed"]),
        "A clock-only extract cannot prove a complete position",
    )
    return {"before": before, "after": amended, "work": work}
