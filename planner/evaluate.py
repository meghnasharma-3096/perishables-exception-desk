"""Scores the planner against what really happened (hidden truth), and against simple rules of thumb.
Regret = cost of the chosen option in what really happened, minus the cost of the best option in hindsight.
  python -m planner.evaluate --live      runs the real agent (needs ANTHROPIC_API_KEY), logs every decision
  python -m planner.evaluate             re-scores the last logged run without calling the model
"""
import copy
import json
import sys
from datetime import datetime, timezone

from contracts.validate import ROOT, load_reference
from planner.agent import handle
from planner.options import build_options
from planner.world import load

DIR = ROOT / "data" / "planner"
LOG = DIR / "decisions.jsonl"


def _situation(c, said=None, lost=None):
    s = {k: c[k] for k in ("day", "warehouse", "product_id", "supplier_id", "order_qty", "stock_lots", "other_stock_lots", "quotes")}
    if said is not None:
        s["said_delay_days"] = said
    if lost is not None:
        s["lost_qty"] = lost
    return s


def _said_and_lost(c, decision):
    f = (decision or {}).get("facts") or {}
    said = f.get("arrives_in_days")
    return (None if said is None else max(0, int(said) - 1), f.get("lost_qty"))


def _cost_in_truth(world, ref, situation, truth):
    built = build_options(world, ref, situation, truth=truth)
    return {o["id"]: o["scenarios"]["actual"]["total_cost_inr"] for o in built["options"]}


def _rule_pick(world, ref, situation, rule):
    built = build_options(world, ref, situation)
    ids = [o["id"] for o in built["options"]]
    if rule == "always_wait":
        return "wait"
    if rule == "always_rush":
        return "rush_bridge" if "rush_bridge" in ids else "wait"
    if rule in ("trust_the_message", "cheapest_with_history"):   # pure arithmetic: cheapest in the likely case
        return min(built["options"], key=lambda o: o["scenarios"]["likely"]["total_cost_inr"])["id"]


def score(decisions, cases, truth, world, ref):
    no_history = copy.deepcopy(world); no_history["delay_history"] = {}
    rows, totals = [], {"agent": 0, "always_wait": 0, "always_rush": 0, "trust_the_message": 0, "cheapest_with_history": 0, "best_in_hindsight": 0}
    flags_right = flags_total = acted = asked = 0
    for c in cases:
        t, d = truth[c["case_id"]], decisions.get(c["case_id"])
        if "expected_status" in t:
            flags_total += 1; flags_right += bool(d and d["status"] == "flag")
            rows.append({"case_id": c["case_id"], "expected": "flag", "agent_status": d and d["status"]})
            continue
        said, lost = _said_and_lost(c, d)
        if said is None and lost is None:
            rows.append({"case_id": c["case_id"], "agent_status": d and d["status"], "note": "agent could not read it"}); continue
        sit = _situation(c, said, lost)
        cost = _cost_in_truth(world, ref, sit, t)
        best = min(cost.values())
        pick = {"agent": d.get("option_id"), "always_wait": _rule_pick(world, ref, sit, "always_wait"),
                "always_rush": _rule_pick(world, ref, sit, "always_rush"),
                "trust_the_message": _rule_pick(no_history, ref, sit, "trust_the_message"),
                "cheapest_with_history": _rule_pick(world, ref, sit, "cheapest_with_history")}
        row = {"case_id": c["case_id"], "agent_status": d["status"], "agent_option": pick["agent"], "best_option": min(cost, key=cost.get)}
        for who, oid in pick.items():
            row[f"regret_{who}"] = cost.get(oid, max(cost.values())) - best
            totals[who] += cost.get(oid, max(cost.values()))
        totals["best_in_hindsight"] += best
        acted += d["status"] == "act"; asked += d["status"] == "ask"
        rows.append(row)
    regret = {k: v - totals["best_in_hindsight"] for k, v in totals.items() if k != "best_in_hindsight"}
    cost_usd = sum(_usd(d, ref) for d in decisions.values())
    return {"note": "SYNTHETIC cases and assumed costs. Regret is in rupees of extra cost vs the best choice in hindsight.",
            "shortfall_cases": len([r for r in rows if "regret_agent" in r]), "agent_acted": acted, "agent_asked": asked,
            "suspicious_flagged": f"{flags_right}/{flags_total}", "total_cost_inr": totals, "total_regret_inr": regret,
            "model_cost_usd": round(cost_usd, 4), "cases": rows}


def _usd(d, ref):
    p = ref["model_prices_usd_per_mtok"].get(d.get("model"), {"input": 0, "output": 0})
    return (d.get("input_tokens", 0) * p["input"] + d.get("output_tokens", 0) * p["output"]) / 1e6


def main(argv):
    world, ref = load(), load_reference()
    mandate = json.loads((ROOT / "data" / "mandate.json").read_text(encoding="utf-8"))
    cases = json.loads((DIR / "cases.json").read_text(encoding="utf-8"))
    truth = json.loads((DIR / "truth.json").read_text(encoding="utf-8"))["cases"]
    model = next((a.split("=", 1)[1] for a in argv if a.startswith("--model=")), "claude-haiku-5-5")
    if "--live" in argv:
        from agent.client import AnthropicClient
        client = AnthropicClient(max_tokens=6000)
        with LOG.open("w", encoding="utf-8") as f:
            for c in cases:
                d = handle(c, world, mandate, ref, client, model)
                d["timestamp"] = datetime.now(timezone.utc).isoformat()
                f.write(json.dumps(d, ensure_ascii=False) + "\n")
                print(c["case_id"], d["status"], d.get("option_id"), "|", d.get("reason", "")[:90])
    decisions = {}
    for line in LOG.read_text(encoding="utf-8").splitlines():
        d = json.loads(line); decisions[d["case_id"]] = d
    result = score(decisions, cases, truth, world, ref)
    (DIR / "results.json").write_text(json.dumps(result, indent=1), encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "cases"}, indent=1))


if __name__ == "__main__":
    main(sys.argv[1:])
