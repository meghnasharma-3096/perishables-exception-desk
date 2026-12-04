"""Dynamic runs: a disruption unfolds over a few days as new messages arrive. At each step the planner sees the
stock it really has, what it already arranged, and the new message, and may add to or change its plan.
The hidden truth (when the truck really lands, demand spikes) drives what actually happens. SYNTHETIC.
"""
import json

from planner.options import build_options, daily_demand, tier_split


def play(world, ep, actions, truth, until):
    """What really happens from day 0 to `until` (exclusive), given the actions taken. Returns lots, shortage, expiry."""
    a, prod, wh = world["assumptions"], ep["product_id"], ep["warehouse"]
    life = world["products"][prod]["shelf_life_days"]
    arrivals = {}
    cancelled = any(x["type"] == "cancel" for x in actions)
    if truth.get("actual_arrival_day") is not None and not cancelled:
        arrivals[truth["actual_arrival_day"]] = ep["order_qty"]
    for x in actions:
        if x["qty"]:
            d = x["day"] + (a["transfer_lead_days"] if x["type"] == "transfer" else a["rush_lead_days"])
            arrivals[d] = arrivals.get(d, 0) + x["qty"]
    for d, q in truth.get("extra_arrivals", {}).items():
        arrivals[int(d)] = arrivals.get(int(d), 0) + q
    lots, split = [list(l) for l in ep["stock_lots"]], tier_split(world, wh)
    short, expired = {"A": 0.0, "B": 0.0, "C": 0.0}, 0.0
    for d in range(until):
        if arrivals.get(d):
            lots.append([life, arrivals[d]])
        day_need = daily_demand(world, wh, prod, ep["day"] + d) * truth.get("demand_scale", {}).get(str(d), 1.0)
        need = day_need
        for lot in sorted(lots, key=lambda l: l[0]):
            take = min(lot[1], need); lot[1] -= take; need -= take
        for t in ("C", "B", "A"):
            hit = min(need, split[t] * day_need); short[t] += hit; need -= hit
        for lot in lots:
            lot[0] -= 1
        expired += sum(l[1] for l in lots if l[0] <= 0)
        lots = [l for l in lots if l[0] > 0 and l[1] > 0]
    pending = {d - until: q for d, q in arrivals.items() if d >= until}
    return lots, short, expired, pending, cancelled


def episode_cost(world, ep, actions, truth):
    """Full real cost: action costs + shortage during the window + stock that later expires."""
    a, price = world["assumptions"], world["products"][ep["product_id"]]["unit_price"]
    end = truth["window_days"]
    lots, short, expired, pending, _ = play(world, ep, actions, truth, end)
    tail_ep = {**ep, "day": ep["day"] + end, "stock_lots": lots}
    for d, q in pending.items():                     # anything still arriving joins the stock
        tail_ep["stock_lots"] = tail_ep["stock_lots"] + [[world["products"][ep["product_id"]]["shelf_life_days"], q]]
    _, _, tail_expired, _, _ = play(world, {**tail_ep, "order_qty": 0}, [], {"demand_scale": {}}, world["products"][ep["product_id"]]["shelf_life_days"] + 1)
    expired += tail_expired
    extra = sum(x["extra_cost_inr"] for x in actions)
    penalty = sum(short[t] * price * a["shortage_cost_share_of_price"][t] for t in short)
    return {"total_cost_inr": round(extra + penalty + expired * price), "extra_cost_inr": round(extra),
            "units_short": {t: round(v) for t, v in short.items()}, "units_expired": round(expired)}


def situation_at(world, ep, actions, truth, day):
    """What the planner can see at this step: real stock now, what is on its way, the late order if not cancelled."""
    lots, _, _, pending, cancelled = play(world, ep, actions, truth, day)
    committed = {}
    for x in actions:
        if x["qty"]:
            d = x["day"] + (world["assumptions"]["transfer_lead_days"] if x["type"] == "transfer" else 0) - day
            if d >= 0:
                committed[d] = committed.get(d, 0) + x["qty"]
    arrived = truth.get("actual_arrival_day") is not None and truth["actual_arrival_day"] < day and not cancelled
    return {"day": ep["day"] + day, "warehouse": ep["warehouse"], "product_id": ep["product_id"],
            "supplier_id": ep["supplier_id"], "order_qty": 0 if (cancelled or arrived) else ep["order_qty"],
            "stock_lots": lots, "other_stock_lots": ep["other_stock_lots"], "quotes": ep["quotes"], "committed": committed}


def to_action(world, ep, option, day):
    """Turn a chosen option into actions with their real extra cost."""
    a, price = world["assumptions"], world["products"][ep["product_id"]]["unit_price"]
    rush_price = min((q["unit_price"] for q in ep["quotes"] if q["expedited"]), default=price)
    out = []
    if option.get("cancel"):
        out.append({"day": day, "type": "cancel", "qty": 0, "extra_cost_inr": 0})
    if option.get("transfer"):
        out.append({"day": day, "type": "transfer", "qty": option["transfer"], "extra_cost_inr": option["transfer"] * a["transfer_cost_inr_per_unit"]})
    if option.get("rush"):
        out.append({"day": day, "type": "rush", "qty": option["rush"], "extra_cost_inr": option["rush"] * rush_price * a["rush_premium_pct"] / 100})
    return out
