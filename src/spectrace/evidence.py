"""Review boundaries and condition-aware selection of evidence."""

from __future__ import annotations

import datetime
import re
from dataclasses import dataclass
from enum import Enum

from .codec import Invalid, canonical, digest, nonempty, require
from .profiles import PROFILES
from .units import UNITS, board_value, quantity

POLICY = "spectrace/1"
GRADES = {"min", "max", "statement", "typical", "absolute", "simulated", "example"}
BLOCKED = re.compile(
    r"\b(?:typ(?:ical)?|tpy|absolute maximum|abs max|simulated|illustrative)\b", re.IGNORECASE
)
DOC_KINDS = {"datasheet", "erratum", "board", "firmware", "notice"}
CITE_KEYS = {"page", "table", "row", "column", "header", "notes"}


class Scope(Enum):
    IN = 1
    OUT = 2
    PARTIAL = 3


class Gap(Invalid):
    def __init__(self, reason, refs=(), state="unknown"):
        super().__init__(reason)
        self.refs = list(refs)
        self.state = state


def date_ok(value):
    if nonempty(value) and re.fullmatch(r"[1-9]\d{3}", value):
        return True
    if not nonempty(value) or not re.fullmatch(r"\d{4}-\d{2}(?:-\d{2})?", value):
        return False
    try:
        datetime.date.fromisoformat(value + "-01" if re.fullmatch(r"\d{4}-\d\d", value) else value)
        return True
    except ValueError:
        return False


def validate(pack):
    require(isinstance(pack, dict) and pack.get("format") == POLICY, f"Expected {POLICY} case")
    for key in ("id", "candidate", "incumbent"):
        require(nonempty(pack.get(key)), f"Expected exact {key}")
    require(
        pack.keys()
        <= {
            "format",
            "id",
            "title",
            "candidate",
            "incumbent",
            "board",
            "documents",
            "reviews",
            "privacy",
        },
        "Unknown case fields. Keep proposals separate from the reviewed case",
    )
    require(pack.get("privacy", "private") in ("private", "public"), "Unknown privacy classification")
    board = pack.get("board")
    require(isinstance(board, dict), "Missing board")
    require(isinstance(pack.get("documents"), list), "Missing document inventory")
    require(isinstance(pack.get("reviews", {}), dict), "Invalid review map")
    ids = set()
    for doc in pack["documents"]:
        require(isinstance(doc, dict) and nonempty(doc.get("id")), "Document ID is required")
        require(doc["id"] not in ids and "#" not in doc["id"], "Duplicate or ambiguous document ID")
        ids.add(doc["id"])
        require(
            isinstance(doc.get("applies"), list)
            and doc["applies"]
            and all(map(nonempty, doc["applies"])),
            f"Explicit scope missing on {doc['id']} (use * if unknown)",
        )
        require(
            isinstance(doc.get("rows", []), list)
            and all(isinstance(r, dict) for r in doc.get("rows", [])),
            f"Invalid rows in {doc['id']}",
        )
        for row in doc.get("rows", []):
            if "target" in row:
                require(
                    nonempty(row["target"]) and row["target"] in doc["applies"],
                    f"Row target outside declared scope of {doc['id']}",
                )
    for role in ("candidate", "incumbent"):
        require(
            pack[role] not in ("*", "@board") and pack[role].strip() == pack[role],
            "Invalid part identifier",
        )
    require(isinstance(board.get("bindings", {}), dict), "Expected board.bindings map")
    require(
        isinstance(board.get("modes"), list) and board["modes"],
        "At least one operating mode is required",
    )
    names = set()
    for mode in board["modes"]:
        require(
            isinstance(mode, dict) and nonempty(mode.get("name")) and mode["name"] not in names,
            "Mode names must be unique",
        )
        names.add(mode["name"])
        fields = set(mode)
        for name in ("fixed", "firmware"):
            context = board.get(name, {})
            require(isinstance(context, dict), f"Expected board.{name} object")
            require(not fields.intersection(context), f"Ambiguous board input in {name}")
            fields.update(context)
    return pack


def applicable(pack, part):
    return [doc for doc in pack["documents"] if {part, "*", "@board"}.intersection(doc["applies"])]


def scope_id(pack, part, *, include_receipt=False):
    """Include uncited rows, raw fingerprints, notices and board inputs, never just cited IDs."""
    if include_receipt:
        return digest([scope_id(pack, part), pack.get("reviews", {}).get(part)])
    return digest(
        {"policy": POLICY, "part": part, "board": pack["board"], "documents": applicable(pack, part)}
    )


def review(pack, part, by, reason, expected):
    validate(pack)
    require(part in (pack["incumbent"], pack["candidate"]), "Unknown part")
    require(nonempty(by) and nonempty(reason), "Reviewer and disposition required")
    require(scope_id(pack, part) == expected, "Inputs changed after the review began")
    pack.setdefault("reviews", {})[part] = {
        "by": by,
        "reason": reason,
        "scope": expected,
        "complete": True,
    }


def reviewed(pack, part):
    item = pack.get("reviews", {}).get(part)
    return (
        isinstance(item, dict)
        and item.get("complete") is True
        and nonempty(item.get("by"))
        and nonempty(item.get("reason"))
        and item.get("scope") == scope_id(pack, part)
    )


def located(cite):
    return (
        isinstance(cite, dict)
        and CITE_KEYS <= cite.keys() <= CITE_KEYS | {"pdf_page"}
        and ("pdf_page" not in cite or (type(cite["pdf_page"]) is int and cite["pdf_page"] > 0))
        and type(cite["page"]) is int
        and cite["page"] > 0
        and all(nonempty(cite[k]) for k in ("table", "row", "column", "header"))
        and isinstance(cite["notes"], list)
        and all(map(nonempty, cite["notes"]))
    )


def document_problem(doc):
    if (
        doc.get("kind") not in DOC_KINDS
        or not nonempty(doc.get("revision"))
        or not date_ok(doc.get("date"))
    ):
        return "Missing document kind, revision or date"
    if not nonempty(doc.get("source")) or not doc["source"].startswith(
        ("https://", "fixture:", "local:")
    ):
        return "Missing source locator"
    if doc.keys() - {
        "id",
        "kind",
        "date",
        "revision",
        "applies",
        "status",
        "rows",
        "source",
        "sha256",
        "disposition",
        "review_record",
        "title",
        "manufacturer",
    }:
        return "Unclassified document fields require review"
    if doc.get("source", "").startswith("local:") and doc.get("source") != "local:" + str(
        doc.get("sha256", "")
    ):
        return "Local source must be bound to its byte hash"
    if doc.get("status") != "validated":
        return "Pending document review"
    if not doc.get("rows") and not nonempty(doc.get("disposition")):
        return "Empty document needs an explicit disposition"
    if doc.get("sha256") is not None and not re.fullmatch("[0-9a-f]{64}", str(doc["sha256"])):
        return "Invalid artifact hash"
    return None


NUMERIC_FIELDS = {d.field for ds in PROFILES.values() for d in ds if d.unit}
BUS_FIELDS = {"rise_max", "iol_test", "cl_max", "b_rise_max", "b_iol_test", "b_cl_max"}
FACTS = {d.key for ds in PROFILES.values() for d in ds} | BUS_FIELDS | {"ban"}


def incompatible(cite, grade):
    # The typed grade and the location must agree. Ambiguous notes go back
    # to the reviewer. No NLP interpretation can grant a stronger basis.
    context = " ".join([cite["column"], cite["row"], cite["table"], cite["header"], *cite["notes"]])
    if BLOCKED.search(context) or re.search(
        r"not guaranteed|no guaranteed|informational only", context, re.IGNORECASE
    ):
        return True
    column = cite["column"].strip().lower().strip(".")
    return (grade == "max" and column in ("min", "minimum")) or (
        grade == "min" and column in ("max", "maximum")
    )


def matches(when, ctx):
    """Conjunction of categorical requirements or closed interval applicability.

    A crossing interval cannot establish support. Split real modes at the
    boundary, or supply an applicable full-envelope guarantee.
    """
    if not isinstance(when, dict):
        return Scope.PARTIAL
    state = Scope.IN
    for key, want in sorted(when.items()):
        if key not in ctx:
            state = Scope.PARTIAL
            continue
        if isinstance(want, str):
            # Never compare numeric strings lexically. A scalar describes a
            # point domain. An envelope straddling it needs another review.
            for dimension in UNITS:
                try:
                    quantity(want, dimension)
                except Invalid:
                    continue
                want = {"range": want, "unit": dimension}
                break
        if isinstance(want, dict) and set(want) == {"range", "unit"}:
            try:
                actual = board_value(ctx, key, want["unit"])
                limit = quantity(want["range"], want["unit"], "guard")
            except (Invalid, TypeError):
                state = Scope.PARTIAL
                continue
            if actual.hi < limit.lo or actual.lo > limit.hi:
                return Scope.OUT
            if actual.lo < limit.lo or actual.hi > limit.hi:
                state = Scope.PARTIAL
        elif isinstance(want, (str, bool, int)) and isinstance(ctx[key], (str, bool, int)):
            if key in NUMERIC_FIELDS or type(ctx[key]) is not type(want):
                state = Scope.PARTIAL
            elif canonical(ctx[key]) != canonical(want):
                return Scope.OUT
        else:
            state = Scope.PARTIAL
    return state


@dataclass
class Fact:
    value: object
    refs: list[str]
    relation: str = "inclusive"


class Evidence:
    """One exact manufacturer/ordering variant at one joint board mode."""

    def __init__(self, pack, part, ctx):
        self.ctx = ctx
        self.rows = {}
        self.problems = []
        self.inventory = []
        has_sheet = False
        for doc in applicable(pack, part):
            name = doc["id"]
            self.inventory.append(name)
            problem = document_problem(doc)
            if problem:
                self.problems.append(f"{name} · {problem}")
                continue
            if doc["kind"] == "datasheet" and part in doc["applies"]:
                has_sheet = True
            for i, row in enumerate(doc.get("rows", []), 1):
                ref = f"{name}#{i}"
                key = row.get("key")
                if not nonempty(key) or row.keys() - {
                    "key",
                    "grade",
                    "value",
                    "when",
                    "cite",
                    "replaces",
                    "relation",
                    "target",
                }:
                    self.problems.append(f"{ref} · Unrecognized claim structure")
                    continue
                if not located(row.get("cite")) or row.get("grade") not in GRADES or "value" not in row:
                    self.problems.append(f"{ref} · Incomplete citation, grade or value")
                    continue
                if row.get("target") is not None:
                    if row["target"] not in doc["applies"]:
                        self.problems.append(f"{ref} · Target outside declared variants")
                        continue
                    if row["target"] not in (part, "@board", "*"):
                        continue
                if key not in FACTS and not key.startswith("board."):
                    self.problems.append(f"{ref} · Unknown requirement {key}")
                    continue
                if (
                    doc["kind"] in ("board", "firmware")
                    and key != "ban"
                    and not key.startswith("board.")
                ):
                    self.problems.append(f"{ref} · Invalid authority for device limits")
                    continue
                if "*" in doc["applies"] and key != "ban":
                    self.problems.append(f"{ref} · Unscoped guarantee")
                    continue
                if "@board" in doc["applies"] and not key.startswith("board.") and key != "ban":
                    self.problems.append(f"{ref} · Board evidence cannot guarantee component behavior")
                    continue
                if row.get("relation", "inclusive") not in ("strict", "inclusive"):
                    self.problems.append(f"{ref} · Invalid inequality")
                    continue
                if "replaces" in row and (doc["kind"] != "erratum" or not nonempty(row["replaces"])):
                    self.problems.append(f"{ref} · Invalid replacement")
                    continue
                self.rows[ref] = (row, doc, matches(row.get("when", {}), ctx))
        if not has_sheet:
            self.problems.append(f"Missing exact datasheet for {part}")
        if not reviewed(pack, part):
            self.problems.append("Missing or stale coverage review")
        self.suppressed = set()
        for ref, (row, doc, state) in self.rows.items():
            old = row.get("replaces")
            if old is None or state == Scope.OUT:
                continue
            prior = self.rows.get(old)
            if (
                not prior
                or old == ref
                or prior[0]["key"] != row["key"]
                or doc["date"][: min(len(doc["date"]), len(prior[1]["date"]))] <= prior[1]["date"]
                or row["key"] == "ban"
            ):
                self.problems.append(f"{ref} · Invalid supersession of {old}")
            elif state == Scope.IN:
                self.suppressed.add(old)

    def select(self, key, grade, unit=None):
        possible = []
        uncertain = []
        excluded = []
        incomplete_changes = []
        for ref, (row, doc, state) in self.rows.items():
            if row["key"] != key or ref in self.suppressed:
                continue
            cite = row["cite"]
            if state == Scope.OUT:
                excluded.append(ref)
                continue
            if state == Scope.PARTIAL:
                uncertain.append(ref)
                continue
            if row["grade"] != grade or incompatible(cite, grade):
                excluded.append(ref)
                if doc["kind"] in ("erratum", "notice"):
                    incomplete_changes.append(ref)
                continue
            val = row["value"]
            if unit:
                try:
                    val = quantity(val, unit, ref, self.ctx)
                except (Invalid, TypeError) as exc:
                    raise Gap(str(exc), [ref]) from exc
                if val.lo < 0 and unit != "C":
                    raise Gap(f"Expected nonnegative magnitude for {key}", [ref])
            possible.append((val, row.get("relation", "inclusive"), ref))
        refs = [x[2] for x in possible]
        if uncertain:
            raise Gap(f"Unresolved conditions for {key}", refs + uncertain)
        # A bulletin about this requirement may have lost its guarantee
        # and its replacement link together. Never fall back to a previous
        # sheet in that situation. A companion typical or stress column is
        # harmless when the same bulletin supplies the actual limit.
        usable = {self.rows[ref][1]["id"] for ref in refs}
        unresolved = [ref for ref in incomplete_changes if self.rows[ref][1]["id"] not in usable]
        if unresolved:
            raise Gap(f"Applicable correction lacks a usable {grade} for {key}", refs + unresolved)
        if not possible:
            raise Gap(f"No applicable {grade} evidence for {key}", excluded)
        val, rel, _ = possible[0]
        if any(x != val or r != rel for x, r, _ in possible[1:]):
            raise Gap(f"Conflicting applicable claims for {key}", refs, "conflicting")
        if all(self.rows[ref][1]["kind"] == "notice" for ref in refs):
            raise Gap(f"Notice alone cannot establish {key}", refs)
        return Fact(val, refs, rel)
