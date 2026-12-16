"""Portable reports and a loopback-only, in-memory comparison UI."""

from __future__ import annotations

import tempfile
import webbrowser
from base64 import b64decode, b64encode
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from importlib.resources import files
from pathlib import Path
from secrets import compare_digest, token_urlsafe
from urllib.parse import urlsplit

from .codec import Invalid, canonical, loads, require
from .evidence import applicable, document_problem, review, scope_id
from .imports import attach, field_units, new_position, parse_board, parse_pio, stage_bytes
from .profiles import PROFILES
from .replay import replay, seal, verify


def render(pack):
    if "payload" in pack:
        verify(pack)
        return pack
    return seal(replay(pack))


def page(cases, token=""):
    require(bool(cases), "At least one case required")
    data = canonical(
        {
            "cases": [render(c) for c in cases],
            "token": token,
            "profiles": {k: field_units(k) for k in PROFILES},
        }
    )
    root = files("spectrace").joinpath("web")

    def asset(name):
        return root.joinpath(name).read_text(encoding="utf-8")

    fonts = root.joinpath("fonts")
    styles = ["/* " + fonts.joinpath("OFL.txt").read_text(encoding="utf-8") + " */"]
    for family, weight in (("Sans", "Regular"), ("Sans", "SemiBold"), ("Mono", "Regular")):
        blob = b64encode(fonts.joinpath(f"IBMPlex{family}-{weight}.woff2").read_bytes()).decode()
        styles.append(
            "@font-face{font-family:'IBM Plex "
            + family
            + "';font-weight:"
            + ("600" if weight == "SemiBold" else "400")
            + ";font-display:swap;src:url(data:font/woff2;base64,"
            + blob
            + ") format('woff2')}"
        )
    return (
        asset("index.html")
        .replace("@STYLE@", "".join(styles) + asset("style.css"))
        .replace("@APP@", asset("app.js"))
        .replace("@NONCE@", token_urlsafe(24))
        .replace(
            "@STATE@", data.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
        )
    )


def import_file(pack, request):
    """Accept bytes from the open tab, never a server-side path or URL."""
    raw = b64decode(request["content"], validate=True)
    require(0 < len(raw) <= 5_000_000, "Supply a nonempty file up to 5 MB or use the command line")
    form = request["form"]
    kind = form["format"]
    if kind == "source":
        targets = {
            "candidate": [pack["candidate"]],
            "incumbent": [pack["incumbent"]],
            "both": list(dict.fromkeys([pack["incumbent"], pack["candidate"]])),
            "board": ["@board"],
            "notice": ["*"],
        }
        require(form["applies"] in targets, "Select which device this source covers")
        doc = stage_bytes(
            raw,
            doc_id=form["id"],
            revision=form["revision"],
            date=form["date"],
            kind=form["kind"],
            applies=targets[form["applies"]],
        )
        return {"snapshot": render(attach(pack, doc)), "staged": doc}
    board = dict(pack["board"])
    if kind == "connections":
        board.update(parse_board(raw, form["suffix"], form["ref"]))
    elif kind == "conditions":
        op = loads(raw)
        require(isinstance(op, dict) and op.keys() == {"fixed", "modes"}, "Expected fixed and modes")
        board.update(op)
    elif kind == "firmware":
        board["firmware"] = loads(raw)
    elif kind == "pio":
        require(board.get("profile") == "pixel", "PIO timing requires a pixel position")
        timing = parse_pio(raw.decode("utf-8-sig"), form["rate"])
        board["firmware"] = {**board.get("firmware", {}), **timing}
    else:
        raise Invalid("Unsupported local file format")
    # Re-open both reviews even if a new input file normalizes to the same values.
    return {"snapshot": render({**pack, "board": board, "privacy": "private", "reviews": {}})}


class Session:
    """A running instance has no write endpoint, filesystem browser or remote transport."""

    def __init__(self, cases):
        self.token = token_urlsafe(32)
        # Never attach private case content to an unauthenticated root page.
        public = all(c.get("privacy") == "public" for c in cases)
        self.route = "/" if public else "/" + token_urlsafe(32) + "/"
        self.body = page(cases, self.token).encode()

    def compute(self, origin, authority, token, raw, action="/compute"):
        require(
            urlsplit(origin).scheme == "http"
            and origin == "http://" + authority
            and authority.startswith("127.0.0.1:"),
            "Use the local SpecTrace tab",
        )
        require(compare_digest(self.token, token), "Session expired")
        require(0 < len(raw) <= 8_000_000, "Input must be under 8 MB")
        request = loads(raw)
        if action == "/new":
            return canonical(
                render(
                    new_position(
                        request["id"],
                        request["ref"],
                        request["profile"],
                        request["incumbent"],
                        request["candidate"],
                    )
                )
            ).encode()
        if action == "/compute":
            if isinstance(request, dict) and "payload" not in request:
                request["privacy"] = "private"
            return canonical(render(request)).encode()
        require(action in ("/attach", "/attest", "/import"), "Unknown local operation")
        bundle = request["snapshot"]
        verify(bundle)
        pack = bundle["payload"]["case"]
        pack["privacy"] = "private"
        if action == "/import":
            try:
                return canonical(import_file(pack, request)).encode()
            except (Invalid, KeyError, TypeError, ValueError):
                raise
            except Exception as exc:
                # PDF and XML libraries have distinct exceptions. Do not expose
                # raw document data in an HTTP traceback on parsing errors.
                raise Invalid("Could not read file. Check its type and contents") from exc
        if action == "/attach":
            pack = attach(pack, loads(request["document"]))
        else:
            require(
                request["role"] in ("incumbent", "candidate") and request.get("checked") is True,
                "Confirm review coverage first",
            )
            part = pack[request["role"]]
            require(
                all(not document_problem(doc) for doc in applicable(pack, part)),
                "Resolve the pending document in the review workflow first",
            )
            require(
                any(d.get("kind") == "datasheet" and part in d["applies"] for d in pack["documents"]),
                "Add the exact part datasheet before reviewing coverage",
            )
            review(pack, part, request["reviewer"], request["reason"], scope_id(pack, part))
        return canonical(render(pack)).encode()


def handler(session):
    class Local(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        @property
        def authority(self):
            return "127.0.0.1:" + str(self.server.server_port)

        def reply(self, code, data, mime="application/json"):
            self.send_response(code)
            self.send_header("Content-Type", mime + "; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("X-Frame-Options", "DENY")
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):
            if self.path != session.route or self.headers.get("Host") != self.authority:
                return self.reply(404, b"{}")
            self.reply(200, session.body, "text/html")

        def do_POST(self):
            if (
                self.path not in ("/compute", "/attach", "/attest", "/import", "/new")
                or self.headers.get("Host") != self.authority
                or self.headers.get_content_type() != "application/json"
            ):
                return self.reply(403, b"{}")
            try:
                size = int(self.headers.get("Content-Length", "0"))
                require(0 < size <= 8_000_000, "Invalid request size")
                raw = self.rfile.read(size)
                result = session.compute(
                    self.headers.get("Origin", ""),
                    self.authority,
                    self.headers.get("X-SpecTrace", ""),
                    raw,
                    self.path,
                )
            except (
                TypeError,
                KeyError,
                ValueError,
                IndexError,
                AttributeError,
                ArithmeticError,
                RecursionError,
            ) as exc:
                return self.reply(400, canonical({"error": str(exc)}).encode())
            self.reply(200, result)

    return Local


def serve(cases, port=0, browser=True):
    session = Session(cases)
    try:
        server = ThreadingHTTPServer(("127.0.0.1", port), handler(session))
    except PermissionError:
        # A managed workstation may disallow listening sockets. Still allow
        # inspection and export without weakening the loopback restriction.
        folder = Path("local")
        folder.mkdir(mode=0o700, exist_ok=True)
        with tempfile.NamedTemporaryFile(
            "w", encoding="utf-8", prefix="spectrace-", suffix=".html", dir=folder, delete=False
        ) as f:
            f.write(page(cases))
        name = Path(f.name).resolve()
        print("Loopback unavailable. Read-only report saved to", name, flush=True)
        if browser:
            webbrowser.open(name.as_uri())
        return
    with server:
        url = f"http://127.0.0.1:{server.server_port}" + session.route
        print("SpecTrace is running at", url, flush=True)
        if browser:
            webbrowser.open(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
