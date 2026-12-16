"""Read KiCad board/netlist exports and local paginated documents without uploading files."""

from __future__ import annotations

import csv
import json
import re
from collections import defaultdict
from hashlib import sha256
from io import BytesIO, StringIO
from pathlib import Path
from xml.etree import ElementTree

from .codec import Invalid, nonempty, read, require
from .evidence import POLICY, date_ok, document_problem, validate
from .profiles import BUS_SIDES, FW_FIELDS, PROFILES


def _sexpr(text):
    stack = [[]]
    token = re.compile(r'\s+|[()]|"(?:[^"\\]|\\.)*"|[^\s()"]+')
    end = 0
    for match in token.finditer(text):
        require(end == match.start(), "Bad KiCad token")
        end = match.end()
        t = match.group()
        if t.isspace():
            continue
        if t == "(":
            require(len(stack) < 128, "KiCad nesting too deep")
            stack.append([])
        elif t == ")":
            require(len(stack) > 1, "Extra closing bracket")
            seq = stack.pop()
            stack[-1].append(seq)
        else:
            stack[-1].append(json.loads(t) if t.startswith('"') else t)
    require(end == len(text) and len(stack) == 1 and len(stack[0]) == 1, "Incomplete KiCad file")
    return stack[0][0]


def _children(seq, kind):
    return [x for x in seq if isinstance(x, list) and x and x[0] == kind]


def _get(seq, kind):
    matches = _children(seq, kind)
    require(len(matches) < 2, f"Multiple {kind} records")
    return matches[0][1:] if matches else []


def _pcb(text):
    tree = _sexpr(text)
    require(tree and tree[0] == "kicad_pcb", "Expected a KiCad board")
    net_by_id = {x[1]: x[2] for x in _children(tree, "net")}
    for fp in _children(tree, "footprint") + _children(tree, "module"):
        props = {x[1].lower(): x[2] for k in ("fp_text", "property") for x in _children(fp, k)}
        ref = props.get("reference", "")
        for pad in _children(fp, "pad"):
            if not pad[1] or pad[2] == "np_thru_hole":
                continue
            require(nonempty(ref), "Unidentified footprint with electrical pads")
            netdata = _get(pad, "net")
            net = ""
            if netdata:
                net = netdata[1] if len(netdata) > 1 else net_by_id.get(netdata[0], netdata[0])
                if len(netdata) > 1 and netdata[0] in net_by_id:
                    require(net == net_by_id[netdata[0]], "Net ID disagrees with name")
            role = (_get(pad, "pinfunction") or [""])[0]
            yield ref, pad[1], net, role, fp[1], props.get("value", "")


def _xml(text):
    require(
        "<!DOCTYPE" not in text.upper() and "<!ENTITY" not in text.upper(), "No DTD in XML netlists"
    )
    root = ElementTree.fromstring(text)
    require(root.tag == "export", "Expected a KiCad XML export")
    comps = {}
    for comp in root.findall("components/comp"):
        ref = comp.attrib["ref"]
        require(ref not in comps, "Duplicate component")
        comps[ref] = (comp.findtext("footprint", ""), comp.findtext("value", ""))
    for net in root.findall("nets/net"):
        for node in net.findall("node"):
            attr = node.attrib
            yield (
                attr["ref"],
                attr["pin"],
                net.attrib["name"],
                attr.get("pinfunction", ""),
                *comps.get(attr["ref"], ("", "")),
            )


def _csv(text):
    reader = csv.DictReader(StringIO(text))
    require(
        reader.fieldnames == ["ref", "pin", "net", "role", "footprint", "value"],
        "Expected ref,pin,net,role,footprint,value",
    )
    for row in reader:
        require(None not in row and None not in row.values(), "Malformed CSV row")
        yield tuple(row.values())


def import_board(path, ref, roles=None):
    return parse_board(Path(path).read_bytes(), Path(path).suffix.lower(), ref, roles)


def parse_board(data, kind, ref, roles=None):
    text = data.decode("utf-8-sig")
    parser = {".kicad_pcb": _pcb, ".xml": _xml, ".csv": _csv}.get(kind)
    require(parser is not None, "Use .kicad_pcb, KiCad XML or connection CSV")
    points = {}
    nets = defaultdict(list)
    identities = set()
    for label, pin, net, role, land, value in parser(text):
        require(nonempty(label) and nonempty(pin), "Missing endpoint")
        endpoint = (label, pin)
        require(endpoint not in points, f"Duplicate or split pad {label}.{pin}")
        points[endpoint] = (role, net)
        if net:
            nets[net].append(endpoint)
        if label == ref:
            identities.add((land, value))
    require(len(identities) == 1, f"Missing or ambiguous reference {ref}")
    footprint, bom = identities.pop()
    result = {}
    for (label, pin), (role, net) in points.items():
        if label == ref:
            peers = sorted(f"{r}.{p}" for r, p in nets[net] if r != ref)
            result[pin] = {"role": (roles or {}).get(pin, role), "net": net, "peers": peers}
    require(set(roles or {}) <= result.keys(), "Role override references an absent pad")
    return {
        "ref": ref,
        "footprint": footprint,
        "connections": result,
        "bom": bom,
        "netlist_sha256": sha256(data).hexdigest(),
    }


def field_units(profile):
    require(profile in PROFILES, "Unknown position profile")
    fields = {d.field: d.unit for d in PROFILES[profile] if d.field not in ("pins", "footprint")}
    for side in BUS_SIDES.get(profile, ()):
        fields.update(
            {
                side + "capacitance": "pF",
                side + "pullup": "ohm",
                side + "bus_leak": "mA",
                side + "receiver_high": "V",
                "rise_window": "",
            }
        )
    return fields


def new_position(identifier, ref, profile, incumbent, candidate):
    """A private blank contract with every expected field and no guessed values."""
    require(nonempty(ref), "Enter the reference designator")
    fixed, firmware, mode = {}, {}, {"name": "Operating"}
    for field in field_units(profile):
        if field in FW_FIELDS:
            firmware[field] = None
        elif field in ("vdd", "vccb", "temperature"):
            mode[field] = None
        else:
            fixed[field] = None
    return validate(
        {
            "format": POLICY,
            "id": identifier,
            "title": identifier,
            "privacy": "private",
            "incumbent": incumbent,
            "candidate": candidate,
            "board": {
                "ref": ref,
                "profile": profile,
                "footprint": None,
                "connections": {},
                "fixed": fixed,
                "firmware": firmware,
                "modes": [mode],
            },
            "documents": [],
            "reviews": {},
        }
    )


def assemble(identity, connections, conditions, firmware, documents):
    spec = read(identity)
    required = {"id", "incumbent", "candidate", "ref", "profile"}
    require(
        required <= spec.keys() <= required | {"title", "roles", "bindings", "privacy"},
        "Invalid position identity",
    )
    board = import_board(connections, spec.pop("ref"), spec.pop("roles", {}))
    board["profile"] = spec.pop("profile")
    board["bindings"] = spec.pop("bindings", {})
    op = read(conditions)
    require(op.keys() == {"fixed", "modes"}, "Expected fixed and modes")
    board.update(op, firmware=read(firmware))
    spec.setdefault("privacy", "private")
    return validate(
        {
            **spec,
            "format": POLICY,
            "board": board,
            "documents": [read(doc) for doc in documents],
            "reviews": {},
        }
    )


def import_document(path, *, doc_id, revision, date, kind, applies):
    """Produce a private, pending document and page material for extraction.

    No page transcription is ever promoted to a guarantee by this operation.
    """
    return stage_bytes(
        Path(path).read_bytes(), doc_id=doc_id, revision=revision, date=date, kind=kind, applies=applies
    )


def stage_bytes(data, *, doc_id, revision, date, kind, applies):
    require(
        all(map(nonempty, [doc_id, revision])) and date_ok(date) and applies,
        "Missing date, revision or targets",
    )
    require(kind in ("datasheet", "erratum", "board", "firmware", "notice"), "Invalid document kind")
    sha = sha256(data).hexdigest()
    pages = []
    if data.startswith(b"%PDF-"):
        try:
            import pdfplumber
        except ImportError as exc:
            raise Invalid("PDF import requires spectrace[pdf]") from exc
        with pdfplumber.open(BytesIO(data)) as pdf:
            for i, page in enumerate(pdf.pages, 1):
                tables = page.extract_tables()
                pages.append(
                    {"page": i, "text": page.extract_text(layout=True) or "", "tables": tables}
                )
    else:
        for i, text in enumerate(data.decode("utf-8-sig").split("\f"), 1):
            pages.append({"page": i, "text": text, "tables": []})
    document = {
        "id": doc_id,
        "source": "local:" + sha,
        "sha256": sha,
        "kind": kind,
        "revision": revision,
        "date": date,
        "applies": applies,
        "status": "pending",
        "rows": [],
    }
    return {"document": document, "pages": pages, "privacy": "private"}


def attach(pack, incoming):
    """Append to a new snapshot or resolve the identical pending artifact."""
    validate(pack)
    require(isinstance(incoming, dict), "Expected an evidence document")
    doc = incoming.get("document", incoming)
    require(
        isinstance(doc, dict) and doc.get("status") in ("pending", "validated"),
        "Import a staged or reviewed document",
    )
    documents = list(pack["documents"])
    prior = next((i for i, old in enumerate(documents) if old["id"] == doc.get("id")), None)
    if prior is None:
        documents.append(doc)
    else:
        old = documents[prior]
        require(
            old.get("status") == "pending"
            and not document_problem(doc)
            and isinstance(old.get("sha256"), str)
            and all(
                old.get(k) == doc.get(k)
                for k in ("id", "kind", "revision", "date", "applies", "source", "sha256")
            ),
            "Duplicate document ID. Resolve the identical pending source or use refresh for a revision",
        )
        documents[prior] = doc
    return validate({**pack, "privacy": "private", "documents": documents})


def pio_pulses(path, frequency):
    """Read the specific side-set loop from Raspberry Pi's ws2812.pio."""
    return parse_pio(Path(path).read_text(encoding="utf-8-sig"), frequency)


def parse_pio(text, frequency):
    from .units import number, quantity

    lines = [line.split(";")[0].strip() for line in text.splitlines()]
    lines = [line for line in lines if line]
    start = lines.index(".program ws2812")
    end = lines.index(".wrap", start)
    section = lines[start:end]
    constants = {}
    for line in section:
        match = re.fullmatch(r"\.define\s+public\s+(T[123])\s+(\d+)", line)
        if match:
            require(match[1] not in constants, "Duplicate PIO constant")
            constants[match[1]] = int(match[2])
    body = [re.sub(r"\s", "", line) for line in section[section.index(".wrap_target") + 1 :]]
    require(
        body
        == [
            "bitloop:",
            "outx,1side0[T3-1]",
            "jmp!xdo_zeroside1[T1-1]",
            "do_one:",
            "jmpbitloopside1[T2-1]",
            "do_zero:",
            "nopside0[T2-1]",
        ],
        "Unsupported PIO instructions",
    )
    require(
        len(constants) == 3 and all(1 <= x <= 16 for x in constants.values()), "Invalid side-set delay"
    )
    t1, t2, t3 = (constants["T" + str(i)] for i in (1, 2, 3))
    rate = quantity(frequency, "kHz")
    require(rate.lo > 0, "Positive bit rate required")

    def duration(cycles):
        lo = cycles * 10**6 / (rate.hi * (t1 + t2 + t3))
        hi = cycles * 10**6 / (rate.lo * (t1 + t2 + t3))
        require(
            "/" not in number(lo) + number(hi),
            "Non-decimal period, supply conservative pulse intervals",
        )
        return number(lo) + (".." + number(hi) if lo != hi else "") + " ns"

    return {
        "rate": frequency,
        "t0h": duration(t1),
        "t0l": duration(t2 + t3),
        "t1h": duration(t1 + t2),
        "t1l": duration(t3),
    }
