"""Dynamic-run test set: 8 disruptions that unfold over 2-3 messages, plus the runner and the comparisons.
Every hidden effect in the truth comes from a clue in a message the agent can read. Written by the team; SYNTHETIC.
  python -m planner.episodes --live     run the real agent and score it
  python -m planner.episodes            re-score the last logged run
"""
import copy
import json
import random
import sys
from datetime import datetime, timezone

from contracts.validate import ROOT, load_reference
from planner.agent import plan_step
from planner.cases import DOM, stock_for
from planner.episode import episode_cost, situation_at, to_action
from planner.options import build_options
from planner.world import load

DIR = ROOT / "data" / "planner"
SALES = "sales@desk.example"
RUSH = {"MILK": [("S2", 55)], "CURD": [("S2", 86)], "PANEER": [("S1", 340)], "TOMATO": [("S3", 33)], "SPINACH": [("S2", 44)]}

# id, day, wh, product, supplier, order_qty, portal_eta_days (what a system sees), steps [(day, sender, text)], truth
EPISODES = [
    ("E1", 10, "WH1", "PANEER", "S4", 120, 3,
     [(0, None, "Paneer will be late, maybe 2-3 days, hopefully sooner. Sorry for the trouble."),
      (1, None, "Update: food-safety inspection at our plant. Paneer cannot leave before 4 more days. Very sorry.")],
     {"actual_arrival_day": 5}),
    ("E2", 20, "WH2", "MILK", "S1", 300, 3,
     [(0, None, "Tanker broke down. Milk will be about 2 days late. We are trying to get a replacement tanker and will confirm this evening."),
      (1, None, "Good news: the replacement tanker has left and will reach you by tomorrow morning.")],
     {"actual_arrival_day": 2}),
    ("E3", 15, "WH2", "TOMATO", "S2", 260, 3,
     [(0, None, "Tomatoes delayed 2 days, trucks stuck at the toll strike."),
      (1, SALES, "Call log: Hotel kitchen O09 and two other WH2 outlets say they will switch to other vegetables for the next 2 days. Tomato orders from WH2 outlets will be roughly 30% lower.")],
     {"actual_arrival_day": 3, "demand_scale": {"1": 0.7, "2": 0.7}}),
    ("E4", 5, "WH1", "SPINACH", "S3", 90, None,
     [(0, None, "QC rejected 36 kg of today's spinach for yellowing. The rest is delivered."),
      (1, None, "We will send 30 kg of fresh spinach again tomorrow at no charge to make up for the rejected batch.")],
     {"actual_arrival_day": None, "lost_qty": 36, "extra_arrivals": {"2": 30}}),
    ("E5", 40, "WH2", "CURD", "S1", 130, 2,
     [(0, None, "Curd delayed by 1 day, driver unwell. Will send early tomorrow."),
      (1, SALES, "Call log: Sweet shop and two caterers placed big extra curd orders for a wedding function. WH2 curd demand will be about 60% higher for the next 2 days.")],
     {"actual_arrival_day": 2, "demand_scale": {"1": 1.6, "2": 1.6}}),
    ("E6", 30, "WH2", "PANEER", "S4", 110, 3,
     [(0, None, "Paneer delayed by 2 days, sorry."),
      (1, None, "The paneer truck has already left and is on the highway. It will reach you tomorrow morning.")],
     {"actual_arrival_day": 2}),
    ("E7", 46, "WH2", "TOMATO", "S2", 240, 3,
     [(0, None, "Heavy rain. Tomatoes could be a couple of days late."),
      (1, None, "Roads to the mandi are flooded. No trucks can move until the water goes down. Earliest delivery now 4 more days.")],
     {"actual_arrival_day": 5}),
    ("E8", 26, "WH1", "MILK", "S1", 320, 2,
     [(0, None, "Milk delayed by 1 day due to a power cut at the chilling centre."),
      (1, None, "Sorry, the chilling unit has failed. Repair needs 2 more days, so milk will reach you in 3 days from today.")],
     {"actual_arrival_day": 4}),
]


# Held-out set for the Learn step. Written and committed BEFORE any playbook lesson existed.
# F1, F2: supplier says it will confirm soon, then good news. F3: same opening, then bad news (the lesson must not hurt here).
HOLDOUT = [
    ("F1", 52, "WH1", "TOMATO", "S2", 250, 3,
     [(0, None, "Tomato truck is delayed, about 2 days. We are checking if another truck can be sent and will confirm by this evening."),
      (1, None, "Confirmed: another truck is on its way and reaches you tomorrow morning.")],
     {"actual_arrival_day": 2}),
    ("F2", 25, "WH2", "SPINACH", "S3", 100, 3,
     [(0, None, "Spinach will be late by 2 days. We will know more after the morning auction and will confirm."),
      (1, None, "Got stock at the auction. Spinach reaches you tomorrow.")],
     {"actual_arrival_day": 2}),
    ("F3", 35, "WH1", "CURD", "S1", 140, 2,
     [(0, None, "Curd delayed by a day. We will confirm the timing this evening."),
      (1, None, "Sorry, the packing line is down. Curd will reach you only in 3 days from today.")],
     {"actual_arrival_day": 4}),
]


def build(specs=None):
    world, rng = load(), random.Random(23)
    eps = []
    for eid, day, wh, prod, sup, qty, eta, steps, truth in (specs or EPISODES):
        other = "WH2" if wh == "WH1" else "WH1"
        price = world["products"][prod]["unit_price"]
        quotes = [{"supplier_id": sup, "unit_price": price, "delivery_days": 1, "expedited": False}] + [
            {"supplier_id": s, "unit_price": p, "delivery_days": 0, "expedited": True} for s, p in RUSH[prod]]
        window = (truth["actual_arrival_day"] or 3) + 1
        eps.append({"episode_id": eid, "day": day, "warehouse": wh, "product_id": prod, "supplier_id": sup, "order_qty": qty,
                    "portal_eta_days": eta, "stock_lots": stock_for(world, wh, prod, day, rng.uniform(0.8, 1.2), rng),
                    "other_stock_lots": stock_for(world, other, prod, day, rng.uniform(1.6, 3.0), rng), "quotes": quotes,
                    "steps": [{"day": d, "message": {"from": snd or f"orders@{DOM[sup]}", "text": t}} for d, snd, t in steps],
                    "truth": {**truth, "window_days": max(window, 3)}})
    return world, eps


def _cheapest(world, ref, s):
    return min(build_options(world, ref, s)["options"], key=lambda o: o["scenarios"]["likely"]["total_cost_inr"])


def _structured(ep, sit, eta):
    s = dict(sit)
    if ep["truth"].get("lost_qty"):
        s["lost_qty"] = ep["truth"]["lost_qty"]
    else:
        s["said_delay_days"] = max(0, eta - 1)
    return s


def run_rules(world, ref, ep):
    """Comparisons that cannot read text: decide once; or re-plan only when the truck is visibly overdue."""
    t, out = ep["truth"], {}
    sit0 = situation_at(world, ep, [], t, 0)
    first = _cheapest(world, ref, _structured(ep, sit0, ep["portal_eta_days"] or 1))
    acts = to_action(world, ep, first, 0)
    out["arithmetic_once"] = episode_cost(world, ep, acts, t)
    expected = ep["portal_eta_days"]
    for st in ep["steps"][1:]:
        d = st["day"]
        if expected is not None and d >= expected and (t["actual_arrival_day"] is None or t["actual_arrival_day"] >= d):
            expected = d + 1
            sit = situation_at(world, ep, acts, t, d)
            if sit["order_qty"]:
                acts = acts + to_action(world, ep, _cheapest(world, ref, _structured(ep, sit, 1)), d)
    out["arithmetic_replans_on_overdue"] = episode_cost(world, ep, acts, t)
    out["always_wait"] = episode_cost(world, ep, [], t)
    opts = build_options(world, ref, _structured(ep, sit0, ep["portal_eta_days"] or 1))["options"]
    rush = next((o for o in opts if o["id"] == "rush_bridge"), None)
    out["always_rush"] = episode_cost(world, ep, to_action(world, ep, rush, 0) if rush else [], t)
    out["best_single_decision_in_hindsight"] = min(episode_cost(world, ep, to_action(world, ep, o, 0), t)["total_cost_inr"] for o in opts)
    return out


def run_agent(world, ref, mandate, ep, client, model, lessons=None):
    t, actions, history, steps, last = ep["truth"], [], [], [], None
    tokens = {"input_tokens": 0, "output_tokens": 0}
    for st in ep["steps"]:
        sit = situation_at(world, ep, actions, t, st["day"])
        if last is not None:
            last["_age"] = st["day"] - last_day
        d = plan_step(ep, sit, st["message"], history, world, mandate, ref, client, model, last, lessons)
        tokens["input_tokens"] += d["input_tokens"]; tokens["output_tokens"] += d["output_tokens"]
        steps.append({"day": st["day"], "status": d["status"], "option_id": d.get("option_id"), "reason": d.get("reason", ""),
                      "facts": d.get("facts"), "mandate_breaches": d.get("mandate_breaches", []),
                      "supplier_message": d.get("supplier_message", ""), "outlet_message": d.get("outlet_message", "")})
        if d["status"] == "flag":
            break
        if d.get("option"):            # ask = a person approves the agent's pick in this test
            actions += to_action(world, ep, d["option"], st["day"])
        f = d.get("facts") or {}
        if f.get("kind") in ("delay", "rejected_batch", "cancellation"):
            last, last_day = dict(f), st["day"]
        history.append({"day": st["day"], "message": st["message"]["text"], "you_chose": d.get("option_id")})
    return {"episode_id": ep["episode_id"], "model": model, **tokens, "steps": steps, "actions": actions,
            "cost": episode_cost(world, ep, actions, t)}


def main(argv):
    holdout = "--set=holdout" in argv
    world, eps = build(HOLDOUT if holdout else None)
    ref = load_reference()
    from planner.learn import approved_lessons
    lessons = approved_lessons() if "--playbook" in argv else None
    tag = ("holdout" if holdout else "main") + ("_playbook" if lessons else "")
    mandate = json.loads((ROOT / "data" / "mandate.json").read_text(encoding="utf-8"))
    if not holdout:
        (DIR / "episodes.json").write_text(json.dumps(eps, indent=1), encoding="utf-8")
    log = DIR / ("episode_runs.jsonl" if tag == "main" else f"episode_runs_{tag}.jsonl")
    model = next((a.split("=", 1)[1] for a in argv if a.startswith("--model=")), "claude-haiku-5-5")
    if "--live" in argv:
        from agent.client import AnthropicClient
        client = AnthropicClient(max_tokens=6000)
        with log.open("w", encoding="utf-8") as f:
            for ep in eps:
                r = run_agent(world, ref, mandate, ep, client, model, lessons)
                r["timestamp"] = datetime.now(timezone.utc).isoformat()
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
                print(ep["episode_id"], [(s["day"], s["status"], s["option_id"]) for s in r["steps"]])
    runs = {json.loads(l)["episode_id"]: json.loads(l) for l in log.read_text(encoding="utf-8").splitlines()}
    rows, total = [], {}
    for ep in eps:
        r = run_rules(world, ref, ep)
        r["agent"] = runs[ep["episode_id"]]["cost"]
        row = {"episode_id": ep["episode_id"], **{k: (v if isinstance(v, int) else v["total_cost_inr"]) for k, v in r.items()}}
        rows.append(row)
        for k, v in row.items():
            if k != "episode_id":
                total[k] = total.get(k, 0) + v
    p = ref["model_prices_usd_per_mtok"][model]
    usd = sum((r["input_tokens"] * p["input"] + r["output_tokens"] * p["output"]) / 1e6 for r in runs.values())
    result = {"note": "SYNTHETIC episodes written by the team; assumed costs. Lower is better (Rs of extra cost + shortage + waste).",
              "episodes": len(eps), "total_cost_inr": total, "model_cost_usd": round(usd, 4), "rows": rows}
    result["lessons_used"] = lessons or []
    (DIR / ("episode_results.json" if tag == "main" else f"episode_results_{tag}.json")).write_text(json.dumps(result, indent=1), encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "rows"}, indent=1))
    for r in rows:
        print(r)


if __name__ == "__main__":
    main(sys.argv[1:])
