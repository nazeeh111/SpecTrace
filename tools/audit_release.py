"""Check installed public artifacts and emit SHA-256 values for distribution."""

from __future__ import annotations

import base64
import csv
import json
import re
import sys
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile

from spectrace import __version__
from spectrace.codec import canonical, require
from spectrace.demo import NAMES, example
from spectrace.replay import verify


def members(archive):
    paths = archive.namelist()
    require(len(paths) == len(set(paths)), "Duplicate archive path")
    for name in paths:
        require(
            not name.startswith("/") and ".." not in Path(name).parts and "\\" not in name,
            "Unsafe archive member",
        )
        require(
            (archive.getinfo(name).external_attr >> 16) & 0o170000 in (0, 0o100000),
            "Non-regular member",
        )
    require(archive.testzip() is None, "CRC failure")
    return set(paths)


def audit(dist):
    pkg = f"spectrace-{__version__}"
    label = f"SpecTrace-{__version__}"
    root = Path(__file__).resolve().parents[1]
    artifacts = [
        dist / (pkg + "-py3-none-any.whl"),
        dist / (label + ".pyz"),
        dist / (label + "-replay.zip"),
        dist / (label + ".html"),
    ]
    require(all(x.is_file() and not x.is_symlink() for x in artifacts), "Missing release artifact")
    with ZipFile(artifacts[0]) as wheel, ZipFile(artifacts[1]) as app:
        included = members(app) - {"__main__.py"}
        prefix = pkg + ".dist-info/"
        files = members(wheel)
        metadata = {
            prefix + n
            for n in ("METADATA", "WHEEL", "entry_points.txt", "RECORD", "licenses/NOTICE.md")
        }
        require(files == included | metadata, "Wheel must contain only app files and expected metadata")
        require(b"spectrace.cli" in wheel.read(prefix + "entry_points.txt"), "No installed command")
        for name in included:
            require(
                name.startswith("spectrace/")
                and wheel.read(name) == app.read(name) == (root / "src" / name).read_bytes(),
                "Different installed source " + name,
            )
        records = list(csv.reader(wheel.read(prefix + "RECORD").decode().splitlines()))
        require(
            len(records) == len(files) and {r[0] for r in records} == files,
            "Incomplete wheel inventory",
        )
        for name, digest, size in records:
            if name == prefix + "RECORD":
                continue
            blob = wheel.read(name)
            actual = base64.urlsafe_b64encode(sha256(blob).digest()).rstrip(b"=").decode()
            require(digest == "sha256=" + actual and int(size) == len(blob), "Wrong wheel checksum")
    with ZipFile(artifacts[2]) as examples:
        expected = {key + ".replay.json" for key in (*NAMES, "pending")}
        require(
            members(examples) == expected | {"README.txt", "trigger-journal.json", "trigger-head.txt"},
            "Unexpected replay member",
        )
        for key in (*NAMES, "pending"):
            bundle = json.loads(examples.read(key + ".replay.json"))
            verify(bundle)
            case = bundle["payload"]["case"]
            require(case["privacy"] == "public", "Private replay")
            if key != "pending":
                require(case == example(key), "Unrecognized release fixture")
            else:
                require(
                    case
                    == {
                        **example("sync"),
                        "documents": [
                            *example("sync")["documents"],
                            {**example("E1"), "status": "pending", "rows": []},
                        ],
                    },
                    "Unrecognized pending document",
                )
        archive = json.loads(examples.read("trigger-journal.json"))
        payload = archive["payload"]
        require(sha256(canonical(payload).encode()).hexdigest() == archive["sha256"], "Broken archive")
        require(
            payload["head"] == examples.read("trigger-head.txt").decode().strip(),
            "Journal head mismatch",
        )
        require(
            [x["bundle"] for x in payload["entries"]]
            == [
                json.loads(examples.read(k + ".replay.json")) for k in ("sync", "pending", "corrected")
            ],
            "Unexpected prior review",
        )
    html = artifacts[3].read_text(encoding="utf-8")
    # Preserve a fresh CSP nonce while permitting cross-build content checks.
    nonce = re.search(r'<script nonce="([A-Za-z0-9_-]+)">', html)
    require(nonce is not None and html.count(nonce[1]) == 5, "Incomplete viewer content policy")
    print(
        "Viewer normalized SHA256",
        sha256(html.replace(nonce[1], "NORMALIZED-NONCE").encode()).hexdigest(),
    )
    script = re.search(
        r'<script type="application/json" id="data"[^>]*>(.*?)</script>', html, re.DOTALL
    )
    require(script, "Missing viewer state")
    data = json.loads(script.group(1))
    require(data["token"] == "" and len(data["cases"]) == len(NAMES), "Viewer must be offline")
    actual = set()
    for snapshot in data["cases"]:
        verify(snapshot)
        actual.add(canonical(snapshot["payload"]["case"]))
    require(actual == {canonical(example(k)) for k in NAMES}, "Unapproved viewer input")
    print("Verified wheel, standalone app, 11 replays, archived reviews and offline HTML")
    sums = "".join(sha256(f.read_bytes()).hexdigest() + "  " + f.name + "\n" for f in artifacts)
    print(sums, end="")
    return sums


if __name__ == "__main__":
    path = Path(sys.argv[1] if len(sys.argv) > 1 else "dist")
    manifest = path / "SHA256SUMS"
    result = audit(path)
    if manifest.exists():
        require(manifest.read_text() == result, "Release manifest changed")
    else:
        manifest.write_text(result)
