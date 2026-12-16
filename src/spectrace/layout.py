"""Conservative proposals from aligned PDF text where a ruled grid is unavailable.

Column assignment uses the numeric token's center relative to MIN/TYP/MAX
headings. Every suggestion remains unvalidated, including apparently exact hits.
"""

from __future__ import annotations

import re

LABEL = re.compile(r"\b(MIN(?:IMUM)?|TYP(?:ICAL)?|TPY|MAX(?:IMUM)?)(?:\.)?(?:\(\d+\))?(?!\w)", re.IGNORECASE)
NUMBER = re.compile(r"(?<![\w.])(?:±|−|–|-|\+)?\d+(?:\.\d+)?(?:\(\d+\))?(?![.\w])")
UNIT = re.compile(r"(?<!\w)([kmunpμµM]?(?:V|A|s|Hz|F|Ω)|°C)(?!\w)")
MARKER = re.compile(r"^\s*(?:\(\d+\)|\[\d+\]|note\s+\d+\b)", re.IGNORECASE)
SECTION = re.compile(
    r"\b(?:characteristics|ratings|operating conditions|timing requirements|limits|specifications|errata)\b",
    re.IGNORECASE,
)
RESTRICTION = re.compile(
    r"\b(errat(?:a|um)|does\s*not\s+support|shall\s+not|must\s+not|should\s+not|only\s+when|unless\s+otherwise|not\s+guaranteed|absolute\s+maximum|do\s+not\s+use)\b",
    re.IGNORECASE,
)


def flags(pages):
    results = []
    for p in pages:
        lines = p["text"].splitlines()
        if not p["text"].strip():
            results.append(
                {"page": p["page"], "line": 0, "review": "No text layer. Inspect scan or drawing."}
            )
        for at, line in enumerate(lines):
            phrase = " ".join((line.strip(), lines[at + 1].strip() if at + 1 < len(lines) else ""))
            m = RESTRICTION.search(phrase)
            if m and m.start() < len(line.strip()):
                results.append({"page": p["page"], "line": at + 1, "review": phrase[:360]})
    return results


def aligned(page, normalize):
    lines = page["text"].splitlines()
    anchors = []
    heading = ""
    notes = [s.strip() for s in lines if MARKER.search(s)]
    for n, line in enumerate(lines, 1):
        if SECTION.search(line) and not MARKER.search(line):
            heading = line.strip()
            anchors = []
        found = list(LABEL.finditer(line))
        if found and (len(found) >= 2 or re.search(r"\b(?:unit|parameter|symbol)\b", line, re.IGNORECASE)):
            anchors = [((m.start() + m.end()) / 2, m[1].lower()[:3]) for m in found]
            header = " ".join(line.split())
            continue
        if not anchors or MARKER.search(line) or not line.strip() or "|" in line:
            continue
        first = anchors[0][0]
        stub = line[: max(int(first) - 4, 0)].strip()
        if not stub or not re.match(r"[A-Za-z]", stub):
            continue
        symbol = stub.split()[0]
        if len(symbol) > 24:
            continue
        unit_match = UNIT.search(line, int(first))
        unit = unit_match[1] if unit_match else ""
        for cell in NUMBER.finditer(line):
            center = (cell.start() + cell.end()) / 2
            x, grade = min(anchors, key=lambda x: abs(x[0] - center))
            if abs(x - center) > 4:
                continue
            if grade in ("typ", "tpy"):
                grade = "typical"
            row_key = normalize(symbol)
            if row_key not in ("vih", "vil", "voh", "vol"):
                row_key += "_" + grade
            basis = "absolute" if "absolute" in heading.lower() else grade
            yield {
                "key": row_key,
                "grade": basis,
                "value": (cell[0] + " " + unit).strip(),
                "cite": {
                    "page": page["page"],
                    "table": heading or "Unruled PDF table",
                    "row": str(n) + " · " + stub,
                    "column": grade.upper(),
                    "header": header,
                    "notes": notes,
                },
            }
