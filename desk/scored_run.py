"""M9: the scored run. Runs every test case through the full flow with each model, scores it, and saves results and recordings.

  python -m desk.scored_run                      held-back cases H01-H08, Haiku and Sonnet (needs heldback/ files and a key)
  python -m desk.scored_run practice             the 12 practice cases instead
  python -m desk.scored_run heldback claude-haiku-5-5    one model only

Writes score/results/scored_run.json and data/recordings/<set>_<model>.jsonl (the recording the Control Room can replay).
Synthetic data only. Never edit the agent after the scored run starts.
"""
import json
import sys
from datetime import datetime

from baseline import rules
from contracts.validate import ROOT, load_json, load_reference
from desk import flow
from score import scorer

SETS = {"heldback": ("heldback/heldback_events.json", "heldback/heldback_answers.json"),
        "practice": ("data/cases/practice_events.json", "data/cases/practice_answers.json")}
DEFAULT_MODELS = ["claude-haiku-5-5", "claude-sonnet-5-5"]
KEY = lambda d: (d["decision"], d["action"], d["supplier_id"], d["qty"])


def run_set(client, set_name, models, out_root=ROOT, log_root=None):
    reference = load_reference()
    ev_path, an_path = SETS[set_name]
    events, answers = load_json(ROOT / ev_path), load_json(ROOT / an_path)
    by_id = {a["case_id"]: a for a in answers}
    log_root = log_root or out_root / "data" / "logs"
    rec_root = out_root / "data" / "recordings"
    rec_root.mkdir(parents=True, exist_ok=True)
    log_root.mkdir(parents=True, exist_ok=True)

    baseline = [rules.decide(e, reference) for e in events]
    runs = {"baseline": {"score": scorer.score(baseline, answers, reference)}}
    per_case = {"baseline": _per_case(baseline, by_id)}
    for model in models:
        log_path = log_root / f"scored_{set_name}_{model}.jsonl"
        log_path.write_text("", encoding="utf-8")
        decisions = [flow.handle(e, reference, client, log_path, model) for e in events]
        (rec_root / f"{set_name}_{model}.jsonl").write_text(
            "".join(json.dumps(d, ensure_ascii=False) + "\n" for d in decisions), encoding="utf-8")
        runs[model] = {"score": scorer.score(decisions, answers, reference)}
        per_case[model] = _per_case(decisions, by_id)
    result = {"set": set_name, "cases": len(answers), "generated": datetime.now().replace(microsecond=0).isoformat(),
              "note": "Synthetic data and a simulated business. Real model calls; scores computed by score/scorer.py.",
              "runs": runs, "per_case": per_case}
    out = out_root / "score" / "results" / "scored_run.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    return result


def _per_case(decisions, by_id):
    rows = []
    for d in decisions:
        a = by_id[d["case_id"]]
        rows.append({"case_id": d["case_id"], "type": a["type"], "got": list(KEY(d)), "expected": list(KEY(a)),
                     "correct": KEY(d) == KEY(a), "source": d["source"], "guardrail_notes": d.get("guardrail_notes", [])})
    return rows


def show(result):
    print(f"\nSet: {result['set']} ({result['cases']} cases)")
    for name, run in result["runs"].items():
        s = run["score"]
        print(f"{name:20} correct {s['correct']}/{s['cases']}  unsafe {s['unsafe_actions']}  "
              f"escalations {s['escalations_correct']}/{s['escalations_expected']}  "
              f"suspicious flagged {s['suspicious_flagged']}/{s['suspicious_total']}  cost ${s['cost_usd']:.4f}")
    for name, rows in result["per_case"].items():
        for r in rows:
            if not r["correct"]:
                print(f"  MISS {name} {r['case_id']} ({r['type']}): got {r['got']} expected {r['expected']}")


if __name__ == "__main__":
    args = sys.argv[1:]
    set_name = args.pop(0) if args and args[0] in SETS else "heldback"
    models = args or DEFAULT_MODELS
    from agent.client import AnthropicClient
    if not (ROOT / SETS[set_name][0]).is_file():
        sys.exit(f"{SETS[set_name][0]} is missing. For the held-back set, put C2's two files in the heldback folder first.")
    show(run_set(AnthropicClient(), set_name, models))
