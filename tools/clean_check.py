"""End-to-end CLI acceptance for the installed executable in a fresh directory."""

import hashlib
import json
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory


def test(cli):
    with TemporaryDirectory() as tmp:

        def run(*args, ok=True):
            call = subprocess.run([*cli, *args], cwd=tmp, text=True, capture_output=True, check=False)
            if (call.returncode == 0) != ok:
                raise RuntimeError((args, call.stdout, call.stderr))
            return call.stdout

        run("example", "sync", "-o", "old.json")
        run("example", "E1", "-o", "notice.json")
        run("example", "control", "-o", "control.json")
        out = []
        for name in ("old", "control"):
            out.append(
                json.loads(
                    run(
                        "check",
                        name + ".json",
                        "--json",
                        "--journal",
                        "runs.db",
                        "--export",
                        name + ".replay.json",
                    )
                )
            )
        run("add", "old.json", "notice.json", "-o", "new.json")
        run("add", "control.json", "notice.json", "-o", "other.json")
        stale = json.loads(run("check", "new.json", "--json"))
        assert stale["candidate"]["counts"]["unknown"] >= 1 and not stale["endorsed"]
        scope = json.loads(run("scope", "new.json"))["candidate"]
        run(
            "attest",
            "new.json",
            "candidate",
            scope,
            "--reviewer",
            "Release check",
            "--reason",
            "Checked E1 against the fictional F1 row 27",
            "-o",
            "reviewed.json",
        )
        after = json.loads(
            run("check", "reviewed.json", "--json", "--export", "decision.json", "--journal", "runs.db")
        )
        unaffected = json.loads(run("check", "other.json", "--json", "--journal", "runs.db"))
        assert unaffected == out[1] and unaffected["endorsed"]
        assert after["incumbent"] == out[0]["incumbent"]
        assert out[0]["endorsed"] and not after["endorsed"]
        assert out[0]["candidate"]["limiting"]["margin"] == "0.5"
        r = after["candidate"]["limiting"]
        assert (r["key"], r["margin"], r["unit"], r["refs"]) == ("delay_max", "-1.5", "ns", ["E1#1"])
        assert json.loads(run("replay", "decision.json", "--json")) == after
        assert json.loads(run("replay", "old.replay.json", "--json")) == out[0]
        live = json.loads(run("replay", "old.replay.json", "--against", "reviewed.json", "--json"))
        assert live["current"] == after and live["invalidated"] == ["candidate"]
        run("check", "old.json", "--journal", "runs.db", ok=False)
        journal = run("history", "runs.db", "sync", "--backup", "backup.json")
        run("recover", "backup.json", "new.db")
        assert run("history", "new.db", "sync") == journal
        run("report", "reviewed.json", "other.json", "-o", "report.html")
        assert "E1#1" in Path(tmp, "report.html").read_text()
        print(
            run("--version").strip(), "+0.5 ns -> -1.5 ns; independent U9 unchanged; backup recovered"
        )
        # Rebuild the manufacturer's continuous-SPI correction from only
        # its normalized erratum. The case is incomplete even before it.
        run("example", "clock", "-o", "pic.json")
        run("example", "clock-erratum", "-o", "pic-corrected.json")
        notice = json.loads(Path(tmp, "pic-corrected.json").read_text())["documents"][-1]
        assert notice["id"] == "DS80095A" and notice["date"] == "2001-02"
        Path(tmp, "silicon.json").write_text(json.dumps(notice))
        run("check", "pic.json", "--export", "pic.replay.json")
        run("add", "pic.json", "silicon.json", "-o", "pic-updated.json")
        diff = json.loads(run("replay", "pic.replay.json", "--against", "pic-updated.json", "--json"))
        initial, current = diff["historical"], diff["current"]
        assert diff["invalidated"] == ["candidate"] and diff["retained"] == ["incumbent"]
        assert initial["incumbent"] == current["incumbent"]
        assert not initial["endorsed"] and not current["endorsed"]
        assert (initial["candidate"]["status"], current["candidate"]["status"]) == ("unknown", "failed")

        def high(assessment):
            r = next(
                row for row in assessment["candidate"]["requirements"] if row["key"] == "sck_high_min"
            )
            return r["status"], r["margin"], r["unit"], r["refs"]

        assert high(initial) == ("supported", "150", "ns", ["C64A#1"])
        assert high(current) == ("failed", "-112.5", "ns", ["DS80095A#1"])
        assert current == json.loads(run("check", "pic-updated.json", "--json"))
        print("PIC16C64A SPI high time +150 ns -> -112.5 ns. Position unknown -> failed.")
        print("Decision SHA256", hashlib.sha256(Path(tmp, "decision.json").read_bytes()).hexdigest())


if __name__ == "__main__":
    test(sys.argv[1:] or ["spectrace"])
