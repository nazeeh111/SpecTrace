"""Verify public PDF anchors in memory without redistributing vendor documents."""

from __future__ import annotations

import re
from hashlib import sha256
from io import BytesIO
from urllib.request import urlopen

import pdfplumber

from spectrace.codec import require
from spectrace.demo import example
from spectrace.engine import evaluate
from spectrace.extract import extract
from spectrace.imports import attach, stage_bytes
from spectrace.replay import incremental


def compact(value):
    return re.sub(r"[^a-z0-9.]+", "", value.lower())


# PDF page numbers. Token presence is a consistency check. Claim provenance
# and printed page numbers remain explicit in the reviewed fixtures.
ANCHORS = {
    "C64A": {195: ("30234D", "TscH", "TCY", "20"), 211: ("30234D", "TscH", "TscL", "TCY", "20")},
    "DS80095A": {
        1: ("PIC16C64A", "80095A"),
        3: ("Continuous", "1.25", "30", "71A", "72A", "73A", "40"),
    },
    "WS61": {1: ("WS2812B", "V5"), 3: ("VIH", "0.63", "580", "T1L")},
    "SK06": {6: ("VIH", "0.7"), 7: ("T0H", "T1H")},
    "RP2040": {593: ("VOH", "VOL", "2.62", "0.5")},
    "SZZA036C": {
        1: ("SZZA036C",),
        6: ("Absolute Maximum Ratings",),
        8: ("Recommended Operating Conditions",),
        57: ("VOH", "VIH", "VOL", "VIL"),
    },
}


def exercise_erratum(staged):
    # The official bytes may activate only the separately reviewed record
    # with a matching identifier and digest. The extractor has no such role.
    initial = example("clock")
    reviewed = example("clock-erratum")["documents"][-1]
    doc = staged["document"]
    require(
        reviewed["id"] == doc["id"] and reviewed.get("sha256") == doc["sha256"],
        "Reconcile silicon source before use",
    )
    old = evaluate(initial)
    pending = attach(initial, staged)
    mid = evaluate(pending)
    updated = attach(pending, {**reviewed, "source": doc["source"]})
    live, work = incremental(updated, old)
    require(live == evaluate(updated) and work["reused"] == ["incumbent"], "Inconsistent real update")

    def width(x):
        return next(r for r in x["candidate"]["requirements"] if r["key"] == "sck_high_min")

    require(
        width(old)["margin"] == "150"
        and width(live)["margin"] == "-112.5"
        and width(live)["refs"] == ["DS80095A#1"],
        "Unexpected real timing margins",
    )
    require(
        not mid["endorsed"]
        and any(
            r["status"] == "unknown" and r["key"] == "inventory"
            for r in mid["candidate"]["requirements"]
        ),
        "Pending source escaped review",
    )
    require(
        live["candidate"]["status"] == "failed" and old["candidate"]["status"] == "unknown",
        "Unexpected PIC decision",
    )
    print(
        "Matched DS80095A bytes to reviewed cells. SCK high time +150 ns to -112.5 ns. Incumbent unchanged."
    )


def check(name, raw, expected):
    digest = sha256(raw).hexdigest()
    if expected:
        require(expected == digest, name + " changed. Refresh applicable reviews first.")
    if name == "DS80095A":
        staged = stage_bytes(
            raw,
            doc_id=name,
            revision=name,
            date="2001-02",
            kind="erratum",
            applies=["Microchip PIC16C64A-04/P (silicon A)"],
        )
        require(
            staged["document"]["sha256"] == digest and staged["document"]["status"] == "pending",
            "Unreviewed erratum escaped staging",
        )
        exercise_erratum(staged)
        proposal = extract(staged)
        require(
            all(r["state"] == "proposed" for r in proposal["proposals"]), "Unreviewed silicon change"
        )
        print(
            "Silicon erratum staged",
            len(staged["pages"]),
            "pages",
            len(proposal["proposals"]),
            "proposals",
            len(proposal["review_flags"]),
            "warnings",
        )
        pages = {x["page"]: compact(x["text"]) for x in staged["pages"]}
    else:
        with pdfplumber.open(BytesIO(raw), pages=list(ANCHORS[name])) as pdf:
            pages = {p.page_number: compact(p.extract_text() or "") for p in pdf.pages}
    misses = {
        n: [a for a in required if compact(a) not in pages.get(n, "")]
        for n, required in ANCHORS[name].items()
    }
    missing = {n: v for n, v in misses.items() if v}
    print("Source probe", name, digest, len(raw), sorted(ANCHORS[name]), "missing", missing, flush=True)
    if missing:
        require(not expected, "Review changed anchor text in " + name)
        print("::warning::" + name + " needs manual checks on these pages. No claim was promoted.")
    return not missing


def main():
    sources = {d["id"]: d for k in ("clock-erratum", "pixel") for d in example(k)["documents"]}
    sources["SZZA036C"] = {
        "source": "https://www.ti.com/lit/an/szza036c/szza036c.pdf",
        "sha256": "e4dab5bf9744ac9d57e6942f4e34847a6652ee2ed05886595904869f1cd3bb31",
    }
    for name in ANCHORS:
        doc = sources[name]
        try:
            with urlopen(doc["source"], timeout=35) as stream:
                data = stream.read(40_000_001)
        except OSError as error:
            print(
                "::warning::" + name + " unavailable from runner",
                type(error).__name__,
                getattr(error, "code", ""),
            )
            continue
        if not data.startswith(b"%PDF-") or len(data) > 40_000_000:
            print("::warning::" + name + " did not return an eligible PDF")
            continue
        check(name, data, doc.get("sha256"))


if __name__ == "__main__":
    main()
