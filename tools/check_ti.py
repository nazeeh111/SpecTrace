"""Optional live import probe. Only publish the digest and checks, never the PDF."""

import re
import sys
from hashlib import sha256
from pathlib import Path
from urllib.request import urlopen

from spectrace.codec import require
from spectrace.demo import example
from spectrace.extract import extract
from spectrace.imports import import_document


def main(directory):
    url = "https://www.ti.com/lit/ds/symlink/pca9517.pdf"
    with urlopen(url, timeout=30) as response:
        raw = response.read(10_000_000)
    require(raw.startswith(b"%PDF-"), "No accessible PDF")
    path = Path(directory) / "SCPS157E-probe.pdf"
    with path.open("xb") as out:
        out.write(raw)
    try:
        pack = import_document(
            path,
            doc_id="SCPS157E",
            revision="E",
            date="2014-06",
            kind="datasheet",
            applies=["TI PCA9517DR"],
        )
        pages = {p["page"]: re.sub(r"\s+", "", p["text"].lower()) for p in pack["pages"]}
        require("scps157e" in pages[1], "Different revision, review before use")
        require("doesnotsupportclockstretching" in pages[1], "Check description")
        require(
            "clockstretchingerrata" in pages[2] and "clockstretchingerrata" in pages[10],
            "Check revision history",
        )
        require("100" in pages[6] and "idle" in pages[6], "Check EN timing footnote")
        require(
            "pending" == pack["document"]["status"] and not pack["document"]["rows"],
            "PDF unexpectedly became authoritative",
        )
        require(
            sha256(raw).hexdigest() == example("pca-e")["documents"][1]["sha256"],
            "E artifact changed. Review the new bytes.",
        )
        output = extract(pack)
        require(output["review_flags"], "No restrictions found")
        require(all(i["state"] == "proposed" for i in output["proposals"]), "Unreviewed row")
        print(
            "LangChain proposals", len(output["proposals"]), "review flags", len(output["review_flags"])
        )
        print(
            "SCPS157E",
            sha256(raw).hexdigest(),
            len(pages),
            "pages, source anchors checked at 1, 2, 6 and 10",
        )
    finally:
        path.unlink()


def archived(directory):
    # The archive is a distributor copy. Match its internal revision and
    # historical statements, not a current product-page summary.
    url = "https://atta.szlcsc.com/upload/public/pdf/source/20140425/1457707046536.pdf"
    with urlopen(url, timeout=40) as response:
        raw = response.read(10_000_000)
    require(raw.startswith(b"%PDF-"), "Archive unavailable")
    path = Path(directory) / "SCPS157D-probe.pdf"
    with path.open("xb") as out:
        out.write(raw)
    try:
        pack = import_document(
            path,
            doc_id="SCPS157D",
            revision="D",
            date="2012-03",
            kind="datasheet",
            applies=["TI PCA9517DR"],
        )
        pages = {p["page"]: re.sub(r"\s+", "", p["text"].lower()) for p in pack["pages"]}
        require("scps157d" in pages[1] and "march2012" in pages[1], "Unexpected revision")
        require(
            "clockstretching" in pages[12]
            and "deletedallreferences" in pages[12]
            and "marking" in pages[12],
            "Check revisions B, C and D",
        )
        require(
            sha256(raw).hexdigest() == example("pca-d")["documents"][1]["sha256"],
            "D artifact changed. Review the new bytes.",
        )
        hits = [i for i in range(1, 13) if "clockstretch" in pages[i]]
        print(
            "D first-page restriction",
            "doesnotsupportclockstretching" in pages[1],
            "hits",
            hits,
            flush=True,
        )
        require(
            hits == [1, 12]
            and "doesnotsupportclockstretching" in pages[1]
            and "notrecommendedfornewdesigns" in pages[1],
            "Unexpected marked D copy",
        )
        print(
            "SCPS157D", sha256(raw).hexdigest(), len(pages), "pages, body mentions stretching on", hits
        )
    finally:
        path.unlink()


def plain(directory):
    urls = [
        "https://www.elektronikjk.com/elementy_czynne/IC/PCA9517.pdf",
        "https://datasheet.octopart.com/PCA9517P-Texas-Instruments-datasheet-13281598.pdf",
        "https://kazojc.com/elementy_czynne/IC/PCA9517.pdf",
    ]
    for i, url in enumerate(urls):
        try:
            with urlopen(url, timeout=30) as stream:
                raw = stream.read(10_000_000)
            if not raw.startswith(b"%PDF-"):
                continue
        except OSError as ex:
            print("Unreachable plain D mirror", i, type(ex).__name__)
            continue
        path = Path(directory) / "plain-D.pdf"
        with path.open("xb") as out:
            out.write(raw)
        try:
            doc = import_document(
                path,
                doc_id="D",
                revision="D",
                date="2012-03",
                kind="datasheet",
                applies=["TI PCA9517DR"],
            )
            pages = {p["page"]: re.sub(r"\s+", "", p["text"].lower()) for p in doc["pages"]}
            hits = [n for n in range(1, 13) if "clockstretch" in pages[n]]
            print("Plain SCPS157D", i, sha256(raw).hexdigest(), len(pages), "pages", hits)
            require(
                len(pages) == 20
                and "scps157d" in pages[1]
                and "pca9517dr" in pages[1]
                and hits == [12]
                and "deletedallreferences" in pages[12],
                "Unexpected unmarked D copy",
            )
            return
        finally:
            path.unlink()
    # The separately cited, silent copy is supplemental. Retain a visible
    # unavailable result; never infer what it said from a transport error.
    print("::warning::Unmarked 20-page copy not fetched. Manual transcription only in this run.")
    return False


if __name__ == "__main__":
    main(sys.argv[1])
    if "--archive" in sys.argv:
        archived(sys.argv[1])
        plain(sys.argv[1])
