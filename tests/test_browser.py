"""Browser product tests for an isolated, ephemeral HTTP session of public fixtures.

Run with SPECTRACE_TEST_BROWSER=1 on a host that supports loopback. Neither
private case files nor an existing user browser profile are involved.
"""

import json
import os
import threading
from http.server import ThreadingHTTPServer
from pathlib import Path

import pytest

from spectrace.app import Session, handler
from spectrace.app import page as portable
from spectrace.codec import read
from spectrace.demo import example
from spectrace.replay import verify


@pytest.mark.skipif(
    os.environ.get("SPECTRACE_TEST_BROWSER") != "1", reason="Opt-in disposable test browser"
)
def test_public_ui(tmp_path):
    from playwright.sync_api import sync_playwright

    samples = [
        example(n) for n in ("corrected", "sync", "control", "pixel", "pixel-shifted", "pca-d", "pca-e")
    ]
    with ThreadingHTTPServer(("127.0.0.1", 0), handler(Session(samples))) as server:
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            with sync_playwright() as playwright:
                browser = playwright.chromium.launch()
                page = browser.new_page(viewport={"width": 1440, "height": 900}, accept_downloads=True)
                errors = []
                requested = []
                page.on("request", lambda req: requested.append((req.method, req.url)))
                page.on("pageerror", lambda e: errors.append(str(e)))
                url = f"http://127.0.0.1:{server.server_port}"
                page.goto(url + "/")
                page.get_by_text("−1.5 ns", exact=True).first.wait_for(timeout=7000)
                assert "E1#1" in page.locator("#evidence").inner_text()
                assert "11.5 ns" in page.locator("#evidence").inner_text()
                assert page.evaluate(
                    "document.fonts.ready.then(()=>document.fonts.check('14px \"IBM Plex Sans\"'))"
                )
                for width in (1440, 768, 390):
                    page.set_viewport_size({"width": width, "height": 900})
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
                    for sel in ["#parts", "#rows", "#headline", "#evidence"]:
                        assert page.locator(sel).evaluate("(a)=>a.scrollWidth<=a.clientWidth+1"), (
                            sel,
                            width,
                        )
                    if os.environ.get("SPECTRACE_CAPTURE"):
                        dest = Path(os.environ["SPECTRACE_CAPTURE"])
                        dest.mkdir(parents=True, exist_ok=True)
                        page.screenshot(path=str(dest / f"review-{width}.png"))
                page.get_by_label("Position", exact=True).select_option("1")
                assert "+0.5 ns" in page.locator("#headline").inner_text()
                page.set_viewport_size({"width": 1440, "height": 900})
                page.get_by_role("button", name="Pico to NeoPixel").click()
                page.get_by_label("Filter requirements").select_option("failed")
                assert page.locator("#rows button").count() == 2
                page.get_by_role("button", name="Input high").click()
                evidence = page.locator("#evidence").inner_text()
                assert "3.15 V" in evidence and "WS61" in evidence and "RP2040" in evidence
                with page.expect_download() as info:
                    page.get_by_role("button", name="Export replay").click()
                info.value.save_as(tmp_path / "output.json")
                assert verify(read(tmp_path / "output.json"))["candidate"]["status"] == "failed"
                page.get_by_role("button", name="Edit inputs").click()
                page.get_by_role("button", name="Connections", exact=True).click()
                assert "PAD2.1" in page.locator("#form").inner_text()
                page.get_by_role("button", name="Firmware", exact=True).click()
                assert page.get_by_label("Firmware · t1l", exact=True).input_value() == "500 ns"
                page.get_by_role("button", name="Case JSON", exact=True).click()
                field = page.get_by_label("Case JSON", exact=True)
                field.fill('{"broken":true}')
                page.get_by_role("button", name="Recompute").click()
                page.locator("#error").get_by_text("Expected spectrace/1", exact=False).wait_for(
                    timeout=5000
                )
                data = example("sync")
                data["board"]["fixed"]["delay_budget"] = "7 ns"
                field.fill(json.dumps(data))
                page.get_by_role("button", name="Recompute").click()
                page.get_by_text("−2.5 ns", exact=True).first.wait_for(timeout=5000)
                page.get_by_label("Find a requirement").fill("delay_max")
                assert page.locator("#rows button").count() == 1
                page.get_by_role("button", name="Edit inputs").click()
                page.get_by_role("button", name="Conditions", exact=True).click()
                page.get_by_label("Fixed inputs · delay_budget", exact=True).fill("9 ns")
                page.get_by_role("button", name="Recompute").click()
                page.get_by_text("−0.5 ns", exact=True).first.wait_for(timeout=5000)
                page.get_by_role("button", name="Review scope", exact=True).click()
                page.get_by_role("button", name="Record review").click()
                page.locator("#reviewError").get_by_text("Confirm review", exact=False).wait_for(
                    timeout=5000
                )
                page.get_by_label("Reviewer", exact=True).fill("Test reviewer")
                page.get_by_label("Review rationale").fill("Changed timing contract inspected")
                page.get_by_role("checkbox").check()
                page.get_by_role("button", name="Record review").click()
                page.locator("#reviewDialog").wait_for(state="hidden", timeout=5000)
                assert "−0.5 ns" in page.locator("#headline").inner_text()
                page.get_by_role("button", name="Add evidence").click()
                doc = tmp_path / "E1.json"
                doc.write_text(json.dumps(example("E1")))
                page.get_by_label("Evidence JSON").set_input_files(doc)
                page.get_by_role("button", name="Add and recheck").click()
                page.locator("#reviewDialog").wait_for(state="hidden", timeout=5000)
                assert "−2.5 ns" in page.locator("#headline").inner_text()
                assert "E1#1" in page.locator("#evidence").inner_text()
                assert page.get_by_role("button", name="Review scope", exact=True).is_visible()
                page.set_viewport_size({"width": 390, "height": 860})
                page.get_by_role("button", name="Add evidence").click()
                page.locator("#fileKind").select_option("source")
                source = tmp_path / "notice.txt"
                source.write_text("A new uncited restriction")
                page.locator("#docFile").set_input_files(source)
                page.locator("#docId").fill("NEW-2")
                page.locator("#docKind").select_option("notice")
                page.locator("#docRev").fill("B")
                page.locator("#docDate").fill("2026-10")
                assert page.locator("#reviewDialog").evaluate("(e)=>e.scrollWidth<=e.clientWidth+1")
                with page.expect_download(timeout=6000) as incoming:
                    page.get_by_role("button", name="Stage and download").click()
                incoming.value.save_as(tmp_path / "source.json")
                pending = read(tmp_path / "source.json")
                assert pending["document"]["status"] == "pending"
                assert pending["pages"][0]["text"] == "A new uncited restriction"
                page.get_by_role("button", name="Review scope", exact=True).click()
                page.get_by_label("Reviewer", exact=True).fill("Test reviewer")
                page.get_by_label("Review rationale").fill("Incomplete")
                page.get_by_role("checkbox").check()
                page.get_by_role("button", name="Record review").click()
                page.locator("#reviewError").get_by_text(
                    "Resolve the pending document", exact=False
                ).wait_for(timeout=5000)
                page.locator("#cancelReview").click()
                page.locator("#newCase").click()
                page.get_by_role("button", name="Create position").click()
                page.locator("#newError").get_by_text("Complete all fields", exact=False).wait_for(
                    timeout=5000
                )
                page.get_by_label("Position name").fill("Sample converter")
                page.get_by_label("PCB reference").fill("U19")
                page.get_by_label("Profile", exact=True).select_option("spi-adc")
                page.get_by_label("Installed part").fill("M12-A")
                page.get_by_label("Replacement part").fill("M13-C")
                page.get_by_role("button", name="Create position").click()
                page.locator("#newDialog").wait_for(state="hidden", timeout=5000)
                assert "U19" in page.locator("#title").inner_text()
                assert "Review needed" in page.locator("#headline").inner_text()
                page.get_by_role("button", name="Edit inputs").click()
                page.get_by_role("button", name="Conditions", exact=True).click()
                rail = page.get_by_label("Operating · vdd", exact=True)
                assert rail.input_value() == "" and "V" in rail.get_attribute("placeholder")
                rail.fill("3.0..3.6 V")
                page.get_by_role("button", name="Firmware", exact=True).click()
                page.get_by_label("Firmware · rate", exact=True).fill("5 MHz")
                page.get_by_role("button", name="Recompute").click()
                page.locator("#modal").wait_for(state="hidden", timeout=5000)
                with page.expect_download() as snapshot:
                    page.get_by_role("button", name="Export replay").click()
                snapshot.value.save_as(tmp_path / "blank.json")
                record = read(tmp_path / "blank.json")
                assert not verify(record)["endorsed"]
                saved = record["payload"]["case"]
                assert not saved["documents"] and not saved["reviews"] and saved["privacy"] == "private"
                assert saved["board"]["modes"][0]["vdd"] == "3.0..3.6 V"
                assert saved["board"]["firmware"]["rate"] == "5 MHz"
                assert all(
                    address.startswith((url + "/", "blob:", "data:")) for _, address in requested
                )
                assert not errors, errors
                browser.close()
        finally:
            server.shutdown()
            thread.join()


@pytest.mark.skipif(
    os.environ.get("SPECTRACE_TEST_BROWSER") != "1", reason="Opt-in disposable test browser"
)
def test_portable_report_keeps_inputs_local(tmp_path):
    from playwright.sync_api import sync_playwright

    inputs = [example(k) for k in ("corrected", "sync", "pixel", "clock-erratum")]
    report = portable(inputs)
    errors = []
    outgoing = []
    with sync_playwright() as api:
        browser = api.chromium.launch()
        tab = browser.new_page(viewport={"width": 390, "height": 860}, accept_downloads=True)
        tab.on("pageerror", lambda error: errors.append(str(error)))
        tab.on("request", lambda r: outgoing.append(r.url))
        # No live app server. Exercise only the static bytes in an offline page.
        tab.context.set_offline(True)
        tab.set_content(report)
        assert tab.locator("#newCase").is_hidden() and tab.locator("#import").is_hidden()
        assert tab.locator("#addDoc").is_hidden() and tab.locator("#compute").is_hidden()
        assert "−1.5 ns" in tab.locator("#headline").inner_text()
        tab.locator("#picker").select_option("1")
        assert "+0.5 ns" in tab.locator("#headline").inner_text()
        tab.get_by_role("button", name="Inspect inputs").click()
        assert tab.locator("#json").get_attribute("readonly") is not None
        tab.locator("#close").click()
        with tab.expect_download(timeout=7000) as event:
            tab.get_by_role("button", name="Export replay").click()
        event.value.save_as(tmp_path / "saved.json")
        assert verify(read(tmp_path / "saved.json"))["endorsed"]
        assert not errors, errors
        assert all(link.startswith(("blob:", "data:")) for link in outgoing)
        browser.close()
