"""Verify originals against the released **facts** without bundling designs."""

from __future__ import annotations

import argparse
from base64 import b64encode
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import urlopen

from spectrace.app import Session, render
from spectrace.codec import canonical, loads, require
from spectrace.demo import example
from spectrace.imports import import_board, pio_pulses
from spectrace.replay import verify

SOURCES = [
    (
        "pixel.kicad_pcb",
        "https://raw.githubusercontent.com/SolderedElectronics/Smart-LED-WS2812B-Pixel-hardware-design/2c71d3afad3cc23d7b4bba81b2f516e2b6e392ec/CAD/V1.0.0/WS2812B%20LED%20Pixel.kicad_pcb",
        "0c874a0b81de5c2e31869c1e2e47d8b09162df17898beb53e2c1a1a43a1eb08f",
    ),
    (
        "ws2812.pio",
        "https://raw.githubusercontent.com/raspberrypi/pico-examples/0d62f75bafc2c8120d3276c3343d1a9195e909e9/pio/ws2812/ws2812.pio",
        "029bcdec8eef5bfcb93410381cb52cfab2d6556450f57beb18ab2cd216abd24b",
    ),
]


def check(folder):
    board = example("pixel")["board"]
    for name, _, expected in SOURCES:
        path = folder / name
        require(sha256(path.read_bytes()).hexdigest() == expected, "Unexpected revision of " + name)
    data = import_board(folder / "pixel.kicad_pcb", "LED1")
    require(all(board[k] == v for k, v in data.items()), "PCB connections do not match")
    pulses = pio_pulses(folder / "ws2812.pio", "800 kHz")
    require(all(board["firmware"][k] == v for k, v in pulses.items()), "PIO timing does not match")
    # The local browser and the CLI must retain the same verified connections
    # and pulse widths, even when decoding a raw file in memory.
    sample = example("pixel")
    session = Session([sample])
    bundle = render(sample)
    host = "127.0.0.1:8124"
    for file, form in [
        ("pixel.kicad_pcb", {"format": "connections", "suffix": ".kicad_pcb", "ref": "LED1"}),
        ("ws2812.pio", {"format": "pio", "rate": "800 kHz"}),
    ]:
        request = {
            "snapshot": bundle,
            "form": form,
            "content": b64encode((folder / file).read_bytes()).decode(),
        }
        reply = session.compute(
            "http://" + host, host, session.token, canonical(request).encode(), "/import"
        )
        bundle = loads(reply)["snapshot"]
        result = verify(bundle)
        require(bundle["payload"]["case"]["board"] == board, "Interactive import differs from CLI")
        require(
            result["candidate"]["status"] == "failed" and not result["endorsed"], "Missing limitation"
        )
        require(not bundle["payload"]["case"]["reviews"], "Board import retained old coverage")
    print("Verified 4 pads and", pulses, "through the CLI parser and local session")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    group = ap.add_mutually_exclusive_group(required=True)
    group.add_argument("--folder", type=Path, help="Use existing local originals")
    group.add_argument(
        "--fetch",
        action="store_true",
        help="Fetch two fixed public upstream files into temporary storage",
    )
    args = ap.parse_args()
    if args.fetch:
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name, url, _ in SOURCES:
                with urlopen(url, timeout=30) as stream:
                    (root / name).write_bytes(stream.read(10_000_000))
            check(root)
    else:
        check(args.folder)
