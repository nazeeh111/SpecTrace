"""Build a reproducible single-file application and the public replay collection."""

from __future__ import annotations

import json
import zipfile
from hashlib import sha256
from pathlib import Path

from spectrace import __version__
from spectrace.codec import canonical, read, require
from spectrace.demo import NAMES, example
from spectrace.replay import replay, seal, verify


def write(archive, name, data):
    entry = zipfile.ZipInfo(name, (2026, 1, 1, 0, 0, 0))
    entry.external_attr = 0o100644 << 16
    entry.compress_type = zipfile.ZIP_DEFLATED
    archive.writestr(entry, data)


def build(root, out):
    out.mkdir(parents=True, exist_ok=True)
    name = f"SpecTrace-{__version__}"
    app = out / (name + ".pyz")
    with zipfile.ZipFile(app, "w") as archive:
        write(archive, "__main__.py", "from spectrace.cli import main\nraise SystemExit(main())\n")
        pkg = root / "src" / "spectrace"
        # Bound the release contents independently of local ignores or unrelated files.
        files = [
            pkg / (x + ".py")
            for x in (
                "__init__",
                "__main__",
                "app",
                "cli",
                "codec",
                "demo",
                "engine",
                "evaluation",
                "evidence",
                "extract",
                "imports",
                "layout",
                "profiles",
                "replay",
                "units",
                "workflow",
            )
        ]
        files.extend(pkg / "examples" / (x + ".json") for x in (*NAMES, "E1"))
        files.extend(
            pkg / "web" / x
            for x in (
                "index.html",
                "style.css",
                "app.js",
                "fonts/IBMPlexSans-Regular.woff2",
                "fonts/IBMPlexSans-SemiBold.woff2",
                "fonts/IBMPlexMono-Regular.woff2",
                "fonts/OFL.txt",
            )
        )
        for path in sorted(files):
            require(path.is_file() and not path.is_symlink(), f"Missing release member {path.name}")
            if path.suffix == ".json" and path.stem != "E1":
                require(read(path)["privacy"] == "public", "Private fixture")
            write(archive, path.relative_to(pkg.parent).as_posix(), path.read_bytes())
    bundle = out / (name + "-replay.zip")
    with zipfile.ZipFile(bundle, "w") as archive:
        for key in NAMES:
            record = seal(replay(example(key)))
            verify(record)
            write(archive, key + ".replay.json", canonical(record) + "\n")
        write(
            archive,
            "README.txt",
            "Run python3 SpecTrace-"
            + __version__
            + ".pyz replay corrected.replay.json\nUse Python 3.11+. All dossiers are document checks. Hardware untested.\n",
        )
    with zipfile.ZipFile(bundle) as archive:
        for key in NAMES:
            verify(json.loads(archive.read(key + ".replay.json")))
    for artifact in (app, bundle):
        print(sha256(artifact.read_bytes()).hexdigest(), artifact.name)


if __name__ == "__main__":
    base = Path(__file__).resolve().parents[1]
    build(base, base / "dist")
