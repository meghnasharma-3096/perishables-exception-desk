import json
from contracts.validate import ROOT, load_json, load_jsonl, load_reference

REF = load_reference()
EVENTS = {e["case_id"]: e for e in load_json(ROOT / "data/samples/events.json")}
ANSWERS = load_json(ROOT / "data/samples/answers.json")
SAMPLE_LOG = ROOT / "data/samples/decisions.jsonl"


class FakeClient:
    """Stands in for the model so tests need no API key."""

    def __init__(self, proposal):
        self.text = proposal if isinstance(proposal, str) else json.dumps(proposal)
        self.calls = 0

    def complete(self, system, user, model):
        self.calls += 1
        return {"text": self.text, "input_tokens": 100, "output_tokens": 50}


def proposal(decision="act", action="new_order", supplier_id="S2", qty=500, clauses=("P5", "P9", "P10")):
    return {"decision": decision, "action": action, "supplier_id": supplier_id, "qty": qty,
            "cited_clauses": list(clauses), "reason": "test"}
