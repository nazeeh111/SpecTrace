"""Model-free comparison against one immutable board contract."""

from __future__ import annotations

from copy import deepcopy
from decimal import ROUND_CEILING, Decimal, localcontext
from fractions import Fraction as F
from functools import partial

from .codec import Invalid, canonical, nonempty, require
from .evidence import Evidence, Gap, Scope, scope_id, validate
from .profiles import BUS_SIDES, FW_FIELDS, PROFILES
from .units import board_value, fixed, number, quantity

RANK = {"failed": 0, "conflicting": 1, "unknown": 2, "supported": 3}


def record(area, key, mode, status, detail, refs=(), **extra):
    return dict(
        area=area,
        key=key,
        mode=mode,
        status=status,
        detail=detail,
        refs=list(dict.fromkeys(refs)),
        **extra,
    )


def numeric(rec, left, right, relation, refs, field=None, op=None, board=None):
    strict = relation == "strict"
    gap = left - right
    margin = gap.lo
    passed = margin > 0 or (not strict and margin == 0)
    sign = ">" if strict else "≥"
    ratio = abs(margin) / max(abs(left.lo), abs(right.hi), F(1, 10**12))
    extra = {
        "margin": number(margin),
        "unit": gap.unit,
        "strict": strict,
        "relative": str(ratio),
        "corner": {k: ("low" if v > 0 else "high") for k, v in sorted(gap.terms.items())},
    }
    if field:
        # Translation of the entire board interval along this one axis.
        # A closed passing boundary becomes a failure only beyond equality.
        change = -margin if op == ">=" else margin
        direction = (
            ("decrease" if op == ">=" else "increase")
            if passed
            else ("increase" if op == ">=" else "decrease")
        )
        open_edge = bool(passed != strict)
        delta = number(abs(margin))
        extra.update(
            field=field,
            shift=number(change),
            open_edge=open_edge,
            boundary=f"{direction.capitalize()} {field} by {'more than ' if open_edge else ''}{delta} {gap.unit}",
            board_value=board.describe(),
        )
    return rec(
        "supported" if passed else "failed",
        f"{left.describe()} {sign} {right.describe()}",
        refs,
        **extra,
    )


def pin_map(board):
    points = board.get("connections")
    require(
        nonempty(board.get("ref")) and isinstance(points, dict) and points,
        "Missing connected pad inventory",
    )
    roles = {}
    seen = {}
    nets = {}
    net_roles = {}
    for pin, point in sorted(points.items()):
        require(nonempty(pin) and isinstance(point, dict), "Invalid pad")
        net, role, peers = point.get("net"), point.get("role"), point.get("peers")
        require(
            nonempty(role) and nonempty(net) and isinstance(peers, list) and all(map(nonempty, peers)),
            f"Incomplete connection on pad {pin}",
        )
        require(len(peers) == len(set(peers)), f"Duplicate endpoint on pad {pin}")
        if role == "NC":
            require(not peers and net == "NC", f"NC pad {pin} has a connection")
        else:
            require(net != "NC" and peers, f"Floating or unverified pad {pin}")
            for peer in peers:
                require(
                    peer not in seen or seen[peer] == net, f"Endpoint {peer} appears on distinct nets"
                )
                seen[peer] = net
            require(net not in nets or nets[net] == set(peers), f"Inconsistent peer list on {net}")
            nets[net] = set(peers)
            same_net = net_roles.setdefault(net, set())
            same_net.add(role)
            supply = {"VCC", "VDD", "VCCA", "VCCB", "AVDD", "DVDD", "V+"}
            grounds = {"0V", "GND", "VSS", "AGND", "DGND", "V-"}
            require(
                not (
                    (role.upper() in supply and net.upper() in grounds)
                    or (role.upper() in grounds and net.upper() in supply)
                ),
                f"Power pin {pin} on {net}",
            )
            require(
                not (
                    same_net & {"VSS", "GND", "AGND", "DGND", "V-"}
                    and same_net & {"VDD", "VCC", "VCCA", "VCCB", "AVDD", "DVDD", "V+"}
                ),
                f"Supply short on {net}",
            )
            require(
                not any(peer.startswith(board["ref"] + ".") for peer in peers),
                "Local pads cannot serve as external peers",
            )
        roles[pin] = role
    return roles


def check_duty(ev, board, duty):
    ctx = ev.ctx
    key, field = duty.key, duty.field
    rec = partial(record, duty.area, key, ctx["name"])
    refs = []
    try:
        if field in FW_FIELDS:
            require(field in board.get("firmware", {}), f"Missing firmware requirement {field}")
        if field == "pins":
            actual = pin_map(board)
        elif field == "footprint":
            actual = board.get(field)
        else:
            actual = ctx.get(field)
        if duty.op == "requires":
            require(type(actual) is bool, f"Explicit boolean requirement missing for {field}")
            if not actual:
                return rec("supported", f"Board excludes {field}", field=field)
        fact = ev.select(key, duty.grade, duty.unit)
        refs.extend(fact.refs)
        if duty.unit:
            b = board_value(ctx, field, duty.unit)
            require(b.lo >= 0 or duty.unit == "C", f"Invalid negative {field}")
            # Optional source bindings force measured/derived board limits to
            # agree with reviewed external component or firmware cells.
            if field in board.get("bindings", {}):
                bind = board["bindings"][field]
                require(bind in ("min", "max"), f"Invalid binding for {field}")
                bound = ev.select("board." + field, bind, duty.unit)
                refs += bound.refs
                require(bound.value == b, f"{field} disagrees with its source")
            left, right = (b, fact.value) if duty.op == ">=" else (fact.value, b)
            return numeric(rec, left, right, fact.relation, refs, field, duty.op, b)
        if duty.op == "requires":
            require(type(fact.value) is bool, f"Invalid capability for {key}")
        elif field == "pins":
            require(
                isinstance(fact.value, dict) and fact.value and all(map(nonempty, fact.value.values())),
                "Incomplete package pin map",
            )
        else:
            require(
                (nonempty(actual) or type(actual) in (int, bool))
                and (nonempty(fact.value) or type(fact.value) in (int, bool)),
                f"Missing categorical {field}",
            )
        ok = canonical(actual) == canonical(fact.value)
        if field == "pins":
            diff = [
                f"{pin} {actual.get(pin, 'missing')} / {fact.value.get(pin, 'missing')}"
                for pin in sorted(actual.keys() | fact.value.keys())
                if actual.get(pin) != fact.value.get(pin)
            ]
            detail = f"{len(actual)} mapped pads match" if ok else "Pad mismatch · " + ", ".join(diff)
        else:
            detail = f"Required {actual} · documented {fact.value}"
        return rec(
            "supported" if ok else "failed",
            detail,
            refs,
            field=field,
            **(
                {"target": fact.value, "boundary": f"Change {field} to {fact.value}"}
                if not ok and field != "pins"
                else {}
            ),
        )
    except Gap as exc:
        return rec(exc.state, str(exc), refs + exc.refs, field=field)
    except Invalid as exc:
        return rec("unknown", str(exc), refs, field=field)


def rc_rise(rail, resistance, capacitance, leak):
    # Constant worst sinking leakage over the whole edge bounds a passive
    # pull-up. Crossings are referenced to VDD, not to the reduced asymptote.
    drop = F(leak) * resistance / 1000
    headroom = F(3, 10) * rail - drop
    require(headroom > 0, "Passive network cannot guarantee a 70% crossing")
    ratio = (F(7, 10) * rail - drop) / headroom
    with localcontext() as ctx:
        ctx.prec = 52
        ctx.rounding = ROUND_CEILING
        # Decimal.ln rounds to nearest. Next representable value is an upper bound.
        ln = (Decimal(ratio.numerator) / Decimal(ratio.denominator)).ln().next_plus()
        duration = (
            ln
            * Decimal(resistance.numerator)
            * Decimal(capacitance.numerator)
            / (1000 * resistance.denominator * capacitance.denominator)
        )
        return fixed(F(duration.quantize(Decimal("0.000001"))), "ns")


def bus_rows(ev, side):
    """Guaranteed passive pullup envelope for one segment, SI conversions explicit."""
    ctx = ev.ctx
    for name, key, grade, unit in (
        ("rise", "rise_max", "max", "ns"),
        ("sink", "iol_test", "max", "mA"),
        ("released", "receiver_high", "min", "V"),
        ("capacitive_load", "cl_max", "max", "pF"),
    ):
        rec = partial(record, "topology", side + name, ctx["name"])
        refs = []
        try:
            value = partial(board_value, ctx)
            c = value(side + "capacitance", "pF")
            r = value(side + "pullup", "ohm")
            rail = value("vccb" if side else "vdd", "V")
            leak = value(side + "bus_leak", "mA")
            require(min(r.lo, c.lo, rail.lo) > 0 and leak.lo >= 0, "Invalid passive bus envelope")
            require(
                ctx.get("open_drain") is True and ctx.get("drive") == "open-drain",
                "Passive RC requires open-drain",
            )
            if name == "released":
                # Worst-case leakage reduces the released line.
                result = numeric(
                    rec,
                    rail - fixed(leak.hi * r.hi / 1000, "V"),
                    value(side + key, "V"),
                    "inclusive",
                    [],
                )
            else:
                fact = ev.select(side + key, grade, unit)
                refs += fact.refs
                if name == "rise":
                    require(ctx.get("rise_window") == "30-70", "RC model requires 30–70% limits")
                    need = rc_rise(rail.lo, r.hi, c.hi, leak.hi)
                elif name == "sink":
                    need = fixed(rail.hi * 1000 / r.lo + leak.hi, "mA")
                else:
                    need = c
                result = numeric(rec, fact.value, need, fact.relation, refs)
            yield result
        except Gap as exc:
            yield rec(exc.state, str(exc), refs + exc.refs)
        except Invalid as exc:
            yield rec("unknown", str(exc), refs)


def _mode(pack, part, mode):
    board = pack["board"]
    profile = board.get("profile")
    require(isinstance(profile, str) and profile in PROFILES, "Missing or unsupported position profile")
    ctx = {**board.get("fixed", {}), **board.get("firmware", {}), **mode}
    ev = Evidence(pack, part, ctx)
    # Additional requirements must never silently disappear on receipt renewal.
    used = {d.field for d in PROFILES[profile]}
    aux = {"name"}
    for side in BUS_SIDES.get(profile, ()):
        aux.update(
            {
                side + "bus_leak",
                side + "pullup",
                side + "capacitance",
                side + "receiver_high",
                "rise_window",
            }
        )
    if profile == "pixel":
        aux.update({"drive_setting", "bank_load", "iovdd", "vss", "at_rails"})

    def references(obj):
        if isinstance(obj, dict):
            if isinstance(obj.get("of"), str):
                aux.add(obj["of"])
            if isinstance(obj.get("when"), dict):
                aux.update(obj["when"])
            for v in obj.values():
                references(v)
        if isinstance(obj, list):
            for v in obj:
                references(v)

    references(ctx)
    for fact, _, _ in ev.rows.values():
        references(fact)
    extra = (ctx.keys() - used - aux) | (board.get("firmware", {}).keys() - used)
    extra.update(
        board.keys()
        - {
            "bindings",
            "bom",
            "connections",
            "firmware",
            "fixed",
            "footprint",
            "modes",
            "netlist_sha256",
            "profile",
            "ref",
        }
    )
    if extra:
        ev.problems.append("Unmapped board inputs · " + ", ".join(sorted(extra)))
    if board.get("bindings", {}).keys() - {d.field for d in PROFILES[profile] if d.unit}:
        ev.problems.append("Unmapped source binding")
    if profile in BUS_SIDES and ctx.get("b_accelerator") is True:
        ev.problems.append("An active accelerator requires a separate edge model")
    if profile == "pixel":
        try:
            rate = board_value(ctx, "rate", "kHz")
            require(rate.lo > 0, "Bit rate must be positive")
            for bit in ("t0", "t1"):
                width = board_value(ctx, bit + "h", "ns") + board_value(ctx, bit + "l", "ns")
                require(
                    width.lo <= 10**6 / rate.hi and width.hi >= 10**6 / rate.lo,
                    "Pulse bounds cannot cover the declared bit period for " + bit,
                )
        except Invalid as exc:
            ev.problems.append(str(exc))
    current = mode["name"]
    rows = []
    for ref, (claim, doc, state) in ev.rows.items():
        if claim["key"] != "ban":
            continue
        if claim.get("grade") != "statement" or not nonempty(claim["value"]):
            ev.problems.append(f"{ref} · Incomplete restriction")
        elif state == Scope.IN:
            rows.append(record("restriction", "ban", current, "failed", claim["value"], [ref]))
        elif state == Scope.PARTIAL:
            rows.append(
                record(
                    "restriction",
                    "ban",
                    current,
                    "unknown",
                    "Unresolved restriction applicability",
                    [ref],
                )
            )
        else:
            rows.append(
                record(
                    "restriction",
                    "ban",
                    current,
                    "supported",
                    "Restriction does not apply in this mode",
                    [ref],
                )
            )
    rows.extend(check_duty(ev, board, d) for d in PROFILES[profile])
    for side in BUS_SIDES.get(profile, ()):
        rows.extend(bus_rows(ev, side))
    if profile == "pixel" and ctx.get("cascade") != "single":
        ev.problems.append("Multistage pixel chains need downstream checks")
    if profile in BUS_SIDES and (ctx.get("open_drain") is not True or ctx.get("drive") != "open-drain"):
        ev.problems.append("Bus segment has no valid passive topology")
    if "driver_high" in ctx and "driver_low" in ctx:
        try:
            high = board_value(ctx, "driver_high", "V")
            low = board_value(ctx, "driver_low", "V")
            peak = board_value(ctx, "input_peak", "V")
            if (high - low).lo <= 0 or (peak - high).lo < 0:
                ev.problems.append("Inconsistent driver bounds")
        except Invalid as exc:
            ev.problems.append(str(exc))
    rows.append(
        record(
            "coverage",
            "inventory",
            current,
            "unknown" if ev.problems else "supported",
            " · ".join(ev.problems) or "Exact scope reviewed",
            ev.inventory,
        )
    )
    return rows


def priority(row):
    # Relative slack ranks checks in unlike units without adding volts to time.
    # Restrictions and explicit protocol incompatibilities are vetoes.
    return (
        RANK[row["status"]],
        0 if row["key"] == "ban" and row["status"] != "supported" else 1,
        (-1 if row["status"] == "failed" else 1) * F(row.get("relative", "1000000")),
        row["key"],
        row["mode"],
    )


def _counterexample(pack, part, limiting, rows):
    status = limiting["status"]
    if status == "supported" and not limiting.get("boundary"):
        return "Change the documented conditions and repeat the comparison"
    blocked = [r for r in rows if r["status"] != "supported"]
    if status in ("unknown", "conflicting"):
        return f"Resolve {limiting['key']} · {limiting['detail']} ({len(blocked)} open checks)"
    if "boundary" not in limiting:
        return (
            f"Resolve {limiting['key']} before considering this position ({len(blocked)} open checks)"
        )
    trial = deepcopy(pack)
    board = trial["board"]
    field = limiting["field"]
    mode = next(m for m in board["modes"] if m["name"] == limiting["mode"])
    context = next(
        c for c in (mode, board.get("firmware", {}), board.get("fixed", {}), board) if field in c
    )
    note = limiting["boundary"]
    if status == "failed" and len(blocked) > 1:
        return f"{note} for this check alone · {len(blocked) - 1} other checks block endorsement"

    def uses(x):
        if isinstance(x, dict):
            return x.get("of") == field or any(uses(v) for v in x.values())
        return isinstance(x, list) and any(uses(v) for v in x)

    if (
        uses(pack["documents"])
        or uses(board)
        or (isinstance(context[field], dict) and "of" in context[field])
    ):
        return f"Shared {field} · local slack {limiting.get('margin', '—')} {limiting.get('unit', '')}, recheck correlated inputs"
    if status == "supported":
        return note + " to cross this local boundary"
    if limiting.get("open_edge"):
        return f"{note} to clear this check · strict inequality, {len(blocked) - 1} other open checks"
    if field in board.get("bindings", {}) or field in ("pins", "footprint"):
        return f"{note} requires new evidence · {len(blocked) - 1} other open checks"
    if "target" in limiting:
        context[field] = limiting["target"]
    else:
        # Apply only translations of an independent scalar or interval.
        if isinstance(context[field], dict) and "of" in context[field]:
            return f"{note} locally · shared variable requires reanalysis"
        unit = limiting["unit"]
        translated = quantity(context[field], unit) + fixed(F(limiting["shift"]), unit)
        context[field] = translated.describe()
    # A hypothetical recheck has no authority to renew a stale review.
    # Recompute the hypothetical envelope, including non-receipt inventory
    # constraints, without mutating the actual review.
    if part in trial.get("reviews", {}) and isinstance(trial["reviews"][part], dict):
        trial["reviews"][part]["scope"] = scope_id(trial, part)
    check = [r for m in board["modes"] for r in _mode(trial, part, m)]
    count = sum(r["status"] != "supported" for r in check)
    previous_coverage = any(r["key"] == "inventory" and r["status"] != "supported" for r in rows)
    if count == 0 and not previous_coverage:
        return f"{note} · clears the modeled checks after a new review"
    return f"{note} · {count} other checks remain open, re-review required"


def evaluate_part(pack, part):
    validate(pack)
    require(part in (pack["incumbent"], pack["candidate"]), "Part outside case")
    rows = [r for m in pack["board"]["modes"] for r in _mode(pack, part, m)]
    limiting = min(rows, key=priority)
    return {
        "part": part,
        "scope": scope_id(pack, part, include_receipt=True),
        "status": limiting["status"],
        "limiting": limiting,
        "change": _counterexample(pack, part, limiting, rows),
        "counts": {s: sum(r["status"] == s for r in rows) for s in RANK},
        "requirements": rows,
    }


def evaluate(pack):
    validate(pack)
    result = {role: evaluate_part(pack, pack[role]) for role in ("incumbent", "candidate")}
    return {
        "id": pack["id"],
        "ref": pack["board"].get("ref"),
        "qualification": "not tested",
        **result,
        "endorsed": result["candidate"]["status"] == "supported",
    }
