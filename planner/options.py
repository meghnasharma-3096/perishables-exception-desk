"""Explicit knowledge, done in code: for one disruption, list the options and work out what each one costs
under a short, likely and long delay. No AI here. The agent weighs these numbers against what they miss.

A situation is a dict:
  day, warehouse, product_id, supplier_id, order_qty,
  said_delay_days (delay) or lost_qty (rejected batch / cancellation),
  stock_lots [[days_left, qty]], other_stock_lots [[days_left, qty]],
  quotes [{supplier_id, unit_price, delivery_days, expedited}]
"""
import statistics

from analysis.demand import WEEKDAY_SHAPE

EXTRA_DAYS_AFTER_ARRIVAL = 1   # shortages are counted until one day after the late truck lands
LOSS_WINDOW_DAYS = 3          # for a rejected batch or cancellation


def delay_range(world, supplier_id, said):
    """Short / likely / long delay from this supplier's own track record when it gave a similar estimate."""
    from planner.learn import merged_history
    rows = [r["actual_delay_days"] for r in merged_history(world).get(supplier_id, []) if r["said_delay_days"] == said]
    if len(rows) < 3:   # too little history: trust the message, with a one-day margin
        return {"short": said, "likely": said, "long": said + 1, "based_on": len(rows)}
    rows.sort()
    return {"short": rows[0], "likely": round(statistics.median(rows)), "long": rows[-1], "based_on": len(rows)}


def daily_demand(world, warehouse, product, day):
    outlets = [o for o in world["outlets"] if o["warehouse"] == warehouse]
    share = sum(o["demand_weight"] for o in outlets) / sum(o["demand_weight"] for o in world["outlets"])
    uplift = 1.0
    for c in world["calendar"]:
        if c["day"] in (day, day + 1):
            uplift = max(uplift, c["uplift"].get(product, 1.0))
    return world["products"][product]["avg_daily_demand"] * share * WEEKDAY_SHAPE[day % 7] * uplift


def tier_split(world, warehouse):
    outlets = [o for o in world["outlets"] if o["warehouse"] == warehouse]
    total = sum(o["demand_weight"] for o in outlets)
    return {t: sum(o["demand_weight"] for o in outlets if o["tier"] == t) / total for t in ("A", "B", "C")}


def _run(world, s, arrivals, days, demand_scale=1.0):
    """Play the window forward. Shortfalls hit tier C first, then B, then A, each up to its own share of the day.
    After the window, leftover stock keeps selling at forecast demand (no new deliveries) to count what expires."""
    life = world["products"][s["product_id"]]["shelf_life_days"]
    lots = [list(l) for l in s["stock_lots"]]
    split = tier_split(world, s["warehouse"])
    short = {"A": 0.0, "B": 0.0, "C": 0.0}
    expired = 0.0
    for d in range(days + life):
        if arrivals.get(d):
            lots.append([life, arrivals[d]])
        day_need = daily_demand(world, s["warehouse"], s["product_id"], s["day"] + d) * demand_scale
        need = day_need
        for lot in sorted(lots, key=lambda l: l[0]):
            take = min(lot[1], need); lot[1] -= take; need -= take
        if d < days:
            for t in ("C", "B", "A"):
                hit = min(need, split[t] * day_need); short[t] += hit; need -= hit
        for lot in lots:
            lot[0] -= 1
        expired += sum(l[1] for l in lots if l[0] <= 0)
        lots = [l for l in lots if l[0] > 0 and l[1] > 0]
    return short, expired


def _price(s, world):
    return world["products"][s["product_id"]]["unit_price"]


def _rush_supplier(s, reference):
    ok = [q for q in s["quotes"] if q["expedited"] and reference["suppliers"][q["supplier_id"]]["approved"]
          and q["supplier_id"] != s["supplier_id"]]
    return min(ok, key=lambda q: q["unit_price"]) if ok else None


def _spare(world, s):
    """What the other warehouse can give without dropping below two days of its own demand."""
    other = "WH2" if s["warehouse"] == "WH1" else "WH1"
    keep = 2 * daily_demand(world, other, s["product_id"], s["day"])
    have = sum(q for life, q in s["other_stock_lots"] if life >= 2)
    return max(0, int(have - keep))


def build_options(world, reference, s, truth=None):
    """Returns the option list. Each option: id, label, plan, and its numbers under each scenario.
    truth (scorer only): {"actual_delay_days": n} or {"demand_scale": x} replaces the three cases with what really happened."""
    a = world["assumptions"]
    price = _price(s, world)
    lead = a["normal_lead_days"]
    if "said_delay_days" in s:
        rng = delay_range(world, s["supplier_id"], s["said_delay_days"])
        scenarios = {k: {"late_arrival_day": lead + rng[k]} for k in ("short", "likely", "long")}
        if truth:
            scenarios = {"actual": {"late_arrival_day": lead + truth["actual_delay_days"]}}
        gap_days = lead + rng["likely"]
        lost = 0
    else:
        rng = None
        scenarios = {"short": {"scale": 0.9}, "likely": {"scale": 1.0}, "long": {"scale": 1.15}}  # demand uncertainty
        if truth:
            scenarios = {"actual": {"scale": truth.get("demand_scale", 1.0)}}
        gap_days = 2
        lost = s["lost_qty"]
    need = sum(daily_demand(world, s["warehouse"], s["product_id"], s["day"] + d) for d in range(gap_days)) * s.get("demand_factor", 1.0)
    committed = {int(k): v for k, v in s.get("committed", {}).items()}
    bridge = max(0, int(need - sum(q for _, q in s["stock_lots"]) - sum(q for d, q in committed.items() if d < gap_days)))
    if not rng:
        bridge = max(bridge, lost)
    rush = _rush_supplier(s, reference)
    spare = _spare(world, s)

    plans = [{"id": "wait", "label": "Wait for the supplier, share the gap by outlet priority", "rush": 0, "transfer": 0, "cancel": False}]
    if spare > 0:
        plans.append({"id": "transfer", "label": "Move spare stock from the other warehouse", "rush": 0, "transfer": min(spare, bridge), "cancel": False})
    if rush:
        one_day = max(0, int(daily_demand(world, s["warehouse"], s["product_id"], s["day"]) * s.get("demand_factor", 1.0)
                             - sum(q for _, q in s["stock_lots"]) * 0.5))
        if 0 < one_day < bridge:
            plans.append({"id": "rush_one_day", "label": f"Rush one day's cover from {rush['supplier_id']} and wait for news", "rush": one_day, "transfer": 0, "cancel": False})
        plans.append({"id": "rush_bridge", "label": f"Rush just enough from {rush['supplier_id']} to cover the gap", "rush": bridge, "transfer": 0, "cancel": False})
        if spare > 0:
            plans.append({"id": "transfer_plus_rush", "label": f"Move spare stock, rush the rest from {rush['supplier_id']}",
                          "rush": max(0, bridge - spare), "transfer": min(spare, bridge), "cancel": False})
        if rng:
            plans.append({"id": "cancel_and_rush", "label": f"Cancel the late order, rush the full quantity from {rush['supplier_id']}",
                          "rush": s["order_qty"], "transfer": 0, "cancel": True})

    out = []
    for p in plans:
        res = {}
        for name, sc in scenarios.items():
            arrivals = dict(committed)
            if rng and not p["cancel"] and s.get("order_qty"):
                arrivals[sc["late_arrival_day"]] = arrivals.get(sc["late_arrival_day"], 0) + s["order_qty"]
            if p["rush"]:
                arrivals[a["rush_lead_days"]] = arrivals.get(a["rush_lead_days"], 0) + p["rush"]
            if p["transfer"]:
                arrivals[a["transfer_lead_days"]] = arrivals.get(a["transfer_lead_days"], 0) + p["transfer"]
            days = (sc["late_arrival_day"] + EXTRA_DAYS_AFTER_ARRIVAL) if rng else LOSS_WINDOW_DAYS
            short, expired = _run(world, s, arrivals, days, sc.get("scale", 1.0) * s.get("demand_factor", 1.0))
            rush_price = rush["unit_price"] if (rush and p["rush"]) else price
            spend = p["rush"] * rush_price * (1 + a["rush_premium_pct"] / 100) + p["transfer"] * a["transfer_cost_inr_per_unit"]
            extra = p["rush"] * rush_price * a["rush_premium_pct"] / 100 + p["transfer"] * a["transfer_cost_inr_per_unit"]
            penalty = sum(short[t] * price * a["shortage_cost_share_of_price"][t] for t in short)
            waste = expired * price
            res[name] = {"units_short": {t: round(v) for t, v in short.items()}, "units_expired": round(expired),
                         "spend_inr": round(spend), "extra_cost_inr": round(extra), "shortage_cost_inr": round(penalty),
                         "waste_cost_inr": round(waste), "total_cost_inr": round(extra + penalty + waste)}
        out.append({**p, "scenarios": res})
    return {"delay_range": rng, "bridge_qty": bridge, "spare_in_other_warehouse": spare, "options": out}
