"""A durable LangGraph human review gate. Extraction never runs on resume."""

from __future__ import annotations

from copy import deepcopy
from pathlib import Path
from typing import TypedDict

from .codec import Invalid, digest, nonempty, require
from .evidence import GRADES, document_problem, incompatible, located
from .extract import extract


class ReviewState(TypedDict, total=False):
    pending: dict
    signed: dict


def proposal_id(pending):
    return digest(pending)


def review_form(pause):
    """Supply blank dispositions. Every action still needs an explicit decision."""
    require(
        isinstance(pause.get("proposals"), list) and nonempty(pause.get("proposal")),
        "Expected a pending graph review",
    )
    return {
        "proposal": pause["proposal"],
        "reviewer": "",
        "reason": "",
        "coverage_checked": False,
        "rows": [
            {"id": x["id"], "action": "undecided", "claim": deepcopy(x["claim"]), "reason": ""}
            for x in pause["proposals"]
        ],
        "additional": [],
        "flags": [
            {
                "id": digest(flag),
                "page": flag["page"],
                "line": flag["line"],
                "action": "undecided",
                "row": None,
                "reason": "",
            }
            for flag in pause.get("review_flags", [])
        ],
    }


def _check_flags(pending, decision, rows):
    # A table review is incomplete until prose and scan warnings have a
    # recorded disposition. Never use the screen text as verified evidence.
    expected = pending.get("review_flags", [])
    actual = decision.get("flags", [])
    require(
        isinstance(actual, list) and len(expected) == len(actual),
        "Address every restriction and scan warning",
    )
    for flag, answer in zip(expected, actual, strict=True):
        require(
            isinstance(answer, dict)
            and answer.get("id") == digest(flag)
            and answer.get("page") == flag["page"]
            and answer.get("line") == flag["line"]
            and nonempty(answer.get("reason")),
            "Review flag changed or missing a reason",
        )
        row = answer.get("row")
        if answer.get("action") == "excluded":
            require(row is None, "Explain an excluded flag without a row")
            continue
        require(
            answer.get("action") == "included" and type(row) is int and 1 <= row <= len(rows),
            "Link an included flag to a validated row or explain why it is excluded",
        )


def adjudicate(pending, decision):
    require(decision.get("proposal") == proposal_id(pending), "Review addresses a different proposal")
    require(
        nonempty(decision.get("reviewer")) and nonempty(decision.get("reason")),
        "Named review and rationale required",
    )
    actions = decision.get("rows")
    require(
        isinstance(actions, list) and len(actions) == len(pending["proposals"]), "Decide every proposal"
    )
    rows = []
    for candidate, action in zip(pending["proposals"], actions, strict=True):
        require(
            action.get("id") == candidate["id"]
            and action.get("action") in ("accept", "correct", "reject")
            and nonempty(action.get("reason")),
            "Resolve each proposal in order with a reason",
        )
        if action["action"] == "accept" and "claim" in action:
            require(
                digest(action["claim"]) == digest(candidate["claim"]), "Use correct for an edited claim"
            )
        if action["action"] == "reject":
            continue
        rows.append(action["claim"] if action["action"] == "correct" else candidate["claim"])
    # Prose restrictions are often absent from the table extractor. Include
    # a reviewer-authored row even when extraction yielded no table at all.
    require(isinstance(decision.get("additional", []), list), "Invalid supplemental rows")
    rows.extend(decision.get("additional", []))
    require(rows, "No accepted evidence. Keep the source pending")
    _check_flags(pending, decision, rows)
    require(
        decision.get("coverage_checked") is True,
        "Review headers, conditions, notes and uncited restrictions",
    )
    doc = deepcopy(pending["document"])
    for row in rows:
        require(
            nonempty(row.get("key"))
            and located(row.get("cite"))
            and row.get("grade") in GRADES
            and "value" in row,
            "Checked rows need complete cell provenance",
        )
        require(row["cite"]["header"] != "Check page header", "Supply the actual table header")
        if row["grade"] in ("min", "max", "statement"):
            require(
                not incompatible(row["cite"], row["grade"]), "Citation contradicts proposed guarantee"
            )
    doc.update(
        status="validated",
        rows=deepcopy(rows),
        review_record={
            "decision": deepcopy(decision),
            "proposal": proposal_id(pending),
            "source": pending["source"],
        },
    )
    require(not document_problem(doc), "Invalid document scope, date or fingerprint")
    return doc


def advance(db, thread, *, staged=None, decision=None, **options):
    """Start once or read the current pause. A completed thread cannot be overwritten."""
    try:
        from langgraph.checkpoint.sqlite import SqliteSaver
        from langgraph.graph import END, START, StateGraph
        from langgraph.types import Command, interrupt
        from langsmith import tracing_context
    except ImportError as exc:
        raise Invalid("Install spectrace[review] to use the review workflow") from exc
    require(nonempty(thread), "A review thread ID is required")
    require(not (staged is not None and decision is not None), "Separate proposing from review")
    path = Path(db)
    if not path.exists():
        require(staged is not None, "No checkpoint to resume")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.touch(mode=0o600, exist_ok=False)
    cfg = {"configurable": {"thread_id": thread}}

    def review_node(state):
        pending = state["pending"]
        resolution = interrupt({"proposal": proposal_id(pending), "count": len(pending["proposals"])})
        return {"signed": adjudicate(pending, resolution)}

    with tracing_context(enabled=False), SqliteSaver.from_conn_string(str(path)) as saver:
        graph = StateGraph(ReviewState)
        graph.add_node("review", review_node)
        graph.add_edge(START, "review")
        graph.add_edge("review", END)
        app = graph.compile(checkpointer=saver)
        current = app.get_state(cfg)
        if not current.values:
            require(staged is not None, "Unknown review thread")
            pending = extract(staged, **options)
            app.invoke({"pending": pending}, config=cfg)
            current = app.get_state(cfg)
        else:
            pending = current.values["pending"]
            if staged is not None:
                require(
                    pending["source"] == digest(staged), "Changed source requires a new review thread"
                )
        if decision is not None:
            if "signed" in current.values:
                require(
                    current.values["signed"]["review_record"]["decision"] == decision,
                    "Completed reviews are immutable. Use a new thread",
                )
            else:
                # Validate first, so a failed submission doesn't consume the interrupt.
                adjudicate(pending, decision)
                app.invoke(Command(resume=decision), config=cfg)
                current = app.get_state(cfg)
        if "signed" in current.values:
            return current.values["signed"]
        require("review" in current.next, "Incomplete checkpoint")
        return {**pending, "proposal": proposal_id(pending), "thread": thread}
