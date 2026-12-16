"""Append-only, transactional local history, with revision-independent replay."""

from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from copy import deepcopy
from pathlib import Path

from . import __version__
from .codec import canonical, digest, loads, require
from .engine import evaluate, evaluate_part
from .evidence import scope_id, validate


def replay(pack):
    return {"engine": __version__, "case": deepcopy(pack), "result": evaluate(pack)}


def seal(payload):
    return {"payload": payload, "sha256": digest(payload)}


def verify(bundle):
    require(
        isinstance(bundle, dict)
        and set(bundle) == {"payload", "sha256"}
        and digest(bundle["payload"]) == bundle["sha256"],
        "Replay digest mismatch",
    )
    payload = bundle["payload"]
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
    for pos, parent, sha, body in db.execute(
        "SELECT position,parent,hash,body FROM journal WHERE id=? ORDER BY position", (case_id,)
    ):
        event = loads(body)
        require(
            event["case"]["id"] == case_id and parent == last and digest([last, event]) == sha,
            f"Damaged history at revision {pos}",
        )
        yield pos, sha, event
        last = sha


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
        event = {"case": pack, "result": result, "engine": __version__}
        if not old or canonical(old) != canonical(event):
            sha = digest([parent, event])
            cur = db.execute(
                "INSERT INTO journal(id,parent,hash,body) VALUES(?,?,?,?)",
                (pack["id"], parent, sha, canonical(event)),
            )
            position = cur.lastrowid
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


def restore(path, bundles):
    """Rebuild into a new journal from verified replays, with one transaction."""
    require(not Path(path).exists(), "Recovery needs a new path")
    require(isinstance(bundles, list) and bundles, "Empty recovery set")
    events = []
    for bundle in bundles:
        verify(bundle)
        events.append(bundle["payload"])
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
