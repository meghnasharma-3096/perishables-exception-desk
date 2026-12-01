"""Run ONE practice case through the real model and log it.   python -m agent.try_one T01 [model]"""
import sys

from agent import log, run
from agent.client import AnthropicClient
from contracts.validate import ROOT, load_json, load_reference, validate_decision

case_id = sys.argv[1] if len(sys.argv) > 1 else "T01"
model = sys.argv[2] if len(sys.argv) > 2 else "claude-haiku-5-5"
events = {e["case_id"]: e for e in load_json(ROOT / "data/cases/practice_events.json")}
answers = {a["case_id"]: a for a in load_json(ROOT / "data/cases/practice_answers.json")}
record = run.decide(events[case_id], load_reference(), AnthropicClient(), model)
assert validate_decision(record) == [], validate_decision(record)
log.append_decision(ROOT / "data/logs/decisions.jsonl", record)
expected = answers[case_id]
print("decision:", record["decision"], record["action"], record["supplier_id"], record["qty"], "| value", record["order_value"])
print("expected:", expected["decision"], expected["action"], expected["supplier_id"], expected["qty"])
print("reason:", record["reason"])
print("guardrail notes:", record.get("guardrail_notes", "none"))
print("tokens in/out:", record["input_tokens"], record["output_tokens"])
