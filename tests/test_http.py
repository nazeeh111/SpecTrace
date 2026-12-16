"""Run on a test host that supports loopback sockets."""

import json
import os
import threading
from http.server import ThreadingHTTPServer
from urllib.error import HTTPError
from urllib.request import ProxyHandler, Request, build_opener

import pytest

from spectrace.app import Session, handler
from spectrace.codec import canonical
from spectrace.demo import example
from spectrace.replay import verify


@pytest.mark.skipif(
    os.environ.get("SPECTRACE_TEST_HTTP") != "1", reason="Opt-in loopback for live HTTP validation"
)
def test_live_http():
    case = example("corrected")
    session = Session([case])
    with ThreadingHTTPServer(("127.0.0.1", 0), handler(session)) as server:
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            url = f"http://127.0.0.1:{server.server_port}"
            opener = build_opener(ProxyHandler({}))
            with opener.open(url + "/", timeout=10) as stream:
                body = stream.read().decode()
                assert session.token in body
                assert "E1#1" in body
            headers = {"Content-Type": "application/json", "Origin": url, "X-SpecTrace": session.token}
            for variant in (case, example("sync")):
                with opener.open(
                    Request(url + "/compute", canonical(variant).encode(), headers), timeout=10
                ) as stream:
                    assert verify(json.load(stream))["endorsed"] == (len(variant["documents"]) == 2)
            with pytest.raises(HTTPError):
                opener.open(
                    Request(url + "/compute", b"{}", {**headers, "Origin": "https://example.org"}),
                    timeout=10,
                )
        finally:
            server.shutdown()
            thread.join()
