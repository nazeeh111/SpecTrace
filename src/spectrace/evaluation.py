"""Langfuse local experiments with an in-process network-denying transport."""

from __future__ import annotations

from .codec import Invalid, require


def experiment(scored):
    """Evaluate matched public decisions locally through the official SDK."""
    try:
        import httpx
        from langfuse import Langfuse
        from langfuse.experiment import Evaluation
    except ImportError as exc:
        raise Invalid("Install spectrace[eval] for Langfuse experiments") from exc

    def offline(request):
        # The client may look up its own project ID. No request leaves the process.
        return httpx.Response(403, json={"message": "Offline session"})

    client = Langfuse(
        public_key="pk-lf-local-eval",
        secret_key="sk-lf-local-eval",
        base_url="https://offline.invalid",
        httpx_client=httpx.Client(transport=httpx.MockTransport(offline), trust_env=False),
        tracing_enabled=False,
    )
    rows = []
    outputs = {}
    for r in scored["cases"]:
        for arm, entry in r["decisions"].items():
            pair = r["suite"] + "/" + r["id"] + "/" + arm
            rows.append({"input": pair, "expected_output": r["expected"]})
            outputs[pair] = {k: entry[k] for k in ("status", "proof", "blind_proof")}

    def task(*, item, **kwargs):
        return outputs[item["input"]]

    def judge(*, output, expected_output, **kwargs):
        correct = output["status"] == expected_output
        return [
            Evaluation(name="correct_label", value=int(correct)),
            Evaluation(
                name="false_endorsement",
                value=int(output["status"] == "supported" and expected_output != "supported"),
            ),
            Evaluation(
                name="evidence_resolved",
                value=int(
                    correct
                    and output["proof"]
                    and output["blind_proof"]
                    and expected_output in ("supported", "failed")
                ),
            ),
        ]

    try:
        run = client.run_experiment(
            name="SpecTrace · no-change decisions",
            data=rows,
            task=task,
            evaluators=[judge],
            max_concurrency=1,
        )
        require(len(run.item_results) == len(rows), "Incomplete local evaluation")
        scores = {}
        for item in run.item_results:
            pair = item.item["input"]
            require(pair not in scores, "Duplicate Langfuse item")
            scores[pair] = {s.name: int(s.value) for s in item.evaluations}
            require(len(scores[pair]) == 3, "Missing Langfuse evaluator result")
        for arm in scored["cases"][0]["decisions"]:
            values = [v for k, v in scores.items() if k.endswith("/" + arm)]
            ref = scored["summary"]["all"][arm]
            require(
                sum(x["evidence_resolved"] for x in values) == ref["resolved"]
                and sum(x["false_endorsement"] for x in values) == ref["false_endorsements"]
                and sum(1 - x["correct_label"] for x in values) == ref["label_errors"],
                "Divergent evaluation",
            )
        return {"transport": "offline", "items": scores, "count": len(scores)}
    finally:
        client.shutdown()
