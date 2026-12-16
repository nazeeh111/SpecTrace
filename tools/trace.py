"""Draw the released numerical example directly from its two decisions."""

from __future__ import annotations

from argparse import ArgumentParser
from decimal import Decimal
from pathlib import Path

from spectrace.codec import require
from spectrace.demo import example
from spectrace.engine import evaluate


def draw():
    initial, corrected = (evaluate(example(k))["candidate"] for k in ("sync", "corrected"))
    r0, r1 = initial["limiting"], corrected["limiting"]
    require(
        r0["key"] == r1["key"] == "delay_max" and r1["unit"] == r0["unit"] == "ns",
        "Expected a delay check",
    )
    require(r0["board_value"] == r1["board_value"] == "10 ns", "Expected the shared 10 ns budget")
    delta0, delta1 = Decimal(r0["margin"]), Decimal(r1["margin"])
    require(delta0 > 0 > delta1, "Expected one reversal")
    old, new = 10 - delta0, 10 - delta1
    # Domain 8 to 12 ns, 140 SVG pixels per ns.
    a, b = (220 + 140 * (x - 8) for x in (old, new))
    require(220 < a < 500 < b < 780, "Example outside the illustration range")
    ticks = "".join(f'<path d="M{x} 64V194"/>' for x in range(220, 781, 35) if x != 500)
    labels = "".join(f'<text x="{x}" y="225">{n}</text>' for n, x in enumerate(range(220, 781, 140), 8))
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1024" height="252" viewBox="0 0 1024 252" role="img" aria-labelledby="heading description">
<title id="heading">Propagation delay at U4 before and after bulletin E1</title>
<desc id="description">The limit changes from {old} to {new} nanoseconds. Against the same 10 nanosecond budget, the margin drops from plus {delta0} to minus {-delta1} nanoseconds.</desc>
<rect width="1024" height="252" rx="14" fill="#f2f6f7"/>
<g fill="#192329" font-family="system-ui, sans-serif">
 <g stroke="#dce5e7" stroke-width="1">{ticks}</g>
 <path d="M220 102H780 M220 172H780" stroke="#c1ced2" stroke-dasharray="2 4"/>
 <g font-size="15" font-weight="600" fill="#52636a" letter-spacing="1.1">
  <text x="28" y="39">U4 / DELAY</text><text x="990" y="39" text-anchor="end">MARGIN</text>
 </g>
 <g font-size="19" font-weight="600"><text x="28" y="108">Original</text><text x="28" y="178">E1 corrected</text></g>
 <g text-anchor="middle" font-family="monospace" font-size="15" fill="#516068">{labels}</g>
 <text x="812" y="225" font-family="monospace" font-size="15" fill="#516068">ns</text>
 <path d="M500 51V201" stroke="#192329" stroke-width="2"/>
 <path d="M494 51h12l-6 7z" fill="#192329"/>
 <text x="500" y="37" text-anchor="middle" font-size="19" font-weight="600">10 ns budget</text>
 <rect x="{a}" width="{500 - a}" y="92" height="20" fill="#bbdfd3"/>
 <rect x="500" width="{b - 500}" y="162" height="20" fill="#f4cbc6"/>
 <g fill="none" stroke-width="3" stroke-linejoin="round">
  <path d="M220 113H{a}V91H780" stroke="#156746"/>
  <path d="M220 183H{b}V161H780" stroke="#b72931"/>
 </g>
 <g font-family="monospace" font-size="18" font-weight="600" text-anchor="end">
  <text x="{a - 12}" y="102" fill="#156746">{old} ns</text>
  <text x="{b - 12}" y="153" fill="#b72931">{new} ns</text>
  <text x="990" y="111" fill="#156746" font-size="26">+{delta0} ns</text>
  <text x="990" y="181" fill="#b72931" font-size="26">−{-delta1} ns</text>
 </g>
</g>
</svg>
"""


if __name__ == "__main__":
    parser = ArgumentParser()
    parser.add_argument("--check", action="store_true")
    path = Path(__file__).resolve().parents[1] / "docs" / "trigger.svg"
    if parser.parse_args().check:
        require(path.read_text() == draw(), "README trace differs from computed bounds")
    else:
        path.write_text(draw(), encoding="utf-8")
