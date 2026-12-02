"""M7: the full flow. Event in, decision out, every decision logged.

routine event -> routine rule (no model); exception event -> agent (with code guardrails).
"""
from datetime import datetime

from agent import log, run
from routine import rule


def _failure_flag(event, error):
    return {"case_id": event.get("case_id", "?"), "decision": "flag", "action": "none", "supplier_id": None,
            "qty": None, "order_value": None, "cited_clauses": ["P12"],
            "reason": f"The agent could not produce a decision ({type(error).__name__}). A person must handle this case.",
            "source": "agent", "timestamp": datetime.now().replace(microsecond=0).isoformat()}


def handle(event, reference, client, log_path, model="claude-haiku-5-5"):
    if event.get("kind") == "routine":
        record = rule.decide(event, reference)
    else:
        try:
            record = run.decide(event, reference, client, model)
        except Exception as error:  # a failed call must never stop the desk or act on its own
            record = _failure_flag(event, error)
    log.append_decision(log_path, record)
    return record
