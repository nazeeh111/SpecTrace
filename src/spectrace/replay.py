"""Append-only, transactional local history, with revision-independent replay."""

from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from copy import deepcopy
from pathlib import Path

from . import __version__
from .codec import canonical, digest, loads, require
from .engine import evaluate, evaluate_part
from .evidence import applicable, scope_id, validate


def replay(pack):
    return {"engine": __version__, "case": deepcopy(pack), "result": evaluate(pack)}


def seal(payload):
    return {"payload": payload, "sha256": digest(payload)}


def _unseal(bundle):
    require(
        isinstance(bundle, dict)
        and set(bundle) == {"payload", "sha256"}
        and digest(bundle["payload"]) == bundle["sha256"],
        "Replay digest mismatch",
    )
    payload = bundle["payload"]
    require(
        isinstance(payload, dict)
        and set(payload) == {"engine", "case", "result"}
        and isinstance(payload["engine"], str)
        and isinstance(payload["case"], dict)
        and isinstance(payload["result"], dict),
        "Malformed replay",
    )
    return payload


def verify(bundle):
    payload = _unseal(bundle)
    require(payload.get("engine") == __version__, "Install the recorded engine version to replay")
    rebuilt = evaluate(payload["case"])
    require(canonical(rebuilt) == canonical(payload["result"]), "Recorded verdict does not recompute")
    return rebuilt


def incremental(pack, prior=None):
    """Exact reuse per part, with no positive-fact-only dependency shortcuts.

    'prior' must be a trusted in-process or history result, never a user upload.
    External replay files always go through verify() before reuse.
    """
    validate(pack)
    result = {"id": pack["id"], "ref": pack["board"].get("ref"), "qualification": "not tested"}
    work = {"reused": [], "recomputed": []}
    for role in ("incumbent", "candidate"):
        part = pack[role]
        old = (prior or {}).get(role)
        if old and old["part"] == part and old["scope"] == scope_id(pack, part, include_receipt=True):
            result[role] = deepcopy(old)
            work["reused"].append(role)
        else:
            result[role] = evaluate_part(pack, part)
            work["recomputed"].append(role)
    result["endorsed"] = result["candidate"]["status"] == "supported"
    return result, work


@contextmanager
def _db(path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        path.touch(mode=0o600, exist_ok=True)
    con = sqlite3.connect(path, timeout=10)
    try:
        con.execute("PRAGMA trusted_schema=OFF")
        con.execute("PRAGMA synchronous=FULL")
        con.execute("""CREATE TABLE IF NOT EXISTS journal(
          position INTEGER PRIMARY KEY, id TEXT NOT NULL, parent TEXT, hash TEXT UNIQUE NOT NULL, body TEXT NOT NULL
        )""")
        con.execute("BEGIN IMMEDIATE")
        yield con
        con.commit()
    except BaseException:
        con.rollback()
        raise
    finally:
        con.close()


def _events(db, case_id):
    last = None
    for rev, (pos, parent, sha, body) in enumerate(
        db.execute(
            "SELECT position,parent,hash,body FROM journal WHERE id=? ORDER BY position", (case_id,)
        ),
        1,
    ):
        event = loads(body)
        require(
            event["case"]["id"] == case_id and parent == last and digest([last, event]) == sha,
            f"Damaged history at revision {pos}",
        )
        yield rev, sha, event
        last = sha


def _historical_guard(previous, pack, result):
    """An old replay cannot supersede a more recent restriction by accident.

    A genuine withdrawal is a fresh reviewed decision naming the current
    journal head. Keep this separate from optimistic writer concurrency.
    """
    if not previous or not result["endorsed"]:
        return
    _, head, latest = previous[-1]
    part = pack["candidate"]
    if canonical(latest["case"]) == canonical(pack):
        return

    def restrictions(case):
        return {
            d["id"]
            for d in applicable(case, part)
            if d.get("kind") in ("notice", "erratum")
            or any(r.get("key") == "ban" for r in d.get("rows", []))
        }

    new_scope = scope_id(pack, part)
    latest_scope = scope_id(latest["case"], part)
    revisiting = new_scope != latest_scope and any(
        scope_id(event["case"], part) == new_scope for _, _, event in previous[:-1]
    )
    removed = restrictions(latest["case"]) - restrictions(pack)
    if removed or revisiting:
        require(
            pack["reviews"][part].get("after") == head,
            "A historical scope or withdrawn restriction needs a fresh candidate review. "
            f"After reconciling the change, attest with --after {head}",
        )


def record(path, pack, *, expected=None):
    """One writer, checked parent and atomic append. No changes on a no-op."""
    validate(pack)
    with _db(path) as db:
        previous = list(_events(db, pack["id"]))
        position, parent, old = previous[-1] if previous else (None, None, None)
        if expected is not None:
            require(expected == (parent or "new"), "History advanced. Review the new head first")
        if old and old["engine"] == __version__:
            # Never trust a cached endorsement from a database supplied by a caller.
            verify(seal(old))
        prior = old["result"] if old and old["engine"] == __version__ else None
        result, work = incremental(pack, prior)
        _historical_guard(previous, pack, result)
        event = {"case": pack, "result": result, "engine": __version__}
        if not old or canonical(old) != canonical(event):
            sha = digest([parent, event])
            db.execute(
                "INSERT INTO journal(id,parent,hash,body) VALUES(?,?,?,?)",
                (pack["id"], parent, sha, canonical(event)),
            )
            position = len(previous) + 1
        else:
            sha = parent
        return {"position": position, "head": sha, "work": work, "result": result}


def history(path, case_id):
    require(Path(path).is_file(), "History does not exist")
    with _db(path) as db:
        return [
            {"position": pos, "head": sha, "bundle": seal(event)}
            for pos, sha, event in _events(db, case_id)
        ]


def backup(entries):
    """A self-contained archive with continuity proofs, including the trusted head to pin."""
    require(entries, "No journal entries")
    return seal({"format": "spectrace/journal-1", "head": entries[-1]["head"], "entries": entries})


def restore(path, bundles, *, expected=None):
    """Rebuild a new journal atomically. Never reuse a result produced by another engine."""
    require(not Path(path).exists(), "Recovery needs a new path")
    if isinstance(bundles, dict):
        require(digest(bundles.get("payload")) == bundles.get("sha256"), "Archive digest mismatch")
        archive = bundles["payload"]
        require(
            archive.get("format") == "spectrace/journal-1" and archive["entries"], "Invalid archive"
        )
        previous = None
        cases = set()
        for i, entry in enumerate(archive["entries"], 1):
            event = _unseal(entry["bundle"])
            cases.add(event["case"]["id"])
            previous = digest([previous, event])
            require(
                entry["head"] == previous and entry["position"] == i and len(cases) == 1,
                "Broken revision chain",
            )
        require(
            archive["head"] == previous and (expected is None or previous == expected),
            "Restore head differs from the pinned revision",
        )
        bundles = [entry["bundle"] for entry in archive["entries"]]
    else:
        require(expected is None, "Pinned recovery requires a journal archive")
    require(isinstance(bundles, list) and bundles, "Empty recovery set")
    events = []
    for bundle in bundles:
        event = _unseal(bundle)
        if event["engine"] == __version__:
            verify(bundle)
        events.append(event)
    heads = {}
    with _db(path) as db:
        require(
            db.execute("SELECT COUNT(*) FROM journal").fetchone()[0] == 0, "Recovery target changed"
        )
        for event in events:
            case_id = event["case"]["id"]
            parent = heads.get(case_id)
            heads[case_id] = digest([parent, event])
            db.execute(
                "INSERT INTO journal(id,parent,hash,body) VALUES(?,?,?,?)",
                (case_id, parent, heads[case_id], canonical(event)),
            )
    return heads


def against(bundle, current):
    """Verify a historical computation and assess its currency separately."""
    old = verify(bundle)
    require(bundle["payload"]["case"]["id"] == current["id"], "Select the same case ID")
    now, work = incremental(current, old)
    return {
        "historical": old,
        "current": now,
        "invalidated": work["recomputed"],
        "retained": work["reused"],
    }
