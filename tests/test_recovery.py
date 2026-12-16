import sqlite3
from copy import deepcopy

import pytest

from spectrace.cli import main
from spectrace.codec import Invalid, canonical, read
from spectrace.demo import NAMES, example
from spectrace.engine import evaluate
from spectrace.replay import history, incremental, record, replay, restore, seal, verify


def test_retention_and_backup(tmp_path):
    path = tmp_path / "history.db"
    p = example("sync")
    a = record(path, p, expected="new")
    assert record(path, p)["head"] == a["head"]
    p2 = example("corrected")
    with pytest.raises(Invalid):
        record(path, p2, expected="new")
    b = record(path, p2, expected=a["head"])
    assert b["head"] != a["head"]
    events = history(path, "sync")
    assert [verify(e["bundle"])["endorsed"] for e in events] == [True, False]
    backup = [e["bundle"] for e in events]
    dest = tmp_path / "restored.db"
    assert restore(dest, backup)["sync"] == b["head"]
    assert history(dest, "sync") == events
    with pytest.raises(Invalid):
        restore(dest, backup)
    backup[1]["payload"]["case"]["candidate"] = "counterfeit"
    with pytest.raises(Invalid):
        restore(tmp_path / "broken.db", backup)
    with sqlite3.connect(path) as db:
        db.execute("UPDATE journal SET body=replace(body,'9.5 ns','7.5 ns') WHERE position=1")
    with pytest.raises(Invalid):
        history(path, "sync")


def test_rollback(tmp_path):
    path = tmp_path / "history.db"
    a = record(path, example("sync"))
    with sqlite3.connect(path) as db:
        db.execute(
            "CREATE TRIGGER interrupt BEFORE INSERT ON journal BEGIN SELECT RAISE(ABORT, 'fault'); END"
        )
    with pytest.raises(sqlite3.IntegrityError):
        record(path, example("corrected"))
    assert history(path, "sync")[-1]["head"] == a["head"]


def test_end_to_end(tmp_path):
    case = tmp_path / "case.json"
    proof = tmp_path / "proof.json"
    assert main(["example", "sync", "-o", str(case)]) == 0
    assert main(["check", str(case), "--export", str(proof)]) == 0
    assert main(["replay", str(proof)]) == 0
    assert verify(read(proof))["endorsed"]
    f = deepcopy(read(proof)["payload"])
    f["result"]["endorsed"] = False
    with pytest.raises(Invalid):
        verify(seal(f))


def test_equivalent_all_transitions():
    for before in NAMES:
        prior = evaluate(example(before))
        for after in NAMES:
            p = example(after)
            assert canonical(incremental(p, prior)[0]) == canonical(evaluate(p))
        assert verify(seal(replay(example(before)))) == prior
