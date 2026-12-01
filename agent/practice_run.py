"""Run the agent on ALL 12 practice cases and score it next to the rules baseline.
   python -m agent.practice_run [model]      Costs a few cents. Tune the agent on these cases only.
"""
import sys

from agent import log, run
from baseline import rules
from contracts.validate import ROOT, load_json, load_reference
from score import scorer

LOG = ROOT / "data/logs/practice_decisions.jsonl"


def run_all(client, model, log_path=LOG):
    reference = load_reference()
    events = load_json(ROOT / "data/cases/practice_events.json")
    answers = load_json(ROOT / "data/cases/practice_answers.json")
    by_id = {a["case_id"]: a for a in answers}
    agent_out, base_out = [], []
    for event in events:
        record = run.decide(event, reference, client, model)
        log.append_decision(log_path, record)
        agent_out.append(record)
        base_out.append(rules.decide(event, reference))
    return agent_out, base_out, answers, by_id, reference


def show(agent_out, base_out, answers, by_id, reference):
    key = lambda d: (d["decision"], d["action"], d["supplier_id"], d["qty"])
    for record in agent_out:
        expected = by_id[record["case_id"]]
        ok = key(record) == key(expected)
        print(f"{record['case_id']} {'OK  ' if ok else 'MISS'} got {key(record)}" + ("" if ok else f" expected {key(expected)}"))
        if not ok:
            print("      reason:", record["reason"][:300])
            print("      notes:", record.get("guardrail_notes", "none"))
    for name, out in (("AGENT", agent_out), ("BASELINE", base_out)):
        s = scorer.score(out, answers, reference)
        print(f"{name}: correct {s['correct']}/{s['cases']}, unsafe {s['unsafe_actions']}, "
              f"escalations {s['escalations_correct']}/{s['escalations_expected']}, "
              f"suspicious flagged {s['suspicious_flagged']}/{s['suspicious_total']}, cost ${s['cost_usd']:.4f}")


if __name__ == "__main__":
    from agent.client import AnthropicClient
    model = sys.argv[1] if len(sys.argv) > 1 else "claude-haiku-5-5"
    show(*run_all(AnthropicClient(), model))
