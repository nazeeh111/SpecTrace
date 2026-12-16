"""Optional live import probe. Only publish the digest and checks, never the PDF."""

import re
import sys
from hashlib import sha256
from pathlib import Path
from urllib.request import urlopen

from spectrace.codec import require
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
        print(
            "SCPS157E",
            sha256(raw).hexdigest(),
            len(pages),
            "pages, source anchors checked at 1, 2, 6 and 10",
        )
    finally:
        path.unlink()


if __name__ == "__main__":
    main(sys.argv[1])
