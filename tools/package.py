"""Build a reproducible single-file application and the public replay collection."""

from __future__ import annotations

import json
import zipfile
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from spectrace import __version__
from spectrace.codec import canonical, read, require
from spectrace.demo import NAMES, example
from spectrace.replay import backup, history, record, replay, restore, seal, verify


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
            bundle_record = seal(replay(example(key)))
            verify(bundle_record)
            write(archive, key + ".replay.json", canonical(bundle_record) + "\n")
        pending = example("sync")
        pending["documents"].append({**example("E1"), "status": "pending", "rows": []})
        write(archive, "pending.replay.json", canonical(seal(replay(pending))) + "\n")
        with TemporaryDirectory() as tmp:
            db = Path(tmp) / "trigger.db"
            for state in (example("sync"), pending, example("corrected")):
                record(db, state)
            views = history(db, "sync")
            require(
                [verify(v["bundle"])["candidate"]["status"] for v in views]
                == ["supported", "unknown", "failed"],
                "Missing review state",
            )
            head = views[-1]["head"]
            preserved = backup(views)
            target = Path(tmp) / "restored.db"
            restore(target, preserved, expected=head)
            require(history(target, "sync") == views, "Release archive could not recover")
        write(archive, "trigger-journal.json", canonical(preserved) + "\n")
        write(archive, "trigger-head.txt", head + "\n")
        write(
            archive,
            "README.txt",
            f"""SpecTrace {__version__} public review collection
Use Python 3.11 or later. Run inside the extracted directory with the matching app.

python3 SpecTrace-{__version__}.pyz replay sync.replay.json
python3 SpecTrace-{__version__}.pyz replay pending.replay.json
python3 SpecTrace-{__version__}.pyz replay corrected.replay.json

The fictional U4 timing margin goes from +0.5 ns to -1.5 ns. The pending
source withholds support. U9 is the unaffected control. Rebuild a new
journal and compare its head with the copy kept separately for this release.

python3 SpecTrace-{__version__}.pyz recover trigger-journal.json restored.db --head {head}
python3 SpecTrace-{__version__}.pyz history restored.db sync

The PIC16C64A transfer compares a real timing correction on an assumed board.
The position was incomplete before this new high-time failure.

python3 SpecTrace-{__version__}.pyz replay clock.replay.json
python3 SpecTrace-{__version__}.pyz replay clock-erratum.replay.json

Every decision concerns document support only. No hardware was tested.
""",
        )
    with zipfile.ZipFile(bundle) as archive:
        for key in (*NAMES, "pending"):
            verify(json.loads(archive.read(key + ".replay.json")))
    print("Trigger journal head", head)
    for artifact in (app, bundle):
        print(sha256(artifact.read_bytes()).hexdigest(), artifact.name)


if __name__ == "__main__":
    base = Path(__file__).resolve().parents[1]
    build(base, base / "dist")
