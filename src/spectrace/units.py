"""Exact affine intervals. A shared variable cancels before minimization.

All computed values use Fraction. JSON uses unit strings with decimal endpoints.
No implicit independent copies of a named rail. No multiplication of two
uncertain values here. Monotone RC and pullup calculations have separate bounds.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from fractions import Fraction as F

from .codec import Invalid, require

# Canonical display units keep the results legible on small boards.
UNITS = {
    "V": {"V": 1, "mV": F(1, 1000), "uV": F(1, 10**6)},
    "mA": {"A": 1000, "mA": 1, "uA": F(1, 1000), "nA": F(1, 10**6)},
    "ns": {"s": 10**9, "ms": 10**6, "us": 1000, "ns": 1, "ps": F(1, 1000)},
    "kHz": {"Hz": F(1, 1000), "kHz": 1, "MHz": 1000},
    "ohm": {"ohm": 1, "kohm": 1000, "Mohm": 10**6},
    "pF": {"pF": 1, "nF": 1000, "uF": 10**6},
    "C": {"C": 1, "°C": 1},
    "mm": {"mm": 1, "um": F(1, 1000), "mil": F(254, 10000)},
    "bit": {"bit": 1},
    "ksps": {"sps": F(1, 1000), "ksps": 1, "Msps": 1000},
}
NUMBER = r"[+-]?(?:\d{1,18}(?:\.\d{1,18})?|\.\d{1,18})"
QUANTITY = re.compile(rf"({NUMBER})(?:\.\.({NUMBER}))?\s*([a-zA-Z°]+)")


def number(value):
    value = F(value)
    rest = value.denominator
    for factor in (2, 5):
        while rest % factor == 0:
            rest //= factor
    if rest != 1:
        return str(value)
    n, d = abs(value.numerator), value.denominator
    integer, r = divmod(n, d)
    sign = "-" if value < 0 else ""
    digits = ""
    while r:
        digit, r = divmod(r * 10, d)
        digits += str(digit)
    return f"{sign}{integer}" + ("." + digits if digits else "")


@dataclass(frozen=True)
class Bound:
    unit: str
    mid: F
    terms: dict[str, F] = field(default_factory=dict)

    @property
    def radius(self):
        return sum(map(abs, self.terms.values()), F(0))

    @property
    def lo(self):
        return self.mid - self.radius

    @property
    def hi(self):
        return self.mid + self.radius

    def scale(self, x):
        return Bound(self.unit, self.mid * x, {k: v * x for k, v in self.terms.items() if v * x})

    def __add__(self, other):
        require(self.unit == other.unit, f"Incompatible {self.unit} and {other.unit}")
        terms = self.terms.copy()
        for key, coeff in other.terms.items():
            terms[key] = terms.get(key, F(0)) + coeff
        return Bound(self.unit, self.mid + other.mid, {k: v for k, v in terms.items() if v})

    def __sub__(self, other):
        return self + other.scale(-1)

    def describe(self):
        text = number(self.lo)
        if self.radius:
            text += ".." + number(self.hi)
        return f"{text} {self.unit}"


def fixed(value, unit):
    return Bound(unit, F(value))


def quantity(value, unit, var="value", board=None, seen=()):
    """Parse a constant, a range, a symmetric tolerance, or a shared linear term."""
    require(unit in UNITS, f"Unknown dimension {unit}")
    if isinstance(value, dict):
        if set(value) == {"nominal", "tolerance"}:
            base = quantity(value["nominal"], unit, var)
            require(not base.terms, "Nominal must be a point")
            tol = value["tolerance"]
            if isinstance(tol, str) and tol.endswith("%") and re.fullmatch(NUMBER, tol[:-1]):
                require(unit != "C", "Use absolute temperature tolerances")
                radius = abs(base.mid) * F(tol[:-1]) / 100
            else:
                absolute = quantity(tol, unit, var)
                require(not absolute.terms, "Tolerance must be a point")
                radius = absolute.mid
            require(radius >= 0, "Negative tolerance")
            return Bound(unit, base.mid, {var: radius} if radius else {})
        require(
            {"of", "scale"} <= value.keys() <= {"of", "scale", "offset"}, "Unknown quantity expression"
        )
        key = value["of"]
        require(isinstance(key, str) and key not in seen and len(seen) < 12, "Cyclic reference")
        require(board is not None and key in board, f"Missing shared variable {key}")
        scale = str(value["scale"])
        require(bool(re.fullmatch(NUMBER, scale)), "Scale must be a decimal")
        result = quantity(board[key], unit, variable(key), board, (*seen, key)).scale(F(scale))
        if "offset" in value:
            result = result + quantity(value["offset"], unit, var + ".offset", board, (*seen, key))
        return result
    require(isinstance(value, str), f"Expected quantity in {unit}")
    match = QUANTITY.fullmatch(
        value.strip().replace("µ", "u").replace("μ", "u").replace("Ω", "ohm").replace("−", "-")
    )
    if not match or match[3] not in UNITS[unit]:
        raise Invalid(f"Expected {unit} dimension, got {value!r}")
    multiplier = UNITS[unit][match[3]]
    lo, hi = F(match[1]) * multiplier, F(match[2] or match[1]) * multiplier
    require(lo <= hi, f"Reversed interval {value}")
    return Bound(unit, (lo + hi) / 2, {var: (hi - lo) / 2} if hi != lo else {})


def board_value(board, key, unit):
    require(key in board, f"Missing board input {key}")
    return quantity(board[key], unit, variable(key), board, (key,))


def variable(key):
    # Derived offsets have their own namespace even for fields containing dots.
    return "board." + key.replace("%", "%25").replace(".", "%2E")
