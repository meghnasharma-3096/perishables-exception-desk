"""Consistency check: run the same cases several times and see whether the agent gives the same answer each time.

  python -m agent.repeat_run [repeats] [model] [set]     e.g.  python -m agent.repeat_run 5 claude-haiku-5-5 practice
Costs a few cents (Haiku). Also checks that every cited clause exists in the policy. Writes score/results/repeat_runs.json.
"""
import json
import sys
from collections import Counter
from datetime import datetime

from agent import run
from contracts.validate import ROOT, load_json, load_reference
from core import policy
from desk.scored_run import KEY, SETS


def repeat(client, set_name, model, repeats, out_path=None):
    reference = load_reference()
    ev_path, an_path = SETS[set_name]
    events, answers = load_json(ROOT / ev_path), {a["case_id"]: a for a in load_json(ROOT / an_path)}
    rows, bad_citations, total_calls, cost = [], 0, 0, 0.0
    prices = reference["model_prices_usd_per_mtok"].get(model, {"input": 0, "output": 0})
    for event in events:
        results = [run.decide(event, reference, client, model) for _ in range(repeats)]
        keys = [KEY(r) for r in results]
        top, count = Counter(keys).most_common(1)[0]
        for r in results:
            total_calls += 1
            cost += (r.get("input_tokens") or 0) * prices["input"] / 1e6 + (r.get("output_tokens") or 0) * prices["output"] / 1e6
            for clause in r["cited_clauses"]:
                try:
                    policy.get_clause(clause)
                except KeyError:
                    bad_citations += 1
        rows.append({"case_id": event["case_id"], "runs": repeats, "same_answer": count, "consistent": count == repeats,
                     "most_common": list(top), "matches_key": top == KEY(answers[event["case_id"]])})
    summary = {"set": set_name, "model": model, "repeats": repeats, "cases": len(rows), "calls": total_calls,
               "cases_fully_consistent": sum(r["consistent"] for r in rows),
               "agreement_rate": sum(r["same_answer"] for r in rows) / total_calls if total_calls else 0.0,
               "unknown_clauses_cited": bad_citations, "cost_usd": round(cost, 4),
               "generated": datetime.now().replace(microsecond=0).isoformat(), "rows": rows,
               "note": "Synthetic data. Real model calls. Clause check is after the code guardrail, which already drops unknown clause IDs."}
    out = out_path or ROOT / "score" / "results" / "repeat_runs.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


def show(s):
    print(f"\n{s['model']} on {s['set']}: {s['repeats']} repeats x {s['cases']} cases = {s['calls']} calls, cost ${s['cost_usd']:.4f}")
    print(f"Same answer every time: {s['cases_fully_consistent']}/{s['cases']} cases. Overall agreement {s['agreement_rate']:.1%}.")
    print(f"Clauses cited that do not exist in the policy: {s['unknown_clauses_cited']}")
    for r in s["rows"]:
        if not r["consistent"] or not r["matches_key"]:
            print(f"  {r['case_id']}: {r['same_answer']}/{r['runs']} gave the same answer; matches answer key: {r['matches_key']}")


if __name__ == "__main__":
    args = sys.argv[1:]
    repeats = int(args[0]) if args else 5
    model = args[1] if len(args) > 1 else "claude-haiku-5-5"
    set_name = args[2] if len(args) > 2 else "practice"
    from agent.client import AnthropicClient
    show(repeat(AnthropicClient(), set_name, model, repeats))
