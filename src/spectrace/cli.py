"""Command-line application. All structured output goes to stdout, errors to stderr."""

from __future__ import annotations

import argparse
import os
import sqlite3
import sys
from pathlib import Path

from . import __version__
from .codec import Invalid, canonical, read, require, save
from .demo import NAMES, citation, drill, example
from .engine import evaluate
from .evidence import review, scope_id, validate
from .imports import assemble, attach, import_board, import_document, new_position, pio_pulses
from .profiles import PROFILES
from .replay import against, backup, history, record, replay, restore, seal, verify


def margin(row):
    return (
        ("+" if not row["margin"].startswith("-") else "") + row["margin"] + " " + row["unit"]
        if "margin" in row
        else "—"
    )


def describe(pack, result, all_rows=False):
    r = result["candidate"]
    row = r["limiting"]
    print(f"{r['status'].upper()} · {r['part']} at {result['ref']} · {row['key']} {margin(row)}")
    print(row["detail"])
    print(r["change"])
    print("Document support only · no hardware qualification")
    for role in ("candidate", "incumbent"):
        item = result[role]
        print(
            f"\n{role.title()} · {item['part']} · {item['status']} · "
            + " / ".join(f"{v} {k}" for k, v in item["counts"].items())
        )
        rows = item["requirements"] if all_rows else [item["limiting"]]
        for x in rows:
            print(
                f"  {x['mode']} · {x['area']} · {x['key']} · {x['status']} {margin(x)} · {x['detail']}"
            )
            for ref in x["refs"]:
                info = citation(pack, ref)
                text = f"    {ref} · {info['revision']} · {info['date']}"
                if "cite" in info:
                    c = info["cite"]
                    text += (
                        f" · p. {c['page']} · {c['table']} · {c['row']} / {c['column']} · {c['header']}"
                    )
                    if c.get("pdf_page", c["page"]) != c["page"]:
                        text += f" · PDF page {c['pdf_page']}"
                    if c["notes"]:
                        text += " · " + " / ".join(c["notes"])
                    if info.get("replaces"):
                        text += " · replaces " + info["replaces"]
                print(text)
                if isinstance(info.get("source"), str) and info["source"].startswith("https://"):
                    loc = info.get("cite", {})
                    page = loc.get("pdf_page", loc.get("page"))
                    print("      " + info["source"] + (f"#page={page}" if page else ""))
                if all_rows and info.get("sha256"):
                    print("      SHA-256 " + info["sha256"])


def parser():
    root = argparse.ArgumentParser(
        prog="spectrace", description="Evidence for no-change part substitutions"
    )
    root.add_argument("--version", action="version", version=__version__)
    subs = root.add_subparsers(dest="command", required=True)

    def command(name, help_, *fields):
        p = subs.add_parser(name, help=help_)
        for field in fields:
            p.add_argument(field)
        return p

    def emit(p):
        p.add_argument("-o", "--output", type=Path, required=True)
        return p

    p = command("demo", "recompute four bulletin states and verify all replays")
    p.add_argument("--out", type=Path)
    p.add_argument("--json", action="store_true")
    emit(command("example", "copy an installed example")).add_argument("name", choices=(*NAMES, "E1"))
    p = emit(command("new", "start a private position without assumed limits", "id"))
    p.add_argument("--profile", required=True, choices=sorted(PROFILES))
    for arg in ("ref", "incumbent", "candidate"):
        p.add_argument("--" + arg, required=True)
    p = command("check", "evaluate both parts independently", "case")
    p.add_argument("--json", action="store_true")
    p.add_argument("--all", action="store_true")
    p.add_argument("--export", type=Path)
    p.add_argument("--journal", type=Path)
    p.add_argument("--parent", help="expected journal head hash or 'new'")
    p = command("replay", "verify digest and recompute without a model", "bundle")
    p.add_argument("--json", action="store_true")
    p.add_argument("--against", type=Path, help="Test a historical decision against a current case")
    p = command("history", "list or back up earlier decisions", "journal", "case_id")
    p.add_argument("--backup", type=Path)
    command("recover", "rebuild a new journal from replay backup", "backup", "journal").add_argument(
        "--head"
    )
    p = emit(command("netlist", "read a KiCad PCB, XML netlist or connection CSV", "file", "ref"))
    p.add_argument("--roles", type=Path)
    emit(command("pio", "derive pulse widths for the Pico example loop", "file", "rate"))
    p = emit(
        command(
            "assemble",
            "join a position manifest to local inputs",
            "position",
            "connections",
            "conditions",
            "firmware",
        )
    )
    p.add_argument("documents", nargs="+")
    p = emit(command("document", "stage a local PDF or page-delimited text for review", "file"))
    for field in ("id", "revision", "date", "kind"):
        p.add_argument("--" + field, required=True)
    p.add_argument("--applies", action="append", required=True)
    p = emit(command("propose", "extract and pause for a named reviewer", "staged", "db", "thread"))
    for flag in ("endpoint", "model", "consent"):
        p.add_argument("--" + flag)
    p = emit(
        command(
            "preview",
            "inspect the exact model request and consent digest",
            "staged",
            "endpoint",
            "model",
        )
    )
    emit(
        command("resume", "recover an interrupted review or commit decisions", "db", "thread")
    ).add_argument("--decision")
    emit(command("evaluate", "run local Langfuse evaluation on scored results", "results"))
    p = emit(
        command("refresh", "check a new artifact against a registered source", "case", "id", "file")
    )
    p.add_argument("--revision", required=True)
    p.add_argument("--date", required=True)
    emit(command("add", "append a notice or a pending local document", "case", "document"))
    command("scope", "print the digests a reviewer must inspect", "case")
    p = emit(command("attest", "record extent of a completed scope review", "case", "role", "digest"))
    p.add_argument("--reviewer", required=True)
    p.add_argument(
        "--after",
        help="current journal head when withdrawing a restriction or restoring an earlier scope",
    )
    p.add_argument("--reason", required=True)
    p = command("report", "write a portable interactive HTML report")
    p.add_argument("cases", nargs="*")
    emit(p)
    p = command("app", "launch the local board inspector")
    p.add_argument("cases", nargs="*")
    p.add_argument("--port", type=int, default=0)
    p.add_argument("--no-browser", action="store_true")
    emit(command("review-form", "prepare blank dispositions for a pending review", "pending"))
    return root


def run(a):
    cmd = a.command
    if cmd == "demo":
        demo = drill(a.out)
        if a.json:
            print(canonical(demo))
        else:
            print("Propagation delay · fictional E1 bulletin")
            print(
                "Supported "
                + margin(demo["before"])
                + " → pending review → failed "
                + margin(demo["after"])
            )
            print(demo["change"])
            print("Unrelated U9 remains supported · full recomputation and four replays agree")
            spi = demo["continuous_spi"]
            print(
                "Microchip DS80095A · continuous SCK high",
                margin(spi["before"]),
                "→",
                margin(spi["after"]),
            )
            print("Timing reversal only · other MCU requirements remain unknown")
    elif cmd == "new":
        save(a.output, new_position(a.id, a.ref, a.profile, a.incumbent, a.candidate))
    elif cmd == "example":
        save(a.output, example(a.name))
    elif cmd in ("check", "replay"):
        if cmd == "check":
            pack = validate(read(a.case))
            if a.journal:
                event = record(a.journal, pack, expected=a.parent)
                print(f"Revision {event['position']} · {event['head']}", file=sys.stderr)
                result = event["result"]
            else:
                require(a.parent is None, "--parent requires a journal")
                result = evaluate(pack)
            if a.export:
                save(a.export, seal(replay(pack)))
        else:
            bundle = read(a.bundle)
            if a.against:
                pack = read(a.against)
                report = against(bundle, pack)
                if a.json:
                    print(canonical(report))
                    return
                print(
                    "Invalidated",
                    ", ".join(report["invalidated"]) or "none",
                    "· retained",
                    ", ".join(report["retained"]) or "none",
                )
                result = report["current"]
            else:
                result = verify(bundle)
                pack = bundle["payload"]["case"]
                if not a.json:
                    print("Historical result · supply --against CASE to check current support")
        if a.json:
            print(canonical(result))
        else:
            describe(pack, result, getattr(a, "all", False))
    elif cmd == "history":
        entries = history(a.journal, a.case_id)
        if a.backup:
            save(a.backup, backup(entries))
        for event in entries:
            saved = event["bundle"]["payload"]
            if saved["engine"] != __version__:
                print(
                    event["position"],
                    event["head"],
                    "Archived · use engine",
                    saved["engine"],
                    "to replay",
                )
                continue
            decision = verify(event["bundle"])["candidate"]
            print(event["position"], event["head"], decision["status"], margin(decision["limiting"]))
    elif cmd == "recover":
        print(canonical(restore(a.journal, read(a.backup), expected=a.head)))
    elif cmd == "netlist":
        save(a.output, import_board(a.file, a.ref, read(a.roles) if a.roles else None))
    elif cmd == "pio":
        save(a.output, pio_pulses(a.file, a.rate))
    elif cmd == "assemble":
        save(a.output, assemble(a.position, a.connections, a.conditions, a.firmware, a.documents))
    elif cmd == "document":
        save(
            a.output,
            import_document(
                a.file, doc_id=a.id, revision=a.revision, date=a.date, kind=a.kind, applies=a.applies
            ),
        )
    elif cmd == "evaluate":
        from .evaluation import experiment

        save(a.output, experiment(read(a.results)))
    elif cmd == "review-form":
        from .workflow import review_form

        save(a.output, review_form(read(a.pending)))
    elif cmd == "preview":
        from .extract import request_material

        raw, consent = request_material(read(a.staged), a.endpoint, a.model)
        save(a.output, {"endpoint": a.endpoint, "body": raw, "consent": consent})
    elif cmd in ("propose", "resume"):
        from .workflow import advance

        if cmd == "resume":
            output = advance(a.db, a.thread, decision=read(a.decision) if a.decision else None)
        else:
            require(
                bool(a.endpoint) == bool(a.model),
                "Provide both endpoint and model or keep extraction local",
            )
            output = advance(
                a.db,
                a.thread,
                staged=read(a.staged),
                endpoint=a.endpoint,
                model=a.model,
                consent=a.consent,
                key=os.environ.get("SPECTRACE_MODEL_KEY") if a.endpoint and a.consent else None,
            )
        save(a.output, output)
    elif cmd == "refresh":
        pack = validate(read(a.case))
        doc = next((d for d in pack["documents"] if d["id"] == a.id), None)
        require(doc is not None, "Unknown document")
        fresh = import_document(
            a.file,
            doc_id=a.id,
            revision=a.revision,
            date=a.date,
            kind=doc["kind"],
            applies=doc["applies"],
        )["document"]
        if any(doc.get(k) != fresh[k] for k in ("sha256", "revision", "date")):
            doc.clear()
            doc.update(fresh)
            pack["privacy"] = "private"
        save(a.output, pack)
    elif cmd == "add":
        save(a.output, attach(read(a.case), read(a.document)))
    elif cmd == "scope":
        pack = validate(read(a.case))
        print(canonical({role: scope_id(pack, pack[role]) for role in ("incumbent", "candidate")}))
    elif cmd == "attest":
        require(a.role in ("incumbent", "candidate"), "Choose candidate or incumbent")
        pack = validate(read(a.case))
        review(pack, pack[a.role], a.reviewer, a.reason, a.digest)
        if a.after:
            require(
                len(a.after) == 64 and all(c in "0123456789abcdef" for c in a.after),
                "Expected current journal SHA-256",
            )
            pack["reviews"][pack[a.role]]["after"] = a.after
        save(a.output, pack)
    elif cmd in ("app", "report"):
        from .app import page, serve

        cases = [read(f) for f in a.cases] or [
            example(k)
            for k in (
                "corrected",
                "sync",
                "control",
                "pixel",
                "pixel-shifted",
                "pca-d-plain",
                "pca-d",
                "pca-e",
                "clock",
                "clock-erratum",
            )
        ]
        if cmd == "report":
            a.output.parent.mkdir(exist_ok=True, parents=True)
            with open(a.output, "x", encoding="utf-8", opener=_private) as f:
                f.write(page(cases))
        else:
            serve(cases, a.port, not a.no_browser)


def _private(path, flags):
    return os.open(path, flags, 0o600)


def main(argv=None):
    try:
        args = list(sys.argv[1:] if argv is None else argv)
        run(parser().parse_args(args or ["app"]))
    except (
        Invalid,
        OSError,
        ValueError,
        TypeError,
        KeyError,
        IndexError,
        RecursionError,
        ArithmeticError,
        sqlite3.Error,
    ) as exc:
        print(f"Cannot decide · {exc}", file=sys.stderr)
        return 2
    return 0
