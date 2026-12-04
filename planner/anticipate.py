"""Anticipate: early warnings before a disruption hits.

Looks ahead from 'today' using three things the desk already knows:
the event calendar, each supplier's own track record, and the demand forecast.
Plain arithmetic, no model call. SYNTHETIC data, assumed costs.

    python3 -m planner.anticipate 8      # warnings as seen on day 8
"""
import json
import statistics
import sys
from pathlib import Path

from planner.world import load
from planner.options import daily_demand
from planner.learn import merged_history

OUT = Path(__file__).resolve().parent.parent / "data" / "planner" / "anticipate.json"
REF = Path(__file__).resolve().parent.parent / "data" / "reference.json"


def track_record(world):
    """Per supplier: share of deliveries that arrived later than the supplier said, and the typical slip."""
    out = {}
    for sid, rows in merged_history(world).items():
        slips = [r["actual_delay_days"] - r["said_delay_days"] for r in rows]
        if not slips:
            continue
        out[sid] = {"deliveries": len(slips),
                    "later_than_said_pct": round(100 * sum(1 for x in slips if x > 0) / len(slips)),
                    "typical_slip_days": round(statistics.median(slips)),
                    "worst_slip_days": max(slips)}
    return out


def _react_premium(world, product, units):
    a = world["assumptions"]
    return round(units * world["products"][product]["unit_price"] * a["rush_premium_pct"] / 100)


def warnings(world, reference, today, horizon=7):
    lead = world["assumptions"]["normal_lead_days"]
    record = track_record(world)
    found = []

    for ev in world["calendar"]:
        if not today < ev["day"] <= today + horizon:
            continue
        order_by = max(today, ev["day"] - lead - 1)
        # demand spikes: order the extra now at normal price instead of rushing it on the day
        for product, up in ev.get("uplift", {}).items():
            for wh in ("WH1", "WH2"):
                extra = 0.0
                for d in (ev["day"] - 1, ev["day"]):
                    extra += daily_demand(world, wh, product, d) - daily_demand(world, wh, product, d) / up
                units = int(round(extra))
                if units <= 0:
                    continue
                found.append({
                    "kind": "demand_spike", "event": ev["name"], "event_day": ev["day"], "order_by_day": order_by,
                    "warehouse": wh, "product": product, "extra_units": units,
                    "suggested_action": f"Raise the {product} order for {wh} by {units} units, placed by day {order_by}, "
                                        f"from {world['products'][product]['preferred_supplier']}.",
                    "why": f"{ev['name']} on day {ev['day']} lifts {product} demand by {round((up - 1) * 100)}%.",
                    "cost_if_we_react_late_inr": _react_premium(world, product, units)})
        # supply risk: suppliers named at risk, move part of the next order to a steadier approved supplier
        for sid in ev.get("supply_risk", []):
            for product, p in world["products"].items():
                if p["preferred_supplier"] != sid:
                    continue
                # only suppliers our data shows carrying this product; none other than the at-risk one today
                carriers = {p2["preferred_supplier"] for p2 in world["products"].values() if p2 is p}
                backups = [s for s in carriers if reference["suppliers"][s]["approved"]
                           and s not in ev["supply_risk"] and s in record]
                backup = min(backups, key=lambda s: record[s]["later_than_said_pct"]) if backups else None
                slip = max(1, record.get(sid, {}).get("worst_slip_days", 1))
                for wh in ("WH1", "WH2"):
                    units = int(round(sum(daily_demand(world, wh, product, ev["day"] + k) for k in range(slip))))
                    found.append({
                        "kind": "supply_risk", "event": ev["name"], "event_day": ev["day"], "order_by_day": order_by,
                        "warehouse": wh, "product": product, "supplier": sid, "backup_supplier": backup,
                        "extra_units": units,
                        "suggested_action": (f"Book {units} units of {product} for {wh} from {backup} as a standby, "
                                             f"placed by day {order_by}." if backup else
                                             f"Bring {units} units of the next {sid} {product} order forward to day {order_by}, and ask the "
                                             f"Planning Manager to line up a second {product} supplier (none approved in our data)."),
                        "why": f"{ev['name']} on day {ev['day']} puts {sid} at risk; its worst slip so far is {slip} day(s).",
                        "cost_if_we_react_late_inr": _react_premium(world, product, units)})

    # standing warnings: suppliers whose word runs late most of the time
    for sid, r in record.items():
        if r["later_than_said_pct"] >= 50 and r["typical_slip_days"] >= 1:
            found.append({
                "kind": "unreliable_estimates", "supplier": sid,
                "suggested_action": f"When {sid} gives a delay, plan for about {r['typical_slip_days']} more day(s).",
                "why": f"{sid} arrived later than it said in {r['later_than_said_pct']}% of {r['deliveries']} deliveries.",
                "track_record": r})
    return found


def main(today=8, horizon=7):
    world, reference = load(), json.loads(REF.read_text())
    w = warnings(world, reference, today, horizon)
    OUT.write_text(json.dumps({"note": "SYNTHETIC data; assumed costs. Arithmetic only, no model call.",
                               "today": today, "horizon_days": horizon, "warnings": w}, indent=1))
    for x in w:
        print(f"[{x['kind']}] {x['suggested_action']}  ({x['why']})")


if __name__ == "__main__":
    main(*(int(a) for a in sys.argv[1:]))
